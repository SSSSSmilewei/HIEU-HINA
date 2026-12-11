/**
 * 程序生成：岛屿（seed 决定形状）、关卡节点按钮、迷雾云、像素路、海面贴图、像素字（标题 / 横幅）。
 * 全部纯函数；生成结果缓存，同一座岛 / 一朵云不重复计算。
 * 岛屿形状照 sprites.js 的演示算法：几个椭圆 blob 联合 + 滩涂、崖壁、草丛、浪花。
 */
import { BIOME, DARK, LITE, PAL, TONE, TITLE, type Biome } from "./palette";
import { empty, gridToSVG, N8, spriteGrid, type ColorMap, type Grid } from "./sprites";

/** 确定性随机（mulberry32） */
export function rng(seed: number): () => number {
  let t = seed >>> 0;
  return () => {
    t += 0x6d2b79f5;
    let r = Math.imul(t ^ (t >>> 15), 1 | t);
    r ^= r + Math.imul(r ^ (r >>> 7), 61 | r);
    return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
  };
}

export function hashSeed(s: string): number {
  let h = 2166136261;
  for (const c of s) {
    h ^= c.charCodeAt(0);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

/* ---------- 关卡节点：多邻国式的圆形大按钮（下沿厚度、地面投影、顶面高光弧），里面放图标 ---------- */
export type NodeState = "done" | "next" | "open" | "locked";
const NODE: Record<NodeState, { top: string; lip: string; ring: string; gloss: string }> = {
  done: { top: "m", lip: "l", ring: "o", gloss: "p" },
  next: { top: "y", lip: "Z", ring: "o", gloss: "w" },
  open: { top: "w", lip: "h", ring: "o", gloss: "w" },
  locked: { top: "p", lip: "x", ring: "X", gloss: "w" },
};

/** 换一种按钮面色（算法群岛的闯关路线：通关是翠绿、Boss 是紫金）；不给时按 state 取色 */
export interface NodeFace {
  top: string;
  lip: string;
  ring: string;
  gloss: string;
}
export const NODE_FACE: Record<string, NodeFace> = {
  won: { top: "G", lip: "g", ring: "o", gloss: "j" },
  boss: { top: "3", lip: "2", ring: "o", gloss: "4" },
};

const nodeCache = new Map<string, string>();

export function node(ic: string, state: NodeState, k = 2, size = 26, map?: ColorMap, face?: NodeFace): string {
  const key = `${ic}|${state}|${k}|${size}|${map ? Object.entries(map).map(([a, b]) => a + ">" + b).join(",") : ""}|${face ? Object.values(face).join("") : ""}`;
  const hit = nodeCache.get(key);
  if (hit) return hit;
  const S = face ?? NODE[state];
  const R = size / 2;
  const lip = 3;
  const W = size + 4;
  const H = size + lip + 5;
  const g = empty(W, H);
  const cx = W / 2 - 0.5;
  const inDisc = (x: number, y: number, cy: number, r = R) => (x - cx) ** 2 + ((y - cy) * 1.08) ** 2 <= r * r;
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++) {
      if ((x - cx) ** 2 / (R + 1) ** 2 + (y - (R + lip + 2)) ** 2 / 9 <= 1) g[y]![x] = "z";
      if (inDisc(x, y, R + lip)) g[y]![x] = S.lip;
      if (inDisc(x, y, R)) g[y]![x] = S.top;
    }
  const solid = g.map((r) => r.map((c) => !!c && c !== "z"));
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++)
      if (solid[y]![x] && N8.slice(0, 4).some(([dx, dy]) => !solid[y + dy]?.[x + dx])) g[y]![x] = S.ring;
  // 顶面：左上一道高光弧，右下一道暗边
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++)
      if (g[y]![x] === S.top && !inDisc(x - 2, y - 2, R) && inDisc(x + 1, y + 1, R)) g[y]![x] = S.gloss;
  // 顶面和下沿之间一道分界线，硬币的厚度才清楚
  for (let y = 1; y < H; y++)
    for (let x = 0; x < W; x++) if (g[y]![x] === S.lip && inDisc(x, y - 1, R) && g[y - 1]![x] !== S.ring) g[y]![x] = S.ring;
  // 下沿：竖条纹，像硬币侧面（照演示：查 DARK 表，查不到用描边色）
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++) if (g[y]![x] === S.lip && x % 4 === 1 && !inDisc(x, y, R + 1)) g[y]![x] = DARK[S.lip] ?? "o";
  // 图标居中盖进去（锁住时换成锁）
  const src = spriteGrid(state === "locked" ? "lock" : ic);
  if (map) for (const row of src) for (let i = 0; i < row.length; i++) row[i] = (row[i] && map[row[i]!]) || row[i];
  const iw = Math.max(0, ...src.map((r) => r.length));
  const ih = src.length;
  put(g, src, Math.round(W / 2 - iw / 2), Math.round(R + 1 - ih / 2));
  const svg = gridToSVG(g, k);
  nodeCache.set(key, svg);
  return svg;
}

