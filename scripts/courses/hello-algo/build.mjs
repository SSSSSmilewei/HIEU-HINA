/**
 * 《Hello 算法》→ 站内课程包。原书中英文都是官方版本，这里只做格式转换，不翻译。
 *
 *   git clone --depth 1 https://github.com/krahets/hello-algo .staging/hello-algo
 *   npm i --no-save sharp
 *   node scripts/courses/hello-algo/build.mjs [--no-images]
 *
 * 换掉的 MkDocs 专用写法：
 *   ```src / ```snippet   → 真正的代码。C 直接展开（协会 C 语言先行），Python 放在折叠块里
 *   === "<1>" 分步图      → 依次排开
 *   !!! / ??? 提示块      → 引用块 / 折叠块（参考答案默认收起）
 *   ??? pythontutor       → 去掉（那是外部网站的可视化）
 * 配图转成 WebP 放站内，英文页用英文图（img/en/，同名）。
 */
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { convertImages } from "../lib/images.mjs";
import { writeCourse } from "../lib/pack.mjs";

const SRC = ".staging/hello-algo";
const OUT = "content/courses/hello-algo";
const SITE = { zh: "https://www.hello-algo.com", en: "https://www.hello-algo.com/en" };
mkdirSync(OUT, { recursive: true });

// 目录顺序照原书；括号里是这一章放哪些节（文件名），小结和练习自动接在后面
const CHAPTERS = [
  ["preface", "第 0 章：前言", ["about_the_book", "suggestions"], { noExtras: true }],
  ["introduction", "第 1 章：初识算法", ["algorithms_are_everywhere", "what_is_dsa"]],
  ["computational_complexity", "第 2 章：复杂度分析", ["performance_evaluation", "iteration_and_recursion", "time_complexity", "space_complexity"]],
  ["data_structure", "第 3 章：数据结构", ["classification_of_data_structure", "basic_data_types", "number_encoding", "character_encoding"]],
  ["array_and_linkedlist", "第 4 章：数组与链表", ["array", "linked_list", "list", "ram_and_cache"]],
  ["stack_and_queue", "第 5 章：栈与队列", ["stack", "queue", "deque"]],
  ["hashing", "第 6 章：哈希表", ["hash_map", "hash_collision", "hash_algorithm"]],
  ["tree", "第 7 章：树", ["binary_tree", "binary_tree_traversal", "array_representation_of_tree", "binary_search_tree", "avl_tree"]],
  ["heap", "第 8 章：堆", ["heap", "build_heap", "top_k"]],
  ["graph", "第 9 章：图", ["graph", "graph_operations", "graph_traversal"]],
  ["searching", "第 10 章：搜索", ["binary_search", "binary_search_insertion", "binary_search_edge", "replace_linear_by_hashing", "searching_algorithm_revisited"]],
  ["sorting", "第 11 章：排序", ["sorting_algorithm", "selection_sort", "bubble_sort", "insertion_sort", "quick_sort", "merge_sort", "heap_sort", "bucket_sort", "counting_sort", "radix_sort"]],
  ["divide_and_conquer", "第 12 章：分治", ["divide_and_conquer", "binary_search_recur", "build_binary_tree_problem", "hanota_problem"]],
  ["backtracking", "第 13 章：回溯", ["backtracking_algorithm", "permutations_problem", "subset_sum_problem", "n_queens_problem"]],
  ["dynamic_programming", "第 14 章：动态规划", ["intro_to_dynamic_programming", "dp_problem_features", "dp_solution_pipeline", "knapsack_problem", "unbounded_knapsack_problem", "edit_distance_problem"]],
  ["greedy", "第 15 章：贪心", ["greedy_algorithm", "fractional_knapsack_problem", "max_capacity_problem", "max_product_cutting_problem"]],
  ["appendix", "附录", ["installation", "terminology"], { noExtras: true }],
];
const pageId = (ch, f) => (f === "summary" || f === "exercises" ? `${ch}-${f}` : f === "graph" || f === "heap" || f === "divide_and_conquer" ? `${ch}-intro` : f).replaceAll("_", "-");
const pageOf = new Map();
for (const [ch, , files] of CHAPTERS) for (const f of [...files, "summary", "exercises"]) pageOf.set(`chapter_${ch}/${f}.md`, pageId(ch, f));

const problems = [];
const camel = (s) => s.replace(/_([a-z0-9])/g, (_, c) => c.toUpperCase());
const pascal = (s) => camel(`_${s}`);

