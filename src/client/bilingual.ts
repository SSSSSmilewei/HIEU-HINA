import { useCallback, useEffect, useState } from "react";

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

/** 两个块是否几乎相同（例如代码、独立公式、纯分割线），对照时只展示一次不重复 */
function isSharedBlock(a: MdBlock, b: MdBlock): boolean {
  if (a.kind === "hr" && b.kind === "hr") return true;
  if ((a.kind === "code" && b.kind === "code") || (a.kind === "math" && b.kind === "math")) {
    return normCode(a.text) === normCode(b.text);
  }
  return false;
}

/** 将同一小节内的英文块和中文块按顺序对齐成「上英下中」 */
function pairSection(enList: MdBlock[], zhList: MdBlock[]): BilingualRow[] {
  const rows: BilingualRow[] = [];
  if (!enList.length && !zhList.length) return rows;
  if (!enList.length) {
    for (const z of zhList) rows.push({ kind: "pair", en: "", zh: z.text });
    return rows;
  }
  if (!zhList.length) {
    for (const e of enList) rows.push({ kind: "pair", en: e.text, zh: "" });
    return rows;
  }

  // 先用相同的 code/math 块做锚点切分，保证代码块绝不漂移错位
  const anchors: [number, number][] = [];
  let zi = 0;
  for (let ei = 0; ei < enList.length; ei++) {
    const eb = enList[ei];
    if (eb.kind !== "code" && eb.kind !== "math") continue;
    for (let j = zi; j < zhList.length; j++) {
      if (isSharedBlock(eb, zhList[j])) {
        anchors.push([ei, j]);
        zi = j + 1;
        break;
      }
    }
  }

  const pairSpan = (es: MdBlock[], zs: MdBlock[]) => {
    const m = es.length;
    const k = zs.length;
    if (m === 0 && k === 0) return;
    if (m === 0) {
      for (const z of zs) rows.push({ kind: "pair", en: "", zh: z.text });
      return;
    }
    if (k === 0) {
      for (const e of es) rows.push({ kind: "pair", en: e.text, zh: "" });
      return;
    }
    if (m === k) {
      for (let idx = 0; idx < m; idx++) {
        if (isSharedBlock(es[idx], zs[idx])) rows.push({ kind: "shared", md: zs[idx].text });
        else rows.push({ kind: "pair", en: es[idx].text, zh: zs[idx].text });
      }
      return;
    }
    // 块数略有差异时按比例逐段配对，保持上英下中且不把整篇拆成上下两半
    const count = Math.min(m, k);
    for (let g = 0; g < count; g++) {
      const eStart = Math.floor((g * m) / count);
      const eEnd = Math.floor(((g + 1) * m) / count);
      const zStart = Math.floor((g * k) / count);
      const zEnd = Math.floor(((g + 1) * k) / count);
      const enMd = es
        .slice(eStart, eEnd)
        .map((b) => b.text)
        .join("\n\n");
      const zhMd = zs
        .slice(zStart, zEnd)
        .map((b) => b.text)
        .join("\n\n");
      rows.push({ kind: "pair", en: enMd, zh: zhMd });
    }
  };

  let prevE = 0;
  let prevZ = 0;
  for (const [ae, az] of anchors) {
    pairSpan(enList.slice(prevE, ae), zhList.slice(prevZ, az));
    rows.push({ kind: "shared", md: zhList[az].text });
    prevE = ae + 1;
    prevZ = az + 1;
  }
  pairSpan(enList.slice(prevE), zhList.slice(prevZ));
  return rows;
}

/**
 * 以标题为锚点（LCS 匹配同层级标题），将英文与中文 Markdown 对齐为「上英下中」逐段结构。
 */
export function alignBilingualBlocks(enBlocks: MdBlock[], zhBlocks: MdBlock[]): BilingualRow[] {
  const enHeads: { idx: number; depth: number }[] = [];
  const zhHeads: { idx: number; depth: number }[] = [];
  enBlocks.forEach((b, idx) => {
    if (b.kind === "heading") enHeads.push({ idx, depth: b.depth ?? 2 });
  });
  zhBlocks.forEach((b, idx) => {
    if (b.kind === "heading") zhHeads.push({ idx, depth: b.depth ?? 2 });
  });

  // 同层级标题做 LCS 对齐
  const m = enHeads.length;
  const k = zhHeads.length;
  const dp: number[][] = Array.from({ length: m + 1 }, () => new Array(k + 1).fill(0));
  for (let i = m - 1; i >= 0; i--) {
    for (let j = k - 1; j >= 0; j--) {
      if (enHeads[i].depth === zhHeads[j].depth) dp[i][j] = dp[i + 1][j + 1] + 1;
      else dp[i][j] = Math.max(dp[i + 1][j], dp[i][j + 1]);
    }
  }
  const matched: [number, number][] = [];
  let i = 0;
  let j = 0;
  while (i < m && j < k) {
    if (enHeads[i].depth === zhHeads[j].depth && dp[i][j] === dp[i + 1][j + 1] + 1) {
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
export function renderBilingualHtml(
  enMd: string,
  zhMd: string,
  renderMd: (md: string) => string,
  options?: { dropTitle?: boolean },
): string {
  let enBlocks = splitMdBlocks(enMd);
  let zhBlocks = splitMdBlocks(zhMd);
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
