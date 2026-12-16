import { describe, expect, test } from "bun:test";
import { memoryD1 } from "../scripts/local-d1";
import { schedule } from "../src/shared/srs";
import type { Env } from "../src/worker/env";
import worker from "../src/worker/index";

function setup() {
  const env = {
    DB: memoryD1(),
    ASSETS: { fetch: async () => new Response("index") },
    SESSION_SECRET: "test-session-secret-0123456789abcdef",
    FIRST_ADMIN_CODE: "first-admin-secret",
  } as unknown as Env;
  const jars = new Map<string, string>();
  async function call(who: string, method: string, path: string, body?: unknown) {
    const headers: Record<string, string> = {};
    if (jars.has(who)) headers.cookie = jars.get(who) as string;
    if (body !== undefined) headers["content-type"] = "application/json";
    const res = await worker.fetch(new Request(`http://localhost${path}`, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) }), env);
    const set = res.headers.get("set-cookie");
    if (set) jars.set(who, set.split(";")[0]);
    const text = await res.text();
    let data: any = text;
    try {
      data = JSON.parse(text);
    } catch {
      /* 非 JSON */
    }
    return { status: res.status, data };
  }
  /** 用邀请码注册一个成员；第一次调用时先注册管理员 boot */
  async function member(who: string, no: string, name: string) {
    if (!jars.has("boot"))
      await call("boot", "POST", "/api/auth/register", { studentNo: "254030411", name: "会长", className: "计科2501", password: "boss-pass-1", confirm: "boss-pass-1", invite: "first-admin-secret" });
    const inv = await call("boot", "POST", "/api/admin/invites", { count: 1 });
    await call(who, "POST", "/api/auth/register", { studentNo: no, name, className: "计科2501", password: `${no}-pass`, confirm: `${no}-pass`, invite: inv.data.codes[0] });
  }
  return { call, member, env };
}

const DAY = 86_400_000;

describe("间隔重复 srs", () => {
  const base = { ease: 2.5, intervalDays: 0, reps: 0, lapses: 0 };
  const now = 1_000_000;
  test("忘了：清零、10 分钟后再来、ease 降到下限 1.3", () => {
    const r = schedule({ ease: 1.4, intervalDays: 10, reps: 4, lapses: 1 }, 0, now);
    expect(r).toMatchObject({ reps: 0, lapses: 2, intervalDays: 0, status: "learning", dueAt: now + 600_000 });
    expect(r.ease).toBe(1.3);
  });
  test("模糊：间隔至少 1 天，×1.2", () => {
    expect(schedule(base, 1, now)).toMatchObject({ intervalDays: 1, reps: 1, dueAt: now + DAY });
    const r = schedule({ ease: 2.5, intervalDays: 10, reps: 2, lapses: 0 }, 1, now);
    expect(r.intervalDays).toBeCloseTo(12);
    expect(r.ease).toBeCloseTo(2.35);
  });
  test("认识：1 天、3 天，之后乘 ease 取整", () => {
    const a = schedule(base, 2, now);
    expect(a.intervalDays).toBe(1);
    const b = schedule(a, 2, now);
    expect(b.intervalDays).toBe(3);
    const c = schedule(b, 2, now);
    expect(c.intervalDays).toBe(8);
    expect(c.reps).toBe(3);
    expect(c.status).toBe("learning");
  });
  test("太简单：首次 4 天，ease 加 0.15；连续答对到 21 天以上算已掌握", () => {
    const a = schedule(base, 3, now);
    expect(a).toMatchObject({ intervalDays: 4, reps: 1 });
    expect(a.ease).toBeCloseTo(2.65);
    const b = schedule(a, 3, now);
    expect(b.intervalDays).toBe(Math.round(4 * 2.65 * 1.3));
    const c = schedule(b, 3, now);
    expect(c.reps).toBe(3);
    expect(c.intervalDays).toBeGreaterThanOrEqual(21);
    expect(c.status).toBe("known");
  });
});

