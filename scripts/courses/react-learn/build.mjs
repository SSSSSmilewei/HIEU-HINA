/**
 * React 官方文档 learn 部分（react.dev / zh-hans.react.dev）→ 站内课程包。中英文都用官方版本。
 *
 * 上游：https://github.com/reactjs/react.dev 与 https://github.com/reactjs/zh-hans.react.dev（文档 CC BY 4.0，LICENSE-DOCS.md）
 *
 *   git clone --depth 1 https://github.com/reactjs/react.dev .staging/reactjs_react.dev
 *   git clone --depth 1 https://github.com/reactjs/zh-hans.react.dev .staging/reactjs_zh-hans.react.dev
 *   npm i --no-save sharp   # 或设 SHARP_FROM
 *   node scripts/courses/react-learn/build.mjs [--no-images]
 *
 * MDX 组件的换法：Intro / YouWillLearn / Pitfall / Note → 引用块；DeepDive / Hint / Solution → 折叠块；
 * Sandpack → 逐文件代码块（隐藏文件和 package.json 省略，样式文件收进折叠块，折叠块内部的样式直接省略）；
 * Diagram / Illustration → 站内 WebP 图片；Math → 行内公式；ConsoleBlock / TerminalBlock → 代码块。
 * 中文版缺失或过时、会让读者看不懂或做错的少数几处，在同目录 patch.mjs 里补（按原文定位，找不到就报错）。
 * guide*.md、exam-final*.md、practice/ 是手写的，不会被覆盖。
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { convertImages } from "../lib/images.mjs";
import { writeCourse } from "../lib/pack.mjs";
import { PATCHES } from "./patch.mjs";

const REPO = { zh: ".staging/reactjs_zh-hans.react.dev", en: ".staging/reactjs_react.dev" };
const SITE = { zh: "https://zh-hans.react.dev", en: "https://react.dev" };
const OUT = "content/courses/react-learn";
const LIMIT = 40000;
mkdirSync(OUT, { recursive: true });

// 单元与顺序照 src/sidebarLearn.json；[上游文件, 页 id]。安装 / 配置 / 编译器里只收有用的几页，全部选学
const UNITS = [
  ["quick-start", "第 1 章：快速入门", [["index", "quick-start"], ["tutorial-tic-tac-toe", "tutorial"], ["thinking-in-react", "thinking-in-react"]]],
  ["setup", "第 2 章：安装与工具（选学）", ["creating-a-react-app", "build-a-react-app-from-scratch", "add-react-to-an-existing-project", "editor-setup", "typescript", "react-developer-tools", ["react-compiler/introduction", "compiler-introduction"]], { optional: true }],
  ["describing-ui", "第 3 章：描述 UI", ["describing-the-ui", "your-first-component", "importing-and-exporting-components", "writing-markup-with-jsx", "javascript-in-jsx-with-curly-braces", "passing-props-to-a-component", "conditional-rendering", "rendering-lists", "keeping-components-pure", "understanding-your-ui-as-a-tree"]],
  ["interactivity", "第 4 章：添加交互", ["adding-interactivity", "responding-to-events", "state-a-components-memory", "render-and-commit", "state-as-a-snapshot", "queueing-a-series-of-state-updates", "updating-objects-in-state", "updating-arrays-in-state"]],
  ["managing-state", "第 5 章：状态管理", ["managing-state", "reacting-to-input-with-state", "choosing-the-state-structure", "sharing-state-between-components", "preserving-and-resetting-state", "extracting-state-logic-into-a-reducer", "passing-data-deeply-with-context", "scaling-up-with-reducer-and-context"]],
  ["escape-hatches", "第 6 章：脱围机制", ["escape-hatches", "referencing-values-with-refs", "manipulating-the-dom-with-refs", "synchronizing-with-effects", "you-might-not-need-an-effect", "lifecycle-of-reactive-effects", "separating-events-from-effects", "removing-effect-dependencies", "reusing-logic-with-custom-hooks"]],
].map(([id, title, pages, opt]) => [id, title, pages.map((p) => (Array.isArray(p) ? p : [p, p])), opt]);
const FILES = UNITS.flatMap((u) => u[2]);
const idOfFile = new Map(FILES);
const TITLES = { index: { zh: "快速入门", en: "Quick Start" }, "react-compiler/introduction": { zh: "React Compiler 介绍", en: "React Compiler: Introduction" } };

const T = {
  zh: { learn: "你将会学习到", pitfall: "陷阱", note: "注意", deep: "深入探讨", hint: "提示", solution: "参考答案", challenges: "尝试一些挑战", recap: "摘要", style: "样式文件（可跳过）", summarySep: "：" },
  en: { learn: "You will learn", pitfall: "Pitfall", note: "Note", deep: "Deep Dive", hint: "Hint", solution: "Solution", challenges: "Try out some challenges", recap: "Recap", style: "Style files (optional)", summarySep: ": " },
};

const problems = [];
const images = new Map();

const BLOCK = "Intro|YouWillLearn|Pitfall|Note|DeepDive|Hint|Solution|Sandpack|SandpackRSC|Challenges|Recipes|Recap|Diagram|DiagramGroup|Illustration|IllustrationBlock|LearnMore|ConsoleBlock|TerminalBlock|FullWidth|CodeDiagram|img";
const TAG = new RegExp(`<(/?)(${BLOCK})\\b((?:"[^"]*"|'[^']*'|\\{(?:[^{}]|\\{[^{}]*\\})*\\}|[^>"'{}])*?)(/?)>`, "g");
const attr = (s, k) => new RegExp(`\\b${k}="([^"]*)"`).exec(s)?.[1] ?? new RegExp(`\\b${k}='([^']*)'`).exec(s)?.[1] ?? "";

/** 代码围栏换成占位符，后面的文字处理就不会碰到代码 */
function protect(md) {
  const fences = [];
  const lines = md.split("\n");
  const out = [];
  for (let i = 0; i < lines.length; i++) {
    const m = /^([ \t]*)(`{3,}|~{3,})(.*)$/.exec(lines[i]);
    if (!m) { out.push(lines[i]); continue; }
    const [, pad, mark, info] = m;
    const body = [];
    while (++i < lines.length && !new RegExp(`^[ \\t]*${mark[0]}{${mark.length},}[ \\t]*$`).test(lines[i])) body.push(lines[i].startsWith(pad) ? lines[i].slice(pad.length) : lines[i].trimStart());
    out.push(`${pad}\u0001${fences.length}\u0001`);
    fences.push({ info: info.trim(), body: body.join("\n").replace(/\s+$/, "") });
  }
  return { text: out.join("\n"), fences };
}

function fenceText(f) {
  let lang = /^[\w+-]*/.exec(f.info)[0];
  if (lang === "sh" || lang === "shell") lang = "bash";
  const body = f.body;
  const tick = body.includes("```") ? "````" : "```";
  return `${tick}${lang}\n${body}\n${tick}`;
}

/** 组件标签解析成树 */
function parse(text) {
  const root = { name: "", children: [] };
  const stack = [root];
  let last = 0;
  // 行内代码里的 <img> 等不算组件
  const masked = text.replace(/`[^`\n]*`/g, (s) => s.replace(/[<>]/g, "_"));
  for (const m of masked.matchAll(TAG)) {
    const top = stack[stack.length - 1];
    top.children.push(text.slice(last, m.index));
    last = m.index + m[0].length;
    const attrs = text.slice(m.index, last);
    const [, close, name, , self] = m;
    if (close) {
      if (top.name !== name) problems.push(`标签不配对 </${name}>（当前 <${top.name}>）`);
      else stack.pop();
    } else {
      const node = { name, attrs, children: [] };
      top.children.push(node);
      if (!self && name !== "img") stack.push(node);
    }
  }
  stack[stack.length - 1].children.push(text.slice(last));
  if (stack.length > 1) problems.push(`标签没闭合 <${stack[stack.length - 1].name}>`);
  return root;
}

const quote = (s) => s.split("\n").map((l) => (l ? `> ${l}` : ">")).join("\n");

function image(lang, src, alt) {
  const rel = src.replace(/^(\.\.\/|\/)/, "");
  const from = join(REPO.en, "public", rel);
  if (!existsSync(from)) return problems.push(`缺图 ${src}`), "";
  const name = `${rel.split("/").pop().replace(/\.\w+$/, "").toLowerCase().replace(/[^a-z0-9]+/g, "-")}.webp`;
  images.set(name, { src: from, dst: `${OUT}/img/${name}` });
  return `![${alt.replace(/[[\]\n]/g, " ").trim()}](/learn/react-learn/img/${name})`;
}

function sandpack(node, ctx) {
  const inner = node.children.map((c) => (typeof c === "string" ? c : "")).join("");
  const out = [];
  const styles = [];
  for (const m of inner.matchAll(/\u0001(\d+)\u0001/g)) {
    const f = ctx.fences[Number(m[1])];
    const info = f.info.replace(/\{(?:[^{}]|\{[^{}]*\})*\}|\[\[.*\]\]/g, " ").trim().split(/\s+/);
    const lang = info[0] || "js";
    const path = info.slice(1).find((w) => w.includes(".")) ?? (lang === "css" ? "src/styles.css" : lang === "html" ? "public/index.html" : "src/App.js");
    if (info.includes("hidden") || path.endsWith("package.json")) continue;
    const block = `**\`${path.replace(/^\//, "")}\`**\n\n\u0001${m[1]}\u0001`;
    if (lang === "css" && !info.includes("active")) styles.push(block);
    else out.push(block);
  }
  if (styles.length && !ctx.folded) out.push(`<details><summary>${T[ctx.lang].style}</summary>\n\n${styles.join("\n\n")}\n\n</details>`);
  return out.join("\n\n");
}

function render(node, ctx) {
  const t = T[ctx.lang];
  const kids = (c = ctx) => node.children.map((x) => (typeof x === "string" ? x.replace(/^[ \t]+$/gm, "") : `\n\n${render(x, c)}\n\n`)).join("").replace(/\n{3,}/g, "\n\n").trim();
  const a = node.attrs ?? "";
  switch (node.name) {
    case "": return kids();
    case "Intro": return quote(kids());
    case "YouWillLearn": return quote(`**${t.learn}**\n\n${kids()}`);
    case "Pitfall": return ctx.quoted ? `**${t.pitfall}**\n\n${kids()}` : quote(`**${t.pitfall}**\n\n${kids({ ...ctx, quoted: true })}`);
    case "Note": return ctx.quoted ? `**${t.note}**\n\n${kids()}` : quote(`**${t.note}**\n\n${kids({ ...ctx, quoted: true })}`);
    case "DeepDive": case "Hint": case "Solution": {
      if (node.name === "Solution" && !node.children.length) return "";
      let body = kids({ ...ctx, folded: true });
      let title = node.name === "Hint" ? t.hint : t.solution;
      if (node.name === "DeepDive") {
        const h = /^#{2,6} +(.*)$/m.exec(body);
        title = h && body.startsWith(h[0]) ? `${t.deep}${t.summarySep}${h[1].replace(/`/g, "")}` : t.deep;
        if (h && body.startsWith(h[0])) body = body.slice(h[0].length).trim();
      }
      if (ctx.folded) return `**${title}**\n\n${body}`;
      return `<details><summary>${title.replace(/</g, "&lt;")}</summary>\n\n${body}\n\n</details>`;
    }
    case "Sandpack": case "SandpackRSC": return sandpack(node, ctx);
    case "Challenges": return `## ${attr(a, "titleText") || t.challenges}\n\n${kids()}`;
    case "Recipes": return `${attr(a, "titleText") ? `### ${attr(a, "titleText")}\n\n` : ""}${kids()}`;
    case "Recap": return `## ${t.recap}\n\n${kids()}`;
    case "Diagram": {
      const cap = kids();
      return `${image(ctx.lang, `/images/docs/diagrams/${attr(a, "name")}.png`, attr(a, "alt"))}${cap ? `\n\n*${cap.replace(/\s*\n\s*/g, " ")}*` : ""}`;
    }
    case "Illustration": {
      const cap = attr(a, "caption");
      return `${image(ctx.lang, attr(a, "src"), attr(a, "alt"))}${cap ? `\n\n*${cap}*` : ""}`;
    }
    case "img": return image(ctx.lang, attr(a, "src"), attr(a, "alt"));
    case "IllustrationBlock": return `${attr(a, "title") ? `**${attr(a, "title")}**\n\n` : ""}${kids()}`;
    case "ConsoleBlock": return `\`\`\`text\n${kids()}\n\`\`\``;
    case "TerminalBlock": return kids();
    default: return kids();
  }
}

const load = (lang, file) => {
  const p = join(REPO[lang], "src/content/learn", file.startsWith("react-compiler/") ? `${file}.md` : `${file}.md`);
  let md = readFileSync(p, "utf8").replace(/\r/g, "");
  if (lang === "zh")
    for (const [f, find, replace] of PATCHES) {
      if (f !== file) continue;
      if (typeof find === "string") {
        if (!md.includes(find)) problems.push(`补丁找不到原文：${file}：${find.slice(0, 40)}`);
        md = md.replace(find, () => replace);
      } else {
        const a = md.indexOf(find.from), b = md.indexOf(find.to, a);
        if (a < 0 || b < 0) problems.push(`补丁找不到原文：${file}：${find.from.slice(0, 40)}`);
        else md = md.slice(0, a) + replace + md.slice(b);
      }
    }
  return md;
};

function convert(lang, file) {
  let md = load(lang, file);
  const fm = /^---\n([\s\S]*?)\n---\n/.exec(md);
  const title = TITLES[file]?.[lang] ?? /^title: *(.*)$/m.exec(fm[1])[1].trim().replace(/^(['"])(.*)\1$/, "$2");
  md = md.slice(fm[0].length);
  const { text, fences } = protect(md);
  let s = text
    .replace(/\]\((?=(?:learn|reference)\/)/g, "](/")
    .replace(/\[([^\]\n]*)\]\(a-javascript-refresher#[^)]*\)/g, "$1")
    .replace(/<!--[\s\S]*?-->/g, "")
    .replace(/^\[(?:comment|TODO)\]: <>.*$/gm, "");
  // 标题锚点：记下来给站内链接用，再连同行内 JSX 注释一起去掉
  const anchors = [];
  s = s.replace(/^(#{2,6}.*?)[ \t]*\{\/\*(.*?)\*\/\}[ \t]*$/gm, (_, h, a) => (anchors.push([h.replace(/^#+ */, "").trim(), a.trim()]), h));
  s = s.replace(/[ \t]*\{\/\*[\s\S]*?\*\/\}/g, "")
    .replace(/<CodeStep\b[^>]*>([\s\S]*?)<\/CodeStep>/g, "$1")
    .replace(/<Math>([\s\S]*?)<\/Math>/g, (_, x) => `$${x.replace(/<\/?MathI>/g, "")}$`)
    .replace(/<MathI>(.*?)<\/MathI>/g, "$$$1$$")
    .replace(/<TerminalBlock\b[^>]*>\n*([\s\S]*?)\n*<\/TerminalBlock>/g, (_, x) => {
      if (x.includes("\u0001")) return x;
      fences.push({ info: "bash", body: x.trim() });
      return `\u0001${fences.length - 1}\u0001`;
    })
    .replace(/<ConsoleBlock\b[^>]*>\n*([\s\S]*?)\n*<\/ConsoleBlock>/g, (_, x) => {
      fences.push({ info: "text", body: x.trim() });
      return `\u0001${fences.length - 1}\u0001`;
    })
    .replace(/<ConsoleBlockMulti>|<\/ConsoleBlockMulti>|<ConsoleLogLine\b[^>]*>|<\/ConsoleLogLine>/g, "")
    .replace(/!\[([^\]]*)\]\(((?:\.\.)?\/images\/[^)\s]+)\)/g, (_, alt, src) => image(lang, src, alt));
  s = render(parse(s), { lang, fences }).replace(/\n{3,}/g, "\n\n");
  return { title, s, fences, anchors };
}

/** 按二级标题切段；单段还太大时再按 3、4 级切。返回切点（标题序号） */
function sections(md, levels) {
  const lines = md.split("\n");
  const cuts = [];
  let depth = 0, fence = false;
  lines.forEach((l, i) => {
    if (/^(> )?```/.test(l)) fence = !fence;
    if (fence) return;
    if (l.startsWith("<details>")) depth++;
    if (l.startsWith("</details>")) depth--;
    const h = /^(#{2,6}) /.exec(l);
    if (!depth && h && h[1].length <= levels) cuts.push(i);
  });
  return [0, ...cuts].map((at, k, all) => lines.slice(at, all[k + 1] ?? lines.length).join("\n"));
}

const fill = (s, fences) => s.replace(/^(.*?)\u0001(\d+)\u0001/gm, (_, prefix, n) => fenceText(fences[Number(n)]).split("\n").map((l) => (l || prefix.includes(">") ? `${prefix}${l}` : "")).join("\n"));

const header = {
  zh: (file) => `> 来源：React 官方文档中文版《[${file === "index" ? "快速入门" : "学习 React"}](${SITE.zh}/learn${file === "index" ? "" : `/${file}`})》，© Meta Platforms, Inc. 及贡献者，中文版由社区志愿者人工翻译，许可协议 CC BY 4.0（署名 4.0 国际）。海纳协会做了排版转换：交互沙盒改为代码清单，图片转存站内，个别缺译处作了补充。`,
  en: (file) => `> Source: [React documentation](${SITE.en}/learn${file === "index" ? "" : `/${file}`}), © Meta Platforms, Inc. and contributors, CC BY 4.0. Reformatted by HINA: interactive sandboxes are shown as code listings and images are hosted locally.`,
};

const built = [];
for (const [file, id] of FILES) {
  const zh = convert("zh", file), en = convert("en", file);
  const size = (x, s) => Buffer.byteLength(fill(s, x.fences));
  let parts = [{ zh: zh.s, en: en.s }];
  if (size(zh, zh.s) > LIMIT - 1500) {
    let lv = 2, a = sections(zh.s, lv), b = sections(en.s, lv);
    while (lv < 4 && a.some((x) => size(zh, x) > LIMIT - 3000)) { lv++; a = sections(zh.s, lv); b = sections(en.s, lv); }
    if (a.length !== b.length) problems.push(`${file} 中英标题数不同（${a.length} / ${b.length}），没法同步拆页`);
    else {
      const total = a.reduce((s, x) => s + size(zh, x), 0);
      const target = total / Math.ceil(total / 33000);
      parts = [];
      let cur = null, bytes = 0;
      a.forEach((x, i) => {
        const n = size(zh, x);
        if (cur && (bytes + n > LIMIT - 2000 || (bytes >= target * 0.85 && total - bytes > 3000 && /^#{2,3} /.test(x) && parts.length + 2 <= Math.ceil(total / 33000)))) { parts.push(cur); cur = null; bytes = 0; }
        cur = cur ? { zh: `${cur.zh}\n\n${x}`, en: `${cur.en}\n\n${b[i]}` } : { zh: x, en: b[i] };
        bytes += n;
      });
      parts.push(cur);
    }
  }
  built.push({ file, id, zh, en, parts });
}

// 锚点 → 所在页
const pageIds = (b) => b.parts.map((_, i) => (i ? `${b.id}-${i + 1}` : b.id));
const anchorPage = new Map();
for (const b of built)
  for (const lang of ["zh", "en"])
    for (const [text, a] of b[lang].anchors) {
      const i = b.parts.findIndex((p) => p[lang].split("\n").some((l) => /^(> )?#{2,6} |^<details><summary>/.test(l) && l.includes(text.replace(/`/g, ""))) || p[lang].split("\n").some((l) => /^(> )?#{2,6} /.test(l) && l.includes(text)));
      if (i >= 0) anchorPage.set(`${b.id}#${a}`, pageIds(b)[i]);
    }

function links(md, lang, b, pageId) {
  const to = (url) => {
    const [path, hash] = url.split("#");
    if (!path) {
      const p = anchorPage.get(`${b.id}#${hash}`);
      return p && p !== pageId ? `/courses/react-learn/learn/${p}` : null;
    }
    if (path.startsWith("/learn/react-learn/")) return url;
    const m = /^\/learn(?:\/(.*?))?\/?$/.exec(path);
    if (m) {
      const id = idOfFile.get(m[1] || "index");
      if (id) return `/courses/react-learn/learn/${(hash && anchorPage.get(`${id}#${hash}`)) || id}`;
    }
    return `${SITE[lang]}${url}`;
  };
  return md.split(/(^(?:> )*```[\s\S]*?^(?:> )*```[ \t]*$)/m).map((seg, i) =>
    i % 2 ? seg : seg
      .replace(/\[((?:`[^`\n]*`|\[[^\]\n]*\]|[^\]\n`])+)\]\(\s*((?:\/|#)[^)\s]*)\s*\)/g, (_, text, url) => {
        const u = to(url);
        return u ? `[${text}](${u})` : text;
      })
      .replace(/^(\[[^\]^]+\]: *)(\/\S+)/gm, (_, k, url) => `${k}${to(url)}`)
      .replace(/href="(\/[^"]*)"/g, (_, url) => `href="${to(url)}"`),
  ).join("");
}

const titles = {};
for (const b of built) {
  b.parts.forEach((p, i) => {
    const id = pageIds(b)[i];
    const suffix = b.parts.length > 1 ? { zh: `（${i + 1}/${b.parts.length}）`, en: ` (${i + 1}/${b.parts.length})` } : { zh: "", en: "" };
    titles[id] = `${b.zh.title}${suffix.zh}`;
    for (const lang of ["zh", "en"]) {
      const body = links(fill(p[lang], b[lang].fences), lang, b, id).replace(/\n{3,}/g, "\n\n").trim();
      const left = body.replace(/^(> )*```[\s\S]*?^(> )*```[ \t]*$/gm, "").replace(/`[^`\n]*`/g, "").match(/<\/?[A-Z]\w*|\{\/\*|\u0001/g);
      if (left) problems.push(`${id}.${lang} 残留 ${[...new Set(left)].join(" ")}`);
      writeFileSync(join(OUT, `${id}${lang === "en" ? ".en" : ""}.md`), `# ${b[lang].title}${suffix[lang]}\n\n${header[lang](b.file)}\n\n${body}\n`);
    }
  });
}
console.log(`页 ${Object.keys(titles).length}；问题 ${problems.length}`);
for (const p of [...new Set(problems)]) console.log("  ", p);

const LONG = new Set(["tutorial", "state-a-components-memory", "choosing-the-state-structure", "preserving-and-resetting-state", "extracting-state-logic-into-a-reducer", "synchronizing-with-effects", "you-might-not-need-an-effect", "lifecycle-of-reactive-effects", "separating-events-from-effects", "removing-effect-dependencies", "reusing-logic-with-custom-hooks"]);
const OVERVIEW = new Set(["describing-the-ui", "adding-interactivity", "managing-state", "escape-hatches"]);
const extra = existsSync(`${OUT}/exam-final.md`) ? [{ id: "final", title: "结课考核", items: [{ id: "exam-final", kind: "exam", title: "结课限时考核", periods: 2 }] }] : [];
writeCourse(
  OUT,
  {
    slug: "react-learn",
    title: "React 官方教程：学习 React",
    titleEn: "Learn React",
    category: "Web开发",
    provider: "React 官方文档",
    instructors: ["React 团队与社区贡献者"],
    language: "JavaScript（JSX）",
    prerequisites: "HTML、CSS、JavaScript 基础（函数、对象、数组、map / filter、模块导入导出）",
    difficulty: 2,
    hours: "约 50 小时",
    summary: "React 官方文档的学习部分：从组件、props、state 讲到 reducer、context、ref 和 Effect，配大量可改写的例子与挑战。",
    tags: ["React", "前端", "JavaScript", "官方文档"],
    license: "正文、插图与代码示例 © Meta Platforms, Inc. 及贡献者，CC BY 4.0（中文版由 zh-hans.react.dev 社区翻译）；站内排版转换与自编练手题、考核 海纳协会，同样按 CC BY 4.0 发布",
    intro: {
      community: "这门课是 React 官方文档 [react.dev](https://react.dev) 的「学习 React」部分，中文用官方中文站的社区译文，可以切换英文或中英对照。\n\n它不是 API 手册，而是一套按顺序读的教程：先做一个井字棋建立整体印象，再依次讲清描述界面、响应交互、组织状态，最后是 ref 和 Effect 这些「脱围机制」。每页末尾有原文的挑战题和参考答案。\n\n**适合谁**：学过 HTML、CSS 和 JavaScript 基础、想系统学 React 的同学。想从前端一路做到后端、数据库和部署的，可以看本站的《Full Stack Open》：它讲全栈，本课只把 React 讲透。\n\n站内版本把官网的在线沙盒改成了代码清单，想边改边看效果需要在本机建一个项目（见学习指南）。",
      communitySource: { kind: "repo", label: "reactjs/react.dev", url: "https://github.com/reactjs/react.dev" },
    },
    links: [
      { kind: "website", label: "官方中文文档（示例可在线编辑运行）", url: `${SITE.zh}/learn` },
      { kind: "website", label: "官方英文文档", url: `${SITE.en}/learn` },
      { kind: "repo", label: "英文源码 reactjs/react.dev", url: "https://github.com/reactjs/react.dev" },
      { kind: "repo", label: "中文源码 reactjs/zh-hans.react.dev", url: "https://github.com/reactjs/zh-hans.react.dev" },
    ],
  },
  [
    { id: "start", title: "开始之前", items: [{ id: "guide", kind: "reading", title: "学习指南：怎样走完这门课" }] },
    ...UNITS.map(([id, title, pages, opt]) => ({
      id,
      title,
      items: pages.map(([, pid]) => {
        const b = built.find((x) => x.id === pid);
        return {
          id: pid,
          kind: OVERVIEW.has(pid) || opt ? "reading" : "lecture",
          title: b.zh.title.replace(/`/g, ""),
          periods: LONG.has(pid) ? (b.parts.length > 1 ? 3 : 2) : OVERVIEW.has(pid) ? 1 : 2,
          optional: opt?.optional || undefined,
          pages: pageIds(b).map((p) => ({ id: p, title: titles[p].replace(/`/g, "") })),
        };
      }),
    })),
    ...extra,
  ],
  "scripts/courses/react-learn/practice",
);
if (!process.argv.includes("--no-images")) await convertImages([...images.values()]);
