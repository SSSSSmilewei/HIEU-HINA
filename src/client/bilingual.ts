import { useCallback, useEffect, useState } from "react";
import { footnotes } from "./footnotes";

export type ContentLang = "zh" | "en" | "both";

const LANG_KEY = "hiana.contentLang";
const LEGACY_LANG_KEY = "hiana.oj.stmtLang";
const LANG_EVENT = "hiana-content-lang";

export function readContentLang(): ContentLang {
  try {
    const v = localStorage.getItem(LANG_KEY) ?? localStorage.getItem(LEGACY_LANG_KEY);
    if (v === "en" || v === "both" || v === "zh") return v;
  } catch {
    /* ignore */
  }
  return "zh";
}

export function writeContentLang(lang: ContentLang) {
  try {
    localStorage.setItem(LANG_KEY, lang);
    localStorage.setItem(LEGACY_LANG_KEY, lang);
  } catch {
    /* ignore */
  }
  if (typeof window !== "undefined") {
    window.dispatchEvent(new CustomEvent(LANG_EVENT, { detail: lang }));
  }
}

export function useContentLang(): [ContentLang, (lang: ContentLang) => void] {
  const [lang, setLangState] = useState<ContentLang>(readContentLang);
  useEffect(() => {
    const onChange = (e: Event) => {
      const next = (e as CustomEvent<ContentLang>).detail;
      if (next === "zh" || next === "en" || next === "both") setLangState(next);
    };
    const onStorage = (e: StorageEvent) => {
      if (e.key === LANG_KEY || e.key === LEGACY_LANG_KEY) setLangState(readContentLang());
    };
    window.addEventListener(LANG_EVENT, onChange);
    window.addEventListener("storage", onStorage);
    return () => {
      window.removeEventListener(LANG_EVENT, onChange);
      window.removeEventListener("storage", onStorage);
    };
  }, []);
  const setLang = useCallback((next: ContentLang) => {
    setLangState(next);
    writeContentLang(next);
  }, []);
  return [lang, setLang];
}

export type MdBlockKind = "heading" | "code" | "math" | "table" | "list" | "quote" | "hr" | "details" | "paragraph";

export interface MdBlock {
  kind: MdBlockKind;
  text: string;
  depth?: number;
}

