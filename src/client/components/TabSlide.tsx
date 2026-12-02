import { type ReactNode, useLayoutEffect, useRef } from "react";

/**
 * 页内标签的内容区：换标签时新内容从切换的方向滑进来一小段（24px）并淡入，200ms。
 * 只动新内容，旧内容直接换掉；「减少动态效果」时不动。index 是标签的顺序，用来判断方向。
 */
export function TabSlide({ index, children, className }: { index: number; children: ReactNode; className?: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const prev = useRef(index);
  useLayoutEffect(() => {
    const from = prev.current;
    prev.current = index;
    const el = ref.current;
    if (from === index || !el || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const dx = index > from ? 24 : -24;
    const css = getComputedStyle(document.documentElement);
    el.animate([{ transform: `translateX(${dx}px)`, opacity: 0 }, { transform: "none", opacity: 1 }], {
      duration: parseFloat(css.getPropertyValue("--m-medium")) || 200,
      easing: css.getPropertyValue("--m-std").trim() || "ease-out",
    });
  }, [index]);
  return (
    <div ref={ref} className={`tab-slide${className ? ` ${className}` : ""}`}>
      {children}
    </div>
  );
}
