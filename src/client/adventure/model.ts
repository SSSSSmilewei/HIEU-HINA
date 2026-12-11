/**
 * 探险世界模型（纯函数，方便测试）：
 *   groupIslands  一门课的模块合并成若干座岛（Boss / 城堡收尾，周目范围做副标题）
 *   placeScene    一座岛 = 一个场景（照素材演示第 09–14 块的模板）：
 *                 大岛放主线关卡（起点在左下滩头，蜿蜒上山），选学从主线分叉；
 *                 城堡 / Boss 在海上小岛，走海路过去；宝箱在右下沙洲的支线尽头；
 *                 装饰散在大岛、小岛和海里；岛名横幅、节点标签由渲染层画。
 *   worldLayout   场景在海域里从上往下排（场景宽约 940px），航线接前后场景
 *   revealPlan    战争迷雾：已通过的岛全亮、当前岛可玩、相邻一座岛只露轮廓、其余盖云
 * 同一门课每次生成的地图完全一样：岛形用 seed，关卡位置只由数据决定。
 */
import { islandData, rng } from "../pixel/gen";
import { DECOR as DECOR_SPRITES, ICONS } from "../pixel/sprites";

/* ---------- 类型 ---------- */

export type NodeState = "done" | "next" | "open" | "locked";

/** 地图上一个关卡 */
export interface AdvItem {
  id: string;
  title: string;
  /** lecture / reading / section / lab / assignment / project / quiz / exam / card / problem */
  kind: string;
  optional: boolean;
  state: NodeState;
  href: string;
  /** 关卡卡片里的一行真实进度（已通过 X / Y 题），不编数值 */
  sub?: string;
  /** 所属模块（岛内第几段；用于支线从哪里分叉） */
  moduleIdx: number;
}

/** 城堡（项目）、Boss（考试）和刷题线的「题组」是场景里的大节点，放在海上小岛上 */
export const isBigKind = (kind: string) => kind === "project" || kind === "exam" || kind === "group";

/* ---------- 一、模块 → 岛 ---------- */

export interface GroupModule {
  id: string;
  title: string;
  items: { kind: string; optional: boolean; title?: string }[];
}
export interface IslandPlan {
  index: number;
  modules: GroupModule[];
  /** 第 N 岛 */
  title: string;
  /** 覆盖的周目范围（如「第 1–3 周」），抽不出周目时给单元数 */
  range: string;
}

const WEEK_RE = /^第\s*([0-9０-９]+)\s*周/;
const weekNo = (t: string): number | null => {
  const m = t.match(WEEK_RE);
  if (!m) return null;
  const n = Number(m[1]!.replace(/[０-９]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xfee0)));
  return Number.isFinite(n) ? n : null;
};

/**
 * 合并规则（负责人要的「按周合并」方案，阈值在 AI 自定、待复核）：
 * 模块按课程顺序累加；一个模块里有项目（城堡）或考试（Boss），并且累计的必做条目已够一岛
 * （≥ min），就在这个模块后面闭岛；累计要超过 max 时也提前闭岛；最后一个模块无论如何闭岛。
 * max 取 8：一座岛的节点数对齐素材演示（第 09–14 块每岛 6–8 个节点）。
 */
export function groupIslands(modules: GroupModule[], opts: { min?: number; max?: number } = {}): IslandPlan[] {
  const min = opts.min ?? 4;
  const max = opts.max ?? 8;
  const required = (m: GroupModule) => m.items.filter((it) => !it.optional && !isBigKind(it.kind)).length;
  const hasCloser = (m: GroupModule) => m.items.some((it) => isBigKind(it.kind));
  const islands: IslandPlan[] = [];
  let acc: GroupModule[] = [];
  let accN = 0;
  const close = () => {
    if (!acc.length) return;
    islands.push({ index: islands.length, modules: acc, title: `第 ${islands.length + 1} 岛 · ${topicOf(acc)}`, range: rangeOf(acc) });
    acc = [];
    accN = 0;
  };
  for (const m of modules) {
    if (!m.items.length) continue; // 空单元不成岛（课程页和世界一个口径）
    const n = required(m);
    // 快超上限了就先闭岛，再开新岛
    if (accN > 0 && accN + n > max && accN >= Math.min(min, max)) close();
    acc.push(m);
    accN += n;
    if (hasCloser(m) && accN >= min) close();
  }
  close();
  return islands;
}

