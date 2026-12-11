/**
 * nju-softwareanalysis 期望输出回填：参考解在判题沙箱（go-judge，127.0.0.1:5050）里逐用例实跑，
 * stdout 写回 .local/judge-data 的完整判题数据与公开 assignment.json 的公开用例。
 * 「期望输出必须在判题沙箱里生成」——不在宿主机生成。
 *
 * 用法（仓库根）：npx -y bun@1.4.4 scripts/courses/nju-softwareanalysis/fill_outputs.mts
 */
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { GoJudge } from "../../../judge/src/sandbox";

const ROOT = new URL("../../../", import.meta.url).pathname;
const COURSE_DIR = join(ROOT, "content/oj/assignments/nju-softwareanalysis");
const REF_DIR = join(ROOT, ".staging/nju-softwareanalysis-refs");
const JUDGE_DATA_DIR = join(ROOT, ".local/judge-data");
const SANDBOX = process.env.SANDBOX_URL ?? "http://127.0.0.1:5050";

const sb = new GoJudge(SANDBOX);

async function runPython(src: string, stdin: string): Promise<{ ok: boolean; stdout: string; stderr: string }> {
  const out = await sb.run({
    args: ["/usr/bin/python3", "main.py"],
    files: { "main.py": src },
    stdin,
    cpuMs: 10_000,
    memoryMb: 256,
  });
  if (out.status !== "ok") throw new Error(`沙箱运行失败：${out.status} ${out.error ?? out.stderr.slice(-500)}`);
  return { ok: true, stdout: out.stdout, stderr: out.stderr };
}

let filled = 0;
let casesTotal = 0;
const problems: string[] = [];

for (const pkg of ["a1-dataflow", "a2-constant", "a3-interprocedural", "a4-pointer", "a5-security"]) {
  const pkgDir = join(COURSE_DIR, pkg);
  const assign = JSON.parse(readFileSync(join(pkgDir, "assignment.json"), "utf8")) as {
    problems: { id: string; editable: string[]; tests: { cases: { input: string; output: string; hidden: boolean }[] } }[];
  };
  for (const prob of assign.problems) {
    const ref = readFileSync(join(REF_DIR, `${prob.id}.py`), "utf8");
    const flat = `nju-softwareanalysis__${pkg}__${prob.id}`;
    const jdPath = join(JUDGE_DATA_DIR, `${flat}.json`);
    const jd = JSON.parse(readFileSync(jdPath, "utf8")) as { tests: { cases: { input: string; output: string; hidden: boolean }[] } };
    // 逐用例实跑参考解，期望输出 = 沙箱 stdout
    for (const c of jd.tests.cases) {
      const r = await runPython(ref, c.input);
      if (r.stderr.trim()) throw new Error(`${prob.id} 参考解报 stderr：${r.stderr.slice(-400)}\n输入：${c.input.slice(0, 200)}`);
      if (!r.stdout.trim()) throw new Error(`${prob.id} 参考解输出为空，输入：${c.input.slice(0, 200)}`);
      c.output = r.stdout;
      casesTotal++;
    }
    writeFileSync(jdPath, JSON.stringify(jd, null, 1));
    // 公开 assignment.json 只回填非隐藏用例
    for (const c of assign.problems.find((p) => p.id === prob.id)!.tests.cases) {
      if (!c.hidden) {
        const full = jd.tests.cases.find((x) => x.input === c.input)!;
        c.output = full.output;
      }
    }
    filled += jd.tests.cases.filter((c) => !c.hidden).length;
    problems.push(`${pkg}/${prob.id}: ${jd.tests.cases.length} 用例`);
  }
  writeFileSync(join(pkgDir, "assignment.json"), JSON.stringify(assign, null, 1));
}

console.log(problems.join("\n"));
console.log(`\n回填完成：${problems.length} 题、${casesTotal} 个用例的期望输出全部由沙箱实跑生成（公开 ${filled} 个进仓库）。`);
