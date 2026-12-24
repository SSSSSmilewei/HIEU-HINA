/**
 * 《动手学深度学习》第二版中文版 → 站内课程包。只做中文；保留 PyTorch 代码，其他框架的代码和段落全部丢弃。
 *
 *   git clone --depth 1 https://github.com/d2l-ai/d2l-zh .staging/d2l-ai_d2l-zh
 *   npm i --no-save sharp
 *   node scripts/courses/d2l/build.mjs [--no-images]
 *
 * 许可：上游仓库根目录 LICENSE 是 Apache-2.0；config.ini 的版权行另写 CC BY-SA 4.0（正文）与 MIT-0（代码）。
 *
 * 换掉的 d2lbook 写法：
 *   #@tab 代码单元、:begin_tab:          → 只留 pytorch 与 all；没有 #@tab 的单元是 MXNet，丢弃
 *   :label: :width: :eqlabel:            → 去掉
 *   :numref: :ref: :eqref:               → 「某某节」站内链接、图 N.M、上式 / 下式
 *   :cite:                               → 删掉；作者在句中充当主语时写成「某某等人（年份）」
 *   [**…**] (**…**) [~~…~~]              → 幻灯片标记，去掉
 *   %matplotlib inline、#@save、Discussions、toc → 去掉
 */
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { basename, join } from "node:path";
import { convertImages } from "../lib/images.mjs";
import { writeCourse } from "../lib/pack.mjs";

const SRC = ".staging/d2l-ai_d2l-zh";
const OUT = "content/courses/d2l";
const SITE = "https://zh.d2l.ai";
const LIMIT = 38_000;
mkdirSync(OUT, { recursive: true });

// [单元 id, 目录, 单元标题, 书中章号]；节的顺序读各章 index.md 的 toctree
const CHAPTERS = [
  ["preface", "chapter_preface", "前言", 0],
  ["introduction", "chapter_introduction", "第 1 章：引言", 1],
  ["preliminaries", "chapter_preliminaries", "第 2 章：预备知识", 2],
  ["linear-networks", "chapter_linear-networks", "第 3 章：线性神经网络", 3],
  ["mlp", "chapter_multilayer-perceptrons", "第 4 章：多层感知机", 4],
  ["computation", "chapter_deep-learning-computation", "第 5 章：深度学习计算", 5],
  ["cnn", "chapter_convolutional-neural-networks", "第 6 章：卷积神经网络", 6],
  ["modern-cnn", "chapter_convolutional-modern", "第 7 章：现代卷积神经网络", 7],
  ["rnn", "chapter_recurrent-neural-networks", "第 8 章：循环神经网络", 8],
  ["modern-rnn", "chapter_recurrent-modern", "第 9 章：现代循环神经网络", 9],
  ["attention", "chapter_attention-mechanisms", "第 10 章：注意力机制", 10],
  ["optimization", "chapter_optimization", "第 11 章：优化算法", 11],
  ["performance", "chapter_computational-performance", "第 12 章：计算性能（选学）", 12],
  ["computer-vision", "chapter_computer-vision", "第 13 章：计算机视觉", 13],
  ["nlp-pretraining", "chapter_natural-language-processing-pretraining", "第 14 章：自然语言处理预训练（选学）", 14],
  ["nlp-applications", "chapter_natural-language-processing-applications", "第 15 章：自然语言处理应用（选学）", 15],
];
const OPTIONAL_UNITS = new Set(["performance", "nlp-pretraining", "nlp-applications"]);
const OPTIONAL_PAGES = new Set(["lookup-api", "environment", "kaggle-house-price", "bptt", "beam-search", "lr-scheduler", "adadelta", "neural-style", "kaggle-cifar10", "kaggle-dog"]);
// 页面标题太长时在目录里用短名
const SHORT = { "natural-language-inference-and-dataset": "自然语言推断与数据集", "finetuning-bert": "微调 BERT：序列级与词元级应用", bert: "BERT：双向编码器表示" };

const problems = [];
const read = (p) => readFileSync(join(SRC, p), "utf8").replace(/\r/g, "");
/** 中英文、中文与数字之间空一格（只用于标题） */
const space = (s) => s.replace(/([\u4e00-\u9fff])([A-Za-z0-9$])/g, "$1 $2").replace(/([A-Za-z0-9$])([\u4e00-\u9fff])/g, "$1 $2");

