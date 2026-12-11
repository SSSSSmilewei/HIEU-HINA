/**
 * 单岛闯关路线（/oj/explore/:id，2026-12-11）：登岛以后，这个算法专题的全部题目
 * 排成一条 S 形盘山路，从第 1 关一直蜿蜒到最后的 Boss 关。
 *
 *   已通关：翠绿关卡 + 胜利小旗，走过的路点亮成金色
 *   下一关：第一道还没通过的题，金色关卡 + 勇者 + 呼吸光环 +「下一关」旗标
 *   未到达：淡一些，但照样能点（平台规矩：不做服务端硬锁，只是视觉建议）
 *   例题：金色星星徽标；最后一关：Boss（岛的专属大地标站在旁边，通关后加冕）
 *
 * 顶栏：返回群岛、知识点法典（m.card 教学讲解 + m.outro 思路 + OI Wiki 原链）、地图 / 清单切换。
 * 地图按宽度排版：电脑每行 5–6 关；手机把地形缩到 2/3（每个像素格正好 2 个物理像素），每行 4 关。
 * 关卡按钮、文字都在不缩放的界面层里，任何宽度下都清楚。全部用真实数据（/oj/index.json + /api/oj/bank）。
 */
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import type { BankProblem, OjModule } from "../../shared/ojBank";
import { DIFFICULTY_TEXT, tagLabel, type Difficulty } from "../../shared/ojMeta";
import { usePixelSkin } from "../pixel/skin";
import { BIOME } from "../pixel/palette";
import { NODE_FACE, hashSeed, rng } from "../pixel/gen";
import { PxIcon, PxLabel, PxNode, seaStyle } from "../pixel/Px";
import { routeLand, smoothMarked, trail, type Pt } from "../pixel/terrain";
import { questLayout, islandProgress, type IslandTheme, type QuestNode } from "./archipelago";
import { spriteSize } from "./ArchipelagoMap";

const K = 3;
const VIEW_KEY = "hiana.quest-view";
const DIFF_PIPS: Record<string, number> = { easy: 1, medium: 2, hard: 3 };
const reduced = () => typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;

export interface IslandQuestMapProps {
  m: OjModule;
  /** 第几座岛（从 0 开始） */
  index: number;
  theme: IslandTheme;
  byId: Map<string, BankProblem>;
  solved: Set<string>;
  loggedIn: boolean;
  backLabel: string;
  onBack: (from: HTMLElement) => void;
  onGo: (problemId: string, from: HTMLElement) => void;
}

const two = (n: number) => String(n).padStart(2, "0");

