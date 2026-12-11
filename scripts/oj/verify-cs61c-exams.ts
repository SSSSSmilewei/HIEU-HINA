/** 校验新写的 CS61C 考核：Exam.parse + 和 course.json 条目 id 匹配。 */
import { readFileSync } from "node:fs";
import { Exam, examTotal } from "../../src/shared/exam";

let bad = 0;
for (const id of ["cs61c-mt1", "cs61c-final"]) {
  const raw = JSON.parse(readFileSync(`content/exams/${id}.json`, "utf8"));
  const r = Exam.safeParse(raw);
  if (!r.success) {
    bad++;
    console.log(`[FAIL] ${id}:`, r.error.issues.slice(0, 5).map((i) => `${i.path.join(".")}: ${i.message}`).join("; "));
  } else {
    console.log(`[OK] ${id}: ${r.data.sections.length} 大题 ${r.data.sections.reduce((n, s) => n + s.questions.length, 0)} 题，共 ${examTotal(r.data)} 分，限时 ${r.data.minutes} 分钟，条目 ${r.data.item}`);
  }
}
const course = JSON.parse(readFileSync("content/courses/cs61c/course.json", "utf8"));
const items = new Set(course.modules.flatMap((m: { items: { id: string }[] }) => m.items.map((i) => i.id)));
for (const id of ["cs61c-mt1", "cs61c-final"]) {
  const raw = JSON.parse(readFileSync(`content/exams/${id}.json`, "utf8"));
  console.log(`${id}.item = ${raw.item} → course.json ${items.has(raw.item) ? "存在" : "不存在！"}`);
  if (!items.has(raw.item)) bad++;
}
process.exit(bad ? 1 : 0);