/** 从 C 源文件里取函数（带它上面的注释）；func 为空取整个文件的正文 */
function cCode(text, funcs) {
  const body = text.replace(/^\/\*\*[\s\S]*?\*\/\s*/, "").replace(/\n*\/\* (?:Driver Code|测试代码)[\s\S]*$/i, "").replace(/\nint main\([\s\S]*$/, "");
  if (!funcs.length) return body.replace(/^#include "[^"]*"\n+/gm, "").replace(/^#include <[^>]*>\n+/gm, "").trim();
  return funcs
    .map((fn) => {
      for (const name of [camel(fn), fn, `${camel(fn)}Item`, ...(fn === "__init__" ? ["newMaxHeap"] : [])]) {
        const re = new RegExp(`(?:^/\\*(?:(?!\\*/)[\\s\\S])*\\*/\\n|^//.*\\n)*^[A-Za-z_][\\w \\t*]*[ *]${name}\\([^;{]*\\)\\s*\\{[\\s\\S]*?^\\}`, "mi"); // 函数名大小写不统一（dfs / DFS），不区分大小写
        const m = re.exec(body);
        if (m) return m[0];
      }
      return null;
    })
    .reduce((a, b) => (a === null || b === null ? null : a ? `${a}\n\n${b}` : b), "");
}

function dedent(s) {
  const lines = s.replace(/\s+$/, "").split("\n");
  const pad = Math.min(...lines.filter((l) => l.trim()).map((l) => /^ */.exec(l)[0].length));
  return lines.map((l) => l.slice(pad)).join("\n");
}

function pyCode(text, cls, funcs) {
  let body = text.replace(/^""?"[\s\S]*?"""\s*/, "").replace(/\n*(?:"""Driver Code"""\s*)?if __name__ == "__main__":[\s\S]*$/, "").replace(/\n*"""Driver Code"""\s*$/, "");
  if (cls) {
    const m = [cls, `${cls}s`].map((c) => new RegExp(`^class ${pascal(c)}\\b[\\s\\S]*?(?=^\\S|$(?![\\s\\S]))`, "m").exec(body)).find(Boolean);
    if (m) body = m[0];
    else if (!funcs.length) return null;
  }
  if (!funcs.length) return body.replace(/^(?:import|from|sys\.path).*\n+/gm, "").trim();
  return funcs
    .map((fn) => {
      const m = new RegExp(`^( *)def ${fn}\\b[\\s\\S]*?(?=^\\1\\S(?!.*\\) ->.*:$)|^(?!\\1)\\S|^ {0,4}(?:def|class|@) ?|$(?![\\s\\S]))`, "m").exec(body);
      if (!m) return null;
      // 多行参数的 ) 会被当成下一段的开头，按缩进重新切一次
      const start = m.index;
      const lines = body.slice(start).split("\n");
      const ind = m[1].length;
      let end = 1;
      while (end < lines.length && (!lines[end].trim() || /^ */.exec(lines[end])[0].length > ind || /^ *\)/.test(lines[end]))) end++;
      return dedent(lines.slice(0, end).join("\n"));
    })
    .reduce((a, b) => (a === null || b === null ? null : a ? `${a}\n\n${b}` : b), "");
}

/**
 * 目标函数用到的同文件辅助函数（回溯题的 backtrack、快排的 swap……）一起取出来，按文件里的先后排；
 * 本页别处已经单独展示过的不重复。取代码的办法由 take 给出。
 */
function withHelpers(text, funcs, shown, defs, take) {
  if (!funcs.length) return take(funcs);
  const names = [...new Set([...text.matchAll(defs)].map((m) => m[1]))];
  const same = (a, b) => a.replaceAll("_", "").toLowerCase() === b.replaceAll("_", "").toLowerCase();
  const picked = new Set(names.filter((n) => funcs.some((f) => same(n, f) || same(n, `${f}Item`))));
  for (const n of picked) {
    const code = take([n]) ?? "";
    for (const h of names)
      if (!picked.has(h) && h !== "main" && !shown.some((f) => same(f, h) || same(`${f}Item`, h)) && new RegExp(`(?<!new )\\b${h}\\(`).test(code)) picked.add(h);
  }
  return picked.size > funcs.length ? take(names.filter((n) => picked.has(n))) : take(funcs);
}
const C_DEFS = /^[A-Za-z_][\w \t*]*[ *](\w+)\([^;{]*\)\s*\{/gm;
const PY_DEFS = /^ *def (\w+)\b/gm;

const codeRoot = { zh: `${SRC}/codes`, en: `${SRC}/en/codes` };

function codeBlocks(c, py, name) {
  const out = [];
  if (c) out.push(`\`\`\`c\n${c}\n\`\`\``);
  if (py) out.push(c ? `<details><summary>Python</summary>\n\n\`\`\`python\n${py}\n\`\`\`\n\n</details>` : `\`\`\`python\n${py}\n\`\`\``);
  if (!out.length) problems.push(`取不到代码：${name}`);
  return out.join("\n\n");
}

function convert(ch, file, lang) {
  const base = lang === "zh" ? `${SRC}/docs` : `${SRC}/en/docs`;
  let md = readFileSync(`${base}/chapter_${ch}/${file}.md`, "utf8").replace(/\r/g, "");
  const images = [];
  const shown = [...md.matchAll(/\[func\]\{([^}]+)\}/g)].flatMap((m) => m[1].split(",").map((x) => x.trim()));

  const src = (ref) => {
    const m = /\[file\]\{([^}]*)\}-\[class\]\{([^}]*)\}-\[func\]\{([^}]*)\}/.exec(ref);
    const [, f, cls, fn] = m;
    const funcs = fn ? fn.split(",").map((s) => s.trim()) : [];
    const find = (l, ext) => {
      for (const d of [`chapter_${ch}`, ...readdirSync(`${codeRoot[lang]}/${l}`).filter((x) => x.startsWith("chapter_"))]) {
        const p = `${codeRoot[lang]}/${l}/${d}/${f}.${ext}`;
        if (existsSync(p)) return readFileSync(p, "utf8");
      }
    };
    const c = find("c", "c");
    const py = find("python", "py");
    const cc = c && withHelpers(c, funcs, shown, C_DEFS, (x) => cCode(c, x));
    const pp = py && withHelpers(pyCode(py, cls, []) ?? py, funcs, shown, PY_DEFS, (x) => pyCode(py, cls, x));
    if (c && !cc) problems.push(`C 里找不到 ${f}.${cls}.${fn}（${lang}）`);
    if (py && !pp) problems.push(`Python 里找不到 ${f}.${cls}.${fn}（${lang}）`);
    return codeBlocks(cc, pp, ref);
  };
  const snippet = (id) => {
    const p = `${codeRoot[lang]}/snippets/chapter_${ch}/${file}.md`;
    const text = existsSync(p) ? readFileSync(p, "utf8") : "";
    const at = text.indexOf(`[snippet]{${id}}`);
    if (at < 0) return problems.push(`没有片段 ${ch}/${file} ${id}（${lang}）`), "";
    const part = text.slice(at).split("<!-- [snippet]")[0];
    const get = (l) => new RegExp(`^\`\`\`${l}(?![\\w+#])[^\\n]*\\n([\\s\\S]*?)\\n\`\`\``, "m").exec(part)?.[1];
    const c = get("c") ?? null;
    return codeBlocks(c?.trim() ? c : null, get("python"), id);
  };

  md = md
    .replace(/^```src\n([\s\S]*?)\n```$/gm, (_, r) => r.trim().split("\n").map(src).join("\n\n"))
    .replace(/^```snippet\n([\s\S]*?)\n```$/gm, (_, r) => r.trim().split("\n").map((x) => snippet(x.trim())).join("\n\n"))
    .replace(/<!--(?!\s*video)[\s\S]*?-->\n*/g, "")
    .replace(/\{ \.[^}]*\}|\{ class=[^}]*\}/g, "")
    .replace(/&nbsp;/g, " ");

  // 缩进块：!!! / ??? / ===
  const lines = md.split("\n");
  const out = [];
  for (let i = 0; i < lines.length; i++) {
    const m = /^(!!!|\?\?\?\+?|===) ?(\w*) ?(?:"(.*)")?\s*$/.exec(lines[i]);
    if (!m) {
      out.push(lines[i]);
      continue;
    }
    const body = [];
    while (i + 1 < lines.length && (!lines[i + 1].trim() || /^ {4}/.test(lines[i + 1]))) body.push(lines[++i].slice(4));
    const text = body.join("\n").trim();
    const [, mark, kind, title] = m;
    if (kind === "pythontutor") continue;
    if (mark === "===") out.push(/^<\d+>$/.test(title ?? "") ? `${text}\n` : `**${title}**\n\n${text}\n`);
    else if (mark.startsWith("???")) out.push(`<details><summary>${title}</summary>\n\n${text}\n\n</details>\n`);
    else {
      const names = lang === "zh" ? { tip: "提示", note: "说明", abstract: "", quote: "", question: "想一想", success: "" } : { tip: "Tip", note: "Note", abstract: "", quote: "", question: "Question", success: "" };
      const head = title ?? names[kind] ?? "";
      out.push(`${head ? `> **${head}**\n>\n` : ""}${text.split("\n").map((l) => (l.trim() ? `> ${l}` : ">")).join("\n")}\n`);
    }
  }
  md = out.join("\n");

  md = md
    .replace(/<p align="center"> *(?:表|Table) *<id> *(.*?) *<\/p>/g, (_, t) => (lang === "zh" ? `**表：${t.trim()}**` : `**Table: ${t.trim()}**`))
    .replace(/!\[([^\]]*)\]\(([^)\s]+)\)/g, (m, alt, u) => {
      if (/^https?:/.test(u)) return m;
      const from = join(`${base}/chapter_${ch}`, u);
      if (!existsSync(from)) return problems.push(`缺图 ${from}`), "";
      const name = u.split("/").pop().replace(/\.\w+$/, ".webp").toLowerCase().replaceAll("_", "-");
      const rel = `${u.startsWith("../assets") ? "" : `${ch.replaceAll("_", "-")}-`}${name}`;
      images.push({ src: from, dst: `${OUT}/img/${lang === "en" ? "en/" : ""}${rel}` });
      return `![${alt}](/learn/hello-algo/img/${lang === "en" ? "en/" : ""}${rel})`;
    })
    .replace(/\]\((?!https?:|\/|#)([^)\s]+?)\.md(#[^)]*)?\)/g, (m, p, hash) => {
      const key = join(`chapter_${ch}`, `${p}.md`);
      const id = pageOf.get(key);
      if (id) return `](/courses/hello-algo/learn/${id})`;
      const dir = /^chapter_(\w+)\/index\.md$/.exec(key);
      const c = dir && CHAPTERS.find((x) => x[0] === dir[1]);
      return c ? `](/courses/hello-algo/learn/${pageId(c[0], c[2][0])})` : `](${SITE[lang]}/${key.replace(/(?:index)?\.md$/, "")}${hash ?? ""})`;
    })
    .replace(/\n{3,}/g, "\n\n")
    .trim();
  return { md, images };
}

