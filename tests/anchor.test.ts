import { afterAll, beforeAll, describe, expect, test } from "bun:test";
import { JSDOM } from "jsdom";
import { anchorFromRange, buildIndex, MAX_QUOTE, resolveAnchor, rangeOf, toGlobal } from "../src/client/reader/anchor";

/**
 * 划线定位的文字逻辑（src/client/reader/anchor.ts）。jsdom 没有排版（getClientRects 全是空的），
 * 所以这里只测文字这一层：建索引、选区 ↔ 定位、找回；画线的矩形在 tests/e2e/ 里用真浏览器测。
 */

let dom: JSDOM;
const KEYS = ["window", "document", "Node", "NodeFilter", "Range"] as const;
const saved: Partial<Record<(typeof KEYS)[number], PropertyDescriptor>> = {};

beforeAll(() => {
  dom = new JSDOM("<!doctype html><body></body>");
  for (const k of KEYS) {
    saved[k] = Object.getOwnPropertyDescriptor(globalThis, k);
    Object.defineProperty(globalThis, k, { configurable: true, writable: true, value: (dom.window as unknown as Record<string, unknown>)[k] });
  }
});
afterAll(() => {
  for (const k of KEYS) {
    if (saved[k]) Object.defineProperty(globalThis, k, saved[k] as PropertyDescriptor);
    else Reflect.deleteProperty(globalThis, k);
  }
  dom.window.close();
});

/** 一个公式：MathML 副本（读屏用，看不见）+ 可见的 katex-html */
const math = (visible: string, alt: string) =>
  `<span class="katex"><span class="katex-mathml"><math><semantics><mrow><mi>${alt}</mi></mrow><annotation encoding="application/x-tex">${alt}</annotation></semantics></math></span><span class="katex-html" aria-hidden="true"><span class="base"><span class="mord">${visible}</span></span></span></span>`;

function mount(html: string) {
  document.body.innerHTML = `<article><div class="prose">${html}</div></article>`;
  return document.querySelector(".prose") as HTMLElement;
}

/** 在 root 里找到 needle 所在的文字节点（第 nth 处），返回 [节点, 起点下标] */
function at(root: HTMLElement, needle: string, nth = 0): [Text, number] {
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  let seen = 0;
  for (let n = w.nextNode() as Text | null; n; n = w.nextNode() as Text | null) {
    let i = n.data.indexOf(needle);
    while (i >= 0) {
      if (seen++ === nth) return [n, i];
      i = n.data.indexOf(needle, i + 1);
    }
  }
  throw new Error(`找不到 ${needle}`);
}
function range(root: HTMLElement, from: string, to: string, opts: { fromNth?: number; toNth?: number } = {}): Range {
  const [a, ai] = at(root, from, opts.fromNth ?? 0);
  const [b, bi] = at(root, to, opts.toNth ?? 0);
  const r = document.createRange();
  r.setStart(a, ai);
  r.setEnd(b, bi + to.length);
  return r;
}

const ARTICLE = `
<h2 id="s1" data-anchor="s1"><a class="anchor" href="#s1" aria-hidden="true">#</a>位与字节</h2>
<p data-anchor="s1/1">位是一个二进制数字，它取值为 0 或 1。例如 ${math("2⁴", "2^4")} 种事物，一个字节是八位。</p>
<p data-anchor="s1/2">第二段：the cat sat on the mat. 第二段还有一句话。</p>
<ul><li data-anchor="s1/3">列表项一：the cat sat on the mat.</li><li data-anchor="s1/4">列表项二：完全不同的内容。</li></ul>
<button type="button">不算正文的按钮</button>
`;

describe("buildIndex", () => {
  test("文字按文档顺序拼起来，跳过公式的 MathML 副本、标题的 # 锚点和按钮", () => {
    const root = mount(ARTICLE);
    const ix = buildIndex(root);
    expect(ix.text).toContain("位与字节\n位是一个二进制数字");
    expect(ix.text).toContain("例如 2⁴ 种事物");
    expect(ix.text).not.toContain("annotation");
    expect(ix.text).not.toContain("2^4");
    expect(ix.text).not.toContain("#");
    expect(ix.text).not.toContain("按钮");
    // starts 是每个节点的起点，拼回去正好是全文
    expect(ix.nodes.map((n) => n.data).join("")).toBe(ix.text);
    ix.nodes.forEach((n, i) => expect(ix.text.startsWith(n.data, ix.starts[i])).toBe(true));
  });

  test("覆盖层和阅读器自己的界面不进索引", () => {
    const root = mount(`<p data-anchor="a/1">正文</p><div class="hl-layer">覆盖层</div><div class="pin-layer">钉子</div><div class="reader-ui">工具条</div>`);
    expect(buildIndex(root).text).toBe("正文");
  });
});

