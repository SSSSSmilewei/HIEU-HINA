/**
 * 课程配图：把上游仓库里的 SVG / PNG / JPG 转成 WebP，放进 content/courses/<课>/img/，构建时原样发布到 /learn/<课>/img/。
 *
 * 为什么自己放：jsDelivr 拒绝分发体积过大的 GitHub 仓库，raw.githubusercontent.com 在国内经常打不开；
 * 示意图转成无损 WebP 后一张十几 KB，放在站内最稳。
 *
 * 用法（在构建脚本里）：await convertImages([{ src: "上游图片路径", dst: "content/courses/x/img/a.webp" }, …])
 * SVG 用 Chromium 出图（resvg 会把箭头方向画错）。sharp 不进 package.json，本机跑脚本前先 `npm i --no-save sharp`。
 */
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { createRequire } from "node:module";

const req = createRequire(process.env.SHARP_FROM ? resolve(process.env.SHARP_FROM, "x.js") : import.meta.url);

export async function convertImages(jobs, { width = 1200 } = {}) {
  const sharp = req("sharp");
  const todo = jobs.filter((j) => !existsSync(j.dst) || statSync(j.dst).mtimeMs < statSync(j.src).mtimeMs);
  const svg = todo.filter((j) => j.src.endsWith(".svg"));
  const bitmap = todo.filter((j) => !j.src.endsWith(".svg"));
  for (const j of todo) mkdirSync(dirname(j.dst), { recursive: true });

  async function save(input, dst) {
    const base = sharp(input, { animated: true });
    const meta = await base.metadata();
    const img = (meta.width ?? 0) > width ? base.resize({ width }) : base;
    // 示意图、截图用无损更小也更清楚；照片用有损。两种都压一遍，取小的（无损最多大两成也选无损）
    const [lossless, lossy] = await Promise.all([img.clone().webp({ nearLossless: true, quality: 60, effort: 5 }).toBuffer(), img.clone().webp({ quality: 80, effort: 5 }).toBuffer()]);
    writeFileSync(dst, lossless.length <= lossy.length * 1.2 ? lossless : lossy);
  }

  if (svg.length) {
    const { chromium } = createRequire("/")("playwright");
    const browser = await chromium.launch();
    await Promise.all(
      Array.from({ length: 3 }, async (_, w) => {
        const page = await browser.newPage({ viewport: { width, height: 800 } });
        for (let i = w; i < svg.length; i += 3) {
          const text = readFileSync(svg[i].src, "utf8");
          await page.setContent(`<style>*{margin:0}svg{display:block;width:${width}px;height:auto;background:#fff}</style>${text.slice(text.indexOf("<svg"))}`);
          await page.evaluate(() => document.fonts.ready);
          await save(await page.locator("svg").first().screenshot({ type: "png" }), svg[i].dst);
        }
      }),
    );
    await browser.close();
  }
  for (let i = 0; i < bitmap.length; i += 4) await Promise.all(bitmap.slice(i, i + 4).map((j) => save(readFileSync(j.src), j.dst)));
  const bytes = jobs.reduce((s, j) => s + statSync(j.dst).size, 0);
  console.log(`配图 ${jobs.length} 张（本次转 ${todo.length} 张），共 ${(bytes / 1048576).toFixed(1)} MB`);
}
