import { z } from "zod";
import { getSetting, setSetting } from "../db";
import type { Env } from "../env";
import { EXAMS } from "../examData";
import { type Ctx, HttpError, json, type Router } from "../http";
import {
  board,
  cohortOf,
  examItems,
  homeworkItems,
  MILESTONE_TEXT,
  type MilestoneKind,
  practiceItems,
  projectItems,
  type RankingConfig,
  type ScoreItem,
  semesterStart,
  STAGE_TEXT,
  weekStart,
  withDefaults,
} from "../../shared/ranking";
import { requireAdmin, shownName } from "./common";

/**
 * 综合排行（故事 5.2，PRD 第 9 节）。
 *   GET    /api/ranking?board=week|semester|all&cohort=   一张榜（游客也能看，名字按 shownName 的规则）；登录了带上我的得分明细
 *   GET    /api/admin/ranking/config                    排行的系数（没改过就是默认值）
 *   PUT    /api/admin/ranking/config                    改系数
 *   GET    /api/admin/milestones                        全部项目里程碑
 *   POST   /api/admin/milestones                        { userId, kind, points?, note } 记一个里程碑（管理者确认过的）
 *   DELETE /api/admin/milestones/:id
 * 每次请求现算（协会几百人，数据量小）；同一个 Worker 实例里 60 秒内复用计分记录。
 */

const CONFIG_KEY = "ranking_config";
const CACHE_MS = 60_000;

export async function rankingConfig(db: D1Database): Promise<RankingConfig> {
  const raw = await getSetting(db, CONFIG_KEY);
  try {
    return withDefaults(raw ? JSON.parse(raw) : null);
  } catch {
    return withDefaults(null);
  }
}

interface IndexFile {
  assignments: { course: string; id: string; title: string; item?: string; problems: { id: string }[] }[];
  problems: { id: string; title: string; difficulty?: string; tags: string[]; exam?: boolean }[];
}

interface Loaded {
  at: number;
  users: { id: string; kind: string; student_no: string; name: string; display_name: string | null; username: string | null }[];
  items: ScoreItem[];
}
let cache: { db: D1Database; data: Loaded } | null = null;

/** 清掉缓存（改了配置或里程碑以后） */
export function invalidateRanking() {
  cache = null;
}

async function load(env: Env, cfg: RankingConfig): Promise<Loaded> {
  const now = Date.now();
  if (cache && cache.db === env.DB && now - cache.data.at < CACHE_MS) return cache.data;
  const db = env.DB;
  const res = await env.ASSETS.fetch(new Request("https://assets.local/oj/index.json"));
  const index: IndexFile = res.ok && res.headers.get("content-type")?.includes("json") ? await res.json() : { assignments: [], problems: [] };
  const [users, solved, reviews, attempts, milestones] = await Promise.all([
    db.prepare("SELECT id, kind, student_no, name, display_name, username FROM users WHERE status = 'active'").all<Loaded["users"][number]>(),
    db.prepare("SELECT user_id, problem, solved_at FROM oj_solved").all<{ user_id: string; problem: string; solved_at: number }>(),
    db.prepare("SELECT user_id, problem, MAX(score) AS score FROM oj_reviews GROUP BY user_id, problem").all<{ user_id: string; problem: string; score: number }>(),
    db.prepare("SELECT user_id, exam, score, max_score, submitted_at FROM exam_attempts WHERE submitted_at IS NOT NULL AND score IS NOT NULL").all<{ user_id: string; exam: string; score: number; max_score: number; submitted_at: number }>(),
    db.prepare("SELECT user_id, kind, points, note, created_at FROM project_milestones").all<{ user_id: string; kind: MilestoneKind; points: number | null; note: string; created_at: number }>(),
  ]);
  const solvedRows = solved.results.map((r) => ({ user: r.user_id, problem: r.problem, at: r.solved_at }));
  const ai = new Map(reviews.results.map((r) => [`${r.user_id} ${r.problem}`, r.score]));
  const bank = new Map(index.problems.filter((p) => !p.exam).map((p) => [p.id, p]));
  const items = [
    ...homeworkItems(
      cfg,
      index.assignments.map((a) => ({ course: a.course, item: a.item ?? a.id, assignment: a.id, title: a.title, problems: a.problems.map((p) => p.id) })),
      solvedRows.filter((s) => s.problem.includes("/")),
      ai,
    ),
    ...examItems(cfg, attempts.results.map((a) => ({ user: a.user_id, exam: a.exam, title: EXAMS.get(a.exam)?.title ?? a.exam, score: a.score, max: a.max_score, at: a.submitted_at }))),
    ...practiceItems(cfg, bank, solvedRows.filter((s) => !s.problem.includes("/"))),
    ...projectItems(cfg, milestones.results.map((m) => ({ user: m.user_id, kind: m.kind, points: m.points, note: m.note, at: m.created_at }))),
  ];
  const data = { at: now, users: users.results, items };
  cache = { db, data };
  return data;
}

