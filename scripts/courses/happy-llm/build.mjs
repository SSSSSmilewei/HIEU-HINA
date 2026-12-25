/**
 * Datawhale《Happy-LLM：从零开始的大语言模型原理与实践教程》→ 站内课程包（只收中文原著，不翻译，单语言）。
 *
 * 上游：https://github.com/datawhalechina/happy-llm （CC BY-NC-SA 4.0，见仓库 LICENSE.txt 和 README「开源协议」）
 * 本次转换使用的提交：86f74179e7c5e38f5a665497da2c6a3a945a9117（2026-12-15）
 *
 *   git clone --depth 1 https://github.com/datawhalechina/happy-llm .staging/datawhalechina_happy-llm
 *   npm i --no-save sharp   # 或设 SHARP_FROM
 *   node scripts/courses/happy-llm/build.mjs [--no-images]
 *
 * 转换内容：居中的 <div><img><p> 图注 → Markdown 图片和加粗图注；按二、三级标题拆页；独立公式前后补空行；
 * 去掉参考文献、邀请链接参数；仓库内相对链接改为站内链接或 GitHub 链接；带透明底的图先铺白底。
 * 不收：Extra-Chapter（社区博客）、第 6 章单独的 6.4 草稿文件（正文已有 6.4 节）。
 * 手写文件（guide.md、exam-final.md、practice/）不会被覆盖。
 */
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { createRequire } from "node:module";
import { convertImages } from "../lib/images.mjs";
import { writeCourse } from "../lib/pack.mjs";

const SRC = ".staging/datawhalechina_happy-llm";
const FLAT = ".staging/happy-llm-flat";
const OUT = "content/courses/happy-llm";
const REPO = "https://github.com/datawhalechina/happy-llm";
const SITE = "https://datawhalechina.github.io/happy-llm/";
mkdirSync(OUT, { recursive: true });

