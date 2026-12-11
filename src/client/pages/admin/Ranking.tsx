import { useState } from "react";
import { api, invalidate, useApi } from "../../api";
import type { AdminMember } from "../../types";
import { ErrorBox, Skeleton, Spinner, useConfirm, useTitle, useToast } from "../../ui";
import { DEFAULT_RANKING, MILESTONE_TEXT, type MilestoneKind, type RankingConfig, STAGE_TEXT, type Stage } from "../../../shared/ranking";
import { Head } from "./Head";

/**
 * 后台「排行与项目」（故事 5.2）：登记项目里程碑（排行的项目分全靠这里），调整排行的各项系数。
 */

interface Milestone {
  id: string;
  userId: string;
  member: string;
  kind: MilestoneKind;
  kindText: string;
  points: number;
  note: string;
  createdAt: number;
}

export function AdminRankingPage() {
  useTitle("排行与项目");
  return (
    <div className="page">
      <Head eyebrow="综合排行" title="排行与项目" />
      <MilestoneSection />
      <ConfigSection />
    </div>
  );
}

function MilestoneSection() {
  const toast = useToast();
  const confirm = useConfirm();
  const members = useApi<AdminMember[]>("/api/admin/members");
  const list = useApi<{ milestones: Milestone[] }>("/api/admin/milestones");
  const [userId, setUserId] = useState("");
  const [kind, setKind] = useState<MilestoneKind>("start");
  const [points, setPoints] = useState("10");
  const [note, setNote] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const active = (members.data ?? []).filter((m) => m.status === "active");

  const add = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await api("/api/admin/milestones", { body: { userId, kind, note: note.trim(), ...(kind === "hackathon" ? { points: Number(points) } : {}) } });
      setNote("");
      toast("已登记");
      await list.reload();
      invalidate("/api/ranking");
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  };
  const remove = async (m: Milestone) => {
    if (!(await confirm({ title: "删除这条里程碑？", body: `${m.member} · ${m.kindText}${m.note ? `：${m.note}` : ""}。删除后排行里的项目分会相应减少。`, ok: "删除", danger: true }))) return;
    try {
      await api(`/api/admin/milestones/${m.id}`, { method: "DELETE" });
      await list.reload();
      invalidate("/api/ranking");
    } catch (err) {
      toast((err as Error).message, "error");
    }
  };

  return (
    <section className="card stack" style={{ gap: 14 }} aria-labelledby="ms-h">
      <div className="stack" style={{ gap: 4 }}>
        <h2 id="ms-h" className="h3">
          项目里程碑
        </h2>
        <p className="small sub">排行里的项目分来自这里。请在确认之后登记：立项要有 README 和计划，能运行的版本要能现场演示，公开展示指在海纳百川等场合讲过。黑客松获奖按名次填 5 到 15 分。</p>
      </div>
      <form className="form" onSubmit={(e) => void add(e)}>
        <div className="grid-2">
          <label className="field">
            成员
            <select className="input" value={userId} onChange={(e) => setUserId(e.target.value)}>
              <option value="">请选择</option>
              {active.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name}（{m.kind === "external" ? m.username : m.studentNo}）
                </option>
              ))}
            </select>
          </label>
          <label className="field">
            里程碑
            <select className="input" value={kind} onChange={(e) => setKind(e.target.value as MilestoneKind)}>
              {(Object.keys(MILESTONE_TEXT) as MilestoneKind[]).map((k) => (
                <option key={k} value={k}>
                  {MILESTONE_TEXT[k]}
                </option>
              ))}
            </select>
          </label>
        </div>
        <div className="grid-2">
          <label className="field">
            说明（选填）
            <input className="input" value={note} onChange={(e) => setNote(e.target.value)} maxLength={100} placeholder="例如：项目名称、比赛名称和名次" />
          </label>
          {kind === "hackathon" && (
            <label className="field">
              分数（5 到 15）
              <input className="input" type="number" min={5} max={15} value={points} onChange={(e) => setPoints(e.target.value)} />
            </label>
          )}
        </div>
        {error && (
          <span className="error-text small" role="alert">
            {error}
          </span>
        )}
        <div>
          <button className="btn btn-primary" type="submit" disabled={busy || !userId}>
            {busy ? <Spinner /> : "登记"}
          </button>
        </div>
      </form>
      {list.error && <ErrorBox error={list.error} onRetry={list.reload} />}
      {!list.data && !list.error && <Skeleton h={120} r={16} />}
      {list.data && list.data.milestones.length > 0 && (
        <div className="table-box">
          <table className="table">
            <thead>
              <tr>
                <th scope="col">成员</th>
                <th scope="col">里程碑</th>
                <th scope="col">说明</th>
                <th scope="col" style={{ textAlign: "right" }}>
                  分数
                </th>
                <th scope="col">登记时间</th>
                <th scope="col" />
              </tr>
            </thead>
            <tbody>
              {list.data.milestones.map((m) => (
                <tr key={m.id}>
                  <td>{m.member}</td>
                  <td>{m.kindText}</td>
                  <td className="small">{m.note}</td>
                  <td className="mono" style={{ textAlign: "right" }}>
                    {m.points}
                  </td>
                  <td className="small sub">{new Date(m.createdAt).toLocaleDateString("zh-CN")}</td>
                  <td>
                    <button type="button" className="btn btn-quiet btn-sm" onClick={() => void remove(m)}>
                      删除
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}

type Group = "homework" | "grade" | "practice" | "project";
const FIELDS: { group: Group; key: string; label: string }[] = [
  { group: "homework", key: "lab", label: "实验（每份满分）" },
  { group: "homework", key: "disc", label: "讨论课（每份满分）" },
  { group: "homework", key: "hw", label: "作业（每份满分）" },
  { group: "homework", key: "projectLevel", label: "课程项目（每关）" },
  { group: "homework", key: "exam", label: "测验（得分率 × 这个数）" },
  { group: "grade", key: "a", label: "AI 评分 ≥ 这个数为 A" },
  { group: "grade", key: "b", label: "AI 评分 ≥ 这个数为 B" },
  { group: "grade", key: "multA", label: "A 的倍数" },
  { group: "grade", key: "multB", label: "B 的倍数" },
  { group: "grade", key: "multC", label: "C 的倍数" },
  { group: "practice", key: "intro", label: "试炼：入门" },
  { group: "practice", key: "easy", label: "试炼：简单" },
  { group: "practice", key: "medium", label: "试炼：中等" },
  { group: "practice", key: "hard", label: "试炼：困难" },
  { group: "project", key: "start", label: "项目：立项" },
  { group: "project", key: "running", label: "项目：能运行的版本" },
  { group: "project", key: "showcase", label: "项目：公开展示" },
];

function ConfigSection() {
  const { data, error, reload } = useApi<RankingConfig>("/api/admin/ranking/config");
  if (error) return <ErrorBox error={error} onRetry={reload} />;
  if (!data) return <Skeleton h={300} r={22} />;
  return <ConfigForm key={JSON.stringify(data)} initial={data} onSaved={() => void reload()} />;
}

function ConfigForm({ initial, onSaved }: { initial: RankingConfig; onSaved: () => void }) {
  const toast = useToast();
  const [cfg, setCfg] = useState<RankingConfig>(initial);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const setW = (s: Stage, k: "h" | "p" | "r", v: string) => setCfg({ ...cfg, weights: { ...cfg.weights, [s]: { ...cfg.weights[s], [k]: Number(v) } } });
  const setF = (g: Group, k: string, v: string) => setCfg({ ...cfg, [g]: { ...cfg[g], [k]: Number(v) } });
  const save = async (next: RankingConfig) => {
    setBusy(true);
    setError(null);
    try {
      await api("/api/admin/ranking/config", { method: "PUT", body: next });
      toast("排行系数已保存");
      invalidate("/api/ranking");
      onSaved();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  };
  return (
    <section className="card stack" style={{ gap: 14 }} aria-labelledby="cfg-h">
      <div className="stack" style={{ gap: 4 }}>
        <h2 id="cfg-h" className="h3">
          排行系数
        </h2>
        <p className="small sub">每一项先在同一届里换算到 0 到 100 分（同届中位数记 50 分），再按年级阶段加权。每个阶段三项的权重加起来要等于 1。</p>
      </div>
      <div className="table-box">
        <table className="table">
          <thead>
            <tr>
              <th scope="col">阶段</th>
              <th scope="col">作业</th>
              <th scope="col">试炼</th>
              <th scope="col">项目</th>
            </tr>
          </thead>
          <tbody>
            {(Object.keys(STAGE_TEXT) as Stage[]).map((s) => (
              <tr key={s}>
                <td>{STAGE_TEXT[s]}</td>
                {(["h", "p", "r"] as const).map((k) => (
                  <td key={k}>
                    <input className="input mono" style={{ maxWidth: 90 }} type="number" step={0.05} min={0} max={1} value={cfg.weights[s][k]} onChange={(e) => setW(s, k, e.target.value)} aria-label={`${STAGE_TEXT[s]} ${k}`} />
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="grid-2">
        {FIELDS.map((f) => (
          <label key={`${f.group}.${f.key}`} className="field">
            {f.label}
            <input className="input mono" type="number" step="any" min={0} value={(cfg[f.group] as Record<string, number>)[f.key]} onChange={(e) => setF(f.group, f.key, e.target.value)} />
          </label>
        ))}
      </div>
      {error && (
        <span className="error-text small" role="alert">
          {error}
        </span>
      )}
      <div className="row wrap" style={{ gap: 8 }}>
        <button className="btn btn-primary" type="button" disabled={busy} onClick={() => void save(cfg)}>
          {busy ? <Spinner /> : "保存"}
        </button>
        <button className="btn btn-quiet" type="button" disabled={busy} onClick={() => (setCfg(DEFAULT_RANKING), void save(DEFAULT_RANKING))}>
          恢复默认值
        </button>
      </div>
    </section>
  );
}