const BOARDS = ["week", "semester", "all"] as const;
type Board = (typeof BOARDS)[number];

async function boardWindow(c: Ctx, b: Board, now: number): Promise<{ from: number; to: number }> {
  if (b === "week") return { from: weekStart(now), to: Infinity };
  if (b === "semester") return { from: semesterStart(await getSetting(c.env.DB, "semester_start"), now), to: Infinity };
  return { from: 0, to: Infinity };
}

const COHORT_TEXT = (c: string) => (c === "external" ? "校外" : c === "other" ? "其他" : `${c} 级`);
const round = (x: number) => Math.round(x * 10) / 10;

export function rankingRoutes(api: Router) {
  api.get("/api/ranking", async (c) => {
    const b = (BOARDS as readonly string[]).includes(c.url.searchParams.get("board") ?? "") ? (c.url.searchParams.get("board") as Board) : "semester";
    const cohortFilter = c.url.searchParams.get("cohort") ?? "";
    const cfg = await rankingConfig(c.env.DB);
    const data = await load(c.env, cfg);
    const now = Date.now();
    const { from, to } = await boardWindow(c, b, now);
    const members = data.users.map((u) => ({ id: u.id, cohort: cohortOf({ kind: u.kind, studentNo: u.student_no }) }));
    const rows = board(cfg, members, data.items, from, to, new Date(now));
    const byId = new Map(data.users.map((u) => [u.id, u]));
    const me = c.user?.id ?? null;
    const cohorts = [...new Set(rows.map((r) => r.cohort))].sort().map((id) => ({ id, label: COHORT_TEXT(id) }));
    const shown = rows.filter((r) => !cohortFilter || r.cohort === cohortFilter);
    const out = shown.map((r) => {
      const u = byId.get(r.user)!;
      return {
        rank: r.rank,
        name: r.user === me ? `${u.display_name || u.name}（你）` : shownName(c, { name: u.name, username: u.username, displayName: u.display_name }),
        cohort: COHORT_TEXT(r.cohort),
        stage: STAGE_TEXT[r.stage],
        h: round(r.score.h),
        p: round(r.score.p),
        r: round(r.score.r),
        total: round(r.total),
        me: r.user === me,
      };
    });
    let mine = null;
    if (me) {
      const row = rows.find((r) => r.user === me) ?? null;
      // 明细按「哪一项 + 哪份作业 / 哪道题」合并：一份作业的几道题合成一行，写上题数和最近一次的日期
      const grouped = new Map<string, { part: "h" | "p" | "r"; points: number; label: string; at: number; count: number }>();
      for (const i of data.items) {
        if (i.user !== me || i.at < from || i.at >= to) continue;
        const key = `${i.part} ${i.label}`;
        const g = grouped.get(key) ?? { part: i.part, points: 0, label: i.label, at: 0, count: 0 };
        g.points += i.points;
        g.at = Math.max(g.at, i.at);
        g.count += 1;
        grouped.set(key, g);
      }
      const items = [...grouped.values()].sort((a, b2) => b2.at - a.at).map((g) => ({ ...g, points: Math.round(g.points * 100) / 100 }));
      const cohort = cohortOf({ kind: c.user!.kind, studentNo: c.user!.studentNo });
      mine = {
        rank: row?.rank ?? null,
        cohort: COHORT_TEXT(cohort),
        stage: row ? STAGE_TEXT[row.stage] : null,
        raw: row ? { h: round(row.raw.h), p: round(row.raw.p), r: round(row.raw.r) } : { h: 0, p: 0, r: 0 },
        score: row ? { h: round(row.score.h), p: round(row.score.p), r: round(row.score.r) } : { h: 0, p: 0, r: 0 },
        total: row ? round(row.total) : 0,
        weights: row ? cfg.weights[row.stage] : null,
        items,
      };
    }
    return json({ board: b, from, cohorts, rows: out, mine });
  });

  api.get("/api/admin/ranking/config", async (c) => {
    requireAdmin(c);
    return json(await rankingConfig(c.env.DB));
  });

  api.put("/api/admin/ranking/config", async (c) => {
    requireAdmin(c);
    const cfg = withDefaults(await c.body());
    for (const w of Object.values(cfg.weights)) if (Math.abs(w.h + w.p + w.r - 1) > 0.001) throw new HttpError(400, "每个阶段三项的权重加起来要等于 1");
    await setSetting(c.env.DB, CONFIG_KEY, JSON.stringify(cfg));
    invalidateRanking();
    return json(cfg);
  });

  api.get("/api/admin/milestones", async (c) => {
    requireAdmin(c);
    const rows = await c.env.DB.prepare(
      `SELECT m.id, m.user_id, m.kind, m.points, m.note, m.created_at, u.name, u.student_no, u.username, u.kind AS user_kind
       FROM project_milestones m JOIN users u ON u.id = m.user_id ORDER BY m.created_at DESC LIMIT 500`,
    ).all<{ id: string; user_id: string; kind: MilestoneKind; points: number | null; note: string; created_at: number; name: string; student_no: string; username: string | null; user_kind: string }>();
    const cfg = await rankingConfig(c.env.DB);
    return json({
      milestones: rows.results.map((r) => ({
        id: r.id,
        userId: r.user_id,
        member: `${r.name}（${r.user_kind === "external" ? (r.username ?? "") : r.student_no}）`,
        kind: r.kind,
        kindText: MILESTONE_TEXT[r.kind],
        points: r.kind === "hackathon" ? (r.points ?? 0) : cfg.project[r.kind],
        note: r.note,
        createdAt: r.created_at,
      })),
    });
  });

  api.post("/api/admin/milestones", async (c) => {
    const { userId: admin } = requireAdmin(c);
    const input = z
      .object({
        userId: z.string().min(1).max(64),
        kind: z.enum(["start", "running", "showcase", "hackathon"]),
        points: z.number().min(5).max(15).optional(),
        note: z.string().trim().max(100).default(""),
      })
      .parse(await c.body());
    if (input.kind === "hackathon" && input.points === undefined) throw new HttpError(400, "黑客松获奖要填分数（5 到 15）");
    if (!(await c.env.DB.prepare("SELECT 1 AS x FROM users WHERE id = ? AND status = 'active'").bind(input.userId).first())) throw new HttpError(404, "找不到这个成员");
    const id = crypto.randomUUID();
    await c.env.DB.prepare("INSERT INTO project_milestones (id, user_id, kind, points, note, created_by, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)")
      .bind(id, input.userId, input.kind, input.kind === "hackathon" ? input.points! : null, input.note, admin, Date.now())
      .run();
    invalidateRanking();
    return json({ id });
  });

  api.delete("/api/admin/milestones/:id", async (c) => {
    requireAdmin(c);
    const r = await c.env.DB.prepare("DELETE FROM project_milestones WHERE id = ?").bind(c.params.id!).run();
    if (!r.meta.changes) throw new HttpError(404, "没有这条记录");
    invalidateRanking();
    return json({ ok: true });
  });
}
