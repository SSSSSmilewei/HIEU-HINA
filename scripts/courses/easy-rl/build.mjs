/**
 * Datawhale《Easy RL：强化学习教程》（蘑菇书）→ 站内课程包（只收中文原著，不翻译，单语言）。
 *
 * 上游：https://github.com/datawhalechina/easy-rl （CC BY-NC-SA 4.0）
 *
 *   git clone --depth 1 https://github.com/datawhalechina/easy-rl .staging/datawhalechina_easy-rl
 *   npm i --no-save sharp   # 或设 SHARP_FROM
 *   node scripts/courses/easy-rl/build.mjs [--no-images]
 *
 * 转换内容：居中的 <div><img> 和图注 → Markdown 图片和加粗图注；独立公式前后留空行，行内公式去掉 $ 内侧空格；
 * <S,A,P,R> 这类会被当成 HTML 标签的写法改成公式；按二级标题（过长时按三级标题）分页；
 * 「关键词、习题、面试题」做成每章末尾一页，参考答案放进折叠块；去掉参考文献。
 * 第 9 章原文插图链到外站图床，按图序换用仓库 docs/img/ch9 里的对应文件（见 CH9）；漫画画面不收。
 * 不收第 14–16 章（论文解读推广、外链清单、博客文章，不属于纸质版正文）。
 * 本站订正见 FIXES（正文里以「本站订正」标明）。手写文件（guide.md、exam-final.md、practice/）不会被覆盖。
 */
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { convertImages } from "../lib/images.mjs";
import { writeCourse } from "../lib/pack.mjs";

const SRC = ".staging/datawhalechina_easy-rl/docs";
const OUT = "content/courses/easy-rl";
const REPO = "https://github.com/datawhalechina/easy-rl";
const SITE = "https://datawhalechina.github.io/easy-rl/";
mkdirSync(OUT, { recursive: true });

