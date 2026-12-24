/**
 * 新课公用：由「元信息 + 单元 + 练手题目录」写出 course.json，并检查每个条目的正文都在。
 *
 * 练手题放在 <practiceDir>/<条目 id>.json（数组，格式见 src/shared/package.ts 的 Practice）。
 * 选择题的正确答案在源文件里可以都写在同一个位置，这里按题目 id 固定地打乱选项，保证每次构建结果一样。
 */
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

function hash(s) {
  let h = 2166136261;
  for (const ch of s) h = Math.imul(h ^ ch.codePointAt(0), 16777619) >>> 0;
  return h;
}

function shuffle(q, seed) {
  if (q.type !== "choice" || q.keepOrder) return q;
  const order = q.options.map((_, i) => i).sort((a, b) => hash(`${seed}:${a}`) - hash(`${seed}:${b}`));
  const at = (i) => order.indexOf(i);
  return { ...q, options: order.map((i) => q.options[i]), answer: Array.isArray(q.answer) ? q.answer.map(at).sort((a, b) => a - b) : at(q.answer) };
}

export function writeCourse(out, meta, modules, practiceDir) {
  const missing = [];
  const stat = { items: 0, practice: 0, code: 0 };
  const full = modules.map((m) => ({
    id: m.id,
    title: m.title,
    ...(m.group ? { group: m.group } : {}),
    ...(m.summary ? { summary: m.summary } : {}),
    items: m.items.map((it) => {
      const pages = it.pages ?? [{ id: it.id, title: it.title }];
      for (const p of pages) if (!existsSync(join(out, `${p.id}.md`))) missing.push(p.id);
      const file = join(practiceDir, `${it.id}.json`);
      const practice = existsSync(file) ? JSON.parse(readFileSync(file, "utf8")).map((q) => { const { keepOrder, ...rest } = shuffle(q, `${it.id}/${q.id}`); return rest; }) : [];
      stat.items++;
      stat.practice += practice.length;
      stat.code += practice.filter((q) => q.type === "code").length;
      return { id: it.id, kind: it.kind, title: it.title, periods: it.periods ?? 1, ...(it.optional ? { optional: true } : {}), pages, videos: it.videos ?? [], links: it.links ?? [], practice };
    }),
  }));
  if (missing.length) throw new Error(`没有正文的页：${missing.join("、")}`);
  writeFileSync(join(out, "course.json"), `${JSON.stringify({ format: "hiana-course@1", ...meta, modules: full }, null, 1)}\n`);
  console.log(`course.json：${full.length} 个单元，${stat.items} 个条目，练手题 ${stat.practice} 道（代码题 ${stat.code} 道）`);
}
