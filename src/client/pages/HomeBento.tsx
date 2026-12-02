import { useEffect, useMemo, useState } from "react";
import { pickProblem, streakDays } from "../../shared/homeStats";
import type { BankProblem, Difficulty } from "../../shared/ojBank";
import { itemHref } from "../library";
import { longDay, useApi } from "../api";
import type { TitledPin } from "../components/PinRows";
import { Welcome } from "../greeting/Welcome";
import { Icon } from "../icons";
import { Link } from "../router";
import { SHAPES } from "../shapes";
import type { HeatmapPayload, NextItem } from "../types";

/**
 * 首页上半部分（Material You 第 6 步，两套皮肤共用）：问候横幅 + 刷题推荐、排行、最近的问题三张卡片。
 * 原来的签到卡、热力图、接下来、知识块、公告都还在下面，一个不少。
 */

/** 波浪进度条：做完的部分是波浪线，没做完的是直线（Material 3 Expressive） */
export function WaveProgress({ ratio, label, width = 240 }: { ratio: number; label: string; width?: number }) {
  const r = Math.max(0, Math.min(1, ratio));
  const done = Math.max(0, width * r - 4);
  let d = "M2 7";
  for (let x = 2; x <= done; x += 2) d += ` L${x.toFixed(1)} ${(7 + 3 * Math.sin(x / 4)).toFixed(2)}`;
  return (
    <svg className="wave-progress" width={width} height={14} viewBox={`0 0 ${width} 14`} role="progressbar" aria-label={label} aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(r * 100)}>
      {done > 2 && <path d={d} fill="none" stroke="currentColor" strokeWidth={4} strokeLinecap="round" />}
      {r < 1 && <line x1={Math.max(done + 8, 2)} y1={7} x2={width - 4} y2={7} className="wave-track" strokeWidth={4} strokeLinecap="round" />}
    </svg>
  );
}

export function HomeBanner({ today, week, next, heat, campus }: { today?: string; week?: number | null; next?: NextItem; heat?: HeatmapPayload; campus: boolean }) {
  const streak = useMemo(() => (heat ? streakDays(heat.series, heat.today) : null), [heat]);
  const u = next?.next;
  return (
    <section className="bento-banner" aria-label="今天">
      <svg className="bento-deco bento-deco-a" aria-hidden="true" viewBox="0 0 100 100">
        <path d={SHAPES.cookie9} />
      </svg>
      <div className="bento-banner-main">
        <span className="eyebrow">{today ? [week ? `第 ${week} 周` : null, longDay(today)].filter(Boolean).join(" · ") : " "}</span>
        <Welcome />
        {next && next.progress.items > 0 && (
          <div className="bento-progress">
            <WaveProgress ratio={next.progress.ratio} label={`${next.title} 进度`} />
            <span className="small">
              {next.title} · <span className="num">{next.progress.doneItems} / {next.progress.items}</span>
            </span>
          </div>
        )}
        <div className="row wrap" style={{ gap: 10 }}>
          {next && u ? (
            <Link to={itemHref(next.slug, u)} className="btn btn-primary btn-lg">
              继续学习：{u.title.length > 14 ? `${u.title.slice(0, 14)}…` : u.title}
            </Link>
          ) : (
            <Link to="/courses" className="btn btn-primary btn-lg">
              去选课
            </Link>
          )}
          {campus && (
            <Link to="/checkin" className="btn btn-soft btn-lg">
              <Icon name="camera" size={18} />
              签到
            </Link>
          )}
        </div>
      </div>
      {streak !== null && (
        <div className="bento-streak" aria-label={`连续学习 ${streak} 天`}>
          <span className="bento-streak-num num">{streak}</span>
          <span className="small">天连续学习</span>
        </div>
      )}
    </section>
  );
}

/** 和 shared/ojBank 的 DIFFICULTY_TEXT 一样；那个文件带着 zod，首屏不加载它 */
const DIFFICULTY_TEXT: Record<Difficulty, string> = { easy: "简单", medium: "中等", hard: "困难" };

interface Bank {
  stats: Record<string, { tried: number; solved: number }>;
  mine: { solved: string[]; tried: string[] } | null;
}

