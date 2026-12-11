import { createHmac } from "node:crypto";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import type { CaseResult, JudgeRequest, JudgeResult, Verdict } from "../../src/shared/judge";
import type { Language, Problem, UnlockItem } from "../../src/shared/problem";
import { LANGUAGE_SPECS } from "./languages";
import type { RunOutput, Sandbox } from "./sandbox";

/** 题目和它的起始文件（路径 → 内容） */
export interface LoadedProblem {
  problem: Problem;
  files: Record<string, string>;
}

export type Mode = "run" | "submit";

const HARNESS = readFileSync(join(import.meta.dir, "../harness/ok_judge.py"), "utf8");
const HARNESS_NAME = "__hiana_ok_judge.py";
/** testlib.h（checker 特判，故事 10.2）：编译题目自带的 checker 时一起放进沙箱 */
const TESTLIB_H = readFileSync(join(import.meta.dir, "../harness/testlib.h"), "utf8");
const ENV_HARNESS = readFileSync(join(import.meta.dir, "../harness/env_trace.py"), "utf8");
const ENV_HARNESS_NAME = "__hiana_env_trace.py";
const ENV_PROGRAM = "program.py";
const RESULT_MARK = "@@HIANA_RESULT@@";
/** ok 题整体的 CPU 时间上限：一道题有很多条语句，按题目限制的这么多倍给 */
const OK_TIME_FACTOR = 5;
const COMPILE_MEMORY_MB = 1024;

/** 把学员的文件盖到起始文件上：只认题目标了可改的文件，其余一律用起始文件 */
export function mergeFiles(lp: LoadedProblem, submitted: Record<string, string>): Record<string, string> {
  const files = { ...lp.files };
  for (const path of lp.problem.editable) if (typeof submitted[path] === "string") files[path] = submitted[path];
  return files;
}

/** 进沙箱的文件：普通文本 + go-judge 文件缓存引用（二进制起始文件、编译产物） */
export type JudgeFiles = Record<string, string | { cached: string }>;

/** 沙箱重启或淘汰缓存后会返回 File Error，据此清掉失效缓存并重试一次 */
function isFileError(out: RunOutput): boolean {
  return out.status === "error" && /File Error/i.test(out.error ?? "");
}

/** 二进制起始文件（如 CS61C proj2 的 .bin 测试数据，base64: 前缀标记）传进 go-judge 的文件缓存，按缓存编号挂载 */
const binaryCache = new Map<string, Promise<string>>();

async function expandBinary(sb: Sandbox, files: Record<string, string>): Promise<JudgeFiles> {
  const out: JudgeFiles = {};
  for (const [path, content] of Object.entries(files)) {
    if (!content.startsWith("base64:")) {
      out[path] = content;
      continue;
    }
    let p = binaryCache.get(content);
    if (!p) {
      p = sb.upload(path, new Uint8Array(Buffer.from(content.slice(7), "base64"))).catch((e) => {
        binaryCache.delete(content);
        throw e;
      });
      binaryCache.set(content, p);
    }
    out[path] = { cached: await p };
  }
  return out;
}

/** 语言时限倍率：解释型语言（Python、Deno、Lua、Ruby、PHP、OCaml、Perl、Bash）和 JVM（Java）
 *  明显慢于 C/C++，按 OJ 业界通行做法给放宽（Hydro、DMOJ、洛谷的默认倍率都是 Python 3 倍、
 *  Java 2–3 倍；AtCoder 官方无倍率但 ABC 时限 2 秒本就宽松）。
 *  编译成原生代码的（C、C++、Rust、Go、Pascal、Fortran、Haskell、NASM）1 倍。
 *  2026-12-06 用数据集自带的 Python 解在重导后的 ABC 题上实测过倍数（见 docs/practice.md）。 */
const LANG_TIME_FACTOR: Partial<Record<Language, number>> = {
  python: 3,
  java: 3,
  typescript: 3,
  lua: 3,
  ruby: 3,
  php: 3,
  ocaml: 3,
  perl: 3,
  bash: 3,
};

/** 比较输出：忽略每行行尾空白和末尾空行；unordered 时行的顺序无关 */
export function sameOutput(actual: string, expected: string, compare: "exact" | "unordered" | "ci"): boolean {
  const norm = (s: string) => {
    const lines = s.replace(/\r\n/g, "\n").split("\n").map((l) => l.trimEnd());
    while (lines.length && lines[lines.length - 1] === "") lines.pop();
    const out = compare === "unordered" ? lines.sort() : lines;
    return compare === "ci" ? out.map((l) => l.toLowerCase()) : out;
  };
  const a = norm(actual);
  const b = norm(expected);
  return a.length === b.length && a.every((l, i) => l === b[i]);
}

/**
 * 实数特判（故事 10.2）：按空白拆 token，数量相等、每个 token 要么完全相同、
 * 要么都是数字且满足标准 OJ 容差 |x - y| <= epsilon * max(1, |y|)（绝对误差与相对误差兼顾）。
 */
export function sameOutputFloat(actual: string, expected: string, epsilon: number): boolean {
  const a = actual.trim().split(/\s+/).filter(Boolean);
  const b = expected.trim().split(/\s+/).filter(Boolean);
  if (a.length !== b.length) return false;
  for (let i = 0; i < a.length; i++) {
    if (a[i] === b[i]) continue;
    const x = Number(a[i]);
    const y = Number(b[i]);
    if (!Number.isFinite(x) || !Number.isFinite(y) || Math.abs(x - y) > epsilon * Math.max(1, Math.abs(y))) return false;
  }
  return true;
}

