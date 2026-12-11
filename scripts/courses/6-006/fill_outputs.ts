/**
 * 6-006 站内 OJ 作业包：期望输出回填（判题沙箱内生成期望）。
 *
 *   1. parseAssignment 校验各作业包；
 *   2. 对每道题的每个用例（公开 + 隐藏），把参考解（.staging/6-006-refs/，不进仓库）经
 *      judge() 的 run 模式（带 stdin）在 go-judge 沙箱 http://127.0.0.1:5050 实跑，
 *      返回的 stdout 即期望输出——期望输出天然在判题沙箱内生成；
 *   3. 回填写两处：assignment.json 的公开用例 output（学员可见样例），以及
 *      .local/judge-data/6-006__<作业>__<题>.json 的完整 tests（公开 + 隐藏全文，判题用）；
 *      assignment.json 里隐藏用例保持 input/output 全空占位。
 *   4. 每题的第一个公开用例连跑 3 次要求逐字节一致（确定性检查），失败即退出不落盘。
 *
 * 运行：npx -y bun@1.4.4 run scripts/courses/6-006/fill_outputs.ts
 */
import { readdirSync, readFileSync, writeFileSync, existsSync, mkdirSync } from "node:fs";
import { join } from "node:path";
import { parseAssignment } from "../../../src/shared/problem";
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

async function runRef(lp: LoadedProblem, refFile: string, stdin: string) {
  const content = readFileSync(refFile, "utf8");
  let last: Awaited<ReturnType<typeof judge>>;
  for (let attempt = 1; ; attempt++) {
    try {
      last = await judge(SB, { ...lp, files: { ...lp.files, [lp.problem.editable[0]]: content } }, {
        problem: "fill", language: "python", files: { [lp.problem.editable[0]]: content }, stdin,
      }, "run");
      break;
    } catch (e) {
      if (attempt < 3) continue; // 沙箱偶发 fork 失败，重试
      throw e;
    }
  }
  return last!;
}

let bad = 0;
for (const pack of PACKS) {
  const dir = join(PACKS_DIR, pack);
  const raw = JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8"));
  const parsed = parseAssignment(raw, walk(join(dir, "files")));
  if (!parsed.ok) {
    console.log(`[FAIL] ${pack} 校验: ${parsed.errors.slice(0, 5).join("; ")}`);
    bad++;
    continue;
  }
  for (const problem of parsed.value.problems) {
    const spec = problem.tests as { kind: string; cases: { input: string; output: string; hidden: boolean }[] };
    if (spec.kind !== "io") throw new Error("非 io 题");
    const refFile = join(REFS, pack, problem.editable[0]);
    const lp: LoadedProblem = {
      problem: { ...problem, tests: spec } as LoadedProblem["problem"],
      files: Object.fromEntries(walk(join(dir, "files")).map((f) => [f, readFileSync(join(dir, "files", f), "utf8")])),
    };
    // 确定性：第一个公开用例连跑 3 次
    const first = spec.cases.find((c) => !c.hidden)!;
    const runs: string[] = [];
    for (let i = 0; i < 3; i++) {
      const r = await runRef(lp, refFile, first.input);
      if (r.verdict !== "AC") throw new Error(`${pack}/${problem.id} 参考解运行失败：${r.verdict} ${r.stderr?.slice(0, 300)}`);
      runs.push(r.stdout ?? "");
    }
    if (new Set(runs).size !== 1) throw new Error(`${pack}/${problem.id} 参考解输出不确定`);
    // 全部用例实跑回填
    const full = { kind: "io", compare: "exact", cases: [] as { input: string; output: string; hidden: boolean }[] };
    for (const c of spec.cases) {
      const r = await runRef(lp, refFile, c.input);
      if (r.verdict !== "AC") throw new Error(`${pack}/${problem.id} 用例运行失败：${r.verdict} ${r.stderr?.slice(0, 300)}`);
      full.cases.push({ input: c.input, output: r.stdout ?? "", hidden: c.hidden });
    }
    // 写 judge-data（完整 tests）
    const flat = `6-006__${pack}__${problem.id}`;
    if (!existsSync(JDATA)) mkdirSync(JDATA, { recursive: true });
    writeFileSync(join(JDATA, `${flat}.json`), JSON.stringify({ id: `6-006/${pack}/${problem.id}`, tests: full }, null, 1));
    // 回填 assignment.json 公开用例 output
    const pubIdx = new Map<number, string>();
    spec.cases.forEach((c, i) => { if (!c.hidden) pubIdx.set(i, full.cases[i].output); });
    const rawProblems = raw.problems as { id: string; tests: { cases: { output: string; hidden: boolean }[] } }[];
    const rawP = rawProblems.find((p) => p.id === problem.id)!;
    rawP.tests.cases.forEach((c: { output: string; hidden: boolean }, i: number) => {
      if (!c.hidden) c.output = pubIdx.get(i)!;
    });
    console.log(`[回填] ${pack}/${problem.id}: 用例 ${full.cases.length}（公开 ${pubIdx.size}），输出 ${full.cases.reduce((n, c) => n + c.output.length, 0)} 字节`);
  }
  writeFileSync(join(dir, "assignment.json"), JSON.stringify(raw, null, 1));
}
console.log(bad ? `${bad} 个包校验失败` : "全部回填完成");
process.exit(bad ? 1 : 0);
