/**
 * mit6-824 站内 OJ 作业包：生成 + 判题实测。
 *
 * 用法（仓库根目录，需本机沙箱 127.0.0.1:5050 在跑）：
 *   npx -y bun@1.4.4 scripts/courses/mit6-824/judge-check.mts
 *
 * 做四件事：
 *  1. 读 scripts/courses/mit6-824/oj/<lab>.json 模板（题面、提示齐全，cases 里 output 留空）；
 *  2. 把参考解（.staging/mit6-824-refs/<lab>/<problem>/main.go，不进仓库）在沙箱里真机实跑，
 *     用实际输出填成 cases[].output（期望输出必须由参考解实跑得出）；
 *     全部用例（含隐藏）再与 pycheck.py 的独立 Python 实现逐例比对（三方互证）；
 *  3. 写出 content/oj/assignments/mit6-824/<lab>/assignment.json 并过 parseAssignment
 *     ——只写公开用例；隐藏用例只做内部验证并存档 .staging，不进公开仓库；
 *  4. 实测判题：参考解提交 → 必须全部 AC；骨架（起始代码）提交 → 必须不是 AC。
 */
import { readFileSync, writeFileSync, readdirSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { join } from "node:path";
import { Problem, parseAssignment, type ProblemInput } from "../../../src/shared/problem";
import { judge, type LoadedProblem } from "../../../judge/src/judge";
import { GoJudge } from "../../../judge/src/sandbox";

const ROOT = join(import.meta.dir, "../../..");
const OJ = join(ROOT, "scripts/courses/mit6-824/oj");
const REFS = join(ROOT, ".staging/mit6-824-refs");
const OUT = join(ROOT, "content/oj/assignments/mit6-824");
const sb = new GoJudge(process.env.SANDBOX_URL ?? "http://127.0.0.1:5050");

/** 沙箱是多代理共用的，偶发进程额度不足（newosproc / EAGAIN）或文件缓存失效；重试这几类瞬时错误 */
async function withRetry<T>(fn: () => Promise<T>, what: string, attempts = 8): Promise<T> {
  let last: unknown;
  for (let i = 1; i <= attempts; i++) {
    try {
      return await fn();
    } catch (e) {
      last = e;
      const msg = String((e as Error).message ?? e);
      if (!/newosproc|failed to create new OS thread|errno=11|File Error|fetch failed|resource temporarily unavailable|fork\/exec/i.test(msg)) throw e;
      console.log(`    （${what} 第 ${i} 次遇到沙箱瞬时错误，重试…）`);
      await new Promise((r) => setTimeout(r, 3000 * i));
    }
  }
  throw last;
}

/** 作业 files/ 目录里的起始文件（骨架） */
function skeletonFiles(lab: string): Record<string, string> {
  const dir = join(OUT, lab, "files");
  const files: Record<string, string> = {};
  for (const f of readdirSync(dir)) files[f] = readFileSync(join(dir, f), "utf8");
  return files;
}

async function runAll(problem: ProblemInput, files: Record<string, string>, mode: "run" | "submit") {
  const lp: LoadedProblem = { problem: Problem.parse(problem), files };
  return judge(sb, lp, { problem: `mit6-824/${problem.id}`, language: "go", files: {} }, mode);
}

async function main() {
  let totalProblems = 0;
  let acCount = 0;
  for (const lab of ["lab1-mr", "lab2-raft", "lab3-kv"]) {
    const tpl = JSON.parse(readFileSync(join(OJ, `${lab}.json`), "utf8"));
    const skel = skeletonFiles(lab);
    const problems: ProblemInput[] = [];
    for (const p0 of tpl.problems) {
      const editable = p0.editable[0];
      const ref = readFileSync(join(REFS, lab, p0.id, "main.go"), "utf8");
      // 展开 inputFile 引用的隐藏用例
      const cases = p0.tests.cases.map((c: any) => {
        if (c.inputFile) return { input: readFileSync(join(ROOT, c.inputFile), "utf8"), output: "", hidden: true };
        return { input: c.input, output: "", hidden: false };
      });
      const prob: ProblemInput = { ...p0, tests: { kind: "io", cases } };
      problems.push(prob);
      totalProblems++;

      // 1) 参考解逐用例在「运行」模式下实跑（带 stdin 时返回完整 stdout），
      //    收集真实输出作为期望输出（judge 的 submit 模式首错即停、隐藏用例不回传，不能用来收集）。
      const refFiles = { ...skel, [editable]: ref };
      const outputs: string[] = [];
      for (const c of cases) {
        const r = await withRetry(async () => {
          const r = await judge(
            sb,
            { problem: Problem.parse({ ...prob, tests: { kind: "io", cases: [{ input: c.input, output: "" }] } }), files: refFiles },
            { problem: `mit6-824/${p0.id}`, language: "go", files: {}, stdin: c.input },
            "run",
          );
          const transient = r.verdict === "CE" && /newosproc|failed to create new OS thread|errno=11|resource temporarily unavailable|fork\/exec/i.test(r.message ?? "");
          if (transient) throw new Error(`transient sandbox: ${(r.message ?? "").slice(0, 200)}`);
          if (r.verdict === "SE") throw new Error(`${p0.id}: 运行阶段系统错误 ${r.message}`);
          if (r.verdict !== "AC") throw new Error(`${p0.id}: 参考解运行异常 verdict=${r.verdict}\n${(r.message ?? r.stderr ?? "").slice(0, 1500)}`);
          return r;
        }, `${p0.id} 运行`);
        outputs.push(r.stdout ?? "");
      }
      // 全部用例（含隐藏）与独立 Python 实现互证；公开样例再额外核对模板里的 wantPy
      for (const [i, c] of cases.entries()) {
        const p = spawnSync("python3", [join(REFS, "pycheck.py"), "expect", p0.id], { input: c.input, encoding: "utf8" });
        if (p.status !== 0) throw new Error(`${p0.id} 用例 ${i}: pycheck 异常\n${p.stderr}`);
        if (p.stdout !== outputs[i])
          throw new Error(`${p0.id} 用例 ${i}：参考解输出与独立 Python 复核不一致\n  ref: ${JSON.stringify(outputs[i])}\n  py : ${JSON.stringify(p.stdout)}`);
        if (!c.hidden) {
          const wantPy = p0.tests.cases[i].wantPy;
          if (wantPy !== undefined && outputs[i] !== wantPy)
            throw new Error(`${p0.id} 公开样例 ${i}：与模板 wantPy 不一致\n  ref: ${JSON.stringify(outputs[i])}\n  tpl: ${JSON.stringify(wantPy)}`);
        }
      }
      // 2) 填期望输出；隐藏用例的期望输出存档到 .staging（不进仓库）
      for (const [i, c] of cases.entries()) c.output = outputs[i];
      writeFileSync(
        join(REFS, lab, p0.id, "expected.json"),
        JSON.stringify(cases.map((c: any) => ({ input: c.input, output: c.output, hidden: !!c.hidden })), null, 1),
      );
      console.log(`  ${p0.id}: ${cases.length} 用例，参考解实跑与 Python 复核全部一致`);
    }

    // 3) 写出作业包并校验——只写公开用例（隐藏测试不进公开仓库，仅存档 .staging）
    const publicProblems = problems.map((p) => ({
      ...p,
      tests: { kind: "io", cases: ((p.tests as { cases: any[] }).cases).filter((c) => !c.hidden).map((c) => ({ input: c.input, output: c.output })) },
    }));
    const assignment = { ...tpl.assignment, problems: publicProblems };
    const dir = join(OUT, lab);
    const listed = readdirSync(join(dir, "files"));
    const parsed = parseAssignment(assignment, listed);
    if (!parsed.ok) throw new Error(`${lab}: parseAssignment 失败\n${parsed.errors.join("\n")}`);
    writeFileSync(join(dir, "assignment.json"), JSON.stringify(assignment, null, 1) + "\n");
    console.log(`  ✔ ${lab}/assignment.json 写出（${publicProblems.reduce((n, p) => n + p.tests.cases.length, 0)} 个公开用例），parseAssignment 通过`);

    // 4) 实测判题
    for (const p of problems) {
      const refFiles = { ...skel, [p.editable[0]]: readFileSync(join(REFS, lab, p.id, "main.go"), "utf8") };
      const rRef = await withRetry(async () => {
        const r = await runAll(p, refFiles, "submit");
        if (r.verdict === "CE" && /newosproc|failed to create new OS thread|errno=11|resource temporarily unavailable|fork\/exec/i.test(r.message ?? ""))
          throw new Error(`transient sandbox: ${(r.message ?? "").slice(0, 200)}`);
        return r;
      }, `${p.id} 参考解`);
      if (rRef.verdict === "AC") {
        acCount++;
        console.log(`  ✔ 参考解 ${p.id}: AC（${rRef.passed}/${rRef.total} 用例）`);
      } else {
        console.log(`  ✘ 参考解 ${p.id}: ${rRef.verdict}（${rRef.passed}/${rRef.total}）`);
        const bad = rRef.cases.find((c) => c.verdict !== "AC");
        if (bad) console.log(`      第 ${bad.index} 用例：期望 ${JSON.stringify((bad.expected ?? "").slice(0, 120))} 实际 ${JSON.stringify((bad.actual ?? "").slice(0, 120))}`);
      }
      const rSkel = await withRetry(async () => {
        const r = await runAll(p, skel, "submit");
        if (r.verdict === "CE" && /newosproc|failed to create new OS thread|errno=11|resource temporarily unavailable|fork\/exec/i.test(r.message ?? ""))
          throw new Error(`transient sandbox: ${(r.message ?? "").slice(0, 200)}`);
        return r;
      }, `${p.id} 骨架`);
      if (rSkel.verdict !== "AC") {
        console.log(`  ✔ 骨架 ${p.id}: ${rSkel.verdict}（骨架不得 AC，${rSkel.passed}/${rSkel.total}）`);
      } else {
        throw new Error(`骨架 ${p.id} 竟然 AC 了：公开用例区分度不足`);
      }
    }
  }
  console.log(`\n判题实测：${acCount}/${totalProblems} 道题参考解 AC，骨架全部不通过`);
  if (acCount !== totalProblems) throw new Error("有参考解没有 AC，见上");
}

await main();
