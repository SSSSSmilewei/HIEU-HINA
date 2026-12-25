import { useState } from "react";
import { addDays } from "../../shared/heatmap";
import { LEAVE_AHEAD_DAYS, LEAVE_REASON_MAX, LEAVE_STATUS_TEXT, SIGNED_TODAY, type LeaveStatus, checkLeaveRange } from "../../shared/leave";
import { api, invalidate, longDay, useApi } from "../api";
import { Icon } from "../icons";
import { Dialog, Empty, Skeleton, useConfirm, useDialogClose, useToast } from "../ui";
import { compressImage } from "./NoticeBody";

/** 晚自习请假（故事 6.1）：签到页右侧的「请假」卡片和申请弹窗。 */

export interface Leave {
  id: string;
  from: string;
  to: string;
  evenings: number;
  reason: string;
  photo: string | null;
  status: LeaveStatus;
  reply: string;
  reviewedAt: number | null;
  createdAt: number;
  canCancel: boolean;
}

export const LEAVE_TAG: Record<LeaveStatus, string> = { pending: "tag-accent", approved: "tag-ok", rejected: "tag-bad", cancelled: "tag-muted" };

/** 「12 月 1 日（周二）」或「12 月 1 日（周二）至 12 月 3 日（周四）」 */
export function leaveRange(from: string, to: string): string {
  return from === to ? longDay(from) : `${longDay(from)} 至 ${longDay(to)}`;
}

export function LeaveCard() {
  const { data, reload } = useApi<{ today: string; eveningDays: number[]; signedToday?: boolean; leaves: Leave[] }>("/api/leaves");
  const [open, setOpen] = useState(false);
  const toast = useToast();
  const confirm = useConfirm();
  const today = data?.today;
  const tonight = !!today && !!data?.leaves.some((l) => l.status === "approved" && l.from <= today && today <= l.to);

  const cancel = async (l: Leave) => {
    if (!(await confirm({ title: "撤回这条请假？", body: `${leaveRange(l.from, l.to)}。撤回后这几天的晚自习要照常签到。`, ok: "撤回", danger: true }))) return;
    try {
      await api(`/api/leaves/${l.id}/cancel`, { method: "POST" });
      toast("请假已撤回");
      void reload();
    } catch (e) {
      toast((e as Error).message, "error");
    }
  };

  return (
    <section className="card stack" aria-labelledby="leave-h" style={{ gap: 10 }}>
      <div className="section-head">
        <h2 id="leave-h" className="h3">
          请假
        </h2>
        <button type="button" className="btn btn-ghost btn-sm" onClick={() => setOpen(true)} disabled={!data}>
          <Icon name="plus" size={16} />
          申请请假
        </button>
      </div>
      {tonight && <p className="small" style={{ background: "var(--ok-bg)", color: "var(--ok-ink)", borderRadius: 12, padding: "8px 12px" }}>今天的晚自习你已请假，签到表上会显示「已请假」。</p>}
      {!data ? (
        <Skeleton h={80} />
      ) : data.leaves.length === 0 ? (
        <Empty title="还没有请假记录">晚自习来不了时，请提前在这里申请，管理员批准后签到表上会显示「已请假」，不算缺勤。</Empty>
      ) : (
        <ul>
          {data.leaves.slice(0, 6).map((l) => (
            <li key={l.id} className="list-row" style={{ alignItems: "flex-start" }}>
              <span className="grow stack" style={{ gap: 2, minWidth: 0 }}>
                <span style={{ fontSize: "var(--fs-sm)", lineHeight: "22px", fontWeight: 600 }}>{leaveRange(l.from, l.to)}</span>
                <span className="xsmall sub pretty">
                  {l.evenings} 次晚自习 · {l.reason}
                </span>
                {l.reply && <span className="xsmall pretty">管理员说明：{l.reply}</span>}
                {l.canCancel && (
                  <button type="button" className="btn btn-quiet btn-sm" style={{ alignSelf: "flex-start", marginTop: 2 }} onClick={() => void cancel(l)}>
                    撤回
                  </button>
                )}
              </span>
              <span className={`tag ${LEAVE_TAG[l.status]}`}>{LEAVE_STATUS_TEXT[l.status]}</span>
            </li>
          ))}
        </ul>
      )}
      {open && data && (
        <Dialog title="申请晚自习请假" sub="管理员批准后，签到表上这几天会显示「已请假」，不算缺勤。" onClose={() => setOpen(false)}>
          <LeaveForm
            today={data.today}
            signedToday={!!data.signedToday}
            eveningDays={data.eveningDays}
            onDone={() => {
              toast("请假申请已提交，等待管理员审批");
              invalidate("/api/leaves");
              void reload();
            }}
          />
        </Dialog>
      )}
    </section>
  );
}

