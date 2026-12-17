import { z } from "zod";
import { type Grade, schedule } from "../../shared/srs";
import { type Ctx, HttpError, type Router, json } from "../http";
import { requireUser } from "./common";

/**
 * 词库（我的生词本）：每个账号一份，存在 vocab 表，主键是 (账号, 小写单词)。
 * 状态 new 新词 / learning 学习中 / known 已掌握；复习用简化 SM-2（规则在 src/shared/srs.ts，网页和 App 照抄）。
 * 所有接口都要登录；游客能查词（词典是静态文件，不走这里），但不能加生词。
 */

/** 每人最多存多少个词 */
export const VOCAB_LIMIT = 20000;
/** 一次批量最多加多少个词 */
export const BULK_LIMIT = 500;
const WORD_RE = /^[a-z][a-z'\- ]{0,47}$/;

/** 单词规范化：去首尾空白、转小写、中间连续空白并成一个；不合格返回 null */
export function normalizeWord(raw: unknown): string | null {
  if (typeof raw !== "string") return null;
  // 讲义里是弯引号和各种连字符：规范成直撇号和普通连字符，和网页查词（shared/dict.ts）一致
  const w = raw.trim().toLowerCase().replace(/[‘’ʼ]/g, "'").replace(/[‐-—]/g, "-").replace(/\s+/g, " ");
  return WORD_RE.test(w) ? w : null;
}

function wordOr400(raw: unknown): string {
  const w = normalizeWord(raw);
  if (!w) throw new HttpError(400, "只能收录英文单词或短语（字母、撇号、连字符、空格，最长 48 个字符）");
  return w;
}

const optText = (max: number) => z.string().trim().max(max).nullable().optional();
const AddInput = z.object({
  word: z.string(),
  context: optText(500),
  course: optText(60),
  page: optText(60),
  note: optText(1000),
});
const BulkInput = z.object({ words: z.array(z.string()).max(BULK_LIMIT, `一次最多加 ${BULK_LIMIT} 个词`), source: optText(60) });
export const EditInput = z.object({ note: optText(1000), status: z.enum(["new", "learning", "known"]).optional() });
const ReviewInput = z.object({ grade: z.number().int().min(0).max(3) });

interface VocabRow {
  user_id: string;
  word: string;
  note: string | null;
  context: string | null;
  course: string | null;
  page: string | null;
  status: "new" | "learning" | "known";
  ease: number;
  interval_days: number;
  due_at: number;
  reps: number;
  lapses: number;
  created_at: number;
  updated_at: number;
}

function view(r: VocabRow) {
  return {
    word: r.word,
    note: r.note,
    context: r.context,
    course: r.course,
    page: r.page,
    status: r.status,
    ease: r.ease,
    intervalDays: r.interval_days,
    dueAt: r.due_at,
    reps: r.reps,
    lapses: r.lapses,
    createdAt: r.created_at,
    updatedAt: r.updated_at,
  };
}

async function getRow(c: Ctx, userId: string, word: string): Promise<VocabRow | null> {
  return c.env.DB.prepare("SELECT * FROM vocab WHERE user_id = ? AND word = ?").bind(userId, word).first<VocabRow>();
}

async function countOf(c: Ctx, userId: string): Promise<number> {
  return (await c.env.DB.prepare("SELECT COUNT(*) AS n FROM vocab WHERE user_id = ?").bind(userId).first<{ n: number }>())?.n ?? 0;
}

const fullMessage = `生词本已满（最多 ${VOCAB_LIMIT} 个词），请先删掉一些再添加`;

async function editWord(c: Ctx, userId: string, word: string, raw: unknown) {
  const input = EditInput.parse(raw);
  const row = await getRow(c, userId, word);
  if (!row) throw new HttpError(404, "生词本里没有这个词");
  const now = Date.now();
  let { status, interval_days: interval, due_at: due, reps, lapses, ease } = row;
  if (input.status && input.status !== row.status) {
    status = input.status;
    if (status === "known") {
      interval = Math.max(interval, 30);
      reps = Math.max(reps, 3);
      due = now + interval * 86_400_000;
    } else if (status === "new") {
      interval = 0;
      due = now;
      reps = 0;
      lapses = 0;
      ease = 2.5;
    } else due = Math.min(due, now);
  }
  const note = input.note === undefined ? row.note : input.note || null;
  await c.env.DB.prepare("UPDATE vocab SET note = ?, status = ?, interval_days = ?, due_at = ?, reps = ?, lapses = ?, ease = ?, updated_at = ? WHERE user_id = ? AND word = ?")
    .bind(note, status, interval, due, reps, lapses, ease, now, userId, word)
    .run();
  return json(view((await getRow(c, userId, word)) as VocabRow));
}

export function vocabRoutes(api: Router) {
  // 路由按注册顺序匹配：bulk、stats 这两条静态路径要写在 /:word 之前

  /** 我的生词：?status= 按状态，?due=1 只看到期要复习的，?q= 按单词或备注搜；最近改动的在前 */
  api.get("/api/vocab", async (c) => {
    const u = requireUser(c);
    const status = c.url.searchParams.get("status");
    const q = (c.url.searchParams.get("q") ?? "").trim().toLowerCase();
    const where = ["user_id = ?"];
    const binds: unknown[] = [u.id];
    if (status) {
      if (!["new", "learning", "known"].includes(status)) throw new HttpError(400, "状态只能是 new、learning 或 known");
      where.push("status = ?");
      binds.push(status);
    }
    if (c.url.searchParams.get("due") === "1") {
      where.push("due_at <= ?");
      binds.push(Date.now());
    }
    if (q) {
      where.push("(word LIKE ? ESCAPE '\\' OR LOWER(COALESCE(note, '')) LIKE ? ESCAPE '\\')");
      const like = `%${q.replace(/[\\%_]/g, (m) => `\\${m}`)}%`;
      binds.push(like, like);
    }
    // 到期复习：最久没复习的（到期时间最早的）排前面；其余按最近改动
    const order = c.url.searchParams.get("due") === "1" ? "due_at, word" : "updated_at DESC, word";
    const rows = await c.env.DB.prepare(`SELECT * FROM vocab WHERE ${where.join(" AND ")} ORDER BY ${order} LIMIT ${VOCAB_LIMIT}`)
      .bind(...binds)
      .all<VocabRow>();
    return json(rows.results.map(view));
  });

  /** 加词：已有就更新语境、出处和备注（只更新这次带来的字段），不动复习进度 */
  api.post("/api/vocab", async (c) => {
    const u = requireUser(c);
    const input = AddInput.parse(await c.body());
    const word = wordOr400(input.word);
    const now = Date.now();
    const had = await getRow(c, u.id, word);
    if (had) {
      await c.env.DB.prepare("UPDATE vocab SET context = ?, course = ?, page = ?, note = ?, updated_at = ? WHERE user_id = ? AND word = ?")
        .bind(input.context ?? had.context, input.course ?? had.course, input.page ?? had.page, input.note ?? had.note, now, u.id, word)
        .run();
    } else {
      if ((await countOf(c, u.id)) >= VOCAB_LIMIT) throw new HttpError(409, fullMessage);
      await c.env.DB.prepare(
        "INSERT INTO vocab (user_id, word, note, context, course, page, status, ease, interval_days, due_at, reps, lapses, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, 'new', 2.5, 0, ?, 0, 0, ?, ?)",
      )
        .bind(u.id, word, input.note ?? null, input.context ?? null, input.course ?? null, input.page ?? null, now, now, now)
        .run();
    }
    return json(view((await getRow(c, u.id, word)) as VocabRow));
  });

  /** 批量加（从词表加）：不合格的词跳过，已有的不覆盖；回 { added 新加了几个, total 现在一共几个 } */
  api.post("/api/vocab/bulk", async (c) => {
    const u = requireUser(c);
    const raw = await c.body();
    // "bulk" 本身也是个英文单词：没有 words 数组、带 note / status 的请求当作修改这个词
    if (raw && typeof raw === "object" && !("words" in raw) && ("note" in raw || "status" in raw)) return editWord(c, u.id, "bulk", raw);
    const { words, source } = BulkInput.parse(raw);
    const clean = [...new Set(words.map(normalizeWord).filter((w): w is string => !!w))];
    const db = c.env.DB;
    const before = await countOf(c, u.id);
    // 先估计会新增多少，超过上限就整批拒绝
    const have = new Set<string>();
    for (let i = 0; i < clean.length; i += 50) {
      const part = clean.slice(i, i + 50);
      const rows = await db
        .prepare(`SELECT word FROM vocab WHERE user_id = ? AND word IN (${part.map(() => "?").join(",")})`)
        .bind(u.id, ...part)
        .all<{ word: string }>();
      for (const r of rows.results) have.add(r.word);
    }
    const fresh = clean.filter((w) => !have.has(w));
    if (before + fresh.length > VOCAB_LIMIT) throw new HttpError(409, fullMessage);
    const now = Date.now();
    for (let i = 0; i < fresh.length; i += 50) {
      await db.batch(
        fresh
          .slice(i, i + 50)
          .map((w) =>
            db
              .prepare(
                "INSERT OR IGNORE INTO vocab (user_id, word, course, status, ease, interval_days, due_at, reps, lapses, created_at, updated_at) VALUES (?, ?, ?, 'new', 2.5, 0, ?, 0, 0, ?, ?)",
              )
              .bind(u.id, w, source ?? null, now, now, now),
          ),
      );
    }
    const total = await countOf(c, u.id);
    return json({ added: total - before, total });
  });

  /** 数字：一共、各状态、到期要复习、今天（北京时间零点起）新加的 */
  api.get("/api/vocab/stats", async (c) => {
    const u = requireUser(c);
    const now = Date.now();
    const dayStart = Date.parse(`${new Date(now + 8 * 3_600_000).toISOString().slice(0, 10)}T00:00:00+08:00`);
    const r = await c.env.DB.prepare(
      `SELECT COUNT(*) AS total,
        COALESCE(SUM(status = 'new'), 0) AS n_new,
        COALESCE(SUM(status = 'learning'), 0) AS learning,
        COALESCE(SUM(status = 'known'), 0) AS known,
        COALESCE(SUM(due_at <= ?), 0) AS due,
        COALESCE(SUM(created_at >= ?), 0) AS today
       FROM vocab WHERE user_id = ?`,
    )
      .bind(now, dayStart, u.id)
      .first<{ total: number; n_new: number; learning: number; known: number; due: number; today: number }>();
    return json({ total: r?.total ?? 0, new: r?.n_new ?? 0, learning: r?.learning ?? 0, known: r?.known ?? 0, due: r?.due ?? 0, today: r?.today ?? 0 });
  });

  /** 改备注、手动标状态。标「已掌握」时间隔至少 30 天（reps 至少算 3 次）；标回「新词」就从头再来 */
  api.post("/api/vocab/:word", async (c) => {
    const u = requireUser(c);
    return editWord(c, u.id, wordOr400(c.params.word), await c.body());
  });

  /** 复习打分：0 忘了、1 模糊、2 认识、3 太简单 */
  api.post("/api/vocab/:word/review", async (c) => {
    const u = requireUser(c);
    const word = wordOr400(c.params.word);
    const { grade } = ReviewInput.parse(await c.body());
    const row = await getRow(c, u.id, word);
    if (!row) throw new HttpError(404, "生词本里没有这个词");
    const now = Date.now();
    const next = schedule({ ease: row.ease, intervalDays: row.interval_days, reps: row.reps, lapses: row.lapses }, grade as Grade, now);
    await c.env.DB.prepare("UPDATE vocab SET ease = ?, interval_days = ?, due_at = ?, reps = ?, lapses = ?, status = ?, updated_at = ? WHERE user_id = ? AND word = ?")
      .bind(next.ease, next.intervalDays, next.dueAt, next.reps, next.lapses, next.status, now, u.id, word)
      .run();
    return json(view((await getRow(c, u.id, word)) as VocabRow));
  });

  api.delete("/api/vocab/:word", async (c) => {
    const u = requireUser(c);
    const word = wordOr400(c.params.word);
    const r = await c.env.DB.prepare("DELETE FROM vocab WHERE user_id = ? AND word = ?").bind(u.id, word).run();
    if (!r.meta.changes) throw new HttpError(404, "生词本里没有这个词");
    return json({ ok: true });
  });
}
