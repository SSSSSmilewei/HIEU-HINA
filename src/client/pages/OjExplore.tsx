import { useEffect, useMemo, useState } from "react";
import { navigate, useLocation } from "../router";
import { safeNext, useMe } from "../session";
import { useTitle } from "../ui";
import type { BankProblem, OjModule } from "../../shared/ojBank";
import { ArchipelagoMap } from "../adventure/ArchipelagoMap";
import { IslandQuestMap } from "../adventure/IslandQuestMap";
import { themeFor } from "../adventure/archipelago";
import { pixelSwitch, usePixelSkin } from "../pixel/skin";

/**
 * 算法试炼 · 探险模式（2026-12-11 改版）：
 *   /oj/explore        算法群岛 · 试炼世界：九个算法专题 = 九座岛，全部默认开放，点哪座登哪座
 *   /oj/explore/:id    单岛闯关路线：这个专题的全部题目排成 S 形盘山路（第 1 关 → … → Boss 关），
 *                      顶栏有知识点法典（教学讲解 + 思路 + OI Wiki 原链）和地图 / 清单切换
 * 两页都是整屏像素页（data-skin="pixel"）；与学习线数据独立；通过数来自 /api/oj/bank（游客没有进度，照常可以做题）。
 * 网址和接口路径不变。
 */

interface Index {
  problems: BankProblem[];
  modules: OjModule[];
}
interface Bank {
  mine: { solved: string[]; tried: string[] } | null;
}

function useOjIndex() {
  const [index, setIndex] = useState<Index | null>(null);
  const [solved, setSolved] = useState<Set<string>>(new Set());
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    fetch("/oj/index.json")
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then((d: Index) => setIndex(d), () => setError("题库加载失败，请刷新页面重试。"));
    fetch("/api/oj/bank")
      .then((r) => (r.ok ? r.json() : null))
      .then((d: Bank | null) => d?.mine && setSolved(new Set(d.mine.solved)), () => undefined);
  }, []);
  return { index, solved, error };
}

/** 加载中 / 出错 / 没有这座岛：一块像素牌子 */
function Notice({ children, onBack, backLabel }: { children: React.ReactNode; onBack?: (el: HTMLElement) => void; backLabel?: string }) {
  return (
    <div className="arc-notice">
      <div className="px-board">
        <div className="px-bh">
          <span className="nm">算法群岛 · 试炼世界</span>
        </div>
        <div className="bd">
          <p>{children}</p>
          {onBack && (
            <button type="button" className="px-btn" onClick={(e) => onBack(e.currentTarget)}>
              ← {backLabel}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}

export function OjExplorePage(props: { id?: string }) {
  usePixelSkin();
  const { me } = useMe();
  const { search } = useLocation();
  const rawBack = new URLSearchParams(search).get("from");
  const back = rawBack && safeNext(rawBack) === rawBack ? rawBack : null;
  const { index, solved, error } = useOjIndex();
  const modules = useMemo(
    () =>
      (index?.modules ?? [])
        .map((m, i) => ({ m, i }))
        .sort((a, b) => (a.m.order ?? 0) - (b.m.order ?? 0) || a.i - b.i)
        .map(({ m }) => m),
    [index],
  );
  const byId = useMemo(() => new Map((index?.problems ?? []).map((p) => [p.id, p])), [index]);
  const idx = props.id ? modules.findIndex((x) => x.id === props.id) : -1;
  const m = idx >= 0 ? modules[idx] : undefined;
  useTitle(props.id ? (m ? `${m.title} · 算法试炼` : "算法试炼") : "算法群岛 · 试炼世界");

  const toBank = (el: HTMLElement) => pixelSwitch(false, el, () => navigate(back ?? "/oj"));
  const toWorld = (el: HTMLElement) => (back ? pixelSwitch(false, el, () => navigate(back)) : pixelSwitch(true, el, () => navigate("/oj/explore")));

  if (error) return <Notice onBack={toBank} backLabel="返回题库">{error}</Notice>;
  if (!index) return <Notice>正在展开海图…</Notice>;

  if (props.id) {
    if (!m)
      return (
        <Notice onBack={(el) => pixelSwitch(true, el, () => navigate("/oj/explore"))} backLabel="返回群岛">
          没有找到这座岛（{props.id}），可能已经改名或下线。
        </Notice>
      );
    return (
      <IslandQuestMap
        m={m}
        index={idx}
        theme={themeFor(m.id, idx)}
        byId={byId}
        solved={solved}
        loggedIn={!!me.role}
        backLabel={back ? "返回" : "返回群岛"}
        onBack={toWorld}
        onGo={(pid, el) => pixelSwitch(false, el, () => navigate(`/oj/p/${pid}?module=${m.id}`))}
      />
    );
  }

  return <ArchipelagoMap modules={modules} solved={solved} loggedIn={!!me.role} onExit={toBank} onEnter={(id, el) => pixelSwitch(true, el, () => navigate(`/oj/explore/${id}`))} />;
}
