import { describe, expect, test } from "bun:test";
import { readFileSync } from "node:fs";
import {
  ISLAND_THEMES,
  WORLD_K,
  archipelagoLayout,
  archipelagoTotals,
  islandProgress,
  perRowFor,
  questLayout,
  questStates,
  routeCurve,
  themeFor,
} from "../src/client/adventure/archipelago";
import { BIOME, PAL } from "../src/client/pixel/palette";
import { DECOR, ICONS, rowsToGrid } from "../src/client/pixel/sprites";
import { LANDMARKS } from "../src/client/pixel/landmarks";
import { NODE_FACE, node } from "../src/client/pixel/gen";
import { dotRoute, rose, routeLand, seaPatch, smoothMarked, trail } from "../src/client/pixel/terrain";

/** 九个模块的真实骨架（content/oj/modules/*.json：id、题数，按 2026-12-18 三阶新 order 排） */
const MODULES = (
  [
    ["enum-simulate", 22],
    ["strings", 21],
    ["sorting", 19],
    ["greedy", 22],
    ["binary-search", 15],
    ["math", 22],
    ["graph-search", 16],
    ["dp-intro", 20],
    ["combinatorics", 17],
  ] as const
).map(([id, n]) => ({ id, problems: Array.from({ length: n }, (_, i) => `${id}-p${i + 1}`) }));

describe("算法群岛：九座岛的主题", () => {
  test("九个模块各有一座主题岛：地貌存在、地标精灵存在、副名互不相同", () => {
    const names = new Set<string>();
    for (const m of MODULES) {
      const t = ISLAND_THEMES[m.id];
      expect(t).toBeDefined();
      names.add(t!.name);
      expect(BIOME[t!.biome]).toBeDefined();
      for (const l of t!.landmarks) expect(DECOR[l.name] ?? ICONS[l.name]).toBeDefined();
      for (const s of t!.scatter) expect(DECOR[s] ?? ICONS[s]).toBeDefined();
      expect(DECOR[t!.boss] ?? ICONS[t!.boss]).toBeDefined();
      expect(t!.intro.length).toBeGreaterThan(8);
    }
    expect(names.size).toBe(9);
  });

  test("模块 id 和 content/oj/modules 对得上，顺序 0..8 连续，无跨岛重复且评分非降", () => {
    const seen = new Set<string>();
    MODULES.forEach((m, idx) => {
      const j = JSON.parse(readFileSync(`content/oj/modules/${m.id}.json`, "utf8")) as {
        id: string;
        order: number;
        problems: string[];
        examples: string[];
      };
      expect(j.id).toBe(m.id);
      expect(j.order).toBe(idx);
      expect(j.problems).toHaveLength(m.problems.length);
      expect(j.examples.length).toBeGreaterThanOrEqual(1);
      expect(j.problems[0]).toBe(j.examples[0]);
      let prev = 0;
      for (const pid of j.problems) {
        expect(seen.has(pid)).toBe(false);
        seen.add(pid);
        const p = JSON.parse(readFileSync(`content/oj/problems/${pid}/problem.json`, "utf8")) as { rating?: number };
        expect(p.rating ?? 0).toBeGreaterThanOrEqual(prev);
        prev = p.rating ?? 0;
      }
    });
  });

  test("没登记主题的新模块：轮换已有地貌，不崩", () => {
    const t = themeFor("new-module", 3);
    expect(BIOME[t.biome]).toBeDefined();
    expect(t.name).toBe("未名之岛");
  });
});

describe("算法群岛：进度只用真实通过记录", () => {
  const m = { id: "demo", problems: Array.from({ length: 7 }, (_, i) => `demo-p${i + 1}`) };
  test("星星：三分之一、三分之二、全部；全部通过加冕；建议从第一道没通过的题开始", () => {
    expect(islandProgress(m, new Set())).toEqual({ done: 0, total: 7, stars: 0, crowned: false, nextId: m.problems[0]! });
    expect(islandProgress(m, new Set(m.problems.slice(0, 3))).stars).toBe(1);
    expect(islandProgress(m, new Set(m.problems.slice(0, 5))).stars).toBe(2);
    const six = islandProgress(m, new Set(m.problems.slice(0, 6)));
    expect(six.stars).toBe(2);
    expect(six.crowned).toBe(false);
    expect(six.nextId).toBe(m.problems[6]!);
    const all = islandProgress(m, new Set(m.problems));
    expect(all).toMatchObject({ done: 7, stars: 3, crowned: true, nextId: null });
  });

  test("总计：一题在两个模块里只算一次", () => {
    const a = { problems: ["x", "y"] };
    const b = { problems: ["y", "z"] };
    expect(archipelagoTotals([a, b], new Set(["y"]))).toEqual({ crowned: 0, islands: 2, solved: 1, problems: 3 });
    expect(archipelagoTotals([a, b], new Set(["x", "y"]))).toMatchObject({ crowned: 1, solved: 2 });
  });
});

