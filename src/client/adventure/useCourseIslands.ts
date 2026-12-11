import { useEffect, useMemo, useState } from "react";
import type { CoursePackage } from "../../shared/package";
import { api } from "../api";
import { loadOjIndex, type OjAssignmentBrief } from "../ojIndex";
import { courseBiome } from "../pixel/palette";
import { buildSeaMap, type SeaExam } from "../seaMap";
import { useMe } from "../session";
import { buildCourseIslands } from "./build";
import type { AdvIsland } from "./model";

/**
 * 一门课的岛（一章 = 一座岛）和完成情况。课程页的章节进度和探险世界都用这一份，
 * 数字才对得上：已完成标记、作业的 OJ 通过记录、测验成绩一起算。
 */
export function useCourseIslands(slug: string, pkg: CoursePackage | null | undefined, done: Record<string, number> | undefined): { islands: AdvIsland[] | null; biome: string } {
  const { me } = useMe();
  const [assignments, setAssignments] = useState<OjAssignmentBrief[]>([]);
  const [solved, setSolved] = useState<Set<string>>(new Set());
  const [exams, setExams] = useState<SeaExam[]>([]);

  useEffect(() => {
    let alive = true;
    void loadOjIndex().then((ix) => alive && setAssignments(ix.assignments.filter((a) => a.course === slug)));
    void api<{ exams: { id: string; item?: string; mine: { passed: boolean } | null }[] }>(`/api/exams?course=${encodeURIComponent(slug)}`).then(
      (r) => alive && setExams(r.exams.map((e) => ({ id: e.id, item: e.item, passed: !!e.mine?.passed }))),
      () => undefined,
    );
    if (me.role)
      void api<{ solved: { problem: string }[] }>(`/api/oj/solved?prefix=${encodeURIComponent(`${slug}/`)}`).then(
        (r) => alive && setSolved(new Set(r.solved.map((s) => s.problem))),
        () => undefined,
      );
    return () => {
      alive = false;
    };
  }, [slug, me.role]);

  const biome = courseBiome(slug, (pkg as { mapBiome?: string } | null | undefined)?.mapBiome);
  const islands = useMemo(() => {
    if (!pkg) return null;
    const map = buildSeaMap({ course: slug, modules: pkg.modules, done: done ?? {}, solved, assignments, exams });
    return buildCourseIslands({ course: slug, modules: pkg.modules, map, biome });
  }, [pkg, slug, done, solved, assignments, exams, biome]);
  return { islands, biome };
}
