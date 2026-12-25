import { describe, expect, test } from "bun:test";
import { memoryD1 } from "../scripts/local-d1";
import { addDays, cnDate } from "../src/shared/heatmap";
import { canCancel, checkLeaveRange, eveningDaysIn, splitAbsent } from "../src/shared/leave";
import type { Env } from "../src/worker/env";
import worker from "../src/worker/index";

/** 晚自习请假（故事 6.1）：规则、申请、审批、签到表显示「已请假」 */

describe("请假规则", () => {
  const days = [1, 2, 4]; // 周一、二、四
  test("一段日期里的晚自习日", () => {
    // 2026-11-30 是周一
    expect(eveningDaysIn("2026-11-30", "2026-12-06", days)).toEqual(["2026-11-30", "2026-12-01", "2026-12-03"]);
  });
  test("日期范围的检查", () => {
    const today = "2026-11-30";
    expect(checkLeaveRange("2026-12-01", "2026-11-30", today, days)).toContain("不能早于");
    expect(checkLeaveRange("2026-11-26", "2026-11-30", today, days)).toContain("已经过去");
    expect(checkLeaveRange("2026-12-02", "2026-12-02", today, days)).toContain("没有晚自习");
    expect(checkLeaveRange("2026-12-01", "2027-01-15", today, days)).toContain("31 天");
    expect(checkLeaveRange("2027-03-01", "2027-03-02", today, days)).toContain("60 天");
    expect(checkLeaveRange("2026-11-30", "2026-12-01", today, days)).toBeNull();
  });
  test("未签到名单分成缺勤和已请假", () => {
    const missing = [{ studentNo: "1" }, { studentNo: "2" }, { studentNo: "3" }];
    const r = splitAbsent("2026-12-01", missing, [
      { studentNo: "2", from: "2026-11-30", to: "2026-12-01" },
      { studentNo: "3", from: "2026-12-02", to: "2026-12-03" },
    ]);
    expect(r.absent.map((m) => m.studentNo)).toEqual(["1", "3"]);
    expect(r.onLeave.map((m) => m.studentNo)).toEqual(["2"]);
  });
  test("撤回", () => {
    expect(canCancel({ status: "pending", from: "2026-11-01" }, "2026-11-30")).toBe(true);
    expect(canCancel({ status: "approved", from: "2026-12-01" }, "2026-11-30")).toBe(true);
    expect(canCancel({ status: "approved", from: "2026-11-30" }, "2026-11-30")).toBe(false);
    expect(canCancel({ status: "rejected", from: "2026-12-01" }, "2026-11-30")).toBe(false);
  });
});

async function setup() {
  const env = {
    DB: memoryD1(),
    ASSETS: { fetch: async () => new Response("x") },
    SESSION_SECRET: "test-session-secret-0123456789abcdef",
    FIRST_ADMIN_CODE: "first-admin-secret",
  } as unknown as Env;
  const jars = new Map<string, string>();
  const call = async (who: string, method: string, path: string, body?: unknown) => {
    const headers: Record<string, string> = { "content-type": "application/json" };
    if (jars.has(who)) headers.cookie = jars.get(who)!;
    const res = await worker.fetch(new Request(`http://localhost${path}`, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) }), env);
    const set = res.headers.get("set-cookie");
    if (set) jars.set(who, set.split(";")[0]!);
    return { status: res.status, data: (await res.json()) as Record<string, any> };
  };
  await call("boss", "POST", "/api/auth/register", { studentNo: "254030411", name: "会长", className: "计科2501", username: "huizhang", password: "pass-2026-x", confirm: "pass-2026-x", invite: "first-admin-secret" });
  for (const [who, no, name] of [["lin", "250101001", "林同学"], ["chen", "250101002", "陈同学"]] as const) {
    const code = (await call("boss", "POST", "/api/admin/invites", { count: 1, kind: "campus" })).data.codes[0];
    await call(who, "POST", "/api/auth/register", { studentNo: no, name, className: "计科2501", username: who, password: "pass-2026-x", confirm: "pass-2026-x", invite: code });
  }
  // 每天都有晚自习，免得测试结果跟今天是星期几有关
  await call("boss", "PUT", "/api/admin/attendance/settings", { days: "1,2,3,4,5,6,7", window: "19:00-20:40", requireCode: false });
  return { env, call };
}

