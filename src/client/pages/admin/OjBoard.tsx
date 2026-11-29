import { useState } from "react";
import { VERDICT_TEXT, type Verdict } from "../../../shared/judge";
import { DIFFICULTY_TEXT, type Difficulty } from "../../../shared/ojBank";
import type { FailCase, ProblemStats } from "../../../shared/ojBoard";
import { useApi } from "../../api";
import { Dialog, Empty, ErrorBox, Seg, Skeleton, useTitle } from "../../ui";
import { Head } from "./Head";

/**
 * 卡点看板（故事 6.2）：/admin/oj。每份作业、每道题的提交人数、通过率、平均尝试次数、最常见的失败用例；
 * 点一道题看卡住的同学和失败用例的输入。可以按班级筛选。
 */

interface Person {
  name: string;
  studentNo: string;
  className: string;
}
type Stats = Omit<ProblemStats, "stuck"> & { stuck: Person[] };
interface Summary {
  started: number;
  done: number;
  avgRate: number | null;
  hardest: string | null;
}
interface Board {
  classes: string[];
  className: string;
  assignments: { course: string; id: string; title: string; semester: string; language: string; problems: { id: string; title: string }[]; summary: Summary }[];
  bank: { id: string; title: string; difficulty: string }[];
  stats: Record<string, Stats>;
}

const pct = (r: number | null | undefined) => (r === null || r === undefined ? "—" : `${Math.round(r * 100)}%`);
const LANG_TEXT: Record<string, string> = { zh: "中文版", en: "英文原版" };

function failText(f: FailCase) {
  return `第 ${f.index} 个用例${f.hidden ? "（隐藏）" : ""} · ${VERDICT_TEXT[f.verdict]}`;
}

