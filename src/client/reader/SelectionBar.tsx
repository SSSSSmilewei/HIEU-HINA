import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { firstMeaning, lookupMemo } from "../dict";
import { Icon } from "../icons";
import { isLookupable } from "../../shared/dict";

/**
 * 选中文字后的浮动工具条（照微信读书）：划线（五色、三种样式）、写想法、讨论、查词、复制。
 * 点已有的划线时也用它（mode="mark"），多出「删除划线」「查看」。
 * 只管显示和回调，不碰数据。
 */

export const HL_COLORS = ["yellow", "green", "blue", "pink", "purple"] as const;
export const HL_STYLES = ["marker", "wavy", "line"] as const;
export type HlColor = (typeof HL_COLORS)[number];
export type HlStyle = (typeof HL_STYLES)[number];
const COLOR_NAME: Record<HlColor, string> = { yellow: "黄色", green: "绿色", blue: "蓝色", pink: "粉色", purple: "紫色" };
const STYLE_NAME: Record<HlStyle, string> = { marker: "马克笔", wavy: "波浪线", line: "直线" };

const PREF = "hiana.hl.pref";
export function loadHlPref(): { color: HlColor; style: HlStyle } {
  try {
    const v = JSON.parse(localStorage.getItem(PREF) ?? "{}");
    return { color: HL_COLORS.includes(v.color) ? v.color : "yellow", style: HL_STYLES.includes(v.style) ? v.style : "marker" };
  } catch {
    return { color: "yellow", style: "marker" };
  }
}
export function saveHlPref(p: { color: HlColor; style: HlStyle }) {
  try {
    localStorage.setItem(PREF, JSON.stringify(p));
  } catch {
    // 存不了就每次用默认
  }
}

export interface BarProps {
  /** 选区（或被点的划线）在视口里的外框 */
  rect: { left: number; top: number; right: number; bottom: number };
  text: string;
  mode: "select" | "mark";
  /** mark 模式：当前划线的颜色样式；没有就是别人的内容 */
  current?: { color: HlColor; style: HlStyle } | null;
  /** mark 模式下这处有几条想法 / 讨论 */
  threads?: number;
  onHighlight?: (p: { color: HlColor; style: HlStyle }) => void;
  onRemove?: () => void;
  onThought: () => void;
  onDiscuss: () => void;
  onOpen?: () => void;
  onLookup: () => void;
  onCopy: () => void;
  onClose: () => void;
}

export function SelectionBar(props: BarProps) {
  const { rect, text, mode, current } = props;
  const ref = useRef<HTMLDivElement>(null);
  const [pref, setPref] = useState(() => current ?? loadHlPref());
  const [pos, setPos] = useState<{ left: number; top: number; below: boolean } | null>(null);
  const word = isLookupable(text) ? text.trim() : null;
  const [mini, setMini] = useState<string | null>(null);

  useEffect(() => {
    setMini(null);
    if (!word || word.includes(" ")) return;
    let live = true;
    lookupMemo(word).then((r) => live && r && setMini(`${r.entry.w}${r.entry.p ? ` /${r.entry.p}/` : ""}  ${firstMeaning(r.entry)}`));
    return () => {
      live = false;
    };
  }, [word]);

  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return;
    const w = el.offsetWidth;
    const h = el.offsetHeight;
    const mid = (rect.left + rect.right) / 2;
    const left = Math.min(window.innerWidth - w - 8, Math.max(8, mid - w / 2));
    const below = rect.top - h - 12 < 56;
    const top = below ? rect.bottom + 10 : rect.top - h - 10;
    setPos({ left, top: Math.min(window.innerHeight - h - 8, Math.max(8, top)), below });
  }, [rect.left, rect.top, rect.right, rect.bottom, mini]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && props.onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  const pick = (p: { color: HlColor; style: HlStyle }) => {
    setPref(p);
    saveHlPref(p);
    props.onHighlight?.(p);
  };

  return (
    <div
      ref={ref}
      className={`reader-ui sel-bar${pos?.below ? " below" : ""}`}
      style={pos ? { left: pos.left, top: pos.top } : { left: -9999, top: -9999 }}
      role="toolbar"
      aria-label={mode === "mark" ? "划线操作" : "选中文字的操作"}
      onMouseDown={(e) => e.preventDefault()}
    >
      {mini && (
        <button type="button" className="sel-mini" onClick={props.onLookup} title="查看完整释义">
          <span className="ellipsis">{mini}</span>
          <Icon name="chevron-right" size={14} />
        </button>
      )}
      <div className="sel-row">
        {(mode === "select" || current) && (
          <span className="sel-colors" role="group" aria-label="划线颜色">
            {HL_COLORS.map((c) => (
              <button
                key={c}
                type="button"
                className={`sel-color hl-c-${c}${current && current.color === c ? " on" : ""}`}
                aria-label={`${mode === "mark" ? "改成" : "划线："}${COLOR_NAME[c]}`}
                title={`${COLOR_NAME[c]}${STYLE_NAME[pref.style]}`}
                onClick={() => pick({ color: c, style: pref.style })}
              />
            ))}
            <span className="sel-sep" aria-hidden="true" />
            {HL_STYLES.map((s) => (
              <button
                key={s}
                type="button"
                className={`sel-style sel-style-${s}${pref.style === s ? " on" : ""}`}
                aria-label={STYLE_NAME[s]}
                aria-pressed={pref.style === s}
                title={STYLE_NAME[s]}
                onClick={() => (mode === "mark" ? pick({ color: pref.color, style: s }) : (setPref({ ...pref, style: s }), saveHlPref({ ...pref, style: s })))}
              >
                <span />
              </button>
            ))}
          </span>
        )}
      </div>
      <div className="sel-row sel-actions">
        {mode === "mark" && props.onRemove && (
          <button type="button" className="sel-act" onClick={props.onRemove}>
            <Icon name="trash" size={16} />
            删除划线
          </button>
        )}
        <button type="button" className="sel-act" onClick={props.onThought}>
          <Icon name="edit" size={16} />
          写想法
        </button>
        <button type="button" className="sel-act" onClick={props.onDiscuss}>
          <Icon name="pin" size={16} />
          讨论
        </button>
        {mode === "mark" && !!props.threads && props.onOpen && (
          <button type="button" className="sel-act" onClick={props.onOpen}>
            <Icon name="chat" size={16} />
            查看 {props.threads}
          </button>
        )}
        {word && (
          <button type="button" className="sel-act" onClick={props.onLookup}>
            <Icon name="search" size={16} />
            查词
          </button>
        )}
        <button type="button" className="sel-act" onClick={props.onCopy}>
          <Icon name="copy" size={16} />
          复制
        </button>
      </div>
    </div>
  );
}
