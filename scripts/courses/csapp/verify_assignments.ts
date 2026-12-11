/**
 * 端到端判题验证（CSAPP 站内作业包）：
 *   1. parseAssignment 校验 6 个作业包；
 *   2. 直接调 judge/src/judge.ts 的 judge()（连本地 go-judge 沙箱 http://127.0.0.1:5050）：
 *      参考解（.staging/csapp-refs/，不进仓库）必须 AC；仓库骨架必须 WA。
 *
 * 运行：npx -y bun@1.4.4 run scripts/courses/csapp/verify_assignments.ts
 */
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { parseAssignment } from "../../../src/shared/problem";
import { judge, type LoadedProblem } from "../../../judge/src/judge";
import { GoJudge } from "../../../judge/src/sandbox";

const ROOT = join(new URL(".", import.meta.url).pathname, "../../..");
const PACKS_DIR = join(ROOT, "content/oj/assignments/csapp");
const REFS = join(ROOT, ".staging/csapp-refs");
const SB = new GoJudge("http://127.0.0.1:5050");

/** pack → { 题号: 参考解文件名 }（路径相对 .staging/csapp-refs/<pack>/） */
const REF_FILES: Record<string, Record<string, string>> = {
  datalab: { bitxor: "bits.c", tmin: "bits.c", istmax: "bits.c", alloddbits: "bits.c", negate: "bits.c", isasciidigit: "bits.c", conditional: "bits.c", islessorequal: "bits.c", logicalneg: "bits.c", howmanybits: "bits.c", floatscale2: "bits.c", floatfloat2int: "bits.c" },
  cachelab: { csim: "csim.c", transpose: "trans.c" },
  "link-lab": { "elf-dump": "symtab.c" },
  "shell-lab": { mysh: "mysh.c" },
  "malloc-lab": { "implicit-alloc": "mm.c" },
  "concurrency-lab": { "bank-queue": "bank.c" },
};

function walk(dir: string, base = ""): string[] {
  const out: string[] = [];
  for (const name of readdirSync(dir, { withFileTypes: true })) {
    const rel = base ? `${base}/${name.name}` : name.name;
    if (name.isDirectory()) out.push(...walk(join(dir, name.name), rel));
    else out.push(rel);
  }
  return out;
}

// ---- 1. parseAssignment 校验 ----
let bad = 0;
for (const pack of Object.keys(REF_FILES)) {
  const dir = join(PACKS_DIR, pack);
  const raw = JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8"));
  const r = parseAssignment(raw, walk(join(dir, "files")));
  if (!r.ok) {
    bad++;
    console.log(`[校验失败] csapp/${pack}:`, r.errors.slice(0, 5).join("; "));
  } else {
    console.log(`[校验通过] csapp/${pack}: ${raw.problems.length} 题，${raw.problems.reduce((n, p) => n + p.tests.cases.length, 0)} 用例`);
  }
}
if (bad) process.exit(1);

// ---- 2. 实跑判题：参考解 AC / 骨架 WA ----
let failed = 0, acTotal = 0, waTotal = 0;
for (const [pack, problems] of Object.entries(REF_FILES)) {
  const dir = join(PACKS_DIR, pack);
  const raw = JSON.parse(readFileSync(join(dir, "assignment.json"), "utf8"));
  for (const [pid, refFile] of Object.entries(problems)) {
    const parsed = parseAssignment(raw, walk(join(dir, "files")));
    if (!parsed.ok) {
      console.log(`[缺题] ${pack}/${pid}:`, parsed.errors.slice(0, 2).join("; "));
      failed++;
      continue;
    }
    const problem = parsed.value.problems.find((p) => p.id === pid)!;
    const files: Record<string, string> = {};
    for (const f of walk(join(dir, "files"))) files[f] = readFileSync(join(dir, "files", f), "utf8");
    const lp: LoadedProblem = { problem, files };

    for (const [kind, from] of [
      ["AC", join(REFS, pack, refFile)],
      ["WA", join(dir, "files", refFile)],
    ] as const) {
      const editable = problem.editable[0];
      const result = await judge(SB, lp, { problem: `csapp/${pack}/${pid}`, language: "c", files: { [editable]: readFileSync(from, "utf8") } }, "submit");
      const want = kind === "AC" ? result.verdict === "AC" : result.verdict !== "AC";
      if (kind === "AC") acTotal++;
      else waTotal++;
      if (!want) failed++;
      const src = kind === "AC" ? "参考解" : "官方骨架";
      console.log(
        `[${want ? "PASS" : "FAIL"}] csapp/${pack}/${pid} <- ${src}: ${result.verdict} 用例 ${result.passed}/${result.total}` +
          (want ? "" : `，信息：${String(result.message ?? result.stdout ?? "").slice(0, 180).replaceAll("\n", " | ")}`),
      );
    }
  }
}
console.log(
  failed
    ? `\n${failed} 个判题不符合期望`
    : `\n全部符合期望：参考解 ${acTotal} 次全 AC，骨架 ${waTotal} 次全 WA`,
);
process.exit(failed ? 1 : 0);
