import { StartStrip } from "./Start";
import { useEffect, useMemo, useState, type ReactNode } from "react";
import { ITEM_KIND_LABEL } from "../../shared/light";
import { overview, type Grid } from "../../shared/heatmap";
import { classifyMemberStage, hasCourseWorld, streakDays, summarizeExplore } from "../../shared/homeStats";
import type { BankProblem } from "../../shared/ojBank";
import type { BlockSummary } from "../../shared/blocks";
import { FeaturedCourses, OjDailyRow, QuestionsCompactCard, useOjIndex, WaveProgress, type Bank } from "./HomeBento";
import { BLOCKS_INDEX } from "./Blocks";
import { itemHref } from "../library";
import { api, clock, daysBetween, longDay, minutesText, mutate, useApi } from "../api";
import { KIND_LABEL, phaseOf } from "../attendance";
import { HeatGrid, Legend } from "../components/Heatmap";
import { refreshLearning } from "../courseMeta";
import { Welcome } from "../greeting/Welcome";
import { Icon, KIND_ICON, type IconName } from "../icons";
import { Link, navigate } from "../router";
import { pixelSwitch, preloadAdventure } from "../pixel/skin";
import { loginHref, useMe } from "../session";
import { SHAPES } from "../shapes";
import type { AttendanceState, Calendar, HeatmapPayload, NextItem, Notice } from "../types";
import { Bar, ErrorBox, Skeleton, SkeletonCards, useNow, useTitle, useToast } from "../ui";

/**
 * 首页重构（2026-12，很多人反馈「看了主页不知道该干什么」）：
 * - 游客：双线分流的体验卡 + 精选课程 + 三步工作流 + 公告，免登录能试两条线；
 * - 成员按阶段分流（shared/homeStats 的 classifyMemberStage）：
 *   · onboarding（还没开始课程或刷题）给三选一上手向导，不显示「0 天连续学习」；
 *   · dashboard 给双线日常行动台（学习线 / 刷题线内容严格独立）+ 沉淀 + 社区 + 探索条。
 * 签到收进一条智能签到条（.hm-att），彻底取代旧版巨型签到卡；排行卡移出首页（侧边栏仍有 /rank）。
 */

/** 题库总题数（不含考试题），给 summarizeExplore 当 bankTotal */
const bankTotal = (problems: BankProblem[]): number => problems.filter((p) => !p.exam).length;

/** summarizeExplore 的返回形态（从签名推导，homeStats 是唯一事实来源） */
type ExploreSummary = ReturnType<typeof summarizeExplore>;

export function HomePage() {
  const { me } = useMe();
  // 进首页就在空闲时预热探险页代码和像素字体，点「探险世界」不会卡在「等加载」
  useEffect(() => {
    preloadAdventure(() => import("./OjExplore"));
  }, []);
  return me.role ? <MemberHome campus={me.member?.kind !== "external"} /> : <GuestHome />;
}

/* ---------- 探险世界的入口按钮（方块换场动画，「减少动态效果」时直接切换） ---------- */

function WorldButton({ to, label, kind = "soft", big = false }: { to: string; label: string; kind?: "primary" | "soft"; big?: boolean }) {
  return (
    <button
      type="button"
      className={`btn btn-${kind}${big ? " btn-lg" : ""} hm-world-btn`}
      onClick={(e) => pixelSwitch(true, e.currentTarget, () => navigate(to))}
    >
      {label}
    </button>
  );
}

/* ---------- 页头 ---------- */

/** 成员首页的页头：周次日期 + 欢迎语（onboarding 带温和副标题；dashboard 右侧带连续学习徽章） */
function HomeHead({ today, week, sub, aside }: { today?: string; week?: number | null; sub?: string; aside?: ReactNode }) {
  return (
    <header className="hm-head">
      <div className="hm-head-main">
        <span className="eyebrow">{today ? [week ? `第 ${week} 周` : null, longDay(today)].filter(Boolean).join(" · ") : " "}</span>
        <Welcome />
        {sub ? <p className="hm-sub">{sub}</p> : null}
      </div>
      {aside ? <div className="hm-head-aside">{aside}</div> : null}
    </header>
  );
}