describe("toGlobal / rangeOf", () => {
  test("文字节点内的偏移换成全文偏移，rangeOf 能原样还原", () => {
    const root = mount(ARTICLE);
    const ix = buildIndex(root);
    const [n, i] = at(root, "第二段：");
    const g = toGlobal(ix, n, i)!;
    expect(ix.text.slice(g, g + 4)).toBe("第二段：");
    const r = rangeOf(ix, g, g + 4)!;
    expect(r.toString()).toBe("第二段：");
  });

  test("容器是元素时按子节点换算；落在 MathML 副本里的点退到公式边界", () => {
    const root = mount(ARTICLE);
    const ix = buildIndex(root);
    const p = root.querySelector('[data-anchor="s1/2"]') as HTMLElement;
    // 第一个子节点本身就是文字节点：起点是它自己的开头（不是下一个节点）
    const start = toGlobal(ix, p, 0)!;
    expect(ix.text.slice(start, start + 3)).toBe("第二段");
    const end = toGlobal(ix, p, p.childNodes.length)!;
    expect(end).toBeGreaterThan(start);
    const hidden = root.querySelector(".katex-mathml annotation")!.firstChild as Text;
    const g = toGlobal(ix, hidden, 1)!;
    // 隐藏文字不占位：它的位置就是后面第一个可见字的位置
    expect(ix.text.slice(g, g + 1)).toBe("2");
  });

  test("rangeOf 的终点落在前一个节点的末尾，不会多跨一个节点", () => {
    const root = mount(`<p data-anchor="a/1"><b>加粗</b>普通</p>`);
    const ix = buildIndex(root);
    const r = rangeOf(ix, 0, 2)!;
    expect(r.endContainer.textContent).toBe("加粗");
    expect(r.toString()).toBe("加粗");
  });
});

describe("anchorFromRange", () => {
  test("块内选区：偏移相对块的开头，带前后文", () => {
    const root = mount(ARTICLE);
    const ix = buildIndex(root);
    const a = anchorFromRange(ix, range(root, "它取值为", "或 1"))!;
    expect(a.anchorKey).toBe("s1/1");
    expect(a.quote).toBe("它取值为 0 或 1");
    expect(a.startOff).toBe("位是一个二进制数字，".length);
    expect(a.endOff - a.startOff).toBe(a.quote.length);
    expect(a.prefix.endsWith("二进制数字，")).toBe(true);
    expect(a.suffix.startsWith("。例如")).toBe(true);
    expect(a.truncated).toBe(false);
  });

  test("两端的空白去掉；全是空白的选区没有定位", () => {
    const root = mount(`<p data-anchor="a/1">甲乙  丙丁</p>`);
    const ix = buildIndex(root);
    const t = root.firstChild!.firstChild as Text;
    const r = document.createRange();
    r.setStart(t, 2);
    r.setEnd(t, 4);
    expect(anchorFromRange(ix, r)).toBeNull();
    r.setStart(t, 1);
    r.setEnd(t, 5);
    const a = anchorFromRange(ix, r)!;
    expect(a.quote).toBe("乙  丙");
  });

  test("选区的端点是元素（整段选中、三击）：按子节点换算，不丢第一个文字节点", () => {
    const root = mount(ARTICLE);
    const ix = buildIndex(root);
    const p = root.querySelector('[data-anchor="s1/2"]') as HTMLElement;
    const r = document.createRange();
    r.setStart(p, 0);
    r.setEnd(p, p.childNodes.length);
    const a = anchorFromRange(ix, r)!;
    expect(a.anchorKey).toBe("s1/2");
    expect(a.quote).toBe("第二段：the cat sat on the mat. 第二段还有一句话。");
    expect(a.startOff).toBe(0);
  });

  test("跨段：起点块 + 超出本块的终点", () => {
    const root = mount(ARTICLE);
    const ix = buildIndex(root);
    const a = anchorFromRange(ix, range(root, "一个字节是八位", "第二段还有"))!;
    expect(a.anchorKey).toBe("s1/1");
    expect(a.quote).toContain("一个字节是八位。");
    expect(a.quote).toContain("第二段：");
    expect(a.endOff).toBeGreaterThan(("位是一个二进制数字，它取值为 0 或 1。例如 2⁴ 种事物，一个字节是八位。").length);
  });

  test("选区从公式中间开始、在公式中间结束：扩到整个公式", () => {
    const root = mount(`<p data-anchor="a/1">前文 ${math("x²+y²", "x^2+y^2")} 后文</p>`);
    const ix = buildIndex(root);
    const [n, i] = at(root, "x²+y²");
    const r = document.createRange();
    r.setStart(n, i + 2); // 公式中间
    const [after, ai] = at(root, " 后文");
    r.setEnd(after, ai + 2);
    expect(anchorFromRange(ix, r)!.quote).toBe("x²+y² 后");
    const r2 = document.createRange();
    const [before, bi] = at(root, "前文");
    r2.setStart(before, bi);
    r2.setEnd(n, i + 3);
    expect(anchorFromRange(ix, r2)!.quote).toBe("前文 x²+y²");
  });

  test("选区在 MathML 副本里：看不见的字不算", () => {
    const root = mount(`<p data-anchor="a/1">前文 ${math("z", "zeta")} 后文</p>`);
    const ix = buildIndex(root);
    const hidden = root.querySelector(".katex-mathml annotation")!.firstChild as Text;
    const r = document.createRange();
    r.setStart(hidden, 0);
    r.setEnd(hidden, 4);
    expect(anchorFromRange(ix, r)).toBeNull();
  });

  test("选区不在任何块里（没有 data-anchor）回 null", () => {
    const root = mount(`<p>没有标记的段落</p>`);
    const ix = buildIndex(root);
    const t = root.firstChild!.firstChild as Text;
    const r = document.createRange();
    r.setStart(t, 0);
    r.setEnd(t, 3);
    expect(anchorFromRange(ix, r)).toBeNull();
  });

  test("太长的选区只取前 MAX_QUOTE 个字", () => {
    const root = mount(`<p data-anchor="a/1">${"字".repeat(MAX_QUOTE + 500)}</p>`);
    const ix = buildIndex(root);
    const t = root.firstChild!.firstChild as Text;
    const r = document.createRange();
    r.setStart(t, 10);
    r.setEnd(t, t.length);
    const a = anchorFromRange(ix, r)!;
    expect(a.quote.length).toBe(MAX_QUOTE);
    expect(a.truncated).toBe(true);
    expect(a.startOff).toBe(10);
    expect(a.endOff).toBe(10 + MAX_QUOTE);
  });
});

