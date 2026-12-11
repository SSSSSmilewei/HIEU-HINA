/**
 * njuos 收官四件套终验：
 *   1. CoursePackage.parse —— content/courses/njuos/course.json 过 schema；
 *   2. parseAssignment —— content/oj/assignments/njuos/ 8 包全过（含文件清单）；
 *   3. Exam.parse + examTotal —— content/exams/njuos-final.json 过 schema 且总分恰为 100；
 *   4. alignBilingualBlocks —— 41 个页面用渲染管线真实配对：0 错位、0 单语孤段。
 *
 * 运行：npx -y bun@1.4.4 run scripts/courses/njuos/verify_all.ts
 */
import { readFileSync, existsSync, readdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { CoursePackage } from "../../../src/shared/package";
import { parseAssignment } from "../../../src/shared/problem";
import { Exam, examTotal } from "../../../src/shared/exam";
import { splitMdBlocks, alignBilingualBlocks } from "../../../src/client/bilingual";

const ROOT = join(dirname(new URL(import.meta.url).pathname), "../../..");
let failed = 0;

// ---- 1. CoursePackage.parse ----
{
  const course = JSON.parse(readFileSync(join(ROOT, "content/courses/njuos/course.json"), "utf8"));
  const r = CoursePackage.safeParse(course);
  if (r.success) {
    const nItems = r.data.modules.reduce((n, m) => n + m.items.length, 0);
    const nPractice = r.data.modules.reduce((n, m) => n + m.items.reduce((k, it) => k + (it.practice?.length ?? 0), 0), 0);
    console.log(`[PASS] CoursePackage.parse：njuos，${r.data.modules.length} 模块 ${nItems} 条目，练手题 ${nPractice} 道，category=${r.data.category}`);
  } else {
    failed++;
    console.log(`[FAIL] CoursePackage.parse：`, r.error.issues.slice(0, 5).map((i) => `${i.path.join(".")}: ${i.message}`).join("; "));
  }
}

// ---- 2. parseAssignment ----
{
  const dir = join(ROOT, "content/oj/assignments/njuos");
  const packs = readdirSync(dir).filter((p) => existsSync(join(dir, p, "assignment.json")));
  let problems = 0;
  let cases = 0;
  let bad = 0;
  for (const pack of packs) {
    const raw = JSON.parse(readFileSync(join(dir, pack, "assignment.json"), "utf8"));
    const walk = (d: string, base = ""): string[] => {
      const out: string[] = [];
      for (const name of readdirSync(d, { withFileTypes: true })) {
        const rel = base ? `${base}/${name.name}` : name.name;
        if (name.isDirectory()) out.push(...walk(join(d, name.name), rel));
        else out.push(rel);
      }
      return out;
    };
    const r = parseAssignment(raw, walk(join(dir, pack, "files")));
    if (r.ok) {
      problems += r.value.problems.length;
      cases += r.value.problems.reduce((n, p) => n + p.tests.cases.length, 0);
    } else {
      bad++;
      failed++;
      console.log(`[FAIL] parseAssignment ${pack}:`, r.errors.slice(0, 3).join("; "));
    }
  }
  if (!bad) console.log(`[PASS] parseAssignment：njuos ${packs.length} 包 ${problems} 题、公开用例 ${cases} 条全过 schema`);
}

// ---- 3. Exam.parse ----
{
  const raw = JSON.parse(readFileSync(join(ROOT, "content/exams/njuos-final.json"), "utf8"));
  const r = Exam.safeParse(raw);
  if (r.success) {
    const total = examTotal(r.data);
    const nQ = r.data.sections.reduce((n, s) => n + s.questions.length, 0);
    const ok = total === 100 && nQ >= 20;
    if (!ok) failed++;
    console.log(`[${ok ? "PASS" : "FAIL"}] Exam.parse：${nQ} 题、总分 ${total}（要求 ≥20 题且 =100）、minutes=${r.data.minutes}、item=${r.data.item}、certificate=${r.data.certificate}`);
  } else {
    failed++;
    console.log(`[FAIL] Exam.parse：`, r.error.issues.slice(0, 5).map((i) => `${i.path.join(".")}: ${i.message}`).join("; "));
  }
}

// ---- 4. alignBilingualBlocks（渲染管线真实配对）----
{
  const course = JSON.parse(readFileSync(join(ROOT, "content/courses/njuos/course.json"), "utf8"));
  const COURSE_DIR = join(ROOT, "content/courses/njuos");
  const pages: { id: string; item: string }[] = [];
  for (const m of course.modules) for (const it of m.items) for (const p of it.pages) pages.push({ id: p.id, item: it.id });
  let aligned = 0;
  let misaligned = 0;
  let orphans = 0;
  for (const { id, item } of pages) {
    const zhPath = join(COURSE_DIR, `${id}.md`);
    const enPath = join(COURSE_DIR, `${id}.en.md`);
    if (!existsSync(zhPath) || !existsSync(enPath)) {
      misaligned++;
      console.log(`[FAIL] 页面缺失：${item}/${id}`);
      continue;
    }
    const zhBlocks = splitMdBlocks(readFileSync(zhPath, "utf8"));
    const enBlocks = splitMdBlocks(readFileSync(enPath, "utf8"));
    let bad = false;
    if (zhBlocks.length !== enBlocks.length) bad = true;
    if (!bad) {
      for (let i = 0; i < zhBlocks.length; i++) {
        const a = zhBlocks[i];
        const b = enBlocks[i];
        if (a.kind !== b.kind) { bad = true; break; }
        if (a.kind === "heading" && a.depth !== b.depth) { bad = true; break; }
        if ((a.kind === "code" || a.kind === "math") && a.text.trim() !== b.text.trim()) { bad = true; break; }
      }
    }
    const rows = alignBilingualBlocks(enBlocks, zhBlocks);
    const o = rows.filter((r) => r.kind === "pair" && (r.en === "" || r.zh === "")).length;
    orphans += o;
    if (bad || o > 0) {
      misaligned++;
      console.log(`[FAIL] ${item}/${id}：${bad ? "块结构错位" : ""}${o > 0 ? `孤段 ${o}` : ""}`);
    } else aligned++;
  }
  console.log(`[${misaligned === 0 ? "PASS" : "FAIL"}] alignBilingualBlocks：${pages.length} 页中 ${aligned} 页严格对齐、0 单语孤段（错位 ${misaligned}，孤段合计 ${orphans}）`);
  if (misaligned > 0) failed++;
}

console.log(failed === 0 ? "\n四件套全部 PASS" : `\n${failed} 项 FAIL`);
process.exit(failed ? 1 : 0);
