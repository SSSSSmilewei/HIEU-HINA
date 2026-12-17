import { useEffect, useMemo, useState } from "react";
import { pickFeaturedCourses, pickProblem } from "../../shared/homeStats";
import type { ExploreModuleBrief } from "../../shared/homeStats";
import type { BankProblem, Difficulty } from "../../shared/ojBank";
import { useApi } from "../api";
import type { TitledPin } from "../components/PinRows";
import { Icon } from "../icons";
import { Link } from "../router";
import type { CourseSummary } from "../types";
import { ErrorBox, Skeleton, SkeletonCards } from "../ui";

/**
 * 首页重构（主页路线不明确 → 双线独立、分阶段展示）的可复用小件：
 * 波浪进度条、精选站内课程、今日一题、最近的问题，以及 /oj/index.json 的一次性读取。
 * 性能约定：绝不从这里 import shared/ojBank 的运行时值（那个文件带 zod，不能进首页首屏包），只允许 import type。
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

/* ---------- 刷题区的数据（/oj/index.json 一次读全站共用） ---------- */

/** /api/oj/bank 的形态：每道题的统计；登录了再带上我通过、交过的题（游客 mine 为 null） */
export interface Bank {
  stats: Record<string, { tried: number; solved: number }>;
  mine: { solved: string[]; tried: string[] } | null;
}

/** /oj/index.json 的形态：题目列表（考试题带 exam 标记）+ 探险模块 */
export interface OjIndex {
  problems: BankProblem[];
  modules: ExploreModuleBrief[];
}

let indexPromise: Promise<OjIndex | null> | null = null;
function loadOjIndex(): Promise<OjIndex | null> {
  if (!indexPromise) {
    indexPromise = fetch("/oj/index.json")
      .then((r) => (r.ok ? (r.json() as Promise<OjIndex>) : Promise.reject(new Error(`HTTP ${r.status}`))))
      .catch(() => null);
  }
  return indexPromise;
}

/** 读一次 /oj/index.json（首页里几张卡片共用）；失败时 index 为 null、failed 为 true，界面各自给兜底 */
export function useOjIndex(): { index: OjIndex | null; failed: boolean } {
  const [state, setState] = useState<{ index: OjIndex | null; failed: boolean }>({ index: null, failed: false });
  useEffect(() => {
    let alive = true;
    void loadOjIndex().then((index) => {
      if (alive) setState({ index, failed: index === null });
    });
    return () => {
      alive = false;
    };
  }, []);
  return state;
}

/** 和 shared/ojBank 的 DIFFICULTY_TEXT 一样；那个文件带着 zod，首屏不加载它 */
const DIFFICULTY_TEXT: Record<Difficulty, string> = { easy: "简单", medium: "中等", hard: "困难" };

/** 今日一题：没通过的题里按日期轮换挑一道简单的，一行直达做题页 */
export function OjDailyRow({ today }: { today?: string }) {
  const { index } = useOjIndex();
  const bank = useApi<Bank>("/api/oj/bank");
  const pick = useMemo(() => {
    if (!index || !bank.data || !today) return undefined;
    return pickProblem(index.problems, new Set(bank.data.mine?.solved ?? []), new Set(bank.data.mine?.tried ?? []), today);
  }, [index, bank.data, today]);
  if (pick === undefined) return null;
  if (pick === null)
    return (
      <Link to="/oj" className="hm-oj-daily">
        题库里的题已全部通过，去题库按标签继续练习
      </Link>
    );
  const stat = bank.data?.stats[pick.id];
  const meta = [
    pick.difficulty ? DIFFICULTY_TEXT[pick.difficulty] : null,
    stat && stat.tried > 0 ? `通过率 ${Math.round((stat.solved / stat.tried) * 100)}%` : null,
  ]
    .filter(Boolean)
    .join(" · ");
  return (
    <Link to={`/oj/p/${pick.id}`} ct="oj:home" className="hm-oj-daily">
      <span className="xsmall sub">今日一题</span>
      <span className="grow ellipsis">{pick.title}</span>
      {meta && <span className="small sub num">{meta}</span>}
    </Link>
  );
}

/* ---------- 精选站内课程（游客与新手阶段共用） ---------- */

