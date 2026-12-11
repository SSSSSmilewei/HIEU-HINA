/**
 * 世界地图（探险模式，学习线用；算法试炼的群岛另见 ArchipelagoMap.tsx）：
 * 一门课（或刷题区的模块群）是一片海域，一章一座岛；岛和岛之间走海路。
 * 一座岛是一个场景（照素材演示第 09–14 块）：大岛上主线蜿蜒，城堡 / Boss 在海上小岛，
 * 宝箱在沙洲，装饰散在海里，岛名横幅、起点 / 下一关 / Boss 标签都在场景里。
 * 战争迷雾：已通过的岛全亮，当前岛可玩，相邻一座岛只露灰色轮廓，其余盖云；
 * 完成进度推进后云会散开、新航线点亮（有动画）。
 * 进度全部用真实数据（已完成标记、OJ 通过记录、测验成绩），不显示编造的游戏数值。
 * 键盘：Tab 走到关卡按钮，Enter 打开关卡卡片，Esc 关闭。
 */
import { useEffect, useMemo, useRef, useState } from "react";
import { navigate } from "../router";
import { usePixelSkin, pixelSwitch } from "../pixel/skin";
import { BIOME, fogMap } from "../pixel/palette";
import { hashSeed, pad, rng, road, sail } from "../pixel/gen";
import { PxCloud, PxIcon, PxIsland, PxLabel, PxNode, seaStyle } from "../pixel/Px";
import { ISLE_K, ambientKeep, revealPlan, sceneDoors, sceneRects, worldLayout, type AdvIsland, type PlacedNode } from "./model";
import { isBigKind } from "./model";
import { ITEM_KIND_LABEL } from "../../shared/light";

const KIND_ICON: Record<string, string> = {
  lecture: "lecture",
  video: "video",
  reading: "reading",
  section: "section",
  lab: "lab",
  assignment: "assignment",
  project: "project",
  quiz: "quiz",
  exam: "exam",
  card: "scroll",
  problem: "terminal",
  group: "stack",
  chest: "chest",
};
const KIND_TEXT: Record<string, string> = {
  ...ITEM_KIND_LABEL,
  card: "知识卡",
  problem: "题目",
  group: "题组",
  chest: "宝箱",
};
const WHAT: Record<string, string> = {
  lecture: "看视频、读讲义，做完理解检查就过关。",
  reading: "读一篇说明，读完就过关。",
  section: "讨论课的练习，在作业台里写代码、提交。",
  lab: "实验：在作业台里写代码、运行、提交，全部通过即过关。",
  assignment: "作业：在作业台里写代码，全部题目通过即过关。",
  project: "城堡关：官方项目拆成一个个小关，代码写进你的仓库。",
  quiz: "小测验：限时完成。",
  exam: "Boss 关：限时测验，及格线 70%。",
  card: "这一模块的知识点讲解和例题。",
  problem: "在作业台里写代码、提交，通过即点亮。",
  group: "题组：层层递进的一组题目，在模块页里逐题做，全部通过即点亮。",
  chest: "宝箱：完成本岛的选学支线后打开。",
};
const GO: Record<string, string> = {
  lecture: "进入学习间",
  reading: "开始阅读",
  section: "打开作业台",
  lab: "打开作业台",
  assignment: "打开作业台",
  project: "进入城堡",
  quiz: "开始测验",
  exam: "挑战 Boss",
  card: "查看知识卡",
  problem: "去做题",
  group: "打开题组",
};

const SEA_KEY = "hiana.adventure-seen";

export interface WorldMapProps {
  /** 迷雾快照的键（course:cs61a / oj） */
  worldKey: string;
  title: string;
  subtitle?: string;
  biome: string;
  islands: AdvIsland[];
  exitLabel: string;
  onExit: (from: HTMLElement) => void;
  /** 向导占位：负责人定角色后往这里塞一个组件（绝对定位在当前岛旁） */
  guide?: React.ReactNode;
}

