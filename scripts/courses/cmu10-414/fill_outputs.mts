/**
 * cmu10-414 期望输出回填：参考解在判题沙箱（go-judge，127.0.0.1:5050）逐用例实跑，
 * stdout 写回 .local/judge-data 的完整判题数据与公开 assignment.json 的公开用例。
 * python 题直接跑；cpp 题（blocked-matmul、im2col-conv 的 C++ 参考解）编译一次缓存后逐用例跑。
 * im2col-conv 的期望输出以 python 参考解为准，C++ 参考解随后在 verify 里对拍（两语言必须同结果）。
 *
 * 用法（仓库根）：npx -y bun@1.4.4 scripts/courses/cmu10-414/fill_outputs.mts
 */
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { GoJudge } from "../../../judge/src/sandbox";

const ROOT = new URL("../../../", import.meta.url).pathname;
const COURSE_DIR = join(ROOT, "content/oj/assignments/cmu10-414");
const REF_DIR = join(ROOT, ".staging/cmu10-414-refs");
const JUDGE_DATA_DIR = join(ROOT, ".local/judge-data");
const SANDBOX = process.env.SANDBOX_URL ?? "http://127.0.0.1:5050";

const sb = new GoJudge(SANDBOX);
let compileCacheId: string | null = null;

async function runPython(src: string, stdin: string): Promise<string> {
  const out = await sb.run({
    args: ["/usr/bin/python3", "main.py"],
    files: { "main.py": src },
    stdin,
    cpuMs: 15_000,
    memoryMb: 256,
  });
  if (out.status !== "ok") throw new Error(`python 运行失败：${out.status} ${out.error ?? out.stderr.slice(-600)}`);
  if (out.stderr.trim()) throw new Error(`参考解 stderr：${out.stderr.slice(-400)}\n输入：${stdin.slice(0, 160)}`);
  return out.stdout;
}

async function compileCpp(src: string): Promise<string> {
  const out = await sb.run({
    args: ["/usr/bin/g++", "-O2", "-std=c++17", "-o", "main", "main.cpp"],
    files: { "main.cpp": src },
    cpuMs: 20_000,
    memoryMb: 1024,
    keep: ["main"],
  });
  if (out.status !== "ok" || !out.cached["main"]) {
    throw new Error(`cpp 编译失败：${(out.stderr || out.error || "").slice(-600)}`);
  }
  return out.cached["main"]!;
}

async function runCpp(binId: string, stdin: string): Promise<string> {
  const out = await sb.run({
    args: ["/w/main"],
    files: { main: { cached: binId } },
    stdin,
    cpuMs: 10_000,
    memoryMb: 256,
  });
  if (out.status !== "tle" && out.status !== "ok" && out.status !== "exit") {
    throw new Error(`cpp 运行异常：${out.status} ${out.error ?? out.stderr.slice(-400)}`);
  }
  if (out.status !== "ok") throw new Error(`cpp 退出状态 ${out.status}：${out.stderr.slice(-400)}`);
  return out.stdout;
}

const PACKAGES = ["hw0-softmax", "hw1-autodiff", "hw2-nn-library", "hw3-ndarray", "hw4-kernels"];
const CPP_REFS: Record<string, string> = { "blocked-matmul": "blocked-matmul.cpp", "im2col-conv": "im2col-conv.cpp" };

let casesTotal = 0;
let publicFilled = 0;
const lines: string[] = [];

for (const pkg of PACKAGES) {
  const assign = JSON.parse(readFileSync(join(COURSE_DIR, pkg, "assignment.json"), "utf8")) as {
    problems: { id: string; languages: string[]; editable: string[]; tests: { cases: { input: string; output: string; hidden: boolean }[] } }[];
  };
  for (const prob of assign.problems) {
    const jdPath = join(JUDGE_DATA_DIR, `cmu10-414__${pkg}__${prob.id}.json`);
    const jd = JSON.parse(readFileSync(jdPath, "utf8")) as { tests: { cases: { input: string; output: string; hidden: boolean }[] } };
    const pyRefPath = join(REF_DIR, `${prob.id}.py`);
    const hasPy = prob.languages.includes("python");
    const pyRef = hasPy ? readFileSync(pyRefPath, "utf8") : null;
    let binId: string | null = null;
    if (prob.languages.includes("cpp")) {
      binId = await compileCpp(readFileSync(join(REF_DIR, CPP_REFS[prob.id]), "utf8"));
    }
    for (const c of jd.tests.cases) {
      const pyOut = hasPy ? await runPython(pyRef!, c.input) : null;
      if (pyOut !== null && !pyOut.trim()) {
        throw new Error(`${prob.id} python 参考解输出为空`);
      }
      let expected: string;
      if (hasPy && binId) {
        const cppOut = await runCpp(binId, c.input);
        if (cppOut !== pyOut) throw new Error(`${prob.id} 两语言参考解输出不一致（python 与 cpp 必须逐字节相同）`);
        expected = pyOut;
      } else if (binId) {
        expected = await runCpp(binId, c.input);
        if (!expected.trim()) throw new Error(`${prob.id} cpp 参考解输出为空`);
      } else {
        expected = pyOut!;
      }
      c.output = expected;
      casesTotal++;
    }
    if (binId) {
      await sb.release([binId]);
    }
    writeFileSync(jdPath, JSON.stringify(jd, null, 1));
    for (const c of assign.problems.find((p) => p.id === prob.id)!.tests.cases) {
      if (!c.hidden) {
        c.output = jd.tests.cases.find((x) => x.input === c.input)!.output;
        publicFilled++;
      }
    }
    lines.push(`${pkg}/${prob.id}: ${jd.tests.cases.length} 用例${binId && hasPy ? "（python 与 cpp 参考解已对拍一致）" : binId ? "（cpp 参考解）" : ""}`);
  }
  writeFileSync(join(COURSE_DIR, pkg, "assignment.json"), JSON.stringify(assign, null, 1));
}

console.log(lines.join("\n"));
console.log(`\n回填完成：${lines.length} 题、${casesTotal} 个用例期望输出由沙箱实跑生成（公开 ${publicFilled} 个进仓库）。`);
