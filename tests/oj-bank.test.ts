import { describe, expect, test } from "bun:test";
import { memoryD1 } from "../scripts/local-d1";
import { loadOj } from "../scripts/oj.mjs";
import type { Env } from "../src/worker/env";
import worker from "../src/worker/index";
import type { ProblemList } from "../src/shared/ojBank";
import { nextInBank } from "../src/client/ide/bankReturn";
import { allTags, type BankProblem, filterProblems, formatRate, passRate, sortProblems, tagLabel } from "../src/shared/ojMeta";

/** 独立刷题区（故事 5.1） */
const P = (id: string, over: Partial<BankProblem> = {}): BankProblem => ({ id, title: id, tags: [], languages: ["python"], ...over });
const bank = [
  P("a-plus-b", { title: "A + B", difficulty: "easy", tags: ["入门"] }),
  P("two-sum", { title: "两数之和", difficulty: "medium", tags: ["哈希表", "数组"] }),
  P("range-sum", { title: "区间求和", difficulty: "easy", tags: ["前缀和", "数组"] }),
  P("mt1", { title: "考试题", exam: true, tags: ["数组"] }),
];
const none = { solved: new Set<string>(), tried: new Set<string>() };

describe("题库筛选", () => {
  test("考试题不出现；按题号、标题搜索不分大小写；难度和标签", () => {
    expect(filterProblems(bank, {}, none).map((p) => p.id)).toEqual(["a-plus-b", "two-sum", "range-sum"]);
    expect(filterProblems(bank, { q: "SUM" }, none).map((p) => p.id)).toEqual(["two-sum", "range-sum"]);
    expect(filterProblems(bank, { q: "两数" }, none).map((p) => p.id)).toEqual(["two-sum"]);
    expect(filterProblems(bank, { difficulty: "easy" }, none).map((p) => p.id)).toEqual(["a-plus-b", "range-sum"]);
    expect(filterProblems(bank, { tag: "数组", difficulty: "medium" }, none).map((p) => p.id)).toEqual(["two-sum"]);
  });

  test("我的状态：已通过、尝试过未通过、没做过", () => {
    const mine = { solved: new Set(["a-plus-b"]), tried: new Set(["a-plus-b", "two-sum"]) };
    expect(filterProblems(bank, { status: "solved" }, mine).map((p) => p.id)).toEqual(["a-plus-b"]);
    expect(filterProblems(bank, { status: "tried" }, mine).map((p) => p.id)).toEqual(["two-sum"]);
    expect(filterProblems(bank, { status: "todo" }, mine).map((p) => p.id)).toEqual(["range-sum"]);
  });

  test("题单按自己的顺序，跳过不存在的题和考试题", () => {
    const list: ProblemList = { format: "hiana-oj-list@1", id: "x", title: "x", description: "", problems: ["range-sum", "nope", "mt1", "a-plus-b"] };
    expect(filterProblems(bank, { list }, none).map((p) => p.id)).toEqual(["range-sum", "a-plus-b"]);
  });

  test("通过率按人数；没人交过显示 —；标签按出现次数排、一样多的按拼音", () => {
    expect(passRate(undefined)).toBeNull();
    expect(passRate({ tried: 0, solved: 0 })).toBeNull();
    expect(formatRate(passRate({ tried: 3, solved: 2 }))).toBe("67%");
    expect(formatRate(null)).toBe("—");
    expect(allTags(bank)).toEqual(["数组", "哈希表", "前缀和", "入门"]);
  });
});

describe("站内题库和题单", () => {
  const { problems, lists } = loadOj(".");
  test("题单里的题都存在、都不是考试题；考试题被标出来", () => {
    const ids = new Set(problems.filter((p: { exam?: boolean }) => !p.exam).map((p: { id: string }) => p.id));
    for (const l of lists) for (const id of l.problems) expect(ids.has(id)).toBe(true);
    expect(problems.find((p: { id: string }) => p.id === "cs61a-fa25-mt1-patterned").exam).toBe(true);
  });
});

