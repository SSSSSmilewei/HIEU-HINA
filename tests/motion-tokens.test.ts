import { describe, expect, test } from "bun:test";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

/**
 * 时长和曲线只在 motion.css 里定义（docs/appearance.md 第 5 节）。
 * 白名单：
 * - pixel.css：探险的像素皮肤，逐帧动画（steps），一格一格走是它的风格，不用 Material 的曲线；
 * - about.css：协会页海报，滚动字幕是独立的版面设计；
 * - 开场动画在 intro/ 下，不在扫描范围。
 */
const ALLOW = new Set(["motion.css", "pixel.css", "about.css"]);
const ROOT = join(import.meta.dir, "../src/client");
const literal = /(?<![\w.#-])(?!0m?s\b)\d*\.?\d+m?s\b|cubic-bezier\(/;
const noComments = (s: string) => s.replace(/\/\*[\s\S]*?\*\//g, (c) => c.replace(/[^\n]/g, " "));

export function scanCss(css: string): string[] {
  return noComments(css)
    .split("\n")
    .flatMap((l, i) => (literal.test(l) && !/1ms !important/.test(l) ? [`${i + 1}: ${l.trim()}`] : []));
}

const walk = (dir: string): string[] => readdirSync(dir, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(join(dir, e.name)) : [join(dir, e.name)]));

describe("动效令牌", () => {
  const files = walk(ROOT);
  test("样式表里没有手写的时长和曲线", () => {
    const bad = files.filter((f) => f.endsWith(".css") && !ALLOW.has(f.split("/").pop()!)).flatMap((f) => scanCss(readFileSync(f, "utf8")).map((l) => `${f.slice(ROOT.length + 1)}:${l}`));
    expect(bad).toEqual([]);
  });
  test("组件的内联样式里也没有", () => {
    const bad = files
      .filter((f) => f.endsWith(".tsx"))
      .flatMap((f) => readFileSync(f, "utf8").split("\n").flatMap((l, i) => (/(?:transition|animation)\w*: *["'`][^"'`]*(?:(?<![\w.-])[1-9]\d*m?s\b|cubic-bezier)/.test(l) ? [`${f.slice(ROOT.length + 1)}:${i + 1}`] : [])));
    expect(bad).toEqual([]);
  });
  test("旧变量名已经清掉", () => {
    expect(files.filter((f) => /\.(css|tsx?)$/.test(f) && /--md-(?:spring|ease)\b/.test(readFileSync(f, "utf8")))).toEqual([]);
  });
  test("扫描确实能抓到手写的值", () => {
    expect(scanCss(".a { transition: color 180ms ease; }")).toHaveLength(1);
    expect(scanCss(".a { transition: color var(--m-short) var(--m-std); }")).toHaveLength(0);
  });
});
