/**
 * 海纳学习平台 · 站内课程一键体检（只读，不改任何文件）
 *
 * 用法（仓库根目录）：
 *   npx -y bun@1.4.4 run .agents/skills/hiana-course-factory/scripts/audit_courses.ts            # 全部站内双语课
 *   npx -y bun@1.4.4 run .agents/skills/hiana-course-factory/scripts/audit_courses.ts --only cs336,njuos
 *   npx -y bun@1.4.4 run .agents/skills/hiana-course-factory/scripts/audit_courses.ts cs336 csapp  # 同 --only
 *   ... --all            连单语课（有站内页面、没有任何 .en.md）一起查
 *   ... --verbose        每门课列出全部问题（默认每类最多 3 条）
 *   ... --json out.json  另存机器可读结果
 *   ... --min-bytes 3000 中文正文字节下限（默认 3000，低于记 WARN）
 *
 * 「站内课」= course.json 里至少一个条目有 pages；默认只查其中至少有一份 <页>.en.md 的双语课。
 *
 * 检查项（ERR 阻断交付，WARN 是标准缺口）：
 *   ① 课程包：CoursePackage.parse；首条目是 guide（WARN）；
 *   ② 页面：每页 .md / .en.md 存在（ERR）；真实 splitMdBlocks + alignBilingualBlocks 单语孤段（ERR）；
 *      非法控制字符 \x08 / <TAB>latex（ERR）；行内 $$...$$ 破坏排版（WARN）；
 *      块类型序列不一致 / 代码公式块不逐字相同 / 正文中出现非首块一级标题 / 英文散文块残留中文 /
 *      页首缺声明引用块 / 中文正文低于字节下限（WARN）；.en.en.md 垃圾副本、无主 .md（WARN）；
 *   ③ 仅外链必学条目：非 optional 且没有 pages、没有浏览器练习、没挂 OJ 作业包、没挂考核（ERR）；
 *   ④ OJ：parseAssignment（带 files/ 递归清单）；course 字段 = slug；item 指向真实条目；
 *      题面/讲解无控制字符或 JSON 双反斜杠 LaTeX（ERR）；同包多道 io 题共用单一 starter 文件（WARN）；
 *      隐藏用例 output 非空 = 答案泄漏（ERR）；隐藏用例 input 非空 output 空 = 半占位（WARN，判题数据缺失时
 *      problems.ts 不会报错而是拿空输出判）；公开用例 output 空 = 期望未回填（ERR）；
 *      本机有 .local/judge-data 时检查每道带隐藏用例的题有判题数据（ERR）；
 *   ⑤ 考核与练手：Exam.parse；course = slug；item 指向 kind=exam 条目；已在 src/worker/examData.ts 注册；
 *      用答案键自答 gradeLocal 必须满分；考核与练手无控制字符/双反斜杠 LaTeX（ERR）；
 *      单选（≥3 选项且 ≥6 题）答案分布须覆盖 ≥3 位置且单位置 ≤45%（WARN）；
 *      tests/exams.test.ts 的 EXAMS.size 与注册数一致（全局）。
 */
import { existsSync, readFileSync, readdirSync, statSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { parsePackage, type Item } from "../../../../src/shared/package";
import { parseAssignment } from "../../../../src/shared/problem";
import { Exam, examTotal, gradeLocal, type ExamAnswer } from "../../../../src/shared/exam";
import { alignBilingualBlocks, splitMdBlocks, type MdBlock } from "../../../../src/client/bilingual";

const ROOT = resolve(import.meta.dir, "../../../..");
const COURSES = join(ROOT, "content/courses");
const ASSIGN = join(ROOT, "content/oj/assignments");
const EXAMS_DIR = join(ROOT, "content/exams");
const JDATA = join(ROOT, ".local/judge-data");

// ---------- 参数 ----------
const argv = process.argv.slice(2);
const only = new Set<string>();
let all = false;
let verbose = false;
let jsonOut = "";
let minBytes = 3000;
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a === "--only") (argv[++i] ?? "").split(",").filter(Boolean).forEach((s) => only.add(s));
  else if (a.startsWith("--only=")) a.slice(7).split(",").filter(Boolean).forEach((s) => only.add(s));
  else if (a === "--all") all = true;
  else if (a === "--verbose" || a === "-v") verbose = true;
  else if (a === "--json") jsonOut = argv[++i] ?? "";
  else if (a === "--min-bytes") minBytes = Number(argv[++i] ?? 3000);
  else if (a === "-h" || a === "--help") {
    console.log("用法：audit_courses.ts [--only a,b | slug ...] [--all] [--verbose] [--json out.json] [--min-bytes N]");
    process.exit(0);
  } else if (!a.startsWith("-")) only.add(a);
  else {
    console.error(`未知参数：${a}`);
    process.exit(2);
  }
}

