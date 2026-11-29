import { MD_ROLES, type MdRole, type PaletteVariant, mdVar } from "./palettes";

/**
 * 从种子色生成一套 Material 颜色（scripts/palettes.ts 构建时用；以后「自选颜色」在浏览器里也用这一份）。
 * 取色库 @material/material-color-utilities 由调用方传进来，这个文件不直接依赖它。
 */
/** 取色库的类型不进仓库，这里只用到少数几个成员 */
type Mcu = any;

export function mdScheme(M: Mcu, seed: string, variant: PaletteVariant, neutralBg: string | null, dark: boolean, contrastLevel: number): Record<MdRole, string> {
  const Scheme = { TonalSpot: M.SchemeTonalSpot, Fidelity: M.SchemeFidelity, Vibrant: M.SchemeVibrant }[variant];
  const source = M.Hct.fromInt(M.argbFromHex(seed));
  const s = new Scheme(source, dark, contrastLevel);
  let neutral = s.neutralPalette;
  let neutralVariant = s.neutralVariantPalette;
  if (neutralBg) {
    // 原配色的底色有色调时（HCT 色度 ≥ 3），中性色沿用它的色相，保留原配色的感觉（比如 Gruvbox 的奶黄底）
    const b = M.Hct.fromInt(M.argbFromHex(neutralBg));
    if (b.chroma >= 3) {
      const c = Math.min(Math.max(b.chroma, 4), 14);
      neutral = M.TonalPalette.fromHueAndChroma(b.hue, c);
      neutralVariant = M.TonalPalette.fromHueAndChroma(b.hue, c + 4);
    }
  }
  const d = new M.DynamicScheme({
    sourceColorHct: source,
    variant: s.variant,
    contrastLevel,
    isDark: dark,
    primaryPalette: s.primaryPalette,
    secondaryPalette: s.secondaryPalette,
    tertiaryPalette: s.tertiaryPalette,
    neutralPalette: neutral,
    neutralVariantPalette: neutralVariant,
  });
  return Object.fromEntries(MD_ROLES.map((r) => [r, M.hexFromArgb(d[r])])) as Record<MdRole, string>;
}

export function mdDecls(colors: Record<MdRole, string>, indent = "  "): string {
  return MD_ROLES.map((r) => `${indent}${mdVar(r)}: ${colors[r]};`).join("\n");
}