/** 岛的主题：模块标题去掉「第 N 周：」，取前两个话题，太长截断 */
function topicOf(mods: GroupModule[]): string {
  // 单元名只写「第 N 周」时（如 CS61B），改用这一周第一讲的题目（「第 1 讲：欢迎来到 61B，Java 入门」→ 欢迎来到 61B）
  const lectureTopic = (m: GroupModule) => {
    const t = m.items.map((it) => it.title ?? "").find((x) => /^第\s*\d+\s*讲\s*[：:]/.test(x));
    return t ? t.replace(/^第\s*\d+\s*讲\s*[：:]\s*/, "").split(/[，,]/)[0]!.trim() : "";
  };
  const topics = mods
    .map((m) => {
      const t = m.title.replace(/^第\s*[0-9０-９]+\s*周\s*[：:]\s*/, "").trim();
      return /^第\s*[0-9０-９]+\s*周$/.test(t) ? lectureTopic(m) || t : t;
    })
    .flatMap((t) => t.split(/[、，,]/))
    .map((t) => t.trim())
    .filter(Boolean);
  const uniq = [...new Set(topics)];
  let s = uniq.slice(0, 2).join("、");
  if (s.length > 14) s = `${s.slice(0, 13)}…`;
  return s || `${mods.length} 个单元`;
}

function rangeOf(mods: GroupModule[]): string {
  const weeks = mods.map((m) => weekNo(m.title)).filter((n): n is number => n !== null);
  if (weeks.length >= 2) {
    const a = Math.min(...weeks);
    const b = Math.max(...weeks);
    return a === b ? `第 ${a} 周` : `第 ${a}–${b} 周`;
  }
  if (weeks.length === 1) return `第 ${weeks[0]} 周`;
  return mods.length === 1 ? mods[0]!.title : `${mods.length} 个单元`;
}

/** 一座岛：条目（关卡）+ 场景布局 + 完成情况 */
export interface AdvIsland {
  id: string;
  title: string;
  range: string;
  items: AdvItem[];
  layout: SceneLayout;
  /** 必做全部完成 */
  doneAll: boolean;
  /** 这一岛里第一个没完成的必做关卡（亮点；全完成时为空） */
  nextId?: string;
}

/* ---------- 二、岛内场景 ---------- */

export interface PlacedNode {
  item: AdvItem;
  /** 场景像素坐标（节点中心） */
  x: number;
  y: number;
  role: "main" | "branch" | "big" | "chest";
  /** 支线 / 宝箱 / 海路挂在哪个点 */
  parent?: { x: number; y: number };
}

/** 场景里的一座岛（大岛 / Boss 小岛 / 宝箱沙洲） */
export interface SceneIsle {
  /** islandData 的格子宽高 */
  w: number;
  h: number;
  /** 场景像素位置（左上角） */
  x: number;
  y: number;
  seed: number;
  kind: "main" | "boss" | "sand" | "shoal";
}

export interface SceneLayout {
  /** 场景像素尺寸 */
  w: number;
  h: number;
  isles: SceneIsle[];
  nodes: PlacedNode[];
  /** 像素折线（渲染时转成格子画像素虚线） */
  roads: { pts: [number, number][]; lit: boolean }[];
  decor: { name: string; x: number; y: number; k?: number; map?: Record<string, string> }[];
  /** 场景里的浮云（海上飘的几朵，照演示） */
  ambient: { w: number; h: number; x: number; y: number; seed: number }[];
  /** 整个场景左右镜像（同门课里隔岛换一次方向，不单调） */
  mirror: boolean;
}

