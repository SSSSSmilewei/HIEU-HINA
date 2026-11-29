import { describe, expect, test } from "bun:test";
import { memoryD1 } from "../scripts/local-d1";
import type { JudgeResult, Verdict } from "../src/shared/judge";
import { type BoardSubmission, assignmentSummary, boardStats, firstFailure } from "../src/shared/ojBoard";
import type { Env } from "../src/worker/env";
import worker from "../src/worker/index";

/** 卡点看板（故事 6.2）：聚合计算；造数据后看板数字正确 */

const fail = (index: number, verdict: Verdict = "WA", hidden = false) => ({ index, verdict, hidden, ...(hidden ? {} : { input: `in${index}` }) });

describe("聚合计算", () => {
  test("第一个没通过的用例；隐藏用例不带输入；长输入截短", () => {
    const r = (cases: JudgeResult["cases"]) => firstFailure({ cases });
    expect(r([{ index: 1, verdict: "AC", timeMs: 1, memoryKb: 1, hidden: false }])).toBeNull();
    expect(r([{ index: 1, verdict: "AC", timeMs: 1, memoryKb: 1, hidden: false }, { index: 2, verdict: "TLE", timeMs: 1, memoryKb: 1, hidden: true, input: "secret" }])).toEqual({ index: 2, verdict: "TLE", hidden: true });
    expect(r([{ index: 3, verdict: "WA", timeMs: 1, memoryKb: 1, hidden: false, input: "x".repeat(200) }])!.input).toHaveLength(121);
    expect(firstFailure(null)).toBeNull();
  });

  test("提交人数、通过率、平均尝试、卡住的人、最常见的失败", () => {
    const s = (user: string, verdict: Verdict, at: number, f: BoardSubmission["fail"] = null): BoardSubmission => ({ user, problem: "p", verdict, at, fail: f });
    const stats = boardStats([
      // a：错两次（用例 2、用例 2）后通过，之后再交一次不算尝试
      s("a", "WA", 1, fail(2)),
      s("a", "WA", 2, fail(2)),
      s("a", "AC", 3),
      s("a", "WA", 4, fail(3)),
      // b：一次通过
      s("b", "AC", 5),
      // c：一直卡在用例 2，还有一次编译错误
      s("c", "WA", 6, fail(2)),
      s("c", "CE", 7, null),
    ]).get("p")!;
    expect(stats.submitters).toBe(3);
    expect(stats.solved).toBe(2);
    expect(stats.rate).toBeCloseTo(2 / 3);
    expect(stats.submissions).toBe(7);
    expect(stats.attempts).toBe(2); // a 3 次、b 1 次
    expect(stats.stuck).toEqual(["c"]);
    expect(stats.verdicts).toEqual({ WA: 4, CE: 1 });
    expect(stats.fails[0]).toMatchObject({ index: 2, count: 3, users: 2, input: "in2" });
    expect(stats.fails[1]).toMatchObject({ index: 3, count: 1, users: 1 });
  });

  test("作业汇总：开始的人、全部通过的人、最卡的一题", () => {
    const subs: BoardSubmission[] = [
      { user: "a", problem: "x", verdict: "AC", at: 1, fail: null },
      { user: "a", problem: "y", verdict: "AC", at: 2, fail: null },
      { user: "b", problem: "x", verdict: "AC", at: 3, fail: null },
      { user: "b", problem: "y", verdict: "WA", at: 4, fail: fail(1) },
    ];
    const stats = boardStats(subs);
    const solved = new Map([
      ["x", new Set(["a", "b"])],
      ["y", new Set(["a"])],
    ]);
    const started = new Map([
      ["x", new Set(["a", "b"])],
      ["y", new Set(["a", "b"])],
    ]);
    expect(assignmentSummary(["x", "y"], stats, solved, started)).toEqual({ started: 2, done: 1, avgRate: 0.75, hardest: "y" });
  });
});

