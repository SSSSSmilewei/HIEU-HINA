/**
 * 综合排行（故事 5.2，PRD 第 9 节「AI 默认，可改」）：作业 H、刷题 P、项目 R 三项。
 * 每项先算原始分，再在同届里压到 0–100：S = 100 × (1 − e^(−x / k))，k = 同届这一项的中位数 / ln 2，
 * 这样同届中位数的人得 50 分，刷得再多也不会超过 100，防止某一项一骑绝尘。总分 = 三项按阶段加权。
 * 这里只有纯计算，网页和 Worker 共用，测试不用数据库。
 */

export type Stage = "y1a" | "y1b" | "y2";
export const STAGE_TEXT: Record<Stage, string> = { y1a: "大一上", y1b: "大一下", y2: "大二起" };

export interface RankingConfig {
  /** 各阶段三项的权重（作业、刷题、项目） */
  weights: Record<Stage, { h: number; p: number; r: number }>;
  /** 作业：lab、讨论课、homework 每份的满分；项目每一关（每道题）的分数；考核 = 得分率 × exam */
  homework: { lab: number; disc: number; hw: number; projectLevel: number; exam: number };
  /** AI 评判等级（按 0–100 的评分）：A ≥ a，B ≥ b，其余 C；homework 和项目乘对应倍数 */
  grade: { a: number; b: number; multA: number; multB: number; multC: number };
  /** 刷题：首次通过按难度（标签「入门」的题按 intro） */
  practice: { intro: number; easy: number; medium: number; hard: number };
  /** 项目里程碑（管理者确认）：立项、能运行的版本、公开展示；黑客松获奖由管理者填 5–15 */
  project: { start: number; running: number; showcase: number };
}

export const DEFAULT_RANKING: RankingConfig = {
  weights: { y1a: { h: 0.5, p: 0.3, r: 0.2 }, y1b: { h: 0.4, p: 0.3, r: 0.3 }, y2: { h: 0.3, p: 0.3, r: 0.4 } },
  homework: { lab: 1, disc: 0.5, hw: 2, projectLevel: 3, exam: 10 },
  grade: { a: 85, b: 60, multA: 1.1, multB: 1, multC: 0.9 },
  practice: { intro: 1, easy: 2, medium: 4, hard: 8 },
  project: { start: 2, running: 5, showcase: 8 },
};

export const MILESTONE_TEXT = { start: "立项（有 README 和计划）", running: "能运行的版本", showcase: "公开展示", hackathon: "黑客松获奖" } as const;
export type MilestoneKind = keyof typeof MILESTONE_TEXT;

/** 管理端存的配置可能缺字段（以后加了新系数），缺的用默认值补上 */
export function withDefaults(raw: unknown): RankingConfig {
  const r = (raw && typeof raw === "object" ? raw : {}) as Partial<RankingConfig>;
  const num = (v: unknown, d: number) => (typeof v === "number" && Number.isFinite(v) && v >= 0 ? v : d);
  const pick = <T extends Record<string, number>>(src: unknown, def: T): T => Object.fromEntries(Object.entries(def).map(([k, d]) => [k, num((src as Record<string, unknown> | undefined)?.[k], d)])) as T;
  return {
    weights: { y1a: pick(r.weights?.y1a, DEFAULT_RANKING.weights.y1a), y1b: pick(r.weights?.y1b, DEFAULT_RANKING.weights.y1b), y2: pick(r.weights?.y2, DEFAULT_RANKING.weights.y2) },
    homework: pick(r.homework, DEFAULT_RANKING.homework),
    grade: pick(r.grade, DEFAULT_RANKING.grade),
    practice: pick(r.practice, DEFAULT_RANKING.practice),
    project: pick(r.project, DEFAULT_RANKING.project),
  };
}

/** 作业的种类：按作业编号（lab01、fa20-hw02、disc03；hog、cats、ants、scheme 是项目） */
export function assignmentKind(id: string): "lab" | "disc" | "hw" | "project" {
  const s = id.replace(/^[a-z]{2}\d{2}-/, "");
  if (s.startsWith("lab")) return "lab";
  if (s.startsWith("disc")) return "disc";
  if (s.startsWith("hw")) return "hw";
  return "project";
}

export function gradeMultiplier(cfg: RankingConfig, score: number | undefined): number {
  if (score === undefined) return cfg.grade.multB;
  return score >= cfg.grade.a ? cfg.grade.multA : score >= cfg.grade.b ? cfg.grade.multB : cfg.grade.multC;
}

export function gradeLetter(cfg: RankingConfig, score: number | undefined): "A" | "B" | "C" | null {
  if (score === undefined) return null;
  return score >= cfg.grade.a ? "A" : score >= cfg.grade.b ? "B" : "C";
}

