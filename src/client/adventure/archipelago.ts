/**
 * 算法群岛 · 试炼世界（2026-12-11，负责人第三项大任务）：纯函数，方便测试。
 *
 *   ISLAND_THEMES / themeFor  九个算法专题各一座岛：诗意副名、地貌、专属地标、一句话简介
 *   islandProgress           每座岛的真实进度（已通过 / 总题数、星星、加冕、建议从哪题开始）
 *   archipelagoLayout        大世界海图：九座岛的位置（横屏 / 竖屏两套）、岛与岛之间的自由航路
 *   questStates / questLayout 单岛闯关路线：每道题一个关卡，S 形盘山路从第 1 题蜿蜒到最后的 Boss 关
 *
 * 和学习线的 WorldMap 不同：九座岛全部默认开放、没有迷雾、没有先后锁；岛内的「下一关」
 * 只是视觉建议（第一道还没通过的题），未到达的关卡照样能点（平台规矩：不做服务端硬锁）。
 * 不发明数值：进度只来自 /api/oj/bank 的通过记录；星星 = 通过三分之一、三分之二、全部。
 */
import type { OjModule } from "../../shared/ojBank";

/* ---------- 一、九座岛的主题 ---------- */

export interface Landmark {
  /** 精灵名（DECOR / LANDMARKS 里的） */
  name: string;
  /** 相对岛中心的位置（岛宽、岛高的比例，-0.5 … 0.5） */
  fx: number;
  fy: number;
  /** 缩放（像素格放大倍数） */
  k: number;
}

export interface IslandTheme {
  /** 诗意副名（四字） */
  name: string;
  /** 地貌（palette.ts 的 BIOME） */
  biome: string;
  /** 一句话简介（这一类题练什么） */
  intro: string;
  /** 世界海图上岛上的地标（第一个是主地标，画大一号） */
  landmarks: Landmark[];
  /** 闯关路线页岛上散落的地标与小物（主地标在前） */
  scatter: string[];
  /** 闯关路线的 Boss 关用什么精灵（城堡、金殿……） */
  boss: string;
}

