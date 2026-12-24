import { useRef, useState } from "react";
import { DEFAULT_PALETTE, MONO_CJK, type MonoCjk, PALETTES, resolvedMode, usePrefs } from "../prefs";
import { type CustomFont, type FontSlot, exportPalette, parsePalette, saveFontFile } from "../theme";
import { Dialog, Seg, useDialogClose, useToast } from "../ui";
import { FontSearchDialog, PaletteSearchDialog } from "./LibrarySearch";

function Tile({ label, active, onClick, children }: { label: string; active: boolean; onClick: () => void; children: React.ReactNode }) {
  return (
    <button
      type="button"
      className="pick-tile"
      aria-pressed={active}
      onClick={onClick}
      style={{
        padding: 12,
        borderRadius: "var(--r-card)",
        border: `2px solid ${active ? "var(--accent)" : "var(--line)"}`,
        background: active ? "var(--well)" : "transparent",
        cursor: "pointer",
        display: "flex",
        flexDirection: "column",
        gap: 8,
        textAlign: "left",
        transition: "border-color var(--m-medium) var(--m-std), background var(--m-medium) var(--m-std)",
      }}
    >
      <span aria-hidden="true" style={{ height: 54, borderRadius: 10, position: "relative", overflow: "hidden", display: "block" }}>
        {children}
      </span>
      <span style={{ fontSize: "var(--fs-sm)", lineHeight: "22px", fontWeight: active ? 600 : 500 }}>{label}</span>
    </button>
  );
}

const abs = (css: React.CSSProperties): React.CSSProperties => ({ position: "absolute", ...css });

/** 皮肤：Material You（默认）/ 液态玻璃。两套共用同一套页面，只换样式 */
export function SkinPicker() {
  const [prefs, setPrefs] = usePrefs();
  const mode = resolvedMode(prefs);
  const [bg, surface, ink, accent] = (PALETTES.find((x) => x.id === prefs.palette) ?? PALETTES[0])[mode];
  return (
    <div className="stack" style={{ gap: 8 }}>
      <span className="small sub">皮肤</span>
      <div role="group" aria-label="皮肤" style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(160px, 1fr))", gap: 10 }}>
        <Tile label="Material You" active={prefs.skin === "material"} onClick={() => setPrefs({ skin: "material" })}>
          <span style={abs({ inset: 0, background: bg })} />
          <span style={abs({ left: 0, top: 0, bottom: 0, width: 26, background: `color-mix(in srgb, ${ink} 7%, ${bg})` })} />
          <span style={abs({ left: 6, top: 8, width: 14, height: 8, borderRadius: 4, background: `color-mix(in srgb, ${accent} 35%, ${bg})` })} />
          <span style={abs({ left: 34, right: 8, top: 8, height: 22, borderRadius: 14, background: `color-mix(in srgb, ${accent} 28%, ${bg})` })} />
          <span style={abs({ left: 34, width: 34, bottom: 8, height: 14, borderRadius: 7, background: accent })} />
          <span style={abs({ right: 8, bottom: 6, width: 18, height: 18, borderRadius: "50% 50% 50% 0", background: `color-mix(in srgb, ${accent} 55%, ${surface})` })} />
        </Tile>
        <Tile label="液态玻璃" active={prefs.skin === "glass"} onClick={() => setPrefs({ skin: "glass" })}>
          <span style={abs({ inset: 0, background: `radial-gradient(circle at 20% 10%, color-mix(in srgb, ${accent} 22%, ${bg}), ${bg} 70%)` })} />
          <span style={abs({ left: 6, top: 6, bottom: 6, width: 22, borderRadius: 8, background: `color-mix(in srgb, ${surface} 70%, transparent)`, border: `1px solid color-mix(in srgb, ${ink} 10%, transparent)` })} />
          <span style={abs({ left: 34, right: 8, top: 8, height: 22, borderRadius: 8, background: surface, border: `1px solid color-mix(in srgb, ${ink} 8%, transparent)` })} />
          <span style={abs({ left: 34, width: 34, bottom: 8, height: 14, borderRadius: 5, background: accent })} />
        </Tile>
      </div>
    </div>
  );
}

