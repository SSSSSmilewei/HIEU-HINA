/**
 * 全量 .md + .en.md 对齐检查（mit6-s081）。
 *
 * 检查每个课程页面：
 *   1. <id>.md 和 <id>.en.md 都存在（导出的讲义页必须双语）；
 *   2. 用前端同一个分块函数（src/client/bilingual.ts 的 splitMdBlocks）把两份 Markdown
 *      拆成内容块，逐块比较：块数一致、类型一致（标题/代码/公式/表格/段落…）、
 *      标题层级一致、代码块与公式块逐字一致（两种语言里代码不该有差别）。
 *   3. 对照渲染管线（alignBilingualBlocks）能配对成功且没有整篇只有单语的段落堆积。
 *
 * 运行：npx -y bun@1.4.4 run scripts/courses/csapp/check-align.ts
 */
import { readFileSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { splitMdBlocks, alignBilingualBlocks } from "../../../src/client/bilingual";

const ROOT = join(dirname(new URL(import.meta.url).pathname), "../../..");
const COURSE_DIR = join(ROOT, "content/courses/mit6-s081");
const SKIP = new Set<string>([]); // 允许单语的页面 id（暂无）

const course = JSON.parse(readFileSync(join(COURSE_DIR, "course.json"), "utf8"));
const pages: { id: string; title: string; item: string }[] = [];
for (const m of course.modules)
  for (const it of m.items)
    for (const p of it.pages) pages.push({ id: p.id, title: p.title, item: it.id });

let missing = 0;
let ok = 0;
let failed = 0;
const problems: string[] = [];

for (const { id, item } of pages) {
  const zhPath = join(COURSE_DIR, `${id}.md`);
  const enPath = join(COURSE_DIR, `${id}.en.md`);
  const hasZh = existsSync(zhPath);
  const hasEn = existsSync(enPath);
  if (!hasZh && !hasEn) {
    missing++;
    problems.push(`[缺失] ${item}/${id}：中文和英文页面都不存在`);
    continue;
  }
  if (!hasEn && !SKIP.has(id)) {
    missing++;
    problems.push(`[缺英文] ${item}/${id}：没有 ${id}.en.md（导出的讲义页必须双语）`);
  }
  if (!hasZh) {
    missing++;
    problems.push(`[缺中文] ${item}/${id}：没有 ${id}.md`);
  }
  if (!hasZh || !hasEn) continue;

  const zh = readFileSync(zhPath, "utf8");
  const en = readFileSync(enPath, "utf8");
  const zhBlocks = splitMdBlocks(zh);
  const enBlocks = splitMdBlocks(en);
  if (zhBlocks.length !== enBlocks.length) {
    failed++;
    problems.push(`[块数不同] ${item}/${id}：中文 ${zhBlocks.length} 块 vs 英文 ${enBlocks.length} 块`);
    continue;
  }
  let bad = false;
  for (let i = 0; i < zhBlocks.length; i++) {
    const a = zhBlocks[i];
    const b = enBlocks[i];
    if (a.kind !== b.kind) {
      problems.push(`[块类型] ${item}/${id} 第 ${i + 1} 块：中文是 ${a.kind}，英文是 ${b.kind}（中文开头：${a.text.slice(0, 40).replaceAll("\n", " ")}）`);
      bad = true;
      break;
    }
    if (a.kind === "heading" && a.depth !== b.depth) {
      problems.push(`[标题层级] ${item}/${id} 第 ${i + 1} 块：中文 h${a.depth} vs 英文 h${b.depth}（${a.text.slice(0, 40)}）`);
      bad = true;
      break;
    }
    if (a.kind === "code" || a.kind === "math") {
      const norm = (s: string) => s.replace(/\r\n?/g, "\n").trim();
      if (norm(a.text) !== norm(b.text)) {
        problems.push(`[代码/公式不一致] ${item}/${id} 第 ${i + 1} 块：两种语言的代码块内容不同（开头：${a.text.slice(0, 50).replaceAll("\n", " ")}）`);
        bad = true;
        break;
      }
    }
  }
  if (!bad) {
    // 再过一遍真实渲染管线，确认逐段配对成立（返回行里不出现整段只有一种语言）
    const rows = alignBilingualBlocks(enBlocks, zhBlocks);
    const orphan = rows.filter((r) => r.kind === "pair" && (r.en === "" || r.zh === "")).length;
    if (orphan > 0) {
      failed++;
      problems.push(`[单语孤段] ${item}/${id}：渲染管线里有 ${orphan} 行只有一种语言（多半是段落错位）`);
    } else ok++;
  } else failed++;
}

console.log(`页面总数 ${pages.length}，双语且严格对齐 ${ok}，不对齐 ${failed}，缺文件 ${missing}`);
if (problems.length) {
  console.log("\n问题清单（前 40 条）：");
  for (const p of problems.slice(0, 40)) console.log("  " + p);
  if (problems.length > 40) console.log(`  ……共 ${problems.length} 条`);
}
process.exit(failed + missing > 0 ? 1 : 0);