/** 把一个颜色网格盖到另一个颜色网格上（出界忽略） */
function put(grid: Grid, src: Grid, ox: number, oy: number): void {
  src.forEach((r, y) =>
    r.forEach((c, x) => {
      if (c && grid[oy + y] && ox + x >= 0 && ox + x < grid[0]!.length) grid[oy + y]![ox + x] = c;
    }),
  );
}

/* ---------- 岛屿 ---------- */
export interface IslandGen {
  /** 画完的岛（含滩涂、崖壁、浪花），宽高为格子数 */
  grid: Grid;
  /** 陆地掩码（不含浪花）；关卡只能放在陆地上 */
  land: boolean[][];
  w: number;
  h: number;
}
const islandCache = new Map<string, IslandGen>();

/**
 * 给一块陆地掩码上色（滩涂、浪花线、外圈、内地、高台、草丛、崖壁、描边、外围浪花）。
 * 从 islandData 原样搬出来，算法群岛的盘山大岛（landSVG）也用它，两边一个画法。
 */
export function paintLand(L: boolean[][], W: number, H: number, B: Biome, R: () => number): Grid {
  const g = empty(W, H);
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++)
      if (L[y]![x])
        for (let d = 1; d <= 3; d++)
          if (y + d < H && !L[y + d]![x]) g[y + d]![x] = d === 1 ? B.cliff[0] : d === 3 ? B.cliff[1] : x % 3 === 0 ? B.cliff[1] : B.cliff[0];
  const dist = (x: number, y: number, max: number) => {
    for (let r = 1; r <= max; r++)
      for (let dy = -r; dy <= r; dy++)
        for (let dx = -r; dx <= r; dx++) if (!L[y + dy]?.[x + dx]) return r;
    return max + 1;
  };
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++)
      if (L[y]![x]) {
        const d = dist(x, y, 6);
        g[y]![x] = d <= 2 ? (d === 1 && !L[y - 1]?.[x] ? B.hi : B.edge) : d === 3 ? B.ring : d >= 6 ? B.top : B.inner;
      }
  if (B.tuft)
    for (let y = 1; y < H - 1; y++)
      for (let x = 1; x < W - 2; x++)
        if ((g[y]![x] === B.inner || g[y]![x] === B.top) && R() < (B.tp || 0.035)) {
          g[y]![x] = B.tuft[0];
          g[y]![x + 1] = B.tuft[1];
          g[y - 1]![x] = B.tuft[0];
        }
  const solid = g.map((r) => r.map(Boolean));
  const out = empty(W, H);
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++)
      if (solid[y]![x]) out[y]![x] = N8.slice(0, 4).some(([dx, dy]) => !solid[y + dy]?.[x + dx]) ? B.line : g[y]![x];
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++)
      if (!solid[y]![x]) {
        const near1 = N8.slice(0, 4).some(([dx, dy]) => solid[y + dy]?.[x + dx]);
        const near2 = N8.some(([dx, dy]) => solid[y + dy * 2]?.[x + dx * 2] || solid[y + dy]?.[x + dx]);
        if (near1) out[y]![x] = (x + y * 2) % 5 ? "w" : "q";
        else if (near2) out[y]![x] = "q";
      }
  return out;
}

