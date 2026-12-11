/**
 * 像素精灵：字符画（每行一个字符串，一个字符 = 一格颜色）→ 颜色网格 → SVG 矩形。
 * 所有精灵都是原创的；gridToSVG 把同一行连续的同色格合成一条 rect。
 * 纯函数、不依赖第三方库；结果按（名字、缩放、换色表）缓存，同一精灵不重复计算。
 */
import { DARK, LITE, PAL } from "./palette";
import { LANDMARKS } from "./landmarks";

export type Sprite = string[];
export type Grid = (string | null)[][];
export type ColorMap = Record<string, string>;

/* ---------- 关卡类型图标 ---------- */
export const ICONS: Record<string, Sprite> = {
  lecture: [
    // 黑板
    "................",
    ".oooooooooooooo.",
    ".obbbbbbbbbbbbo.",
    ".obkkkkkkkkkkbo.",
    ".obkwwwkkkkkkbo.",
    ".obkkkkkwwkkkbo.",
    ".obkkwwwwkkkkbo.",
    ".obkkkkkkkwwkbo.",
    ".obkkkkkkkkkkbo.",
    ".obbbbbbbbbbbbo.",
    ".oooooooooooooo.",
    "...ob......bo...",
    "..ob........bo..",
    ".ob..........bo.",
    ".oo..........oo.",
  ],
  reading: [
    // 打开的书
    "................",
    ".ooooo....ooooo.",
    "owwwwwoooowwwwwo",
    "owhhhwwoowwhhhwo",
    "owwwwwwoowwwwwwo",
    "owhhhhwoowhhhhwo",
    "owwwwwwoowwwwwwo",
    "owhhhwwoowwhhhwo",
    "owwwwwwoowwwwwwo",
    "oaaaaaaooaaaaaao",
    "oAAAAAAooAAAAAAo",
    ".oooooo..oooooo.",
  ],
  section: [
    // 两个对话气泡
    "................",
    ".ooooooooo......",
    ".owwwwwwwo......",
    ".owhhhhhwo......",
    ".owwwwwwwo......",
    ".owhhhwwwoooooo.",
    ".oooowoooaaaaao.",
    "....oo..oawawao.",
    "........oaaaaao.",
    "........ooooooo.",
    "...........oo...",
    "............o...",
  ],
  lab: [
    // 烧瓶
    ".......a..a.....",
    "........a.......",
    ".....oooooo.....",
    "......owwo......",
    "......owwo......",
    "......owwo......",
    ".....owwwwo.....",
    "....owwwwwwo....",
    "...owaaaaaawo...",
    "..oaaaaawaaaao..",
    ".oaaawaaaaaaaao.",
    ".oaaaaaaaawaaao.",
    ".oAAAAAAAAAAAAo.",
    "..oooooooooooo..",
  ],
  assignment: [
    // 纸和铅笔
    "................",
    ".oooooooo.......",
    ".owwwwwwoo......",
    ".owhhhhwwoo.....",
    ".owwwwwwwwo..oo.",
    ".owhhhhhhwo.orro",
    ".owwwwwwwwooYYo.",
    ".owhhhhhwwoYYo..",
    ".owwwwwwwoYYo...",
    ".owhhhhwoYYo....",
    ".owwwwwwoso.....",
    ".owwwwwwwoo.....",
    ".oooooooooo.....",
  ],
  project: [
    // 城堡
    "........o.......",
    "........orr.....",
    "........orrr....",
    "....o.oooo.o....",
    "....ommmmmmo....",
    "o.o.ommmmmmo.o.o",
    "oooommmnnmmmoooo",
    "ommoommnnmmoommo",
    "onmoommmmmmoomno",
    "ommoommmmmmoommo",
    "ommoommoommoommo",
    "ommoomonnomoommo",
    "ommoomonnomoommo",
    "oooooooooooooooo",
  ],
  exam: [
    // Boss：鮟鱇鱼
    "..yy............",
    ".yYYy...........",
    "..yy............",
    "...o............",
    "....o...........",
    "....oooooooo....",
    "..oonnnnnnnnoo.o",
    ".onnwwnnnnnnnnoo",
    ".onnwonnnnnnnnno",
    "oowwwwnnnnnnnnno",
    "onwnwnnnnnnnnnoo",
    ".onnnnnnnnnnoo.o",
    "..oooooooooo....",
  ],
  star: [
    // 选学支线
    ".....o.....",
    "....oyo....",
    "....oyo....",
    "ooooyyyoooo",
    "oyyyywyyyyo",
    ".oyyyyyyYo.",
    "..oyyyyYo..",
    "..oyyoYYo..",
    ".oyYo.oYYo.",
    ".ooo...ooo.",
  ],
  chest: [
    // 宝箱（阶段奖励）
    "..oooooooooo..",
    ".obbbbbbbbbbo.",
    "obbbbbbbbbbbbo",
    "oYYYYYYYYYYYYo",
    "oooooooooooooo",
    "obbbboyyobbbbo",
    "obbbboooobbbbo",
    "oBbbbbbbbbbbBo",
    "oBBBBBBBBBBBBo",
    "oooooooooooooo",
  ],
  lock: [
    "...oooo...",
    "..o....o..",
    "..o....o..",
    ".oooooooo.",
    ".oyyyyyyo.",
    ".oyyooyyo.",
    ".oyyooyyo.",
    ".oyyyyyyo.",
    ".oYYYYYYo.",
    ".oooooooo.",
  ],
  check: [
    ".......ooo",
    "......oGGo",
    "oo...oGGo.",
    "oGo.oGGo..",
    "oGGoGGo...",
    ".oGGGo....",
    "..oGo.....",
    "...o......",
  ],
  flag: [
    ".o........",
    ".orrrrro..",
    ".orrwrrrro",
    ".orrrrrro.",
    ".oRRRo....",
    ".o........",
    ".o........",
    ".o........",
    ".o........",
    "ooo.......",
  ],
  coin: ["..oooo..", ".oyyyYo.", "oyywyyZo", "oywyyyZo", "oyyyyyZo", "oyyyyZZo", ".oZZZZo.", "..oooo.."],
  heart: [".oo...oo.", "orrooorro", "orwrrrrRo", "orrrrrrRo", ".orrrrRo.", "..orrRo..", "...oRo...", "....o...."],
  gem: ["..oooooo..", ".oiiaaAAo.", "oiiaaaaAAo", "oooooooooo", ".oiaaaAAo.", "..oaaAAo..", "...oaAo...", "....oo...."],
  medal: [
    "oaao..oaao",
    "oaaao.oaao",
    ".oaaooaao.",
    "..oaaaao..",
    "...oooo...",
    "..oyyyyo..",
    ".oyywyyYo.",
    ".oywyyyYo.",
    ".oyyyyYYo.",
    "..oYYYYo..",
    "...oooo...",
  ],
  key: ["..ooo.......", ".oyyyo......", "oyo.oyoooooo", "oyo.oyyyyyyo", ".oyyyoooYoYo", "..ooo...o.o."],
  scroll: [".oooooooooo.", "obwwwwwwwwbo", ".owhhhhhhwo.", ".owwwwwwwwo.", ".owhhhhwwwo.", ".owwwwwwwwo.", ".owhhhhhhwo.", "obwwwwwwwwbo", ".oooooooooo."],
  bulb: ["...oooo...", "..oyyyyo..", ".oyywyyYo.", ".oywyyyYo.", ".oyyyyyYo.", "..oyyyYo..", "...oxxo...", "...oXXo...", "....oo...."],
  bug: ["o..oo..o", ".o.oo.o.", "..oooo..", "ooorrooo", ".orwrRo.", "oorrrRoo", ".orrrRo.", "o.oooo.o"],
  video: [
    "oooooooooooo",
    "onnnnnnnnnno",
    "onnnnwnnnnno",
    "onnnnwwnnnno",
    "onnnnwwwnnno",
    "onnnnwwnnnno",
    "onnnnwnnnnno",
    "onnnnnnnnnno",
    "oooooooooooo",
    "....oooo....",
  ],
  quiz: [
    "....oooo....",
    ".oooYyyYooo.",
    ".owwwwwwwwo.",
    ".owGowhhhwo.",
    ".owwwwwwwwo.",
    ".owrowhhhwo.",
    ".owwwwwwwwo.",
    ".owGowhhwwo.",
    ".owwwwwwwwo.",
    ".oooooooooo.",
  ],
  terminal: ["oooooooooooo", "olllllllrYGo", "onnnnnnnnnno", "onGnnnnnnnno", "onnGnnnnnnno", "onGnnwwwnnno", "onnnnnnnnnno", "oooooooooooo"],
  branch: [".oo.......", "oGGo..oo..", "oGGo.oaao.", ".oo..oaao.", ".ol...oo..", ".ol..ol...", ".ol.ol....", ".olol.....", ".oll......", ".oo.......", "oGGo......", ".oo......."],
  tree: [".....oo.....", "....oaao....", "....oaao....", "....o..o....", "...o....o...", "..oo....oo..", ".oGGo..oGGo.", ".oGGo..oGGo.", "..oo....oo.."],
  stack: ["..oooooooo..", "..orrrrrro..", "..oooooooo..", ".oooooooooo.", ".oaaaaaaaao.", ".oooooooooo.", "oooooooooooo", "oYYYYYYYYYYo", "oooooooooooo"],
  hourglass: ["oooooooooo", ".obbbbbbo.", ".owyyyywo.", "..owyywo..", "...owyo...", "....oo....", "...owwo...", "..owwywo..", ".owyyyywo.", ".obbbbbbo.", "oooooooooo"],
  trophy: ["..oooooooo..", "oooywyyyYooo", "oyoywyyyYoYo", "oyoyyyyyYoYo", ".ooyyyyyYoo.", "...oyyyYo...", "....oYYo....", "....oYYo....", "...oooooo...", "..obbbbbbo..", "..oooooooo.."],
  crown: ["o....oo....o", "oo..oyyo..oo", "oyooyyyyooyo", "oyyyyyyyyyyo", "oyrryyyyaayo", "oyyyyyyyyyYo", "oYYYYYYYYYYo", "oooooooooooo"],
  shield: ["oooooooooo", "olllloaaao", "olwlloaaao", "olllloaaao", "oooooooooo", "oaaaaolllo", ".oaaaollo.", ".oaaaollo.", "..oaaolo..", "...oaoo...", "....oo...."],
  sword: [
    "..........oo",
    ".........oxo",
    "........oxXo",
    ".......oxXo.",
    "......oxXo..",
    ".o...oxXo...",
    ".oo.oxXo....",
    "..ooxXo.....",
    "...oYo......",
    "..oYooo.....",
    ".oYo.oo.....",
    "oYo.........",
    "oo..........",
  ],
  potion: ["...oooo...", "...obbo...", "...oooo...", "...owwo...", "..owwwwo..", ".owwwwwwo.", "owcccccCCo", "owcwccccCo", "occcccccCo", ".occccCCo.", "..oooooo.."],
  map: ["oooooooooooo", "osssSsssSsso", "osGsSsrrSsso", "osGGSsssSaso", "ossGSsrsSaao", "osssSssrSsao", "osssSsssSsso", "oooooooooooo"],
  compass: [
    "....oooo....",
    "..oowwwwoo..",
    ".owwwwrwwwo.",
    ".owwwwrwwwo.",
    "owwwwrrwwwwo",
    "owwwwoowwwwo",
    "owwwwllwwwwo",
    ".owwwwlwwwo.",
    ".owwwwlwwwo.",
    "..oowwwwoo..",
    "....oooo....",
  ],
  bell: ["....oo....", "...oyyo...", "..oywyYo..", "..oyyyYo..", ".oywyyyYo.", ".oyyyyyYo.", "oyyyyyyyYo", "oooooooooo", "....oo...."],
  sparkle: ["..o..", ".oyo.", "oyyyo", ".oyo.", "..o.."],
};

