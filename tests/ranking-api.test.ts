import { describe, expect, test } from "bun:test";
import { memoryD1 } from "../scripts/local-d1";
import { invalidateRanking } from "../src/worker/api/ranking";
import type { Env } from "../src/worker/env";
import worker from "../src/worker/index";

/** 综合排行的接口（故事 5.2）：造三位同学的数据，排行顺序符合公式；管理员登记里程碑、改系数 */
const index = {
  assignments: [{ course: "cs61a", id: "lab01", title: "实验 1：函数", item: "lab01", problems: [{ id: "a" }, { id: "b" }] }],
  problems: [
    { id: "two-sum", title: "两数之和", difficulty: "medium", tags: ["哈希表"], languages: ["python"] },
    { id: "a-plus-b", title: "A + B", difficulty: "easy", tags: ["入门"], languages: ["python"] },
  ],
  lists: [],
};

async function setup() {
  invalidateRanking();
  const env = {
    DB: memoryD1(),
    ASSETS: { fetch: async (r: Request) => (new URL(r.url).pathname === "/oj/index.json" ? Response.json(index) : new Response("x")) },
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
  const boss = await call("boss", "POST", "/api/auth/register", { studentNo: "254030411", name: "会长", className: "计科2501", username: "huizhang", password: "pass-2026-x", confirm: "pass-2026-x", invite: "first-admin-secret" });
  const ids: Record<string, string> = { boss: boss.data.member.id };
  for (const [who, no, name] of [["lin", "250101001", "林同学"], ["chen", "250101002", "陈同学"], ["wang", "250101003", "王同学"]] as const) {
    const code = (await call("boss", "POST", "/api/admin/invites", { count: 1, kind: "campus" })).data.codes[0];
    const r = await call(who, "POST", "/api/auth/register", { studentNo: no, name, className: "计科2501", username: who, password: "pass-2026-x", confirm: "pass-2026-x", invite: code });
    ids[who] = r.data.member.id;
  }
  const solve = (who: string, problem: string, at = Date.now() - 1000) => env.DB.prepare("INSERT INTO oj_solved (user_id, problem, solved_at) VALUES (?, ?, ?)").bind(ids[who], problem, at).run();
  return { env, call, ids, solve };
}

describe("GET /api/ranking", () => {
  test("三位同学：排行顺序符合公式；游客只看到用户名；本人看到自己的明细", async () => {
    const { call, ids, solve } = await setup();
    await solve("lin", "cs61a/lab01/a");
    await solve("lin", "cs61a/lab01/b");
    await solve("lin", "a-plus-b");
    await solve("chen", "two-sum");
    await solve("chen", "a-plus-b");
    await solve("wang", "a-plus-b");
    await solve("wang", "cs61a/lab01/a", Date.parse("2020-01-01"));
    expect((await call("boss", "POST", "/api/admin/milestones", { userId: ids.chen, kind: "running", note: "课表小程序" })).status).toBe(200);
    expect((await call("lin", "POST", "/api/admin/milestones", { userId: ids.lin, kind: "running" })).status).toBe(403);

    const all = await call("lin", "GET", "/api/ranking?board=all");
    // 2025 级三人：作业只有 lin 1 分 + wang 0.5（2020 年的也算总榜）；刷题 lin 1、chen 5、wang 1；项目只有 chen 5
    expect(all.data.rows.map((r: { name: string }) => r.name)).toEqual(["陈同学", "林同学（你）", "王同学"]);
    expect(all.data.mine.raw).toEqual({ h: 1, p: 1, r: 0 });
    expect(all.data.mine.items.map((i: { label: string; count: number; points: number }) => [i.label, i.count, i.points]).sort()).toEqual([["A + B", 1, 1], ["实验 1：函数", 2, 1]]);

    // 学期榜：2020 年做的不算
    const sem = await call("lin", "GET", "/api/ranking?board=semester");
    expect(sem.data.rows.find((r: { name: string }) => r.name === "王同学").h).toBe(0);

    // 游客看到用户名，没有「我的得分」
    const guest = await call("guest", "GET", "/api/ranking?board=all");
    expect(guest.data.rows.map((r: { name: string }) => r.name)).toEqual(["@chen", "@lin", "@wang"]);
    expect(guest.data.mine).toBeNull();
  });

  test("管理员改系数：权重加起来不是 1 时拒绝；改完排行跟着变", async () => {
    const { call, ids, solve } = await setup();
    await solve("lin", "two-sum");
    await solve("chen", "a-plus-b");
    const cfg = (await call("boss", "GET", "/api/admin/ranking/config")).data;
    expect(cfg.practice.medium).toBe(4);
    expect((await call("boss", "PUT", "/api/admin/ranking/config", { ...cfg, weights: { ...cfg.weights, y1a: { h: 0.5, p: 0.5, r: 0.5 } } })).status).toBe(400);
    expect((await call("lin", "GET", "/api/admin/ranking/config")).status).toBe(403);
    // 把「入门」改成比中等还高：陈同学排到前面
    expect((await call("boss", "PUT", "/api/admin/ranking/config", { ...cfg, practice: { ...cfg.practice, intro: 10 } })).status).toBe(200);
    const r = await call("guest", "GET", "/api/ranking?board=all");
    expect(r.data.rows[0].name).toBe("@chen");
    // 里程碑：黑客松要填分数；能删除
    expect((await call("boss", "POST", "/api/admin/milestones", { userId: ids.lin, kind: "hackathon" })).status).toBe(400);
    const m = await call("boss", "POST", "/api/admin/milestones", { userId: ids.lin, kind: "hackathon", points: 15, note: "校赛一等奖" });
    expect((await call("boss", "GET", "/api/admin/milestones")).data.milestones[0]).toMatchObject({ kindText: "黑客松获奖", points: 15, note: "校赛一等奖" });
    expect((await call("boss", "DELETE", `/api/admin/milestones/${m.data.id}`)).status).toBe(200);
  });
});