export function islandData(w: number, h: number, seed: number, biome: string): IslandGen {
  const key = `${w}|${h}|${seed}|${biome}`;
  const hit = islandCache.get(key);
  if (hit) return hit;
  const B = BIOME[biome] ?? BIOME.tropic!;
  const R = rng(seed);
  const H = h + 7;
  const W = w + 6;
  const blobs: [number, number, number, number][] = [[W / 2, h / 2 + 2, w / 2 - 2, h / 2 - 2]];
  // 四个凸起：位置和大小照演示抽随机数（顺序不变），再整个挪进格子里——演示原式最右能画到 3+1.1w，
  // 超出 w+6 宽的格子，约四成的岛右边被切成一刀直边。左右留 4 格描边，下面留 6 格给崖壁和描边
  for (let i = 0; i < 4; i++) {
    const bx = 3 + w * (0.2 + 0.6 * R());
    const by = 3 + h * (0.25 + 0.5 * R());
    const rx = Math.min(w * (0.15 + 0.15 * R()), (W - 8) / 2);
    const ry = Math.min(h * (0.18 + 0.15 * R()), (H - 10) / 2);
    blobs.push([Math.min(Math.max(bx, 4 + rx), W - 4 - rx), Math.min(Math.max(by, 3 + ry), H - 6 - ry), rx, ry]);
  }
  const land = (x: number, y: number) => blobs.some(([bx, by, rx, ry]) => ((x - bx) / rx) ** 2 + ((y - by) / ry) ** 2 <= 1);
  const L = Array.from({ length: H }, (_, y) => Array.from({ length: W }, (_, x) => land(x, y)));
  const out = paintLand(L, W, H, B, R);
  const data: IslandGen = { grid: out, land: L, w: W, h: H };
  islandCache.set(key, data);
  return data;
}

const islandSvgCache = new Map<string, string>();
export function island(w: number, h: number, seed: number, biome: string, k = 3, map?: ColorMap): string {
  const key = `${w}|${h}|${seed}|${biome}|${k}|${map ? Object.entries(map).map(([a, b]) => a + ">" + b).join(",") : ""}`;
  const hit = islandSvgCache.get(key);
  if (hit) return hit;
  const d = islandData(w, h, seed, biome);
  const grid = map ? d.grid.map((r) => r.map((c) => (c && map[c]) || c)) : d.grid;
  const svg = gridToSVG(grid, k);
  islandSvgCache.set(key, svg);
  return svg;
}

/* ---------- 云（战争迷雾）：扁椭圆托底 + 大小圆鼓包，上亮下暗，外圈散点 ---------- */
const cloudCache = new Map<string, string>();
export function cloud(w: number, h: number, seed: number, tone: string, k = 3): string {
  const key = `${w}|${h}|${seed}|${tone}|${k}`;
  const hit = cloudCache.get(key);
  if (hit) return hit;
  const T = TONE[tone] ?? TONE.day!;
  const R = rng(seed);
  const base = h - 2;
  const n = Math.max(3, Math.round(w / 14));
  const bumps: [number, number, number][] = [];
  for (let i = 0; i < n; i++) {
    const t = n === 1 ? 0.5 : 0.12 + 0.76 * (i / (n - 1));
    const mid = 1 - Math.abs(t - 0.5) * 2;
    const r = h * (0.26 + 0.26 * mid + 0.06 * R()) * (i % 2 ? 0.72 : 1);
    bumps.push([w * t + (R() - 0.5) * 3, base - h * 0.34 - r * 0.25, r]);
  }
  const inC = (x: number, y: number) =>
    y <= base &&
    (((x - w / 2) / (w / 2 - 1)) ** 2 + ((y - (base - h * 0.16)) / (h * 0.18)) ** 2 <= 1 || bumps.some(([cx, cy, r]) => (x - cx) ** 2 + (y - cy) ** 2 <= r * r));
  const g = empty(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (inC(x, y)) g[y]![x] = !inC(x, y + 2) ? T[2]! : !inC(x, y + 4) ? T[1]! : T[0]!;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (g[y]![x] && N8.slice(0, 4).some(([dx, dy]) => !g[y + dy]?.[x + dx])) g[y]![x] = T[3]!;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++)
      if (!g[y]![x] && (x + y) % 2 === 0 && N8.some(([dx, dy]) => !!g[y + dy]?.[x + dx])) g[y]![x] = T[4]!;
  const svg = gridToSVG(g, k);
  cloudCache.set(key, svg);
  return svg;
}

