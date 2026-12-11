/** CS61C 交付终验：四道门禁一起跑。
 *   1. translate.py check       —— 全部 .md / .en.md 对齐校验
 *   2. verify-cs61c-course.ts   —— CoursePackage.parse + 页面覆盖（.md + .en.md 齐全、无仅外链条目）
 *   3. verify-cs61c.ts          —— parseAssignment × 8 + 参考解 AC / 骨架 WA 实跑
 *   4. verify-cs61c-exams.ts    —— Exam.parse × 2 + 条目 id 匹配
 * 运行：npx -y bun@1.4.4 run scripts/oj/verify-cs61c-all.ts
 */
import { spawnSync } from "node:child_process";
import { join } from "node:path";

const root = new URL("../../..", import.meta.url).pathname;
const steps: [string, string, string[]][] = [
  ["双语对齐校验", "python3", [join(root, "scripts/courses/cs61c/translate.py"), "check"]],
  ["课程包与页面覆盖", "npx", ["-y", "bun@1.4.4", "run", join(root, "scripts/courses/cs61c/verify-cs61c-course.ts")]],
  ["作业包与判题实跑", "npx", ["-y", "bun@1.4.4", "run", join(root, "scripts/oj/verify-cs61c.ts")]],
  ["限时考核", "npx", ["-y", "bun@1.4.4", "run", join(root, "scripts/oj/verify-cs61c-exams.ts")]],
];

let failed = 0;
for (const [name, cmd, args] of steps) {
  console.log(`\n===== ${name} =====`);
  const r = spawnSync(cmd, args, { stdio: "inherit", cwd: root });
  if (r.status !== 0) {
    failed++;
    console.log(`[${name}] 失败（exit ${r.status}）`);
  } else {
    console.log(`[${name}] 通过`);
  }
}
console.log(failed ? `\n终验：${failed} 项失败` : "\n终验：全部通过");
process.exit(failed ? 1 : 0);
