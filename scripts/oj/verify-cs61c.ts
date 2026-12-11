/**
 * 端到端判题验证（新增 CS61C OJ 题）：
 *   1. parseAssignment 校验 8 份作业包；
 *   2. 直接调 judge/src/judge.ts 的 judge()（连本地 go-judge 沙箱 http://127.0.0.1:5050）：
 *      参考解（.staging/cs61c-refs/，不进仓库）必须 AC；官方骨架必须 WA。
 *
 * 运行：npx -y bun@1.4.4 run scripts/oj/verify-cs61c.ts
 */
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { parseAssignment } from "../../src/shared/problem";
import { judge, type LoadedProblem } from "../../judge/src/judge";
import { GoJudge } from "../../judge/src/sandbox";

const ROOT = join(new URL(".", import.meta.url).pathname, "../..");
const PACKS_DIR = join(ROOT, "content/oj/assignments/cs61c");
const REFS = join(ROOT, ".staging/cs61c-refs");
const SB = new GoJudge("http://127.0.0.1:5050");

interface Case {
  pack: string;
  problem: string;
  file: string; // 学员提交的（可改）文件
  from: string; // 参考解 / 官方骨架
  expect: "AC" | "WA";
}

const CASES: Case[] = [
  { pack: "lab07", problem: "simd-sums", file: "ex1.c", from: join(REFS, "lab07/ex1.c"), expect: "AC" },
  { pack: "lab07", problem: "simd-sums", file: "ex1.c", from: join(PACKS_DIR, "lab07/files/ex1.c"), expect: "WA" },
  { pack: "lab07", problem: "openmp-dotp", file: "ex2.c", from: join(REFS, "lab07/ex2.c"), expect: "AC" },
  { pack: "lab07", problem: "openmp-dotp", file: "ex2.c", from: join(PACKS_DIR, "lab07/files/ex2.c"), expect: "WA" },
  { pack: "cache-lab", problem: "transpose-blocking", file: "transpose.c", from: join(REFS, "lab07cache/transpose.c"), expect: "AC" },
  { pack: "cache-lab", problem: "transpose-blocking", file: "transpose.c", from: join(PACKS_DIR, "cache-lab/files/transpose.c"), expect: "WA" },
];

function walk(dir: string, base = ""): string[] {
  const out: string[] = [];
  for (const name of readdirSync(dir, { withFileTypes: true })) {
    const rel = base ? `${base}/${name.name}` : name.name;
    if (name.isDirectory()) out.push(...walk(join(dir, name.name), rel));
    else out.push(rel);
  }
  return out;
}

// ---- 1. parseAssignment 校验全部 8 份 ----
let bad = 0;
for (const pack of readdirSync(PACKS_DIR)) {
  const dir = join(PACKS_DIR, pack);
  const raw = JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8"));
  const names = walk(join(dir, "files"));
  const r = parseAssignment(raw, names);
  if (!r.ok) {
    bad++;
    console.log(`[校验失败] cs61c/${pack}:`, r.errors.slice(0, 3).join("; "), r.errors.length > 3 ? `（共 ${r.errors.length} 条）` : "");
  } else {
    console.log(`[校验通过] cs61c/${pack}: ${raw.problems.length} 题`);
  }
}
if (bad) process.exit(1);

// ---- 2. 实跑判题 ----
let failed = 0;
for (const c of CASES) {
  const dir = join(PACKS_DIR, c.pack);
  const raw = JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8"));
  const parsed = parseAssignment(raw, walk(join(dir, "files")));
  if (!parsed.ok) {
    console.log(`[缺题] ${c.pack}/${c.problem}: 校验失败`, parsed.errors.slice(0, 2).join("; "));
    failed++;
    continue;
  }
  const problem = parsed.value.problems.find((p) => p.id === c.problem);
  if (!problem) {
    console.log(`[缺题] ${c.pack}/${c.problem}`);
    failed++;
    continue;
  }
  const files: Record<string, string> = {};
  for (const f of walk(join(dir, "files"))) files[f] = readFileSync(join(dir, "files", f), "utf8");
  const lp: LoadedProblem = { problem, files };
  const submitted = { [c.file]: readFileSync(c.from, "utf8") };
  const result = await judge(SB, lp, { problem: `cs61c/${c.pack}/${c.problem}`, language: "c", files: submitted }, "submit");
  const ok = result.verdict === c.expect;
  if (!ok) failed++;
  console.log(
    `[${ok ? "PASS" : "FAIL"}] cs61c/${c.pack}/${c.problem} <- ${c.from.includes(".staging") ? "参考解" : "官方骨架"}: ` +
      `${result.verdict}（期望 ${c.expect}）用例 ${result.passed}/${result.total}` +
      (result.message ? `，信息：${String(result.message).slice(0, 150).replaceAll("\n", " | ")}` : ""),
  );
}
console.log(failed ? `\n${failed} 个用例不符合期望` : "\n全部判题用例符合期望（参考解 AC、骨架 WA）");
process.exit(failed ? 1 : 0);
