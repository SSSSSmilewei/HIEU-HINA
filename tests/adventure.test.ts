import { describe, expect, test } from "bun:test";
import { ISLE_K, groupIslands, placeScene, revealPlan, sceneDoors, sceneRects, worldLayout, type AdvItem } from "../src/client/adventure/model";
import { cloud, hashSeed, island, islandData, node, road, sail } from "../src/client/pixel/gen";
import { icon, ICONS, DECOR, rowsToGrid } from "../src/client/pixel/sprites";
import { PAL, courseBiome } from "../src/client/pixel/palette";

/** CS61A 的真实模块骨架（周名照 content/courses/cs61a/course.json）：[标题, 条目数, 有项目, 有考试] */
const cs61a = [
  ["开始之前", 1],
  ["第 1 周：欢迎、函数", 5],
  ["第 2 周：控制、高阶函数、环境", 7, true],
  ["第 3 周：函数抽象与函数举例", 5],
  ["第 4 周：递归、树形递归", 5, false, true],
  ["第 5 周：序列、容器", 5, true],
  ["第 6 周：数据抽象、树、可变性", 6],
  ["第 7 周：迭代器、生成器、对象", 7, true],
  ["第 8 周：属性、继承、表示", 6],
  ["第 9 周：组合、分解、效率", 5],
  ["第 11 周：期中考试、Scheme", 4, false, true],
  ["第 12 周：Scheme 列表、计算器、解释器", 7, true],
  ["第 13 周：程序即数据、宏、SQL", 6],
  ["第 14 周：表、聚合、数据库", 6],
  ["第 15 周：设计函数与总结", 4],
  ["第 17 周：期末考试", 1, false, true],
] as const;

const mods = cs61a.map(([title, n, proj, exam], i) => ({
  id: `m${i}`,
  title: title as string,
  items: [
    ...Array.from({ length: (n as number) - (proj || exam ? 1 : 0) }, () => ({ kind: "lecture", optional: false })),
    ...(proj ? [{ kind: "project", optional: false }] : []),
    ...(exam ? [{ kind: "exam", optional: false }] : []),
  ],
}));

const item = (id: string, o: Partial<AdvItem> = {}): AdvItem => ({ id, title: id, kind: "lecture", optional: false, state: "open", href: "#", moduleIdx: 0, ...o });

describe("分岛（按周合并）", () => {
  test("CS61A 实际数据：每岛必做 ≤ 8（对齐演示密度），Hog 自己收一座岛，最后是期末", () => {
    const islands = groupIslands(mods);
    expect(islands.length).toBeGreaterThanOrEqual(10);
    for (const i of islands) {
      const n = i.modules.flatMap((m) => m.items).filter((it) => !it.optional && it.kind !== "project" && it.kind !== "exam").length;
      expect(n).toBeLessThanOrEqual(8);
    }
    // 有项目的模块（城堡）自己收一座岛
    const hog = islands.find((i) => i.modules.some((m) => m.title.includes("第 2 周")))!;
    expect(hog.modules).toHaveLength(1);
    expect(islands.at(-1)!.modules.at(-1)!.title).toBe("第 17 周：期末考试");
  });

  test("岛名带主题（模块标题提炼），周目范围在旁边", () => {
    const islands = groupIslands(mods);
    expect(islands[0]!.title).toMatch(/^第 1 岛 · /);
    expect(islands[0]!.range).toBe("第 1 周");
  });

  test("项目 / 考试不够一岛时不硬闭岛（min 保护）", () => {
    const tiny = [
      { id: "a", title: "第 1 周", items: [{ kind: "lecture", optional: false }] },
      { id: "b", title: "第 2 周", items: [{ kind: "exam", optional: false }] },
      { id: "c", title: "第 3 周", items: [{ kind: "lecture", optional: false }] },
    ];
    const islands = groupIslands(tiny);
    expect(islands.length).toBe(1); // 三个模块都太小，合成一座岛
  });

  test("同一份输入每次分岛结果一样", () => {
    const a = groupIslands(mods).map((i) => i.modules.map((m) => m.id));
    const b = groupIslands(mods).map((i) => i.modules.map((m) => m.id));
    expect(a).toEqual(b);
  });
});