function runVerdict(out: RunOutput): Verdict | null {
  switch (out.status) {
    case "ok":
      return null;
    case "tle":
      return "TLE";
    case "mle":
      return "MLE";
    case "ole":
      return "OLE";
    case "exit":
    case "signal":
      return "RE";
    default:
      return "SE";
  }
}

function summarize(cases: CaseResult[], total: number, extra: Partial<JudgeResult> = {}): JudgeResult {
  const firstBad = cases.find((c) => c.verdict !== "AC");
  return {
    verdict: firstBad?.verdict ?? (cases.length === total ? "AC" : "WA"),
    passed: cases.filter((c) => c.verdict === "AC").length,
    total,
    timeMs: Math.max(0, ...cases.map((c) => c.timeMs)),
    memoryKb: Math.max(0, ...cases.map((c) => c.memoryKb)),
    cases,
    ...extra,
  };
}

const systemError = (message: string): JudgeResult => ({ verdict: "SE", passed: 0, total: 0, timeMs: 0, memoryKb: 0, cases: [], message });

/** ok 配置（*.ok）：name 是加密用的作业名，src 是源文件列表 */
function okConfig(files: Record<string, string>): { key: string; src: string[] } | null {
  const path = Object.keys(files).find((p) => p.endsWith(".ok") && !p.includes("/"));
  if (!path) return null;
  try {
    const cfg = JSON.parse(files[path]!) as { name?: string; src?: string[] };
    return cfg.name && cfg.src ? { key: cfg.name, src: cfg.src } : null;
  } catch {
    return null;
  }
}

interface HarnessCase {
  ok: boolean;
  code: string;
  got: string;
  want: string;
  error: string | null;
}
interface HarnessResult {
  total: number;
  passed: number;
  cases: HarnessCase[];
  fatal: string | null;
}

async function judgeOk(sb: Sandbox, lp: LoadedProblem, files: Record<string, string>, question: string): Promise<JudgeResult> {
  const cfg = okConfig(files);
  if (!cfg) return systemError("题目缺少 ok 配置文件（*.ok）");
  const nonce = crypto.randomUUID();
  const out = await sb.run({
    args: ["/usr/bin/python3", HARNESS_NAME, question, cfg.key, ...cfg.src],
    files: { ...files, [HARNESS_NAME]: HARNESS },
    env: [`HIANA_NONCE=${nonce}`],
    cpuMs: lp.problem.timeMs * OK_TIME_FACTOR,
    memoryMb: lp.problem.memoryMb,
  });
  const mark = RESULT_MARK + nonce;
  const line = out.stdout.split("\n").find((l) => l.startsWith(mark));
  const bad = runVerdict(out);
  if (!line) {
    // 没有结果行：超时、内存超限，或者学员代码让进程直接退出了
    const verdict = bad && bad !== "SE" ? bad : out.status === "error" ? "SE" : "RE";
    return { verdict, passed: 0, total: 0, timeMs: out.timeMs, memoryKb: out.memoryKb, cases: [], message: out.error ?? (out.stderr.slice(-4000) || "程序没有正常结束"), stdout: out.stdout.slice(0, 4000) };
  }
  let r: HarnessResult;
  try {
    r = JSON.parse(line.slice(mark.length)) as HarnessResult;
  } catch {
    return systemError("判题结果太长，被截断了。请把这道题和你的代码告诉管理员");
  }
  if (!r.fatal && r.total === 0) return systemError(`题目 ${question} 里没有找到可以运行的用例`);
  const printed = out.stdout.slice(0, out.stdout.indexOf(mark)).trim();
  if (r.fatal) {
    const verdict: Verdict = /SyntaxError|IndentationError/.test(r.fatal) ? "CE" : "RE";
    return { verdict, passed: 0, total: r.total, timeMs: out.timeMs, memoryKb: out.memoryKb, cases: [], message: r.fatal, stdout: printed || undefined };
  }
  const cases: CaseResult[] = r.cases.map((c, i) => ({
    index: i + 1,
    verdict: c.ok ? "AC" : c.error ? "RE" : "WA",
    timeMs: 0,
    memoryKb: 0,
    hidden: false,
    input: c.code,
    expected: c.want,
    actual: c.got,
    message: c.error ?? undefined,
  }));
  const res = summarize(cases, r.total, { stdout: printed || undefined });
  res.timeMs = out.timeMs;
  res.memoryKb = out.memoryKb;
  return res;
}

/** testlib checker 编译产物缓存：题号 → go-judge 文件缓存编号（Promise 去重，沙箱重启自动重建） */
const checkerBin = new Map<string, Promise<string>>();

async function getCheckerBin(sb: Sandbox, problemId: string, path: string, src: string): Promise<string> {
  let p = checkerBin.get(problemId);
  if (!p) {
    p = (async () => {
      const out = await sb.run({
        args: ["/usr/bin/g++", "-O2", "-std=c++17", "-o", "checker", path],
        files: { [path]: src, "testlib.h": TESTLIB_H },
        cpuMs: 30_000,
        memoryMb: COMPILE_MEMORY_MB,
        keep: ["checker"],
      });
      const id = out.cached["checker"];
      if (out.status !== "ok" || !id) throw new Error(`checker 编译失败：${out.stderr.slice(0, 2000) || (out.error ?? "")}`);
      return id;
    })().catch((e) => {
      checkerBin.delete(problemId);
      throw e;
    });
    checkerBin.set(problemId, p);
  }
  return p;
}

