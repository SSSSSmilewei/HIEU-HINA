/**
 * cs161 站内作业真机判题验证：
 * 每道题 ① 参考解（.staging/cs161-refs/，ctest 题替换学员 .c、io 题替换 main.py）逐用例 AC；
 *        ② 骨架（files/ 原样）实跑非 AC（CE 也算失败——骨架必须能编译运行）。
 * 直接 import judge/src/judge.ts，连本机 go-judge 沙箱（http://127.0.0.1:5050），不动 8790 判题服务。
 *
 * 用法（仓库根目录）：npx -y bun@1.4.4 scripts/courses/cs161/verify_assignments.mts
 */
import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { judge } from "../../../judge/src/judge";
import { GoJudge } from "../../../judge/src/sandbox";
import { parseAssignment, type Assignment } from "../../../src/shared/problem";
import type { LoadedProblem } from "../../../judge/src/judge";

const ROOT = new URL("../../../", import.meta.url).pathname;
const DIR = join(ROOT, "content/oj/assignments/cs161");
const REFS = join(ROOT, ".staging/cs161-refs");
const SANDBOX = process.env.SANDBOX_URL ?? "http://127.0.0.1:5050";

const sb = new GoJudge(SANDBOX);
const results: string[] = [];
let fails = 0;

function loadAssignment(id: string): { problems: Assignment["problems"]; files: Record<string, string> } {
  const dir = join(DIR, id);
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
  if (!parsed.ok) throw new Error(`${id}: assignment.json 校验失败：${parsed.errors.join("；")}`);
  return { problems: parsed.value.problems, files };
}

// 作业 → 参考解文件名（ctest：学员 .c；io：main.py）
const REF_FILE: Record<string, string> = {
  "bounded_copy": "bounded_copy.c", "bounded_append": "bounded_append.c", "checked_arith": "checked_arith.c",
  "modes": "modes.py", "padding-oracle": "padding_oracle.py", "hmac-merkle": "hmac_merkle.py",
  "escape-html": "web_security.py", "sql-injection": "web_security.py", "sop-csp": "web_security.py",
};

for (const assign of ["lab1-memory", "lab2-crypto", "lab3-web"]) {
  const { problems, files } = loadAssignment(assign);
  for (const problem of problems) {
    const lp: LoadedProblem = { problem, files };
    const lang = problem.tests.kind === "ctest" ? "c" : "python";
    const refName = REF_FILE[problem.id]!;
    const ref = readFileSync(join(REFS, refName), "utf8");
    const sub: Record<string, string> = {};
    if (lang === "c") sub[`${problem.id}.c`] = ref;
    else sub[problem.editable[0] ?? "main.py"] = ref;

    const r1 = await judge(sb, lp, { problem: `cs161/${assign}/${problem.id}`, language: lang, files: sub }, "submit");
    const okRef = r1.verdict === "AC" && r1.passed === r1.total;
    results.push(`${assign}/${problem.id} 参考解(${lang}): ${r1.verdict} ${r1.passed}/${r1.total}`);
    if (!okRef) {
      fails++;
      results.push(`  !! 参考解未 AC：${(r1.cases?.[0] ? JSON.stringify(r1.cases[0]).slice(0, 300) : r1.message ?? "")}`);
    }

    // 骨架（files 原样，无提交文件 → 用起始代码跑）
    const r2 = await judge(sb, lp, { problem: `cs161/${assign}/${problem.id}`, language: lang, files: {} }, "submit");
    const badSkel = r2.verdict === "AC" || r2.verdict === "CE";
    results.push(`${assign}/${problem.id} 骨架(${lang}): ${r2.verdict} ${r2.passed}/${r2.total}${r2.verdict === "CE" ? " ← CE：" + (r2.message ?? "").slice(0, 150) : ""}`);
    if (badSkel) fails++;
  }
}

console.log(results.join("\n"));
console.log(`\n${fails === 0 ? "✔" : "✘"} cs161 作业验证：9 题；失败 ${fails} 处`);
process.exit(fails ? 1 : 0);
