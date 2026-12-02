import { type AnchorHTMLAttributes, type MouseEvent, createContext, useContext, useEffect, useState } from "react";
import { flushSync } from "react-dom";

/**
 * 很小的路由：history API + 路径匹配。
 * 换页的动画按 Material 3 的规则分几种（docs/prd/appearance.md 第 5 节）：
 * - 放大：点了带 ct 的链接（课程卡片、讲义条目、题目……），被点的元素长成新页；
 * - 收回：后退时当前页缩回来时点的那个元素；
 * - 换块：其他跳转，新页从 98% 轻轻放大并淡入；
 * - 只改查询参数或锚点：不做整页过渡、不滚动。
 * 动画用浏览器的视图过渡，导航栏不参与（直接是新状态）；不支持或「减少动态效果」时直接切换。
 */

interface Loc {
  path: string;
  search: string;
}
const LocationContext = createContext<Loc>({ path: "/", search: "" });
let setGlobal: ((l: Loc) => void) | null = null;
/** 当前显示的页面路径（后退时地址栏已经变了，要靠它知道离开的是哪一页） */
/** 测试里没有浏览器，模块顶层只在浏览器里碰 location、history、sessionStorage */
const browser = typeof window !== "undefined" && typeof history !== "undefined";
let lastPath = browser ? location.pathname : "/";
const read = (): Loc => ({ path: location.pathname, search: location.search });

export type NavKind = "expand" | "collapse" | "fade" | "back" | "none";
type VT = { finished: Promise<void>; ready: Promise<void> };
type VTDoc = Document & { startViewTransition?: (cb: () => void | Promise<void>) => VT };

/* ---------- 历史记录：每一条记下序号、滚动位置、离开时点的元素 ---------- */

interface Entry {
  path: string;
  scroll: number;
  /** 从这一页往里走时点的元素（data-ct 的值），后退回来时缩回它 */
  ct?: string;
}
const STORE = "hiana.nav";
const MAX_ENTRIES = 60;
let entries: Record<number, Entry> = {};
try {
  if (browser) entries = JSON.parse(sessionStorage.getItem(STORE) ?? "{}");
} catch {
  entries = {};
}
function save() {
  const keys = Object.keys(entries).map(Number).sort((a, b) => a - b);
  for (const k of keys.slice(0, Math.max(0, keys.length - MAX_ENTRIES))) delete entries[k];
  try {
    sessionStorage.setItem(STORE, JSON.stringify(entries));
  } catch {
    /* 存不了就不记滚动位置 */
  }
}
const stateIdx = (): number => (typeof history.state?.idx === "number" ? history.state.idx : 0);
let cur = browser ? stateIdx() : 0;
if (browser) {
  if (typeof history.state?.idx !== "number") history.replaceState({ ...history.state, idx: cur }, "");
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
}

function remember(ct?: string) {
  entries[cur] = { path: location.pathname, scroll: window.scrollY, ct: ct ?? entries[cur]?.ct };
  save();
}

/* ---------- 过渡 ---------- */

const reduced = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const html = () => document.documentElement;
/** 内容区：普通页面是外框里的 main，做题界面是整块 .ide（导航栏都不在里面） */
const PAGE = "[data-page-root], .ide[data-ide-theme]";

/**
 * 等新页准备好（代码分块加载完、骨架屏换成内容），最多等 ms 毫秒。
 * 视图过渡的回调里浏览器暂停渲染，requestAnimationFrame 不会触发，所以用定时器查。
 */
function settled(ms: number): Promise<void> {
  const t0 = performance.now();
  return new Promise((resolve) => {
    const tick = () => {
      const page = document.querySelector(PAGE);
      const busy = !page || page.querySelector('[aria-busy="true"]');
      if (!busy || performance.now() - t0 > ms) resolve();
      else setTimeout(tick, 16);
    };
    tick();
  });
}

/** 等某个元素出现，最多等 ms 毫秒 */
function waitFor(selector: string, ms: number): Promise<Element | null> {
  const t0 = performance.now();
  return new Promise((resolve) => {
    const tick = () => {
      const el = document.querySelector(selector);
      if (el || performance.now() - t0 > ms) resolve(el);
      else setTimeout(tick, 16);
    };
    tick();
  });
}