/* ---------- 景观小物 ---------- */
export const DECOR: Record<string, Sprite> = {
  palm: [".oooo..oooo.", "oGGGGooGGGGo", "okkGGGGGGkko", ".oo.okkko.oo", ".....obo....", ".....obo....", "....obo.....", "....obo.....", "....obbo....", "...obbbbo..."],
  rock: ["...oooo...", "..opxxxo..", ".opxxxxXo.", "opxxxxxXXo", "oxxxxxXXXo", ".oooooooo."],
  coral: [".o....o...o.", "oco..oco.oco", "oco..oco.oco", ".occoocooco.", "..occcccco..", "...occcco...", "....occo....", "...oCCCCo..."],
  kelp: ["..o...", ".oGo..", ".oGko.", "..oGo.", "..oGko", ".oGo..", "oGko..", ".oGo..", "..oGo.", "..oGko", ".oGo..", ".oko.."],
  lighthouse: [
    "....oo....",
    "...orro...",
    "..orrrro..",
    ".oooooooo.",
    "..oyyyyo..",
    "..oyyyyo..",
    ".oooooooo.",
    "..owwwXo..",
    "..owwwXo..",
    "..orrrRo..",
    "..orrrRo..",
    ".owwwwwXo.",
    ".owwwwwXo.",
    ".orrrrrRo.",
    ".orrrrrRo.",
    "owwwwwwwXo",
    "owwoowwwXo",
    "owwonowwXo",
    "oooooooooo",
  ],
  wreck: [
    "........o...........",
    "........ow..........",
    "........owwo........",
    "........owwwo.......",
    "........owwo........",
    "........o...........",
    ".oo.....o.......oo..",
    ".obooooooooooooobo..",
    "..obbbBbbbbBbbbbo...",
    "...obbbbobbbbbbo....",
    "....oooooooooooo....",
  ],
  buoy: ["...o...", "..oyo..", "...o...", "..ooo..", ".orrro.", ".owwwo.", ".orrro.", "ooooooo", ".ooooo."],
  whirl: ["...llllll...", ".ll......ll.", "l...llll...l", "l.ll....l..l", "l.l..ll..l.l", ".l..l..l.l..", "..ll....l..."],
  wave: ["..www.....", ".w...w....", "w.....w..w"],
  sign: ["oooooooooo", "obbbbbbbbo", "obBBBBBBbo", "obbbbbbbbo", "oooooooooo", "....oo....", "....oo....", "...oooo..."],
  pine: ["....oo....", "...oQQo...", "..oQwQQo..", "...oQQo...", "..oQQQQo..", ".oQwQQQQo.", "..oQQQQo..", ".oQQQQQQo.", "oQwQQQQPPo", "oooooooooo", "....ob....", "....ob...."],
  iceberg: [".....oo.......", "....owwo......", "...owwIIo.oo..", "..owwwIIoowwo.", ".owwwIIIJwwIJo", "owwIIIIJJIIJJo", "oooooooooooooo"],
  igloo: ["....oooo....", "..oowwwwoo..", ".owwIwwIwwo.", "owwwwwwwwwwo", "oIwwIoooowIo", "owwwwonnowwo", "oIwwIonnoIwo", "oooooooooooo"],
  cactus: ["....oo....", "...oFFo...", ".o.oFFo...", "oFooFFo.o.", "oFFoFFooFo", ".oFFFFoFFo", "..oFFFFFo.", "...oFFoo..", "...oFFo...", "...oFFo...", "..oDDDDo..", ".oooooooo."],
  column: ["oooooooo", "oUUUUUVo", "oooooooo", ".oUUVVo.", ".oUUVVo.", ".oUUVVo.", ".oUUVo..", ".oUUVVo.", ".oUUVVo.", "oooooooo", "oUUUUUVo", "oooooooo"],
  arch: ["oooooooooooooo", "oUUUUUUUUUUUVo", "oooooooooooooo", ".oUVo....oUVo.", ".oUVo....oUVo.", ".oUVo....oUVo.", ".oUVo....oUVo.", ".oUVo....oUVo.", "oUUVVo..oUUVVo", "oooooo..oooooo"],
  dune: [".....oooo.......", "...ooddddoo.....", ".oodddddDDDoo...", "oddddDDDDDDDEEoo", "oooooooooooooooo"],
  volcano: [
    "..........tt..........",
    ".........tOt..........",
    "........oooooo........",
    ".......oOOtOOOo.......",
    "......oMOOOOOMMo......",
    ".....oMMMOOMMMMNo.....",
    "....oMMMMMOMMMMNNo....",
    "...oMxMMMMMOMMMMNNo...",
    "..oMxMMMMMMMOMMMMNNo..",
    ".oMxMMMMMMMMMMMMMMNNo.",
    "oMMMMMMMMMMMMMMMMMNNNo",
    "oooooooooooooooooooooo",
  ],
  gear: ["....oooo....", ".oo.oxxo.oo.", ".oxooxxooxo.", "..oxxxxxxo..", "ooxxxooxxxoo", "oxxxo..oxxxo", "oxxxo..oxxXo", "ooxxxooxxXoo", "..oxxxxxXo..", ".oxooXXooXo.", ".oo.oXXo.oo.", "....oooo...."],
  crystal: ["...oo...", "..oiao..", ".oiiaAo.", ".oiaaAo.", "oiiaaAAo", "oiaaaAAo", "oiaaaAAo", ".oaaAAo.", "..oaAo..", "...oo..."],
  fish: ["..oooo...o", ".oaaaaoooo", "oanaaaaaao", ".oAAAAoooo", "..oooo...o"],
  gull: ["oo.....oo", ".ono.ono.", "...ooo..."],
  anchor: [".....oo.....", "....oxxo....", "....oxxo....", ".....oo.....", "...oooooo...", ".....oo.....", ".....oo.....", ".o...oo...o.", "oxo..oo..oxo", ".oxo.oo.oxo.", "..oxxooxxo..", "...oooooo..."],
  campfire: [".....O......", "....OO......", "....OtO.O...", "...OttOOO...", "...OtttOO...", "...OtyttO...", "..obOttObo..", ".obbbooobbo.", "obbbBbbbBbbo", ".oooooooooo."],
  tent: ["......oo......", ".....orro.....", "....orrrRo....", "...orrrnRRo...", "..orrrrnnRRo..", ".orrrrnnnnRRo.", "orrrrrnnnnRRRo", "oooooooooooooo"],
  house: [".....oo.....", "....orro....", "...orrrRo...", "..orrrrrRo..", ".orrrrrrrRo.", "oooooooooooo", ".owwwwwwwwo.", ".owaawobbwo.", ".owAAwobbwo.", ".owwwwobbwo.", ".oooooooooo."],
  bridge: ["o..o..o..o..o..o", "oooooooooooooooo", "obbbbbbbbbbbbbbo", "oBBBBBBBBBBBBBBo", "oooooooooooooooo", ".o............o.", ".o............o."],
  mushroom: ["...oooo...", ".oorrwroo.", "orrrrrwrro", "owrrrrrrRo", "oooooooooo", "...owwo...", "...owwo...", "...oooo..."],
  maple: ["...oooooo...", ".ooOOtOOOoo.", "oOtOOOOOOROo", "oOOOOtOORROo", "oOOOOOORRRRo", ".oRROOORRRo.", "..oooboooo..", "....obbo....", "....obbo....", "...obbbbo..."],
  lantern: ["...oo...", "..oooo..", ".orrrro.", "orrtrrRo", "orttrrRo", "orrtrrRo", ".orrrro.", "..oooo..", "...oo..."],
  moon: ["..oooo....", ".oyyyoo...", "oyyyo.....", "oyyo......", "oyyo......", "oyyyo.....", ".oyyyoo.oo", "..oyyyyyo.", "...ooooo.."],
  shell: ["...oooo...", "..ocwcco..", ".occwcwco.", "occwccwcco", "ocwccwccCo", ".oCCoCCCo.", "...oooo..."],
  // 算法群岛的地标（landmarks.ts 用画图小工具拼的，自动描边）
  ...LANDMARKS,
};

