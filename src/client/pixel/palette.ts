/**
 * 像素素材调色板：照协会欢迎动画（intro/src/style.css）的水色系，加几种自然色（沙、草、珊瑚、木头）。
 * 每个字符画精灵里的一个字符对应这里的一个颜色；「o」统一是描边（深海色）。
 */

export const PAL: Record<string, string> = {
  o: "#0D2833", // 描边（深海）
  n: "#1D4B5E", // 墨
  l: "#2C6E87", // 主线色
  h: "#7FB3C2", // 淡线
  w: "#FFFFFF", p: "#E3F2F5", m: "#BCE2E8", q: "#D4EEF2",
  a: "#00BFFF", A: "#0A8FC4",
  y: "#FFF1A8", Y: "#F2B634", Z: "#D99A00",
  r: "#E8735A", R: "#B54E3A", c: "#F59A8B", C: "#D06A5C",
  G: "#7CC79A", g: "#3E9A73", k: "#2A6E55",
  s: "#F6E7BE", S: "#DDBF7F", T: "#B8955A",
  b: "#A9785A", B: "#6E4A35",
  x: "#A9BEC6", X: "#768F9A",
  i: "#7FDBFF", j: "#A6DDB5", u: "#FFF8E0", e: "#C99A7A", f: "#F7A08A", v: "#A9DCE6", z: "rgba(13,40,51,.2)",
  I: "#DDF3FB", J: "#A7DAEE", K: "#5E9FC2", P: "#2C5B4C", Q: "#4F8E6B", // 冰、松
  d: "#F7DDA6", D: "#E9B872", E: "#C68749", F: "#74B55C", H: "#3F7D3E", U: "#EBD9B8", V: "#B99D77", // 沙丘、仙人掌、遗迹
  M: "#5D5B6E", N: "#3A3848", O: "#FF7A3D", t: "#FFC85A", // 火山岩、熔岩
  // 算法群岛（2026-12-11）：星象秘境的紫、风车高地与符文遗迹的苔绿、迷雾群礁的雾石
  "1": "#3B3463", "2": "#6A5FB0", "3": "#A99BE0", "4": "#E2DBFA",
  "5": "#A8BF72", "6": "#6F8C47",
  "7": "#B7C3BD", "8": "#7A8C86", "9": "#DCE4E0",
};

/** 自动明暗：贴着描边的右下内侧压暗一档 */
export const DARK: Record<string, string> = {
  K: "n", E: "B", l: "n", w: "p", p: "m", m: "h", y: "Y", Y: "Z", a: "A", b: "B", G: "g", g: "k", x: "X", r: "R", c: "C", s: "S", S: "T", i: "a", j: "G", u: "s", e: "b", f: "r",
  "2": "1", "3": "2", "4": "3", "5": "6", "7": "8", "9": "7",
};
/** 自动明暗：左上内侧提亮一档 */
export const LITE: Record<string, string> = {
  K: "J", R: "r", E: "D", l: "h", g: "G", k: "g", C: "c", n: "l", o: "n", p: "w", m: "p", y: "w", Y: "y", a: "i", G: "j", s: "u", b: "e", r: "f", x: "p", c: "f", h: "m",
  "1": "2", "2": "3", "3": "4", "6": "5", "8": "7", "7": "9",
};

/** 变灰：锁住的关卡、迷雾里露出的轮廓 */
export const GRAY: Record<string, string> = {
  o: "X", n: "X", l: "X", B: "X", R: "X", k: "X", Z: "X", A: "X", w: "p", y: "p", Y: "x", a: "x", r: "x", c: "x", G: "x", g: "x", b: "x", s: "p", m: "p", h: "x", C: "x",
  // 其余地貌的颜色（冰、沙丘、火山、秋枫、樱花、月夜）也压成灰，轮廓岛才统一
  j: "p", u: "p", S: "x", T: "X", q: "p", v: "p", i: "p", e: "x", f: "x", I: "p", J: "x", K: "X", P: "X", Q: "x", d: "p", D: "x", E: "X", F: "x", H: "X", U: "p", V: "x", M: "X", N: "X", O: "x", t: "p",
};

