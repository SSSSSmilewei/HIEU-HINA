/**
 * 生成 src/client/styles/md-palettes.css：9 套预设 × 浅 / 深 × 3 档对比度的 Material 颜色（--md-*）。
 *
 * 取色库 @material/material-color-utilities@0.4.0（Apache-2.0）不放进 package.json，生成时临时装在别处：
 *   npm install --prefix /tmp/mcu @material/material-color-utilities@0.4.0
 *   MCU=/tmp/mcu/node_modules/@material/material-color-utilities/index.js npx -y bun@1.4.4 scripts/palettes.ts
 * 生成结果要提交；改了 src/shared/palettes.ts 或 mdScheme.ts 就重新生成。
 */
import { writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { mdDecls, mdScheme, mdStatus, statusDecls } from "../src/shared/mdScheme";
import { CONTRAST_LEVELS, PALETTES, mdVar } from "../src/shared/palettes";

const lib = process.env.MCU;
if (!lib) {
  console.error("请用环境变量 MCU 指向 @material/material-color-utilities@0.4.0 的 index.js（见本文件开头的说明）");
  process.exit(1);
}
const M = await import(pathToFileURL(lib).href);

const out: string[] = [
  "/*",
  " * 由 scripts/palettes.ts 生成，不要手改。",
  " * Material You 的颜色角色：<html data-palette data-mode data-contrast>；.md-force-dark 子树（「做题时总用深色」）总用深色。",
  " * 生成工具：Material Color Utilities 0.4.0（Apache-2.0）。",
  " */",
];
for (const p of PALETTES) {
  CONTRAST_LEVELS.forEach((level, i) => {
    const c = i === 0 ? "" : `[data-contrast="${i}"]`;
    const root = `:root[data-palette="${p.id}"]${c}`;
    out.push(`${root}[data-mode="light"] {\n${mdDecls(mdScheme(M, p, false, level))}\n${statusDecls(mdStatus(M, p.seed, false))}\n}`);
    out.push(`${root}[data-mode="dark"],\n${root} .md-force-dark {\n${mdDecls(mdScheme(M, p, true, level))}\n${statusDecls(mdStatus(M, p.seed, true))}\n}`);
  });
}
// 导入的配色（custom）没有种子色：先用它的 7 个基色（--p-*，见 theme.ts 的 paletteCss）近似出 Material 角色
const mix = (a: string, pct: number, b: string) => `color-mix(in srgb, var(--p-${a}) ${pct}%, var(--p-${b}))`;
const CUSTOM: Record<string, string> = {
  primary: "var(--p-text)", onPrimary: "var(--p-bg)", primaryContainer: mix("accent", 32, "bg"), onPrimaryContainer: "var(--p-ink)", inversePrimary: "var(--p-accent)",
  secondary: "var(--p-text)", onSecondary: "var(--p-bg)", secondaryContainer: mix("accent", 18, "bg"), onSecondaryContainer: "var(--p-ink)",
  tertiary: "var(--p-text)", onTertiary: "var(--p-bg)", tertiaryContainer: mix("accent", 24, "surface"), onTertiaryContainer: "var(--p-ink)",
  background: "var(--p-bg)", onBackground: "var(--p-ink)",
  surface: "var(--p-bg)", surfaceDim: mix("ink", 8, "bg"), surfaceBright: "var(--p-surface)",
  surfaceContainerLowest: "var(--p-surface)", surfaceContainerLow: mix("ink", 2, "surface"), surfaceContainer: mix("ink", 4, "surface"), surfaceContainerHigh: mix("ink", 7, "surface"), surfaceContainerHighest: mix("ink", 10, "surface"),
  onSurface: "var(--p-ink)", onSurfaceVariant: mix("ink", 74, "bg"), surfaceVariant: mix("ink", 10, "bg"), surfaceTint: "var(--p-accent)",
  inverseSurface: "var(--p-ink)", inverseOnSurface: "var(--p-bg)",
  outline: mix("ink", 48, "bg"), outlineVariant: mix("ink", 18, "bg"), shadow: "#000000", scrim: "#000000",
};
const decl = (o: Record<string, string>) => Object.entries(o).map(([r, v]) => `  ${mdVar(r)}: ${v};`).join("\n");
out.push(`:root[data-palette="custom"],\n:root[data-palette="custom"] .md-force-dark {\n${decl(CUSTOM)}\n}`);
out.push(`:root[data-palette="custom"][data-mode="light"] {\n${decl({ error: "#ba1a1a", onError: "#ffffff", errorContainer: "#ffdad6", onErrorContainer: "#93000a" })}\n${statusDecls(mdStatus(M, "#6750a4", false))}\n}`);
out.push(`:root[data-palette="custom"][data-mode="dark"],\n:root[data-palette="custom"] .md-force-dark {\n${decl({ error: "#ffb4ab", onError: "#690005", errorContainer: "#93000a", onErrorContainer: "#ffdad6" })}\n${statusDecls(mdStatus(M, "#6750a4", true))}\n}`);
writeFileSync(new URL("../src/client/styles/md-palettes.css", import.meta.url), `${out.join("\n")}\n`);
console.log("已生成 src/client/styles/md-palettes.css");
