import { useCallback, useEffect, useMemo, useState } from "react";
import { api, ApiError } from "../api";
import { WordCard } from "../components/WordCard";
import { addWords, firstMeaning, loadList, loadLists, lookupCached, lookupMemo, removeWord, reviewWord, speak, canSpeak, STATUS_TEXT, updateWord, useVocabList, useVocabStats, type VocabItem, type VocabStatus } from "../dict";
import { Icon } from "../icons";
import { Link, useQuery } from "../router";
import { loginHref, useMe, useRequireLogin } from "../session";
import { Bar, Empty, ErrorBox, Seg, Skeleton, useConfirm, useTitle, useToast } from "../ui";
import { csvCell, normalizeWord, type DictEntry, type WordList } from "../../shared/dict";
import { useLocation } from "../router";
import "../styles/vocab.css";

/** 词库：生词本、复习、词表。游客只能看词表 */

type Tab = "book" | "review" | "lists";

export function VocabPage() {
  useTitle("词库");
  const { me } = useMe();
  const q = useQuery("tab");
  const [tab, setTab] = useState<Tab>(q === "review" || q === "lists" || q === "book" ? q : me.role ? "book" : "lists");
  const stats = useVocabStats(!!me.role);
  return (
    <div className="page vocab">
      <header className="stack" style={{ gap: 6 }}>
        <h1 className="h1">词库</h1>
        <p className="small sub pretty">在讲义里选中英文单词查词，加入生词本后按间隔重复复习；也可以直接从课程和考试词表里批量加词。</p>
      </header>
      <Seg
        label="词库分区"
        value={tab}
        onChange={setTab}
        options={[
          { value: "book", label: "生词本" },
          { value: "review", label: stats.data?.due ? `复习 · ${stats.data.due}` : "复习" },
          { value: "lists", label: "词表" },
        ]}
      />
      {tab === "book" && (me.role ? <Book /> : <LoginPrompt text="登录后可以使用生词本，词会跟着账号保存。" />)}
      {tab === "review" && (me.role ? <Review onGoLists={() => setTab("lists")} /> : <LoginPrompt text="登录后可以复习生词。" />)}
      {tab === "lists" && <Lists />}
    </div>
  );
}

function LoginPrompt({ text }: { text: string }) {
  const { path, search } = useLocation();
  return (
    <Empty
      title="需要登录"
      action={
        <Link to={loginHref(path + search)} className="btn btn-primary">
          登录
        </Link>
      }
    >
      {text}
    </Empty>
  );
}

/* ---------- 查词释义：按需取，取到前显示占位 ---------- */

function useEntry(word: string): DictEntry | null | undefined {
  const [v, setV] = useState<DictEntry | null | undefined>(() => {
    const c = lookupCached(word);
    return c === undefined ? undefined : (c?.entry ?? null);
  });
  useEffect(() => {
    let live = true;
    void lookupMemo(word).then((r) => live && setV(r?.entry ?? null));
    return () => {
      live = false;
    };
  }, [word]);
  return v;
}

function Meaning({ word }: { word: string }) {
  const e = useEntry(word);
  if (e === undefined) return <span className="vb-line sub">…</span>;
  if (e === null) return <span className="vb-line sub">词典里没有这个词</span>;
  return <span className="vb-line">{firstMeaning(e) || "（无释义）"}</span>;
}

function Phonetic({ word }: { word: string }) {
  const e = useEntry(word);
  return e?.p ? <span className="vb-phon">/{e.p}/</span> : null;
}

/** 语境句子里把词加粗（也认变形：以词干开头的词） */
function Bolded({ text, word }: { text: string; word: string }) {
  const stem = word.length > 4 ? word.slice(0, -1) : word;
  const re = new RegExp(`\\b(${stem.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}[a-z]*)`, "i");
  const m = re.exec(text);
  if (!m) return <>{text}</>;
  return (
    <>
      {text.slice(0, m.index)}
      <b>{m[1]}</b>
      {text.slice(m.index + m[1].length)}
    </>
  );
}

/* ---------- 生词本 ---------- */

const PAGE = 50;


