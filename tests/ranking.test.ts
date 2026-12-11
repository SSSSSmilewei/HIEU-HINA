import { describe, expect, test } from "bun:test";
import {
  assignmentKind,
  board,
  cohortOf,
  DEFAULT_RANKING as C,
  examItems,
  gradeMultiplier,
  homeworkItems,
  median,
  practiceItems,
  projectItems,
  semesterStart,
  squash,
  stageOf,
  weekStart,
  withDefaults,
} from "../src/shared/ranking";

/** 综合排行（故事 5.2，PRD 第 9 节） */
describe("计分的各项", () => {
  test("作业种类、AI 等级倍数、届和阶段", () => {
    expect(["lab01", "fa20-hw02", "disc03", "hog", "fa20-lab01"].map(assignmentKind)).toEqual(["lab", "hw", "disc", "project", "lab"]);
    expect([undefined, 90, 85, 70, 59].map((s) => gradeMultiplier(C, s))).toEqual([1, 1.1, 1.1, 1, 0.9]);
    expect(cohortOf({ kind: "campus", studentNo: "254030411" })).toBe("2025");
    expect(cohortOf({ kind: "external", studentNo: "" })).toBe("external");
    expect(stageOf("2025", new Date("2025-11-29T00:00:00Z"))).toBe("y1a");
    expect(stageOf("2025", new Date("2026-03-01T00:00:00Z"))).toBe("y1b");
    expect(stageOf("2025", new Date("2026-09-10T00:00:00Z"))).toBe("y2");
    expect(stageOf("external", new Date())).toBe("y2");
  });

  test("课程作业：按通过比例拿满分，项目每关 3 分，homework 和项目乘 AI 等级；中英两个版本只算高的", () => {
    const assignments = [
      { course: "cs61a", item: "lab01", assignment: "lab01", title: "实验 1", problems: ["a", "b", "c", "d"] },
      { course: "cs61a", item: "lab01", assignment: "fa20-lab01", title: "实验 1（中文）", problems: ["x", "y"] },
      { course: "cs61a", item: "hw01", assignment: "hw01", title: "作业 1", problems: ["p", "q"] },
      { course: "cs61a", item: "hog", assignment: "hog", title: "Hog", problems: ["l1", "l2", "l3"] },
    ];
    const solved = [
      { user: "u", problem: "cs61a/lab01/a", at: 1 },
      { user: "u", problem: "cs61a/fa20-lab01/x", at: 2 },
      { user: "u", problem: "cs61a/fa20-lab01/y", at: 3 },
      { user: "u", problem: "cs61a/hw01/p", at: 4 },
      { user: "u", problem: "cs61a/hog/l1", at: 5 },
      { user: "u", problem: "cs61a/hog/l2", at: 6 },
      { user: "u", problem: "cs61a/lab09/zz", at: 7 },
    ];
    const ai = new Map([["u cs61a/hw01/p", 90], ["u cs61a/hog/l2", 40]]);
    const items = homeworkItems(C, assignments, solved, ai);
    const total = (label: string) => items.filter((i) => i.label === label).reduce((n, i) => n + i.points, 0);
    expect(total("实验 1")).toBe(0); // 英文版只做了 1/4，中文版做完了，取中文版
    expect(total("实验 1（中文）")).toBe(1);
    expect(total("作业 1")).toBeCloseTo(1 * 1.1); // 2 分 / 2 题 × A
    expect(total("Hog")).toBeCloseTo(3 + 3 * 0.9);
  });

  test("考核取最好的一次；刷题按难度、「入门」标签 1 分；项目里程碑", () => {
    const ex = examItems(C, [
      { user: "u", exam: "mt1", title: "期中 1", score: 30, max: 60, at: 1 },
      { user: "u", exam: "mt1", title: "期中 1", score: 45, max: 60, at: 2 },
    ]);
    expect(ex).toHaveLength(1);
    expect(ex[0]!.points).toBe(7.5);
    const probs = new Map([
      ["a-plus-b", { title: "A + B", difficulty: "easy", tags: ["入门"] }],
      ["two-sum", { title: "两数之和", difficulty: "medium", tags: [] }],
      ["lis", { title: "LIS", difficulty: "hard", tags: [] }],
    ]);
    expect(practiceItems(C, probs, ["a-plus-b", "two-sum", "lis", "nope"].map((problem, at) => ({ user: "u", problem, at }))).map((i) => i.points)).toEqual([1, 4, 8]);
    const pr = projectItems(C, [
      { user: "u", kind: "start", points: null, note: "做一个课表", at: 1 },
      { user: "u", kind: "hackathon", points: 12, note: "", at: 2 },
    ]);
    expect(pr.map((i) => i.points)).toEqual([2, 12]);
    expect(pr[0]!.label).toBe("立项（有 README 和计划）：做一个课表");
  });

  test("压分：中位数得 50，0 分得 0，越多越接近 100；中位数按有分的人算", () => {
    expect(median([3, 1, 2])).toBe(2);
    expect(median([1, 2, 3, 4])).toBe(2.5);
    expect(squash(10, 10)).toBeCloseTo(50);
    expect(squash(0, 10)).toBe(0);
    expect(squash(30, 10)).toBeLessThan(100);
    expect(squash(30, 10)).toBeGreaterThan(87);
    expect(squash(1000, 10)).toBeLessThanOrEqual(100);
  });

  test("配置缺字段用默认值，负数和非数字不收", () => {
    const c = withDefaults({ weights: { y2: { h: 0.5, p: -1 } }, practice: { hard: "x" } });
    expect(c.weights.y2).toEqual({ h: 0.5, p: 0.3, r: 0.4 });
    expect(c.practice.hard).toBe(8);
    expect(c.homework).toEqual(C.homework);
  });

  test("时间：本周一 0 点、学期开始（北京时间）", () => {
    const sat = Date.parse("2026-11-28T15:00:00Z"); // 北京时间周六 23 点
    expect(new Date(weekStart(sat)).toISOString()).toBe("2026-11-22T16:00:00.000Z"); // 周一 0 点
    const sun = Date.parse("2026-11-29T17:00:00Z"); // 北京时间周一 1 点
    expect(new Date(weekStart(sun)).toISOString()).toBe("2026-11-29T16:00:00.000Z");
    expect(new Date(semesterStart("2026-09-07", sat)).toISOString()).toBe("2026-09-06T16:00:00.000Z");
    expect(new Date(semesterStart(null, sat)).toISOString()).toBe("2026-07-31T16:00:00.000Z");
    expect(new Date(semesterStart("2027-02-20", sat)).toISOString()).toBe("2026-07-31T16:00:00.000Z"); // 开学日还没到：按默认
  });
});

