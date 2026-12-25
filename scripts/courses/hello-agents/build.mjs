/**
 * Datawhale《Hello-Agents：从零开始构建智能体》→ 站内课程包（只收官方中文原版，不翻译，单语言）。
 *
 * 上游：https://github.com/datawhalechina/hello-agents （CC BY-NC-SA 4.0）
 *
 *   git clone --depth 1 https://github.com/datawhalechina/hello-agents .staging/datawhalechina_hello-agents
 *   npm i --no-save sharp   # 或设 SHARP_FROM
 *   node scripts/courses/hello-agents/build.mjs [--no-images]
 *
 * 转换内容：居中的 <div><img><p> 图注 → Markdown 图片和加粗图注；<strong> → **；去掉引文角标、参考文献、讨论区、
 * 16.5「提交 Pull Request」；按二级标题拆页，超过 4 万字节的节再按三级标题拆；带透明底的图先铺白底（深色模式可读）。
 * 手写文件（guide.md、exam-final.md、practice/）不会被覆盖。
 */
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { createRequire } from "node:module";
import { convertImages } from "../lib/images.mjs";
import { writeCourse } from "../lib/pack.mjs";

const SRC = ".staging/datawhalechina_hello-agents";
const FLAT = ".staging/hello-agents-flat";
const OUT = "content/courses/hello-agents";
const REPO = "https://github.com/datawhalechina/hello-agents";
const SITE = "https://datawhalechina.github.io/hello-agents/";
const LIMIT = 40000;
mkdirSync(OUT, { recursive: true });

const PARTS = ["第一部分：智能体与语言模型基础", "第二部分：构建大语言模型智能体", "第三部分：高级知识扩展", "第四部分：综合案例进阶", "第五部分：毕业设计及未来展望"];
// [章号, 单元名, 所在部分, 各节页 id（按原书顺序，不含小结与习题）]
const CHAPTERS = [
  [1, "初识智能体", 0, ["agent", "loop", "first-agent", "collaboration"]],
  [2, "智能体发展史", 0, ["symbolic", "chatbot", "society-of-mind", "learning"]],
  [3, "大语言模型基础", 0, ["transformer", "llm", "limits"]],
  [4, "智能体经典范式构建", 1, ["setup", "react", "plan-solve", "reflection"]],
  [5, "基于低代码平台的智能体搭建", 1, ["platforms", "coze", "dify", "fastgpt", "n8n"]],
  [6, "框架开发实践", 1, ["frameworks", "autogen", "agentscope", "camel", "langgraph"]],
  [7, "构建你的 Agent 框架", 1, ["architecture", "llm", "interface", "paradigms", "tools"]],
  [8, "记忆与检索", 2, ["cognition", "memory", "rag", "assistant"]],
  [9, "上下文工程", 2, ["concept", "why", "context-builder", "note-tool", "terminal-tool", "long-horizon"]],
  [10, "智能体通信协议", 2, ["protocols", "mcp", "a2a", "anp", "mcp-server"]],
  [11, "Agentic-RL", 2, ["agentic-rl", "dataset-reward", "sft", "grpo", "evaluation", "pipeline"]],
  [12, "智能体性能评估", 2, ["basics", "bfcl", "gaia", "data-quality"]],
  [13, "智能旅行助手", 3, ["overview", "data-model", "multi-agent", "mcp", "frontend", "features"]],
  [14, "自动化深度研究智能体", 3, ["overview", "todo", "agents", "tools", "services", "frontend"]],
  [15, "构建赛博小镇", 3, ["overview", "npc", "affection", "backend", "godot", "communication"]],
  [16, "毕业设计", 4, ["meaning", "topics", "environment", "development", "showcase"]],
];
const OPTIONAL = new Set([5, 11, 12, 15]);
const DROP = /参考文献|讨论与交流|提交 Pull Request/;
const WRAP = /小结|总结|结语|习题/;
const pad = (n) => String(n).padStart(2, "0");

const header = `> 来源：《Hello-Agents：从零开始构建智能体》（中文原版），作者 陈思州、孙韬、姜舒凡、黄佩林、曾鑫民等及 [Datawhale 开源社区](${REPO})，许可协议 CC BY-NC-SA 4.0（署名—非商业性使用—相同方式共享）。海纳协会做了拆页和排版转换，图片转存站内，省略了参考文献、讨论区等内容。`;

