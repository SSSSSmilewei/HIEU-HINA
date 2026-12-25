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

  test("英文多出一大段时单独显示，不会和下一段拼在一起", () => {
    const extra = "This whole paragraph only exists in the English edition. ".repeat(12).trim();
    const en = `## A\n\nCalling \`foo\` returns how many items are waiting.\n\n${extra}\n\nSee https://a.com/x for \`bar\`, which waits for one item.`;
    const zh = "## 甲\n\n调用 `foo` 会返回还有多少个元素在等待。\n\n`bar` 见 https://a.com/x，它会等到来了一个元素为止。";
    const rows = alignBilingualBlocks(splitMdBlocks(en), splitMdBlocks(zh));
    expect(rows).toContainEqual({ kind: "pair", en: extra, zh: "" });
    expect(rows.at(-1)).toMatchObject({ kind: "pair", zh: "`bar` 见 https://a.com/x，它会等到来了一个元素为止。" });
  });

  test("只有注释不同的代码、同名的中英配图、装着代码的折叠块只显示一次", () => {
    const code = (note: string) => ["```python", `# ${note}`, "def square(x):", "    return x * x", "```"].join("\n");
    const page = (img: string, note: string) => `![${note}](/learn/x/img/${img}a.webp)\n\n${code(note)}\n\n<details><summary>Python</summary>\n\n${code(note)}\n\n</details>`;
    const rows = alignBilingualBlocks(splitMdBlocks(page("en/", "square it")), splitMdBlocks(page("", "平方")));
    expect(rows.map((r) => r.kind)).toEqual(["shared", "shared", "shared"]);
    expect(JSON.stringify(rows)).not.toContain("square it");
  });

  test("只有字符串被翻译、或只差几个词的代码只显示一次，真正不同的代码两份都留", () => {
    const one = (en: string, zh: string) => alignBilingualBlocks(splitMdBlocks("```js\n" + en + "\n```"), splitMdBlocks("```js\n" + zh + "\n```"))[0]!;
    expect(one("<ul>\n  <li>Ada</li>\n</ul>", "<ul>\n  <li>艾达</li>\n</ul>")).toMatchObject({ kind: "shared", md: expect.stringContaining("艾达") });
    expect(one('$ git commit -m "Fast forward to a common child"', '$ git commit -m "Fast forwarded to a common child"').kind).toBe("shared");
    expect(one("let total = add(1, 2);\nconsole.log(total);", "const xs = [3, 4];\nxs.forEach(print);").kind).toBe("pair");
  });

  test("HTML 注释里有空行也不会漏出来，视频标记留着", () => {
    const blocks = splitMdBlocks("甲\n\n<!-- 旧图\n\n:::{figure} a.png\n-->\n\n<!-- video: abc -->\n\n乙");
    expect(blocks.map((b) => b.text)).toEqual(["甲", "<!-- video: abc -->", "乙"]);
  });
});