/** 深浅、对比度（只对 Material You 生效）、做题时总用深色 */
export function StylePickers() {
  const [prefs, setPrefs] = usePrefs();
  return (
    <>
      <div className="stack" style={{ gap: 8 }}>
        <span className="small sub">深浅</span>
        <Seg
          label="深浅"
          flat
          value={prefs.theme}
          onChange={(t) => setPrefs({ theme: t })}
          options={[
            { value: "light" as const, label: "浅色" },
            { value: "dark" as const, label: "深色" },
            { value: "system" as const, label: "跟随系统" },
          ]}
        />
      </div>
      {prefs.skin === "material" && (
        <div className="stack" style={{ gap: 8 }}>
          <span className="small sub">对比度</span>
          <Seg
            label="对比度"
            flat
            value={prefs.contrast}
            onChange={(c) => setPrefs({ contrast: c })}
            options={[
              { value: 0 as const, label: "标准" },
              { value: 1 as const, label: "中" },
              { value: 2 as const, label: "高" },
            ]}
          />
        </div>
      )}
      <div className="row" style={{ gap: 12, justifyContent: "space-between" }}>
        <span className="stack" style={{ gap: 2 }}>
          <span id="ide-dark-l" style={{ fontSize: "var(--fs-md)", fontWeight: 600 }}>
            做题时总用深色
          </span>
          <span className="xsmall sub">算法试炼、作业台、仓库和测验页面始终使用深色；关闭后与网站的深浅设置保持一致</span>
        </span>
        <button type="button" role="switch" className="switch" aria-checked={prefs.ideDark} aria-labelledby="ide-dark-l" onClick={() => setPrefs({ ideDark: !prefs.ideDark })} />
      </div>
    </>
  );
}

/** 配色方案：内置几套，也可以导入 */
export function PalettePicker() {
  const [prefs, setPrefs] = usePrefs();
  const [importing, setImporting] = useState(false);
  const [searching, setSearching] = useState(false);
  const mode = resolvedMode(prefs);
  const custom = prefs.custom;
  return (
    <div className="stack" style={{ gap: 8 }}>
      <span className="small sub">配色</span>
      <div role="group" aria-label="配色" style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(112px, 1fr))", gap: 10 }}>
        {PALETTES.map((x) => {
          const [bg, surface, ink, accent] = x[mode];
          return (
            <Tile key={x.id} label={x.label} active={prefs.palette === x.id} onClick={() => setPrefs({ palette: x.id })}>
              <Swatch bg={bg} surface={surface} ink={ink} accent={accent} />
            </Tile>
          );
        })}
        {custom && (
          <Tile label={custom.name} active={prefs.palette === "custom"} onClick={() => setPrefs({ palette: "custom" })}>
            <Swatch bg={custom[mode].bg} surface={custom[mode].surface} ink={custom[mode].ink} accent={custom[mode].accent} />
          </Tile>
        )}
        <button type="button" className="pick-tile pick-add" onClick={() => setSearching(true)}>
          搜索配色库
        </button>
        <button type="button" className="pick-tile pick-add" onClick={() => setImporting(true)}>
          + 导入配色
        </button>
      </div>
      {importing && <ImportPalette onClose={() => setImporting(false)} />}
      {searching && <PaletteSearchDialog onClose={() => setSearching(false)} />}
    </div>
  );
}

function Swatch({ bg, surface, ink, accent }: { bg: string; surface: string; ink: string; accent: string }) {
  return (
    <>
      <span style={abs({ inset: 0, background: bg })} />
      <span style={abs({ left: 8, right: 8, bottom: 8, height: 20, borderRadius: "var(--r-xs)", background: surface })} />
      <span style={abs({ left: 8, top: 8, width: 30, height: 5, background: ink })} />
      <span style={abs({ right: 8, top: 8, width: 14, height: 14, borderRadius: "var(--r-cell)", background: accent })} />
    </>
  );
}

const PALETTE_EXAMPLE = `{
  "name": "My Theme",
  "light": { "bg": "#fafafa", "surface": "#ffffff", "ink": "#24292f", "accent": "#0969da" },
  "dark":  { "bg": "#0d1117", "surface": "#161b22", "ink": "#e6edf3", "accent": "#58a6ff" }
}`;

function ImportPalette({ onClose }: { onClose: () => void }) {
  const [prefs, setPrefs] = usePrefs();
  const [text, setText] = useState(prefs.custom ? exportPalette(prefs.custom) : "");
  const [err, setErr] = useState<string | null>(null);
  const file = useRef<HTMLInputElement>(null);
  return (
    <Dialog title="导入配色" sub="海纳 JSON · base16 / base24 YAML · VS Code 主题 JSON · CSS 变量" onClose={onClose} wide>
      <ImportBody text={text} setText={setText} err={err} setErr={setErr} file={file} />
      <ImportActions
        canDelete={!!prefs.custom}
        onDelete={() => setPrefs({ custom: null, palette: prefs.palette === "custom" ? DEFAULT_PALETTE : prefs.palette })}
        onApply={() => {
          const p = parsePalette(text, file.current?.files?.[0]?.name.replace(/\.\w+$/, "") ?? "自定义");
          if (!p) {
            setErr("认不出这段配色");
            return false;
          }
          setPrefs({ custom: p, palette: "custom" });
          return true;
        }}
      />
    </Dialog>
  );
}

