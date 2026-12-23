/**
 * 查词：网页和客户端共用的规则（Flutter 端照抄同样的规则，见 docs/annotations.md 3.3）。
 *
 * 词典是 scripts/dict.py 生成的静态分片 /dict/<分片>.json（ECDICT 精简版，MIT 许可）：
 * - 分片名取小写词的前两个字符，a-z 以外的记 _，不足两个字符补 _；
 * - 每片是 { 小写词: 条目 }；条目是 DictEntry，或者变形词 { l: 原形 }（查到后跳转一次）。
 */

export interface DictEntry {
  /** 原词（保留大小写） */
  w: string;
  /** 音标 */
  p?: string;
  /** 中文释义，\n 分行 */
  t: string;
  /** 英文释义，\n 分行 */
  d?: string;
  /** 考试标签，空格分隔：zk gk cet4 cet6 ky toefl ielts gre */
  g?: string;
  /** ECDICT 变形串：p:过去式/d:过去分词/i:现在分词/3:三单/s:复数/r:比较级/t:最高级/0:原形/1:变形类型 */
  x?: string;
  /** 词频排名，越小越常见；没有就是 0 或缺省 */
  r?: number;
}

export type DictShard = Record<string, DictEntry | { l: string }>;

/** 查词结果：entry 是最终的词条；from 是用户查的那个形式（跳转过原形时和 entry.w 不同） */
export interface Lookup {
  query: string;
  entry: DictEntry;
  /** 用户查的是变形，比如 went → go；这里写变形说明，比如“go 的过去式” */
  formNote?: string;
}

/** 规范化：去掉两端标点和空白，压缩中间空白，弯引号换直引号，转小写 */
export function normalizeWord(raw: string): string {
  return raw
    .replace(/[‘’ʼ]/g, "'")
    .replace(/[‐-—]/g, "-")
    .replace(/\s+/g, " ")
    .trim()
    .replace(/^[^A-Za-z]+|[^A-Za-z]+$/g, "")
    .toLowerCase();
}