/** 精选站内课程：五门主力课（阶段标 + 徽章）+ 数学课一行；清单与文案来自 shared/homeStats */
export function FeaturedCourses() {
  const { data, error, reload } = useApi<CourseSummary[]>("/api/courses");
  const picked = useMemo(() => (data ? pickFeaturedCourses(data) : null), [data]);
  const total = data?.length ?? 0;
  if (error && !data) return <ErrorBox error={error} onRetry={reload} />;
  if (!picked) return <SkeletonCards n={5} h={150} />;
  if (!picked.main.length && !picked.math.length) return null;
  return (
    <section className="section hm-featured" aria-labelledby="featured-h">
      <div className="section-head">
        <h2 id="featured-h" className="h2">
          精选站内课程
        </h2>
        <Link to="/courses" className="more-link">
          全部课程
          <Icon name="arrowRight" size={16} stroke={2} />
        </Link>
      </div>
      <div className="hm-featured-grid">
        {picked.main.map((c) => (
          <article key={c.slug} className="hm-course-card" data-ct-host>
            <div className="hm-course-top">
              <span className="hm-stage-tag">{c.stage}</span>
              <span className="course-code ellipsis">{c.provider}</span>
            </div>
            <Link to={`/courses/${c.slug}`} ct={`course:${c.slug}`} className="course-title">
              <span>{c.title}</span>
            </Link>
            <p className="small sub pretty clamp-2">{c.summary}</p>
            <div className="hm-course-foot small sub">
              <span className="tag">{c.badge}</span>
              <span className="num">{c.itemCount} 项</span>
            </div>
          </article>
        ))}
      </div>
      {picked.math.length > 0 && (
        <div className="hm-math-strip">
          <span className="small sub">数学基础：</span>
          {picked.math.map((c) => (
            <Link key={c.slug} to={`/courses/${c.slug}`} ct={`course:${c.slug}`} className="hm-math-item">
              <span className="ellipsis">{c.title}</span>
              <span className="xsmall sub num">{c.itemCount} 项</span>
            </Link>
          ))}
          {total > 0 && (
            <Link to="/courses" className="more-link" style={{ minHeight: 0, marginLeft: "auto" }}>
              全部 {total} 门课程
              <Icon name="arrowRight" size={16} stroke={2} />
            </Link>
          )}
        </div>
      )}
    </section>
  );
}

/* ---------- 最近的讨论（讲义上的划线与讨论） ---------- */

/** 社区动态里的「最近的讨论」：最新的三条，点一条跳到讲义上的原处 */
export function QuestionsCompactCard() {
  const q = useApi<TitledPin[]>("/api/pins/recent");
  const list = q.data?.slice(0, 3) ?? [];
  return (
    <article className="card hm-q-card" aria-label="最近的讨论">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h2 className="h3">最近的讨论</h2>
        <Link to="/courses?tab=questions" className="more-link" style={{ minHeight: 0 }}>
          全部
          <Icon name="arrowRight" size={16} stroke={2} />
        </Link>
      </div>
      {q.error && !q.data ? (
        <ErrorBox error={q.error} onRetry={q.reload} />
      ) : !q.data ? (
        <div className="stack" aria-busy="true" aria-label="正在加载">
          <Skeleton h={18} w="70%" />
          <Skeleton h={18} w="55%" />
        </div>
      ) : (
        <ul className="hm-q-list">
          {list.map((p) => (
            <li key={p.id}>
              <Link to={`/courses/${p.course}/learn/${p.page}?pin=${p.id}`} className="hm-q-item">
                <span className={`hm-q-dot ${p.status === "resolved" ? "resolved" : p.answered ? "answered" : "open"}`} aria-hidden="true" />
                <span className="grow stack" style={{ gap: 2, minWidth: 0 }}>
                  <span className="ellipsis">{p.messages[0]?.body}</span>
                  <span className="xsmall sub ellipsis">
                    {p.courseTitle} · {p.status === "resolved" ? "已解决" : p.answered ? `${p.messages.length - 1} 条回答` : "等待回答"}
                  </span>
                </span>
              </Link>
            </li>
          ))}
          {!list.length && <li className="small sub">还没有人发起讨论。读讲义遇到不懂的地方，可以选中文字发起讨论。</li>}
        </ul>
      )}
    </article>
  );
}
