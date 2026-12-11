/**
 * 算法群岛的地标精灵（2026-12-11）：九座岛各有专属地标（灯塔码头、金字塔、风车、冰晶塔、迷宫塔、
 * 阶梯金殿、观星台、符文石碑、飞艇方舟……），外加海上的帆船、路线上的勇者。
 *
 * 和 sprites.ts 的手写字符画不同，这里用几个画图小工具（矩形、线、三角、椭圆）拼形状，
 * 最后自动在外圈描一圈深海色描边（「o」），和手写精灵一个风格；明暗仍由 sprites.ts 的 shade() 自动加。
 * 结果是普通的字符画（Sprite），并进 DECOR，用法和别的精灵一样（PxIcon name="windmill"）。
 * 纯函数、模块加载时算一次；全部原创。
 */

type Canvas = string[][];

const mk = (w: number, h: number): Canvas => Array.from({ length: h }, () => Array<string>(w).fill("."));
const set = (g: Canvas, x: number, y: number, c: string) => {
  const xi = Math.round(x);
  const yi = Math.round(y);
  if (g[yi] && xi >= 0 && xi < g[0]!.length) g[yi]![xi] = c;
};
const rect = (g: Canvas, x: number, y: number, w: number, h: number, c: string) => {
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) set(g, x + i, y + j, c);
};
/** Bresenham 直线；t 是粗细（往右、往下加格） */
const line = (g: Canvas, x0: number, y0: number, x1: number, y1: number, c: string, t = 1) => {
  const dx = Math.abs(x1 - x0);
  const dy = -Math.abs(y1 - y0);
  const sx = x0 < x1 ? 1 : -1;
  const sy = y0 < y1 ? 1 : -1;
  let e = dx + dy;
  for (;;) {
    for (let a = 0; a < t; a++) for (let b = 0; b < t; b++) set(g, x0 + a, y0 + b, c);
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
const disc = (g: Canvas, cx: number, cy: number, rx: number, ry: number, c: string, half?: "top" | "bottom") => {
  for (let y = Math.floor(cy - ry); y <= Math.ceil(cy + ry); y++)
    for (let x = Math.floor(cx - rx); x <= Math.ceil(cx + rx); x++) {
      if (half === "top" && y > cy) continue;
      if (half === "bottom" && y < cy) continue;
      if (((x - cx) / (rx + 0.3)) ** 2 + ((y - cy) / (ry + 0.3)) ** 2 <= 1) set(g, x, y, c);
    }
};
/** 一行行横画梯形：y 从 y0 到 y1，左右边界线性变化；左半 c、右半 c2（受光 / 背光） */
const trap = (g: Canvas, cx: number, y0: number, y1: number, half0: number, half1: number, c: string, c2 = c) => {
  for (let y = y0; y <= y1; y++) {
    const t = y1 === y0 ? 1 : (y - y0) / (y1 - y0);
    const h = Math.round(half0 + (half1 - half0) * t);
    for (let x = cx - h; x <= cx + h; x++) set(g, x, y, x <= cx ? c : c2);
  }
};
/** 外圈描边：空格子挨着实心格子（上下左右）就涂成描边色 */
const outline = (g: Canvas, c = "o") => {
  const solid = g.map((r) => r.map((ch) => ch !== "."));
  for (let y = 0; y < g.length; y++)
    for (let x = 0; x < g[0]!.length; x++)
      if (!solid[y]![x] && ([[1, 0], [-1, 0], [0, 1], [0, -1]] as const).some(([dx, dy]) => solid[y + dy]?.[x + dx])) g[y]![x] = c;
};
const rows = (g: Canvas): string[] => g.map((r) => r.join(""));
const draw = (w: number, h: number, paint: (g: Canvas) => void, ring = true): string[] => {
  const g = mk(w, h);
  paint(g);
  if (ring) outline(g);
  return rows(g);
};

/* ---------- 一、启航港湾：码头 ---------- */
const pier = draw(20, 9, (g) => {
  rect(g, 1, 2, 18, 2, "b");
  for (let x = 3; x < 19; x += 4) set(g, x, 2, "e");
  for (const x of [2, 7, 12, 17]) rect(g, x, 4, 1, 3, "B");
  rect(g, 15, 1, 2, 1, "n");
  set(g, 4, 1, "y");
});

/* ---------- 二、流金沙丘：金字塔 ---------- */
const pyramid = draw(25, 15, (g) => {
  trap(g, 12, 2, 13, 0, 11, "D", "E");
  for (let y = 4; y <= 13; y += 3) for (let x = 0; x < 25; x++) if (g[y]![x] !== ".") g[y]![x] = g[y]![x] === "D" ? "d" : "T";
  rect(g, 11, 11, 3, 3, "B");
  set(g, 12, 1, "Y");
  rect(g, 11, 2, 3, 1, "Y");
});

/* ---------- 三、风车高地：风车 ---------- */
const windmill = draw(21, 24, (g) => {
  // 塔身：奶油色，下宽上窄；屋顶红；门和窗
  trap(g, 10, 9, 21, 3, 5, "u", "U");
  trap(g, 10, 6, 8, 0, 4, "r", "R");
  rect(g, 9, 18, 3, 4, "B");
  rect(g, 9, 13, 2, 2, "a");
  rect(g, 4, 22, 13, 1, "S");
  // 叶片：四条斜线，中间轮毂
  const hub: [number, number] = [10, 8];
  for (const [tx, ty] of [
    [2, 1],
    [18, 1],
    [2, 15],
    [18, 15],
  ] as const) {
    line(g, hub[0], hub[1], tx, ty, "w", 2);
    line(g, hub[0], hub[1], tx, ty, "b");
  }
  rect(g, 9, 7, 3, 3, "n");
});

/* ---------- 四、霜雪棱镜：冰晶塔 ---------- */
const icetower = draw(15, 27, (g) => {
  trap(g, 7, 1, 7, 0, 4, "I", "J");
  trap(g, 7, 8, 19, 4, 4, "I", "J");
  trap(g, 7, 20, 23, 5, 6, "J", "K");
  line(g, 5, 5, 5, 18, "w");
  for (let y = 10; y < 19; y += 4) rect(g, 6, y, 3, 1, "a");
  rect(g, 6, 21, 3, 3, "K");
  set(g, 1, 9, "i");
  set(g, 13, 13, "i");
  set(g, 12, 4, "w");
});

/* ---------- 五、迷雾群礁：迷宫塔 ---------- */
const mazetower = draw(17, 26, (g) => {
  // 塔顶城垛
  for (const x of [3, 6, 9, 12]) rect(g, x, 4, 2, 2, "x");
  rect(g, 3, 6, 11, 2, "x");
  trap(g, 8, 8, 22, 4, 6, "x", "X");
  // 盘旋的迷宫纹：一层层错开的暗条
  for (let y = 10, k = 0; y < 22; y += 3, k++) rect(g, k % 2 ? 5 : 7, y, 6, 1, "8");
  rect(g, 7, 19, 3, 4, "n");
  // 塔尖旗子
  line(g, 8, 0, 8, 3, "n");
  rect(g, 9, 0, 3, 2, "r");
  rect(g, 1, 23, 15, 1, "8");
});

/* ---------- 六、阶梯神殿：阶梯金殿 + 圣火 ---------- */
const ziggurat = draw(29, 21, (g) => {
  const tiers: [number, number][] = [
    [13, 16],
    [10, 13],
    [7, 10],
    [4, 7],
  ];
  tiers.forEach(([half, y]) => {
    for (let x = 14 - half; x <= 14 + half; x++) for (let j = 0; j < 3; j++) set(g, x, y + j, x <= 14 ? "U" : "V");
    for (let x = 14 - half; x <= 14 + half; x++) set(g, x, y, "Y");
  });
  // 正中的台阶
  for (let y = 7; y < 19; y++) rect(g, 13, y, 3, 1, y % 2 ? "u" : "V");
  // 顶上的金殿
  rect(g, 11, 3, 7, 4, "Y");
  rect(g, 13, 4, 3, 3, "B");
  trap(g, 14, 0, 2, 0, 4, "R", "R");
  set(g, 14, 0, "y");
});
const brazier = draw(11, 16, (g) => {
  // 火苗
  disc(g, 5, 5, 2.5, 3.2, "O");
  disc(g, 5, 6, 1.4, 2, "t");
  set(g, 5, 1, "O");
  set(g, 4, 2, "O");
  set(g, 5, 7, "y");
  // 盆和柱
  trap(g, 5, 8, 9, 4, 3, "Y", "Z");
  rect(g, 4, 10, 3, 4, "X");
  rect(g, 2, 14, 7, 1, "X");
});

/* ---------- 七、星象秘境：观星台 + 日晷 ---------- */
const observatory = draw(21, 21, (g) => {
  rect(g, 3, 11, 15, 8, "p");
  for (let x = 4; x < 18; x += 3) rect(g, x, 12, 1, 6, "m");
  rect(g, 9, 14, 3, 5, "1");
  disc(g, 10, 11, 6, 6, "3", "top");
  line(g, 10, 5, 10, 10, "1");
  // 望远镜伸出穹顶
  line(g, 11, 7, 18, 1, "Y", 2);
  rect(g, 1, 19, 19, 1, "x");
});
const sundial = draw(15, 10, (g) => {
  disc(g, 7, 6, 6, 2.6, "U");
  disc(g, 7, 6, 4.5, 1.6, "u");
  trap(g, 7, 1, 5, 0, 2, "Z", "Y");
  for (const [x, y] of [
    [2, 6],
    [12, 6],
    [7, 8],
    [4, 4],
    [10, 4],
  ] as const)
    set(g, x, y, "n");
});

/* ---------- 八、符文遗迹：符文石碑 + 图书馆 ---------- */
const stele = draw(11, 19, (g) => {
  rect(g, 2, 3, 7, 13, "x");
  disc(g, 5, 4, 3.4, 2.4, "x", "top");
  rect(g, 6, 4, 3, 12, "X");
  // 发光的符文
  for (const [x, y] of [
    [4, 5],
    [5, 5],
    [4, 7],
    [3, 8],
    [5, 8],
    [4, 10],
    [5, 11],
    [3, 12],
    [4, 13],
    [6, 7],
    [6, 12],
  ] as const)
    set(g, x, y, "a");
  rect(g, 1, 16, 9, 2, "8");
});
const library = draw(23, 18, (g) => {
  trap(g, 11, 1, 4, 1, 10, "U", "V");
  set(g, 11, 2, "a");
  rect(g, 1, 5, 21, 2, "V");
  for (const x of [2, 6, 14, 18]) rect(g, x, 7, 3, 6, "u");
  // 大门里是书架
  rect(g, 9, 7, 5, 6, "B");
  for (let y = 8; y < 13; y += 2) {
    set(g, 9, y, "r");
    set(g, 10, y, "a");
    set(g, 11, y, "y");
    set(g, 12, y, "g");
    set(g, 13, y, "r");
  }
  rect(g, 0, 13, 23, 2, "U");
  rect(g, 1, 15, 21, 1, "V");
});

/* ---------- 九、方舟群岛：飞艇 + 方舟 ---------- */
const airship = draw(26, 17, (g) => {
  disc(g, 12, 5, 10, 4, "r");
  for (let x = 4; x <= 20; x += 4) line(g, x, 2, x, 8, "y");
  disc(g, 12, 5, 10, 4, "r", "bottom");
  for (let x = 4; x <= 20; x += 4) line(g, x, 6, x, 8, "R");
  // 尾翼
  rect(g, 21, 2, 3, 2, "R");
  rect(g, 21, 7, 3, 2, "R");
  // 吊舱
  line(g, 8, 9, 9, 11, "n");
  line(g, 16, 9, 15, 11, "n");
  rect(g, 8, 12, 9, 3, "b");
  for (let x = 10; x < 16; x += 2) set(g, x, 13, "a");
  // 螺旋桨
  rect(g, 5, 11, 1, 4, "X");
  set(g, 6, 13, "n");
  set(g, 7, 13, "n");
});
const ark = draw(26, 14, (g) => {
  // 船屋
  rect(g, 7, 2, 12, 5, "u");
  trap(g, 12, 0, 1, 4, 8, "R", "R");
  for (let x = 9; x < 18; x += 3) rect(g, x, 3, 1, 2, "a");
  // 船身：弧底
  rect(g, 1, 7, 24, 2, "b");
  rect(g, 1, 7, 24, 1, "Y");
  trap(g, 12, 9, 12, 12, 9, "b", "B");
  for (let x = 3; x < 23; x += 3) set(g, x, 10, "B");
});
const sailboat = draw(15, 15, (g) => {
  line(g, 7, 1, 7, 10, "B");
  // 主帆、前帆
  for (let y = 2; y <= 9; y++) rect(g, 8, y, Math.round((y - 1) * 0.75), 1, "w");
  for (let y = 4; y <= 9; y++) rect(g, 7 - Math.round((y - 3) * 0.6), y, Math.round((y - 3) * 0.6), 1, "p");
  rect(g, 8, 1, 3, 1, "r");
  trap(g, 7, 11, 13, 6, 4, "b", "B");
  rect(g, 1, 11, 13, 1, "r");
});

/* ---------- 勇者（路线上「当前建议挑战」的标记） ---------- */
const hero: string[] = [
  "....ooo.....",
  "...orrro....",
  "..oxxxxxo...",
  ".oxwxxxxXo..",
  ".oxffffffo..",
  ".ofnffnffo..",
  "..offfffo..o",
  ".oaaaaaaRo.op",
  "oRaayyaaRRoop",
  "oRaaaaaaRooo.",
  ".oaaAAaaRo.o.",
  "..oBBoBBo....",
  "..oBBoBBo....",
  "..ooooooo....",
].map((r) => r.padEnd(13, "."));

/* ---------- 胜利小旗（已通关的关卡） ---------- */
const pennant = draw(11, 14, (g) => {
  line(g, 2, 1, 2, 12, "n");
  rect(g, 3, 1, 6, 4, "G");
  rect(g, 3, 5, 3, 1, "G");
  set(g, 5, 2, "w");
  rect(g, 1, 12, 3, 1, "X");
});

/* ---------- 小件：梯田、雪松、礁石、绿洲 ---------- */
const terrace = draw(19, 10, (g) => {
  for (let i = 0; i < 4; i++) {
    // 从下往上一层比一层窄
    rect(g, 1 + i * 2, 7 - i * 2, 17 - i * 4, 2, i % 2 ? "G" : "F");
    rect(g, 1 + i * 2, 8 - i * 2, 17 - i * 4, 1, "g");
  }
});
const snowpine = draw(13, 17, (g) => {
  trap(g, 6, 1, 4, 0, 2, "P", "P");
  trap(g, 6, 4, 8, 1, 4, "P", "P");
  trap(g, 6, 8, 12, 2, 5, "P", "P");
  for (const [x, y] of [
    [6, 1],
    [5, 4],
    [6, 4],
    [4, 8],
    [5, 8],
    [8, 9],
    [3, 11],
    [9, 12],
  ] as const)
    set(g, x, y, "w");
  rect(g, 5, 13, 3, 3, "b");
});
const reef = draw(15, 8, (g) => {
  disc(g, 4, 4, 3, 2.5, "7");
  disc(g, 10, 4.5, 4, 2, "8");
  set(g, 3, 3, "9");
  set(g, 9, 3, "7");
});
const oasis = draw(17, 8, (g) => {
  disc(g, 8, 4, 7, 2.6, "a");
  disc(g, 8, 4, 5, 1.6, "i");
  set(g, 5, 3, "w");
  set(g, 11, 5, "w");
});

export const LANDMARKS: Record<string, string[]> = {
  pier,
  pyramid,
  windmill,
  icetower,
  mazetower,
  ziggurat,
  brazier,
  observatory,
  sundial,
  stele,
  library,
  airship,
  ark,
  sailboat,
  hero,
  pennant,
  terrace,
  snowpine,
  reef,
  oasis,
};
