import { useEffect, useState } from "react";
import { useToast } from "./ui";
import { DEFAULT_PALETTE, PALETTES, PALETTE_MIGRATION, type PaletteId } from "../shared/palettes";
import { type CustomFont, type CustomPalette, FONT_SLOTS, type FontSlot, fontCss, loadUploadedFont, paletteCss } from "./theme";

/**
 * 外观偏好：深浅、配色（含导入的配色）、字体。
 * 只存在这台设备的浏览器里。首帧前由 index.html 里的小脚本先设好（含导入配色和字体的 CSS），避免闪一下。
 */
export type ThemeChoice = "system" | "light" | "dark";
export type Skin = "glass" | "material";
/** 对比度：0 标准、1 中、2 高（Material 的 contrastLevel 0 / 0.5 / 1，只对 Material 皮肤生效） */
export type ContrastChoice = 0 | 1 | 2;
export { DEFAULT_PALETTE, PALETTES, type PaletteId } from "../shared/palettes";
export interface Prefs {
  theme: ThemeChoice;
  /** 皮肤：没选过的人默认用 Material You（负责人 2026-11-30） */
  skin: Skin;
  palette: PaletteId;
  contrast: ContrastChoice;
  /** 宽屏（≥ 1200px）时导航栏收起成图标栏；默认展开。窄一些的屏幕总是先收起，展开时浮在内容上方 */
  navCollapsed: boolean;
  /** 做题界面（刷题、作业台、仓库）总用深色；默认开 */
  ideDark: boolean;
  custom: CustomPalette | null;
  fonts: Partial<Record<FontSlot, CustomFont | null>>;
  /** 代码里的中文用哪个等宽字体（西文代码字体没有中文时接在后面） */
  monoCjk: MonoCjk;
  /** 代码字体的连字（!= 显示成 ≠）；默认关，初学者容易看不懂 */
  ligatures: boolean;
  /** 读到已去掉的配色时记下原来的名字，提示一次后清掉 */
  migratedFrom?: string;
  /** 下面两个由前面的字段生成，给首帧脚本用 */
  customCss?: string;
  fontCss?: Partial<Record<FontSlot | "cjk", string>>;
}

/** 代码里的中文：更纱等宽（仓库自带）、霞鹜文楷等宽、Maple Mono CN（后两个经本站转发） */
export type MonoCjk = "sarasa" | "wenkai" | "maple";
export const MONO_CJK: Record<MonoCjk, { label: string; family: string; css: string[] }> = {
  sarasa: { label: "更纱等宽", family: "Sarasa Mono SC", css: [] },
  wenkai: { label: "霞鹜文楷等宽", family: "LXGW WenKai Mono", css: ["/api/lib/npm/@chinese-fonts/lxgwwenkai@3.0.0/dist/LXGWWenKaiMono-Regular/result.css"] },
  maple: {
    label: "Maple Mono CN",
    family: "Maple Mono CN",
    css: ["/api/lib/npm/@chinese-fonts/maple-mono-cn@2.0.0/dist/MapleMono-CN-Regular/result.css", "/api/lib/npm/@chinese-fonts/maple-mono-cn@2.0.0/dist/MapleMono-CN-Bold/result.css"],
  },
};
export function monoCjkCss(k: MonoCjk): string {
  const m = MONO_CJK[k] ?? MONO_CJK.sarasa;
  return `${m.css.map((u) => `@import url("${u}");`).join("")}:root{--font-mono-cjk:"${m.family}"}`;
}

const KEY = "hiana-prefs";
/** 以前做题界面单独的深浅开关，迁移成 ideDark */
const OLD_IDE_THEME = "hiana.ide.theme";
const listeners = new Set<(p: Prefs) => void>();

function oldIdeDark(): boolean {
  try {
    return localStorage.getItem(OLD_IDE_THEME) !== "light";
  } catch {
    return true;
  }
}

/** 解析存着的偏好（单独拿出来便于测试）；去掉的配色按迁移表换掉 */
export function parsePrefs(raw: Partial<Prefs> & Record<string, unknown>, ideDarkFallback = true): Prefs {
  const custom = raw.custom && raw.custom.light && raw.custom.dark ? raw.custom : null;
  let palette: PaletteId = DEFAULT_PALETTE;
  let migratedFrom = typeof raw.migratedFrom === "string" ? raw.migratedFrom : undefined;
  const want = typeof raw.palette === "string" ? raw.palette : "";
  if (want === "custom" && custom) palette = "custom";
  else if (PALETTES.some((x) => x.id === want)) palette = want as PaletteId;
  else if (want in PALETTE_MIGRATION) {
    palette = PALETTE_MIGRATION[want]!;
    migratedFrom = want;
  }
  return {
    theme: raw.theme === "light" || raw.theme === "dark" ? raw.theme : "system",
    skin: raw.skin === "glass" ? "glass" : "material",
    palette,
    contrast: raw.contrast === 1 || raw.contrast === 2 ? raw.contrast : 0,
    navCollapsed: raw.navCollapsed === true,
    ideDark: typeof raw.ideDark === "boolean" ? raw.ideDark : ideDarkFallback,
    custom,
    fonts: raw.fonts && typeof raw.fonts === "object" ? raw.fonts : {},
    monoCjk: raw.monoCjk === "wenkai" || raw.monoCjk === "maple" ? raw.monoCjk : "sarasa",
    ligatures: raw.ligatures === true,
    ...(migratedFrom ? { migratedFrom } : {}),
  };
}