const images = new Map();
const problems = [];

/** 把文本按「代码块 / 其他」切开，代码块原样保留（只规范语言名） */
function segments(md) {
  const out = [];
  let text = [], code = null, fence = "";
  for (const line of md.split("\n")) {
    const m = /^\s*(`{3,}|~{3,})(.*)$/.exec(line);
    if (code) {
      code.push(line);
      if (m && m[1][0] === fence[0] && m[1].length >= fence.length && !m[2].trim()) out.push({ code: code.join("\n") }), (code = null);
    } else if (m) {
      if (text.length) out.push({ text: text.join("\n") }), (text = []);
      fence = m[1];
      const lang = m[2].trim().toLowerCase();
      code = [line.replace(/(`{3,}|~{3,}).*$/, `$1${!lang || lang === "plain" || lang === "txt" ? "text" : lang}`)];
    } else text.push(line);
  }
  if (code) throw new Error("代码块没有闭合");
  if (text.length) out.push({ text: text.join("\n") });
  return out;
}

function imageRef(url) {
  const m = /images\/(\d+)-figures\/([^?#]+)$/.exec(decodeURI(url));
  if (!m) return problems.push(`认不出的图片 ${url}`), url;
  const from = `${SRC}/docs/images/${m[1]}-figures/${m[2]}`;
  if (!existsSync(from)) return problems.push(`缺图 ${from}`), url;
  const name = `${m[1]}-${m[2].replace(/\.\w+$/, "").toLowerCase().replaceAll("_", "-")}.webp`;
  images.set(name, from);
  return `/learn/hello-agents/img/${name}`;
}

const plain = (s) => s.replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();

function cleanText(t) {
  // 图和图注
  t = t.replace(/<div[^>]*>([\s\S]*?)<\/div>/g, (_, inner) => {
    const parts = [...inner.matchAll(/<img\b[^>]*>|<p[^>]*>([\s\S]*?)<\/p>|<strong>[\s\S]*?<\/strong>/g)];
    const caption = plain(parts.find((p) => p[1] !== undefined && !/<a /.test(p[1]))?.[1] ?? "");
    return `\n${parts
      .map((p) => {
        if (p[0].startsWith("<img")) return `![${caption || "配图"}](${imageRef(/src="([^"]+)"/.exec(p[0])[1])})`;
        const a = /<a href="([^"]+)">([\s\S]*?)<\/a>/.exec(p[0]);
        if (a) return `[${plain(a[2])}（外网视频）](${a[1]})`;
        return `**${plain(p[1] ?? p[0])}**`;
      })
      .join("\n\n")}\n`;
  });
  t = t
    .replace(/<img\b[^>]*src="([^"]+)"[^>]*>/g, (_, u) => `![配图](${imageRef(u)})`)
    .replace(/!\[([^\]]*)\]\((https:\/\/raw\.githubusercontent\.com[^)\s]+|(?:\.\.\/)?images\/[^)\s]+)\)/g, (_, a, u) => `![${a}](${imageRef(u)})`)
    .replace(/<sup>\s*(?:\[\s*\d+(?:\s*[,，\-]\s*\d+)*\s*\]\s*)+<\/sup>|<sup>\s*\d+\s*<\/sup>/g, "")
    .replace(/<div align="center">\s*<strong>🎓[\s\S]*$/, "")
    .replace(/(?<![$\\])\$ +(\\[^$\n]+?) *\$/g, (_, f) => `$${f}$`)
    .replace(/<strong>\s*([\s\S]*?)\s*<\/strong>/g, "**$1**")
    .replace(/<code>([^<`]*)<\/code>/g, "`$1`")
    .replace(/&emsp;|&nbsp;/g, "")
    .replace(/<!--[\s\S]*?-->/g, "")
    .replace(/\]\(\.\.\/chapter(\d+)\/[^)]*\.md#习题\)/g, (_, n) => `](/courses/hello-agents/learn/ch${pad(n)}-summary)`)
    .replace(/\]\((code\/[^)\s]+)\)/g, `](${REPO}/blob/main/$1)`)
    .replace(/^如果你觉得 Hello-Agents 项目对你有帮助.*$/m, "")
    .replace(/\$\$([^$\n]+)\$\$/g, (m, f, at, all) => (all[at - 1] === "\n" || at === 0 ? m : `$${f.trim()}$`));
  return t;
}