export function IslandQuestMap({ m, index, theme, byId, solved, loggedIn, backLabel, onBack, onGo }: IslandQuestMapProps) {
  usePixelSkin();
  const B = BIOME[theme.biome] ?? BIOME.tropic!;
  const prog = islandProgress(m, solved);
  const [mode, setMode] = useState<"map" | "list">(() => {
    try {
      return localStorage.getItem(VIEW_KEY) === "list" ? "list" : "map";
    } catch {
      return "map";
    }
  });
  const pickMode = (v: "map" | "list") => {
    setMode(v);
    try {
      localStorage.setItem(VIEW_KEY, v);
    } catch {
      /* 存不了就只管这一次 */
    }
  };
  const [codex, setCodex] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);
  const [vw, setVw] = useState(() => (typeof window === "undefined" ? 1280 : window.innerWidth));
  useLayoutEffect(() => {
    const el = scrollRef.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setVw(el.clientWidth));
    ro.observe(el);
    setVw(el.clientWidth);
    return () => ro.disconnect();
  }, [mode]);

  // 手机：地形缩到 2/3；排版宽度按 20px 取整，拖动窗口时不至于每一像素都重算地形
  const z = vw <= 640 ? 2 / 3 : 1;
  const W = Math.min(1200, Math.max(480, Math.floor(vw / z / 20) * 20));
  const top = vw <= 640 ? 210 : 190;
  const layout = useMemo(() => questLayout(m.problems, solved, m.examples, W, { top, rowH: vw <= 640 ? 168 : 150 }), [m, solved, W, top, vw]);
  const nextIdx = layout.nodes.findIndex((n) => n.state === "next");
  const curIdx = nextIdx >= 0 ? nextIdx : layout.nodes.length - 1;

  // 地形：沿路线长出盘山大岛；路分「走过的（到下一关为止）」和「没走的」两段
  const gw = Math.ceil(W / K);
  const gh = Math.ceil(layout.H / K);
  const geo = useMemo(() => {
    const { pts, marks } = smoothMarked(
      layout.path.map(([x, y]) => [x / K, y / K] as Pt),
      1,
    );
    const seed = hashSeed(`quest:${m.id}`);
    const land = routeLand(pts, gw, gh, seed, theme.biome, vw <= 640 ? 30 : 27, K);
    const cut = nextIdx < 0 ? pts.length : marks[layout.nodeAt[nextIdx]!] ?? 0;
    const lit = cut > 1 ? trail(pts.slice(0, cut + 1), gw, gh, true, K) : "";
    const dim = cut < pts.length - 1 ? trail(pts.slice(Math.max(0, cut)), gw, gh, false, K) : "";
    return { pts, land, lit, dim, seed };
  }, [layout, m.id, gw, gh, theme.biome, nextIdx, vw]);

  // 岛上的地标与小物：放在陆地上、离路和关卡远一点（确定性随机，同一座岛每次一样）。
  // 关卡按钮在不缩放的界面层里（约 64×80 屏幕像素），换算回地形坐标要除以缩放比
  const decor = useMemo(() => {
    const R = rng(geo.seed ^ 0x5bd1e995);
    const out: { name: string; x: number; y: number; k: number; w: number; h: number }[] = [];
    const L = geo.land.land;
    const nearPath = (x: number, y: number, d: number) => geo.pts.some(([px, py], i) => i % 3 === 0 && Math.abs(px - x) < d && Math.abs(py - y) < d);
    const nodeHalfW = 44 / z;
    const nodeUp = 46 / z;
    const nodeDown = 64 / z;
    const hits = (a: { l: number; t: number; r: number; b: number }, b: { l: number; t: number; r: number; b: number }) => a.l < b.r && b.l < a.r && a.t < b.b && b.t < a.b;
    const pool = theme.scatter;
    const want = Math.min(16, 5 + Math.round(layout.nodes.length / 2.5));
    for (let t = 0; out.length < want && t < 1500; t++) {
      const name = pool[out.length % pool.length]!;
      const k = out.length < 2 ? 3 : 2;
      const [sw, sh] = spriteSize(name);
      const w = sw * k;
      const h = sh * k;
      const cx = Math.floor(R() * gw);
      const cy = Math.floor(R() * gh);
      const hw = Math.ceil(w / 2 / K) + 1;
      const hh = Math.ceil(h / K);
      // 底边两角、顶边中点都要在陆地上
      if (!L[cy]?.[cx] || !L[cy]?.[cx - hw] || !L[cy]?.[cx + hw] || !L[cy - hh]?.[cx] || !L[cy + 2]?.[cx]) continue;
      // 不压路：底边、腰、顶三处都离路远一点
      if (nearPath(cx, cy, 7) || nearPath(cx - hw, cy, 6) || nearPath(cx + hw, cy, 6) || nearPath(cx, cy - hh / 2, 6) || nearPath(cx, cy - hh, 5)) continue;
      const x = cx * K;
      const y = cy * K;
      const box = { l: x - w / 2 - 6, t: y - h - 6, r: x + w / 2 + 6, b: y + 4 };
      if (layout.nodes.some((n) => hits(box, { l: n.x - nodeHalfW, t: n.y - nodeUp, r: n.x + nodeHalfW, b: n.y + nodeDown }))) continue;
      if (out.some((o) => hits(box, { l: o.x - o.w / 2 - 10, t: o.y - o.h - 10, r: o.x + o.w / 2 + 10, b: o.y + 10 }))) continue;
      if (y - h < 120) continue;
      out.push({ name, x, y, k, w, h });
    }
    return out;
  }, [geo, gw, gh, theme.scatter, layout.nodes, z]);

  // 海上的小物：浪花、帆船、礁石（只放海里）
  const seaBits = useMemo(() => {
    const R = rng(geo.seed ^ 0x27d4eb2f);
    const L = geo.land.land;
    const out: { name: string; x: number; y: number }[] = [];
    const pool = ["wave", "wave", "sailboat", "reef", "wave", "fish", "gull", "buoy"];
    for (let t = 0; out.length < 12 && t < 500; t++) {
      const cx = Math.floor(R() * gw);
      const cy = Math.floor(R() * gh);
      let clear = true;
      for (let dy = -9; dy <= 9 && clear; dy += 3) for (let dx = -9; dx <= 9 && clear; dx += 3) if (L[cy + dy]?.[cx + dx]) clear = false;
      if (!clear || cy * K < 60) continue;
      if (out.some((o) => Math.abs(o.x - cx * K) < 90 && Math.abs(o.y - cy * K) < 70)) continue;
      out.push({ name: pool[out.length % pool.length]!, x: cx * K, y: cy * K });
    }
    return out;
  }, [geo, gw, gh]);

  // 打开时把「下一关」滚到视口中间
  useEffect(() => {
    if (mode !== "map") return;
    const el = scrollRef.current;
    const n = layout.nodes[curIdx];
    if (el && n && curIdx > 0) el.scrollTo({ top: Math.max(0, n.y * z - el.clientHeight / 2) });
    // 只在进页面 / 切回地图时滚一次
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [mode]);

  // 关卡卡片
  const [card, setCard] = useState<{ node: QuestNode; ax: number; ay: number } | null>(null);
  const opener = useRef<HTMLElement | null>(null);
  const openCard = (node: QuestNode, el: HTMLElement) => {
    opener.current = el;
    const r = el.getBoundingClientRect();
    setCard({ node, ax: r.x + r.width / 2, ay: r.y + r.height / 2 });
  };
  useEffect(() => {
    if (!card) return;
    const close = () => setCard(null);
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && close();
    let wheel = 0;
    const onWheel = (e: WheelEvent) => {
      wheel += Math.abs(e.deltaY);
      if (wheel > 60) close();
    };
    document.addEventListener("keydown", onKey);
    window.addEventListener("wheel", onWheel, { passive: true });
    return () => {
      document.removeEventListener("keydown", onKey);
      window.removeEventListener("wheel", onWheel);
    };
  }, [card]);
  useEffect(() => {
    if (!card && opener.current?.isConnected) opener.current.focus({ preventScroll: true });
  }, [card]);

  const jumpNext = () => {
    const el = scrollRef.current;
    const n = layout.nodes[curIdx];
    if (mode === "list") pickMode("map");
    if (!el || !n) return;
    el.scrollTo({ top: Math.max(0, n.y * z - el.clientHeight / 2), behavior: reduced() ? "auto" : "smooth" });
    window.setTimeout(() => {
      const btn = el.querySelector<HTMLElement>(`[data-node="${n.index}"]`);
      if (btn) openCard(n, btn);
    }, reduced() ? 0 : 380);
  };

  // Boss 关的专属地标：站在 Boss 关卡旁边（来路的另一侧），底边和关卡底边齐平
  const boss = layout.nodes[layout.nodes.length - 1];
  const [bw, bh] = spriteSize(theme.boss);
  const bossMark = useMemo(() => {
    if (!boss) return null;
    const prev = layout.nodes[layout.nodes.length - 2];
    const w = bw * 3;
    const side = prev && prev.x > boss.x ? -1 : prev && prev.x < boss.x ? 1 : boss.x > W / 2 ? -1 : 1;
    let x = boss.x + side * (46 / z + 6) - (side < 0 ? w : 0);
    if (x < 6 || x + w > W - 6) x = boss.x - side * (46 / z + 6) - (side > 0 ? w : 0);
    return { x, y: boss.y + 30 / z - bh * 3 };
  }, [boss, layout.nodes, bw, bh, W, z]);
  const heroAt = layout.nodes[curIdx];
  const islandTitle = `第 ${index + 1} 岛 · ${theme.name}`;

  return (
    <div className={`iq-page biome-${theme.biome}${codex ? " codex-open" : ""}`}>
      {/* 顶栏：返回、岛名与进度、知识点法典、视图切换 */}
      <header className="iq-hud">
        <button type="button" className="px-btn iq-back" onClick={(e) => onBack(e.currentTarget)}>
          ← {backLabel}
        </button>
        <div className="iq-title">
          <small>{islandTitle}</small>
          <h1>{m.title}</h1>
        </div>
        <div className="iq-prog" role="img" aria-label={`已通过 ${prog.done} / ${prog.total} 题${prog.crowned ? "，已加冕" : ""}`}>
          <span className="arc-bar">
            <i style={{ width: `${prog.total ? (prog.done / prog.total) * 100 : 0}%` }} />
          </span>
          <span className="n">
            {prog.done}/{prog.total}
          </span>
          <span className="arc-stars" aria-hidden="true">
            {prog.crowned ? <PxIcon name="crown" k={1} /> : null}
            {[0, 1, 2].map((j) => (
              <i key={j} className={j < prog.stars ? "on" : ""} />
            ))}
          </span>
        </div>
        <div className="iq-actions">
          {!prog.crowned && (
            <button type="button" className="px-btn go iq-next" onClick={jumpNext}>
              ▶ 下一关 {two(curIdx + 1)}
            </button>
          )}
          <button type="button" className="px-btn iq-codex-btn" aria-expanded={codex} aria-controls="iq-codex" onClick={() => setCodex((v) => !v)}>
            <PxIcon name="scroll" k={1} /> 知识点法典
          </button>
          <div className="iq-seg" role="radiogroup" aria-label="视图">
            <button type="button" role="radio" aria-checked={mode === "map"} className={mode === "map" ? "on" : ""} onClick={() => pickMode("map")}>
              RPG 地图
            </button>
            <button type="button" role="radio" aria-checked={mode === "list"} className={mode === "list" ? "on" : ""} onClick={() => pickMode("list")}>
              题目清单
            </button>
          </div>
        </div>
      </header>

      {mode === "map" ? (
        <div key="map" className="iq-scroll" ref={scrollRef} style={seaStyle(theme.biome)} role="region" aria-label={`${islandTitle} 闯关路线`}>
          <div className="iq-stage" style={{ width: W * z, height: layout.H * z }}>
            <div className="iq-world" style={{ width: W, height: layout.H, transform: z === 1 ? undefined : `scale(${z})` }} aria-hidden="true">
              <div className="iq-land" dangerouslySetInnerHTML={{ __html: geo.land.svg }} />
              {seaBits.map((b, j) => (
                <span key={`sb-${j}`} className={`arc-bit bob${j % 2 ? " d2" : ""}${b.name === "gull" ? " fly" : ""}`} style={{ left: b.x, top: b.y }}>
                  <PxIcon name={b.name} k={b.name === "sailboat" ? 3 : 2} />
                </span>
              ))}
              {geo.dim && <div className="iq-trail" dangerouslySetInnerHTML={{ __html: geo.dim }} />}
              {geo.lit && <div className="iq-trail is-lit" dangerouslySetInnerHTML={{ __html: geo.lit }} />}
              {decor.map((d, j) => (
                <span key={`d-${j}`} className={`iq-decor${d.name === "airship" || d.name === "sparkle" ? " fly" : ""}`} style={{ left: d.x - d.w / 2, top: d.y - d.h, zIndex: Math.round(d.y) }}>
                  <PxIcon name={d.name} k={d.k} />
                </span>
              ))}
              {/* 起点码头 */}
              {layout.path[0] && (
                <span className="iq-decor" style={{ left: layout.path[0][0] - 50, top: layout.path[0][1] - 4, zIndex: 1 }}>
                  <PxIcon name="pier" k={2} />
                </span>
              )}
              {/* Boss 关的专属地标：站在最后一关后面 */}
              {boss?.boss && bossMark && (
                <span className={`iq-boss-mark${prog.crowned ? " is-crowned" : ""}`} style={{ left: bossMark.x, top: bossMark.y, zIndex: Math.round(boss.y) }}>
                  <PxIcon name={theme.boss} k={3} />
                </span>
              )}
            </div>

            {/* 界面层：关卡按钮、岛名横幅、勇者（不缩放） */}
            <div className="iq-ui">
              <div className="iq-banner" style={{ left: 14, top: 14 }}>
                <PxLabel str={islandTitle} opts={{ k: 2, color: B.banner, style: theme.biome }} />
              </div>
              {layout.nodes.map((n) => (
                <QuestButton key={n.id} n={n} p={byId.get(n.id)} z={z} total={layout.nodes.length} onOpen={(el) => openCard(n, el)} />
              ))}
              {heroAt && !prog.crowned && (
                <span className="iq-hero" style={{ left: heroAt.x * z - 58 < 4 ? heroAt.x * z + 30 : heroAt.x * z - 58, top: heroAt.y * z - 62 }} aria-hidden="true">
                  <PxIcon name="hero" k={3} />
                </span>
              )}
            </div>
          </div>
          <p className="iq-foot">
            {loggedIn ? "提交通过的题会自动点亮关卡；未到达的关卡也可以直接挑战。" : "游客可以直接挑战任意关卡；登录后才会记录通关进度。"}
          </p>
        </div>
      ) : (
        <div key="list" className="iq-scroll iq-list-wrap" ref={scrollRef}>
          <QuestList m={m} nodes={layout.nodes} byId={byId} onGo={onGo} />
        </div>
      )}

      <Codex m={m} open={codex} onClose={() => setCodex(false)} />
      {card && <QuestCard card={card} p={byId.get(card.node.id)} total={layout.nodes.length} onClose={() => setCard(null)} onGo={onGo} />}
    </div>
  );
}

