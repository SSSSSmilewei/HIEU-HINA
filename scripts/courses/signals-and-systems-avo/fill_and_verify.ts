/**
 * MIT 6.007 站内作业包：判题端到端（fill + verify）。
 * 1. parseAssignment 校验 4 个作业包；
 * 2. 逐题用参考解（.staging/signals-and-systems-avo-refs/，不进仓库）以 judge run 模式
 *    在真实沙箱里跑每个用例，把 stdout 回填为期望输出（写 assignment.json 公开用例 +
 *    .local/judge-data/<题号>.json 完整用例）——期望输出必须由参考解在判题沙箱实跑得出；
 * 3. submit 模式三态验证：参考解必须 AC；仓库骨架（files/ 里的起始代码）必须非 AC。
 *
 * 运行：npx -y bun@1.4.4 run scripts/courses/signals-and-systems-avo/fill_and_verify.ts
 */
import { readFileSync, readdirSync, writeFileSync, existsSync } from "node:fs";
import { join } from "node:path";
import { parseAssignment } from "../../../src/shared/problem.ts";
import type { Problem } from "../../../src/shared/problem.ts";
import { judge, type LoadedProblem } from "../../../judge/src/judge.ts";
import { GoJudge } from "../../../judge/src/sandbox.ts";

const ROOT = join(new URL(".", import.meta.url).pathname, "../../..");
const PACKS_DIR = join(ROOT, "content/oj/assignments/signals-and-systems-avo");
const REFS = join(ROOT, ".staging/signals-and-systems-avo-refs");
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

/** 参考解文件（相对 REFS/<pack>/）与每题的对应关系：所有题都是 <pid>.py */
const REF_FILE = (pid: string) => `${pid}.py`;

async function withRetry<T>(fn: () => Promise<T>, label: string, tries = 6): Promise<T> {
  let last: unknown;
  for (let i = 0; i < tries; i++) {
    try {
      return await fn();
    } catch (e) {
      last = e;
      const msg = String((e as Error)?.message ?? e);
      if (!/resource temporarily unavailable|连不上沙箱/.test(msg)) throw e;
      await new Promise((r) => setTimeout(r, 3000 + i * 4000));
    }
  }
  throw last;
}

let bad = 0;
let filled = 0;
let acCount = 0;
let waCount = 0;

for (const pack of readdirSync(PACKS_DIR)) {
  const dir = join(PACKS_DIR, pack);
  if (!existsSync(join(dir, "assignment.json"))) continue;
  const raw = JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8"));
  const files: Record<string, string> = {};
  for (const f of walk(join(dir, "files"))) files[f] = readFileSync(join(dir, "files", f), "utf8");
  const parsed = parseAssignment(raw, Object.keys(files));
  if (!parsed.ok) {
    console.log(`[校验失败] ${pack}:`, parsed.errors.slice(0, 5).join("; "));
    bad++;
    continue;
  }
  const refPack = join(REFS, pack);
  for (const problem of parsed.value.problems) {
    const flat = `signals-and-systems-avo__${pack}__${problem.id}`;
    const jdPath = join(JUDGE_DATA, `${flat}.json`);
    const jd = JSON.parse(readFileSync(jdPath, "utf8"));
    const fullTests = jd.tests as Problem["tests"];
    const full = { ...problem, tests: fullTests } as Problem;
    const lp: LoadedProblem = { problem: full, files };
    const refSrc = readFileSync(join(refPack, REF_FILE(problem.id)), "utf8");

    // ---- 2. run 模式逐用例回填期望输出（含隐藏用例）----
    for (const c of fullTests.cases as { input: string; output: string }[]) {
      if (c.output) continue; // 已有期望（如 ctest 的 ALL TESTS PASSED）
      const r = await withRetry(
        () => judge(SB, lp, { problem: `${pack}/${problem.id}`, language: "python", files: { [`${problem.id}.py`]: refSrc }, stdin: c.input }, "run"),
        `${pack}/${problem.id} run`,
      );
      if (r.verdict !== "AC" || !r.stdout) {
        console.log(`[回填失败] ${pack}/${problem.id}：run 模式 ${r.verdict}，${String(r.stderr ?? r.message ?? "").slice(0, 200)}`);
        bad++;
        continue;
      }
      c.output = r.stdout;
      filled++;
    }
    // 写回 judge-data（完整用例）
    writeFileSync(jdPath, JSON.stringify({ id: `signals-and-systems-avo/${pack}/${problem.id}`, tests: fullTests }, null, 1) + "\n");
    // 写回公开 assignment.json 的公开用例（隐藏用例保持占位）
    const pubCase = (problem.tests.cases as { input: string; output: string; hidden: boolean }[]).find((c) => !c.hidden);
    const fullPub = (fullTests.cases as { input: string; output: string; hidden: boolean }[]).find((c) => !c.hidden);
    if (pubCase && fullPub) pubCase.output = fullPub.output;

    // ---- 3. 三态验证 ----
    const acRes = await withRetry(
      () => judge(SB, lp, { problem: `${pack}/${problem.id}`, language: "python", files: { [`${problem.id}.py`]: refSrc } }, "submit"),
      `${pack}/${problem.id} AC`,
    );
    if (acRes.verdict === "AC") acCount++;
    else {
      bad++;
      console.log(`[FAIL] ${pack}/${problem.id} 参考解不是 AC：${acRes.verdict}（${acRes.passed}/${acRes.total}）${String(acRes.message ?? "").slice(0, 200)}`);
    }
    const waRes = await withRetry(
      () => judge(SB, lp, { problem: `${pack}/${problem.id}`, language: "python", files: {} }, "submit"),
      `${pack}/${problem.id} WA`,
    );
    if (waRes.verdict !== "AC") waCount++;
    else {
      bad++;
      console.log(`[FAIL] ${pack}/${problem.id} 骨架竟然 AC 了（期望 WA/RE）`);
    }
    console.log(`[PASS] ${pack}/${problem.id}：参考解 ${acRes.verdict}、骨架 ${waRes.verdict}，用例 ${fullTests.cases.length}`);
  }
  // 公开 assignment.json 落盘
  writeFileSync(join(dir, "assignment.json"), JSON.stringify(raw, null, 1) + "\n");
}

console.log(
  bad
    ? `\n${bad} 项不符合期望`
    : `\n全部符合期望：回填期望输出 ${filled} 例；参考解 ${acCount} 题全 AC；骨架 ${waCount} 题全 WA/RE`,
);
process.exit(bad ? 1 : 0);
