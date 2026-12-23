// CS231n 课程包校验：CoursePackage.parse、作业包 parseAssignment、Exam.parse、页面文件齐全。
// 用法：npx -y bun@1.4.4 scripts/courses/cs231n/verify.ts
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { Marked } from "marked";
import katex from "katex";
import { parsePackage } from "../../../src/shared/package.ts";
import { parseAssignment } from "../../../src/shared/problem.ts";
import { Exam } from "../../../src/shared/exam.ts";

const ROOT = new URL("../../../", import.meta.url).pathname;
const DIR = join(ROOT, "content/courses/cs231");

let bad = 0;
const fail = (msg: string) => {
  bad++;
  console.log("✗", msg);
};

// 1. 课程包
const raw = JSON.parse(readFileSync(join(DIR, "course.json"), "utf8"));
const r = parsePackage(raw);
if (!r.ok) {
  for (const e of r.errors) fail("course.json：" + e);
} else {
  const pkg = r.pkg;
  const items = pkg.modules.flatMap((m) => m.items);
  console.log(`✓ course.json：${pkg.modules.length} 模块、${items.length} 条目、${items.reduce((n, i) => n + i.practice.length, 0)} 练手题、学时 ${pkg.hours}`);
  // 2. 每个条目的页面文件都要有中文正文；讲义/阅读还要有英文对照
  for (const it of items) {
    for (const p of it.pages) {
      const zh = join(DIR, `${p.id}.md`);
      if (!existsSync(zh)) fail(`${it.id}/${p.id}：缺中文正文 ${p.id}.md`);
      const en = join(DIR, `${p.id}.en.md`);
      if (!existsSync(en)) fail(`${it.id}/${p.id}：缺英文对照 ${p.id}.en.md`);
    }
  }
  // 3. 作业条目要有对应作业包（按 assignment.item 字段匹配，不是按目录名），
  //    作业包的 item 字段要指向存在的条目
  const itemIds = new Set(items.map((i) => i.id));
  const assignRoot = join(ROOT, "content/oj/assignments/cs231");
  for (const aid of readdirSync(assignRoot)) {
    const dir = join(assignRoot, aid);
    const file = join(dir, "assignment.json");
    if (!existsSync(file)) continue;
    const files = existsSync(join(dir, "files")) ? readdirSync(join(dir, "files")) : [];
    const ar = parseAssignment(JSON.parse(readFileSync(file, "utf8")), files);
    if (!ar.ok) {
      for (const e of ar.errors) fail(`作业包 ${aid}：${e}`);
      continue;
    }
    if (!itemIds.has(ar.value.item!)) fail(`作业包 ${aid} 的 item 字段 ${ar.value.item} 不在课程条目里`);
    else console.log(`✓ 作业包 ${aid}（条目 ${ar.value.item}）：${ar.value.problems.length} 题`);
  }
  // 4. 考试条目
  for (const it of items) {
    if (it.kind !== "exam") continue;
    const file = join(ROOT, `content/exams/cs231-final.json`);
    if (!existsSync(file)) {
      fail(`考试条目 ${it.id}：缺 content/exams/cs231-final.json`);
      continue;
    }
    const er = Exam.safeParse(JSON.parse(readFileSync(file, "utf8")));
    if (!er.success) for (const e of er.error.issues.slice(0, 10)) fail(`考试 ${it.id}：${e.path.join(".")} ${e.message}`);
    else if (er.data.item !== it.id) fail(`考试 JSON 的 item 是 ${er.data.item}，与条目 id ${it.id} 不符`);
    else {
      const total = er.data.sections.reduce((n, s) => n + s.questions.reduce((m, q) => m + q.points, 0), 0);
      console.log(`✓ 考试 ${er.data.id}：${er.data.sections.length} 大题、${er.data.sections.reduce((n, s) => n + s.questions.length, 0)} 小题、共 ${total} 分、限时 ${er.data.minutes} 分钟`);
    }
  }
  // 5. 练手题答案下标
  for (const it of items)
    for (const q of it.practice)
      if (q.type === "choice") {
        const a = Array.isArray(q.answer) ? q.answer : [q.answer];
        if (a.some((x) => x >= q.options.length)) fail(`${it.id}/${q.id}：答案下标超出选项`);
        if (!q.options.length) fail(`${it.id}/${q.id}：没有选项`);
      }
  // 6. KaTeX 零报错与 Kramdown 裸露门禁
  const formulas: { file: string; tex: string; display: boolean }[] = [];
  for (const f of readdirSync(DIR).filter((x) => x.endsWith(".md")).sort()) {
    const md = readFileSync(join(DIR, f), "utf8");
    const m = new Marked({ gfm: true });
    m.use({
      extensions: [
        {
          name: "blockMath",
          level: "block" as const,
          start: (s: string) => s.match(/^ {0,3}(\$\$|\\\[)/m)?.index,
          tokenizer(s: string) {
            const r = /^ {0,3}(?:\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\])[ \t]*(?:\n|$)/.exec(s);
            if (r) return { type: "blockMath", raw: r[0], text: (r[1] ?? r[2]).trim() };
          },
          renderer(t: { text: string }) {
            formulas.push({ file: f, tex: t.text, display: true });
            return "";
          },
        },
        {
          name: "inlineMath",
          level: "inline" as const,
          start: (s: string) => s.match(/\$|\\[(\[]/)?.index,
          tokenizer(s: string) {
            const r = /^\$\$([^$]+?)\$\$/.exec(s) ?? /^\\\[([\s\S]+?)\\\]/.exec(s);
            if (r) return { type: "inlineMath", raw: r[0], text: r[1].trim(), display: true };
            const p = /^\\\(([\s\S]+?)\\\)/.exec(s) ?? /^\$(?=\S)([^$\n]*?\S)\$(?!\d)/.exec(s);
            if (p) return { type: "inlineMath", raw: p[0], text: p[1].trim(), display: false };
          },
          renderer(t: { text: string; display?: boolean }) {
            formulas.push({ file: f, tex: t.text, display: !!t.display });
            return "";
          },
        },
      ],
    });
    m.parse(md, { async: false });
  }
  let katexErr = 0;
  for (const item of formulas) {
    try {
      katex.renderToString(item.tex, { displayMode: item.display, throwOnError: true, strict: "ignore" });
    } catch (e: any) {
      katexErr++;
      fail(`KaTeX(${item.file}): ${e?.message ?? e}`);
    }
  }
  if (!katexErr) console.log(`✓ KaTeX 渲染：全部 ${formulas.length} 条公式零报错`);
}

console.log(bad ? `\n${bad} 个问题` : "\n全部通过");
process.exit(bad ? 1 : 0);
