import { useState } from "react";
import { pyCall } from "./pyRunner";

/**
 * Ants 试玩面板（故事 3.3）：蚂蚁大战蜜蜂的棋盘，用编辑器里现在的 ants.py 运行，只展示，不判题。
 * 流程和官方 gui.py 一样：GameState.simulate() 是生成器，每一回合先让蚂蚁行动、再让蜜蜂行动；
 * 两回合之间可以放置、移走蚂蚁。只有学员标了 implemented = True 的蚂蚁才出现在可选列表里。
 * 一局的状态留在 Python 里；改了代码以后要开新一局。官方的动画和音效不做，改成每回合的事件记录。
 */

const SETUP = `
import json
import ants, ants_plans

_g = {"gs": None, "game": None, "result": None, "events": [], "names": {}}

def _who(x):
    name = getattr(x, "name", None) or type(x).__name__
    p = getattr(x, "place", None)
    if p is not None and getattr(p, "name", "").count("_") == 2:
        _, r, c = p.name.split("_")
        return f"{name}（第 {int(r) + 1} 条隧道第 {int(c) + 1} 格）"
    return name

def _wrap_reduce(f):
    def inner(self, amount):
        before = self.health
        who = _who(self)
        out = f(self, amount)
        _g["events"].append({"kind": "hit", "id": self.id, "text": f"{who} 生命 {before:g} → {self.health:g}", "bee": isinstance(self, ants.Bee)})
        if self.health <= 0:
            _g["events"].append({"kind": "dead", "id": self.id, "text": f"{who} 被消灭", "bee": isinstance(self, ants.Bee)})
        return out
    return inner

# 子类（蜂王、蚁后等）的 reduce_health 都会调 super()，只包基类就够了
ants.Insect.reduce_health = _wrap_reduce(ants.Insect.reduce_health)
ants.GameState.display_notification = staticmethod(lambda m: _g["events"].append({"kind": "note", "text": str(m)}))
ants.GameState.play_win_sound = classmethod(lambda cls: None)
for _cls in (ants.Boss, ants.LaserAnt):
    _cls.play_sound_effect = classmethod(lambda cls: None)

_PLANS = {
    "test": ("make_test_assault_plan", 1),
    "easy": ("make_easy_assault_plan", 2),
    "normal": ("make_normal_assault_plan", 4),
    "hard": ("make_hard_assault_plan", 4),
    "extra-hard": ("make_extra_hard_assault_plan", 4),
}

def _ins(x):
    if x is None:
        return None
    d = {"id": x.id, "name": getattr(x, "name", None) or type(x).__name__, "kind": type(x).__name__, "health": x.health, "full": getattr(x, "full_health", x.health)}
    inner = getattr(x, "ant_contained", None)
    if inner is not None:
        d["inner"] = _ins(inner)
    return d

def _snap():
    gs = _g["gs"]
    rows, cols = gs.dimensions
    grid = []
    for r in range(rows):
        row = []
        for c in range(cols):
            p = gs.places.get(f"tunnel_{r}_{c}") or gs.places.get(f"water_{r}_{c}")
            if p is None:
                row.append(None)
                continue
            row.append({"wet": isinstance(p, ants.Water), "ant": _ins(p.ant), "bees": [_ins(b) for b in p.bees]})
        grid.append(row)
    types = [{"name": n, "cost": t.food_cost, "kind": t.__name__} for n, t in gs.ant_types.items()]
    ev, _g["events"] = _g["events"], []
    return json.dumps({"grid": grid, "food": gs.food, "time": gs.time, "hive": len(gs.beehive.bees), "types": types, "result": _g["result"], "events": ev})

def _advance():
    r = next(_g["game"])
    if r is True or r is False:
        _g["result"] = "win" if r else "lose"
    return r

def ants_new(level, water, food):
    plan_fn, tunnels = _PLANS.get(level, _PLANS["normal"])
    plan = getattr(ants_plans, plan_fn)(ants)
    layout = ants.wet_layout if water else ants.dry_layout
    _g["gs"] = ants.GameState(ants.Hive(plan), ants.ant_types(), layout, (tunnels, 10), food)
    _g["game"] = _g["gs"].simulate()
    _g["result"] = None
    _g["events"] = []
    _advance()
    return _snap()

def _need():
    if _g["gs"] is None:
        raise RuntimeError("代码改过了，请点「新一局」重新开始")

def ants_deploy(r, c, name):
    _need()
    gs = _g["gs"]
    place = f"tunnel_{r}_{c}" if f"tunnel_{r}_{c}" in gs.places else f"water_{r}_{c}"
    try:
        gs.deploy_ant(place, name)
    except Exception as e:
        _g["events"].append({"kind": "note", "text": f"不能放在这里：{type(e).__name__}: {e}"})
    return _snap()

def ants_remove(r, c):
    _need()
    gs = _g["gs"]
    place = f"tunnel_{r}_{c}" if f"tunnel_{r}_{c}" in gs.places else f"water_{r}_{c}"
    gs.remove_ant(place)
    return _snap()

def ants_turn():
    """一回合：蚂蚁行动（时间加 1），蜜蜂行动，然后蜂巢放出下一波蜜蜂，停在放蚂蚁的时候"""
    _need()
    for _ in range(2):
        if _g["result"] is None:
            _advance()
    return _snap()
`;

