/**
 * CS144 + 15-445 全量自查：npx tsx scripts/courses/cs144/check.mts（在仓库根目录跑）。
 * 检查（只覆盖这两门课的独占目录）：
 *   1. 两个课程包过 CoursePackage.parse（hiana-course@1）
 *   2. 9 个作业包全部过 parseAssignment（hiana-assignment@1，含起始文件存在性）
 *   3. content/exams/ 下两门课的考试过 Exam.parse（hiana-exam@1）
 *   4. 全部 .md + .en.md 双语对齐（scripts/courses/cs144/check_align.py）
 *   5. 汇总条目 / 练手题 / 视频源 / 判题题型数字
 * 判题实测（参考解 AC / 骨架 WA）不在此脚本：参考解不进公开仓库，
 * 实测驱动见 .staging/cs144-refs/judge_local.mts（本机开发环境）。
 */
import { readFileSync, readdirSync, existsSync, statSync } from "node:fs";
import { join } from "node:path";
import { parsePackage } from "../../../src/shared/package.ts";
import { parseAssignment } from "../../../src/shared/problem.ts";
import { Exam } from "../../../src/shared/exam.ts";

const ROOT = "/home/smilewei/1_Shanmoew/600_Coding/HIEU-HINA";
let failures = 0;

function fail(msg: string) {
  failures++;
  console.error(`  ✗ ${msg}`);
}

function listFiles(dir: string, base = dir): string[] {
  const out: string[] = [];
  if (!existsSync(dir)) return out;
  for (const name of readdirSync(dir).sort()) {
    if (name === "__pycache__" || name.startsWith(".")) continue;
    const p = join(dir, name);
    if (statSync(p).isDirectory()) out.push(...listFiles(p, base));
    else out.push(p.slice(base.length + 1));
  }
  return out;
}

// 1. 课程包
console.log("== 课程包 CoursePackage.parse ==");
for (const slug of ["cs144", "15445"]) {
  const raw = JSON.parse(readFileSync(join(ROOT, "content/courses", slug, "course.json"), "utf8"));
  const r = parsePackage(raw);
  if (!r.ok) {
    fail(`${slug}/course.json：${r.errors.join("；")}`);
    continue;
  }
  const pkg = r.pkg;
  const items = pkg.modules.flatMap((m) => m.items);
  const lectures = items.filter((i) => i.kind === "lecture");
  const withPages = items.filter((i) => i.pages.length > 0);
  const practice = items.reduce((n, i) => n + i.practice.length, 0);
  const videos = items.reduce((n, i) => n + i.videos.length, 0);
  // 每个页面都有对应的 .md 和 .en.md
  for (const it of items) {
    for (const p of it.pages) {
      for (const suffix of [".md", ".en.md"]) {
        const f = join(ROOT, "content/courses", slug, `${p.id}${suffix}`);
        if (!existsSync(f)) fail(`${slug}/${p.id}${suffix} 不存在（course.json 引用的页面）`);
      }
    }
  }
  console.log(
    `  ✓ ${slug}：${pkg.modules.length} 模块 / ${items.length} 条目 / ${lectures.length} 讲 / 站内正文页 ${withPages.length} / 练手题 ${practice} / 视频源 ${videos}（课时合计 ${items.reduce((n, i) => n + i.periods, 0)}）`,
  );
  if (videos === 0) console.log(`    （注意：${slug} 的视频源还没配，跑 scripts/courses/${slug}/build.mts 前先填 videos.json）`);
}

// 2. 作业包
console.log("== 作业包 parseAssignment ==");
for (const slug of ["cs144", "15445"]) {
  const dir = join(ROOT, "content/oj/assignments", slug);
  const assignments = readdirSync(dir).sort();
  let problemsTotal = 0;
  let byKind = new Map<string, number>();
  for (const id of assignments) {
    const aDir = join(dir, id);
    const file = join(aDir, "assignment.json");
    if (!existsSync(file)) continue;
    const files = listFiles(join(aDir, "files"));
    const r = parseAssignment(JSON.parse(readFileSync(file, "utf8")), files);
    if (!r.ok) {
      fail(`${slug}/${id}：${r.errors.join("；")}`);
      continue;
    }
    const a = r.value;
    problemsTotal += a.problems.length;
    for (const p of a.problems) {
      byKind.set(p.tests.kind, (byKind.get(p.tests.kind) ?? 0) + 1);
      if (!p.statementEn) fail(`${slug}/${id}/${p.id}：缺英文题面 statementEn`);
      if ((p.hints?.length ?? 0) === 0) fail(`${slug}/${id}/${p.id}：缺三级提示 hints`);
      if (a.language !== "zh") fail(`${slug}/${id}：language 应为 zh`);
    }
    console.log(`  ✓ ${slug}/${id}：${a.problems.length} 题（${a.problems.map((p) => p.id).join("、")}）`);
  }
  console.log(`  小计：${assignments.length} 份作业、${problemsTotal} 道题；判题方式 ${JSON.stringify(Object.fromEntries(byKind))}`);
}

// 3. 考试
console.log("== 考试 Exam.parse ==");
for (const f of readdirSync(join(ROOT, "content/exams")).sort()) {
  if (!/^((cs144)|(15445))-.+\.json$/.test(f)) continue;
  try {
    const e = Exam.parse(JSON.parse(readFileSync(join(ROOT, "content/exams", f), "utf8")));
    const points = e.sections.reduce((n, s) => n + s.questions.reduce((m, q) => m + q.points, 0), 0);
    console.log(`  ✓ ${f}：${e.sections.length} 大题 / ${e.sections.reduce((n, s) => n + s.questions.length, 0)} 题 / ${points} 分 / ${e.minutes} 分钟`);
  } catch (err) {
    fail(`${f}：${(err as Error).message}`);
  }
}

// 4. 双语对齐
console.log("== 双语对齐（check_align.py）==");
import { execFileSync } from "node:child_process";
for (const slug of ["cs144", "15445"]) {
  try {
    const out = execFileSync("python3", [join(ROOT, "scripts/courses/cs144/check_align.py"), join(ROOT, "content/courses", slug)], { encoding: "utf8" });
    const lines = out.trim().split("\n").filter((l) => l.startsWith("["));
    const missing = lines.filter((l) => l.startsWith("[缺失]"));
    for (const m of missing) console.log(`    ${m}`);
    console.log(`  ✓ ${slug}：${lines.length - missing.length} 个页面对齐，${missing.length} 个缺英文版`);
  } catch (err) {
    fail(`${slug} 对齐检查失败：${(err as Error).message.split("\n").slice(0, 5).join(" | ")}`);
  }
}

console.log(failures === 0 ? "\n全部检查通过" : `\n${failures} 项不通过`);
if (failures > 0) process.exit(1);
