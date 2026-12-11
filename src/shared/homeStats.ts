import { type SourceSeries, addDays } from "./heatmap";
import type { BankProblem } from "./ojBank";

/**
 * 首页卡片与主页的计算（Material You 第 6 步 + 主页重构：探险进度、成员阶段、精选课程）。
 * 性能铁律：本文件对 ojBank 只能 `import type`——运行时 import 会把 zod 打进首页首屏包。
 */

/** 连续学习天数：从今天往前数，每天至少有一个来源有记录；今天还没记录时从昨天开始数（今天还来得及） */
export function streakDays(series: SourceSeries[], today: string): number {
  const active = (d: string) => series.some((s) => !s.error && (s.days[d] ?? 0) > 0);
  let day = active(today) ? today : addDays(today, -1);
  let n = 0;
  while (active(day) && n < 3660) {
    n += 1;
    day = addDays(day, -1);
  }
  return n;
}

const ORDER = { easy: 0, medium: 1, hard: 2 } as const;

/**
 * 刷题推荐：没通过的题里挑一道，先挑没交过的，再按简单、中等、困难；同一档里按日期轮换，一天换一道。
 * 考试题不推荐。全部通过了返回 null。
 */
export function pickProblem(problems: BankProblem[], solved: Set<string>, tried: Set<string>, today: string): BankProblem | null {
  const left = problems.filter((p) => !p.exam && !solved.has(p.id));
  if (!left.length) return null;
  const rank = (p: BankProblem) => (tried.has(p.id) ? 10 : 0) + (p.difficulty ? ORDER[p.difficulty] : 1);
  const best = Math.min(...left.map(rank));
  const pool = left.filter((p) => rank(p) === best).sort((a, b) => a.id.localeCompare(b.id));
  let h = 0;
  for (const ch of today) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return pool[h % pool.length]!;
}

// ---------------------------------------------------------------------------
// 主页重构：刷题探险进度、成员阶段、精选课程（纯函数，前后端可共用）。
// ---------------------------------------------------------------------------

/** 探险模块的精简形状：content/oj/modules/*.json 解析出的 OjModule 是它的结构超集，可直接传入。 */
export interface ExploreModuleBrief {
  id: string;
  title: string;
  order?: number;
  examples?: string[];
  problems: string[];
}

export interface ExploreModuleProgress {
  id: string;
  title: string;
  /** 1-based 关卡序号（按 order 排序后的位置） */
  index: number;
  totalModules: number;
  done: number;
  total: number;
  ratio: number;
  nextProblemId: string | null;
}

export interface ExploreSummary {
  totalModules: number;
  completedModules: number;
  totalSolved: number;
  totalProblems: number;
  current: ExploreModuleProgress | null;
}

/** 模块内下一道该做的题：例题优先（讲解配在例题上），再按题组顺序。 */
function nextUnsolvedId(m: ExploreModuleBrief, solved: Set<string>): string | null {
  for (const id of m.examples ?? []) if (!solved.has(id)) return id;
  for (const id of m.problems) if (!solved.has(id)) return id;
  return null;
}

/**
 * 刷题探险（/oj/explore）进度汇总。
 * `bankTotal` 是整个题库的题数（题库里还有不属于任何模块的题）；不传时按模块题组去重估算。
 */
