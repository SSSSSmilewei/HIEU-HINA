/**
 * pku-compilers 站内作业真机判题验证：
 * 每道题 ① 参考解（.staging/pku-compilers-refs/<id>.cpp，提交为 main.cpp）逐用例 AC；
 *        ② 骨架（files/ 里生成的四种语言 main.*）实跑非 AC（CE 也算失败——骨架必须能编译运行）。
 * 直接 import judge/src/judge.ts，连本机 go-judge 沙箱（http://127.0.0.1:5050），不动 8790 判题服务。
 *
 * 用法（仓库根目录）：npx -y bun@1.4.4 scripts/courses/pku-compilers/verify_assignments.mts
 */
import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { judge } from "../../../judge/src/judge";
import { GoJudge } from "../../../judge/src/sandbox";
import { parseAssignment, type Assignment } from "../../../src/shared/problem";
import type { LoadedProblem } from "../../../judge/src/judge";

const ROOT = new URL("../../../", import.meta.url).pathname;
const DIR = join(ROOT, "content/oj/assignments/pku-compilers");
const REFS = join(ROOT, ".staging/pku-compilers-refs");
const SANDBOX = process.env.SANDBOX_URL ?? "http://127.0.0.1:5050";

const sb = new GoJudge(SANDBOX);
const results: string[] = [];
let fails = 0;

function loadAssignment(id: string): { assignment: Assignment; files: Record<string, string> } {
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
  return { assignment: parsed.value, files };
}

const IDS = ["lv1-lexer", "lv3-expr", "lv4-symtab", "lv8-regalloc"];

for (const id of IDS) {
  const { assignment, files } = loadAssignment(id);
  if (assignment.problems.length !== 1) throw new Error(`${id}: 预期恰好 1 道题`);
  const problem = assignment.problems[0]!;
  const lp: LoadedProblem = { problem, files };

  // ① 参考解 AC
  const ref = readFileSync(join(REFS, `${id}.cpp`), "utf8");
  const r1 = await judge(sb, lp, { problem: `pku-compilers/${id}/${problem.id}`, language: "cpp", files: { "main.cpp": ref } }, "submit");
  const okRef = r1.verdict === "AC" && r1.passed === r1.total;
  results.push(`${id} 参考解(cpp): ${r1.verdict} ${r1.passed}/${r1.total} ${r1.timeMs}ms`);
  if (!okRef) {
    fails++;
    results.push(`  !! 参考解未 AC：${JSON.stringify(r1.cases?.[0] ?? {}).slice(0, 400)}`);
  }

  // ② 四语言骨架非 AC（CE 也算失败：骨架必须能编译）
  for (const lang of ["cpp", "c", "python", "rust"] as const) {
    const ext = { cpp: "main.cpp", c: "main.c", python: "main.py", rust: "main.rs" }[lang];
    const r2 = await judge(sb, lp, { problem: `pku-compilers/${id}/${problem.id}`, language: lang, files: {} }, "submit");
    const bad = r2.verdict === "AC" || r2.verdict === "CE";
    results.push(`${id} 骨架(${lang}): ${r2.verdict} ${r2.passed}/${r2.total}${r2.verdict === "CE" ? " ← CE：" + (r2.message ?? "").slice(0, 120) : ""}`);
    if (bad) {
      fails++;
      if (r2.verdict === "AC") results.push(`  !! 骨架竟然 AC：起始代码必须与期望输出不同`);
    }
  }
}

console.log(results.join("\n"));
console.log(`\n${fails === 0 ? "✔" : "✘"} pku-compilers 作业验证：${IDS.length} 题；参考解 AC ${IDS.length - Math.min(fails, IDS.length)}；失败 ${fails} 处`);
process.exit(fails ? 1 : 0);