function ImportBody({
  text,
  setText,
  err,
  setErr,
  file,
}: { text: string; setText: (s: string) => void; err: string | null; setErr: (s: string | null) => void; file: React.RefObject<HTMLInputElement | null> }) {
  return (
    <div className="stack" style={{ gap: 10 }}>
      <textarea
        className="input mono"
        rows={10}
        spellCheck={false}
        placeholder={PALETTE_EXAMPLE}
        value={text}
        onChange={(e) => {
          setText(e.target.value);
          setErr(null);
        }}
        aria-label="配色文本"
        style={{ fontSize: "var(--fs-xs)", lineHeight: "20px", resize: "vertical" }}
      />
      <div className="row wrap" style={{ gap: 8 }}>
        <label className="btn btn-ghost btn-sm">
          选择文件
          <input
            ref={file}
            type="file"
            accept=".json,.yaml,.yml,.css,.txt,.toml,.jsonc"
            hidden
            onChange={async (e) => {
              const f = e.target.files?.[0];
              if (f) setText(await f.text());
            }}
          />
        </label>
        <a className="btn btn-quiet btn-sm" href="https://github.com/tinted-theming/schemes" target="_blank" rel="noreferrer">
          base16 配色库
        </a>
      </div>
      {err && <p className="error-text">{err}</p>}
    </div>
  );
}

function ImportActions({ canDelete, onDelete, onApply }: { canDelete: boolean; onDelete: () => void; onApply: () => boolean }) {
  const close = useDialogClose();
  return (
    <div className="dialog-actions">
      {canDelete && (
        <button
          type="button"
          className="btn btn-danger"
          onClick={() => {
            onDelete();
            close();
          }}
        >
          删除导入的配色
        </button>
      )}
      <span className="grow" />
      <button type="button" className="btn btn-primary" onClick={() => onApply() && close()}>
        应用
      </button>
    </div>
  );
}

/** 字体：界面、阅读、标题、代码四个位置；每个都能用默认、系统字体、字体库里搜到的或自定义 */
export function FontPicker() {
  const [prefs, setPrefs] = usePrefs();
  return (
    <div className="stack" style={{ gap: 14 }}>
      <FontRow slot="sans" label="界面字体" def="更纱黑体" />
      <FontRow slot="reading" label="阅读字体（讲义和题面正文）" def="跟界面一样" />
      <FontRow slot="display" label="标题字体" def="跟界面一样" />
      <FontRow slot="mono" label="代码字体" def="更纱等宽" />
      <div className="stack" style={{ gap: 8 }}>
        <span className="small sub">代码里的中文（代码字体没有中文时用它，中文注释才对得齐）</span>
        <Seg
          label="代码里的中文"
          flat
          value={prefs.monoCjk}
          onChange={(v) => setPrefs({ monoCjk: v })}
          options={(Object.keys(MONO_CJK) as MonoCjk[]).map((k) => ({ value: k, label: MONO_CJK[k].label }))}
        />
      </div>
      <div className="row" style={{ gap: 12, justifyContent: "space-between" }}>
        <span className="stack" style={{ gap: 2 }}>
          <span id="liga-l" style={{ fontSize: "var(--fs-md)", fontWeight: 600 }}>
            代码连字
          </span>
          <span className="xsmall sub">打开后 JetBrains Mono、Fira Code 等字体会把 != 显示成 ≠、把 -&gt; 显示成箭头；刚学编程时建议关闭</span>
        </span>
        <button type="button" role="switch" className="switch" aria-checked={prefs.ligatures} aria-labelledby="liga-l" onClick={() => setPrefs({ ligatures: !prefs.ligatures })} />
      </div>
    </div>
  );
}