/**
 * 用题目自带的 testlib checker 判一个用例（故事 10.2，PRD 决定 33）：
 * checker 源码在题目的起始文件里（files/，公开），编译一次缓存；每个用例把
 * input / actual(ouf) / expected(ans) 写成三个文件按 testlib 约定顺序交给 checker，
 * 退出码 0 算 AC，其余算 WA（testlib 的 3 号退出且带 FAIL 是 checker 自身出错，报 SE）。
 */
async function runTestlibChecker(
  sb: Sandbox,
  problemId: string,
  lp: LoadedProblem,
  check: { path: string; timeMs: number },
  input: string,
  expected: string,
  actual: string,
): Promise<{ verdict: Verdict; message?: string }> {
  const src = lp.files[check.path];
  if (src === undefined) return { verdict: "SE", message: `题目缺少 checker 源文件 ${check.path}` };
  try {
    const runOnce = async (bin: string) =>
      sb.run({
        // testlib registerTestlibCmd 约定：argv[1]=inf, argv[2]=ouf(选手输出), argv[3]=ans(标程答案)
        args: ["/w/checker", "input.txt", "output.txt", "answer.txt"],
        files: { checker: { cached: bin }, "input.txt": input, "output.txt": actual, "answer.txt": expected },
        cpuMs: check.timeMs,
        memoryMb: 256,
      });
    let bin = await getCheckerBin(sb, problemId, check.path, src);
    let out = await runOnce(bin);
    if (isFileError(out)) {
      checkerBin.delete(problemId);
      bin = await getCheckerBin(sb, problemId, check.path, src);
      out = await runOnce(bin);
    }
    // checker 的退出码是 testlib 协议（0=AC，1=WA，2=PE，3=FAIL），不能按学员程序的非零退出码判 RE；
    // 只有沙箱层异常（error / 信号 / 超时超限）或协议外的退出码才算判题系统错误。
    if (out.status === "error") return { verdict: "SE", message: out.error };
    if (out.status === "signal" || out.status === "tle" || out.status === "mle" || out.status === "ole")
      return { verdict: "SE", message: `checker 运行异常（${out.status}）：${out.stderr.slice(0, 500)}` };
    if (out.exitCode === 0) return { verdict: "AC" };
    if (out.exitCode === 3 && /FAIL/i.test(out.stderr)) return { verdict: "SE", message: `checker 出错：${out.stderr.slice(0, 1000)}` };
    if (out.exitCode === 1 || out.exitCode === 2) return { verdict: "WA", message: out.stderr.slice(0, 500) || undefined };
    return { verdict: "SE", message: `checker 异常退出（码 ${out.exitCode}）：${out.stderr.slice(0, 500)}` };
  } catch (e) {
    return { verdict: "SE", message: (e as Error).message.startsWith("checker ") ? (e as Error).message : `checker 执行出错：${(e as Error).message}` };
  }
}

async function judgeIo(sb: Sandbox, lp: LoadedProblem, files: Record<string, string>, req: JudgeRequest, mode: Mode): Promise<JudgeResult> {
  const { problem } = lp;
  if (problem.tests.kind !== "io") return systemError("题目不是输入输出题");
  const spec = LANGUAGE_SPECS[req.language];
  if (!spec) return systemError(`暂不支持 ${req.language}`);
  const main = problem.editable.find((p) => p.endsWith(spec.main.slice(spec.main.lastIndexOf(".")))) ?? spec.main;
  const runFiles: Record<string, string | { cached: string }> = { ...files };
  const toRelease: string[] = [];
  try {
    if (spec.compile) {
      const c = spec.compile(main);
      const out = await sb.run({ args: c.args, files, cpuMs: spec.compileMs ?? problem.timeMs, memoryMb: COMPILE_MEMORY_MB, keep: [c.output] });
      const id = out.cached[c.output];
      if (out.status !== "ok" || !id) {
        if (out.status === "error") return systemError(out.error ?? "编译时沙箱出错");
        return { verdict: "CE", passed: 0, total: 0, timeMs: 0, memoryKb: 0, cases: [], message: (out.stderr || out.stdout).slice(0, 8000) };
      }
      toRelease.push(id);
      runFiles[c.output] = { cached: id };
    }
    const memoryMb = problem.memoryMb + (spec.extraMemoryMb ?? 0);
    const args = spec.run(main, problem.memoryMb);
    // 本题对该语言的 CPU 时限（解释型语言按倍率放宽）
    const limitMs = problem.timeMs * (LANG_TIME_FACTOR[req.language] ?? 1);
    // 「运行」且自带输入：只跑这一次，不判对错
    if (mode === "run" && req.stdin !== undefined) {
      const out = await sb.run({ args, files: runFiles, stdin: req.stdin, cpuMs: limitMs, memoryMb });
      const bad = runVerdict(out);
      return { verdict: bad ?? "AC", passed: 0, total: 0, timeMs: out.timeMs, memoryKb: out.memoryKb, cases: [], stdout: out.stdout, stderr: out.stderr, message: out.error };
    }
    const all = problem.tests.cases;
    const picked = mode === "run" ? all.filter((c) => !c.hidden) : all;
    const check = problem.tests.checker;
    const cases: CaseResult[] = [];
    for (const [i, c] of picked.entries()) {
      const out = await sb.run({ args, files: runFiles, stdin: c.input, cpuMs: limitMs, memoryMb });
      const bad = runVerdict(out);
      let verdict: Verdict;
      let seMessage: string | undefined;
      if (bad) verdict = bad;
      else if (check?.kind === "float") verdict = sameOutputFloat(out.stdout, c.output, check.epsilon) ? "AC" : "WA";
      else if (check?.kind === "testlib") {
        const r = await runTestlibChecker(sb, problem.id, lp, check, c.input, c.output, out.stdout);
        verdict = r.verdict;
        seMessage = r.message;
      } else verdict = sameOutput(out.stdout, c.output, problem.tests.compare) ? "AC" : "WA";
      // 隐藏用例一律不带报错信息：学员程序可以故意把隐藏输入打进 stderr（打印后抛异常），
      // 报错原样返回就等于把隐藏测试泄露给学员（2026-12-06 评审实测复现）。testlib checker 的报错同理，
      // 它通常还会写出标准答案。
      const message = c.hidden
        ? undefined
        : verdict === "RE"
          ? out.stderr.slice(-4000)
          : verdict === "SE"
            ? (seMessage ?? out.error)
            : undefined;
      cases.push({
        index: i + 1,
        verdict,
        timeMs: out.timeMs,
        memoryKb: out.memoryKb,
        hidden: c.hidden,
        ...(c.hidden ? {} : { input: c.input.slice(0, 4000), expected: c.output.slice(0, 4000), actual: out.stdout.slice(0, 4000) }),
        ...(message ? { message } : {}),
      });
      if (verdict !== "AC") break;
    }
    return summarize(cases, picked.length);
  } finally {
    if (toRelease.length) await sb.release(toRelease);
  }
}

