/**
 * nju-softwareanalysis 交付校验：
 * 1. course.json 过 CoursePackage.parse；guide 必须是首条目；每页 .md 有文件、非空；
 * 2. 5 份作业包过 parseAssignment（assignment.json + files 完整性、题面双语齐备）；
 * 3. content/exams/nju-softwareanalysis-final.json 过 Exam.parse，item 与课程条目对得上；
 * 4. 全量双语页跑真实的 alignBilingualBlocks：成对行零单侧空。
 *
 * 用法（仓库根目录）：npx -y bun@1.4.4 scripts/courses/nju-softwareanalysis/validate.mts
 */
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { CoursePackage } from "../../../src/shared/package";
import { Exam, examTotal } from "../../../src/shared/exam";
import { parseAssignment } from "../../../src/shared/problem";
import { splitMdBlocks, alignBilingualBlocks, type BilingualRow } from "../../../src/client/bilingual";

const dir = "content/courses/nju-softwareanalysis";

const course = CoursePackage.parse(JSON.parse(readFileSync(`${dir}/course.json`, "utf8")));
const nPages = course.modules.flatMap((m) => m.items).flatMap((it) => it.pages).length;
const nItems = course.modules.flatMap((m) => m.items).length;
const nPractice = course.modules.flatMap((m) => m.items).reduce((n, it) => n + it.practice.length, 0);
const first = course.modules[0].items[0];
if (first.id !== "guide") throw new Error("第一个条目必须是学习指南");
console.log(`✔ course.json: CoursePackage.parse 通过；${course.modules.length} 模块 / ${nItems} 条目 / ${nPages} 页面 / 练手题 ${nPractice} 道`);

for (const aid of ["a1-dataflow", "a2-constant", "a3-interprocedural", "a4-pointer", "a5-security"]) {
  const adir = `content/oj/assignments/nju-softwareanalysis/${aid}`;
  const files: string[] = [];
  const walk = (rel: string) => {
    for (const f of readdirSync(join(adir, "files", rel), { withFileTypes: true })) {
      const p = rel ? `${rel}/${f.name}` : f.name;
      if (f.isDirectory()) walk(p);
      else files.push(p);
    }
  };
  walk("");
  const r = parseAssignment(JSON.parse(readFileSync(join(adir, "assignment.json"), "utf8")), files);
  if (!r.ok) throw new Error(`${aid}: ${r.errors.join("；")}`);
  const itemIds = new Set(course.modules.flatMap((m) => m.items).map((it) => it.id));
  if (!itemIds.has(r.value.item!)) throw new Error(`${aid}: item ${r.value.item} 不在 course.json 条目里`);
  const noEn = r.value.problems.filter((p) => !p.statementEn).length;
  if (noEn) throw new Error(`${aid}: ${noEn} 道题缺英文题面`);
  console.log(`✔ ${aid}: parseAssignment 通过；${r.value.problems.length} 题、${files.length} 个起始文件、题面双语齐备、item=${r.value.item}`);
}

const raw = JSON.parse(readFileSync("content/exams/nju-softwareanalysis-final.json", "utf8"));
const e = Exam.parse(raw);
const nQ = e.sections.reduce((n, s) => n + s.questions.length, 0);
const ids = new Set(course.modules.flatMap((m) => m.items).map((it) => it.id));
if (!ids.has(e.item!)) throw new Error(`exam item ${e.item} 不在 course.json 条目里`);
console.log(`✔ nju-softwareanalysis-final.json: Exam.parse 通过；${e.sections.length} 大题 / ${nQ} 小题 / 共 ${examTotal(e)} 分 / ${e.minutes} 分钟 / certificate=${e.certificate} / item=${e.item}`);

// 全量双语对齐（真实 alignBilingualBlocks）
let pairs = 0;
let half = 0;
for (const m of course.modules)
  for (const it of m.items)
    for (const p of it.pages) {
      const zh = readFileSync(`${dir}/${p.id}.md`, "utf8");
      if (!existsSync(`${dir}/${p.id}.en.md`)) throw new Error(`${p.id}: 缺 .en.md`);
      const en = readFileSync(`${dir}/${p.id}.en.md`, "utf8");
      const rows: BilingualRow[] = alignBilingualBlocks(splitMdBlocks(en), splitMdBlocks(zh));
      const bad = rows.filter((r) => r.kind === "pair" && (!r.en || !r.zh)).length;
      pairs++;
      half += bad;
    }
console.log(`✔ alignBilingualBlocks 全量：${pairs} 对页面，单侧空行 ${half}`);
if (half > 0) throw new Error(`有 ${half} 行只有一边，对齐可疑`);
console.log("✔ nju-softwareanalysis 交付门禁全部通过");