export function AdminOjBoardPage() {
  useTitle("卡点看板");
  const [cls, setCls] = useState("");
  const [scope, setScope] = useState<"course" | "bank">("course");
  const [all, setAll] = useState(false);
  const [open, setOpen] = useState<string | null>(null);
  const [detail, setDetail] = useState<{ id: string; title: string } | null>(null);
  const { data, error, reload } = useApi<Board>(`/api/admin/oj/board${cls ? `?class=${encodeURIComponent(cls)}` : ""}`);

  const assignments = data ? data.assignments.filter((a) => all || a.summary.started > 0) : [];
  const bank = data ? data.bank.filter((p) => all || data.stats[p.id]) : [];
  const titleOf = (id: string) => data?.assignments.flatMap((a) => a.problems).find((p) => p.id === id)?.title ?? id;

  return (
    <div className="page">
      <Head eyebrow="课程作业与刷题" title="卡点看板">
        {data && data.classes.length > 0 && (
          <label className="row small" style={{ gap: 8 }}>
            班级
            <select className="input" style={{ width: "auto" }} value={cls} onChange={(e) => setCls(e.target.value)}>
              <option value="">全部班级</option>
              {data.classes.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </label>
        )}
      </Head>
      <p className="small sub">
        通过率是通过的人数占提交过的人数的比例；平均尝试是通过的同学平均提交几次才第一次通过；「卡住」是提交过但还没通过的人数。点一道题可以看卡住的同学和最常见的失败用例。
      </p>
      <div className="row wrap" style={{ gap: 12, justifyContent: "space-between" }}>
        <Seg
          label="范围"
          value={scope}
          onChange={setScope}
          options={[
            { value: "course" as const, label: "课程作业" },
            { value: "bank" as const, label: "刷题区" },
          ]}
        />
        <label className="row small" style={{ gap: 6 }}>
          <input type="checkbox" checked={all} onChange={(e) => setAll(e.target.checked)} />
          显示还没人提交的{scope === "course" ? "作业" : "题目"}
        </label>
      </div>

      {error && !data && <ErrorBox error={error} onRetry={reload} />}
      {!data && !error && <Skeleton h={240} r={22} />}

      {data && scope === "course" && (
        <div className="stack" style={{ gap: 12 }}>
          {assignments.length === 0 && (
            <div className="card">
              <Empty title={cls ? `${cls} 还没有人提交过课程作业` : "还没有人提交过课程作业"} />
            </div>
          )}
          {assignments.map((a) => {
            const key = `${a.course}/${a.id}/${a.semester}/${a.language}`;
            const isOpen = open === key;
            const s = a.summary;
            return (
              <section key={key} className="card stack" style={{ gap: 10 }}>
                <button type="button" className="row wrap board-head" style={{ justifyContent: "space-between", gap: 8, textAlign: "left" }} onClick={() => setOpen(isOpen ? null : key)} aria-expanded={isOpen}>
                  <span className="stack" style={{ gap: 2 }}>
                    <strong>{a.title}</strong>
                    <span className="xsmall sub">
                      {[a.course.toUpperCase(), a.semester, LANG_TEXT[a.language] ?? a.language, `${a.problems.length} 题`].filter(Boolean).join(" · ")}
                    </span>
                  </span>
                  <span className="small sub">
                    {s.started ? (
                      <>
                        {s.started} 人开始 · {s.done} 人全部通过 · 平均通过率 {pct(s.avgRate)}
                        {s.hardest && <> · 最卡：{titleOf(s.hardest)}</>}
                      </>
                    ) : (
                      "还没有人提交"
                    )}
                  </span>
                </button>
                {isOpen && <ProblemTable rows={a.problems} stats={data.stats} onPick={setDetail} />}
              </section>
            );
          })}
        </div>
      )}

      {data && scope === "bank" && (
        <section className="card" style={{ padding: 8 }}>
          {bank.length === 0 ? (
            <Empty title={cls ? `${cls} 还没有人在刷题区提交过` : "还没有人在刷题区提交过"} />
          ) : (
            <ProblemTable rows={bank.map((p) => ({ id: p.id, title: p.title, extra: DIFFICULTY_TEXT[p.difficulty as Difficulty] }))} stats={data.stats} onPick={setDetail} />
          )}
        </section>
      )}

      {detail && data && <DetailDialog title={detail.title} stats={data.stats[detail.id]} onClose={() => setDetail(null)} />}
    </div>
  );
}

function ProblemTable({ rows, stats, onPick }: { rows: { id: string; title: string; extra?: string }[]; stats: Record<string, Stats>; onPick: (p: { id: string; title: string }) => void }) {
  return (
    <div className="table-box" style={{ border: 0 }}>
      <table className="table">
        <thead>
          <tr>
            <th scope="col">题目</th>
            <th scope="col" className="rank-col">
              提交人数
            </th>
            <th scope="col" className="rank-col">
              通过率
            </th>
            <th scope="col" className="rank-col">
              平均尝试
            </th>
            <th scope="col" className="rank-col">
              卡住
            </th>
            <th scope="col">最常见的失败</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((p) => {
            const s = stats[p.id];
            return (
              <tr key={p.id} className={s ? "board-row" : undefined} onClick={s ? () => onPick(p) : undefined}>
                <td>
                  {s ? (
                    <button type="button" className="link-btn" onClick={(e) => (e.stopPropagation(), onPick(p))}>
                      {p.title}
                    </button>
                  ) : (
                    <span className="sub">{p.title}</span>
                  )}
                  {p.extra && <span className="xsmall sub"> · {p.extra}</span>}
                </td>
                <td className="mono rank-col">{s?.submitters ?? 0}</td>
                <td className="mono rank-col">{pct(s?.rate)}</td>
                <td className="mono rank-col">{s?.attempts ? s.attempts.toFixed(1) : "—"}</td>
                <td className="mono rank-col">{s?.stuck.length ? <strong>{s.stuck.length}</strong> : s ? 0 : "—"}</td>
                <td className="small">{s?.fails[0] ? `${failText(s.fails[0])}（${s.fails[0].users} 人）` : <span className="sub">—</span>}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

function DetailDialog({ title, stats, onClose }: { title: string; stats: Stats | undefined; onClose: () => void }) {
  if (!stats) return null;
  const verdicts = Object.entries(stats.verdicts).sort((a, b) => b[1] - a[1]) as [Verdict, number][];
  return (
    <Dialog title={title} sub={`${stats.submitters} 人提交 ${stats.submissions} 次 · ${stats.solved} 人通过（${pct(stats.rate)}）${stats.attempts ? ` · 平均 ${stats.attempts.toFixed(1)} 次通过` : ""}`} onClose={onClose} wide>
      <div className="stack" style={{ gap: 18 }}>
        <section className="stack" style={{ gap: 8 }}>
          <h3 className="h3">没通过的提交</h3>
          {verdicts.length === 0 ? (
            <p className="small sub">所有提交都通过了。</p>
          ) : (
            <div className="row wrap" style={{ gap: 8 }}>
              {verdicts.map(([v, n]) => (
                <span key={v} className="tag tag-muted">
                  {VERDICT_TEXT[v]} {n} 次
                </span>
              ))}
            </div>
          )}
        </section>
        {stats.fails.length > 0 && (
          <section className="stack" style={{ gap: 8 }}>
            <h3 className="h3">最常见的失败用例</h3>
            <ul className="stack" style={{ gap: 10 }}>
              {stats.fails.map((f) => (
                <li key={f.index} className="stack" style={{ gap: 4 }}>
                  <span className="small">
                    {failText(f)} · {f.count} 次、{f.users} 人
                  </span>
                  {f.input !== undefined ? <pre className="board-input mono xsmall">{f.input || "（空输入）"}</pre> : f.hidden && <span className="xsmall sub">隐藏用例的输入不显示，可在题目的测试数据里查看。</span>}
                </li>
              ))}
            </ul>
          </section>
        )}
        <section className="stack" style={{ gap: 8 }}>
          <h3 className="h3">卡住的同学（{stats.stuck.length} 人）</h3>
          {stats.stuck.length === 0 ? (
            <p className="small sub">提交过的同学都已经通过。</p>
          ) : (
            <p className="small pretty">{stats.stuck.map((p) => `${p.name}（${[p.studentNo, p.className].filter(Boolean).join("，")}）`).join("、")}</p>
          )}
        </section>
      </div>
    </Dialog>
  );
}