/** ok 的加密：hmac(md5, key=作业名, msg=文字) */
export function okLock(key: string, text: string): string {
  return createHmac("md5", key).update(text).digest("hex");
}

/** JUnit 判题用的 jar（judge/jars/，来自 Berkeley-CS61B/library-sp26 官方依赖仓库，© 各自的开源许可）。
 *  判题服务第一次判 JUnit 题时把它们传进 go-judge 的文件缓存，之后所有判题复用。 */
const JUNIT_JARS = [
  "algs4.jar", "apiguardian-api-1.1.2.jar", "checker-qual-3.13.0.jar", "failureaccess-1.0.1.jar",
  "gson-2.10.jar", "guava-30.1.1-android.jar", "hamcrest-core-1.3.jar", "jh61b.jar", "junit-4.13.2.jar",
  "junit-jupiter-api-5.9.1.jar", "junit-jupiter-engine-5.9.1.jar", "junit-platform-commons-1.9.1.jar",
  "junit-platform-engine-1.9.1.jar", "junit-platform-launcher-1.9.1.jar", "opentest4j-1.2.0.jar", "truth-1.1.3.jar",
  "junit-vintage-engine-5.9.1.jar", // 官方 proj0 的 TestParticleSimulator 是 JUnit 4 写法，平台要靠 vintage 引擎跑它
  "junit-jupiter-params-5.9.1.jar", // hw08 的 TestMyHashMapBuckets 用 @MethodSource 参数化
  "proj2a.jar", // proj4cd 骨架的 NGramMap.java 引用官方 StaffNGramMap
  // proj4（NGordnet）编译要的官方依赖（library-sp26）：web 框架 spark、日志门面、画图 xchart
  "spark-core-2.9.4.jar", "slf4j-api-2.0.0.jar", "xchart-3.8.2.jar",
];
const JUNIT_RUNNER_NAME = "HianaJUnitRunner.java";
const JUNIT_RUNNER_SRC = readFileSync(join(import.meta.dir, "../harness/HianaJUnitRunner.java"), "utf8");
/** 一次 JUnit 判题至少给这么多 CPU 时间（javac 编译 + JVM 启动 + 跑测试类） */
const JUNIT_MIN_MS = 20_000;
const JUNIT_EXTRA_MB = 256;

let junitJars: Promise<Record<string, { cached: string }>> | null = null;

function ensureJunitJars(sb: Sandbox): Promise<Record<string, { cached: string }>> {
  if (junitJars) return junitJars;
  junitJars = (async () => {
    const files: Record<string, { cached: string }> = {};
    const uploaded: string[] = [];
    try {
      for (const jar of JUNIT_JARS) {
        const id = await sb.upload(jar, new Uint8Array(readFileSync(join(import.meta.dir, "../jars", jar))));
        uploaded.push(id);
        files[jar] = { cached: id };
      }
      return files;
    } catch (e) {
      sb.release(uploaded).catch(() => undefined);
      throw e;
    }
  })().catch((e) => {
    junitJars = null;
    throw e;
  });
  return junitJars;
}

interface JUnitCase {
  name: string;
  ok: boolean;
  error: string | null;
}
interface JUnitResult {
  total: number;
  passed: number;
  cases: JUnitCase[];
  fatal: string | null;
}

