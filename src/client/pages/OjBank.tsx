import { useEffect, useMemo, useState } from "react";
import { api } from "../api";
import { navigate, prefetch, useLocation } from "../router";
import { useMe } from "../session";
import { useTitle } from "../ui";
import { allTags, type BankProblem, DIFFICULTY_TEXT, type Difficulty, filterProblems, formatRate, passRate, type ProblemList, type ProblemStat, type StatusFilter } from "../../shared/ojBank";
import { ideClass, useIdeTheme } from "../ide/ideTheme";
import { TopBar, useIdeShell } from "./Repos";
import "../ide/ide.css";

/**
 * 独立刷题区（故事 5.1）：/oj。题库列表、题单、筛选、通过率；点一道题进入做题界面 /oj/p/<题号>。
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

const LANG_TEXT: Record<string, string> = { cpp: "C++", c: "C", java: "Java", python: "Python", sql: "SQL", scheme: "Scheme" };

export function OjBankPage() {
  useTitle("刷题");
  const { me } = useMe();
  const loggedIn = !!me.role;
  const theme = useIdeTheme();
  useIdeShell();
  const { search } = useLocation();
  const listId = new URLSearchParams(search).get("list") ?? "";
  const [index, setIndex] = useState<Index | null>(null);
  const [bank, setBank] = useState<Bank | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [q, setQ] = useState("");
  const [difficulty, setDifficulty] = useState<Difficulty | "">("");
  const [tag, setTag] = useState("");
  const [status, setStatus] = useState<StatusFilter>("all");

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
  const tags = useMemo(() => (index ? allTags(index.problems) : []), [index]);
  const bankSize = index ? index.problems.filter((p) => !p.exam).length : 0;
  const solvedIn = (ids: string[]) => ids.filter((id) => mine.solved.has(id)).length;
  const pickList = (id: string) => navigate(id ? `/oj?list=${id}` : "/oj");
  const filtered = !!(q.trim() || difficulty || tag || status !== "all");

  return (
    <div className={ideClass(theme)} data-ide-theme={theme}>
      <TopBar crumbs={<span>{list ? list.title : "题库"}</span>} sub="刷题" home="/" />
      <div className="ide-scroll">
        <div className="oj-bank">
          <aside className="oj-lists" aria-label="题单">
            <div className="oj-lists-h">题单</div>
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
            <h1 className="ide-h1">{list ? list.title : "题库"}</h1>
            <p className="ide-muted oj-intro">
              {list
                ? list.description
                : "独立的刷题区，和课程作业分开。每道题都可以用 C、C++、Java 或 Python 作答：「运行」只跑公开样例，「提交」会跑全部测试点，通过的代码自动保存到你的刷题仓库（oj-practice）。"}
            </p>
            <div className="oj-filters" role="search">
              <input className="repo-input oj-search" placeholder="搜索题号或标题" value={q} onChange={(e) => setQ(e.target.value)} aria-label="搜索题号或标题" />
              <select className="oj-select" value={difficulty} onChange={(e) => setDifficulty(e.target.value as Difficulty | "")} aria-label="难度">
                <option value="">全部难度</option>
                {(Object.keys(DIFFICULTY_TEXT) as Difficulty[]).map((d) => (
                  <option key={d} value={d}>
                    {DIFFICULTY_TEXT[d]}
                  </option>
                ))}
              </select>
              <select className="oj-select" value={tag} onChange={(e) => setTag(e.target.value)} aria-label="标签">
                <option value="">全部标签</option>
                {tags.map((t) => (
                  <option key={t} value={t}>
                    {t}
                  </option>
                ))}
              </select>
              {loggedIn && (
                <select className="oj-select" value={status} onChange={(e) => setStatus(e.target.value as StatusFilter)} aria-label="做题状态">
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
                  {problems.map((p, i) => {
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
                          {list && <span className="oj-seq">{i + 1}. </span>}
                          {p.id}
                        </td>
                        <td>
                          <a className="oj-title" href={`/oj/p/${p.id}`} onClick={(e) => (e.preventDefault(), e.stopPropagation(), navigate(`/oj/p/${p.id}`, { src: e.currentTarget.closest("tr") }))}>
                            {p.title}
                          </a>
                          <span className="oj-langs">{p.languages.map((l) => LANG_TEXT[l] ?? l).join(" · ")}</span>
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
                              }}
                            >
                              {t}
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
            {!loggedIn && index && <p className="ide-muted oj-intro" style={{ marginTop: 14 }}>登录以后可以提交代码、记录通过的题目，并在这里看到自己的做题进度。</p>}
          </main>
        </div>
      </div>
    </div>
  );
}