const PARTS = ["第一部分：基础知识", "第二部分：实战应用"];
// 每页：[页 id 后缀, 标题, 起始标题（null 表示章首）, 是否选学, 课时]
const CHAPTERS = [
  [1, "NLP 基础概念", 0, [
    ["nlp", "NLP 是什么与发展历程", null],
    ["tasks", "常见的 NLP 任务", "1.3 "],
    ["representation", "文本表示：从词向量到 ELMo", "1.4 "],
  ]],
  [2, "Transformer 架构", 0, [
    ["attention", "注意力机制", null, false, 2],
    ["self-attention", "自注意力与掩码自注意力", "2.1.4 "],
    ["multi-head", "多头注意力", "2.1.6 "],
    ["components", "前馈网络、层归一化与残差连接", "2.2 "],
    ["encoder-decoder", "Encoder 与 Decoder", "2.2.5 "],
    ["embedding", "Embedding 层与位置编码", "2.3 ", false, 2],
    ["model", "一个完整的 Transformer", "2.3.3 ", false, 2],
  ]],
  [3, "预训练语言模型", 0, [
    ["bert", "Encoder-only 模型：BERT", null, false, 2],
    ["roberta-albert", "RoBERTa 与 ALBERT", "3.1.2 "],
    ["t5", "Encoder-Decoder 模型：T5", "3.2 "],
    ["gpt", "Decoder-Only 模型：GPT", "3.3 "],
    ["llama", "LLaMA 系列", "3.3.2 "],
    ["glm", "GLM 系列", "3.3.3 "],
  ]],
  [4, "大语言模型", 0, [
    ["llm", "什么是 LLM", null],
    ["pretrain", "预训练（Pretrain）", "4.2 "],
    ["sft", "指令微调（SFT）", "4.2.2 "],
    ["rlhf", "人类反馈强化学习（RLHF）", "4.2.3 "],
  ]],
  [5, "动手搭建大模型", 1, [
    ["rmsnorm", "超参数与 RMSNorm", null],
    ["attention", "实现 LLaMA2 Attention", "5.1.3 ", false, 2],
    ["llama2", "组装 LLaMA2 模型", "5.1.4 ", false, 2],
    ["tokenizer", "三类 Tokenizer 与子词算法", "5.2 "],
    ["train-tokenizer", "训练一个 BPE Tokenizer", "5.2.4 "],
    ["data", "预训练数据与 Tokenizer 代码", "5.3 ", true],
    ["dataset", "PretrainDataset 与 SFTDataset", "5.3.3 "],
    ["pretrain", "预训练一个小模型", "5.3.4 ", true, 2],
    ["sft", "SFT 训练", "5.3.5 ", true],
    ["generate", "使用模型生成文本", "5.3.6 ", true, 2],
  ]],
  [6, "大模型训练流程实践", 1, [
    ["framework", "Transformers 框架与模型初始化", null],
    ["data", "预训练数据处理与 Trainer", "6.1.3 "],
    ["deepspeed", "用 DeepSpeed 做分布式训练", "6.1.5 ", true],
    ["sft", "有监督微调", "6.2 ", true, 2],
    ["lora", "高效微调与 LoRA 原理", "6.3 "],
    ["lora-code", "LoRA 的代码实现与 peft", "6.3.4 ", true],
    ["preference", "偏好对齐", "6.4 "],
  ]],
  [7, "大模型应用", 1, [
    ["eval", "LLM 的评测", null],
    ["rag", "检索增强生成（RAG）", "7.2 ", true, 2],
    ["agent", "智能体（Agent）", "7.3 ", true, 2],
  ]],
  [8, "大模型强化学习", 1, [
    ["overview", "本章导读", null, true],
    ["grpo", "GRPO 的原理", "8.1 ", true],
    ["grpo-code", "实现同步版 GRPO", "8.1.5 ", true, 2],
    ["opd", "On-Policy Distillation 的原理", "8.2 ", true],
    ["opd-code", "实现同步版 OPD", "8.2.4 ", true, 2],
    ["search", "Search-R1：任务与搜索环境", "8.3 ", true],
    ["search-rollout", "Search-R1：多轮 rollout", "8.3.3 ", true, 2],
    ["search-train", "Search-R1：奖励与训练", "8.3.5 ", true, 2],
    ["retool", "ReTool：协议、数据与奖励", "8.4 ", true],
    ["retool-run", "ReTool：代码执行与训练", "8.4.5 ", true, 2],
    ["summary", "本章小结", "本章小结", true],
  ]],
];
const pad = (n) => String(n).padStart(2, "0");

const header = `> 来源：《Happy-LLM：从零开始的大语言模型原理与实践教程》（中文原著），作者 宋志学、邹雨衡等及 [Datawhale 开源社区](${REPO})，许可协议 CC BY-NC-SA 4.0（署名—非商业性使用—相同方式共享）。海纳协会做了拆页和排版转换，图片转存站内，省略了参考文献等内容。`;

const images = new Map();
const problems = [];

/** 把文本按「围栏代码块 / 其他」切开 */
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
      code = [m[2].trim() ? line : `${line.trimEnd()}text`];
    } else text.push(line);
  }
  if (code) throw new Error("代码块没有闭合");
  if (text.length) out.push({ text: text.join("\n") });
  return out;
}