/** 连续学习徽章：有记录亮起来，还没记录温和地提示怎么开始 */
function StreakPill({ n }: { n: number }) {
  return (
    <span className={`hm-streak-pill${n > 0 ? " is-active" : ""}`}>
      {n > 0 ? (
        <>
          连续学习 <span className="num">{n}</span> 天
        </>
      ) : (
        "今日完成 1 项即开启连续记录"
      )}
    </span>
  );
}

/* ---------- 智能签到条（仅校内账号） ---------- */

/** 该签到时高亮催一下，签完了安静报时段，其余时候收成一行 */
function AttendanceStrip({ s, now }: { s: AttendanceState; now: number }) {
  const p = phaseOf(s, now);
  const [a, b] = s.evening.window;
  const record = (
    <Link to="/checkin" className="more-link" style={{ minHeight: 0 }}>
      签到记录与请假
      <Icon name="arrowRight" size={16} stroke={2} />
    </Link>
  );
  if (p.kind === "in")
    return (
      <section className="hm-att is-urgent" aria-label="签到">
        <div className="hm-att-main">
          <strong>
            {KIND_LABEL[p.scene]} · 已学习 {minutesText(p.minutes)}
          </strong>
          <span className="hm-att-meta num">
            {clock(p.inAt)} 签到 · {clock(p.endsAt)} 自动结束
          </span>
        </div>
        <div className="hm-att-actions">
          <Link to="/checkin?go=out" className="btn btn-primary btn-lg">
            <Icon name="camera" size={18} />
            拍照签退
          </Link>
        </div>
      </section>
    );
  if (p.kind === "evening-open")
    return (
      <section className="hm-att is-urgent" aria-label="签到">
        <div className="hm-att-main">
          <strong>晚自习进行中 · 尚未签到</strong>
          <span className="hm-att-meta num">
            {a} – {b} · 还有 {minutesText(p.remaining)} 结束
          </span>
        </div>
        <div className="hm-att-actions">
          <Link to="/checkin?go=evening" className="btn btn-primary btn-lg">
            <Icon name="camera" size={18} />
            拍照签到
          </Link>
        </div>
      </section>
    );
  if (p.kind === "evening-done")
    return (
      <section className="hm-att is-done" aria-label="签到">
        <div className="hm-att-main">
          <strong>今晚已完成签到</strong>
          <span className="hm-att-meta num">
            {clock(p.inAt)} – {p.outAt ? clock(p.outAt) : "进行中"}
            {p.auto ? " · 未签退，按结束时间记" : ""}
          </span>
        </div>
        <div className="hm-att-actions">{record}</div>
      </section>
    );
  if (p.kind === "evening-later")
    return (
      <section className="hm-att is-idle" aria-label="签到">
        <span className="hm-att-main">
          <span className="hm-att-meta num">今晚有晚自习（{a} – {b}），{clock(p.opensAt)} 起开放签到</span>
        </span>
        <div className="hm-att-actions">{record}</div>
      </section>
    );
  return (
    <section className="hm-att is-idle" aria-label="签到">
      <span className="hm-att-main">
        <span className="hm-att-meta num">今日无晚自习{p.next ? ` · 下次：${p.next} ${a}` : ""}</span>
      </span>
      <div className="hm-att-actions">{record}</div>
    </section>
  );
}

/* ---------- 游客首页 ---------- */

