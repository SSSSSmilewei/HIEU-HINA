import { type SourceSeries, addDays } from "./heatmap";
import type { BankProblem } from "./ojBank";

/**
 * 首页卡片用的两个小计算（Material You 第 6 步）。
 */

/** 连续学习天数：从今天往前数，每天至少有一个来源有记录；今天还没记录时从昨天开始数（今天还来得及） */
export function streakDays(series: SourceSeries[], today: string): number {
  const active = (d: string) => series.some((s) => !s.error && (s.days[d] ?? 0) > 0);
  let day = active(today) ? today : addDays(today, -1);
  let n = 0;
  while (active(day) && n < 3660) {
    n += 1;
    day = addDays(day, -1);
  }
  return n;
}

const ORDER = { easy: 0, medium: 1, hard: 2 } as const;

/**
 * 刷题推荐：没通过的题里挑一道，先挑没交过的，再按简单、中等、困难；同一档里按日期轮换，一天换一道。
 * 考试题不推荐。全部通过了返回 null。
 */
export function pickProblem(problems: BankProblem[], solved: Set<string>, tried: Set<string>, today: string): BankProblem | null {
  const left = problems.filter((p) => !p.exam && !solved.has(p.id));
  if (!left.length) return null;
  const rank = (p: BankProblem) => (tried.has(p.id) ? 10 : 0) + (p.difficulty ? ORDER[p.difficulty] : 1);
  const best = Math.min(...left.map(rank));
  const pool = left.filter((p) => rank(p) === best).sort((a, b) => a.id.localeCompare(b.id));
  let h = 0;
  for (const ch of today) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return pool[h % pool.length]!;
}