/** JUnit 作业（CS61B）：把学员文件和官方测试类一起编译，在沙箱里真跑官方测试，一个 @Test 方法算一个用例 */
async function judgeJunit(sb: Sandbox, lp: LoadedProblem, files: Record<string, string>, classes: readonly string[]): Promise<JudgeResult> {
  const nonce = crypto.randomUUID();
  const cp = JUNIT_JARS.map((j) => `/w/${j}`).join(":");
  // 一次沙箱运行做完：编译 /w 下全部 .java（学员 + 官方测试 + 判题入口），再跑 runner；nonce 通过 stdin 传给 runner
  const script =
    "cd /w && mkdir -p /w/out && " +
    `/usr/bin/javac -encoding UTF-8 -J-Xmx512m -cp '${cp}' -d /w/out $(find /w -name '*.java' ! -path '/w/out/*') && ` +
    `/usr/bin/java -Xmx${lp.problem.memoryMb}m -Xss64m -cp "/w/out:${cp}" HianaJUnitRunner ${classes.join(" ")}`;
  const runOnce = (jars: Record<string, { cached: string }>) =>
    sb.run({
      args: ["/bin/bash", "-c", script],
      files: { ...files, [JUNIT_RUNNER_NAME]: JUNIT_RUNNER_SRC, ...jars },
      stdin: `${nonce}\n`,
      cpuMs: Math.max(lp.problem.timeMs * OK_TIME_FACTOR, JUNIT_MIN_MS),
      memoryMb: lp.problem.memoryMb + JUNIT_EXTRA_MB,
    });
  let out = await runOnce(await ensureJunitJars(sb));
  if (isFileError(out)) {
    junitJars = null;
    out = await runOnce(await ensureJunitJars(sb));
  }
  const mark = RESULT_MARK + nonce;
  const line = out.stdout.split("\n").findLast((l) => l.startsWith(mark));
  const bad = runVerdict(out);
  if (!line) {
    // 没有结果行：先看超时/内存/输出超限，再看 javac 报错
    if (bad && bad !== "RE" && bad !== "SE") {
      return { verdict: bad, passed: 0, total: 0, timeMs: out.timeMs, memoryKb: out.memoryKb, cases: [], message: out.error ?? (out.stderr.slice(-4000) || "程序没有正常结束") };
    }
    const compileError = /error:|错误:/.test(out.stderr);
    const verdict: Verdict = compileError ? "CE" : out.status === "error" ? "SE" : "RE";
    return { verdict, passed: 0, total: 0, timeMs: out.timeMs, memoryKb: out.memoryKb, cases: [], message: out.error ?? (out.stderr.slice(-4000) || "程序没有正常结束") };
  }
  let r: JUnitResult;
  try {
    r = JSON.parse(line.slice(mark.length)) as JUnitResult;
  } catch {
    return systemError("判题结果太长，被截断了。请把这道题和你的代码告诉管理员");
  }
  if (r.fatal) return { verdict: "RE", passed: 0, total: r.total, timeMs: out.timeMs, memoryKb: out.memoryKb, cases: [], message: r.fatal };
  if (r.total === 0) return systemError(`测试类 ${classes.join("、")} 里没有找到测试方法`);
  const cases: CaseResult[] = r.cases.map((c, i) => ({
    index: i + 1,
    verdict: c.ok ? "AC" : "WA",
    timeMs: 0,
    memoryKb: 0,
    hidden: false,
    input: c.name,
    expected: c.ok ? "通过官方测试" : "通过官方测试",
    actual: c.ok ? "通过" : (c.error ?? "没通过").split("\n")[0],
    message: c.error ?? undefined,
  }));
  const res = summarize(cases, r.total);
  res.timeMs = out.timeMs;
  res.memoryKb = out.memoryKb;
  return res;
}

/** Venus 模拟器（CS61C 的 RISC-V 汇编题）：官方 Venus 是 Java 程序（kvakil/venus 的 CS61C 构建，
 *  judge/jars/venus.jar），第一次判题时传进 go-judge 的文件缓存，之后所有判题复用。
 *  退出码：程序正常结束 0（ecall 10 / 17 都算正常）；汇编错误、运行时错误、调用约定违规都是 255——
 *  汇编错误（Could not assemble program）算 CE，官方调用约定检查器（-cc）的违规报告算 WA，
 *  其余（模拟器错误）算 RE。判法与 CS61C 官方一致：java -jar venus.jar [-cc] <文件>。 */
const VENUS_JAR = "venus.jar";
const VENUS_MIN_MS = 20_000;
const VENUS_EXTRA_MB = 384;

let venusJarId: Promise<string> | null = null;

function ensureVenus(sb: Sandbox): Promise<string> {
  if (venusJarId) return venusJarId;
  const bytes = new Uint8Array(readFileSync(join(import.meta.dir, "../jars", VENUS_JAR)));
  venusJarId = sb.upload(VENUS_JAR, bytes).catch((e) => {
    venusJarId = null;
    throw e;
  });
  return venusJarId;
}