/** 选中的文字是不是能查的英文：1–3 个英文单词，总长不超过 48 */
export function isLookupable(raw: string): boolean {
  const core = raw.trim().replace(/^[\s"'“”‘’(\[{<«]+|[\s"'“”‘’)\]}>».,;:!?…]+$/g, "");
  if (!/^[A-Za-z\u2018\u2019'\- ]+$/.test(core)) return false;
  const w = normalizeWord(raw);
  return w.length > 0 && w.length <= 48 && /^[a-z][a-z'-]*( [a-z][a-z'-]*){0,2}$/.test(w);
}

export function shardOf(key: string): string {
  let s = "";
  for (const ch of key.slice(0, 2)) s += ch >= "a" && ch <= "z" ? ch : "_";
  return s.padEnd(2, "_");
}

export const DICT_BASE = "/dict";

export function shardUrl(key: string, base = DICT_BASE): string {
  return `${base}/${shardOf(key)}.json`;
}

const FORM_LABEL: Record<string, string> = {
  p: "过去式",
  d: "过去分词",
  i: "现在分词",
  "3": "第三人称单数",
  s: "复数",
  r: "比较级",
  t: "最高级",
};

/** 变形串拆成 [{ 类型中文名, 词 }]，不含 0（原形）和 1（变形类型） */
export function parseForms(x: string | undefined): { label: string; word: string; kind: string }[] {
  if (!x) return [];
  const out: { label: string; word: string; kind: string }[] = [];
  for (const part of x.split("/")) {
    const i = part.indexOf(":");
    if (i < 0) continue;
    const k = part.slice(0, i);
    const v = part.slice(i + 1);
    if (FORM_LABEL[k] && v) out.push({ label: FORM_LABEL[k], word: v, kind: k });
  }
  return out;
}

/** 这个词条本身是不是另一个词的变形：返回 { lemma, label }，比如 running → run 的现在分词 */
export function lemmaOf(entry: DictEntry): { lemma: string; label: string } | null {
  if (!entry.x) return null;
  let lemma = "";
  let kinds = "";
  for (const part of entry.x.split("/")) {
    if (part.startsWith("0:")) lemma = part.slice(2);
    if (part.startsWith("1:")) kinds = part.slice(2);
  }
  if (!lemma || lemma.toLowerCase() === entry.w.toLowerCase()) return null;
  const label = [...kinds].map((k) => FORM_LABEL[k]).filter(Boolean).join("、");
  return { lemma, label: label || "变形" };
}

const TAG_LABEL: Record<string, string> = {
  zk: "中考",
  gk: "高考",
  cet4: "四级",
  cet6: "六级",
  ky: "考研",
  toefl: "托福",
  ielts: "雅思",
  gre: "GRE",
};

export function tagLabels(g: string | undefined): string[] {
  return (g ?? "")
    .split(/\s+/)
    .filter((t) => TAG_LABEL[t])
    .map((t) => TAG_LABEL[t]);
}

/** 按词频给一个难度说明 */
export function rankLabel(r: number | undefined): string | null {
  if (!r) return null;
  if (r <= 2000) return "常用";
  if (r <= 8000) return "较常用";
  if (r <= 20000) return "较少见";
  return "少见";
}

/** 中文释义拆成 [{ 词性, 释义 }] */
export function splitTranslation(t: string): { pos: string; text: string }[] {
  return t
    .split("\n")
    .map((line) => line.trim())
    .filter(Boolean)
    .map((line) => {
      const m = /^([a-z]+\.|\[[^\]]+\])\s*(.*)$/.exec(line);
      return m ? { pos: m[1], text: m[2] } : { pos: "", text: line };
    });
}

/**
 * 在分片里查一个词。get 负责取分片（网页用 fetch + 缓存，测试直接给对象）。
 * 顺序：原样 → 变形跳转 → 去掉常见后缀猜原形（-s、-es、-ed、-ing、-ies、-'s）。
 */
export async function lookupWith(raw: string, get: (shard: string) => Promise<DictShard | null>): Promise<Lookup | null> {
  const query = normalizeWord(raw);
  if (!query) return null;
  const find = async (key: string): Promise<{ entry: DictEntry; via?: string } | null> => {
    const shard = await get(shardOf(key));
    const hit = shard?.[key];
    if (!hit) return null;
    if ("l" in hit) {
      const target = (await get(shardOf(hit.l)))?.[hit.l];
      return target && !("l" in target) ? { entry: target, via: hit.l } : null;
    }
    return { entry: hit };
  };
  const direct = await find(query);
  if (direct) {
    if (direct.via) return { query, entry: direct.entry, formNote: formNoteFor(query, direct.entry) };
    return { query, entry: direct.entry };
  }
  for (const guess of guesses(query)) {
    const hit = await find(guess);
    if (hit) return { query, entry: hit.entry, formNote: formNoteFor(query, hit.entry) ?? `${hit.entry.w} 的变形` };
  }
  // 连字符复合词（higher-order、non-pure）：词典里没有就按各部分拼出释义
  if (query.includes("-")) {
    const parts = query.split("-").filter(Boolean);
    if (parts.length >= 2 && parts.length <= 4) {
      const lines: string[] = [];
      for (const part of parts) {
        const pre = PREFIX_MEANING[part];
        if (pre) {
          lines.push(`${part}-：${pre}`);
          continue;
        }
        const hit = part.length > 1 ? await lookupWith(part, get) : null;
        if (!hit) return null;
        lines.push(`${part}：${shortMeaning(hit.entry.t)}`);
      }
      return { query, entry: { w: query, t: lines.join("\n") }, formNote: "复合词，按各部分拼出，仅供参考" };
    }
  }
  return null;
}

/** 复合词里常见的前缀（词典里的单字释义不合适，单独给） */
const PREFIX_MEANING: Record<string, string> = {
  pre: "预先，之前",
  non: "非，不",
  re: "重新，再",
  sub: "子，次，下",
  multi: "多",
  self: "自己，自我",
  co: "共同，协同",
  un: "不，未",
  anti: "反，抗",
  semi: "半",
  inter: "相互，之间",
  over: "过度，超过",
  under: "不足，在下",
  out: "向外，超出",
  mid: "中间",
  post: "之后",
  cross: "交叉，跨",
  meta: "元，关于自身的",
  de: "去除，相反",
  mis: "错误地",
};

/** 释义的第一条的前几个义项，去掉词性和 [计] 之类的标记 */
function shortMeaning(t: string): string {
  const first = splitTranslation(t)[0]?.text ?? t;
  return first.split(/[,，;；]/).slice(0, 2).join("，").replace(/\s+/g, " ").trim().slice(0, 24);
}

function formNoteFor(query: string, entry: DictEntry): string | undefined {
  const f = parseForms(entry.x).filter((x) => x.word.toLowerCase() === query);
  if (!f.length) return undefined;
  return `${entry.w} 的${[...new Set(f.map((x) => x.label))].join("、")}`;
}

/** 去后缀猜原形 */
export function guesses(w: string): string[] {
  const out: string[] = [];
  const add = (s: string) => s.length > 1 && s !== w && !out.includes(s) && out.push(s);
  if (w.endsWith("'s")) add(w.slice(0, -2));
  if (w.endsWith("s'")) add(w.slice(0, -1));
  if (w.endsWith("ies")) add(`${w.slice(0, -3)}y`);
  if (w.endsWith("ves")) {
    add(`${w.slice(0, -3)}f`);
    add(`${w.slice(0, -3)}fe`);
  }
  if (w.endsWith("es")) add(w.slice(0, -2));
  if (w.endsWith("s")) add(w.slice(0, -1));
  if (w.endsWith("ied")) add(`${w.slice(0, -3)}y`);
  if (w.endsWith("ed")) {
    add(w.slice(0, -2));
    add(w.slice(0, -1));
    if (/(.)\1ed$/.test(w)) add(w.slice(0, -3));
  }
  if (w.endsWith("ing")) {
    add(w.slice(0, -3));
    add(`${w.slice(0, -3)}e`);
    if (/(.)\1ing$/.test(w)) add(w.slice(0, -4));
  }
  if (w.endsWith("ly")) add(w.slice(0, -2));
  if (w.includes("-")) add(w.replace(/-/g, ""));
  return out;
}

/** 从一段文字里取出包含选中词的那一句（加生词时存作语境），最长 300 字 */
export function sentenceAround(text: string, start: number, end: number): string {
  const stops = /[.!?。！？\n]/;
  let a = start;
  while (a > 0 && !stops.test(text[a - 1])) a--;
  let b = end;
  while (b < text.length && !stops.test(text[b])) b++;
  if (b < text.length) b++;
  let s = text.slice(a, b).replace(/\s+/g, " ").trim();
  if (s.length > 300) {
    const mid = start - a;
    const from = Math.max(0, mid - 150);
    s = `…${s.slice(from, from + 280)}…`;
  }
  return s;
}

/** CSV 单元格：加引号并转义；以 = + - @ 或制表符、回车开头的前面补一个单引号，防止表格软件当公式执行 */
export function csvCell(v: string): string {
  const safe = /^[=+\-@\t\r]/.test(v) ? `'${v}` : v;
  return `"${safe.replace(/"/g, '""')}"`;
}

/** 词表索引 */
export interface WordList {
  id: string;
  title: string;
  desc: string;
  count: number;
  group: "exam" | "course";
  course?: string;
}