// ---------- 工具 ----------
type Sev = "ERR" | "WARN";
interface Issue { sev: Sev; cat: string; msg: string }
interface Row {
  slug: string; items: number; pages: number; missZh: number; missEn: number; orphan: number; struct: number;
  short: number; onlyLink: number; packs: number; problems: number; leak: number; exams: number; examOk: number;
  issues: Issue[];
}

function walk(dir: string, base = ""): string[] {
  const out: string[] = [];
  if (!existsSync(dir)) return out;
  for (const d of readdirSync(dir, { withFileTypes: true })) {
    const rel = base ? `${base}/${d.name}` : d.name;
    if (d.isDirectory()) out.push(...walk(join(dir, d.name), rel));
    else out.push(rel);
  }
  return out;
}
const readJson = (p: string) => JSON.parse(readFileSync(p, "utf8"));
const kinds = (bs: MdBlock[]) => bs.map((b) => (b.kind === "heading" ? `h${b.depth}` : b.kind)).join(",");
// 公式块里 \text{…} 标签按约定可以翻译（mit-1801 等），比较时抹掉标签内容；代码块要求 trim 后逐字相同
const verbatim = (bs: MdBlock[]) =>
  bs.filter((b) => b.kind === "code" || b.kind === "math").map((b) => (b.kind === "math" ? b.text.replace(/\\text\{[^{}]*\}/g, "\\text{}") : b.text).trim());
const isComment = (s: string) => /^\s*<!--[\s\S]*-->\s*$/.test(s);
const CJK = /[一-鿿]/;
const short = (s: string, n = 70) => s.replace(/\s+/g, " ").slice(0, n);
const CTRL_RE = /[\x00-\x08\x0b\x0c\x0e-\x1f]/;
const TAB_LATEX_RE = /\t(?:ext|imes|au\b|heta|op\b|o\b)/;
const DBL_LATEX_RE =
  /\\\\(?:frac|alpha|beta|gamma|delta|theta|lambda|sigma|omega|pi|mu|epsilon|text|mathrm|mathbf|mathbb|mathcal|sum|prod|int|sqrt|cdot|times|le|ge|ne|approx|equiv|to|rightarrow|infty|log|sin|cos|exp|partial|nabla|left|right|hat|bar|tilde|vec|operatorname)\b/;
