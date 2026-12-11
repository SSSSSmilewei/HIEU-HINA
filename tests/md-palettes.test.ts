import { describe, expect, test } from "bun:test";
import { readFileSync } from "node:fs";
import { CONTRAST_LEVELS, MD_ROLES, PALETTES, PALETTE_MIGRATION, TEXT_PAIRS, contrast, mdVar } from "../src/shared/palettes";

/** Material You 配色（故事 7.1）：生成的 md-palettes.css 齐全、文字对比度达标 */

const css = readFileSync(new URL("../src/client/styles/md-palettes.css", import.meta.url), "utf8");

function block(selector: string): Record<string, string> {
  const at = css.indexOf(`${selector} {`) >= 0 ? css.indexOf(`${selector} {`) : css.indexOf(`${selector},\n`);
  if (at < 0) throw new Error(`缺少 ${selector}`);
  const body = css.slice(css.indexOf("{", at) + 1, css.indexOf("}", at));
  return Object.fromEntries([...body.matchAll(/(--md-[a-z-]+):\s*(#[0-9a-f]{6});/g)].map((m) => [m[1]!, m[2]!]));
}

describe("Material 配色", () => {
  for (const p of PALETTES) {
    CONTRAST_LEVELS.forEach((_, i) => {
      for (const mode of ["light", "dark"] as const) {
        const sel = `:root[data-palette="${p.id}"]${i ? `[data-contrast="${i}"]` : ""}[data-mode="${mode}"]`;
        test(`${p.label} ${mode} 对比度档 ${i}`, () => {
          const v = block(sel);
          for (const r of MD_ROLES) expect(v[mdVar(r)]).toMatch(/^#[0-9a-f]{6}$/);
          for (const [fg, bg] of TEXT_PAIRS) {
            const ratio = contrast(v[mdVar(fg)]!, v[mdVar(bg)]!);
            if (ratio < 4.5) throw new Error(`${fg} / ${bg} 只有 ${ratio.toFixed(2)}`);
          }
        });
      }
    });
  }
  test("「做题时总用深色」子树和深色模式同一组颜色", () => {
    for (const p of PALETTES) expect(css).toContain(`:root[data-palette="${p.id}"][data-mode="dark"],\n:root[data-palette="${p.id}"] .md-force-dark {`);
  });
  test("液态玻璃版：每套预设都有浅深两组基色，去掉的配色已删", () => {
    const glass = readFileSync(new URL("../src/client/styles/palettes.css", import.meta.url), "utf8");
    for (const p of PALETTES.filter((x) => x.id !== "hiana")) {
      expect(glass).toContain(`:root[data-palette="${p.id}"] {`);
      expect(glass).toContain(`:root[data-palette="${p.id}"][data-mode="dark"] {`);
    }
    for (const old of Object.keys(PALETTE_MIGRATION)) expect(glass).not.toContain(`[data-palette="${old}"]`);
  });
  test("迁移表只指向还在的配色", () => {
    const ids = new Set<string>(PALETTES.map((p) => p.id));
    for (const [from, to] of Object.entries(PALETTE_MIGRATION)) {
      expect(ids.has(from)).toBe(false);
      expect(ids.has(to)).toBe(true);
    }
  });
});
