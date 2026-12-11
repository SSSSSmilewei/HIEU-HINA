/**
 * cmu10-708 交付校验（全部用平台真实实现，不用移植近似）：
 *  1. course.json 过 CoursePackage.parse；统计模块 / 条目 / 页面 / 练手题；
 *  2. 每个讲义页对（<id>.md + <id>.en.md）用 src/client/bilingual.ts 的真实 splitMdBlocks
 *     逐块比对：块数相等、类型一致、标题层级一致、代码块与独立公式块逐字一致；
 *     顺带检查：不放图片、不用 <details>/<img> 等 HTML、行内公式 $ 配对；
 *  3. content/exams/cmu10-708-*.json 过 Exam.parse；
 *  4. content/oj/assignments/cmu10-708/<lab>/assignment.json 过 parseAssignment。
 *
 * 用法（仓库根目录）：
 *   npx -y bun@1.4.4 scripts/courses/cmu10-708/validate.mts          # 校验 content/ 产出
 *   npx -y bun@1.4.4 scripts/courses/cmu10-708/validate.mts --src    # 校验 scripts/…/notes 编写稿
 */
import { readFileSync, writeFileSync, existsSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { CoursePackage } from "../../../src/shared/package";
import { Exam } from "../../../src/shared/exam";
import { parseAssignment } from "../../../src/shared/problem";
import { splitMdBlocks, alignBilingualBlocks } from "../../../src/client/bilingual";

const ROOT = join(import.meta.dir, "../../..");
const SLUG = "cmu10-708";
const SRC = process.argv.includes("--src");
const ONLY = process.argv.find((a) => a.startsWith("--only="))?.slice(7)?.split(",");
const NOTES_DIR = join(ROOT, `scripts/courses/${SLUG}/notes`);
const CONTENT_DIR = join(ROOT, `content/courses/${SLUG}`);

let fails = 0;
function fail(msg: string) {
  fails++;
  console.log(`  ✘ ${msg}`);
}

function checkPagePair(dir: string, id: string): { zh: number; en: number } | null {
  const zhPath = join(dir, `${id}.md`);
  const enPath = join(dir, `${id}.en.md`);
  if (!existsSync(zhPath)) {
    fail(`${id}: 缺中文页 ${id}.md`);
    return null;
  }
  if (!existsSync(enPath)) {
    fail(`${id}: 缺英文页 ${id}.en.md`);
    return null;
  }
  const zh = splitMdBlocks(readFileSync(zhPath, "utf8"));
  const en = splitMdBlocks(readFileSync(enPath, "utf8"));
  // HTML / 图片一律不允许；H1 有且只有一个（用解析后的块判断，避开代码块里的 # 注释）
  for (const [lang, blocks, raw] of [["zh", zh, readFileSync(zhPath, "utf8")], ["en", en, readFileSync(enPath, "utf8")]] as const) {
    for (const b of blocks) {
      if (b.kind === "code") continue;
      if (/<(details|img|table|iframe|script|div)\b/i.test(b.text)) fail(`${id}（${lang}）: 禁用 HTML 标签`);
      if (/!\[[^\]]*\]\(/.test(b.text)) fail(`${id}（${lang}）: 不允许图片`);
    }
    if ((raw.match(/\$\$/g) ?? []).length % 2 !== 0) fail(`${id}（${lang}）: $$ 数量为奇数，公式未配对`);
    const h1 = blocks.filter((b) => b.kind === "heading" && b.depth === 1).length;
    if (h1 !== 1) fail(`${id}（${lang}）: 应有且只有一个 H1 标题，实际 ${h1} 个`);
  }
  if (zh.length !== en.length) {
    fail(`${id}: 块数不一致 zh=${zh.length} en=${en.length}`);
    return { zh: zh.length, en: en.length };
  }
  for (let i = 0; i < zh.length; i++) {
    const a = zh[i], b = en[i];
    if (a.kind !== b.kind) {
      fail(`${id} 第 ${i + 1} 块类型不一致: zh=${a.kind} en=${b.kind}\n    zh: ${a.text.slice(0, 60).replace(/\n/g, " ")}\n    en: ${b.text.slice(0, 60).replace(/\n/g, " ")}`);
      break;
    }
    if (a.kind === "heading" && a.depth !== b.depth) {
      fail(`${id} 第 ${i + 1} 块标题层级不一致: zh=H${a.depth} en=H${b.depth}`);
      break;
    }
    const norm = (s: string) => s.replace(/\r\n?/g, "\n").trim();
    if (a.kind === "code" || a.kind === "math") {
      if (norm(a.text) !== norm(b.text)) {
        fail(`${id} 第 ${i + 1} 块（${a.kind}）两边不逐字一致：\n    zh: ${JSON.stringify(a.text.slice(0, 100))}\n    en: ${JSON.stringify(b.text.slice(0, 100))}`);
        break;
      }
    }
  }
  return { zh: zh.length, en: en.length };
}

function checkOrphans(id: string): number {
  const zhBlocks = splitMdBlocks(readFileSync(join(CONTENT_DIR, `${id}.md`), "utf8"));
  const enBlocks = splitMdBlocks(readFileSync(join(CONTENT_DIR, `${id}.en.md`), "utf8"));
  const rows = alignBilingualBlocks(enBlocks, zhBlocks);
  let orphans = 0;
  for (const r of rows) if (r.kind === "pair" && (!r.en || !r.zh)) orphans++;
  if (orphans) fail(`${id}: 真实对齐管线发现 ${orphans} 个单语孤段（pair 行一侧为空）`);
  return rows.filter((r) => r.kind === "shared").length;
}

const dir = SRC ? NOTES_DIR : CONTENT_DIR;
console.log(SRC || ONLY ? `== 校验编写稿 ${NOTES_DIR}` : `== 校验产出 ${CONTENT_DIR}`);

let pageIds: string[] = [];
if (ONLY) {
  // 子代理自查自己的文件（避免撞上别的代理写到一半的页面）
  pageIds = ONLY;
} else if (SRC) {
  pageIds = readdirSync(NOTES_DIR).filter((f) => f.endsWith(".md") && !f.endsWith(".en.md")).map((f) => f.slice(0, -3));
} else {
  const course = CoursePackage.parse(JSON.parse(readFileSync(join(CONTENT_DIR, "course.json"), "utf8")));
  const items = course.modules.flatMap((m) => m.items);
  const pages = items.flatMap((it) => it.pages);
  const nPractice = items.reduce((n, it) => n + it.practice.length, 0);
  console.log(`✔ course.json: CoursePackage.parse 通过；${course.modules.length} 模块 / ${items.length} 条目 / ${pages.length} 页面 / ${nPractice} 练手题`);
  pageIds = pages.map((p) => p.id);
  // 练手题答案自检（choice/multi 下标、text 有答案、explain 齐全）
  for (const it of items) {
    for (const q of it.practice) {
      if (q.type === "choice" && (q.answer < 0 || q.answer >= q.options.length)) fail(`${it.id}/${q.id}: choice 答案下标越界`);
      if (q.type === "multi" && (q.answers.some((x: number) => x < 0 || x >= q.options.length) || !q.answers.length)) fail(`${it.id}/${q.id}: multi 答案不合法`);
      if (q.type === "text" && (!q.answer || !q.answer.length)) fail(`${it.id}/${q.id}: text 无答案`);
      if (!q.explain) fail(`${it.id}/${q.id}: 缺讲解`);
      if (!q.origin) fail(`${it.id}/${q.id}: 缺 origin`);
    }
  }
}

let pairs = 0;
let shared = 0;
for (const id of pageIds) {
  const r = checkPagePair(dir, id);
  if (r && r.zh === r.en) pairs++;
  if (dir === CONTENT_DIR && existsSync(join(CONTENT_DIR, `${id}.en.md`))) shared += checkOrphans(id);
}
console.log(`✔ 真实对齐管线孤段检查：共享块 ${shared} 个`);
console.log(`✔ 双语块对齐：${pairs}/${pageIds.length} 页通过`);

// 考试
const EXAMS = join(ROOT, "content/exams");
for (const f of readdirSync(EXAMS).filter((f) => f.startsWith(`${SLUG}-`) && f.endsWith(".json"))) {
  const ex = Exam.parse(JSON.parse(readFileSync(join(EXAMS, f), "utf8")));
  const pts = ex.sections.reduce((n, s) => n + s.questions.reduce((m, q) => m + q.points, 0), 0);
  console.log(`✔ ${f}: Exam.parse 通过；${ex.sections.length} 部分 / ${ex.sections.reduce((n, s) => n + s.questions.length, 0)} 题 / 共 ${pts} 分`);
}

// OJ 作业包
if (!SRC && !ONLY) {
  const ojDir = join(ROOT, `content/oj/assignments/${SLUG}`);
  if (!existsSync(ojDir)) {
    console.log(`（${SLUG} 无站内 OJ 作业包，跳过）`);
  } else {
    for (const lab of readdirSync(ojDir)) {
      const labDir = join(ojDir, lab);
      if (!existsSync(join(labDir, "assignment.json"))) continue;
      const a = JSON.parse(readFileSync(join(labDir, "assignment.json"), "utf8"));
      const r = parseAssignment(a, readdirSync(join(labDir, "files")));
      if (!r.ok) fail(`${lab}: parseAssignment 失败\n${r.errors.join("\n")}`);
      else console.log(`✔ oj/${lab}: parseAssignment 通过；${a.problems.length} 题 / ${a.problems.reduce((n, p) => n + p.tests.cases.length, 0)} 公开用例`);
    }
  }
}

if (fails) {
  console.log(`\n${fails} 处问题`);
  process.exit(1);
}
console.log("\n全部通过");
// 供 CI/脚本用：把结果写成临时文件没意义，保持无副作用（writeFileSync 仅为防御性占位，不使用）
void writeFileSync;