/* ---------- 一个关卡 ---------- */

function QuestButton({ n, p, z, total, onOpen }: { n: QuestNode; p?: BankProblem; z: number; total: number; onOpen: (el: HTMLElement) => void }) {
  const size = n.boss ? 34 : 26;
  const nodeK = 2;
  const w = (size + 4) * nodeK;
  const h = (size + 8) * nodeK;
  const face = n.state === "done" ? NODE_FACE.won : n.boss ? NODE_FACE.boss : undefined;
  const pips = DIFF_PIPS[p?.difficulty ?? ""] ?? 0;
  const label = `第 ${n.index + 1} 关${n.boss ? "（Boss）" : ""}：${p?.title ?? n.id}${n.example ? "，例题" : ""}${p?.difficulty ? `，${DIFFICULTY_TEXT[p.difficulty as Difficulty]}` : ""}，${n.state === "done" ? "已通过" : n.state === "next" ? "下一关" : "未通过"}`;
  return (
    <button
      type="button"
      data-node={n.index}
      className={`iq-node is-${n.state}${n.boss ? " is-boss" : ""}${n.example ? " is-example" : ""}`}
      style={{ left: n.x * z - w / 2, top: n.y * z - h / 2 }}
      onClick={(e) => onOpen(e.currentTarget)}
      aria-label={label}
      title={p?.title}
    >
      {n.state === "next" && <span className="iq-halo" aria-hidden="true" />}
      <span className="iq-node-body">
        <PxNode icon={n.boss ? "crown" : "none"} state={n.state === "next" ? "next" : n.state === "done" ? "done" : "open"} k={nodeK} size={size} face={face} />
      </span>
      {!n.boss && <span className="iq-num">{two(n.index + 1)}</span>}
      {n.state === "done" && (
        <span className="iq-badge flag" aria-hidden="true">
          <PxIcon name="pennant" k={2} />
        </span>
      )}
      {n.example && (
        <span className="iq-badge star" aria-hidden="true">
          <PxIcon name="star" k={2} />
        </span>
      )}
      <span className="iq-pips" aria-hidden="true">
        {[0, 1, 2].map((j) => (
          <i key={j} className={j < pips ? `on d${pips}` : ""} />
        ))}
      </span>
      {(n.state === "next" || n.boss) && <span className={`iq-tag${n.boss ? " boss" : ""}`}>{n.state === "next" ? (n.boss ? "Boss · 下一关" : "下一关") : `Boss · ${two(total)}`}</span>}
    </button>
  );
}

