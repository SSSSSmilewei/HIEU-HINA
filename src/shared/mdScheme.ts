import { MD_ROLES, type MdRole, mdVar } from "./palettes";

/**
 * 从种子色生成一套 Material 颜色（scripts/palettes.ts 构建时用；以后「自选颜色」在浏览器里也用这一份）。
 * 取色库 @material/material-color-utilities 由调用方传进来，这个文件不直接依赖它。
 *
 * 颜色角色按 Material You 的标准做法（TonalSpot）对应色阶，五组色板自己定：
 * - 主色：种子色的色相，彩度封顶 chroma。不像 Fidelity 那样把原色直接铺成大块，横幅、按钮不刺眼。
 * - 次色：主色色相，低彩度（导航选中、色调按钮）。
 * - 第三色：默认主色色相 +60°（和主色相邻，协调）；指定 tertiary 时用它的色相（多是原配色自己的点缀色）。
 * - 中性色：原配色底色有色调时沿用它的色相（Gruvbox 的奶黄、Nord 的冷灰），彩度压低，不抢内容。
 */
/** 取色库的类型不进仓库，这里只用到少数几个成员 */
type Mcu = any;

export interface SchemeSpec {
  seed: string;
  chroma?: number;
  tertiary?: string;
  tertiaryChroma?: number;
  neutralBg?: string | null;
  neutralChroma?: number;
}

export function mdScheme(M: Mcu, spec: SchemeSpec, dark: boolean, contrastLevel: number): Record<MdRole, string> {
  const source = M.Hct.fromInt(M.argbFromHex(spec.seed));
  const tp = (hue: number, chroma: number) => M.TonalPalette.fromHueAndChroma(hue, chroma);
  const pc = Math.min(source.chroma, spec.chroma ?? 48);
  const tertiaryHue = spec.tertiary ? M.Hct.fromInt(M.argbFromHex(spec.tertiary)).hue : (source.hue + 60) % 360;
  let nHue = source.hue;
  let nChroma = spec.neutralChroma ?? 5;
  if (spec.neutralBg) {
    const b = M.Hct.fromInt(M.argbFromHex(spec.neutralBg));
    if (b.chroma >= 3) {
      nHue = b.hue;
      nChroma = spec.neutralChroma ?? Math.min(b.chroma, 8);
    }
  }
  const d = new M.DynamicScheme({
    sourceColorHct: source,
    variant: M.Variant.TONAL_SPOT,
    contrastLevel,
    isDark: dark,
    primaryPalette: tp(source.hue, pc),
    secondaryPalette: tp(source.hue, Math.min(16, pc / 2.5)),
    tertiaryPalette: tp(tertiaryHue, spec.tertiaryChroma ?? 24),
    neutralPalette: tp(nHue, nChroma),
    neutralVariantPalette: tp(nHue, nChroma + 4),
  });
  return Object.fromEntries(MD_ROLES.map((r) => [r, M.hexFromArgb(d[r])])) as Record<MdRole, string>;
}

export function mdDecls(colors: Record<MdRole, string>, indent = "  "): string {
  return MD_ROLES.map((r) => `${indent}${mdVar(r)}: ${colors[r]};`).join("\n");
}

/**
 * 状态色：通过（绿）、警告（琥珀）。按 Material 的「自定义颜色」做法向种子色调和（色相往主色偏一点），
 * 每种出四个角色：--md-success / on-success / success-container / on-success-container（warning 同理）。
 */
export const STATUS_COLORS = { success: "#2e7d32", warning: "#b26a00" } as const;

export function mdStatus(M: Mcu, seed: string, dark: boolean): Record<string, string> {
  const out: Record<string, string> = {};
  for (const [name, base] of Object.entries(STATUS_COLORS)) {
    const h = M.Hct.fromInt(M.Blend.harmonize(M.argbFromHex(base), M.argbFromHex(seed)));
    const p = M.TonalPalette.fromHueAndChroma(h.hue, Math.max(h.chroma, 40));
    const t = dark ? [80, 20, 30, 90] : [40, 100, 90, 10];
    out[name] = M.hexFromArgb(p.tone(t[0]));
    out[`on-${name}`] = M.hexFromArgb(p.tone(t[1]));
    out[`${name}-container`] = M.hexFromArgb(p.tone(t[2]));
    out[`on-${name}-container`] = M.hexFromArgb(p.tone(t[3]));
  }
  return out;
}

export function statusDecls(colors: Record<string, string>, indent = "  "): string {
  return Object.entries(colors)
    .map(([k, v]) => `${indent}--md-${k}: ${v};`)
    .join("\n");
}