describe("GET /api/admin/oj/board", () => {
  test("造数据后看板数字正确；按班级筛选；只有管理员能看", async () => {
    const index = {
      assignments: [{ course: "cs61a", id: "lab01", title: "实验 1：函数", semester: "sp26", language: "en", problems: [{ id: "a", title: "第一题" }, { id: "b", title: "第二题" }] }],
      problems: [{ id: "a-plus-b", title: "A + B", difficulty: "easy" }],
    };
    const env = {
      DB: memoryD1(),
      ASSETS: { fetch: async (r: Request) => (new URL(r.url).pathname === "/oj/index.json" ? Response.json(index) : new Response("x")) },
      SESSION_SECRET: "test-session-secret-0123456789abcdef",
      FIRST_ADMIN_CODE: "first-admin-secret",
    } as unknown as Env;
    const jars = new Map<string, string>();
    const call = async (who: string, path: string, init: { method?: string; body?: unknown } = {}) => {
      const headers: Record<string, string> = { "content-type": "application/json" };
      if (jars.has(who)) headers.cookie = jars.get(who)!;
      const res = await worker.fetch(new Request(`http://localhost${path}`, { method: init.method ?? (init.body ? "POST" : "GET"), headers, body: init.body ? JSON.stringify(init.body) : undefined }), env);
      const set = res.headers.get("set-cookie");
      if (set) jars.set(who, set.split(";")[0]!);
      return { status: res.status, data: (await res.json()) as Record<string, any> };
    };
    await call("boss", "/api/auth/register", { body: { studentNo: "254030411", name: "会长", className: "计科2501", username: "huizhang", password: "pass-2026-x", confirm: "pass-2026-x", invite: "first-admin-secret" } });
    const ids: Record<string, string> = {};
    for (const [who, no, name, cls] of [["lin", "250101001", "林同学", "计科2501"], ["chen", "250101002", "陈同学", "软工2502"]] as const) {
      const code = (await call("boss", "/api/admin/invites", { body: { count: 1, kind: "campus" } })).data.codes[0];
      ids[who] = (await call(who, "/api/auth/register", { body: { studentNo: no, name, className: cls, username: who, password: "pass-2026-x", confirm: "pass-2026-x", invite: code } })).data.member.id;
    }
    let n = 0;
    const submit = (who: string, problem: string, verdict: Verdict, cases: JudgeResult["cases"] = []) =>
      env.DB.prepare("INSERT INTO oj_submissions (id, user_id, problem, language, files, verdict, passed, total, time_ms, memory_kb, result, created_at) VALUES (?, ?, ?, 'python', '{}', ?, 0, 1, 1, 1, ?, ?)")
        .bind(`s${++n}`, ids[who], problem, verdict, JSON.stringify({ verdict, passed: 0, total: 1, timeMs: 1, memoryKb: 1, cases }), 1000 + n)
        .run();
    const wa = (index: number, input: string) => [{ index, verdict: "WA" as const, timeMs: 1, memoryKb: 1, hidden: false, input, expected: "1", actual: "2" }];
    await submit("lin", "cs61a/lab01/a", "WA", wa(2, "3 4"));
    await submit("lin", "cs61a/lab01/a", "AC");
    await submit("lin", "cs61a/lab01/b", "AC");
    await submit("chen", "cs61a/lab01/a", "WA", wa(2, "3 4"));
    await submit("chen", "a-plus-b", "AC");

    expect((await call("lin", "/api/admin/oj/board")).status).toBe(403);
    const all = await call("boss", "/api/admin/oj/board");
    expect(all.status).toBe(200);
    expect(all.data.classes).toEqual(["计科2501", "软工2502"]);
    expect(all.data.assignments[0].summary).toEqual({ started: 2, done: 1, avgRate: 0.75, hardest: "cs61a/lab01/a" });
    const a = all.data.stats["cs61a/lab01/a"];
    expect(a).toMatchObject({ submitters: 2, solved: 1, rate: 0.5, attempts: 2, submissions: 3 });
    expect(a.stuck).toEqual([{ name: "陈同学", studentNo: "250101002", className: "软工2502" }]);
    expect(a.fails[0]).toMatchObject({ index: 2, verdict: "WA", input: "3 4", count: 2, users: 2 });
    expect(all.data.stats["a-plus-b"]).toMatchObject({ submitters: 1, rate: 1 });
    expect(all.data.bank).toEqual([{ id: "a-plus-b", title: "A + B", difficulty: "easy" }]);

    const one = await call("boss", `/api/admin/oj/board?class=${encodeURIComponent("计科2501")}`);
    expect(one.data.stats["cs61a/lab01/a"]).toMatchObject({ submitters: 1, solved: 1, rate: 1, stuck: [] });
    expect(one.data.stats["a-plus-b"]).toBeUndefined();
  });
});
