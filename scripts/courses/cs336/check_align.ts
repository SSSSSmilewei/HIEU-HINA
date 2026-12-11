/**
 * CS336 讲义页双语对齐体检（全量，不许抽查）：
 * 用真实渲染管线 src/client/bilingual 的 splitMdBlocks + alignBilingualBlocks 逐页跑，
 * 出现 kind === "pair" 且 en 或 zh 为空的单语孤段即未对齐；另查公式/代码块逐字相同、
 * 页面文件齐全、中文字节数下限。
 *
 * 运行：npx -y bun@1.4.4 run scripts/courses/cs336/check_align.ts
 */
import { existsSync, readFileSync, readdirSync, statSync } from "node:fs";
import { join } from "node:path";
import { splitMdBlocks, alignBilingualBlocks, type BilingualRow, type MdBlock } from "../../../src/client/bilingual";

const ROOT = join(new URL(".", import.meta.url).pathname, "../../..");
const PAGES = join(ROOT, "scripts/courses/cs336/pages");

let bad = 0;
const fail = (msg: string) => {
  bad++;
  console.log("✗", msg);
};

const zhFiles = new Set(readdirSync(PAGES).filter((f) => f.endsWith(".md") && !f.endsWith(".en.md")));
const enFiles = new Set(readdirSync(PAGES).filter((f) => f.endsWith(".en.md")));

for (const f of zhFiles) {
  const id = f.slice(0, -3);
  const zhPath = join(PAGES, f);
  const enPath = join(PAGES, `${id}.en.md`);
  if (!enFiles.has(`${id}.en.md`)) {
    fail(`${id}: 缺英文对照 ${id}.en.md`);
    continue;
  }
  const zh = readFileSync(zhPath, "utf8");
  const en = readFileSync(enPath, "utf8");

  // 1. 块级对齐：真实管线全量跑
  const zhBlocks: MdBlock[] = splitMdBlocks(zh);
  const enBlocks: MdBlock[] = splitMdBlocks(en);
  const rows: BilingualRow[] = alignBilingualBlocks(enBlocks, zhBlocks);
  const orphans = rows.filter((r) => r.kind === "pair" && (!r.en || !r.zh));
  for (const o of orphans) {
    const side = o.en ? "英文侧多出" : "中文侧多出";
    fail(`${id}: 单语孤段（${side}）：${(o.en || o.zh).slice(0, 90)}`);
  }
  const shared = rows.filter((r) => r.kind === "shared").length;

  // 2. 块类型序列一致（标题深度配对是标题 LCS 的前提）
  const kinds = (bs: MdBlock[]) => bs.map((b) => (b.kind === "heading" ? `h${b.depth}` : b.kind)).join(",");
  if (kinds(zhBlocks) !== kinds(enBlocks)) {
    const kz = kinds(zhBlocks).split(",");
    const ke = kinds(enBlocks).split(",");
    const n = Math.max(kz.length, ke.length);
    for (let i = 0; i < n; i++) if (kz[i] !== ke[i]) { fail(`${id}: 第 ${i + 1} 块类型不一致 zh=${kz[i]} en=${ke[i]}`); break; }
  }

  // 3. 代码/公式块必须逐字相同（isSharedBlock 的口径：trim 后全等）
  const pick = (bs: MdBlock[]) => bs.filter((b) => b.kind === "code" || b.kind === "math").map((b) => b.text.trim());
  const cz = pick(zhBlocks), ce = pick(enBlocks);
  if (cz.length !== ce.length) fail(`${id}: 公式/代码块数量不一致 zh=${cz.length} en=${ce.length}`);
  for (let i = 0; i < Math.min(cz.length, ce.length); i++) {
    if (cz[i] !== ce[i]) fail(`${id}: 第 ${i + 1} 个公式/代码块两侧不逐字相同（对照模式会重复渲染）：\n  zh=${cz[i].slice(0, 100)}\n  en=${ce[i].slice(0, 100)}`);
  }

  // 4. 英文页不允许残留中文；$ 定界符配平
  if (/[\u4e00-\u9fff]/.test(en.replace(/[\u4e00-\u9fff][^<]*$/m, "")) && /[\u4e00-\u9fff]/.test(en)) {
    const hits = en.match(/[\u4e00-\u9fff][\u4e00-\u9fff，。；：、）】]*/g);
    if (hits && hits.length > 0) fail(`${id}: 英文页残留中文「${hits.slice(0, 3).join("、")}」`);
  }
  for (const [name, s] of [["zh", zh], ["en", en]] as const) {
    const dollars = (s.match(/\$/g) || []).length;
    if (dollars % 2 !== 0) fail(`${id}(${name}): $ 定界符个数为奇数`);
  }

  // 5. 首块必须是版权声明引用块；正文不用一级标题
  if (!zh.startsWith(">") || !en.startsWith(">")) fail(`${id}: 首块不是版权声明引用块`);
  if (zhBlocks.some((b) => b.kind === "heading" && b.depth === 1) || enBlocks.some((b) => b.kind === "heading" && b.depth === 1)) fail(`${id}: 出现一级标题`);

  // 6. 中文正文字节数下限（讲义页 ≥ 3000 字节；guide 除外？不豁免，guide 也要充实）
  const bytes = statSync(zhPath).size;
  if (bytes < 3000) fail(`${id}: 中文正文仅 ${bytes} 字节（要求 ≥ 3000）`);

  if (!orphans.length) console.log(`✓ ${id}: ${rows.length} 行（标题 ${rows.filter((r) => r.kind === "heading").length} / 共享块 ${shared}），${bytes} 字节，孤段 0`);
}

for (const f of enFiles) {
  const id = f.slice(0, -6);
  if (!zhFiles.has(`${id}.md`)) fail(`${id}: 缺中文正文 ${id}.md`);
}

// 7. course.json 里声明的每个页面都要有双语文件
const course = JSON.parse(readFileSync(join(ROOT, "content/courses/cs336/course.json"), "utf8"));
for (const m of course.modules) for (const it of m.items) for (const p of it.pages) {
  if (!existsSync(join(PAGES, `${p.id}.md`))) fail(`course.json 条目 ${it.id} 的页面 ${p.id} 缺中文文件`);
  if (!existsSync(join(PAGES, `${p.id}.en.md`))) fail(`course.json 条目 ${it.id} 的页面 ${p.id} 缺英文文件`);
}

console.log(bad ? `\n${bad} 个问题` : "\n全部通过（真实 alignBilingualBlocks 全量、逐块 0 孤段）");
process.exit(bad ? 1 : 0);
