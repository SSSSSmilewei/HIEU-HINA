import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { api, invalidate, mutate, relativeTime, useApi } from "../api";
import { Icon } from "../icons";
import { PinGuideButton } from "./PinGuide";
import { MarkdownEditor } from "./MarkdownEditor";
import { Prose } from "./Prose";
import { Link, useQuery } from "../router";
import { loginHref, useMe, useRequireLogin } from "../session";
import { Seg, useToast } from "../ui";
import { anchorFromRange, buildIndex, perf, rectsOf, resolveAnchor, type TextAnchor, type TextIndex } from "../reader/anchor";
import { type HlColor, type HlStyle, loadHlPref, SelectionBar } from "../reader/SelectionBar";
import { WordCard } from "./WordCard";
import { sentenceAround } from "../../shared/dict";

/**
 * 划线与讨论（原「蓝色钉子」，2026-12-16 重做，照微信读书）：
 * - 在讲义上用鼠标选中一段文字（手机长按），弹出浮动工具条：划线（五色、三种样式）、写想法、讨论、查词、复制；
 * - 「划线」= 不写字的标记，只给自己；「想法」= 写了字的标记，默认只给自己，可改公开；「讨论」= 提问，公开，
 *   大家回复、我也想问、请 AI 回答、标已解决。三种都还是 pins 表里的钉子，只是从“点”变成“一段文字”；
 * - 划线不改讲义 DOM，按 Range 的行矩形画在覆盖层上；页面缩放、换行、讲义改版都能重新找回（reader/anchor.ts）；
 * - 有想法或讨论的那一段，右侧边栏有钉子（编号是讨论，「想」是想法），悬停时把原文亮出来；
 * - 点已有的划线弹出同一个工具条（改样式、删除、写想法、讨论、查看）；
 * - 旧的点状钉子（没有原文区间）照旧画在边栏里，钉的是整段。
 *
 * 内容块有固定的位置标记 data-anchor（讲义按“所在小标题 + 第几段”自动生成，练手题用题号），
 * 规则和 App 一样（docs/annotations.md 3.1）。
 */

export interface PinMessage {
  id: number;
  author: string;
  agent: boolean;
  mine: boolean;
  body: string;
  createdAt: number;
}

export interface Pin {
  id: string;
  course: string;
  item: string;
  page: string;
  anchorKey: string;
  anchorLabel: string | null;
  xPct: number;
  yPct: number;
  snippet: string | null;
  /** question 讨论（大家都能看）；note 划线或想法。旧数据没有这个字段时当作讨论 */
  kind?: "question" | "note";
  /** 标记是否公开（讨论一律 true） */
  isPublic?: boolean;
  status: "open" | "resolved";
  createdAt: number;
  updatedAt: number;
  author: string;
  mine: boolean;
  answered: boolean;
  votes: number;
  voted: boolean;
  messages: PinMessage[];
  /** 划线区间（旧的点状钉子都是 null） */
  startOff?: number | null;
  endOff?: number | null;
  quote?: string | null;
  prefix?: string | null;
  suffix?: string | null;
  color?: HlColor | null;
  style?: HlStyle | null;
}

interface Draft {
  anchorKey: string;
  anchorLabel: string | null;
  xPct: number;
  yPct: number;
  snippet: string | null;
  kind: PinKind;
  range?: TextAnchor & { color: HlColor; style: HlStyle };
}

interface Placed {
  key: string; // pin id 或 "draft"
  /** 图钉在右边栏里的高度（已避让重叠） */
  y: number;
  /** 所在内容块（或原文那几行）的上沿和高度，用来高亮“钉的是哪一段” */
  top: number;
  h: number;
  range: boolean;
}

interface Mark {
  key: string;
  rects: { x: number; y: number; w: number; h: number }[];
  cls: string;
}

type PinKind = "question" | "note";
const isNote = (p: Pin | undefined) => p?.kind === "note";
export const isRange = (p: Pick<Pin, "quote" | "startOff"> | undefined) => !!p?.quote && p.startOff != null;
/** 这颗钉子叫什么：讨论 / 想法 / 划线 */
export function pinKindLabel(p: Pin): "讨论" | "想法" | "划线" | "标记" {
  if (!isNote(p)) return "讨论";
  if (p.messages.length) return "想法";
  return isRange(p) ? "划线" : "标记";
}
/** 第一次打开讲义时的提示，看过就记在这台设备上 */
const TIP_KEY = "hiana.hl.tip";

/** 两颗图钉至少隔这么高，避免叠在一起 */
const PIN_GAP = 28;

// 讲义的块：顶层段落、代码、表格……列表按每一条算（讲义大多是列表）；练手题每题一块
const SCOPE_BLOCKS = ":scope > :not(ul):not(ol), :scope > ul > li, :scope > ol > li";
// 中英对照时每一对段落里有 .bi-zh 和 .bi-en 两栏：中文栏的标记和纯中文模式一样（这样在中文模式划的线，对照模式也能对上），英文栏另算
const BI_SCOPES = "article > .prose > .bi-shared, article > .prose > .bi-pair > .bi-zh, article > .prose > .bi-pair > .bi-en";
const norm = (s: string | null | undefined) => (s ?? "").replace(/\s+/g, " ").trim();