/** 盖在没到的岛上的「云色岛」：把岛的每种颜色换成这种云色调的三档（描边最深、内地最浅） */
const fogMapCache = new Map<string, Record<string, string>>();
export function fogMap(tone: string): Record<string, string> {
  const hit = fogMapCache.get(tone);
  if (hit) return hit;
  const t = TONE[tone] ?? TONE.day!;
  const m = Object.fromEntries(Object.entries(GRAY).map(([k, v]) => [k, v === "X" ? t[2]! : v === "x" ? t[1]! : t[0]!]));
  fogMapCache.set(tone, m);
  return m;
}

/** 迷雾云的色调：白天 / 烟尘 / 雪原 / 夜色 */
export const TONE: Record<string, string[]> = {
  day: ["w", "p", "m", "h", "v"],
  smoke: ["x", "X", "M", "N", "M"],
  snow: ["w", "I", "J", "K", "I"],
  night: ["h", "x", "X", "n", "l"],
};

/** 地貌表：edge 滩、hi 浪花线、ring 外圈、inner 内地、top 高台、tuft 草丛、cliff 崖壁、line 描边 */
export interface Biome {
  edge: string;
  hi: string;
  ring: string;
  inner: string;
  top: string;
  tuft: [string, string] | null;
  /** 草丛密度（默认 0.035） */
  tp: number;
  cliff: [string, string];
  line: string;
  /** 海面浪花标记色（seaTile 用） */
  sea: string;
  /** 海面底色 */
  seaBg: string;
  /** 云的色调 */
  tone: keyof typeof TONE;
  /** 标题字配色 */
  title: { fill: string; fill2?: string; shadow: string };
  /** 横幅布条颜色 */
  banner: string;
  /** 岛上的装饰小物（名字，渲染时随机/固定摆几个） */
  decor: string[];
}

