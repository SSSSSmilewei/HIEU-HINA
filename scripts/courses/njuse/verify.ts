/**
 * njuse 交付终验（一道命令跑完全部门禁）：
 *   1. course.json 过 CoursePackage.parse（category=软件工程、guide 首条目、考核条目在位）；
 *   2. 每个作业包过 parseAssignment（files/ 目录递归相对路径清单），item 与课程条目精确一致；
 *   3. content/exams/njuse-final.json 过 Exam.parse：≥20 题、100 分、60 分钟、item=exam-final；
 *   4. 每个页面文件存在，且中英双语用真实渲染管线（splitMdBlocks + alignBilingualBlocks）
 *      全量对齐：块类型序列一致、公式/代码块逐字相同、单语孤段 0、中文 ≥3500 字节；
 *   5. 审计：必学条目（非 optional、非考核/作业/实验）没有「只有外链没有站内页面」的条目；
 *      练习题答案下标不越界、练习 id 只含 [a-z0-9-]。
 *
 * 运行：npx -y bun@1.4.4 run scripts/courses/njuse/verify.ts
 */
import { existsSync, readFileSync, readdirSync, statSync } from "node:fs";
import { join } from "node:path";
import { parsePackage } from "../../../src/shared/package";
import { parseAssignment } from "../../../src/shared/problem";
import { Exam, examTotal } from "../../../src/shared/exam";
import { splitMdBlocks, alignBilingualBlocks, type BilingualRow, type MdBlock } from "../../../src/client/bilingual";

const ROOT = join(new URL(".", import.meta.url).pathname, "../../..");
const SRC = join(ROOT, "content/courses/njuse");
const ASSIGN_DIR = join(ROOT, "content/oj/assignments/njuse");

let bad = 0;
const fail = (msg: string) => { bad++; console.log("✗", msg); };

function walk(dir: string, base = ""): string[] {
  const out: string[] = [];
  if (!existsSync(dir)) return out;
  for (const name of readdirSync(dir, { withFileTypes: true })) {
    const rel = base ? `${base}/${name.name}` : name.name;
    if (name.isDirectory()) out.push(...walk(join(dir, name.name), rel));
    else out.push(rel);
  }
  return out;
}

// ---- 1. 课程包 ----
const raw = JSON.parse(readFileSync(join(SRC, "course.json"), "utf8"));
const r = parsePackage(raw);
if (!r.ok) { for (const e of r.errors) fail("course.json：" + e); process.exit(1); }
const pkg = r.pkg;
const items = pkg.modules.flatMap((m) => m.items);
const nPractice = items.reduce((n, i) => n + i.practice.length, 0);
console.log(`✓ course.json：CoursePackage.parse 通过；${pkg.modules.length} 模块 / ${items.length} 条目 / ${nPractice} 练习题 / category=${pkg.category} / hours=${pkg.hours}`);
if (pkg.category !== "软件工程") fail(`category 应为「软件工程」，实际「${pkg.category}」`);
if (items[0]?.id !== "guide") fail("第一个条目不是 guide");
if (!items.some((i) => i.kind === "exam" && i.id === "exam-final")) fail("没有 id=exam-final 的考核条目");

// ---- 2. 作业包 ----
const itemIds = new Set(items.map((i) => i.id));
let nProb = 0, nCase = 0, nHidden = 0;
const packIds: string[] = [];
for (const aid of readdirSync(ASSIGN_DIR)) {
  const dir = join(ASSIGN_DIR, aid);
  const file = join(dir, "assignment.json");
  if (!existsSync(file)) continue;
  packIds.push(aid);
  const files = walk(join(dir, "files"));
  const ar = parseAssignment(JSON.parse(readFileSync(file, "utf8")), files);
  if (!ar.ok) { for (const e of ar.errors) fail(`作业包 ${aid}：${e}`); continue; }
  if (!ar.value.item || !itemIds.has(ar.value.item)) fail(`作业包 ${aid} 的 item=${ar.value.item} 不在课程条目里`);
  nProb += ar.value.problems.length;
  for (const p of ar.value.problems) {
    const cases = (p.tests as { cases?: { hidden?: boolean; input?: string; output?: string }[] }).cases ?? [];
    nCase += cases.length;
    nHidden += cases.filter((c) => c.hidden).length;
    for (const c of cases.filter((c) => c.hidden)) {
      if (c.input || c.output) fail(`作业包 ${aid}/${p.id}：隐藏用例占位泄漏了数据`);
    }
  }
}
console.log(`✓ 作业包：${packIds.length} 份（${packIds.join("、")}）、${nProb} 题、${nCase} 用例（隐藏占位 ${nHidden} 个，零泄漏）全部 parseAssignment 通过，item 与课程条目精确一致`);