/** 给内容块打上位置标记：小标题用它的 id，正文段落是“小标题/第几段”，练手题是“q:题号”；英文栏加 en: 前缀 */
function tagAnchors(root: HTMLElement) {
  const lane = () => ({ heading: "top", headingText: "开头", n: 0 });
  const lanes = { zh: lane(), en: lane() };
  const tag = (scope: Element, which: "zh" | "en") => {
    const st = lanes[which];
    const pre = which === "en" ? "en:" : "";
    for (const el of scope.querySelectorAll<HTMLElement>(SCOPE_BLOCKS)) {
      if (el.matches("li.practice")) continue;
      if (/^H[1-4]$/.test(el.tagName) && el.id) {
        st.heading = el.id;
        st.headingText = norm(el.textContent).replace(/^#\s*/, "").slice(0, 20) || "小标题";
        st.n = 0;
        el.dataset.anchor = st.heading;
        el.dataset.anchorLabel = st.headingText;
        continue;
      }
      st.n++;
      el.dataset.anchor = `${pre}${st.heading}/${st.n}`;
      el.dataset.anchorLabel = `${st.headingText} 第 ${st.n} 段${which === "en" ? "（英文）" : ""}`;
    }
  };
  const bi = root.querySelectorAll(BI_SCOPES);
  if (bi.length) for (const scope of bi) tag(scope, scope.classList.contains("bi-en") ? "en" : "zh");
  else for (const scope of root.querySelectorAll("article > .prose")) tag(scope, "zh");
  let q = 0;
  for (const el of root.querySelectorAll<HTMLElement>("li.practice")) {
    q++;
    el.dataset.anchor = `q:${el.id.replace(/^q-/, "")}`;
    el.dataset.anchorLabel = `练手题 ${q}`;
  }
}

/** 找钉子所在的块：先按位置标记，开头文字对不上时按文字重新找 */
function findBlock(root: HTMLElement, key: string, snippet: string | null): HTMLElement | null {
  let el: HTMLElement | null = null;
  try {
    el = root.querySelector<HTMLElement>(`[data-anchor="${CSS.escape(key)}"]`);
  } catch {
    el = null;
  }
  const head = norm(snippet).slice(0, 24);
  if (el && (!head || norm(el.textContent).startsWith(head.slice(0, 16)))) return el.getClientRects().length ? el : null;
  if (!head) return el;
  for (const b of root.querySelectorAll<HTMLElement>("[data-anchor]")) if (norm(b.textContent).includes(head)) return b;
  return null;
}

function useWide() {
  const q = "(min-width: 1180px)";
  const [wide, setWide] = useState(() => window.matchMedia(q).matches);
  useEffect(() => {
    const mq = window.matchMedia(q);
    const on = () => setWide(mq.matches);
    mq.addEventListener("change", on);
    return () => mq.removeEventListener("change", on);
  }, []);
  return wide;
}

type Box = { left: number; top: number; right: number; bottom: number };
interface Selected {
  anchor: TextAnchor;
  label: string | null;
  snippet: string | null;
  text: string;
  context: string;
  rect: Box;
  /** 选得太长，只取了前 1000 字 */
  truncated?: boolean;
}

/** 划线在覆盖层上的样式类 */
function markClass(p: Pin): string {
  if (p.mine && p.color) return `hl hl-${p.style ?? "marker"} hl-c-${p.color}`;
  if (!isNote(p)) return "hl hl-discuss";
  return "hl hl-other";
}

export function PinBoard({
  course,
  page,
  enabled,
  toolHost,
  panelHost,
  onPanel,
  children,
}: {
  course: string;
  page: string;
  /** 本机导入的课不能划线（别人看不到这门课） */
  enabled: boolean;
  toolHost: HTMLElement | null;
  panelHost: HTMLElement | null;
  /** 右栏有没有打开讨论面板（讲义页据此把右栏加宽） */
  onPanel?: (open: boolean) => void;
  children: React.ReactNode;
}) {
  // notes=1：带上公开的标记和自己的标记（旧版 App 不带，只看到提问）
  const key = enabled ? `/api/pins?course=${encodeURIComponent(course)}&page=${encodeURIComponent(page)}&notes=1` : null;
  const { data } = useApi<Pin[]>(key);
  const pins = data ?? [];
  const needLogin = useRequireLogin();
  const toast = useToast();
  const wide = useWide();
  const focus = useQuery("pin");
  const board = useRef<HTMLDivElement>(null);
  const [draft, setDraft] = useState<Draft | null>(null);
  const [active, setActive] = useState<string | null>(null);
  const [hover, setHover] = useState<string | null>(null);
  const [placed, setPlaced] = useState<Placed[]>([]);
  const [marks, setMarks] = useState<Mark[]>([]);
  const [orphans, setOrphans] = useState<string[]>([]);
  const [tick, setTick] = useState(0);
  const [sel, setSel] = useState<Selected | null>(null);
  const [menu, setMenu] = useState<{ ids: string[]; rect: Box } | null>(null);
  const [word, setWord] = useState<{ word: string; context: string; rect: Box } | null>(null);
  const [tip, setTip] = useState(() => {
    try {
      return !localStorage.getItem(TIP_KEY);
    } catch {
      return false;
    }
  });
  const closeTip = () => {
    setTip(false);
    try {
      localStorage.setItem(TIP_KEY, "1");
    } catch {
      // 存不了就算了，下次再提示一次
    }
  };

  // 只给讨论编号（大家看到的编号一致）；划线和想法不编号
  const questions = useMemo(() => pins.filter((p) => !isNote(p)), [pins]);
  const numbered = useMemo(() => new Map([...questions].sort((a, b) => a.createdAt - b.createdAt).map((p, i) => [p.id, i + 1])), [questions]);
  const setPins = useCallback((fn: (old: Pin[]) => Pin[]) => key && mutate<Pin[]>(key, (old) => fn(old ?? [])), [key]);
  const upsert = (p: Pin) => setPins((old) => (old.some((x) => x.id === p.id) ? old.map((x) => (x.id === p.id ? p : x)) : [...old, p]));

  /* 计算位置：内容是异步渲染的，变化时重新打标记、重新量 */
  useLayoutEffect(() => {
    void tick;
    const root = board.current;
    if (!root) return;
    perf("hl:layout", () => layout(root));
  }, [pins, draft, tick]);
  const layout = (root: HTMLElement) => {
    tagAnchors(root);
    const b = root.getBoundingClientRect();
    const out: Placed[] = [];
    const lines: Mark[] = [];
    const lost: string[] = [];
    let ix: TextIndex | null = null;
    const index = () => (ix ??= buildIndex(root));
    const place = (k: string, anchor: string, snippet: string | null, y: number) => {
      const el = findBlock(root, anchor, snippet);
      if (!el) return lost.push(k);
      const r = el.getBoundingClientRect();
      const top = r.top - b.top;
      // 只取点击的高度（横向位置照存，边栏里用不上）；不超过这一段
      out.push({ key: k, y: top + Math.min(r.height - 10, Math.max(12, y * r.height)), top, h: r.height, range: false });
    };
    const mark = (k: string, a: Partial<TextAnchor> & { anchorKey: string; quote?: string | null }, cls: string, dot: boolean) => {
      const at = resolveAnchor(index(), a);
      const rects = at ? rectsOf(index(), at.start, at.end, b) : [];
      if (!rects.length) return lost.push(k);
      lines.push({ key: k, rects, cls });
      if (!dot) return;
      const first = rects[0];
      const last = rects[rects.length - 1];
      out.push({ key: k, y: last.y + last.h / 2, top: first.y, h: last.y + last.h - first.y, range: true });
    };
    for (const p of pins) {
      if (isRange(p)) mark(p.id, p as TextAnchor, markClass(p), !isNote(p) || p.messages.length > 0);
      else place(p.id, p.anchorKey, p.snippet, p.yPct);
    }
    if (draft?.range) mark("draft", draft.range, "hl hl-draft", true);
    else if (draft) place("draft", draft.anchorKey, draft.snippet, draft.yPct);
    out.sort((p, q) => p.y - q.y);
    for (let i = 1; i < out.length; i++) out[i].y = Math.max(out[i].y, out[i - 1].y + PIN_GAP);
    setPlaced((prev) => (JSON.stringify(prev) === JSON.stringify(out) ? prev : out));
    setMarks((prev) => (JSON.stringify(prev) === JSON.stringify(lines) ? prev : lines));
    setOrphans((prev) => (prev.join() === lost.join() ? prev : lost));
  };

  useEffect(() => {
    const root = board.current;
    if (!root) return;
    let raf = 0;
    const bump = () => {
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(() => setTick((t) => t + 1));
    };
    const ro = new ResizeObserver(bump);
    ro.observe(root);
    // 只看讲义本身的变化，覆盖层自己的变化、代码编辑器里敲字不算（否则会一直重算）
    const mo = new MutationObserver((list) => {
      const outside = (m: MutationRecord) => {
        const el = m.target.nodeType === Node.ELEMENT_NODE ? (m.target as Element) : m.target.parentElement;
        return !el?.closest(".pin-layer, .hl-layer, .monaco-editor, .cm-editor");
      };
      if (list.some(outside)) bump();
    });
    mo.observe(root, { childList: true, subtree: true, characterData: true });
    window.addEventListener("resize", bump);
    // 讲义里的 <details> 展开 / 收起不算内容变化，但里面的划线要跟着显示 / 隐藏
    root.addEventListener("toggle", bump, true);
    document.fonts?.ready.then(bump).catch(() => {});
    return () => {
      cancelAnimationFrame(raf);
      ro.disconnect();
      mo.disconnect();
      window.removeEventListener("resize", bump);
      root.removeEventListener("toggle", bump, true);
    };
  }, []);

  /* 选中文字：松开鼠标（或手指）后弹出工具条 */
  useEffect(() => {
    if (!enabled) return;
    let down = false;
    let timer = 0;
    const check = () => {
      const root = board.current;
      const s = window.getSelection();
      if (!root || !s || s.isCollapsed || !s.rangeCount) return setSel(null);
      const r = s.getRangeAt(0);
      const common = r.commonAncestorContainer;
      const host = common.nodeType === Node.ELEMENT_NODE ? (common as Element) : common.parentElement;
      if (!host || host.closest("textarea, input, .pin-layer, .hl-layer, .reader-ui, .cm-editor, .monaco-editor")) return setSel(null);
      // 选区拖出了讲义（拖进目录、侧栏、页头）：只要有一头还在讲义里，就按讲义里的那一段算；两头都在外面（全选）不弹
      if (!root.contains(host)) {
        const inside = root.contains(r.startContainer) || root.contains(r.endContainer);
        if (!inside || !r.intersectsNode(root)) return setSel(null);
      }
      const ix = buildIndex(root);
      const a = anchorFromRange(ix, r);
      if (!a) return setSel(null);
      // viewport 里的外框：选区被截短（过长 / 拖出讲义）时，框住真正会被划的那段
      const span = rectsOf(ix, a.start, a.end, new DOMRect(0, 0, 0, 0));
      const box = span.length
        ? { left: Math.min(...span.map((q) => q.x)), top: Math.min(...span.map((q) => q.y)), right: Math.max(...span.map((q) => q.x + q.w)), bottom: Math.max(...span.map((q) => q.y + q.h)) }
        : r.getBoundingClientRect();
      setMenu(null);
      setSel({
        anchor: { anchorKey: a.anchorKey, startOff: a.startOff, endOff: a.endOff, quote: a.quote, prefix: a.prefix, suffix: a.suffix },
        label: a.block.dataset.anchorLabel ?? null,
        snippet: norm(a.block.textContent).slice(0, 80) || null,
        text: a.quote,
        context: sentenceAround(ix.text, a.start, a.end),
        rect: { left: box.left, top: box.top, right: box.right, bottom: box.bottom },
        truncated: a.truncated,
      });
    };
    const later = (ms = 160) => {
      clearTimeout(timer);
      timer = window.setTimeout(check, ms);
    };
    const onDown = (e: PointerEvent) => {
      if ((e.target as Element | null)?.closest?.(".reader-ui")) return;
      down = true;
    };
    const onUp = () => {
      down = false;
      later(30);
    };
    const onChange = () => !down && later(window.matchMedia("(pointer: coarse)").matches ? 400 : 160);
    const onScroll = () => setSel((s) => (s ? null : s));
    // 键盘：选中文字后按 Tab 直接跳进工具条（工具条在页面最后面，不接管的话要 Tab 很多下）
    const onTab = (e: KeyboardEvent) => {
      if (e.key !== "Tab" || e.shiftKey || e.defaultPrevented || e.ctrlKey || e.altKey || e.metaKey) return;
      const bar = document.querySelector<HTMLElement>(".sel-bar");
      const at = document.activeElement;
      if (!bar || bar.contains(at) || (at && at !== document.body && !board.current?.contains(at))) return;
      const first = bar.querySelector<HTMLElement>("button");
      if (!first) return;
      e.preventDefault();
      first.focus();
    };
    document.addEventListener("keydown", onTab);
    // 鼠标在窗口外松开、窗口失焦时收不到 pointerup，别让“按着”的状态卡住
    window.addEventListener("blur", onUp);
    document.addEventListener("pointerdown", onDown, true);
    document.addEventListener("pointerup", onUp, true);
    document.addEventListener("pointercancel", onUp, true);
    document.addEventListener("selectionchange", onChange);
    document.addEventListener("keyup", onChange);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => {
      clearTimeout(timer);
      document.removeEventListener("pointerdown", onDown, true);
      document.removeEventListener("pointerup", onUp, true);
      document.removeEventListener("pointercancel", onUp, true);
      document.removeEventListener("selectionchange", onChange);
      document.removeEventListener("keyup", onChange);
      document.removeEventListener("keydown", onTab);
      window.removeEventListener("blur", onUp);
      window.removeEventListener("scroll", onScroll);
    };
  }, [enabled]);

  /* Esc 关掉面板和菜单 */
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      setMenu(null);
      setWord(null);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);
  useEffect(() => {
    if (!menu && !word) return;
    const close = () => {
      setMenu(null);
      setWord(null);
    };
    // 点在讲义和工具条之外的地方也收起（点在讲义里的由 onBoardClick 处理）
    const away = (e: PointerEvent) => {
      const t = e.target as Element | null;
      if (t?.closest?.(".reader-ui, .pin-board")) return;
      if (menu) setMenu(null);
    };
    // 页面真的滚动了才收起：点击之前那次滚动的事件可能晚到，手指轻微抖动也会带出一两像素
    const from = window.scrollY;
    const moved = () => {
      if (Math.abs(window.scrollY - from) > 4) close();
    };
    window.addEventListener("scroll", moved, { passive: true });
    document.addEventListener("pointerdown", away, true);
    return () => {
      window.removeEventListener("scroll", moved);
      document.removeEventListener("pointerdown", away, true);
    };
  }, [menu, word]);

  /* 从通知、后台列表、我的笔记跳过来：?pin=id */
  const focused = useRef(false);
  useEffect(() => {
    if (!focus || focused.current || !board.current) return;
    const p = placed.find((x) => x.key === focus);
    const m = marks.find((x) => x.key === focus);
    const y = p ? p.y : m ? m.rects[0].y : null;
    if (y === null) return;
    focused.current = true;
    if (p) setActive(focus);
    else setHover(focus);
    const top = board.current.getBoundingClientRect().top + window.scrollY + y - window.innerHeight / 3;
    window.scrollTo({ top: Math.max(0, top), behavior: "smooth" });
    if (!p) window.setTimeout(() => setHover(null), 2400);
  }, [focus, placed, marks]);

  const panelOpen = !!active && (active === "draft" ? !!draft : pins.some((p) => p.id === active));
  useEffect(() => onPanel?.(panelOpen && wide), [panelOpen, wide, onPanel]);

  const clearSelection = () => {
    window.getSelection()?.removeAllRanges();
    setSel(null);
  };

  /** 点在已有的划线上：弹出同一个工具条 */
  const onBoardClick = (e: React.MouseEvent) => {
    const root = board.current;
    if (!root) return;
    if ((e.target as HTMLElement).closest("a, button, input, textarea, select, label, summary, .reader-ui")) return;
    const s = window.getSelection();
    if (s && !s.isCollapsed) return;
    const b = root.getBoundingClientRect();
    const x = e.clientX - b.left;
    const y = e.clientY - b.top;
    const hits = marks.filter((m) => m.key !== "draft" && m.rects.some((r) => x >= r.x - 1 && x <= r.x + r.w + 1 && y >= r.y - 2 && y <= r.y + r.h + 3));
    if (!hits.length) return setMenu(null);
    // 自己的划线排前面，其次讨论，最后别人的想法
    const rank = (id: string) => {
      const p = pins.find((x) => x.id === id);
      return p?.mine && isNote(p) ? 0 : isNote(p) ? 2 : 1;
    };
    const ids = hits.map((h) => h.key).sort((a, c) => rank(a) - rank(c));
    const m = hits.find((h) => h.key === ids[0]) as Mark;
    const first = m.rects[0];
    const last = m.rects[m.rects.length - 1];
    setSel(null);
    setMenu({ ids, rect: { left: b.left + first.x, top: b.top + first.y, right: b.left + Math.max(first.x + first.w, last.x + last.w), bottom: b.top + last.y + last.h } });
  };

  const create = async (input: Record<string, unknown>) => api<Pin>("/api/pins", { body: { course, page, xPct: 0, yPct: 0, ...input } });

  // 正在保存的划线（同一段文字连点两下只发一次请求）
  const inflight = useRef(new Set<string>());
  const highlight = async (s: Selected, p: { color: HlColor; style: HlStyle }) => {
    if (needLogin()) return;
    const a = s.anchor;
    const id = `${a.anchorKey}:${a.startOff}:${a.endOff}`;
    if (inflight.current.has(id)) return;
    inflight.current.add(id);
    clearSelection();
    setMenu(null);
    closeTip();
    if (s.truncated) toast("选得太长，只划了前 1000 个字", "info");
    try {
      // 这段文字我已经划过（没写想法）：改样式，不重复新建
      const same = pins.find((x) => x.mine && isNote(x) && !x.messages.length && x.anchorKey === a.anchorKey && x.startOff === a.startOff && x.endOff === a.endOff && x.quote === a.quote);
      if (same) upsert(await api<Pin>(`/api/pins/${same.id}/style`, { body: p }));
      else {
        const pin = await create({ ...a, anchorLabel: s.label, snippet: s.snippet, kind: "note", isPublic: false, body: "", color: p.color, style: p.style });
        upsert(pin);
      }
      invalidate("/api/pins/mine");
    } catch (e) {
      toast((e as Error).message, "error");
    } finally {
      inflight.current.delete(id);
    }
  };

  const startDraft = (s: Selected, kind: PinKind) => {
    if (needLogin()) return;
    if (s.truncated) toast("选得太长，只取了前 1000 个字", "info");
    const pref = loadHlPref();
    setDraft({ anchorKey: s.anchor.anchorKey, anchorLabel: s.label, xPct: 0, yPct: 0, snippet: s.snippet, kind, range: { ...s.anchor, ...pref } });
    clearSelection();
    setMenu(null);
    setActive("draft");
    closeTip();
  };

  /** 已有划线 → 同一段文字再开一个草稿（写想法或发起讨论） */
  const fromPin = (p: Pin): Selected => ({
    anchor: { anchorKey: p.anchorKey, startOff: p.startOff ?? 0, endOff: p.endOff ?? 0, quote: p.quote ?? "", prefix: p.prefix ?? "", suffix: p.suffix ?? "" },
    label: p.anchorLabel,
    snippet: p.snippet,
    text: p.quote ?? "",
    context: p.quote ?? "",
    rect: menu?.rect ?? { left: 0, top: 0, right: 0, bottom: 0 },
  });

  const submitDraft = async (body: string, kind: PinKind, isPublic: boolean) => {
    if (!draft) return;
    const { range, ...rest } = draft;
    const pin = await create({ ...rest, ...(range ?? {}), body, kind, isPublic, ...(range && kind === "question" ? { color: null, style: null } : {}) });
    upsert(pin);
    setDraft(null);
    setActive(pin.id);
    invalidate("/api/pins/");
    toast(kind === "question" ? "讨论已发起，管理员会收到通知" : isPublic ? "想法已保存，所有人都能看到" : "想法已保存，只有你自己能看到");
  };

  const jump = (id: string) => {
    const p = placed.find((x) => x.key === id);
    const m = marks.find((x) => x.key === id);
    const y = p ? p.y : m?.rects[0].y;
    if (p) setActive(id);
    else {
      setHover(id);
      window.setTimeout(() => setHover((h) => (h === id ? null : h)), 2000);
    }
    if (y != null && board.current) {
      const top = board.current.getBoundingClientRect().top + window.scrollY + y - window.innerHeight / 3;
      window.scrollTo({ top: Math.max(0, top), behavior: "smooth" });
    }
  };

  const copy = async (text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      toast("已复制");
    } catch {
      toast("浏览器不允许复制，请用 Ctrl + C", "error");
    }
  };

  const activePin = pins.find((p) => p.id === active);
  const litKey = hover ?? active;
  const lit = placed.find((p) => p.key === litKey && !p.range);
  const panel =
    active === "draft" && draft ? (
      <DraftPanel
        number={questions.length + 1}
        label={draft.anchorLabel}
        snippet={draft.range?.quote ?? draft.snippet}
        initialKind={draft.kind}
        onCancel={() => {
          setDraft(null);
          setActive(null);
        }}
        onSubmit={submitDraft}
      />
    ) : activePin ? (
      <ThreadPanel
        pin={activePin}
        number={numbered.get(activePin.id) ?? 0}
        onClose={() => setActive(null)}
        onChange={upsert}
        onRemove={() => {
          setPins((old) => old.filter((p) => p.id !== activePin.id));
          setActive(null);
        }}
      />
    ) : null;

  if (!enabled) return <>{children}</>;

  const menuPins = (menu?.ids ?? []).map((id) => pins.find((p) => p.id === id)).filter((p): p is Pin => !!p);
  const menuMine = menuPins.find((p) => p.mine && isNote(p) && !p.messages.length) ?? menuPins.find((p) => p.mine && isNote(p));
  const menuThreads = menuPins.filter((p) => !isNote(p) || p.messages.length > 0);
  const menuFirst = menuPins[0];

  return (
    <div className="pin-wrap">
      {toolHost &&
        createPortal(
          <span className="row" style={{ gap: 6 }}>
            <PinGuideButton />
          </span>,
          toolHost,
        )}
      {tip && (
        <div className="pin-tip" role="note">
          <Icon name="highlighter" size={18} />
          <span className="grow">
            <b>选中文字就能划线、写想法和讨论。</b>
            电脑上用鼠标拖选，手机上长按。选中英文单词还能查词、加入生词本。
          </span>
          <span className="row pin-tip-acts" style={{ gap: 6 }}>
            <PinGuideButton label="查看使用说明" />
            <button type="button" className="btn btn-quiet btn-sm" onClick={closeTip}>
              知道了
            </button>
          </span>
        </div>
      )}
      <div className="pin-board" ref={board} onClick={onBoardClick}>
        {children}
        <div className="hl-layer" aria-hidden="true">
          {marks.map((m) =>
            m.rects.map((r, i) => (
              <i
                // biome-ignore lint/suspicious/noArrayIndexKey: 同一条划线的第几行
                key={`${m.key}-${i}`}
                className={`${m.cls}${litKey === m.key || menu?.ids[0] === m.key ? " lit" : ""}`}
                style={{ left: r.x, top: r.y, width: r.w, height: r.h }}
              />
            )),
          )}
        </div>
        <div className="pin-layer">
          {lit && <div className="pin-target" style={{ top: lit.top, height: lit.h }} />}
          {placed.map((p) => {
            const pin = pins.find((x) => x.id === p.key);
            const n = p.key === "draft" ? "" : isNote(pin) ? (pin?.messages.length ? "想" : "记") : numbered.get(p.key);
            return (
              <button
                key={p.key}
                type="button"
                className={`pin-dot ${p.key === "draft" ? "draft" : isNote(pin) ? "note" : pinState(pin)}${active === p.key ? " active" : ""}${(pin?.votes ?? 0) >= 2 ? " hot" : ""}`}
                style={{ top: p.y }}
                aria-label={pin ? `${pinKindLabel(pin)}${isNote(pin) ? "" : ` ${n}`}${pin.anchorLabel ? `：${pin.anchorLabel}` : ""}` : "新的想法或讨论"}
                onMouseEnter={() => setHover(p.key)}
                onMouseLeave={() => setHover(null)}
                onClick={(e) => {
                  e.stopPropagation();
                  setActive(p.key);
                }}
              >
                <span>{n}</span>
              </button>
            );
          })}
        </div>
      </div>

      <PinList pins={pins} numbered={numbered} orphans={orphans} active={active} onPick={jump} />

      {sel && !menu && !word && (
        <SelectionBar
          key={`${sel.anchor.anchorKey}:${sel.anchor.startOff}:${sel.anchor.endOff}`}
          rect={sel.rect}
          text={sel.text}
          mode="select"
          onHighlight={(p) => highlight(sel, p)}
          onThought={() => startDraft(sel, "note")}
          onDiscuss={() => startDraft(sel, "question")}
          onLookup={() => {
            setWord({ word: sel.text, context: sel.context, rect: sel.rect });
            setSel(null);
          }}
          onCopy={() => {
            void copy(sel.text);
            clearSelection();
          }}
          onClose={clearSelection}
        />
      )}
      {menu && menuFirst && !word && (
        <SelectionBar
          key={menu.ids.join()}
          rect={menu.rect}
          text={menuFirst.quote ?? ""}
          mode="mark"
          current={menuMine?.color ? { color: menuMine.color, style: menuMine.style ?? "marker" } : null}
          threads={menuThreads.length}
          onHighlight={
            menuMine
              ? async (p) => {
                  try {
                    upsert(await api<Pin>(`/api/pins/${menuMine.id}/style`, { body: p }));
                  } catch (e) {
                    toast((e as Error).message, "error");
                  }
                }
              : (p) => highlight(fromPin(menuFirst), p)
          }
          onRemove={
            menuMine && !menuMine.messages.length
              ? async () => {
                  setMenu(null);
                  try {
                    await api(`/api/pins/${menuMine.id}`, { method: "DELETE" });
                    setPins((old) => old.filter((p) => p.id !== menuMine.id));
                    invalidate("/api/pins/mine");
                  } catch (e) {
                    toast((e as Error).message, "error");
                  }
                }
              : undefined
          }
          onThought={() => {
            if (menuMine) {
              setActive(menuMine.id);
              setMenu(null);
            } else startDraft(fromPin(menuFirst), "note");
          }}
          onDiscuss={() => startDraft(fromPin(menuFirst), "question")}
          onOpen={() => {
            setActive(menuThreads[0].id);
            setMenu(null);
          }}
          onLookup={() => {
            setWord({ word: menuFirst.quote ?? "", context: menuFirst.quote ?? "", rect: menu.rect });
            setMenu(null);
          }}
          onCopy={() => {
            void copy(menuFirst.quote ?? "");
            setMenu(null);
          }}
          onClose={() => setMenu(null)}
        />
      )}
      {word && (
        <WordPop
          word={word}
          course={course}
          page={page}
          onClose={() => {
            setWord(null);
            clearSelection();
          }}
        />
      )}

      {panel && wide && panelHost && createPortal(<div className="pin-panel">{panel}</div>, panelHost)}
      {panel && !wide && (
        <>
          <div className="pin-sheet-backdrop" onClick={() => setActive(null)} />
          <div className="pin-sheet" role="dialog" aria-label={active === "draft" ? "新的想法或讨论" : "讨论"}>
            {panel}
          </div>
        </>
      )}
    </div>
  );
}

