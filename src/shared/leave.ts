import { addDays } from "./heatmap";

/**
 * 晚自习请假（故事 6.1）：同学申请一段日期，管理者审批；已批准的请假在签到表和未签到名单里显示「已请假」。
 * 网页和 Worker 共用这里的规则。
 */

export type LeaveStatus = "pending" | "approved" | "rejected" | "cancelled";

export const LEAVE_STATUS_TEXT: Record<LeaveStatus, string> = {
  pending: "待审批",
  approved: "已批准",
  rejected: "已驳回",
  cancelled: "已撤回",
};

/** 一次最多请多少天（含首尾） */
export const MAX_LEAVE_SPAN = 31;
/** 最多提前多久申请 */
export const LEAVE_AHEAD_DAYS = 60;
export const LEAVE_REASON_MAX = 300;
/** 今晚已经签到，又要请今天的假 */
export const SIGNED_TODAY = "你今天的晚自习已经签到，不需要再请今天的假。请把开始日期改到明天或以后";

/** 1 是周一，7 是周日 */
export function weekdayOf(day: string): number {
  return ((new Date(`${day}T00:00:00Z`).getUTCDay() + 6) % 7) + 1;
}

/** 一段日期里的晚自习日 */
export function eveningDaysIn(from: string, to: string, eveningDays: number[]): string[] {
  const out: string[] = [];
  for (let d = from; d <= to && out.length <= MAX_LEAVE_SPAN; d = addDays(d, 1)) if (eveningDays.includes(weekdayOf(d))) out.push(d);
  return out;
}

/** 检查申请的日期范围，不合规时返回给同学看的说明 */
export function checkLeaveRange(from: string, to: string, today: string, eveningDays: number[]): string | null {
  if (to < from) return "结束日期不能早于开始日期";
  if (addDays(from, MAX_LEAVE_SPAN - 1) < to) return `一次最多请 ${MAX_LEAVE_SPAN} 天，时间更长的请分几次申请`;
  // 不补假（负责人 2026-11-30）：只能为今天和以后的晚自习请假
  if (from < today) return "不能为已经过去的日期请假，请从今天或以后的日期开始";
  if (to > addDays(today, LEAVE_AHEAD_DAYS)) return `最多提前 ${LEAVE_AHEAD_DAYS} 天申请`;
  if (eveningDaysIn(from, to, eveningDays).length === 0) return "这段时间里没有晚自习，不用请假";
  return null;
}

export interface LeaveSpan {
  studentNo: string;
  from: string;
  to: string;
}

export function covers(leave: { from: string; to: string }, day: string): boolean {
  return leave.from <= day && day <= leave.to;
}

/**
 * 某个晚自习日没签到的人分成两组：已批准请假的、真正缺勤的。
 * leaves 只传已批准的请假。
 */
export function splitAbsent<M extends { studentNo: string }>(day: string, missing: M[], leaves: LeaveSpan[]): { absent: M[]; onLeave: M[] } {
  const away = new Set(leaves.filter((l) => covers(l, day)).map((l) => l.studentNo));
  const absent: M[] = [];
  const onLeave: M[] = [];
  for (const m of missing) (away.has(m.studentNo) ? onLeave : absent).push(m);
  return { absent, onLeave };
}

/** 两段日期有没有重叠 */
export function overlaps(a: { from: string; to: string }, b: { from: string; to: string }): boolean {
  return a.from <= b.to && b.from <= a.to;
}

/** 同学自己能不能撤回：待审批的随时能撤；已批准的只要还没开始就能撤 */
export function canCancel(leave: { status: LeaveStatus; from: string }, today: string): boolean {
  if (leave.status === "pending") return true;
  return leave.status === "approved" && leave.from > today;
}
