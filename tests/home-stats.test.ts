import { describe, expect, test } from "bun:test";
import type { SourceSeries } from "../src/shared/heatmap";
import {
  FEATURED_COURSES,
  MATH_COURSE_SLUGS,
  classifyMemberStage,
  hasCourseWorld,
  pickFeaturedCourses,
  pickProblem,
  streakDays,
  summarizeExplore,
} from "../src/shared/homeStats";
import type { ExploreModuleBrief } from "../src/shared/homeStats";
import type { BankProblem } from "../src/shared/ojBank";

/** 首页卡片的计算（故事 7.1）+ 主页重构：探险进度、成员阶段、精选课程 */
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

// ---------------------------------------------------------------------------
// 主页重构
// ---------------------------------------------------------------------------

/** 探险模块工厂：title 与 id 相同，方便断言 */
const M = (id: string, problems: string[], order?: number, examples?: string[]): ExploreModuleBrief => ({
  id,
  title: id,
  order,
  examples,
  problems,
});

describe("刷题探险进度汇总", () => {
  test("空模块列表：current 为 null；totalProblems 按 bankTotal 或 0", () => {
    expect(summarizeExplore([], new Set())).toEqual({
      totalModules: 0,
      completedModules: 0,
      totalSolved: 0,
      totalProblems: 0,
      current: null,
    });
    expect(summarizeExplore([], new Set(["x"]), 308)).toEqual({
      totalModules: 0,
      completedModules: 0,
      totalSolved: 1,
      totalProblems: 308,
      current: null,
    });
  });

  test("按 order 升序排关卡；同 order 保持传入顺序作平局决胜；没有 order 的排最后", () => {
    const modules = [M("c", ["p9"], 2), M("b", ["p8"], 1), M("a", ["p7"], 1), M("d", ["p6"])];
    const sum = summarizeExplore(modules, new Set());
    expect(sum.totalModules).toBe(4);
    expect(sum.current!.id).toBe("b"); // b、a 同 order=1，b 先传入 → 第 1 关
    expect(sum.current!.index).toBe(1);
    expect(sum.current!.totalModules).toBe(4);
    expect(sum.current!.nextProblemId).toBe("p8");

    const noOrderLast = summarizeExplore([M("d", ["q1"]), M("a", ["p1"], 1), M("b", ["p2"], 2)], new Set(["p1", "p2"]));
    expect(noOrderLast.current!.id).toBe("d");
    expect(noOrderLast.current!.index).toBe(3);
    expect(noOrderLast.current!.nextProblemId).toBe("q1");
  });

  test("优先选「已开始但未通关」的模块，而不是更靠前的未开始模块", () => {
    const modules = [M("a", ["p1", "p2"], 1), M("b", ["p3"], 2), M("c", ["p4", "p5"], 3)];
    const sum = summarizeExplore(modules, new Set(["p4"]));
    expect(sum.current!.id).toBe("c");
    expect(sum.current!.index).toBe(3);
    expect(sum.current!.done).toBe(1);
    expect(sum.current!.total).toBe(2);
    expect(sum.current!.ratio).toBe(0.5);
    expect(sum.current!.nextProblemId).toBe("p5");
  });

  test("多个模块都在进行中时选排序最靠前的；不改动传入数组", () => {
    const modules = [M("a", ["p1", "p2"], 1), M("b", ["p3", "p4"], 1)];
    const sum = summarizeExplore(modules, new Set(["p1", "p3"]));
    expect(sum.current!.id).toBe("a");
    expect(sum.current!.nextProblemId).toBe("p2");
    expect(modules.map((m) => m.id)).toEqual(["a", "b"]);
  });

  test("nextProblemId 例题优先：例题没做完先指例题，例题做完再指题组", () => {
    const m = M("a", ["p1", "p2"], 1, ["e1", "e2"]);
    expect(summarizeExplore([m], new Set()).current!.nextProblemId).toBe("e1");
    expect(summarizeExplore([m], new Set(["e1"])).current!.nextProblemId).toBe("e2");
    expect(summarizeExplore([m], new Set(["e1", "e2"])).current!.nextProblemId).toBe("p1");
    expect(summarizeExplore([m], new Set(["e1", "e2", "p1"])).current!.nextProblemId).toBe("p2");
    // 做了题组里的题、例题没做 → 仍指回没做的例题
    const back = summarizeExplore([M("a", ["p1", "p2"], 1, ["e1"])], new Set(["p1"]));
    expect(back.current!.done).toBe(1);
    expect(back.current!.nextProblemId).toBe("e1");
  });

  test("全部通关后停在最后一个模块，没有下一题", () => {
    const modules = [M("a", ["p1"], 1), M("b", ["p2", "p3"], 2)];
    const sum = summarizeExplore(modules, new Set(["p1", "p2", "p3"]));
    expect(sum.completedModules).toBe(2);
    expect(sum.current!.id).toBe("b");
    expect(sum.current!.index).toBe(2);
    expect(sum.current!.ratio).toBe(1);
    expect(sum.current!.nextProblemId).toBeNull();
  });

  test("空题组的模块不算通关，也不被选为当前关", () => {
    const sum = summarizeExplore([M("a", []), M("b", ["p1"])], new Set());
    expect(sum.completedModules).toBe(0);
    expect(sum.current!.id).toBe("b");
    expect(sum.current!.index).toBe(2);
    const lonely = summarizeExplore([M("a", [])], new Set());
    expect(lonely.current!.id).toBe("a");
    expect(lonely.current!.ratio).toBe(0);
    expect(lonely.current!.nextProblemId).toBeNull();
  });

  test("totalSolved 按整个通过集合算；totalProblems 跨模块去重，bankTotal 优先", () => {
    const modules = [M("a", ["p1", "p2"]), M("b", ["p2", "p3"])];
    const sum = summarizeExplore(modules, new Set(["p1", "p1", "模块外的题"]));
    expect(sum.totalSolved).toBe(2); // Set 去重后的通过总数（含模块外的题）
    expect(sum.totalProblems).toBe(3); // p1、p2、p3 去重
    expect(summarizeExplore(modules, new Set(), 308).totalProblems).toBe(308);
    expect(summarizeExplore(modules, new Set(), 0).totalProblems).toBe(0); // ?? 语义：0 也算已提供
  });
});

