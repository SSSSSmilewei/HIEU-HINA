import { z } from "zod/v4";
import type { DIFFICULTIES } from "./problem";

/**
 * 独立刷题区（故事 5.1）：题库列表、题单、筛选、通过率。网页和构建脚本共用。
 * 题目本身在 content/oj/problems/，题单在 content/oj/lists/<id>.json。
 * 考试用到的题（content/exams/ 里引用的）不进题库列表。
 */

export const LIST_FORMAT = "hiana-oj-list@1";

export const ProblemList = z.object({
  format: z.literal(LIST_FORMAT),
  id: z.string().regex(/^[a-z0-9-]{1,40}$/),
  title: z.string().min(1).max(40),
  description: z.string().max(400).default(""),
  /** 按建议的做题顺序 */
  problems: z.array(z.string().min(1).max(80)).min(1).max(200),
});
export type ProblemList = z.infer<typeof ProblemList>;

export type Difficulty = (typeof DIFFICULTIES)[number];
export const DIFFICULTY_TEXT: Record<Difficulty, string> = { easy: "简单", medium: "中等", hard: "困难" };

/** index.json 里的一道刷题区的题 */
export interface BankProblem {
  id: string;
  title: string;
  difficulty?: Difficulty;
  tags: string[];
  languages: string[];
  /** 考试题：不在题库列表里显示 */
  exam?: boolean;
}

/** 每道题的统计：交过的人数、通过的人数 */
export interface ProblemStat {
  tried: number;
  solved: number;
}

/** 通过率（按人数）：没人交过时是 null */
export function passRate(s: ProblemStat | undefined): number | null {
  if (!s || s.tried === 0) return null;
  return Math.min(1, s.solved / s.tried);
}

export function formatRate(r: number | null): string {
  return r === null ? "—" : `${Math.round(r * 100)}%`;
}

export type StatusFilter = "all" | "solved" | "tried" | "todo";

export interface BankFilter {
  q?: string;
  difficulty?: Difficulty | "";
  tag?: string;
  status?: StatusFilter;
  /** 题单里的题（按题单顺序）；不给就是全部 */
  list?: ProblemList | null;
}

/**
 * 题库列表筛选：搜题号和标题（不分大小写）、难度、标签、我的状态、题单。
 * mine.solved：我通过的题；mine.tried：我交过但还没通过的题。
 */
export function filterProblems(all: readonly BankProblem[], f: BankFilter, mine: { solved: ReadonlySet<string>; tried: ReadonlySet<string> }): BankProblem[] {
  const byId = new Map(all.filter((p) => !p.exam).map((p) => [p.id, p]));
  let list: BankProblem[] = f.list ? f.list.problems.map((id) => byId.get(id)).filter((p): p is BankProblem => !!p) : [...byId.values()];
  const q = (f.q ?? "").trim().toLowerCase();
  if (q) list = list.filter((p) => p.id.toLowerCase().includes(q) || p.title.toLowerCase().includes(q));
  if (f.difficulty) list = list.filter((p) => p.difficulty === f.difficulty);
  if (f.tag) list = list.filter((p) => p.tags.includes(f.tag!));
  const st = f.status ?? "all";
  if (st === "solved") list = list.filter((p) => mine.solved.has(p.id));
  else if (st === "tried") list = list.filter((p) => mine.tried.has(p.id) && !mine.solved.has(p.id));
  else if (st === "todo") list = list.filter((p) => !mine.solved.has(p.id) && !mine.tried.has(p.id));
  return list;
}

/** 题库里出现过的全部标签，按出现次数从多到少 */
export function allTags(all: readonly BankProblem[]): string[] {
  const n = new Map<string, number>();
  for (const p of all) if (!p.exam) for (const t of p.tags) n.set(t, (n.get(t) ?? 0) + 1);
  return [...n.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], "zh-CN")).map(([t]) => t);
}

/** 刷题区的题号（不含 /；课程作业的题是 课程/作业/题号） */
export const isBankId = (id: string) => !id.includes("/");
