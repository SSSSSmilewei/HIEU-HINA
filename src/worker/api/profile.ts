import { z } from "zod";
import { addDays, cnDate } from "../../shared/heatmap";
import { parseJson } from "../db";
import type { Env } from "../env";
import { MAX_PHOTO_BYTES, decodeBase64, getFile, putFile, sniffImage } from "../files";
import { call, callText, commitFiles, ensureUser, forgejoEnabled } from "../forgejo";
import { HttpError, type Router, json } from "../http";
import { requireUser, seesNames, shownName } from "./common";

/**
 * GitHub 式个人主页（2026-11-30，负责人定：完全照 GitHub 的样子做，头像可以上传）。
 *   GET    /api/u/:username        主页：基本信息、README、仓库（置顶 + 全部）、贡献图、最近动态
 *   PUT    /api/me/profile         { bio, website, github, pinned } 改简介、链接、置顶仓库
 *   PUT    /api/me/readme          { content } 写主页 README：提交到仓库服务的「用户名/.profile」仓库（公开）
 *   POST   /api/me/avatar          { image: base64 } 上传头像（JPEG / PNG / WebP，浏览器先裁成正方形、缩到 460px）
 *   DELETE /api/me/avatar          删掉头像，回到名字首字
 *   GET    /api/avatar/:id         头像图片（地址带版本号，可以长期缓存）
 *
 * 谁看到什么沿用已定的规则：名字按 shownName（校内成员和管理员看真名，校外人员和游客看 @用户名）；
 * 班级、年级只给本人、校内成员和管理员；私有仓库只有本人看得到。
 */

export const PROFILE_REPO = ".profile";
export const MAX_PINNED = 6;
export const MAX_README = 64 * 1024;
const REPO_NAME = /^[A-Za-z0-9_.-]{1,100}$/;

export function avatarUrl(userId: string, key: string | null): string | null {
  return key ? `/api/avatar/${userId}?v=${key.slice(-8)}` : null;
}

interface FRepo {
  name: string;
  description: string;
  private: boolean;
  empty: boolean;
  updated_at: string;
  language?: string;
  stars_count?: number;
}

interface FFeed {
  id: number;
  op_type: string;
  ref_name?: string;
  content?: string;
  created: string;
  repo?: { name: string; private: boolean } | null;
}

export interface ProfileRepo {
  name: string;
  description: string;
  private: boolean;
  updatedAt: string;
  language: string | null;
}

/** 贡献的退路（仓库服务不可用时）：站内学习记录（学讲义、做对练习、通过关卡、提问回答）+ 每一次判题提交，按天数 */
async function contributions(db: D1Database, userId: string, today: string): Promise<Record<string, number>> {
  const from = addDays(today, -371);
  const fromMs = Date.parse(`${from}T00:00:00+08:00`);
  const [act, subs] = await Promise.all([
    db
      .prepare("SELECT day, COUNT(*) AS n FROM activity_events WHERE user_id = ? AND day >= ? AND COALESCE(category, 'study') = 'study' GROUP BY day")
      .bind(userId, from)
      .all<{ day: string; n: number }>(),
    db
      .prepare("SELECT date(created_at / 1000 + 28800, 'unixepoch') AS day, COUNT(*) AS n FROM oj_submissions WHERE user_id = ? AND created_at >= ? GROUP BY day")
      .bind(userId, fromMs)
      .all<{ day: string; n: number }>(),
  ]);
  const out: Record<string, number> = {};
  for (const r of [...act.results, ...subs.results]) out[r.day] = (out[r.day] ?? 0) + r.n;
  return out;
}

/**
 * 贡献图以往协会仓库的提交为准（负责人 2026-12-06 定，docs/workspace.md）：读仓库服务的热力图，按北京时间归到天。
 * 仓库服务没开、连不上或这个人还没有仓库账号时返回 null，由调用方退回站内学习记录。
 */
async function forgejoContributions(env: Env, owner: string | null, today: string): Promise<Record<string, number> | null> {
  if (!owner || !forgejoEnabled(env)) return null;
  try {
    const res = await call<{ timestamp: number; contributions: number }[]>(env, "GET", `/users/${owner}/heatmap`, undefined, [404]);
    if (res.status !== 200 || !Array.isArray(res.data)) return null;
    const from = addDays(today, -371);
    const out: Record<string, number> = {};
    for (const r of res.data) {
      const day = cnDate(r.timestamp * 1000);
      if (day >= from && r.contributions > 0) out[day] = (out[day] ?? 0) + r.contributions;
    }
    return out;
  } catch (err) {
    console.error("主页读仓库热力图失败", owner, err);
    return null;
  }
}