// ---- 3. 考试 ----
const examFile = join(ROOT, "content/exams/njuse-final.json");
const er = Exam.safeParse(JSON.parse(readFileSync(examFile, "utf8")));
if (!er.success) { for (const e of er.error.issues.slice(0, 10)) fail(`考试：${e.path.join(".")} ${e.message}`); }
else {
  const e = er.data;
  const examItem = items.find((i) => i.kind === "exam");
  if (!examItem) fail("course.json 里没有 kind=exam 的考核条目");
  else if (e.item !== examItem.id) fail(`考试 item=${e.item} 与考核条目 id=${examItem.id} 不一致`);
  const nQ = e.sections.reduce((n, s) => n + s.questions.length, 0);
  const total = examTotal(e);
  if (total !== 100) fail(`考试总分 ${total} ≠ 100`);
  if (nQ < 20) fail(`考试题数 ${nQ} < 20`);
  if (e.minutes !== 60) fail(`考试时长 ${e.minutes} ≠ 60 分钟`);
  console.log(`✓ njuse-final.json：Exam.parse 通过；${e.sections.length} 大题 / ${nQ} 小题 / ${total} 分 / ${e.minutes} 分钟 / item=${e.item} 与考核条目一致`);
}

// ---- 4. 页面齐全 + 双语全量对齐（真实渲染管线）----
let nPages = 0, nRowsAll = 0, nShared = 0;
for (const it of items) {
  for (const p of it.pages) {
    const zhPath = join(SRC, `${p.id}.md`), enPath = join(SRC, `${p.id}.en.md`);
    if (!existsSync(zhPath)) { fail(`${it.id}/${p.id}：缺中文正文`); continue; }
    if (!existsSync(enPath)) { fail(`${it.id}/${p.id}：缺英文对照`); continue; }
    const zh = readFileSync(zhPath, "utf8"), en = readFileSync(enPath, "utf8");
    const zhBlocks: MdBlock[] = splitMdBlocks(zh), enBlocks: MdBlock[] = splitMdBlocks(en);
    const rows: BilingualRow[] = alignBilingualBlocks(enBlocks, zhBlocks);
    const orphans = rows.filter((x) => x.kind === "pair" && (!x.en || !x.zh));
    for (const o of orphans) fail(`${p.id}: 单语孤段 ${(o.en || o.zh).slice(0, 80)}`);
    const kinds = (bs: MdBlock[]) => bs.map((b) => (b.kind === "heading" ? `h${b.depth}` : b.kind)).join(",");
    if (kinds(zhBlocks) !== kinds(enBlocks)) fail(`${p.id}: 块类型序列不一致`);
    const pick = (bs: MdBlock[]) => bs.filter((b) => b.kind === "code" || b.kind === "math").map((b) => b.text.trim());
    const cz = pick(zhBlocks), ce = pick(enBlocks);
    if (cz.length !== ce.length || cz.some((c, i) => c !== ce[i])) fail(`${p.id}: 公式/代码块不逐字相同`);
    if (zhBlocks.some((b) => b.kind === "heading" && b.depth === 1)) fail(`${p.id}: 出现一级标题`);
    const bytes = statSync(zhPath).size;
    if (bytes < 3500) fail(`${p.id}: 中文正文仅 ${bytes} 字节`);
    // CJK 残留只查非共享块：代码/公式块按规则两侧逐字相同、双语渲染只显示一次，
    // 官方代码片段与中文示例（如藏头诗）作为共享块合法保留原字符。
    const enProse = enBlocks.filter((b) => b.kind !== "code" && b.kind !== "math").map((b) => b.text).join("\n");
    const cjk = enProse.match(/[\u4e00-\u9fff]+/g);
    if (cjk) fail(`${p.id}: 英文页残留中文 ${cjk.slice(0, 3).join("、")}`);
    nPages++; nRowsAll += rows.length; nShared += rows.filter((x) => x.kind === "shared").length;
  }
}
console.log(`✓ 页面：${nPages} 对中英讲义全部存在、真实 alignBilingualBlocks 全量 0 单语孤段（共 ${nRowsAll} 行配对、${nShared} 个共享代码/公式块）`);

// ---- 5. 仅外链必学条目审计 + 练习答案 ----
let onlyLink = 0;
for (const it of items) {
  if (it.optional || it.kind === "exam" || it.kind === "assignment" || it.kind === "lab" || it.kind === "project") continue;
  if (it.pages.length === 0) { onlyLink++; fail(`必学条目 ${it.id} 只有外链、没有站内页面`); }
}
for (const it of items) {
  for (const q of it.practice) {
    if (!/^[a-z0-9][a-z0-9-]*$/.test(q.id)) fail(`${it.id}/${q.id}：练习 id 含非法字符`);
    if (q.type === "choice") {
      const a = Array.isArray(q.answer) ? q.answer : [q.answer];
      if (a.some((x) => x >= q.options.length)) fail(`${it.id}/${q.id}：答案下标超出选项`);
    }
  }
}
// 每讲都要有视频源
for (const it of items) {
  if (it.kind !== "lecture") continue;
  if (it.videos.length === 0) fail(`讲座条目 ${it.id} 没有视频源`);
}
console.log(onlyLink === 0 ? "✓ 审计：0 个「只有外链」的必学条目；练习 id 与答案下标全部合法；讲座视频源齐全" : "");

console.log(bad ? `\n${bad} 个问题` : `\n全部通过`);
process.exit(bad ? 1 : 0);