/* ---------- 路：像素虚线（亮的 = 走得通，淡的 = 还没开），按格子走，拐角是直角 ---------- */
const roadCache = new Map<string, string>();
/** 没走到的路：2×2 的浅白 + 灰底小方块（演示原来是 1 格淡蓝，草地上几乎看不见） */
export function road(pts: [number, number][], w: number, h: number, lit: boolean, k = 3): string {
  const key = `${JSON.stringify(pts)}|${w}|${h}|${lit}|${k}`;
  const hit = roadCache.get(key);
  if (hit) return hit;
  const g = empty(w, h);
  let step = 0;
  for (let i = 1; i < pts.length; i++) {
    let [x0, y0] = pts[i - 1]!;
    const [x1, y1] = pts[i]!;
    const dx = Math.abs(x1 - x0);
    const dy = -Math.abs(y1 - y0);
    const sx = x0 < x1 ? 1 : -1;
    const sy = y0 < y1 ? 1 : -1;
    let e = dx + dy;
    for (;;) {
      if (step++ % 6 < 4)
        for (const [ax, ay, c] of (lit ? [[1, 1, "Z"], [0, 1, "Z"], [1, 0, "Y"], [0, 0, "y"]] : [[0, 0, "w"], [1, 0, "w"], [0, 1, "x"], [1, 1, "x"]]) as [number, number, string][])
          if (g[y0 + ay] && x0 + ax >= 0 && x0 + ax < w) {
            const cell = g[y0 + ay]![x0 + ax];
            g[y0 + ay]![x0 + ax] = cell === "y" ? "y" : c;
          }
      if (x0 === x1 && y0 === y1) break;
      const e2 = 2 * e;
      if (e2 >= dy) {
        e += dy;
        x0 += sx;
      }
      if (e2 <= dx) {
        e += dx;
        y0 += sy;
      }
    }
  }
  // 墨线描边：每段虚线外面包一圈深色，草地、冰面、沙地、熔岩上都看得清
  const ink = g.map((r) => r.slice());
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++)
      if (!g[y]?.[x] && N8.slice(0, 4).some(([dx, dy]) => g[y + dy]?.[x + dx])) ink[y]![x] = "n";
  const svg = gridToSVG(ink, k);
  roadCache.set(key, svg);
  return svg;
}

