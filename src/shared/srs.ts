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
    ease = Math.max(MIN_EASE, ease - 0.2);
    return { ease, intervalDays, reps, lapses, dueAt: now + RELEARN_MS, status: "learning" };
  }
  if (grade === 1) {
    intervalDays = Math.max(1, intervalDays * 1.2);
    ease = Math.max(MIN_EASE, ease - 0.15);
  } else if (grade === 2) {
    intervalDays = reps === 0 ? 1 : reps === 1 ? 3 : Math.round(intervalDays * ease);
  } else {
    intervalDays = reps === 0 ? 4 : Math.round(intervalDays * ease * 1.3);
    ease += 0.15;
  }
  reps += 1;
  return { ease, intervalDays, reps, lapses, dueAt: now + intervalDays * DAY, status: isKnown(reps, intervalDays) ? "known" : "learning" };
}