export const ISLE_K = 3; // 一格 = 3px（和渲染层一致）
const px = (cells: number) => cells * ISLE_K;

/* ---------- 场景模板（照素材演示第 09–12 块的手工锚点，不程序铺点） ---------- */
/** 场景尺寸：演示的世界块约 1020×540，右上小岛、右下沙洲、浮云都在这个画布内 */
const SCENE_W = 1020;
const SCENE_H = 540;
/** 大岛：格子 124×56，放 (30, 80)，占场景左上约五分之二 */
const MAIN_ISLE = { w: 124, h: 56, x: 30, y: 80 };
/** 主线锚点池（照演示的构图，从左下浅水的起点蜿蜒上岛，多的点溢到海上） */
const MAIN_POOL: [number, number][] = [
  [110, 300], // a 起点：大岛左下方的浅水里
  [200, 250], // b 大岛下坡
  [290, 210], // c 岛中部（演示里的「下一关」）
  [200, 160], // 岛上方（演示里选学星星的位置，主线多时让给它）
  [360, 110], // 岛顶右
  [420, 250], // 大岛右缘外（演示的 e）
  [290, 330], // 大岛下方海上（演示的 f）
  [540, 330], // 右下海上（节点多时的溢出位）
];
/** 选学星星相对挂点的候选偏移：先上、再斜上、再下 */
const STAR_DIRS: [number, number][] = [
  [0, -84],
  [96, -40],
  [-96, -40],
  [0, 84],
  [110, 40],
  [-110, 40],
];
/** 场景拉高时多出来的主线：排在宝箱沙洲下方，每排 4 个，每排垫一座浅滩 */
const EXTRA_PER_ROW = 4;
const EXTRA_X0 = 150;
const EXTRA_DX = 170;
const EXTRA_Y0 = 560;
const EXTRA_DY = 110;
/** 海上小岛（城堡 / Boss / 模块通关）和它上面的节点 */
const BOSS_ISLE = { w: 40, h: 18, x: 560, y: 40 };
const BOSS_NODE = { x: 640, y: 120 };
/** 宝箱沙洲和宝箱节点 */
const SAND_ISLE = { w: 22, h: 9, x: 400, y: 400 };
const CHEST_NODE = { x: 445, y: 402 };
/** 场景里的浮云（宽高是格子，seed 加世界种子）：照演示摆在右半边海上 */
const AMBIENT_CLOUDS: { w: number; h: number; x: number; y: number; seed: number }[] = [
  { w: 70, h: 26, x: 500, y: 300, seed: 5 },
  { w: 60, h: 24, x: 720, y: 180, seed: 9 },
  { w: 84, h: 30, x: 640, y: 380, seed: 3 },
  { w: 50, h: 20, x: 780, y: 30, seed: 8 },
];

/**
 * 各地貌的装饰摆位（照演示第 09–13 块的手工清单，秋枫 / 樱花 / 月夜按同一构图补齐）。
 * islet: true 的只画在有小岛的场景（灯塔立在 Boss 小岛旁）。
 */