function Book() {
  const stats = useVocabStats();
  const list = useVocabList();
  const confirm = useConfirm();
  const toast = useToast();
  const [q, setQ] = useState("");
  const [status, setStatus] = useState<"" | VocabStatus>("");
  const [limit, setLimit] = useState(PAGE);
  const [open, setOpen] = useState<string | null>(null);
  const [editing, setEditing] = useState<string | null>(null);
  const [note, setNote] = useState("");

  const rows = useMemo(() => {
    const t = q.trim().toLowerCase();
    return (list.data ?? []).filter((x) => (!status || x.status === status) && (!t || x.word.includes(t) || (x.note ?? "").toLowerCase().includes(t)));
  }, [list.data, q, status]);
  useEffect(() => setLimit(PAGE), [q, status]);

  const s = stats.data;
  const cells: [string, number | undefined][] = [
    ["总数", s?.total],
    ["新词", s?.new],
    ["学习中", s?.learning],
    ["已掌握", s?.known],
    ["今天到期", s?.due],
  ];

  const exportCsv = async () => {
    const items = list.data ?? [];
    const out = ["单词,音标,释义,语境,备注,出处,状态"];
    for (const it of items) {
      const r = await lookupMemo(it.word);
      const src = it.course && it.page ? `${it.course}/${it.page}` : "";
      out.push([it.word, r?.entry.p ? `/${r.entry.p}/` : "", (r?.entry.t ?? "").replace(/\n/g, "；"), it.context ?? "", it.note ?? "", src, STATUS_TEXT[it.status]].map(csvCell).join(","));
    }
    const blob = new Blob([`﻿${out.join("\r\n")}`], { type: "text/csv;charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "生词本.csv";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  };

  const guard = async (fn: () => Promise<unknown>) => {
    try {
      await fn();
    } catch (e) {
      toast(e instanceof Error ? e.message : "操作失败", "error");
    }
  };

  return (
    <div className="stack" style={{ gap: 16 }}>
      <div className="vb-stats">
        {cells.map(([label, n]) => (
          <div key={label} className="vb-stat card">
            <span className="vb-stat-n num">{n ?? "–"}</span>
            <span className="xsmall sub">{label}</span>
          </div>
        ))}
      </div>
      <div className="vb-tools">
        <input className="input vb-search" type="search" placeholder="搜索单词或备注" aria-label="搜索生词" value={q} onChange={(e) => setQ(e.target.value)} />
        <select className="input vb-select" aria-label="按状态筛选" value={status} onChange={(e) => setStatus(e.target.value as "" | VocabStatus)}>
          <option value="">全部状态</option>
          <option value="new">新词</option>
          <option value="learning">学习中</option>
          <option value="known">已掌握</option>
        </select>
        <button type="button" className="btn btn-ghost" disabled={!list.data?.length} onClick={() => void exportCsv()}>
          <Icon name="download" size={16} />
          导出 CSV
        </button>
      </div>
      {list.error ? (
        <ErrorBox error={list.error} onRetry={() => void list.reload()} />
      ) : list.loading ? (
        <Skeleton h={220} r={22} />
      ) : !list.data?.length ? (
        <Empty title="生词本还是空的">在讲义里选中英文单词，点「查词」，再点「加入生词本」，词会连同所在的句子一起保存。也可以去「词表」里批量加入。</Empty>
      ) : rows.length === 0 ? (
        <Empty title="没有符合条件的词" />
      ) : (
        <>
          <ul className="card card-flush vb-list">
            {rows.slice(0, limit).map((it) => (
              <li key={it.word} className="vb-row">
                <div className="vb-main">
                  <div className="vb-top">
                    <button type="button" className="vb-word" aria-expanded={open === it.word} onClick={() => setOpen(open === it.word ? null : it.word)}>
                      {it.word}
                    </button>
                    <Phonetic word={it.word} />
                    <span className={`tag ${it.status === "known" ? "tag-ok" : it.status === "learning" ? "tag-accent" : ""}`}>{STATUS_TEXT[it.status]}</span>
                  </div>
                  <Meaning word={it.word} />
                  {it.context && (
                    <p className="vb-ctx small sub">
                      <Bolded text={it.context} word={it.word} />
                    </p>
                  )}
                  {editing === it.word ? (
                    <form
                      className="row vb-note-form"
                      onSubmit={(e) => {
                        e.preventDefault();
                        void guard(async () => {
                          await updateWord(it.word, { note });
                          setEditing(null);
                        });
                      }}
                    >
                      <input className="input" style={{ height: 36 }} autoFocus maxLength={200} placeholder="备注" aria-label="备注" value={note} onChange={(e) => setNote(e.target.value)} />
                      <button type="submit" className="btn btn-primary btn-sm">
                        保存
                      </button>
                      <button type="button" className="btn btn-ghost btn-sm" onClick={() => setEditing(null)}>
                        取消
                      </button>
                    </form>
                  ) : (
                    it.note && <p className="xsmall vb-note">备注：{it.note}</p>
                  )}
                  <div className="vb-foot xsmall sub">
                    {it.course && it.page && (
                      <Link to={`/courses/${it.course}/learn/${it.page}`} className="vb-src">
                        出处：{it.course} · {it.page}
                      </Link>
                    )}
                  </div>
                  {open === it.word && (
                    <div className="vb-card">
                      <WordCard word={it.word} context={it.context} course={it.course ?? undefined} page={it.page ?? undefined} compact />
                    </div>
                  )}
                </div>
                <div className="vb-acts">
                  <button
                    type="button"
                    className="btn btn-quiet btn-sm"
                    onClick={() => {
                      setEditing(it.word);
                      setNote(it.note ?? "");
                    }}
                  >
                    备注
                  </button>
                  {it.status !== "known" && (
                    <button type="button" className="btn btn-soft btn-sm" onClick={() => void guard(() => updateWord(it.word, { status: "known" }))}>
                      标为已掌握
                    </button>
                  )}
                  <button
                    type="button"
                    className="btn btn-danger btn-sm"
                    onClick={async () => {
                      if (await confirm({ title: `删除「${it.word}」？`, body: "会同时删掉它的备注和复习进度。", ok: "删除", danger: true })) void guard(() => removeWord(it.word));
                    }}
                  >
                    删除
                  </button>
                </div>
              </li>
            ))}
          </ul>
          {rows.length > limit && (
            <button type="button" className="btn btn-ghost" style={{ alignSelf: "center" }} onClick={() => setLimit(limit + PAGE)}>
              显示更多（还有 {rows.length - limit} 个）
            </button>
          )}
        </>
      )}
    </div>
  );
}

/* ---------- 复习 ---------- */

const GRADES: { g: 0 | 1 | 2 | 3; label: string }[] = [
  { g: 0, label: "忘了" },
  { g: 1, label: "模糊" },
  { g: 2, label: "认识" },
  { g: 3, label: "太简单" },
];

function shuffle<T>(xs: T[]): T[] {
  const a = [...xs];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

function Review({ onGoLists }: { onGoLists: () => void }) {
  const [queue, setQueue] = useState<VocabItem[] | null>(null);
  const [loadErr, setLoadErr] = useState<Error | null>(null);
  const [free, setFree] = useState(false);
  const [i, setI] = useState(0);
  const [shown, setShown] = useState(false);
  const [counts, setCounts] = useState([0, 0, 0, 0]);
  /** 本轮里「忘了」而排到队尾重来的次数（不算新词，统计「复习了几个词」时要减掉） */
  const [again, setAgain] = useState(0);
  const [busy, setBusy] = useState(false);
  const toast = useToast();

  const start = useCallback(async (mode: "due" | "free") => {
    setLoadErr(null);
    setQueue(null);
    try {
      const items = await api<VocabItem[]>(mode === "due" ? "/api/vocab?due=1" : "/api/vocab?status=learning");
      setQueue(mode === "due" ? items.slice(0, 100) : shuffle(items).slice(0, 20));
      setFree(mode === "free");
      setI(0);
      setShown(false);
      setCounts([0, 0, 0, 0]);
      setAgain(0);
    } catch (e) {
      setLoadErr(e as Error);
    }
  }, []);
  useEffect(() => void start("due"), [start]);

  const cur = queue?.[i];
  const grade = useCallback(
    async (g: 0 | 1 | 2 | 3) => {
      if (!cur || busy) return;
      setBusy(true);
      try {
        // 随便复习（没到期的词）也记录，让间隔照常推进
        const next = await reviewWord(cur.word, g);
        setCounts((c) => c.map((n, k) => (k === g ? n + 1 : n)));
        // 忘了的词排到队尾，本轮结束前再过一遍（服务器上它 10 分钟后才到期，不会自己回来）
        if (g === 0) {
          setQueue((q) => (q ? [...q, next] : q));
          setAgain((n) => n + 1);
        }
        setI((n) => n + 1);
        setShown(false);
      } catch (e) {
        toast(e instanceof ApiError ? e.message : "提交失败，再试一次", "error");
      } finally {
        setBusy(false);
      }
    },
    [cur, busy, toast],
  );

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const t = e.target instanceof Element ? e.target : null;
      if (t?.closest("input, textarea, select, [contenteditable], [role=dialog]")) return;
      if (e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
      if (e.key === " " && cur && !shown) {
        e.preventDefault();
        setShown(true);
      } else if (shown && /^[1-4]$/.test(e.key)) void grade((Number(e.key) - 1) as 0 | 1 | 2 | 3);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [cur, shown, grade]);

  if (loadErr) return <ErrorBox error={loadErr} onRetry={() => void start(free ? "free" : "due")} />;
  if (!queue) return <Skeleton h={300} r={22} />;

  if (queue.length === 0)
    return (
      <Empty
        title={free ? "没有可以复习的词" : "现在没有到期要复习的词"}
        action={
          <div className="row wrap" style={{ justifyContent: "center" }}>
            {!free && (
              <button type="button" className="btn btn-primary" onClick={() => void start("free")}>
                随便复习学习中的词
              </button>
            )}
            <button type="button" className="btn btn-ghost" onClick={onGoLists}>
              去词表加词
            </button>
          </div>
        }
      >
        {free ? "学习中的词会在你复习过之后出现在这里。" : "到期的词会在这里排队；没有到期时，也可以随便复习学习中的词。"}
      </Empty>
    );

  if (!cur) {
    const total = counts.reduce((a, b) => a + b, 0) - again;
    return (
      <div className="card vr-done">
        <span className="h2">复习完成</span>
        <p className="small sub">本轮复习了 {total} 个词。</p>
        <div className="vb-stats">
          {GRADES.map((g) => (
            <div key={g.g} className="vb-stat card">
              <span className="vb-stat-n num">{counts[g.g]}</span>
              <span className="xsmall sub">{g.label}</span>
            </div>
          ))}
        </div>
        <div className="row wrap" style={{ justifyContent: "center" }}>
          <button type="button" className="btn btn-primary" onClick={() => void start("due")}>
            再看看有没有到期的词
          </button>
          <button type="button" className="btn btn-ghost" onClick={() => void start("free")}>
            随便复习
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="stack vr" style={{ gap: 14 }}>
      <div className="row small sub">
        <span className="num">
          {i + 1} / {queue.length}
        </span>
        <span className="grow">
          <Bar ratio={i / queue.length} label="复习进度" />
        </span>
        {free && <span className="tag">随便复习</span>}
      </div>
      <div className="card vr-card">
        <div className="row" style={{ justifyContent: "center", gap: 8 }}>
          <span className="vr-word">{cur.word}</span>
          {canSpeak() && (
            <button type="button" className="icon-btn" aria-label="朗读" onClick={() => speak(cur.word)}>
              <Icon name="play" size={16} />
            </button>
          )}
        </div>
        {cur.context && (
          <p className="vr-ctx small sub pretty">
            <Bolded text={cur.context} word={cur.word} />
          </p>
        )}
        {shown ? (
          <div className="vr-back">
            <WordCard key={cur.word} word={cur.word} context={cur.context} course={cur.course ?? undefined} page={cur.page ?? undefined} compact />
            {cur.note && <p className="xsmall vb-note">备注：{cur.note}</p>}
          </div>
        ) : (
          <button type="button" className="btn btn-primary" onClick={() => setShown(true)}>
            显示释义 <span className="vr-key">空格</span>
          </button>
        )}
      </div>
      {shown && (
        <div className="vr-grades">
          {GRADES.map((g) => (
            <button key={g.g} type="button" className={`btn vr-g vr-g${g.g}`} disabled={busy} onClick={() => void grade(g.g)}>
              {g.label}
              <span className="vr-key">{g.g + 1}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

/* ---------- 词表 ---------- */

const LIST_PAGE = 100;

function Lists() {
  const [lists, setLists] = useState<WordList[] | null>(null);
  const [openId, setOpenId] = useState<string | null>(null);
  useEffect(() => void loadLists().then(setLists), []);
  if (!lists) return <Skeleton h={200} r={22} />;
  if (openId) {
    const l = lists.find((x) => x.id === openId);
    if (l) return <ListView list={l} onBack={() => setOpenId(null)} />;
  }
  const groups: [string, WordList[]][] = [
    ["课程词汇", lists.filter((l) => l.group === "course")],
    ["考试词汇", lists.filter((l) => l.group === "exam")],
  ];
  if (!lists.length) return <Empty title="词表没加载出来">稍后刷新再试一次。</Empty>;
  return (
    <div className="stack" style={{ gap: 20 }}>
      {groups.map(
        ([title, items]) =>
          items.length > 0 && (
            <section key={title} className="stack" style={{ gap: 10 }}>
              <h2 className="h3">{title}</h2>
              <div className="grid-cards">
                {items.map((l) => (
                  <button key={l.id} type="button" className="card vl-card" onClick={() => setOpenId(l.id)}>
                    <span className="vl-title">{l.title}</span>
                    <span className="small sub">{l.desc}</span>
                    <span className="xsmall sub num">{l.count} 词</span>
                  </button>
                ))}
              </div>
            </section>
          ),
      )}
    </div>
  );
}

function ListView({ list, onBack }: { list: WordList; onBack: () => void }) {
  const { me } = useMe();
  const needLogin = useRequireLogin();
  const toast = useToast();
  const [words, setWords] = useState<string[] | null>(null);
  const [err, setErr] = useState<Error | null>(null);
  const [page, setPage] = useState(0);
  const [sel, setSel] = useState<Set<string>>(new Set());
  const [busy, setBusy] = useState(false);
  const mine = useVocabList(!!me.role);
  const have = useMemo(() => new Set((mine.data ?? []).map((x) => x.word)), [mine.data]);

  useEffect(() => {
    let live = true;
    loadList(list.id).then((w) => live && setWords(w), (e) => live && setErr(e));
    return () => {
      live = false;
    };
  }, [list.id]);

  if (err) return <ErrorBox error={err} onRetry={() => location.reload()} />;
  if (!words) return <Skeleton h={300} r={22} />;

  const pages = Math.max(1, Math.ceil(words.length / LIST_PAGE));
  const slice = words.slice(page * LIST_PAGE, (page + 1) * LIST_PAGE);
  const free = slice.filter((w) => !have.has(normalizeWord(w)));
  const allSelected = free.length > 0 && free.every((w) => sel.has(w));

  const add = async (ws: string[]) => {
    if (needLogin() || busy || !ws.length) return;
    setBusy(true);
    try {
      const n = await addWords(ws, list.id);
      setSel(new Set());
      toast(`已加入 ${n} 个词`);
    } catch (e) {
      toast(e instanceof Error ? e.message : "加入失败", "error");
    } finally {
      setBusy(false);
    }
  };
  const remaining = words.filter((w) => !have.has(normalizeWord(w)));

  return (
    <div className="stack" style={{ gap: 14 }}>
      <div className="row wrap">
        <button type="button" className="btn btn-ghost btn-sm" onClick={onBack}>
          返回词表
        </button>
        <span className="h3">{list.title}</span>
        <span className="small sub num">共 {words.length} 词</span>
        <span className="grow" />
        <button type="button" className="btn btn-soft btn-sm" disabled={busy || !sel.size} onClick={() => void add([...sel])}>
          加入生词本{sel.size ? `（${sel.size}）` : ""}
        </button>
        <button
          type="button"
          className="btn btn-primary btn-sm"
          disabled={busy || (!!me.role && !remaining.length)}
          onClick={() => void add(remaining)}
        >
          全部加入{me.role ? `（${remaining.length}）` : ""}
        </button>
      </div>
      <div className="card card-flush">
        <table className="vl-table">
          <thead>
            <tr>
              <th style={{ width: 44 }}>
                <input
                  type="checkbox"
                  aria-label="选中本页未加入的词"
                  checked={allSelected}
                  disabled={!free.length}
                  onChange={() => setSel(allSelected ? new Set() : new Set(free))}
                />
              </th>
              <th>单词</th>
              <th>释义</th>
            </tr>
          </thead>
          <tbody>
            {slice.map((w) => {
              const k = normalizeWord(w);
              const has = have.has(k);
              return (
                <tr key={w}>
                  <td>
                    <input
                      type="checkbox"
                      aria-label={`选择 ${w}`}
                      disabled={has}
                      checked={sel.has(w)}
                      onChange={() =>
                        setSel((s) => {
                          const n = new Set(s);
                          n.has(w) ? n.delete(w) : n.add(w);
                          return n;
                        })
                      }
                    />
                  </td>
                  <td>
                    <span className="vb-word-plain">{w}</span> <Phonetic word={w} />
                  </td>
                  <td>
                    <Meaning word={w} />
                    {has && <span className="tag tag-ok" style={{ marginLeft: 8 }}>已在生词本</span>}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      {pages > 1 && (
        <div className="row" style={{ justifyContent: "center" }}>
          <button type="button" className="btn btn-ghost btn-sm" disabled={page === 0} onClick={() => setPage(page - 1)}>
            上一页
          </button>
          <span className="small sub num">
            第 {page + 1} / {pages} 页
          </span>
          <button type="button" className="btn btn-ghost btn-sm" disabled={page >= pages - 1} onClick={() => setPage(page + 1)}>
            下一页
          </button>
        </div>
      )}
    </div>
  );
}
