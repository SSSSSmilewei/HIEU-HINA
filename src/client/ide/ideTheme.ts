import { useEffect, useState } from "react";
import { type Prefs, resolvedMode, usePrefs } from "../prefs";
import type { Monaco } from "./monaco";

/**
 * 做题界面（题库、做题、作业台、仓库、测验）的深浅和代码高亮都跟着「外观」里的配色走（Material You 第 7 步）。
 * 深浅：「做题时总用深色」开着就总是深色，否则跟网站一样。以前做题界面自己的深浅开关去掉了。
 */
export type IdeTheme = "dark" | "light";

const mq = typeof window !== "undefined" ? window.matchMedia("(prefers-color-scheme: dark)") : null;

export function ideThemeOf(p: Prefs): IdeTheme {
  return p.ideDark || resolvedMode(p) === "dark" ? "dark" : "light";
}

export function useIdeTheme(): IdeTheme {
  const [prefs] = usePrefs();
  // 「跟随系统」时系统切换深浅也要跟着变
  const [, bump] = useState(0);
  useEffect(() => {
    const on = () => bump((n) => n + 1);
    mq?.addEventListener("change", on);
    return () => mq?.removeEventListener("change", on);
  }, []);
  return ideThemeOf(prefs);
}

/** .ide 根元素的 className：深色时套 md-force-dark，--md-* 取深色那组 */
export function ideClass(theme: IdeTheme, extra = ""): string {
  return `ide${theme === "dark" ? " md-force-dark" : ""}${extra ? ` ${extra}` : ""}`;
}

/** 把 CSS 颜色（rgb()、color(srgb …)、#hex）换成 Monaco 认的 #rrggbb */
function toHex(css: string): string | null {
  const s = css.trim();
  if (/^#[0-9a-f]{6}$/i.test(s)) return s.toLowerCase();
  let m = s.match(/^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)/i);
  let rgb: number[] | null = m ? [Number(m[1]), Number(m[2]), Number(m[3])] : null;
  if (!rgb) {
    m = s.match(/^color\(srgb\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)/i);
    if (m) rgb = [Number(m[1]) * 255, Number(m[2]) * 255, Number(m[3]) * 255];
  }
  if (!rgb) return null;
  return `#${rgb.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, "0")).join("")}`;
}

/** 在 el 下算出一组 --md-* 的实际颜色（导入的配色里是 color-mix，要让浏览器算一遍） */
function readColors(el: Element, names: string[]): Record<string, string> {
  const probe = document.createElement("span");
  probe.style.display = "none";
  el.append(probe);
  const out: Record<string, string> = {};
  for (const n of names) {
    probe.style.color = `var(--md-${n})`;
    const hex = toHex(getComputedStyle(probe).color);
    if (hex) out[n] = hex;
  }
  probe.remove();
  return out;
}

/**
 * 按当前配色生成 Monaco 主题并启用：关键字 primary、函数和字符串 tertiary、数字 secondary、注释 outline。
 * el 是 .ide 根元素（深色时它带 md-force-dark）。
 */
export function applyMonacoTheme(monaco: Monaco, el: Element | null, theme: IdeTheme) {
  const base = theme === "dark" ? "vs-dark" : "vs";
  if (!el) {
    monaco.editor.setTheme(base);
    return;
  }
  const c = readColors(el, ["primary", "secondary", "tertiary", "outline", "on-surface", "on-surface-variant", "surface-container-low", "surface-container-high", "outline-variant", "error"]);
  if (!c.primary || !c["surface-container-low"]) {
    monaco.editor.setTheme(base);
    return;
  }
  const bare = (h: string | undefined) => (h ?? "").replace("#", "");
  monaco.editor.defineTheme("hiana", {
    base,
    inherit: true,
    rules: [
      { token: "keyword", foreground: bare(c.primary), fontStyle: "bold" },
      { token: "keyword.control", foreground: bare(c.primary), fontStyle: "bold" },
      { token: "type", foreground: bare(c.secondary) },
      { token: "number", foreground: bare(c.secondary) },
      { token: "string", foreground: bare(c.tertiary) },
      { token: "identifier.function", foreground: bare(c.tertiary) },
      { token: "comment", foreground: bare(c.outline), fontStyle: "italic" },
      { token: "delimiter", foreground: bare(c["on-surface-variant"]) },
    ],
    colors: {
      "editor.background": c["surface-container-low"]!,
      "editor.foreground": c["on-surface"] ?? (theme === "dark" ? "#e6e1e5" : "#1d1b20"),
      "editorLineNumber.foreground": c.outline ?? "#888888",
      "editorLineNumber.activeForeground": c["on-surface"] ?? "#ffffff",
      "editorCursor.foreground": c.primary,
      "editor.lineHighlightBackground": `${c["surface-container-high"] ?? c["surface-container-low"]}`,
      "editor.lineHighlightBorder": "#00000000",
      "editor.selectionBackground": `${c.primary}40`,
      "editor.inactiveSelectionBackground": `${c.primary}24`,
      "editorIndentGuide.background1": c["outline-variant"] ?? "#444444",
      "editorWidget.background": c["surface-container-high"] ?? c["surface-container-low"]!,
      "editorError.foreground": c.error ?? "#f14c4c",
      "scrollbarSlider.background": `${c.outline ?? "#888888"}40`,
    },
  });
  monaco.editor.setTheme("hiana");
}

/** 配色、深浅、对比度变了就重新生成 Monaco 主题 */
export function useMonacoTheme(monaco: Monaco | null, theme: IdeTheme) {
  const [prefs] = usePrefs();
  useEffect(() => {
    if (!monaco) return;
    // 等这一帧的样式（data-palette、md-force-dark）落定再读颜色
    const id = requestAnimationFrame(() => applyMonacoTheme(monaco, document.querySelector(".ide"), theme));
    return () => cancelAnimationFrame(id);
  }, [monaco, theme, prefs.palette, prefs.contrast, prefs.custom, prefs.theme]);
}

/**
 * 代码字体跟着「外观」变：换字体、代码里的中文、连字开关时更新编辑器；
 * 字体下载完以后重新量字宽（Monaco 在字体加载前按回退字体量，不重新量光标会错位）。
 */
export function useMonacoFont(monaco: Monaco | null, editor: () => { updateOptions(o: Record<string, unknown>): void } | null | undefined) {
  const [prefs] = usePrefs();
  const mono = prefs.fonts.mono;
  useEffect(() => {
    const ed = editor();
    if (!monaco || !ed) return;
    const id = requestAnimationFrame(() => {
      const family = getComputedStyle(document.documentElement).getPropertyValue("--font-mono").trim() || "monospace";
      ed.updateOptions({ fontFamily: family, fontLigatures: prefs.ligatures });
      const first = family.split(",")[0]!.trim();
      void Promise.all([document.fonts.load(`400 14px ${first}`), document.fonts.load(`700 14px ${first}`)])
        .catch(() => undefined)
        .then(() => document.fonts.ready)
        .then(() => monaco.editor.remeasureFonts());
    });
    return () => cancelAnimationFrame(id);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [monaco, mono?.family, mono?.source, prefs.monoCjk, prefs.ligatures]);
}
