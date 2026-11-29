import { SHAPES } from "../shapes";

/** 会变形状的加载图形（Material 3 Expressive）：边转边在波浪边、五边、太阳、四瓣之间变形；系统要求减少动态效果时只转不变形 */
export function MorphLoader({ size = 40, label = "正在加载" }: { size?: number; label?: string }) {
  return (
    <svg className="md-loader" width={size} height={size} viewBox="0 0 100 100" role="img" aria-label={label}>
      <path d={SHAPES.cookie9} />
    </svg>
  );
}