/* ---------- 航线：海域里岛与岛之间的虚线（只在路径上画格子，不铺整张网格） ---------- */
const sailCache = new Map<string, string>();
export function sail(from: [number, number], to: [number, number], lit: boolean, w: number, h: number, k = 3): string {
  const a: [number, number] = [Math.round(from[0] / k), Math.round(from[1] / k)];
  const b: [number, number] = [Math.round(to[0] / k), Math.round(to[1] / k)];
  const key = `${a[0]},${a[1]},${b[0]},${b[1]},${lit},${w},${h},${k}`;
  const hit = sailCache.get(key);
  if (hit) return hit;
  // 先横后竖的直角路径（和岛上的路一个走法）
  const mid: [number, number] = [b[0], a[1]];
  let out = "";
  let step = 0;
  const cells: [number, number][] = [];
  const seg = (p0: [number, number], p1: [number, number]) => {
    let [x0, y0] = p0;
    const [x1, y1] = p1;
    const dx = Math.abs(x1 - x0);
    const dy = -Math.abs(y1 - y0);
    const sx = x0 < x1 ? 1 : -1;
    const sy = y0 < y1 ? 1 : -1;
    let e = dx + dy;
    for (;;) {
      if (step++ % 6 < 4) cells.push([x0, y0]);
      if (x0 === x1 && y0 === y1) break;
      const e2 = 2 * e;
      if (e2 >= dy) {
        e += dy;
        x0 += sx;
      }
      if (e2 <= dx) {
        e += dx;
        y0 += sy;
      }
    }
  };
  seg(a, mid);
  seg(mid, b);
  // 2×2 一格、外面一圈墨线：先铺描边，再铺颜色（亮的航线是黄，没亮的是白）
  for (const [x, y] of cells) out += `<rect x="${x - 1}" y="${y - 1}" width="4" height="4" fill="${PAL.n}"/>`;
  for (const [x, y] of cells) out += `<rect x="${x}" y="${y}" width="2" height="2" fill="${PAL[lit ? "y" : "p"]}"/>`;
  const svg = `<svg class="px adv-sail${lit ? " is-lit" : ""}" width="${w}" height="${h}" viewBox="0 0 ${Math.ceil(w / k)} ${Math.ceil(h / k)}" shape-rendering="crispEdges" aria-hidden="true" style="overflow:visible">${out}</svg>`;
  sailCache.set(key, svg);
  return svg;
}

/* ---------- 海面贴图：当背景平铺（data: URL） ---------- */
const seaCache = new Map<string, string>();
export function seaTile(k: number, mark: string): string {
  const key = `${k}|${mark}`;
  const hit = seaCache.get(key);
  if (hit) return hit;
  const g = empty(32, 32);
  const marks: [number, number, number][] = [
    [3, 4, 4],
    [18, 9, 3],
    [8, 19, 5],
    [24, 25, 4],
    [13, 29, 2],
    [27, 15, 2],
  ];
  marks.forEach(([x, y, n]) => {
    for (let i = 0; i < n; i++) g[y]![x + i] = mark;
    g[y - 1]![x + 1] = mark;
  });
  const url = `url("data:image/svg+xml,${encodeURIComponent(gridToSVG(g, k).replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"'))}")`;
  seaCache.set(key, url);
  return url;
}

/* ---------- 像素字：用像素字体在画布上写，再按点转成 SVG，加投影（和描边） ---------- */
const fontLoaded = new Set<number>();
async function loadFont(size: number): Promise<void> {
  if (fontLoaded.has(size)) return;
  try {
    await document.fonts.load(`${size}px HianaPixel`);
  } catch {
    /* 字体没加载出来时按系统字体描点，形状会糊一点但不影响使用 */
  }
  fontLoaded.add(size);
}

const maskCache = new Map<string, boolean[][]>();
const topCache = new Map<number, number>();

/** 同字号下汉字墨迹的最高行（画在 y=3 处，textBaseline=top）；量不到时退回 3 */
function glyphTop(size: number): number {
  const hit = topCache.get(size);
  if (hit !== undefined) return hit;
  const w = size * 4;
  const h = size * 2;
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  const cx = cv.getContext("2d")!;
  cx.font = `${size}px HianaPixel, monospace`;
  cx.textBaseline = "top";
  cx.fillText("国开第", 3, 3);
  const d = cx.getImageData(0, 0, w, h).data;
  let top = 3;
  for (let y = 0; y < 3 && top === 3; y++) for (let x = 0; x < w; x++) if (d[(y * w + x) * 4 + 3]! > 110) { top = y; break; }
  topCache.set(size, top);
  return top;
}

