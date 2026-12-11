/**
 * 算法群岛的地形与海图件（2026-12-11）：
 *   routeLand  沿闯关路线长出来的盘山大岛（路线两边一圈陆地 + 随机凸起），上色用 gen.ts 的 paintLand
 *   trail      闯关主路：已走过的一段是金色实心路，没走到的是淡色虚线，外面一圈墨线
 *   dotRoute   海图上岛与岛之间的自由航路（沿平滑曲线的像素点，不分先后）
 *   rose       复古像素玫瑰罗盘
 *   seaPatch   每座岛周围的一片「本地海色」，边缘用棋盘格抖动过渡到大海
 * 全部纯函数、按参数缓存；输出 SVG 字符串（crispEdges），高分屏和缩放下都锐利。
 */
import { BIOME, PAL } from "./palette";
import { paintLand, rng } from "./gen";
import { empty, gridToSVG, N8, type Grid } from "./sprites";

export type Pt = [number, number];

/* ---------- 曲线采样：Catmull-Rom 过每个点，按步长取点 ---------- */
/** marks[i] = 第 i 个控制点在采样结果里的下标（用来把路线切成「走过的 / 没走的」两段） */
export function smoothMarked(pts: Pt[], step = 1): { pts: Pt[]; marks: number[] } {
  if (pts.length < 2) return { pts: pts.slice(), marks: pts.map((_, i) => i) };
  const out: Pt[] = [];
  const marks: number[] = [];
  const P = (i: number) => pts[Math.max(0, Math.min(pts.length - 1, i))]!;
  for (let i = 0; i < pts.length - 1; i++) {
    marks.push(out.length);
    const [p0, p1, p2, p3] = [P(i - 1), P(i), P(i + 1), P(i + 2)];
    const len = Math.hypot(p2[0] - p1[0], p2[1] - p1[1]);
    const n = Math.max(1, Math.ceil(len / step));
    for (let j = 0; j < n; j++) {
      const t = j / n;
      const t2 = t * t;
      const t3 = t2 * t;
      const f = (a: number, b: number, c: number, d: number) => 0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3);
      out.push([f(p0[0], p1[0], p2[0], p3[0]), f(p0[1], p1[1], p2[1], p3[1])]);
    }
  }
  marks.push(out.length);
  out.push(pts[pts.length - 1]!);
  return { pts: out, marks };
}
export const smooth = (pts: Pt[], step = 1): Pt[] => smoothMarked(pts, step).pts;

/* ---------- 盘山大岛 ---------- */
export interface RouteLand {
  svg: string;
  /** 陆地掩码（格子坐标），装饰物只放在陆地上 */
  land: boolean[][];
  w: number;
  h: number;
}
const landCache = new Map<string, RouteLand>();

/**
 * pts：路线上的点（格子坐标，已平滑）；W×H：格子数；r：路两边至少留多宽的陆地（格）。
 * 陆地 = 沿路线每隔几格盖一个半径带起伏的圆 + 若干随机凸起，所以岛形跟着路线蜿蜒，像一座盘山的大岛。
 */
export function routeLand(pts: Pt[], W: number, H: number, seed: number, biome: string, r: number, k = 3): RouteLand {
  const key = `${W}|${H}|${seed}|${biome}|${r}|${k}|${pts.length}|${pts[0]?.join(",")}|${pts[pts.length - 1]?.join(",")}`;
  const hit = landCache.get(key);
  if (hit) return hit;
  const B = BIOME[biome] ?? BIOME.tropic!;
  const R = rng(seed);
  const L: boolean[][] = Array.from({ length: H }, () => Array<boolean>(W).fill(false));
  const stamp = (cx: number, cy: number, rx0: number, ry0: number) => {
    // 贴着海图边缘时收窄，岛边不会被切成一刀直线
    const rx = Math.max(2, Math.min(rx0, cx - 4, W - 5 - cx));
    const ry = Math.max(2, Math.min(ry0, cy - 3, H - 8 - cy));
    for (let y = Math.max(1, Math.floor(cy - ry)); y <= Math.min(H - 6, Math.ceil(cy + ry)); y++)
      for (let x = Math.max(2, Math.floor(cx - rx)); x <= Math.min(W - 3, Math.ceil(cx + rx)); x++)
        if (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1) L[y]![x] = true;
  };
  // 半径沿路线慢慢起伏（两个正弦叠加），岸线才不会是一条平行线
  const ph1 = R() * 6.28;
  const ph2 = R() * 6.28;
  pts.forEach(([x, y], i) => {
    if (i % 3) return;
    const wob = 1 + 0.14 * Math.sin(i / 23 + ph1) + 0.07 * Math.sin(i / 9 + ph2);
    stamp(x, y, r * wob, r * wob * 0.92);
  });
  // 随机凸起：贴着路线往外长出半岛
  const bumps = Math.round(pts.length / 40);
  for (let b = 0; b < bumps; b++) {
    const [x, y] = pts[Math.floor(R() * pts.length)]!;
    const a = R() * Math.PI * 2;
    stamp(x + Math.cos(a) * r * 0.9, y + Math.sin(a) * r * 0.7, r * (0.45 + R() * 0.4), r * (0.35 + R() * 0.3));
  }
  const grid = paintLand(L, W, H, B, R);
  const out: RouteLand = { svg: gridToSVG(grid, k), land: L, w: W, h: H };
  landCache.set(key, out);
  return out;
}