const DECOR_SPOTS: Record<string, { name: string; x: number; y: number; k?: number; map?: Record<string, string>; islet?: boolean }[]> = {
  tropic: [
    { name: "palm", x: 80, y: 110 },
    { name: "palm", x: 120, y: 128 },
    { name: "palm", x: 336, y: 290 },
    { name: "rock", x: 360, y: 140 },
    { name: "lighthouse", x: 612, y: 4, islet: true },
    { name: "coral", x: 470, y: 440 },
    { name: "kelp", x: 30, y: 420 },
    { name: "whirl", x: 300, y: 455 },
    { name: "fish", x: 560, y: 300 },
    { name: "gull", x: 470, y: 90 },
    { name: "buoy", x: 486, y: 186 },
  ],
  ice: [
    { name: "pine", x: 760, y: 96 },
    { name: "pine", x: 792, y: 118 },
    { name: "pine", x: 1000, y: 120 },
    { name: "igloo", x: 880, y: 300 },
    { name: "iceberg", x: 560, y: 430 },
    { name: "iceberg", x: 120, y: 300 },
    { name: "crystal", x: 520, y: 140 },
    { name: "fish", x: 330, y: 300 },
    { name: "pine", x: 410, y: 30 },
    { name: "iceberg", x: 260, y: 470 },
  ],
  lava: [
    { name: "volcano", x: 150, y: 70, k: 5 },
    { name: "gear", x: 70, y: 230 },
    { name: "gear", x: 340, y: 150 },
    { name: "crystal", x: 120, y: 140 },
    { name: "crystal", x: 360, y: 290 },
    { name: "rock", x: 470, y: 440 },
    { name: "gear", x: 610, y: 30 },
  ],
  dune: [
    { name: "arch", x: 850, y: 100, k: 4 },
    { name: "column", x: 790, y: 130 },
    { name: "column", x: 990, y: 150 },
    { name: "cactus", x: 1010, y: 240 },
    { name: "dune", x: 760, y: 270 },
    { name: "cactus", x: 430, y: 40 },
    { name: "palm", x: 640, y: 380 },
    { name: "dune", x: 120, y: 470 },
    { name: "dune", x: 300, y: 330 },
    { name: "gull", x: 330, y: 120 },
  ],
  autumn: [
    { name: "maple", x: 70, y: 100 },
    { name: "maple", x: 300, y: 90 },
    { name: "mushroom", x: 180, y: 160 },
    { name: "campfire", x: 320, y: 110 },
    { name: "tent", x: 90, y: 140 },
    { name: "gull", x: 520, y: 90 },
    { name: "fish", x: 620, y: 320 },
    { name: "buoy", x: 700, y: 220 },
  ],
  sakura: [
    { name: "maple", x: 70, y: 100, map: { O: "c", t: "w", R: "C" } },
    { name: "maple", x: 300, y: 90, map: { O: "c", t: "w", R: "C" } },
    { name: "lantern", x: 180, y: 130 },
    { name: "house", x: 110, y: 150 },
    { name: "shell", x: 500, y: 430 },
    { name: "gull", x: 520, y: 90 },
    { name: "fish", x: 620, y: 320 },
  ],
  night: [
    { name: "moon", x: 880, y: 30 },
    { name: "sparkle", x: 600, y: 60 },
    { name: "sparkle", x: 760, y: 110 },
    { name: "lantern", x: 160, y: 130 },
    { name: "tent", x: 240, y: 150 },
    { name: "maple", x: 70, y: 100, map: { O: "Q", t: "G", R: "P" } },
    { name: "buoy", x: 620, y: 300 },
  ],
};

/** 把场景像素点吸附到某座岛最近的陆地上（逐环搜索，顺序确定） */
function snapToLand(land: boolean[][], ox: number, oy: number, x: number, y: number, maxR = 14): { x: number; y: number } | null {
  const cx = Math.round((x - ox) / ISLE_K);
  const cy = Math.round((y - oy) / ISLE_K);
  const inLand = (gx: number, gy: number) => !!land[gy]?.[gx];
  if (inLand(cx, cy)) return { x: ox + cx * ISLE_K, y: oy + cy * ISLE_K };
  for (let r = 1; r <= maxR; r++)
    for (let dy = -r; dy <= r; dy++)
      for (let dx = -r; dx <= r; dx++) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
        if (inLand(cx + dx, cy + dy)) return { x: ox + (cx + dx) * ISLE_K, y: oy + (cy + dy) * ISLE_K };
      }
  return null;
}