/** 文字 → 点阵掩码（竖直方向按字号固定高度裁，同一行字基线才对齐） */
export async function mask(str: string, size = 12): Promise<boolean[][]> {
  const key = `${str}|${size}`;
  const hit = maskCache.get(key);
  if (hit) return hit;
  await loadFont(size);
  const cv = document.createElement("canvas");
  const cx = cv.getContext("2d")!;
  cx.font = `${size}px HianaPixel, monospace`;
  const tw = Math.ceil(cx.measureText(str).width) + 6;
  const th = size * 2;
  cv.width = tw;
  cv.height = th;
  cx.font = `${size}px HianaPixel, monospace`;
  cx.textBaseline = "top";
  cx.fillStyle = "#000";
  cx.fillText(str, 3, 3);
  const d = cx.getImageData(0, 0, tw, th).data;
  const on = (x: number, y: number) => d[(y * tw + x) * 4 + 3]! > 110;
  let x0 = tw;
  let x1 = -1;
  let y1 = -1;
  for (let y = 0; y < th; y++) for (let x = 0; x < tw; x++) if (on(x, y)) (x0 = Math.min(x0, x)), (x1 = Math.max(x1, x)), (y1 = Math.max(y1, y));
  if (x1 < 0) x0 = 0;
  // 上沿按字号固定（同一行字基线才对齐），但要以汉字实际最高的一行为准：
  // 像素字体的汉字从第 2 行起笔，固定裁在第 3 行会切掉「开」「第」的顶横
  const y0 = glyphTop(size);
  y1 = Math.max(y1, y0 + size - 1);
  const M = Array.from({ length: y1 - y0 + 1 }, (_, y) => Array.from({ length: Math.max(1, x1 - x0 + 1) }, (_, x) => on(x + x0, y + y0)));
  maskCache.set(key, M);
  return M;
}

function inkText(g: Grid, M: boolean[][], ox: number, oy: number, opt: { fill: string; fill2?: string; shadow?: string; stroke?: string; latin: boolean }): void {
  const mh = M.length;
  if (!mh) return;
  for (let y = 0; y < mh; y++)
    for (let x = 0; x < M[0]!.length; x++)
      if (M[y]![x]) {
        if (opt.shadow)
          for (const [sx, sy] of [
            [1, 1],
            [1, 2],
            [0, 2],
          ])
            if (g[oy + y + sy] && !M[y + sy]?.[x + sx]) g[oy + y + sy]![ox + x + sx] = opt.shadow;
        if (opt.stroke && opt.latin)
          for (const [dx, dy] of N8) if (!M[y + dy]?.[x + dx] && g[oy + y + dy]) g[oy + y + dy]![ox + x + dx] = opt.stroke;
      }
  for (let y = 0; y < mh; y++)
    for (let x = 0; x < M[0]!.length; x++)
      if (M[y]![x]) g[oy + y]![ox + x] = opt.fill2 && y >= mh * 0.55 ? opt.fill2 : opt.fill;
}

export interface TextStyle {
  k?: number;
  fill?: string;
  fill2?: string;
  stroke?: string;
  shadow?: string;
  size?: number;
  style?: string;
}

const textCache = new Map<string, string>();

/** 像素字标题：墨色字 + 投影；style 给地貌名时用那套配色 */
export async function text(str: string, opt: TextStyle = {}): Promise<string> {
  const o = { k: 3, fill: "n", stroke: "o", shadow: "m", size: 12, ...opt };
  const key = `t|${str}|${JSON.stringify(o)}`;
  const hit = textCache.get(key);
  if (hit) return hit;
  let { fill, fill2, shadow, stroke } = o;
  if (o.style) {
    const t = TITLE[o.style]!;
    fill = t.fill;
    fill2 = t.fill2;
    shadow = t.shadow;
  }
  const M = await mask(str, o.size);
  const latin = /^[\x00-\x7f]*$/.test(str);
  const g = empty((M[0]?.length ?? 0) + 4, M.length + 4);
  inkText(g, M, 1, 1, { fill: fill!, fill2, shadow, stroke, latin });
  const svg = gridToSVG(g, o.k!);
  textCache.set(key, svg);
  return svg;
}