const PARTS = ["第一部分：基础与表格型方法", "第二部分：策略梯度与深度 Q 网络", "第三部分：进阶专题"];
// [章号, 单元名, 所在部分, [[页 id, 标题, 从哪个节号开始（第一页含章首导语）]]]
const CHAPTERS = [
  [1, "强化学习基础", 0, [["overview", "强化学习概述", "1.1"], ["sequential", "序列决策与动作空间", "1.2"], ["agent", "智能体的组成部分和类型", "1.4"], ["explore", "学习与规划、探索和利用", "1.5"], ["gym", "强化学习实验与 Gym", "1.7"]]],
  [2, "马尔可夫决策过程", 0, [["markov", "马尔可夫过程", "2.1"], ["mrp", "马尔可夫奖励过程与贝尔曼方程", "2.2"], ["mdp", "马尔可夫决策过程与价值函数", "2.3"], ["evaluation", "策略评估、预测与控制", "2.3.6"], ["iteration", "策略迭代与价值迭代", "2.3.11"]]],
  [3, "表格型方法", 0, [["q-table", "有模型、免模型与 Q 表格", "3.1"], ["prediction", "免模型预测：蒙特卡洛与时序差分", "3.3"], ["control", "免模型控制：Sarsa 与 Q 学习", "3.4"]]],
  [4, "策略梯度", 1, [["policy-gradient", "策略梯度算法", "4.1"], ["tricks", "实现技巧：基线与分数分配", "4.2"], ["reinforce", "REINFORCE 算法", "4.3"]]],
  [5, "近端策略优化（PPO）", 1, [["importance-sampling", "重要性采样", "5.1"], ["ppo", "PPO-惩罚与 PPO-裁剪", "5.2"]]],
  [6, "深度 Q 网络", 1, [["state-value", "状态价值函数的估计", "6.1"], ["action-value", "动作价值函数与策略改进", "6.2"], ["target-explore", "目标网络与探索", "6.3"], ["replay", "经验回放与深度 Q 网络算法", "6.5"]]],
  [7, "深度 Q 网络进阶技巧", 1, [["double-dueling", "双深度 Q 网络与竞争深度 Q 网络", "7.1"], ["multistep", "优先级回放、多步学习与噪声网络", "7.3"], ["rainbow", "分布式 Q 函数与彩虹", "7.6"]]],
  [8, "针对连续动作的深度 Q 网络", 1, [["continuous", "连续动作的四种方案", "8.1"]]],
  [9, "演员-评论员算法", 1, [["review-pg", "策略梯度与深度 Q 网络回顾", "9.1"], ["a2c", "A2C 与 A3C", "9.3"], ["pathwise", "路径衍生策略梯度", "9.5"]]],
  [10, "稀疏奖励", 2, [["curiosity", "奖励设计与好奇心", "10.1"], ["curriculum", "课程学习与分层强化学习", "10.3"]]],
  [11, "模仿学习", 2, [["cloning", "行为克隆", "11.1"], ["irl", "逆强化学习及其应用", "11.3"]]],
  [12, "深度确定性策略梯度（DDPG）", 2, [["ddpg", "连续动作与 DDPG", "12.1"], ["td3", "双延迟深度确定性策略梯度（TD3）", "12.3"]]],
  [13, "AlphaStar 论文解读", 2, [["design", "环境设计与网络结构", "13.1"], ["training", "学习算法与实验结果", "13.4"]]],
];
const OPTIONAL = new Set([10, 11, 13]);
const PROJECTS = { 3: ["project1", "项目一：用 Q 学习解决悬崖寻路问题"], 7: ["project2", "项目二：用深度 Q 网络解决 CartPole-v0"], 12: ["project3", "项目三：用基于策略的方法解决 Pendulum-v0"] };
// 第 9 章原文图床链接按出现顺序对应的仓库内文件；null = 不收（漫画画面）
const CH9 = ["9.1", "9.2", "9.3", "9.5", "9.6", null, "9.8", "9.10", "9.11", "9.12", "9.13", "gan_ac"];
// [文件, 原文, 订正后]。原文找不到时构建报错，上游改掉以后把对应行删去
const FIXES = [
  ["chapter3/chapter3_questions&keywords.md", "r_{t+1}+\\gamma Q(s_{t+1},a_{t+1})]\n$$", "r_{t+1}+\\gamma Q(s_{t+1},a_{t+1})-Q(s_t,a_t)]\n$$\n\n（本站订正：原文公式漏了 $-Q(s_t,a_t)$。）"],
  ["chapter2/chapter2_questions&keywords.md", "通常是小于一个阈值 $\\gamma$ 时", "通常是小于一个阈值 $\\epsilon$ 时（本站订正：原文写作 $\\gamma$，与折扣因子混淆）"],
  ["chapter2/chapter2.md", "V_{t+1}(s)=r_{\\pi}(s)+\\gamma P_{\\pi}\\left(s^{\\prime} \\mid s\\right) V_{t}\\left(s^{\\prime}\\right) \\tag{2.19}\n$$", "V_{t+1}(s)=r_{\\pi}(s)+\\gamma \\sum_{s^{\\prime} \\in S} P_{\\pi}\\left(s^{\\prime} \\mid s\\right) V_{t}\\left(s^{\\prime}\\right) \\tag{2.19}\n$$\n\n（本站订正：原文公式漏了对 $s'$ 的求和。）"],
  ["chapter4/chapter4.md", "因为对数概率是一个概率，所以动作 a、b、c 的对数概率的和是 0。", "因为各动作的概率之和是 1，一个动作的概率上升，其他动作的概率就会下降。（本站订正：原文写作「对数概率的和是 0」。）"],
  ["chapter13/chapter13.md", "Q(s_{s+1},a_{t+1})", "Q(s_{t+1},a_{t+1})"],
  ["chapter3/chapter3_questions&keywords.md", "Sarsa算法是Q学习算法的改进（这句话可参考论文 “On-Line Q-Learning Using Connectionist Systems”的摘要部分），详细描述如下。", "Sarsa 与 Q学习是两种并列的时序差分控制方法，区别如下。（本站订正：原文称 Sarsa 是 Q学习的改进，这一说法原书勘误已从正文删去。）"],
  ["chapter3/chapter3_questions&keywords.md", "Sarsa算法可以算是Q学习算法的改进，其更新公式为", "Sarsa算法的更新公式为"],
];

const header = (where) =>
  `> 来源：《Easy RL：强化学习教程》（蘑菇书，中文原著），作者 王琦、杨毅远、江季，[Datawhale 开源项目](${REPO})，许可协议 CC BY-NC-SA 4.0（署名—非商业性使用—相同方式共享）。本页对应${where}；海纳协会做了分页和排版转换，图片转存站内，省略了参考文献。`;

const images = new Map(); // 站内名 → 上游路径
const problems = [];
const read = (rel) => {
  let md = readFileSync(join(SRC, rel), "utf8").replace(/\r/g, "").replace(/^\uFEFF/, "");
  for (const [f, from, to] of FIXES)
    if (f === rel) {
      if (!md.includes(from)) throw new Error(`订正找不到原文：${rel} ${from}`);
      md = md.replace(from, () => to);
    }
  return md;
};

