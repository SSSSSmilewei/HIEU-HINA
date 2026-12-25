import { useEffect, useMemo, useState } from "react";
import { api } from "../api";
import { navigate, prefetch, useLocation } from "../router";
import { useMe } from "../session";
import { useTitle } from "../ui";
import type { ProblemList } from "../../shared/ojBank";
import { allTags, BANK_PAGE_SIZE, type BankProblem, DIFFICULTY_TEXT, type Difficulty, filterProblems, formatRate, passRate, type ProblemStat, sortProblems, type StatusFilter, tagLabel, type BankSort } from "../../shared/ojMeta";
import { ideClass, useIdeTheme } from "../ide/ideTheme";
import { pixelSwitch, preloadAdventure } from "../pixel/skin";
import { rememberBank } from "../ide/bankReturn";
import { TopBar, useIdeShell } from "./Repos";
import "../ide/ide.css";

// 只给限定语言的题写明（见下面列表）
const LANG_TEXT: Record<string, string> = { cpp: "C++", c: "C", java: "Java", python: "Python", sql: "SQL", scheme: "Scheme" };

/**
 * 算法试炼 · 题库（故事 5.1；原「刷题区」，2026-12-11 改名）：/oj。题库列表、题单、筛选、通过率；点一道题进入做题界面 /oj/p/<题号>。
 * 和 CS61A 的作业分开（PRD 第 0 节第 6 条），共用做题界面和判题。
 */

interface Index {
  problems: BankProblem[];
  lists?: ProblemList[];
}
interface Bank {
  stats: Record<string, ProblemStat>;
  mine: { solved: string[]; tried: string[] } | null;
}

