// @ts-expect-error 构建脚本是 .mjs，没有类型声明
import { loadOj } from "../../scripts/oj.mjs";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { TestSpec, type Assignment, type Problem } from "../../src/shared/problem";
import type { LoadedProblem } from "./judge";

type FileList = { path: string; content: string }[];

/**
 * 读 content/oj/ 下的全部题目并按编号建索引：课程作业的题是 <course>/<assignment>/<problem>，刷题区的题是 <problem>。
 * 题面与起始文件来自公开仓库；完整测试数据（隐藏用例全文）不进公开仓库（故事 10.2，与 9.1–9.3 的
 * 隐藏测试迁移合流），判题前从 JUDGE_DATA_DIR 按需读取并缓存：
 *   JUDGE_DATA_DIR/<题号，/ 换成 __>.json = { id, tests }（tests 是题目格式里的完整版）。
 * 公开版里隐藏用例只有占位（input、output 都是空串，hidden: true），判题服务合并后才拿得到全文。
 */
export const JUDGE_DATA_DIR = process.env.JUDGE_DATA_DIR ?? "";

const flatId = (id: string) => id.replaceAll("/", "__");

export interface ProblemStore {
  /** 已知的全部题号（启动时从公开仓库扫出，不含判题数据） */
  readonly size: number;
  /** 公开版。io 题的隐藏用例可能只有占位，判 io 题请走 getWithTests */
  get(id: string): LoadedProblem | undefined;
  /** 判题用：按需合并 JUDGE_DATA_DIR 的完整用例（有则整体覆盖 tests），读过盘的按题缓存 */
  getWithTests(id: string): Promise<LoadedProblem | null>;
}

export function loadProblems(root: string): ProblemStore {
  const { assignments, problems } = loadOj(root) as {
    assignments: (Assignment & { files: FileList })[];
    problems: (Problem & { files: FileList })[];
  };
  const map = new Map<string, LoadedProblem>();
  // 二进制文件（base64: 前缀标记）保持标记原样，判题时经 go-judge 文件缓存挂进沙箱（JSON 字符串过不了任意字节）
  const toMap = (files: FileList) => Object.fromEntries(files.map((f) => [f.path, f.content]));
  for (const a of assignments) {
    const files = toMap(a.files);
    for (const p of a.problems) map.set(`${a.course}/${a.id}/${p.id}`, { problem: p, files });
  }
  for (const { files, ...p } of problems) map.set(p.id, { problem: p, files: toMap(files) });
  // 合并过完整判题数据的题（缓存）
  const merged = new Map<string, LoadedProblem>();
  const getWithTests = async (id: string): Promise<LoadedProblem | null> => {
    const cached = merged.get(id);
    if (cached) return cached;
    const base = map.get(id);
    if (!base) return null;
    const file = JUDGE_DATA_DIR ? join(JUDGE_DATA_DIR, `${flatId(id)}.json`) : "";
    if (file && existsSync(file)) {
      let tests: unknown;
      try {
        tests = (JSON.parse(readFileSync(file, "utf8")) as { tests?: unknown }).tests;
      } catch (e) {
        console.error(`判题数据文件坏了：${file}`, e);
        throw new Error(`题目 ${id} 的判题数据文件损坏`);
      }
      const parsed = TestSpec.safeParse(tests);
      if (!parsed.success) {
        console.error(`判题数据格式不对：${file}：${parsed.error.issues[0]?.message ?? ""}`);
        throw new Error(`题目 ${id} 的判题数据格式不对`);
      }
      const full: LoadedProblem = { ...base, problem: { ...base.problem, tests: parsed.data } };
      merged.set(id, full);
      return full;
    }
    // 没有判题数据文件：公开版里隐藏用例只有占位（input、output 全空）时，说明判题数据缺失，
    // 明确报错而不是拿空用例把题目误判成 AC
    const t = base.problem.tests;
    if ((t.kind === "io" || t.kind === "ctest") && t.cases.some((c) => c.hidden && !c.input && !c.output)) {
      console.error(`题目 ${id} 的隐藏用例数据缺失（${JUDGE_DATA_DIR ? join(JUDGE_DATA_DIR, `${flatId(id)}.json`) : "未配置 JUDGE_DATA_DIR"}）`);
      throw new Error(`题目 ${id} 的隐藏用例数据缺失`);
    }
    merged.set(id, base);
    return base;
  };
  return { size: map.size, get: (id) => map.get(id), getWithTests };
}
