/**
 * 划线的定位：把选区存成「起点块 + 块内偏移 + 原文 + 前后文」，再从这几样找回页面上的位置。
 *
 * - 文字索引只数看得见的文字节点：跳过 KaTeX 给读屏用的 MathML 副本、钉子覆盖层、按钮里的字；
 * - 块就是 Pins.tsx 的 tagAnchors 打了 data-anchor 的元素；偏移按 JS 字符串下标（UTF-16）；
 * - 找回顺序：起点块偏移处正好是原文 → 起点块里搜原文 → 全文搜原文（前后文最像、离原位置最近的那处）→ 找不到。
 */

export interface TextAnchor {
  anchorKey: string;
  startOff: number;
  endOff: number;
  quote: string;
  prefix: string;
  suffix: string;
}

export interface TextIndex {
  root: HTMLElement;
  text: string;
  nodes: Text[];
  /** 每个文字节点在全文里的起点 */
  starts: number[];
  /** 压缩空白后的全文和每个字回到原文的下标（找回时才算，算一次） */
  flat?: { text: string; map: number[] };
}

// 标题前面的 “#” 锚点链接（a.anchor）、公式的 MathML 副本、覆盖层和按钮里的字都不算讲义正文
// 代码编辑器（练手题的作答区）里的字随用户输入变，也不算讲义正文
const SKIP = ".katex-mathml, .pin-layer, .hl-layer, .reader-ui, .monaco-editor, .cm-editor, textarea, script, style, button, a.anchor[aria-hidden='true']";
const CONTEXT = 32;
/** 服务端 quote 上限 1000 字，超出的部分不划 */
export const MAX_QUOTE = 1000;

/** 开着 localStorage["hiana.perf"]="1" 时，把耗时记进 performance（端到端测试用来量） */
export function perf<T>(name: string, fn: () => T): T {
  let on = false;
  try {
    on = localStorage.getItem("hiana.perf") === "1";
  } catch {
    // 读不了就不量
  }
  if (!on) return fn();
  const t0 = performance.now();
  try {
    return fn();
  } finally {
    performance.measure(name, { start: t0, end: performance.now() });
  }
}

export function buildIndex(root: HTMLElement): TextIndex {
  return perf("hl:buildIndex", () => buildIndexNow(root));
}

function buildIndexNow(root: HTMLElement): TextIndex {
  const nodes: Text[] = [];
  const starts: number[] = [];
  let text = "";
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
    acceptNode(n) {
      const p = n.parentElement;
      if (!p || p.closest(SKIP)) return NodeFilter.FILTER_REJECT;
      return n.nodeValue ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP;
    },
  });
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    nodes.push(n as Text);
    starts.push(text.length);
    text += (n as Text).nodeValue;
  }
  return { root, text, nodes, starts };
}

/** 节点 + 节点内偏移 → 全文偏移。容器是元素时按子节点换算 */
export function toGlobal(ix: TextIndex, node: Node, offset: number): number | null {
  if (node.nodeType === Node.TEXT_NODE) {
    const i = ix.nodes.indexOf(node as Text);
    if (i >= 0) return ix.starts[i] + Math.min(offset, (node as Text).length);
    // 被跳过的文字（比如公式的 MathML）：退到它所在元素的边界
    const el = (node as Text).parentElement;
    return el ? boundary(ix, el, false) : null;
  }
  const el = node as Element;
  if (offset < el.childNodes.length) return boundary(ix, el.childNodes[offset], true);
  return boundary(ix, el, false);
}

/** 某个节点之前（atStart=true）或之后的全文偏移 */
function boundary(ix: TextIndex, node: Node, atStart: boolean): number | null {
  // 找第一个在 node 之后（含 node 内部）的文字节点
  let lo = 0;
  let hi = ix.nodes.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    const pos = node.compareDocumentPosition(ix.nodes[mid]);
    // node 自己就是文字节点时 pos 是 0：起点算“它自己”，终点算“它之后”
    const after = atStart
      ? ix.nodes[mid] === node || pos & Node.DOCUMENT_POSITION_FOLLOWING || pos & Node.DOCUMENT_POSITION_CONTAINED_BY
      : pos & Node.DOCUMENT_POSITION_FOLLOWING && !(pos & Node.DOCUMENT_POSITION_CONTAINED_BY);
    if (after) hi = mid;
    else lo = mid + 1;
  }
  return lo < ix.nodes.length ? ix.starts[lo] : ix.text.length;
}