/** 届：校内学号前两位（25 开头是 2025 级）；校外账号单独算一届 */
export function cohortOf(u: { kind: string; studentNo: string }): string {
  if (u.kind === "external") return "external";
  const m = /^(\d{2})\d{7}$/.exec(u.studentNo);
  return m ? `20${m[1]}` : "other";
}

/** 阶段：入学当年 9 月到次年 1 月是大一上，次年 2 月到 8 月是大一下，之后是大二起。校外和认不出的按大二起 */
export function stageOf(cohort: string, now: Date): Stage {
  const y = Number(cohort);
  if (!Number.isInteger(y) || y < 2000) return "y2";
  const months = (now.getUTCFullYear() - y) * 12 + now.getUTCMonth() - 8; // 入学年 9 月是第 0 个月
  if (months < 5) return "y1a";
  if (months < 12) return "y1b";
  return "y2";
}

/** 一条计分记录：谁、哪一项、多少分、什么时候得的、明细里怎么写 */
export interface ScoreItem {
  user: string;
  part: "h" | "p" | "r";
  points: number;
  at: number;
  label: string;
}

/** 课程作业：一份作业里某人通过的题 */
export interface HomeworkInput {
  course: string;
  /** 课程条目：同一条目有中文版和英文原版时只算一份（取得分高的那份） */
  item: string;
  assignment: string;
  title: string;
  problems: string[];
}

/**
 * 课程作业的计分记录：lab、讨论课、homework 按通过题目的比例拿这份作业的满分，项目每通过一关拿 projectLevel 分；
 * homework 和项目再乘这道题的 AI 评判等级。同一个课程条目的几个版本只取分数高的那个版本。
 */
export function homeworkItems(
  cfg: RankingConfig,
  assignments: readonly HomeworkInput[],
  solved: readonly { user: string; problem: string; at: number }[],
  aiScore: ReadonlyMap<string, number>,
): ScoreItem[] {
  const byProblem = new Map<string, { a: HomeworkInput; perProblem: number; kind: ReturnType<typeof assignmentKind> }>();
  for (const a of assignments) {
    const kind = assignmentKind(a.assignment);
    const full = kind === "lab" ? cfg.homework.lab : kind === "disc" ? cfg.homework.disc : kind === "hw" ? cfg.homework.hw : 0;
    const perProblem = kind === "project" ? cfg.homework.projectLevel : a.problems.length ? full / a.problems.length : 0;
    for (const p of a.problems) byProblem.set(`${a.course}/${a.assignment}/${p}`, { a, perProblem, kind });
  }
  // 每人每个课程条目每个版本一组
  const groups = new Map<string, ScoreItem[]>();
  for (const s of solved) {
    const hit = byProblem.get(s.problem);
    if (!hit) continue;
    const mult = hit.kind === "hw" || hit.kind === "project" ? gradeMultiplier(cfg, aiScore.get(`${s.user} ${s.problem}`)) : 1;
    const key = `${s.user} ${hit.a.course}/${hit.a.item}`;
    const version = `${key} ${hit.a.assignment}`;
    const list = groups.get(version) ?? [];
    list.push({ user: s.user, part: "h", points: hit.perProblem * mult, at: s.at, label: hit.a.title });
    groups.set(version, list);
  }
  const best = new Map<string, ScoreItem[]>();
  for (const [version, list] of groups) {
    const key = version.slice(0, version.lastIndexOf(" "));
    const cur = best.get(key);
    if (!cur || sum(list) > sum(cur)) best.set(key, list);
  }
  return [...best.values()].flat();
}

/** 考核：每场取最好的一次，得分率 × exam */
export function examItems(cfg: RankingConfig, attempts: readonly { user: string; exam: string; title: string; score: number; max: number; at: number }[]): ScoreItem[] {
  const best = new Map<string, ScoreItem>();
  for (const a of attempts) {
    if (a.max <= 0) continue;
    const pts = (Math.max(0, a.score) / a.max) * cfg.homework.exam;
    const key = `${a.user} ${a.exam}`;
    const cur = best.get(key);
    if (!cur || pts > cur.points) best.set(key, { user: a.user, part: "h", points: pts, at: a.at, label: a.title });
  }
  return [...best.values()];
}

/** 刷题：每道题第一次通过按难度计分（换语言再交不重复算） */
export function practiceItems(cfg: RankingConfig, problems: ReadonlyMap<string, { title: string; difficulty?: string; tags: string[] }>, solved: readonly { user: string; problem: string; at: number }[]): ScoreItem[] {
  const out: ScoreItem[] = [];
  for (const s of solved) {
    const p = problems.get(s.problem);
    if (!p) continue;
    const pts = p.tags.includes("入门") ? cfg.practice.intro : p.difficulty === "hard" ? cfg.practice.hard : p.difficulty === "medium" ? cfg.practice.medium : cfg.practice.easy;
    out.push({ user: s.user, part: "p", points: pts, at: s.at, label: p.title });
  }
  return out;
}