/** 主线关卡之间的最小间距：按钮约 60px 宽，再留一截路露出来 */
const NODE_GAP = 80;
const dist = (a: { x: number; y: number }, b: { x: number; y: number }) => Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y));
const free = (p: { x: number; y: number }, placed: { x: number; y: number }[], space: number) => placed.every((q) => dist(p, q) >= space);

/**
 * 一座岛的场景布局，照素材演示第 09–12 块的手工模板（不程序铺点）：
 *   起点（第一个主线关卡）在大岛左下方的浅水里 → 主线 b、c 爬上大岛，沿主脊蜿蜒；
 *   选学（星星）从所属模块最后一个主线点分叉；城堡 / Boss 在右上小岛，从主线里
 *   最靠右的点走海路上去；宝箱在右下沙洲，从最低的支线走海路过去。
 *   装饰、浮云按演示的手工清单摆；隔岛镜像（seed 奇偶），同一门课每次一样。
 */
export function placeScene(items: AdvItem[], seed: number, biome: string, nextId?: string, opts: { chest?: boolean; mirror?: boolean } = {}): SceneLayout {
  const R = rng(seed * 31 + 7);
  const main = items.filter((it) => !it.optional && !isBigKind(it.kind));
  const bigs = items.filter((it) => !it.optional && isBigKind(it.kind));
  const stars = items.filter((it) => it.optional && it.kind !== "chest");
  void R;

  const mainIsle: SceneIsle = { ...MAIN_ISLE, seed: (seed % 997) + 1, kind: "main" };
  const land = islandData(mainIsle.w, mainIsle.h, mainIsle.seed, biome).land;
  const isles: SceneIsle[] = [mainIsle];

  // 主线锚点：演示锚点池，不够用时往右下海上顺延
  // 每个锚点吸附到大岛最近的陆地上（岛形随 seed 变，模板点可能落在海里），吸附后会挤就保留模板点
  const anchors: { x: number; y: number }[] = [];
  main.forEach((_, i) => {
    if (i >= MAIN_POOL.length) {
      // 场景拉高：锚点池用完后，多出的主线排到大岛下方新的一排浅滩上（每排 4 个），不再压到宝箱沙洲上
      const j = i - MAIN_POOL.length;
      anchors.push({ x: EXTRA_X0 + EXTRA_DX * (j % EXTRA_PER_ROW), y: EXTRA_Y0 + EXTRA_DY * Math.floor(j / EXTRA_PER_ROW) });
      return;
    }
    const p = MAIN_POOL[i]!;
    const t = { x: p[0], y: p[1] };
    const cands: ({ x: number; y: number } | null)[] = [snapToLand(land, mainIsle.x, mainIsle.y, t.x, t.y, 30)];
    for (const [dx, dy] of [[50, 0], [-50, 0], [0, -50], [0, 50], [60, -40], [-60, -40], [60, 40], [-60, 40]] as const) cands.push(snapToLand(land, mainIsle.x, mainIsle.y, t.x + dx, t.y + dy, 20));
    anchors.push(cands.find((c): c is { x: number; y: number } => !!c && free(c, anchors, NODE_GAP)) ?? (free(t, anchors, NODE_GAP) ? t : { x: t.x + 70, y: t.y + 40 }));
  });
  if (!anchors.length) anchors.push({ x: MAIN_POOL[1]![0], y: MAIN_POOL[1]![1] });
  const extra = Math.max(0, main.length - MAIN_POOL.length);
  const extraRows = Math.ceil(extra / EXTRA_PER_ROW);
  for (let r = 0; r < extraRows; r++) {
    const n = Math.min(EXTRA_PER_ROW, extra - r * EXTRA_PER_ROW);
    const wpx = EXTRA_DX * (n - 1) + 150;
    isles.push({ w: Math.round(wpx / ISLE_K) - 6, h: 16, x: EXTRA_X0 - 75, y: EXTRA_Y0 + EXTRA_DY * r - 30, seed: (seed % 983) + 11 + r, kind: "shoal" });
  }
  const sceneH = SCENE_H + EXTRA_DY * extraRows;

  const nodes: PlacedNode[] = [];
  const placed = [...anchors];
  const roads: { pts: [number, number][]; lit: boolean }[] = [];
  const lpath = (a: { x: number; y: number }, b: { x: number; y: number }): [number, number][] => [
    [a.x, a.y],
    [b.x, a.y],
    [b.x, b.y],
  ];
  const vpath = (a: { x: number; y: number }, b: { x: number; y: number }): [number, number][] => [
    [a.x, a.y],
    [a.x, b.y],
    [b.x, b.y],
  ];

  main.forEach((it, i) => nodes.push({ item: it, x: anchors[i]!.x, y: anchors[i]!.y, role: "main" }));
  const nextIdx = nextId ? main.findIndex((it) => it.id === nextId) : -1;
  for (let i = 1; i < anchors.length; i++) roads.push({ pts: lpath(anchors[i - 1]!, anchors[i]!), lit: nextIdx < 0 ? true : i <= nextIdx });

  // 选学（星星）：从所属模块最后一个主线点分叉，先往岛上空处走
  const lastMainOf = (moduleIdx: number) => {
    for (let i = main.length - 1; i >= 0; i--) if (main[i]!.moduleIdx === moduleIdx) return anchors[i]!;
    return anchors[anchors.length - 1] ?? anchors[0]!;
  };
  for (const star of stars) {
    const parent = lastMainOf(star.moduleIdx);
    let spot: { x: number; y: number } | null = null;
    for (const [dx, dy] of STAR_DIRS) {
      const cand = { x: parent.x + dx, y: parent.y + dy };
      const s = snapToLand(land, mainIsle.x, mainIsle.y, cand.x, cand.y, 14) ?? cand;
      if (free(s, placed, 56)) {
        spot = s;
        break;
      }
    }
    if (!spot) spot = { x: parent.x + 96, y: parent.y - 96 }; // 岛上放不下就挂海上（演示的 e/f 也在海里）
    nodes.push({ item: star, x: spot.x, y: spot.y, role: "branch", parent });
    placed.push(spot);
    roads.push({ pts: lpath(parent, spot), lit: star.state === "done" });
  }

  // 城堡 / Boss：右上小岛，从主线最靠右的点走海路（先竖后横，照演示 e→g）
  if (bigs.length) {
    isles.push({ ...BOSS_ISLE, seed: (seed % 991) + 3, kind: "boss" });
    const from = [...anchors].sort((a, b) => b.x - a.x)[0]!;
    let prev = from;
    bigs.forEach((it, i) => {
      const p = { x: BOSS_NODE.x, y: BOSS_NODE.y + i * 70 };
      nodes.push({ item: it, x: p.x, y: p.y, role: "big", parent: prev });
      placed.push(p);
      roads.push({ pts: i === 0 ? vpath(prev, p) : lpath(prev, p), lit: it.state === "done" || nextIdx < 0 });
      prev = p;
    });
  }

  // 宝箱：右下沙洲，从最低的支线走海路过去；刷题线（chest: false）不放
  if (opts.chest !== false && stars.length) {
    isles.push({ ...SAND_ISLE, seed: 4, kind: "sand" });
    const parent = [...nodes.filter((n) => n.role === "branch")].sort((a, b) => b.y - a.y)[0]!;
    const opened = stars.every((s) => s.state === "done");
    nodes.push({
      item: { id: `chest:${seed}`, title: "宝箱", kind: "chest", optional: true, state: opened ? "done" : "locked", href: "", sub: "完成本岛的选学关卡后打开", moduleIdx: stars[0]!.moduleIdx },
      x: CHEST_NODE.x,
      y: CHEST_NODE.y,
      role: "chest",
      parent: { x: parent.x, y: parent.y },
    });
    roads.push({ pts: lpath(parent, CHEST_NODE), lit: opened });
  }

  // 装饰：按地貌的手工清单（有小岛才画灯塔这类立在岛旁的）
  const hasIslet = isles.length > 1;
  const decor = (DECOR_SPOTS[biome] ?? DECOR_SPOTS.tropic!)
    .filter((d) => !d.islet || hasIslet)
    .map((d) => ({ name: d.name, x: d.x, y: d.y, k: d.k, map: d.map }));

  // 浮云：演示的 4 朵；压到节点上就往右挪
  const ambient = AMBIENT_CLOUDS.map((c) => {
    let x = c.x;
    while (placed.some((p) => Math.abs(p.x - (x + c.w * 1.5)) < 120 && Math.abs(p.y - c.y) < 90)) x += 150;
    return { ...c, x, seed: c.seed + seed };
  });

  // 隔岛镜像（seed 奇偶），同一门课固定
  const mirror = opts.mirror ?? (seed & 1) === 1;
  const decorCells = (name: string) => Math.max(...(DECOR_SPRITES[name] ?? ICONS[name] ?? [""]).map((r) => r.length));
  const decorW = (d: { name: string; k?: number }) => decorCells(d.name) * (d.k ?? 2);
  const flipAll = () => {
    for (const n of nodes) n.x = SCENE_W - n.x;
    for (const r of roads) for (const p of r.pts) p[0] = SCENE_W - p[0];
    for (const s of isles) s.x = SCENE_W - s.x - px(s.w + 6);
    for (const d of decor) d.x = SCENE_W - d.x - decorW(d);
    for (const c of ambient) c.x = SCENE_W - c.x - c.w * ISLE_K;
  };
  if (mirror) flipAll();

  return { w: SCENE_W, h: sceneH, isles, nodes, roads, decor, ambient, mirror };
}

