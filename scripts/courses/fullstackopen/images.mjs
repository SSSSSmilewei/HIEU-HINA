/**
 * 把正文里 jsDelivr 上的 Full Stack Open 配图换成站内自存的 WebP（中英两份一起改），可重跑。
 * 原图在 .staging/fso-img/src/content/{assets,images}/（官方内容仓库，不进本仓库）。
 * 用法（仓库根目录）：SHARP_FROM=<装了 sharp 的目录> node scripts/courses/fullstackopen/images.mjs
 */
import { existsSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { convertImages } from "../lib/images.mjs";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "../../..");
const COURSE = join(ROOT, "content/courses/fullstackopen");
const SRC = join(ROOT, ".staging/fso-img/src/content");
const REMOTE = /https:\/\/cdn\.jsdelivr\.net\/gh\/fullstack-hy2020\/fullstack-hy2020\.github\.io@source\/src\/content\/(assets|images)\/([^)"'\s>]+)/g;

const name = (kind, path) => `${kind[0]}-${path.replace(/\.\w+$/, "").replace(/[^A-Za-z0-9]+/g, "-")}.webp`.toLowerCase();
const jobs = new Map(); // dst → src
const pages = [];
const missing = new Set();
for (const f of readdirSync(COURSE).filter((f) => f.endsWith(".md"))) {
  const file = join(COURSE, f);
  const text = readFileSync(file, "utf8");
  const next = text.replace(REMOTE, (url, kind, path) => {
    const src = join(SRC, kind, decodeURIComponent(path));
    const out = name(kind, path);
    const dst = join(COURSE, "img", out);
    if (!existsSync(src)) {
      missing.add(url);
      return url;
    }
    if (jobs.has(dst) && jobs.get(dst) !== src) throw new Error(`重名：${out}`);
    jobs.set(dst, src);
    return `/learn/fullstackopen/img/${out}`;
  });
  if (next !== text) pages.push([file, next]);
}
// 先转图、后改正文：转图失败时正文保持原样
if (jobs.size) await convertImages([...jobs].map(([dst, src]) => ({ src, dst })), { width: 1400 });
for (const [file, text] of pages) writeFileSync(file, text);
console.log(`改了 ${pages.length} 页`);
if (missing.size) console.log(`缺原图 ${missing.size} 个：\n${[...missing].join("\n")}`);
