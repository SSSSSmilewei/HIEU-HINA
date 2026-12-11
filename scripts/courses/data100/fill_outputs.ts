/**
 * data100 作业包期望输出回填 + 端到端验证（hw01/hw03/hw04/hw05 的 Python io 题）：
 *   1. 对每道题的每个用例，以 judge() 的 run 模式（带 stdin）在沙箱里实跑参考解，
 *      把返回的 stdout 回填进 assignment.json（公开用例）与 .local/judge-data（全部用例）——
 *      期望输出与判题在同一套沙箱工具链里产生。
 *   2. 回填后用 submit 模式实跑三态：参考解必须 AC、官方骨架必须不 AC。
 *
 * 运行（仓库根）：npx -y bun@1.4.4 run scripts/courses/data100/fill_outputs.ts
 */
import { readFileSync, writeFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { parseAssignment, TestSpec, type Problem, type TestSpec as TSpec } from "../../../src/shared/problem";
import { judge, mergeFiles, type LoadedProblem } from "../../../judge/src/judge";
import { GoJudge } from "../../../judge/src/sandbox";

const ROOT = join(new URL(".", import.meta.url).pathname, "../../..");
const PACKS = join(ROOT, "content/oj/assignments/data100");
const REFS = join(ROOT, ".staging/data100-refs");
const JUDGE_DATA = join(ROOT, ".local/judge-data");
const SB = new GoJudge("http://127.0.0.1:5050");

function walk(dir: string, base = ""): string[] {
  const out: string[] = [];
  for (const name of readdirSync(dir, { withFileTypes: true })) {
    const rel = base ? `${base}/${name.name}` : name.name;
    if (name.isDirectory()) out.push(...walk(join(dir, name.name), rel));
    else out.push(rel);
  }
  return out;
}

const PACKS_IO = ["hw01", "hw03", "hw04", "hw05"];
let failures = 0;

for (const pack of PACKS_IO) {
  const dir = join(PACKS, pack);
  const names = walk(join(dir, "files"));
  const raw = JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8"));
  const parsed = parseAssignment(raw, names);
  if (!parsed.ok) {
    console.log(`[校验失败] ${pack}:`, parsed.errors.slice(0, 5).join("; "));
    failures++;
    continue;
  }
  const files: Record<string, string> = {};
  for (const n of names) files[n] = readFileSync(join(dir, "files", n), "utf8");

  for (const problem of parsed.value.problems) {
    const pid = `data100/${pack}/${problem.id}`;
    const jdPath = join(JUDGE_DATA, `data100__${pack}__${problem.id}.json`);
    const judgeData = JSON.parse(readFileSync(jdPath, "utf8"));
    const ts = TestSpec.safeParse(judgeData.tests);
    if (!ts.success) {
      console.log(`[判题数据坏] ${pid}:`, ts.error.issues[0]?.message);
      failures++;
      continue;
    }
    const fullTests = ts.data as TSpec;
    const allCases = (fullTests as { cases: { input: string; hidden: boolean }[] }).cases;

    const submitted: Record<string, string> = {};
    for (const e of problem.editable) submitted[e] = readFileSync(join(REFS, pack, e), "utf8");
    const lp: LoadedProblem = { problem, files };

    // ---- 1. run 模式逐用例实跑参考解，收集期望输出
    const outputs: string[] = [];
    for (let i = 0; i < allCases.length; i++) {
      const r = await judge(SB, lp, { problem: pid, language: "python", files: submitted, stdin: allCases[i].input }, "run");
      if (r.verdict !== "AC" || !r.stdout) {
        console.log(`[参考解异常] ${pid} 用例 ${i + 1}: verdict=${r.verdict} stderr=${(r.stderr || r.message || "").slice(0, 200)}`);
        failures++;
        outputs.push("");
        continue;
      }
      outputs.push(r.stdout);
    }
    if (outputs.some((o) => !o)) continue;
    // 参考解确定性抽查：第 1 个用例连跑两次必须逐字节一致
    const again = await judge(SB, lp, { problem: pid, language: "python", files: submitted, stdin: allCases[0].input }, "run");
    if (again.stdout !== outputs[0]) {
      console.log(`[不确定] ${pid} 用例 1 两次输出不一致，拒绝回填`);
      failures++;
      continue;
    }

    // ---- 2. 回填：公开用例进 assignment.json，完整用例进 judge-data
    // 生成器保证：公开用例 = 完整用例里非隐藏的那些、按原序
    const hiddenOf = (t: { cases: { hidden: boolean }[] }) => t.cases.map((c) => !!c.hidden);
    const pubMask = hiddenOf(fullTests as never);
    let j = 0;
    const pubCases = (problem.tests as { cases: { hidden: boolean; input: string; output: string }[] }).cases;
    for (let i = 0; i < pubCases.length; i++) {
      if (pubCases[i].hidden) continue;
      while (j < pubMask.length && pubMask[j]) j++;
      pubCases[i].input = allCases[j].input;
      pubCases[i].output = outputs[j];
      j++;
    }
    (fullTests as { cases: { output: string }[] }).cases.forEach((c, i) => (c.output = outputs[i]));
    raw.problems.find((p: { id: string }) => p.id === problem.id)!.tests = problem.tests;
    writeFileSync(join(dir, "assignment.json"), JSON.stringify(raw, null, 1));
    writeFileSync(jdPath, JSON.stringify({ id: pid, tests: fullTests }, null, 1));

    // ---- 3. submit 三态：完整 tests 下参考解 AC、骨架不 AC
    const merged: LoadedProblem = { problem: { ...problem, tests: fullTests } as Problem, files };
    const refRun = await judge(SB, merged, { problem: pid, language: "python", files: submitted }, "submit");
    const skelRun = await judge(SB, merged, { problem: pid, language: "python", files: {} }, "submit");
    const okRef = refRun.verdict === "AC" && refRun.passed === refRun.total;
    const okSkel = skelRun.verdict !== "AC";
    if (!okRef || !okSkel) failures++;
    console.log(`[fill] ${pid}: 期望回填 ${outputs.length} 用例；参考解 ${refRun.verdict} ${refRun.passed}/${refRun.total}；骨架 ${skelRun.verdict}（期望非 AC）`);
  }
}

console.log(failures ? `完成，但 ${failures} 处失败` : "全部通过：期望输出已回填，参考解 AC / 骨架非 AC");
process.exit(failures ? 1 : 0);
