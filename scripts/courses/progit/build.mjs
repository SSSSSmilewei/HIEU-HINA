/**
 * 《Pro Git》第二版 → 站内课程包。
 *
 *   git clone https://github.com/progit/progit2     .staging/progit2      # 官方英文版
 *   git clone https://github.com/progit/progit2-zh  .staging/progit2-zh   # 官方中文版
 *   SHARP_FROM=<装了 sharp 的目录> node scripts/courses/progit/build.mjs [--no-images]
 *
 * 正文与插图 © Scott Chacon、Ben Straub 及贡献者，CC BY-NC-SA 3.0。
 * 正文直接用两个官方版本，这里只做 AsciiDoc → Markdown 转换（asciidoc.mjs）。
 * 中文版落后于英文版、且会让读者照做出错的几处，补在 patch.mjs 里。
 */
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { convertImages } from "../lib/images.mjs";
import { writeCourse } from "../lib/pack.mjs";
import { convert, inline } from "./asciidoc.mjs";
import { PATCHES } from "./patch.mjs";

const SRC = { zh: ".staging/progit2-zh", en: ".staging/progit2" };
const OUT = "content/courses/progit";
const HERE = "scripts/courses/progit";
const LEARN = "/courses/progit/learn";
const ONLINE = { zh: "https://git-scm.com/book/zh/v2", en: "https://git-scm.com/book/en/v2" };
mkdirSync(OUT, { recursive: true });

// [单元, 标题, 章文件, 目录, [[页 id, 节文件, 选学?]]]
const CHAPTERS = [
  ["ch1", "第 1 章：起步", "ch01-getting-started", "01-introduction", [["about-version-control", "about-version-control"], ["history", "history", true], ["what-is-git", "what-is-git"], ["command-line", "command-line"], ["installing", "installing"], ["first-time-setup", "first-time-setup"], ["help", "help"]]],
  ["ch2", "第 2 章：Git 基础", "ch02-git-basics-chapter", "02-git-basics", [["getting-a-repository", "getting-a-repository"], ["recording-changes", "recording-changes"], ["viewing-history", "viewing-history"], ["undoing", "undoing"], ["remotes", "remotes"], ["tagging", "tagging"], ["aliases", "aliases", true]]],
  ["ch3", "第 3 章：Git 分支", "ch03-git-branching", "03-git-branching", [["branches-in-a-nutshell", "nutshell"], ["branching-and-merging", "basic-branching-and-merging"], ["branch-management", "branch-management"], ["workflows", "workflows"], ["remote-branches", "remote-branches"], ["rebasing", "rebasing"]]],
  ["ch4", "第 4 章：服务器上的 Git（选学）", "ch04-git-on-the-server", "04-git-server", [["server-protocols", "protocols", true], ["git-on-a-server", "git-on-a-server", true], ["ssh-key", "generating-ssh-key", true], ["setting-up-server", "setting-up-server", true], ["git-daemon", "git-daemon", true], ["smart-http", "smart-http", true], ["gitweb", "gitweb", true], ["gitlab", "gitlab", true], ["hosted", "hosted", true]]],
  ["ch5", "第 5 章：分布式 Git", "ch05-distributed-git", "05-distributed-git", [["distributed-workflows", "distributed-workflows"], ["contributing", "contributing"], ["maintaining", "maintaining", true]]],
  ["ch6", "第 6 章：GitHub", "ch06-github", "06-github", [["github-account", "1-setting-up-account"], ["github-contributing", "2-contributing"], ["github-maintaining", "3-maintaining", true], ["github-organization", "4-managing-organization", true], ["github-scripting", "5-scripting", true]]],
  ["ch7", "第 7 章：Git 工具", "ch07-git-tools", "07-git-tools", [["revision-selection", "revision-selection"], ["interactive-staging", "interactive-staging"], ["stashing-cleaning", "stashing-cleaning"], ["signing", "signing", true], ["searching", "searching"], ["rewriting-history", "rewriting-history"], ["reset", "reset"], ["advanced-merging", "advanced-merging"], ["rerere", "rerere", true], ["debugging", "debugging"], ["submodules", "submodules", true], ["bundling", "bundling", true], ["replace", "replace", true], ["credentials", "credentials", true]]],
  ["ch8", "第 8 章：自定义 Git（选学）", "ch08-customizing-git", "08-customizing-git", [["git-config", "config", true], ["git-attributes", "attributes", true], ["git-hooks", "hooks", true], ["policy-example", "policy", true]]],
  ["ch10", "第 10 章：Git 内部原理", "ch10-git-internals", "10-git-internals", [["plumbing-porcelain", "plumbing-porcelain"], ["git-objects", "objects"], ["git-references", "refs"], ["packfiles", "packfiles"], ["refspec", "refspec", true], ["transfer-protocols", "transfer-protocols", true], ["maintenance-recovery", "maintenance"], ["environment-variables", "environment", true]]],
];
// 没收进来的章节，交叉引用指到官网
const OUTSIDE = [
  [/^(ch09|_git_svn|_git_as_|_migrating|_bzr|_fast_import|_git_fast_import|_p4|_git_p4)/, "/Git-and-Other-Systems-Git-as-a-Client"],
  [/^(A-|_graphical|_git_in_)/, "/Appendix-A%3A-Git-in-Other-Environments-Graphical-Interfaces"],
  [/^(B-|_embedding)/, "/Appendix-B%3A-Embedding-Git-in-your-Applications-Command-line-Git"],
];
// GitHub 一章里只是旧界面长相、正文也不指着它讲的截图
const DROP = new Set("signup account-settings ssh-keys your-profile avatar-crop 2fa-1 forkbutton blink-04-email markdown-06-emoji-complete newrepo newrepoform reposettingslink collaborators maint-03-email-resp maint-04-target maint-05-mentions maint-06-unsubscribe maint-07-notifications maint-10-default-branch maint-11-transfer neworg orgs-03-audit scripting-04-webhook-debug scripting-05-access-token".split(" "));

