/**
 * data100 作业 2（SQL）锁定行回填 + 端到端验证：
 *   1. 在沙箱里用作业包自带的 sqlite_shell.py 实跑参考查询（.read imdbmini.sql → .read qN.sql），
 *      把输出行按 ok 通道的口径（stderr + "\n" + stdout）收集；
 *   2. 每行 hmac(md5, key=作业名) 后锁进 files/tests/qN.py 的 `# locked` 位；
 *   3. judge() submit 三态：参考解必须 AC、官方骨架必须不 AC。
 *
 * 运行（仓库根）：npx -y bun@1.4.4 run scripts/courses/data100/fill_sql.ts
 */
import { createHmac } from "node:crypto";
import { readFileSync, writeFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { parseAssignment } from "../../../src/shared/problem";
import { judge, mergeFiles, type LoadedProblem } from "../../../judge/src/judge";
import { GoJudge } from "../../../judge/src/sandbox";

const ROOT = join(new URL(".", import.meta.url).pathname, "../../..");
const PACK = join(ROOT, "content/oj/assignments/data100/hw02");
const REFS = join(ROOT, ".staging/data100-refs/hw02");
const SB = new GoJudge("http://127.0.0.1:5050");
const KEY = JSON.parse(readFileSync(join(PACK, "files/data100.ok"), "utf8")).name;

function walk(dir: string, base = ""): string[] {
  const out: string[] = [];
  for (const name of readdirSync(dir, { withFileTypes: true })) {
    const rel = base ? `${base}/${name.name}` : name.name;
    if (name.isDirectory()) out.push(...walk(join(dir, name.name), rel));
    else out.push(rel);
  }
  return out;
}

// 与判题 harness（judge/harness/ok_judge.py 的 judge_sqlite_case）完全相同的收集口径
const DRIVER = `
import io, sys, json, os
sys.path.insert(0, os.getcwd())
import sqlite_shell
q = sys.argv[1]
stdin = io.StringIO(".read imdbmini.sql\\n.read " + q + ".sql\\n")
stdout, stderr = io.StringIO(), io.StringIO()
sqlite_shell.main("sqlite3", stdin=stdin, stdout=stdout, stderr=stderr)
got = [l.rstrip() for l in (stderr.getvalue() + "\\n" + stdout.getvalue()).strip().split("\\n") if l.strip()]
print("@@ROWS@@" + json.dumps(got))
`;

const names = walk(join(PACK, "files"));
const files: Record<string, string> = {};
for (const n of names) files[n] = readFileSync(join(PACK, "files", n), "utf8");
const raw = JSON.parse(readFileSync(join(PACK, "assignment.json"), "utf8"));
const parsed = parseAssignment(raw, names);
if (!parsed.ok) {
  console.log("[校验失败] hw02:", parsed.errors.join("; "));
  process.exit(1);
}

const lock = (text: string) => createHmac("md5", KEY).update(text).digest("hex");
let failures = 0;

for (const problem of parsed.value.problems) {
  const q = problem.id;
  // ---- 1. 沙箱实跑参考查询收集行
  const submitted: Record<string, string> = { [`${q}.sql`]: readFileSync(join(REFS, `${q}.sql`), "utf8") };
  const merged = mergeFiles({ problem, files } as LoadedProblem, submitted);
  const out = await SB.run({
    args: ["/usr/bin/python3", "driver.py", q],
    files: { ...merged, "driver.py": DRIVER },
    cpuMs: 60_000,
    memoryMb: 512,
  });
  if (out.status !== "ok") {
    console.log(`[沙箱异常] ${q}: ${out.status} ${out.error ?? ""} ${out.stderr.slice(0, 300)}`);
    failures++;
    continue;
  }
  const line = out.stdout.split("\n").find((l) => l.startsWith("@@ROWS@@"));
  if (!line) {
    console.log(`[无结果] ${q}: ${out.stdout.slice(0, 200)} ${out.stderr.slice(0, 300)}`);
    failures++;
    continue;
  }
  const rows: string[] = JSON.parse(line.slice("@@ROWS@@".length));
  if (!rows.length) {
    console.log(`[空结果] ${q} 参考查询没有输出行`);
    failures++;
    continue;
  }
  // 稳定性：连跑两次逐字节一致才允许锁定
  const out2 = await SB.run({
    args: ["/usr/bin/python3", "driver.py", q],
    files: { ...merged, "driver.py": DRIVER },
    cpuMs: 60_000,
    memoryMb: 512,
  });
  const line2 = out2.stdout.split("\n").find((l) => l.startsWith("@@ROWS@@"));
  if (!line2 || line2 !== line) {
    console.log(`[不确定] ${q} 两次输出不一致`);
    failures++;
    continue;
  }

  // ---- 2. 锁进行（期望行在 .read qN.sql 之后、# locked 之前；已锁过的直接跳过）
  const testPath = join(PACK, `files/tests/${q}.py`);
  const before = readFileSync(testPath, "utf8");
  const locked = rows.map((r) => lock(r)).join("\n");
  const needle = `sqlite> .read ${q}.sql\n# locked`;
  if (before.includes(needle)) {
    writeFileSync(testPath, before.replace(needle, `sqlite> .read ${q}.sql\n${locked}\n# locked`));
  } else if (!/[0-9a-f]{32}/.test(before)) {
    console.log(`[找不到插入点] ${q}`);
    failures++;
    continue;
  }
  // 判题要读锁定后的 tests：更新内存里的文件表（启动时的快照已过期）
  files[`tests/${q}.py`] = readFileSync(testPath, "utf8");

  // ---- 3. judge() 三态
  const lp: LoadedProblem = { problem, files };
  const refRun = await judge(SB, lp, { problem: `data100/hw02/${q}`, language: "sql", files: submitted }, "submit");
  const skelRun = await judge(SB, lp, { problem: `data100/hw02/${q}`, language: "sql", files: {} }, "submit");
  const okRef = refRun.verdict === "AC" && refRun.passed === refRun.total;
  const okSkel = skelRun.verdict !== "AC";
  if (!okRef || !okSkel) failures++;
  console.log(
    `[sql] ${q}: 锁定 ${rows.length} 行（示例 ${rows[0].slice(0, 50)}）；参考解 ${refRun.verdict} ${refRun.passed}/${refRun.total}；骨架 ${skelRun.verdict}（期望非 AC）` +
      (okRef && okSkel ? "" : `  !! ${JSON.stringify(refRun.cases?.[0] ?? {}).slice(0, 300)} / ${JSON.stringify(skelRun.cases?.[0] ?? {}).slice(0, 200)}`),
  );
}

console.log(failures ? `完成，但 ${failures} 处失败` : "全部通过：锁定行已回填，参考解 AC / 骨架非 AC");
process.exit(failures ? 1 : 0);
