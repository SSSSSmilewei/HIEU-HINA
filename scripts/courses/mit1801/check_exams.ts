// 校验 MIT 18.01SC 的 5 份考核：Exam.parse() 全过 + item 与 course.json 条目 id 精确匹配。
// 用法：npx -y bun@1.4.4 scripts/courses/mit1801/check_exams.ts
import { Exam } from "../../../src/shared/exam";
import { readFileSync, readdirSync } from "node:fs";

const course = JSON.parse(readFileSync("content/courses/mit-1801/course.json", "utf8"));
const items = course.modules.flatMap((m: any) => m.items);
const examItems = items.filter((it: any) => it.kind === "exam").map((it: any) => it.id);
console.log("course.json 考试条目 id:", examItems.join(" "));

const files = readdirSync("content/exams").filter((f) => f.startsWith("mit-1801-")).sort();
if (files.length !== 5) throw new Error(`expected 5 exam files, found ${files.length}`);
let questions = 0;
let points = 0;
for (const f of files) {
  const e = Exam.parse(JSON.parse(readFileSync(`content/exams/${f}`, "utf8")));
  if (e.course !== "mit-1801") throw new Error(`${f}: course mismatch`);
  if (!examItems.includes(e.item!)) throw new Error(`${f}: item "${e.item}" 不在 course.json 考试条目里`);
  const q = e.sections.reduce((n, s) => n + s.questions.length, 0);
  const p = e.sections.reduce((n, s) => n + s.questions.reduce((m, x) => m + x.points, 0), 0);
  questions += q;
  points += p;
  console.log(`${e.id}: Exam.parse 通过，item=${e.item} 匹配，${q} 题 ${p} 分，certificate=${e.certificate}`);
}
console.log(`合计 ${questions} 题 ${points} 分`);