const header = {
  zh: "> 来源：《Hello 算法》，作者 靳宇栋（krahets）及开源社区，中文版原文，许可协议 CC BY-NC-SA 4.0（署名—非商业性使用—相同方式共享）。海纳协会只做了排版转换：代码保留 C 与 Python，图片转存站内。",
  en: "> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.",
};

// 中文原文在题解链接后有「说明」，官方英文版没有；英文页补上对应译文，对照模式才能逐段配对
const EN_NOTES = {
  "kth-largest-element-in-an-array": "> **Note:** The linked solution explains quick sort and quickselect and does not use a heap. For this exercise, follow Section 8.3 of the text and use a min-heap whose size does not exceed k.",
  "powx-n": "> **Note:** The linked solution uses iterative bit manipulation, which differs from the recursive divide-and-conquer method this exercise requires. Follow the hint for this problem and write the recursive version.",
  "permutations": "> **Note:** The linked solution swaps array elements so that chosen elements are moved to the front of the array one by one; this exercise uses a boolean array to record whether each element has been chosen. Both methods prevent the same element from being chosen twice.",
  "climbing-stairs": "> **Note:** The linked solution explains the one-dimensional dp state and transition, but its code uses rolling variables to save space. This exercise requires you to implement the one-dimensional dp table first; rolling variables are only an optional optimization."
};
const addEnNotes = (md) => md.replace(/^\[LeetCode\]\(https:\/\/leetcode\.com\/problems\/([a-z0-9-]+)\/\).*$/gm, (line, slug) => (EN_NOTES[slug] ? `${line}\n\n${EN_NOTES[slug]}` : line));

