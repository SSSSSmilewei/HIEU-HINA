import { useEffect, useRef, useState } from "react";
import { api } from "../api";
import { usePrefs } from "../prefs";
import { type CustomFont, type CustomPalette, type FontSlot, LIB_CSS, parsePalette } from "../theme";
import { Dialog, Seg, useDialogClose, useToast } from "../ui";

/**
 * 字体库、配色库的搜索对话框（Material You 第 15 步）。
 * 目录和文件都经本站转发（src/worker/api/library.ts），国内能打开网站就能用；外网暂时拿不到时提示，不影响现在的字体和配色。
 */

interface LibFont {
  source: "fontsource" | "cn";
  id: string;
  family: string;
  label: string;
  category: string;
  cjk: boolean;
  license: string;
}
interface FontDetail {
  family: string;
  label: string;
  license: string;
  css: string[];
}

const PREVIEW = "海纳百川，有容乃大 The quick brown fox 0123";
const CODE_PREVIEW = "if (a != b) return x -> y; // 注释 0O1lI";

function useDebounced<T>(v: T, ms = 300): T {
  const [d, setD] = useState(v);
  useEffect(() => {
    const t = setTimeout(() => setD(v), ms);
    return () => clearTimeout(t);
  }, [v, ms]);
  return d;
}

/** 预览：把字体的 CSS 临时插进页面（同一个地址只插一次） */
function usePreviewCss(css: string[] | undefined) {
  useEffect(() => {
    for (const u of css ?? []) {
      if (!LIB_CSS.test(u) || document.querySelector(`link[data-lib-preview="${u}"]`)) continue;
      const l = document.createElement("link");
      l.rel = "stylesheet";
      l.href = u;
      l.dataset.libPreview = u;
      document.head.append(l);
    }
  }, [css]);
}

const CATS = [
  { value: "" as const, label: "全部" },
  { value: "cjk" as const, label: "中文" },
  { value: "sans" as const, label: "黑体" },
  { value: "serif" as const, label: "宋体" },
  { value: "hand" as const, label: "楷书手写" },
  { value: "mono" as const, label: "等宽" },
];
type Cat = (typeof CATS)[number]["value"];

export function FontSearchDialog({ slot, label, onClose }: { slot: FontSlot; label: string; onClose: () => void }) {
  const [q, setQ] = useState("");
  const [cat, setCat] = useState<Cat>(slot === "mono" ? "mono" : "cjk");
  const dq = useDebounced(q);
  const [list, setList] = useState<LibFont[] | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [picked, setPicked] = useState<LibFont | null>(null);
  const [detail, setDetail] = useState<FontDetail | null>(null);
  useEffect(() => {
    let alive = true;
    setErr(null);
    api<{ fonts: LibFont[] }>(`/api/library/fonts?q=${encodeURIComponent(dq.trim())}&cat=${cat}`).then(
      (r) => alive && setList(r.fonts),
      (e) => alive && (setErr((e as Error).message), setList([])),
    );
    return () => {
      alive = false;
    };
  }, [dq, cat]);
  useEffect(() => {
    if (!picked) return;
    let alive = true;
    setDetail(null);
    api<FontDetail>(`/api/library/fonts/${picked.source}/${picked.id}`).then(
      (d) => alive && setDetail(d),
      (e) => alive && setErr((e as Error).message),
    );
    return () => {
      alive = false;
    };
  }, [picked]);
  usePreviewCss(detail?.css);
  return (
    <Dialog title={`搜索字体库 · ${label}`} sub="来源：Fontsource 和中文网字计划，只列开源或免费可商用的字体；字体经本站转发" onClose={onClose} wide>
      <div className="stack" style={{ gap: 12 }}>
        <input className="input" value={q} onChange={(e) => setQ(e.target.value)} placeholder="按名字搜，如 文楷、思源宋体、JetBrains" aria-label="字体名" autoComplete="off" />
        <Seg label="分类" flat value={cat} onChange={setCat} options={CATS} className="seg-scroll" />
        {err && <p className="error-text">{err}</p>}
        <ul className="lib-list" aria-label="搜索结果">
          {list === null && <li className="small sub">正在加载字体目录…</li>}
          {list?.length === 0 && !err && <li className="small sub">没有找到，换个名字试试</li>}
          {list?.map((f) => (
            <li key={`${f.source}:${f.id}`}>
              <button type="button" className="lib-row" aria-pressed={picked?.id === f.id && picked.source === f.source} onClick={() => setPicked(f)}>
                <span className="grow stack" style={{ gap: 0, minWidth: 0 }}>
                  <span className="ellipsis" style={{ fontWeight: 600 }}>
                    {f.label}
                    {f.label !== f.family && <span className="sub" style={{ fontWeight: 400 }}> · {f.family}</span>}
                  </span>
                  <span className="xsmall sub">
                    {f.cjk ? "含中文 · " : ""}
                    {f.license}
                  </span>
                </span>
              </button>
            </li>
          ))}
        </ul>
        {picked && <FontPreview slot={slot} font={picked} detail={detail} />}
      </div>
    </Dialog>
  );
}

