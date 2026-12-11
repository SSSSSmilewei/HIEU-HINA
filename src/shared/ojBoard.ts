import type { CaseResult, JudgeResult, Verdict } from "./judge";

/**
 * 卡点看板（故事 6.2）：管理者看每份作业、每道题的提交人数、通过率、平均尝试次数、最常见的失败用例。
 * 数据来自 oj_submissions；这里只有纯函数，Worker 查出提交记录后交给 boardStats 汇总。
 */

export interface BoardSubmission {
  user: string;
  problem: string;
  verdict: Verdict;
  at: number;
  /** 没通过时第一个出错的用例（没有用例信息时为 null，比如编译错误） */
  fail: FailCase | null;
}

export interface FailCase {
  index: number;
  verdict: Verdict;
  hidden: boolean;
  /** 公开用例的输入，截短到 120 字 */
  input?: string;
}

export interface ProblemStats {
  problem: string;
  /** 提交过的人数 */
  submitters: number;
  /** 通过的人数 */
  solved: number;
  /** 通过率：通过人数 / 提交人数，没人提交时为 null */
  rate: number | null;
  /** 提交次数 */
  submissions: number;
  /** 通过的人平均提交几次才第一次通过；没人通过时为 null */
  attempts: number | null;
  /** 提交过但还没通过的人 */
  stuck: string[];
  /** 没通过的提交里各种结果的次数 */
  verdicts: Partial<Record<Verdict, number>>;
  /** 最常见的失败用例（按次数从多到少，最多 3 个） */
  fails: (FailCase & { count: number; users: number })[];
}

const INPUT_MAX = 120;

/** 一次判题结果里第一个没通过的用例 */
export function firstFailure(result: Pick<JudgeResult, "cases"> | null | undefined): FailCase | null {
  const c: CaseResult | undefined = result?.cases?.find((x) => x.verdict !== "AC");
  if (!c) return null;
  const out: FailCase = { index: c.index, verdict: c.verdict, hidden: c.hidden };
  if (!c.hidden && c.input !== undefined) out.input = c.input.length > INPUT_MAX ? `${c.input.slice(0, INPUT_MAX)}…` : c.input;
  return out;
}

export function boardStats(subs: BoardSubmission[]): Map<string, ProblemStats> {
  const byProblem = new Map<string, BoardSubmission[]>();
  for (const s of subs) {
    const list = byProblem.get(s.problem);
    if (list) list.push(s);
    else byProblem.set(s.problem, [s]);
  }
  const out = new Map<string, ProblemStats>();
  for (const [problem, list] of byProblem) {
    list.sort((a, b) => a.at - b.at);
    const tries = new Map<string, number>();
    const firstAc = new Map<string, number>();
    const verdicts: Partial<Record<Verdict, number>> = {};
    const fails = new Map<string, FailCase & { count: number; who: Set<string> }>();
    for (const s of list) {
      if (!firstAc.has(s.user)) tries.set(s.user, (tries.get(s.user) ?? 0) + 1);
      if (s.verdict === "AC") {
        if (!firstAc.has(s.user)) firstAc.set(s.user, tries.get(s.user)!);
        continue;
      }
      verdicts[s.verdict] = (verdicts[s.verdict] ?? 0) + 1;
      if (s.fail) {
        const key = `${s.fail.index}`;
        const f = fails.get(key) ?? { ...s.fail, count: 0, who: new Set<string>() };
        f.count += 1;
        f.who.add(s.user);
        fails.set(key, f);
      }
    }
    const users = [...tries.keys()];
    const solved = firstAc.size;
    out.set(problem, {
      problem,
      submitters: users.length,
      solved,
      rate: users.length ? solved / users.length : null,
      submissions: list.length,
      attempts: solved ? [...firstAc.values()].reduce((a, b) => a + b, 0) / solved : null,
      stuck: users.filter((u) => !firstAc.has(u)),
      verdicts,
      fails: [...fails.values()]
        .sort((a, b) => b.count - a.count || a.index - b.index)
        .slice(0, 3)
        .map(({ who, ...f }) => ({ ...f, users: who.size })),
    });
  }
  return out;
}

/** 一份作业的汇总：开始做的人（任意一题提交过）、全部通过的人 */
export function assignmentSummary(problems: string[], stats: Map<string, ProblemStats>, solvedBy: Map<string, Set<string>>, startedBy: Map<string, Set<string>>) {
  const started = new Set<string>();
  for (const p of problems) for (const u of startedBy.get(p) ?? []) started.add(u);
  let done = 0;
  for (const u of started) if (problems.every((p) => solvedBy.get(p)?.has(u))) done += 1;
  const rates = problems.map((p) => stats.get(p)?.rate).filter((r): r is number => r !== null && r !== undefined);
  // 卡得最严重的题：有人卡住、通过率最低（相同时卡住的人多的在前）；没人卡住时为 null
  const hardest = problems
    .map((p) => stats.get(p))
    .filter((s): s is ProblemStats => !!s && s.rate !== null && s.stuck.length > 0)
    .sort((a, b) => a.rate! - b.rate! || b.stuck.length - a.stuck.length)[0];
  return { started: started.size, done, avgRate: rates.length ? rates.reduce((a, b) => a + b, 0) / rates.length : null, hardest: hardest?.problem ?? null };
}