/** 全文偏移 → (节点, 节点内偏移)；isEnd 时落在前一个节点的末尾，避免选区多跨一个节点 */
function toPoint(ix: TextIndex, g: number, isEnd: boolean): { node: Text; offset: number } | null {
  if (!ix.nodes.length) return null;
  let lo = 0;
  let hi = ix.nodes.length - 1;
  while (lo < hi) {
    const mid = (lo + hi + 1) >> 1;
    if (ix.starts[mid] < g || (!isEnd && ix.starts[mid] === g)) lo = mid;
    else hi = mid - 1;
  }
  const node = ix.nodes[lo];
  return { node, offset: Math.max(0, Math.min(node.length, g - ix.starts[lo])) };
}

export function rangeOf(ix: TextIndex, start: number, end: number): Range | null {
  const a = toPoint(ix, start, false);
  const b = toPoint(ix, end, true);
  if (!a || !b) return null;
  const r = document.createRange();
  try {
    r.setStart(a.node, a.offset);
    r.setEnd(b.node, b.offset);
  } catch {
    return null;
  }
  return r;
}

export function blockStart(ix: TextIndex, el: HTMLElement): number | null {
  return boundary(ix, el, true);
}

function blockEnd(ix: TextIndex, el: HTMLElement): number {
  return boundary(ix, el, false) ?? ix.text.length;
}

/** 文字偏移 g 落在公式里时，挪到整个公式的边界（不划半个公式） */
function snapOutOfMath(ix: TextIndex, g: number, toEnd: boolean): number {
  const at = toPoint(ix, toEnd ? g - 1 : g, false);
  const math = at?.node.parentElement?.closest(".katex");
  if (!math) return g;
  const edge = boundary(ix, math, !toEnd);
  return edge === null ? g : edge;
}

/** 选区 → 存储用的定位；选区不在任何块里时回 null */
export function anchorFromRange(ix: TextIndex, range: Range): (TextAnchor & { block: HTMLElement; start: number; end: number; truncated: boolean }) | null {
  let start = toGlobal(ix, range.startContainer, range.startOffset);
  let end = toGlobal(ix, range.endContainer, range.endOffset);
  if (start === null || end === null) return null;
  // 去掉两端的空白
  while (start < end && /\s/.test(ix.text[start])) start++;
  while (end > start && /\s/.test(ix.text[end - 1])) end--;
  if (end <= start) return null;
  // 选区的端点落在公式中间时，扩到整个公式
  if (start > 0 && snapOutOfMath(ix, start, false) < start) start = snapOutOfMath(ix, start, false);
  if (end < ix.text.length) end = Math.max(end, snapOutOfMath(ix, end, true));
  let truncated = false;
  if (end - start > MAX_QUOTE) {
    end = start + MAX_QUOTE;
    // 别把一对代理字符劈开
    if (/[\ud800-\udbff]/.test(ix.text[end - 1])) end--;
    end = Math.max(end, snapOutOfMath(ix, end, true));
    while (end - start > MAX_QUOTE) end--;
    truncated = true;
  }
  const startNode = toPoint(ix, start, false)?.node;
  const block = startNode?.parentElement?.closest<HTMLElement>("[data-anchor]");
  if (!block || !ix.root.contains(block)) return null;
  const bs = blockStart(ix, block);
  if (bs === null) return null;
  return {
    block,
    start,
    end,
    truncated,
    anchorKey: block.dataset.anchor as string,
    startOff: start - bs,
    endOff: end - bs,
    quote: ix.text.slice(start, end),
    prefix: ix.text.slice(Math.max(0, start - CONTEXT), start),
    suffix: ix.text.slice(end, end + CONTEXT),
  };
}

const squash = (s: string) => s.replace(/\s+/g, " ");

/** 两段文字从某一端开始有多少字相同 */
function common(a: string, b: string, fromEnd: boolean): number {
  let n = 0;
  const la = a.length;
  const lb = b.length;
  while (n < la && n < lb && (fromEnd ? a[la - 1 - n] === b[lb - 1 - n] : a[n] === b[n])) n++;
  return n;
}

