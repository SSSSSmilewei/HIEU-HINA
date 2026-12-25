import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { AssignmentEntry, useHasAssignment } from "../components/AssignmentEntry";
import { ExamEntry } from "../components/ExamEntry";
import { useVideoSide, useVideoSources, VideoPlayer } from "../components/VideoPlayer";
import { ITEM_KIND_LABEL } from "../../shared/light";
import type { Item } from "../../shared/package";
import { PinBoard } from "../components/Pins";
import { Prose, Toc, type TocItem } from "../components/Prose";
import { useCourse } from "../courseData";
import { useContentLang } from "../bilingual";
import { Icon } from "../icons";
import { isLocalSlug, loadPage, loadPageEn, locate } from "../library";
import { PracticeList } from "../practice/Practice";
import { Link } from "../router";
import { START_PREFACES } from "../../shared/start";
import { Empty, ErrorBox, Skeleton, useTitle } from "../ui";

/** 条目页：/courses/:slug/learn/:page（:page 是页面 id；没有页面的条目用条目 id） */
export function LessonPage({ slug, page }: { slug: string; page: string }) {
  const { pkg, pkgError, state, toggle, solve, reload } = useCourse(slug);
  const at = pkg ? locate(pkg, page) : undefined;
  const item = at?.item;
  const curPage = item?.pages.find((p) => p.id === at?.pageId);
  const pageTitle = curPage?.title;
  const hasEn = !!(curPage?.hasEn || curPage?.bodyEn !== undefined);
  const [lang, setLang] = useContentLang();
  useTitle(item ? (pageTitle && pageTitle !== item.title ? `${item.title} · ${pageTitle}` : item.title) : "讲义");
  const [toc, setToc] = useState<TocItem[]>([]);
  const tabs = useRef<HTMLElement>(null);
  useEffect(() => {
    tabs.current?.querySelector<HTMLElement>('[aria-current="page"]')?.scrollIntoView({ block: "nearest", inline: "center" });
  }, [page]);
  const onToc = useCallback((t: TocItem[]) => setToc(t), []);
  const [toolHost, setToolHost] = useState<HTMLElement | null>(null);
  const [panelHost, setPanelHost] = useState<HTMLElement | null>(null);
  const [panelOpen, setPanelOpen] = useState(false);
  const source = useMemo(() => (pkg && at?.pageId ? () => loadPage(slug, pkg, at.pageId as string) : null), [pkg, slug, at?.pageId]);
  const sourceEn = useMemo(
    () => (pkg && at?.pageId && hasEn ? () => loadPageEn(slug, pkg, at.pageId as string) : null),
    [pkg, slug, at?.pageId, hasEn],
  );
  // 有作业台（OJ 作业）的条目，判题都走作业台，旧的浏览器练手题不再显示
  const oj = useHasAssignment(slug, item?.id ?? "");
  // 视频（故事 3.6）：课程包里的视频源加上管理员加的；可以和讲义并排看
  const [videos, reloadVideos] = useVideoSources(slug, item?.id ?? "", item?.videos ?? []);
  const [videoSide, setVideoSide] = useVideoSide();

  if (pkgError)
    return (
      <div className="page">
        <ErrorBox error={pkgError} onRetry={reload} />
      </div>
    );
  if (!pkg)
    return (
      <div className="page" aria-busy="true">
        <Skeleton h={20} w={240} />
        <Skeleton h={36} w="60%" />
        <Skeleton h={400} />
      </div>
    );
  if (!item || !at)
    return (
      <div className="page">
        <Empty title="没有这一页" />
      </div>
    );

  const module = pkg.modules.find((m) => m.items.includes(item));
  const flat = pkg.modules.flatMap((m) => m.items.flatMap((it) => (it.pages.length ? it.pages.map((p) => ({ item: it, id: p.id, title: p.title })) : [{ item: it, id: it.id, title: it.title }])));
  const idx = flat.findIndex((x) => x.id === page);
  const prev = flat[idx - 1];
  const next = flat[idx + 1];
  const done = !!state?.done[item.id];
  const solved = new Set(state?.solved[item.id] ?? []);
  const lastPage = !item.pages.length || at.pageId === item.pages[item.pages.length - 1].id;
  const showPractice = item.practice.length > 0 && oj === false;
  // 新生任务里的两篇前言：读完要能回到新生任务
  const startPreface = START_PREFACES.some((p) => p.course === slug && p.item === item.id);
  const sideVideo = videoSide && videos.length > 0 && !panelOpen;
  const player = <VideoPlayer course={slug} item={item.id} sources={videos} side={sideVideo} onSide={setVideoSide} onChanged={reloadVideos} />;

  return (
    <div className="page lesson-page">
      <nav className="crumbs small" aria-label="位置">
        <Link to={`/courses/${slug}?tab=content`}>{pkg.title}</Link>
        {module && pkg.modules.length > 1 && (
          <>
            <span aria-hidden="true">/</span>
            <span className="sub">{module.title}</span>
          </>
        )}
      </nav>

      <header className="lesson-head">
        <span className="small sub">
          <span className={`kind kind-${item.kind}`}>{ITEM_KIND_LABEL[item.kind]}</span>
          <span className="num"> · {item.periods} 课时</span>
        </span>
        <div className="lesson-title-row">
          <h1 className="h1">{item.title}</h1>
          <span className="lesson-tools">
            {hasEn && (
              <span className="lang-switch" role="group" aria-label="讲义语言">
                {([["zh", "中文"], ["en", "英文"], ["both", "对照"]] as const).map(([v, label]) => (
                  <button key={v} type="button" className={`lang-btn${lang === v ? " on" : ""}`} onClick={() => setLang(v)} aria-pressed={lang === v}>
                    {label}
                  </button>
                ))}
              </span>
            )}
            <span ref={setToolHost} />
          </span>
        </div>
      </header>

      <AssignmentEntry course={slug} item={item.id} />
      <ExamEntry course={slug} item={item.id} />

      {item.pages.length > 1 && (
        <nav ref={tabs} className="page-tabs" aria-label="这一项的页面">
          {item.pages.map((p) => (
            <Link key={p.id} to={`/courses/${slug}/learn/${p.id}`} aria-current={p.id === page ? "page" : undefined}>
              {p.title}
            </Link>
          ))}
        </nav>
      )}

      <div className={`lesson${panelOpen ? " has-pin" : ""}${sideVideo ? " has-video" : ""}`}>
        <PinBoard course={slug} page={page} enabled={!isLocalSlug(slug)} toolHost={toolHost} panelHost={panelHost} onPanel={setPanelOpen}>
        <div className="lesson-body stack" style={{ gap: 40 }}>
          {!sideVideo && player}
          {source && (
            <article key={page}>
              <Prose source={source} sourceEn={sourceEn} lang={lang} onToc={onToc} dropTitle />
            </article>
          )}
          <Resources item={item} />
          {showPractice && lastPage && (
            <section id="practice" aria-labelledby="practice-h" className="stack" style={{ gap: 16 }}>
              <div className="section-head">
                <h2 id="practice-h" className="h2">
                  练手
                </h2>
                <span className="small sub num">
                  做对 {item.practice.filter((q) => solved.has(q.id)).length} / {item.practice.length}
                </span>
              </div>
              <PracticeList items={item.practice} solved={solved} onSolved={(qid) => solve(item.id, qid)} draftKey={`${slug}/${item.id}`} />
            </section>
          )}
        </div>
        </PinBoard>
        <aside className="lesson-side">
          <div ref={setPanelHost} className="pin-host" />
          {sideVideo ? player : !panelOpen && <Toc items={toc} />}
        </aside>
      </div>

      <footer className="lesson-foot">
        <button type="button" className={`btn ${done ? "btn-soft" : "btn-primary"}`} onClick={() => toggle(item.id, !done)}>
          <Icon name="check" size={16} stroke={2.2} />
          {done ? "已完成" : "标记完成"}
        </button>
        {startPreface && (
          <Link to="/start" className={`btn ${done ? "btn-primary" : "btn-quiet"}`}>
            {done ? "回到新生任务，继续下一步" : "回到新生任务"}
          </Link>
        )}
        {showPractice && !lastPage && (
          <Link to={`/courses/${slug}/learn/${item.pages[item.pages.length - 1].id}#practice`} className="btn btn-quiet">
            去练手（{item.practice.length} 题）
          </Link>
        )}
      </footer>

      <nav className="pager" aria-label="翻页">
        {prev ? (
          <Link to={`/courses/${slug}/learn/${prev.id}`} className="pager-link">
            <span className="small sub">上一页</span>
            <span className="ellipsis">{prev.item === item ? prev.title : prev.item.title}</span>
          </Link>
        ) : (
          <span />
        )}
        {next ? (
          <Link to={`/courses/${slug}/learn/${next.id}`} className="pager-link pager-next">
            <span className="small sub">下一页</span>
            <span className="ellipsis">{next.item === item ? next.title : next.item.title}</span>
          </Link>
        ) : (
          <Link to={`/courses/${slug}?tab=content`} className="pager-link pager-next">
            <span className="small sub">最后一页</span>
            <span className="ellipsis">回到课程</span>
          </Link>
        )}
      </nav>
      {pkg.license && <p className="small sub">{pkg.license}</p>}
    </div>
  );
}

