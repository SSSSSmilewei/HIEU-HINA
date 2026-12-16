import { useState } from "react";
import { Dialog } from "../ui";

/** 一步的小示意图：几条灰线代表讲义，右边是钉子或按钮 */
function Pic({ kind }: { kind: "find" | "kinds" | "share" | "read" }) {
  return (
    <span className="pin-guide-pic" aria-hidden="true">
      <i className="pg-line" style={{ top: 18 }} />
      <i className="pg-line short" style={{ top: 34 }} />
      <i className="pg-line" style={{ top: 50 }} />
      {kind === "find" && (
        <>
          <i className="pg-btn">划线 · 想法 · 讨论</i>
          <i className="pg-plus" style={{ top: 34 }}>
            ＋
          </i>
        </>
      )}
      {kind === "kinds" && (
        <>
          <i className="pg-dot" style={{ top: 18 }} />
          <i className="pg-dot note" style={{ top: 50 }} />
        </>
      )}
      {kind === "share" && <i className="pg-seg">只给自己 | 公开</i>}
      {kind === "read" && (
        <>
          <i className="pg-dot" style={{ top: 34 }} />
          <i className="pg-bubble" />
        </>
      )}
    </span>
  );
}

const STEPS: { title: string; body: string; pic: "find" | "kinds" | "share" | "read" }[] = [
  {
    title: "选中一段文字",
    body: "用鼠标拖选讲义里的文字（手机上长按后拖动选择范围），松开后会弹出工具条。练手题的题面也可以选。点已经划过的文字，会弹出同一个工具条。",
    pic: "find",
  },
  {
    title: "划线、写想法或发起讨论",
    body: "点颜色圆点直接划线，可以选马克笔、波浪线、直线三种样式；「写想法」记下自己的理解；「讨论」向大家提问，同学、管理员和 AI 助手都可以回答，管理员会收到通知。",
    pic: "kinds",
  },
  {
    title: "决定想法给谁看",
    body: "划线只有你自己能看到。想法默认只给自己，也可以选「公开」让同学看到并回复，之后随时能改。讨论所有人都能看到。",
    pic: "share",
  },
  {
    title: "查词、查看和回复",
    body: "选中英文单词时可以直接查词，加入生词本后在「词库」里复习。讲义右侧的钉子是想法和讨论，点开即可回复或点「我也想问」；讲义末尾列出本页所有内容。你的全部划线和想法汇总在「我的笔记」。",
    pic: "read",
  },
];

/** 划线与讨论使用说明（弹窗） */
export function PinGuide({ onClose }: { onClose: () => void }) {
  return (
    <Dialog title="划线与讨论使用说明" sub="像读书软件一样划线、写想法、和大家讨论" onClose={onClose}>
      <div className="stack" style={{ gap: 20 }}>
        <ol className="pin-guide">
          {STEPS.map((s) => (
            <li key={s.title}>
              <span className="pin-guide-text">
                <b>{s.title}</b>
                <span className="small sub">{s.body}</span>
              </span>
              <Pic kind={s.pic} />
            </li>
          ))}
        </ol>
        <p className="small sub">用键盘选中文字后，按 Tab 可以直接进入工具条，按 Esc 关闭工具条。一次最多划 1000 个字。游客可以查看所有讨论和公开的想法、查词，登录后才能划线、写想法、讨论和使用生词本。</p>
        <div className="dialog-actions">
          <button type="button" className="btn btn-primary" onClick={onClose}>
            开始使用
          </button>
        </div>
      </div>
    </Dialog>
  );
}

/** 「使用说明」按钮，点开弹窗 */
export function PinGuideButton({ className = "btn btn-quiet btn-sm", label = "使用说明" }: { className?: string; label?: string }) {
  const [open, setOpen] = useState(false);
  return (
    <>
      <button type="button" className={className} onClick={() => setOpen(true)}>
        {label}
      </button>
      {open && <PinGuide onClose={() => setOpen(false)} />}
    </>
  );
}
