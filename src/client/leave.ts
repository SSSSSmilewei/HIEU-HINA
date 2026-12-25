import { useCallback, useEffect, useRef, useState } from "react";

/** 动效令牌（motion.css）现在的毫秒数。系统要求「减少动态效果」时令牌归零，这里就得到 0，离场立即完成。 */
export function motionMs(token: string): number {
  const v = getComputedStyle(document.documentElement).getPropertyValue(token).trim();
  const n = Number.parseFloat(v);
  return Number.isFinite(n) ? (/\dms$/.test(v) ? n : n * 1000) : 0;
}

/**
 * 离场动画：打开 → 正在关闭（leaving，等 token 那么久）→ 关闭（调用 onGone，由调用方卸载）。
 * 正在关闭时调用 stay() 就恢复成打开；「减少动态效果」时 leave() 立即完成。
 */
export function useLeave(onGone: () => void, token = "--m-medium") {
  const [leaving, setLeaving] = useState(false);
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined);
  const gone = useRef(onGone);
  gone.current = onGone;
  const stay = useCallback(() => {
    clearTimeout(timer.current);
    timer.current = undefined;
    setLeaving(false);
  }, []);
  const leave = useCallback(() => {
    if (timer.current !== undefined) return;
    const ms = motionMs(token);
    if (!ms) return gone.current();
    setLeaving(true);
    timer.current = setTimeout(() => {
      timer.current = undefined;
      gone.current();
    }, ms);
  }, [token]);
  useEffect(() => () => clearTimeout(timer.current), []);
  return { leaving, leave, stay };
}