async function judgeVenus(sb: Sandbox, lp: LoadedProblem, files: Record<string, string>, mode: Mode): Promise<JudgeResult> {
  const t = lp.problem.tests;
  if (t.kind !== "venus") return systemError("题目不是 Venus 汇编题");
  if (files[t.entry] === undefined) return systemError(`起始文件里没有 ${t.entry}`);
  const runOnce = (jar: string) =>
    sb.run({
      args: ["/usr/bin/java", "-jar", `/w/${VENUS_JAR}`, "-ms", String(t.maxSteps), ...(t.cc ? ["-cc"] : []), t.entry],
      files: { ...files, [VENUS_JAR]: { cached: jar } },
      cpuMs: Math.max(lp.problem.timeMs * OK_TIME_FACTOR, VENUS_MIN_MS),
      memoryMb: lp.problem.memoryMb + VENUS_EXTRA_MB,
    });
  let out = await runOnce(await ensureVenus(sb));
  if (isFileError(out)) {
    venusJarId = null;
    out = await runOnce(await ensureVenus(sb));
  }
  const bad = runVerdict(out);
  if (out.status === "error") return systemError(out.error ?? "Venus 运行时沙箱出错");
  if (bad && bad !== "RE") return { verdict: bad, passed: 0, total: 0, timeMs: out.timeMs, memoryKb: out.memoryKb, cases: [], message: out.error ?? out.stderr.slice(-2000) };
  // 「运行」不判对错，把程序输出原样带回去
  if (mode === "run") return { verdict: bad === "RE" ? "RE" : "AC", passed: 0, total: 0, timeMs: out.timeMs, memoryKb: out.memoryKb, cases: [], stdout: out.stdout, stderr: out.stderr, message: out.error };
  if (out.exitCode !== 0) {
    const stderr = out.stderr.slice(-4000);
    const stdout = out.stdout.slice(0, 4000);
    // 汇编不过 = 编译错误（javac 报错算 CE 的同款口径）
    if (/Could not assemble program|AssemblerError/.test(out.stdout + out.stderr)) return { verdict: "CE", passed: 0, total: 0, timeMs: out.timeMs, memoryKb: out.memoryKb, cases: [], message: stderr || stdout };
    // 官方调用约定检查器（-cc）的违规报告：程序本身可能跑对了，但官方判法要求违规清零
    if (out.stderr.includes("[CC Violation]")) return { verdict: "WA", passed: 0, total: 1, timeMs: out.timeMs, memoryKb: out.memoryKb, cases: [{ index: 1, verdict: "WA", timeMs: 0, memoryKb: 0, hidden: false, input: "官方调用约定检查器（venus -cc）", expected: "没有调用约定违规（Found 0 warnings）", actual: out.stdout.slice(0, 4000) || "程序没有正常结束", message: stderr || undefined }] };
    return { verdict: "RE", passed: 0, total: 0, timeMs: out.timeMs, memoryKb: out.memoryKb, cases: [], message: stderr || "程序没有正常结束" };
  }
  const ok = t.compare === "ci" ? sameOutput(out.stdout, t.output, "ci") : sameOutput(out.stdout, t.output, "exact");
  return {
    verdict: ok ? "AC" : "WA",
    passed: ok ? 1 : 0,
    total: 1,
    timeMs: out.timeMs,
    memoryKb: out.memoryKb,
    cases: [{ index: 1, verdict: ok ? "AC" : "WA", timeMs: 0, memoryKb: 0, hidden: false, input: "程序的标准输出", expected: t.output.slice(0, 4000), actual: out.stdout.slice(0, 4000) }],
  };
}

/** C 官方测试（CS61C lab02）：学员可改的 .c 文件和官方测试文件（自带 main）一起用 gcc
 *  编译运行。通过 = 退出码 0 且每个用例的标准输出和期望一致；官方测试用 assert / 非零返回
 *  表示失败，所以退出码非 0 一律算 WA（报错信息来自 assert / 官方测试自己的打印）。 */
async function judgeCtest(sb: Sandbox, lp: LoadedProblem, files: Record<string, string>, req: JudgeRequest, mode: Mode): Promise<JudgeResult> {
  const { problem } = lp;
  const t = problem.tests;
  if (t.kind !== "ctest") return systemError("题目不是 C 官方测试题");
  const sources = [...new Set([...problem.editable.filter((f) => f.endsWith(".c")), ...t.testFiles])].filter((f) => !t.exclude.includes(f));
  if (!sources.length) return systemError("题目没有要编译的 C 文件");
  const toRelease: string[] = [];
  try {
    const out = await sb.run({
      args: ["/usr/bin/gcc", ...t.cflags, "-o", "/w/main", ...sources.map((s) => `/w/${s}`)],
      files,
      cpuMs: 10_000,
      memoryMb: COMPILE_MEMORY_MB,
      keep: ["main"],
    });
    const id = out.cached["main"];
    if (out.status !== "ok" || !id) {
      if (out.status === "error") return systemError(out.error ?? "编译时沙箱出错");
      return { verdict: "CE", passed: 0, total: 0, timeMs: out.timeMs, memoryKb: out.memoryKb, cases: [], message: (out.stderr || out.stdout).slice(0, 8000) };
    }
    toRelease.push(id);
    const runFiles = { ...files, main: { cached: id } };
    const memoryMb = problem.memoryMb + 32;
    const limitMs = problem.timeMs;
    // 「运行」且自带输入：只跑这一次，不判对错
    if (mode === "run" && req.stdin !== undefined) {
      const r = await sb.run({ args: ["/w/main"], files: runFiles, stdin: req.stdin, cpuMs: limitMs, memoryMb });
      const bad = runVerdict(r);
      return { verdict: bad ?? "AC", passed: 0, total: 0, timeMs: r.timeMs, memoryKb: r.memoryKb, cases: [], stdout: r.stdout, stderr: r.stderr, message: r.error };
    }
    const all = t.cases;
    const picked = mode === "run" ? all.filter((c) => !c.hidden) : all;
    const cases: CaseResult[] = [];
    for (const [i, c] of picked.entries()) {
      const r = await sb.run({ args: ["/w/main", ...c.args], files: runFiles, stdin: c.input, cpuMs: limitMs, memoryMb });
      let verdict: Verdict;
      if (r.status === "tle" || r.status === "mle" || r.status === "ole") verdict = r.status.toUpperCase() as "TLE" | "MLE" | "OLE";
      else if (r.status === "signal") verdict = "RE"; // 段错误、assert 中止等信号挂掉
      else if (r.status === "exit") verdict = "WA"; // 官方测试用非零返回表示没通过
      else if (t.compare === "contains") verdict = r.stdout.includes(c.output) ? "AC" : "WA";
      else verdict = sameOutput(r.stdout, c.output, t.compare) ? "AC" : "WA";
      const message = c.hidden ? undefined : verdict === "AC" ? undefined : (r.stderr.slice(-4000) || r.error);
      cases.push({
        index: i + 1,
        verdict,
        timeMs: r.timeMs,
        memoryKb: r.memoryKb,
        hidden: c.hidden,
        ...(c.hidden ? {} : { input: c.input.slice(0, 4000), expected: c.output.slice(0, 4000), actual: r.stdout.slice(0, 4000) }),
        ...(message ? { message } : {}),
      });
      if (verdict !== "AC") break;
    }
    return summarize(cases, picked.length);
  } finally {
    if (toRelease.length) await sb.release(toRelease);
  }
}