/** 视频、参考链接、正式提交地址 */
function Resources({ item }: { item: Item }) {
  // 视频在讲义上方的播放器里（VideoPlayer），这里只放链接和提交地址
  if (!item.links.length && !item.submit) return null;
  return (
    <section className="res-box" aria-label="视频和链接">
      {item.links.length > 0 && (
        <div className="res-row">
          <span className="res-label">
            <Icon name="external" size={16} />
            链接
          </span>
          <span className="row wrap" style={{ gap: 8 }}>
            {item.links.map((l) => (
              <a key={l.url} href={l.url} target="_blank" rel="noreferrer" className="ext-link">
                {l.label}
                <Icon name="external" size={12} stroke={2.2} />
              </a>
            ))}
          </span>
        </div>
      )}
      {item.submit && (
        <div className="res-row">
          <span className="res-label">
            <Icon name="flag" size={16} />
            正式提交
          </span>
          <span className="stack" style={{ gap: 4 }}>
            <a href={item.submit.url} target="_blank" rel="noreferrer" className="ext-link">
              {item.submit.label}
              <Icon name="external" size={12} stroke={2.2} />
            </a>
            <span className="small sub">这里的练手题只是热身，作业按原课程的要求在那边完成和提交。</span>
          </span>
        </div>
      )}
    </section>
  );
}