describe("请假接口", () => {
  test("申请、审批、签到表显示已请假", async () => {
    const { env, call } = await setup();
    const today = cnDate(Date.now());
    const from = today;
    const to = addDays(today, 2);

    expect((await call("guest", "POST", "/api/leaves", { from, to, reason: "感冒发烧" })).status).toBe(401);
    expect((await call("lin", "POST", "/api/leaves", { from, to, reason: "" })).status).toBe(400);
    // 不补假：过去的日期拒绝
    const past = await call("lin", "POST", "/api/leaves", { from: addDays(today, -1), to: today, reason: "昨天发烧" });
    expect(past.status).toBe(400);
    expect(past.data.error).toContain("已经过去");
    const made = await call("lin", "POST", "/api/leaves", { from, to, reason: "感冒发烧，在宿舍休息" });
    expect(made.status).toBe(200);
    // 重叠的再申请一次：拒绝
    expect((await call("lin", "POST", "/api/leaves", { from: to, to: addDays(today, 3), reason: "还没好" })).status).toBe(409);

    const mine = await call("lin", "GET", "/api/leaves");
    expect(mine.data.leaves).toHaveLength(1);
    expect(mine.data.leaves[0]).toMatchObject({ status: "pending", evenings: 3, canCancel: true });

    // 别的同学不能审批，管理员看到待审批数量
    expect((await call("chen", "POST", `/api/admin/leaves/${made.data.id}/review`, { approve: true })).status).toBe(403);
    expect((await call("boss", "GET", "/api/admin/leaves/count")).data.pending).toBe(1);
    const list = await call("boss", "GET", "/api/admin/leaves");
    expect(list.data.leaves[0]).toMatchObject({ name: "林同学", studentNo: "250101001", reason: "感冒发烧，在宿舍休息" });
    // 驳回必须写原因
    expect((await call("boss", "POST", `/api/admin/leaves/${made.data.id}/review`, { approve: false })).status).toBe(400);
    expect((await call("boss", "POST", `/api/admin/leaves/${made.data.id}/review`, { approve: true })).status).toBe(200);
    expect((await call("boss", "GET", "/api/admin/leaves/count")).data.pending).toBe(0);

    // 已经开始的请假不能撤回
    const after = await call("lin", "GET", "/api/leaves");
    expect(after.data.leaves[0]).toMatchObject({ status: "approved", canCancel: false });
    expect((await call("lin", "POST", `/api/leaves/${made.data.id}/cancel`)).status).toBe(409);

    // 签到表：已批准的请假显示「已请假」（过去的请假接口不让交，直接写进库里）
    const lin = await env.DB.prepare("SELECT id FROM users WHERE student_no = '250101001'").first<{ id: string }>();
    await env.DB.prepare("INSERT INTO leaves (id, user_id, from_day, to_day, reason, status, created_at) VALUES ('old', ?, ?, ?, '旧的请假', 'approved', 0)")
      .bind(lin!.id, addDays(today, -3), addDays(today, -1))
      .run();
    // 签到表只把「那天已经注册的人」算进缺勤，测试里的同学是今天注册的，把注册时间调到更早
    await env.DB.prepare("UPDATE users SET created_at = 0").run();
    const report = await call("boss", "GET", `/api/admin/attendance/report?from=${addDays(today, -3)}&to=${addDays(today, -1)}`);
    expect(report.status).toBe(200);
    expect(report.data.absent).toHaveLength(3);
    for (const a of report.data.absent) {
      expect(a.leave).toEqual(["林同学（250101001）"]);
      expect(a.names).toContain("陈同学（250101002）");
      expect(a.names).not.toContain("林同学（250101001）");
    }
    expect(report.data.people.find((p: { studentNo: string }) => p.studentNo === "250101001").leave).toBe(3);
  });

  test("今晚已经签到的不能再请今天的假；先请假后签到的，审批页能看到", async () => {
    const { env, call } = await setup();
    const today = cnDate(Date.now());
    const sign = async (no: string) =>
      env.DB.prepare("INSERT INTO attendance (id, user_id, kind, day, in_at, status) SELECT 'a-' || id, id, 'evening', ?, 0, 'closed' FROM users WHERE student_no = ?").bind(today, no).run();
    await sign("250101001");
    expect((await call("lin", "GET", "/api/leaves")).data.signedToday).toBe(true);
    const bad = await call("lin", "POST", "/api/leaves", { from: today, to: addDays(today, 1), reason: "身体不适" });
    expect(bad.status).toBe(409);
    expect(bad.data.error).toContain("已经签到");
    expect((await call("lin", "POST", "/api/leaves", { from: addDays(today, 1), to: addDays(today, 1), reason: "身体不适" })).status).toBe(200);

    expect((await call("chen", "GET", "/api/leaves")).data.signedToday).toBe(false);
    expect((await call("chen", "POST", "/api/leaves", { from: today, to: today, reason: "身体不适" })).status).toBe(200);
    await sign("250101002");
    const rows = (await call("boss", "GET", "/api/admin/leaves")).data.leaves as { name: string; attended: string[] }[];
    expect(rows.find((l) => l.name === "陈同学")!.attended).toEqual([today]);
    expect(rows.find((l) => l.name === "林同学")!.attended).toEqual([]);
  });

  test("驳回后同学看到说明；待审批的能撤回", async () => {
    const { call } = await setup();
    const today = cnDate(Date.now());
    const a = await call("chen", "POST", "/api/leaves", { from: addDays(today, 2), to: addDays(today, 2), reason: "参加学院比赛" });
    expect((await call("boss", "POST", `/api/admin/leaves/${a.data.id}/review`, { approve: false, reply: "请补充比赛通知" })).status).toBe(200);
    const mine = await call("chen", "GET", "/api/leaves");
    expect(mine.data.leaves[0]).toMatchObject({ status: "rejected", reply: "请补充比赛通知", canCancel: false });

    const b = await call("chen", "POST", "/api/leaves", { from: addDays(today, 2), to: addDays(today, 3), reason: "参加学院比赛，附通知" });
    expect(b.status).toBe(200);
    expect((await call("lin", "POST", `/api/leaves/${b.data.id}/cancel`)).status).toBe(404);
    expect((await call("chen", "POST", `/api/leaves/${b.data.id}/cancel`)).status).toBe(200);
    expect((await call("boss", "POST", `/api/admin/leaves/${b.data.id}/review`, { approve: true })).status).toBe(409);
  });

  test("同时提交两次只留一条；驳回后改判遇到重叠的新申请会提示", async () => {
    const { call } = await setup();
    const day = addDays(cnDate(Date.now()), 7);
    const body = { from: day, to: addDays(day, 6), reason: "回家办事" };
    const both = await Promise.all([call("lin", "POST", "/api/leaves", body), call("lin", "POST", "/api/leaves", body)]);
    expect(both.map((r) => r.status).sort()).toEqual([200, 409]);
    const id = both.find((r) => r.status === 200)!.data.id;
    expect((await call("boss", "POST", `/api/admin/leaves/${id}/review`, { approve: false, reply: "请写清楚原因" })).status).toBe(200);
    expect((await call("lin", "POST", "/api/leaves", { ...body, reason: "回家参加婚礼" })).status).toBe(200);
    const again = await call("boss", "POST", `/api/admin/leaves/${id}/review`, { approve: true });
    expect(again.status).toBe(409);
    expect(again.data.error).toContain("重叠");
  });
});
