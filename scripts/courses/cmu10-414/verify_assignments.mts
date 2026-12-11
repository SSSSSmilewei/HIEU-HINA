/**
 * cmu10-414 站内作业真机判题验证：
 * 每道题 ① 参考解（.staging/cmu10-414-refs/<题 id>.py，提交为题目的可编辑文件）submit 模式逐用例 AC；
 *        ② 骨架（files/ 里的起始代码）submit 模式必须判错（WA/RE，绝不能 AC）；
 *        ③ parseAssignment 用 files/ 递归文件清单校验公开版 assignment.json。
 * 直接 import judge/src/judge.ts，连本机 go-judge 沙箱（http://127.0.0.1:5050），不动 8790 判题服务。
 * 隐藏用例全文从 .local/judge-data/cmu10-414__<包>__<题>.json 合并（与判题服务同机制）。
 *
 * 用法（仓库根）：npx -y bun@1.4.4 scripts/courses/cmu10-414/verify_assignments.mts
 */
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { judge } from "../../../judge/src/judge";
import { GoJudge } from "../../../judge/src/sandbox";
import { parseAssignment, type TestSpec } from "../../../src/shared/problem";
import type { LoadedProblem } from "../../../judge/src/judge";

const ROOT = new URL("../../../", import.meta.url).pathname;
const COURSE_DIR = join(ROOT, "content/oj/assignments/cmu10-414");
const REF_DIR = join(ROOT, ".staging/cmu10-414-refs");
const JUDGE_DATA_DIR = join(ROOT, ".local/judge-data");
const SANDBOX = process.env.SANDBOX_URL ?? "http://127.0.0.1:5050";

const sb = new GoJudge(SANDBOX);
const results: string[] = [];
let fails = 0;
const fail = (msg: string) => {
  fails++;
  results.push(`  !! ${msg}`);
};

function loadAssignment(pkg: string) {
  const dir = join(COURSE_DIR, pkg);
  const files: Record<string, string> = {};
  const walk = (rel: string) => {
    for (const f of readdirSync(join(dir, "files", rel), { withFileTypes: true })) {
      const p = rel ? `${rel}/${f.name}` : f.name;
      if (f.isDirectory()) walk(p);
      else files[p] = readFileSync(join(dir, "files", p), "utf8");
    }
  };
  walk("");
  const parsed = parseAssignment(JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8")), Object.keys(files));
  if (!parsed.ok) throw new Error(`${pkg}: assignment.json 校验失败：${parsed.errors.join("；")}`);
  return { assignment: parsed.value, files };
}

/** 合并 .local/judge-data 的完整用例（与 judge/src/problems.ts 的 getWithTests 同口径） */
function fullTests(course: string, pkg: string, problemId: string, base: TestSpec): TestSpec {
  const flat = `${course}__${pkg}__${problemId}`;
  const p = join(JUDGE_DATA_DIR, `${flat}.json`);
  if (!existsSync(p)) throw new Error(`缺判题数据：${p}`);
  return (JSON.parse(readFileSync(p, "utf8")) as { tests: TestSpec }).tests;
}

const PACKAGES = ["hw0-softmax", "hw1-autodiff", "hw2-nn-library", "hw3-ndarray", "hw4-kernels"];

for (const pkg of PACKAGES) {
  const { assignment, files } = loadAssignment(pkg);
  results.push(`${pkg}（条目 ${assignment.item}）：${assignment.problems.length} 题`);
  for (const problem of assignment.problems) {
    const tests = fullTests("cmu10-414", pkg, problem.id, problem.tests);
    const lp: LoadedProblem = { problem: { ...problem, tests }, files };
    const pid = `cmu10-414/${pkg}/${problem.id}`;
    const editable = problem.editable[0]!;

    // ① 参考解 submit → 全用例 AC（cpp-only 题验 C++ 参考解；双语言题两份都验）
    const hasPy = problem.languages.includes("python");
    const hasCpp = problem.languages.includes("cpp");
    if (hasPy) {
      const ref = readFileSync(join(REF_DIR, `${problem.id}.py`), "utf8");
      const r1 = await judge(sb, lp, { problem: pid, language: "python", files: { [editable]: ref } }, "submit");
      const okRef = r1.verdict === "AC" && r1.passed === r1.total;
      results.push(`  ${problem.id}: python 参考解 ${r1.verdict} ${r1.passed}/${r1.total} (${r1.timeMs}ms)`);
      if (!okRef) {
        fail(`${problem.id} python 参考解未 AC：${JSON.stringify(r1.cases?.find((c) => c.verdict !== "AC") ?? r1.message).slice(0, 500)}`);
      }
    }
    if (hasCpp) {
      const cppEditable = problem.editable.find((f) => f.endsWith(".cpp"))!;
      const cppRef = readFileSync(join(REF_DIR, `${problem.id}.cpp`), "utf8");
      const r1b = await judge(sb, lp, { problem: pid, language: "cpp", files: { [cppEditable]: cppRef } }, "submit");
      results.push(`  ${problem.id}: cpp 参考解 ${r1b.verdict} ${r1b.passed}/${r1b.total} (${r1b.timeMs}ms)`);
      if (!(r1b.verdict === "AC" && r1b.passed === r1b.total)) {
        fail(`${problem.id} cpp 参考解未 AC：${JSON.stringify(r1b.cases?.find((c) => c.verdict !== "AC") ?? r1b.message).slice(0, 500)}`);
      }
    }

    // ② 骨架 submit → 必须 WA/RE（不能 AC；cpp-only 题用 cpp 骨架验）
    const skelLang = problem.languages.includes("python") ? "python" : "cpp";
    const r2 = await judge(sb, lp, { problem: pid, language: skelLang as "python" | "cpp", files: {} }, "submit");
    const badSkeleton = r2.verdict === "AC" || r2.verdict === "CE";
    results.push(`  ${problem.id}: 骨架(${skelLang}) ${r2.verdict} ${r2.passed}/${r2.total}`);
    if (badSkeleton) fail(`${problem.id} 骨架 ${r2.verdict}：起始代码必须能编译运行且判错`);
    if (r2.verdict === "SE") fail(`${problem.id} 骨架判题系统错误：${r2.message?.slice(0, 200)}`);
  }
}

console.log(results.join("\n"));
console.log(`\n${fails === 0 ? "✔" : "✘"} cmu10-414 作业验证：${PACKAGES.length} 包 ${PACKAGES.length * 2} 题；失败 ${fails} 处`);
process.exit(fails ? 1 : 0);