function LeaveForm({ today, signedToday, eveningDays, onDone }: { today: string; signedToday: boolean; eveningDays: number[]; onDone: () => void }) {
  const close = useDialogClose();
  // 今天已经签到的，从明天开始选
  const first = signedToday ? addDays(today, 1) : today;
  const [from, setFrom] = useState(first);
  const [to, setTo] = useState(first);
  const [reason, setReason] = useState("");
  const [photo, setPhoto] = useState<string | null>(null);
  const [photoName, setPhotoName] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const rangeErr = !from || !to ? "请选择日期" : signedToday && from === today ? SIGNED_TODAY : checkLeaveRange(from, to, today, eveningDays);

  const pick = async (f: File | undefined) => {
    if (!f) return;
    try {
      setPhoto(await compressImage(f));
      setPhotoName(f.name);
    } catch {
      setErr("无法读取这张图片，请换一张");
    }
  };

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (rangeErr) return setErr(rangeErr);
    if (reason.trim().length < 2) return setErr("请写明请假原因");
    setBusy(true);
    setErr(null);
    try {
      await api("/api/leaves", { body: { from, to, reason: reason.trim(), ...(photo ? { photo } : {}) } });
      onDone();
      close();
    } catch (e2) {
      setErr((e2 as Error).message);
      setBusy(false);
    }
  };

  return (
    <form className="stack" style={{ gap: 14 }} onSubmit={submit}>
      <div className="row wrap" style={{ gap: 12 }}>
        <label className="field grow">
          开始日期
          <input
            className="input"
            type="date"
            value={from}
            min={first}
            max={addDays(today, LEAVE_AHEAD_DAYS)}
            onChange={(e) => {
              setFrom(e.target.value);
              if (e.target.value > to) setTo(e.target.value);
            }}
            required
          />
        </label>
        <label className="field grow">
          结束日期
          <input className="input" type="date" value={to} min={from} max={addDays(today, LEAVE_AHEAD_DAYS)} onChange={(e) => setTo(e.target.value)} required />
        </label>
      </div>
      <p className="xsmall sub">
        {rangeErr ? `${rangeErr}。` : "这段时间里的每一次晚自习都会算作请假。"}{signedToday && !rangeErr && "你今天已经签到，请假从明天起算。"}请假要在晚自习之前申请，不能为已经过去的日期补请。
      </p>
      <label className="field">
        请假原因
        <textarea className="input" rows={3} maxLength={LEAVE_REASON_MAX} value={reason} onChange={(e) => setReason(e.target.value)} placeholder="例如：身体不适，已去校医院就诊；参加学院组织的比赛" required />
      </label>
      <label className="field">
        <span>
          证明材料 <span className="hint">选填，例如病历或活动通知的照片</span>
        </span>
        <input className="input" type="file" accept="image/jpeg,image/png,image/webp" onChange={(e) => void pick(e.target.files?.[0])} />
        {photo && <span className="xsmall sub">已选择：{photoName}</span>}
      </label>
      {err && (
        <p className="small" role="alert" style={{ color: "var(--bad-ink)" }}>
          {err}
        </p>
      )}
      <div className="row" style={{ justifyContent: "flex-end", gap: 8 }}>
        <button type="button" className="btn btn-ghost" onClick={close}>
          取消
        </button>
        <button type="submit" className="btn btn-primary" disabled={busy}>
          {busy ? "正在提交…" : "提交申请"}
        </button>
      </div>
    </form>
  );
}
