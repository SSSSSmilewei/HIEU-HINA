/**
 * 双语讲义工具：翻译时保证逐段对齐，翻译后逐段排查。用的是网页同一套拆块和对齐（src/client/bilingual.ts）。
 *
 *   bun scripts/courses/bitext.ts export <页.en.md> <稿.txt> [旧译文.md]   拆出要翻译的段落（代码、公式只留占位说明，给了旧译文就附在旁边参考）
 *   bun scripts/courses/bitext.ts build  <页.en.md> <译稿.txt> <页.md>     按编号拼回译文，代码和公式从英文原样抄；有错就不写文件
 *   bun scripts/courses/bitext.ts check  [课 ...] [--json 文件] [--max N]  逐段排查全部双语页（不写课名 = 全部）
 *
 * 译稿格式：一行 `@@编号`，下面是这一段的译文，直到下一个 `@@`。编号和原稿一一对应，不能多也不能少。
 */
import { existsSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { alignBilingualBlocks, splitMdBlocks, type MdBlock } from "../../src/client/bilingual";

const COURSES = resolve(import.meta.dir, "../../content/courses");
const verbatim = (b: MdBlock) => b.kind === "code" || b.kind === "math" || b.kind === "hr";
const stripFences = (s: string) => s.replace(/^[ \t]*(`{3,}|~{3,})[\s\S]*?^[ \t]*\1[ \t]*$/gm, "");
const cjk = (s: string) => (s.match(/[\u3400-\u9fff]/g) ?? []).length;

const inlineCode = (s: string) =>
  [...stripFences(s).matchAll(/(`+)(?!`)([\s\S]*?[^`])\1(?!`)/g)].map((m) => m[2].trim()).filter((c) => !cjk(c));
const links = (s: string) =>
  [...stripFences(s).matchAll(/\]\(\s*<?([^)\s>]+)/g)].map((m) => m[1]).filter((u) => !u.startsWith("#"));
const maths = (s: string) =>
  [...stripFences(s).replace(/`[^`\n]*`/g, "").matchAll(/(?<![\\$\w])\$(?!\s)([^$\n]+?)(?<!\s)\$(?![\d$])/g)].map((m) =>
    m[1].replace(/\\text\{[^}]*\}/g, "").replace(/\s+/g, ""),
  );
const numbers = (s: string) =>
  [
    ...stripFences(s)
      .replace(/`[^`]*`/g, " ")
      .replace(/\]\([^)]*\)/g, "]")
      .replace(/https?:\/\/\S+/g, " ")
      .replace(/\$[^$\n]+\$/g, " ")
      .replace(/<[^>]+>/g, " ")
      .replace(/(\d),(?=\d{3})/g, "$1")
      // 「100 million」译成「1 亿」、年代和月份的写法不同，都不算数字不一致
      .replace(/\d+(?:\.\d+)?[ -]*(?:thousand|million|billion|trillion|dozen)/gi, " ")
      .matchAll(/(?<![\w.])\d+(?:\.\d+)?(?![\w])/g),
  ]
    .map((m) => m[0])
    .filter((n) => n.length > 1);

/** a 比 b 多出来的（按出现种类，不计次数） */
const missing = (a: string[], b: string[]) => {
  const has = new Set(b);
  return [...new Set(a)].filter((x) => !has.has(x));
};

/** 一段英文和它的译文之间的问题；exact = 刚译出来的稿子，要求更严 */
function pairIssues(en: string, zh: string, exact: boolean): string[] {
  const out: string[] = [];
  const e = stripFences(en);
  const z = stripFences(zh);
  const words = (e.replace(/\$\$[\s\S]*?\$\$|<pre>[\s\S]*?<\/pre>|!\[[^\]]*\]|`[^`]*`|\$[^$]*\$|\[[^\]]*\]\([^)]*\)|\]\([^)]*\)|<[^>]+>|https?:\/\/\S+/g, " ").match(/[A-Za-z]{2,}/g) ?? []).length;
  const han = cjk(z);
  const table = /^\s*\|/.test(e);
  if (words >= 8 && han < 4 && !/^ {4}/.test(e)) out.push("像是没翻译");
  else if (!table && words >= 25 && han < words * 0.7) out.push(`译文偏短（${words} 个英文词 / ${han} 个汉字）`);
  const code = missing(inlineCode(en), inlineCode(zh).concat(z.match(/[A-Za-z_][\w.]*/g) ?? []));
  if (code.length) out.push(`少了行内代码 ${code.slice(0, 4).join("、")}`);
  const link = missing(links(en), links(zh));
  if (link.length) out.push(`少了链接 ${link.slice(0, 3).join("、")}`);
  const math = missing(maths(en), maths(zh));
  if (math.length) out.push(`公式不一致 ${math.slice(0, 3).join("、")}`);
  const num = missing(numbers(en), numbers(zh).concat(z.match(/\d+(?:\.\d+)?/g) ?? []));
  if (num.length) out.push(`数字不一致 ${num.slice(0, 5).join("、")}`);
  if (exact && /\uFFFD/.test(zh)) out.push("有乱码");
  return out;
}

function parseSheet(text: string): Map<number, string> {
  const map = new Map<number, string>();
  const parts = text.replace(/\r\n?/g, "\n").split(/^@@(\d+)[^\n]*\n/m);
  for (let i = 1; i < parts.length; i += 2) {
    const id = Number(parts[i]);
    if (map.has(id)) throw new Error(`编号 @@${id} 出现了两次`);
    map.set(id, parts[i + 1].trim());
  }
  return map;
}