function name(el: Element | null | undefined, n: string) {
  if (!el) return;
  (el as HTMLElement).style.viewTransitionName = n;
  el.setAttribute("data-vt-temp", "");
}
function clearNames() {
  for (const el of document.querySelectorAll<HTMLElement>("[data-vt-temp]")) {
    el.style.viewTransitionName = "";
    el.removeAttribute("data-vt-temp");
  }
}
/** 卡片的圆角：放大时容器从这个圆角开始，收回时收到这个圆角 */
function radiusOf(el: Element) {
  html().style.setProperty("--ct-r", getComputedStyle(el).borderTopLeftRadius || "16px");
}

/** 链接在卡片里时（data-ct-host），整张卡片是放大的起点、收回的终点 */
const hostOf = (el: Element) => el.closest("[data-ct-host]") ?? el;

let running: VT | null = null;

/**
 * 换页。kind 决定动画；src 是放大的起点；target 是收回的终点（新页渲染后才找得到，所以给选择器）；
 * scroll 是新页的滚动位置。
 */
function transition(kind: NavKind, update: () => void, opts: { src?: Element | null; target?: string; scroll?: number } = {}) {
  const scrollAfter = () => {
    if (opts.scroll !== undefined) window.scrollTo({ top: opts.scroll });
  };
  const doc = document as VTDoc;
  if (kind === "none" || !doc.startViewTransition || reduced()) {
    update();
    lastPath = location.pathname;
    scrollAfter();
    return;
  }
  // 上一个过渡还没播完就直接跳到结尾，免得两个叠在一起
  if (running) html().removeAttribute("data-nav-kind");
  if (kind === "expand" && opts.src) {
    const host = hostOf(opts.src);
    radiusOf(host);
    name(host, "ct");
  }
  if (kind === "collapse") name(document.querySelector(PAGE), "ct");
  html().dataset.navKind = kind;
  const t = doc.startViewTransition(async () => {
    clearNames();
    flushSync(update);
    lastPath = location.pathname;
    scrollAfter();
    await settled(300);
    // 内容到了页面才够高，再滚一次（后退时滚回离开时的位置，否则会被截在半路）
    scrollAfter();
    const page = document.querySelector(PAGE);
    // 新页的代码还没下载完时，先放大成加载画面（.boot），内容到了再出来
    if (kind === "expand") name(page ?? document.querySelector(".boot"), "ct");
    if (kind === "collapse") {
      // 来时的元素可能要等数据到了才画出来（比如课程页的条目列表），再多等一会儿
      const found = opts.target ? await waitFor(opts.target, 300) : null;
      scrollAfter();
      const el = found ? hostOf(found) : null;
      if (el && el.getBoundingClientRect().bottom > 0 && el.getBoundingClientRect().top < innerHeight) {
        radiusOf(el);
        name(el, "ct");
      } else html().dataset.navKind = "back";
    }
  });
  running = t;
  t.finished.finally(() => {
    if (running !== t) return;
    running = null;
    clearNames();
    html().removeAttribute("data-nav-kind");
  });
}

/** 来时的元素可能在内容区里（卡片、条目），也可能在导航栏里（「继续做题」） */
const ctSelector = (key: string) => `[data-ct="${CSS.escape(key)}"]`;

/**
 * 跳到 to。只改查询参数或锚点时不做整页过渡、不滚动。
 * src：被点的元素（带 data-ct），新页从它放大出来；后退回来时缩回它。
 */
export function navigate(to: string, opts: { replace?: boolean; src?: Element | null; kind?: NavKind } = {}) {
  const url = new URL(to, location.href);
  const samePage = url.pathname === location.pathname;
  const key = opts.src?.getAttribute("data-ct") ?? undefined;
  const kind: NavKind = opts.kind ?? (samePage ? "none" : key ? "expand" : "fade");
  if (opts.replace) {
    history.replaceState({ ...history.state, idx: cur }, "", to);
  } else {
    remember(key);
    cur += 1;
    history.pushState({ idx: cur }, "", to);
    // 往前走了一步，后面的记录作废
    for (const k of Object.keys(entries).map(Number)) if (k >= cur) delete entries[k];
  }
  const scroll = samePage || url.hash ? undefined : 0;
  transition(kind, () => setGlobal?.(read()), { src: key ? opts.src : null, scroll });
}