/** 查词卡片：电脑上贴着选中的词弹出，手机上从底部弹出 */
function WordPop({ word, course, page, onClose }: { word: { word: string; context: string; rect: Box }; course: string; page: string; onClose: () => void }) {
  const ref = useRef<HTMLDivElement>(null);
  const [pos, setPos] = useState<{ left: number; top: number } | null>(null);
  const narrow = window.matchMedia("(max-width: 599px)").matches;
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el || narrow) return;
    // 卡片内容是异步查出来的，高度会变：每次变了重新摆
    const place = () => {
      const w = el.offsetWidth;
      const h = el.offsetHeight;
      const r = word.rect;
      const left = Math.min(window.innerWidth - w - 12, Math.max(12, (r.left + r.right) / 2 - w / 2));
      const roomBelow = window.innerHeight - r.bottom - 18;
      const roomAbove = r.top - 18;
      const top = h <= roomBelow || roomBelow >= roomAbove ? r.bottom + 10 : r.top - h - 10;
      setPos({ left, top: Math.max(12, Math.min(top, window.innerHeight - h - 12)) });
    };
    place();
    const ro = new ResizeObserver(place);
    ro.observe(el);
    return () => ro.disconnect();
  }, [word, narrow]);
  return (
    <>
      <div className="word-pop-backdrop" onClick={onClose} />
      <div
        ref={ref}
        className={`reader-ui word-pop${narrow ? " sheet" : ""}`}
        style={narrow ? undefined : pos ? { left: pos.left, top: pos.top } : { left: -9999, top: 0 }}
        role="dialog"
        aria-label={`查词：${word.word}`}
      >
        <WordCard word={word.word} context={word.context} course={course} page={page} compact onClose={onClose} />
      </div>
    </>
  );
}