export function summarizeExplore(
  modules: readonly ExploreModuleBrief[],
  solved: Set<string>,
  bankTotal?: number,
): ExploreSummary {
  const sorted = modules
    .map((m, i) => ({ m, i }))
    .sort((a, b) => (a.m.order ?? 99) - (b.m.order ?? 99) || a.i - b.i)
    .map(({ m }) => m);
  const rows = sorted.map((m, i) => {
    const done = m.problems.filter((id) => solved.has(id)).length;
    const total = m.problems.length;
    return { m, index: i + 1, done, total, ratio: total > 0 ? done / total : 0 };
  });
  // 当前关：优先第一个「已开始但未通关」的模块，再退到第一个「未通关」的；全通关则停在最后一关。
  const started = rows.find((r) => r.done > 0 && r.done < r.total);
  const unfinished = rows.find((r) => r.done < r.total);
  const row = started ?? unfinished ?? (rows.length ? rows[rows.length - 1] : undefined);
  return {
    totalModules: rows.length,
    completedModules: rows.filter((r) => r.total > 0 && r.done >= r.total).length,
    totalSolved: solved.size,
    totalProblems: bankTotal ?? new Set(sorted.flatMap((m) => m.problems)).size,
    current: row
      ? {
          id: row.m.id,
          title: row.m.title,
          index: row.index,
          totalModules: rows.length,
          done: row.done,
          total: row.total,
          ratio: row.ratio,
          // 全通关（done >= total）时没有下一题
          nextProblemId: row.done < row.total ? nextUnsolvedId(row.m, solved) : null,
        }
      : null,
  };
}

/** 成员主页的三种形态：加载中 / 新人上手向导 / 老成员仪表盘。 */
export type MemberHomeStage = "loading" | "onboarding" | "dashboard";

/**
 * 成员主页阶段判定。只要有在学课程或刷题通过记录就是老成员——立即出仪表盘，
 * 不等另一个还没返回的接口，避免「明明是老成员却先闪一下上手向导」。
 */
export function classifyMemberStage(opts: {
  coursesLoaded: boolean;
  ojLoaded: boolean;
  activeCourseCount: number;
  solvedCount: number;
}): MemberHomeStage {
  if (opts.activeCourseCount > 0 || opts.solvedCount > 0) return "dashboard";
  if (!opts.coursesLoaded || !opts.ojLoaded) return "loading";
  return "onboarding";
}

/** 主页精选位需要的课程元信息（步骤文案、徽章、有没有探险世界）。 */
export interface FeaturedCourseMeta {
  slug: string;
  stage: string;
  badge: string;
  world: boolean;
}

/** 站内主力课程：主页「按这条线走」的固定顺序。 */
export const FEATURED_COURSES: readonly FeaturedCourseMeta[] = [
  { slug: "cs50x", stage: "第 1 步 · 入门首选", badge: "零基础友好", world: true },
  { slug: "missing-semester", stage: "第 2 步 · 工具必修", badge: "命令行与 Git", world: true },
  { slug: "cs61a", stage: "第 3 步 · 核心必修", badge: "站内作业 · 探险世界", world: true },
  { slug: "cs61b", stage: "第 4 步 · 数据结构", badge: "Java · 探险世界", world: true },
  { slug: "cs61c", stage: "第 5 步 · 计算机系统", badge: "C 与汇编 · 探险世界", world: true },
];

/** 数学线课程（主页单独一栏）。 */
export const MATH_COURSE_SLUGS = ["mit-1801", "mitla"] as const;

/** 课程的学习世界（像素海域）入口是否展示：条目数 > 1，且不是目录课 / 占位课。 */
export function hasCourseWorld(slug: string, itemCount: number): boolean {
  return itemCount > 1 && slug !== "csdiy" && slug !== "across-the-deep-sea";
}

/**
 * 从课程目录里挑主页要展示的课：`main` 按 FEATURED_COURSES 顺序合并文案字段；
 * `math` 按 MATH_COURSE_SLUGS 顺序原样返回。
 * 不在两个清单里的课（占位课 across-the-deep-sea、目录课 csdiy、旧版 missing-semester-2020）自动落选。
 */
export function pickFeaturedCourses<T extends { slug: string; itemCount: number }>(
  courses: readonly T[],
): { main: Array<T & FeaturedCourseMeta>; math: T[] } {
  const main: Array<T & FeaturedCourseMeta> = [];
  for (const meta of FEATURED_COURSES) {
    const course = courses.find((c) => c.slug === meta.slug && c.itemCount > 0);
    if (course) main.push({ ...course, ...meta });
  }
  const math: T[] = [];
  for (const slug of MATH_COURSE_SLUGS) {
    const course = courses.find((c) => c.slug === slug && c.itemCount > 0);
    if (course) math.push(course);
  }
  return { main, math };
}