/** 浏览器后退 / 前进 */
function onPop() {
  const idx = stateIdx();
  const back = idx < cur;
  // 离开的这一页也记下滚动位置，前进回来时用（地址栏已经是新地址了，所以用 lastPath）
  entries[cur] = { path: lastPath, scroll: window.scrollY, ct: entries[cur]?.ct };
  save();
  cur = idx;
  const e = entries[idx];
  const samePage = lastPath === location.pathname;
  const kind: NavKind = samePage ? "none" : back ? (e?.ct ? "collapse" : "back") : "fade";
  transition(kind, () => setGlobal?.(read()), { target: e?.ct ? ctSelector(e.ct) : undefined, scroll: e?.scroll ?? 0 });
}

/**
 * 点当前所在块的导航项：回到这一块的第一页。
 * 历史记录里往回找得到第一页（中间都在这一块里）就真的后退过去，动画是收回；找不到就跳过去。
 * 已经在第一页时滚回顶部。
 */
export function goSectionRoot(rootPath: string, inSection: (path: string) => boolean) {
  if (location.pathname === rootPath) {
    window.scrollTo({ top: 0, behavior: reduced() ? "auto" : "smooth" });
    return;
  }
  for (let j = cur - 1; j >= 0; j--) {
    const e = entries[j];
    if (!e || !inSection(e.path)) break;
    if (e.path === rootPath) {
      history.go(j - cur);
      return;
    }
  }
  navigate(rootPath, { kind: "back" });
}

/** 预先加载某个地址的页面代码（App 里登记），鼠标移到链接上、按下时调用 */
let prefetcher: ((path: string) => void) | null = null;
export function setPrefetcher(fn: (path: string) => void) {
  prefetcher = fn;
}
const prefetched = new Set<string>();
export function prefetch(to: string) {
  const path = new URL(to, location.href).pathname;
  if (prefetched.has(path)) return;
  prefetched.add(path);
  prefetcher?.(path);
}

export function RouterProvider({ children }: { children: React.ReactNode }) {
  const [loc, setLoc] = useState(read);
  useEffect(() => {
    setGlobal = setLoc;
    window.addEventListener("popstate", onPop);
    return () => {
      window.removeEventListener("popstate", onPop);
      setGlobal = null;
    };
  }, []);
  return <LocationContext.Provider value={loc}>{children}</LocationContext.Provider>;
}

export function useLocation() {
  return useContext(LocationContext);
}

export function useQuery(name: string): string | null {
  const { search } = useLocation();
  return new URLSearchParams(search).get(name);
}

/** "/courses/:slug" → 匹配结果；结尾带 ? 的段可省略。 */
export function matchPath(pattern: string, path: string): Record<string, string> | null {
  const p = pattern.split("/").filter(Boolean);
  const s = path.split("/").filter(Boolean);
  const params: Record<string, string> = {};
  for (let i = 0; i < Math.max(p.length, s.length); i++) {
    const seg = p[i];
    if (seg === undefined) return null;
    const optional = seg.endsWith("?");
    const name = seg.replace(/^:/, "").replace(/\?$/, "");
    if (seg.startsWith(":")) {
      if (s[i] === undefined) {
        if (optional) continue;
        return null;
      }
      params[name] = decodeURIComponent(s[i]);
    } else if (seg !== s[i]) return null;
  }
  return params;
}

/**
 * 站内链接。ct 给一个名字（如 "course:cs61a"）：点击时新页从这个元素放大出来，后退时缩回这个元素。
 * 同一页里 ct 的名字要唯一。
 */
export function Link({ to, onClick, ct, ...rest }: AnchorHTMLAttributes<HTMLAnchorElement> & { to: string; ct?: string }) {
  const handle = (e: MouseEvent<HTMLAnchorElement>) => {
    onClick?.(e);
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    navigate(to, { src: ct ? e.currentTarget : null });
  };
  return <a href={to} onClick={handle} onPointerEnter={() => prefetch(to)} onPointerDown={() => prefetch(to)} data-ct={ct} {...rest} />;
}