function imageRef(url) {
  const m = /images\/(\d+)-(figures|images)\/([^?#]+)$/.exec(decodeURI(url));
  if (!m) return problems.push(`认不出的图片 ${url}`), url;
  const from = `${SRC}/docs/images/${m[1]}-${m[2]}/${m[3]}`;
  if (!existsSync(from)) return problems.push(`缺图 ${from}`), url;
  const stem = m[3].replace(/\.\w+$/, "").replace("垂直领域榜单", "domain").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  const name = `${m[1]}-${stem}.webp`;
  if (images.has(name) && images.get(name) !== from) problems.push(`图片重名 ${name}`);
  images.set(name, from);
  return `/learn/happy-llm/img/${name}`;
}

const plain = (s) => s.replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
const chapterPage = { 2: "ch02-attention", 5: "ch05-rmsnorm", 6: "ch06-framework", 7: null, 8: "ch08-overview" };

function link(url) {
  const u = decodeURIComponent(url);
  if (/^https?:/.test(u)) return url.replace(/cloud\.siliconflow\.cn\/i\/\w+/, "cloud.siliconflow.cn/");
  if (/chapter7\/第七章/.test(u)) return "/courses/happy-llm/learn/ch07-rag";
  const ch = /chapter(\d)\/第[^/]*\.md$/.exec(u);
  if (ch) return `/courses/happy-llm/learn/${chapterPage[ch[1]]}`;
  if (/学习与环境准备\.md$/.test(u)) return "/courses/happy-llm/learn/environment";
  const dir = /chapter\d/.exec(u)?.[0];
  return { dir };
}

function cleanText(t, base) {
  t = t.replace(/<div[^>]*>([\s\S]*?)<\/div>/g, (_, inner) => {
    const caption = plain(/<p[^>]*>([\s\S]*?)<\/p>/.exec(inner)?.[1] ?? "");
    const imgs = [...inner.matchAll(/<img\b[^>]*>/g)];
    if (!imgs.length) problems.push(`没有图片的 div ${inner.slice(0, 60)}`);
    const out = imgs.map((p) => `![${caption || /alt="([^"]*)"/.exec(p[0])?.[1] || "配图"}](${imageRef(/src="([^"]+)"/.exec(p[0])[1])})`);
    if (caption) out.push(`**${caption}**`);
    return `\n${out.join("\n\n")}\n`;
  });
  // 仓库内的相对链接
  t = t.replace(/(?<!!)\[((?:[^\][]|\[[^\]]*\])*)\]\(([^)\s]+)\)/g, (m, label, url) => {
    if (url.startsWith("{") || url.startsWith("#")) return m;
    const to = link(url);
    if (typeof to === "string") return `[${label}](${to})`;
    const path = join("docs", base, decodeURIComponent(url));
    if (!existsSync(join(SRC, path))) return problems.push(`仓库里没有 ${path}（原链接 ${url}）`), label;
    return `[${label}](${REPO}/blob/main/${encodeURI(path)})`;
  });
  // 独立公式前后空行
  t = t.replace(/^([ \t]*)\$\$([^\n]+?)\$\$[ \t]*$/gm, (_, i, f) => `\n${i}$$\n${i}${f.trim()}\n${i}$$\n`);
  const lines = t.split("\n");
  const out = [];
  let open = false;
  for (let i = 0; i < lines.length; i++) {
    const l = lines[i];
    if (l.trim() === "$$") {
      if (!open && out.length && out.at(-1).trim()) out.push("");
      out.push(l);
      if (open && lines[i + 1]?.trim()) out.push("");
      open = !open;
    } else out.push(l);
  }
  return out.join("\n");
}

