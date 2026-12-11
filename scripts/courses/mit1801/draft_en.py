"""为全部页面生成 .en.json 草稿：自动填好能自动填的块，列出剩余待写块。

自动处理：
- 引言引用块（每种页面类型的固定英文模板）；
- notes 页的 H1/H2 标题（从 refs/<pageId>.txt 的「===== Clip k =====」后一行取官方标题）；
- 公式块（含中文 \\text 标签的自动换英文）；
- 分割线；
其余散文块留 null，由人工（或子代理）填英文。

用法：python3 scripts/courses/mit1801/draft_en.py [pageId ...]（默认全部）
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_en import OUT, WORK, INTRO_EN, page_type, split_blocks, translate_math  # noqa: E402


def clip_titles_by_session():
    """从 OCW 课程包各会话页面抓官方片段标题：{n: [标题1, 标题2, …]}（按出现顺序）。"""
    import sys
    sys.path.insert(0, os.path.join(HERE, "..", "mit1801"))
    from build import walk  # noqa: E402
    out = {}
    for _depth, _path, title, res in walk():
        m = re.match(r"Session (\d+):", title)
        if not m:
            continue
        n = int(m.group(1))
        labels = [label for rid, label in res if re.match(r"Clip \d+:", label)]
        if labels:
            out[n] = [re.sub(r"^Clip \d+:\s*", "", l) for l in labels]
    return out


CLIPS = None


def draft(base):
    global CLIPS
    if CLIPS is None:
        CLIPS = clip_titles_by_session()
    zh = open(os.path.join(OUT, base + ".md"), encoding="utf8").read()
    zb = split_blocks(zh)
    ses_m = re.match(r"ses(\d+)-notes", base)
    titles = CLIPS.get(int(ses_m.group(1)), []) if ses_m else []
    out = {}
    todo = []
    clip_no = 0
    for i, (kind, text) in enumerate(zb):
        if kind in ("math", "hr", "code"):
            continue  # 组装时自动处理
        if i == 0 and kind == "heading":
            out[str(i)] = None
            todo.append(i)
            continue
        if kind == "heading":
            m = re.match(r"(#+) 片段 (\d+)：(.*)$", text)
            k = int(m.group(2)) if m else None
            if m and k is not None and k <= len(titles):
                out[str(i)] = f"{m.group(1)} Clip {k}: {titles[k - 1]}"
                continue
            out[str(i)] = None
            todo.append(i)
            continue
        if i == 1 and kind == "quote" and text.startswith("> 本页是"):
            out[str(i)] = "> " + INTRO_EN[page_type(base)]
            continue
        todo.append(i)
    open(os.path.join(WORK, base + ".en.json"), "w", encoding="utf8").write(
        json.dumps(out, ensure_ascii=False, indent=1))
    return len(zb), todo


def main():
    fnames = sys.argv[1:]
    if not fnames:
        fnames = sorted(f[:-3] for f in os.listdir(OUT) if f.endswith(".md") and not f.endswith(".en.md"))
    report = {}
    for base in fnames:
        n, todo = draft(base)
        report[base] = todo
        print(f"{base}: {n} 块，待写 {len(todo)} 块 {todo[:8]}{'…' if len(todo) > 8 else ''}")
    json.dump(report, open(os.path.join(WORK, "todo.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