export function WorldMap({ worldKey, title, subtitle, biome, islands, exitLabel, onExit, guide }: WorldMapProps) {
  usePixelSkin();
  const B = BIOME[biome] ?? BIOME.tropic!;
  const worldRef = useRef<HTMLDivElement>(null);

  // 当前岛：第一个还有必做没完成的岛；全部完成时停在最后一座岛，避免把后面的岛重新盖上迷雾
  const firstUndone = islands.findIndex((i) => !i.doneAll);
  const current = firstUndone >= 0 ? firstUndone : Math.max(0, islands.length - 1);
  const fog = useMemo(() => revealPlan(islands.map((i) => i.doneAll), current), [islands, current]);

  // 上次看到的进度：算出「新露出的岛」，云散开 + 新航线闪
  const [prevCurrent] = useState(() => {
    try {
      const all = JSON.parse(localStorage.getItem(SEA_KEY) ?? "{}");
      const v = all[worldKey];
      return typeof v === "number" ? v : -1;
    } catch {
      return -1;
    }
  });
  useEffect(() => {
    try {
      const all = JSON.parse(localStorage.getItem(SEA_KEY) ?? "{}");
      all[worldKey] = current;
      localStorage.setItem(SEA_KEY, JSON.stringify(all));
    } catch {
      /* 存不了就每次都当新发现 */
    }
  }, [worldKey, current]);
  const fresh = useMemo(() => islands.map((_, i) => i > prevCurrent && (fog[i] === "current" || fog[i] === "passed")), [islands, prevCurrent, fog]);

  // 条目级数字（stats）保留接口给刷题线；页面主进度按章节（岛）显示

  // 场景从上往下排
  const { spots, W, H } = useMemo(() => worldLayout(islands.map((i) => ({ w: i.layout.w, h: i.layout.h, rects: sceneRects(i.layout), doors: sceneDoors(i.layout) }))), [islands]);
  const keepAmbient = useMemo(() => ambientKeep(islands.map((i) => i.layout), spots), [islands, spots]);
  // 海图往右多留一截海面，场景之间的空海撒上小岛（只是风景，不能点）
  const CW = W + SEA_EXTRA;
  const islets = useMemo(() => seaIslets(islands, spots, CW, H, hashSeed(`${worldKey}:islets`), biome), [islands, spots, CW, H, worldKey, biome]);

  // 海图在手机上缩放过（CSS --adv-z），场景坐标换成滚动坐标要乘上它
  const zoomOf = () => {
    const c = worldRef.current?.querySelector<HTMLElement>(".adv-canvas");
    return (c && parseFloat(getComputedStyle(c).zoom)) || 1;
  };
  // 打开时滚到当前岛
  useEffect(() => {
    const el = worldRef.current;
    const spot = spots[current];
    if (el && spot) el.scrollTo({ left: 0, top: Math.max(0, spot.y * zoomOf() - 30) });
  }, [spots, current]);

  // 拖动平移（按住拖动整张海图；拖过就不再当成点击）
  const drag = useRef<{ x: number; y: number; l: number; t: number; moved: boolean } | null>(null);
  const onPointerDown = (e: React.PointerEvent) => {
    if (e.pointerType === "mouse" && e.button !== 0) return;
    const el = worldRef.current;
    if (!el) return;
    drag.current = { x: e.clientX, y: e.clientY, l: el.scrollLeft, t: el.scrollTop, moved: false };
  };
  const onPointerMove = (e: React.PointerEvent) => {
    const d = drag.current;
    const el = worldRef.current;
    if (!d || !el) return;
    const dx = e.clientX - d.x;
    const dy = e.clientY - d.y;
    if (Math.abs(dx) + Math.abs(dy) > 6) d.moved = true;
    if (d.moved) {
      el.scrollLeft = d.l - dx;
      el.scrollTop = d.t - dy;
    }
  };
  // pointerup 先于 click：松手时把「刚拖过」记下来，留给紧跟着的 click 吞掉
  const dragged = useRef(false);
  const endDrag = () => {
    if (drag.current?.moved) {
      dragged.current = true;
      setTimeout(() => (dragged.current = false), 0);
    }
    drag.current = null;
  };
  const onClickCapture = (e: React.MouseEvent) => {
    if (dragged.current || drag.current?.moved) {
      e.preventDefault();
      e.stopPropagation();
      dragged.current = false;
    }
  };

  // 关卡卡片（跟着点的节点走，不再钉在右下角）
  const [card, setCard] = useState<{ node: PlacedNode; island: AdvIsland; ax: number; ay: number; aw: number } | null>(null);
  const opener = useRef<HTMLElement | null>(null);
  const openCard = (node: PlacedNode, island: AdvIsland, el: HTMLElement) => {
    opener.current = el;
    const r = el.getBoundingClientRect();
    setCard({ node, island, ax: r.x + r.width / 2, ay: r.y, aw: r.width / 2 });
    setPeek(null);
  };
  const closeCard = () => setCard(null);
  const exitBtn = useRef<HTMLButtonElement>(null);

  // 迷雾里的岛：点开看看它是什么章节（云不散，只露个说明）
  const [peek, setPeek] = useState<{ i: number; ax: number; ay: number } | null>(null);
  const openPeek = (i: number, el: HTMLElement) => {
    const r = el.getBoundingClientRect();
    setPeek({ i, ax: r.x + r.width / 2, ay: r.y + 40 });
    setCard(null);
  };
  useEffect(() => {
    if (!peek) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        setPeek(null);
      }
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [peek]);

  // 卡片开着时，上下滑一下（滚轮或手指）就收起
  const anyOpen = !!card || !!peek;
  useEffect(() => {
    if (!anyOpen) return;
    let wheel = 0;
    let startY: number | null = null;
    const close = () => {
      setCard(null);
      setPeek(null);
    };
    const onWheel = (e: WheelEvent) => {
      wheel += Math.abs(e.deltaY);
      if (wheel > 40) close();
    };
    const onStart = (e: TouchEvent) => {
      startY = e.touches[0]?.clientY ?? null;
    };
    const onMove = (e: TouchEvent) => {
      const y = e.touches[0]?.clientY;
      if (startY != null && y != null && Math.abs(y - startY) > 30) close();
    };
    window.addEventListener("wheel", onWheel, { passive: true });
    window.addEventListener("touchstart", onStart, { passive: true });
    window.addEventListener("touchmove", onMove, { passive: true });
    return () => {
      window.removeEventListener("wheel", onWheel);
      window.removeEventListener("touchstart", onStart);
      window.removeEventListener("touchmove", onMove);
    };
  }, [anyOpen]);

  // 左边目录：点一章跳一座岛，跳过去岛闪一下
  const [flash, setFlash] = useState<number | null>(null);
  // 电脑上目录默认浮着（可以收起），手机上默认收起
  const narrow = () => typeof matchMedia === "function" && matchMedia("(max-width: 640px)").matches;
  const [tocOpen, setTocOpen] = useState(() => !narrow());
  const jumpTo = (i: number) => {
    const el = worldRef.current;
    const s = spots[i];
    if (!el || !s) return;
    const z = zoomOf();
    el.scrollTo({ left: Math.max(0, s.x * z - 60), top: Math.max(0, s.y * z - 30), behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    setFlash(i);
    window.setTimeout(() => setFlash((f) => (f === i ? null : f)), 1100);
    if (narrow()) setTocOpen(false);
  };

  // 章节进度（按岛拆分）：已过 X / 共 N 章
  const passedCount = islands.filter((i) => i.doneAll).length;

  return (
    <div className={`adv-page${tocOpen ? "" : " toc-closed"}`}>
      <div className="adv-body">
        {/* 左上角一块牌子：回到课程、课程名、章节进度、整课目录（深色标题栏点开 / 收起），和像素卡片一个样式 */}
        <aside className={`adv-side${tocOpen ? " is-open" : ""}`} aria-label="课程与目录">
          <div className="adv-side-head">
            <button type="button" className="px-btn adv-exit" ref={exitBtn} onClick={(e) => onExit(e.currentTarget)}>
              ← {exitLabel}
            </button>
            <h1>
              {/* 副标题只留中文课名，英文原名放 title 提示里，免得窄栏里折成两行小字 */}
              <small title={subtitle}>{(subtitle ?? "").replace(/\s*[（(][^（）()]*[A-Za-z][^（）()]*[）)]\s*$/, "")}</small>
              {title}
            </h1>
            {/* 章节进度：一格 = 一座岛（一章） */}
            <div className="adv-prog">
              <div className="adv-segs" role="img" aria-label={`共 ${islands.length} 章，已通过 ${passedCount} 章`}>
                {islands.map((_, i) => (
                  <i key={i} className={fog[i] === "passed" ? "ok" : fog[i] === "current" ? "now" : fog[i] === "silhouette" ? "near" : ""} aria-hidden="true" />
                ))}
              </div>
              <span className="adv-prog-n">
                已过 <b>{passedCount}</b> / {islands.length} 章
              </span>
            </div>
          </div>
          <button type="button" className="px-bh adv-toc-toggle" aria-expanded={tocOpen} aria-controls="adv-toc" onClick={() => setTocOpen((v) => !v)}>
            <span>目录</span>
            <span className="rt">
              {islands.length} 章 {tocOpen ? "▾" : "▸"}
            </span>
          </button>
          {/* 整门课的目录：快速跳章；迷雾里的章也能点（点过去看那座岛的说明） */}
          <nav id="adv-toc" className="adv-toc" aria-label="课程目录" hidden={!tocOpen}>
            {islands.map((island, i) => (
              <button type="button" key={island.id} className={`adv-toc-item is-${fog[i]}`} onClick={() => jumpTo(i)} aria-current={fog[i] === "current" ? "step" : undefined}>
                <span className="no">{String(i + 1).padStart(2, "0")}</span>
                <span className="t">
                  <span className="tt">{island.title.replace(/^第\s*\d+\s*岛\s*·\s*/, "")}</span>
                  <small>{island.range}</small>
                </span>
                {/* 状态用像素图标：过了打勾、当前插旗、没到上锁 */}
                <span className="s" aria-label={fog[i] === "passed" ? "已通过" : fog[i] === "current" ? "当前" : "未到"}>
                  <PxIcon name={fog[i] === "passed" ? "check" : fog[i] === "current" ? "flag" : "lock"} k={1} />
                </span>
              </button>
            ))}
          </nav>
        </aside>
        <div
          className="adv-map"
          style={{ ...seaStyle(biome) }}
          ref={worldRef}
          onPointerDown={onPointerDown}
          onPointerMove={onPointerMove}
          onPointerUp={endDrag}
          onPointerLeave={endDrag}
          onPointerCancel={() => (drag.current = null)}
          onClickCapture={onClickCapture}
          role="application"
          aria-label={`${title} 世界地图`}
        >
          <div className="adv-canvas" style={{ width: CW, height: H }}>
            {/* 风景小岛（在航线和场景下面） */}
            {islets.map((t, j) => (
              <div key={`islet-${j}`} className="adv-islet" style={{ left: t.x, top: t.y }} aria-hidden="true">
                <PxIsland w={t.w} h={t.h} seed={t.seed} biome={t.biome} k={ISLE_K} />
                {t.decor.map((d, m) => (
                  <span key={m} className={`adv-islet-decor${/gull|buoy|fish/.test(d.name) ? " bob" : ""}`} style={{ left: d.x, top: d.y }}>
                    <PxIcon name={d.name} k={2} />
                  </span>
                ))}
              </div>
            ))}
            {/* 海路（场景之间） */}
            {spots.map((s, i) =>
              s.sail && fog[i + 1] !== "clouds" && fog[i + 1] !== undefined ? (
                <div
                  key={`sail-${i}`}
                  className={fresh[i + 1] ? "adv-sail-wrap is-new" : "adv-sail-wrap"}
                  style={{ left: 0, top: 0 }}
                  dangerouslySetInnerHTML={{ __html: sail(s.sail.from, s.sail.to, fog[i + 1] === "passed" || fog[i + 1] === "current", W, H) }}
                />
              ) : null,
            )}

            {/* 岛（场景） */}
            {spots.map((s, i) => (
              <Scene
                key={islands[i]!.id}
                island={islands[i]!}
                flash={flash === i}
                keep={keepAmbient[i]}
                spot={s}
                fog={fog[i]!}
                fresh={fresh[i]!}
                biome={biome}
                onNode={(node, el) => openCard(node, islands[i]!, el)}
                onPeek={(el) => openPeek(i, el)}
              />
            ))}

              {/* 迷雾云：看不见的岛常驻盖云；刚被发现（新点亮）的岛，云向四外散开 */}
              {spots.map((s, i) =>
                fog[i] === "clouds" || fog[i] === "silhouette" || fresh[i] ? (
                  // 迷雾岛：先盖一层「云色岛」（岛形换成云的颜色），再堆云团，只露轮廓和周围的海；
                  // 下一座（轮廓岛）只盖几朵、露出一角；刚走到的岛，原来盖着的这些一起散开
                  [
                  ...(fog[i] === "clouds" || (fresh[i] && i !== prevCurrent + 1)
                    ? islands[i]!.layout.isles.map((t, j) => (
                        <div key={`wash-${i}-${j}`} className={`adv-fogwash${fog[i] !== "clouds" ? " is-part" : ""}`} style={{ left: s.x + t.x, top: s.y + t.y }} aria-hidden="true">
                          <PxIsland w={t.w} h={t.h} seed={t.seed} biome={t.kind === "sand" ? "sand" : biome} k={ISLE_K} map={fogMap(B.tone)} />
                        </div>
                      ))
                    : []),
                  ...
                  fogClouds(islands[i]!.layout.isles, hashSeed(`${worldKey}:${i}`), fog[i] === "silhouette" || (fresh[i] && i === prevCurrent + 1)).map(([fx, fy, cw], j) => {
                    // 云只盖在岛上（按每座岛的外框铺一团团云，位置带随机抖动），海面照常露着
                    const ch = Math.round(cw * 0.36);
                    const parting = fog[i] !== "clouds" && fog[i] !== "silhouette";
                    return (
                      <div
                        key={`fog-${i}-${j}`}
                        className={`adv-cloud${j % 2 ? " d2" : ""}${parting ? " is-part" : ""}`}
                        style={{ left: s.x + fx, top: s.y + fy, ["--px" as string]: `${((j * 37) % 80) - 40}px` }}
                        aria-hidden="true"
                      >
                        <PxCloud w={cw} h={ch} seed={hashSeed(`${worldKey}:${i}:${j}`)} tone={B.tone} />
                      </div>
                    );
                  }),
                  ]
                ) : null,
              )}

              {/* 没解锁的海域：散一些小物件（海鸥、浮标、沉船……），云下面也有东西可看 */}
              {spots.map((s, i) =>
                fog[i] === "clouds" || fog[i] === "silhouette"
                  ? fogDecor(islands[i]!.layout, hashSeed(`${worldKey}:deco:${i}`), biome).map((d, j) => (
                      <div
                        key={`fd-${i}-${j}`}
                        className={`adv-decor adv-fog-decor${d.fly ? " is-fly" : ""}${/fish|gull|buoy|whirl|iceberg|wave|wreck|sparkle/.test(d.name) ? " bob" : ""}${j % 2 ? " d2" : ""}`}
                        style={{ left: s.x + d.x, top: s.y + d.y }}
                        aria-hidden="true"
                      >
                        <PxIcon name={d.name} k={2} />
                      </div>
                    ))
                  : null,
              )}

              {guide && <div className="adv-guide">{guide}</div>}
            </div>
          </div>
      </div>

      <FogCard peek={peek} islands={islands} onClose={() => setPeek(null)} />
      <LevelCard card={card} onClose={closeCard} opener={opener} backTo={exitBtn} />
    </div>
  );
}

/* ---------- 一座岛（一个场景） ---------- */

function Scene({
  island,
  flash,
  keep,
  spot,
  fog,
  fresh,
  biome,
  onNode,
  onPeek,
}: {
  island: AdvIsland;
  flash: boolean;
  keep?: boolean[];
  spot: { x: number; y: number; w: number; h: number };
  fog: string;
  fresh: boolean;
  biome: string;
  onNode: (node: PlacedNode, el: HTMLElement) => void;
  onPeek: (el: HTMLElement) => void;
}) {
  const { layout } = island;
  const silhouette = fog === "silhouette";
  const B = BIOME[biome] ?? BIOME.tropic!;
  // 没到的岛也把场景画全（地形、路、装饰、岛名），只是不放关卡按钮，云盖在上面；
  // 走到这座岛时云散开，关卡露出来。迷雾岛和轮廓岛都能点开看这一章是什么
  const hidden = fog === "clouds" || silhouette;
  const gw = Math.ceil(layout.w / ISLE_K);
  const gh = Math.ceil(layout.h / ISLE_K);
  // 节点标签：起点 / 下一关 / 选学 / 城堡和 Boss 的名字（照演示）
  const firstMain = layout.nodes.find((n) => n.role === "main");
  const labelOf = (n: PlacedNode) => {
    if (n === firstMain) return "起点";
    if (n.item.state === "next") return "下一关";
    if (n.role === "big") return n.item.title.replace(/（.*）/, "").replace(/^项目 \d：/, "").replace(/^题组：/, "");
    if (n.role === "branch") return "选学";
    return undefined;
  };
  return (
    <div
      className={`adv-isle is-${fog}${fresh ? " is-fresh" : ""}${layout.mirror ? " is-mirror" : ""}${flash ? " is-flash" : ""}`}
      style={{ left: spot.x, top: spot.y, width: spot.w, height: spot.h }}
      aria-label={hidden ? undefined : `${island.title}（${island.range}）`}
    >
      {/* 岛屿（大岛、Boss 小岛、宝箱沙洲、拉高时的浅滩） */}
      {layout.isles.map((s, i) => (
        <div key={`isle-${i}`} style={{ position: "absolute", left: s.x, top: s.y }}>
          <PxIsland w={s.w} h={s.h} seed={s.seed} biome={s.kind === "sand" ? "sand" : biome} k={ISLE_K} />
        </div>
      ))}
      {/* 路（岛内 + 海路，像素虚线） */}
      {layout.roads.map((r, i) => (
        <div
          key={`road-${i}`}
          style={{ position: "absolute", left: 0, top: 0 }}
          dangerouslySetInnerHTML={{ __html: road(r.pts.map(([x, y]) => [Math.round(x / ISLE_K), Math.round(y / ISLE_K)] as [number, number]), gw, gh, hidden ? false : r.lit, ISLE_K) }}
        />
      ))}
      {/* 装饰小物（岛上和海里，照演示的手工摆位） */}
      {layout.decor.map((d, i) => (
        <div
          key={`dec-${i}`}
          className={`adv-decor${/fish|gull|buoy|kelp|whirl|iceberg|wave/.test(d.name) ? " bob" : ""}${i % 2 ? " d2" : ""}`}
          style={{ left: d.x, top: d.y }}
        >
          <PxIcon name={d.name} k={d.k ?? 2} map={d.map} />
        </div>
      ))}
      {!hidden &&
        layout.nodes.map((n) => {
          // 关卡脚下垫一块像素影子，按钮像是立在地上
          const pw = n.role === "big" ? 26 : n.role === "main" ? 20 : 15;
          return (
            <div key={`pad-${n.item.id}`} className="adv-pad" style={{ left: n.x - (pw * ISLE_K) / 2, top: n.y + (n.role === "big" ? 22 : n.role === "main" ? 16 : 10) }} dangerouslySetInnerHTML={{ __html: pad(pw, 7, ISLE_K) }} />
          );
        })}
      {!hidden && layout.nodes.map((n) => <MapNode key={n.item.id} node={n} label={labelOf(n)} onOpen={(el) => onNode(n, el)} />)}
      {/* 岛名横幅（左上角；镜像的场景挪右上） */}
      <div className={`adv-isle-label${layout.mirror ? " is-mirror" : ""}`}>
        <PxLabel str={island.title} opts={{ k: 2, color: B.banner, style: biome }} />
      </div>
      {/* 场景里的浮云（照演示：海上飘 4 朵）；没到的岛另有迷雾云盖着，不再加 */}
      {!hidden &&
        layout.ambient.map((c, j) =>
          keep?.[j] === false ? null : (
            <div key={`cl-${j}`} className={`adv-cloud${j % 2 ? " d2" : ""}`} style={{ left: c.x, top: c.y }} aria-hidden="true">
              <PxCloud w={c.w} h={c.h} seed={c.seed} tone={B.tone} />
            </div>
          ),
        )}
      {/* 没到的岛：整块透明的可点区压在云上，点开看这一章是什么 */}
      {hidden && (
        <button
          type="button"
          className="adv-peek-hit"
          onClick={(e) => onPeek(e.currentTarget)}
          aria-label={`${island.title}（${island.range}）：${silhouette ? "下一座岛，还没到" : "还在迷雾里"}`}
        />
      )}
    </div>
  );
}

/* ---------- 风景小岛：场景之间的空海里撒的小岛，素材复用，让海图像 RPG 的大地图 ---------- */
const SEA_EXTRA = 340;
/** 每种地貌的小岛上能放的东西（陆地上的精灵） */
const ISLET_DECOR: Record<string, string[]> = {
  tropic: ["palm", "palm", "lighthouse", "house", "rock", "tent", "coral", "sign", "campfire"],
  ice: ["pine", "pine", "igloo", "crystal", "rock", "house", "campfire"],
  lava: ["volcano", "gear", "crystal", "rock", "campfire", "sign"],
  dune: ["cactus", "column", "arch", "palm", "tent", "rock", "dune"],
  autumn: ["maple", "maple", "mushroom", "tent", "campfire", "house", "rock"],
  sakura: ["maple", "lantern", "house", "shell", "rock", "bridge"],
  night: ["pine", "lantern", "tent", "campfire", "moon", "house"],
};
interface Islet {
  x: number;
  y: number;
  w: number;
  h: number;
  seed: number;
  biome: string;
  decor: { name: string; x: number; y: number }[];
}
function seaIslets(islands: AdvIsland[], spots: { x: number; y: number; sail: { from: [number, number]; to: [number, number] } | null }[], W: number, H: number, seed: number, biome: string): Islet[] {
  const R = rng(seed);
  // 不能压到的地方：各场景里的岛、节点、横幅（场景坐标挪到海图坐标），和航线
  const busy = islands.flatMap((isl, i) => sceneRects(isl.layout).map((r) => ({ x: r.x + spots[i]!.x - 24, y: r.y + spots[i]!.y - 24, w: r.w + 48, h: r.h + 48 })));
  // 航线先横后竖，两段各留 24px 宽的海面
  for (const sp of spots) {
    if (!sp.sail) continue;
    const [[fx, fy], [tx, ty]] = [sp.sail.from, sp.sail.to];
    busy.push({ x: Math.min(fx, tx) - 24, y: fy - 24, w: Math.abs(tx - fx) + 48, h: 48 });
    busy.push({ x: tx - 24, y: Math.min(fy, ty) - 24, w: 48, h: Math.abs(ty - fy) + 48 });
  }
  const pool = ISLET_DECOR[biome] ?? ISLET_DECOR.tropic!;
  const out: Islet[] = [];
  const hit = (a: { x: number; y: number; w: number; h: number }, b: { x: number; y: number; w: number; h: number }) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
  const STEP_X = 210;
  const STEP_Y = 170;
  for (let gy = 30; gy < H - 60; gy += STEP_Y)
    for (let gx = 10; gx < W - 80; gx += STEP_X) {
      if (R() < 0.25) continue;
      const w = 16 + Math.floor(R() * 26);
      const h = 7 + Math.floor(R() * 9);
      const pw = (w + 6) * ISLE_K;
      const ph = (h + 7) * ISLE_K;
      const x = Math.round(gx + R() * (STEP_X - pw * 0.6));
      const y = Math.round(gy + R() * (STEP_Y - ph * 0.6));
      const me = { x: x - 16, y: y - 40, w: pw + 32, h: ph + 56 };
      if (x + pw > W - 6) continue;
      if (busy.some((b) => hit(me, b)) || out.some((o) => hit(me, { x: o.x - 16, y: o.y - 40, w: (o.w + 6) * ISLE_K + 32, h: (o.h + 7) * ISLE_K + 56 }))) continue;
      const decor: Islet["decor"] = [];
      const n = w > 30 ? 2 : 1;
      for (let m = 0; m < n; m++) decor.push({ name: pool[Math.floor(R() * pool.length)]!, x: Math.round(pw * (n === 1 ? 0.5 : m ? 0.68 : 0.3) - 16), y: Math.round(ph * 0.42 - 30) });
      out.push({ x, y, w, h, seed: Math.floor(R() * 9000) + 17, biome: R() < 0.3 ? "sand" : biome, decor });
    }
  return out;
}

/** 没解锁海域的小物件：按地貌挑海上能出现的东西，撒在场景里岛外的海面上（确定性，同一门课每次一样） */
const FOG_DECOR: Record<string, string[]> = {
  tropic: ["gull", "fish", "buoy", "whirl", "wave", "wreck", "anchor", "kelp", "coral"],
  ice: ["iceberg", "fish", "gull", "wave", "anchor", "crystal"],
  lava: ["crystal", "gear", "rock", "sparkle", "wave", "anchor"],
  dune: ["gull", "dune", "column", "wave", "wreck", "cactus"],
  night: ["sparkle", "moon", "buoy", "lantern", "wave", "fish"],
};
function fogDecor(l: { w: number; h: number; isles: { x: number; y: number; w: number; h: number }[] }, seed: number, biome: string): { name: string; x: number; y: number; fly: boolean }[] {
  const R = rng(seed);
  const pool = FOG_DECOR[biome] ?? ["gull", "fish", "buoy", "wave", "wreck", "shell"];
  const isleRects = l.isles.map((s) => ({ x: s.x - 30, y: s.y - 30, w: (s.w + 6) * ISLE_K + 60, h: (s.h + 7) * ISLE_K + 60 }));
  const out: { name: string; x: number; y: number; fly: boolean }[] = [];
  for (let tries = 0; out.length < 7 && tries < 60; tries++) {
    const x = 20 + R() * (l.w - 80);
    const y = 20 + R() * (l.h - 70);
    const name = pool[Math.floor(R() * pool.length)]!;
    const fly = name === "gull" || name === "sparkle";
    // 飞的可以在岛和云上空；其余只放海面，彼此隔开
    if (!fly && isleRects.some((r) => x > r.x && x < r.x + r.w && y > r.y && y < r.y + r.h)) continue;
    if (out.some((o) => Math.abs(o.x - x) < 90 && Math.abs(o.y - y) < 70)) continue;
    out.push({ name, x: Math.round(x), y: Math.round(y), fly });
  }
  return out;
}

/**
 * 盖住一座岛的迷雾：按场景里每座岛的外框铺一团团云，返回 [场景内 x, 场景内 y, 云宽（格）]。
 * 迷雾岛盖满（云比岛宽一点、上下两排错开，岛边和海路从缝里露一点）；
 * light（下一座）只留其中三分之一，岛的样子大半看得见。
 */
function fogClouds(isles: { x: number; y: number; w: number; h: number }[], seed: number, light = false): [number, number, number][] {
  const R = rng(seed);
  const out: [number, number, number][] = [];
  for (const s of isles) {
    const w = (s.w + 6) * ISLE_K;
    const h = (s.h + 7) * ISLE_K;
    const cols = Math.max(1, Math.round(w / 190));
    const rows = Math.max(1, Math.round(h / 75));
    for (let r = 0; r < rows; r++)
      for (let c = 0; c < cols; c++) {
        const cw = Math.round((w / cols / ISLE_K) * 1.2 + R() * 10);
        out.push([s.x + (c * w) / cols - (w / cols) * 0.1 + R() * 16 + (r % 2 ? 24 : -8), s.y + (r * h) / rows - 22 + R() * 14, cw]);
      }
  }
  return light ? out.filter((_, j) => j % 3 === 1) : out;
}

/* ---------- 关卡按钮 ---------- */

function MapNode({ node, label, onOpen }: { node: PlacedNode; label?: string; onOpen: (el: HTMLElement) => void }) {
  const it = node.item;
  const icon = node.role === "chest" ? "chest" : node.role === "branch" ? "star" : KIND_ICON[it.kind] ?? "reading";
  const big = node.role === "big" || (isBigKind(it.kind) && node.role === "main");
  const size = big ? 34 : node.role === "main" || node.role === "big" ? 26 : node.role === "branch" ? 20 : 18;
  const nodeK = 2;
  const w = (size + 4) * nodeK;
  const h = (size + 8) * nodeK;
  // 按下去：按钮压扁再弹起、脚下冲出一圈光环，压到底（约 0.17 秒）再弹卡片，手感更实
  const [press, setPress] = useState(0);
  const reduce = typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;
  return (
    <button
      type="button"
      className={`adv-node is-${it.state}${press ? " is-press" : ""}`}
      style={{ left: node.x - w / 2, top: node.y - h / 2 }}
      onClick={(e) => {
        const el = e.currentTarget;
        if (reduce) return onOpen(el);
        setPress((n) => n + 1);
        window.setTimeout(() => onOpen(el), 170);
        window.setTimeout(() => setPress(0), 600);
      }}
      aria-label={`${KIND_TEXT[it.kind] ?? it.kind}：${it.title}${stateText(it.state)}`}
    >
      <span className="adv-node-body">
        <PxNode icon={icon} state={it.state} k={nodeK} size={size} />
      </span>
      {press ? <span key={press} className="adv-node-ring" aria-hidden="true" /> : null}
      {label && <span className="adv-node-name">{label}</span>}
    </button>
  );
}

function stateText(s: string): string {
  return s === "done" ? "（已通过）" : s === "next" ? "（下一关）" : s === "locked" ? "（未解锁）" : "";
}

/* ---------- 迷雾里的岛：点开的说明卡（云不散，只告诉你这一章是什么） ---------- */

function FogCard({ peek, islands, onClose }: { peek: { i: number; ax: number; ay: number } | null; islands: AdvIsland[]; onClose: () => void }) {
  if (!peek) return null;
  const island = islands[peek.i];
  if (!island) return null;
  const mains = island.items.filter((it) => !it.optional);
  const w = 300;
  const left = Math.min(Math.max(12, peek.ax - w / 2), window.innerWidth - w - 12);
  return (
    <div className="px-board adv-peek show" role="dialog" aria-label={`迷雾里的章节：${island.title}`} style={{ left, top: Math.max(12, Math.min(peek.ay, window.innerHeight - 300)) }}>
      <div className="px-bh">
        <span className="no">☁</span>
        <span className="nm">{island.title}</span>
        <button type="button" className="x" aria-label="关闭" onClick={onClose}>
          ×
        </button>
      </div>
      <div className="bd">
        <p className="lead">{chapterIntro(island)}</p>
        <ul className="adv-peek-list">
          {mains.slice(0, 5).map((it) => (
            <li key={it.id}>
              <PxIcon name={KIND_ICON[it.kind] ?? "reading"} k={1} />
              <span>{it.title}</span>
            </li>
          ))}
        </ul>
        {mains.length > 5 && <p className="adv-peek-more">另有 {mains.length - 5} 个必做关卡。</p>}
      </div>
    </div>
  );
}

/** 这一章的介绍：时间范围、各类关卡各几个、选学几个 */
function chapterIntro(island: AdvIsland): string {
  const counts = new Map<string, number>();
  let optional = 0;
  for (const it of island.items) {
    if (it.optional) optional++;
    else counts.set(it.kind, (counts.get(it.kind) ?? 0) + 1);
  }
  const order = ["lecture", "video", "reading", "card", "section", "lab", "problem", "group", "assignment", "project", "quiz", "exam"];
  const rank = (k: string) => (order.indexOf(k) + 1 || 99);
  const parts = [...counts].sort((a, b) => rank(a[0]) - rank(b[0])).map(([k, n]) => (k === "lecture" ? `${n} 节讲座` : `${n} 个${KIND_TEXT[k] ?? k}`));
  const head = island.range ? `${island.range}，` : "";
  return `${head}本章共 ${parts.join("、") || "0 个关卡"}${optional ? `，另有 ${optional} 个选学关卡` : ""}。主要内容如下：`;
}

/* ---------- 关卡卡片（照素材演示第 07 块的结算卡；跟着点的节点弹出） ---------- */

function LevelCard({ card, onClose, opener, backTo }: { card: { node: PlacedNode; island: AdvIsland; ax: number; ay: number; aw: number } | null; onClose: () => void; opener: React.RefObject<HTMLElement | null>; backTo: React.RefObject<HTMLButtonElement | null> }) {
  const ref = useRef<HTMLDivElement>(null);
  const firstBtn = useRef<HTMLButtonElement | null>(null);
  // onClose 每次渲染都是新函数；放 ref 里，免得父组件一重渲染就把焦点拽回第一个按钮
  const closeRef = useRef(onClose);
  closeRef.current = onClose;

  useEffect(() => {
    if (!card) return;
    firstBtn.current?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        closeRef.current();
      } else if (e.key === "Tab" && ref.current) {
        // Tab 在卡片里转
        const els = ref.current.querySelectorAll<HTMLElement>("button:not([hidden])");
        if (!els.length) return;
        const first = els[0]!;
        const last = els[els.length - 1]!;
        if (e.shiftKey && document.activeElement === first) {
          e.preventDefault();
          last.focus();
        } else if (!e.shiftKey && document.activeElement === last) {
          e.preventDefault();
          first.focus();
        }
      }
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [card]);

  useEffect(() => {
    if (!card && opener.current?.isConnected) {
      opener.current.focus({ preventScroll: true });
    }
  }, [card, opener]);
  void backTo;

  if (!card) return null;
  const { node, island, ax, ay, aw } = card;
  const it = node.item;
  const num = island.items.filter((x) => x.kind !== "chest").findIndex((x) => x.id === it.id) + 1;
  const go = GO[it.kind];
  // 卡片跟着节点走：节点在右半屏就往左弹，在左半屏往右弹；上下都收在视口里
  const w = 360;
  const right = ax > window.innerWidth / 2;
  // 和节点留 14px 缝，不压住刚点的按钮
  const gap = aw + 14;
  const left = right ? Math.max(12, ax - w - gap) : Math.min(window.innerWidth - w - 12, ax + gap);
  const top = Math.min(Math.max(12, ay - 40), window.innerHeight - 400);
  // 进作业台 / 学习间：和进出探险模式一样的方块换场动画
  const jump = (e: React.MouseEvent<HTMLButtonElement>, href: string) => pixelSwitch(false, e.currentTarget, () => navigate(href));
  return (
    <div className="px-board adv-card show" role="dialog" aria-label={`关卡卡片：${it.title}`} ref={ref} style={{ left, top, right: "auto", bottom: "auto" }}>
      <div className="px-bh">
        <span className="no">{num ? String(num).padStart(2, "0") : "★"}</span>
        <span className="nm">{it.title}</span>
        <span className="rt">{stateText(it.state).replace(/[（）]/g, "") || "可以进"}</span>
        <button type="button" className="x" aria-label="关闭" onClick={onClose}>
          ×
        </button>
      </div>
      <div className="bd">
        <div className="ic">
          <PxIcon name={KIND_ICON[it.kind] ?? "reading"} k={2.5} />
        </div>
        <p className="lead">{WHAT[it.kind] ?? ""}</p>
        <dl>
          <dt>类型</dt>
          <dd>
            {KIND_TEXT[it.kind] ?? it.kind}
            {node.role === "branch" ? " · 选学支线" : ""}
            {node.role === "chest" ? " · 支线奖励" : ""}
          </dd>
          <dt>位置</dt>
          <dd>
            {island.title} · {island.range}
          </dd>
          {it.sub && (
            <>
              <dt>进度</dt>
              <dd>{it.sub}</dd>
            </>
          )}
        </dl>
        <div className="row">
          {it.state === "done" && it.kind !== "card" && it.kind !== "chest" && (
            <button type="button" className="px-btn" onClick={(e) => jump(e, it.href)}>
              再做一遍
            </button>
          )}
          {go && (
            <button type="button" className="px-btn go" ref={firstBtn} onClick={(e) => jump(e, it.href)}>
              {it.state === "done" ? "再进一次" : go} ▶
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