function imageRef(dir, url) {
  const from = join(SRC, dir, url);
  if (!existsSync(from)) return problems.push(`缺图 ${from}`), url;
  const parts = from.split("/");
  const name = `${parts.at(-2) === "assets" ? parts.at(-3) : parts.at(-2)}-${parts.at(-1).replace(/\.\w+$/, "")}`
    .replace(/^chapter/, "ch").toLowerCase().replace(/[^a-z0-9]+/g, "-") + ".webp";
  if (images.has(name) && images.get(name) !== from) problems.push(`图片重名 ${name}`);
  images.set(name, from);
  return `/learn/easy-rl/img/${name}`;
}

/** 按「代码块 / 其他」切开，代码块原样保留 */
function mapText(md, fn) {
  const out = [];
  let text = [], code = null, fence = "";
  const flush = () => text.length && (out.push(fn(text.join("\n"))), (text = []));
  for (const line of md.split("\n")) {
    const m = /^\s*(`{3,}|~{3,})(.*)$/.exec(line);
    if (code) {
      code.push(line);
      if (m && m[1][0] === fence[0] && m[1].length >= fence.length && !m[2].trim()) out.push(code.join("\n")), (code = null);
    } else if (m) {
      flush();
      fence = m[1];
      code = [line.replace(/(`{3,})\s*(\S*)\s*$/, (_, f, l) => f + (l.replace(/^py$/, "python") || "text"))];
    } else text.push(line);
  }
  if (code) throw new Error("代码块没有闭合");
  flush();
  return out.join("\n");
}

/** 引用块里紧跟着的行（懒惰续行）补上 >，让里面的独立公式留在引用块内 */
function quotes(t) {
  const out = [];
  let inQuote = false, inMath = false;
  for (const line of t.split("\n")) {
    if (line.startsWith(">")) inQuote = true;
    else if (!line.trim() && !inMath) inQuote = false;
    if (inQuote && (line.match(/\$\$/g)?.length ?? 0) % 2) inMath = !inMath;
    out.push(inQuote && !line.startsWith(">") ? `> ${line}` : line);
  }
  return out.join("\n");
}

/** 公式：独立公式单独成段；行内公式去掉 $ 内侧空格 */
function math(t, where) {
  const inline = (s) =>
    s.split("\n").map((line) => {
      const parts = line.split(/(?<!\\)\$/);
      if (parts.length === 1) return line;
      if (parts.length % 2 === 0) return problems.push(`${where} $ 不成对：${line.slice(0, 80)}`), line;
      let res = parts[0];
      for (let i = 1; i < parts.length; i += 2) {
        const f = parts[i].trim().replace(/\\ $/, "");
        res += f ? `$${f}$` : "";
        res += (/^\d/.test(parts[i + 1]) ? " " : "") + parts[i + 1];
      }
      return res;
    }).join("\n");
  const pieces = t.split("$$");
  if (pieces.length % 2 === 0) throw new Error(`${where}：$$ 不成对`);
  let out = "";
  for (let i = 0; i < pieces.length; i++) {
    if (i % 2 === 0) { out += inline(pieces[i]); continue; }
    // 公式前面那一行以 > 开头，说明它在引用块里
    const lineStart = out.lastIndexOf("\n") + 1;
    const quoted = out.slice(lineStart).startsWith(">");
    const q = quoted ? "> " : "";
    const body = pieces[i].split("\n").map((l) => (quoted ? l.replace(/^> ?/, "") : l).replace(/\s+$/, "")).filter((l) => l.trim());
    out = out.replace(/[ \t]*(> ?)?$/, "").replace(/\n*$/, "");
    out += `\n${q.trim()}\n${q}$$\n${body.map((l) => q + l).join("\n")}\n${q}$$\n${q.trim()}\n`;
    let rest = pieces[i + 1].replace(/^[ \t]*\n*/, "");
    if (quoted) rest = rest.startsWith(">") ? rest : rest.trim() ? `\n${rest}` : rest;
    pieces[i + 1] = rest;
  }
  return out;
}

const plain = (s) => s.replace(/<[^>]+>/g, "").replace(/\$/g, "").replace(/\s+/g, " ").trim();

