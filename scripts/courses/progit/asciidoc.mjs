/**
 * 《Pro Git》用到的那部分 AsciiDoc → Markdown。只认这本书里实际出现的写法，不是通用转换器。
 * convert(source, ctx)：ctx 提供图片、交叉引用的处理和标题登记。
 */

const DELIM = /^(-{3,}|\.{4,}|={4,}|\*{4,}|_{4,}|\+{4,}|--|\|={3,})\s*$/;
const ATTR = /^\[(?!\[)(?:[^\[\]]|\[[^\]]*\])*\]\s*$/;
const HEADING = /^(={2,6})\s+(.*?)\s*$/;
const LIST = /^\s*(\*{1,5}|-|\.{1,5}|\d+\.)\s+(.*)$/;
const CALLOUT = /^<(\d+)>\s+(.*)$/;
const DEFN = /^(\S.*?)(::|;;)(?:\s+(.*))?$/;
const IMAGE = /^image::([^\[]+)\[(.*)\]\s*$/;
const CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩";
const CJK = /[\u3000-\u303f\u3400-\u9fff\uff00-\uffef“”‘’—…]/;

const isDefn = (l) => DEFN.test(l) && !/^(image|include)::/.test(l) && !/https?::/.test(l);
const isItem = (l) => LIST.test(l) || CALLOUT.test(l) || isDefn(l);

export function stripIndex(s) {
  return s
    .replace(/\(\(\((?:[^()]|\([^()]*\))*\)\)\)/g, "")
    .replace(/\(\(([^()\n]+)\)\)/g, "$1")
    .replace(/indexterm2:\[([^\],]*)[^\]]*\]/g, "$1")
    .replace(/indexterm:\[[^\]]*\]/g, "");
}

function joinLines(lines) {
  let out = "";
  for (const raw of lines) {
    let l = raw.trim();
    const br = / \+$/.test(l);
    if (br) l = l.slice(0, -2);
    if (!out) out = l;
    else if (out.endsWith("\n")) out += l;
    else out += (CJK.test(out.at(-1)) && CJK.test(l[0] ?? "") ? "" : " ") + l;
    if (br) out += "<br>\n";
  }
  return out.replace(/<br>\n$/, "");
}