/** 官方测试脚本（CS61C proj2：官方 Python 单元测试在沙箱里跑，官方测试的退出码就是判定）。
 *  venus 填官方框架约定的 venus.jar 路径（判题把缓存的官方 jar 放过去）。 */
async function judgeOtest(sb: Sandbox, lp: LoadedProblem, files: Record<string, string>, mode: Mode): Promise<JudgeResult> {
  const t = lp.problem.tests;
  if (t.kind !== "otest") return systemError("题目不是官方测试脚本题");
  // 官方测试带的二进制数据文件（base64: 标记）传进 go-judge 文件缓存再挂载
  const runOnce = async () => {
    const runFiles: JudgeFiles = await expandBinary(sb, files);
    if (t.venus) runFiles[t.venus] = { cached: await ensureVenus(sb) };
    return sb.run({
      args: t.command,
      files: runFiles,
      cpuMs: Math.max(lp.problem.timeMs * OK_TIME_FACTOR, 20_000),
      memoryMb: lp.problem.memoryMb + VENUS_EXTRA_MB,
    });
  };
  let out = await runOnce();
  if (isFileError(out)) {
    binaryCache.clear();
    if (t.venus) venusJarId = null;
    out = await runOnce();
  }
  if (out.status === "error") return systemError(out.error ?? "官方测试运行时沙箱出错");
  const bad = out.status === "tle" || out.status === "mle" || out.status === "ole" ? out.status.toUpperCase() as "TLE" | "MLE" | "OLE" : null;
  if (mode === "run") return { verdict: bad ?? "AC", passed: 0, total: 0, timeMs: out.timeMs, memoryKb: out.memoryKb, cases: [], stdout: out.stdout, stderr: out.stderr, message: out.error };
  if (bad) return { verdict: bad, passed: 0, total: 1, timeMs: out.timeMs, memoryKb: out.memoryKb, cases: [{ index: 1, verdict: bad, timeMs: 0, memoryKb: 0, hidden: false, input: t.command.join(" "), actual: (out.stdout + out.stderr).slice(0, 4000) }] };
  const failed = out.status === "signal" ? "RE" : out.exitCode !== 0 ? "WA" : t.output && !out.stdout.includes(t.output) ? "WA" : null;
  return {
    verdict: failed ?? "AC",
    passed: failed ? 0 : 1,
    total: 1,
    timeMs: out.timeMs,
    memoryKb: out.memoryKb,
    cases: [{ index: 1, verdict: failed ?? "AC", timeMs: 0, memoryKb: 0, hidden: false, input: t.command.join(" "), expected: t.output?.slice(0, 4000) ?? "官方测试全部通过（退出码 0）", actual: (out.stdout + out.stderr).slice(0, 4000) }],
  };
}

/**
 * 预测输出题：学员按顺序填每个空，和官方加密的答案比对。不运行代码。
 * 每个空是一个用例；看不到正确答案（是加密的），只告诉对错。
 */
export function judgeWwpd(lp: LoadedProblem, files: Record<string, string>, answers: readonly string[]): JudgeResult {
  const cfg = okConfig(files);
  const items: UnlockItem[] = lp.problem.unlock ?? [];
  if (!cfg || !items.length) return systemError("题目缺少预测输出的内容");
  const cases: CaseResult[] = [];
  const push = (ok: boolean, input: string, actual: string) =>
    cases.push({ index: cases.length + 1, verdict: ok ? "AC" : "WA", timeMs: 0, memoryKb: 0, hidden: false, input, actual, expected: ok ? actual : "（答案是加密的，再想一想）" });
  for (const it of items) {
    if (it.type === "choice") {
      // ok 客户端给选择题算哈希前先把空白归一（client/utils/format.py 的 normalize）
      const a = (answers[cases.length] ?? "").trim();
      push(!!a && okLock(cfg.key, a.split(/\s+/).join(" ")) === it.answer, it.question, a);
      continue;
    }
    for (const step of it.steps)
      for (const w of step.want) {
        if (!w.hash) continue;
        const a = (answers[cases.length] ?? "").trim();
        push(!!a && okLock(cfg.key, a) === w.hash, step.code, a);
      }
  }
  return summarize(cases, cases.length);
}

/** 环境图里的一帧（判题服务跑出来的，或学员填的） */
export interface EnvFrame {
  name: string;
  parent: string | null;
  bindings: Record<string, string>;
  ret: string | null;
}