export const ISLAND_THEMES: Record<string, IslandTheme> = {
  "enum-simulate": {
    name: "启航港湾",
    biome: "tropic",
    intro: "从这里扬帆：把题目描述的过程一步步照做，把所有可能逐一试过。",
    landmarks: [
      { name: "lighthouse", fx: 0.2, fy: -0.38, k: 3 },
      { name: "pier", fx: -0.3, fy: 0.2, k: 3 },
      { name: "palm", fx: -0.12, fy: -0.15, k: 3 },
      { name: "house", fx: 0.04, fy: 0.06, k: 2 },
    ],
    scatter: ["lighthouse", "palm", "house", "palm", "rock", "tent"],
    boss: "project",
  },
  greedy: {
    name: "流金沙丘",
    biome: "dune",
    intro: "每一步都取眼前最好的那一个，再想清楚为什么这样不会吃亏。",
    landmarks: [
      { name: "pyramid", fx: -0.05, fy: -0.25, k: 3 },
      { name: "oasis", fx: 0.25, fy: 0.15, k: 3 },
      { name: "palm", fx: 0.3, fy: -0.12, k: 3 },
      { name: "cactus", fx: -0.32, fy: 0.05, k: 2 },
    ],
    scatter: ["pyramid", "oasis", "palm", "cactus", "dune", "arch", "column"],
    boss: "pyramid",
  },
  sorting: {
    name: "风车高地",
    biome: "meadow",
    intro: "先想好按什么排、排完怎么用：去重、二分、中位数都从排好序开始。",
    landmarks: [
      { name: "windmill", fx: 0.05, fy: -0.35, k: 3 },
      { name: "terrace", fx: -0.27, fy: 0.05, k: 3 },
      { name: "house", fx: 0.3, fy: 0.08, k: 2 },
      { name: "pine", fx: -0.2, fy: -0.28, k: 2 },
    ],
    scatter: ["windmill", "terrace", "house", "pine", "windmill", "terrace"],
    boss: "windmill",
  },
  "binary-search": {
    name: "霜雪棱镜",
    biome: "ice",
    intro: "答案有单调性就对半切：每次排除一半，边界条件写对就不会死循环。",
    landmarks: [
      { name: "icetower", fx: 0, fy: -0.4, k: 3 },
      { name: "snowpine", fx: -0.28, fy: -0.1, k: 3 },
      { name: "crystal", fx: 0.28, fy: 0.02, k: 3 },
      { name: "igloo", fx: -0.05, fy: 0.12, k: 2 },
    ],
    scatter: ["icetower", "snowpine", "crystal", "igloo", "snowpine", "iceberg"],
    boss: "icetower",
  },
  "graph-search": {
    name: "迷雾群礁",
    biome: "mist",
    intro: "把问题看成点和边：深度优先一路走到底，广度优先一层层向外扩散。",
    landmarks: [
      { name: "mazetower", fx: 0.12, fy: -0.42, k: 3 },
      { name: "bridge", fx: -0.25, fy: 0.08, k: 3 },
      { name: "reef", fx: 0.3, fy: 0.15, k: 3 },
      { name: "rock", fx: -0.3, fy: -0.22, k: 2 },
    ],
    scatter: ["mazetower", "bridge", "reef", "rock", "mazetower", "pine"],
    boss: "mazetower",
  },
  "dp-intro": {
    name: "阶梯神殿",
    biome: "temple",
    intro: "把大问题拆成一级级台阶：定义状态、写出转移、按顺序算，结果层层累积。",
    landmarks: [
      { name: "ziggurat", fx: 0, fy: -0.3, k: 3 },
      { name: "brazier", fx: -0.33, fy: -0.05, k: 3 },
      { name: "brazier", fx: 0.33, fy: -0.05, k: 3 },
      { name: "column", fx: -0.18, fy: 0.16, k: 2 },
    ],
    scatter: ["ziggurat", "brazier", "column", "brazier", "column"],
    boss: "ziggurat",
  },
  math: {
    name: "星象秘境",
    biome: "astral",
    intro: "最大公约数、质数、取模：小范围打表找规律，猜出结论再证明。",
    landmarks: [
      { name: "observatory", fx: 0.02, fy: -0.38, k: 3 },
      { name: "sundial", fx: -0.27, fy: 0.08, k: 3 },
      { name: "sparkle", fx: 0.3, fy: -0.2, k: 3 },
      { name: "moon", fx: 0.28, fy: 0.1, k: 2 },
    ],
    scatter: ["observatory", "sundial", "sparkle", "moon", "sparkle", "crystal"],
    boss: "observatory",
  },
  strings: {
    name: "符文遗迹",
    biome: "rune",
    intro: "逐字比较、统计、匹配：想清楚比什么、什么时候可以跳过。",
    landmarks: [
      { name: "library", fx: 0.08, fy: -0.35, k: 3 },
      { name: "stele", fx: -0.3, fy: -0.08, k: 3 },
      { name: "stele", fx: 0.32, fy: 0.06, k: 2 },
      { name: "column", fx: -0.1, fy: 0.15, k: 2 },
    ],
    scatter: ["library", "stele", "column", "stele", "rock"],
    boss: "library",
  },
  combinatorics: {
    name: "方舟群岛",
    biome: "sky",
    intro: "不重不漏地数方案：分类用加法、分步用乘法，再配上排列组合。",
    landmarks: [
      { name: "airship", fx: 0.15, fy: -0.62, k: 3 },
      { name: "ark", fx: -0.12, fy: -0.12, k: 3 },
      { name: "house", fx: 0.3, fy: 0.05, k: 2 },
      { name: "palm", fx: -0.33, fy: 0.02, k: 2 },
    ],
    scatter: ["ark", "airship", "house", "palm", "tent"],
    boss: "ark",
  },
};

