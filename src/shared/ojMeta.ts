/**
 * 前端和服务端共用的 OJ 纯运行时常量、类型与筛选排序函数。
 * 严禁在此文件引入 zod，避免把校验库打进前端页面 chunk（docs/workspace.md）。
 */

export const LANGUAGES = [
  "python",
  "c",
  "cpp",
  "java",
  "sql",
  "scheme",
  "rust",
  "go",
  "typescript",
  "lua",
  "ruby",
  "php",
  "pascal",
  "fortran",
  "haskell",
  "nasm",
  "riscv",
  "ocaml",
  "perl",
  "bash",
] as const;
export type Language = (typeof LANGUAGES)[number];

export const LANGUAGE_LABEL: Record<Language, string> = {
  python: "Python 3",
  c: "C (gcc, C17)",
  cpp: "C++ (g++, C++17)",
  java: "Java 17",
  sql: "SQLite",
  scheme: "Scheme",
  rust: "Rust (rustc 1.63)",
  go: "Go (1.19)",
  typescript: "TypeScript (Deno)",
  lua: "Lua 5.4",
  ruby: "Ruby",
  php: "PHP",
  pascal: "Pascal (FPC)",
  fortran: "Fortran (gfortran)",
  haskell: "Haskell (GHC)",
  nasm: "汇编 (NASM x86-64)",
  riscv: "RISC-V 汇编 (Venus)",
  ocaml: "OCaml",
  perl: "Perl",
  bash: "Bash",
};

export const DIFFICULTIES = ["easy", "medium", "hard"] as const;
export type Difficulty = (typeof DIFFICULTIES)[number];
export const DIFFICULTY_TEXT: Record<Difficulty, string> = { easy: "简单", medium: "中等", hard: "困难" };

/** 判题结果，和力扣、Codeforces 的叫法一致 */
export const VERDICTS = ["AC", "WA", "TLE", "MLE", "OLE", "RE", "CE", "SE"] as const;
export type Verdict = (typeof VERDICTS)[number];

export const VERDICT_TEXT: Record<Verdict, string> = {
  AC: "通过",
  WA: "答案错误",
  TLE: "超出时间限制",
  MLE: "超出内存限制",
  OLE: "输出超出限制",
  RE: "运行错误",
  CE: "编译错误",
  SE: "判题系统错误",
};

/**
 * 标签中文化对照表（故事 10.3，对齐 OI Wiki 目录的叫法）。
 * 数据层（题目 tags、筛选值）保持英文原样——和原站对账方便；这个表只管显示。
 * 没映射到的标签原样显示。
 */
export const TAG_ZH: Record<string, string> = {
  implementation: "模拟",
  math: "数学",
  "brute force": "暴力枚举",
  greedy: "贪心",
  "number theory": "数论",
  strings: "字符串",
  dp: "动态规划",
  sortings: "排序",
  "binary search": "二分查找",
  combinatorics: "组合数学",
  geometry: "计算几何",
  bitmasks: "位运算",
  "dfs and similar": "深度优先搜索",
  bfs: "广度优先搜索",
  graphs: "图论",
  trees: "树",
  "data structures": "数据结构",
  games: "博弈论",
  "*special": "特殊题",
  "expression parsing": "表达式解析",
  matrices: "矩阵",
  "shortest paths": "最短路",
  "two pointers": "双指针",
  "graph matchings": "图匹配",
  "divide and conquer": "分治",
  hashing: "哈希",
  interactive: "交互",
  constructive: "构造",
  "constructive algorithms": "构造",
  probabilities: "概率论",
  recursion: "递归",
  dsu: "并查集",
  "string suffix structures": "后缀结构",
  flows: "网络流",
  fft: "快速傅里叶变换",
  "meet-in-the-middle": "折半搜索",
  "ternary search": "三分查找",
  schedules: "调度",
};

/** 标签的显示文字：有对照的显示中文，没有的原样显示 */
export const tagLabel = (t: string) => TAG_ZH[t] ?? t;

/** 题库页每页多少题（故事 10.3：千题级题库加分页） */
export const BANK_PAGE_SIZE = 50;

/** 题库页排序（故事 10.3） */
export type BankSort = "default" | "difficulty" | "passRate";

/** index.json 里的一道刷题区的题 */
export interface BankProblem {
  id: string;
  title: string;
  /** 原题的英文标题（标题已译成中文的题才有） */
  titleEn?: string;
  difficulty?: Difficulty;
  /** 难度分（CF 官方 rating 或 AtCoder 换算等效分），用于同档精细排序 */
  rating?: number;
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

/** 排序：默认保持原序（题库按题号、题单按题单顺序）；难度从简单到困难、同档内按 rating 升序（无 rating 排同档后）、没有难度档的排最后；
 *  通过率从高到低、没人提交过的排最后（两组都保持原有相对顺序，即稳定排序）。 */
export function sortProblems(list: readonly BankProblem[], sort: BankSort, stats: ReadonlyMap<string, ProblemStat>): BankProblem[] {
  if (sort === "default") return [...list];
  const rank = { easy: 0, medium: 1, hard: 2 } as const;
  const out = [...list];
  if (sort === "difficulty")
    out.sort(
      (a, b) =>
        (a.difficulty ? rank[a.difficulty] : 9) - (b.difficulty ? rank[b.difficulty] : 9) ||
        (a.rating ?? 9999) - (b.rating ?? 9999) ||
        a.id.localeCompare(b.id),
    );
  else {
    const noStat = (p: BankProblem) => (stats.get(p.id)?.tried ? 0 : 1);
    out.sort((a, b) => noStat(a) - noStat(b) || (passRate(stats.get(b.id)) ?? -1) - (passRate(stats.get(a.id)) ?? -1) || a.id.localeCompare(b.id));
  }
  return out;
}

export type StatusFilter = "all" | "solved" | "tried" | "todo";

export interface BankFilter {
  q?: string;
  difficulty?: Difficulty | "";
  tag?: string;
  status?: StatusFilter;
  /** 题单里的题（按题单顺序）；不给就是全部 */
  list?: { problems: readonly string[] } | null;
}

/**
 * 题库列表筛选：搜题号、中文标题和英文标题（不分大小写）、难度、标签、我的状态、题单。
 * mine.solved：我通过的题；mine.tried：我交过但还没通过的题。
 */
export function filterProblems(all: readonly BankProblem[], f: BankFilter, mine: { solved: ReadonlySet<string>; tried: ReadonlySet<string> }): BankProblem[] {
  const byId = new Map(all.filter((p) => !p.exam).map((p) => [p.id, p]));
  let list: BankProblem[] = f.list ? f.list.problems.map((id) => byId.get(id)).filter((p): p is BankProblem => !!p) : [...byId.values()];
  const q = (f.q ?? "").trim().toLowerCase();
  if (q) list = list.filter((p) => p.id.toLowerCase().includes(q) || p.title.toLowerCase().includes(q) || !!p.titleEn?.toLowerCase().includes(q));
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