interface Insect {
  id: number;
  name: string;
  kind: string;
  health: number;
  full: number;
  inner?: Insect | null;
}
interface Cell {
  wet: boolean;
  ant: Insect | null;
  bees: Insect[];
}
interface Snap {
  grid: (Cell | null)[][];
  food: number;
  time: number;
  hive: number;
  types: { name: string; cost: number; kind: string }[];
  result: "win" | "lose" | null;
  events: { kind: "hit" | "dead" | "note"; id?: number; text: string; bee?: boolean }[];
}

const LEVELS = [
  { value: "test", label: "测试（1 条隧道）" },
  { value: "easy", label: "简单（2 条隧道）" },
  { value: "normal", label: "普通（4 条隧道）" },
  { value: "hard", label: "困难" },
  { value: "extra-hard", label: "极难" },
];

/** 每种蚂蚁的中文名（官方名字放在括号里） */
const ANT_TEXT: Record<string, string> = {
  Harvester: "采集蚁",
  Thrower: "投掷蚁",
  Short: "近投蚁",
  Long: "远投蚁",
  Fire: "火蚁",
  Wall: "墙蚁",
  Hungry: "饥饿蚁",
  Protector: "护卫蚁",
  Bodyguard: "护卫蚁",
  Tank: "坦克蚁",
  Queen: "蚁后",
  Scuba: "潜水蚁",
  Slow: "减速蚁",
  Scary: "恐吓蚁",
  Ninja: "忍者蚁",
  Laser: "激光蚁",
};
const BEE_TEXT: Record<string, string> = { Bee: "蜜蜂", Wasp: "黄蜂", Boss: "蜂王" };
const antLabel = (n: string) => (ANT_TEXT[n] ? `${ANT_TEXT[n]}（${n}）` : n);