/** 没登记主题的新模块：按顺序轮换已有地貌，副名用模块名，不让页面崩 */
const FALLBACK_ORDER = Object.keys(ISLAND_THEMES);
export function themeFor(moduleId: string, index: number): IslandTheme {
  const hit = ISLAND_THEMES[moduleId];
  if (hit) return hit;
  const base = ISLAND_THEMES[FALLBACK_ORDER[index % FALLBACK_ORDER.length]!]!;
  return { ...base, name: "未名之岛", intro: "新开辟的试炼岛屿。" };
}

/* ---------- 二、进度 ---------- */

export interface IslandProgress {
  done: number;
  total: number;
  /** 0–3：通过三分之一、三分之二、全部各一颗 */
  stars: number;
  /** 全部通过：整座岛加冕 */
  crowned: boolean;
  /** 建议从哪题开始（第一道还没通过的题；全通过时为空） */
  nextId: string | null;
}

export function islandProgress(m: Pick<OjModule, "problems">, solved: Set<string>): IslandProgress {
  const total = m.problems.length;
  const done = m.problems.filter((id) => solved.has(id)).length;
  const ratio = total ? done / total : 0;
  const stars = total && done === total ? 3 : ratio >= 2 / 3 ? 2 : ratio >= 1 / 3 ? 1 : 0;
  return { done, total, stars, crowned: total > 0 && done === total, nextId: m.problems.find((id) => !solved.has(id)) ?? null };
}

/** 全群岛：加冕的岛数、去重后的已通过题数 / 题数（一题可能在两个模块里） */
export function archipelagoTotals(modules: Pick<OjModule, "problems">[], solved: Set<string>) {
  const all = new Set(modules.flatMap((m) => m.problems));
  let solvedN = 0;
  for (const id of all) if (solved.has(id)) solvedN++;
  return { crowned: modules.filter((m) => islandProgress(m, solved).crowned).length, islands: modules.length, solved: solvedN, problems: all.size };
}

/* ---------- 三、大世界海图 ---------- */

export interface WorldSpot {
  /** 岛中心（海图像素坐标） */
  x: number;
  y: number;
  /** 岛的格子数（不含描边；画的时候 k=4） */
  cw: number;
  ch: number;
}
export interface ArchipelagoLayout {
  W: number;
  H: number;
  spots: WorldSpot[];
  /** 自由航路：两座岛的下标（不分先后，只是海图上的航线） */
  routes: [number, number][];
  /** 玫瑰罗盘的位置（左上角） */
  rose: { x: number; y: number };
  /** 飘过的云、航行的帆船（海面位置） */
  clouds: { x: number; y: number; w: number }[];
  boats: { x: number; y: number }[];
}

/** 世界海图上岛的像素格放大倍数 */
export const WORLD_K = 4;

/** 横屏：九座岛按地理气候分布（北边冰原、南边沙丘与神殿、东边星象与符文），按 module.id 绑定，重排学习顺序不打乱地貌 */
const SPOT_BY_ID: Record<string, [number, number]> = {
  "enum-simulate": [205, 545],
  greedy: [455, 850],
  sorting: [255, 200],
  "binary-search": [665, 165],
  "graph-search": [690, 520],
  "dp-intro": [930, 845],
  math: [1110, 215],
  strings: [1160, 560],
  combinatorics: [1300, 875],
};
const LAND_SPOTS: [number, number][] = Object.values(SPOT_BY_ID);
const ROUTES_BY_ID: [string, string][] = [
  ["enum-simulate", "sorting"],
  ["enum-simulate", "graph-search"],
  ["enum-simulate", "greedy"],
  ["sorting", "binary-search"],
  ["binary-search", "graph-search"],
  ["binary-search", "math"],
  ["graph-search", "strings"],
  ["graph-search", "dp-intro"],
  ["greedy", "graph-search"],
  ["greedy", "dp-intro"],
  ["math", "strings"],
  ["strings", "combinatorics"],
  ["dp-intro", "combinatorics"],
];
const LAND_ROUTES: [number, number][] = [
  [0, 2],
  [0, 4],
  [0, 1],
  [2, 3],
  [3, 4],
  [3, 6],
  [4, 7],
  [4, 5],
  [1, 4],
  [1, 5],
  [6, 7],
  [7, 8],
  [5, 8],
];

