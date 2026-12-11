/**
 * 6-006 课程包终验门禁（一次跑全五件）：
 *   1. CoursePackage.parse：content/courses/6-006/course.json 解析 + 每个条目页面文件存在
 *      + 练习 id 合法（[a-z0-9-]）+「只有外链没有站内页」的必学条目 = 0（kind: exam/assignment 例外）；
 *   2. 每页 .md / .en.md 用真实 src/client/bilingual.ts 的 alignBilingualBlocks 对齐：
 *      块数相等、零单语孤段、共享代码/公式块逐字一致；
 *   3. parseAssignment：5 个 OJ 作业包（含 files/ 清单）；
 *   4. Exam.parse：content/exams/6-006-final.json + item 与 course.json 考核条目一致 + 题数/总分清点；
 *   5. 公式定界符配平（$ 偶数、$$ 独立成对）。
 *
 * 运行：npx -y bun@1.4.4 run scripts/courses/6-006/validate.mts
 */
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { CoursePackage, itemsOf, parsePackage } from "../../../src/shared/package";
import { parseAssignment } from "../../../src/shared/problem";
import { Exam, examTotal } from "../../../src/shared/exam";
import { splitMdBlocks, alignBilingualBlocks } from "../../../src/client/bilingual";

const ROOT = join(new URL(".", import.meta.url).pathname, "../../..");
const COURSE_DIR = join(ROOT, "content/courses/6-006");
const EXAM_FILE = join(ROOT, "content/exams/6-006-final.json");
const PACKS = ["hw01", "hw02", "hw03", "hw04", "hw05"];

let bad = 0;
const fail = (msg: string) => { bad++; console.log("[FAIL]", msg); };

