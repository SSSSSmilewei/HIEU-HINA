// 打包前端到 dist/client：esbuild 打包 React 和样式，复制 public/，生成 index.html。
// Worker 本身由 wrangler deploy 打包，不在这里处理。
import { build } from "esbuild";
import { cpSync, existsSync, mkdirSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { buildBlocks } from "./blocks.mjs";
import { buildCourses, writeCatalog } from "./courses.mjs";
import { buildOj } from "./oj.mjs";
import { buildVsix } from "./vsix.mjs";
import { light } from "../src/shared/light.ts";
import { PALETTE_MIGRATION } from "../src/shared/palettes.ts";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const out = join(root, "dist/client");
// 只清空目录里的东西，不删目录本身：wrangler dev 在盯着这个目录
mkdirSync(out, { recursive: true });
for (const f of readdirSync(out)) rmSync(join(out, f), { recursive: true, force: true });
mkdirSync(join(out, "assets"), { recursive: true });

// 课程目录要先生成，网页和 Worker 都会打包它
const courses = writeCatalog(root);

const result = await build({
  entryPoints: { app: join(root, "src/client/main.tsx") },
  bundle: true,
  format: "esm",
  splitting: true, // 讲义渲染器（marked + highlight.js）单独成块，打开讲义时才加载
  minify: true,
  sourcemap: true,
  target: ["es2022", "safari16"],
  jsx: "automatic",
  outdir: join(out, "assets"),
  entryNames: "[name]-[hash]",
  chunkNames: "chunks/[name]-[hash]",
  assetNames: "[name]-[hash]",
  loader: { ".woff2": "file", ".woff": "file", ".ttf": "file" },
  external: ["/fonts/*"], // public/ 下的字体按原路径提供
  define: { "process.env.NODE_ENV": '"production"' },
  metafile: true,
  logLevel: "warning",
});

// 做题界面的 Monaco 编辑器单独打包：编辑器本体（含样式、图标字体）和它的 worker，打开做题界面时才加载
const monacoBuild = await build({
  entryPoints: { monaco: join(root, "src/client/ide/monaco-entry.ts"), "monaco-worker": join(root, "node_modules/monaco-editor/esm/vs/editor/editor.worker.js") },
  bundle: true,
  format: "esm",
  minify: true,
  target: ["es2022", "safari16"],
  outdir: join(out, "assets/monaco"),
  entryNames: "[name]-[hash]",
  assetNames: "[name]-[hash]",
  loader: { ".ttf": "file" },
  metafile: true,
  logLevel: "warning",
});
const monacoOut = Object.keys(monacoBuild.metafile.outputs).map((p) => p.replace(/\\/g, "/"));
const monacoFile = (re) => {
  const p = monacoOut.find((x) => re.test(x));
  if (!p) throw new Error(`Monaco 打包结果里找不到 ${re}`);
  return `/${p.slice(p.indexOf("assets/"))}`;
};
const monacoManifest = { js: monacoFile(/monaco\/monaco-[^/]+\.js$/), css: monacoFile(/monaco\/monaco-[^/]+\.css$/), worker: monacoFile(/monaco-worker-[^/]+\.js$/) };

if (existsSync(join(root, "public"))) cpSync(join(root, "public"), out, { recursive: true });
// 闯关（content/levels/）：起始代码、官方测试、关卡说明、判题器，原样放到 /levels/，浏览器里的 Pyodide 直接读
if (existsSync(join(root, "content/levels")))
  cpSync(join(root, "content/levels"), join(out, "levels"), { recursive: true, filter: (src) => !src.includes("__pycache__") });
const pageCount = buildCourses(root, out, courses);
const blockCount = buildBlocks(root, out, courses.map(light));
const oj = buildOj(root, out);
const vsix = await buildVsix(root, out);

const outputs = Object.keys(result.metafile.outputs).map((p) => p.replace(/\\/g, "/"));
const js = outputs.find((p) => /assets\/app-[^/]+\.js$/.test(p));
const css = outputs.find((p) => /assets\/app-[^/]+\.css$/.test(p));
const rel = (p) => `/${p.slice(p.indexOf("assets/"))}`;
// 只预加载入口的静态依赖，避免分块后逐层发现依赖；业务页面仍按需加载。
const initialChunks = new Set();
function collectInitialChunks(path) {
  for (const item of result.metafile.outputs[path]?.imports ?? []) {
    if (item.external || item.kind !== "import-statement" || !item.path.endsWith(".js") || initialChunks.has(item.path)) continue;
    initialChunks.add(item.path);
    collectInitialChunks(item.path);
  }
}
collectInitialChunks(js);

// 第二段内联脚本：从开场动画「进入平台」跳过来时（动画在 sessionStorage 留了 hiana.intro.handoff），
// 先用一整屏白色接住动画的最后一帧，等页面画好再由 src/client/handoff.ts 揭开；6 秒后无论如何都揭开，免得卡住。
writeFileSync(
  join(out, "index.html"),
  `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#f6f5f3">
<meta name="color-scheme" content="light dark">
<script>(function(){var r=document.documentElement,a="hiana",k="material",d=false,css=[];try{var p=JSON.parse(localStorage.getItem("hiana-prefs")||"{}");if(/^[a-z-]+$/.test(p.palette||""))a=${JSON.stringify(PALETTE_MIGRATION)}[p.palette]||p.palette;k=p.skin==="glass"?"glass":"material";if(p.contrast===1||p.contrast===2)r.setAttribute("data-contrast",p.contrast);d=p.theme==="dark"||(p.theme!=="light"&&matchMedia("(prefers-color-scheme: dark)").matches);if(p.customCss)css.push(["hiana-custom",p.customCss]);if(p.fontCss)for(var f in p.fontCss)if(/^[a-z]+$/.test(f)&&p.fontCss[f])css.push(["hiana-font-"+f,p.fontCss[f]]);if(p.ligatures===true)r.setAttribute("data-liga","on");}catch(e){}for(var i=0;i<css.length;i++){var t=document.createElement("style");t.id=css[i][0];t.textContent=css[i][1];document.head.appendChild(t)}r.setAttribute("data-palette",a);r.setAttribute("data-skin",k);r.setAttribute("data-mode",d?"dark":"light");var c=getComputedStyle(r).getPropertyValue("--bg").trim()||(d?"#0e0d0c":"#f6f5f3");document.querySelector('meta[name="theme-color"]').setAttribute("content",c)})()</script>
<script>(function(){try{var k="hiana.intro.handoff",t=+sessionStorage.getItem(k);sessionStorage.removeItem(k);if(t&&Date.now()-t<15000&&!matchMedia("(prefers-reduced-motion: reduce)").matches){var r=document.documentElement;r.setAttribute("data-handoff","hold");setTimeout(function(){r.removeAttribute("data-handoff")},6000)}}catch(e){}})()</script>
<style>html[data-handoff]::after{content:"";position:fixed;inset:0;z-index:2147483647;background:#fff;pointer-events:none}</style>
<meta name="robots" content="noindex">
<title>海纳协会学习平台</title>
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/fonts/sarasa/gothic-400.0.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/sarasa/gothic-400.1.woff2" as="font" type="font/woff2" crossorigin>
${css ? `<link rel="stylesheet" href="${rel(css)}">` : ""}
${[...initialChunks].map((p) => `<link rel="modulepreload" href="${rel(p)}">`).join("\n")}
<script>window.__HIANA_MONACO__=${JSON.stringify(monacoManifest)}</script>
<script type="module" src="${rel(js)}"></script>
</head>
<body>
<div id="root"></div>
<noscript>这个网站需要开启 JavaScript。</noscript>
</body>
</html>
`,
);

const size = (p) => (result.metafile.outputs[p]?.bytes / 1024).toFixed(0);
const initialSize = ([js, ...initialChunks].reduce((sum, p) => sum + result.metafile.outputs[p].bytes, 0) / 1024).toFixed(0);
console.log(`前端已打包：${rel(js)} (${size(js)} KB)，首屏 JS 合计 ${initialSize} KB${css ? `，${rel(css)} (${size(css)} KB)` : ""}，${courses.length} 门课、${pageCount} 页讲义、${blockCount} 个知识块、${oj.assignments} 份作业、${oj.problems} 道 OJ 题，VSCode 插件 ${vsix.version}（${Math.round(vsix.bytes / 1024)} KB）`);