/** 游客首页：双线分流体验 + 精选课程 + 三步工作流 + 公告。不请求任何需要账号的接口。 */
function GuestHome() {
  useTitle("");
  const cal = useApi<Calendar>("/api/calendar");
  const notices = useApi<Notice[]>("/api/notices");
  const today = cal.data?.today;
  // 学习线的试逛按钮要进课程探险世界，空闲时先把那边的代码和像素字体备好
  useEffect(() => {
    preloadAdventure(() => import("./CourseWorld"));
  }, []);
  return (
    <div className="page hm-page">
      <section className="hm-guest-hero" aria-label="平台介绍">
        <svg className="hm-deco" aria-hidden="true" viewBox="0 0 100 100">
          <path d={SHAPES.cookie9} />
        </svg>
        <div className="stack" style={{ gap: 6 }}>
          <span className="eyebrow">{today ? [cal.data?.week ? `第 ${cal.data.week} 周` : null, longDay(today)].filter(Boolean).join(" · ") : " "}</span>
          <Welcome />
        </div>
        <p className="hm-lead">
          智慧算法网络协会（INAA）学习与算法训练平台。零基础可在此完整学完计算机核心课程，也能独立刷权威算法真题，所有通过的代码都会自动沉淀到你的代码仓库。
        </p>
        <div className="hm-hero-actions">
          <Link to={loginHref("/", "register")} className="btn btn-primary btn-lg">
            用邀请码注册
          </Link>
          <Link to={loginHref("/")} className="btn btn-soft btn-lg">
            已有账号，登录
          </Link>
          <a href="/intro/?view=map" className="more-link">
            协会介绍与学生成就
            <Icon name="arrowRight" size={16} stroke={2} />
          </a>
          <Link to="/about" className="more-link">
            浏览协会海报
            <Icon name="arrowRight" size={16} stroke={2} />
          </Link>
        </div>
      </section>

      <section className="hm-tracks" aria-label="两条学习路线">
        <article className="hm-track hm-track-learn">
          <div className="hm-track-head">
            <span className="hm-kicker">学习线</span>
            <Link to="/courses" className="more-link" style={{ minHeight: 0 }}>
              全部课程
              <Icon name="arrowRight" size={16} stroke={2} />
            </Link>
          </div>
          <h2 className="hm-track-title">系统学计算机核心课程</h2>
          <p className="hm-track-desc">站内双语讲义、视频换源、在线作业判题与像素探险世界，零基础也能一路走通。</p>
          <div className="hm-track-actions">
            <Link to="/start" className="btn btn-primary btn-lg">
              开启新生任务
            </Link>
            <WorldButton to="/courses/cs61a/world" label="试逛 CS61A 探险世界" />
          </div>
        </article>
        <article className="hm-track hm-track-oj">
          <div className="hm-track-head">
            <span className="hm-kicker">算法试炼</span>
            <span className="small sub">免登录试写代码</span>
          </div>
          <h2 className="hm-track-title">独立算法真题训练</h2>
          <p className="hm-track-desc">收录 846 道 Codeforces / AtCoder 权威真题，支持 17 门编程语言与 9 大知识点模块闯关。</p>
          <div className="hm-track-actions">
            <WorldButton to="/oj/explore" label="登上算法群岛" kind="primary" big />
            <Link to="/oj" className="btn btn-soft btn-lg">
              打开题库
            </Link>
          </div>
        </article>
      </section>

      <FeaturedCourses />

      <WorkflowStrip />

      <NoticeRow notices={notices.data} today={today} error={notices.error} retry={notices.reload} />
    </div>
  );
}

/** 三步工作流：选路线 → 写代码判题 → 沉淀与讨论 */
function WorkflowStrip() {
  const steps = [
    { num: "01", title: "选择一条路线", text: "学习线系统学讲义，算法试炼按九大算法专题自由闯关，两条线相互独立、随时并行。" },
    { num: "02", title: "写代码，即时判题", text: "在站内 IDE 直接编写、运行与提交代码，也可以使用 VSCode 插件在本地开发。" },
    { num: "03", title: "沉淀到仓库并交流", text: "全部通过的代码自动存进你在平台上的代码仓库；遇到不懂的地方，选中讲义文字发起讨论；也可以划线、写想法。" },
  ] as const;
  return (
    <section className="hm-workflow" aria-label="平台使用流程">
      {steps.map((s) => (
        <div key={s.num} className="hm-workflow-step">
          <span className="hm-workflow-num num">{s.num}</span>
          <strong className="hm-workflow-title">{s.title}</strong>
          <p className="hm-workflow-desc">{s.text}</p>
        </div>
      ))}
    </section>
  );
}

/* ---------- 成员首页（按阶段分流） ---------- */

