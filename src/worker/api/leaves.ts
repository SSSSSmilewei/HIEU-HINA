import { z } from "zod";
import { cnDate } from "../../shared/heatmap";
import { LEAVE_REASON_MAX, SIGNED_TODAY, type LeaveSpan, type LeaveStatus, canCancel, checkLeaveRange, eveningDaysIn } from "../../shared/leave";
import { loadRule } from "../attendance";
import { MAX_PHOTO_BYTES, decodeBase64, putFile, sniffImage } from "../files";
import { HttpError, type Router, json } from "../http";
import { adminLink, enqueue, flush } from "../notify";
import { DAY_RE, requireAdmin, requireCampus } from "./common";

/**
 * 晚自习请假（故事 6.1，PRD 第 0 节第 4 条）：同学申请、管理者审批，签到表显示「已请假」。
 * 只给校内账号（校外账号不签到）。App 端以后再做，接口已经能用。
 */

interface LeaveRow {
  id: string;
  user_id: string;
  from_day: string;
  to_day: string;
  reason: string;
  photo: string | null;
  status: LeaveStatus;
  reply: string;
  reviewed_at: number | null;
  created_at: number;
}

const Day = z.string().regex(DAY_RE, "日期格式不对");

function view(r: LeaveRow, today: string, eveningDays: number[]) {
  return {
    id: r.id,
    from: r.from_day,
    to: r.to_day,
    evenings: eveningDaysIn(r.from_day, r.to_day, eveningDays).length,
    reason: r.reason,
    photo: r.photo,
    status: r.status,
    reply: r.reply,
    reviewedAt: r.reviewed_at,
    createdAt: r.created_at,
    canCancel: canCancel({ status: r.status, from: r.from_day }, today),
  };
}

/** 某段日期里已批准的请假，签到表用 */
export async function approvedLeaves(db: D1Database, from: string, to: string): Promise<LeaveSpan[]> {
  const rows = await db
    .prepare(
      `SELECT u.student_no, l.from_day, l.to_day FROM leaves l JOIN users u ON u.id = l.user_id
       WHERE l.status = 'approved' AND l.from_day <= ? AND l.to_day >= ?`,
    )
    .bind(to, from)
    .all<{ student_no: string; from_day: string; to_day: string }>();
  return rows.results.map((r) => ({ studentNo: r.student_no, from: r.from_day, to: r.to_day }));
}

/** 这天的晚自习签到过没有（签退了也算） */
async function signedIn(db: D1Database, uid: string, day: string): Promise<boolean> {
  return !!(await db.prepare("SELECT 1 AS x FROM attendance WHERE user_id = ? AND kind = 'evening' AND day = ? LIMIT 1").bind(uid, day).first());
}