export const BIOME: Record<string, Biome> = {
  tropic: { edge: "s", hi: "u", ring: "g", inner: "G", top: "j", tuft: ["g", "k"], tp: 0.035, cliff: ["S", "T"], line: "l", sea: "v", seaBg: "#8CCBD9", tone: "day", title: { fill: "y", fill2: "Y", shadow: "l" }, banner: "l", decor: ["palm", "rock", "lighthouse", "coral", "kelp", "buoy", "whirl", "fish", "gull"] },
  ice: { edge: "w", hi: "w", ring: "J", inner: "I", top: "w", tuft: ["J", "w"], tp: 0.018, cliff: ["J", "K"], line: "K", sea: "I", seaBg: "#8FC3DA", tone: "snow", title: { fill: "w", fill2: "J", shadow: "K" }, banner: "K", decor: ["pine", "iceberg", "igloo", "crystal", "fish", "rock"] },
  lava: { edge: "M", hi: "x", ring: "N", inner: "M", top: "X", tuft: ["N", "O"], tp: 0.012, cliff: ["N", "o"], line: "o", sea: "l", seaBg: "#21485A", tone: "smoke", title: { fill: "t", fill2: "O", shadow: "N" }, banner: "R", decor: ["volcano", "gear", "crystal", "rock"] },
  dune: { edge: "d", hi: "u", ring: "D", inner: "d", top: "u", tuft: ["D", "d"], tp: 0.03, cliff: ["E", "T"], line: "B", sea: "q", seaBg: "#5EBFC3", tone: "day", title: { fill: "u", fill2: "D", shadow: "B" }, banner: "E", decor: ["arch", "column", "cactus", "dune", "palm", "gull"] },
  autumn: { edge: "s", hi: "u", ring: "g", inner: "G", top: "j", tuft: ["O", "t"], tp: 0.03, cliff: ["S", "T"], line: "l", sea: "v", seaBg: "#8CC6D0", tone: "day", title: { fill: "t", fill2: "O", shadow: "R" }, banner: "R", decor: ["maple", "mushroom", "campfire", "tent", "rock", "gull"] },
  sakura: { edge: "s", hi: "u", ring: "g", inner: "G", top: "j", tuft: ["c", "w"], tp: 0.03, cliff: ["S", "T"], line: "l", sea: "v", seaBg: "#A6D8E0", tone: "day", title: { fill: "w", fill2: "c", shadow: "C" }, banner: "C", decor: ["maple", "lantern", "house", "shell", "fish", "gull"] },
  night: { edge: "S", hi: "s", ring: "k", inner: "g", top: "G", tuft: ["k", "Q"], tp: 0.03, cliff: ["T", "B"], line: "o", sea: "l", seaBg: "#1B3A4B", tone: "night", title: { fill: "y", fill2: "Y", shadow: "o" }, banner: "n", decor: ["moon", "sparkle", "lantern", "tent", "pine", "buoy"] },
  sand: { edge: "s", hi: "u", ring: "s", inner: "s", top: "s", tuft: null, tp: 0, cliff: ["S", "T"], line: "l", sea: "v", seaBg: "#8CCBD9", tone: "day", title: { fill: "n", shadow: "m" }, banner: "l", decor: ["palm", "rock", "buoy", "shell"] },
  // 算法群岛（2026-12-11）：风车高地、迷雾群礁、阶梯神殿、星象秘境、符文遗迹、方舟群岛
  meadow: { edge: "s", hi: "u", ring: "5", inner: "G", top: "j", tuft: ["g", "F"], tp: 0.03, cliff: ["S", "T"], line: "l", sea: "v", seaBg: "#86C7D2", tone: "day", title: { fill: "y", fill2: "Y", shadow: "k" }, banner: "g", decor: ["windmill", "terrace", "house", "pine", "gull"] },
  mist: { edge: "9", hi: "w", ring: "7", inner: "5", top: "5", tuft: ["6", "Q"], tp: 0.03, cliff: ["8", "N"], line: "o", sea: "7", seaBg: "#6E98A2", tone: "smoke", title: { fill: "9", fill2: "7", shadow: "o" }, banner: "8", decor: ["mazetower", "bridge", "reef", "rock"] },
  temple: { edge: "U", hi: "u", ring: "V", inner: "e", top: "D", tuft: ["Y", "t"], tp: 0.025, cliff: ["B", "N"], line: "o", sea: "l", seaBg: "#2F4C6E", tone: "night", title: { fill: "y", fill2: "Y", shadow: "R" }, banner: "R", decor: ["ziggurat", "brazier", "column"] },
  astral: { edge: "4", hi: "w", ring: "3", inner: "2", top: "2", tuft: ["3", "y"], tp: 0.03, cliff: ["1", "o"], line: "o", sea: "2", seaBg: "#28305A", tone: "night", title: { fill: "4", fill2: "3", shadow: "1" }, banner: "2", decor: ["observatory", "sundial", "sparkle", "moon"] },
  rune: { edge: "s", hi: "u", ring: "V", inner: "5", top: "5", tuft: ["6", "a"], tp: 0.028, cliff: ["8", "N"], line: "n", sea: "h", seaBg: "#5B92A4", tone: "day", title: { fill: "i", fill2: "a", shadow: "n" }, banner: "n", decor: ["stele", "library", "column", "rock"] },
  sky: { edge: "s", hi: "u", ring: "j", inner: "G", top: "G", tuft: ["w", "c"], tp: 0.03, cliff: ["S", "T"], line: "l", sea: "p", seaBg: "#9FD6E6", tone: "day", title: { fill: "w", fill2: "m", shadow: "l" }, banner: "a", decor: ["airship", "ark", "sailboat", "gull"] },
};

export type BiomeId = keyof typeof BIOME & string;
export const BIOME_IDS = Object.keys(BIOME) as BiomeId[];

/** 61A 函数浅滩、61B 冰川峡湾、61C 熔岩工坊；算法沙丘遗迹；其余课程按名字轮换秋枫 / 樱花 / 月夜 */
export const COURSE_BIOME: Record<string, BiomeId> = {
  cs61a: "tropic",
  cs61b: "ice",
  cs61c: "lava",
};
const ROTATION: BiomeId[] = ["autumn", "sakura", "night"];

export function courseBiome(slug: string, override?: string): BiomeId {
  if (override && BIOME_IDS.includes(override)) return override;
  if (COURSE_BIOME[slug]) return COURSE_BIOME[slug];
  let h = 0;
  for (const c of slug) h = (h * 31 + c.charCodeAt(0)) >>> 0;
  return ROTATION[h % ROTATION.length];
}

/** 每种地貌配一套标题字（主色、下半截的色、投影色）；白纸上的通用款 */
export const TITLE: Record<string, { fill: string; fill2?: string; shadow: string }> = { ...Object.fromEntries(Object.entries(BIOME).map(([k, b]) => [k, b.title])), plain: { fill: "n", shadow: "m" } };