describe("岛内场景（照素材演示第 09–12 块的手工模板）", () => {
  const items = [
    ...Array.from({ length: 5 }, (_, i) => item(`m${i}`, { moduleIdx: Math.floor(i / 2) })),
    item("proj", { kind: "project", moduleIdx: 2 }),
    item("opt1", { optional: true, moduleIdx: 1 }),
    item("opt2", { optional: true, moduleIdx: 2 }),
  ];

  test("锚点照演示模板构图、再吸附到大岛陆地上；关卡之间至少隔 80px；Boss 节点在 (640,120)", () => {
    const layout = placeScene(items, 7, "tropic", "m2"); // 奇数 seed 默认镜像
    for (const seed of [8, 12, 100, 2024]) {
      const even = placeScene(items, seed, "tropic", "m2");
      const isle = even.isles[0]!;
      const land = islandData(isle.w, isle.h, isle.seed, "tropic").land;
      const mains = even.nodes.filter((n) => n.role === "main");
      for (const n of mains) expect(land[Math.round((n.y - isle.y) / ISLE_K)]?.[Math.round((n.x - isle.x) / ISLE_K)]).toBe(true);
      for (let i = 0; i < mains.length; i++) for (let j = i + 1; j < mains.length; j++) expect(Math.max(Math.abs(mains[i]!.x - mains[j]!.x), Math.abs(mains[i]!.y - mains[j]!.y))).toBeGreaterThanOrEqual(80);
    }
    const even = placeScene(items, 8, "tropic", "m2");
    expect(even.mirror).toBe(false);
    expect(even.nodes.filter((n) => n.role === "big").map((n) => [n.x, n.y])).toEqual([[640, 120]]);
    // 小岛在 (560,40)，宝箱沙洲在 (400,400)，宝箱节点在 (445,402)
    expect(even.isles.map((s) => s.kind)).toEqual(["main", "boss", "sand"]);
    expect(even.isles[1]!.x).toBe(560);
    expect(even.isles[1]!.y).toBe(40);
    expect(even.isles[2]!.x).toBe(400);
    expect(even.nodes.find((n) => n.role === "chest")!.x).toBe(445);
    expect(layout.mirror).toBe(true); // 奇数 seed 镜像
  });

  test("节点两两不重叠；路都走直角；浮云 4 朵；装饰是地貌的手工清单", () => {
    const layout = placeScene(items, 8, "tropic", "m2");
    for (let i = 0; i < layout.nodes.length; i++)
      for (let j = i + 1; j < layout.nodes.length; j++) {
        const a = layout.nodes[i]!;
        const b = layout.nodes[j]!;
        expect(Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y))).toBeGreaterThan(0);
      }
    for (const r of layout.roads)
      for (let i = 1; i < r.pts.length; i++) {
        const [x0, y0] = r.pts[i - 1]!;
        const [x1, y1] = r.pts[i]!;
        expect(x0 === x1 || y0 === y1).toBe(true);
      }
    expect(layout.ambient).toHaveLength(4);
    expect(layout.decor.some((d) => d.name === "palm")).toBe(true);
    expect(layout.decor.some((d) => d.name === "lighthouse")).toBe(true); // 有小岛才画灯塔
    const duneLayout = placeScene(items, 8, "dune", "m2");
    expect(duneLayout.decor.some((d) => d.name === "arch")).toBe(true);
  });

  test("同一 seed 场景确定；seed 奇偶控制镜像；镜像后节点横向翻转、仍在画布内", () => {
    const a = placeScene(items, 42, "ice", undefined);
    const b = placeScene(items, 42, "ice", undefined);
    expect(a.nodes.map((n) => [n.x, n.y])).toEqual(b.nodes.map((n) => [n.x, n.y]));
    const m = placeScene(items, 43, "ice", undefined);
    expect(m.mirror).not.toBe(a.mirror);
    for (const n of m.nodes) {
      expect(n.x).toBeGreaterThan(0);
      expect(n.x).toBeLessThan(m.w);
    }
    // 指定镜像 = 不镜像的同一场景左右翻转
    const plain = placeScene(items, 43, "ice", undefined, { mirror: false });
    const flip = placeScene(items, 43, "ice", undefined, { mirror: true });
    expect(flip.nodes.map((n) => n.x)).toEqual(plain.nodes.map((n) => flip.w - n.x));
  });

  test("没有城堡 / 考试时不画小岛，也没有灯塔；刷题线（chest:false）没有沙洲和宝箱", () => {
    const plain = [item("a"), item("b"), item("c"), item("d")];
    const noBig = placeScene(plain, 6, "dune", undefined, { chest: false });
    expect(noBig.isles).toHaveLength(1);
    expect(noBig.decor.some((d) => d.name === "lighthouse")).toBe(false);
    const oj = placeScene([item("card", { kind: "card" }), item("p1", { kind: "problem" }), item("ex", { kind: "problem", optional: true })], 4, "dune", "p1", { chest: false });
    expect(oj.isles.some((s) => s.kind === "sand")).toBe(false);
    expect(oj.nodes.filter((n) => n.role === "chest")).toHaveLength(0);
    expect(oj.nodes.filter((n) => n.role === "branch")).toHaveLength(1);
  });
});