/** 行内格式 */
export function inline(text, ctx) {
  const keep = [];
  const hold = (s) => `\u0001${keep.push(s) - 1}\u0002`;
  const code = (c) => {
    c = c.replace(/^\+([\s\S]*)\+$/, "$1").replace(/pass:\[([^\]]*)\]/g, "$1").replace(/\+\\\+/g, "++").replace(/(?<!\\)\\(?=[*_#`+])/g, "").replace(/\\--/g, "--").replace(/\{plus\}/g, "+");
    c = c.replace(/&lt;/g, "<").replace(/&gt;/g, ">");
    const tick = c.includes("`") ? "``" : "`";
    return hold(`${tick}${tick.length > 1 ? " " : ""}${c}${tick.length > 1 ? " " : ""}${tick}`);
  };
  let s = stripIndex(text);
  // 弯引号写法要在行内代码之前处理
  s = s.replace(/"`(?=\S)([\s\S]*?\S)`"/g, "“$1”").replace(/'`(?=\S)([\s\S]*?\S)`'/g, "‘$1’");
  s = s.replace(/``(.+?)``/g, (_, c) => code(c));
  s = s.replace(/`(\+[^`]*?\+|[^`]+)`/g, (_, c) => code(c));
  s = s.replace(/pass:\[([^\]]*)\]/g, (_, c) => hold(c.replace(/</g, "&lt;")));
  s = s.replace(/<<([^<>,\u0001\u0002]+?)(?:,\s*([^<>]*?))?>>/g, (_, a, t) => hold(ctx.xref(a.trim(), t ? inline(t, ctx) : "")));
  s = s.replace(/(?:link:)?\b((?:https?|mailto|ftp):[^\s\[\]<>（）。，、]+)\[([^\]]*)\]/g, (_, url, label) => {
    const t = label.replace(/\^$/, "").replace(/^"(.*)"$/, "$1").trim();
    return hold(t ? `[${inline(t, ctx)}](${url})` : `<${url}>`);
  });
  s = s.replace(/link:([^\s\[\]]+)\[([^\]]*)\]/g, (_, url, label) => hold(`[${inline(label.replace(/\^$/, ""), ctx)}](${url})`));
  s = s.replace(/\bhttps?:\/\/[A-Za-z0-9\-._~:/?#@!$&'()*+,;=%]*[A-Za-z0-9\-_~/#@$&*+=%]/g, (u) => hold(`<${u}>`));
  s = s.replace(/\{nbsp\}/g, " ").replace(/\{plus\}/g, "+");
  s = s.replace(/<br>/g, () => hold("<br>"));
  s = s.replace(/\\(?=[<*_#\[{+-])/g, "\u0003"); // AsciiDoc 的反斜杠转义
  s = s.replace(/(?<![\w+])\+(?![\s+])([^+\n]*?[^\s+])\+(?![\w+])/g, "$1");
  s = s.replace(/(^|\s)--(?=\s|$)/g, "$1—").replace(/(\w)--(?=\w)/g, "$1—").replace(/(^|\s)->(?=\s|$)/g, "$1→").replace(/(^|\s)=>(?=\s|$)/g, "$1⇒").replace(/\.\.\./g, "…").replace(/\(C\)/g, "©");
  s = s.replace(/\u0003--/g, "--");
  s = s.replace(/\*\*(?=\S)([\s\S]*?\S)\*\*/g, "\u0004$1\u0005").replace(/__(?=\S)([\s\S]*?\S)__/g, "\u0006$1\u0007");
  s = s.replace(/(?<![\w*\u0003])\*(?![\s*])([^*\n]*?[^\s*\u0003])\*(?![\w*])/g, "\u0004$1\u0005");
  s = s.replace(/(?<![\w\u0003])_(?![\s_])([^\n]*?[^\s\u0003])_(?!\w)/g, "\u0006$1\u0007");
  s = s.replace(/&(?![a-z]+;|#\d+;)/g, "&").replace(/</g, "&lt;").replace(/\$/g, "\\$").replace(/~/g, "\\~").replace(/\*/g, "\\*");
  s = s.replace(/\u0003([*_#\[])/g, "\\$1").replace(/\u0003/g, "").replace(/\\\\\*/g, "\\*");
  s = s.replace(/[\u0004\u0005]/g, "**").replace(/[\u0006\u0007]/g, "*");
  for (let i = 0; i < 3 && s.includes("\u0001"); i++) s = s.replace(/\u0001(\d+)\u0002/g, (_, n) => keep[+n]);
  return s;
}

const quote = (md) => md.split("\n").map((l) => (l ? `> ${l}` : ">")).join("\n");
const indent = (md, n) => md.split("\n").map((l) => (l ? " ".repeat(n) + l : l)).join("\n");

function fence(body, lang) {
  let f = "```";
  while (body.some((l) => l.trimStart().startsWith(f))) f += "`";
  const text = body.map((l) => l.replace(/\s*<(\d+)>\s*$/, (_, n) => `  ${CIRCLED[n - 1]}`)).join("\n").replace(/^\n+|\s+$/g, "");
  return `${f}${lang}\n${text}\n${f}`;
}

export function convert(source, ctx) {
  const lines = source.replace(/\r\n?/g, "\n").split("\n");
  return blocks(lines, ctx).filter(Boolean).join("\n\n");
}

/** 从 i 开始读一个块（连同它前面的属性行），返回 [markdown, 下一行] */
function block(lines, i, ctx, meta = {}) {
  const n = lines.length;
  while (i < n) {
    const line = lines[i].replace(/\s+$/, "");
    let m;
    if (!line) i++;
    else if (/^\/{4,}$/.test(line)) {
      i++;
      while (i < n && lines[i].trim() !== line) i++;
      i++;
    } else if (/^\/\/(?!\/)/.test(line) || /^(ifdef|ifndef|endif)::/.test(line) || /^<<<\s*$/.test(line) || /^:[\w-]+:/.test(line) || (!stripIndex(line).trim() && line.includes("(("))) i++;
    else if ((m = /^\[\[([^\],]+)(?:,[^\]]*)?\]\]\s*$/.exec(line)) || (m = /^\[#([^\],.]+)\]\s*$/.exec(line))) {
      (meta.anchors ??= []).push(m[1]);
      i++;
    } else if (ATTR.test(line)) {
      meta.attr = line.slice(1, -1);
      i++;
    } else if (/^\.(?![ .])/.test(line)) {
      meta.title = line.slice(1);
      i++;
    } else break;
  }
  if (i >= n) return ["", n];
  const line = lines[i].replace(/\s+$/, "");
  const attr = meta.attr ?? "";
  const admon = /^(NOTE|TIP|WARNING|IMPORTANT|CAUTION)\b/.exec(attr)?.[1];
  const title = meta.title ? `**${inline(meta.title, ctx)}**` : "";
  const admonish = (body) => quote(`**${ctx.words[admon]}${meta.title ? (ctx.lang === "zh" ? "：" : ": ") + inline(meta.title, ctx) : ""}**\n\n${body}`);
  const titled = (md) => (title ? `${title}\n\n${md}` : md);
  let m;

  if ((m = HEADING.exec(line))) {
    return [ctx.heading(m[1].length, inline(m[2], ctx), m[2], meta.anchors ?? []), i + 1];
  }
  if ((m = DELIM.exec(line))) {
    const d = m[1];
    let j = i + 1;
    while (j < n && lines[j].replace(/\s+$/, "") !== d) j++;
    if (j >= n) ctx.problem(`没有结束的 ${d}：${lines[i + 1]}`);
    const body = lines.slice(i + 1, j);
    let md;
    if (d.startsWith("---") || d.startsWith("....")) {
      const lang = /^source\s*,\s*([\w+-]+)/.exec(attr)?.[1] ?? "";
      md = fence(body, lang || "text");
      md = admon ? admonish(md) : titled(md);
    } else if (d.startsWith("|=")) md = titled(table(body, attr, meta.anchors, ctx));
    else if (d.startsWith("++++")) md = body.join("\n");
    else {
      const inner = blocks(body, ctx).filter(Boolean).join("\n\n");
      md = admon ? admonish(inner) : d.startsWith("____") ? quote(inner) : d.startsWith("****") ? quote(`${title}\n\n${inner}`) : titled(inner);
    }
    return [md, j + 1];
  }
  if ((m = IMAGE.exec(line))) {
    return [ctx.image(m[1], meta.title ?? m[2].split(",")[0].replace(/^"(.*)"$/, "$1"), !!meta.title, meta.anchors ?? [], (s) => inline(s, ctx)), i + 1];
  }
  if (isItem(line)) {
    const [md, j] = list(lines, i, ctx);
    return [titled(md), j];
  }
  if (/^\s+\S/.test(line)) {
    let j = i;
    while (j < n && lines[j].trim()) j++;
    const body = lines.slice(i, j);
    const pad = Math.min(...body.map((l) => /^\s*/.exec(l)[0].length));
    return [titled(fence(body.map((l) => l.slice(pad)), "text")), j];
  }
  // 段落
  let j = i;
  const para = [];
  while (j < n) {
    const l = lines[j].replace(/\s+$/, "");
    if (!l) break;
    if (j > i && (DELIM.test(l) || ATTR.test(l) || l === "+" || IMAGE.test(l) || /^\[\[[^\]]+\]\]$/.test(l))) break;
    if (!/^\/\/(?!\/)/.test(l)) para.push(l);
    j++;
  }
  let text = joinLines(para);
  const lead = /^(NOTE|TIP|WARNING|IMPORTANT|CAUTION):\s+/.exec(text);
  if (lead) return [quote(`**${ctx.words[lead[1]]}**\n\n${inline(text.slice(lead[0].length), ctx)}`), j];
  text = inline(text, ctx);
  if (!text.trim()) return ["", j];
  text = text.replace(/^(#{1,6}\s|[-+]\s)/, "\\$1").replace(/^(\d+)\. /, "$1\\. ").replace(/^>/, "&gt;");
  return [admon ? admonish(text) : titled(text), j];
}

function blocks(lines, ctx) {
  const out = [];
  let i = 0;
  while (i < lines.length) {
    const [md, j] = block(lines, i, ctx);
    out.push(md);
    i = j;
  }
  return out;
}

function list(lines, i, ctx) {
  const n = lines.length;
  const parse = (l) => {
    let m;
    if ((m = CALLOUT.exec(l))) return { key: "callout", text: m[2], mark: CIRCLED[m[1] - 1] };
    if ((m = LIST.exec(l))) return { key: /^\d/.test(m[1]) ? "1." : m[1], text: m[2], ordered: /^[\d.]/.test(m[1]) };
    if (isDefn(l)) {
      m = DEFN.exec(l);
      return { key: m[2], text: m[3] ?? "", term: m[1] };
    }
    return null;
  };
  const stack = []; // { key, width, count }
  let out = "";
  while (i < n) {
    const item = parse(lines[i]);
    if (!item) break;
    let level = stack.findIndex((s) => s.key === item.key);
    if (level < 0) level = stack.push({ key: item.key, width: item.ordered ? 3 : 2, count: 0 }) - 1;
    else stack.length = level + 1;
    const cur = stack[level];
    cur.count++;
    const pad = stack.slice(0, level).reduce((a, s) => a + s.width, 0);
    const marker = item.ordered ? `${cur.count}. ` : "- ";
    cur.width = marker.length;
    i++;
    const text = item.text ? [item.text] : [];
    while (i < n && lines[i].trim() && !parse(lines[i]) && !DELIM.test(lines[i].trimEnd()) && !ATTR.test(lines[i].trimEnd()) && lines[i].trim() !== "+" && !IMAGE.test(lines[i])) text.push(lines[i++]);
    let body = inline(joinLines(text), ctx);
    if (item.mark) body = `${item.mark} ${body}`;
    if (item.term) body = `**${inline(item.term, ctx)}**${body ? `${ctx.lang === "zh" ? "：" : ": "}${body}` : ""}`;
    const parts = [];
    while (i < n && lines[i].trim() === "+") {
      const [md, j] = block(lines, i + 1, ctx);
      if (md) parts.push(md);
      i = j;
    }
    out += `${out ? "\n" : ""}${" ".repeat(pad)}${marker}${body}`;
    for (const p of parts) out += `\n\n${indent(p, pad + marker.length)}\n`;
    // 项目之间允许空行和注释
    let j = i;
    while (j < n && (!lines[j].trim() || !stripIndex(lines[j]).trim() || /^\/\/(?!\/)/.test(lines[j]))) j++;
    if (j < n && parse(lines[j])) i = j;
    else if (j < n && lines[j].trim() === "+") {
      // 空行后的 + ：接到上层项目
      const [md, k] = block(lines, j + 1, ctx);
      out += `\n\n${indent(md, pad)}\n`;
      i = k;
    } else break;
  }
  return [out.replace(/\n{3,}/g, "\n\n").replace(/\n+$/, ""), i];
}

function table(body, attr, anchors, ctx) {
  const text = body.join("\n").trim();
  const cols = /cols="([^"]+)"/.exec(attr)?.[1].split(",").length ?? (text.split("\n")[0].match(/(?<!\\)\|/g) ?? []).length;
  const cells = text
    .split(/(?<!\\)\|/)
    .slice(1)
    .map((c) => inline(joinLines(c.trim().split("\n")), ctx).replace(/(?<!\\)\|/g, "\\|"));
  const rows = [];
  for (let i = 0; i < cells.length; i += cols) rows.push(cells.slice(i, i + cols));
  if (cells.length % cols) ctx.problem(`表格格子数不齐：${cells.length}/${cols} ${cells[0]}`);
  const row = (r) => `| ${Array.from({ length: cols }, (_, k) => r[k] || " ").join(" | ")} |`;
  return ctx.table([row(rows[0]), row(Array(cols).fill("---")), ...rows.slice(1).map(row)].join("\n"), anchors ?? []);
}
