/** 头像：上传过就显示图片，否则显示名字的第一个字（和以前一样） */
export function Avatar({ src, name, size, className = "" }: { src?: string | null; name: string; size?: number; className?: string }) {
  const style = size ? { width: size, height: size, fontSize: Math.round(size * 0.42) } : undefined;
  if (src) return <img className={`avatar avatar-img ${className}`} src={src} alt="" style={style} />;
  return (
    <span className={`avatar ${className}`} aria-hidden="true" style={style}>
      {name.replace(/^@/, "").slice(0, 1).toUpperCase()}
    </span>
  );
}

/** 选一张图片：裁成正中间的正方形、缩到 460px，转成 JPEG 的 base64（不带 data: 前缀） */
export async function squareImage(file: File, px = 460): Promise<string> {
  const bmp = await createImageBitmap(file);
  const side = Math.min(bmp.width, bmp.height);
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = Math.min(px, side);
  const ctx = canvas.getContext("2d")!;
  ctx.drawImage(bmp, (bmp.width - side) / 2, (bmp.height - side) / 2, side, side, 0, 0, canvas.width, canvas.height);
  bmp.close();
  return canvas.toDataURL("image/jpeg", 0.88).replace(/^data:[^,]*,/, "");
}