describe("成员主页阶段", () => {
  const stage = classifyMemberStage;
  test("有在学课程或刷题通过记录 → 不等另一个接口，直接 dashboard", () => {
    expect(stage({ coursesLoaded: false, ojLoaded: false, activeCourseCount: 1, solvedCount: 0 })).toBe("dashboard");
    expect(stage({ coursesLoaded: false, ojLoaded: false, activeCourseCount: 0, solvedCount: 5 })).toBe("dashboard");
    expect(stage({ coursesLoaded: true, ojLoaded: false, activeCourseCount: 2, solvedCount: 3 })).toBe("dashboard");
  });
  test("两边都是零但接口还没加载完 → loading", () => {
    expect(stage({ coursesLoaded: false, ojLoaded: true, activeCourseCount: 0, solvedCount: 0 })).toBe("loading");
    expect(stage({ coursesLoaded: true, ojLoaded: false, activeCourseCount: 0, solvedCount: 0 })).toBe("loading");
    expect(stage({ coursesLoaded: false, ojLoaded: false, activeCourseCount: 0, solvedCount: 0 })).toBe("loading");
  });
  test("两边都是零且都加载完 → onboarding", () => {
    expect(stage({ coursesLoaded: true, ojLoaded: true, activeCourseCount: 0, solvedCount: 0 })).toBe("onboarding");
  });
});

describe("课程世界入口", () => {
  test("条目数大于 1 才有世界；目录课和占位课永远没有", () => {
    expect(hasCourseWorld("cs61a", 5)).toBe(true);
    expect(hasCourseWorld("cs61a", 2)).toBe(true);
    expect(hasCourseWorld("cs61a", 1)).toBe(false);
    expect(hasCourseWorld("cs61a", 0)).toBe(false);
    expect(hasCourseWorld("csdiy", 40)).toBe(false);
    expect(hasCourseWorld("across-the-deep-sea", 7)).toBe(false);
  });
});

describe("主页精选课程", () => {
  const C = (slug: string, itemCount: number) => ({ slug, itemCount });
  test("清单本身固定：五门主力课全带世界，数学课两门", () => {
    expect(FEATURED_COURSES.map((c) => c.slug)).toEqual(["cs50x", "missing-semester", "cs61a", "cs61b", "cs61c"]);
    expect([...MATH_COURSE_SLUGS]).toEqual(["mit-1801", "mitla"]);
    expect(FEATURED_COURSES.every((c) => c.world)).toBe(true);
  });
  test("按固定顺序挑出存在且有内容的课，合并步骤文案与徽章，保留原字段", () => {
    const courses = [C("cs61b", 10), C("cs50x", 3), C("cs61a", 8), C("missing-semester", 6), C("cs61c", 12)];
    const { main } = pickFeaturedCourses(courses);
    expect(main.map((c) => c.slug)).toEqual(["cs50x", "missing-semester", "cs61a", "cs61b", "cs61c"]);
    expect(main[0]).toMatchObject({ stage: "第 1 步 · 入门首选", badge: "零基础友好", world: true, itemCount: 3 });
    expect(main[2]).toMatchObject({ stage: "第 3 步 · 核心必修", badge: "站内作业 · 探险世界" });
    expect(main[4]).toMatchObject({ badge: "C 与汇编 · 探险世界" });
  });
  test("0 条目的课、占位课、目录课、旧版课都不进精选", () => {
    const courses = [C("cs50x", 0), C("across-the-deep-sea", 7), C("csdiy", 40), C("missing-semester-2020", 9), C("cs61a", 5)];
    const { main, math } = pickFeaturedCourses(courses);
    expect(main.map((c) => c.slug)).toEqual(["cs61a"]);
    expect(math).toEqual([]);
  });
  test("数学课按固定顺序原样返回，保留传入的其它字段", () => {
    const { math, main } = pickFeaturedCourses([
      { slug: "mitla", itemCount: 4, title: "MIT 线性代数" },
      { slug: "mit-1801", itemCount: 6, title: "MIT 微积分" },
    ]);
    expect(math).toEqual([
      { slug: "mit-1801", itemCount: 6, title: "MIT 微积分" },
      { slug: "mitla", itemCount: 4, title: "MIT 线性代数" },
    ]);
    expect(main).toEqual([]);
  });
  test("空目录 → 两个列表都为空", () => {
    const r = pickFeaturedCourses([]);
    expect(r.main).toEqual([]);
    expect(r.math).toEqual([]);
  });
});