/* ---------- 关卡卡片（跟手弹出） ---------- */

function QuestCard({ card, p, total, onClose, onGo }: { card: { node: QuestNode; ax: number; ay: number }; p?: BankProblem; total: number; onClose: () => void; onGo: (id: string, el: HTMLElement) => void }) {
  const { node: n, ax, ay } = card;
  const goRef = useRef<HTMLButtonElement>(null);
  useEffect(() => goRef.current?.focus({ preventScroll: true }), [n.id]);
  const W = 340;
  const right = ax > window.innerWidth / 2;
  const left = Math.max(10, Math.min(window.innerWidth - W - 10, right ? ax - W - 50 : ax + 50));
  const top = Math.max(70, Math.min(window.innerHeight - 330, ay - 90));
  const diff = p?.difficulty as Difficulty | undefined;
  const status = n.state === "done" ? "已通过" : n.state === "next" ? "建议挑战" : "尚未通过";
  return (
    <div className="px-board adv-card show iq-card" role="dialog" aria-label={`第 ${n.index + 1} 关：${p?.title ?? n.id}`} style={{ left, top, width: W }}>
      <div className="px-bh">
        <span className="no">{two(n.index + 1)}</span>
        <span className="nm">
          第 {n.index + 1} / {total} 关
        </span>
        <span className="rt">{status}</span>
        <button type="button" className="x" aria-label="关闭" onClick={onClose}>
          ×
        </button>
      </div>
      <div className="bd">
        <div className="ic">
          <PxIcon name={n.boss ? "crown" : n.state === "done" ? "pennant" : n.example ? "star" : "terminal"} k={2.5} />
        </div>
        <div className="iq-card-title">
          <b>{p?.title ?? n.id}</b>
          <span className="iq-card-id">{n.id}</span>
        </div>
        <div className="iq-card-chips">
          {diff && <span className={`iq-chip d-${diff}`}>{DIFFICULTY_TEXT[diff]}</span>}
          {n.example && <span className="iq-chip gold">★ 例题</span>}
          {n.boss && <span className="iq-chip boss">Boss 关</span>}
          <span className={`iq-chip ${n.state === "done" ? "ok" : n.state === "next" ? "now" : ""}`}>{status}</span>
          {(p?.tags ?? []).slice(0, 3).map((t) => (
            <span key={t} className="iq-chip tag">
              {tagLabel(t)}
            </span>
          ))}
        </div>
        <p className="lead">
          {n.boss ? "本岛的最后一关：通过后整座岛加冕。" : n.example ? "例题：先读知识点法典，再动手做这一道。" : n.state === "open" ? "关卡没有锁，随时可以挑战；按顺序做难度更平滑。" : "在作业台里写代码、提交，通过即点亮这一关。"}
        </p>
        <div className="row">
          <button type="button" ref={goRef} className="px-btn go" onClick={(e) => onGo(n.id, e.currentTarget)}>
            {n.state === "done" ? "再挑战一次" : "进入作业台挑战"} ▶
          </button>
        </div>
      </div>
    </div>
  );
}