function exportSheet(enPath: string, out: string, oldPath?: string) {
  const en = splitMdBlocks(readFileSync(enPath, "utf8"));
  const old = new Map<string, string>();
  if (oldPath && existsSync(oldPath))
    for (const r of alignBilingualBlocks(en, splitMdBlocks(readFileSync(oldPath, "utf8"))))
      if (r.kind !== "shared" && r.en && r.zh) old.set(r.en, r.zh);
  const lines: string[] = [];
  let n = 0;
  en.forEach((b, i) => {
    if (verbatim(b)) {
      const first = b.text.split("\n").slice(0, 4).join(" ⏎ ").slice(0, 160);
      lines.push(`#### （${b.kind === "hr" ? "分割线" : b.kind === "math" ? "公式" : "代码"}，不用翻译：${first}）`, "");
      return;
    }
    n++;
    lines.push(`@@${i}`, b.text, "");
    const o = old.get(b.text);
    if (o) lines.push(`#### 旧译文（可能过时或不通顺，只作参考）：${o.replace(/\n+/g, " ⏎ ")}`, "");
  });
  writeFileSync(out, lines.join("\n"));
  console.log(`${enPath}：${n} 段要翻译，写到 ${out}`);
}

function build(enPath: string, sheetPath: string, zhPath: string): boolean {
  const en = splitMdBlocks(readFileSync(enPath, "utf8"));
  const zh = parseSheet(readFileSync(sheetPath, "utf8"));
  const errs: string[] = [];
  const warns: string[] = [];
  const out = en.map((b, i) => {
    if (verbatim(b)) return b.text;
    const t = zh.get(i);
    zh.delete(i);
    if (!t) {
      errs.push(`@@${i} 没有译文：${b.text.slice(0, 60)}`);
      return "";
    }
    const got = splitMdBlocks(t);
    if (got.length !== 1 || got[0].kind !== b.kind || got[0].depth !== b.depth)
      errs.push(`@@${i} 原文是一个 ${b.kind} 块，译文拆出来是 ${got.map((g) => g.kind).join(" + ") || "空"}`);
    if (/^#### /m.test(t) && b.kind !== "heading") errs.push(`@@${i} 混进了「####」说明行`);
    for (const x of pairIssues(b.text, t, true)) (/^(少了|公式|有乱码)/.test(x) ? errs : warns).push(`@@${i} ${x}`);
    return t;
  });
  for (const id of zh.keys()) errs.push(`@@${id} 原稿里没有这个编号`);
  for (const w of warns) console.log(`提醒 ${w}`);
  if (errs.length) {
    console.error(`${enPath}：${errs.length} 处错误，没有写文件\n  ${errs.join("\n  ")}`);
    return false;
  }
  writeFileSync(zhPath, out.join("\n\n") + "\n");
  console.log(`写好 ${zhPath}（${en.length} 块，提醒 ${warns.length} 条）`);
  return true;
}

function check(args: string[]) {
  const opt = (k: string) => (args.includes(k) ? args.splice(args.indexOf(k), 2)[1] : undefined);
  const json = opt("--json");
  const max = Number(opt("--max") ?? 5);
  const found: { course: string; page: string; issue: string; en: string; zh: string }[] = [];
  for (const course of readdirSync(COURSES, { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => d.name)) {
    if (args.length && !args.includes(course)) continue;
    const dir = join(COURSES, course);
    let pages = 0;
    const start = found.length;
    for (const f of readdirSync(dir).filter((x) => x.endsWith(".en.md"))) {
      const page = f.slice(0, -6);
      if (!existsSync(join(dir, `${page}.md`))) continue;
      pages++;
      const read = (n: string) => splitMdBlocks(readFileSync(join(dir, n), "utf8"));
      for (const r of alignBilingualBlocks(read(f), read(`${page}.md`))) {
        if (r.kind === "shared") continue;
        const issues = !r.en ? ["只有中文"] : !r.zh ? ["只有英文"] : pairIssues(r.en, r.zh, false);
        for (const issue of issues) found.push({ course, page, issue, en: r.en, zh: r.zh });
      }
    }
    const mine = found.slice(start);
    if (!pages || !mine.length) continue;
    const kinds: Record<string, number> = {};
    for (const x of mine) kinds[x.issue.split(/[ （]/)[0]] = (kinds[x.issue.split(/[ （]/)[0]] ?? 0) + 1;
    console.log(`■ ${course}：${pages} 页，${mine.length} 处  ${Object.entries(kinds).map(([k, v]) => `${k} ${v}`).join("，")}`);
    const cut = (s: string) => s.replace(/\s+/g, " ").slice(0, 110);
    for (const x of mine.slice(0, max)) console.log(`   ${x.page} ${x.issue}\n      英 ${cut(x.en)}\n      中 ${cut(x.zh)}`);
  }
  console.log(`共 ${found.length} 处`);
  if (json) writeFileSync(json, JSON.stringify(found, null, 1));
}

const [cmd, ...rest] = process.argv.slice(2);
if (cmd === "export" && rest.length >= 2) exportSheet(rest[0], rest[1], rest[2]);
else if (cmd === "build" && rest.length === 3) process.exit(build(rest[0], rest[1], rest[2]) ? 0 : 1);
else if (cmd === "check") check(rest);
else {
  console.error("用法见文件开头的说明");
  process.exit(2);
}