describe("GET /api/oj/bank", () => {
  test("每道题交过、通过的人数（不含课程作业）；登录了带上我的状态", async () => {
    const env = { DB: memoryD1(), ASSETS: { fetch: async () => new Response("x") }, SESSION_SECRET: "test-session-secret-0123456789abcdef", FIRST_ADMIN_CODE: "first-admin-secret" } as unknown as Env;
    let cookie = "";
    const call = async (path: string, init: RequestInit = {}) => {
      const res = await worker.fetch(new Request(`http://localhost${path}`, { ...init, headers: { "content-type": "application/json", ...(cookie ? { cookie } : {}) } }), env);
      const set = res.headers.get("set-cookie");
      if (set) cookie = set.split(";")[0]!;
      return (await res.json()) as Record<string, any>;
    };
    const me = await call("/api/auth/register", { method: "POST", body: JSON.stringify({ studentNo: "254030411", name: "会长", className: "计科2501", username: "huizhang", password: "pass-2026-x", confirm: "pass-2026-x", invite: "first-admin-secret" }) });
    const uid = me.member.id as string;
    const ins = (id: string, user: string, problem: string, verdict: string) =>
      env.DB.prepare("INSERT INTO oj_submissions (id, user_id, problem, language, files, verdict, passed, total, time_ms, memory_kb, result, created_at) VALUES (?, ?, ?, 'python', '{}', ?, 0, 1, 0, 0, '{}', 1)").bind(id, user, problem, verdict).run();
    await ins("1", uid, "two-sum", "WA");
    await ins("2", uid, "two-sum", "AC");
    await ins("3", "other", "two-sum", "WA");
    await ins("4", "other", "range-sum", "WA");
    await ins("5", uid, "cs61a/lab01/digit", "AC");
    await env.DB.prepare("INSERT INTO oj_solved (user_id, problem, solved_at) VALUES (?, 'two-sum', 1), (?, 'cs61a/lab01/digit', 1)").bind(uid, uid).run();
    const r = await call("/api/oj/bank");
    expect(r.stats).toEqual({ "two-sum": { tried: 2, solved: 1 }, "range-sum": { tried: 1, solved: 0 } });
    expect(r.mine.solved).toEqual(["two-sum"]);
    expect(r.mine.tried).toEqual(["two-sum"]);
    cookie = "";
    expect((await call("/api/oj/bank")).mine).toBeNull();
  });
});

/** 排序与标签中文化（故事 10.3） */
describe("题库排序与标签显示", () => {
  test("难度排序：简单在前，没有难度档的排最后；通过率排序：高在前、没人提交的排最后", () => {
    const list = [
      P("hard-1", { difficulty: "hard" }),
      P("no-diff"),
      P("easy-1", { difficulty: "easy" }),
      P("med-1", { difficulty: "medium" }),
    ];
    expect(sortProblems(list, "difficulty", new Map()).map((p) => p.id)).toEqual(["easy-1", "med-1", "hard-1", "no-diff"]);
    // 同难度档内按 rating 升序，无 rating 排在同档末尾
    const sameTier = [
      P("cf-1000a", { difficulty: "easy", rating: 1000 }),
      P("no-rate", { difficulty: "easy" }),
      P("cf-800a", { difficulty: "easy", rating: 800 }),
      P("abc100a", { difficulty: "easy", rating: 500 }),
    ];
    expect(sortProblems(sameTier, "difficulty", new Map()).map((p) => p.id)).toEqual(["abc100a", "cf-800a", "cf-1000a", "no-rate"]);
    const stats = new Map([
      ["a", { tried: 4, solved: 1 }],
      ["b", { tried: 2, solved: 2 }],
      ["c", { tried: 5, solved: 5 }],
    ]);
    const withStats = [P("a"), P("none"), P("c"), P("b")];
    // b、c 通过率并列（100%），按题号 b 在前；没人提交过的 none 排最后
    expect(sortProblems(withStats, "passRate", stats).map((p) => p.id)).toEqual(["b", "c", "a", "none"]);
    // 默认排序保持原序
    expect(sortProblems(list, "default", new Map()).map((p) => p.id)).toEqual(["hard-1", "no-diff", "easy-1", "med-1"]);
  });

  test("标签中文化：有对照的显示中文，没有的原样显示", () => {
    expect(tagLabel("dp")).toBe("动态规划");
    expect(tagLabel("implementation")).toBe("模拟");
    expect(tagLabel("some-new-tag")).toBe("some-new-tag");
  });
});

describe("题库：英文标题和下一题", () => {
  test("中文标题的题也能用英文原名搜到", () => {
    const p: BankProblem = { id: "cf-4a", title: "西瓜", titleEn: "Watermelon", tags: [], languages: ["c"] };
    const none = { solved: new Set<string>(), tried: new Set<string>() };
    expect(filterProblems([p], { q: "waterM" }, none)).toHaveLength(1);
    expect(filterProblems([p], { q: "西瓜" }, none)).toHaveLength(1);
    expect(filterProblems([p], { q: "apple" }, none)).toHaveLength(0);
  });
  test("下一题：按列表顺序往后找第一道没通过的", () => {
    const ids = ["a", "b", "c", "d"];
    expect(nextInBank(ids, "a", new Set(["a", "b"]))).toBe("c");
    expect(nextInBank(ids, "d", new Set())).toBeNull();
    expect(nextInBank(ids, "x", new Set(["a"]))).toBe("b");
  });
});
