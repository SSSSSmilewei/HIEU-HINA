import { useEffect, useRef, useState } from "react";
import { Prose } from "./Prose";
import { Seg } from "../ui";

/**
 * Markdown 编辑器：富文本输入的概念组件（设计演示定稿后接入发公告、钉子提问与回复、主页 README）。
 *
 * 为什么选 Markdown 而不是所见即所得：
 * - 显示端本来就走 markdown.ts（marked + 代码高亮 + KaTeX + DOMPurify 统一净化），
 *   预览就是上线后的真实样子，不存在「编辑器里一个样、发布后一个样」；
 * - 存的就是 Markdown 文本：公告正文、`.profile` 仓库的 README、将来的内容仓（Git 管理线）都是这一格式；
 * - 不引入 contenteditable 那类又重又难维护的编辑器。
 *
 * variant="full"   公告、README 等长文：全量工具栏 + 编辑/预览切换。
 * variant="inline"  钉子回复等短文：精简工具栏、自动长高，Ctrl+Enter 留给表单提交。
 * 中文加粗不需要两边加空格：markdown.ts 的 cjkStrong 专门处理过中文标点相邻的情况。
 */

interface Tool {
  label: string;
  hint?: string;
  run: () => void;
}

export function MarkdownEditor({
  value,
  onChange,
  variant = "full",
  rows,
  maxLength,
  placeholder,
  ariaLabel,
  upload,
  className,
  disabled,
  autoFocus,
  ctrlEnterSubmit,
}: {
  value: string;
  onChange: (v: string) => void;
  variant?: "full" | "inline";
  rows?: number;
  maxLength?: number;
  placeholder?: string;
  ariaLabel?: string;
  /** 图片上传：返回图片地址；不传则图片按钮插入模板文字。 */
  upload?: () => Promise<string>;
  className?: string;
  disabled?: boolean;
  /** 聚焦到输入框（钉子提问框用） */
  autoFocus?: boolean;
  /** Ctrl + Enter 触发所在的表单提交（钉子回复的发送习惯，保持不变） */
  ctrlEnterSubmit?: boolean;
}) {
  const ref = useRef<HTMLTextAreaElement>(null);
  const valueRef = useRef(value);
  valueRef.current = value;
  const [mode, setMode] = useState<"edit" | "preview">("edit");
  const full = variant === "full";
  const lineRows = rows ?? (full ? 8 : 3);

  /** 在选区两侧包上记号，选中的文字当默认值；改完把光标放回原来的选区上。 */
  const surround = (before: string, after: string, empty: string) => {
    const el = ref.current;
    if (!el || disabled) return;
    const s = el.selectionStart;
    const e = el.selectionEnd;
    const inner = value.slice(s, e) || empty;
    onChange(value.slice(0, s) + before + inner + after + value.slice(e));
    requestAnimationFrame(() => {
      el.focus();
      el.setSelectionRange(s + before.length, s + before.length + inner.length);
    });
  };

  /** 整段包成 ``` 代码块，前后自动补换行。 */
  const codeBlock = () => {
    const el = ref.current;
    if (!el || disabled) return;
    const s = el.selectionStart;
    const e = el.selectionEnd;
    const head = value.slice(0, s);
    const tail = value.slice(e);
    const pad0 = head && !head.endsWith("\n") ? "\n" : "";
    const pad1 = tail && !tail.startsWith("\n") ? "\n" : "";
    const block = `${pad0}\`\`\`\n${value.slice(s, e) || "代码"}\n\`\`\`${pad1}`;
    onChange(head + block + tail);
    requestAnimationFrame(() => {
      el.focus();
      const at = s + pad0.length + 4;
      el.setSelectionRange(at, at);
    });
  };

  /** 给选到的每一行加（或整段去掉）行首记号。 */
  const prefixLines = (prefix: string) => {
    const el = ref.current;
    if (!el || disabled) return;
    const s = el.selectionStart;
    const e = el.selectionEnd;
    const ls = value.lastIndexOf("\n", s - 1) + 1;
    const nl = value.indexOf("\n", e);
    const le = nl === -1 ? value.length : nl;
    const lines = value.slice(ls, le).split("\n");
    const allOn = lines.every((l) => l.startsWith(prefix));
    const block = lines.map((l) => (allOn ? l.slice(prefix.length) : prefix + l)).join("\n");
    onChange(value.slice(0, ls) + block + value.slice(le));
    requestAnimationFrame(() => {
      el.focus();
      el.setSelectionRange(ls, ls + block.length);
    });
  };

  const insertImage = async () => {
    if (disabled) return;
    if (!upload) {
      surround("![", "](图片地址)", "图片说明");
      return;
    }
    try {
      const url = await upload();
      const cur = valueRef.current;
      const el = ref.current;
      const at = el ? (el.selectionStart ?? cur.length) : cur.length;
      const before = cur.slice(0, at);
      const after = cur.slice(at);
      const md = `${before && !before.endsWith("\n") ? "\n" : ""}![图片说明](${url})\n`;
      onChange(before + md + after);
    } catch {
      /* 上传失败由调用方提示 */
    }
  };

  const tools: Tool[] = full
      ? [
          { label: "加粗", hint: "Ctrl + B", run: () => surround("**", "**", "重点") },
          { label: "斜体", hint: "Ctrl + I", run: () => surround("*", "*", "强调") },
          { label: "行内代码", run: () => surround("`", "`", "代码") },
          { label: "代码块", run: codeBlock },
          { label: "链接", hint: "Ctrl + K", run: () => surround("[", "](https://)", "链接文字") },
          { label: "图片", run: () => void insertImage() },
          { label: "列表", run: () => prefixLines("- ") },
          { label: "引用", run: () => prefixLines("> ") },
        ]
      : [
          { label: "加粗", run: () => surround("**", "**", "重点") },
          { label: "代码", run: () => surround("`", "`", "代码") },
          { label: "代码块", run: codeBlock },
          { label: "链接", run: () => surround("[", "](https://)", "链接文字") },
        ];

  const onKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.nativeEvent.isComposing || !(e.metaKey || e.ctrlKey)) return;
    if (e.key.toLowerCase() === "b") {
      e.preventDefault();
      surround("**", "**", "重点");
    } else if (e.key.toLowerCase() === "i") {
      e.preventDefault();
      surround("*", "*", "强调");
    } else if (e.key.toLowerCase() === "k") {
      e.preventDefault();
      surround("[", "](https://)", "链接文字");
    } else if (e.key === "Enter" && ctrlEnterSubmit) {
      e.preventDefault();
      ref.current?.form?.requestSubmit();
    }
  };

  // 轻量版自动长高，最高约 14 行
  useEffect(() => {
    if (full || !ref.current) return;
    const el = ref.current;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 360)}px`;
  }, [value, full, mode]);

  return (
    <div className={`md-editor${full ? "" : " md-editor-inline"}${className ? ` ${className}` : ""}`}>
      <div className="md-tools">
        {tools.map((t) => (
          <button key={t.label} type="button" className="btn btn-ghost btn-sm" disabled={disabled || mode === "preview"} onClick={t.run} title={t.hint}>
            {t.label}
          </button>
        ))}
        <span className="grow" />
        <Seg
          label="编辑或预览"
          flat
          value={mode}
          onChange={setMode}
          options={[
            { value: "edit" as const, label: "编辑" },
            { value: "preview" as const, label: "预览" },
          ]}
        />
      </div>
      {mode === "preview" ? (
        <div className="md-preview card card-flush">
          {value.trim() ? (
            <Prose className={`prose${full ? "" : " md-inline"}`} source={value} />
          ) : (
            <p className="small sub">还没有内容。</p>
          )}
        </div>
      ) : (
        <textarea
          ref={ref}
          className="input"
          rows={lineRows}
          value={value}
          maxLength={maxLength}
          placeholder={placeholder}
          aria-label={ariaLabel}
          spellCheck={false}
          disabled={disabled}
          autoFocus={autoFocus}
          onChange={(e) => onChange(e.target.value)}
          onKeyDown={onKeyDown}
        />
      )}
      {maxLength && value.length > maxLength * 0.85 && (
        <span className="xsmall sub md-count">
          还能写 {maxLength - value.length} 字
        </span>
      )}
    </div>
  );
}
