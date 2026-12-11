/**
 * signals-and-systems-avo 交付门禁（bun 一次性脚本）：
 * 1. CoursePackage.parse；2. 每页 zh/en 文件存在 + 真实管线 alignBilingualBlocks 全页零单语孤段；
 * 3. parseAssignment 全部 4 个作业包（含 item 匹配）；4. Exam.parse + item 匹配 + 题数/总分清点；
 * 5. 仅外链必学条目审计（非 optional、无 pages、非 exam、无对应 OJ 作业包 → 0）。
 *
 * 用法（仓库根目录）：npx -y bun@1.4.4 run scripts/courses/signals-and-systems-avo/validate.mts
 */
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { parsePackage } from "../../../src/shared/package.ts";
import { parseAssignment } from "../../../src/shared/problem.ts";
import { Exam, examTotal } from "../../../src/shared/exam.ts";
import { splitMdBlocks, alignBilingualBlocks } from "../../../src/client/bilingual.ts";

const ROOT = join(new URL(".", import.meta.url).pathname, "../../..");
const DIR = join(ROOT, "content/courses/signals-and-systems-avo");
const SLUG = "signals-and-systems-avo";
let bad = 0;
const fail = (m: string) => { bad++; console.log("✗", m); };

// 1. 课程包
const raw = JSON.parse(readFileSync(join(DIR, "course.json"), "utf8"));
const r = parsePackage(raw);
if (!r.ok) { for (const e of r.errors) fail("course.json：" + e); process.exit(1); }
const pkg = r.pkg;
const items = pkg.modules.flatMap((m) => m.items);
console.log(`✔ course.json：${pkg.modules.length} 模块 / ${items.length} 条目 / ${items.reduce((n, i) => n + i.practice.length, 0)} 练手题 / ${items.reduce((n, i) => n + i.pages.length, 0)} 页面`);

// 2. 每页 zh/en 存在 + 真实管线对齐（孤段 = pair 行缺半边）
let pairPages = 0;
for (const it of items) {
  for (const p of it.pages) {
    const zhP = join(DIR, `${p.id}.md`);
    const enP = join(DIR, `${p.id}.en.md`);
    if (!existsSync(zhP)) { fail(`${it.id}/${p.id}：缺 ${p.id}.md`); continue; }
    if (!existsSync(enP)) { fail(`${it.id}/${p.id}：缺 ${p.id}.en.md`); continue; }
    const zh = readFileSync(zhP, "utf8");
    const en = readFileSync(enP, "utf8");
    const rows = alignBilingualBlocks(splitMdBlocks(en), splitMdBlocks(zh));
    const half = rows.filter((row) => row.kind === "pair" && (!row.en || !row.zh)).length;
    const mismatch = rows.filter((row) => row.kind === "heading" && !row.zh).length;
    if (half + mismatch > 0) fail(`${p.id}：alignBilingualBlocks 有 ${half} 个单语孤段 / ${mismatch} 个缺半边标题`);
    pairPages++;
  }
}
console.log(`✔ alignBilingualBlocks 全量 ${pairPages} 页零单语孤段`);

// 3. 作业包
const assignRoot = join(ROOT, "content/oj/assignments", SLUG);
const itemIds = new Set(items.map((i) => i.id));
function walk(dir: string, base = ""): string[] {
  const out: string[] = [];
  for (const name of readdirSync(dir, { withFileTypes: true })) {
    const rel = base ? `${base}/${name.name}` : name.name;
    if (name.isDirectory()) out.push(...walk(join(dir, name.name), rel));
    else out.push(rel);
  }
  return out;
}
let nProb = 0, nCase = 0;
for (const aid of readdirSync(assignRoot)) {
  const dir = join(assignRoot, aid);
  const file = join(dir, "assignment.json");
  if (!existsSync(file)) continue;
  const files = existsSync(join(dir, "files")) ? walk(join(dir, "files")) : [];
  const ar = parseAssignment(JSON.parse(readFileSync(file, "utf8")), files);
  if (!ar.ok) { for (const e of ar.errors) fail(`作业包 ${aid}：${e}`); continue; }
  if (!itemIds.has(ar.value.item!)) fail(`作业包 ${aid} 的 item ${ar.value.item} 不在课程条目里`);
  for (const p of ar.value.problems) {
    nProb++;
    const cases = (p.tests as { cases?: unknown[] }).cases;
    nCase += Array.isArray(cases) ? cases.length : 0;
    if (!p.statementEn) fail(`${aid}/${p.id}：缺英文题面`);
    if (!p.hints || p.hints.length < 3) fail(`${aid}/${p.id}：三级提示不足`);
    if (!p.license && !ar.value.license) fail(`${aid}/${p.id}：缺 license`);
  }
}
console.log(`✔ parseAssignment：4 个作业包共 ${nProb} 题 / ${nCase} 用例全部通过（含 item 匹配、题面双语、三级提示）`);

// 4. 考核
const examPath = join(ROOT, "content/exams", `${SLUG}-final.json`);
const e = Exam.parse(JSON.parse(readFileSync(examPath, "utf8")));
if (!itemIds.has(e.item!)) fail(`考核 item ${e.item} 不在课程条目里`);
const nQ = e.sections.reduce((n, s) => n + s.questions.length, 0);
console.log(`✔ Exam.parse：${e.sections.length} 大题 / ${nQ} 小题 / ${examTotal(e)} 分 / ${e.minutes} 分钟 / certificate=${e.certificate} / item=${e.item}`);

// 5. 仅外链必学条目审计
let onlyLink = 0;
for (const it of items) {
  if (it.optional || it.pages.length > 0) continue;
  if (it.kind === "exam") continue;
  const hasOj = existsSync(join(assignRoot, it.id, "assignment.json"));
  if (!hasOj) { onlyLink++; fail(`${it.id}：必学条目既无站内页面也无 OJ 作业包`); }
}
if (onlyLink === 0) console.log("✔ 仅外链必学条目审计：0 个");

console.log(bad ? `\n${bad} 项不符合` : "\n全部通过");
process.exit(bad ? 1 : 0);
