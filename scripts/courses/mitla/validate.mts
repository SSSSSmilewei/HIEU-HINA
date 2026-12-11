/**
 * mitla 交付校验：
 * 1. course.json 过 CoursePackage.parse；
 * 2. content/exams/mitla-*.json 过 Exam.parse（hiana-exam@1）；
 * 3. 抽 5 对双语页跑真实的 alignBilingualBlocks，统计「上英下中」配对情况。
 *
 * 用法（仓库根目录）：npx -y bun@1.4.4 scripts/courses/mitla/validate.mts
 */
import { readFileSync } from "node:fs";
import { CoursePackage } from "../../../src/shared/package";
import { Exam, examTotal } from "../../../src/shared/exam";
import { splitMdBlocks, alignBilingualBlocks, type BilingualRow } from "../../../src/client/bilingual";

const dir = "content/courses/mitla";

const course = CoursePackage.parse(JSON.parse(readFileSync(`${dir}/course.json`, "utf8")));
const nPages = course.modules.flatMap((m) => m.items).flatMap((it) => it.pages).length;
const nItems = course.modules.flatMap((m) => m.items).length;
const nPractice = course.modules.flatMap((m) => m.items).reduce((n, it) => n + it.practice.length, 0);
console.log(`✔ course.json: CoursePackage.parse 通过；${course.modules.length} 模块 / ${nItems} 条目 / ${nPages} 页面 / ${nPractice} 练手题`);

for (const f of ["mitla-exam1", "mitla-exam2", "mitla-exam3", "mitla-final"]) {
  const raw = JSON.parse(readFileSync(`content/exams/${f}.json`, "utf8"));
  const e = Exam.parse(raw);
  const nQ = e.sections.reduce((n, s) => n + s.questions.length, 0);
  const ids = new Set(course.modules.flatMap((m) => m.items).map((it) => it.id));
  if (!ids.has(e.item!)) throw new Error(`${f}: item ${e.item} 不在 course.json 条目里`);
  console.log(`✔ ${f}.json: Exam.parse 通过；${e.sections.length} 大题 / ${nQ} 小题 / 共 ${examTotal(e)} 分 / ${e.minutes} 分钟 / certificate=${e.certificate} / item=${e.item}`);
}

// 抽查 5 对双语页的真实对齐效果
const samples = ["ses1-1-notes", "ses1-1-problems", "ses2-5-notes", "ses3-8-problems", "final-ex-problems"];
for (const pid of samples) {
  const zh = readFileSync(`${dir}/${pid}.md`, "utf8");
  const en = readFileSync(`${dir}/${pid}.en.md`, "utf8");
  const rows: BilingualRow[] = alignBilingualBlocks(splitMdBlocks(en), splitMdBlocks(zh));
  const pair = rows.filter((r) => r.kind === "pair").length;
  const shared = rows.filter((r) => r.kind === "shared").length;
  const heading = rows.filter((r) => r.kind === "heading").length;
  const half = rows.filter((r) => r.kind === "pair" && (!r.en || !r.zh)).length;
  console.log(`${pid}: ${rows.length} 行（配对 ${pair} / 共用公式·代码 ${shared} / 标题 ${heading}；缺半边 ${half}）`);
  if (half > 0) throw new Error(`${pid}: 有 ${half} 行只有一边，对齐可疑`);
}
console.log("✔ alignBilingualBlocks 抽查 5 对全部有完整的上英下中配对");
