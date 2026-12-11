import { describe, expect, test } from "bun:test";
import { alignBilingualBlocks, renderBilingualHtml, splitMdBlocks } from "../src/client/bilingual";

describe("bilingual paragraph interleaving", () => {
  test("splits headings, paragraphs, fenced code, display math, lists, and tables", () => {
    const md = [
      "# Title",
      "",
      "Intro paragraph line 1",
      "line 2.",
      "",
      "```python",
      "def f(x):",
      "    return x + 1",
      "```",
      "",
      "$$",
      "E = mc^2",
      "$$",
      "",
      "- item a",
      "- item b",
      "",
      "| A | B |",
      "| --- | --- |",
      "| 1 | 2 |",
    ].join("\n");
    const blocks = splitMdBlocks(md);
    expect(blocks.map((b) => b.kind)).toEqual(["heading", "paragraph", "code", "math", "list", "table"]);
  });

  test("aligns English above Chinese paragraph-by-paragraph and deduplicates identical code", () => {
    const en = [
      "## Functions",
      "",
      "Functions map inputs to outputs.",
      "",
      "```python",
      "def square(x):",
      "    return x * x",
      "```",
      "",
      "Call `square(3)` to get `9`.",
    ].join("\n");

    const zh = [
      "## 函数",
      "",
      "函数将输入映射到输出。",
      "",
      "```python",
      "def square(x):",
      "    return x * x",
      "```",
      "",
      "调用 `square(3)` 会得到 `9`。",
    ].join("\n");

    const rows = alignBilingualBlocks(splitMdBlocks(en), splitMdBlocks(zh));
    expect(rows).toEqual([
      { kind: "heading", en: "## Functions", zh: "## 函数" },
      { kind: "pair", en: "Functions map inputs to outputs.", zh: "函数将输入映射到输出。" },
      { kind: "shared", md: "```python\ndef square(x):\n    return x * x\n```" },
      { kind: "pair", en: "Call `square(3)` to get `9`.", zh: "调用 `square(3)` 会得到 `9`。" },
    ]);
  });

  test("re-anchors on headings even when one section has an extra paragraph", () => {
    const en = "## Part 1\n\nPara A.\n\n## Part 2\n\nPara B.";
    const zh = "## 第一部分\n\n段落 A。\n\n> 译注：补充说明。\n\n## 第二部分\n\n段落 B。";
    const rows = alignBilingualBlocks(splitMdBlocks(en), splitMdBlocks(zh));
    expect(rows.length).toBe(4);
    expect(rows[0]).toEqual({ kind: "heading", en: "## Part 1", zh: "## 第一部分" });
    expect(rows[2]).toEqual({ kind: "heading", en: "## Part 2", zh: "## 第二部分" });
    expect(rows[3]).toEqual({ kind: "pair", en: "Para B.", zh: "段落 B。" });
  });

  test("renderBilingualHtml puts English above Chinese and strips duplicate heading ids", () => {
    const fakeRender = (s: string) => {
      if (s.startsWith("## ")) return `<h2 id="sec"><a class="anchor" href="#sec">#</a>${s.slice(3)}</h2>`;
      return `<p>${s}</p>`;
    };
    const html = renderBilingualHtml("## Hello\n\nWorld", "## 你好\n\n世界", fakeRender);
    expect(html.indexOf("Hello")).toBeLessThan(html.indexOf("你好"));
    expect(html.indexOf("World")).toBeLessThan(html.indexOf("世界"));
    // English heading should not keep duplicate id="sec"
    expect((html.match(/id="sec"/g) ?? []).length).toBe(1);
  });
});