/** 每座岛的大小（格）：按题量略有大小，题多的岛大一些（上下限夹住） */
function islandSize(total: number, i: number): { cw: number; ch: number } {
  const t = Math.max(0, Math.min(1, (total - 7) / 23));
  return { cw: Math.round(56 + t * 14 + (i % 3) * 2), ch: Math.round(28 + t * 6 + (i % 2) * 2) };
}

export function archipelagoLayout(totals: number[], portrait: boolean, ids?: readonly string[]): ArchipelagoLayout {
  const n = totals.length;
  if (!portrait) {
    const W = 1480;
    const H = 1040;
    let extra = 0;
    const spots: WorldSpot[] = totals.map((t, i) => {
      const id = ids?.[i];
      // 按 module.id 查固定地理坐标（未传 ids 时回退按位置）；超过九座岛往右下排一列
      const hit = id ? SPOT_BY_ID[id] : LAND_SPOTS[i];
      const [x, y] = hit ?? [1500, 160 + extra++ * 240];
      return { x, y, ...islandSize(t, i) };
    });
    let routes: [number, number][];
    if (ids && ids.length === n) {
      const idxOf = new Map(ids.map((id, i) => [id, i]));
      routes = ROUTES_BY_ID.map(([a, b]) => [idxOf.get(a), idxOf.get(b)] as const)
        .filter((p): p is [number, number] => p[0] !== undefined && p[1] !== undefined)
        .map(([a, b]) => [a, b]);
    } else {
      routes = LAND_ROUTES.filter(([a, b]) => a < n && b < n);
    }
    return {
      W: Math.max(W, ...spots.map((s) => s.x + 220)),
      H: Math.max(H, ...spots.map((s) => s.y + 200)),
      spots,
      routes,
      rose: { x: 30, y: 800 },
      clouds: [
        { x: 440, y: 40, w: 56 },
        { x: 900, y: 400, w: 44 },
        { x: 40, y: 360, w: 40 },
        { x: 1300, y: 50, w: 48 },
        { x: 650, y: 960, w: 50 },
      ],
      boats: [
        { x: 420, y: 400 },
        { x: 935, y: 610 },
        { x: 880, y: 110 },
        { x: 1110, y: 960 },
      ],
    };
  }
  // 竖屏（手机）：两列交错从上往下排，海图宽 720
  const W = 720;
  const top = 170;
  const gap = 268;
  const spots: WorldSpot[] = totals.map((t, i) => ({ x: i % 2 ? 490 : 230, y: top + i * gap, ...islandSize(t, i) }));
  const routes: [number, number][] = [];
  for (let i = 0; i + 1 < n; i++) routes.push([i, i + 1]);
  for (let i = 0; i + 2 < n; i += 3) routes.push([i, i + 2]);
  const H = top + Math.max(0, n - 1) * gap + 230;
  return {
    W,
    H,
    spots,
    routes,
    rose: { x: 560, y: 24 },
    clouds: Array.from({ length: Math.ceil(n / 2) }, (_, j) => ({ x: j % 2 ? 40 : 430, y: 300 + j * gap * 2, w: 40 })),
    boats: Array.from({ length: Math.floor(n / 2) }, (_, j) => ({ x: j % 2 ? 560 : 70, y: top + 130 + j * gap * 2 })),
  };
}

/** 航路的三个控制点：从 a 岛边缘出发、到 b 岛边缘，中间往一侧弯一点（像海图上的航线） */
export function routeCurve(a: WorldSpot, b: WorldSpot, bend = 0.14): [number, number][] {
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  const len = Math.hypot(dx, dy) || 1;
  const ux = dx / len;
  const uy = dy / len;
  // 出发点在岛的椭圆外沿外一点
  const edge = (s: WorldSpot, sx: number, sy: number) => {
    const rx = ((s.cw + 6) * WORLD_K) / 2 + 14;
    const ry = ((s.ch + 7) * WORLD_K) / 2 + 22;
    const t = 1 / Math.sqrt((sx / rx) ** 2 + (sy / ry) ** 2);
    return [s.x + sx * t, s.y + sy * t] as [number, number];
  };
  const p0 = edge(a, ux, uy);
  const p2 = edge(b, -ux, -uy);
  const mid: [number, number] = [(p0[0] + p2[0]) / 2 - uy * len * bend, (p0[1] + p2[1]) / 2 + ux * len * bend];
  return [p0, mid, p2];
}