describe("词库接口", () => {
  test("要登录", async () => {
    const { call } = setup();
    for (const [m, p] of [["GET", "/api/vocab"], ["POST", "/api/vocab"], ["POST", "/api/vocab/bulk"], ["GET", "/api/vocab/stats"], ["POST", "/api/vocab/apple"], ["POST", "/api/vocab/apple/review"], ["DELETE", "/api/vocab/apple"]] as const)
      expect((await call("guest", m, p, m === "GET" || m === "DELETE" ? undefined : {})).status).toBe(401);
  });

  test("加词、再加更新语境、列表与筛选、搜索、只看自己的", async () => {
    const { call, member } = setup();
    await member("lin", "250101001", "林同学");
    await member("chen", "250101002", "陈同学");
    const a = await call("lin", "POST", "/api/vocab", { word: "  Apple ", context: "An apple a day.", course: "cs50x", page: "notes-1" });
    expect(a.status).toBe(200);
    expect(a.data).toMatchObject({ word: "apple", context: "An apple a day.", course: "cs50x", page: "notes-1", note: null, status: "new", ease: 2.5, intervalDays: 0, reps: 0, lapses: 0 });
    expect(typeof a.data.dueAt).toBe("number");
    const again = await call("lin", "POST", "/api/vocab", { word: "APPLE", context: "新的句子", note: "苹果" });
    expect(again.data).toMatchObject({ word: "apple", context: "新的句子", note: "苹果", course: "cs50x", createdAt: a.data.createdAt });
    await call("lin", "POST", "/api/vocab", { word: "ice cream" });
    await call("lin", "POST", "/api/vocab", { word: "mother-in-law" });
    expect((await call("lin", "GET", "/api/vocab")).data).toHaveLength(3);
    expect((await call("lin", "GET", "/api/vocab?q=ice")).data.map((x: any) => x.word)).toEqual(["ice cream"]);
    expect((await call("lin", "GET", "/api/vocab?q=苹果")).data.map((x: any) => x.word)).toEqual(["apple"]);
    expect((await call("lin", "GET", "/api/vocab?status=known")).data).toEqual([]);
    expect((await call("lin", "GET", "/api/vocab?status=bad")).status).toBe(400);
    expect((await call("lin", "GET", "/api/vocab?due=1")).data).toHaveLength(3);
    expect((await call("chen", "GET", "/api/vocab")).data).toEqual([]);
    expect((await call("chen", "POST", "/api/vocab/apple", { note: "x" })).status).toBe(404);
  });

  test("校验：单词格式、长度", async () => {
    const { call, member } = setup();
    await member("lin", "250101001", "林同学");
    for (const bad of ["", "中文", "a1", "-x", "x".repeat(49), "hello!"]) expect((await call("lin", "POST", "/api/vocab", { word: bad })).status).toBe(400);
    expect((await call("lin", "POST", "/api/vocab", { word: "ok", context: "x".repeat(501) })).status).toBe(400);
    expect((await call("lin", "POST", "/api/vocab", { word: "ok", note: "x".repeat(1001) })).status).toBe(400);
    expect((await call("lin", "POST", "/api/vocab", { word: "ok", course: "x".repeat(61) })).status).toBe(400);
    expect((await call("lin", "POST", "/api/vocab", { word: "x".repeat(48) })).status).toBe(200);
    expect((await call("lin", "POST", "/api/vocab/bulk", { words: new Array(501).fill("a") })).status).toBe(400);
  });

  test("批量加：跳过无效、不覆盖已有、统计", async () => {
    const { call, member } = setup();
    await member("lin", "250101001", "林同学");
    await call("lin", "POST", "/api/vocab", { word: "cat", note: "猫" });
    const r = await call("lin", "POST", "/api/vocab/bulk", { words: ["Cat", "dog", "dog", "bird", "123", "", "中文"], source: "cet4" });
    expect(r.status).toBe(200);
    expect(r.data).toEqual({ added: 2, total: 3 });
    const list = (await call("lin", "GET", "/api/vocab")).data;
    expect(list.find((x: any) => x.word === "cat").note).toBe("猫");
    expect(list.find((x: any) => x.word === "dog").course).toBe("cet4");
    const st = await call("lin", "GET", "/api/vocab/stats");
    expect(st.data).toEqual({ total: 3, new: 3, learning: 0, known: 0, due: 3, today: 3 });
  });

  test("复习推进、手动标状态、删除", async () => {
    const { call, member } = setup();
    await member("lin", "250101001", "林同学");
    await call("lin", "POST", "/api/vocab", { word: "run" });
    const t0 = Date.now();
    const g2 = await call("lin", "POST", "/api/vocab/run/review", { grade: 2 });
    expect(g2.data).toMatchObject({ status: "learning", reps: 1, intervalDays: 1 });
    expect(g2.data.dueAt).toBeGreaterThanOrEqual(t0 + DAY);
    expect((await call("lin", "GET", "/api/vocab?due=1")).data).toEqual([]);
    expect((await call("lin", "GET", "/api/vocab/stats")).data).toMatchObject({ total: 1, learning: 1, due: 0 });
    const g0 = await call("lin", "POST", "/api/vocab/run/review", { grade: 0 });
    expect(g0.data).toMatchObject({ reps: 0, lapses: 1, intervalDays: 0, status: "learning" });
    expect(g0.data.ease).toBeCloseTo(2.3);
    expect((await call("lin", "GET", "/api/vocab?due=1")).data).toHaveLength(0); // 10 分钟后才到期
    expect((await call("lin", "POST", "/api/vocab/run/review", { grade: 4 })).status).toBe(400);
    expect((await call("lin", "POST", "/api/vocab/nope/review", { grade: 1 })).status).toBe(404);
    const known = await call("lin", "POST", "/api/vocab/run", { status: "known", note: "跑" });
    expect(known.data).toMatchObject({ status: "known", note: "跑", intervalDays: 30 });
    expect((await call("lin", "GET", "/api/vocab/stats")).data).toMatchObject({ known: 1, learning: 0 });
    expect((await call("lin", "POST", "/api/vocab/run", { status: "bad" })).status).toBe(400);
    expect((await call("lin", "DELETE", "/api/vocab/run")).data).toEqual({ ok: true });
    expect((await call("lin", "DELETE", "/api/vocab/run")).status).toBe(404);
    expect((await call("lin", "GET", "/api/vocab/stats")).data.total).toBe(0);
  });

  test("上限 20000：超出回 409", async () => {
    const { call, member, env } = setup();
    await member("lin", "250101001", "林同学");
    await call("lin", "POST", "/api/vocab", { word: "seed" });
    const uid = (await env.DB.prepare("SELECT user_id FROM vocab LIMIT 1").first<{ user_id: string }>())?.user_id;
    const now = Date.now();
    for (let i = 0; i < 20000 - 1; i += 500) {
      const n = Math.min(500, 19999 - i);
      await env.DB.batch(Array.from({ length: n }, (_, k) => env.DB.prepare("INSERT INTO vocab (user_id, word, due_at, created_at, updated_at) VALUES (?, ?, ?, ?, ?)").bind(uid, `w${i + k}`.replace(/\d/g, (d) => "abcdefghij"[+d]), now, now, now)));
    }
    expect((await call("lin", "GET", "/api/vocab/stats")).data.total).toBe(20000);
    const r = await call("lin", "POST", "/api/vocab", { word: "overflow" });
    expect(r.status).toBe(409);
    expect(r.data.error).toContain("已满");
    expect((await call("lin", "POST", "/api/vocab/bulk", { words: ["overflow"] })).status).toBe(409);
    expect((await call("lin", "POST", "/api/vocab", { word: "seed", note: "仍可更新" })).status).toBe(200);
  });
});
