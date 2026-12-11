/**
 * 像素皮肤的进出和换场动画。
 *
 * 皮肤：探险页面把 <html data-skin> 临时换成 "pixel"（像素皮肤只在探险页面生效），
 * 进来之前先记住用户自己的 skin / palette / mode，离开时原样放回去；期间外观偏好不再覆盖
 * （prefs.ts 的 holdPrefs）。探险页面都是整屏页，不套普通页面的侧边栏。
 *
 * 换场：照 .staging/adventure-demo/switch.html 的做法——一块画布铺方块从按钮处盖满屏幕，
 * 幕后换皮肤换页面，方块再散开；主体只动 transform（显卡合成），不对整页用 CSS/SVG filter。
 * 「减少动态效果」时直接切换。
 */
import { useEffect } from "react";
import { holdPrefs } from "../prefs";

let depth = 0;
let saved: { skin: string; palette: string; mode: string } | null = null;

export function pixelActive(): boolean {
  return depth > 0;
}

/** 进入像素皮肤（可重入；第一层时记住原来的皮肤） */
export function enterPixel(): void {
  depth++;
  if (depth === 1) {
    const r = document.documentElement;
    saved = { skin: r.dataset.skin ?? "material", palette: r.dataset.palette ?? "hiana", mode: r.dataset.mode ?? "light" };
    holdPrefs(true);
    r.dataset.skin = "pixel";
    r.dataset.mode = "light";
  }
}

/** 离开像素皮肤：回到用户原来的 skin / palette / mode */
export function exitPixel(): void {
  depth = Math.max(0, depth - 1);
  if (depth === 0 && saved) {
    const r = document.documentElement;
    r.dataset.skin = saved.skin;
    r.dataset.palette = saved.palette;
    r.dataset.mode = saved.mode;
    saved = null;
    holdPrefs(false);
  }
}

/** 探险页面挂上：进入时切像素皮肤，卸载时还原 */
export function usePixelSkin(): void {
  useEffect(() => {
    enterPixel();
    return () => exitPixel();
  }, []);
}

/** 入口页挂上时调用：空闲时预先下载探险页代码和像素字体，点进去时换场不会卡在「等加载」 */
export function preloadAdventure(load: () => Promise<unknown>): void {
  const run = () => {
    void load().catch(() => undefined);
    void document.fonts?.load("12px HianaPixel").catch(() => undefined);
  };
  const w = window as Window & { requestIdleCallback?: (cb: () => void) => number };
  if (w.requestIdleCallback) w.requestIdleCallback(run);
  else setTimeout(run, 300);
}

/* ---------- 换场动画 ---------- */

const DUR = 420;
const C = { mizu: "#BCE2E8", hana: "#AFDFE4", pale: "#E3F2F5", pale2: "#C4E2E8" };

const reduced = () => matchMedia("(prefers-reduced-motion: reduce)").matches;

function shuffle(a: unknown[]): void {
  for (let i = a.length - 1; i > 0; i--) {
    const j = (Math.random() * (i + 1)) | 0;
    [a[i], a[j]] = [a[j], a[i]!];
  }
}

/** 在 ms 毫秒内把 cells 按顺序画完，每帧只画新增的那一批 */
function paint(cells: [number, number, number][], ms: number, draw: (x: number, y: number, k: number) => void): Promise<void> {
  return new Promise((resolve) => {
    const t0 = performance.now();
    let k = 0;
    const frame = (now: number) => {
      const upto = Math.min(cells.length, Math.ceil(((now - t0) / ms) * cells.length));
      for (; k < upto; k++) draw(cells[k]![0], cells[k]![1], k);
      if (k < cells.length) requestAnimationFrame(frame);
      else resolve();
    };
    requestAnimationFrame(frame);
  });
}

function waitSkin(enter: boolean, ms: number): Promise<void> {
  const t0 = performance.now();
  return new Promise((resolve) => {
    const tick = () => {
      const is = document.documentElement.dataset.skin === "pixel";
      if (is === enter || performance.now() - t0 > ms) resolve();
      else setTimeout(tick, 30);
    };
    tick();
  });
}

let busy = false;

/**
 * 进出探险模式的换场。enter = true 进入像素世界；swap 在整屏被方块盖住时执行
 * （换皮肤 + 跳页面），等新页面把皮肤挂好后再散开。
 */
export async function pixelSwitch(enter: boolean, from: HTMLElement, swap: () => void): Promise<void> {
  if (busy || reduced()) {
    swap();
    return;
  }
  busy = true;
  const stage = document.getElementById("root");
  if (!stage) {
    swap();
    busy = false;
    return;
  }
  const fx = document.createElement("canvas");
  const fc = fx.getContext("2d");
  if (!fc) {
    swap();
    busy = false;
    return;
  }
  try {
    fx.style.cssText = "position:fixed;inset:0;z-index:90;pointer-events:none;image-rendering:pixelated";
    fx.hidden = false;
    fx.width = innerWidth;
    fx.height = innerHeight;
    fc.clearRect(0, 0, fx.width, fx.height);
    const r = from.getBoundingClientRect();
    const ox = r.left + r.width / 2;
    const oy = r.top + r.height / 2;
    const B = 24;
    const cols = Math.ceil(innerWidth / B);
    const rows = Math.ceil(innerHeight / B);
    // 方块按离按钮的远近排队：从按钮那里开始往外铺（退出时从外往里），再加一点随机，像墙一块块砌上
    const cells: [number, number, number][] = [];
    for (let y = 0; y < rows; y++)
      for (let x = 0; x < cols; x++) {
        const d = Math.hypot(x * B - ox, y * B - oy);
        cells.push([x, y, d + Math.random() * 160]);
      }
    cells.sort((a, b) => (enter ? a[2] - b[2] : b[2] - a[2]));
    const colors = enter ? [C.mizu, C.hana, "#FFFFFF", C.pale, C.pale2] : ["#FFFFFF", "#fff8f6", "#faebe5", "#ffdbcc"];
    // 第一段：旧界面往按钮那里推近（或拉远），方块从按钮处铺开盖住整屏
    stage.style.transformOrigin = `${ox}px ${oy + scrollY}px`;
    const push = stage.animate([{ transform: "scale(1)" }, { transform: enter ? "scale(1.6)" : "scale(.7)" }], { duration: DUR, easing: "cubic-bezier(.5,0,.9,.6)", fill: "forwards" });
    void push;
    document.body.append(fx);
    await paint(cells, DUR, (x, y, k) => {
      fc.fillStyle = colors[k % colors.length]!;
      fc.fillRect(x * B, y * B, B, B);
    });
    // 幕后：换皮肤、换页面
    stage.getAnimations().forEach((a) => a.cancel());
    swap();
    scrollTo(0, 0);
    await waitSkin(enter, 1500);
    // 第二段：新界面从反方向回到原尺寸，方块一块块散掉
    stage.style.transformOrigin = `50% ${innerHeight / 2}px`;
    const back = stage.animate([{ transform: enter ? "scale(.86)" : "scale(1.12)" }, { transform: "scale(1)" }], { duration: DUR + 80, easing: "cubic-bezier(.1,.6,.2,1)" });
    shuffle(cells);
    await paint(cells, DUR, (x, y) => fc.clearRect(x * B, y * B, B, B));
    await back.finished.catch(() => undefined);
  } finally {
    fx.remove();
    stage.style.transformOrigin = "";
    busy = false;
  }
}