/* ---------- 题目清单（速查模式） ---------- */

function QuestList({ m, nodes, byId, onGo }: { m: OjModule; nodes: QuestNode[]; byId: Map<string, BankProblem>; onGo: (id: string, el: HTMLElement) => void }) {
  return (
    <section className="px-board iq-list" aria-label={`${m.title} 题目清单`}>
      <div className="px-bh">
        <span className="no">≡</span>
        <span className="nm">题目清单 · {m.title}</span>
        <span className="rt">{nodes.length} 关</span>
      </div>
      <ol>
        {nodes.map((n) => {
          const p = byId.get(n.id);
          const diff = p?.difficulty as Difficulty | undefined;
          return (
            <li key={n.id} className={`is-${n.state}`}>
              <button type="button" onClick={(e) => onGo(n.id, e.currentTarget)}>
                <span className="st" aria-label={n.state === "done" ? "已通过" : n.state === "next" ? "下一关" : "未通过"}>
                  <PxIcon name={n.state === "done" ? "check" : n.state === "next" ? "flag" : n.boss ? "crown" : "map"} k={1} />
                </span>
                <span className="no">{two(n.index + 1)}</span>
                <span className="tt">{p?.title ?? n.id}</span>
                {n.example && <span className="iq-chip gold">★ 例题</span>}
                {n.boss && <span className="iq-chip boss">Boss</span>}
                {n.state === "next" && <span className="iq-chip now">下一关</span>}
                {diff && <span className={`iq-chip d-${diff}`}>{DIFFICULTY_TEXT[diff]}</span>}
              </button>
            </li>
          );
        })}
      </ol>
    </section>
  );
}