/* ---------- 四、单岛闯关路线 ---------- */

export type QuestState = "done" | "next" | "open";
export interface QuestNode {
  id: string;
  /** 第几关（从 0 开始） */
  index: number;
  state: QuestState;
  example: boolean;
  /** 最后一关是 Boss（题数 ≥ 2 时） */
  boss: boolean;
  /** 关卡中心（路线页像素坐标） */
  x: number;
  y: number;
}

/** 关卡状态：通过的是 done；第一道没通过的是「下一关」；其余是 open（淡化但能点） */
export function questStates(problems: string[], solved: Set<string>): QuestState[] {
  const next = problems.findIndex((id) => !solved.has(id));
  return problems.map((id, i) => (solved.has(id) ? "done" : i === next ? "next" : "open"));
}

export interface QuestLayout {
  W: number;
  H: number;
  /** 每行几关 */
  perRow: number;
  nodes: QuestNode[];
  /** 路线的控制点（起点码头 → 每个关卡 → 掉头弯道 → … → Boss），像素坐标 */
  path: [number, number][];
  /** 每个关卡在 path 里的下标（用来切出「已走过」的那一段） */
  nodeAt: number[];
}

/** 路线页宽度（像素）→ 每行几关 */
export function perRowFor(W: number): number {
  return W >= 1000 ? 6 : W >= 760 ? 5 : W >= 540 ? 4 : 3;
}

/**
 * S 形盘山路：一行行来回（第 1 行从左到右、第 2 行从右到左……），行尾用外凸的弯道掉头；
 * 每行里的关卡上下轻轻错开，不是一条死板的直线。起点前加一个码头点（勇者登岛处）。
 */
export function questLayout(
  problems: string[],
  solved: Set<string>,
  examples: string[],
  W: number,
  opts: { top?: number; rowH?: number } = {},
): QuestLayout {
  const n = problems.length;
  const perRow = Math.max(1, Math.min(perRowFor(W), n));
  const rowH = opts.rowH ?? 150;
  const top = opts.top ?? 200;
  const margin = Math.max(84, Math.round(W * 0.12));
  const dx = perRow > 1 ? (W - margin * 2) / (perRow - 1) : 0;
  const states = questStates(problems, solved);
  const ex = new Set(examples);
  const nodes: QuestNode[] = problems.map((id, i) => {
    const row = Math.floor(i / perRow);
    const col = i % perRow;
    const ltr = row % 2 === 0;
    const x = perRow > 1 ? (ltr ? margin + col * dx : W - margin - col * dx) : W / 2;
    const y = top + row * rowH + Math.round(Math.sin(col * 1.9 + row * 0.8) * 16);
    return { id, index: i, state: states[i]!, example: ex.has(id), boss: n >= 2 && i === n - 1, x: Math.round(x), y };
  });
  const path: [number, number][] = [];
  const nodeAt: number[] = [];
  const first = nodes[0];
  if (first) path.push([Math.max(28, first.x - Math.min(dx || 80, 90) * 0.8), first.y - 46]);
  nodes.forEach((nd, i) => {
    nodeAt.push(path.length);
    path.push([nd.x, nd.y]);
    const row = Math.floor(i / perRow);
    const endOfRow = (i + 1) % perRow === 0 && i + 1 < n;
    if (endOfRow) {
      const ltr = row % 2 === 0;
      const bulge = Math.min(margin - 18, rowH * 0.42);
      path.push([nd.x + (ltr ? bulge : -bulge), nd.y + rowH / 2]);
    }
  });
  const rows = Math.ceil(n / perRow);
  const H = top + Math.max(0, rows - 1) * rowH + 190;
  return { W, H, perRow, nodes, path, nodeAt };
}
