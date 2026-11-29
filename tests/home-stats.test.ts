import { describe, expect, test } from "bun:test";
import type { SourceSeries } from "../src/shared/heatmap";
import { pickProblem, streakDays } from "../src/shared/homeStats";
import type { BankProblem } from "../src/shared/ojBank";

/** 首页卡片的计算（故事 7.1） */
const s = (days: Record<string, number>, error?: string): SourceSeries => ({ source: "x", label: "x", unit: "次", days, error });

describe("连续学习天数", () => {
  test("从今天往前数", () => {
    expect(streakDays([s({ "2026-11-30": 1, "2026-11-29": 2, "2026-11-27": 1 })], "2026-11-30")).toBe(2);
  });
  test("今天还没记录从昨天开始数", () => {
    expect(streakDays([s({ "2026-11-29": 1, "2026-11-28": 1 })], "2026-11-30")).toBe(2);
  });
  test("几个来源合起来算，出错的来源不算", () => {
    expect(streakDays([s({ "2026-11-30": 1 }), s({ "2026-11-29": 1 }), s({ "2026-11-28": 1 }, "失败")], "2026-11-30")).toBe(2);
    expect(streakDays([], "2026-11-30")).toBe(0);
  });
});

describe("刷题推荐", () => {
  const P = (id: string, difficulty?: BankProblem["difficulty"], exam?: boolean): BankProblem => ({ id, title: id, difficulty, tags: [], languages: ["python"], exam });
  const all = [P("a", "hard"), P("b", "easy"), P("c", "easy"), P("d", "medium"), P("e", "easy", true)];
  test("先挑没交过的简单题，考试题不推荐", () => {
    const p = pickProblem(all, new Set(), new Set(), "2026-11-30");
    expect(["b", "c"]).toContain(p!.id);
  });
  test("简单题都通过了挑中等", () => {
    expect(pickProblem(all, new Set(["b", "c"]), new Set(), "2026-11-30")!.id).toBe("d");
  });
  test("交过没通过的排在没交过的后面", () => {
    expect(pickProblem(all, new Set(["b"]), new Set(["c"]), "2026-11-30")!.id).toBe("d");
  });
  test("同一天推荐同一道；全部通过返回空", () => {
    expect(pickProblem(all, new Set(), new Set(), "2026-12-01")!.id).toBe(pickProblem(all, new Set(), new Set(), "2026-12-01")!.id);
    expect(pickProblem(all, new Set(["a", "b", "c", "d"]), new Set(), "2026-11-30")).toBeNull();
  });
});
