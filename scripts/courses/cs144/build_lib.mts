/**
 * 课程包构建共享库：从 meta.json（课程元信息）、结构定义（modules/items）、
 * videos.json（视频源）、practice-*.json（练手题）生成 content/courses/<slug>/course.json。
 *
 * 用法（在仓库根目录）：npx tsx scripts/courses/<slug>/build.mts
 * 输出通过 CoursePackage（hiana-course@1）校验，页面正文由 content/courses/<slug>/<id>.md 提供
 * （构建产物 scripts/courses.mjs 负责拷贝，本脚本只生成 course.json）。
 */
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { parsePackage, type Link, type Practice } from "../../../src/shared/package.ts";

export const ROOT = fileURLToPath(new URL("../../../", import.meta.url));

export interface VideoDef {
  /** 条目 id */
  id: string;
  /** B 站链接（国内能播的主源） */
  bilibili?: Link;
  /** 其他源（YouTube 官方等） */
  extra?: Link[];
}

export function loadMeta(slug: string) {
  const dir = join(ROOT, "scripts/courses", slug);
  return JSON.parse(readFileSync(join(dir, "meta.json"), "utf8"));
}

export function loadVideos(slug: string): Record<string, Link[]> {
  const file = join(ROOT, "scripts/courses", slug, "videos.json");
  if (!existsSync(file)) return {};
  const defs = JSON.parse(readFileSync(file, "utf8")) as VideoDef[];
  const out: Record<string, Link[]> = {};
  for (const d of defs) {
    const list: Link[] = [];
    if (d.bilibili) list.push(d.bilibili);
    if (d.extra) list.push(...d.extra);
    out[d.id] = list;
  }
  return out;
}

/** 读 practice-<pageId>.json；没有返回空数组 */
export function loadPractice(slug: string, pageId: string): Practice[] {
  const file = join(ROOT, "scripts/courses", slug, `practice-${pageId}.json`);
  if (!existsSync(file)) return [];
  return JSON.parse(readFileSync(file, "utf8"));
}

export interface ItemDef {
  id: string;
  kind: string;
  title: string;
  periods: number;
  /** 讲义页（站内正文），如 ["lec01"] */
  pages?: { id: string; title: string }[];
  links?: Link[];
  videos?: boolean; // 从 videos.json 补充
  practice?: boolean; // 从 practice-<id>.json 合并
  optional?: boolean;
}

export interface ModuleDef {
  id: string;
  title: string;
  items: ItemDef[];
}

export interface BuildInput {
  slug: string;
  meta: Record<string, unknown>;
  modules: ModuleDef[];
}

export function buildCourse(input: BuildInput) {
  const { slug, meta } = input;
  const videos = loadVideos(slug);

  const modules = input.modules.map((m) => ({
    id: m.id,
    title: m.title,
    items: m.items.map((it) => {
      const item: Record<string, unknown> = {
        id: it.id,
        kind: it.kind,
        title: it.title,
        periods: it.periods,
        pages: it.pages ?? [],
        videos: [...(videos[it.id] ?? [])],
        links: it.links ?? [],
        practice: it.practice === false ? [] : loadPractice(slug, it.id),
      };
      if (it.optional) item.optional = true;
      return item;
    }),
  }));

  const pkg = {
    format: "hiana-course@1",
    slug,
    title: meta.title,
    titleEn: meta.titleEn,
    category: meta.category,
    provider: meta.provider,
    instructors: meta.instructors,
    language: meta.language,
    prerequisites: meta.prerequisites,
    difficulty: meta.difficulty,
    hours: meta.hours,
    summary: meta.summary,
    tags: meta.tags,
    license: meta.license,
    intro: meta.intro,
    links: meta.links,
    modules,
  };

  const r = parsePackage(pkg);
  if (!r.ok) {
    console.error(`course.json 校验失败：\n${r.errors.join("\n")}`);
    process.exit(1);
  }
  const out = join(ROOT, "content/courses", slug, "course.json");
  writeFileSync(out, JSON.stringify(r.pkg, null, 1) + "\n");
  const items = modules.flatMap((m: { items: unknown[] }) => m.items).length;
  const practice = modules.flatMap((m: { items: { practice: Practice[] }[] }) => m.items).reduce((n: number, it: { practice: Practice[] }) => n + it.practice.length, 0);
  const videosCount = modules.flatMap((m: { items: { videos: Link[] }[] }) => m.items).reduce((n: number, it: { videos: Link[] }) => n + it.videos.length, 0);
  console.log(`✓ ${slug}/course.json 生成：${modules.length} 个模块、${items} 个条目、${practice} 道练手题、${videosCount} 个视频源`);
  console.log(`  写入 ${out}`);
}
