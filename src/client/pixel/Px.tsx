/**
 * 像素素材的 React 封装：<Px…> 系列。SVG 字符串在 gen.ts 里算好并缓存，
 * 这里只负责把它塞进 DOM；同一个精灵反复渲染不会重复计算。
 */
import { useEffect, useState } from "react";
import { BIOME } from "./palette";
import { cloud, hashSeed, island, label, node, road, seaTile, text, type NodeFace, type NodeState, type TextStyle } from "./gen";
import { icon } from "./sprites";

/** dangerouslySetInnerHTML 的小包裹：SVG 都是本库生成的，没有外部输入 */
function Raw({ html, className, style, ...rest }: { html: string; className?: string; style?: React.CSSProperties } & React.HTMLAttributes<HTMLSpanElement>) {
  return <span className={className} style={{ display: "inline-block", ...style }} dangerouslySetInnerHTML={{ __html: html }} {...rest} />;
}

export function PxIcon({ name, k = 2, map }: { name: string; k?: number; map?: Record<string, string> }) {
  return <Raw html={icon(name, k, map)} />;
}

export function PxNode({ icon: ic, state, k = 2, size = 26, face }: { icon: string; state: NodeState; k?: number; size?: number; face?: NodeFace }) {
  return <Raw html={node(ic, state, k, size, undefined, face)} />;
}

export function PxIsland({ w, h, seed, biome, k = 3, map }: { w: number; h: number; seed: number | string; biome: string; k?: number; map?: Record<string, string> }) {
  const s = typeof seed === "string" ? hashSeed(seed) : seed;
  return <Raw html={island(w, h, s, biome, k, map)} />;
}

export function PxCloud({ w, h, seed, tone, k = 3 }: { w: number; h: number; seed: number | string; tone: string; k?: number }) {
  const s = typeof seed === "string" ? hashSeed(seed) : seed;
  return <Raw html={cloud(w, h, s, tone, k)} />;
}

export function PxRoad({ pts, w, h, lit, k = 3 }: { pts: [number, number][]; w: number; h: number; lit: boolean; k?: number }) {
  return <Raw html={road(pts, w, h, lit, k)} />;
}

/** 海面背景样式（平铺贴图） */
export function seaStyle(biome: string): React.CSSProperties {
  const B = BIOME[biome] ?? BIOME.tropic!;
  return { backgroundColor: B.seaBg, backgroundImage: seaTile(3, B.sea), backgroundSize: "96px 96px", imageRendering: "pixelated" };
}

/** 像素字（要用字体在画布上描点，异步出结果） */
export function PxText({ str, opts }: { str: string; opts?: TextStyle }) {
  const [html, setHtml] = useState("");
  const key = `${str}|${JSON.stringify(opts ?? {})}`;
  useEffect(() => {
    let alive = true;
    text(str, opts).then((h) => alive && setHtml(h));
    return () => {
      alive = false;
    };
  }, [key]); // eslint-disable-line react-hooks/exhaustive-deps
  return <Raw html={html} />;
}

/** 横幅（字和布条一起画，异步） */
export function PxLabel({ str, opts }: { str: string; opts?: { k?: number; color?: string; style?: string; fill?: string; fill2?: string; shadow?: string; size?: number; padX?: number } }) {
  const [html, setHtml] = useState("");
  const key = `${str}|${JSON.stringify(opts ?? {})}`;
  useEffect(() => {
    let alive = true;
    label(str, opts).then((h) => alive && setHtml(h));
    return () => {
      alive = false;
    };
  }, [key]); // eslint-disable-line react-hooks/exhaustive-deps
  return <Raw html={html} />;
}