function clean(md, dir, where) {
  let cdn = 0;
  return mapText(md, (t) => {
    t = t
      .replace(/<!--[\s\S]*?-->/g, "")
      .replace(/<i>\s*([A-Za-z])\s*<\/i>/g, "$$$1$$")
      .replace(/\$?<S,\s*([^<>$\n]+?)>\$?/g, (_, r) => `$\\langle S,${r}\\rangle$`)
      .replace(/&ensp;|&emsp;|&nbsp;/g, "");
    // 图片
    t = t.replace(/(?:<div[^>]*>\s*)?<img\b[^>]*?src\s*=\s*"([^"]+)"[^>]*>(?:\s*<\/div>)?/g, (_, url) => {
      if (/^https?:/.test(url)) {
        if (!url.includes("bcebos")) return problems.push(`外链图 ${url}`), "";
        const f = CH9[cdn++];
        if (f === undefined) problems.push(`第 9 章外链图数目不对`);
        if (!f) return "\n\n@@DROP@@\n\n";
        url = `../img/ch9/${f}.png`;
      }
      return `\n\n![配图](${imageRef(dir, url)})\n\n`;
    });
    t = t.replace(/!\[([^\]]*)\]\((?!\/learn\/|https?:)([^)\s]+)\)/g, (_, alt, url) => `\n\n![${alt || "配图"}](${imageRef(dir, url)})\n\n`);
    // 图注、表题
    t = t.replace(/^[ \t]*<div[^>]*>([\s\S]*?)<\/div>[ \t]*$/gm, (_, inner) => (inner.trim() ? `\n**${inner.trim()}**\n` : ""));
    t = t.replace(/!\[配图\]\(([^)]+)\)\n+(\*\*(图[^*]*)\*\*)/g, (_, u, c, text) => `![${plain(text).replace(/[[\]]/g, "")}](${u})\n\n${c}`);
    t = t.replace(/@@DROP@@\n+\*\*图 ?9\.6[^*]*\*\*/g, "").replace("如图 9.6 所示，在动漫《火影忍者》中", "在动漫《火影忍者》中");
    if (t.includes("@@DROP@@")) problems.push("漫画图的图注没有匹配上");
    t = t.replace(/^([ \t]*)#{6,}/gm, "$1######");
    t = math(quotes(t), where);
    return t.replace(/[ \t]+$/gm, "").replace(/\n{3,}/g, "\n\n");
  });
}

const tidy = (s) => s.replace(/\n{3,}/g, "\n\n").trim().replace(/(\n+---)+$/g, "").trim();