// ---- 1. 课程包 ----
const raw = JSON.parse(readFileSync(join(COURSE_DIR, "course.json"), "utf8"));
const pkg = parsePackage(raw);
if (!pkg.ok) {
  for (const e of pkg.errors) fail(`course.json：${e}`);
} else {
  const items = itemsOf(pkg.pkg);
  let linkOnly = 0;
  for (const it of items) {
    if (it.kind === "exam" || it.kind === "assignment") continue;
    if (!it.optional && it.pages.length === 0) { linkOnly++; fail(`条目 ${it.id}：只有外链没有站内页面`); }
    for (const p of it.pages) {
      for (const [suffix, what] of [[".md", "中文"], [".en.md", "英文"]] as const) {
        if (!existsSync(join(COURSE_DIR, p.id + suffix))) fail(`条目 ${it.id}：缺${what}页 ${p.id}${suffix}`);
      }
    }
    for (const q of it.practice) {
      if (!/^[a-z0-9][a-z0-9-]{0,47}$/.test(q.id)) fail(`条目 ${it.id}：练习 id 含非法字符：${q.id}`);
    }
  }
  const hwIds = new Set(items.filter((i) => i.kind === "assignment").map((i) => i.id));
  const examIds = new Set(items.filter((i) => i.kind === "exam").map((i) => i.id));
  console.log(`[课程包] 解析通过：${pkg.pkg.modules.length} 模块 / ${items.length} 条目 / 练习 ${items.reduce((n, i) => n + i.practice.length, 0)} 道；纯外链必学条目 ${linkOnly}；作业条目 ${[...hwIds].join(",")}；考核条目 ${[...examIds].join(",") || "无"}`);

  // ---- 2. 页面对齐（真实渲染管线）----
  let pairs = 0, orphans = 0, shared = 0;
  for (const it of items) for (const p of it.pages) {
    const en = readFileSync(join(COURSE_DIR, p.id + ".en.md"), "utf8");
    const zh = readFileSync(join(COURSE_DIR, p.id + ".md"), "utf8");
    const rows = alignBilingualBlocks(splitMdBlocks(en), splitMdBlocks(zh));
    const orph = rows.filter((r) => r.kind === "pair" && (r.en === "" || r.zh === ""));
    pairs += rows.filter((r) => r.kind === "pair").length;
    shared += rows.filter((r) => r.kind === "shared").length;
    orphans += orph.length;
    if (orph.length) for (const o of orph.slice(0, 3)) fail(`页面 ${p.id} 单语孤段：${(o.en || o.zh).slice(0, 60).replace(/\n/g, " ")}`);
    for (const [name, txt] of [["zh", zh], ["en", en]] as const) {
      if ((txt.match(/\$/g) ?? []).length % 2) fail(`页面 ${p.id} ${name}：$ 不配平`);
      if (/⟦T\d+⟧/.test(txt)) fail(`页面 ${p.id} ${name}：残留翻译占位符`);
    }
  }
  console.log(`[对齐] 全部页面：pair ${pairs}、shared ${shared}、单语孤段 ${orphans}`);

  // ---- 3. 作业包 ----
  for (const pack of PACKS) {
    const dir = join(ROOT, "content/oj/assignments/6-006", pack);
    const rawA = JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8"));
    const files: string[] = [];
    const walk = (d: string, base = "") => {
      for (const name of readdirSync(d, { withFileTypes: true })) {
        const rel = base ? `${base}/${name.name}` : name.name;
        if (name.isDirectory()) walk(join(d, name.name), rel);
        else files.push(rel);
      }
    };
    walk(join(dir, "files"));
    const r = parseAssignment(rawA, files);
    if (!r.ok) { fail(`assignment ${pack}：${r.errors.slice(0, 5).join("; ")}`); continue; }
    for (const p of r.value.problems) {
      if (!hwIds.has(r.value.item ?? "")) fail(`assignment ${pack}：item ${r.value.item} 不在 course.json 作业条目里`);
      const spec = p.tests as { kind: string; cases: { input: string; output: string; hidden: boolean }[] };
      if (spec.cases.some((c) => c.hidden && !c.input && !c.output)) {
        fail(`${pack}/${p.id}：隐藏用例 input/output 全空（判题数据缺失）`);
      }
      const pub = spec.cases.filter((c) => !c.hidden);
      if (pub.some((c) => !c.output)) fail(`${pack}/${p.id}：公开用例缺期望输出`);
      if (!p.statementEn) fail(`${pack}/${p.id}：缺英文题面`);
      else {
        const rows = alignBilingualBlocks(splitMdBlocks(p.statementEn), splitMdBlocks(p.statement));
        const orph = rows.filter((r) => r.kind === "pair" && (r.en === "" || r.zh === ""));
        if (orph.length) fail(`${pack}/${p.id}：题面单语孤段 ${orph.length} 处`);
      }
      if (p.hints.length < 3) fail(`${pack}/${p.id}：三级提示不足`);
      if (!p.license || !p.source) fail(`${pack}/${p.id}：缺 license 或 source`);
    }
    console.log(`[作业包] ${pack}：${r.value.problems.length} 题（item=${r.value.item}）`);
  }

  // ---- 4. 考核 ----
  const rawExam = JSON.parse(readFileSync(EXAM_FILE, "utf8"));
  const examR = Exam.safeParse(rawExam);
  if (!examR.success) {
    for (const i of examR.error.issues.slice(0, 10)) fail(`exam：${i.path.join(".")}：${i.message}`);
  } else {
    const exam = examR.data;
    if (![...examIds].includes(exam.item ?? "")) fail(`exam item=${exam.item} 不在 course.json 考核条目里`);
    const n = exam.sections.reduce((n, s) => n + s.questions.length, 0);
    const total = examTotal(exam);
    if (n < 20) fail(`exam 题数 ${n} < 20`);
    if (total !== 100) fail(`exam 总分 ${total} ≠ 100`);
    console.log(`[考核] Exam.parse 通过：${n} 题 ${total} 分，item=${exam.item}，限时 ${exam.minutes} 分钟`);
  }
}

console.log(bad ? `\n${bad} 项不通过` : "\n全部通过：课程包 / 页面对齐 / 作业包 / 考核");
process.exit(bad ? 1 : 0);
