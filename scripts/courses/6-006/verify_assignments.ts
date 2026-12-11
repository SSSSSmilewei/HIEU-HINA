/**
 * 端到端判题验证（MIT 6.006 站内作业包）：
 *   1. parseAssignment 校验 5 个作业包（含 files/ 清单）；
 *   2. 合并 .local/judge-data 的完整测试（隐藏用例全文）后，直接调 judge/src/judge.ts
 *      的 judge()（连本地 go-judge 沙箱 http://127.0.0.1:5050）：
 *      参考解（.staging/6-006-refs/，不进仓库）必须 AC；仓库骨架必须 WA/RE。
 *
 * 运行：npx -y bun@1.4.4 run scripts/courses/6-006/verify_assignments.ts
 */
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { parseAssignment, type TestSpec } from "../../../src/shared/problem";
import { judge, type LoadedProblem } from "../../../judge/src/judge";
import { GoJudge } from "../../../judge/src/sandbox";

const ROOT = join(new URL(".", import.meta.url).pathname, "../../..");
const PACKS_DIR = join(ROOT, "content/oj/assignments/6-006");
const REFS = join(ROOT, ".staging/6-006-refs");
const JDATA = join(ROOT, ".local/judge-data");
const SB = new GoJudge("http://127.0.0.1:5050");

const PACKS = ["hw01", "hw02", "hw03", "hw04", "hw05"];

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
const fail = (msg: string) => { bad++; console.log("[FAIL]", msg); };

// ---- 1. parseAssignment 校验 ----
for (const pack of PACKS) {
  const dir = join(PACKS_DIR, pack);
  const raw = JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8"));
  const r = parseAssignment(raw, walk(join(dir, "files")));
  if (!r.ok) fail(`6-006/${pack} 校验: ${r.errors.slice(0, 5).join("; ")}`);
  else {
    const pub = r.value.problems.reduce((n, p) => n + (p.tests as { cases: { hidden: boolean }[] }).cases.filter((c) => !c.hidden).length, 0);
    const hid = r.value.problems.reduce((n, p) => n + (p.tests as { cases: { hidden: boolean }[] }).cases.filter((c) => c.hidden).length, 0);
    console.log(`[校验通过] 6-006/${pack}: ${r.value.problems.length} 题，公开用例 ${pub}、隐藏占位 ${hid}`);
  }
}
if (bad) process.exit(1);

// ---- 2. 实跑判题：参考解 AC / 骨架非 AC ----
let ac = 0, wa = 0, failed = 0;
for (const pack of PACKS) {
  const dir = join(PACKS_DIR, pack);
  const raw = JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8"));
  const parsed = parseAssignment(raw, walk(join(dir, "files")));
  if (!parsed.ok) continue;
  for (const problem of parsed.value.problems) {
    const flat = `6-006__${pack}__${problem.id}`;
    const tests = JSON.parse(readFileSync(join(JDATA, `${flat}.json`), "utf8")).tests as typeof problem.tests;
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
          result = await judge(SB, full, { problem: `6-006/${pack}/${problem.id}`, language: "python", files: { [problem.editable[0]]: readFileSync(from, "utf8") } }, "submit");
          break;
        } catch (e) {
          if (attempt < 3) continue; // 沙箱偶发 fork 失败，重试
          fail(`${pack}/${problem.id} (${kind}) 判题异常: ${String(e).slice(0, 200)}`);
          break;
        }
      }
      if (!result!) continue;
      const want = kind === "AC" ? result.verdict === "AC" : result.verdict !== "AC";
      if (kind === "AC") ac++; else wa++;
      if (!want) {
        failed++;
        fail(`${pack}/${problem.id} <- ${kind === "AC" ? "参考解" : "骨架"}: 期望 ${kind}，实际 ${result.verdict}（用例 ${result.passed}/${result.total}）：${String(result.message ?? result.cases.find((c) => c.verdict !== "AC")?.message ?? "").slice(0, 300)}`);
      } else {
        console.log(`[PASS] 6-006/${pack}/${problem.id} <- ${kind === "AC" ? "参考解" : "骨架"}: ${result.verdict} ${result.passed}/${result.total}`);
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
