/** CS61C 终验：CoursePackage.parse + 每个 page.id 都有 .md + .en.md。 */
import { readFileSync, existsSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { parsePackage } from "../../../src/shared/package";

const dir = "content/courses/cs61c";
const raw = JSON.parse(readFileSync(join(dir, "course.json"), "utf8"));
const r = parsePackage(raw);
if (!r.ok) {
  console.log("[FAIL] CoursePackage:", r.errors.join("; "));
  process.exit(1);
}
const c = r.pkg;
let items = 0;
let pages = 0;
let withPages = 0;
let linkOnly: string[] = [];
const missingZh: string[] = [];
const missingEn: string[] = [];
const orphanMd = new Set(readdirSync(dir).filter((f) => f.endsWith(".md")).map((f) => f.replace(/\.en\.md$/, ".md")));
for (const m of c.modules) {
  for (const it of m.items) {
    items++;
    if (it.pages.length) withPages++;
    else linkOnly.push(it.id);
    for (const p of it.pages) {
      pages++;
      orphanMd.delete(p.id + ".md");
      if (!existsSync(join(dir, p.id + ".md"))) missingZh.push(p.id);
      if (!existsSync(join(dir, p.id + ".en.md"))) missingEn.push(p.id);
    }
  }
}
console.log(`[OK] CoursePackage.parse：${c.modules.length} 模块 ${items} 条目 ${pages} 页`);
console.log(`有条目正文的：${withPages}/${items}；仍只有外链的：${linkOnly.length ? linkOnly.join(", ") : "无"}`);
console.log(`缺 .md：${missingZh.length ? missingZh.join(", ") : "无"}`);
console.log(`缺 .en.md：${missingEn.length ? missingEn.join(", ") : "无"}`);
console.log(`目录里没被条目引用的 .md：${[...orphanMd].join(", ") || "无"}`);
const practice = items === 0 ? 0 : c.modules.reduce((n, m) => n + m.items.reduce((k, it) => k + it.practice.length, 0), 0);
console.log(`练手题总数：${practice}`);
process.exit(missingZh.length || missingEn.length ? 1 : 0);
