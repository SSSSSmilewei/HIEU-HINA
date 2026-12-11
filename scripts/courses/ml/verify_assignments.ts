/**
 * 端到端判题验证（ML（吴恩达机器学习专项） 站内作业包）：
 *   1. parseAssignment 校验 5 个作业包（含 files/ 清单）；
 *   2. 合并 .local/judge-data 的完整测试（隐藏用例全文）后，直接调 judge/src/judge.ts
 *      的 judge()（连本地 go-judge 沙箱 http://127.0.0.1:5050）：
 *      参考解（.staging/ml-refs/，不进仓库）必须 AC；仓库骨架必须 WA/RE。
 *
 * 运行：npx -y bun@1.4.4 run scripts/courses/ml/verify_assignments.ts
 */
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { parseAssignment, type TestSpec } from "../../../src/shared/problem";
import { judge, type LoadedProblem } from "../../../judge/src/judge";
import { GoJudge } from "../../../judge/src/sandbox";

const ROOT = join(new URL(".", import.meta.url).pathname, "../../..");
const PACKS_DIR = join(ROOT, "content/oj/assignments/ml");
const REFS = join(ROOT, ".staging/ml-refs");
const JDATA = join(ROOT, ".local/judge-data");
const SB = new GoJudge("http://127.0.0.1:5050");

const PACKS = ["a1-regression", "a2-classification", "a3-neural-networks", "a4-trees", "a5-unsupervised"];

function walk(dir: string, base = ""): string[] {
  const out: string[] = [];
  for (const name of readdirSync(dir, { withFileTypes: true })) {
    const rel = base ? `${base}/${name.name}` : name.name;
    if (name.isDirectory()) out.push(...walk(join(dir, name.name), rel));
    else out.push(rel);
  }
  return out;
}

let bad = 0;
const fail = (msg: string) => {
  bad++;
  console.log("[FAIL]", msg);
};

// ---- 1. parseAssignment 校验 ----
for (const pack of PACKS) {
  const dir = join(PACKS_DIR, pack);
  const raw = JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8"));
  const r = parseAssignment(raw, walk(join(dir, "files")));
  if (!r.ok) {
    fail(`ml/${pack} 校验: ${r.errors.slice(0, 5).join("; ")}`);
  } else {
    console.log(`[校验通过] ml/${pack}: ${r.value.problems.length} 题，公开用例 ${r.value.problems.reduce((n, p) => n + ((p.tests as { cases?: unknown[] }).cases ?? []).filter((c) => !(c as { hidden: boolean }).hidden).length, 0)}、隐藏占位 ${r.value.problems.reduce((n, p) => n + ((p.tests as { cases?: unknown[] }).cases ?? []).filter((c) => (c as { hidden: boolean }).hidden).length, 0)}`);
  }
}
if (bad) process.exit(1);

// ---- 2. 实跑判题：参考解 AC / 骨架 WA ----
let ac = 0, wa = 0, failed = 0;
for (const pack of PACKS) {
  const dir = join(PACKS_DIR, pack);
  const raw = JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8"));
  const parsed = parseAssignment(raw, walk(join(dir, "files")));
  if (!parsed.ok) continue;
  for (const problem of parsed.value.problems) {
    // 合并 judge-data 的完整测试
    const flat = `ml__${pack}__${problem.id}`;
    const jfile = join(JDATA, `${flat}.json`);
    const tests = JSON.parse(readFileSync(jfile, "utf8")).tests as typeof problem.tests;
    const full: LoadedProblem = {
      problem: { ...problem, tests: tests as TestSpec },
      files: Object.fromEntries(walk(join(dir, "files")).map((f) => [f, readFileSync(join(dir, "files", f), "utf8")])),
    };
    const refFile = join(REFS, pack, problem.editable[0]);
    for (const [kind, from] of [["AC", refFile], ["WA", join(dir, "files", problem.editable[0])]] as const) {
      let result: Awaited<ReturnType<typeof judge>>;
      let attempt = 0;
      while (true) {
        attempt++;
        try {
          result = await judge(SB, full, { problem: `ml/${pack}/${problem.id}`, language: "python", files: { [problem.editable[0]]: readFileSync(from, "utf8") } }, "submit");
          break;
        } catch (e) {
          // 沙箱偶发 newosproc 资源瞬时错误：重试
          if (attempt < 3) continue;
          fail(`${pack}/${problem.id} (${kind}) 判题异常: ${String(e).slice(0, 200)}`);
          break;
        }
      }
      if (!result!) continue;
      const want = kind === "AC" ? result.verdict === "AC" : result.verdict !== "AC";
      if (kind === "AC") ac++;
      else wa++;
      if (!want) {
        failed++;
        fail(`${pack}/${problem.id} <- ${kind === "AC" ? "参考解" : "骨架"}: 期望 ${kind}，实际 ${result.verdict}（用例 ${result.passed}/${result.total}）：${String(result.message ?? result.cases.find((c) => c.verdict !== "AC")?.message ?? "").slice(0, 300)}`);
      } else {
        console.log(`[PASS] ml/${pack}/${problem.id} <- ${kind === "AC" ? "参考解" : "骨架"}: ${result.verdict} ${result.passed}/${result.total}`);
      }
    }
  }
}
console.log(
  failed
    ? `\n${failed} 个判题不符合期望（参考解 ${ac} 次、骨架 ${wa} 次）`
    : `\n全部符合期望：参考解 ${ac} 次全 AC，骨架 ${wa} 次全 WA（含隐藏用例，沙箱实跑）`,
);
process.exit(failed ? 1 : 0);
