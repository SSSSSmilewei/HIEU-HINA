/**
 * 算法群岛 · 试炼世界（/oj/explore，2026-12-11）：一张大世界海图，九个算法专题 = 九座地貌各异的岛，
 * 全部默认开放（没有迷雾、没有先后锁），点哪座岛就登哪座岛。
 *
 * 分两层画：
 *   地形层（.arc-world）按缩放比 transform: scale，里面是海色、航路、岛、地标、帆船、罗盘、浮云（全是像素 SVG）；
 *   界面层（.arc-ui）不缩放，岛名牌、进度条、可点区按缩放后的坐标摆，字在任何缩放下都清楚。
 * 交互：拖动平移、按钮 / Ctrl+滚轮缩放、「适应」回到总览；左边「航海目录」点一座岛跳过去。
 * 鼠标点岛直接登岛；手指点第一下先出说明卡，再点「登岛挑战」（触屏没有悬停）。
 * 键盘：Tab 走到岛，Enter 登岛；Esc 关说明卡。
 * 进度全部来自真实通过记录；星星 = 通过三分之一、三分之二、全部；全部通过整座岛加冕发光。
 */
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import type { OjModule } from "../../shared/ojBank";
import { usePixelSkin } from "../pixel/skin";
import { BIOME } from "../pixel/palette";
import { hashSeed, island, rng } from "../pixel/gen";
import { PxCloud, PxIcon, seaStyle } from "../pixel/Px";
import { spriteGrid } from "../pixel/sprites";
import { dotRoute, rose, seaPatch } from "../pixel/terrain";
import { WORLD_K, archipelagoLayout, archipelagoTotals, islandProgress, routeCurve, themeFor, type IslandProgress, type IslandTheme, type WorldSpot } from "./archipelago";

const sizeCache = new Map<string, [number, number]>();
/** 精灵的格子宽高 */
export function spriteSize(name: string): [number, number] {
  const hit = sizeCache.get(name);
  if (hit) return hit;
  const g = spriteGrid(name);
  const s: [number, number] = [Math.max(0, ...g.map((r) => r.length)), g.length];
  sizeCache.set(name, s);
  return s;
}

const reduced = () => typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;
/** 窄于这个宽度（手机、平板竖放、小窗口）用竖排海图，目录牌子变成顶上一条 */
const PORTRAIT_BELOW = 1100;

export interface ArchipelagoMapProps {
  modules: OjModule[];
  solved: Set<string>;
  loggedIn: boolean;
  onExit: (from: HTMLElement) => void;
  onEnter: (id: string, from: HTMLElement) => void;
}

interface Isle {
  m: OjModule;
  i: number;
  theme: IslandTheme;
  prog: IslandProgress;
  spot: WorldSpot;
  /** 岛的像素尺寸（含描边） */
  pw: number;
  ph: number;
  seed: number;
}

/** 三颗星 + 皇冠（文字版，读屏用 aria-label） */
function Stars({ n, crowned }: { n: number; crowned: boolean }) {
  return (
    <span className="arc-stars" role="img" aria-label={crowned ? "全部通过，已加冕" : `${n} / 3 颗星`}>
      {crowned ? <PxIcon name="crown" k={1} /> : null}
      {[0, 1, 2].map((j) => (
        <i key={j} className={j < n ? "on" : ""} aria-hidden="true" />
      ))}
    </span>
  );
}