const WORDS = {
  zh: { NOTE: "注意", TIP: "提示", WARNING: "警告", IMPORTANT: "重要", CAUTION: "当心", fig: "图", tab: "表" },
  en: { NOTE: "Note", TIP: "Tip", WARNING: "Warning", IMPORTANT: "Important", CAUTION: "Caution", fig: "Figure", tab: "Table" },
};
const SOURCE = {
  zh: "> 本页出自《Pro Git》第二版（Scott Chacon、Ben Straub 著），采用 CC BY-NC-SA 3.0 协议。中文为 progit2-zh 项目志愿者翻译的官方中文版（人工翻译），海纳协会只做了排版转换和少量补译。原书的部分输出和界面可能与你安装的版本略有不同。",
  en: "> From *Pro Git*, 2nd Edition, by Scott Chacon and Ben Straub, licensed under CC BY-NC-SA 3.0. Converted to Markdown by the Hina Association; some command output may differ from your Git version.",
};
const PAGE_NOTE = {
  "github-account": {
    zh: "> **提示**\n>\n> GitHub 的网页界面改版很快，本章的按钮位置和截图可能与现在看到的不同，以页面上的实际文字和 GitHub 官方文档为准。另外，GitHub 从 2021 年起不再接受用账号密码做 Git 操作：HTTPS 方式要用个人访问令牌（Personal Access Token），或者改用 SSH 密钥。",
    en: "> **Tip**\n>\n> GitHub changes its web interface often, so buttons and screenshots in this chapter may look different today. Also note that since 2021 GitHub no longer accepts account passwords for Git operations: use a personal access token over HTTPS, or an SSH key.",
  },
  "github-scripting": {
    zh: "> **提示**\n>\n> 本页讲到的 “Services” 功能已经被 GitHub 下线，用账号密码调用 API 的方式也已停用。现在请用 Webhooks 和访问令牌。",
    en: "> **Tip**\n>\n> The “Services” feature described here has since been removed from GitHub, and password authentication for the API is gone. Use webhooks and access tokens instead.",
  },
};