describe("海域摆位与迷雾", () => {
  test("场景从上往下左右错开排，不越界；航线接前后场景", () => {
    const sizes = Array.from({ length: 5 }, () => ({ w: 1020, h: 540 }));
    const { spots, W, H } = worldLayout(sizes);
    expect(spots[0]!.sail).toBeTruthy();
    expect(spots.at(-1)!.sail).toBeNull();
    for (const s of spots) {
      expect(s.x).toBeGreaterThanOrEqual(0);
      expect(s.y + s.h).toBeLessThanOrEqual(H);
      expect(s.x + s.w).toBeLessThanOrEqual(W);
    }
    for (let i = 1; i < spots.length; i++) expect(spots[i]!.y).toBeGreaterThanOrEqual(spots[i - 1]!.y + spots[i - 1]!.h - 1);
  });

  test("海域咬合摆位：相邻场景的内容（岛、节点、横幅）不相碰，航线从上一座的出口接到下一座的起点", () => {
    const items = [
      ...Array.from({ length: 6 }, (_, i) => item(`m${i}`, { moduleIdx: Math.floor(i / 2) })),
      item("proj", { kind: "project", moduleIdx: 2 }),
      item("opt1", { optional: true, moduleIdx: 1 }),
    ];
    const scenes = Array.from({ length: 6 }, (_, i) => placeScene(items, 100 + i, "tropic", undefined, { mirror: i % 2 === 1 }));
    const { spots } = worldLayout(scenes.map((l) => ({ w: l.w, h: l.h, rects: sceneRects(l), doors: sceneDoors(l) })));
    for (let i = 1; i < spots.length; i++) {
      expect(spots[i]!.y).toBeGreaterThan(spots[i - 1]!.y);
      expect(spots[i]!.y - spots[i - 1]!.y).toBeLessThan(scenes[i - 1]!.h); // 比整块往下堆更紧
      for (const a of sceneRects(scenes[i - 1]!))
        for (const b of sceneRects(scenes[i]!)) {
          const A = { x: a.x + spots[i - 1]!.x, y: a.y + spots[i - 1]!.y, w: a.w, h: a.h };
          const B = { x: b.x + spots[i]!.x, y: b.y + spots[i]!.y, w: b.w, h: b.h };
          expect(A.x < B.x + B.w && B.x < A.x + A.w && A.y < B.y + B.h && B.y < A.y + A.h).toBe(false);
        }
      const d = sceneDoors(scenes[i]!);
      expect(spots[i - 1]!.sail!.to).toEqual([spots[i]!.x + d.entry[0], spots[i]!.y + d.entry[1]]);
    }
  });

  test("迷雾：已通过的岛全亮、当前可玩、相邻露轮廓、其余盖云", () => {
    expect(revealPlan([true, false, false, false], 1)).toEqual(["passed", "current", "silhouette", "clouds"]);
    expect(revealPlan([true, true, true, false], 3)).toEqual(["passed", "passed", "passed", "current"]);
    expect(revealPlan([true, true, true, true], 3)).toEqual(["passed", "passed", "passed", "current"]);
  });
});