/* ---------- 基础：网格 → SVG ---------- */

export function rowsToGrid(rows: Sprite): Grid {
  return rows.map((r) => [...r].map((ch) => (PAL[ch] ? ch : null)));
}

export function gridToSVG(grid: Grid, k: number, extra = ""): string {
  const h = grid.length;
  const w = Math.max(0, ...grid.map((r) => r.length));
  let out = "";
  grid.forEach((row, y) => {
    let x = 0;
    while (x < row.length) {
      const c = row[x];
      if (!c) {
        x++;
        continue;
      }
      let x2 = x;
      while (x2 < row.length && row[x2] === c) x2++;
      out += `<rect x="${x}" y="${y}" width="${x2 - x}" height="1" fill="${PAL[c] || c}"/>`;
      x = x2;
    }
  });
  return `<svg class="px" ${extra} width="${w * k}" height="${h * k}" viewBox="0 0 ${w} ${h}" shape-rendering="crispEdges" aria-hidden="true">${out}</svg>`;
}

export const empty = (w: number, h: number): Grid => Array.from({ length: h }, () => Array(w).fill(null));

/** 把一个精灵盖到网格上（map 可换色；出界忽略） */
export function stamp(grid: Grid, rows: Sprite, ox: number, oy: number, map?: ColorMap): void {
  rows.forEach((r, y) =>
    [...r].forEach((ch, x) => {
      const c = map ? map[ch] ?? ch : ch;
      if (PAL[c] && grid[oy + y] && ox + x >= 0 && ox + x < grid[0]!.length) grid[oy + y]![ox + x] = c;
    }),
  );
}

