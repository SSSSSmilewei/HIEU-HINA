import { navigate } from "../router";
import { useCourse } from "../courseData";
import { useCourseIslands } from "../adventure/useCourseIslands";
import { WorldMap } from "../adventure/WorldMap";
import { pixelSwitch } from "../pixel/skin";
import { ErrorBox, Skeleton, useTitle } from "../ui";

/**
 * 学习线的探险世界（/courses/:slug/world）：一门课一片海域，一章一座岛。
 * 进度和深海地图用同一套真实数据（已完成标记、OJ 通过记录、测验成绩）。
 * 课程页「开始学习」带换场动画进来；这里「回到课程」带换场动画出去。
 */
export function CourseWorldPage({ slug }: { slug: string }) {
  const { pkg, pkgError, state, reload } = useCourse(slug);
  useTitle(pkg ? `${pkg.title} · 探险` : "探险");
  const { islands, biome } = useCourseIslands(slug, pkg, state?.done);

  if (pkgError)
    return (
      <div className="page">
        <ErrorBox error={pkgError} onRetry={reload} />
      </div>
    );
  if (!pkg || !islands)
    return (
      <div className="page" aria-busy="true">
        <Skeleton h={420} />
      </div>
    );

  return (
    <WorldMap
      worldKey={`course:${slug}`}
      title={worldTitle(slug, pkg.title, biome)}
      subtitle={pkg.title}
      biome={biome}
      islands={islands}
      exitLabel="回到课程"
      onExit={(el) => pixelSwitch(false, el, () => navigate(`/courses/${slug}`))}
    />
  );
}

/** 世界名：三门 CS61 各有专名，其余课程按地貌取名 */
const WORLD_OF_COURSE: Record<string, string> = { cs61a: "函数浅滩", cs61b: "冰川峡湾", cs61c: "熔岩工坊" };
const WORLD_OF_BIOME: Record<string, string> = { tropic: "热带群岛", ice: "冰川峡湾", lava: "熔岩工坊", dune: "沙丘遗迹", autumn: "秋枫小径", sakura: "樱花湾", night: "月夜群岛" };
function worldTitle(slug: string, title: string, biome: string): string {
  const code = title.split(/[：:（(]/)[0]!.trim().replace(/^CS\s*(\d)/, "CS $1");
  return `${code} · ${WORLD_OF_COURSE[slug] ?? WORLD_OF_BIOME[biome] ?? "探险世界"}`;
}