/** 刷题推荐：没通过的题里挑一道简单的；按钮长成做题界面（oj-hero） */
function OjPickCard({ today }: { today?: string }) {
  const [problems, setProblems] = useState<BankProblem[] | null>(null);
  const bank = useApi<Bank>("/api/oj/bank");
  useEffect(() => {
    fetch("/oj/index.json")
      .then((r) => (r.ok ? r.json() : Promise.reject()))
      .then((d: { problems: BankProblem[] }) => setProblems(d.problems), () => setProblems([]));
  }, []);
  const pick = useMemo(() => {
    if (!problems || !bank.data || !today) return undefined;
    return pickProblem(problems, new Set(bank.data.mine?.solved ?? []), new Set(bank.data.mine?.tried ?? []), today);
  }, [problems, bank.data, today]);
  const stat = pick ? bank.data?.stats[pick.id] : undefined;
  return (
    <article className="bento-card bento-oj" data-ct-host>
      <span className="bento-label">刷题 · 今日推荐</span>
      {pick === undefined ? (
        <strong className="bento-title">正在挑选题目…</strong>
      ) : pick === null ? (
        <strong className="bento-title">题库里的题全部通过了</strong>
      ) : (
        <>
          <strong className="bento-title">{pick.title}</strong>
          <div className="row wrap" style={{ gap: 6 }}>
            {pick.difficulty && <span className="bento-chip">{DIFFICULTY_TEXT[pick.difficulty]}</span>}
            {pick.tags.slice(0, 2).map((t) => (
              <span key={t} className="bento-chip">
                {t}
              </span>
            ))}
            {stat && stat.tried > 0 && <span className="bento-chip num">通过率 {Math.round((stat.solved / stat.tried) * 100)}%</span>}
          </div>
        </>
      )}
      <span className="grow" />
      <div className="bento-split">
        <Link to={pick ? `/oj/p/${pick.id}` : "/oj"} ct="oj:home" className="btn bento-split-main">
          {pick ? "开始做题" : "打开题库"}
        </Link>
        <Link to="/oj" className="btn bento-split-more" aria-label="打开题库，选择其他题目">
          <Icon name="arrowRight" size={18} stroke={2.2} />
        </Link>
      </div>
    </article>
  );
}

interface RankRow {
  rank: number;
  name: string;
  total: number;
  me: boolean;
}
interface Ranking {
  rows: RankRow[];
  mine: { rank: number | null; total: number } | null;
}

function RankCard() {
  const r = useApi<Ranking>("/api/ranking");
  const top = r.data?.rows.slice(0, 3) ?? [];
  const mine = r.data?.mine;
  return (
    <article className="bento-card bento-rank">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <span className="bento-label">本学期综合排行</span>
        <Link to="/rank" className="more-link">
          全部
          <Icon name="arrowRight" size={16} stroke={2} />
        </Link>
      </div>
      {mine && (
        <div className="bento-rank-mine">
          <span className="bento-rank-num num">{mine.rank ?? "—"}</span>
          <span className="small sub">
            我的名次 · <span className="num">{mine.total}</span> 分
          </span>
        </div>
      )}
      <ol className="bento-rank-list">
        {top.map((x) => (
          <li key={`${x.rank}-${x.name}`} className={x.me ? "is-me" : undefined}>
            <span className="bento-rank-badge num">{x.rank}</span>
            <span className="grow ellipsis">{x.name}</span>
            <span className="num small sub">{x.total}</span>
          </li>
        ))}
        {r.data && !top.length && <li className="small sub">本学期还没有人上榜</li>}
      </ol>
    </article>
  );
}

function QuestionsCard() {
  const q = useApi<TitledPin[]>("/api/pins/recent");
  const list = q.data?.slice(0, 3) ?? [];
  return (
    <article className="bento-card bento-questions">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <span className="bento-label">最近的问题</span>
        <Link to="/courses?tab=questions" className="more-link">
          全部
          <Icon name="arrowRight" size={16} stroke={2} />
        </Link>
      </div>
      <ul className="bento-q-list">
        {list.map((p) => (
          <li key={p.id}>
            <Link to={`/courses/${p.course}/learn/${p.page}?pin=${p.id}`} className="bento-q">
              <span className={`bento-q-mark ${p.status === "resolved" ? "resolved" : p.answered ? "answered" : "open"}`} aria-hidden="true">
                <svg viewBox="0 0 100 100">
                  <path d={p.status === "resolved" ? SHAPES.cookie4 : SHAPES.cookie9} />
                </svg>
              </span>
              <span className="grow stack" style={{ gap: 0, minWidth: 0 }}>
                <span className="ellipsis">{p.messages[0]?.body}</span>
                <span className="xsmall sub ellipsis">
                  {p.courseTitle} · {p.status === "resolved" ? "已解决" : p.answered ? `${p.messages.length - 1} 条回答` : "等待回答"}
                </span>
              </span>
            </Link>
          </li>
        ))}
        {q.data && !list.length && <li className="small sub">还没有人提问。读讲义时遇到不懂的地方，可以在段落上钉一个问题。</li>}
      </ul>
    </article>
  );
}

export function HomeBento({ today }: { today?: string }) {
  return (
    <div className="bento-row">
      <OjPickCard today={today} />
      <RankCard />
      <QuestionsCard />
    </div>
  );
}