export function leaveRoutes(api: Router) {
  /** 我的请假：最近 30 条 */
  api.get("/api/leaves", async (c) => {
    const uid = requireCampus(c);
    const rule = await loadRule(c.env.DB);
    const today = cnDate(Date.now());
    const rows = await c.env.DB.prepare("SELECT * FROM leaves WHERE user_id = ? ORDER BY from_day DESC, created_at DESC LIMIT 30").bind(uid).all<LeaveRow>();
    return json({ today, eveningDays: rule.days, signedToday: await signedIn(c.env.DB, uid, today), leaves: rows.results.map((r) => view(r, today, rule.days)) });
  });

  api.post("/api/leaves", async (c) => {
    const uid = requireCampus(c);
    const b = z
      .object({
        from: Day,
        to: Day,
        reason: z.string().trim().min(2, "请写明请假原因").max(LEAVE_REASON_MAX, `请假原因最多 ${LEAVE_REASON_MAX} 字`),
        photo: z.string().min(100).max(1_000_000).optional(),
      })
      .parse(await c.body());
    const rule = await loadRule(c.env.DB);
    const today = cnDate(Date.now());
    const bad = checkLeaveRange(b.from, b.to, today, rule.days);
    if (bad) throw new HttpError(400, bad);
    if (b.from === today && (await signedIn(c.env.DB, uid, today))) throw new HttpError(409, SIGNED_TODAY);
    const clash = await c.env.DB.prepare("SELECT from_day, to_day FROM leaves WHERE user_id = ? AND status IN ('pending', 'approved') AND from_day <= ? AND to_day >= ? LIMIT 1")
      .bind(uid, b.to, b.from)
      .first<{ from_day: string; to_day: string }>();
    if (clash) throw new HttpError(409, `这段时间和已有的请假（${clash.from_day} 至 ${clash.to_day}）重叠了。要改日期，请先撤回原来的申请`);
    let photo: string | null = null;
    if (b.photo) {
      let bytes: Uint8Array;
      try {
        bytes = decodeBase64(b.photo);
      } catch {
        throw new HttpError(400, "图片格式不对，请重新选择");
      }
      if (bytes.length > MAX_PHOTO_BYTES) throw new HttpError(413, "图片太大了，请换一张较小的图片");
      const mime = sniffImage(bytes);
      if (!mime) throw new HttpError(400, "只能上传 JPEG、PNG 或 WebP 图片");
      photo = await putFile(c.env, { prefix: "leave", ownerId: uid, mime, bytes });
    }
    const id = crypto.randomUUID();
    const now = Date.now();
    // 上面查过一次重叠是为了给出具体日期；这里在同一条语句里再判一次，双击或弱网重试也只会有一条
    const ins = await c.env.DB.prepare(
      `INSERT INTO leaves (id, user_id, from_day, to_day, reason, photo, status, created_at)
       SELECT ?, ?, ?, ?, ?, ?, 'pending', ?
       WHERE NOT EXISTS (SELECT 1 FROM leaves WHERE user_id = ? AND status IN ('pending', 'approved') AND from_day <= ? AND to_day >= ?)`,
    )
      .bind(id, uid, b.from, b.to, b.reason, photo, now, uid, b.to, b.from)
      .run();
    if (!ins.meta.changes) throw new HttpError(409, "这段时间已经提交过请假了，请刷新页面查看");
    const who = await c.env.DB.prepare("SELECT name, class_name FROM users WHERE id = ?").bind(uid).first<{ name: string; class_name: string | null }>();
    await enqueue(c.env, {
      kind: "leave",
      title: `新的请假：${who?.name ?? ""}${who?.class_name ? ` · ${who.class_name}` : ""}`,
      body: `${b.from === b.to ? b.from : `${b.from} 至 ${b.to}`}：${b.reason.slice(0, 50)}`,
      link: adminLink(c.env, "/admin/leaves"),
    });
    await flush(c.env, { force: false }).catch(() => {});
    return json({ ok: true, id });
  });

  /** 本人撤回：待审批的随时能撤，已批准的只要还没开始就能撤 */
  api.post("/api/leaves/:id/cancel", async (c) => {
    const uid = requireCampus(c);
    const row = await c.env.DB.prepare("SELECT * FROM leaves WHERE id = ? AND user_id = ?").bind(c.params.id, uid).first<LeaveRow>();
    if (!row) throw new HttpError(404, "找不到这条请假");
    if (!canCancel({ status: row.status, from: row.from_day }, cnDate(Date.now()))) throw new HttpError(409, row.status === "approved" ? "请假已经开始，不能撤回了" : "这条请假已经处理过了");
    // 只在状态没变时才撤回：管理者可能刚好在审批
    const done = await c.env.DB.prepare("UPDATE leaves SET status = 'cancelled' WHERE id = ? AND status = ?").bind(row.id, row.status).run();
    if (!done.meta.changes) throw new HttpError(409, "这条请假刚刚被处理过，请刷新页面查看");
    return json({ ok: true });
  });

  /* ---------- 管理员 ---------- */

  api.get("/api/admin/leaves/count", async (c) => {
    requireAdmin(c);
    const r = await c.env.DB.prepare("SELECT COUNT(*) AS n FROM leaves WHERE status = 'pending'").first<{ n: number }>();
    return json({ pending: r?.n ?? 0 });
  });

  /** status=pending（默认）只看待审批；status=all 看全部（最近 200 条） */
  api.get("/api/admin/leaves", async (c) => {
    requireAdmin(c);
    const all = c.url.searchParams.get("status") === "all";
    const rule = await loadRule(c.env.DB);
    const today = cnDate(Date.now());
    const rows = await c.env.DB.prepare(
      `SELECT l.*, u.name, u.student_no, u.class_name, r.name AS reviewer,
         (SELECT group_concat(DISTINCT a.day) FROM attendance a WHERE a.user_id = l.user_id AND a.kind = 'evening' AND a.day BETWEEN l.from_day AND l.to_day) AS attended
       FROM leaves l
       JOIN users u ON u.id = l.user_id LEFT JOIN users r ON r.id = l.reviewed_by
       ${all ? "WHERE l.status != 'cancelled'" : "WHERE l.status = 'pending'"}
       ORDER BY ${all ? "l.created_at DESC" : "l.from_day, l.created_at"} LIMIT 200`,
    ).all<LeaveRow & { name: string; student_no: string; class_name: string | null; reviewer: string | null; attended: string | null }>();
    return json({
      today,
      leaves: rows.results.map((r) => ({ ...view(r, today, rule.days), name: r.name, studentNo: r.student_no, className: r.class_name ?? "", reviewer: r.reviewer, attended: r.attended ? r.attended.split(",").sort() : [] })),
    });
  });

  /** 审批：同意或驳回，驳回要写说明。已处理的可以改判（比如批错了） */
  api.post("/api/admin/leaves/:id/review", async (c) => {
    const { userId } = requireAdmin(c);
    const b = z.object({ approve: z.boolean(), reply: z.string().trim().max(200, "说明最多 200 字").default("") }).parse(await c.body());
    if (!b.approve && !b.reply) throw new HttpError(400, "驳回时请写明原因，同学能看到");
    const row = await c.env.DB.prepare("SELECT * FROM leaves WHERE id = ?").bind(c.params.id).first<LeaveRow>();
    if (!row) throw new HttpError(404, "找不到这条请假");
    if (row.status === "cancelled") throw new HttpError(409, "同学已经撤回了这条请假");
    // 驳回过的改判为同意时，同学可能已经另交了一条重叠的
    if (b.approve && row.status === "rejected") {
      const clash = await c.env.DB.prepare("SELECT from_day, to_day FROM leaves WHERE user_id = ? AND id != ? AND status IN ('pending', 'approved') AND from_day <= ? AND to_day >= ? LIMIT 1")
        .bind(row.user_id, row.id, row.to_day, row.from_day)
        .first<{ from_day: string; to_day: string }>();
      if (clash) throw new HttpError(409, `这位同学另有一条重叠的请假（${clash.from_day} 至 ${clash.to_day}），请处理那一条`);
    }
    const done = await c.env.DB.prepare("UPDATE leaves SET status = ?, reply = ?, reviewed_by = ?, reviewed_at = ? WHERE id = ? AND status = ?")
      .bind(b.approve ? "approved" : "rejected", b.reply, userId, Date.now(), row.id, row.status)
      .run();
    if (!done.meta.changes) throw new HttpError(409, "这条请假的状态刚刚变了，请刷新后再审批");
    return json({ ok: true });
  });
}