describe("resolveAnchor", () => {
  const pick = (root: HTMLElement, from: string, to: string, o?: { fromNth?: number; toNth?: number }) => {
    const ix = buildIndex(root);
    const a = anchorFromRange(ix, range(root, from, to, o))!;
    const { block: _b, start: _s, end: _e, truncated: _t, ...stored } = a;
    return stored;
  };
  const text = (ix: ReturnType<typeof buildIndex>, at: { start: number; end: number } | null) => (at ? ix.text.slice(at.start, at.end) : null);

  test("原样：偏移处正好是原文", () => {
    const root = mount(ARTICLE);
    const saved = pick(root, "它取值为", "或 1");
    const ix = buildIndex(root);
    const at = resolveAnchor(ix, saved)!;
    expect(text(ix, at)).toBe("它取值为 0 或 1");
    expect(rangeOf(ix, at.start, at.end)!.toString()).toBe("它取值为 0 或 1");
  });

  test("讲义前面加了一段：偏移变了，仍能在块里找回", () => {
    const root = mount(ARTICLE);
    const saved = pick(root, "第二段还有", "一句话");
    root.insertAdjacentHTML("afterbegin", `<p data-anchor="new/1">新加的一段，让所有偏移都往后挪。</p>`);
    const ix = buildIndex(root);
    expect(text(ix, resolveAnchor(ix, saved))).toBe("第二段还有一句话");
  });

  test("原文挪到了别的块（位置标记对不上）：全文搜原文", () => {
    const root = mount(ARTICLE);
    const saved = pick(root, "列表项二", "完全不同");
    (root.querySelector('[data-anchor="s1/4"]') as HTMLElement).dataset.anchor = "moved/9";
    const ix = buildIndex(root);
    const at = resolveAnchor(ix, saved)!;
    expect(text(ix, at)).toBe("列表项二：完全不同");
  });

  test("同样的话出现两次：用前后文挑对的那一处", () => {
    const root = mount(ARTICLE);
    // 第二段和第一个列表项里都有 the cat sat on the mat.
    const inList = pick(root, "the cat sat", "the mat.", { fromNth: 1, toNth: 1 });
    expect(inList.anchorKey).toBe("s1/3");
    // 位置标记失效（块被改名）也不会挑到第二段里的那一句
    (root.querySelector('[data-anchor="s1/3"]') as HTMLElement).dataset.anchor = "gone/1";
    (root.querySelector('[data-anchor="s1/2"]') as HTMLElement).dataset.anchor = "gone/2";
    const ix = buildIndex(root);
    const at = resolveAnchor(ix, inList)!;
    const listStart = ix.text.indexOf("列表项一：");
    expect(at.start).toBeGreaterThan(listStart);
    expect(ix.text.slice(at.start - 5, at.start)).toBe("列表项一：");
  });

  test("同样的话出现两次：位置标记还对得上时，优先本块里的那一处", () => {
    const root = mount(`<p data-anchor="a/1">重复的话。前面是甲。</p><p data-anchor="a/2">重复的话。前面是乙。</p>`);
    const ix0 = buildIndex(root);
    // 不带前后文，只靠“在不在本块”
    const second = resolveAnchor(ix0, { anchorKey: "a/2", quote: "重复的话", startOff: 99 })!;
    expect(second.start).toBe(ix0.text.indexOf("重复的话", 1));
    const first = resolveAnchor(ix0, { anchorKey: "a/1", quote: "重复的话", startOff: 99 })!;
    expect(first.start).toBe(0);
  });

  test("中英对照：原文在中文栏时，英文栏里同样的字不会抢走划线", () => {
    const root = mount(
      `<div class="bi-pair"><div class="bi-en"><p data-anchor="en:top/1">We use O(n log n) sorting here.</p></div><div class="bi-zh"><p data-anchor="top/1">这里用 O(n log n) 的排序。</p></div></div>` +
        `<div class="bi-pair"><div class="bi-en"><p data-anchor="en:top/2">Second.</p></div><div class="bi-zh"><p data-anchor="top/2">第二。</p></div></div>`,
    );
    const ix = buildIndex(root);
    const stored = { anchorKey: "top/1", quote: "O(n log n)", startOff: 99, prefix: "", suffix: "" };
    const at = resolveAnchor(ix, stored)!;
    expect(ix.text.slice(at.start - 4, at.start)).toBe("这里用 ");
    const en = resolveAnchor(ix, { ...stored, anchorKey: "en:top/1" })!;
    expect(ix.text.slice(en.start - 7, en.start)).toBe("We use ");
  });

  test("讲义重排版，空白变了：按压缩空白后的文字找回，多处时仍看前后文", () => {
    const root = mount(`<p data-anchor="a/1">第一处 hello   world 在这里，前缀甲。</p><p data-anchor="a/2">第二处 hello\n world 在那里，前缀乙。</p>`);
    const ix = buildIndex(root);
    const at = resolveAnchor(ix, { anchorKey: "a/2", quote: "hello world", startOff: 0, prefix: "第二处 ", suffix: " 在那里" })!;
    expect(text(ix, at)).toBe("hello\n world");
    const flat = resolveAnchor(ix, { anchorKey: "gone", quote: "hello world", prefix: "第一处 ", suffix: " 在这里" })!;
    expect(text(ix, flat)).toBe("hello   world");
    expect(flat.start).toBeLessThan(ix.text.indexOf("第二处"));
  });

  test("公式：隐藏的 MathML 文字不参与，含公式的原文能找回", () => {
    const root = mount(ARTICLE);
    const saved = pick(root, "例如", "种事物");
    expect(saved.quote).toBe("例如 2⁴ 种事物");
    const ix = buildIndex(root);
    expect(text(ix, resolveAnchor(ix, saved))).toBe("例如 2⁴ 种事物");
    // 公式里的隐藏文字搜不到
    expect(resolveAnchor(ix, { anchorKey: "s1/1", quote: "annotation" })).toBeNull();
  });

  test("原文已经不在了、没有原文：找不到回 null", () => {
    const root = mount(ARTICLE);
    const ix = buildIndex(root);
    expect(resolveAnchor(ix, { anchorKey: "s1/1", quote: "讲义里根本没有这句话", startOff: 0 })).toBeNull();
    expect(resolveAnchor(ix, { anchorKey: "s1/1", quote: "", startOff: 0 })).toBeNull();
    expect(resolveAnchor(ix, { anchorKey: "s1/1", quote: null })).toBeNull();
  });

  test("位置标记里有 / : 等字符也能用（练手题 q:xxx）", () => {
    const root = mount(`<ol><li class="practice" id="q-a.b" data-anchor="q:a.b">题干：求二进制 1011 的值。</li></ol>`);
    const ix = buildIndex(root);
    const at = resolveAnchor(ix, { anchorKey: "q:a.b", quote: "二进制 1011", startOff: 3 })!;
    expect(text(ix, at)).toBe("二进制 1011");
  });
});