const FENCE_RE = /^ {0,3}(`{3,}|~{3,})/;
const HEADING_RE = /^ {0,3}(#{1,6})\s+/;
const HR_RE = /^ {0,3}(?:[-*_]\s*){3,}$/;
const LIST_RE = /^ {0,3}(?:[-*+]|\d+[.)])\s+/;
const TABLE_RE = /^ {0,3}\|.*\|/;

/**
 * 将 Markdown 拆成顶层内容块（标题、代码块、独立公式、表格、列表、引用、折叠块、段落），
 * 用于「上一段落英文、下一段落中文」的逐段双语对照渲染。
 */
export function splitMdBlocks(md: string): MdBlock[] {
  const lines = md.replace(/\r\n?/g, "\n").split("\n");
  const blocks: MdBlock[] = [];
  let i = 0;
  const n = lines.length;

  while (i < n) {
    const line = lines[i];
    if (!line.trim()) {
      i++;
      continue;
    }

    // 0. HTML 注释：不显示，整段跳过（里面可能有空行，不能拆开）；视频标记（<!-- video: id -->）留给 markdown.ts 处理
    if (/^ {0,3}<!--(?!\s*video:)/.test(line)) {
      const end = lines.findIndex((l, x) => x >= i && l.includes("-->"));
      if (end < 0) break;
      const rest = lines[end].slice(lines[end].indexOf("-->") + 3);
      if (rest.trim()) lines[end] = rest;
      i = rest.trim() ? end : end + 1;
      continue;
    }

    // 1. 围栏代码块
    const fence = FENCE_RE.exec(line);
    if (fence) {
      const ch = fence[1][0];
      const len = fence[1].length;
      const closeRe = new RegExp(`^ {0,3}${ch}{${len},}[ \\t]*$`);
      const buf = [line];
      i++;
      while (i < n) {
        buf.push(lines[i]);
        if (closeRe.test(lines[i])) {
          i++;
          break;
        }
        i++;
      }
      blocks.push({ kind: "code", text: buf.join("\n") });
      continue;
    }

    // 2. 独立数学公式 $$ ... $$ 或 \[ ... \]
    if (/^ {0,3}\$\$/.test(line)) {
      const buf = [line];
      const singleLine = /^ {0,3}\$\$[\s\S]+\$\$[ \t]*$/.test(line) && line.trim().length > 2;
      i++;
      if (!singleLine) {
        while (i < n) {
          buf.push(lines[i]);
          if (/\$\$[ \t]*$/.test(lines[i])) {
            i++;
            break;
          }
          i++;
        }
      }
      blocks.push({ kind: "math", text: buf.join("\n") });
      continue;
    }
    if (/^ {0,3}\\\[\s*$/.test(line)) {
      const buf = [line];
      i++;
      while (i < n) {
        buf.push(lines[i]);
        if (/\\\][ \t]*$/.test(lines[i])) {
          i++;
          break;
        }
        i++;
      }
      blocks.push({ kind: "math", text: buf.join("\n") });
      continue;
    }

    // 3. <details>...</details>
    if (/^ {0,3}<details\b/i.test(line)) {
      const buf = [line];
      i++;
      if (!/<\/details>/i.test(line)) {
        while (i < n) {
          buf.push(lines[i]);
          if (/<\/details>/i.test(lines[i])) {
            i++;
            break;
          }
          i++;
        }
      }
      blocks.push({ kind: "details", text: buf.join("\n") });
      continue;
    }

    // 4. 标题
    const h = HEADING_RE.exec(line);
    if (h) {
      blocks.push({ kind: "heading", depth: h[1].length, text: line });
      i++;
      continue;
    }

    // 5. 分割线
    if (HR_RE.test(line)) {
      blocks.push({ kind: "hr", text: line });
      i++;
      continue;
    }

    // 6. 引用块
    if (/^ {0,3}>/.test(line)) {
      const buf = [line];
      i++;
      while (i < n && lines[i].trim() && (/^ {0,3}>/.test(lines[i]) || !HEADING_RE.test(lines[i]))) {
        if (!/^ {0,3}>/.test(lines[i]) && (FENCE_RE.test(lines[i]) || HR_RE.test(lines[i]))) break;
        buf.push(lines[i]);
        i++;
      }
      blocks.push({ kind: "quote", text: buf.join("\n") });
      continue;
    }

    // 7. 表格
    if (TABLE_RE.test(line) && i + 1 < n && /^ {0,3}\|?[\s:-]+\|/.test(lines[i + 1])) {
      const buf = [line];
      i++;
      while (i < n && lines[i].trim() && lines[i].includes("|")) {
        buf.push(lines[i]);
        i++;
      }
      blocks.push({ kind: "table", text: buf.join("\n") });
      continue;
    }

    // 8. 列表（包含缩进续行及松散列表）
    if (LIST_RE.test(line)) {
      const buf = [line];
      i++;
      while (i < n) {
        const cur = lines[i];
        if (!cur.trim()) {
          // 空行后面如果还是列表项或缩进块，继续算同一个列表
          if (i + 1 < n && (LIST_RE.test(lines[i + 1]) || /^ {2,}|\t/.test(lines[i + 1]))) {
            buf.push(cur);
            i++;
            continue;
          }
          break;
        }
        if (FENCE_RE.test(cur) || HEADING_RE.test(cur) || HR_RE.test(cur)) break;
        if (LIST_RE.test(cur) || /^ {2,}|\t/.test(cur)) {
          buf.push(cur);
          i++;
          continue;
        }
        // 紧跟在列表项后的续行
        buf.push(cur);
        i++;
      }
      blocks.push({ kind: "list", text: buf.join("\n") });
      continue;
    }

    // 9. 普通段落（遇到空行、标题、围栏、分割线、引用、列表、表格、公式时结束）
    const buf = [line];
    i++;
    while (i < n) {
      const cur = lines[i];
      if (!cur.trim()) break;
      if (
        FENCE_RE.test(cur) ||
        HEADING_RE.test(cur) ||
        HR_RE.test(cur) ||
        /^ {0,3}>/.test(cur) ||
        /^ {0,3}\$\$/.test(cur) ||
        /^ {0,3}\\\[\s*$/.test(cur) ||
        /^ {0,3}<details\b/i.test(cur) ||
        LIST_RE.test(cur) ||
        (TABLE_RE.test(cur) && i + 1 < n && /^ {0,3}\|?[\s:-]+\|/.test(lines[i + 1]))
      ) {
        break;
      }
      buf.push(cur);
      i++;
    }
    blocks.push({ kind: "paragraph", text: buf.join("\n") });
  }

  return blocks;
}

export type BilingualRow =
  | { kind: "shared"; md: string }
  | { kind: "heading"; en: string; zh: string }
  | { kind: "pair"; en: string; zh: string };

const normCode = (s: string) => s.replace(/\r\n?/g, "\n").trim();

/** 去掉围栏语言、注释、空白和引号差异后的代码骨架：只有注释被翻译过的两份代码骨架相同 */
function codeSkeleton(s: string): string {
  return s
    .replace(/^ {0,3}(?:`{3,}|~{3,}).*$/gm, "")
    .replace(/\/\*[\s\S]*?\*\//g, "")
    .replace(/^\s*"""[\s\S]*?"""/gm, "")
    .replace(/(^|\s)(?:\/\/|#(?!include|define|if|endif|else|pragma)|;;|--\s).*$/gm, "$1")
    .replace(/["'`“”‘’]/g, '"')
    .replace(/\s+/g, "");
}

/** 行数相同、不同的几行在中文版里都带汉字（字符串、标签文字被翻译了），并且至少三分之一的行原样相同：看中文版那份就够 */
function onlyTextTranslated(en: string, zh: string): boolean {
  const a = normCode(en).split("\n");
  const b = normCode(zh).split("\n");
  if (a.length !== b.length) return false;
  let same = 0;
  let total = 0;
  for (let i = 1; i < a.length - 1; i++) {
    const x = a[i]!.trim();
    const y = b[i]!.trim();
    if (!x && !y) continue;
    total++;
    if (x === y) same++;
    else if (!/[\u3400-\u9fff]/.test(y)) return false;
  }
  return same > 0 && same * 3 >= total;
}

/** 四分之三以上的词相同（例如两版教材里提交说明的大小写、时态不同）：重复显示没有意义 */
function mostlySameWords(en: string, zh: string): boolean {
  const words = (s: string) => s.toLowerCase().match(/[a-z0-9_]+/g) ?? [];
  const a = words(en);
  const b = words(zh);
  if (a.length < 6 || b.length < 6) return false;
  const left = new Map<string, number>();
  for (const w of a) left.set(w, (left.get(w) ?? 0) + 1);
  let same = 0;
  for (const w of b) {
    const n = left.get(w) ?? 0;
    if (n > 0) {
      same++;
      left.set(w, n - 1);
    }
  }
  return same * 8 >= (a.length + b.length) * 3;
}

/** 两个块是否几乎相同（例如代码、独立公式、纯分割线），对照时只展示一次不重复 */
function isSharedBlock(a: MdBlock, b: MdBlock): boolean {
  if (a.kind !== b.kind) return false;
  if (a.kind === "hr") return true;
  if (a.kind === "paragraph") {
    // 两边一字不差的短行（文件名、命令）
    if (normCode(a.text) === normCode(b.text)) return true;
    // 单独成段的配图：英文页用 img/en/ 下的同名图，对照时只留中文那张
    const pic = (t: string) => /^!\[[^\]]*\]\((\S+?)\)$/.exec(t.trim())?.[1].replace("/img/en/", "/img/");
    const url = pic(a.text);
    return !!url && url === pic(b.text);
  }
  if (a.kind === "details") {
    // 里面只有一段代码、标题又一样的折叠块（「Python」）
    const code = (t: string) => /^<details><summary>([^<]*)<\/summary>\s*(```[\s\S]*?\n```)\s*<\/details>$/.exec(t.trim());
    const x = code(a.text);
    const y = code(b.text);
    return !!x && !!y && x[1] === y[1] && !/\n```[\s\S]*\n```/.test(x[2].slice(3)) && codeSkeleton(x[2]) === codeSkeleton(y[2]);
  }
  if (a.kind !== "code" && a.kind !== "math") return false;
  if (normCode(a.text) === normCode(b.text)) return true;
  if (a.kind === "math") return a.text.replace(/\s+/g, "") === b.text.replace(/\s+/g, "");
  const sk = codeSkeleton(a.text);
  return (sk.length >= 8 && sk === codeSkeleton(b.text)) || onlyTextTranslated(a.text, b.text) || mostlySameWords(a.text, b.text);
}

/** 对齐时用到的块特征，每块只算一次 */
interface Feature {
  block: MdBlock;
  /** 折算长度：一个汉字约等于 2.2 个英文字符 */
  size: number;
  /** 译文里照样会出现的记号：行内代码、数字、拉丁词、链接地址 */
  tokens: Set<string>;
  image: boolean;
}

const CJK_RE = /[\u3400-\u9fff\uff00-\uffef]/g;

function featureOf(block: MdBlock): Feature {
  const text = block.text;
  const prose = text.replace(/\]\([^)]*\)/g, "]").replace(/<[^>]+>/g, "");
  const cjk = (prose.match(CJK_RE) ?? []).length;
  const tokens = new Set<string>();
  for (const m of text.matchAll(/https?:\/\/[^\s)>"]+|[A-Za-z_][\w.-]*|\d+(?:\.\d+)?/g)) {
    const t = m[0].toLowerCase().replace(/[.\-/]+$/, "");
    if (t.length >= 2 || /\d/.test(t)) tokens.add(t);
  }
  return { block, size: Math.max(1, prose.length - cjk + cjk * 2.2), tokens, image: /^\s*(?:!\[|<img\b|<figure\b)/.test(text) };
}

const isVerbatim = (b: MdBlock) => b.kind === "code" || b.kind === "math";

/** 中文块里的记号有多少能在英文块里找到（0–1）；没有记号时返回 null */
function tokenOverlap(en: Feature, zh: Feature): number | null {
  if (!zh.tokens.size) return null;
  let hit = 0;
  for (const t of zh.tokens) if (en.tokens.has(t)) hit++;
  return hit / zh.tokens.size;
}

/** 一对一配对的代价，越小越像互为译文 */
function pairCost(en: Feature, zh: Feature): number {
  const a = en.block;
  const b = zh.block;
  if (isSharedBlock(a, b)) return -2;
  if (isVerbatim(a) !== isVerbatim(b)) return 8;
  if (a.kind === "hr" || b.kind === "hr") return 8;
  const overlap = tokenOverlap(en, zh);
  if (isVerbatim(a)) {
    if (a.kind !== b.kind) return 8;
    return 2.5 - 3.5 * (overlap ?? 0);
  }
  let cost = 0.9 * Math.min(2.5, Math.abs(Math.log(en.size / zh.size)));
  if (a.kind !== b.kind) cost += 1;
  if (en.image !== zh.image) cost += 2.5;
  // 记号越少越不可靠，按数量给权重
  if (overlap !== null) cost += (0.5 - overlap) * Math.min(1, zh.tokens.size / 3) * 2;
  return cost;
}

function mergeFeatures(list: Feature[]): Feature {
  if (list.length === 1) return list[0];
  const tokens = new Set<string>();
  let size = 0;
  for (const f of list) {
    size += f.size;
    for (const t of f.tokens) tokens.add(t);
  }
  return { block: list[0].block, size, tokens, image: list.every((f) => f.image) };
}

/** 单独成行（另一种语言没有对应段落）的代价；比硬配一段不相干的文字便宜，比并进相邻段落贵 */
const SKIP_COST = 2.2;
/** 多段并成一段的代价 */
const MERGE_COST = 0.7;
const MAX_MERGE = 3;

/**
 * 将同一小节内的英文块和中文块对齐成「上英下中」。
 * 动态规划求总代价最小的顺序对齐：一对一、一对多、多对一（译文拆段或并段），
 * 实在没有对应的块单独成行，不拖累后面的段落。
 */
function pairSection(enList: MdBlock[], zhList: MdBlock[]): BilingualRow[] {
  const m = enList.length;
  const k = zhList.length;
  if (!m) return zhList.map((z) => ({ kind: "pair", en: "", zh: z.text }));
  if (!k) return enList.map((e) => ({ kind: "pair", en: e.text, zh: "" }));

  const en = enList.map(featureOf);
  const zh = zhList.map(featureOf);
  const width = k + 1;
  const best = new Float64Array((m + 1) * width).fill(Infinity);
  const step = new Int32Array((m + 1) * width);
  best[0] = 0;
  const relax = (at: number, cost: number, de: number, dz: number) => {
    if (cost < best[at] - 1e-9) {
      best[at] = cost;
      step[at] = de * 8 + dz;
    }
  };
  const mergeable = (list: MdBlock[], from: number, n: number) => {
    for (let x = from; x < from + n; x++) if (isVerbatim(list[x]) || list[x].kind === "hr" || list[x].kind === "heading") return false;
    return true;
  };
  for (let i = 0; i <= m; i++) {
    for (let j = 0; j <= k; j++) {
      const at = i * width + j;
      const base = best[at];
      if (base === Infinity) continue;
      if (i < m && j < k) relax(at + width + 1, base + pairCost(en[i], zh[j]), 1, 1);
      if (i < m) relax(at + width, base + SKIP_COST, 1, 0);
      if (j < k) relax(at + 1, base + SKIP_COST, 0, 1);
      if (i < m && j < k) {
        for (let n = 2; n <= MAX_MERGE; n++) {
          const extra = MERGE_COST * (n - 1);
          if (i + n <= m && mergeable(enList, i, n) && mergeable(zhList, j, 1))
            relax(at + n * width + 1, base + extra + pairCost(mergeFeatures(en.slice(i, i + n)), zh[j]), n, 1);
          if (j + n <= k && mergeable(zhList, j, n) && mergeable(enList, i, 1))
            relax(at + width + n, base + extra + pairCost(en[i], mergeFeatures(zh.slice(j, j + n))), 1, n);
        }
      }
    }
  }

  const rows: BilingualRow[] = [];
  let i = m;
  let j = k;
  const join = (list: MdBlock[]) => list.map((b) => b.text).join("\n\n");
  while (i > 0 || j > 0) {
    const move = step[i * width + j];
    const de = move >> 3;
    const dz = move & 7;
    const es = enList.slice(i - de, i);
    const zs = zhList.slice(j - dz, j);
    if (de === 1 && dz === 1 && isSharedBlock(es[0], zs[0])) rows.push({ kind: "shared", md: zs[0].text });
    else rows.push({ kind: "pair", en: join(es), zh: join(zs) });
    i -= de;
    j -= dz;
  }
  return rows.reverse();
}

/**
 * 以标题为锚点，将英文与中文 Markdown 对齐为「上英下中」逐段结构。
 * 标题只在同层级之间配对；两边标题数不同时，优先配记号（数字、英文词）相同的，再比小节长度。
 */
export function alignBilingualBlocks(enBlocks: MdBlock[], zhBlocks: MdBlock[]): BilingualRow[] {
  const heads = (blocks: MdBlock[]) => {
    const list: { idx: number; depth: number; f: Feature; size: number }[] = [];
    blocks.forEach((b, idx) => {
      if (b.kind === "heading") list.push({ idx, depth: b.depth ?? 2, f: featureOf(b), size: 0 });
    });
    list.forEach((h, n) => {
      h.size = (list[n + 1]?.idx ?? blocks.length) - h.idx;
    });
    return list;
  };
  const enHeads = heads(enBlocks);
  const zhHeads = heads(zhBlocks);

  const m = enHeads.length;
  const k = zhHeads.length;
  const gain = (i: number, j: number): number => {
    const a = enHeads[i];
    const b = zhHeads[j];
    if (a.depth !== b.depth) return 0;
    const overlap = tokenOverlap(a.f, b.f);
    const sizes = Math.min(a.size, b.size) / Math.max(a.size, b.size);
    return 1 + (overlap === null ? 0 : overlap - 0.5) + 0.3 * sizes;
  };
  const dp: number[][] = Array.from({ length: m + 1 }, () => new Array(k + 1).fill(0));
  for (let i = m - 1; i >= 0; i--) {
    for (let j = k - 1; j >= 0; j--) {
      const g = gain(i, j);
      dp[i][j] = Math.max(dp[i + 1][j], dp[i][j + 1], g > 0 ? dp[i + 1][j + 1] + g : 0);
    }
  }
  const matched: [number, number][] = [];
  let i = 0;
  let j = 0;
  while (i < m && j < k) {
    const g = gain(i, j);
    if (g > 0 && dp[i][j] === dp[i + 1][j + 1] + g) {
      matched.push([enHeads[i].idx, zhHeads[j].idx]);
      i++;
      j++;
    } else if (dp[i + 1][j] >= dp[i][j + 1]) {
      i++;
    } else {
      j++;
    }
  }

  const rows: BilingualRow[] = [];
  let prevE = 0;
  let prevZ = 0;
  for (const [he, hz] of matched) {
    rows.push(...pairSection(enBlocks.slice(prevE, he), zhBlocks.slice(prevZ, hz)));
    rows.push({ kind: "heading", en: enBlocks[he].text, zh: zhBlocks[hz].text });
    prevE = he + 1;
    prevZ = hz + 1;
  }
  rows.push(...pairSection(enBlocks.slice(prevE), zhBlocks.slice(prevZ)));
  return rows;
}

function stripLeadingH1(blocks: MdBlock[]): MdBlock[] {
  if (blocks.length > 0 && blocks[0].kind === "heading" && blocks[0].depth === 1) return blocks.slice(1);
  return blocks;
}

/** 去掉英文对照标题里的 id 和锚点链接，避免和中文标题在目录（TOC）里重复 */
function stripHeadingAnchor(html: string): string {
  return html
    .replace(/(<h[1-6])\s+id="[^"]*"/g, "$1")
    .replace(/<a\s+class="anchor"[^>]*>#<\/a>/g, "");
}

/**
 * 渲染中英双语对照 HTML：上一段落为英文原文，下一段落为中文译文。
 * `renderMd` 需已完成 DOMPurify 净化与数学公式渲染。
 */
/** [文字][编号] 换成 [文字](网址)：定义在页尾，逐段渲染时会找不到 */
function inlineRefs(md: string): string {
  const defs = new Map<string, string>();
  for (const m of md.matchAll(/^ {0,3}\[([^\]^]+)\]:[ \t]+<?(\S+?)>?(?:[ \t]+["'(].*["')])?[ \t]*$/gm)) defs.set(m[1].toLowerCase(), m[2]);
  if (!defs.size) return md;
  return md.replace(/(^ {0,3}(`{3,})[\s\S]*?^ {0,3}\2[^\n]*$)|(`+)[^`]*\3|\[([^[\]]+)\]\[([^\]]*)\]/gm, (m, _f, _x, _t, text?: string, key?: string) => {
    const href = text === undefined ? undefined : defs.get((key || text).toLowerCase());
    return href ? `[${text}](${href})` : m;
  });
}

export function renderBilingualHtml(
  enMd: string,
  zhMd: string,
  renderMd: (md: string) => string,
  options?: { dropTitle?: boolean },
): string {
  // 脚注和 [文字][编号] 链接都是整页才配得齐的写法，拆成一段一段渲染之前先处理
  let enBlocks = splitMdBlocks(inlineRefs(footnotes(enMd)));
  let zhBlocks = splitMdBlocks(inlineRefs(footnotes(zhMd)));
  if (options?.dropTitle) {
    enBlocks = stripLeadingH1(enBlocks);
    zhBlocks = stripLeadingH1(zhBlocks);
  }
  const rows = alignBilingualBlocks(enBlocks, zhBlocks);
  return rows
    .map((row) => {
      if (row.kind === "shared") {
        return `<div class="bi-shared">${renderMd(row.md)}</div>`;
      }
      if (row.kind === "heading") {
        const enHtml = stripHeadingAnchor(renderMd(row.en));
        const zhHtml = renderMd(row.zh);
        return `<div class="bi-pair bi-heading"><div class="bi-en" lang="en">${enHtml}</div><div class="bi-zh" lang="zh-CN">${zhHtml}</div></div>`;
      }
      const enHtml = row.en ? `<div class="bi-en" lang="en">${renderMd(row.en)}</div>` : "";
      const zhHtml = row.zh ? `<div class="bi-zh" lang="zh-CN">${renderMd(row.zh)}</div>` : "";
      return `<div class="bi-pair">${enHtml}${zhHtml}</div>`;
    })
    .join("\n");
}
