import { useState } from "react";
import { LEAVE_STATUS_TEXT } from "../../../shared/leave";
import { api, invalidate, longDay, relativeTime, useApi } from "../../api";
import { type Leave, LEAVE_TAG, leaveRange } from "../../components/Leave";
import { Dialog, Empty, ErrorBox, Seg, Skeleton, useTitle, useToast } from "../../ui";
import { Head } from "./Head";

/** 后台「请假审批」（故事 6.1）：/admin/leaves。默认只看待审批的，也能看全部、改判。 */

interface AdminLeave extends Leave {
  name: string;
  studentNo: string;
  className: string;
  reviewer: string | null;
  /** 请假范围里已经签到的日子 */
  attended?: string[];
}

export function AdminLeavesPage() {
  useTitle("请假审批");
  const [tab, setTab] = useState<"pending" | "all">("pending");
  const { data, error, reload } = useApi<{ today: string; leaves: AdminLeave[] }>(`/api/admin/leaves?status=${tab}`);
  const [photo, setPhoto] = useState<string | null>(null);
  const [reject, setReject] = useState<AdminLeave | null>(null);
  const toast = useToast();

  const review = async (l: AdminLeave, approve: boolean, reply = "") => {
    try {
      await api(`/api/admin/leaves/${l.id}/review`, { body: { approve, reply } });
      toast(approve ? `已批准 ${l.name} 的请假` : `已驳回 ${l.name} 的请假`);
      invalidate("/api/admin/leaves");
      void reload();
      return true;
    } catch (e) {
      toast((e as Error).message, "error");
      return false;
    }
  };

  return (
    <div className="page">
      <Head eyebrow="晚自习" title="请假审批" />
      <p className="small sub">同学在「签到」页申请请假。批准后，签到表和未签到名单里这几天会显示「已请假」，不算缺勤；驳回时要写明原因，同学能看到。</p>
      <Seg
        label="范围"
        value={tab}
        onChange={setTab}
        options={[
          { value: "pending" as const, label: "待审批" },
          { value: "all" as const, label: "全部" },
        ]}
      />
      {error && !data && <ErrorBox error={error} onRetry={reload} />}
      {!data && !error && <Skeleton h={200} r={22} />}
      {data && data.leaves.length === 0 && (
        <div className="card">
          <Empty title={tab === "pending" ? "没有待审批的请假" : "还没有请假记录"} />
        </div>
      )}
      {data && data.leaves.length > 0 && (
        <ul className="stack" style={{ gap: 12 }}>
          {data.leaves.map((l) => (
            <li key={l.id} className="card stack" style={{ gap: 8 }}>
              <div className="row wrap" style={{ justifyContent: "space-between", gap: 8 }}>
                <span className="stack" style={{ gap: 2 }}>
                  <strong>
                    {l.name} <span className="small sub">{[l.studentNo, l.className].filter(Boolean).join(" · ")}</span>
                  </strong>
                  <span className="small">
                    {leaveRange(l.from, l.to)} · {l.evenings} 次晚自习
                  </span>
                </span>
                <span className={`tag ${LEAVE_TAG[l.status]}`}>{LEAVE_STATUS_TEXT[l.status]}</span>
              </div>
              <p className="pretty">{l.reason}</p>
              {!!l.attended?.length && (
                <p className="small" style={{ background: "var(--tint)", color: "var(--ink)", borderRadius: 12, padding: "8px 12px" }}>
                  注意：这位同学 {l.attended.map((d) => longDay(d)).join("、")}已经签到。批准后，这些天仍按「已签到」统计。
                </p>
              )}
              {l.photo && (
                <button type="button" className="photo-thumb" aria-label="查看证明材料" onClick={() => setPhoto(l.photo)}>
                  <img src={`/api/files/${l.photo}`} alt="" loading="lazy" />
                </button>
              )}
              <span className="xsmall sub">
                {relativeTime(l.createdAt)}提交
                {l.reviewer && l.reviewedAt ? ` · ${l.reviewer} ${relativeTime(l.reviewedAt)}处理` : ""}
                {l.reply ? ` · 说明：${l.reply}` : ""}
              </span>
              <div className="row wrap" style={{ gap: 8 }}>
                {l.status !== "approved" && (
                  <button type="button" className="btn btn-primary btn-sm" onClick={() => void review(l, true)}>
                    批准
                  </button>
                )}
                {l.status !== "rejected" && (
                  <button type="button" className="btn btn-ghost btn-sm" onClick={() => setReject(l)}>
                    驳回
                  </button>
                )}
              </div>
            </li>
          ))}
        </ul>
      )}
      {photo && (
        <Dialog title="证明材料" onClose={() => setPhoto(null)} wide>
          <img src={`/api/files/${photo}`} alt="证明材料" style={{ width: "100%", borderRadius: 16, background: "var(--well)" }} />
        </Dialog>
      )}
      {reject && <RejectDialog leave={reject} onClose={() => setReject(null)} onSubmit={(reply) => review(reject, false, reply)} />}
    </div>
  );
}

function RejectDialog({ leave, onClose, onSubmit }: { leave: AdminLeave; onClose: () => void; onSubmit: (reply: string) => Promise<boolean> }) {
  const [reply, setReply] = useState("");
  const [busy, setBusy] = useState(false);
  return (
    <Dialog title={`驳回 ${leave.name} 的请假`} sub={leaveRange(leave.from, leave.to)} onClose={onClose}>
      <form
        className="stack"
        style={{ gap: 14 }}
        onSubmit={async (e) => {
          e.preventDefault();
          if (!reply.trim()) return;
          setBusy(true);
          if (await onSubmit(reply.trim())) onClose();
          else setBusy(false);
        }}
      >
        <label className="field">
          驳回原因（同学能看到）
          <textarea className="input" rows={3} maxLength={200} value={reply} onChange={(e) => setReply(e.target.value)} placeholder="例如：请补充证明材料后重新申请" required />
        </label>
        <div className="row" style={{ justifyContent: "flex-end", gap: 8 }}>
          <button type="button" className="btn btn-ghost" onClick={onClose}>
            取消
          </button>
          <button type="submit" className="btn btn-danger" disabled={busy || !reply.trim()}>
            驳回
          </button>
        </div>
      </form>
    </Dialog>
  );
}