const stripCode = (s: string) => s.replace(/```[\s\S]*?```/g, "").replace(/`[^`\n]+`/g, "");
/** 仅检测与正文文字混在同一行的行内 $$...$$（允许独立行 / > 引用内独立行 / 列表缩进独立行） */
const hasInlineDoubleDollar = (s: string) =>
  stripCode(s)
    .split("\n")
    .some((line) => {
      if (!/\$\$[^$\n]+\$\$/.test(line)) return false;
      const rest = line.replace(/\$\$[^$\n]+\$\$/g, "").replace(/^\s*(?:>\s*)*(?:[-*+]|\d+\.)?\s*/, "").trim();
      return rest.length > 0;
    });
function checkLatexText(s: string): string | null {
  if (CTRL_RE.test(s)) return "含非法控制字符（U+0000–U+001F，可能吞掉了 \\beta 等转义）";
  const prose = stripCode(s);
  if (TAB_LATEX_RE.test(prose)) return "含 <TAB> 吞掉的 LaTeX 命令（如 \\text/\\times/\\to）";
  const m = DBL_LATEX_RE.exec(prose);
  if (m) return `JSON 双反斜杠 LaTeX（${m[0]}，渲染会失败）`;
  return null;
}
function checkMcqBalance(answers: number[], label: string): string | null {
  if (answers.length < 6) return null;
  const counts = new Map<number, number>();
  for (const a of answers) counts.set(a, (counts.get(a) ?? 0) + 1);
  const maxC = Math.max(...counts.values());
  const ratio = maxC / answers.length;
  if (counts.size < 3 || ratio > 0.45) {
    const dist = [...counts].sort((a, b) => a[0] - b[0]).map(([k, v]) => `${String.fromCharCode(65 + k)}:${v}`).join("/");
    return `${label}单选答案位置过于集中（${dist}，最高占比 ${Math.round(ratio * 100)}%，要求 ≥3 位置且 ≤45%）`;
  }
  return null;
}

// ---------- 全局：考核注册表 ----------
const examDataSrc = readFileSync(join(ROOT, "src/worker/examData.ts"), "utf8");
const importVar = new Map<string, string>(); // 文件名 → 变量名
for (const m of examDataSrc.matchAll(/import\s+(\w+)\s+from\s+["'][^"']*content\/exams\/([^"']+\.json)["']/g)) importVar.set(m[2], m[1]);
const allExamsBody = /ALL_EXAMS\s*=\s*\[([\s\S]*?)\]/.exec(examDataSrc)?.[1] ?? "";
const listed = new Set(allExamsBody.split(/[\s,]+/).filter(Boolean));
const registered = new Set([...importVar].filter(([, v]) => listed.has(v)).map(([f]) => f));
const globalIssues: Issue[] = [];
const testSrc = existsSync(join(ROOT, "tests/exams.test.ts")) ? readFileSync(join(ROOT, "tests/exams.test.ts"), "utf8") : "";
const sizeExpect = /EXAMS\.size\)\.toBe\((\d+)\)/.exec(testSrc)?.[1];
if (sizeExpect && Number(sizeExpect) !== registered.size)
  globalIssues.push({ sev: "ERR", cat: "考核", msg: `tests/exams.test.ts 期望 EXAMS.size=${sizeExpect}，examData.ts 实际注册 ${registered.size}` });

interface ExamInfo { file: string; id?: string; course?: string; item?: string; errors: string[]; warns: string[]; selfScore?: number; total?: number }
const examsByCourse = new Map<string, ExamInfo[]>();
for (const f of existsSync(EXAMS_DIR) ? readdirSync(EXAMS_DIR).filter((x) => x.endsWith(".json")) : []) {
  const info: ExamInfo = { file: f, errors: [], warns: [] };
  let course = f.replace(/-[^-]+\.json$/, "");
  try {
    const raw = readJson(join(EXAMS_DIR, f));
    if (typeof raw.course === "string") course = raw.course;
    const r = Exam.safeParse(raw);
    if (!r.success) info.errors.push(...r.error.issues.slice(0, 5).map((i) => `${i.path.join(".")}：${i.message}`));
    else {
      const e = r.data;
      Object.assign(info, { id: e.id, course: e.course, item: e.item, total: examTotal(e) });
      let score = 0, codePts = 0;
      const singleAns: number[] = [];
      for (const s of e.sections)
        for (const q of s.questions) {
          const key: ExamAnswer | undefined =
            q.type === "choice" ? q.answer : q.type === "multi" ? q.answers : q.type === "text" ? q.accept[0] : undefined;
          const g = gradeLocal(q, key);
          if (g === null) codePts += q.points;
          else score += g;
          if (q.type === "choice" && q.choices.length >= 3) singleAns.push(q.answer);
          const fields = [q.prompt, q.explain ?? "", ...("choices" in q ? q.choices : [])];
          for (const txt of fields) {
            const bad = checkLatexText(txt);
            if (bad) { info.errors.push(`${q.id}：${bad}`); break; }
          }
        }
      const skew = checkMcqBalance(singleAns, f);
      if (skew) info.warns.push(skew);
      info.selfScore = score + codePts; // code 题由判题服务判，不计入本地自答
      if (Math.abs(info.selfScore - info.total!) > 1e-9) info.errors.push(`答案键自答 ${score}/${info.total - codePts}（gradeLocal 不满分）`);
    }
  } catch (e) {
    info.errors.push(`JSON 读不出：${String(e).slice(0, 120)}`);
  }
  if (!registered.has(f)) info.errors.push("未在 src/worker/examData.ts 注册（import + ALL_EXAMS）");
  const list = examsByCourse.get(course) ?? [];
  list.push(info);
  examsByCourse.set(course, list);
}

// ---------- 选课 ----------
const allSlugs = readdirSync(COURSES).filter((s) => existsSync(join(COURSES, s, "course.json")));
const skipped: string[] = [];
const targets: string[] = [];
for (const s of allSlugs.sort()) {
  if (only.size && !only.has(s)) continue;
  if (only.size) { targets.push(s); continue; }
  let raw: { modules?: { items?: { pages?: unknown[] }[] }[] };
  try { raw = readJson(join(COURSES, s, "course.json")); } catch { targets.push(s); continue; }
  const hasPages = (raw.modules ?? []).some((m) => (m.items ?? []).some((it) => (it.pages ?? []).length > 0));
  if (!hasPages) continue; // 导学课（只有目录和外链），不在体检范围
  const hasEn = readdirSync(join(COURSES, s)).some((f) => f.endsWith(".en.md"));
  if (hasEn || all) targets.push(s);
  else skipped.push(s);
}
for (const s of only) if (!allSlugs.includes(s)) { console.error(`没有这门课：content/courses/${s}/course.json`); process.exit(2); }

// ---------- 逐课体检 ----------
const rows: Row[] = [];
for (const slug of targets) {
  const row: Row = { slug, items: 0, pages: 0, missZh: 0, missEn: 0, orphan: 0, struct: 0, short: 0, onlyLink: 0, packs: 0, problems: 0, leak: 0, exams: 0, examOk: 0, issues: [] };
  const add = (sev: Sev, cat: string, msg: string) => row.issues.push({ sev, cat, msg });
  rows.push(row);
  const dir = join(COURSES, slug);

  // ① 课程包
  let parsed: ReturnType<typeof parsePackage>;
  try { parsed = parsePackage(readJson(join(dir, "course.json"))); }
  catch (e) { add("ERR", "课程包", `course.json 读不出：${String(e).slice(0, 120)}`); continue; }
  if (!parsed.ok) { parsed.errors.forEach((e) => add("ERR", "课程包", `CoursePackage.parse：${e}`)); continue; }
  const pkg = parsed.pkg;
  const items: Item[] = pkg.modules.flatMap((m) => m.items);
  row.items = items.length;
  if (items[0] && items[0].id !== "guide") add("WARN", "课程包", `首条目是 ${items[0].id}（${items[0].kind}），标准要求学习指南 guide 打头`);
  // 练手题控制字符 / 双反斜杠 LaTeX / 单选分布检查
  const pracSingleAns: number[] = [];
  for (const it of items)
    for (const q of it.practice) {
      const fields = [q.prompt, q.explain ?? "", ...(q.type === "choice" ? q.options : [])];
      for (const txt of fields) {
        const bad = checkLatexText(txt);
        if (bad) { add("ERR", "练手", `${it.id}/${q.id}：${bad}`); break; }
      }
      if (q.type === "choice" && typeof q.answer === "number" && q.options.length >= 3) pracSingleAns.push(q.answer);
    }
  const pracSkew = checkMcqBalance(pracSingleAns, "全课练手");
  if (pracSkew) add("WARN", "练手", pracSkew);
  const bilingual = readdirSync(dir).some((f) => f.endsWith(".en.md"));

  // ② 页面
  const pageIds = new Set<string>();
  for (const it of items)
    for (const p of it.pages) {
      pageIds.add(p.id);
      row.pages++;
      const zhP = join(dir, `${p.id}.md`), enP = join(dir, `${p.id}.en.md`);
      const hasZh = existsSync(zhP), hasEn = existsSync(enP);
      if (!hasZh) { row.missZh++; add("ERR", "页面", `${p.id}：缺中文正文 ${p.id}.md`); }
      if (bilingual && !hasEn) { row.missEn++; add("ERR", "页面", `${p.id}：缺英文对照 ${p.id}.en.md`); }
      for (const [f, ok] of [[zhP, hasZh], [enP, hasEn]] as const) {
        if (!ok) continue;
        // 正文图片：站内图只认 /learn/<课>/…（相对路径在讲义页会指到 /courses/… 下，显示不出来），并且文件要在
        const body = stripCode(readFileSync(f, "utf8").replace(/```[\s\S]*?```/g, ""));
        for (const m of body.matchAll(/!\[[^\]]*\]\(\s*([^)\s]+)|<img[^>]*\ssrc="([^"]+)"/g)) {
          const u = (m[1] ?? m[2])!.replace(/^<|>$/g, "");
          if (/^(https?:|data:)/.test(u)) continue;
          const own = u.match(/^\/learn\/([^/]+)\/(.+)$/);
          if (!u.startsWith("/")) { add("ERR", "图片", `${p.id}：图片用了相对路径 ${u}，要写成 /learn/${slug}/${u}`); break; }
          if (own && !existsSync(join(dir, "..", own[1]!, decodeURIComponent(own[2]!)))) { add("ERR", "图片", `${p.id}：图片文件不存在 ${u}`); break; }
        }
      }
      if (!hasZh) continue;
      const zh = readFileSync(zhP, "utf8");
      const bytes = statSync(zhP).size;
      if (bytes < minBytes) { row.short++; add("WARN", "篇幅", `${p.id}：中文正文 ${bytes} 字节 < ${minBytes}`); }
      const zb = splitMdBlocks(zh);
      if (CTRL_RE.test(zh) || zb.some((b) => b.kind !== "code" && TAB_LATEX_RE.test(stripCode(b.text))))
        add("ERR", "排版", `${p.id}.md：含非法控制字符或 <TAB> 吞掉的 LaTeX 命令`);
      if (zb.some((b) => b.kind !== "code" && b.kind !== "math" && hasInlineDoubleDollar(b.text)))
        add("WARN", "公式", `${p.id}.md：正文含行内 $$...$$（会被渲染器拆成居中块，行内请改用 $...$）`);
      if (zb.filter((b) => b.kind === "heading" && b.depth === 1).length > 1) add("WARN", "结构", `${p.id}：一页里有多个一级标题（应只有页标题一个，其余降级）`);
      if (!zb.slice(0, 3).some((b) => b.kind === "quote")) add("WARN", "声明", `${p.id}.md：前 3 块里没有引用块声明（出处 / 非官方翻译 / 版权）`);
      if (!hasEn) continue;
      const en = readFileSync(enP, "utf8");
      const eb = splitMdBlocks(en);
      if (CTRL_RE.test(en) || eb.some((b) => b.kind !== "code" && TAB_LATEX_RE.test(stripCode(b.text))))
        add("ERR", "排版", `${p.id}.en.md：含非法控制字符或 <TAB> 吞掉的 LaTeX 命令`);
      if (eb.some((b) => b.kind !== "code" && b.kind !== "math" && hasInlineDoubleDollar(b.text)))
        add("WARN", "公式", `${p.id}.en.md：正文含行内 $$...$$（会被渲染器拆成居中块，行内请改用 $...$）`);
      const rowsBi = alignBilingualBlocks(eb, zb);
      const orphans = rowsBi.filter((r) => r.kind === "pair" && (!r.en || !r.zh));
      const realOrphans = orphans.filter((r) => !isComment((r as { en: string; zh: string }).en || (r as { en: string; zh: string }).zh));
      if (orphans.length > realOrphans.length) add("WARN", "双语", `${p.id}：${orphans.length - realOrphans.length} 个只含 HTML 注释的单侧块（不显示，但建议两侧都放）`);
      if (realOrphans.length) {
        row.orphan += realOrphans.length;
        const o = realOrphans[0] as { en: string; zh: string };
        add("ERR", "双语", `${p.id}：${realOrphans.length} 个单语孤段，首个「${short(o.en || o.zh)}」(${o.en ? "仅英" : "仅中"})`);
      }
      const kz = kinds(zb), ke = kinds(eb);
      const vz = verbatim(zb), ve = verbatim(eb);
      const structBad = kz !== ke || vz.length !== ve.length || vz.some((c, i) => c !== ve[i]);
      if (structBad) {
        row.struct++;
        if (kz !== ke) add("WARN", "双语", `${p.id}：块类型序列不一致（中 ${zb.length} 块 / 英 ${eb.length} 块，对齐器靠比例兜底）`);
        const twice = rowsBi.filter((r) => r.kind === "pair" && /^ {0,3}(```|~~~)/.test(r.en) && /^ {0,3}(```|~~~)/.test(r.zh));
        if (twice.length) add("WARN", "双语", `${p.id}：${twice.length} 段代码中英不同，对照模式会各显示一遍，首个「${short((twice[0] as { zh: string }).zh, 30)}」`);
      }
      // 页首声明引用块可以带「海纳协会」这类中文专名，不算残留
      const cjkProse = eb.filter((b, k) => b.kind !== "code" && b.kind !== "math" && !(k < 3 && b.kind === "quote") && !isComment(b.text) && CJK.test(b.text));
      if (cjkProse.length) add("WARN", "双语", `${p.id}.en.md：${cjkProse.length} 个散文块残留中文，如「${short(cjkProse[0].text, 40)}」`);
      if (!eb.slice(0, 3).some((b) => b.kind === "quote")) add("WARN", "声明", `${p.id}.en.md：前 3 块里没有引用块声明`);
    }
  for (const f of readdirSync(dir)) {
    if (f.endsWith(".en.en.md")) add("WARN", "页面", `垃圾副本 ${f}（Path.stem 把 x.en.md 当 x.en 处理的打包脚本 bug）`);
    else if (f.endsWith(".md")) {
      const id = f.replace(/\.en\.md$|\.md$/, "");
      if (!pageIds.has(id)) add("WARN", "页面", `${f} 不属于任何条目的 pages（构建照样复制，但没人能打开）`);
    }
  }

  // ④ OJ 作业包
  const itemIds = new Set(items.map((i) => i.id));
  const ojItems = new Set<string>();
  const cdir = join(ASSIGN, slug);
  for (const aid of existsSync(cdir) ? readdirSync(cdir).sort() : []) {
    const af = join(cdir, aid, "assignment.json");
    if (!existsSync(af)) continue;
    row.packs++;
    let raw: { problems?: { id?: string; tests?: { kind?: string; cases?: { hidden?: boolean; input?: string; output?: string }[] } }[] };
    try { raw = readJson(af); } catch (e) { add("ERR", "OJ", `${aid}：assignment.json 读不出 ${String(e).slice(0, 80)}`); continue; }
    const r = parseAssignment(raw, walk(join(cdir, aid, "files")));
    if (!r.ok) { r.errors.slice(0, 3).forEach((e) => add("ERR", "OJ", `${aid}：parseAssignment ${e}`)); continue; }
    const a = r.value;
    row.problems += a.problems.length;
    if (a.course !== slug) add("ERR", "OJ", `${aid}：course=${a.course} ≠ 目录 ${slug}`);
    if (a.id !== aid) add("WARN", "OJ", `${aid}：id=${a.id} 与目录名不同（判题按 course/id/题号 寻址）`);
    if (!a.item) add("WARN", "OJ", `${aid}：没填 item，课程页挂不上作业台`);
    else if (!itemIds.has(a.item)) add("ERR", "OJ", `${aid}：item=${a.item} 不是本课条目（孤立 item）`);
    else ojItems.add(a.item);
    const ioStarterMap = new Map<string, string[]>();
    for (const p of a.problems) {
      const pTexts = [p.statement, p.statementEn ?? "", p.explain ?? "", ...(p.hints ?? [])];
      for (const txt of pTexts) {
        const bad = checkLatexText(txt);
        if (bad) { add("ERR", "OJ", `${aid}/${p.id}：${bad}`); break; }
      }
      if (p.tests.kind === "io" && p.editable.length === 1) {
        const f0 = p.editable[0]!;
        ioStarterMap.set(f0, [...(ioStarterMap.get(f0) ?? []), p.id]);
      }
      const t = p.tests;
      if (t.kind !== "io" && t.kind !== "ctest") continue;
      const hidden = t.cases.filter((c) => c.hidden);
      // 隐藏用例的期望与某个公开用例相同（如「ALL TESTS PASSED」通过行）不算泄漏
      const publicOut = new Set(t.cases.filter((c) => !c.hidden).map((c) => c.output));
      const leak = hidden.filter((c) => c.output.trim() !== "" && !publicOut.has(c.output));
      if (leak.length) { row.leak += leak.length; add("ERR", "OJ", `${aid}/${p.id}：${leak.length} 个隐藏用例在公开包里带了期望输出（答案泄漏）`); }
      const pub = t.cases.filter((c) => !c.hidden);
      if (pub.length && pub.every((c) => c.output === "")) add("ERR", "OJ", `${aid}/${p.id}：${pub.length} 个公开用例期望输出全空（fill 没回写公开包？）`);
      // 占位用例（output 空）要靠 .local/judge-data 补全：全空占位缺数据时判题服务报错；只空 output 的半占位
      // 缺数据时 problems.ts 不报错，直接拿空输出判（参考解反而 WA）
      const placeholders = hidden.filter((c) => c.output === "");
      if (placeholders.length && existsSync(JDATA) && !existsSync(join(JDATA, `${slug}__${aid}__${p.id}.json`))) {
        const halfN = placeholders.filter((c) => c.input !== "").length;
        add("ERR", "OJ", `${aid}/${p.id}：${placeholders.length} 个隐藏占位用例${halfN ? `（${halfN} 个只空了 output，会被静默误判）` : ""}，但 .local/judge-data/${slug}__${aid}__${p.id}.json 不存在`);
      }
    }
    for (const [fn, pids] of ioStarterMap) {
      if (pids.length > 1) add("WARN", "OJ", `${aid}：多道 io 题共用单一可编辑文件 ${fn}（${pids.join("、")}），按包保存草稿会互相覆盖`);
    }
    const suspicious = walk(join(cdir, aid, "files")).filter((f) => /(^|\/)(refs?|solutions?|answers?|reference)(\/|[._-])/i.test(f));
    if (suspicious.length) add("WARN", "OJ", `${aid}：files/ 里有疑似参考解文件 ${suspicious.slice(0, 2).join("、")}（参考解应在 .staging/<课>-refs/）`);
  }

  // ⑤ 考核
  const examItems = new Set<string>();
  const exItemIds = new Set(items.filter((i) => i.kind === "exam").map((i) => i.id));
  for (const e of examsByCourse.get(slug) ?? []) {
    row.exams++;
    const errs = [...e.errors];
    if (e.id) {
      if (!e.item) errs.push("没填 item，课程页挂不上入口");
      else if (!itemIds.has(e.item)) errs.push(`item=${e.item} 不是本课条目`);
      else {
        examItems.add(e.item);
        if (!exItemIds.has(e.item)) add("WARN", "考核", `${e.file}：item=${e.item} 指向的条目 kind 不是 exam`);
      }
    }
    e.warns.forEach((m) => add("WARN", "考核", m));
    if (errs.length) errs.forEach((m) => add("ERR", "考核", `${e.file}：${m}`));
    else row.examOk++;
  }
  for (const id of exItemIds) if (!examItems.has(id)) add("WARN", "考核", `考核条目 ${id} 没有对应的限时考核 JSON`);
  if (!exItemIds.size && !row.exams) add("WARN", "考核", "没有结课考核（kind=exam 条目 + content/exams/ JSON）");

  // ③ 仅外链必学条目
  for (const it of items) {
    if (it.optional) continue;
    const inSite = it.pages.length > 0 || it.practice.length > 0 || ojItems.has(it.id) || examItems.has(it.id);
    if (!inSite) { row.onlyLink++; add("ERR", "外链", `必学条目 ${it.id}（${it.kind}「${short(it.title, 30)}」）只有外链：无页面、无练习、无作业包、无考核`); }
  }
}

// ---------- 输出 ----------
const errN = (r: Row) => r.issues.filter((i) => i.sev === "ERR").length;
const warnN = (r: Row) => r.issues.filter((i) => i.sev === "WARN").length;
const head = ["课程", "条目", "页", "缺中/英", "孤段", "结构偏差", "短页", "仅外链", "OJ包/题", "泄漏", "考核ok/总", "ERR", "WARN"];
const table = rows.map((r) => [r.slug, r.items, r.pages, `${r.missZh}/${r.missEn}`, r.orphan, r.struct, r.short, r.onlyLink, `${r.packs}/${r.problems}`, r.leak, `${r.examOk}/${r.exams}`, errN(r), warnN(r)].map(String));
const width = (s: string) => [...s].reduce((n, ch) => n + (/[⺀-￿]/.test(ch) ? 2 : 1), 0);
const cols = head.map((h, i) => Math.max(width(h), ...table.map((t) => width(t[i]))));
const line = (cells: string[]) => cells.map((c, i) => (i === 0 ? c + " ".repeat(cols[i] - width(c)) : " ".repeat(cols[i] - width(c)) + c)).join("  ");
console.log(`海纳课程体检 · ${rows.length} 门课${skipped.length ? `（跳过单语课 ${skipped.join("、")}，加 --all 纳入）` : ""}\n`);
console.log(line(head));
console.log(cols.map((w) => "-".repeat(w)).join("  "));
for (const t of table) console.log(line(t));
const sum = (k: keyof Row) => rows.reduce((n, r) => n + (r[k] as number), 0);
console.log(cols.map((w) => "-".repeat(w)).join("  "));
console.log(`合计：${sum("items")} 条目 · ${sum("pages")} 页 · 孤段 ${sum("orphan")} · 仅外链 ${sum("onlyLink")} · OJ ${sum("packs")} 包 ${sum("problems")} 题 · 泄漏 ${sum("leak")} · 考核 ${sum("examOk")}/${sum("exams")} · ERR ${rows.reduce((n, r) => n + errN(r), 0)} · WARN ${rows.reduce((n, r) => n + warnN(r), 0)}`);
if (!existsSync(JDATA)) globalIssues.push({ sev: "WARN", cat: "OJ", msg: "本机没有 .local/judge-data：隐藏占位用例有没有判题数据查不了" });
console.log(`examData.ts 注册考核 ${registered.size} 份${sizeExpect ? `（tests/exams.test.ts 期望 ${sizeExpect}）` : ""}`);

for (const g of globalIssues) console.log(`\n[全局 ${g.sev}] ${g.cat}：${g.msg}`);
for (const r of rows) {
  if (!r.issues.length) continue;
  console.log(`\n■ ${r.slug}（ERR ${errN(r)} / WARN ${warnN(r)}）`);
  const groups = new Map<string, Issue[]>();
  for (const i of r.issues) {
    const k = `${i.sev} ${i.cat}`;
    groups.set(k, [...(groups.get(k) ?? []), i]);
  }
  for (const [k, list] of [...groups].sort((a, b) => (a[0] < b[0] ? -1 : 1))) {
    const show = verbose ? list : list.slice(0, 3);
    for (const i of show) console.log(`  [${k}] ${i.msg}`);
    if (show.length < list.length) console.log(`  [${k}] …另有 ${list.length - show.length} 条（--verbose 看全部）`);
  }
}
if (jsonOut) {
  writeFileSync(jsonOut, JSON.stringify({ global: globalIssues, skipped, registeredExams: registered.size, courses: rows }, null, 1));
  console.log(`\n已写 ${jsonOut}`);
}
const totalErr = rows.reduce((n, r) => n + errN(r), 0) + globalIssues.filter((g) => g.sev === "ERR").length;
console.log(totalErr ? `\n✗ ${totalErr} 个 ERR` : "\n✓ 0 个 ERR");
process.exit(totalErr ? 1 : 0);
