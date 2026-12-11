/** mitla 单课门禁：跑 phase1.test.ts 里同款断言，只针对 mitla。 */
import { readFileSync } from "node:fs";
import { readCourses } from "../../../scripts/courses.mjs";
import { BUILTIN } from "../../../src/worker/catalog";
import { parsePackage } from "../../../src/shared/package";
import { light } from "../../../src/shared/light";

const pkgs = readCourses(".");
const mitla = pkgs.find((c: { slug: string }) => c.slug === "mitla");
if (!mitla) throw new Error("mitla 不在课程包里");
const r = parsePackage(mitla);
if (!r.ok) throw new Error(`mitla 校验失败: ${JSON.stringify(r.errors)}`);
console.log("✔ mitla 通过 hiana-course@1 校验（与 phase1.test.ts 同款 parsePackage）");

const builtin = BUILTIN.find((c) => c.slug === "mitla");
if (!builtin) throw new Error("mitla 不在 BUILTIN 里");
const strip = (c: unknown) => JSON.parse(JSON.stringify(c));
const { origin: _o, ...b } = builtin as Record<string, unknown>;
if (JSON.stringify(strip(b)) !== JSON.stringify(strip(light(mitla)))) {
  throw new Error("mitla 的 BUILTIN 与磁盘包不一致");
}
console.log("✔ mitla 的 BUILTIN 目录项与磁盘课程包一致");

let pages = 0;
let enPages = 0;
for (const m of mitla.modules as { items: { pages: { id: string }[] }[] }[])
  for (const it of m.items)
    for (const pg of it.pages) {
      pages++;
      if (!readFileSync(`content/courses/mitla/${pg.id}.md`, "utf8")) throw new Error(`${pg.id}.md 空`);
      try {
        readFileSync(`content/courses/mitla/${pg.id}.en.md`, "utf8");
        enPages++;
      } catch {
        throw new Error(`${pg.id}.en.md 缺失`);
      }
    }
console.log(`✔ 每一页正文都有文件：${pages} 页 .md + ${enPages} 页 .en.md 全部存在`);