export function OjBankPage() {
  useEffect(() => preloadAdventure(() => import("./OjExplore")), []);
  useTitle("算法试炼 · 题库");
  const { me } = useMe();
  const loggedIn = !!me.role;
  const theme = useIdeTheme();
  useIdeShell();
  const { search } = useLocation();
  const listId = new URLSearchParams(search).get("list") ?? "";
  const [index, setIndex] = useState<Index | null>(null);
  const [bank, setBank] = useState<Bank | null>(null);
  const [error, setError] = useState<string | null>(null);
  // 筛选和页码记在 URL 里：从题目页返回或浏览器前进/后退时能原样恢复（2026-12-06 评审）
  const parsePage = (s: string) => Math.max(0, Math.floor(Number(new URLSearchParams(s).get("page") ?? 0) || 0));
  const [q, setQ] = useState(() => new URLSearchParams(search).get("q") ?? "");
  const [difficulty, setDifficulty] = useState<Difficulty | "">(() => (new URLSearchParams(search).get("diff") as Difficulty | "") ?? "");
  const [tag, setTag] = useState(() => new URLSearchParams(search).get("tag") ?? "");
  const [status, setStatus] = useState<StatusFilter>(() => (new URLSearchParams(search).get("status") as StatusFilter) ?? "all");
  const [sort, setSort] = useState<BankSort>(() => (new URLSearchParams(search).get("sort") as BankSort) ?? "default");
  const [page, setPage] = useState(() => parsePage(search));

  useEffect(() => {
    const sp = new URLSearchParams(search);
    const nextQ = sp.get("q") ?? "";
    const nextDiff = (sp.get("diff") as Difficulty | "") ?? "";
    const nextTag = sp.get("tag") ?? "";
    const nextStatus = (sp.get("status") as StatusFilter) ?? "all";
    const nextSort = (sp.get("sort") as BankSort) ?? "default";
    const nextPage = parsePage(search);
    setQ((cur) => (cur === nextQ ? cur : nextQ));
    setDifficulty((cur) => (cur === nextDiff ? cur : nextDiff));
    setTag((cur) => (cur === nextTag ? cur : nextTag));
    setStatus((cur) => (cur === nextStatus ? cur : nextStatus));
    setSort((cur) => (cur === nextSort ? cur : nextSort));
    setPage((cur) => (cur === nextPage ? cur : nextPage));
  }, [search]);

  useEffect(() => {
    fetch("/oj/index.json")
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then((d: Index) => setIndex(d), () => setError("题库加载失败，请刷新页面重试。"));
    api<Bank>("/api/oj/bank").then(setBank, () => setBank({ stats: {}, mine: null }));
  }, []);

  const lists = index?.lists ?? [];
  const list = lists.find((l) => l.id === listId) ?? null;
  const mine = useMemo(() => ({ solved: new Set(bank?.mine?.solved ?? []), tried: new Set(bank?.mine?.tried ?? []) }), [bank]);
  const problems = useMemo(() => (index ? filterProblems(index.problems, { q, difficulty, tag, status, list }, mine) : []), [index, q, difficulty, tag, status, list, mine]);
  const statsMap = useMemo(() => new Map(Object.entries(bank?.stats ?? {})), [bank]);
  const sorted = useMemo(() => sortProblems(problems, sort, statsMap), [problems, sort, statsMap]);
  const pageCount = Math.max(1, Math.ceil(sorted.length / BANK_PAGE_SIZE));
  const shownPage = Math.min(page, pageCount - 1);
  const pageProblems = sorted.slice(shownPage * BANK_PAGE_SIZE, (shownPage + 1) * BANK_PAGE_SIZE);
  const tags = useMemo(() => (index ? allTags(index.problems) : []), [index]);
  const bankSize = index ? index.problems.filter((p) => !p.exam).length : 0;
  const solvedIn = (ids: string[]) => ids.filter((id) => mine.solved.has(id)).length;
  const pickList = (id: string) => navigate(id ? `/oj?list=${id}` : "/oj");
  const filtered = !!(q.trim() || difficulty || tag || status !== "all");
  // 筛选 / 排序 / 页码变化时同步进 URL（replace，不堆历史），加载完成前不覆盖 URL 上的 page
  useEffect(() => {
    if (!index) return;
    const p = new URLSearchParams();
    if (listId) p.set("list", listId);
    if (q.trim()) p.set("q", q.trim());
    if (difficulty) p.set("diff", difficulty);
    if (tag) p.set("tag", tag);
    if (status !== "all") p.set("status", status);
    if (sort !== "default") p.set("sort", sort);
    if (shownPage) p.set("page", String(shownPage));
    const qs = p.toString();
    if ((qs ? `?${qs}` : "") !== search) navigate(`/oj${qs ? `?${qs}` : ""}`, { replace: true });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [index, q, difficulty, tag, status, sort, shownPage, listId]);
  // 记住现在的筛选和题目顺序：做题页的「返回题库」和「下一题」要用
  useEffect(() => {
    if (index) rememberBank({ search, ids: sorted.map((p) => p.id) });
  }, [index, search, sorted]);

  return (
    <div className={ideClass(theme)} data-ide-theme={theme}>
      <TopBar crumbs={<span>{list ? list.title : "算法试炼 · 题库"}</span>} sub="算法试炼" home="/" />
      <div className="ide-scroll">
        <div className="oj-bank">
          <aside className="oj-lists" aria-label="题单">
            <div className="oj-lists-h">题单</div>
            <button className="oj-list-item oj-explore-entry" onClick={(e) => pixelSwitch(true, e.currentTarget, () => navigate("/oj/explore"))}>
              <span>算法群岛</span>
              <span className="ide-muted">九大专题闯关</span>
            </button>
            <button className={`oj-list-item${!list ? " on" : ""}`} onClick={() => pickList("")}>
              <span>全部题目</span>
              <span className="oj-list-count">{loggedIn && index ? `${solvedIn(index.problems.filter((p) => !p.exam).map((p) => p.id))} / ${bankSize}` : bankSize || ""}</span>
            </button>
            {lists.map((l) => (
              <button key={l.id} className={`oj-list-item${list?.id === l.id ? " on" : ""}`} onClick={() => pickList(l.id)}>
                <span>{l.title}</span>
                <span className="oj-list-count">{loggedIn ? `${solvedIn(l.problems)} / ${l.problems.length}` : l.problems.length}</span>
              </button>
            ))}
          </aside>
          <main className="oj-main">
            <h1 className="ide-h1">{list ? list.title : "算法试炼 · 题库"}</h1>
            <p className="ide-muted oj-intro">
              {list
                ? list.description
                : "算法试炼的题库，和课程作业分开。每道题都可以用 C、C++、Java、Python、Rust、Go 等 17 种语言作答，在做题页右上角选择：「运行」只跑公开样例，「提交」会跑全部测试点，通过的代码自动保存到你的试炼仓库（oj-practice）。"}
            </p>
            <div className="oj-filters" role="search">
              <input className="repo-input oj-search" placeholder="搜索题号或标题" value={q} onChange={(e) => (setQ(e.target.value), setPage(0))} aria-label="搜索题号或标题" />
              <select className="oj-select" value={difficulty} onChange={(e) => (setDifficulty(e.target.value as Difficulty | ""), setPage(0))} aria-label="难度">
                <option value="">全部难度</option>
                {(Object.keys(DIFFICULTY_TEXT) as Difficulty[]).map((d) => (
                  <option key={d} value={d}>
                    {DIFFICULTY_TEXT[d]}
                  </option>
                ))}
              </select>
              <select className="oj-select" value={tag} onChange={(e) => (setTag(e.target.value), setPage(0))} aria-label="标签">
                <option value="">全部标签</option>
                {tags.map((t) => (
                  <option key={t} value={t}>
                    {tagLabel(t)}
                  </option>
                ))}
              </select>
              <select className="oj-select" value={sort} onChange={(e) => (setSort(e.target.value as BankSort), setPage(0))} aria-label="排序">
                <option value="default">默认排序</option>
                <option value="difficulty">按难度（简单在前）</option>
                <option value="passRate">按通过率（高在前）</option>
              </select>
              {loggedIn && (
                <select className="oj-select" value={status} onChange={(e) => (setStatus(e.target.value as StatusFilter), setPage(0))} aria-label="做题状态">
                  <option value="all">全部状态</option>
                  <option value="todo">没做过</option>
                  <option value="tried">尝试过、未通过</option>
                  <option value="solved">已通过</option>
                </select>
              )}
              {filtered && (
                <button
                  className="ide-btn ide-btn-ghost"
                  onClick={() => {
                    setQ("");
                    setDifficulty("");
                    setTag("");
                    setStatus("all");
                    setPage(0);
                  }}
                >
                  清除筛选
                </button>
              )}
            </div>
            {error && <div className="ide-error">{error}</div>}
            {!index && !error && <div className="ide-pad ide-muted">加载中…</div>}
            {index && (
              <table className="repo-table oj-table">
                <thead>
                  <tr>
                    <th className="oj-col-status" aria-label="状态" />
                    <th>题号</th>
                    <th>标题</th>
                    <th>难度</th>
                    <th className="num" title="提交过的人里通过的比例">通过率</th>
                    <th className="oj-col-tags">标签</th>
                  </tr>
                </thead>
                <tbody>
                  {pageProblems.map((p, i) => {
                    const st = bank?.stats[p.id];
                    const solved = mine.solved.has(p.id);
                    const tried = !solved && mine.tried.has(p.id);
                    return (
                      <tr key={p.id} className="repo-row" data-ct={`oj:p:${p.id}`} onPointerEnter={() => prefetch(`/oj/p/${p.id}`)} onClick={(e) => navigate(`/oj/p/${p.id}`, { src: e.currentTarget })}>
                        <td className="oj-col-status">
                          {solved ? (
                            <span className="oj-ok" title="已通过" aria-label="已通过">
                              ✓
                            </span>
                          ) : tried ? (
                            <span className="oj-tried" title="尝试过、未通过" aria-label="尝试过、未通过">
                              ○
                            </span>
                          ) : null}
                        </td>
                        <td className="oj-id">
                          {list && <span className="oj-seq">{shownPage * BANK_PAGE_SIZE + i + 1}. </span>}
                          {p.id}
                        </td>
                        <td>
                          <a className="oj-title" href={`/oj/p/${p.id}`} onClick={(e) => (e.preventDefault(), e.stopPropagation(), navigate(`/oj/p/${p.id}`, { src: e.currentTarget.closest("tr") }))}>
                            {p.title}
                          </a>
                          {p.titleEn && <span className="oj-langs" lang="en">{p.titleEn}</span>}
                          {/* 只有限定语言的题才写明；大多数题二十来种语言都能用，每行重复一遍只会挡住标题 */}
                          {p.languages.length < 8 && <span className="oj-langs">{p.languages.map((l) => LANG_TEXT[l] ?? l).join(" · ")}</span>}
                        </td>
                        <td>{p.difficulty ? <span className={`oj-diff oj-diff-${p.difficulty}`}>{DIFFICULTY_TEXT[p.difficulty]}</span> : <span className="ide-muted">—</span>}</td>
                        <td className="num" title={st ? `${st.solved} 人通过 / ${st.tried} 人提交过` : "还没有人提交过"}>
                          {formatRate(passRate(st))}
                        </td>
                        <td className="oj-col-tags">
                          {p.tags.map((t) => (
                            <button
                              key={t}
                              className={`ide-chip oj-tag${tag === t ? " on" : ""}`}
                              onClick={(e) => {
                                e.stopPropagation();
                                setTag(tag === t ? "" : t);
                                setPage(0);
                              }}
                            >
                              {tagLabel(t)}
                            </button>
                          ))}
                        </td>
                      </tr>
                    );
                  })}
                  {problems.length === 0 && (
                    <tr>
                      <td colSpan={6} className="ide-muted" style={{ padding: "18px 10px" }}>
                        没有符合条件的题目。
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            )}
            {index && pageCount > 1 && (
              <nav className="oj-pager" aria-label="分页">
                <button className="ide-btn ide-btn-ghost" disabled={shownPage === 0} onClick={() => setPage(shownPage - 1)}>
                  上一页
                </button>
                <span className="ide-muted">
                  第 {shownPage + 1} / {pageCount} 页（共 {sorted.length} 题）
                </span>
                <button className="ide-btn ide-btn-ghost" disabled={shownPage >= pageCount - 1} onClick={() => setPage(shownPage + 1)}>
                  下一页
                </button>
              </nav>
            )}
            {!loggedIn && index && <p className="ide-muted oj-intro" style={{ marginTop: 14 }}>登录以后可以提交代码、记录通过的题目，并在这里看到自己的做题进度。</p>}
          </main>
        </div>
      </div>
    </div>
  );
}