/** 按节号分页 */
function paginate(md, starts, where) {
  const lines = md.split("\n");
  let fence = false;
  const at = new Map();
  lines.forEach((l, i) => {
    if (/^\s*```/.test(l)) fence = !fence;
    const m = !fence && /^#{2,3}[ \t]+(\d+(?:\.\d+)+)(?!\.?\d)/.exec(l);
    if (m && !at.has(m[1])) at.set(m[1], i);
  });
  const cut = starts.map((s, k) => {
    if (!at.has(s)) throw new Error(`${where}：找不到节 ${s}`);
    return k ? at.get(s) : 0;
  });
  return cut.map((c, k) => tidy(lines.slice(c, cut[k + 1] ?? lines.length).join("\n")));
}

/** 习题、面试题：题干留在外面，原书给的答案折叠起来 */
function answers(md, where) {
  const [keep, ...sections] = md.split(/^(?=## )/m);
  return [keep, ...sections.map((sec) => {
    if (!/^## *(习题|面试题)/.test(sec)) return sec;
    const [head, ...qs] = sec.split(/^(?=[ \t]*\*\*[ \t]*\d+[ \t]*-[ \t]*\d+)/m);
    return head + qs.map((q) => {
      const cut = q.indexOf("\n\n");
      const a = q.slice(cut).trim();
      if (cut < 0 || !a) return problems.push(`${where} 没有答案：${q.slice(0, 40)}`), q;
      return `${q.slice(0, cut).trim()}\n\n<details><summary>参考答案</summary>\n\n${a}\n\n</details>\n\n`;
    }).join("");
  })].join("");
}

for (const f of readdirSync(OUT)) if (/^ch\d\d-.*\.md$/.test(f)) rmSync(join(OUT, f));
const write = (id, title, where, body) => writeFileSync(join(OUT, `${id}.md`), `# ${title}\n\n${header(where)}\n\n${tidy(body)}\n`);
const bytes = (s) => Buffer.byteLength(s);
const pad = (n) => String(n).padStart(2, "0");

const modules = [];
for (const [n, name, part, pages] of CHAPTERS) {
  const dir = `chapter${n}`;
  const opt = OPTIONAL.has(n) || undefined;
  let md = read(`${dir}/chapter${n}.md`).replace(/^\s*# .*\n/, "").replace(/^##\s*参考文献[\s\S]*$/m, "");
  md = clean(md, dir, `ch${n}`);
  const items = [];
  paginate(md, pages.map((p) => p[2]), `第 ${n} 章`).forEach((body, i) => {
    const [slug, title] = pages[i];
    const id = `ch${pad(n)}-${slug}`;
    write(id, title, `原书第 ${n} 章`, body);
    items.push({ id, kind: "lecture", title, periods: bytes(body) > 16000 ? 2 : 1, optional: opt });
  });
  const qfile = `${dir}/chapter${n}_questions&keywords.md`;
  if (existsSync(join(SRC, qfile))) {
    let q = read(qfile).replace(/^\s*# .*\n/, "");
    q = answers(clean(q, dir, `ch${n} 习题`), `ch${n}`);
    const kinds = ["关键词", "习题", "面试题"].filter((k) => new RegExp(`^## *${k}`, "m").test(q));
    const title = `第 ${n} 章${kinds.join("、")}`;
    write(`ch${pad(n)}-review`, title, `原书第 ${n} 章的${kinds.join("、")}（参考答案为原书所给，默认折叠）`, q);
    items.push({ id: `ch${pad(n)}-review`, kind: "reading", title, periods: 1, optional: opt });
  }
  if (PROJECTS[n]) {
    const [file, title] = PROJECTS[n];
    let p = read(`${dir}/${file}.md`).replace(/^\s*# .*\n/, "");
    p = clean(p, dir, file);
    const note = "> **提示**：本页是原书的练习项目说明，代码按旧版 Gym 接口编写，需要在自己的电脑上运行，本站不评测。环境版本见学习指南。";
    write(`ch${pad(n)}-project`, title, `原书第 ${n} 章后的项目说明`, `${note}\n\n${p}`);
    items.push({ id: `ch${pad(n)}-project`, kind: "reading", title, periods: 2, optional: true });
  }
  modules.push({ id: `ch${pad(n)}`, title: `第 ${n} 章：${name}`, group: PARTS[part], items });
}

console.log(`图 ${images.size}；问题 ${problems.length}`);
for (const p of problems) console.log("  ", p);

if (!process.argv.includes("--no-images")) await convertImages([...images].map(([name, src]) => ({ src, dst: `${OUT}/img/${name}` })));

const extra = existsSync(`${OUT}/exam-final.md`) ? [{ id: "final", title: "结课考核", items: [{ id: "exam-final", kind: "exam", title: "结课限时考核", periods: 2 }] }] : [];
writeCourse(
  OUT,
  {
    slug: "easy-rl",
    title: "Easy RL：强化学习教程（蘑菇书）",
    titleEn: "Easy RL",
    category: "人工智能",
    provider: "Datawhale",
    instructors: ["王琦", "杨毅远", "江季"],
    language: "Python",
    prerequisites: "会写 Python；学过概率（期望、条件概率）和导数；了解神经网络的基本概念",
    difficulty: 3,
    hours: "约 60 小时",
    summary: "Datawhale 开源的中文强化学习教程（蘑菇书）：从马尔可夫决策过程、Q 学习与 Sarsa 讲到策略梯度、PPO、深度 Q 网络、演员-评论员算法和 DDPG。",
    tags: ["强化学习", "机器学习", "Python"],
    license: "正文与插图 © Easy RL 作者王琦、杨毅远、江季与 Datawhale 社区，CC BY-NC-SA 4.0（署名—非商业性使用—相同方式共享）；站内排版转换、学习指南、自编练手题与考核 海纳协会，按同一协议共享",
    intro: {
      community:
        "《Easy RL：强化学习教程》是 Datawhale 社区开源的中文强化学习教程，因封面昵称「蘑菇书」而为人熟知，纸质版由人民邮电出版社出版。它以李宏毅老师的深度强化学习课程为主线，并参考周博磊、李科浇等人的公开课整理而成，公式推导写得较细。\n\n**适合谁**\n\n- 会写 Python、学过一点概率和微积分，想系统入门强化学习的同学；\n- 用过深度学习框架，想弄清 Q 学习、策略梯度、PPO 到底在算什么的人。\n\n第 10、11、13 章和三个实践项目在本站设为选学。站内只收中文版。",
      communitySource: { kind: "repo", label: "datawhalechina/easy-rl", url: REPO },
    },
    links: [
      { kind: "website", label: "官方在线阅读", url: SITE },
      { kind: "repo", label: "源码仓库（含配套代码）", url: REPO },
    ],
  },
  [{ id: "start", title: "开始之前", items: [{ id: "guide", kind: "reading", title: "学习指南：怎样走完这门课" }] }, ...modules, ...extra],
  "scripts/courses/easy-rl/practice",
);
