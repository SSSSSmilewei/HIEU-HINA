/**
 * 配色预设（Material You 皮肤与液态玻璃皮肤共用一张表）。
 * - 「更素一点」（docs/appearance.md 第 0 节第 12 条）：除 Nord、Gruvbox 外，主色彩度 26–34，第三色用主色色相 +60°、彩度 12，中性色彩度 2。
 * - seed / chroma / tertiary：Material 版的生成参数（见 mdScheme.ts），结果在 src/client/styles/md-palettes.css（scripts/palettes.ts 生成）。
 *   主色取种子色的色相，彩度封顶 chroma（不让大块颜色刺眼）；第三色默认是主色色相 +60°，有 tertiary 时取它的色相（多用原配色自己的点缀色）。
 * - light / dark：液态玻璃版设置里画预览用的 [底色, 表面, 文字, 强调色]，真正的颜色在 palettes.css。
 * - neutralBg：原配色浅色底色。它有色调时，Material 版的中性色沿用它的色相，保留原配色的感觉。
 */
export interface PalettePreset {
  id: string;
  label: string;
  seed: string;
  /** 主色彩度上限（HCT） */
  chroma: number;
  /** 第三色取这个颜色的色相；没有就用主色色相 +60° */
  tertiary?: string;
  tertiaryChroma?: number;
  /** 中性色彩度（底色、表面的色调）；没有就按 neutralBg 推算 */
  neutralChroma?: number;
  neutralBg: string;
  light: readonly [string, string, string, string];
  dark: readonly [string, string, string, string];
}

export const PALETTES = [
  { id: "hiana", label: "海纳橙", seed: "#f26b1d", chroma: 30, tertiaryChroma: 12, neutralChroma: 2, neutralBg: "#f6f5f3", light: ["#f6f5f3", "#ffffff", "#1b1a19", "#f26b1d"], dark: ["#0e0d0c", "#1c1a19", "#f3f1ee", "#ff7a2e"] },
  { id: "deep-sea", label: "深海", seed: "#1f5fa8", chroma: 34, tertiaryChroma: 12, neutralChroma: 2, neutralBg: "#eef5fc", light: ["#eef5fc", "#ffffff", "#061a33", "#1f5fa8"], dark: ["#061a33", "#0c2c52", "#ddf0ff", "#49b2ff"] },
  { id: "shanmoew-mizu", label: "水色 Mizu", seed: "#3e9fb8", chroma: 26, tertiaryChroma: 12, neutralChroma: 2, neutralBg: "#f2f9fa", light: ["#f2f9fa", "#ffffff", "#102c35", "#add8e6"], dark: ["#0c1a20", "#13262e", "#e3f3f6", "#add8e6"] },
  { id: "nord", label: "Nord", seed: "#5e81ac", chroma: 22, tertiary: "#a3be8c", tertiaryChroma: 22, neutralChroma: 4, neutralBg: "#eceff4", light: ["#eceff4", "#ffffff", "#2e3440", "#5e81ac"], dark: ["#2e3440", "#3b4252", "#eceff4", "#88c0d0"] },
  { id: "gruvbox", label: "Gruvbox", seed: "#b57614", chroma: 44, tertiary: "#427b58", tertiaryChroma: 24, neutralBg: "#fbf1c7", light: ["#fbf1c7", "#f9f5d7", "#3c3836", "#b57614"], dark: ["#282828", "#3c3836", "#ebdbb2", "#fabd2f"] },
  { id: "catppuccin", label: "Catppuccin", seed: "#8839ef", chroma: 34, tertiaryChroma: 12, neutralChroma: 2, neutralBg: "#eff1f5", light: ["#eff1f5", "#ffffff", "#4c4f69", "#8839ef"], dark: ["#1e1e2e", "#313244", "#cdd6f4", "#cba6f7"] },
  { id: "cinnabar", label: "朱砂", seed: "#c23a2b", chroma: 34, tertiaryChroma: 12, neutralChroma: 2, neutralBg: "#faf5f2", light: ["#faf5f2", "#ffffff", "#2a1714", "#c23a2b"], dark: ["#1a0f0d", "#261714", "#f3e3df", "#ff7b6b"] },
  { id: "bamboo", label: "竹青", seed: "#3a7d44", chroma: 26, tertiaryChroma: 12, neutralChroma: 2, neutralBg: "#f1f5ef", light: ["#f1f5ef", "#ffffff", "#1d2a20", "#3a7d44"], dark: ["#101a13", "#18261b", "#dfeadf", "#7fc48a"] },
  { id: "sakura", label: "樱", seed: "#d6457a", chroma: 30, tertiaryChroma: 12, neutralChroma: 2, neutralBg: "#fdf5f7", light: ["#fdf5f7", "#ffffff", "#2d1a22", "#d6457a"], dark: ["#1c1216", "#2a1a21", "#f6e4ea", "#ff8fb3"] },
] as const satisfies readonly PalettePreset[];

