/**
 * 《Rust 程序设计语言》→ 站内课程包（slug: rust-book）。
 *
 * 上游：英文 https://github.com/rust-lang/book（MIT 或 Apache-2.0）
 *       中文 https://github.com/KaiserY/trpl-zh-cn（Rust 中文社区译本，MIT）
 *
 *   git clone --depth 1 https://github.com/rust-lang/book .staging/rust-lang_book
 *   git clone --depth 1 https://github.com/KaiserY/trpl-zh-cn .staging/KaiserY_trpl-zh-cn
 *   npm i --no-save sharp
 *   node scripts/courses/rust-book/build.mjs [--no-images]
 *
 * 换掉的 mdBook 写法：
 *   {{#include}} / {{#rustdoc_include}} → 展开成代码（去掉 ANCHOR 行和 rustdoc 的 # 隐藏行）
 *   <Listing>                          → 「示例 x-y：说明（文件名：…）」加代码块
 *   ferris 图标                        → 代码块第一行的注释
 *   引用式链接、站内 .html 链接        → 行内链接、站内地址
 * 中文代码优先用中文仓库的 listings（注释是中文）；代码与英文版不一致时用英文版。
 * 中文版缺的内容在 patch.json 里补（按原文片段替换），重跑不会丢。
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join, posix } from "node:path";
import { convertImages } from "../lib/images.mjs";
import { writeCourse } from "../lib/pack.mjs";

const EN = ".staging/rust-lang_book";
const ZH = ".staging/KaiserY_trpl-zh-cn";
const HERE = "scripts/courses/rust-book";
const OUT = "content/courses/rust-book";
const OFFICIAL = "https://doc.rust-lang.org/book/";
mkdirSync(OUT, { recursive: true });

/** [单元 id, 单元标题, 选学, [[页 id, 原文件名]]]；太短的章首页并进该章第一节 */
const CHAPTERS = [
  ["ch01", "第 1 章：入门指南", false, [["ch01-installation", "ch01-00-getting-started+ch01-01-installation"], ["ch01-hello-world", "ch01-02-hello-world"], ["ch01-hello-cargo", "ch01-03-hello-cargo"]]],
  ["ch02", "第 2 章：猜数字游戏", false, [["ch02-guessing-game", "ch02-00-guessing-game-tutorial"]]],
  ["ch03", "第 3 章：常见编程概念", false, [["ch03-variables", "ch03-00-common-programming-concepts+ch03-01-variables-and-mutability"], ["ch03-data-types", "ch03-02-data-types"], ["ch03-functions", "ch03-03-how-functions-work+ch03-04-comments"], ["ch03-control-flow", "ch03-05-control-flow"]]],
  ["ch04", "第 4 章：所有权", false, [["ch04-ownership", "ch04-00-understanding-ownership+ch04-01-what-is-ownership"], ["ch04-borrowing", "ch04-02-references-and-borrowing"], ["ch04-slices", "ch04-03-slices"]]],
  ["ch05", "第 5 章：结构体", false, [["ch05-structs", "ch05-00-structs+ch05-01-defining-structs"], ["ch05-example", "ch05-02-example-structs"], ["ch05-methods", "ch05-03-method-syntax"]]],
  ["ch06", "第 6 章：枚举与模式匹配", false, [["ch06-enums", "ch06-00-enums+ch06-01-defining-an-enum"], ["ch06-match", "ch06-02-match"], ["ch06-if-let", "ch06-03-if-let"]]],
  ["ch07", "第 7 章：包、crate 与模块", false, [["ch07-packages", "ch07-00-managing-growing-projects-with-packages-crates-and-modules+ch07-01-packages-and-crates"], ["ch07-modules", "ch07-02-defining-modules-to-control-scope-and-privacy"], ["ch07-paths", "ch07-03-paths-for-referring-to-an-item-in-the-module-tree"], ["ch07-use", "ch07-04-bringing-paths-into-scope-with-the-use-keyword"], ["ch07-files", "ch07-05-separating-modules-into-different-files"]]],
  ["ch08", "第 8 章：常见集合", false, [["ch08-vectors", "ch08-00-common-collections+ch08-01-vectors"], ["ch08-strings", "ch08-02-strings"], ["ch08-hash-maps", "ch08-03-hash-maps"]]],
  ["ch09", "第 9 章：错误处理", false, [["ch09-panic", "ch09-00-error-handling+ch09-01-unrecoverable-errors-with-panic"], ["ch09-result", "ch09-02-recoverable-errors-with-result"], ["ch09-when-to-panic", "ch09-03-to-panic-or-not-to-panic"]]],
  ["ch10", "第 10 章：泛型、trait 与生命周期", false, [["ch10-generics", "ch10-00-generics"], ["ch10-generic-types", "ch10-01-syntax"], ["ch10-traits", "ch10-02-traits"], ["ch10-lifetimes", "ch10-03-lifetime-syntax"]]],
  ["ch11", "第 11 章：自动化测试", false, [["ch11-writing-tests", "ch11-00-testing+ch11-01-writing-tests"], ["ch11-running-tests", "ch11-02-running-tests"], ["ch11-organization", "ch11-03-test-organization"]]],
  ["ch12", "第 12 章：项目：命令行程序", false, [["ch12-arguments", "ch12-00-an-io-project+ch12-01-accepting-command-line-arguments"], ["ch12-reading-file", "ch12-02-reading-a-file"], ["ch12-refactoring", "ch12-03-improving-error-handling-and-modularity"], ["ch12-tdd", "ch12-04-testing-the-librarys-functionality"], ["ch12-env", "ch12-05-working-with-environment-variables"], ["ch12-stderr", "ch12-06-writing-to-stderr-instead-of-stdout"]]],
  ["ch13", "第 13 章：闭包与迭代器", false, [["ch13-closures", "ch13-00-functional-features+ch13-01-closures"], ["ch13-iterators", "ch13-02-iterators"], ["ch13-io-project", "ch13-03-improving-our-io-project"], ["ch13-performance", "ch13-04-performance"]]],
  ["ch14", "第 14 章：Cargo 与 Crates.io", false, [["ch14-profiles", "ch14-00-more-about-cargo+ch14-01-release-profiles"], ["ch14-publishing", "ch14-02-publishing-to-crates-io"], ["ch14-workspaces", "ch14-03-cargo-workspaces"], ["ch14-install", "ch14-04-installing-binaries+ch14-05-extending-cargo"]]],
  ["ch15", "第 15 章：智能指针", false, [["ch15-box", "ch15-00-smart-pointers+ch15-01-box"], ["ch15-deref", "ch15-02-deref"], ["ch15-drop", "ch15-03-drop"], ["ch15-rc", "ch15-04-rc"], ["ch15-refcell", "ch15-05-interior-mutability"], ["ch15-cycles", "ch15-06-reference-cycles"]]],
  ["ch16", "第 16 章：无畏并发", false, [["ch16-threads", "ch16-00-concurrency+ch16-01-threads"], ["ch16-messages", "ch16-02-message-passing"], ["ch16-shared-state", "ch16-03-shared-state"], ["ch16-send-sync", "ch16-04-extensible-concurrency-sync-and-send"]]],
  ["ch17", "第 17 章：异步编程（选学）", true, [["ch17-overview", "ch17-00-async-await"], ["ch17-futures", "ch17-01-futures-and-syntax"], ["ch17-concurrency", "ch17-02-concurrency-with-async~ch17-03-more-futures"], ["ch17-streams", "ch17-04-streams"], ["ch17-traits", "ch17-05-traits-for-async"], ["ch17-threads", "ch17-06-futures-tasks-threads"]]],
  ["ch18", "第 18 章：面向对象特性（选学）", true, [["ch18-oo", "ch18-00-oop+ch18-01-what-is-oo"], ["ch18-trait-objects", "ch18-02-trait-objects"], ["ch18-patterns", "ch18-03-oo-design-patterns"]]],
  ["ch19", "第 19 章：模式与匹配（选学）", true, [["ch19-places", "ch19-00-patterns+ch19-01-all-the-places-for-patterns"], ["ch19-refutability", "ch19-02-refutability"], ["ch19-syntax", "ch19-03-pattern-syntax"]]],
  ["ch20", "第 20 章：高级特性（选学）", true, [["ch20-unsafe", "ch20-00-advanced-features+ch20-01-unsafe-rust"], ["ch20-traits", "ch20-02-advanced-traits"], ["ch20-types", "ch20-03-advanced-types"], ["ch20-functions", "ch20-04-advanced-functions-and-closures"], ["ch20-macros", "ch20-05-macros"]]],
  ["ch21", "第 21 章：项目：多线程 Web 服务器（选学）", true, [["ch21-single-threaded", "ch21-00-final-project-a-web-server+ch21-01-single-threaded"], ["ch21-multithreaded", "ch21-02-multithreaded"], ["ch21-shutdown", "ch21-03-graceful-shutdown-and-cleanup"]]],
  ["appendix", "附录（查阅用）", true, [["appendix-keywords", "appendix-01-keywords"], ["appendix-operators", "appendix-02-operators"], ["appendix-traits", "appendix-03-derivable-traits"]]],
];
const INTRO = ["intro", "ch00-00-introduction"];

