import { api } from "./api/index";
import { libraryFile } from "./api/library";
import { ensureSchema, getSetting } from "./db";
import { drainQueue } from "./forgejo";
import type { CurrentUser, Env } from "./env";
import { syncEveryone } from "./heatmap/store";
import { dispatch, json, parseCookies } from "./http";
import { flush } from "./notify";
import { COOKIE, bearerToken, verifySession } from "./session";
import { isPersonalToken, tokenAllowed, tokenOwner } from "./api/tokens";

/**
 * 没在 Cloudflare 设置里配置 SESSION_SECRET 时，自动生成一个存在数据库里（只生成一次）。
 * 这样部署后不用手动填这个密钥也能用。
 */
async function fillSecretsFromDb(env: Env) {
  if (env.SESSION_SECRET && env.SESSION_SECRET.length >= 16) return;
  let s = await getSetting(env.DB, "session_secret");
  if (!s) {
    const bytes = crypto.getRandomValues(new Uint8Array(32));
    const fresh = [...bytes].map((b) => b.toString(16).padStart(2, "0")).join("");
    await env.DB.prepare("INSERT OR IGNORE INTO settings (key, value) VALUES ('session_secret', ?)").bind(fresh).run();
    s = await getSetting(env.DB, "session_secret");
  }
  if (s) env.SESSION_SECRET = s;
}

async function handleApi(req: Request, env: Env): Promise<Response> {
  const url = new URL(req.url);
  // 字体库和配色库的文件转发：不用数据库、不认登录，路径层数不固定，在路由之前处理
  if (url.pathname.startsWith("/api/lib/")) return libraryFile(req);
  await ensureSchema(env.DB);
  await fillSecretsFromDb(env);
  if (url.pathname === "/api/health") {
    // 只报告各项设置“有没有”，不返回值，方便排查部署
    const has = (k: keyof Env) => typeof env[k] === "string" && (env[k] as string).trim().length > 0;
    return json({
      ok: true,
      settings: {
        SITE_URL: has("SITE_URL"),
        AI_API_KEY: has("AI_API_KEY"),
        GITHUB_TOKEN: has("GITHUB_TOKEN"),
        WXPUSHER_SPT: has("WXPUSHER_SPT"),
        FILES: !!env.FILES,
      },
    });
  }
  // 网页用 Cookie；手机 App 没有 Cookie，改用 Authorization: Bearer 头，令牌格式相同
  const cookieToken = parseCookies(req.headers.get("cookie"))[COOKIE];
  const bearer = bearerToken(req);
  // VSCode 插件用个人令牌（hnp_ 开头，故事 2.3）：只能用 tokenAllowed 里的接口，其余接口当作没登录
  const personal = !cookieToken && isPersonalToken(bearer);
  const token = cookieToken ?? (personal ? null : bearer);
  let session = token && env.SESSION_SECRET ? await verifySession(env.SESSION_SECRET, token) : null;
  // 以前的“会长”会话（没有 uid）已经取消，当作没登录
  if (session && (session.role !== "member" || typeof session.uid !== "string")) session = null;
  let user: CurrentUser | null = null;
  const owner = personal && tokenAllowed(req.method, url.pathname) ? await tokenOwner(env, bearer) : null;
  // 每次请求都读一下账号：停用、重置密码后旧会话（网页和 App）立即失效；改成管理员也立即生效
  if (session || owner) {
    const row = await env.DB.prepare(
      "SELECT id, student_no, name, display_name, class_name, role, session_version, kind, username, email, org, avatar_key FROM users WHERE id = ? AND status = 'active'",
    )
      .bind(session?.uid ?? owner!.uid)
      .first<{
        id: string;
        student_no: string;
        name: string;
        display_name: string | null;
        class_name: string | null;
        role: string;
        session_version: number;
        kind: string;
        username: string | null;
        email: string | null;
        org: string | null;
        avatar_key: string | null;
      }>();
    // 改密码、重置密码以后 session_version 加一：旧会话和旧令牌一起失效
    if (!row || row.session_version !== (session ? (session.sv ?? 0) : owner!.sv)) session = null;
    else
      user = {
        id: row.id,
        kind: row.kind === "external" ? "external" : "campus",
        studentNo: row.student_no,
        username: row.username,
        email: row.email,
        org: row.org,
        name: row.name,
        displayName: row.display_name,
        className: row.class_name,
        avatarKey: row.avatar_key,
        role: row.role === "admin" ? "admin" : "member",
        sessionVersion: row.session_version,
      };
  }
  return dispatch(api, req, env, session, user);
}

export default {
  async fetch(req: Request, env: Env): Promise<Response> {
    const url = new URL(req.url);
    // 本地开发保留 HTTP；线上在读取数据库、处理登录或返回静态资源前先跳转。
    const local = url.hostname === "localhost" || url.hostname.endsWith(".localhost") || /^127\.\d+\.\d+\.\d+$/.test(url.hostname) || url.hostname === "[::1]";
    // 反代（Caddy、cloudflared）后面 socket 一律是 HTTP，客户端是不是走 HTTPS 要看 X-Forwarded-Proto
    //（多层代理逗号分隔，取最前面一个，即客户端真实协议）。进程只绑 127.0.0.1，没有绕过反代的
    // 直达入口，可以信任该头；线上 Cloudflare 部署始终 HTTPS，不经过这段逻辑。
    const forwardedProto = (req.headers.get("x-forwarded-proto") ?? "").split(",")[0].trim().toLowerCase();
    const secure = url.protocol === "https:" || forwardedProto === "https";
    if (url.protocol === "http:" && !local && !secure) {
      url.protocol = "https:";
      return Response.redirect(url.href, 308);
    }
    const res = await (url.pathname.startsWith("/api/") ? handleApi(req, env) : env.ASSETS.fetch(req));
    if (!secure || local) return res;
    const headers = new Headers(res.headers);
    headers.set("strict-transport-security", "max-age=31536000");
    return new Response(res.body, { status: res.status, statusText: res.statusText, headers });
  },
  async scheduled(controller: ScheduledController, env: Env, ctx: ExecutionContext) {
    if (controller.cron === "30 15 * * *") {
      // 每晚 23:30（北京时间）同步热力图
      ctx.waitUntil(
        ensureSchema(env.DB)
          .then(() => fillSecretsFromDb(env))
          .then(() => syncEveryone(env.DB, { ...env, SESSION_SECRET: env.SESSION_SECRET as string }, (u, i) => fetch(u, i)))
          .then((r) => console.log(JSON.stringify({ msg: "heatmap sync done", ...r })))
          .catch((err) => console.error(JSON.stringify({ msg: "heatmap sync failed", error: String(err) }))),
      );
      return;
    }
    ctx.waitUntil(
      ensureSchema(env.DB)
        .then(() => flush(env, { force: true }))
        .catch((err) => console.error(JSON.stringify({ msg: "scheduled flush failed", error: String(err) }))),
    );
    // 每 5 分钟：重试没写进学员仓库的提交
    ctx.waitUntil(
      ensureSchema(env.DB)
        .then(() => drainQueue(env))
        .catch((err) => console.error(JSON.stringify({ msg: "forgejo queue failed", error: String(err) }))),
    );
  },
};