export type PresetId = (typeof PALETTES)[number]["id"];
export type PaletteId = PresetId | "custom";
export const DEFAULT_PALETTE: PaletteId = "hiana";

/** 去掉的配色 → 换成哪一套（选过的人下次打开自动换，并提示一次） */
export const PALETTE_MIGRATION: Record<string, PresetId> = {
  one: "deep-sea",
  solarized: "deep-sea",
  "tokyo-night": "deep-sea",
  kanagawa: "nord",
  dracula: "catppuccin",
  "rose-pine": "catppuccin",
  vesper: "hiana",
};

/** 导出的 Material 颜色角色（CSS 变量名是 --md- 加短横线写法，如 onPrimaryContainer → --md-on-primary-container） */
export const MD_ROLES = [
  "primary", "onPrimary", "primaryContainer", "onPrimaryContainer", "inversePrimary",
  "secondary", "onSecondary", "secondaryContainer", "onSecondaryContainer",
  "tertiary", "onTertiary", "tertiaryContainer", "onTertiaryContainer",
  "error", "onError", "errorContainer", "onErrorContainer",
  "background", "onBackground",
  "surface", "surfaceDim", "surfaceBright",
  "surfaceContainerLowest", "surfaceContainerLow", "surfaceContainer", "surfaceContainerHigh", "surfaceContainerHighest",
  "onSurface", "onSurfaceVariant", "surfaceVariant", "surfaceTint",
  "inverseSurface", "inverseOnSurface",
  "outline", "outlineVariant", "shadow", "scrim",
] as const;
export type MdRole = (typeof MD_ROLES)[number];

export const mdVar = (role: string) => `--md-${role.replace(/[A-Z]/g, (c) => `-${c.toLowerCase()}`)}`;

/** 对比度档位：html 上的 data-contrast（0 标准不写），对应 Material 的 contrastLevel */
export const CONTRAST_LEVELS = [0, 0.5, 1] as const;

/** 必须达到 4.5:1 的文字 / 底色组合（测试逐套检查） */
export const TEXT_PAIRS: readonly (readonly [MdRole, MdRole])[] = [
  ["onPrimary", "primary"], ["onPrimaryContainer", "primaryContainer"],
  ["onSecondary", "secondary"], ["onSecondaryContainer", "secondaryContainer"],
  ["onTertiary", "tertiary"], ["onTertiaryContainer", "tertiaryContainer"],
  ["onError", "error"], ["onErrorContainer", "errorContainer"],
  ["onSurface", "surface"], ["onSurface", "surfaceContainerHighest"], ["onSurfaceVariant", "surface"],
  ["onSurfaceVariant", "surfaceContainerHigh"], ["inverseOnSurface", "inverseSurface"],
  ["primary", "surface"], ["primary", "surfaceContainer"],
];

/** WCAG 对比度 */
export function contrast(a: string, b: string): number {
  const lum = (h: string) => {
    const c = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255).map((x) => (x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4));
    return 0.2126 * c[0]! + 0.7152 * c[1]! + 0.0722 * c[2]!;
  };
  const x = lum(a);
  const y = lum(b);
  return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
}
