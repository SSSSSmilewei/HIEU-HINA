// 抽查 alignBilingualBlocks 对齐效果：对若干已完成的双语页，报告标题/共享公式/配对段落数，
// 并确认没有一侧为空的配对（中文有英文缺或反之）。
// 用法：npx -y bun@1.4.4 scripts/courses/mit1801/check_align.ts [pageId ...]
import { readFileSync } from "node:fs";
import { splitMdBlocks, alignBilingualBlocks } from "../../../src/client/bilingual";

const pages = process.argv.slice(2).length
  ? process.argv.slice(2)
  : ["ses2-notes", "ses9-notes", "ses31-notes", "ses1-examples", "ses60-examples", "ps1", "ps9", "exam1", "final", "guide", "ses41-notes"];
let bad = 0;
for (const p of pages) {
  let zh: string, en: string;
  try {
    zh = readFileSync(`content/courses/mit-1801/${p}.md`, "utf8");
    en = readFileSync(`content/courses/mit-1801/${p}.en.md`, "utf8");
  } catch {
    console.log(`${p}: .en.md 尚未生成，跳过`);
    continue;
  }
  const rows = alignBilingualBlocks(splitMdBlocks(en), splitMdBlocks(zh));
  const heads = rows.filter((r) => r.kind === "heading").length;
  const shared = rows.filter((r) => r.kind === "shared").length;
  const pairs = rows.filter((r) => r.kind === "pair").length;
  const emptySide = rows.filter((r) => r.kind === "pair" && (!r.en || !r.zh)).length;
  const zhBlocks = splitMdBlocks(zh).length;
  const enBlocks = splitMdBlocks(en).length;
  console.log(
    `${p}: zh块 ${zhBlocks} / en块 ${enBlocks} -> 行 ${rows.length}（标题 ${heads}，共享公式 ${shared}，成对 ${pairs}，单侧空 ${emptySide}）`,
  );
  if (zhBlocks !== enBlocks || emptySide > 0) bad++;
}
console.log(bad === 0 ? "对齐抽查通过：块数一致、无单侧空" : `对齐抽查发现 ${bad} 页异常`);
process.exit(bad === 0 ? 0 : 1);