function FontRow({ slot, label, def }: { slot: FontSlot; label: string; def: string }) {
  const [prefs, setPrefs] = usePrefs();
  const toast = useToast();
  const cur = prefs.fonts[slot] ?? null;
  const system = slot === "mono" ? "ui-monospace" : "system-ui";
  const kind = !cur ? "default" : cur.family === system && cur.source === "local" ? "system" : cur.source === "library" ? "library" : "custom";
  const [editing, setEditing] = useState(false);
  const [searching, setSearching] = useState(false);
  const set = (f: CustomFont | null) => setPrefs({ fonts: { ...prefs.fonts, [slot]: f } });
  return (
    <div className="stack" style={{ gap: 8 }}>
      <span className="small sub">{label}</span>
      <Seg
        label={label}
        flat
        value={kind}
        onChange={(v) => {
          if (v === "default") set(null);
          else if (v === "system") set({ family: system, source: "local" });
          else if (v === "library") setSearching(true);
          else setEditing(true);
        }}
        options={[
          { value: "default" as const, label: def },
          { value: "system" as const, label: "系统" },
          { value: "library" as const, label: kind === "library" && cur ? (cur.label ?? cur.family) : "字体库…" },
          { value: "custom" as const, label: kind === "custom" && cur ? cur.family : "自定义…" },
        ]}
      />
      {kind === "library" && (
        <button type="button" className="btn btn-quiet btn-sm" style={{ alignSelf: "flex-start" }} onClick={() => setSearching(true)}>
          在字体库里换一款
        </button>
      )}
      {searching && <FontSearchDialog slot={slot} label={label} onClose={() => setSearching(false)} />}
      {editing && (
        <FontDialog
          label={label}
          initial={kind === "custom" ? cur : null}
          onClose={() => setEditing(false)}
          onSave={async (f, file) => {
            if (file) {
              try {
                await saveFontFile(slot, file);
              } catch {
                toast("这个浏览器存不了字体文件", "error");
                return;
              }
            }
            set(f);
          }}
        />
      )}
    </div>
  );
}

function FontDialog({ label, initial, onClose, onSave }: { label: string; initial: CustomFont | null; onClose: () => void; onSave: (f: CustomFont, file?: File) => Promise<void> }) {
  const [source, setSource] = useState<CustomFont["source"]>(initial?.source ?? "local");
  const [family, setFamily] = useState(initial?.family ?? "");
  const [url, setUrl] = useState(initial?.url ?? "");
  const [file, setFile] = useState<File | null>(null);
  const [err, setErr] = useState<string | null>(null);
  return (
    <Dialog title={label} onClose={onClose}>
      <FontForm
        {...{ source, setSource, family, setFamily, url, setUrl, setFile, err }}
        onSubmit={async () => {
          const fam = family.trim() || file?.name.replace(/\.\w+$/, "") || "";
          if (!fam) return setErr("填一个字体名"), false;
          if (source === "url" && !/^https:\/\/\S+$/.test(url.trim())) return setErr("网址要以 https:// 开头"), false;
          if (source === "file" && !file && initial?.source !== "file") return setErr("选一个字体文件"), false;
          await onSave({ family: fam, source, url: source === "url" ? url.trim() : undefined }, file ?? undefined);
          return true;
        }}
      />
    </Dialog>
  );
}

function FontForm({
  source,
  setSource,
  family,
  setFamily,
  url,
  setUrl,
  setFile,
  err,
  onSubmit,
}: {
  source: CustomFont["source"];
  setSource: (s: CustomFont["source"]) => void;
  family: string;
  setFamily: (s: string) => void;
  url: string;
  setUrl: (s: string) => void;
  setFile: (f: File | null) => void;
  err: string | null;
  onSubmit: () => Promise<boolean>;
}) {
  const close = useDialogClose();
  return (
    <form
      className="form"
      onSubmit={async (e) => {
        e.preventDefault();
        if (await onSubmit()) close();
      }}
    >
      <Seg
        label="来源"
        flat
        value={source}
        onChange={setSource}
        options={[
          { value: "local" as const, label: "本机字体" },
          { value: "url" as const, label: "网址" },
          { value: "file" as const, label: "上传文件" },
        ]}
      />
      <label className="field">
        <span>字体名</span>
        <input className="input" value={family} onChange={(e) => setFamily(e.target.value)} placeholder="LXGW WenKai" autoComplete="off" />
      </label>
      {source === "url" && (
        <label className="field">
          <span>字体文件或 CSS 网址</span>
          <input className="input mono" value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://…/font.css" inputMode="url" autoComplete="off" />
        </label>
      )}
      {source === "file" && (
        <label className="field">
          <span>字体文件</span>
          <input className="input" type="file" accept=".woff2,.woff,.ttf,.otf" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
        </label>
      )}
      {err && <p className="error-text">{err}</p>}
      <div className="dialog-actions">
        <button type="submit" className="btn btn-primary">
          应用
        </button>
      </div>
    </form>
  );
}

export function AppearancePickers() {
  return (
    <>
      <SkinPicker />
      <PalettePicker />
      <StylePickers />
      <FontPicker />
    </>
  );
}