/* ---------- 三、海域摆位 ---------- */

export interface WorldSpot {
  index: number;
  /** 场景块左上角（像素） */
  x: number;
  y: number;
  /** 场景的实际宽高（像素） */
  w: number;
  h: number;
  /** 下一座岛的航线：从这座岛的哪个点到哪座岛的哪个点 */
  sail: { from: [number, number]; to: [number, number] } | null;
}
export const SEA_GAP_Y = 130;

/** 场景宽约 940px，海域里从上往下排；航线从一座岛的右缘接到下一座的左缘 */
export interface Rect {
  x: number;
  y: number;
  w: number;
  h: number;
}
/** 场景里实际占地方的东西（岛、节点和标签、横幅、浮云），海域摆位时拿来防碰撞 */
export function sceneRects(l: SceneLayout): Rect[] {
  const r: Rect[] = l.isles.map((s) => ({ x: s.x, y: s.y, w: px(s.w + 6), h: px(s.h + 7) }));
  for (const n of l.nodes) r.push({ x: n.x - 40, y: n.y - 40, w: 80, h: 96 });
  r.push({ x: l.mirror ? l.w - 460 : 0, y: 0, w: 460, h: 64 });
  return r;
}
/** 浮云不参与防碰撞（会飘）；摆好以后，压到相邻场景内容上的浮云去掉 */
export function ambientKeep(layouts: SceneLayout[], spots: WorldSpot[]): boolean[][] {
  return layouts.map((l, i) =>
    l.ambient.map((c) => {
      const me = { x: c.x + spots[i]!.x, y: c.y + spots[i]!.y, w: c.w * ISLE_K, h: c.h * ISLE_K };
      return [i - 1, i + 1].every((j) => !layouts[j] || !sceneRects(layouts[j]!).some((r) => hit(me, { ...r, x: r.x + spots[j]!.x, y: r.y + spots[j]!.y }, 10)));
    }),
  );
}
/** 一座岛的出口（城堡 / Boss，没有就取主线最后一点）和入口（起点），航线接这两点 */
export function sceneDoors(l: SceneLayout): { entry: [number, number]; exit: [number, number] } {
  const mains = l.nodes.filter((n) => n.role === "main");
  const big = l.nodes.filter((n) => n.role === "big").pop();
  const first = mains[0] ?? l.nodes[0];
  const last = big ?? mains[mains.length - 1] ?? first;
  return { entry: [first?.x ?? 0, first?.y ?? 0], exit: [last?.x ?? 0, last?.y ?? 0] };
}
const hit = (a: Rect, b: Rect, m: number) => a.x < b.x + b.w + m && b.x < a.x + a.w + m && a.y < b.y + b.h + m && b.y < a.y + a.h + m;