describe("像素素材库", () => {
  test("所有精灵只用调色板里有的字符，行是字符串", () => {
    for (const [name, rows] of [...Object.entries(ICONS), ...Object.entries(DECOR)]) {
      for (const row of rows) {
        expect(typeof row).toBe("string");
        for (const ch of row) if (ch !== ".") expect(PAL[ch]).toBeTruthy();
      }
      void name;
    }
  });

  test("精灵渲染成 SVG 并缓存：第二次直接命中", () => {
    const a = icon("lab", 2);
    const b = icon("lab", 2);
    expect(a).toBe(b);
    expect(a).toMatch(/^<svg/);
    expect(a).toContain("crispEdges");
  });

  test("关卡按钮四种状态；锁住时里面是锁", () => {
    for (const s of ["done", "next", "open", "locked"] as const) {
      const svg = node("lab", s, 2);
      expect(svg).toMatch(/^<svg/);
    }
    expect(node("lab", "locked", 2)).not.toBe(node("lab", "open", 2));
  });

  test("岛屿、云、路、航线：同一 seed 结果一致；换 seed 岛形不同", () => {
    expect(island(40, 20, 3, "tropic", 3)).toBe(island(40, 20, 3, "tropic", 3));
    expect(island(40, 20, 3, "tropic", 3)).not.toBe(island(40, 20, 4, "tropic", 3));
    expect(cloud(30, 14, 1, "day", 3)).toBe(cloud(30, 14, 1, "day", 3));
    const r = road([[0, 0], [10, 0], [10, 10]], 20, 20, true, 3);
    expect(r).toContain("<svg");
    const s = sail([0, 0], [90, 90], true, 96, 96, 3);
    expect(s).toContain("adv-sail");
  });

  test("地貌选择：61A/61B/61C 固定，其余轮换，可覆盖", () => {
    expect(courseBiome("cs61a")).toBe("tropic");
    expect(courseBiome("cs61b")).toBe("ice");
    expect(courseBiome("cs61c")).toBe("lava");
    expect(courseBiome("cs50x", "ice")).toBe("ice");
    expect(["autumn", "sakura", "night"]).toContain(courseBiome("mit-1801"));
    expect(courseBiome("cs50x", "volcano")).not.toBe("volcano"); // 不认识的地貌名不收
  });

  test("字符画 → 网格：超出调色板的字符是空格", () => {
    const g = rowsToGrid([".oo", "xyz"]);
    expect(g[0]).toEqual([null, "o", "o"]);
    expect(g[1]!.slice(0, 3)).toEqual(["x", "y", "z"]);
    expect(hashSeed("a")).toBe(hashSeed("a"));
    expect(hashSeed("a")).not.toBe(hashSeed("b"));
  });

  test("场景装饰引用的精灵都存在（含换色表里的字符）", () => {
    const layout = placeScene([item("a"), item("b"), item("opt", { optional: true })], 10, "sakura", undefined);
    for (const d of layout.decor) {
      const rows = DECOR[d.name] ?? ICONS[d.name];
      expect(rows).toBeTruthy();
      if (d.map) for (const v of Object.values(d.map)) expect(PAL[v]).toBeTruthy();
    }
  });
});

describe("主线太多的章、下一关", () => {
  test("9–10 个主线不拆，场景拉高一排，多出的关卡不压宝箱沙洲", () => {
    const items = Array.from({ length: 10 }, (_, i) => item(`m${i}`));
    items.push(item("opt", { optional: true }));
    const l = placeScene(items, 4, "tropic", "m0");
    expect(l.h).toBeGreaterThan(540);
    const extra = l.nodes.filter((n) => n.role === "main").slice(8);
    expect(extra.length).toBe(2);
    for (const n of extra) expect(n.y).toBeGreaterThan(500);
    expect(l.isles.some((s) => s.kind === "shoal")).toBe(true);
  });
  test("超过 10 个主线拆成几座，每座不超过 8 个；考试放最后一座，选学跟着前面的主线", async () => {
    const { splitItems } = await import("../src/client/adventure/build");
    const items = [item("exam", { kind: "exam" }), ...Array.from({ length: 15 }, (_, i) => item(`m${i}`)), item("opt", { optional: true })];
    const parts = splitItems(items);
    expect(parts.length).toBe(2);
    for (const p of parts) expect(p.filter((it) => !it.optional && it.kind !== "exam").length).toBeLessThanOrEqual(8);
    expect(parts[1]!.some((it) => it.id === "exam")).toBe(true);
    expect(parts[1]!.some((it) => it.id === "opt")).toBe(true);
    expect(splitItems(items.slice(0, 11)).length).toBe(1);
  });
  test("考试排在讲座前面：下一关是没完成的讲座，不是考试", async () => {
    const { pickNext } = await import("../src/client/adventure/build");
    expect(pickNext([item("l1", { state: "done" }), item("ex", { kind: "exam" }), item("l2")])).toBe("l2");
    expect(pickNext([item("l1", { state: "done" }), item("ex", { kind: "exam" })])).toBe("ex");
    expect(pickNext([item("l1", { state: "done" })])).toBeUndefined();
  });
  test("空单元不成岛", () => {
    const isl = groupIslands([
      { id: "a", title: "第 1 周", items: [{ kind: "lecture", optional: false }] },
      { id: "z", title: "附录", items: [] },
    ]);
    expect(isl.length).toBe(1);
    expect(isl[0]!.modules.map((m) => m.id)).toEqual(["a"]);
  });
});