export function readPrefs(): Prefs {
  try {
    const raw = JSON.parse(localStorage.getItem(KEY) ?? "{}");
    return parsePrefs(raw && typeof raw === "object" ? raw : {}, oldIdeDark());
  } catch {
    return parsePrefs({}, oldIdeDark());
  }
}

const mq = typeof window !== "undefined" ? window.matchMedia("(prefers-color-scheme: dark)") : null;

/**
 * 探险模式把皮肤临时换成 pixel 时打开：期间系统深浅变化、别处改外观都先不要应用，
 * 免得把探险页面的像素皮肤盖掉；出来时会重新应用一遍。
 */
let prefsHold = false;
export function holdPrefs(hold: boolean): void {
  prefsHold = hold;
}

export function resolvedMode(p: Prefs): "light" | "dark" {
  if (p.theme === "system") return mq?.matches ? "dark" : "light";
  return p.theme;
}

/** 导入的配色和字体：每项一个 <style>（@import 只能写在样式表开头） */
function styleTag(id: string, css: string) {
  let el = document.getElementById(id);
  if (!css) return el?.remove();
  if (!el) {
    el = document.createElement("style");
    el.id = id;
    document.head.append(el);
  }
  if (el.textContent !== css) el.textContent = css;
}

export function applyPrefs(p: Prefs) {
  if (prefsHold) return;
  const root = document.documentElement;
  const mode = resolvedMode(p);
  styleTag("hiana-custom", p.custom ? paletteCss(p.custom) : "");
  for (const slot of FONT_SLOTS) {
    styleTag(`hiana-font-${slot}`, fontCss(slot, p.fonts[slot] ?? null));
    void loadUploadedFont(slot, p.fonts[slot] ?? null);
  }
  styleTag("hiana-font-cjk", p.monoCjk === "sarasa" ? "" : monoCjkCss(p.monoCjk));
  if (p.ligatures) root.dataset.liga = "on";
  else delete root.dataset.liga;
  root.dataset.mode = mode;
  root.dataset.palette = p.palette;
  root.dataset.skin = p.skin;
  if (p.contrast) root.dataset.contrast = String(p.contrast);
  else delete root.dataset.contrast;
  const computed = getComputedStyle(root).getPropertyValue("--bg").trim();
  const color = computed || (mode === "dark" ? "#0e0d0c" : "#f6f5f3");
  document.querySelector('meta[name="theme-color"]')?.setAttribute("content", color);
}

export function setPrefs(next: Partial<Prefs>) {
  const p = { ...readPrefs(), ...next };
  const stored: Prefs = {
    ...p,
    customCss: p.custom ? paletteCss(p.custom) : "",
    fontCss: {
      ...Object.fromEntries(FONT_SLOTS.map((slot) => [slot, fontCss(slot, p.fonts[slot] ?? null)])),
      cjk: p.monoCjk === "sarasa" ? "" : monoCjkCss(p.monoCjk),
    },
  };
  try {
    localStorage.setItem(KEY, JSON.stringify(stored));
  } catch {
    /* 隐私模式存不了，只影响这一次 */
  }
  const run = () => applyPrefs(p);
  const doc = document as Document & { startViewTransition?: (cb: () => void) => unknown };
  // 换外观（深浅、配色、字体）时整页交叉淡入；只是展开 / 收起导航栏就不要，否则导航栏自己的动画会被定格
  const looks = Object.keys(next).some((k) => k !== "navCollapsed");
  if (looks && doc.startViewTransition && !matchMedia("(prefers-reduced-motion: reduce)").matches) doc.startViewTransition(run);
  else run();
  for (const l of listeners) l(p);
}

/** 系统切换深浅色时跟着变（只在“跟随系统”时）。 */
mq?.addEventListener("change", () => {
  const p = readPrefs();
  if (p.theme === "system") applyPrefs(p);
});

export function usePrefs(): [Prefs, (next: Partial<Prefs>) => void] {
  const [p, setP] = useState(readPrefs);
  useEffect(() => {
    listeners.add(setP);
    return () => {
      listeners.delete(setP);
    };
  }, []);
  return [p, setPrefs];
}

/** 以前那几套配色的名字（只用来提示「已换成…」） */
const OLD_NAMES: Record<string, string> = {
  one: "One",
  solarized: "Solarized",
  "tokyo-night": "Tokyo Night",
  kanagawa: "Kanagawa",
  dracula: "Dracula",
  "rose-pine": "Rosé Pine",
  vesper: "Vesper",
};

/** 选过已去掉的配色的人：提示一次换成了哪一套，然后把新的配色存下来 */
export function PaletteMigrationNotice() {
  const toast = useToast();
  useEffect(() => {
    const p = readPrefs();
    if (!p.migratedFrom) return;
    const to = PALETTES.find((x) => x.id === p.palette)?.label ?? p.palette;
    toast(`配色「${OLD_NAMES[p.migratedFrom] ?? p.migratedFrom}」已停用，已换成相近的「${to}」，可在「外观」里重新选择`);
    setPrefs({ migratedFrom: undefined });
  }, [toast]);
  return null;
}