function FontPreview({ slot, font, detail }: { slot: FontSlot; font: LibFont; detail: FontDetail | null }) {
  const [prefs, setPrefs] = usePrefs();
  const close = useDialogClose();
  const toast = useToast();
  const sample = slot === "mono" ? CODE_PREVIEW : PREVIEW;
  return (
    <div className="lib-preview">
      <div className="lib-sample" style={{ fontFamily: detail ? `"${detail.family}", var(--font-${slot === "mono" ? "mono" : "sans"})` : undefined }}>
        {detail ? sample : "正在载入预览…"}
      </div>
      <div className="row wrap" style={{ gap: 10, justifyContent: "space-between" }}>
        <span className="xsmall sub">
          {font.label} · {detail?.license ?? font.license}
          {!font.cjk && slot !== "mono" ? " · 这款字体没有中文，中文仍用默认字体" : ""}
        </span>
        <button
          type="button"
          className="btn btn-primary"
          disabled={!detail}
          onClick={() => {
            if (!detail) return;
            const f: CustomFont = { family: detail.family, source: "library", css: detail.css, label: detail.label, license: detail.license };
            setPrefs({ fonts: { ...prefs.fonts, [slot]: f } });
            toast(`已换成「${detail.label}」`);
            close();
          }}
        >
          应用
        </button>
      </div>
    </div>
  );
}

// ---------- 配色库 ----------

interface LibPalette {
  id: string;
  name: string;
  system: string;
  url: string;
}

async function loadYaml(url: string): Promise<string | null> {
  const r = await fetch(url).catch(() => null);
  return r?.ok ? r.text() : null;
}

/** 读一套配色；名字里有 dark / light 的，顺便找另一种模式的那套配成一对 */
async function loadPalette(p: LibPalette): Promise<CustomPalette | null> {
  const text = await loadYaml(p.url);
  const one = text ? parsePalette(text, p.name) : null;
  if (!one) return null;
  const isDark = (pal: CustomPalette) => {
    const h = pal.light.bg.replace("#", "");
    const n = Number.parseInt(h, 16);
    return ((n >> 16) & 255) * 0.299 + ((n >> 8) & 255) * 0.587 + (n & 255) * 0.114 < 128;
  };
  const twinUrl = /dark/.test(p.url) ? p.url.replace(/dark/g, "light") : /light/.test(p.url) ? p.url.replace(/light/g, "dark") : null;
  const twinText = twinUrl ? await loadYaml(twinUrl) : null;
  const twin = twinText ? parsePalette(twinText, p.name) : null;
  const name = p.name.replace(/\s*(Dark|Light)\b/g, "").trim() || p.name;
  if (twin) {
    const [d, l] = isDark(one) ? [one, twin] : [twin, one];
    return { name: name.slice(0, 40), light: l.light, dark: d.dark };
  }
  return { ...one, name: p.name.slice(0, 40) };
}