describe("算法群岛：大世界海图", () => {
  const boxes = (portrait: boolean) => {
    const L = archipelagoLayout(
      MODULES.map((m) => m.problems.length),
      portrait,
      MODULES.map((m) => m.id),
    );
    // 岛的外框 + 下面的名牌（约 70px）
    return { L, rects: L.spots.map((s) => ({ x: s.x - ((s.cw + 6) * WORLD_K) / 2, y: s.y - ((s.ch + 7) * WORLD_K) / 2, w: (s.cw + 6) * WORLD_K, h: (s.ch + 7) * WORLD_K + 70 })) };
  };
  for (const portrait of [false, true]) {
    test(`${portrait ? "竖屏" : "横屏"}：九座岛都在海图里、两两不重叠；航路两端都是存在的岛`, () => {
      const { L, rects } = boxes(portrait);
      expect(L.spots).toHaveLength(9);
      for (const r of rects) {
        expect(r.x).toBeGreaterThanOrEqual(0);
        expect(r.y).toBeGreaterThanOrEqual(0);
        expect(r.x + r.w).toBeLessThanOrEqual(L.W);
        expect(r.y + r.h).toBeLessThanOrEqual(L.H);
      }
      for (let i = 0; i < rects.length; i++)
        for (let j = i + 1; j < rects.length; j++) {
          const a = rects[i]!;
          const b = rects[j]!;
          const overlap = a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
          expect(overlap).toBe(false);
        }
      for (const [a, b] of L.routes) {
        expect(a).toBeLessThan(9);
        expect(b).toBeLessThan(9);
        expect(a).not.toBe(b);
      }
      expect(L.routes.length).toBeGreaterThanOrEqual(8);
    });
  }

  test("横屏按 module.id 绑定地理气候：冰原在北、沙丘在南；航路每岛至少两条", () => {
    const ids = MODULES.map((m) => m.id);
    const L = archipelagoLayout(
      MODULES.map((m) => m.problems.length),
      false,
      ids,
    );
    expect(L.spots[ids.indexOf("binary-search")]!.y).toBeLessThan(250);
    expect(L.spots[ids.indexOf("greedy")]!.y).toBeGreaterThan(750);
    const deg = new Array(9).fill(0);
    for (const [a, b] of L.routes) (deg[a]++, deg[b]++);
    expect(Math.min(...deg)).toBeGreaterThanOrEqual(2);
  });

  test("航路从岛外沿出发，不穿过两端的岛心", () => {
    const L = archipelagoLayout([30, 30], false);
    const [p0, , p2] = routeCurve(L.spots[0]!, L.spots[1]!);
    const d0 = Math.hypot(p0[0] - L.spots[0]!.x, p0[1] - L.spots[0]!.y);
    const d2 = Math.hypot(p2[0] - L.spots[1]!.x, p2[1] - L.spots[1]!.y);
    expect(d0).toBeGreaterThan(((L.spots[0]!.ch + 7) * WORLD_K) / 2);
    expect(d2).toBeGreaterThan(((L.spots[1]!.ch + 7) * WORLD_K) / 2);
  });

  test("多于九座岛时多出来的不叠在已有岛上", () => {
    const L = archipelagoLayout(new Array(11).fill(20), false);
    expect(L.spots).toHaveLength(11);
    const keys = new Set(L.spots.map((s) => `${s.x},${s.y}`));
    expect(keys.size).toBe(11);
  });
});

