import { EXEC_MEMORY_MB, EXEC_TIME_MS, type ExecRequest, type ExecResult } from "../../src/shared/judge";
import { LANGUAGE_SPECS } from "./languages";
import type { Sandbox } from "./sandbox";

/** 编译最多用的内存（与 judge.ts 对齐，满足 rustc / ghc -O2 等重型编译器需求） */
const COMPILE_MEMORY_MB = 1024;

/** 「运行」任意代码（不判对错）：有编译的先编译，再带上输入运行一次。
 *  语言怎么编译、怎么运行全部由 judge/src/languages.ts 的 LANGUAGE_SPECS 决定（和判题同一套）。 */
export async function exec(sb: Sandbox, req: ExecRequest): Promise<ExecResult> {
  const files: Record<string, string> = req.files;
  const main = req.main;
  const spec = LANGUAGE_SPECS[req.language];
  if (!spec) throw new Error(`不支持的语言：${req.language}`);
  let run: string[];
  let cached: Record<string, { cached: string }> = {};
  let memoryMb = EXEC_MEMORY_MB + (spec.extraMemoryMb ?? 0);
  const toRelease: string[] = [];

  const compile = async (args: string[], output: string, cpuMs: number): Promise<ExecResult | null> => {
    const out = await sb.run({ args, files, cpuMs, memoryMb: COMPILE_MEMORY_MB, keep: [output] });
    const id = out.cached[output];
    if (out.status !== "ok" || !id) {
      if (id) toRelease.push(id);
      const status = out.status === "error" ? "error" : "ce";
      return { status, exitCode: out.exitCode, timeMs: out.timeMs, memoryKb: out.memoryKb, stdout: "", stderr: "", compileOutput: (out.stderr || out.stdout || out.error || "编译失败").slice(0, 16_000) };
    }
    toRelease.push(id);
    cached = { [output]: { cached: id } };
    return null;
  };

  try {
    if (spec.compile) {
      const c = spec.compile(main);
      const failed = await compile(c.args, c.output, spec.compileMs ?? 10_000);
      if (failed) return failed;
    }
    run = spec.run(main, EXEC_MEMORY_MB);
    const out = await sb.run({ args: run, files: { ...files, ...cached }, stdin: req.stdin, cpuMs: EXEC_TIME_MS, memoryMb });
    return { status: out.status, exitCode: out.exitCode, timeMs: out.timeMs, memoryKb: out.memoryKb, stdout: out.stdout, stderr: out.error ? `${out.stderr}\n${out.error}`.trim() : out.stderr };
  } finally {
    if (toRelease.length) await sb.release(toRelease).catch(() => undefined);
  }
}
