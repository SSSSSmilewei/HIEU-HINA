/**
 * CS149 站内作业包：判题端到端（fill + verify）。
 * 1. parseAssignment 校验 4 个作业包；
 * 2. io 题逐用例以参考解（.staging/cs149-refs/）judge run 模式在真实沙箱实跑，
 *    把 stdout 回填为期望输出（assignment.json 公开用例 + .local/judge-data 完整用例）；
 *    ctest 题（OpenMP）期望输出固定为 ALL TESTS PASSED，无需回填；
 * 3. submit 模式三态验证：参考解 AC（多线程题连跑 2 次都须 AC，抓偶发竞态）；
 *    仓库骨架必须非 AC。
 *
 * 运行：npx -y bun@1.4.4 run scripts/courses/cs149/fill_and_verify.ts
 */
import { readFileSync, readdirSync, writeFileSync, existsSync } from "node:fs";
import { join } from "node:path";
import { parseAssignment, TestSpec } from "../../../src/shared/problem.ts";
import type { Problem } from "../../../src/shared/problem.ts";
import { judge, type LoadedProblem } from "../../../judge/src/judge.ts";
import { GoJudge } from "../../../judge/src/sandbox.ts";

const ROOT = join(new URL(".", import.meta.url).pathname, "../../..");
const PACKS_DIR = join(ROOT, "content/oj/assignments/cs149");
const REFS = join(ROOT, ".staging/cs149-refs");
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

/** 参考解文件名（.staging/cs149-refs/<pack>/ 下）与题号的对应 */
const REF_FILES: Record<string, string> = {
  "mandelbrot-static-threads": "mandelbrot-static.cpp",
  "mandelbrot-dynamic-atomic": "mandelbrot-dynamic.cpp",
  "spin-lock-ttas": "spin-lock.cpp",
  "task-graph-scheduler": "task-graph.cpp",
  "bounded-queue-condvar": "bounded-queue.cpp",
  "parallel-scan": "parallel-scan.cpp",
  "stream-compaction": "stream-compaction.cpp",
  "pagerank-parallel": "pagerank.cpp",
  "bfs-frontier": "bfs-levels.cpp",
  "openmp-mandelbrot": "mandelbrot_omp.c",
};

async function withRetry<T>(fn: () => Promise<T>, tries = 6): Promise<T> {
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
    const isCtest = problem.tests.kind === "ctest";
    const ext = isCtest ? ".c" : ".cpp";
    const lang = isCtest ? "c" : "cpp";
    const flat = `cs149__${pack}__${problem.id}`;
    const jdPath = join(JUDGE_DATA, `${flat}.json`);
    const jd = JSON.parse(readFileSync(jdPath, "utf8"));
    // 判题数据必须过 zod（补 exclude 等默认字段）——裸 JSON 直接喂 judge() 会 TypeError（踩过的坑）
    const spec = TestSpec.safeParse(jd.tests);
    if (!spec.success) {
      console.log(`[判题数据坏] ${flat}：${spec.error.issues[0]?.message}`);
      bad++;
      continue;
    }
    const fullTests = spec.data as Problem["tests"];
    const full = { ...problem, tests: fullTests } as Problem;
    const lp: LoadedProblem = { problem: full, files };
    const refSrc = readFileSync(join(refPack, REF_FILES[problem.id] ?? `${problem.id}${ext}`), "utf8");

    if (!isCtest) {
      // ---- 2. run 模式逐用例回填期望输出 ----
      for (const c of (fullTests as { cases: { input: string; output: string }[] }).cases) {
        if (c.output) continue;
        const r = await withRetry(() =>
          judge(SB, lp, { problem: `${pack}/${problem.id}`, language: lang, files: { [`${problem.id}${ext}`]: refSrc }, stdin: c.input }, "run"));
        if (r.verdict !== "AC" || !r.stdout) {
          console.log(`[回填失败] ${pack}/${problem.id}：run ${r.verdict}，${String(r.stderr ?? r.message ?? "").slice(0, 200)}`);
          bad++;
          continue;
        }
        c.output = r.stdout;
        filled++;
      }
      writeFileSync(jdPath, JSON.stringify({ id: `cs149/${pack}/${problem.id}`, tests: fullTests }, null, 1) + "\n");
      const pubCase = (problem.tests as { cases: { output: string; hidden: boolean }[] }).cases.find((c) => !c.hidden);
      const fullPub = (fullTests as { cases: { output: string; hidden: boolean }[] }).cases.find((c) => !c.hidden);
      if (pubCase && fullPub) pubCase.output = fullPub.output;
    }

    // ---- 3. 三态验证：参考解 AC（跑 2 次抓偶发）+ 骨架非 AC ----
    let acOk = true;
    const acVerdicts: string[] = [];
    for (let i = 0; i < 2; i++) {
      const acRes = await withRetry(() =>
        judge(SB, lp, { problem: `${pack}/${problem.id}`, language: lang, files: { [`${problem.id}${ext}`]: refSrc } }, "submit"));
      acVerdicts.push(acRes.verdict);
      if (acRes.verdict !== "AC") {
        acOk = false;
        console.log(`[FAIL] ${pack}/${problem.id} 参考解第 ${i + 1} 次提交 ${acRes.verdict}（${acRes.passed}/${acRes.total}）${String(acRes.message ?? "").slice(0, 200)}`);
      }
    }
    if (acOk) acCount++;
    else bad++;
    const waRes = await withRetry(() =>
      judge(SB, lp, { problem: `${pack}/${problem.id}`, language: lang, files: {} }, "submit"));
    if (waRes.verdict !== "AC") waCount++;
    else {
      bad++;
      console.log(`[FAIL] ${pack}/${problem.id} 骨架竟然 AC（期望 WA/RE）`);
    }
    console.log(`[PASS] ${pack}/${problem.id}：参考解 ${acVerdicts.join("+")}、骨架 ${waRes.verdict}，用例 ${(fullTests as { cases: unknown[] }).cases.length}`);
  }
  writeFileSync(join(dir, "assignment.json"), JSON.stringify(raw, null, 1) + "\n");
}

console.log(
  bad
    ? `\n${bad} 项不符合期望`
    : `\n全部符合期望：回填期望输出 ${filled} 例；参考解 ${acCount} 题全 AC（各跑 2 次）；骨架 ${waCount} 题全 WA/RE`,
);
process.exit(bad ? 1 : 0);