/* ---------- 知识点法典（抽屉） ---------- */

function Codex({ m, open, onClose }: { m: OjModule; open: boolean; onClose: () => void }) {
  const [html, setHtml] = useState("");
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open || html) return;
    let alive = true;
    import("../markdown").then(({ renderMarkdown }) => alive && setHtml(renderMarkdown(m.card)));
    return () => {
      alive = false;
    };
  }, [open, html, m.card]);
  useEffect(() => setHtml(""), [m.id]);
  // onClose 每次渲染都是新函数；放 ref 里，免得父组件一重渲染就把焦点拽回法典
  const closeRef = useRef(onClose);
  closeRef.current = onClose;
  useEffect(() => {
    if (!open) return;
    ref.current?.focus({ preventScroll: true });
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && closeRef.current();
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [open]);
  return (
    <aside id="iq-codex" className={`px-board iq-codex${open ? " is-open" : ""}`} aria-label={`知识点法典：${m.title}`} hidden={!open}>
      <div className="px-bh">
        <PxIcon name="scroll" k={1} />
        <span className="nm">知识点法典 · {m.title}</span>
        <button type="button" className="x" aria-label="关闭知识点法典" onClick={onClose}>
          ×
        </button>
      </div>
      <div className="iq-codex-body" ref={ref} tabIndex={-1}>
        {html ? <div className="iq-md" dangerouslySetInnerHTML={{ __html: html }} /> : <p className="iq-muted">正在展开法典…</p>}
        {m.outro && (
          <section className="iq-outro">
            <h2>这一类题的思路</h2>
            <p>{m.outro}</p>
          </section>
        )}
        <p className="iq-muted">
          原文与更多内容见{" "}
          <a href={m.source} target="_blank" rel="noopener noreferrer">
            OI Wiki 对应页面
          </a>
          （CC BY-SA 4.0）。
        </p>
      </div>
    </aside>
  );
}