const problems = [];
const titledFigs = new Map();
const images = new Map();
const digest = (p) => createHash("sha1").update(readFileSync(p)).digest("hex");

function read(lang, path) {
  let text = readFileSync(join(SRC[lang], path), "utf8").replace(/^\uFEFF/, "").replace(/\r\n?/g, "\n");
  return text.replace(/^include::([^\[]+)\[\]\s*$/gm, (_, inc) => read(lang, join(dirname(path), inc)).replace(/\n+$/, ""));
}

/** 章文件拆成：开头的引言、结尾的小结 */
function chapterParts(lang, file) {
  const lines = readFileSync(`${SRC[lang]}/${file}.asc`, "utf8").replace(/\r\n?/g, "\n").split("\n");
  const inc = lines.map((l, i) => (l.startsWith("include::") ? i : -1)).filter((i) => i >= 0);
  const head = lines.findIndex((l) => /^== /.test(l));
  const intro = lines.slice(head + 1, inc[0]).join("\n");
  const tail = lines.slice(inc.at(-1) + 1).join("\n");
  return { intro: intro.replace(/^\[\[.*\]\]$/gm, ""), tail };
}

const PAGES = [];
for (const [ch, chTitle, file, dir, sections] of CHAPTERS)
  sections.forEach(([id, name, optional], k) => {
    const parts = {};
    for (const lang of ["zh", "en"]) {
      const c = chapterParts(lang, file);
      let text = read(lang, `book/${dir}/sections/${name}.asc`);
      if (k === 0) text = text.replace(/^(=== .*)$/m, (h) => `${h}\n\n${c.intro}\n`);
      if (k === sections.length - 1) text = `${text}\n\n${c.tail.replace(/^=== /m, "==== ")}`;
      parts[lang] = text;
    }
    PAGES.push({ id, ch, chTitle, chapter: file, optional, parts, base: 3 });
  });
PAGES.push({ id: "commands", ch: "appendix", chapter: "C-git-commands", reference: true, base: 2, parts: { zh: read("zh", "C-git-commands.asc"), en: read("en", "C-git-commands.asc") } });

// 第一遍登记锚点和标题，第二遍写交叉引用
const anchors = new Map(); // 锚点 → { page, n }（n：本页第几个标题，或 fig:/tab: 序号）
const heads = {}; // heads[lang][page] = [标题]
const autoId = (s) => `_${s.toLowerCase().replace(/[`'"“”‘’]/g, "").replace(/[^\p{L}\p{N}_\s.-]/gu, "").replace(/[\s.-]+/g, "_").replace(/_+$/, "")}`;

function render(page, lang, final) {
  const list = [];
  ((heads[lang] ??= {})[page.id] = list);
  const count = { fig: 0, tab: 0 };
  // 中文版的插图大多没有图题：凡英文版有图题的，中文版照样编号，正文里的“图 N”才有着落
  if (lang === "en") titledFigs.set(page.id, new Set());
  const w = WORDS[lang];
  const note = (names, value) => {
    if (!final) for (const a of names) if (!anchors.has(a) || lang === "en") anchors.set(a, value);
  };
  const ctx = {
    lang,
    words: w,
    problem: (s) => problems.push(`${page.id}.${lang}: ${s}`),
    heading(level, md, raw, names) {
      const depth = Math.max(1, level - page.base + 1);
      const n = list.push(md) - 1;
      note([...names, ...(lang === "en" ? [autoId(raw.replace(/\(\(\(.*?\)\)\)/g, ""))] : [])], { page: page.id, n });
      return `${"#".repeat(Math.min(depth, 6))} ${md}`;
    },
    image(path, caption, titled, names, fmt) {
      const name = path.split("/").pop().replace(/\.\w+$/, "");
      const text = fmt(caption);
      if (lang === "en" && titled) titledFigs.get(page.id).add(name);
      const has = titled || (lang === "zh" && titledFigs.get(page.id)?.has(name));
      const num = has ? ++count.fig : 0;
      note(names, { page: page.id, fig: num, caption: text });
      if (DROP.has(name)) return "";
      const src = join(SRC[lang], path);
      if (!existsSync(src)) return ctx.problem(`缺图 ${path}`), "";
      const file = `${name.toLowerCase().replace(/[^a-z0-9]+/g, "-")}.webp`;
      const differs = lang === "en" && existsSync(join(SRC.zh, path)) && digest(src) !== digest(join(SRC.zh, path));
      const rel = `img/${differs ? "en/" : ""}${file}`;
      images.set(`${OUT}/${rel}`, { src, dst: `${OUT}/${rel}` });
      return `![${text.replace(/[\[\]*`\\]/g, "")}](/learn/progit/${rel})${num ? `\n\n*${w.fig} ${num}${titled ? `${lang === "zh" ? "：" : ": "}${text.replace(/\*/g, "")}` : ""}*` : ""}`;
    },
    table(md, names) {
      note(names, { page: page.id, tab: ++count.tab });
      return md;
    },
    xref(ref, text) {
      const [file, hash] = ref.includes("#") ? ref.split("#") : [null, ref];
      const key = hash || file;
      if (!final) return "x";
      let hit = anchors.get(key);
      if (!hit) {
        const first = PAGES.find((p) => p.chapter === key);
        if (first) hit = { page: first.id, chapter: true };
      }
      if (hit) {
        const chapter = PAGES.find((p) => p.id === hit.page);
        let label = text;
        if (!label) {
          if (hit.fig !== undefined) label = hit.page === page.id && hit.fig ? `${w.fig} ${hit.fig}` : `“${heads[lang][hit.page]?.[0] ?? ""}”${lang === "zh" ? "中的插图" : " figure"}`;
          else if (hit.tab) label = hit.page === page.id ? `${w.tab} ${hit.tab}` : `“${heads[lang][hit.page][0]}”${lang === "zh" ? "中的表格" : " table"}`;
          else if (hit.chapter) label = lang === "zh" ? chapter.chTitle.replace(/（.*）$/, "") : `Chapter ${chapter.ch.slice(2)}`;
          else label = `“${heads[lang][hit.page]?.[hit.n] ?? heads[lang][hit.page]?.[0]}”`;
        }
        return `[${label}](${LEARN}/${hit.page})`;
      }
      const out = OUTSIDE.find(([re]) => re.test(file ?? key) || re.test(key));
      if (!out) ctx.problem(`找不到引用 ${ref}`);
      return `[${text || (lang === "zh" ? "原书相应章节（官网）" : "the corresponding section of the book")}](${ONLINE[lang]}${out ? out[1] : ""})`;
    },
  };
  return convert(page.parts[lang], ctx);
}

for (const final of [false, true]) {
  if (final) images.clear();
  for (const lang of ["en", "zh"]) for (const p of PAGES) (p.md ??= {})[lang] = render(p, lang, final);
}

const used = new Set();
for (const p of PAGES)
  for (const lang of ["zh", "en"]) {
    let md = p.md[lang];
    if (p.id === "commands") md = md.replace(/^# .*$/m, lang === "zh" ? "# Git 常用命令速查" : "# Git Commands");
    for (const [k, [page, lng, find, replace]] of PATCHES.entries())
      if (page === p.id && lng === lang) {
        if (!(find instanceof RegExp ? find.test(md) : md.includes(find))) problems.push(`补丁 ${k} 对不上：${p.id}`);
        else {
          md = md.replace(find, () => replace).replace(/\n{3,}(?=[^\n])/g, "\n\n").trimEnd();
          used.add(k);
        }
      }
    const note = PAGE_NOTE[p.id]?.[lang];
    md = md.replace(/^(# .*)$/m, (h) => `${h}\n\n${SOURCE[lang]}${note ? `\n\n${note}` : ""}`);
    if (!md.startsWith("# ")) problems.push(`${p.id}.${lang} 不是以一级标题开头`);
    writeFileSync(`${OUT}/${p.id}${lang === "en" ? ".en" : ""}.md`, `${md}\n`);
  }

const titles = Object.fromEntries(PAGES.map((p) => [p.id, heads.zh[p.id][0].replace(/[`*]/g, "")]));
titles.commands = "Git 常用命令速查";
const modules = [
  { id: "start", title: "开始之前", items: [{ id: "guide", kind: "reading", title: "学习指南：怎样走完这门课" }] },
  ...CHAPTERS.map(([ch, title]) => ({
    id: ch,
    title,
    items: PAGES.filter((p) => p.ch === ch).map((p) => ({ id: p.id, kind: "lecture", title: titles[p.id], periods: ["recording-changes", "branching-and-merging", "rebasing", "contributing", "github-contributing", "rewriting-history", "reset", "advanced-merging", "submodules"].includes(p.id) ? 2 : 1, optional: p.optional || undefined })),
  })),
  { id: "appendix", title: "附录：参考阅读", items: [{ id: "commands", kind: "reading", title: titles.commands, optional: true }] },
  ...(existsSync(`${OUT}/exam-final.md`) ? [{ id: "final", title: "结课考核", items: [{ id: "exam-final", kind: "exam", title: "结课限时考核", periods: 2 }] }] : []),
];