const labelCache = new Map<string, string>();

/** 横幅：布条和字一起画；布条高度 = 字高 + 上下留白，字永远在布条里 */
export async function label(str: string, opt: { k?: number; color?: string; style?: string; fill?: string; fill2?: string; shadow?: string; size?: number; padX?: number } = {}): Promise<string> {
  const o = { k: 2, color: "l", fill: "w", shadow: "o", size: 12, padX: 6, ...opt };
  const key = `l|${str}|${JSON.stringify(o)}`;
  const hit = labelCache.get(key);
  if (hit) return hit;
  let { fill, fill2 } = o;
  if (o.style) ({ fill, fill2 } = TITLE[o.style]!);
  const M = await mask(str, o.size);
  const mw = M[0]?.length ?? 0;
  const mh = M.length;
  const BH = mh + 8;
  const TAIL = 6;
  const W = mw + o.padX! * 2 + TAIL * 2;
  const H = BH + 4;
  const g = empty(Math.max(W, 1), H);
  // 两头的燕尾（在布条后面、往下错开）；顶边提亮、底边压暗都查表（照演示）
  for (let y = 4; y < H; y++)
    for (let x = 0; x < TAIL + 1; x++) {
      const notch = x < 3 - Math.abs(y - (4 + H) / 2) * 0.8;
      if (!notch) {
        g[y]![x] = DARK[o.color] ?? "n";
        g[y]![W - 1 - x] = DARK[o.color] ?? "n";
      }
    }
  for (let y = 0; y < BH; y++)
    for (let x = TAIL - 2; x < W - TAIL + 2; x++) g[y]![x] = y === 1 ? (LITE[o.color] ?? "a") : y >= BH - 2 ? (DARK[o.color] ?? "A") : o.color;
  const sol = g.map((r) => r.map(Boolean));
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (sol[y]![x] && N8.slice(0, 4).some(([dx, dy]) => !sol[y + dy]?.[x + dx])) g[y]![x] = "o";
  for (let y = BH; y < H; y++) for (const x of [TAIL - 2, W - TAIL + 1]) g[y]![x] = "o";
  inkText(g, M, Math.round((W - mw) / 2), 3, { fill: fill!, fill2, shadow: o.shadow, latin: false });
  const svg = gridToSVG(g, o.k!);
  labelCache.set(key, svg);
  return svg;
}

export { PAL };

/* ---------- 关卡脚下的影子：像素椭圆，让按钮「站」在地上，不像贴在图上 ---------- */
const padCache = new Map<string, string>();
/** w×h 格的像素椭圆：外圈一层淡影、里面一层深影（颜色是半透明墨色，草地沙地冰面都通用） */
export function pad(w: number, h: number, k = 3): string {
  const key = `${w}|${h}|${k}`;
  const hit = padCache.get(key);
  if (hit) return hit;
  const g = empty(w, h);
  const cx = (w - 1) / 2;
  const cy = (h - 1) / 2;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const d = ((x - cx) / (w / 2)) ** 2 + ((y - cy) / (h / 2)) ** 2;
      if (d <= 1) g[y]![x] = d <= 0.45 ? "z" : "Z_";
    }
  let out = "";
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const c = g[y]![x];
      if (c) out += `<rect x="${x}" y="${y}" width="1" height="1" fill="${c === "z" ? "rgba(13,40,51,.28)" : "rgba(13,40,51,.14)"}"/>`;
    }
  const svg = `<svg class="px" width="${w * k}" height="${h * k}" viewBox="0 0 ${w} ${h}" shape-rendering="crispEdges" aria-hidden="true">${out}</svg>`;
  padCache.set(key, svg);
  return svg;
}
