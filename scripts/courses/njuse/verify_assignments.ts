/**
 * 端到端判题验证（南京大学《生成式软件工程》站内作业包 njuse）：
 *   1. parseAssignment 校验 4 个作业包（文件清单 = files/ 目录递归相对路径）；
 *   2. 合并 .local/judge-data 的隐藏用例（与 judge/src/problems.ts 的 getWithTests 同口径）；
 *   3. 直连 go-judge（http://127.0.0.1:5050）逐题实跑：
 *      参考解（.staging/njuse-refs/，不进仓库）必须 AC；仓库骨架必须 WA。
 *
 * 运行：npx -y bun@1.4.4 run scripts/courses/njuse/verify_assignments.ts
 */
import { readdirSync, readFileSync, existsSync } from "node:fs";
import { join } from "node:path";
import { parseAssignment, type Problem } from "../../../src/shared/problem";
import { TestSpec } from "../../../src/shared/problem";
import { judge, type LoadedProblem } from "../../../judge/src/judge";
import { GoJudge } from "../../../judge/src/sandbox";

const ROOT = join(new URL(".", import.meta.url).pathname, "../../..");
const PACKS_DIR = join(ROOT, "content/oj/assignments/njuse");
const REFS = join(ROOT, ".staging/njuse-refs");
const JUDGE_DATA = join(ROOT, ".local/judge-data");
const SB = new GoJudge("http://127.0.0.1:5050");

/** pack → { 题号: 参考解文件名 }（相对 .staging/njuse-refs/<pack>/；骨架在 files/main.py） */
const REF_FILES: Record<string, Record<string, string>> = {
  "lab1-git": { "hash-object": "hash-object.py", "tree-parse": "tree-parse.py", "commit-graph": "commit-graph.py" },
  "prompt-context": { "template-render": "template-render.py", "context-budget": "context-budget.py" },
  "agent-harness": { "react-harness": "react-harness.py", "tool-scheduler": "tool-scheduler.py" },
  "lab3-quality": { coverage: "coverage.py", "diff-fuzz": "diff-fuzz.py", "eval-metrics": "eval-metrics.py" },
};

function walk(dir: string, base = ""): string[] {
  const out: string[] = [];
  for (const name of readdirSync(dir, { withFileTypes: true })) {
    const rel = base ? `${base}/${name.name}` : name.name;
    if (name.isDirectory()) out.push(...walk(join(dir, name.name), rel));
    else out.push(rel);
  }
  return out;
}

// ---- 1. parseAssignment 校验 ----
let bad = 0;
for (const pack of Object.keys(REF_FILES)) {
  const dir = join(PACKS_DIR, pack);
  const raw = JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8"));
  const r = parseAssignment(raw, walk(join(dir, "files")));
  if (!r.ok) {
    bad++;
    console.log(`[校验失败] njuse/${pack}:`, r.errors.slice(0, 5).join("; "));
  } else {
    console.log(`[校验通过] njuse/${pack}: ${raw.problems.length} 题，${raw.problems.reduce((n, p) => n + p.tests.cases.length, 0)} 公开用例`);
  }
}
if (bad) process.exit(1);

// ---- 2. 合并隐藏用例（getWithTests 同口径）----
function withTests(pack: string, pid: string, problem: Problem): Problem {
  const flat = `njuse__${pack}__${pid}`;
  const file = join(JUDGE_DATA, `${flat}.json`);
  if (!existsSync(file)) return problem;
  const tests = (JSON.parse(readFileSync(file, "utf8")) as { tests?: unknown }).tests;
  const parsed = TestSpec.safeParse(tests);
  if (!parsed.success) {
    console.log(`[判题数据坏] ${flat}:`, parsed.error.issues[0]?.message ?? "");
    process.exit(1);
  }
  return { ...problem, tests: parsed.data };
}

// ---- 3. 实跑判题：参考解 AC / 骨架 WA ----
let failed = 0;
let acTotal = 0;
let waTotal = 0;
for (const [pack, problems] of Object.entries(REF_FILES)) {
  const dir = join(PACKS_DIR, pack);
  const raw = JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8"));
  const files: Record<string, string> = {};
  for (const f of walk(join(dir, "files"))) files[f] = readFileSync(join(dir, "files", f), "utf8");
  for (const pid of Object.keys(problems)) {
    const parsed = parseAssignment(raw, walk(join(dir, "files")));
    if (!parsed.ok) {
      console.log(`[缺题] ${pack}/${pid}:`, parsed.errors.slice(0, 2).join("; "));
      failed++;
      continue;
    }
    const problem = withTests(pack, pid, parsed.value.problems.find((p) => p.id === pid)!);
    const lp: LoadedProblem = { problem, files };
    const editable = problem.editable[0];

    for (const [kind, from] of [
      ["AC", join(REFS, pack, problems[pid])],
      ["WA", join(dir, "files", "main.py")],
    ] as const) {
      const result = await judge(SB, lp, { problem: `njuse/${pack}/${pid}`, language: "python", files: { [editable]: readFileSync(from, "utf8") } }, "submit");
      const want = kind === "AC" ? result.verdict === "AC" : result.verdict !== "AC";
      if (kind === "AC") acTotal++;
      else waTotal++;
      if (!want) failed++;
      const src = kind === "AC" ? "参考解" : "仓库骨架";
      console.log(
        `[${want ? "PASS" : "FAIL"}] njuse/${pack}/${pid} <- ${src}: ${result.verdict} 用例 ${result.passed}/${result.total}` +
          (want ? "" : `，信息：${String(result.message ?? result.stdout ?? "").slice(0, 200).replaceAll("\n", " | ")}`),
      );
    }
  }
}
console.log(
  failed
    ? `\n${failed} 个判题不符合期望`
    : `\n全部符合期望：参考解 ${acTotal} 次全 AC，骨架 ${waTotal} 次全 WA`,
);
process.exit(failed ? 1 : 0);
