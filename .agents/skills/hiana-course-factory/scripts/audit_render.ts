/**
 * 海纳学习平台 · 全站渲染体检（只读）：把每一页讲义、每道题面用网页同一个渲染器（src/client/markdown.ts）真的渲染一遍，
 * 找出露给读者看的源码符号：没生效的加粗、脚注、MyST / docsify 标记、渲染失败的公式、裸露的链接语法等。
 *
 *   npx -y bun@1.4.4 run .agents/skills/hiana-course-factory/scripts/audit_render.ts [课 ...] [--max N] [--json 文件]
 */
import { JSDOM } from "jsdom";
import { existsSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";

const dom = new JSDOM("<!doctype html>");
Object.assign(globalThis, { window: dom.window, document: dom.window.document, Node: dom.window.Node, Element: dom.window.Element });
const { renderMarkdown } = await import("../../../../src/client/markdown");
const { renderBilingualHtml } = await import("../../../../src/client/bilingual");

const ROOT = resolve(import.meta.dir, "../../../..");
const args = process.argv.slice(2);
const opt = (k: string) => (args.includes(k) ? args.splice(args.indexOf(k), 2)[1] : undefined);
const max = Number(opt("--max") ?? 3);
const json = opt("--json");

const RULES: [string, RegExp][] = [
  ["加粗没生效", /.{0,24}\*\*.{0,24}/],
  ["脚注没生效", /.{0,20}\[\^[^\]]+\].{0,20}/],
  ["MyST 标记", /^:{3,}.*|\{(?:sub|sup|del|ref|numref|eq|term|doc|cite)\}.{0,20}|^:label:.*/m],
  ["docsify 标记", /^[!?]> .{0,30}/m],
  ["链接语法没生效", /.{0,30}\]\((?:https?:|\/|#|\.).{0,30}/],
  ["公式符号没生效", /\$\$.{0,30}|\\(?:frac|begin|sum|int|mathbb|mathbf|text|left|right|alpha|beta|theta)\b.{0,20}/],
  ["标题符号没生效", /^#{1,6} .{0,30}/m],
  ["HTML 标签露出", /<\/?(?:p|div|br|span|img|a|b|i|em|strong|table|details|summary)\b[^>]{0,30}>/i],
  ["行内代码没生效", /.{0,24}`[^`\n]{1,40}`.{0,12}/],
  ["乱码", /\uFFFD|[\u0001\u0002\u0008]/],
];

interface Hit { where: string; rule: string; text: string }
const hits: Hit[] = [];

function visible(html: string): { text: string; katexErr: string[] } {
  const box = dom.window.document.createElement("div");
  box.innerHTML = html;
  const katexErr = [...box.querySelectorAll(".katex-error")].map((e) => `${e.getAttribute("title") ?? ""} ${e.textContent ?? ""}`.slice(0, 160));
  box.querySelectorAll(".anchor, pre, code, kbd, .katex, .katex-error").forEach((e) => e.replaceWith(" "));
  return { text: box.textContent ?? "", katexErr };
}

function scan(where: string, md: string) {
  const { text, katexErr } = visible(renderMarkdown(md));
  for (const [rule, re] of RULES)
    for (const m of text.matchAll(new RegExp(re.source, re.flags.includes("g") ? re.flags : `${re.flags}g`)))
      hits.push({ where, rule, text: m[0].replace(/\s+/g, " ").trim() });
  for (const e of katexErr) hits.push({ where, rule: "公式渲染失败", text: e });
}

// 不点名课程时按课分给几个子进程同时跑（一门课一门课串行要好几分钟）
const shard = opt("--shard");
if (!args.length && !shard) {
  const { cpus, tmpdir } = await import("node:os");
  const n = Math.max(2, cpus().length - 1);
  const outs = Array.from({ length: n }, (_, i) => join(tmpdir(), `audit-render-${process.pid}-${i}.json`));
  await Promise.all(outs.map((o, i) => Bun.spawn([process.execPath, "run", import.meta.path, "--shard", `${i}/${n}`, "--json", o], { stdout: "ignore", stderr: "inherit" }).exited));
  for (const o of outs) hits.push(...JSON.parse(readFileSync(o, "utf8")));
}
const [si, sn] = (shard ?? "0/1").split("/").map(Number);
const all = [...new Set([...readdirSync(join(ROOT, "content/courses")), ...readdirSync(join(ROOT, "content/oj/assignments"))])];
// 按体量从大到小轮流分，几个进程差不多同时结束
const weight = (c: string) => { const d = join(ROOT, "content/courses", c); return existsSync(join(d, "course.json")) ? readdirSync(d).length : 1; };
const mine = new Set(all.sort((a, b) => weight(b) - weight(a)).filter((_, i) => i % sn === si));
const picked = (c: string) => shard ? mine.has(c) : args.includes(c);
const COURSES = join(ROOT, "content/courses");
let pages = 0;
for (const c of readdirSync(COURSES)) {
  if (!picked(c) || !existsSync(join(COURSES, c, "course.json"))) continue;
  for (const f of readdirSync(join(COURSES, c)).filter((x) => x.endsWith(".md"))) {
    pages++;
    const md = readFileSync(join(COURSES, c, f), "utf8");
    scan(`${c}/${f}`, md);
    // 对照模式一段一段渲染，跨段的语法（注释、折叠块）只有在这里才会露出来
    const enPath = join(COURSES, c, f.replace(/\.md$/, ".en.md"));
    if (!f.endsWith(".en.md") && existsSync(enPath)) {
      const before = hits.length;
      // 没有注释、HTML 标签、脚注和引用式链接的段落，单独渲染和整页渲染结果一样，不用再渲染一遍
      const risky = (x: string) => /<|\[\^|\]:|\]\[/.test(x);
      const parts: string[] = [];
      renderBilingualHtml(readFileSync(enPath, "utf8"), md, (x) => (risky(x) && parts.push(x), ""));
      if (parts.length) scan(`${c}/${f}（对照）`, parts.join("\n\n"));
      // 单语模式已经报过的不重复报
      const single = new Set(hits.slice(0, before).filter((h) => h.where.startsWith(`${c}/${f.slice(0, -3)}`)).map((h) => h.rule + h.text));
      const fresh = hits.splice(before).filter((h) => !single.has(h.rule + h.text));
      hits.push(...fresh);
    }
  }
}
const OJ = join(ROOT, "content/oj/assignments");
for (const c of existsSync(OJ) ? readdirSync(OJ) : []) {
  if (!picked(c)) continue;
  for (const a of readdirSync(join(OJ, c))) {
    const file = join(OJ, c, a, "assignment.json");
    if (!existsSync(file)) continue;
    const d = JSON.parse(readFileSync(file, "utf8"));
    for (const p of d.problems ?? []) for (const k of ["statement", "statementEn"]) if (typeof p[k] === "string") scan(`oj/${c}/${a}#${p.id} ${k}`, p[k]);
  }
}

const groups = new Map<string, Hit[]>();
for (const h of hits) {
  const k = `${h.where.replace(/^oj\//, "oj:").split("/")[0]}\t${h.rule}`;
  groups.set(k, [...(groups.get(k) ?? []), h]);
}
for (const [k, list] of [...groups].sort((a, b) => b[1].length - a[1].length)) {
  console.log(`${k.replace("\t", "  ")}：${list.length} 处，${new Set(list.map((h) => h.where)).size} 页`);
  for (const h of list.slice(0, max)) console.log(`    ${h.where}  ${h.text.slice(0, 130)}`);
}
console.log(`${pages ? `渲染了 ${pages} 页，` : ""}发现 ${hits.length} 处`);
if (json) writeFileSync(json, JSON.stringify(hits, null, 1));