/** 登录后的首页。campus = 校内账号（有签到条）；校外账号没有签到。 */
function MemberHome({ campus }: { campus: boolean }) {
  useTitle("");
  const now = useNow(30_000);
  const cal = useApi<Calendar>("/api/calendar");
  const att = useApi<AttendanceState>(campus ? "/api/attendance" : null, { refreshMs: 60_000 });
  const next = useApi<{ today: string; items: NextItem[] }>("/api/learning/next");
  const notices = useApi<Notice[]>("/api/notices");
  const bank = useApi<Bank>("/api/oj/bank");
  const today = cal.data?.today ?? att.data?.today;

  // 阶段判定：课程接口和刷题接口哪个先到都能判；两边都是零且都到齐才是新手
  const stage = classifyMemberStage({
    coursesLoaded: next.data !== undefined || next.error !== undefined,
    ojLoaded: bank.data !== undefined || bank.error !== undefined,
    activeCourseCount: next.data?.items.length ?? 0,
    solvedCount: bank.data?.mine?.solved.length ?? 0,
  });

  const heat = useApi<HeatmapPayload>(stage === "dashboard" ? "/api/heatmap" : null);
  const { index, failed } = useOjIndex();
  const grid = useMemo(() => (heat.data ? overview(heat.data.series, heat.data.today, 28) : null), [heat.data]);
  const streak = heat.data ? streakDays(heat.data.series, heat.data.today) : null;
  const solved = useMemo(() => new Set(bank.data?.mine?.solved ?? []), [bank.data]);
  const ojSummary = useMemo(
    () => (index ? summarizeExplore(index.modules, solved, bankTotal(index.problems)) : null),
    [index, solved],
  );
  const community = (
    <NoticeRow notices={notices.data} today={today} error={notices.error} retry={notices.reload} extra={<QuestionsCompactCard />} />
  );
  const attStrip = !campus ? null : att.data ? (
    <AttendanceStrip s={att.data} now={now} />
  ) : att.error ? (
    <section className="hm-att" aria-label="签到">
      <ErrorBox error={att.error} onRetry={att.reload} />
    </section>
  ) : (
    <section className="hm-att" aria-busy="true" aria-label="签到">
      <Skeleton h={46} r={16} />
    </section>
  );

  if (stage === "loading")
    return (
      <div className="page hm-page">
        <HomeHead today={today} week={cal.data?.week} />
        <SkeletonCards n={2} h={210} />
      </div>
    );

  if (stage === "onboarding")
    return (
      <div className="page hm-page">
        <HomeHead today={today} week={cal.data?.week} sub="尚未开始课程或算法试炼，从下面挑一条路线走出第一步。" />
        {attStrip}
        <OnboardGrid />
        <FeaturedCourses />
        {community}
      </div>
    );

  return (
    <div className="page hm-page">
      <HomeHead today={today} week={cal.data?.week} aside={streak !== null ? <StreakPill n={streak} /> : undefined} />
      {attStrip}
      <StartStrip />
      <section className="hm-tracks" aria-label="学习与算法试炼两条线">
        <LearnTrack items={next.data?.items ?? []} loaded={next.data !== undefined} />
        <OjTrack summary={ojSummary} failed={failed} today={today} />
      </section>
      <ActivityRow grid={grid} today={heat.data?.today ?? today} />
      {community}
      <BlocksBar />
    </div>
  );
}

/* ---------- 新手阶段：三选一上手向导 ---------- */

function OnboardGrid() {
  return (
    <section className="hm-onboard" aria-labelledby="onboard-h">
      <div className="hm-onboard-head">
        <h2 id="onboard-h" className="h2">
          选择你的第一条路线
        </h2>
        <span className="small sub">任选一条开始，产生进度后主页会自动切换为你的日常行动台</span>
      </div>
      <div className="hm-onboard-grid">
        <article className="hm-route-card is-primary">
          <span className="hm-route-num">01 · 推荐入门</span>
          <h3 className="hm-route-title">零基础系统学习</h3>
          <p className="hm-route-desc">适合大一或编程初学者。从新生任务起步：先阅读前言，再学 CS50x；之后依次是 Missing Semester、CS61A 和数据结构。</p>
          <div className="hm-route-foot">
            <Link to="/start" className="btn btn-primary">
              开启新生任务
            </Link>
            <Link to="/blocks/newbie" className="btn btn-soft">
              新手知识块
            </Link>
          </div>
        </article>
        <article className="hm-route-card">
          <span className="hm-route-num">02 · 算法训练</span>
          <h3 className="hm-route-title">已有 C 基础，开始算法试炼</h3>
          <p className="hm-route-desc">登上「算法群岛」：九大算法专题全部开放、自由选择，建议从「枚举与模拟 · 启航港湾」的教学讲解和例题起步。</p>
          <div className="hm-route-foot">
            <WorldButton to="/oj/explore" label="登上算法群岛" kind="primary" />
            <Link to="/oj" className="btn btn-soft">
              题库
            </Link>
          </div>
        </article>
        <article className="hm-route-card">
          <span className="hm-route-num">03 · 方向探索</span>
          <h3 className="hm-route-title">按专业方向挑路线</h3>
          <p className="hm-route-desc">按方向查看知识块图谱，明确该方向需要学习哪些课程及先后顺序。</p>
          <div className="hm-route-chips">
            <Link to="/blocks/ai">人工智能</Link>
            <Link to="/blocks/embedded">嵌入式</Link>
            <Link to="/blocks/systems">计算机系统</Link>
            <Link to="/blocks/kaoyan">考研</Link>
          </div>
          <div className="hm-route-foot">
            <Link to="/blocks" className="more-link" style={{ minHeight: 0 }}>
              查看全站知识图谱
              <Icon name="arrowRight" size={16} stroke={2} />
            </Link>
          </div>
        </article>
      </div>
    </section>
  );
}