/** 值的比较口径：去掉多余空白；字符串引号可写可不写；函数只比名字（func f(x) [parent=Global] 写成 func f 也算对，lambda 写 λ 或 lambda 都行） */
export function normalizeEnvValue(v: string | null | undefined): string {
  let t = (v ?? "").trim().replace(/\s+/g, " ");
  const fn = /^func\s+([^\s(\[]+)/i.exec(t);
  if (fn) return `func ${fn[1] === "lambda" ? "λ" : fn[1]}`;
  if (/^(['"]).*\1$/.test(t)) t = t.slice(1, -1);
  return t;
}
const normalizeFrameName = (n: string | null | undefined) => {
  const t = (n ?? "").trim();
  return t === "lambda" ? "λ" : t;
};
const normalizeParent = (p: string | null | undefined) => {
  const t = (p ?? "").trim();
  return /^global$/i.test(t) ? "Global" : t.toLowerCase();
};

/** 学员填的一帧（answers 里的一项是一帧的 JSON）；格式不对的当作空帧 */
export function parseEnvAnswer(raw: string | undefined): EnvFrame {
  try {
    const o = JSON.parse(raw ?? "") as Partial<EnvFrame> & { bindings?: unknown };
    const bindings: Record<string, string> = {};
    if (Array.isArray(o.bindings)) for (const b of o.bindings) if (Array.isArray(b) && typeof b[0] === "string" && b[0].trim()) bindings[b[0].trim()] = String(b[1] ?? "");
    if (o.bindings && !Array.isArray(o.bindings) && typeof o.bindings === "object") for (const [k, v] of Object.entries(o.bindings)) if (k.trim()) bindings[k.trim()] = String(v ?? "");
    return { name: String(o.name ?? ""), parent: o.parent == null ? null : String(o.parent), bindings, ret: o.ret == null || o.ret === "" ? null : String(o.ret) };
  } catch {
    return { name: "", parent: null, bindings: {}, ret: null };
  }
}

/** 一帧对不对；不对时说哪里不对，不给出正确答案（和预测输出题一样） */
export function compareEnvFrame(truth: EnvFrame, mine: EnvFrame, isGlobal: boolean): string[] {
  const wrong: string[] = [];
  if (!isGlobal) {
    if (normalizeFrameName(mine.name) !== normalizeFrameName(truth.name)) wrong.push("帧名（被调用的函数）不对");
    if (normalizeParent(mine.parent) !== normalizeParent(truth.parent)) wrong.push("父帧不对");
  }
  const names = new Set([...Object.keys(truth.bindings), ...Object.keys(mine.bindings)]);
  for (const n of [...names].sort()) {
    if (!(n in mine.bindings)) wrong.push(`少了名字 ${n}`);
    else if (!(n in truth.bindings)) wrong.push(`这一帧里没有名字 ${n}`);
    else if (normalizeEnvValue(mine.bindings[n]) !== normalizeEnvValue(truth.bindings[n])) wrong.push(`${n} 绑定的值不对`);
  }
  if (!isGlobal && normalizeEnvValue(mine.ret) !== normalizeEnvValue(truth.ret)) wrong.push("返回值不对");
  return wrong;
}

async function judgeEnv(sb: Sandbox, lp: LoadedProblem, answers: readonly string[]): Promise<JudgeResult> {
  const t = lp.problem.tests;
  if (t.kind !== "envdiagram") return systemError("题目缺少环境图的程序");
  const nonce = crypto.randomUUID();
  const out = await sb.run({
    args: ["/usr/bin/python3", ENV_HARNESS_NAME, ENV_PROGRAM],
    files: { [ENV_PROGRAM]: t.code, [ENV_HARNESS_NAME]: ENV_HARNESS },
    env: [`HIANA_NONCE=${nonce}`],
    cpuMs: lp.problem.timeMs * OK_TIME_FACTOR,
    memoryMb: lp.problem.memoryMb,
  });
  const mark = RESULT_MARK + nonce;
  const line = out.stdout.split("\n").find((l) => l.startsWith(mark));
  if (!line) return systemError(`环境图的程序没有跑完：${out.error ?? out.stderr.slice(-2000)}`);
  let truth: EnvFrame[];
  try {
    truth = (JSON.parse(line.slice(mark.length)) as { frames: EnvFrame[] }).frames;
  } catch {
    return systemError("环境图判题结果被截断或格式损坏。请把这道题告诉管理员");
  }
  const cases: CaseResult[] = truth.map((f, i) => {
    const label = i === 0 ? "全局帧 Global" : `f${i}: ${f.name}`;
    const wrong = i < answers.length ? compareEnvFrame(f, parseEnvAnswer(answers[i]), i === 0) : ["这一帧还没有画"];
    return { index: i + 1, verdict: wrong.length ? "WA" : "AC", timeMs: 0, memoryKb: 0, hidden: false, input: i === 0 ? label : `第 ${i} 个函数帧（f${i}）`, actual: wrong.length ? wrong.join("；") : "对", expected: wrong.length ? "（看不到标准答案，按提示再想一想）" : "对" };
  });
  if (answers.length > truth.length) {
    cases.push({ index: cases.length + 1, verdict: "WA", timeMs: 0, memoryKb: 0, hidden: false, input: "多出来的帧", actual: `多画了 ${answers.length - truth.length} 个帧`, expected: `一共 ${truth.length - 1} 个函数帧` });
  }
  return summarize(cases, cases.length);
}

export async function judge(sb: Sandbox, lp: LoadedProblem, req: JudgeRequest, mode: Mode): Promise<JudgeResult> {
  if (!lp.problem.languages.includes(req.language)) return systemError(`这道题不能用 ${req.language}`);
  const files = mergeFiles(lp, req.files);
  if (lp.problem.kind === "wwpd") return judgeWwpd(lp, files, req.answers ?? []);
  if (lp.problem.kind === "envdiagram") return judgeEnv(sb, lp, req.answers ?? []);
  const t = lp.problem.tests;
  if (t.kind === "envdiagram") return systemError("环境图的 tests 只能用在环境图题上");
  return t.kind === "ok" ? judgeOk(sb, lp, files, t.question)
    : t.kind === "junit" ? judgeJunit(sb, lp, files, t.classes)
    : t.kind === "venus" ? judgeVenus(sb, lp, files, mode)
    : t.kind === "ctest" ? judgeCtest(sb, lp, files, req, mode)
    : t.kind === "otest" ? judgeOtest(sb, lp, files, mode)
    : judgeIo(sb, lp, files, req, mode);
}
