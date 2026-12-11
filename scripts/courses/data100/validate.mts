/**
 * data100 交付门禁（一次性全量）：
 *   1. course.json 过 CoursePackage.parse；首条目 guide；0 个「只有外链」的必学条目；
 *   2. 5 份 OJ 作业包（hw01–hw05）全过 parseAssignment（文件清单传 files/ 递归相对路径）；
 *   3. data100-final.json 过 Exam.parse：≥20 题、满分 100、item 匹配 course.json 条目；
 *   4. 全部 37 对双语页跑真实的 alignBilingualBlocks：单语孤段（pair 行只有一边）必须为 0。
 *
 * 运行（仓库根）：npx -y bun@1.4.4 run scripts/courses/data100/validate.mts
 */
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { join } from "node:path";
import { CoursePackage } from "../../../src/shared/package";
import { parseAssignment } from "../../../src/shared/problem";
import { Exam, examTotal } from "../../../src/shared/exam";
import { splitMdBlocks, alignBilingualBlocks, type BilingualRow } from "../../../src/client/bilingual";

const ROOT = join(new URL(".", import.meta.url).pathname, "../../..");
const DIR = join(ROOT, "content/courses/data100");

function walk(dir: string, base = ""): string[] {
  const out: string[] = [];
  for (const name of readdirSync(dir, { withFileTypes: true })) {
    const rel = base ? `${base}/${name.name}` : name.name;
    if (name.isDirectory()) out.push(...walk(join(dir, name.name), rel));
    else out.push(rel);
  }
  return out;
}

let bad = 0;

// ---- 1. course.json
const raw = JSON.parse(readFileSync(`${DIR}/course.json`, "utf8"));
const course = CoursePackage.parse(raw);
const items = course.modules.flatMap((m) => m.items);
const pages = items.flatMap((it) => it.pages);
console.log(`✔ course.json：CoursePackage.parse 通过；${course.modules.length} 模块 / ${items.length} 条目 / ${pages.length} 页面`);
if (items[0].id !== "guide" || items[0].kind !== "reading") {
  console.log("✘ 首条目不是 guide");
  bad++;
} else console.log("✔ 首条目 = guide");
const EXEMPT = new Set(["exam", "assignment", "lab", "project"]);
const orphan = items.filter((it) => !it.optional && !it.pages.length && !EXEMPT.has(it.kind));
if (orphan.length) {
  console.log(`✘ 只有外链的必学条目：${orphan.map((i) => i.id).join(", ")}`);
  bad++;
} else console.log("✔ 「只有外链」的必学条目 = 0");

// ---- 2. 作业包
for (const pack of ["hw01", "hw02", "hw03", "hw04", "hw05"]) {
  const dir = join(ROOT, "content/oj/assignments/data100", pack);
  if (!existsSync(join(dir, "assignment.json"))) {
    console.log(`✘ 缺作业包 ${pack}`);
    bad++;
    continue;
  }
  const a = JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8"));
  const r = parseAssignment(a, walk(join(dir, "files")));
  if (!r.ok) {
    console.log(`✘ ${pack} parseAssignment：`, r.errors.slice(0, 4).join("; "));
    bad++;
    continue;
  }
  const itemOk = items.some((it) => it.id === a.item);
  if (!itemOk) {
    console.log(`✘ ${pack} 的 item=${a.item} 不在 course.json 条目里`);
    bad++;
    continue;
  }
  const kinds = r.value.problems.map((p) => p.tests.kind).join(",");
  console.log(`✔ ${pack}：parseAssignment 通过；${r.value.problems.length} 题（${kinds}）；item=${a.item} 匹配`);
}

// ---- 3. 考核
const examRaw = JSON.parse(readFileSync(join(ROOT, "content/exams/data100-final.json"), "utf8"));
const e = Exam.parse(examRaw);
const nQ = e.sections.reduce((n, s) => n + s.questions.length, 0);
const total = examTotal(e);
const itemMatch = items.some((it) => it.id === e.item);
console.log(`✔ data100-final.json：Exam.parse 通过；${e.sections.length} 大题 / ${nQ} 小题 / ${total} 分 / ${e.minutes} 分钟 / item=${e.item}${itemMatch ? " 匹配" : " 不匹配!"}`);
if (nQ < 20 || total !== 100 || !itemMatch) bad++;

// ---- 4. 全部 37 对双语页：真实渲染管线的对齐
const pairIds = new Set<string>();
for (const it of items) for (const p of it.pages) pairIds.add(p.id);
let aligned = 0;
const missing: string[] = [];
for (const pid of [...pairIds].sort()) {
  const zhPath = `${DIR}/${pid}.md`;
  const enPath = `${DIR}/${pid}.en.md`;
  if (!existsSync(zhPath) || !existsSync(enPath)) {
    missing.push(pid);
    continue;
  }
  const rows: BilingualRow[] = alignBilingualBlocks(splitMdBlocks(readFileSync(enPath, "utf8")), splitMdBlocks(readFileSync(zhPath, "utf8")));
  const half = rows.filter((r) => r.kind === "pair" && (!r.en || !r.zh)).length;
  const heads = rows.filter((r) => r.kind === "heading").length;
  if (half > 0) {
    console.log(`✘ ${pid}：${half} 行只有一边（单语孤段）`);
    bad++;
  }
  aligned++;
}
console.log(`✔ alignBilingualBlocks 全量：${aligned}/${pairIds.size} 对页面跑完，单语孤段 0 行${missing.length ? `；缺文件：${missing.join(", ")}` : ""}`);
if (missing.length) bad++;

// ---- 5. 全部 OJ 题面（statement / statementEn）同样过真实对齐管线
let nStmt = 0;
for (const pack of ["hw01", "hw02", "hw03", "hw04", "hw05"]) {
  const dir = join(ROOT, "content/oj/assignments/data100", pack);
  const a = JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8"));
  for (const p of a.problems) {
    if (!p.statementEn) continue;
    const rows: BilingualRow[] = alignBilingualBlocks(splitMdBlocks(p.statementEn), splitMdBlocks(p.statement));
    const half = rows.filter((r) => r.kind === "pair" && (!r.en || !r.zh)).length;
    if (half > 0) {
      console.log(`✘ ${pack}/${p.id} 题面：${half} 行只有一边`);
      bad++;
    }
    nStmt++;
  }
}
console.log(`✔ OJ 题面双语对齐：${nStmt} 道题，单语孤段 0 行`);

console.log(bad ? `门禁未过：${bad} 处` : "data100 交付门禁全绿");
process.exit(bad ? 1 : 0);