export function worldLayout(sceneSizes: { w: number; h: number; rects?: Rect[]; doors?: { entry: [number, number]; exit: [number, number] } }[]): { spots: WorldSpot[]; W: number; H: number } {
  const spots: WorldSpot[] = [];
  if (!sceneSizes.length) return { spots, W: 0, H: 0 };
  let y = 20;
  if (sceneSizes.every((s) => s.rects)) {
    // 交错咬合：每座岛从「紧挨上一座」开始往下找，直到和前两座的内容都不相碰（留 36px 海面）
    sceneSizes.forEach((s, i) => {
      let yy = 20;
      if (i > 0) {
        const prev = spots.slice(Math.max(0, i - 2));
        yy = spots[i - 1]!.y + 60;
        const clash = (cy: number) =>
          prev.some((p) => sceneSizes[p.index]!.rects!.some((a) => s.rects!.some((b) => hit({ ...a, x: a.x + p.x, y: a.y + p.y }, { ...b, x: b.x + 20, y: b.y + cy }, 36))));
        while (clash(yy)) yy += 10;
      }
      spots.push({ index: i, x: 20, y: yy, w: s.w, h: s.h, sail: null });
    });
    const W = Math.max(...spots.map((s) => s.x + s.w)) + 20;
    const H = Math.max(...spots.map((s) => s.y + s.h)) + 20;
    for (let i = 0; i + 1 < spots.length; i++) {
      const a = spots[i]!;
      const b = spots[i + 1]!;
      const da = sceneSizes[i]!.doors;
      const db = sceneSizes[i + 1]!.doors;
      spots[i].sail = da && db ? { from: [a.x + da.exit[0], a.y + da.exit[1]], to: [b.x + db.entry[0], b.y + db.entry[1]] } : { from: [a.x + a.w - 20, a.y + a.h * 0.3], to: [b.x + 30, b.y + b.h * 0.45] };
    }
    return { spots, W, H };
  }
  const SWAY = [20, 300, 140, 380];
  sceneSizes.forEach((s, i) => {
    spots.push({ index: i, x: SWAY[i % SWAY.length]!, y, w: s.w, h: s.h, sail: null });
    y += s.h + SEA_GAP_Y;
  });
  const W = Math.max(...spots.map((s) => s.x + s.w)) + 20;
  const H = y - SEA_GAP_Y + 20;
  for (let i = 0; i + 1 < spots.length; i++) {
    const a = spots[i]!;
    const b = spots[i + 1]!;
    // 从这座岛的右缘出发，海路拐个直角，落到下一座岛的左缘（起点方向）
    spots[i].sail = { from: [a.x + a.w - 20, a.y + a.h * 0.3], to: [b.x + 30, b.y + b.h * 0.45] };
  }
  return { spots, W, H };
}

/* ---------- 四、战争迷雾 ---------- */

export type FogState = "passed" | "current" | "silhouette" | "clouds";

/**
 * 已通过的岛全亮；当前岛（第一个还有没完成的必做关卡）可玩；下一座只露轮廓；
 * 其余盖云。全部完成后最后一座是 current。
 */
export function revealPlan(islandDone: boolean[], currentIsland: number): FogState[] {
  return islandDone.map((_, i) => {
    if (i < currentIsland) return "passed";
    if (i === currentIsland) return "current";
    if (i === currentIsland + 1) return "silhouette";
    return "clouds";
  });
}