const allImages = [];
const titles = {};
for (const [ch, , files, opt] of CHAPTERS) {
  const list = [...files, ...(opt?.noExtras ? [] : ["summary", "exercises"])].filter((f) => existsSync(`${SRC}/docs/chapter_${ch}/${f}.md`));
  for (const f of list) {
    const id = pageId(ch, f);
    for (const lang of ["zh", "en"]) {
      const { md, images } = convert(ch, f, lang);
      let body = lang === "en" && f === "exercises" ? addEnNotes(md) : md;
      if (f === files[0] && !opt?.noExtras) {
        // 每章的封面图和引言放在第一节的开头
        const cover = convert(ch, "index", lang);
        images.push(...cover.images);
        body = body.replace(/^(# .*)\n/, (_, h) => `${h}\n\n${cover.md.replace(/^# .*\n+/, "")}\n`);
      }
      allImages.push(...images);
      const h1 = /^# (.*)$/m.exec(body)[1].trim();
      titles[id] ??= {};
      titles[id][lang] = h1;
      writeFileSync(`${OUT}/${id}${lang === "en" ? ".en" : ""}.md`, `${body.replace(/^(# .*)\n/, `$1\n\n${header[lang]}\n`)}\n`);
    }
  }
}
console.log(`页 ${Object.keys(titles).length}；问题 ${problems.length}`);
for (const p of [...new Set(problems)]) console.log("  ", p);

// 选学：原书标了 * 的节，和前言、附录
const OPTIONAL = new Set(["number-encoding", "character-encoding", "ram-and-cache", "about-the-book", "terminology", "hash-algorithm", "n-queens-problem", "edit-distance-problem"]);
const extra = existsSync(`${OUT}/exam-final.md`) ? [{ id: "final", title: "结课考核", items: [{ id: "exam-final", kind: "exam", title: "结课限时考核", periods: 2 }] }] : [];
writeCourse(
  OUT,
  {
    slug: "hello-algo",
    title: "Hello 算法：动画图解的数据结构与算法入门",
    titleEn: "Hello Algo",
    category: "数据结构与算法",
    provider: "开源社区",
    instructors: ["靳宇栋（krahets）"],
    language: "C、Python",
    prerequisites: "学过一门编程语言的基本语法（C 语言的变量、循环、函数、数组、指针即可）",
    difficulty: 2,
    hours: "约 60 小时",
    summary: "开源的中文算法入门书：重要概念都配图解，每个算法都有能跑的代码。零基础可读，也适合考研 408 数据结构打底。",
    tags: ["零基础", "C 语言", "考研 408"],
    license: "正文、插图与代码 © 靳宇栋（krahets）及贡献者，CC BY-NC-SA 4.0；站内排版转换与自编练手题 海纳协会，按同一协议共享",
    intro: {
      community:
        "《Hello 算法》是一本开源、免费的数据结构与算法入门书，由靳宇栋（krahets）和社区贡献者一起维护，中文版是原文，另有官方英文版。\n\n它和其他算法教材最大的不同是**先看图、再看代码**：几百张分步图解把指针怎么移动、树怎么旋转、递归怎么展开画给你看，读完马上能对着一段可以运行的代码验证。\n\n**适合谁**\n\n- 刚学完 C 语言，准备学数据结构的大一、大二同学；\n- 准备考研 408，想先建立直觉再啃教材的同学；\n- 学过算法但忘得差不多了，想快速捡起来的人。\n\n站内版本保留 C 和 Python 两种代码，C 直接展开，Python 点开就能看；每一章末尾有原书的练习和参考答案。",
      communitySource: { kind: "repo", label: "krahets/hello-algo", url: "https://github.com/krahets/hello-algo" },
    },
    links: [
      { kind: "website", label: "在线阅读（官方网站，含 14 种语言的代码）", url: SITE.zh },
      { kind: "repo", label: "源码仓库 krahets/hello-algo", url: "https://github.com/krahets/hello-algo" },
      { kind: "textbook", label: "PDF 与 EPUB 下载（官方 Releases）", url: "https://github.com/krahets/hello-algo/releases" },
    ],
  },
  [
    { id: "start", title: "开始之前", items: [{ id: "guide", kind: "reading", title: "学习指南：怎样走完这门课" }] },
    ...CHAPTERS.map(([ch, title, files, opt]) => ({
      id: ch.replaceAll("_", "-"),
      title,
      items: [...files, ...(opt?.noExtras ? [] : ["summary", "exercises"])].filter((f) => titles[pageId(ch, f)]).map((f) => {
        const id = pageId(ch, f);
        const t = titles[id].zh.replace(/ *\*$/, "");
        const name = title.replace(/^第 \d+ 章：/, "");
        return {
          id,
          kind: f === "exercises" ? "assignment" : f === "summary" || opt?.noExtras ? "reading" : "lecture",
          title: f === "summary" ? `${name}：小结与答疑` : f === "exercises" ? `${name}：课后练习` : t,
          periods: ["time_complexity", "avl_tree", "binary_search_tree", "quick_sort", "knapsack_problem", "unbounded_knapsack_problem", "exercises"].includes(f) ? 2 : 1,
          optional: OPTIONAL.has(id) || undefined,
        };
      }),
    })),
    ...extra,
  ],
  "scripts/courses/hello-algo/practice",
);
if (!process.argv.includes("--no-images")) await convertImages([...new Map(allImages.map((x) => [x.dst, x])).values()]);