const tidy = (s) => s.replace(/\n{3,}/g, "\n\n").replace(/^\n+|\s+$/g, "").replace(/(\n+---)+$/g, "").replace(/^(---\n+)+/, "").trim();
const convert = (md, base) => segments(md).map((s) => s.code ?? cleanText(s.text, base)).join("\n");
/** 页内最高一级标题提到二级 */
function raise(md) {
  const segs = segments(md);
  const depths = segs.flatMap((s) => (s.code ? [] : [...s.text.matchAll(/^(#{2,6}) /gm)].map((m) => m[1].length)));
  const d = depths.length ? Math.min(...depths) - 2 : 0;
  return segs.map((s) => s.code ?? (d ? s.text.replace(new RegExp(`^#{${d}}(##+ )`, "gm"), "$1") : s.text)).join("\n");
}

const read = (p) => readFileSync(`${SRC}/docs/${p}`, "utf8").replace(/\r/g, "").replace(/^\uFEFF/, "").replace(/^# .*\n/, "");

for (const f of readdirSync(OUT)) if (/^(ch\d\d-.*|preface|environment)\.md$/.test(f)) rmSync(join(OUT, f));
const write = (id, title, body) => writeFileSync(join(OUT, `${id}.md`), `# ${title}\n\n${header}\n\n${raise(body)}\n`);

write("preface", "原书前言", tidy(convert(read("前言.md").replace(/^感谢你选择本书.*$/m, ""), ".")));
write("environment", "原书的学习与环境准备", tidy(convert(read("学习与环境准备.md"), ".")));

const modules = [];
for (const [n, name, part, pages] of CHAPTERS) {
  const file = readdirSync(`${SRC}/docs/chapter${n}`).find((f) => f.startsWith("第"));
  // 去掉章末参考文献
  const md = read(`chapter${n}/${file}`).replace(/\n(#{2,3} |\*\*)参考(文献|资料)(\*\*)?[ \t]*\n[\s\S]*$/, "\n");
  const lines = md.split("\n");
  const starts = [];
  let code = false, from = 0;
  for (const [suffix, , head] of pages) {
    if (head === null) { starts.push(0); continue; }
    for (; from < lines.length; from++) {
      if (/^\s*(```|~~~)/.test(lines[from])) code = !code;
      else if (!code && /^##/.test(lines[from]) && lines[from].replace(/^#+ +/, "").startsWith(head)) break;
    }
    if (from === lines.length) throw new Error(`第 ${n} 章找不到标题 ${head}（${suffix}）`);
    starts.push(from);
  }
  const items = pages.map(([suffix, title, , optional, periods], i) => {
    const id = `ch${pad(n)}-${suffix}`;
    write(id, title, tidy(convert(lines.slice(starts[i], starts[i + 1]).join("\n"), `chapter${n}`)));
    return { id, kind: "lecture", title, periods: periods ?? 1, optional: optional || undefined };
  });
  modules.push({ id: `ch${pad(n)}`, title: `第 ${n} 章：${name}`, group: PARTS[part], items });
}

console.log(`图 ${images.size}；问题 ${problems.length}`);
for (const p of problems) console.log("  ", p);

if (!process.argv.includes("--no-images")) {
  const sharp = createRequire(process.env.SHARP_FROM ? resolve(process.env.SHARP_FROM, "x.js") : import.meta.url)("sharp");
  const jobs = [];
  for (const [name, from] of images) {
    let src = from;
    if (!from.endsWith(".svg") && (await sharp(from).metadata()).hasAlpha) {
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
    slug: "happy-llm",
    title: "Happy-LLM：从零开始的大语言模型原理与实践教程",
    titleEn: "Happy-LLM",
    category: "人工智能",
    provider: "Datawhale",
    instructors: ["宋志学", "邹雨衡", "Datawhale 开源社区"],
    language: "Python",
    prerequisites: "会用 Python 编程；了解深度学习和 PyTorch 的基本概念会轻松很多",
    difficulty: 4,
    hours: "约 50 小时",
    summary: "Datawhale 开源的中文大语言模型教程：从 NLP 基础、注意力机制和 Transformer 讲到预训练语言模型与大模型训练流程，再动手实现 LLaMA2、训练分词器、做微调、RAG、智能体和强化学习。",
    tags: ["大模型", "深度学习", "Python"],
    license: "正文、插图与代码 © Happy-LLM 作者与 Datawhale 社区，CC BY-NC-SA 4.0；站内排版转换、学习指南与自编练手题 海纳协会，按同一协议共享",
    intro: {
      community:
        "《Happy-LLM》是 Datawhale 社区开源的大语言模型教程，中文原著。前四章讲原理：NLP 基础、Transformer 架构、预训练语言模型、大语言模型的训练流程；后四章讲实践：手写 LLaMA2、使用主流训练框架、RAG 与智能体、大模型强化学习。\n\n**适合谁**\n\n- 会写 Python，想弄明白大语言模型内部怎样工作的同学；\n- 准备自己动手训练或微调小模型的人。\n\n第 5、6 章的训练部分需要显卡，第 7 章的应用和第 8 章需要接口密钥或付费额度，这些页面在本站设为选学。站内只收中文版。",
      communitySource: { kind: "repo", label: "datawhalechina/happy-llm", url: REPO },
    },
    links: [
      { kind: "website", label: "官方在线阅读", url: SITE },
      { kind: "repo", label: "源码仓库（含各章配套代码）", url: REPO },
    ],
  },
  [
    { id: "start", title: "开始之前", items: [
      { id: "guide", kind: "reading", title: "学习指南：怎样走完这门课" },
      { id: "preface", kind: "reading", title: "原书前言", optional: true },
      { id: "environment", kind: "reading", title: "原书的学习与环境准备", optional: true },
    ] },
    ...modules,
    ...extra,
  ],
  "scripts/courses/happy-llm/practice",
);

/* ---------- 本站注：原书的疑似错误，不改原文，紧跟在那一块后面加注 ---------- */
// [页, 那一块里的一句原文（找不到就报错，上游改了要重看）, 注]
const NOTES = [
  ["ch01-representation", "实践验证CBOW适用于小型数据集", "Word2Vec 作者给出的经验与此相反：Skip-gram 在语料较小时也有不错的效果，对低频词更好；CBOW 训练快几倍，对高频词略好。"],
  ["ch01-representation", "很好的泛化到未见过的词", "Word2Vec 为词表里的每个词各存一个向量，词表里没有的词查不到向量。能给新词拼出向量的是后来按子词建模的 fastText 等方法。"],
  ["ch02-components", "有两个线性矩阵进行映射", "这里的 `a_2` 和 `b_2` 是两个长度等于特征维度的向量，分别做逐元素的缩放和平移，不是矩阵。"],
  ["ch02-embedding", "P = PositionEncoding(seq_len=4, d_model=4, n=100)", "为了让数字好看，这段演示用了 `n=100`，所以结果和上文按 10000 算出的矩阵不同；实际模型用默认的 `n=10000`。"],
  ["ch03-bert", "GELU(x) = 0.5x(1 + tanh(", "上式的括号位置有误，$\\tanh$ 应当作用在整个乘积上：$\\text{GELU}(x) \\approx 0.5x\\left(1+\\tanh\\left(\\sqrt{\\tfrac{2}{\\pi}}\\,(x+0.044715x^3)\\right)\\right)$。"],
  ["ch03-gpt", "GPT-3|96|49152|96|12288|175B|570GB", "表中「Hidden_size」一列是前馈层的宽度，「注意力维度」一列才是通常所说的隐藏层维度：三代模型依次为 768、1600、12288。"],
  ["ch03-llama", "embedding层和positional embedding层的结合", "LLaMA 没有单独的位置嵌入层。它用旋转位置编码（RoPE），在每一层计算注意力时旋转查询和键，第五章会动手实现。"],
  ["ch06-sft", "IGNORE_TOKEN_ID = tokenizer.pad_token_id", "Transformers 的模型在计算损失时只忽略值为 `-100` 的标签。照抄这一行，被遮住的部分仍会参与损失；请改成 `IGNORE_TOKEN_ID = -100`。"],
  ["ch07-agent", '"content": SYSREM_PROMPT', "代码中的 `SYSREM_PROMPT` 是笔误，上面定义的变量是 `SYSTEM_PROMPT`，照抄会报 `NameError`。"],
  ["ch07-rag", "embedding = ZhipuEmbedding()", "这段代码导入的是 `OpenAIEmbedding`，没有定义 `ZhipuEmbedding`。运行时请改成 `embedding = OpenAIEmbedding()`。"],
];
for (const [page, needle, note] of NOTES) {
  const file = `${OUT}/${page}.md`;
  const md = readFileSync(file, "utf8");
  const at = md.indexOf(needle);
  if (at < 0) throw new Error(`本站注找不到原文：${page}「${needle}」`);
  // 在代码块里就等到代码块结束，否则等到这一段结束
  const fences = md.slice(0, at).match(/^```/gm)?.length ?? 0;
  const end = fences % 2 ? md.indexOf("\n```", at) + 4 : Math.min(...[md.indexOf("\n\n", at), md.length].filter((n) => n >= 0));
  writeFileSync(file, `${md.slice(0, end)}\n\n> **本站注**：${note}${md.slice(end)}`);
}
console.log(`本站注 ${NOTES.length} 条`);
