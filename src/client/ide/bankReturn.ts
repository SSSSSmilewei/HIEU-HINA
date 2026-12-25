/**
 * 题库页离开时的样子（筛选条件和题目顺序），存在这个标签页里。
 * 做题页的「返回题库」回到原来的筛选和页码，「下一题」按题库里看到的顺序走。
 */
const KEY = "hiana.oj.bank";

export interface BankView {
  /** 题库页网址里 ? 开始的那段 */
  search: string;
  /** 当时列表里的题号，按显示顺序 */
  ids: string[];
}

export function rememberBank(v: BankView) {
  try {
    sessionStorage.setItem(KEY, JSON.stringify(v));
  } catch {
    /* 存不了就回到没有筛选的题库 */
  }
}

export function bankView(): BankView | null {
  try {
    const v = JSON.parse(sessionStorage.getItem(KEY) ?? "null") as BankView | null;
    return v && typeof v.search === "string" && Array.isArray(v.ids) ? v : null;
  } catch {
    return null;
  }
}

/** 列表里这道题后面第一道还没通过的题；这道题不在列表里时从头找 */
export function nextInBank(ids: readonly string[], current: string, solved: ReadonlySet<string>): string | null {
  const at = ids.indexOf(current);
  return ids.slice(at + 1).find((id) => id !== current && !solved.has(id)) ?? null;
}
