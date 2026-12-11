import { Prose } from "./Prose";

/**
 * 公告正文：按 Markdown 渲染（和讲义同一条管线：代码高亮、KaTeX、DOMPurify 净化），
 * 单独一行的 ![说明](地址) 由渲染器原生处理。
 */
export function NoticeBody({ text, className, style }: { text: string; className?: string; style?: React.CSSProperties }) {
  return (
    <div style={style}>
      <Prose className={`prose md-inline${className ? ` ${className}` : ""}`} source={text} />
    </div>
  );
}

/** 不含图片的纯文字摘要，用于折叠预览。 */
const IMG_LINE = /^!\[([^\]]*)\]\((https:\/\/[^)\s]+)\)$/;

export function plainBody(text: string) {
  return text
    .split("\n")
    .filter((l) => !IMG_LINE.test(l.trim()))
    .join("\n");
}

/** 压缩到长边 ≤ 1600px 的 JPEG（PNG 透明图保持 PNG），返回 base64。 */
export async function compressImage(file: File): Promise<string> {
  const bmp = await createImageBitmap(file);
  const scale = Math.min(1, 1600 / Math.max(bmp.width, bmp.height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(bmp.width * scale);
  canvas.height = Math.round(bmp.height * scale);
  canvas.getContext("2d")?.drawImage(bmp, 0, 0, canvas.width, canvas.height);
  const type = file.type === "image/png" ? "image/png" : "image/jpeg";
  const blob = await new Promise<Blob | null>((r) => canvas.toBlob(r, type, 0.85));
  if (!blob) throw new Error("无法处理这张图片");
  const buf = new Uint8Array(await blob.arrayBuffer());
  let bin = "";
  for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode(...buf.subarray(i, i + 0x8000));
  return btoa(bin);
}