const pageOf = new Map();
for (const [id, files] of [INTRO, ...CHAPTERS.flatMap((c) => c[3])]) for (const f of files.split(/[+~]/)) pageOf.set(f, id);

const problems = [];
const T = {
  zh: { listing: (n) => `示例 ${n}`, file: "文件名", colon: "：", paren: (s) => `（${s}）`, marker: "代码首行注释" },
  en: { listing: (n) => `Listing ${n}`, file: "Filename", colon: ": ", paren: (s) => ` (${s})`, marker: "First-line comment" },
};
/** 原书用螃蟹图标标记的代码，改成代码第一行的注释 */
const MARK = {
  does_not_compile: "// 无法通过编译（does not compile）",
  panics: "// 运行时会 panic（this code panics）",
  not_desired_behavior: "// 结果不符合预期（not the desired behavior）",
};

const stripComments = (s) => s.replace(/\/\/.*$/gm, "").replace(/^\s*#.*$/gm, "").replace(/\s+/g, "");
function listingText(rel, lang) {
  const en = join(EN, "listings", rel);
  const zh = join(ZH, "listings", rel);
  const e = existsSync(en) ? readFileSync(en, "utf8") : null;
  if (e === null) return null;
  if (lang === "zh" && existsSync(zh)) {
    const z = readFileSync(zh, "utf8");
    // 行数也要一样，按行号引用才对得上
    if (stripComments(z) === stripComments(e) && z.split("\n").length === e.split("\n").length) return z;
  }
  return e;
}

function include(spec, lang, page) {
  const [path, ...sel] = spec.split(":");
  let text = listingText(path.replace(/^\.\.\/listings\//, ""), lang);
  if (text === null) return problems.push(`${page}：找不到 ${path}`), "";
  let lines = text.replace(/\r/g, "").replace(/\n$/, "").split("\n");
  if (sel.length && /^\d*$/.test(sel[0])) {
    const from = Number(sel[0] || 1);
    const to = sel.length === 1 ? from : Number(sel[1] || lines.length);
    lines = lines.slice(from - 1, to);
  } else if (sel.length) {
    const a = lines.findIndex((l) => new RegExp(`ANCHOR:\\s*${sel[0]}\\s*$`).test(l));
    const b = lines.findIndex((l) => new RegExp(`ANCHOR_END:\\s*${sel[0]}\\s*$`).test(l));
    if (a < 0) problems.push(`${page}：${path} 没有锚点 ${sel[0]}`);
    else lines = lines.slice(a + 1, b < 0 ? undefined : b);
  }
  return lines.filter((l) => !/ANCHOR(_END)?:/.test(l)).join("\n");
}

function url(target, page) {
  if (/^(https?:|mailto:)/.test(target)) return target;
  if (target.startsWith("#")) return null;
  const [path] = target.split("#");
  const name = posix.basename(path).replace(/\.(html|md)$/, "");
  if (!path.startsWith("..") && !path.startsWith("std/")) {
    if (pageOf.has(name)) return `/courses/rust-book/learn/${pageOf.get(name)}`;
    if (/^(ch\d|appendix|title-page|foreword)/.test(name)) return OFFICIAL + target.replace(/\.md(?=#|$)/, ".html");
  }
  if (path.startsWith("../") || path.startsWith("std/")) return `https://doc.rust-lang.org/${target.replace(/^(\.\.\/)+/, "")}`;
  problems.push(`${page}：不认识的链接 ${target}`);
  return null;
}

/** 只在代码块之外做替换 */
const outside = (md, fn) =>
  md.split(/(^[> \t]*```[^\n]*\n[\s\S]*?^[> \t]*```[ \t]*$)/m).map((part, i) => (i % 2 ? part : fn(part))).join("");

function fences(md, lang) {
  return md.replace(/^([> \t]*)(```+)([^\n`]*)\n([\s\S]*?)^[> \t]*\2[ \t]*$/gm, (_, pre, fence, info, body) => {
    const [name, ...flags] = info.trim().split(",").map((s) => s.trim());
    const quote = pre.includes(">");
    let lines = body.replace(/\n$/, "").split("\n").map((l) => (quote ? l.replace(/^\s*> ?/, "") : l.startsWith(pre) ? l.slice(pre.length) : l));
    if (name === "rust") lines = lines.filter((l) => !/^\s*#( .*)?$/.test(l)).map((l) => l.replace(/^(\s*)##/, "$1#"));
    while (lines.length && !lines[0].trim()) lines.shift();
    while (lines.length && !lines.at(-1).trim()) lines.pop();
    const mark = flags.find((f) => MARK[f]);
    // 两种语言用同一句注释，对照模式里代码块才不会显示两遍
    if (mark) lines.unshift(MARK[mark]);
    if (!lines.length) problems.push("空代码块");
    return [`${fence}${name || "text"}`, ...lines, fence].map((l) => `${pre}${l}`.replace(/[ \t]+$/, "")).join("\n");
  });
}

const attrs = (s) => Object.fromEntries([...s.matchAll(/([\w-]+)="([^"]*)"/g)].map((m) => [m[1], m[2].replace(/\s+/g, " ").trim()]));
const oneLine = (s) => s.replace(/\s*\n\s*(?=[\u3400-\u9fff\u3000-\u303f\uff00-\uffef])/g, "").replace(/\s*\n\s*/g, " ").trim();

const images = new Map();
function image(tag, lang) {
  const a = attrs(tag);
  const ferris = /ferris\/(\w+)\.svg/.exec(a.src ?? "")?.[1];
  if (ferris) return `\`${MARK[ferris]}\``;
  const m = /^img\/(.+)\.(svg|png|jpe?g)$/.exec(a.src ?? "");
  if (!m) return problems.push(`图片地址看不懂 ${tag.slice(0, 80)}`), "";
  const dst = `${OUT}/img/${m[1]}.webp`;
  images.set(dst, { src: `${EN}/src/${a.src}`, dst });
  return `![${(a.alt ?? "").replace(/[[\]]/g, "")}](/learn/rust-book/img/${m[1]}.webp)`;
}

function convert(file, lang, page) {
  const root = lang === "zh" ? ZH : EN;
  let md = readFileSync(`${root}/src/${file}.md`, "utf8").replace(/\r/g, "");
  md = md.replace(/^\[ch[^\]\n]*\.md\]\(https:\/\/github[^)]*\)[ \t]*$/gm, "").replace(/<!--[\s\S]*?-->/g, "");
  md = md.replace(/^([> \t]*)\{\{#(?:include|rustdoc_include) +([^\s}]+) *\}\}[ \t]*$/gm, (_, pre, spec) =>
    include(spec, lang, page).split("\n").map((l) => pre + l).join("\n"),
  );
  if (md.includes("{{#")) problems.push(`${page}：还有没展开的 {{#`);

  md = md.replace(/<Listing\b((?:[^>"]|"[^"]*")*)>/g, (_, s) => {
    const a = attrs(s);
    const name = a["file-name"] ? `${T[lang].file}${T[lang].colon}${a["file-name"]}` : "";
    const caption = (a.caption ?? "").replace(/<\/?code>/g, "`").replace(/<\/?em>/g, "*");
    if (a.number) return `\n**${T[lang].listing(a.number)}**${caption ? T[lang].colon + caption : ""}${name ? T[lang].paren(name) : ""}\n`;
    return `\n${caption}${caption && name ? T[lang].paren(name) : name}\n`;
  });
  md = md.replace(/<\/Listing>/g, "");
  md = fences(md, lang);

  // 引用式链接换成行内链接（定义行删掉）
  const defs = new Map();
  md = outside(md, (s) => s.replace(/^[ \t]{0,3}\[([^\]\n^]+)\]:[ \t]*\n?[ \t]*(\S+)[^\n]*$/gm, (_, k, v) => (defs.set(k.toLowerCase().replace(/\s+/g, " "), v.replace(/^<|>$/g, "")), "")));
  const link = (text, target) => {
    const u = url(target, page);
    return u ? `[${text}](${u})` : text;
  };
  const shift = !/^#{1} /m.test(md.replace(/```[\s\S]*?```/g, ""));
  md = outside(md, (s) => {
    s = s.replace(/<img\b(?:[^>"]|"[^"]*")*>/g, (t) => image(t, lang));
    s = s.replace(/<span class="caption">([\s\S]*?)<\/span>|<figcaption>([\s\S]*?)<\/figcaption>/g, (_, a, b) => `\n**${oneLine((a ?? b).replace(/<\/?code>/g, "`"))}**\n`);
    s = s.replace(/<span class="filename">([\s\S]*?)<\/span>/g, (_, t) => oneLine(t));
    s = s.replace(/<\/?(figure|a|span)\b[^>]*>/g, "");
    s = s.replace(/(?<!!)\[((?:`[^`]*`|[^[\]`]|\[[^\]]*\])+)\](?:\[([^\]]*)\]|\(([^)\s]+)\))?/g, (m, text, label, inline) => {
      if (inline) return link(text, inline);
      const key = (label || text).toLowerCase().replace(/\s+/g, " ");
      return defs.has(key) ? link(text, defs.get(key)) : m;
    });
    // 除章首页外，原书页标题是二级，整体提一级
    return shift ? s.replace(/^##(#*) /gm, "#$1 ") : s;
  });
  md = md.replace(/^(\| *)Ferris( *\|)/m, `$1${T[lang].marker}$2`);
  return md.replace(/\n{3,}/g, "\n\n").trim();
}

const header = {
  zh: "> 来源：《Rust 程序设计语言》（The Rust Programming Language），作者 Steve Klabnik、Carol Nichols、Chris Krycho 及 Rust 社区，原书按 MIT 或 Apache-2.0 授权；中文版译者 Rust 中文社区（KaiserY/trpl-zh-cn），MIT 许可。海纳协会做了排版转换，少数段落按英文新版补译。",
  en: "> Source: *The Rust Programming Language* by Steve Klabnik, Carol Nichols, Chris Krycho and the Rust community, MIT or Apache-2.0. Reformatted by HINA.",
};

const patches = existsSync(`${HERE}/patch.json`) ? JSON.parse(readFileSync(`${HERE}/patch.json`, "utf8")) : [];
const titles = {};
for (const [page, files] of [INTRO, ...CHAPTERS.flatMap((c) => c[3])]) {
  for (const lang of ["zh", "en"]) {
    // ~ 表示后一个文件是前一节的续篇（上游缺页标题），标题不降级
    const parts = files.split(/[+~]/).map((f) => convert(f, lang, `${page}.${lang}`));
    // 章首页并进第一节、注释并进函数、扩展命令并进安装工具
    const intro = /^ch\d\d-00-/.test(files) && files.includes("+");
    const main = parts[intro ? 1 : 0];
    const title = /^# (.*)$/m.exec(main)[1].trim();
    let body = main.replace(/^# .*\n*/, "");
    if (intro) body = `${parts[0].replace(/^# .*\n*/, "")}\n\n${body}`;
    else for (const extra of parts.slice(1)) body += `\n\n${files.includes("~") ? extra : outside(extra, (s) => s.replace(/^(#+) /gm, "#$1 "))}`;
    // 页内只留一个一级标题（原书章末的「总结」与页标题同级）
    body = outside(body, (s) => s.replace(/^# /gm, "## "));
    let text = `# ${title}\n\n${header[lang]}\n\n${body}\n`;
    if (lang === "zh")
      for (const p of patches.filter((x) => x.page === page)) {
        if (!text.includes(p.find)) problems.push(`${page}：补丁对不上 ${p.find.slice(0, 40)}`);
        else text = text.replace(p.find, () => p.replace);
      }
    titles[page] ??= {};
    titles[page][lang] = title.replace(/`/g, "");
    writeFileSync(`${OUT}/${page}${lang === "en" ? ".en" : ""}.md`, text);
  }
}
console.log(`页 ${Object.keys(titles).length}；问题 ${problems.length}`);
for (const p of [...new Set(problems)]) console.log("  ", p);

const PERIODS2 = new Set(["ch02-guessing-game", "ch03-data-types", "ch03-control-flow", "ch04-ownership", "ch04-borrowing", "ch09-result", "ch10-lifetimes", "ch10-traits", "ch11-writing-tests", "ch12-refactoring", "ch21-single-threaded", "ch21-multithreaded"]);
const item = (id, kind, optional, title = titles[id].zh) => ({ id, kind, title, periods: PERIODS2.has(id) ? 2 : 1, optional: optional || undefined });
const extra = existsSync(`${OUT}/exam-final.md`) ? [{ id: "final", title: "结课考核", items: [{ id: "exam-final", kind: "exam", title: "结课限时考核", periods: 2 }] }] : [];
writeCourse(
  OUT,
  {
    slug: "rust-book",
    title: "Rust 程序设计语言",
    titleEn: "The Rust Programming Language",
    category: "编程入门",
    provider: "Rust 社区",
    instructors: ["Steve Klabnik", "Carol Nichols", "Chris Krycho"],
    language: "Rust",
    prerequisites: "学过 C 语言或任意一门编程语言的基本语法（变量、循环、函数、数组）",
    difficulty: 3,
    hours: "约 50 小时",
    summary: "Rust 官方入门教材的中英对照版：从安装讲到所有权、借用、trait、生命周期、并发和两个小项目。适合学过 C、想弄清内存安全的同学。",
    tags: ["系统编程", "内存安全", "官方教材"],
    license: "英文原书 © Rust 项目贡献者，MIT 或 Apache-2.0；中文翻译 © Rust 中文社区，MIT；练手题与考核 海纳协会编写，按 MIT 共享",
    intro: {
      community:
        "《The Rust Programming Language》是 Rust 官方维护的入门书，社区里常简称 The Book；中文版《Rust 程序设计语言》由 Rust 中文社区翻译。\n\n它的主线是 Rust 最特别的地方：不用垃圾回收、也不靠手动 `free`，而是让编译器按**所有权**和**借用**规则检查内存使用。\n\n**适合谁**\n\n- 学过 C 语言，吃过野指针、重复释放、数组越界苦头的同学；\n- 想做系统软件、命令行工具、服务器程序的同学。\n\n站内收第 1–21 章和三个查阅附录，中英可对照。代码不能在网页里运行，请在自己电脑上用 cargo 练。",
      communitySource: { kind: "repo", label: "rust-lang/book", url: "https://github.com/rust-lang/book" },
    },
    links: [
      { kind: "website", label: "官方在线版（英文）", url: OFFICIAL },
      { kind: "repo", label: "中文版仓库 KaiserY/trpl-zh-cn", url: "https://github.com/KaiserY/trpl-zh-cn" },
      { kind: "repo", label: "配套小练习 rustlings", url: "https://github.com/rust-lang/rustlings" },
    ],
  },
  [
    { id: "start", title: "开始之前", items: [{ id: "guide", kind: "reading", title: "学习指南：怎样走完这门课" }, item("intro", "reading", false)] },
    ...CHAPTERS.map(([id, title, optional, pages]) => ({
      id,
      title,
      items: pages.map(([p]) => item(p, id === "appendix" ? "reading" : id === "ch21" ? "project" : "lecture", optional)),
    })),
    ...extra,
  ],
  `${HERE}/practice`,
);
if (!process.argv.includes("--no-images")) await convertImages([...images.values()]);
