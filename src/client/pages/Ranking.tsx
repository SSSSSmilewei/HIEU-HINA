import { useState } from "react";
import { longDay, useApi } from "../api";
import { ErrorBox, Seg, Skeleton, useTitle } from "../ui";

/**
 * 综合排行（故事 5.2，PRD 第 9 节）：/rank。周榜、学期榜、总榜；三项分数和总分；本人能看自己的得分明细。
 * 名字的显示规则和全站一样：校内成员看真名，校外人员和游客只看到用户名。
 */

type Board = "week" | "semester" | "all";
interface RankRow {
  rank: number;
  name: string;
  cohort: string;
  stage: string;
  h: number;
  p: number;
  r: number;
  total: number;
  me: boolean;
}
interface Mine {
  rank: number | null;
  cohort: string;
  stage: string | null;
  raw: { h: number; p: number; r: number };
  score: { h: number; p: number; r: number };
  total: number;
  weights: { h: number; p: number; r: number } | null;
  items: { part: "h" | "p" | "r"; points: number; label: string; at: number; count: number }[];
}
interface Ranking {
  board: Board;
  from: number;
  cohorts: { id: string; label: string }[];
  rows: RankRow[];
  mine: Mine | null;
}

const PART_TEXT = { h: "作业", p: "试炼", r: "项目" } as const;
/** 时间戳 → 北京时间的日期（YYYY-MM-DD） */
const dayOf = (t: number) => new Date(t + 8 * 3600_000).toISOString().slice(0, 10);
const BOARD_TEXT: Record<Board, string> = { week: "本周", semester: "本学期", all: "全部时间" };

export function RankingPage() {
  useTitle("综合排行");
  const [b, setB] = useState<Board>("semester");
  const [cohort, setCohort] = useState("");
  const { data, error, reload } = useApi<Ranking>(`/api/ranking?board=${b}${cohort ? `&cohort=${encodeURIComponent(cohort)}` : ""}`);
  const [open, setOpen] = useState(false);

  return (
    <div className="page">
      <header className="stack" style={{ gap: 6 }}>
        <h1 className="h1">综合排行</h1>
        <p className="small sub">
          把课程作业、算法试炼和项目三项综合成一个分数。每一项先在同一届里换算到 0 到 100 分（同届中位数记 50 分，做得越多越接近 100），再按年级阶段加权求和：大一上偏重作业，大二起偏重项目。
        </p>
      </header>

      <div className="row wrap" style={{ gap: 12, justifyContent: "space-between" }}>
        <Seg
          label="榜单"
          value={b}
          onChange={setB}
          options={[
            { value: "week" as const, label: "周榜" },
            { value: "semester" as const, label: "学期榜" },
            { value: "all" as const, label: "总榜" },
          ]}
        />
        {data && data.cohorts.length > 1 && (
          <Seg label="年级" value={cohort} onChange={setCohort} options={[{ value: "", label: "全部年级" }, ...data.cohorts.map((c) => ({ value: c.id, label: c.label }))]} />
        )}
      </div>

      {error && <ErrorBox error={error} onRetry={reload} />}
      {!data && !error && <Skeleton h={240} r={22} />}

      {data?.mine && (
        <section className="card stack" style={{ gap: 12 }} aria-labelledby="mine-h">
          <div className="row wrap" style={{ justifyContent: "space-between", gap: 8 }}>
            <h2 id="mine-h" className="h3">
              我的得分 · {BOARD_TEXT[data.board]}
            </h2>
            <span className="small sub">
              {data.mine.rank ? `第 ${data.mine.rank} 名` : "还没有上榜"} · {data.mine.cohort}
              {data.mine.stage ? ` · ${data.mine.stage}` : ""}
            </span>
          </div>
          <div className="rank-parts">
            {(["h", "p", "r"] as const).map((k) => (
              <div key={k} className="rank-part">
                <span className="small sub">{PART_TEXT[k]}</span>
                <span className="rank-num">{data.mine!.score[k]}</span>
                <span className="xsmall sub">
                  原始分 {data.mine!.raw[k]}
                  {data.mine!.weights ? ` · 权重 ${data.mine!.weights[k]}` : ""}
                </span>
              </div>
            ))}
            <div className="rank-part rank-total">
              <span className="small sub">总分</span>
              <span className="rank-num">{data.mine.total}</span>
              <span className="xsmall sub">满分 100</span>
            </div>
          </div>
          {data.mine.items.length > 0 ? (
            <>
              <button type="button" className="btn btn-quiet btn-sm" style={{ alignSelf: "flex-start" }} onClick={() => setOpen(!open)} aria-expanded={open}>
                {open ? "收起得分明细" : `查看得分明细（${data.mine.items.length} 项）`}
              </button>
              {open && (
                <div className="table-box">
                  <table className="table">
                    <thead>
                      <tr>
                        <th scope="col">最近得分</th>
                        <th scope="col">项</th>
                        <th scope="col">内容</th>
                        <th scope="col" style={{ textAlign: "right" }}>
                          原始分
                        </th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.mine.items.map((it, i) => (
                        <tr key={i}>
                          <td className="small">{longDay(dayOf(it.at), false)}</td>
                          <td className="small">{PART_TEXT[it.part]}</td>
                          <td>
                            {it.label}
                            {it.part === "h" && it.count > 1 && <span className="xsmall sub">（通过 {it.count} 题）</span>}
                          </td>
                          <td className="mono" style={{ textAlign: "right" }}>
                            {it.points}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </>
          ) : (
            <p className="small sub">这段时间还没有得分。在作业台提交作业、在算法试炼中通过题目，或者让管理员登记项目里程碑，都会计入排行。</p>
          )}
        </section>
      )}

      {data && (
        <section className="card" style={{ padding: 0 }} aria-label="排行榜">
          {data.rows.length === 0 ? (
            <p className="small sub" style={{ padding: 20 }}>
              {BOARD_TEXT[data.board]}还没有人得分。
            </p>
          ) : (
            <div className="table-box" style={{ border: 0 }}>
              <table className="table">
                <thead>
                  <tr>
                    <th scope="col" style={{ width: 56 }}>
                      名次
                    </th>
                    <th scope="col">成员</th>
                    <th scope="col">年级</th>
                    <th scope="col" className="rank-col">
                      作业
                    </th>
                    <th scope="col" className="rank-col">
                      试炼
                    </th>
                    <th scope="col" className="rank-col">
                      项目
                    </th>
                    <th scope="col" className="rank-col">
                      总分
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {data.rows.map((r, i) => (
                    <tr key={i} className={r.me ? "rank-me" : undefined}>
                      <td className="mono">{r.rank}</td>
                      <td>{r.name}</td>
                      <td className="small sub">{r.cohort}</td>
                      <td className="mono rank-col">{r.h}</td>
                      <td className="mono rank-col">{r.p}</td>
                      <td className="mono rank-col">{r.r}</td>
                      <td className="mono rank-col">
                        <strong>{r.total}</strong>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}
      <p className="xsmall sub">
        计分方法：课程作业按通过的题目计分（实验 1 分、讨论课 0.5 分、作业 2 分，按通过比例；项目每关 3 分；测验按得分率，满分 10 分），作业和项目再按 AI 评判等级乘 1.1、1.0 或 0.9；算法试炼每道题第一次通过按难度计 1、2、4、8 分；项目分来自管理员登记的里程碑。系数由管理员在后台调整。
      </p>
    </div>
  );
}
