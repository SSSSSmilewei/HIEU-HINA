/**
 * 词库的间隔重复（简化 SM-2）。网页、后端和 Flutter 客户端用同一套规则，改这里时要同步 `app/` 里的镜像实现。
 * 打分：0 忘了、1 模糊、2 认识、3 太简单。
 */

export type Grade = 0 | 1 | 2 | 3;
export type VocabStatus = "new" | "learning" | "known";

export interface SrsState {
  ease: number;
  intervalDays: number;
  reps: number;
  lapses: number;
}

export interface SrsResult extends SrsState {
  /** 下次复习的时间（毫秒时间戳） */
  dueAt: number;
  status: Exclude<VocabStatus, "new">;
}

const DAY = 86_400_000;
/** 忘了的词 10 分钟后再来一遍 */
export const RELEARN_MS = 10 * 60_000;
export const MIN_EASE = 1.3;
/** 间隔最长 10 年，ease 最高 3.5，避免一路「太简单」之后数字失控 */
export const MAX_INTERVAL_DAYS = 3650;
export const MAX_EASE = 3.5;
const round2 = (n: number) => Math.round(n * 100) / 100;

/** 连续答对 3 次且间隔 ≥ 21 天算「已掌握」 */
export function isKnown(reps: number, intervalDays: number): boolean {
  return reps >= 3 && intervalDays >= 21;
}

export function schedule(s: SrsState, grade: Grade, now: number): SrsResult {
  let { ease, intervalDays, reps, lapses } = s;
  if (grade === 0) {
    reps = 0;
    lapses += 1;
    intervalDays = 0;
    ease = Math.max(MIN_EASE, round2(ease - 0.2));
    return { ease, intervalDays, reps, lapses, dueAt: now + RELEARN_MS, status: "learning" };
  }
  if (grade === 1) {
    // 模糊不算答对：间隔只略微拉长（至少 1 天），连续答对次数不增加
    intervalDays = Math.max(1, Math.round(intervalDays * 1.2));
    ease = Math.max(MIN_EASE, round2(ease - 0.15));
    return { ease, intervalDays, reps, lapses, dueAt: now + intervalDays * DAY, status: "learning" };
  }
  if (grade === 2) {
    intervalDays = reps === 0 ? 1 : reps === 1 ? 3 : Math.round(intervalDays * ease);
  } else {
    intervalDays = reps === 0 ? 4 : Math.round(intervalDays * ease * 1.3);
    ease = Math.min(MAX_EASE, round2(ease + 0.15));
  }
  intervalDays = Math.min(MAX_INTERVAL_DAYS, intervalDays);
  reps += 1;
  return { ease, intervalDays, reps, lapses, dueAt: now + intervalDays * DAY, status: isKnown(reps, intervalDays) ? "known" : "learning" };
}