/** 第一步：去掉其他框架，代码单元换成普通围栏 */
function filterTabs(md, file) {
  md = md.replace(/^:begin_tab:\s*`([^`]*)`\n([\s\S]*?)^:end_tab:[ \t]*\n?/gm, (_, tabs, body) => (tabs.split(/\s*,\s*/).includes("pytorch") ? `\n${body}\n` : ""));
  const out = [];
  const lines = md.split("\n");
  for (let i = 0; i < lines.length; i++) {
    const open = /^(`{3,})(.*)$/.exec(lines[i]);
    if (!open) {
      out.push(lines[i]);
      continue;
    }
    const body = [];
    while (++i < lines.length && !lines[i].startsWith(open[1])) body.push(lines[i]);
    const info = open[2].trim();
    if (/^(toc|eval_rst)/.test(info)) continue;
    if (!info.startsWith("{")) {
      out.push(`\`\`\`${info || "text"}`, ...body, "```");
      continue;
    }
    const tab = /^#@tab\s+(.*)$/.exec(body[0] ?? "");
    if (!tab || !tab[1].split(/[\s,]+/).some((t) => t === "pytorch" || t === "all")) continue;
    const code = body
      .slice(1)
      .filter((l) => !/^\s*(%matplotlib\b|#@save\s*$|#@tab\b)/.test(l))
      .map((l) => l.replace(/\s*#@save\b\s*$/, "").replace(/#@save\b\s*/, ""))
      .join("\n")
      .replace(/^\n+|\s+$/g, "");
    if (code) out.push("```python", code, "```");
  }
  return out.join("\n");
}

/** 去掉幻灯片标记和与读者无关的行；代码块不动 */
function cleanText(md) {
  return outsideCode(md, (s) =>
    s
      .replace(/\[~~[\s\S]*?~~\]/g, "")
      .replace(/[[(]\*\*([\s\S]*?)\*\*[\])]/g, "$1")
      .replace(/^\[Discussions\]\([^)]*\)[ \t]*$/gm, "")
      .replace(/^:width:.*\n?/gm, "")
      .replace(/^:(?![a-z_]+:|--)([\u4e00-\u9fffA-Z].*?)[ \t]*$/gm, (_, t) => `**${t.replace(/\.$/, "。")}**`)
      .replace(/<!--[\s\S]*?-->/g, "")
      .replace(/\]\((https?:[^\s()（）]+)）/g, "]($1)"),
  );
}

function outsideCode(md, fn) {
  return md
    .split(/(^```[^\n]*\n[\s\S]*?^```$)/m)
    .map((part, i) => (i % 2 ? part : fn(part)))
    .join("");
}

/** 代码块以外的二级标题处切开，使每段不超过上限 */
function split(md) {
  const size = Buffer.byteLength(md);
  if (size <= LIMIT) return [md];
  const sections = [];
  let code = false;
  for (const line of md.split("\n")) {
    if (line.startsWith("```")) code = !code;
    if (!sections.length || (!code && /^## /.test(line))) sections.push("");
    sections[sections.length - 1] += `${line}\n`;
  }
  const n = Math.ceil(size / (LIMIT * 0.9));
  const parts = [];
  let cur = "";
  let done = 0;
  for (const s of sections) {
    const b = Buffer.byteLength(s);
    if (cur && parts.length < n - 1 && done + b / 2 > ((parts.length + 1) * size) / n) {
      parts.push(cur);
      cur = "";
    }
    cur += s;
    done += b;
  }
  return [...parts, cur];
}

// ---------- 读入、分页 ----------
const pages = [];
for (const [unit, dir, unitTitle, num] of CHAPTERS) {
  const index = read(`${dir}/index.md`);
  const toc = /```toc\n([\s\S]*?)```/.exec(index)?.[1].split("\n").map((l) => l.trim()).filter((l) => l && !l.startsWith(":")) ?? [];
  const files = toc.length ? toc : ["index"];
  files.forEach((f, k) => {
    let md = cleanText(filterTabs(read(`${dir}/${f}.md`), f));
    if (toc.length && k === 0) {
      // 章引言并进第一节开头
      const intro = cleanText(filterTabs(index, "index")).replace(/^\s*# .*\n(:label:.*\n)?/, "");
      const labels = [...index.matchAll(/^:label:`([^`]+)`/gm)].map((m) => m[1]);
      md = md.replace(/^(\s*# .*\n(?::label:.*\n)*)/, (h) => `${h}\n${intro.trim()}\n`);
      pages.chapterLabels ??= new Map();
      for (const l of labels) pages.chapterLabels.set(l, { num, id: f });
    }
    md = md.trim();
    const base = f === "index" ? unit : f;
    const parts = split(md);
    const title = space(/^#\s+(.*)$/m.exec(md)[1].replace(/\*|\[|\]/g, "").trim());
    parts.forEach((body, p) => {
      const id = p ? `${base}-${p + 1}` : base;
      const short = SHORT[base] ?? title;
      const name = parts.length > 1 ? `${short}（${"一二三四五"[p]}）` : short;
      if (p) body = `# ${name}\n\n${body}`;
      else body = body.replace(/^(\s*)# .*$/m, `# ${name}`);
      pages.push({ id, base, unit, unitTitle, num, dir, file: f, title: name, bare: short, body });
    });
  });
}

// ---------- 标签 ----------
const url = (id) => `/courses/d2l/learn/${id}`;
const labels = new Map();
const counters = new Map();
for (const p of pages) {
  let heading = null;
  let figure = null;
  p.body.split("\n").forEach((line, at) => {
    const h = /^(#{1,4})\s+(.*)$/.exec(line);
    if (h) heading = { level: h[1].length, text: space(h[2].trim()) };
    const img = /^!\[(.*)\]\(\.\.\/img\/([^)]+)\)\s*$/.exec(line);
    if (img) {
      const n = (counters.get(p.num) ?? 0) + 1;
      counters.set(p.num, n);
      figure = { kind: "fig", num: `${p.num}.${n}`, page: p.id, at };
      (p.figures ??= new Map()).set(at, figure.num);
    }
    const l = /^:(?:eq)?label:`([^`]+)`/.exec(line);
    if (!l) return;
    const name = l[1];
    if (line.startsWith(":eqlabel:")) labels.set(name, { kind: "eq", page: p.id, at });
    else if (/^fig/.test(name) && figure) labels.set(name, figure);
    else if (/^(tab|table)_/.test(name)) labels.set(name, { kind: "tab", page: p.id, at });
    else if (heading) labels.set(name, { kind: "sec", page: p.id, at, title: heading.level === 1 ? p.bare : heading.text });
  });
}
for (const [l, v] of pages.chapterLabels) labels.set(l, { kind: "chap", page: v.id, num: v.num });
for (const p of pages) if (p.unit === "preface" || p.unit === "introduction") for (const m of p.body.matchAll(/^:label:`(chap_[^`]+)`/gm)) labels.set(m[1], { kind: "chap", page: p.id, num: p.num });
// 没收进来的页（安装、符号、附录）指向官网
for (const dir of readdirSync(SRC).filter((d) => d.startsWith("chapter_"))) {
  for (const f of readdirSync(join(SRC, dir)).filter((x) => x.endsWith(".md") && !x.endsWith("_origin.md"))) {
    const md = read(`${dir}/${f}`);
    const title = /^#\s+(.*)$/m.exec(md)?.[1].trim();
    for (const m of md.matchAll(/^:label:`([^`]+)`/gm)) if (!labels.has(m[1])) labels.set(m[1], { kind: "ext", url: `${SITE}/${dir}/${f.replace(/md$/, "html")}`, title: space(title ?? "") });
  }
}

// 上游引用了但没有定义的两个小节标签
for (const [a, b] of [["subsec_vgg-blocks", "sec_vgg"], ["subsec_multi-output-channels", "sec_channels"]]) if (!labels.has(a)) labels.set(a, labels.get(b));

// ---------- 交叉引用与引文 ----------
function ref(name, page, at, kind) {
  const t = labels.get(name);
  if (!t) return problems.push(`找不到标签 ${name}（${page.id}）`), "相关章节";
  if (t.kind === "ext") return `[「${t.title}」（官网）](${t.url})`;
  if (t.kind === "chap") return t.num ? `[第 ${t.num} 章](${url(t.page)})` : `[「前言」](${url(t.page)})`;
  if (t.kind === "sec") return t.page === page.id && t.title === page.bare ? "本节" : `[「${t.title}」一节](${url(t.page)})`;
  const word = t.kind === "eq" ? "式" : t.kind === "tab" ? "表" : "图";
  if (t.kind === "fig") return t.page === page.id ? `图 ${t.num}` : `[图 ${t.num}](${url(t.page)})`;
  if (t.page !== page.id) return `[「${pages.find((x) => x.id === t.page).bare}」一节的${word === "式" ? "公式" : "表格"}](${url(t.page)})`;
  return t.at < at ? `上${word}` : `下${word}`;
}

function author(key) {
  const parts = key.replace(/\*\d+$/, "").split(".");
  const year = parts.pop();
  const names = [...new Set(parts.filter((x) => x !== "ea").map((x) => x.replaceAll("-", " ")))];
  return [parts.includes("ea") || names.length > 2 ? `${names[0]} 等人` : names.join(" 和 "), year];
}
const citeLog = [];
/** 引文不能简单删掉（很多在句子里当主语、宾语）：做成分时写「作者（年份）」，其余写「（作者，年份）」 */
function cites(line) {
  return line.replace(/[ \t]*:cite:`([^`]+)`[ \t]*/g, (m, keys, at, all) => {
    const before = all.slice(0, at).trimEnd();
    const after = all.slice(at + m.length);
    const textual =
      (/(是|由|在|见|参考|参阅|阅读|从|像|例如，|比如，)$/.test(before) && !/(实在|存在|现在|正在)$/.test(before)) ||
      (/(^|[。：；，])$/.test(before) && /^(是一本|中|提出|则|在|把|表明|证明|等)/.test(after));
    const list = keys.split(",").map((k) => author(k.trim()));
    citeLog.push(`${textual ? "写" : "括"} ${before.slice(-10)} [${list[0]}] ${after.slice(0, 8)}`);
    if (!textual) return `（${list.map(([w, y]) => `${w}，${y}`).join("；")}）`;
    return `${/[\u4e00-\u9fff]$/.test(before) && /^[A-Za-z]/.test(list[0][0]) ? " " : ""}${list.map(([w, y]) => `${w}（${y}）`).join("、")}`;
  });
}

const HEADER = "> 来源：《动手学深度学习》第二版中文版，作者 阿斯顿·张（Aston Zhang）、扎卡里·立顿（Zachary C. Lipton）、李沐、亚历山大·斯莫拉（Alexander J. Smola）及社区贡献者，[原书仓库](https://github.com/d2l-ai/d2l-zh)按 Apache-2.0 发布（其配置文件另注明正文 CC BY-SA 4.0、代码 MIT-0）。海纳协会做了改动：只保留 PyTorch 版代码与说明，转换排版与交叉引用，图片转存站内。";

/** 原稿一句一换行；中文之间的换行渲染出来是多余的空格，接起来（代码、表格、公式块不动） */
function unwrap(md) {
  return outsideCode(md, (s) =>
    s
      .split(/(\$\$[\s\S]*?\$\$)/)
      .map((part, i) => (i % 2 ? part : part.replace(/^(?![#>|!])(.*[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef])\n[ \t]*(?=[\u4e00-\u9fff“”（「])/gm, "$1")))
      .join(""),
  );
}

const images = [];
const keep = new Set(["guide.md", "exam-final.md"]);
for (const p of pages) {
  let at = -1;
  let code = false;
  let pendingEq = null;
  const out = [];
  for (let line of p.body.split("\n")) {
    at++;
    if (line.startsWith("```")) code = !code;
    if (code || line.startsWith("```")) {
      out.push(line);
      continue;
    }
    if (/^:(eq)?label:/.test(line)) continue;
    const img = /^!\[(.*)\]\(\.\.\/img\/([^)]+)\)\s*$/.exec(line);
    if (img) {
      const [, alt, file] = img;
      const src = join(SRC, "img", file);
      if (!existsSync(src)) {
        problems.push(`缺图 ${file}`);
        continue;
      }
      const name = basename(file).replace(/\.\w+$/, ".webp").toLowerCase().replaceAll("_", "-");
      images.push({ src, dst: `${OUT}/img/${name}` });
      const caption = cites(alt.replace(/:numref:`([^`]+)`/g, (_, n) => ref(n, p, at)).replace(/:eqref:`([^`]+)`/g, (_, n) => ref(n, p, at))).trim();
      const plain = caption.replaceAll("\\times", "×").replace(/\[([^\]]*)\]\([^)]*\)/g, "$1").replace(/[[\]$`*\\]/g, "");
      out.push(`![${plain || "插图"}](/learn/d2l/img/${name})`, "", `**图 ${p.figures.get(at)}**${caption ? ` ${caption}` : ""}`);
      continue;
    }
    line = line
      .replace(/(第\s*)?[ \t]*:(numref|ref|eqref):`([^`]+)`(\s*(节|章|小节)(?![点省约]))?[ \t]*/g, (m, di, kind, name, tail, word, off, all) => {
        let text = ref(name, p, at, kind);
        const before = all.slice(0, off);
        const after = all.slice(off + m.length);
        // 原文写「图 :numref:」这类时不重复
        if (/[图表式]\s*$/.test(before) && /^\[?[图表上下]/.test(text)) text = text.replace(/^(\[?)[图表式] ?/, "$1");
        const lead = /[A-Za-z0-9]$/.test(before) && /^[A-Za-z0-9图第上下另本]/.test(text) ? " " : /[\u4e00-\u9fffA-Za-z]$/.test(before) && /^[A-Za-z0-9]/.test(text) ? " " : "";
        // 名词后面直接跟引用（原书当括注用）时加「见」和括号
        if (/(注意力|位置编码)$/.test(before) && /^\[「/.test(text)) return `（见${text}）`;
        return lead + text + (/[0-9)]$/.test(text) && /^[\u4e00-\u9fffA-Za-z]/.test(after) && /[0-9]$/.test(text) ? " " : "");
      });
    out.push(cites(line));
  }
  let body = unwrap(out.join("\n"))
    .replace(/\n{3,}/g, "\n\n")
    .trim();
  body = body.replace(/^(# .*)\n/, `$1\n\n${HEADER}\n`);
  writeFileSync(join(OUT, `${p.id}.md`), `${body}\n`);
  keep.add(`${p.id}.md`);
}
for (const f of readdirSync(OUT)) if (f.endsWith(".md") && !keep.has(f)) rmSync(join(OUT, f));

console.log(`页 ${pages.length}；图 ${new Set(images.map((x) => x.dst)).size}；问题 ${problems.length}`);
for (const x of new Set(problems)) console.log("  ", x);
if (process.argv.includes("--cites")) console.log(citeLog.join("\n"));

// ---------- course.json ----------
const units = CHAPTERS.map(([id, , title]) => ({
  id,
  title,
  items: pages
    .filter((p) => p.unit === id)
    .map((p) => ({
      id: p.id,
      kind: id === "preface" || p.base === "lookup-api" ? "reading" : "lecture",
      title: p.title,
      periods: Math.max(1, Math.min(4, Math.round(Buffer.byteLength(p.body) / 7000))),
      optional: OPTIONAL_UNITS.has(id) || OPTIONAL_PAGES.has(p.base) || undefined,
    })),
}));
const extra = existsSync(`${OUT}/exam-final.md`) ? [{ id: "final", title: "结课考核", items: [{ id: "exam-final", kind: "exam", title: "结课限时考核", periods: 2 }] }] : [];
writeCourse(
  OUT,
  {
    slug: "d2l",
    title: "动手学深度学习（PyTorch 版）",
    titleEn: "Dive into Deep Learning",
    category: "深度学习",
    provider: "开源社区",
    instructors: ["阿斯顿·张", "扎卡里·立顿", "李沐", "亚历山大·斯莫拉"],
    language: "Python（PyTorch）",
    prerequisites: "会写 Python 的函数和类；大一微积分（导数、链式法则）、线性代数（矩阵乘法）、概率（条件概率、期望）",
    difficulty: 3,
    hours: "约 120 小时",
    summary: "开源的中文深度学习教材：公式、图和可运行的 PyTorch 代码放在一起，从线性回归讲到注意力机制与 Transformer，再到计算机视觉和自然语言处理。",
    tags: ["深度学习", "PyTorch", "中文原著"],
    license: "正文、插图与代码 © d2l-ai 作者与贡献者，仓库 LICENSE 为 Apache-2.0，config.ini 另注明 CC BY-SA 4.0（正文）与 MIT-0（代码）；本站改动为排版转换、只保留 PyTorch；学习指南与练手题 海纳协会自编，以 CC BY-SA 4.0 共享",
    intro: {
      community:
        "《动手学深度学习》是阿斯顿·张、扎卡里·立顿、李沐、亚历山大·斯莫拉写的开源教材。它的写法是把**数学、图和能运行的代码**放在同一页：每个模型先讲为什么，再从零实现一遍，然后用 PyTorch 的现成接口写一遍。\n\n**适合谁**\n\n- 学过 Python，也学过（或正在学）微积分、线性代数和概率的本科生；\n- 听过神经网络、想真正把它写出来的人。\n\n**要知道的限制**：站内只能阅读和做练手题，书里的 PyTorch 代码要在自己电脑或 Colab 上运行，安装方法见学习指南。",
      communitySource: { kind: "repo", label: "d2l-ai/d2l-zh", url: "https://github.com/d2l-ai/d2l-zh" },
    },
    links: [
      { kind: "website", label: "在线阅读（官方网站）", url: SITE },
      { kind: "repo", label: "源码仓库 d2l-ai/d2l-zh", url: "https://github.com/d2l-ai/d2l-zh" },
    ],
  },
  [{ id: "start", title: "开始之前", items: [{ id: "guide", kind: "reading", title: "学习指南：怎样走完这门课" }] }, ...units, ...extra],
  "scripts/courses/d2l/practice",
);
if (!process.argv.includes("--no-images")) await convertImages([...new Map(images.map((x) => [x.dst, x])).values()]);