export function ArchipelagoMap({ modules, solved, loggedIn, onExit, onEnter }: ArchipelagoMapProps) {
  usePixelSkin();
  const mapRef = useRef<HTMLDivElement>(null);
  const [view, setView] = useState({ w: typeof window === "undefined" ? 1280 : window.innerWidth, h: typeof window === "undefined" ? 800 : window.innerHeight });
  const portrait = view.w < PORTRAIT_BELOW;
  const [tocOpen, setTocOpen] = useState(() => typeof window === "undefined" || window.innerWidth >= PORTRAIT_BELOW);
  // 竖排时海图从目录牌子（收起状态）下面开始画：量牌子头部的高度
  const headRef = useRef<HTMLDivElement>(null);
  const [headH, setHeadH] = useState(120);
  useLayoutEffect(() => {
    const el = headRef.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setHeadH(el.offsetHeight));
    ro.observe(el);
    setHeadH(el.offsetHeight);
    return () => ro.disconnect();
  }, []);

  const layout = useMemo(
    () =>
      archipelagoLayout(
        modules.map((m) => m.problems.length),
        portrait,
        modules.map((m) => m.id),
      ),
    [modules, portrait],
  );
  const isles: Isle[] = useMemo(
    () =>
      modules.map((m, i) => {
        const spot = layout.spots[i]!;
        return { m, i, theme: themeFor(m.id, i), prog: islandProgress(m, solved), spot, pw: (spot.cw + 6) * WORLD_K, ph: (spot.ch + 7) * WORLD_K, seed: hashSeed(`arc:${m.id}`) };
      }),
    [modules, solved, layout],
  );
  const totals = useMemo(() => archipelagoTotals(modules, solved), [modules, solved]);

  // 视口尺寸（海图区域）
  useLayoutEffect(() => {
    const el = mapRef.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setView({ w: el.clientWidth, h: el.clientHeight }));
    ro.observe(el);
    setView({ w: el.clientWidth, h: el.clientHeight });
    return () => ro.disconnect();
  }, []);

  // 缩放：默认「适应」——整张海图放进视口（电脑上扣掉目录牌子的宽度）；手机按宽度铺满、上下滚
  const sideW = !portrait && tocOpen ? 316 : 0;
  const topPad = portrait ? headH + 30 + 22 : 0;
  const fit = useMemo(() => {
    if (portrait) return Math.max(0.4, Math.min(1, (view.w - 8) / layout.W));
    return Math.max(0.42, Math.min(1.1, Math.min((view.w - sideW - 24) / layout.W, (view.h - 24) / layout.H)));
  }, [portrait, view, layout, sideW]);
  const [zoom, setZoom] = useState<number | null>(null);
  const z = zoom ?? fit;
  const stageW = layout.W * z;
  const stageH = layout.H * z;
  const offX = portrait ? Math.max(0, (view.w - stageW) / 2) : sideW + Math.max(12, (view.w - sideW - stageW) / 2);
  const offY = portrait ? topPad : Math.max(12, (view.h - stageH) / 2);

  // 缩放时保持视口中心对准的那一点不动
  const pendingCenter = useRef<{ wx: number; wy: number } | null>(null);
  const zoomTo = useCallback(
    (next: number | null) => {
      const el = mapRef.current;
      if (el) pendingCenter.current = { wx: (el.scrollLeft + el.clientWidth / 2 - offX) / z, wy: (el.scrollTop + el.clientHeight / 2 - offY) / z };
      setZoom(next === null ? null : Math.max(0.4, Math.min(2, next)));
    },
    [offX, offY, z],
  );
  useLayoutEffect(() => {
    const el = mapRef.current;
    const c = pendingCenter.current;
    if (!el || !c) return;
    pendingCenter.current = null;
    el.scrollLeft = c.wx * z + offX - el.clientWidth / 2;
    el.scrollTop = c.wy * z + offY - el.clientHeight / 2;
  }, [z, offX, offY]);

  // Ctrl / ⌘ + 滚轮缩放（普通滚轮照常滚动）
  useEffect(() => {
    const el = mapRef.current;
    if (!el) return;
    const onWheel = (e: WheelEvent) => {
      if (!e.ctrlKey && !e.metaKey) return;
      e.preventDefault();
      zoomTo(z * (e.deltaY < 0 ? 1.12 : 1 / 1.12));
    };
    el.addEventListener("wheel", onWheel, { passive: false });
    return () => el.removeEventListener("wheel", onWheel);
  }, [z, zoomTo]);

  // 拖动平移（拖过就不当点击）
  const drag = useRef<{ x: number; y: number; l: number; t: number; moved: boolean } | null>(null);
  const dragged = useRef(false);
  const [dragging, setDragging] = useState(false);
  const onPointerDown = (e: React.PointerEvent) => {
    if (e.pointerType !== "mouse" || e.button !== 0) return; // 触屏用原生滚动
    const el = mapRef.current;
    if (el) drag.current = { x: e.clientX, y: e.clientY, l: el.scrollLeft, t: el.scrollTop, moved: false };
  };
  const onPointerMove = (e: React.PointerEvent) => {
    const d = drag.current;
    const el = mapRef.current;
    if (!d || !el) return;
    const dx = e.clientX - d.x;
    const dy = e.clientY - d.y;
    if (!d.moved && Math.abs(dx) + Math.abs(dy) > 6) {
      d.moved = true;
      setDragging(true);
    }
    if (d.moved) {
      el.scrollLeft = d.l - dx;
      el.scrollTop = d.t - dy;
    }
  };
  const endDrag = () => {
    if (drag.current?.moved) {
      dragged.current = true;
      setTimeout(() => (dragged.current = false), 0);
    }
    drag.current = null;
    setDragging(false);
  };

  // 悬停 / 聚焦 / 触屏点过的岛：显示说明卡
  const [hover, setHover] = useState<number | null>(null);
  const [pinned, setPinned] = useState<number | null>(null);
  const shown = pinned ?? hover;
  const lastPointer = useRef<string>("mouse");
  useEffect(() => {
    if (pinned === null) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setPinned(null);
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [pinned]);

  const enter = (i: number, el: HTMLElement) => {
    if (dragged.current) return;
    if (lastPointer.current === "touch" && pinned !== i) {
      setPinned(i);
      return;
    }
    onEnter(isles[i]!.m.id, el);
  };

  // 目录：跳到某座岛，岛闪一下
  const [flash, setFlash] = useState<number | null>(null);
  const jumpTo = (i: number) => {
    const el = mapRef.current;
    const s = isles[i]?.spot;
    if (!el || !s) return;
    el.scrollTo({ left: s.x * z + offX - el.clientWidth / 2 + sideW / 2, top: s.y * z + offY - el.clientHeight / 2, behavior: reduced() ? "auto" : "smooth" });
    setFlash(i);
    window.setTimeout(() => setFlash((f) => (f === i ? null : f)), 1300);
    if (portrait) setTocOpen(false);
  };

  // 开场：手机上滚到第一座还没加冕的岛
  useEffect(() => {
    if (!portrait) return;
    const i = isles.findIndex((x) => !x.prog.crowned);
    const s = isles[Math.max(0, i)]?.spot;
    const el = mapRef.current;
    if (el && s && i > 0) el.scrollTo({ top: Math.max(0, s.y * z + offY - 200) });
    // 只在第一次排好版后滚一次
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [portrait, isles.length]);

  // 海面上的小物件（浪花、礁石），确定性随机、避开岛
  const seaBits = useMemo(() => {
    const R = rng(hashSeed(`arc-sea:${portrait}`));
    const out: { name: string; x: number; y: number; bob: boolean }[] = [];
    const busy = layout.spots.map((s) => ({ x: s.x, y: s.y, rx: ((s.cw + 6) * WORLD_K) / 2 + 60, ry: ((s.ch + 7) * WORLD_K) / 2 + 80 }));
    const pool = ["wave", "wave", "wave", "rock", "reef", "whirl", "fish", "buoy", "wave", "gull"];
    for (let t = 0; out.length < (portrait ? 18 : 30) && t < 400; t++) {
      const x = 30 + R() * (layout.W - 90);
      const y = 30 + R() * (layout.H - 70);
      if (busy.some((b) => ((x - b.x) / b.rx) ** 2 + ((y - b.y) / b.ry) ** 2 < 1)) continue;
      if (out.some((o) => Math.abs(o.x - x) < 80 && Math.abs(o.y - y) < 60)) continue;
      if (x < layout.rose.x + 150 && x > layout.rose.x - 30 && y > layout.rose.y - 30 && y < layout.rose.y + 150) continue;
      const name = pool[Math.floor(R() * pool.length)]!;
      out.push({ name, x: Math.round(x), y: Math.round(y), bob: name !== "rock" && name !== "reef" });
    }
    return out;
  }, [layout, portrait]);

  const sea = seaStyle("tropic");
  const routeSvg = useMemo(
    () => layout.routes.map(([a, b], j) => dotRoute(routeCurve(layout.spots[a]!, layout.spots[b]!, j % 2 ? 0.12 : -0.12), layout.W, layout.H, 3, 6, "p")),
    [layout],
  );

  const card = shown !== null ? isles[shown] : undefined;

  return (
    <div className={`arc-page${tocOpen ? "" : " toc-closed"}${portrait ? " is-portrait" : ""}`}>
      <aside className={`adv-side arc-side${tocOpen ? " is-open" : ""}`} aria-label="算法群岛与航海目录">
        <div className="adv-side-head" ref={headRef}>
          <button type="button" className="px-btn adv-exit" onClick={(e) => onExit(e.currentTarget)}>
            ← 返回题库
          </button>
          <h1>
            <small>算法试炼 · 九大专题自由探索</small>
            算法群岛 · 试炼世界
          </h1>
          <div className="arc-totals">
            <span className="px-cnt" title="全部题目都通过的岛会加冕">
              <PxIcon name="crown" k={1} />
              加冕 <b>{totals.crowned}</b> / {totals.islands} 岛
            </span>
            <span className="px-cnt" title="九座岛的题目去重后统计">
              <PxIcon name="check" k={1} />
              已解 <b>{totals.solved}</b> / {totals.problems} 题
            </span>
          </div>
          {!loggedIn && <p className="arc-guest">游客可以直接登岛做题；登录后才会记录通关进度。</p>}
        </div>
        <button type="button" className="px-bh adv-toc-toggle" aria-expanded={tocOpen} aria-controls="arc-toc" onClick={() => setTocOpen((v) => !v)}>
          <span>航海目录</span>
          <span className="rt">
            {isles.length} 座岛 {tocOpen ? "▾" : "▸"}
          </span>
        </button>
        <nav id="arc-toc" className="adv-toc arc-toc" aria-label="航海目录" hidden={!tocOpen}>
          {isles.map((s) => (
            <button type="button" key={s.m.id} className={`adv-toc-item arc-toc-item${s.prog.crowned ? " is-passed" : ""}`} onClick={() => jumpTo(s.i)}>
              <span className="no">{String(s.i + 1).padStart(2, "0")}</span>
              <span className="t">
                <span className="tt">{s.theme.name}</span>
                <small>
                  {s.m.title} · {s.prog.done}/{s.prog.total}
                </small>
              </span>
              <span className="s" aria-hidden="true">
                <PxIcon name={s.prog.crowned ? "crown" : s.prog.done ? "flag" : "map"} k={1} />
              </span>
            </button>
          ))}
        </nav>
      </aside>

      <div
        ref={mapRef}
        className={`arc-map${dragging ? " dragging" : ""}`}
        style={sea}
        onPointerDown={onPointerDown}
        onPointerMove={onPointerMove}
        onPointerUp={endDrag}
        onPointerLeave={endDrag}
        onPointerCancel={() => (drag.current = null)}
        role="region"
        aria-label="算法群岛 · 试炼世界 海图"
      >
        <div className="arc-stage" style={{ width: offX + stageW + (portrait ? 0 : 24), height: offY + stageH + 24 }}>
          <div className="arc-world" style={{ left: offX, top: offY, width: layout.W, height: layout.H, transform: `scale(${z})` }} aria-hidden="true">
            {/* 每座岛周围的本地海色 */}
            {isles.map((s) => {
              const w = Math.round((s.pw * 1.55) / 3);
              const h = Math.round((s.ph * 1.75) / 3);
              return (
                <div key={`patch-${s.m.id}`} className="arc-patch" style={{ left: s.spot.x - (w * 3) / 2, top: s.spot.y - (h * 3) / 2 + 10 }} dangerouslySetInnerHTML={{ __html: seaPatch(w, h, BIOME[s.theme.biome]?.seaBg ?? "#8CCBD9", s.seed, 3) }} />
              );
            })}
            {/* 自由航路（不分先后） */}
            {routeSvg.map((svg, j) => (
              <div key={`route-${j}`} className="arc-route" dangerouslySetInnerHTML={{ __html: svg }} />
            ))}
            {/* 海面小物 */}
            {seaBits.map((b, j) => (
              <span key={`bit-${j}`} className={`arc-bit${b.bob ? " bob" : ""}${j % 2 ? " d2" : ""}${b.name === "gull" ? " fly" : ""}`} style={{ left: b.x, top: b.y }}>
                <PxIcon name={b.name} k={b.name === "wave" ? 3 : 2} />
              </span>
            ))}
            {/* 玫瑰罗盘 */}
            <div className="arc-rose" style={{ left: layout.rose.x, top: layout.rose.y }} dangerouslySetInnerHTML={{ __html: rose(3) }} />
            {/* 岛 */}
            {isles.map((s) => (
              <div
                key={`isle-${s.m.id}`}
                className={`arc-isle${shown === s.i ? " is-hover" : ""}${s.prog.crowned ? " is-crowned" : ""}${flash === s.i ? " is-flash" : ""}`}
                style={{ left: s.spot.x - s.pw / 2, top: s.spot.y - s.ph / 2, width: s.pw, height: s.ph }}
              >
                <div className="arc-isle-land" dangerouslySetInnerHTML={{ __html: island(s.spot.cw, s.spot.ch, s.seed, s.theme.biome, WORLD_K) }} />
                {s.theme.landmarks.map((l, j) => {
                  const [gw, gh] = spriteSize(l.name);
                  const k = j === 0 ? l.k + 1 : l.k;
                  const fly = l.name === "airship" || l.name === "sparkle";
                  return (
                    <span
                      key={j}
                      className={`arc-mark${fly ? " fly" : ""}${j === 0 ? " main" : ""}`}
                      style={{ left: s.pw / 2 + l.fx * s.pw - (gw * k) / 2, top: s.ph / 2 - 6 + l.fy * s.ph - gh * k + (j === 0 ? 30 : 12) }}
                    >
                      <PxIcon name={l.name} k={k} />
                    </span>
                  );
                })}
                {s.prog.crowned && (
                  <span className="arc-crown" style={{ left: s.pw / 2 - 18, top: -34 }}>
                    <PxIcon name="crown" k={3} />
                  </span>
                )}
              </div>
            ))}
            {/* 帆船 */}
            {layout.boats.map((b, j) => (
              <span key={`boat-${j}`} className={`arc-boat${j % 2 ? " d2" : ""}`} style={{ left: b.x, top: b.y }}>
                <PxIcon name="sailboat" k={3} />
              </span>
            ))}
            {/* 浮云 */}
            {layout.clouds.map((c, j) => (
              <span key={`cloud-${j}`} className={`arc-cloud${j % 2 ? " d2" : ""}`} style={{ left: c.x, top: c.y }}>
                <PxCloud w={c.w} h={Math.round(c.w * 0.36)} seed={hashSeed(`arc-cloud:${j}`)} tone="day" />
              </span>
            ))}
          </div>

          {/* 界面层：不缩放，按缩放后的坐标摆 */}
          <div className="arc-ui" style={{ left: offX, top: offY }}>
            {isles.map((s) => {
              const left = (s.spot.x - s.pw / 2) * z;
              const top = (s.spot.y - s.ph / 2 - 30) * z;
              return (
                <div key={`ui-${s.m.id}`}>
                  <button
                    type="button"
                    className="arc-hit"
                    style={{ left, top, width: s.pw * z, height: (s.ph + 30) * z }}
                    onPointerDown={(e) => (lastPointer.current = e.pointerType)}
                    onMouseEnter={() => setHover(s.i)}
                    onMouseLeave={() => setHover((h) => (h === s.i ? null : h))}
                    onFocus={() => setHover(s.i)}
                    onBlur={() => setHover((h) => (h === s.i ? null : h))}
                    onClick={(e) => enter(s.i, e.currentTarget)}
                    aria-label={`第 ${s.i + 1} 岛 ${s.theme.name}（${s.m.title}）：已通过 ${s.prog.done} / ${s.prog.total} 题${s.prog.crowned ? "，已加冕" : ""}。登岛挑战`}
                  />
                  <div className={`arc-plate${shown === s.i ? " is-hover" : ""}${s.prog.crowned ? " is-crowned" : ""}`} style={{ left: s.spot.x * z, top: (s.spot.y + s.ph / 2) * z - 14 }} aria-hidden="true">
                    <div className="arc-plate-name">
                      <span className="no">{String(s.i + 1).padStart(2, "0")}</span>
                      <b>{s.theme.name}</b>
                    </div>
                    <div className="arc-plate-sub">{s.m.title}</div>
                    <div className="arc-plate-prog">
                      <span className="arc-bar">
                        <i style={{ width: `${s.prog.total ? (s.prog.done / s.prog.total) * 100 : 0}%` }} />
                      </span>
                      <span className="n">
                        {s.prog.done}/{s.prog.total}
                      </span>
                      <Stars n={s.prog.stars} crowned={s.prog.crowned} />
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* 缩放按钮 */}
      <div className="arc-zoom" role="group" aria-label="海图缩放">
        <button type="button" className="px-btn" onClick={() => zoomTo(z * 1.25)} aria-label="放大">
          ＋
        </button>
        <button type="button" className="px-btn" onClick={() => zoomTo(z / 1.25)} aria-label="缩小">
          －
        </button>
        <button type="button" className="px-btn" onClick={() => zoomTo(null)} aria-label="适应窗口，看全部岛屿">
          总览
        </button>
      </div>

      {card && (
        <IsleCard
          s={card}
          z={z}
          offX={offX - (mapRef.current?.scrollLeft ?? 0)}
          offY={offY - (mapRef.current?.scrollTop ?? 0)}
          pinned={pinned !== null}
          onClose={() => setPinned(null)}
          onEnter={(el) => onEnter(card.m.id, el)}
        />
      )}
    </div>
  );
}

/** 岛的说明卡：电脑上悬停出现在岛旁边；触屏点岛后钉住，带「登岛挑战」按钮 */
function IsleCard({ s, z, offX, offY, pinned, onClose, onEnter }: { s: Isle; z: number; offX: number; offY: number; pinned: boolean; onClose: () => void; onEnter: (el: HTMLElement) => void }) {
  const W = 300;
  const cx = offX + s.spot.x * z;
  const right = cx > window.innerWidth / 2;
  const half = (s.pw / 2) * z;
  const left = Math.max(10, Math.min(window.innerWidth - W - 10, right ? cx - half - W - 10 : cx + half + 10));
  const top = Math.max(10, Math.min(window.innerHeight - 260, offY + (s.spot.y - s.ph / 2) * z));
  const ex = s.m.examples.length;
  return (
    <div className={`px-board arc-card${pinned ? " is-pinned" : ""}`} style={{ left, top, width: W }} role={pinned ? "dialog" : "tooltip"} aria-label={`第 ${s.i + 1} 岛 ${s.theme.name}`}>
      <div className="px-bh">
        <span className="no">{String(s.i + 1).padStart(2, "0")}</span>
        <span className="nm">{s.theme.name}</span>
        <span className="rt">{s.m.title}</span>
        {pinned && (
          <button type="button" className="x" aria-label="关闭" onClick={onClose}>
            ×
          </button>
        )}
      </div>
      <div className="bd">
        <p className="lead">{s.theme.intro}</p>
        <div className="arc-card-prog">
          <span className="arc-bar">
            <i style={{ width: `${s.prog.total ? (s.prog.done / s.prog.total) * 100 : 0}%` }} />
          </span>
          <span>
            已通过 {s.prog.done} / {s.prog.total} 题
          </span>
          <Stars n={s.prog.stars} crowned={s.prog.crowned} />
        </div>
        <p className="arc-card-meta">
          共 {s.prog.total} 关{ex ? ` · 例题 ${ex} 道` : ""} · 最后一关是 Boss 关
        </p>
        {pinned ? (
          <div className="row">
            <button type="button" className="px-btn go" onClick={(e) => onEnter(e.currentTarget)}>
              登岛挑战 ▶
            </button>
          </div>
        ) : (
          <p className="arc-card-hint">▶ 点击登岛挑战</p>
        )}
      </div>
    </div>
  );
}
