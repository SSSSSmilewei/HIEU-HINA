// 从网站图标（public/favicon.svg）生成各平台的应用图标，写到 app/tool/icons/，由 platform_setup.sh 复制进平台工程。
// 改了网站图标才需要重跑：node app/tool/make_icons.mjs（要装过 Playwright 和 Chromium）
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");

const here = dirname(fileURLToPath(import.meta.url));
const svg = readFileSync(join(here, "../../public/favicon.svg"), "utf8");
const glyph = svg.replace(/^<svg[^>]*><rect[^>]*\/>/, "").replace(/<\/svg>$/, "");
const wrap = (body) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="100%" height="100%">${body}</svg>`;
const place = (scale, g = glyph) => `<g transform="translate(16 16) scale(${scale}) translate(-16 -15.5)">${g}</g>`;
const BG = "#000";
const full = wrap(`<rect width="32" height="32" fill="${BG}"/>${place(0.8)}`);
const round = wrap(`<rect x="1.5" y="1.5" width="29" height="29" rx="6.5" fill="${BG}"/>${place(0.72)}`);
// 安卓自适应图标：画布 108dp，只有中间 66dp 一定看得到
const fore = wrap(place(0.52));
const mono = wrap(place(0.52, glyph.replaceAll("#A31F34", "#fff")));

const browser = await chromium.launch();
const page = await browser.newPage();
async function png(body, size) {
  await page.setViewportSize({ width: size, height: size });
  await page.setContent(`<style>*{margin:0}svg{display:block}</style>${body}`);
  return page.screenshot({ omitBackground: true });
}
async function save(path, body, size) {
  const f = join(here, "icons", path);
  mkdirSync(dirname(f), { recursive: true });
  writeFileSync(f, typeof body === "string" ? await png(body, size) : body);
}

for (const [d, k] of Object.entries({ mdpi: 1, hdpi: 1.5, xhdpi: 2, xxhdpi: 3, xxxhdpi: 4 })) {
  await save(`android/mipmap-${d}/ic_launcher.png`, round, 48 * k);
  await save(`android/mipmap-${d}/ic_launcher_foreground.png`, fore, 108 * k);
  await save(`android/mipmap-${d}/ic_launcher_monochrome.png`, mono, 108 * k);
}
await save(
  "android/mipmap-anydpi-v26/ic_launcher.xml",
  Buffer.from(`<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
    <monochrome android:drawable="@mipmap/ic_launcher_monochrome"/>
</adaptive-icon>
`),
);
await save(
  "android/values/ic_launcher_background.xml",
  Buffer.from(`<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">${BG}000</color>\n</resources>\n`),
);
for (const [pt, scales] of [[20, [1, 2, 3]], [29, [1, 2, 3]], [40, [1, 2, 3]], [60, [2, 3]], [76, [1, 2]], [83.5, [2]], [1024, [1]]])
  for (const s of scales) await save(`ios/Icon-App-${pt}x${pt}@${s}x.png`, full, pt * s);
for (const s of [16, 32, 64, 128, 256, 512, 1024]) await save(`macos/app_icon_${s}.png`, round, s);

// Windows 的 .ico：直接装 PNG（Vista 起支持）
const sizes = [16, 32, 48, 256];
const imgs = [];
for (const s of sizes) imgs.push(await png(round, s));
const head = Buffer.alloc(6 + 16 * sizes.length);
head.writeUInt16LE(1, 2);
head.writeUInt16LE(sizes.length, 4);
let off = head.length;
sizes.forEach((s, i) => {
  const at = 6 + 16 * i;
  head[at] = s % 256;
  head[at + 1] = s % 256;
  head.writeUInt16LE(1, at + 4);
  head.writeUInt16LE(32, at + 6);
  head.writeUInt32LE(imgs[i].length, at + 8);
  head.writeUInt32LE(off, at + 12);
  off += imgs[i].length;
});
await save("app_icon.ico", Buffer.concat([head, ...imgs]));
await browser.close();