/** 存储的定位 → 现在页面上的 [start, end)；找不到回 null */
export function resolveAnchor(ix: TextIndex, a: Partial<TextAnchor> & { anchorKey: string; quote?: string | null }): { start: number; end: number } | null {
  const quote = a.quote ?? "";
  if (!quote) return null;
  // 不用选择器拼接（位置标记里有 / : 等字符，转义规则在各环境里不完全一样）
  let block: HTMLElement | null = null;
  for (const el of ix.root.querySelectorAll<HTMLElement>("[data-anchor]")) {
    if (el.dataset.anchor === a.anchorKey) {
      block = el;
      break;
    }
  }
  const bs = block ? blockStart(ix, block) : null;
  // 1. 偏移处正好是原文
  if (bs !== null && a.startOff != null) {
    const s = bs + a.startOff;
    if (ix.text.slice(s, s + quote.length) === quote) return { start: s, end: s + quote.length };
  }
  // 2/3. 搜原文：块里优先，再全文（前后文最像、离原位置最近的那处）
  const expected = bs !== null && a.startOff != null ? bs + a.startOff : -1;
  const be = block ? blockEnd(ix, block) : -1;
  const pick = (hits: { start: number; end: number }[]) => {
    let best = hits[0];
    let bestScore = -Infinity;
    for (const h of hits) {
      const inBlock = bs !== null && h.start >= bs && h.start < be ? 1000 : 0;
      const pre = common(ix.text.slice(Math.max(0, h.start - CONTEXT), h.start), a.prefix ?? "", true);
      const suf = common(ix.text.slice(h.end, h.end + CONTEXT), a.suffix ?? "", false);
      const near = expected >= 0 ? -Math.min(500, Math.abs(h.start - expected)) / 50 : 0;
      const score = inBlock + (pre + suf) * 10 + near;
      if (score > bestScore) {
        bestScore = score;
        best = h;
      }
    }
    return best;
  };
  const hits: { start: number; end: number }[] = [];
  for (let i = ix.text.indexOf(quote); i >= 0 && hits.length < 200; i = ix.text.indexOf(quote, i + 1)) hits.push({ start: i, end: i + quote.length });
  if (hits.length) return pick(hits);
  // 空白不同（讲义重排版）：按压缩空白后的文字找，再映射回去
  const q = squash(quote).trim();
  if (q.length >= 4) {
    if (!ix.flat) {
      const map: number[] = [];
      let flat = "";
      for (let i = 0; i < ix.text.length; i++) {
        const ch = /\s/.test(ix.text[i]) ? " " : ix.text[i];
        if (ch === " " && flat.endsWith(" ")) continue;
        map.push(i);
        flat += ch;
      }
      ix.flat = { text: flat, map };
    }
    const { text: flat, map } = ix.flat;
    for (let i = flat.indexOf(q); i >= 0 && hits.length < 200; i = flat.indexOf(q, i + 1)) hits.push({ start: map[i], end: map[i + q.length - 1] + 1 });
    if (hits.length) return pick(hits);
  }
  return null;
}

/**
 * [start, end) 这段文字的每一行一个矩形（相对 host 左上角）。
 * 只按文字节点取矩形：整段 Range.getClientRects 在选区盖住整个段落、列表项时会多给一个“整块”的大框，
 * 把划线画成一整块底色；公式的 MathML 副本也会多给一个 1px 的小框。
 */
export function rectsOf(ix: TextIndex, start: number, end: number, host: DOMRect): { x: number; y: number; w: number; h: number }[] {
  if (end <= start || !ix.nodes.length) return [];
  // 第一个结尾在 start 之后的节点
  let lo = 0;
  let hi = ix.nodes.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (ix.starts[mid] + ix.nodes[mid].length > start) hi = mid;
    else lo = mid + 1;
  }
  const raw: DOMRect[] = [];
  const r = document.createRange();
  for (let i = lo; i < ix.nodes.length && ix.starts[i] < end; i++) {
    const n = ix.nodes[i];
    const a = Math.max(0, start - ix.starts[i]);
    const b = Math.min(n.length, end - ix.starts[i]);
    if (b <= a) continue;
    r.setStart(n, a);
    r.setEnd(n, b);
    for (const q of r.getClientRects()) raw.push(q);
  }
  return mergeRects(raw, host);
}

/** 选区的每一行一个矩形（相对 host 左上角），同一行的碎片合并 */
export function lineRects(range: Range, host: DOMRect): { x: number; y: number; w: number; h: number }[] {
  return mergeRects(Array.from(range.getClientRects()), host);
}

function mergeRects(list: DOMRect[], host: DOMRect): { x: number; y: number; w: number; h: number }[] {
  const out: { x: number; y: number; w: number; h: number }[] = [];
  for (const r of list) {
    if (r.width <= 1 || r.height <= 1) continue;
    const x = r.left - host.left;
    const y = r.top - host.top;
    const last = out[out.length - 1];
    // 同一行、水平上挨着（表格里隔着一整格的不合并）
    if (last && Math.abs(last.y + last.h / 2 - (y + r.height / 2)) < Math.max(4, r.height / 3) && x <= last.x + last.w + 24 && x + r.width >= last.x - 24) {
      const right = Math.max(last.x + last.w, x + r.width);
      last.x = Math.min(last.x, x);
      last.w = right - last.x;
      last.y = Math.min(last.y, y);
      last.h = Math.max(last.h, r.height);
    } else out.push({ x, y, w: r.width, h: r.height });
  }
  // 去掉被大块完全包住的重复矩形（块级元素和行内元素会各给一份）
  return out.filter((a, i) => !out.some((b, j) => j !== i && b.w * b.h > a.w * a.h && a.x >= b.x && a.y >= b.y && a.x + a.w <= b.x + b.w + 0.5 && a.y + a.h <= b.y + b.h + 0.5));
}