/** 按某级标题切块（代码块里的不算） */
function splitAt(md, depth) {
  const blocks = [{ title: null, body: [] }];
  for (const s of segments(md)) {
    if (s.code) blocks.at(-1).body.push(s.code);
    else
      for (const line of s.text.split("\n")) {
        const m = new RegExp(`^#{${depth}} +(.*)$`).exec(line);
        if (m) blocks.push({ title: plain(m[1]).replaceAll("**", ""), body: [] });
        else blocks.at(-1).body.push(line);
      }
  }
  return blocks.map((b) => ({ title: b.title, body: tidy(b.body.join("\n")) }));
}
const tidy = (s) => s.replace(/\n{3,}/g, "\n\n").replace(/^\s+|\s+$/g, "").replace(/(\n+---)+$/g, "").replace(/^(---\n+)+/, "").trim();
const bytes = (s) => Buffer.byteLength(s);
/** 页内标题整体提一级（原书 ### → ##） */
const raise = (md) => segments(md).map((s) => s.code ?? s.text.replace(/^#(##+ )/gm, "$1")).join("\n");

/** 超长的节按三级标题分成几份 */
function chunk(body) {
  if (bytes(body) <= LIMIT) return [body];
  const subs = splitAt(body, 3).map((b) => (b.title === null ? b.body : `### ${b.title}\n\n${b.body}`)).filter(Boolean);
  const n = Math.ceil(bytes(body) / (LIMIT * 0.9));
  const target = bytes(body) / n;
  const out = [""];
  for (const s of subs) {
    if (out.at(-1) && (bytes(out.at(-1)) + bytes(s) / 2 > target) && out.length < n) out.push("");
    out[out.length - 1] += (out.at(-1) ? "\n\n" : "") + s;
  }
  return out;
}

for (const f of readdirSync(OUT)) if (/^(ch\d\d-.*|preface)\.md$/.test(f)) rmSync(join(OUT, f));
const write = (id, title, body) => writeFileSync(join(OUT, `${id}.md`), `# ${title}\n\n${header}\n\n${raise(body)}\n`);

const modules = [];
{
  let pre = readFileSync(`${SRC}/docs/前言.md`, "utf8").replace(/\r/g, "").replace(/^# .*\n/, "");
  pre = pre.replace(/^最后，作为一个开源项目.*$/m, "").replace(/^感谢你选择阅读.*$/m, "");
  write("preface", "原书前言", tidy(segments(pre).map((s) => s.code ?? cleanText(s.text)).join("\n")));
}

for (const [n, name, part, slugs] of CHAPTERS) {
  const dir = `${SRC}/docs/chapter${n}`;
  const file = readdirSync(dir).find((f) => f.startsWith("第"));
  let md = readFileSync(join(dir, file), "utf8").replace(/\r/g, "").replace(/^﻿/, "").replace(/^# .*\n/, "");
  md = segments(md).map((s) => s.code ?? cleanText(s.text)).join("\n");
  const [intro, ...sections] = splitAt(md, 2);
  const main = sections.filter((s) => !DROP.test(s.title) && !WRAP.test(s.title));
  const wrap = sections.filter((s) => !DROP.test(s.title) && WRAP.test(s.title));
  if (main.length !== slugs.length) throw new Error(`第 ${n} 章有 ${main.length} 节，给了 ${slugs.length} 个 id：${main.map((s) => s.title).join(" / ")}`);
  const items = [];
  const kind = n === 16 ? "project" : "lecture";
  const opt = OPTIONAL.has(n) || undefined;
  main.forEach((s, i) => {
    const body = i === 0 && intro.body ? `${intro.body}\n\n${s.body}` : s.body;
    const parts = chunk(body);
    parts.forEach((p, k) => {
      const id = `ch${pad(n)}-${slugs[i]}${k ? `-${k + 1}` : ""}`;
      // 去掉节号后面多余的链接说明，例如「（coze.cn）」
      const title = `${s.title.replace(/（\[[^\]]*\]\([^)]*\)）/, "")}${parts.length > 1 ? `（${"一二三四五"[k]}）` : ""}`;
      write(id, title, p);
      items.push({ id, kind, title, periods: bytes(p) > 22000 ? 2 : 1, optional: opt });
    });
  });
  if (wrap.length) {
    const hasEx = wrap.some((s) => s.title.includes("习题"));
    const title = `第 ${n} 章${hasEx ? "小结与习题" : "小结"}`;
    const body = wrap.map((s) => `## ${s.title.replace(/^\d+\.\d+ /, "")}\n\n${s.body}`).join("\n\n");
    const id = `ch${pad(n)}-summary`;
    write(id, title, body);
    items.push({ id, kind: n === 16 ? "project" : "reading", title, periods: 1, optional: opt });
  }
  modules.push({ id: `ch${pad(n)}`, title: `第 ${n} 章：${name}`, group: PARTS[part], items });
}

console.log(`图 ${images.size}；问题 ${problems.length}`);
for (const p of problems) console.log("  ", p);

if (!process.argv.includes("--no-images")) {
  const sharp = createRequire(process.env.SHARP_FROM ? resolve(process.env.SHARP_FROM, "x.js") : import.meta.url)("sharp");
  const jobs = [];
  for (const [name, from] of images) {
    let src = from;
    if ((await sharp(from).metadata()).hasAlpha) {
      src = `${FLAT}/${name.replace(/webp$/, "png")}`;
      if (!existsSync(src)) {
        mkdirSync(dirname(src), { recursive: true });
        await sharp(from).flatten({ background: "#ffffff" }).png().toFile(src);
      }
    }
    jobs.push({ src, dst: `${OUT}/img/${name}` });
  }
  await convertImages(jobs);
}

const extra = existsSync(`${OUT}/exam-final.md`) ? [{ id: "final", title: "结课考核", items: [{ id: "exam-final", kind: "exam", title: "结课限时考核", periods: 2 }] }] : [];
writeCourse(
  OUT,
  {
    slug: "hello-agents",
    title: "Hello-Agents：从零开始构建智能体",
    titleEn: "Hello-Agents",
    category: "人工智能",
    provider: "Datawhale",
    instructors: ["陈思州", "孙韬", "姜舒凡", "Datawhale 开源社区"],
    language: "Python",
    prerequisites: "会写 Python（函数、类、装包）；调用过一次大模型 API",
    difficulty: 3,
    hours: "约 60 小时",
    summary: "Datawhale 开源的中文智能体教程：从概念和经典范式（ReAct、Plan-and-Solve、Reflection）讲到自己动手写框架、记忆与检索、上下文工程、通信协议和三个综合项目。",
    tags: ["大模型", "智能体", "Python"],
    license: "正文、插图与代码 © Hello-Agents 作者与 Datawhale 社区，CC BY-NC-SA 4.0；站内排版转换、学习指南与自编练手题 海纳协会，按同一协议共享",
    intro: {
      community:
        "《Hello-Agents》是 Datawhale 社区开源的智能体教程，中文原著。它关注 AI 原生的智能体：先把智能体的原理和经典范式讲清楚，再带你基于 OpenAI 兼容接口写一个自己的框架，最后做旅行助手、深度研究、赛博小镇等综合项目。\n\n**适合谁**\n\n- 会写 Python、调用过大模型 API，想弄明白智能体到底怎么工作的同学；\n- 用过一些智能体框架，想知道框架里面在做什么的人。\n\n第 5 章（低代码平台）、第 11 章（强化学习训练）、第 12 章（评估）、第 15 章（赛博小镇）在本站设为选学。站内只收中文版。",
      communitySource: { kind: "repo", label: "datawhalechina/hello-agents", url: REPO },
    },
    links: [
      { kind: "website", label: "官方在线阅读", url: SITE },
      { kind: "repo", label: "源码仓库（含各章配套代码）", url: REPO },
      { kind: "textbook", label: "PDF 下载（官方 Releases）", url: `${REPO}/releases` },
    ],
  },
  [{ id: "start", title: "开始之前", items: [{ id: "guide", kind: "reading", title: "学习指南：怎样走完这门课" }, { id: "preface", kind: "reading", title: "原书前言", optional: true }] }, ...modules, ...extra],
  "scripts/courses/hello-agents/practice",
);