describe("单岛闯关路线", () => {
  const ids = Array.from({ length: 30 }, (_, i) => `enum-simulate-p${i + 1}`); // 30 题

  test("关卡状态：通过的亮、第一道没通过的是下一关、其余可点（没有 locked）", () => {
    const s = questStates(ids, new Set([ids[0]!, ids[1]!, ids[5]!]));
    expect(s.slice(0, 7)).toEqual(["done", "done", "next", "open", "open", "done", "open"]);
    expect(s.filter((x) => x === "next")).toHaveLength(1);
    expect(questStates(ids, new Set(ids)).includes("next")).toBe(false);
  });

  test("每行关数随宽度变化", () => {
    expect(perRowFor(1200)).toBe(6);
    expect(perRowFor(900)).toBe(5);
    expect(perRowFor(580)).toBe(4);
    expect(perRowFor(480)).toBe(3);
  });

  for (const W of [1180, 580]) {
    test(`S 形：宽 ${W} 时每道题一个关卡，全在页面里，行与行来回掉头，最后一关是 Boss`, () => {
      const q = questLayout(ids, new Set(), [ids[0]!], W);
      expect(q.nodes).toHaveLength(30);
      expect(q.nodes.map((n) => n.id)).toEqual(ids);
      for (const n of q.nodes) {
        expect(n.x).toBeGreaterThan(40);
        expect(n.x).toBeLessThan(W - 40);
        expect(n.y).toBeGreaterThan(100);
        expect(n.y).toBeLessThan(q.H - 100);
      }
      const per = q.perRow;
      // 第 1 行从左往右、第 2 行从右往左
      expect(q.nodes[1]!.x).toBeGreaterThan(q.nodes[0]!.x);
      expect(q.nodes[per + 1]!.x).toBeLessThan(q.nodes[per]!.x);
      expect(q.nodes[29]!.boss).toBe(true);
      expect(q.nodes.filter((n) => n.boss)).toHaveLength(1);
      expect(q.nodes[0]!.example).toBe(true);
      // nodeAt 指向 path 里的关卡点
      q.nodes.forEach((n, i) => expect(q.path[q.nodeAt[i]!]).toEqual([n.x, n.y]));
      // 掉头点在关卡外侧
      const turn = q.path[q.nodeAt[per - 1]! + 1]!;
      expect(turn[0]).toBeGreaterThan(q.nodes[per - 1]!.x);
      expect(turn[0]).toBeLessThan(W);
    });
  }

  test("相邻关卡不重叠（关卡按钮约 64px 宽；参数同页面：手机缩到 2/3、行高 168）", () => {
    for (const W of [1180, 580]) {
      const z = W < 700 ? 2 / 3 : 1;
      const q = questLayout(ids, new Set(), [], W, { rowH: z < 1 ? 168 : 150 });
      for (let i = 0; i < q.nodes.length; i++)
        for (let j = i + 1; j < q.nodes.length; j++) {
          const a = q.nodes[i]!;
          const b = q.nodes[j]!;
          const far = Math.abs(a.x - b.x) * z >= 70 || Math.abs(a.y - b.y) * z >= 80;
          expect(far).toBe(true);
        }
    }
  });

  test("只有一道题时不设 Boss，也能排版", () => {
    const q = questLayout(["only"], new Set(), [], 900);
    expect(q.nodes).toHaveLength(1);
    expect(q.nodes[0]!.boss).toBe(false);
    expect(q.nodes[0]!.state).toBe("next");
  });
});

describe("像素素材：地标与地形", () => {
  test("地标精灵：行等宽、只用调色板里的颜色、有描边", () => {
    for (const [name, rows] of Object.entries(LANDMARKS)) {
      const w = rows[0]!.length;
      for (const r of rows) expect(r.length).toBe(w);
      for (const ch of rows.join("")) if (ch !== ".") expect(PAL[ch]).toBeDefined();
      expect(rows.join("").includes("o")).toBe(true);
      expect(rowsToGrid(rows).flat().filter(Boolean).length).toBeGreaterThan(20);
      expect(DECOR[name]).toBe(rows);
    }
  });

  test("新地貌的颜色都在调色板里", () => {
    for (const id of ["meadow", "mist", "temple", "astral", "rune", "sky"]) {
      const b = BIOME[id]!;
      for (const c of [b.edge, b.hi, b.ring, b.inner, b.top, b.line, b.sea, ...b.cliff, ...(b.tuft ?? [])]) expect(PAL[c]).toBeDefined();
    }
  });

  test("关卡按钮可以换面色（通关翠绿、Boss 紫），不影响原来的按钮", () => {
    const plain = node("none", "done", 2, 26);
    const won = node("none", "done", 2, 26, undefined, NODE_FACE.won);
    expect(won).not.toBe(plain);
    expect(won).toContain(PAL.G);
    expect(plain).not.toContain(PAL.G);
    expect(node("crown", "open", 2, 34, undefined, NODE_FACE.boss)).toContain(PAL["3"]);
  });

  test("盘山大岛：路线上的每个点都是陆地；路分走过 / 没走两段", () => {
    const q = questLayout(MODULES[5]!.problems, new Set(), [], 1180);
    const { pts, marks } = smoothMarked(
      q.path.map(([x, y]) => [x / 3, y / 3] as [number, number]),
      1,
    );
    expect(marks).toHaveLength(q.path.length);
    const W = Math.ceil(1180 / 3);
    const H = Math.ceil(q.H / 3);
    const land = routeLand(pts, W, H, 42, "temple", 27);
    for (const n of q.nodes) expect(land.land[Math.round(n.y / 3)]![Math.round(n.x / 3)]).toBe(true);
    expect(land.svg.startsWith("<svg")).toBe(true);
    const cut = marks[q.nodeAt[8]!]!;
    expect(trail(pts.slice(0, cut + 1), W, H, true)).toContain(PAL.y);
    expect(trail(pts.slice(cut), W, H, false)).not.toContain(PAL.y);
  });

  test("海图件：航路、罗盘、本地海色都是像素 SVG", () => {
    expect(dotRoute([[10, 10], [200, 80], [400, 20]], 420, 120)).toContain("<rect");
    expect(rose(3)).toContain(PAL.r);
    expect(seaPatch(40, 30, "#28305A", 7)).toContain("#28305A");
  });
});