/* ---------- 闯关主路 ---------- */
const trailCache = new Map<string, string>();
/**
 * 粗像素路（3 格宽 + 1 格墨线）。lit：金色实心（已经走过）；否则淡色虚线（还没走到）。
 * pts 是格子坐标（已平滑）；W×H 格。
 */
export function trail(pts: Pt[], W: number, H: number, lit: boolean, k = 3): string {
  const key = `${W}|${H}|${lit}|${k}|${pts.length}|${pts[0]?.join(",")}|${pts[pts.length - 1]?.join(",")}`;
  const hit = trailCache.get(key);
  if (hit) return hit;
  const g: Grid = empty(W, H);
  let last: Pt | null = null;
  let step = 0;
  const paint = (x: number, y: number) => {
    step++;
    if (!lit && step % 7 >= 4) return;
    for (let dy = -1; dy <= 1; dy++)
      for (let dx = -1; dx <= 1; dx++) {
        const yy = y + dy;
        const xx = x + dx;
        if (!g[yy] || xx < 0 || xx >= W) continue;
        const c = lit ? (dy === 1 ? "Y" : dy === -1 && dx <= 0 ? "u" : "y") : dy === 1 ? "x" : "w";
        if (g[yy]![xx] !== "y" || c === "y") g[yy]![xx] = c;
      }
  };
  for (const [fx, fy] of pts) {
    const p: Pt = [Math.round(fx), Math.round(fy)];
    if (last && last[0] === p[0] && last[1] === p[1]) continue;
    // 相邻采样点之间补格，路不断
    if (last) {
      const n = Math.max(Math.abs(p[0] - last[0]), Math.abs(p[1] - last[1]));
      for (let i = 1; i <= n; i++) paint(Math.round(last[0] + ((p[0] - last[0]) * i) / n), Math.round(last[1] + ((p[1] - last[1]) * i) / n));
    } else paint(p[0], p[1]);
    last = p;
  }
  const ink = g.map((r) => r.slice());
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++) if (!g[y]![x] && N8.slice(0, 4).some(([dx, dy]) => g[y + dy]?.[x + dx])) ink[y]![x] = "n";
  const svg = gridToSVG(ink, k);
  trailCache.set(key, svg);
  return svg;
}

/* ---------- 海上航路：沿平滑曲线的像素点 ---------- */
const dotCache = new Map<string, string>();
/** pts：像素坐标（海图坐标）；W×H：海图像素尺寸；每 gap 格一个 2×2 点、外圈墨线 */
export function dotRoute(pts: Pt[], W: number, H: number, k = 3, gap = 4, color = "p"): string {
  const key = `${JSON.stringify(pts)}|${W}|${H}|${k}|${gap}|${color}`;
  const hit = dotCache.get(key);
  if (hit) return hit;
  const cells = smooth(pts.map(([x, y]) => [x / k, y / k] as Pt), 1);
  let out = "";
  let ink = "";
  let acc = 0;
  for (let i = 1; i < cells.length; i++) {
    acc += Math.hypot(cells[i]![0] - cells[i - 1]![0], cells[i]![1] - cells[i - 1]![1]);
    if (acc < gap) continue;
    acc = 0;
    const x = Math.round(cells[i]![0]);
    const y = Math.round(cells[i]![1]);
    ink += `<rect x="${x - 1}" y="${y - 1}" width="4" height="4" fill="${PAL.n}" fill-opacity=".55"/>`;
    out += `<rect x="${x}" y="${y}" width="2" height="2" fill="${PAL[color] ?? color}"/>`;
  }
  const svg = `<svg class="px" width="${W}" height="${H}" viewBox="0 0 ${Math.ceil(W / k)} ${Math.ceil(H / k)}" shape-rendering="crispEdges" aria-hidden="true">${ink}${out}</svg>`;
  dotCache.set(key, svg);
  return svg;
}

