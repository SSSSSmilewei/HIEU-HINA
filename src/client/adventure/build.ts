/**
 * 学习线的数据 → 探险世界的岛。
 *   buildCourseIslands  课程包的模块 → 岛（groupIslands 的合并规则），进度用真实数据
 * （算法试炼的群岛另有一套：archipelago.ts / ArchipelagoMap / IslandQuestMap，九座岛全部开放，2026-12-11）
 * 不发明数值：关卡状态只来自「已完成」标记、OJ 通过记录、测验成绩。
 */
import { hasLevels } from "../../shared/levels";
import { hashSeed } from "../pixel/gen";
import { groupIslands, isBigKind, placeScene, type AdvIsland, type AdvItem, type IslandPlan } from "./model";
import type { SeaMap, SeaModule, SeaNode } from "../seaMap";

/** 学习线：一个关卡一个点；项目（城堡）在有闯关的课上直接通到闯关地图 */
function courseItem(course: string, node: SeaNode, moduleIdx: number): AdvItem {
  const href = node.kind === "project" && hasLevels(course) ? `/courses/${course}/map` : node.href;
  return {
    id: node.id,
    title: node.title,
    kind: node.kind,
    optional: node.optional,
    state: node.status === "done" ? "done" : "open",
    href,
    sub: node.progress ? `已通过 ${node.progress.solved} / ${node.progress.total} 题` : undefined,
    moduleIdx,
  };
}

export interface CourseIslandInput {
  course: string;
  modules: SeaModule[];
  map: SeaMap;
  biome: string;
}

/** 一座岛最多放多少个主线关卡；超过就拆成几座（9–10 个时不拆，场景拉高一排放下） */
export const SPLIT_OVER = 10;
const PART = ["一", "二", "三", "四", "五", "六"];
const isMain = (it: AdvItem) => !it.optional && !isBigKind(it.kind);

/** 主线太多的一章拆成几座岛：主线按顺序均分，选学跟着它前面的主线走，项目 / 考试放最后一座 */
export function splitItems(items: AdvItem[]): AdvItem[][] {
  const mains = items.filter(isMain).length;
  if (mains <= SPLIT_OVER) return [items];
  const parts = Math.ceil(mains / 8);
  const per = Math.ceil(mains / parts);
  const out: AdvItem[][] = Array.from({ length: parts }, () => []);
  let seen = 0;
  for (const it of items) {
    if (isBigKind(it.kind) && !it.optional) out[parts - 1]!.push(it);
    else if (isMain(it)) out[Math.min(parts - 1, Math.floor(seen++ / per))]!.push(it);
    else out[Math.min(parts - 1, Math.floor(Math.max(0, seen - 1) / per))]!.push(it);
  }
  return out.filter((p) => p.length);
}

/**
 * 一座岛的「下一关」：先找没完成的主线；主线都完成了才轮到项目 / 考试。
 * （原来取第一个没完成的必做，考试排在讲座前面时会选中考试：主线路全亮、「下一关」指向灰着的 Boss）
 */
export function pickNext(items: AdvItem[]): string | undefined {
  const undone = (it: AdvItem) => !it.optional && it.state !== "done";
  return (items.find((it) => isMain(it) && undone(it)) ?? items.find(undone))?.id;
}

/** 学习线：分岛 → 每座岛一个场景。nextId 用来点亮主线路和「下一关」 */
export function buildCourseIslands({ course, modules, map, biome }: CourseIslandInput): AdvIsland[] {
  const plans: IslandPlan[] = groupIslands(
    modules.map((m) => ({ id: m.id, title: m.title, items: m.items.map((it) => ({ kind: it.kind, optional: !!it.optional, title: it.title })) })),
  );

  const globalNext = map.next?.id;
  const out: AdvIsland[] = [];
  for (const plan of plans) {
    const all: AdvItem[] = [];
    plan.modules.forEach((m, mi) => {
      const week = map.weeks.find((w) => w.id === m.id) ?? map.weeks.find((w) => w.title === m.title);
      (week?.nodes ?? []).forEach((n) => all.push(courseItem(course, n, mi)));
    });
    const topic = plan.title.replace(/^第\s*\d+\s*岛\s*·\s*/, "");
    const parts = splitItems(all);
    parts.forEach((items, part) => {
      // Boss（测验）在岛上还有别的必做没完成时灰着（只是视觉建议，不锁内容）
      for (const it of items) {
        if (it.state === "done") continue;
        if (it.id === globalNext) it.state = "next";
        if (it.kind === "exam" && items.some((o) => o.id !== it.id && !o.optional && o.state !== "done" && o.kind !== "exam")) it.state = "locked";
      }
      const nextId = pickNext(items);
      // 全局下一关落在灰着的 Boss 上时，把「下一关」挪到这座岛第一个没完成的主线上
      if (items.some((it) => it.id === globalNext && it.state === "locked")) {
        const n = items.find((it) => it.id === nextId);
        if (n && n.state !== "done") n.state = "next";
      }
      const requiredDone = items.filter((it) => !it.optional).every((it) => it.state === "done");
      const idx = out.length;
      const seed = hashSeed(part ? `${course}:${plan.index}:${part}` : `${course}:${plan.index}`);
      const layout = placeScene(items, seed, biome, nextId, { mirror: idx % 2 === 1 });
      const suffix = parts.length > 1 ? `（${PART[part] ?? part + 1}）` : "";
      out.push({ id: part ? `${plan.index}-${part}` : `${plan.index}`, title: `第 ${idx + 1} 岛 · ${topic}${suffix}`, range: plan.range, items, layout, doneAll: requiredDone, nextId });
    });
  }
  return out;
}