/* ---------- dashboard：学习线与刷题线两张行动台 ---------- */

/** 课程短标题：全称里冒号 / 括号前面那段（「CS61A：计算机程序的构造和解释…」→「CS61A」） */
function shortTitle(title: string): string {
  return title.split(/[：:（(]/)[0]?.trim() || title;
}

/** 学习线行动台：第 1 门主力课的进度、下一步、一键标记完成；其余在学课收成紧凑列表 */
function LearnTrack({ items, loaded }: { items: NextItem[]; loaded: boolean }) {
  const toast = useToast();
  const [busy, setBusy] = useState(false);
  const primary = items[0];
  const rest = items.slice(1);
  const u = primary?.next;
  const world = primary ? hasCourseWorld(primary.slug, primary.progress.items) : false;

  useEffect(() => {
    if (world) preloadAdventure(() => import("./CourseWorld"));
  }, [world]);

  if (!loaded || !primary) {
    return (
      <article className="hm-track hm-track-learn">
        <div className="hm-track-head">
          <span className="hm-kicker">学习线 · 我的课程</span>
          <Link to="/courses" className="more-link" style={{ minHeight: 0 }}>
            全部课程
            <Icon name="arrowRight" size={16} stroke={2} />
          </Link>
        </div>
        {loaded ? (
          <>
            <h2 className="hm-track-title">尚未加入系统课程</h2>
            <p className="hm-track-desc">可以随时从新生任务或站内精选课程开始，学习进度与作业记录会同步在这里。</p>
            <div className="hm-track-actions">
              <Link to="/start" className="btn btn-primary btn-lg">
                从新生任务起步
              </Link>
              <Link to="/courses" className="btn btn-soft btn-lg">
                挑一门站内课程
              </Link>
            </div>
          </>
        ) : (
          <div className="stack" aria-busy="true" aria-label="正在加载">
            <Skeleton h={24} w="60%" />
            <Skeleton h={14} w="45%" />
            <Skeleton h={46} r={16} />
          </div>
        )}
      </article>
    );
  }

  const markDone = async () => {
    if (!u) return;
    setBusy(true);
    try {
      const r = await api<{ next: NextItem["next"] }>(`/api/courses/${primary.slug}/items/${u.id}`, { method: "PUT", body: { done: true } });
      // 先在本地把这一门换成下一步，接口刷新回来再校正
      mutate<{ today: string; items: NextItem[] }>("/api/learning/next", (old) =>
        old ? { ...old, items: old.items.map((x) => (x.slug === primary.slug ? { ...x, next: r.next } : x)) } : old,
      );
      toast(r.next ? `完成了。下一步：${r.next.title}` : `${primary.title} 全部学完了`);
      refreshLearning();
    } catch (e) {
      toast((e as Error).message, "error");
    } finally {
      setBusy(false);
    }
  };

  return (
    <article className="hm-track hm-track-learn" data-ct-host>
      <div className="hm-track-head">
        <span className="hm-kicker">学习线 · 我的课程</span>
        <Link to="/courses" className="more-link" style={{ minHeight: 0 }}>
          全部课程
          <Icon name="arrowRight" size={16} stroke={2} />
        </Link>
      </div>
      <Link to={`/courses/${primary.slug}`} ct={`course:${primary.slug}`} className="hm-track-title">
        <span>{primary.title}</span>
      </Link>
      <div className="hm-track-progress">
        <WaveProgress ratio={primary.progress.ratio} label={`${primary.title} 进度`} />
        <span className="small sub num">
          已完成 {primary.progress.doneItems} / {primary.progress.items} 项
        </span>
      </div>
      {u && (
        <div className="hm-next-row">
          <span className="kind-icon" aria-hidden="true">
            <Icon name={KIND_ICON[u.kind] ?? "book"} size={18} />
          </span>
          <span className="grow stack" style={{ gap: 2 }}>
            <span className="xsmall sub">
              下一步 · {ITEM_KIND_LABEL[u.kind as keyof typeof ITEM_KIND_LABEL] ?? u.kind} · {u.periods} 课时
            </span>
            <Link to={itemHref(primary.slug, u)} style={{ fontSize: "var(--fs-md)", lineHeight: "22px", fontWeight: 500, color: "var(--ink)" }}>
              {u.title}
            </Link>
          </span>
          <button type="button" className="check-btn next" aria-label={`标记完成：${u.title}`} aria-pressed={false} disabled={busy} onClick={() => void markDone()}>
            <Icon name="check" size={18} stroke={2} />
          </button>
        </div>
      )}
      <div className="hm-track-actions">
        <Link to={u ? itemHref(primary.slug, u) : `/courses/${primary.slug}`} className="btn btn-primary btn-lg">
          继续学习
        </Link>
        {world && <WorldButton to={`/courses/${primary.slug}/world`} label="进入探险世界" />}
      </div>
      {rest.length > 0 && (
        <div className="hm-course-mini-list">
          {rest.map((it) => (
            <Link key={it.slug} to={it.next ? itemHref(it.slug, it.next) : `/courses/${it.slug}`} ct={`course:${it.slug}`} className="hm-course-mini-item">
              <span className="ellipsis">{shortTitle(it.title)}</span>
              <span className="small sub num">
                {it.progress.doneItems} / {it.progress.items}
              </span>
            </Link>
          ))}
        </div>
      )}
    </article>
  );
}

/** 算法试炼行动台：当前推进的岛 + 群岛世界地图 + 真题题库 + 今日一题 */
function OjTrack({ summary, failed, today }: { summary: ExploreSummary | null; failed: boolean; today?: string }) {
  const cur = summary?.current ?? null;
  const allDone = !!summary && summary.totalModules > 0 && summary.completedModules >= summary.totalModules;
  return (
    <article className="hm-track hm-track-oj" data-ct-host>
      <div className="hm-track-head">
        <span className="hm-kicker">算法试炼 · 群岛探险</span>
        <span className="small sub num">
          {summary && summary.totalProblems > 0 ? `已通过 ${summary.totalSolved} / ${summary.totalProblems} 题` : "846 道真题"}
        </span>
      </div>
      {summary ? (
        cur ? (
          <>
            <h2 className="hm-track-title">
              {allDone ? "九座岛屿已全部加冕" : `第 ${cur.index} 岛 · ${cur.title}`}
            </h2>
            <div className="hm-track-progress">
              <div className="grow">
                <Bar ratio={cur.ratio} label={`${cur.title} 进度`} />
              </div>
              <span className="small sub num">
                {cur.done} / {cur.total} 题 · 已加冕 {summary.completedModules} / {summary.totalModules} 岛
              </span>
            </div>
            <p className="hm-track-desc">
              {allDone
                ? "九座岛屿已全部加冕，可前往题库按标签或难度继续挑战。"
                : "先读本岛的知识点法典，再沿闯关路线逐题挑战；通过的代码自动写入你的 oj-practice 仓库。"}
            </p>
          </>
        ) : (
          <>
            <h2 className="hm-track-title">「算法群岛」</h2>
            <p className="hm-track-desc num">群岛共 {summary.totalModules} 座岛屿，加冕进度会显示在这里。</p>
          </>
        )
      ) : failed ? (
        <p className="hm-track-desc">群岛数据暂时没有加载出来，可以直接打开群岛地图或题库。</p>
      ) : (
        <div className="stack" aria-busy="true" aria-label="正在加载">
          <Skeleton h={22} w="55%" />
          <Skeleton h={10} w="100%" r={6} />
          <Skeleton h={16} w="70%" />
        </div>
      )}
      <div className="hm-track-actions">
        {cur && !allDone ? (
          <WorldButton to={`/oj/explore/${cur.id}`} label="继续本岛" kind="primary" big />
        ) : (
          <WorldButton to="/oj/explore" label="查看全部岛屿" kind="primary" big />
        )}
        <WorldButton to="/oj/explore" label="算法群岛地图" />
        <Link to="/oj" className="btn btn-soft btn-lg">
          题库
        </Link>
      </div>
      <OjDailyRow today={today} />
    </article>
  );
}

/* ---------- dashboard 中段：热力图 + 代码仓库 ---------- */

function ActivityRow({ grid, today }: { grid: Grid | null; today?: string }) {
  const [selectedDay, setSelectedDay] = useState<string | null>(null);
  const cells = useMemo(() => (grid ? grid.weeks.flat().filter((c) => c.inRange) : []), [grid]);
  const activeDays = useMemo(() => cells.filter((c) => c.count > 0).length, [cells]);
  const picked = selectedDay ? cells.find((c) => c.date === selectedDay) : null;
  return (
    <section className="hm-activity-row" aria-label="我的沉淀">
      <article className="hm-heat-card">
        <div className="row wrap" style={{ justifyContent: "space-between", gap: 8 }}>
          <div className="stack" style={{ gap: 2 }}>
            <h2 className="h3">最近学习与提交</h2>
            <span className="xsmall sub num">
              {picked
                ? `${longDay(picked.date)}：${picked.count > 0 ? `${picked.count} 项来源有记录` : "当日无记录"}`
                : grid
                  ? `近 28 周共活跃 ${activeDays} 天`
                  : "正在加载学习记录…"}
            </span>
          </div>
          <Legend />
        </div>
        <div className="hm-heat-wrap">
          {grid && today ? (
            <HeatGrid
              grid={grid}
              today={today}
              selected={selectedDay}
              onSelect={setSelectedDay}
              label="最近 28 周学习与提交热力图"
              describe={(_, count) => (count > 0 ? `${count} 项来源有记录` : "当日无记录")}
            />
          ) : (
            <Skeleton h={118} r={12} />
          )}
        </div>
      </article>
      <article className="hm-repo-card">
        <h2 className="h3">代码仓库与主页</h2>
        <p className="small sub pretty">通过的课程作业与算法试炼代码会自动存进你在平台上的代码仓库，并点亮个人贡献图。</p>
        <div className="hm-quick-links">
          <QuickLink to="/repos" icon="code" title="我的代码仓库" sub="浏览提交历史与下载 VSCode 插件" />
          <QuickLink to="/me" icon="user" title="我的个人主页" sub="GitHub 式主页与置顶仓库" />
          <QuickLink to="/settings" icon="sliders" title="外观与偏好设置" sub="皮肤、配色、字体与代码主题" />
        </div>
      </article>
    </section>
  );
}

function QuickLink({ to, icon, title, sub }: { to: string; icon: IconName; title: string; sub: string }) {
  return (
    <Link to={to} className="hm-quick-link">
      <Icon name={icon} size={18} />
      <span className="grow stack" style={{ gap: 1, minWidth: 0 }}>
        <strong>{title}</strong>
        <span className="xsmall sub ellipsis">{sub}</span>
      </span>
      <Icon name="arrowRight" size={16} stroke={2} />
    </Link>
  );
}

/* ---------- 底部探索条 ---------- */

/** 一行胶囊：5 个知识块 + 新生任务 + 全站知识图谱，不再占两整屏 */
function BlocksBar() {
  const { data } = useApi<BlockSummary[]>(BLOCKS_INDEX);
  const blocks = data?.slice(0, 5) ?? null;
  if (!blocks) return null;
  return (
    <nav className="hm-blocks-bar" aria-label="探索学习方向">
      <h3>探索学习方向</h3>
      <div className="hm-block-pills">
        {blocks.map((b) => (
          <Link key={b.slug} to={`/blocks/${b.slug}`} className="hm-block-pill" ct={`block:${b.slug}`}>
            {b.title}
          </Link>
        ))}
        <Link to="/start" className="hm-block-pill" ct="start">
          新生任务
        </Link>
        <Link to="/blocks" className="hm-block-pill">
          全站知识图谱
        </Link>
      </div>
    </nav>
  );
}

/* ---------- 公告与活动（游客与成员共用；成员页把最近的问题并进同一行） ---------- */

function NoticeRow({ notices, today, error, retry, extra }: { notices?: Notice[]; today?: string; error?: Error; retry: () => void; extra?: ReactNode }) {
  if (error) return <ErrorBox error={error} onRetry={retry} />;
  if (!notices) return <SkeletonCards n={2} h={180} />;
  const plain = notices.filter((n) => n.kind === "notice").slice(0, 3);
  const comps = notices
    .filter((n) => n.kind === "competition" && (!n.deadline || !today || n.deadline >= today))
    .sort((x, y) => (x.deadline ?? "9999").localeCompare(y.deadline ?? "9999"));
  const comp = comps[0];
  if (!plain.length && !comp && !extra) return null;
  return (
    <section className={extra ? "hm-community-row" : "grid-2"} aria-label={extra ? "社区动态" : "公告与活动"}>
      {plain.length > 0 && (
        <div className="card stack" style={{ gap: 6 }}>
          <div className="section-head" style={{ marginBottom: 2 }}>
            <h2 className="h3">公告</h2>
            <Link to="/notices" className="more-link" style={{ minHeight: 0 }}>
              全部
            </Link>
          </div>
          {plain.map((n) => (
            <Link key={n.id} to="/notices" className="list-row" style={{ color: "var(--ink)", alignItems: "flex-start" }}>
              {n.pinned && <span className="tag tag-accent">置顶</span>}
              <span className="grow stack" style={{ gap: 2 }}>
                <span style={{ fontSize: "var(--fs-md)", lineHeight: "22px", fontWeight: 500 }}>{n.title}</span>
                {n.body && <span className="small sub ellipsis">{n.body}</span>}
              </span>
              <span className="xsmall sub" style={{ flexShrink: 0, lineHeight: "22px" }}>
                {longDay(new Date(n.createdAt + 8 * 3_600_000).toISOString().slice(0, 10), false)}
              </span>
            </Link>
          ))}
        </div>
      )}
      {comp && <CompetitionTeaser n={comp} today={today} more={comps.length - 1} />}
      {extra}
    </section>
  );
}

function CompetitionTeaser({ n, today, more }: { n: Notice; today?: string; more: number }) {
  const days = n.deadline && today ? daysBetween(today, n.deadline) : null;
  return (
    <Link to="/notices" className="night-card">
      <span className="mini-wall" aria-hidden="true">
        {Array.from({ length: 36 }, (_, j) => (
          <i key={j} style={{ background: `var(--n${(j * 13 + j * j) % 5})` }} />
        ))}
      </span>
      <span className="tag" style={{ position: "relative", alignSelf: "flex-start", background: "var(--night-tag)", color: "var(--night-tag-ink)", fontWeight: 600 }}>
        比赛
      </span>
      <span className="stack" style={{ position: "relative", gap: 4, maxWidth: "70%" }}>
        <span style={{ fontSize: "var(--fs-xl)", lineHeight: "30px", fontWeight: 700 }}>{n.title}</span>
        {n.body && (
          <span className="small night-sub" style={{ display: "-webkit-box", WebkitLineClamp: 2, WebkitBoxOrient: "vertical", overflow: "hidden" }}>
            {n.body}
          </span>
        )}
      </span>
      <span className="row" style={{ position: "relative", marginTop: "auto", justifyContent: "space-between", alignItems: "flex-end" }}>
        <span className="row" style={{ alignItems: "baseline", gap: 6 }}>
          {days !== null ? (
            <>
              <span className="big-num" style={{ color: "var(--night-accent)" }}>
                {days}
              </span>
              <span className="small night-sub">
                天后截止{n.joined ? " · 你已登记" : n.entryCount ? ` · ${n.entryCount} 人登记` : ""}
              </span>
            </>
          ) : (
            <span className="small night-sub">{n.joined ? "你已登记" : "长期有效"}</span>
          )}
        </span>
        <span className="btn btn-sm" style={{ background: "var(--night-ink)", color: "var(--night)", height: 40 }}>
          {more > 0 ? `还有 ${more} 场` : "看看"}
        </span>
      </span>
    </Link>
  );
}