/** 项目：管理者确认的里程碑 */
export function projectItems(cfg: RankingConfig, milestones: readonly { user: string; kind: MilestoneKind; points: number | null; note: string; at: number }[]): ScoreItem[] {
  return milestones.map((m) => ({
    user: m.user,
    part: "r" as const,
    points: m.kind === "hackathon" ? (m.points ?? 0) : cfg.project[m.kind],
    at: m.at,
    label: `${MILESTONE_TEXT[m.kind]}${m.note ? `：${m.note}` : ""}`,
  }));
}

const sum = (l: readonly { points: number }[]) => l.reduce((n, x) => n + x.points, 0);

export function median(values: readonly number[]): number {
  if (!values.length) return 0;
  const s = [...values].sort((a, b) => a - b);
  const m = s.length >> 1;
  return s.length % 2 ? s[m]! : (s[m - 1]! + s[m]!) / 2;
}

/** 压到 0–100：同届中位数（只算这一项有分的人）对应 50 分；中位数不到 1 按 1 算 */
export function squash(x: number, cohortMedian: number): number {
  if (x <= 0) return 0;
  const k = Math.max(1, cohortMedian) / Math.LN2;
  return 100 * (1 - Math.exp(-x / k));
}

export interface Member {
  id: string;
  cohort: string;
}

export interface Row {
  user: string;
  cohort: string;
  stage: Stage;
  raw: { h: number; p: number; r: number };
  score: { h: number; p: number; r: number };
  total: number;
  rank: number;
}

/**
 * 一张榜：只算 [from, to) 之间得的分（总榜 from = 0）。同届里每一项分别压到 0–100，再按这一届当前阶段的权重加权。
 * 没有任何分的人不上榜。名次按总分从高到低，总分相同名次相同。
 */
export function board(cfg: RankingConfig, members: readonly Member[], items: readonly ScoreItem[], from: number, to: number, now: Date): Row[] {
  const raw = new Map<string, { h: number; p: number; r: number }>();
  for (const it of items) {
    if (it.at < from || it.at >= to) continue;
    const r = raw.get(it.user) ?? { h: 0, p: 0, r: 0 };
    r[it.part] += it.points;
    raw.set(it.user, r);
  }
  const cohortOfUser = new Map(members.map((m) => [m.id, m.cohort]));
  const byCohort = new Map<string, string[]>();
  for (const u of raw.keys()) {
    const c = cohortOfUser.get(u);
    if (!c) continue;
    byCohort.set(c, [...(byCohort.get(c) ?? []), u]);
  }
  const rows: Row[] = [];
  for (const [cohort, users] of byCohort) {
    const med = (part: "h" | "p" | "r") => median(users.map((u) => raw.get(u)![part]).filter((x) => x > 0));
    const m = { h: med("h"), p: med("p"), r: med("r") };
    const stage = stageOf(cohort, now);
    const w = cfg.weights[stage];
    for (const u of users) {
      const x = raw.get(u)!;
      const score = { h: squash(x.h, m.h), p: squash(x.p, m.p), r: squash(x.r, m.r) };
      rows.push({ user: u, cohort, stage, raw: x, score, total: w.h * score.h + w.p * score.p + w.r * score.r, rank: 0 });
    }
  }
  rows.sort((a, b) => b.total - a.total || a.user.localeCompare(b.user));
  rows.forEach((r, i) => (r.rank = i > 0 && Math.abs(rows[i - 1]!.total - r.total) < 1e-9 ? rows[i - 1]!.rank : i + 1));
  return rows;
}

/** 本周一 0 点（北京时间）的时间戳 */
export function weekStart(now: number): number {
  const BJ = 8 * 3600_000;
  const d = new Date(now + BJ);
  const day = (d.getUTCDay() + 6) % 7; // 周一是 0
  return Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate() - day) - BJ;
}

/** 学期开始：后台设置的开学日（北京时间 0 点）；没设时按 2 月 1 日 / 8 月 1 日算 */
export function semesterStart(setting: string | null, now: number): number {
  const BJ = 8 * 3600_000;
  if (setting && /^\d{4}-\d{2}-\d{2}$/.test(setting)) {
    const t = Date.parse(`${setting}T00:00:00Z`) - BJ;
    if (t <= now) return t;
  }
  const d = new Date(now + BJ);
  const y = d.getUTCFullYear();
  const m = d.getUTCMonth();
  return (m >= 7 ? Date.UTC(y, 7, 1) : m >= 1 ? Date.UTC(y, 1, 1) : Date.UTC(y - 1, 7, 1)) - BJ;
}