export function PaletteSearchDialog({ onClose }: { onClose: () => void }) {
  const [q, setQ] = useState("");
  const dq = useDebounced(q);
  const [list, setList] = useState<LibPalette[] | null>(null);
  const [total, setTotal] = useState(0);
  const [err, setErr] = useState<string | null>(null);
  const [picked, setPicked] = useState<{ p: LibPalette; pal: CustomPalette | null } | null>(null);
  const [prefs, setPrefs] = usePrefs();
  const toast = useToast();
  const seq = useRef(0);
  useEffect(() => {
    let alive = true;
    setErr(null);
    api<{ palettes: LibPalette[]; total: number }>(`/api/library/palettes?q=${encodeURIComponent(dq.trim())}`).then(
      (r) => alive && (setList(r.palettes), setTotal(r.total)),
      (e) => alive && (setErr((e as Error).message), setList([])),
    );
    return () => {
      alive = false;
    };
  }, [dq]);
  const pick = async (p: LibPalette) => {
    const n = ++seq.current;
    setPicked({ p, pal: null });
    const pal = await loadPalette(p);
    if (n !== seq.current) return;
    if (!pal) setErr("这套配色读不出来，换一套试试");
    setPicked({ p, pal });
  };
  return (
    <Dialog title="搜索配色库" sub={`tinted-theming 的 Base16 / Base24 配色（MIT 许可）${total ? `，共 ${total} 套` : ""}；Material You 皮肤下按这套配色的颜色近似生成`} onClose={onClose} wide>
      <div className="stack" style={{ gap: 12 }}>
        <input className="input" value={q} onChange={(e) => setQ(e.target.value)} placeholder="按名字搜，如 gruvbox、tokyo、rose pine" aria-label="配色名" autoComplete="off" />
        {err && <p className="error-text">{err}</p>}
        <ul className="lib-list lib-grid" aria-label="搜索结果">
          {list === null && <li className="small sub">正在加载配色目录…</li>}
          {list?.length === 0 && !err && <li className="small sub">没有找到，换个名字试试</li>}
          {list?.map((p) => (
            <li key={p.id}>
              <button type="button" className="lib-row" aria-pressed={picked?.p.id === p.id} onClick={() => void pick(p)}>
                <span className="ellipsis">{p.name}</span>
                <span className="xsmall sub">{p.system === "base24" ? "Base24" : "Base16"}</span>
              </button>
            </li>
          ))}
        </ul>
        {picked && <PalettePreview pal={picked.pal} onApply={(pal) => (setPrefs({ custom: pal, palette: "custom" }), toast(`已换成「${pal.name}」`))} current={prefs.custom?.name} />}
      </div>
    </Dialog>
  );
}

function PalettePreview({ pal, onApply, current }: { pal: CustomPalette | null; onApply: (p: CustomPalette) => void; current?: string }) {
  const close = useDialogClose();
  if (!pal) return <div className="lib-preview small sub">正在读取配色…</div>;
  return (
    <div className="lib-preview">
      <div className="row" style={{ gap: 10 }}>
        {(["light", "dark"] as const).map((m) => (
          <div key={m} className="lib-swatch" style={{ background: pal[m].bg, color: pal[m].ink }}>
            <span className="xsmall">{m === "light" ? "浅色" : "深色"}</span>
            <span style={{ fontWeight: 600 }}>海纳协会</span>
            <span className="lib-swatch-btn" style={{ background: pal[m].cta, color: pal[m].ctaInk }}>
              按钮
            </span>
          </div>
        ))}
      </div>
      <div className="row wrap" style={{ gap: 10, justifyContent: "space-between" }}>
        <span className="xsmall sub">{current ? `会替换现在导入的「${current}」` : "会作为「导入的配色」保存，可以随时删掉"}</span>
        <button
          type="button"
          className="btn btn-primary"
          onClick={() => {
            onApply(pal);
            close();
          }}
        >
          应用
        </button>
      </div>
    </div>
  );
}
