// OJ 题目与作业包：校验 content/oj/ 下的源文件，生成网页用的公开版本（dist/client/oj/）。
// 公开版本去掉隐藏用例的内容，只留个数；判题服务直接读 content/oj/，拿得到全部用例。
import { existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { join, relative } from "node:path";
import { OjModule, ProblemList } from "../src/shared/ojBank.ts";
import { parseAssignment, parseProblem } from "../src/shared/problem.ts";

/** 起始文件里只收文本文件，单个不超过这个大小（lab11 的电影数据库 imdb1000.sql 有 3.6 MB） */
const MAX_FILE_BYTES = 8 * 1024 * 1024;
/** 网页用的公开版本里，超过这个大小的文件（只读的数据）只给开头几行看看，判题服务读的是全文 */
export const PUBLIC_FILE_BYTES = 256 * 1024;
const PREVIEW_LINES = 200;

/** 大文件在公开版本里的样子：二进制文件直接省略，文本文件给开头 200 行 + 说明，标 omitted */
export function publicFile(f) {
  if (f.content.length <= PUBLIC_FILE_BYTES) return f;
  if (f.content.startsWith("base64:")) return { path: f.path, content: "", omitted: true };
  const head = f.content.split("\n").slice(0, PREVIEW_LINES).join("\n");
  const note = f.path.endsWith(".sql") ? "-- " : f.path.endsWith(".scm") ? "; " : "# ";
  return { path: f.path, content: `${head}\n\n${note}……文件太大（${Math.round(f.content.length / 1024)} KB），这里只显示开头 ${PREVIEW_LINES} 行；判题时用的是完整的文件。\n`, omitted: true };
}

/** 列出 dir 下的所有文件（相对路径，用 / 分隔），跳过缓存目录 */
export function listFiles(dir) {
  if (!existsSync(dir)) return [];
  const out = [];
  const walk = (d) => {
    for (const name of readdirSync(d).sort()) {
      if (name === "__pycache__" || name.startsWith(".")) continue;
      const p = join(d, name);
      if (statSync(p).isDirectory()) walk(p);
      else out.push(relative(dir, p).split("\\").join("/"));
    }
  };
  walk(dir);
  return out;
}

function readFiles(dir) {
  return listFiles(dir).map((path) => {
    const buf = readFileSync(join(dir, path));
    if (buf.length > MAX_FILE_BYTES) throw new Error(`${join(dir, path)} 超过 ${MAX_FILE_BYTES / 1024} KB`);
    // 二进制文件（如 CS61C proj2 的 .bin 测试数据）没法按 UTF-8 存进 JSON：挂 base64 标记，
    // 判题服务读到前缀会解码（content 里出现 base64: 前缀的文件学员不用编辑）
    const asText = buf.toString("utf8");
    const content = Buffer.from(asText, "utf8").equals(buf) ? asText : `base64:${buf.toString("base64")}`;
    return { path, content };
  });
}

/** 网页拿到的题目：隐藏用例只留个数 */
function publicProblem(p) {
  if (p.tests.kind !== "io" && p.tests.kind !== "ctest") return p;
  const shown = p.tests.cases.filter((c) => !c.hidden);
  return { ...p, tests: { ...p.tests, cases: shown, hiddenCount: p.tests.cases.length - shown.length } };
}

/** 读取并校验全部题目；有错就抛出，构建失败 */
export function loadOj(root) {
  const base = join(root, "content/oj");
  const errors = [];
  const assignments = [];
  const problems = [];
  const aRoot = join(base, "assignments");
  for (const course of existsSync(aRoot) ? readdirSync(aRoot).sort() : []) {
    for (const id of readdirSync(join(aRoot, course)).sort()) {
      const dir = join(aRoot, course, id);
      const file = join(dir, "assignment.json");
      if (!existsSync(file)) continue;
      const files = readFiles(join(dir, "files"));
      const r = parseAssignment(JSON.parse(readFileSync(file, "utf8")), files.map((f) => f.path));
      if (!r.ok) errors.push(...r.errors.map((e) => `${relative(root, file)} ${e}`));
      else if (r.value.course !== course || r.value.id !== id) errors.push(`${relative(root, file)}：course / id 要和目录名一致（${course}/${id}）`);
      else assignments.push({ ...r.value, files });
    }
  }
  const pRoot = join(base, "problems");
  for (const id of existsSync(pRoot) ? readdirSync(pRoot).sort() : []) {
    const dir = join(pRoot, id);
    const file = join(dir, "problem.json");
    if (!existsSync(file)) continue;
    const files = readFiles(join(dir, "files"));
    const r = parseProblem(JSON.parse(readFileSync(file, "utf8")), files.map((f) => f.path));
    if (!r.ok) errors.push(...r.errors.map((e) => `${relative(root, file)} ${e}`));
    else if (r.value.id !== id) errors.push(`${relative(root, file)}：id 要和目录名一致（${id}）`);
    else problems.push({ ...r.value, files });
  }
  // 考试用到的题：不进刷题区的题库列表
  const exams = join(root, "content/exams");
  const examText = existsSync(exams) ? readdirSync(exams).filter((f) => f.endsWith(".json")).map((f) => readFileSync(join(exams, f), "utf8")).join("\n") : "";
  for (const p of problems) p.exam = examText.includes(`"${p.id}"`);
  // 题单（故事 5.1）
  const lists = [];
  const lRoot = join(base, "lists");
  const ids = new Set(problems.map((p) => p.id));
  for (const name of existsSync(lRoot) ? readdirSync(lRoot).filter((f) => f.endsWith(".json")).sort() : []) {
    const file = join(lRoot, name);
    const r = ProblemList.safeParse(JSON.parse(readFileSync(file, "utf8")));
    if (!r.success) {
      errors.push(...r.error.issues.map((i) => `${relative(root, file)} ${i.path.join(".")}：${i.message}`));
      continue;
    }
    if (`${r.data.id}.json` !== name) errors.push(`${relative(root, file)}：id 要和文件名一致`);
    for (const id of r.data.problems) {
      if (!ids.has(id)) errors.push(`${relative(root, file)}：没有题目 ${id}`);
      else if (problems.find((p) => p.id === id).exam) errors.push(`${relative(root, file)}：${id} 是考试题，不能放进题单`);
    }
    lists.push(r.data);
  }
  // 探险模式模块（故事 10.4）：机制同题单，多一张知识点卡和例题标记
  const modules = [];
  const mRoot = join(base, "modules");
  for (const name of existsSync(mRoot) ? readdirSync(mRoot).filter((f) => f.endsWith(".json")).sort() : []) {
    const file = join(mRoot, name);
    const r = OjModule.safeParse(JSON.parse(readFileSync(file, "utf8")));
    if (!r.success) {
      errors.push(...r.error.issues.map((i) => `${relative(root, file)} ${i.path.join(".")}：${i.message}`));
      continue;
    }
    if (`${r.data.id}.json` !== name) errors.push(`${relative(root, file)}：id 要和文件名一致`);
    for (const id of r.data.problems) {
      if (!ids.has(id)) errors.push(`${relative(root, file)}：没有题目 ${id}`);
      else if (problems.find((p) => p.id === id).exam) errors.push(`${relative(root, file)}：${id} 是考试题，不能放进模块`);
    }
    for (const id of r.data.examples ?? []) {
      if (!ids.has(id)) errors.push(`${relative(root, file)}：例题不存在 ${id}`);
      else if (problems.find((p) => p.id === id).exam) errors.push(`${relative(root, file)}：${id} 是考试题，不能作为例题`);
    }
    modules.push(r.data);
  }
  // 模块在学习路径里的顺序（order 字段，2026-12-06 按 OI Wiki 基础篇路径排），列表页按此渲染
  modules.sort((a, b) => a.order - b.order);
  if (errors.length) throw new Error(`OJ 题目校验失败：\n${errors.join("\n")}`);
  return { assignments, problems, lists, modules };
}

/** 生成 dist/client/oj/：index.json、assignments/<course>/<id>.json、problems/<id>.json */
export function buildOj(root, out) {
  const { assignments, problems, lists, modules } = loadOj(root);
  const dir = join(out, "oj");
  mkdirSync(join(dir, "problems"), { recursive: true });
  // 题面里的本地图片（洛谷译文带来的图，存题目目录 assets/，公开仓库自带；链接是 /oj/assets/<题号>/<文件>）
  mkdirSync(join(dir, "assets"), { recursive: true });
  for (const p of problems) {
    const src = join(root, "content/oj/problems", p.id, "assets");
    if (!existsSync(src)) continue;
    const dst = join(dir, "assets", p.id);
    mkdirSync(dst, { recursive: true });
    for (const name of readdirSync(src)) writeFileSync(join(dst, name), readFileSync(join(src, name)));
  }
  for (const a of assignments) {
    mkdirSync(join(dir, "assignments", a.course), { recursive: true });
    writeFileSync(join(dir, "assignments", a.course, `${a.id}.json`), JSON.stringify({ ...a, files: a.files.map(publicFile), problems: a.problems.map(publicProblem) }));
  }
  for (const p of problems) {
    const { exam: _exam, ...rest } = p;
    writeFileSync(join(dir, "problems", `${p.id}.json`), JSON.stringify(publicProblem(rest)));
  }
  const index = {
    assignments: assignments.map((a) => ({ course: a.course, id: a.id, title: a.title, item: a.item, semester: a.semester, language: a.language, repoDir: a.repoDir, problems: a.problems.map((p) => ({ id: p.id, title: p.title, kind: p.kind })) })),
    problems: problems.map((p) => ({
      id: p.id,
      title: p.title,
      ...(p.titleEn ? { titleEn: p.titleEn } : {}),
      difficulty: p.difficulty,
      ...(p.rating !== undefined ? { rating: p.rating } : {}),
      tags: p.tags,
      languages: p.languages,
      ...(p.exam ? { exam: true } : {}),
    })),
    lists,
    modules,
  };
  writeFileSync(join(dir, "index.json"), JSON.stringify(index));
  return { assignments: assignments.length, problems: problems.length + assignments.reduce((n, a) => n + a.problems.length, 0) };
}