/** 正文末尾：本页的钉子 */
type PinState = "open" | "answered" | "resolved";
const pinState = (p: Pin | undefined): PinState => (p?.status === "resolved" ? "resolved" : p?.answered ? "answered" : "open");
const STATE_LABEL: Record<PinState, string> = { open: "等回复", answered: "有回复", resolved: "已解决" };

/** 静态的编号徽标（列表、讨论框标题里用） */
function PinBadge({ n, state }: { n: number | string | undefined; state: PinState | "draft" | "note" }) {
  return (
    <span className={`pin-badge ${state}`} aria-hidden="true">
      {n}
    </span>
  );
}

function StateChip({ state }: { state: PinState }) {
  return <span className={`pin-state ${state}`}>{STATE_LABEL[state]}</span>;
}

/** 被钉住的那段原文 */
function Quote({ text }: { text: string | null }) {
  if (!text) return null;
  return (
    <blockquote className="pin-quote">
      <span className="clamp-2">{text}</span>
    </blockquote>
  );
}

function Avatar({ name, agent }: { name: string; agent: boolean }) {
  return <span className={`pin-avatar${agent ? " agent" : ""}`}>{agent ? "AI" : [...name.trim()][0] ?? "?"}</span>;
}

function PinList({ pins, numbered, orphans, active, onPick }: { pins: Pin[]; numbered: Map<string, number>; orphans: string[]; active: string | null; onPick: (id: string) => void }) {
  const qs = pins.filter((p) => !isNote(p)).sort((a, b) => Number(a.status === "resolved") - Number(b.status === "resolved") || b.votes - a.votes || a.createdAt - b.createdAt);
  const notes = pins.filter(isNote).sort((a, b) => a.createdAt - b.createdAt);
  if (!pins.length) return null;
  return (
    <>
      {qs.length > 0 && (
        <section className="pin-list" aria-labelledby="pins-h">
          <div className="section-head">
            <h2 id="pins-h" className="h3">
              本页的讨论
            </h2>
            <span className="small sub num">{qs.length} 个</span>
          </div>
          <ul className="card card-flush">
            {qs.map((p) => (
              <li key={p.id}>
                <button type="button" className={`pin-row${active === p.id ? " active" : ""}`} onClick={() => onPick(p.id)}>
                  <PinBadge n={numbered.get(p.id)} state={pinState(p)} />
                  <span className="pin-row-main">
                    <span className="clamp-2">{p.messages[0]?.body}</span>
                    <span className="small sub">
                      {p.anchorLabel ?? "这一页"}
                      {orphans.includes(p.id) && (isRange(p) ? " · 当前语言的讲义里找不到这段原文" : " · 原文已变")}
                      {p.messages.length > 1 && ` · ${p.messages.length - 1} 条回复`}
                      {p.votes > 0 && ` · ${p.votes} 人也想问`}
                    </span>
                  </span>
                  <StateChip state={pinState(p)} />
                </button>
              </li>
            ))}
          </ul>
        </section>
      )}
      {notes.length > 0 && (
        <section className="pin-list" aria-labelledby="notes-h">
          <div className="section-head">
            <h2 id="notes-h" className="h3">
              划线与想法
            </h2>
            <span className="small sub num">{notes.length} 个</span>
          </div>
          <ul className="card card-flush">
            {notes.map((p) => (
              <li key={p.id}>
                <button type="button" className={`pin-row${active === p.id ? " active" : ""}`} onClick={() => onPick(p.id)}>
                  <PinBadge n={p.messages.length ? "想" : "记"} state="note" />
                  <span className="pin-row-main">
                    <span className={`clamp-2${!p.messages.length && isRange(p) ? ` hl-quote hl-c-${p.color ?? "yellow"}` : ""}`}>{p.messages[0]?.body ?? p.quote ?? p.snippet ?? "（没有写备注）"}</span>
                    <span className="small sub">
                      {p.anchorLabel ?? "这一页"}
                      {orphans.includes(p.id) && (isRange(p) ? " · 当前语言的讲义里找不到这段原文" : " · 原文已变")}
                      {` · ${pinKindLabel(p)} · ${p.mine ? "我" : p.author} · ${relativeTime(p.createdAt)}`}
                    </span>
                  </span>
                  <span className="pin-state">{p.isPublic ? "公开" : "只给自己"}</span>
                </button>
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  );
}

function DraftPanel({
  number,
  label,
  snippet,
  initialKind = "question",
  onCancel,
  onSubmit,
}: {
  number: number;
  label: string | null;
  snippet: string | null;
  initialKind?: PinKind;
  onCancel: () => void;
  onSubmit: (body: string, kind: PinKind, isPublic: boolean) => Promise<void>;
}) {
  const [kind, setKind] = useState<PinKind>(initialKind);
  const [isPublic, setPublic] = useState(false);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const sending = useRef(false);
  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (sending.current) return;
    if (kind === "question" && !text.trim()) return setError("请写下你想讨论的问题");
    sending.current = true;
    setBusy(true);
    setError(null);
    try {
      await onSubmit(text.trim(), kind, kind === "note" && isPublic);
    } catch (err) {
      setError((err as Error).message);
      setBusy(false);
    } finally {
      sending.current = false;
    }
  };
  return (
    <form className="pin-thread" onSubmit={submit}>
      <header className="pin-thread-head">
        <PinBadge n={kind === "note" ? "想" : number} state={kind === "note" ? "note" : "draft"} />
        <span className="pin-thread-meta">
          <span className="pin-eyebrow">{kind === "note" ? "写想法" : "发起讨论"}</span>
          <span className="pin-thread-title">{label ?? "这一页"}</span>
        </span>
        <button type="button" className="icon-btn" aria-label="取消" onClick={onCancel}>
          <Icon name="close" size={14} stroke={2} />
        </button>
      </header>
      <Quote text={snippet} />
      <Seg
        label="类型"
        value={kind}
        onChange={(k) => {
          setKind(k);
          setError(null);
        }}
        options={[
          { value: "note" as const, label: "想法" },
          { value: "question" as const, label: "讨论" },
        ]}
      />
      {kind === "note" && (
        <Seg
          label="谁能看到这个想法"
          value={isPublic ? "public" : "private"}
          onChange={(v) => setPublic(v === "public")}
          options={[
            { value: "private" as const, label: "只给自己" },
            { value: "public" as const, label: "公开" },
          ]}
        />
      )}
      <p className="small sub">
        {kind === "question"
          ? "讨论所有人都能看到，同学、管理员和 AI 助手都可以回答，管理员会收到通知。"
          : isPublic
            ? "公开的想法所有人都能看到，同学可以在下面回复；之后可以改成只给自己。"
            : "这个想法只有你自己能看到，可以用来记录心得；之后可以改成公开。"}
      </p>
      <div className="pin-compose">
        <MarkdownEditor
          variant="inline"
          autoFocus
          ctrlEnterSubmit
          disabled={busy}
          value={text}
          ariaLabel={kind === "note" ? "想法" : "讨论的问题"}
          placeholder={kind === "note" ? "写下你的想法（可以不写，只划线）" : "请写下哪一步没有看懂，或者想和大家讨论什么"}
          onChange={setText}
        />
        <div className="pin-compose-bar">
          <span className="small sub">Ctrl + Enter 发送</span>
          <button type="submit" className="btn btn-primary btn-sm" disabled={busy}>
            {busy ? "正在保存…" : kind === "note" ? "保存想法" : "发起讨论"}
          </button>
        </div>
      </div>
      {error && (
        <span className="small" role="alert" style={{ color: "var(--bad-ink)" }}>
          {error}
        </span>
      )}
    </form>
  );
}

function ThreadPanel({ pin, number, onClose, onChange, onRemove }: { pin: Pin; number: number; onClose: () => void; onChange: (p: Pin) => void; onRemove: () => void }) {
  const { me } = useMe();
  const toast = useToast();
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [thinking, setThinking] = useState(false);
  const ai = useApi<{ enabled: boolean }>("/api/ai/status");
  const isAdmin = !!me.isAdmin;
  const note = isNote(pin);
  const acting = useRef(false);
  const act = async (fn: () => Promise<Pin | void>) => {
    if (acting.current) return;
    acting.current = true;
    setBusy(true);
    try {
      const p = await fn();
      if (p) onChange(p);
    } catch (e) {
      toast((e as Error).message, "error");
    } finally {
      acting.current = false;
      setBusy(false);
    }
  };
  const send = (e: React.FormEvent) => {
    e.preventDefault();
    if (!text.trim()) return;
    void act(async () => {
      const p = await api<Pin>(`/api/pins/${pin.id}/messages`, { body: { body: text.trim() } });
      setText("");
      return p;
    });
  };
  const askAi = async () => {
    setThinking(true);
    await act(() => api<Pin>(`/api/pins/${pin.id}/ai`, { body: {} }));
    setThinking(false);
  };
  const remove = () =>
    act(async () => {
      await api(`/api/pins/${pin.id}`, { method: "DELETE" });
      invalidate("/api/pins/");
      onRemove();
    });

  if (note)
    return (
      <div className="pin-thread">
        <header className="pin-thread-head">
          <PinBadge n={pin.messages.length ? "想" : "记"} state="note" />
          <span className="pin-thread-meta">
            <span className="pin-eyebrow">
              {pin.mine ? `我的${pinKindLabel(pin)}` : `${pin.author} 的${pinKindLabel(pin)}`} · {pin.isPublic ? "公开" : "只有你自己能看到"}
            </span>
            <span className="pin-thread-title">{pin.anchorLabel ?? "这一页"}</span>
          </span>
          <button type="button" className="icon-btn" aria-label="关闭" onClick={onClose}>
            <Icon name="close" size={14} stroke={2} />
          </button>
        </header>
        <Quote text={pin.quote ?? pin.snippet} />
        {pin.messages.length > 0 ? (
          <ol className="pin-msgs">
            {pin.messages.map((m) => (
              <li key={m.id} className="pin-msg">
                <Avatar name={m.author} agent={false} />
                <div className="pin-msg-main">
                  <span className="pin-msg-meta">
                    <b>{m.author}</b>
                    <span className="sub">{relativeTime(m.createdAt)}</span>
                  </span>
                  <Prose className="prose md-inline pin-msg-body" source={m.body} />
                </div>
              </li>
            ))}
          </ol>
        ) : (
          <p className="small sub">{isRange(pin) ? "这段文字已经划线，还没有写想法。" : "这一段已经标记，还没有写备注。"}</p>
        )}
        {(pin.mine || isAdmin) && (
          <div className="pin-actions">
            {pin.mine && (
              <button type="button" className="btn btn-quiet btn-sm" disabled={busy} onClick={() => act(() => api<Pin>(`/api/pins/${pin.id}/visibility`, { body: { isPublic: !pin.isPublic } }))}>
                {pin.isPublic ? "改为只给自己" : "改为公开"}
              </button>
            )}
            <button type="button" className="btn btn-quiet btn-sm" disabled={busy} onClick={remove}>
              {isRange(pin) ? (pin.messages.length ? "删除想法和划线" : "删除划线") : "删除标记"}
            </button>
          </div>
        )}
        {me.role ? (
          <form className="pin-compose" onSubmit={send}>
            <MarkdownEditor
              variant="inline"
              ctrlEnterSubmit
              disabled={busy}
              value={text}
              ariaLabel={pin.mine ? "写想法" : "回复"}
              placeholder={pin.mine ? "写下你的想法" : "写下你的看法"}
              onChange={setText}
            />
            <div className="pin-compose-bar">
              <span className="small sub">Ctrl + Enter 发送</span>
              <button type="submit" className="btn btn-primary btn-sm" disabled={busy || !text.trim()}>
                {pin.mine ? "保存想法" : "回复"}
              </button>
            </div>
          </form>
        ) : (
          <Link to={loginHref(location.pathname + location.search)} className="btn btn-quiet btn-sm pin-login">
            登录后参与讨论
          </Link>
        )}
      </div>
    );

  return (
    <div className="pin-thread">
      <header className="pin-thread-head">
        <PinBadge n={number} state={pinState(pin)} />
        <span className="pin-thread-meta">
          <span className="pin-eyebrow">
            讨论 {number} · <StateChip state={pinState(pin)} />
          </span>
          <span className="pin-thread-title">{pin.anchorLabel ?? "这一页"}</span>
        </span>
        <button type="button" className="icon-btn" aria-label="关闭" onClick={onClose}>
          <Icon name="close" size={14} stroke={2} />
        </button>
      </header>
      <Quote text={pin.quote ?? pin.snippet} />
      <ol className="pin-msgs">
        {pin.messages.map((m, i) => (
          <li key={m.id} className={`pin-msg${m.agent ? " agent" : ""}${i === 0 ? " first" : ""}`}>
            <Avatar name={m.author} agent={m.agent} />
            <div className="pin-msg-main">
              <span className="pin-msg-meta">
                <b>{m.author}</b>
                {i === 0 && <span className="pin-tag">发起</span>}
                <span className="sub">{relativeTime(m.createdAt)}</span>
              </span>
              <Prose className="prose md-inline pin-msg-body" source={m.body} />
            </div>
          </li>
        ))}
      </ol>
      <div className="pin-actions">
        {me.role ? (
          <button type="button" className={`btn btn-sm ${pin.voted ? "btn-soft" : "btn-quiet"}`} disabled={busy} onClick={() => act(() => api<Pin>(`/api/pins/${pin.id}/vote`, { body: {} }))}>
            我也想问{pin.votes > 0 ? ` · ${pin.votes}` : ""}
          </button>
        ) : (
          pin.votes > 0 && <span className="sub">{pin.votes} 人也想问</span>
        )}
        {me.role && ai.data?.enabled && pin.status !== "resolved" && (
          <button type="button" className="btn btn-quiet btn-sm" disabled={busy} onClick={askAi}>
            {thinking ? "AI 正在想…" : "请 AI 回答"}
          </button>
        )}
        {(pin.mine || isAdmin) && (
          <button
            type="button"
            className="btn btn-quiet btn-sm"
            disabled={busy}
            onClick={() => act(() => api<Pin>(`/api/pins/${pin.id}/resolve`, { body: { resolved: pin.status !== "resolved" } }))}
          >
            {pin.status === "resolved" ? "重新打开" : "明白了，标成已解决"}
          </button>
        )}
        {((pin.mine && !pin.answered) || isAdmin) && (
          <button type="button" className="btn btn-quiet btn-sm" disabled={busy} onClick={remove}>
            {pin.mine && !pin.answered ? "撤回" : "删除"}
          </button>
        )}
      </div>
      {me.role ? (
        <form className="pin-compose" onSubmit={send}>
          <MarkdownEditor
            variant="inline"
            ctrlEnterSubmit
            disabled={busy}
            value={text}
            ariaLabel="回复"
            placeholder={pin.mine ? "补充一句，或者接着问" : "你知道答案？写下来"}
            onChange={setText}
          />
          <div className="pin-compose-bar">
            <span className="small sub">Ctrl + Enter 发送</span>
            <button type="submit" className="btn btn-primary btn-sm" disabled={busy || !text.trim()}>
              回复
            </button>
          </div>
        </form>
      ) : (
        <Link to={loginHref(location.pathname + location.search)} className="btn btn-quiet btn-sm pin-login">
          登录后参与讨论
        </Link>
      )}
    </div>
  );
}