writeCourse(
  OUT,
  {
    slug: "progit",
    title: "Pro Git：版本控制从入门到精通",
    titleEn: "Pro Git",
    category: "编程入门",
    provider: "开源社区",
    instructors: ["Scott Chacon", "Ben Straub"],
    language: "Git 命令行",
    prerequisites: "会用电脑的文件和文件夹即可；不要求会编程",
    difficulty: 2,
    hours: "约 30 小时（主线）",
    summary: "Git 官方教材《Pro Git》第二版：提交、分支、合并、远程仓库、协作流程和内部原理。学完能用 Git 仓库交作业、和同学合作。",
    tags: ["Git", "版本控制", "GitHub", "零基础"],
    license: "正文与插图 © Scott Chacon、Ben Straub 及贡献者，CC BY-NC-SA 3.0；中文为 progit2-zh 项目志愿者翻译的官方中文版（人工翻译）。站内排版转换、少量补译、学习指南与自编练手题 海纳协会，按同一协议共享",
    intro: {
      community:
        "《Pro Git》是 Git 官网推荐的教材，由 Scott Chacon 和 Ben Straub 编写，全书免费、开源。它从「版本控制是什么」讲起，一直讲到 Git 在磁盘上到底存了什么。\n\n**适合谁**\n\n- 要用 Git 仓库交作业的同学：读第 1、2 章和第 3 章前半部分就能上手；\n- 要和别人合作写代码的同学：接着读分支、第 5 章和第 6 章；\n- 想弄明白 `reset`、`rebase` 到底做了什么的同学：读第 7 章和第 10 章。\n\n服务器搭建和自定义 Git 两章设为选学。",
      communitySource: { kind: "repo", label: "progit/progit2", url: "https://github.com/progit/progit2" },
    },
    links: [
      { kind: "textbook", label: "在线阅读（官网中文版）", url: ONLINE.zh },
      { kind: "website", label: "Git 官方网站", url: "https://git-scm.com" },
      { kind: "repo", label: "英文版源码 progit/progit2", url: "https://github.com/progit/progit2" },
      { kind: "repo", label: "中文版源码 progit/progit2-zh", url: "https://github.com/progit/progit2-zh" },
    ],
  },
  modules,
  `${HERE}/practice`,
);
console.log(`页 ${PAGES.length}；补丁 ${used.size}/${PATCHES.length}；问题 ${problems.length}`);
for (const p of [...new Set(problems)]) console.log("  ", p);
if (!process.argv.includes("--no-images")) await convertImages([...images.values()]);
else console.log(`图 ${images.size}`);