/* ---------- 玫瑰罗盘 ---------- */
let roseCache: string | null = null;
let roseK = 0;
/** 41×41 格：外圈刻度环、八个方位尖（正方位长、斜方位短；每个尖一半亮一半暗）、正北红色、中心金钉 */
export function rose(k = 3): string {
  if (roseCache && roseK === k) return roseCache;
  const S = 41;
  const c = 20;
  const g: Grid = empty(S, S);
  // 外环
  for (let y = 0; y < S; y++)
    for (let x = 0; x < S; x++) {
      const d = Math.hypot(x - c, y - c);
      if (d >= 13.2 && d <= 15) g[y]![x] = "u";
      if (d > 15 && d <= 16.2) g[y]![x] = "n";
      if (d > 12.2 && d < 13.2) g[y]![x] = "n";
    }
  // 环上刻度（每 30°）
  for (let a = 0; a < 12; a++) {
    const t = (a * Math.PI) / 6;
    g[Math.round(c + Math.sin(t) * 14.1)]![Math.round(c + Math.cos(t) * 14.1)] = "T";
  }
  // 方位尖：从中心沿方向伸出的菱形，一侧亮、一侧暗
  const point = (ang: number, len: number, wid: number, light: string, dark: string) => {
    const ux = Math.cos(ang);
    const uy = Math.sin(ang);
    for (let y = 0; y < S; y++)
      for (let x = 0; x < S; x++) {
        const px = x - c;
        const py = y - c;
        const along = px * ux + py * uy;
        const side = -px * uy + py * ux;
        if (along < 0 || along > len) continue;
        const half = wid * (1 - along / len);
        if (Math.abs(side) <= half) g[y]![x] = side < 0 ? light : dark;
      }
  };
  for (let i = 0; i < 4; i++) point(Math.PI / 4 + (i * Math.PI) / 2, 11, 2.6, "m", "h");
  for (let i = 0; i < 4; i++) point((i * Math.PI) / 2, 19, 3.6, i === 3 ? "r" : "w", i === 3 ? "R" : "x");
  // 描边：实心格外圈
  const solid = g.map((r) => r.map(Boolean));
  for (let y = 0; y < S; y++)
    for (let x = 0; x < S; x++) if (!solid[y]![x] && N8.slice(0, 4).some(([dx, dy]) => solid[y + dy]?.[x + dx])) g[y]![x] = "o";
  for (let y = c - 1; y <= c + 1; y++) for (let x = c - 1; x <= c + 1; x++) g[y]![x] = "Y";
  g[c]![c] = "y";
  roseCache = gridToSVG(g, k);
  roseK = k;
  return roseCache;
}

/* ---------- 本地海色：每座岛周围一片带抖动边的色块 ---------- */
const patchCache = new Map<string, string>();
/** w×h 格的椭圆色块，边缘三格用棋盘格稀疏过渡；color 是 #rrggbb */
export function seaPatch(w: number, h: number, color: string, seed: number, k = 3): string {
  const key = `${w}|${h}|${color}|${seed}|${k}`;
  const hit = patchCache.get(key);
  if (hit) return hit;
  const R = rng(seed);
  const g: Grid = empty(w, h);
  const cx = w / 2;
  const cy = h / 2;
  const ph = R() * 6.28;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const a = Math.atan2(y - cy, x - cx);
      const wob = 1 + 0.08 * Math.sin(a * 3 + ph) + 0.05 * Math.sin(a * 5 + ph * 2);
      const d = Math.hypot((x - cx) / (w / 2), (y - cy) / (h / 2)) / wob;
      if (d <= 0.82) g[y]![x] = color;
      else if (d <= 0.9 && (x + y) % 2 === 0) g[y]![x] = color;
      else if (d <= 1 && x % 2 === 0 && y % 2 === 0) g[y]![x] = color;
    }
  const svg = gridToSVG(g, k);
  patchCache.set(key, svg);
  return svg;
}
