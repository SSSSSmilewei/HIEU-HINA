import { describe, expect, test } from "bun:test";
import { memoryD1 } from "../scripts/local-d1";
import type { Env } from "../src/worker/env";
import worker from "../src/worker/index";

/** GitHub 式个人主页（2026-11-30）：谁看到什么、改资料、头像 */

async function setup() {
  const env = {
    DB: memoryD1(),
    ASSETS: { fetch: async () => new Response("x") },
    SESSION_SECRET: "test-session-secret-0123456789abcdef",
    FIRST_ADMIN_CODE: "first-admin-secret",
  } as unknown as Env;
  const jars = new Map<string, string>();
  const call = async (who: string, method: string, path: string, body?: unknown) => {
    const headers: Record<string, string> = { "content-type": "application/json" };
    if (jars.has(who)) headers.cookie = jars.get(who)!;
    const res = await worker.fetch(new Request(`http://localhost${path}`, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) }), env);
    const set = res.headers.get("set-cookie");
    if (set) jars.set(who, set.split(";")[0]!);
    const type = res.headers.get("content-type") ?? "";
    return { status: res.status, type, data: (type.includes("json") ? await res.json() : null) as Record<string, any> };
  };
  const pw = { password: "pass-2026-x", confirm: "pass-2026-x" };
  await call("boss", "POST", "/api/auth/register", { studentNo: "254030411", name: "会长", className: "计科2501", username: "huizhang", invite: "first-admin-secret", ...pw });
  const code = (await call("boss", "POST", "/api/admin/invites", { count: 1, kind: "campus" })).data.codes[0];
  await call("lin", "POST", "/api/auth/register", { studentNo: "250101001", name: "林同学", className: "计科2502", username: "lin", invite: code, ...pw });
  const ext = (await call("boss", "POST", "/api/admin/invites", { count: 1, kind: "external" })).data.codes[0];
  await call("alice", "POST", "/api/auth/register", { kind: "external", username: "alice", name: "爱丽丝", invite: ext, ...pw });
  return { env, call };
}

// 1×1 的 PNG
const PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==";

describe("个人主页", () => {
  test("谁看到什么：真名和班级只给本人、校内成员；校外和游客看 @用户名", async () => {
    const { call } = await setup();
    const me = await call("lin", "GET", "/api/u/lin");
    expect(me.status).toBe(200);
    expect(me.data.isMe).toBe(true);
    expect(me.data.name).toBe("林同学");
    expect(me.data.className).toBe("计科2502");
    expect(me.data.grade).toBe("2025 级");

    const peer = await call("boss", "GET", "/api/u/LIN");
    expect(peer.data.isMe).toBe(false);
    expect(peer.data.name).toBe("林同学");
    expect(peer.data.className).toBe("计科2502");

    for (const who of ["alice", "guest"]) {
      const out = await call(who, "GET", "/api/u/lin");
      expect(out.status).toBe(200);
      expect(out.data.name).toBe("@lin");
      expect(out.data.className).toBeNull();
      expect(out.data.grade).toBeNull();
      expect(JSON.stringify(out.data)).not.toContain("林同学");
      expect(JSON.stringify(out.data)).not.toContain("250101001");
    }
    expect((await call("guest", "GET", "/api/u/nobody")).status).toBe(404);
  });

  test("改简介和链接，校验格式", async () => {
    const { call } = await setup();
    expect((await call("guest", "PUT", "/api/me/profile", { bio: "x", website: "", github: "", pinned: [] })).status).toBe(401);
    expect((await call("lin", "PUT", "/api/me/profile", { bio: "x", website: "javascript:alert(1)", github: "", pinned: [] })).status).toBe(400);
    expect((await call("lin", "PUT", "/api/me/profile", { bio: "x", website: "", github: "bad name", pinned: [] })).status).toBe(400);
    expect((await call("lin", "PUT", "/api/me/profile", { bio: "x".repeat(161), website: "", github: "", pinned: [] })).status).toBe(400);
    expect((await call("lin", "PUT", "/api/me/profile", { bio: "喜欢算法", website: "https://example.com", github: "octocat", pinned: ["cs61a"] })).status).toBe(200);
    const out = await call("guest", "GET", "/api/u/lin");
    expect(out.data.bio).toBe("喜欢算法");
    expect(out.data.website).toBe("https://example.com");
    expect(out.data.github).toBe("octocat");
  });

  test("头像：只收图片，上传后公开可读，删掉后回到名字首字", async () => {
    const { call } = await setup();
    expect((await call("lin", "POST", "/api/me/avatar", { image: btoa("not an image at all") })).status).toBe(400);
    const up = await call("lin", "POST", "/api/me/avatar", { image: PNG });
    expect(up.status).toBe(200);
    expect(up.data.avatar).toMatch(/^\/api\/avatar\/[\w-]+\?v=/);
    const img = await call("guest", "GET", up.data.avatar);
    expect(img.status).toBe(200);
    expect(img.type).toBe("image/png");
    expect((await call("lin", "GET", "/api/auth/me")).data.member.avatar).toBe(up.data.avatar);
    expect((await call("lin", "DELETE", "/api/me/avatar")).status).toBe(200);
    expect((await call("guest", "GET", up.data.avatar)).status).toBe(404);
    expect((await call("guest", "GET", "/api/u/lin")).data.avatar).toBeNull();
  });

  test("仓库服务没开时不能写 README，主页照常", async () => {
    const { call } = await setup();
    expect((await call("lin", "PUT", "/api/me/readme", { content: "# hi" })).status).toBe(503);
    const out = await call("lin", "GET", "/api/u/lin");
    expect(out.data.readme).toBeNull();
    expect(out.data.repos).toEqual([]);
    expect(out.data.gitAvailable).toBe(false);
  });
});

describe("个人主页的贡献图（2026-12-06：以往协会仓库的提交为准）", () => {
  test("仓库服务可用时读它的热力图；不可用时退回站内学习记录", async () => {
    const { env, call } = await setup();
    // 没开仓库服务：退回站内记录
    const site = await call("lin", "GET", "/api/u/lin");
    expect(site.data.contributionSource).toBe("site");

    // 开了仓库服务、这个人有仓库账号：读 /users/<名>/heatmap，按北京时间归到天
    const uid = (await env.DB.prepare("SELECT id FROM users WHERE username = 'lin'").first<{ id: string }>())!.id;
    await env.DB.prepare("INSERT INTO forgejo_users (user_id, username, created_at) VALUES (?, 'lin', ?)").bind(uid, Date.now()).run();
    const e = env as unknown as Record<string, unknown>;
    e.FORGEJO_URL = "http://forgejo.test";
    e.FORGEJO_TOKEN = "t";
    const real = globalThis.fetch;
    const today = new Date(Date.now() + 8 * 3_600_000).toISOString().slice(0, 10);
    const noonToday = Date.parse(`${today}T12:00:00+08:00`) / 1000;
    globalThis.fetch = (async (input: RequestInfo | URL) => {
      const url = String(input);
      if (url.endsWith("/users/lin/heatmap")) return Response.json([{ timestamp: noonToday, contributions: 3 }]);
      return Response.json([]);
    }) as typeof fetch;
    try {
      const git = await call("lin", "GET", "/api/u/lin");
      expect(git.data.contributionSource).toBe("git");
      expect(git.data.contributions).toEqual({ [today]: 3 });
    } finally {
      globalThis.fetch = real;
    }
  });
});