export function AntsPlay({ files }: { files: Record<string, string> }) {
  const [level, setLevel] = useState("easy");
  const [water, setWater] = useState(false);
  const [snap, setSnap] = useState<Snap | null>(null);
  const [pick, setPick] = useState<string | null>(null);
  const [removing, setRemoving] = useState(false);
  const [log, setLog] = useState<{ turn: number; lines: Snap["events"] }[]>([]);
  const [hit, setHit] = useState<Set<number>>(new Set());
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const run = async (code: string, args: unknown, fresh = false) => {
    setBusy(true);
    setError(null);
    try {
      const r = await pyCall<Snap>({ folder: "ants", files, setup: SETUP, code, args });
      if (r.fresh && !fresh) {
        setSnap(null);
        throw new Error("代码改过了，请点「新一局」重新开始。");
      }
      const s = r.result;
      setSnap(s);
      setHit(new Set(s.events.filter((e) => e.kind === "hit" && e.id !== undefined).map((e) => e.id!)));
      if (s.events.length) setLog((l) => [{ turn: s.time, lines: s.events }, ...l].slice(0, 30));
      return s;
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
      return null;
    } finally {
      setBusy(false);
    }
  };

  const start = async () => {
    setLog([]);
    setPick(null);
    setRemoving(false);
    await run("ants_new(_a['level'], _a['water'], _a['food'])", { level, water, food: level === "test" ? 10 : 2 }, true);
  };

  const clickCell = (r: number, c: number) => {
    if (!snap || snap.result || busy) return;
    if (removing) void run("ants_remove(_a['r'], _a['c'])", { r, c });
    else if (pick) void run("ants_deploy(_a['r'], _a['c'], _a['name'])", { r, c, name: pick });
  };

  const cols = snap?.grid[0]?.length ?? 10;
  return (
    <div className="ide-hog ide-ants">
      <div className="ide-hog-bar">
        <label>
          难度
          <select className="ide-select" value={level} onChange={(e) => setLevel(e.target.value)} disabled={busy}>
            {LEVELS.map((l) => (
              <option key={l.value} value={l.value}>
                {l.label}
              </option>
            ))}
          </select>
        </label>
        <label className="ide-hog-check">
          <input type="checkbox" checked={water} onChange={(e) => setWater(e.target.checked)} disabled={busy} />
          有水的地图
        </label>
        <button className="ide-btn" onClick={() => void start()} disabled={busy}>
          新一局
        </button>
        <span className="ide-muted">用的是编辑器里现在的 ants.py；只展示，不判题</span>
      </div>
      {!snap && !busy && <p className="ide-muted">点「新一局」用你写的 ants.py 开一局。选一种蚂蚁，再点隧道里的格子放下去；点「下一回合」让蚂蚁和蜜蜂各行动一次。蜜蜂从右边的蜂巢出发，走到最左边就输了。</p>}
      {busy && <span className="ide-muted">运行中…（第一次要下载 Python 运行环境，稍等）</span>}

      {snap && (
        <>
          <div className="ide-ants-stats">
            <span>
              食物 <strong>{snap.food}</strong>
            </span>
            <span>
              回合 <strong>{snap.time}</strong>
            </span>
            <span>
              蜂巢里还有 <strong>{snap.hive}</strong> 只
            </span>
            {snap.result ? (
              <span className={`ide-ants-result ${snap.result === "win" ? "is-win" : "is-lose"}`}>{snap.result === "win" ? "蜜蜂全部被消灭，蚂蚁赢了！" : "蜜蜂到达了蚁巢，蚂蚁输了。"}</span>
            ) : (
              <button className="ide-btn" onClick={() => void run("ants_turn()", null)} disabled={busy}>
                下一回合
              </button>
            )}
          </div>

          <div className="ide-ants-pick" role="group" aria-label="选择蚂蚁">
            {snap.types.length === 0 && <span className="ide-muted">还没有可用的蚂蚁：把蚂蚁类的 implemented 改成 True 后才会出现在这里。</span>}
            {snap.types.map((t) => (
              <button
                key={t.name}
                className={`ide-chip${pick === t.name && !removing ? " on" : ""}`}
                disabled={t.cost > snap.food || !!snap.result}
                onClick={() => (setPick(t.name), setRemoving(false))}
                title={`需要 ${t.cost} 份食物`}
              >
                {antLabel(t.name)} · {t.cost}
              </button>
            ))}
            {snap.types.length > 0 && (
              <button className={`ide-chip${removing ? " on" : ""}`} onClick={() => setRemoving(!removing)} disabled={!!snap.result}>
                移走蚂蚁
              </button>
            )}
          </div>

          <div className="ide-ants-board" style={{ gridTemplateColumns: `40px repeat(${cols}, minmax(52px, 1fr)) 64px` }}>
            {snap.grid.map((row, r) => (
              <Row key={r} r={r} row={row} hive={snap.hive} hit={hit} onClick={clickCell} clickable={!!(pick || removing) && !snap.result} />
            ))}
          </div>

          {log.length > 0 && (
            <ol className="ide-hog-log">
              {log.map((g, i) =>
                g.lines.map((l, j) => (
                  <li key={`${i}-${j}`} className={l.kind === "dead" ? "is-dead" : undefined}>
                    <span className="ide-hog-who">回合 {g.turn}</span>
                    {l.text}
                  </li>
                )),
              )}
            </ol>
          )}
        </>
      )}
      {error && <pre className="ide-error ide-pre">{error}</pre>}
    </div>
  );
}

function Row({ r, row, hive, hit, onClick, clickable }: { r: number; row: (Cell | null)[]; hive: number; hit: Set<number>; onClick: (r: number, c: number) => void; clickable: boolean }) {
  return (
    <>
      <div className="ide-ants-base" title="蚁巢">
        蚁巢
      </div>
      {row.map((cell, c) =>
        cell ? (
          <button
            key={c}
            className={`ide-ants-cell${cell.wet ? " is-wet" : ""}${clickable ? " is-clickable" : ""}`}
            onClick={() => onClick(r, c)}
            aria-label={`第 ${r + 1} 条隧道第 ${c + 1} 格${cell.wet ? "（水）" : ""}${cell.ant ? `，${antLabel(cell.ant.name)}` : ""}${cell.bees.length ? `，${cell.bees.length} 只蜜蜂` : ""}`}
          >
            {cell.ant && <Bug x={cell.ant} hit={hit} />}
            {cell.ant?.inner && <Bug x={cell.ant.inner} hit={hit} small />}
            {cell.bees.map((b) => (
              <Bug key={b.id} x={b} hit={hit} bee />
            ))}
          </button>
        ) : (
          <span key={c} />
        ),
      )}
      <div className="ide-ants-hive" title="蜂巢">
        {r === 0 ? `蜂巢 ${hive}` : ""}
      </div>
    </>
  );
}

function Bug({ x, hit, bee, small }: { x: Insect; hit: Set<number>; bee?: boolean; small?: boolean }) {
  const text = bee ? (BEE_TEXT[x.name] ?? x.name) : (ANT_TEXT[x.name] ?? x.name);
  return (
    <span className={`ide-ants-bug${bee ? " is-bee" : ""}${small ? " is-small" : ""}${hit.has(x.id) ? " is-hit" : ""}`} title={`${bee ? x.name : antLabel(x.name)}，生命 ${x.health}/${x.full}`}>
      {text}
      <i>{Number.isInteger(x.health) ? x.health : x.health.toFixed(1)}</i>
    </span>
  );
}