describe("排名", () => {
  test("三位同学：按公式排序，同届压分，按阶段加权，时间窗外的分不算", () => {
    const now = new Date("2026-03-10T00:00:00Z"); // 2025 级是大一下：0.4 / 0.3 / 0.3
    const members = [
      { id: "lin", cohort: "2025" },
      { id: "chen", cohort: "2025" },
      { id: "wang", cohort: "2025" },
      { id: "old", cohort: "2023" },
    ];
    const it = (user: string, part: "h" | "p" | "r", points: number, at = 100) => ({ user, part, points, at, label: "" });
    const items = [it("lin", "h", 10), it("lin", "p", 2), it("chen", "h", 5), it("chen", "p", 20), it("chen", "r", 5), it("wang", "p", 2), it("old", "p", 1), it("lin", "r", 99, 5)];
    const rows = board(C, members, items, 50, 1000, now);
    expect(rows.map((r) => r.user)).toEqual(["chen", "lin", "old", "wang"]);
    const chen = rows[0]!;
    // 同届 h 的中位数是 7.5（lin 10、chen 5），p 的中位数是 2（2、20、2），r 只有 chen 一个人（5）
    expect(chen.score.h).toBeCloseTo(squash(5, 7.5));
    expect(chen.score.p).toBeCloseTo(squash(20, 2));
    expect(chen.score.r).toBeCloseTo(50);
    expect(chen.total).toBeCloseTo(0.4 * chen.score.h + 0.3 * chen.score.p + 0.3 * chen.score.r);
    expect(rows.find((r) => r.user === "lin")!.raw.r).toBe(0); // at = 5 不在时间窗里
    // 2023 级只有一个人：自己就是中位数，得 50 分，按大二起的权重
    const old = rows.find((r) => r.user === "old")!;
    expect(old.stage).toBe("y2");
    expect(old.total).toBeCloseTo(0.3 * 50);
    // old（2023 级，自己是中位数）和 wang（2025 级，刷题等于中位数）都是 15 分：并列第 3
    expect(rows.map((r) => r.rank)).toEqual([1, 2, 3, 3]);
  });

  test("总分相同名次相同；没有分的人不上榜", () => {
    const rows = board(C, [{ id: "a", cohort: "2025" }, { id: "b", cohort: "2025" }, { id: "c", cohort: "2025" }], [{ user: "a", part: "p", points: 2, at: 1, label: "" }, { user: "b", part: "p", points: 2, at: 1, label: "" }], 0, 10, new Date("2025-10-01T00:00:00Z"));
    expect(rows.map((r) => [r.user, r.rank])).toEqual([["a", 1], ["b", 1]]);
  });
});