/** 仓库服务里的数据：仓库列表、README、最近动态。仓库服务没开或连不上时都是空的，主页照常显示 */
async function forgejoPart(env: Env, owner: string | null, isMe: boolean) {
  const empty = { repos: [] as ProfileRepo[], readme: null as string | null, feed: [] as { type: string; repo: string; ref: string | null; text: string; at: string }[], available: false };
  if (!owner || !forgejoEnabled(env)) return empty;
  try {
    const [repos, readme, feed] = await Promise.all([
      call<FRepo[]>(env, "GET", `/users/${owner}/repos?limit=50`, undefined, [404]),
      callText(env, `/repos/${owner}/${PROFILE_REPO}/raw/README.md`, MAX_README),
      call<FFeed[]>(env, "GET", `/users/${owner}/activities/feeds?only-performed-by=true&limit=30`, undefined, [404]).catch(() => ({ data: [] as FFeed[] })),
    ]);
    const list = (repos.data ?? [])
      .filter((r) => r.name !== PROFILE_REPO && (isMe || !r.private))
      .sort((a, b) => b.updated_at.localeCompare(a.updated_at))
      .map((r): ProfileRepo => ({ name: r.name, description: r.description, private: r.private, updatedAt: r.updated_at, language: r.language || null }));
    const visible = new Set(list.map((r) => r.name));
    const events = (feed.data ?? [])
      .filter((f) => f.repo && f.repo.name !== PROFILE_REPO && visible.has(f.repo.name))
      .slice(0, 20)
      .map((f) => {
        let text = "";
        if (f.op_type === "commit_repo" && f.content) {
          // content 是 JSON：{ Commits: [{ Message }...], Len }
          const c = parseJson<{ Commits?: { Message?: string }[]; Len?: number }>(f.content, {});
          text = (c.Commits?.[0]?.Message ?? "").split("\n")[0]!.slice(0, 120);
          if ((c.Len ?? 0) > 1) text += `（共 ${c.Len} 次提交）`;
        }
        return { type: f.op_type, repo: f.repo!.name, ref: f.ref_name?.replace(/^refs\/heads\//, "") ?? null, text, at: f.created };
      });
    return { repos: list, readme: readme.status === 200 ? readme.text : null, feed: events, available: true };
  } catch (err) {
    console.error("主页读仓库服务失败", owner, err);
    return empty;
  }
}

interface UserRow {
  id: string;
  name: string;
  display_name: string | null;
  username: string | null;
  kind: string;
  student_no: string;
  class_name: string | null;
  created_at: number;
  bio: string | null;
  website: string | null;
  github: string | null;
  avatar_key: string | null;
  pinned_repos: string | null;
}

export function profileRoutes(api: Router) {
  api.get("/api/u/:username", async (c) => {
    const row = await c.env.DB.prepare(
      "SELECT id, name, display_name, username, kind, student_no, class_name, created_at, bio, website, github, avatar_key, pinned_repos FROM users WHERE username = ? COLLATE NOCASE AND status = 'active'",
    )
      .bind(c.params.username!)
      .first<UserRow>();
    if (!row) throw new HttpError(404, "没有这个用户");
    const isMe = c.user?.id === row.id;
    const campus = row.kind !== "external";
    const insider = isMe || seesNames(c);
    const today = cnDate(Date.now());
    const owner = (await c.env.DB.prepare("SELECT username FROM forgejo_users WHERE user_id = ?").bind(row.id).first<{ username: string }>())?.username ?? null;
    const [gitDays, siteDays, git, solved] = await Promise.all([
      forgejoContributions(c.env, owner, today),
      contributions(c.env.DB, row.id, today),
      forgejoPart(c.env, owner, isMe),
      c.env.DB.prepare("SELECT COUNT(*) AS n FROM oj_solved WHERE user_id = ?").bind(row.id).first<{ n: number }>(),
    ]);
    const pinnedNames = parseJson<string[]>(row.pinned_repos, []);
    const byName = new Map(git.repos.map((r) => [r.name, r]));
    const pinned = pinnedNames.length ? pinnedNames.map((n) => byName.get(n)).filter((r): r is ProfileRepo => !!r) : git.repos.slice(0, MAX_PINNED);
    const grade = campus && /^\d{2}/.test(row.student_no) ? `20${row.student_no.slice(0, 2)} 级` : null;
    return json({
      id: row.id,
      username: row.username,
      name: isMe ? row.display_name || row.name : shownName(c, { name: row.name, username: row.username, displayName: row.display_name }),
      avatar: avatarUrl(row.id, row.avatar_key),
      bio: row.bio ?? "",
      website: row.website ?? "",
      github: row.github ?? "",
      kind: campus ? "campus" : "external",
      className: insider && campus ? row.class_name : null,
      grade: insider ? grade : null,
      joinedAt: row.created_at,
      isMe,
      gitOwner: owner,
      gitAvailable: git.available,
      readme: git.readme,
      repos: git.repos,
      pinned,
      pinnedCustom: pinnedNames.length > 0,
      feed: git.feed,
      today,
      contributions: gitDays ?? siteDays,
      contributionSource: gitDays ? "git" : "site",
      solved: solved?.n ?? 0,
    });
  });

  api.put("/api/me/profile", async (c) => {
    const u = requireUser(c);
    const body = z
      .object({
        bio: z.string().trim().max(160),
        website: z
          .string()
          .trim()
          .max(200)
          .refine((s) => s === "" || /^https?:\/\/[^\s]+$/.test(s), "个人网站要以 http:// 或 https:// 开头"),
        github: z
          .string()
          .trim()
          .max(39)
          .refine((s) => /^[A-Za-z0-9-]*$/.test(s), "GitHub 用户名只能有字母、数字和短横线"),
        pinned: z.array(z.string().regex(REPO_NAME)).max(MAX_PINNED),
      })
      .parse(await c.body());
    await c.env.DB.prepare("UPDATE users SET bio = ?, website = ?, github = ?, pinned_repos = ?, updated_at = ? WHERE id = ?")
      .bind(body.bio || null, body.website || null, body.github || null, body.pinned.length ? JSON.stringify([...new Set(body.pinned)]) : null, Date.now(), u.id)
      .run();
    return json({ ok: true });
  });

  api.put("/api/me/readme", async (c) => {
    const u = requireUser(c);
    if (!u.username) throw new HttpError(400, "先在设置里设一个用户名，才能有自己的主页");
    if (!forgejoEnabled(c.env)) throw new HttpError(503, "仓库服务还没有开通，暂时不能保存主页 README");
    const { content } = z.object({ content: z.string().max(MAX_README) }).parse(await c.body());
    const owner = await ensureUser(c.env, { id: u.id, name: u.name, studentNo: u.studentNo, username: u.username, kind: u.kind });
    const repo = await call<{ private: boolean }>(c.env, "GET", `/repos/${owner}/${PROFILE_REPO}`, undefined, [404]);
    if (repo.status === 404) {
      await call(c.env, "POST", `/admin/users/${owner}/repos`, { name: PROFILE_REPO, description: "个人主页的 README", private: false, default_branch: "main" }, [409]);
    } else if (repo.data?.private) {
      // 主页 README 要大家都能看，仓库必须公开
      await call(c.env, "PATCH", `/repos/${owner}/${PROFILE_REPO}`, { private: false });
    }
    const author = { name: owner, email: `${owner}@users.hiana.local` };
    const changed = await commitFiles(c.env, owner, PROFILE_REPO, { "README.md": content }, "更新主页 README", author);
    return json({ ok: true, changed });
  });

  api.post("/api/me/avatar", async (c) => {
    const u = requireUser(c);
    const { image } = z.object({ image: z.string().max(1_000_000) }).parse(await c.body());
    const bytes = decodeBase64(image);
    if (bytes.length > MAX_PHOTO_BYTES) throw new HttpError(413, "图片太大了，请换一张较小的图片");
    const mime = sniffImage(bytes);
    if (!mime) throw new HttpError(400, "头像只能是 JPEG、PNG 或 WebP 图片");
    const key = await putFile(c.env, { prefix: "avatars", ownerId: u.id, mime, bytes });
    const old = u.avatarKey;
    await c.env.DB.prepare("UPDATE users SET avatar_key = ?, updated_at = ? WHERE id = ?").bind(key, Date.now(), u.id).run();
    if (old) await dropFile(c.env, old);
    return json({ avatar: avatarUrl(u.id, key) });
  });

  api.delete("/api/me/avatar", async (c) => {
    const u = requireUser(c);
    await c.env.DB.prepare("UPDATE users SET avatar_key = NULL, updated_at = ? WHERE id = ?").bind(Date.now(), u.id).run();
    if (u.avatarKey) await dropFile(c.env, u.avatarKey);
    return json({ avatar: null });
  });

  api.get("/api/avatar/:id", async (c) => {
    const row = await c.env.DB.prepare("SELECT avatar_key FROM users WHERE id = ? AND status = 'active'").bind(c.params.id!).first<{ avatar_key: string | null }>();
    const file = row?.avatar_key ? await getFile(c.env, row.avatar_key) : null;
    if (!file) throw new HttpError(404, "没有头像");
    return new Response(file.bytes, { headers: { "content-type": file.mime, "cache-control": "public, max-age=31536000, immutable" } });
  });
}

async function dropFile(env: Env, key: string) {
  await env.DB.prepare("DELETE FROM files WHERE key = ?").bind(key).run();
  if (env.FILES) await env.FILES.delete(key).catch(() => undefined);
}