export const N8: [number, number][] = [
  [1, 0],
  [-1, 0],
  [0, 1],
  [0, -1],
  [1, 1],
  [-1, -1],
  [1, -1],
  [-1, 1],
];

/** 自动明暗：贴着描边的右下内侧压暗一档、左上内侧提亮一档，图标立刻有体积 */
export function shade(grid: Grid): Grid {
  const isO = (x: number, y: number) => {
    const c = grid[y]?.[x];
    return !c || c === "o";
  };
  return grid.map((row, y) =>
    row.map((c, x) => {
      if (!c || c === "o") return c;
      const br = isO(x + 1, y) || isO(x, y + 1);
      const tl = isO(x - 1, y) || isO(x, y - 1);
      if (br && !tl && DARK[c]) return DARK[c]!;
      if (tl && !br && LITE[c]) return LITE[c]!;
      return c;
    }),
  );
}

export const spriteGrid = (name: string): Grid => shade(rowsToGrid(ICONS[name] ?? DECOR[name] ?? []));

const iconCache = new Map<string, string>();

/** 图标精灵 → SVG（带缓存）。map 换色：例如樱花树是枫树换色 */
export function icon(name: string, k = 2, map?: ColorMap): string {
  const key = `${name}|${k}|${map ? Object.entries(map).map(([a, b]) => a + ">" + b).join(",") : ""}`;
  const hit = iconCache.get(key);
  if (hit) return hit;
  let g = spriteGrid(name);
  if (map) g = g.map((r) => r.map((c) => (c && map[c]) || c));
  const svg = gridToSVG(g, k);
  iconCache.set(key, svg);
  return svg;
}
