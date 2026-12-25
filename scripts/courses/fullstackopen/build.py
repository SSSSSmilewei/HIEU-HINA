# -*- coding: utf-8 -*-
"""生成 content/courses/fullstackopen/course.json（赫尔辛基大学 Full Stack Open，Part 0–13）。

用法（仓库根目录）：python3 scripts/courses/fullstackopen/build.py

正文页 fso-*.md / .en.md、guide、closing 是人工维护的数据（英文=上游现行英文原文，中文=协会机器辅助翻译），
本脚本只读不写；配图另见同目录 images.mjs。练手题来自 practice/p<N>.json。

校验：每章中英两页都在；guide / closing 中英结构对齐；练手题 JSON 有效性；代码题用 node 按站内
浏览器判题的口径实跑验证。
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/fullstackopen")

SITE = "https://fullstackopen.com"

# 每章：字母、标题、预计课时（1 period = 45 分钟）。标题取自该章官方小节标题。
SECTIONS = {
    "0": [("a", "课程通识与学习方法", 2), ("b", "Web 应用基础", 3)],
    "1": [("a", "React 入门与组件", 4), ("b", "JavaScript 基础强化", 3),
          ("c", "组件状态与事件处理", 4), ("d", "复杂状态与调试", 4)],
    "2": [("a", "渲染集合与调试", 3), ("b", "表单与受控组件", 3),
          ("c", "浏览器与数据获取", 3), ("d", "REST 与向后端发送数据", 4),
          ("e", "样式与错误提示", 2)],
    "3": [("a", "Express 服务端入门", 4), ("b", "部署与同源策略", 3),
          ("c", "调试与 MongoDB", 4), ("d", "生产部署与 lint", 2)],
    "4": [("a", "项目结构与测试起步", 3), ("b", "单元与集成测试", 4),
          ("c", "集合关联与用户", 3), ("d", "登录与令牌认证", 3)],
    "5": [("a", "登录表单与令牌", 3),
          ("b", "组件进阶与表单状态", 3),
          ("c", "React 组件测试", 4),
          ("d", "Playwright 端到端测试", 3),
          ("e", "React Router 与 UI 库", 3)],
    "6": [("a", "Flux 架构与 Zustand", 3),
          ("b", "Zustand 进阶与测试", 3),
          ("c", "TanStack Query 与 Context", 3),
          ("d", "Redux（旧版教材，已移出主线）", 3)],
    "7": [("a", "React Hook 进阶", 3),
          ("b", "打包工具：Vite 与 esbuild", 3),
          ("c", "类组件与其他专题", 2),
          ("d", "扩展 BlogList 练习", 2)],
    "8": [("a", "GraphQL 与 Apollo Server", 3), ("b", "Apollo Client 与缓存", 3),
          ("c", "GraphQL 后端与用户", 3), ("d", "登录与缓存更新", 2),
          ("e", "Fragments 与订阅", 3)],
    "9": [("a", "TypeScript 核心概念", 2),
          ("b", "类型系统入门", 3),
          ("c", "类型进阶与工具链", 3),
          ("d", "React 与 TypeScript", 3),
          ("e", "在现有代码库上工作", 3)],
    "10": [("a", "React Native 入门", 3), ("b", "核心组件与样式", 3),
           ("c", "网络请求与 GraphQL", 2), ("d", "测试与扩展", 2)],
    "11": [("a", "持续集成概念", 2), ("b", "GitHub Actions 入门", 3),
           ("c", "部署系统实践", 2), ("d", "Pull Request 工作流", 2),
           ("e", "可视化与周期任务", 2)],
    "12": [("a", "容器技术入门", 2), ("b", "Dockerfile 与 compose", 3),
           ("c", "容器化开发与生产", 3)],
    "13": [("a", "关系型数据库与 Sequelize", 3), ("b", "应用结构与用户管理", 3),
           ("c", "迁移与多对多关系", 3)],
}

# 模块标题的主题（6–14 字）与摘要（官方该部分引言的一两句）
PARTS = {
    "0": ("入门与 Web 开发基础",
          "在这一章节，我们将首先了解自己是否适合本门课程。之后，我们将概述 Web 开发的基础知识，"
          "还将谈论过去几十年间 Web 应用开发的进展。"),
    "1": ("React 入门",
          "在这一章节，我们将熟悉 React 库，并用它来编写在浏览器中运行的代码。"
          "我们还将学习对理解 React 很重要的 JavaScript 特性。"),
    "2": ("渲染数据与服务器通信",
          "让我们继续介绍 React：渲染数据集合、用 HTML 表单提交数据、从远程服务器获取并处理数据，"
          "以及向应用添加 CSS 样式的几种简单方法。"),
    "3": ("Node.js 与 Express 后端",
          "我们将重点转向后端：用 Express 库在 Node.js 中实现一个简单的 REST API，"
          "把应用的数据存进 MongoDB 数据库，最后把应用部署到互联网上。"),
    "4": ("后端测试与用户认证",
          "我们继续后端的工作：第一大主题是为后端编写单元测试与集成测试，"
          "之后实现用户的认证（authentication）与授权（authorization）。"),
    "5": ("React 测试、登录与路由",
          "我们回到前端：实现基于令牌的登录，学习测试 React 代码的不同方式，并用 React Router 和 UI 库完善应用的界面。"),
    "6": ("状态管理",
          "应用变大后，状态管理应该移出 React 组件。这一部分介绍 Zustand、TanStack Query 和 Context；旧版的 Redux 教材保留在最后一章供查阅。"),
    "7": ("Hook、打包与扩展专题",
          "这一部分涉及几个主题：React 的更多 Hook 与自定义 Hook、打包工具 Vite 和 esbuild、类组件等扩展话题，以及继续完善 BlogList 应用的练习。"),
    "8": ("GraphQL",
          "这部分课程介绍 GraphQL：浏览器与服务器通信中 REST 的替代方案。"),
    "9": ("TypeScript",
          "这一部分是关于 TypeScript 的：微软开发的开源类型化 JavaScript 超集，可以编译成普通 JavaScript。"
          "学完后你应该能看懂、开发并配置 TypeScript 项目。"),
    "10": ("React Native 移动开发",
           "我们将学习用 React Native 框架以 JavaScript 和 React 构建原生的 Android 与 iOS 应用，"
           "从零开始开发一个完整的移动应用。"),
    "11": ("持续集成与部署",
           "功能写完之后，怎么发布、怎么管理线上版本？这一部分讲为什么要用 CI/CD 系统、"
           "它能帮你做什么，以及怎么上手所有 GitHub 用户都能用的 GitHub Actions。"),
    "12": ("容器技术与 Docker",
           "我们将学习如何把代码打包成标准的软件单元——容器：为 Node.js 和 React 项目创建不可变的执行环境，"
           "并轻松纳入多种服务。"),
    "13": ("关系型数据库",
           "课程前几部分用的是 MongoDB 这类 NoSQL 文档数据库。这一部分回到关系型数据库，"
           "用 Node.js 配合开源世界第一的 PostgreSQL，并重点使用 Sequelize 库。"),
}


# ---------- 结构对齐检查（软性：统计 + 超阈值报警，不中止） ----------

FENCE2 = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+")
HR_RE = re.compile(r"^ {0,3}(?:[-*_]\s*){3,}$")
LIST_RE = re.compile(r"^ {0,3}(?:[-*+]|\d+[.)])\s+")
TABLE_RE = re.compile(r"^ {0,3}\|.*\|")
MATH_RE = re.compile(r"^ {0,3}\$\$")


def split_blocks(md):
    """与 src/client/bilingual.ts 的拆分口径一致（照抄 cs188 build.py，改容错）。"""
    lines = md.replace("\r\n", "\n").split("\n")
    blocks, i, n = [], 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if FENCE2.match(line):
            buf = [line]
            i += 1
            while i < n:
                buf.append(lines[i])
                if FENCE2.match(lines[i]) and len(buf) > 1:
                    i += 1
                    break
                i += 1
            blocks.append(("code", "\n".join(buf)))
            continue
        if MATH_RE.match(line):
            buf = [line]
            i += 1
            while i < n:
                buf.append(lines[i])
                if lines[i].rstrip().endswith("$$") and len(buf) > 1:
                    i += 1
                    break
                i += 1
            blocks.append(("math", "\n".join(buf)))
            continue
        h = HEADING_RE.match(line)
        if h:
            blocks.append(("heading", line))
            i += 1
            continue
        if HR_RE.match(line):
            blocks.append(("hr", line))
            i += 1
            continue
        if TABLE_RE.match(line):
            buf = [line]
            i += 1
            while i < n and lines[i].strip() and lines[i].lstrip().startswith("|"):
                buf.append(lines[i])
                i += 1
            blocks.append(("table", "\n".join(buf)))
            continue
        if LIST_RE.match(line):
            buf = [line]
            i += 1
            while i < n:
                cur = lines[i]
                if not cur.strip():
                    if i + 1 < n and (LIST_RE.match(lines[i + 1]) or re.match(r"^ {2,}|\t", lines[i + 1])):
                        buf.append(cur)
                        i += 1
                        continue
                    break
                if FENCE2.match(cur) or HEADING_RE.match(cur) or HR_RE.match(cur):
                    break
                buf.append(cur)
                i += 1
            blocks.append(("list", "\n".join(buf)))
            continue
        buf = [line]
        i += 1
        while i < n:
            cur = lines[i]
            if (not cur.strip() or FENCE2.match(cur) or HEADING_RE.match(cur) or HR_RE.match(cur)
                    or MATH_RE.match(cur) or LIST_RE.match(cur) or TABLE_RE.match(cur)):
                break
            buf.append(cur)
            i += 1
        blocks.append(("paragraph", "\n".join(buf)))
    return blocks


def strip_note(t):
    return re.sub(r"^>[^\n]*\n\n", "", t, count=1)


def hlevel(b):
    m = HEADING_RE.match(b)
    return len(m.group(1)) if m else 0


def compare_structure(en, zh):
    """返回统计 dict；段落偏差 >10% 记 warn。"""
    eb = split_blocks(strip_note(en))
    zb = split_blocks(strip_note(zh))

    def count(bs, kind):
        return sum(1 for k, _ in bs if k == kind)
    eh = [b for k, b in eb if k == "heading"]
    zh_ = [b for k, b in zb if k == "heading"]
    levels_eq = len(eh) == len(zh_) and [hlevel(x) for x in eh] == [hlevel(x) for x in zh_]
    n_para_en, n_para_zh = count(eb, "paragraph"), count(zb, "paragraph")
    n_code_en, n_code_zh = count(eb, "code"), count(zb, "code")
    n_list_en, n_list_zh = count(eb, "list"), count(zb, "list")
    code_diff = sum(1 for (ka, a), (kb, b) in zip([(k, b) for k, b in eb if k == "code"],
                                                 [(k, b) for k, b in zb if k == "code"])
                    if a.strip() != b.strip())
    para_dev = abs(n_para_en - n_para_zh) / max(n_para_en, n_para_zh) if n_para_en or n_para_zh else 0
    return {
        "headings": (len(eh), len(zh_), levels_eq),
        "code": (n_code_en, n_code_zh, code_diff),
        "lists": (n_list_en, n_list_zh),
        "paras": (n_para_en, n_para_zh, round(para_dev, 3)),
        "blocks": (len(eb), len(zb)),
    }


# ---------- 练手题 ----------

def load_practice():
    """practice/p<N>.json → {条目 id: [题目]}，并做 JSON/格式自检。"""
    out, errors = {}, []
    d = os.path.join(HERE, "practice")
    for f in sorted(os.listdir(d)):
        if not f.endswith(".json"):
            continue
        data = json.load(open(os.path.join(d, f), encoding="utf8"))
        for item_id, qs in data.items():
            out.setdefault(item_id, []).extend(qs)
    for item_id, qs in out.items():
        for q in qs:
            if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,47}", q.get("id", "")):
                errors.append(f"{item_id}/{q.get('id')}：题目 id 不合法")
            if q["type"] == "choice" and (not isinstance(q["answer"], int) or q["answer"] >= len(q["options"])):
                errors.append(f"{q['id']}：choice 答案下标不合法")
            if q["type"] == "text" and not q.get("answer"):
                errors.append(f"{q['id']}：text 题缺 answer")
            if q["type"] == "code" and not q.get("tests"):
                errors.append(f"{q['id']}：code 题缺 tests")
    return out, errors


JS_HARNESS = r"""
const fs = require("fs");
const questions = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
// 与站内 src/client/practice/run.ts 的 JS_WORKER 同口径
function runOne(code, t) {
  let stdout = "", stderr = "";
  const lines = t.stdin.split("\n");
  if (lines[lines.length - 1] === "") lines.pop();
  const fmt = (a) => a.map((x) => typeof x === "string" ? x : JSON.stringify(x)).join(" ");
  const con = { log: (...a) => { stdout += fmt(a) + "\n"; }, error: (...a) => { stderr += fmt(a) + "\n"; } };
  try { new Function("console", "readLine", "input", code)(con, () => lines.shift() ?? null, t.stdin); }
  catch (err) { stderr += String((err && err.stack) || err).split("\n").slice(0, 3).join("\n"); }
  return { stdout, stderr };
}
function normalizeOutput(s) {
  return s.replace(/\r\n?/g, "\n").split("\n").map((l) => l.replace(/\s+$/, "")).join("\n").replace(/\n+$/, "");
}
let bad = 0;
for (const q of questions) {
  if (q.type !== "code") continue;
  for (const t of q.tests) {
    const r = runOne(q.solution, t);
    const ok = normalizeOutput(r.stdout) === normalizeOutput(t.stdout) && !r.stderr.trim();
    if (!ok) {
      bad++;
      console.log(`FAIL ${q.id} [${t.name}]\n  got:  ${JSON.stringify(normalizeOutput(r.stdout))}\n  want: ${JSON.stringify(normalizeOutput(t.stdout))}\n  stderr: ${r.stderr.trim().slice(0, 200)}`);
    }
  }
}
process.exit(bad ? 1 : 0);
"""


def verify_code_practice(practice):
    """把所有 code 题喂给 node，用站内判题口径实跑参考答案，比对 stdout。"""
    codes = [q for qs in practice.values() for q in qs if q["type"] == "code"]
    if not codes:
        print("（没有代码题）")
        return 0
    tmp = os.path.join(ROOT, ".staging", "fso-practice-check.json")
    js = os.path.join(ROOT, ".staging", "fso-practice-check.cjs")  # 仓库 package.json 是 ESM，harness 用 CommonJS
    with open(tmp, "w", encoding="utf8") as f:
        json.dump(codes, f, ensure_ascii=False)
    with open(js, "w", encoding="utf8") as f:
        f.write(JS_HARNESS)
    r = subprocess.run(["node", js, tmp], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout or r.stderr)
        sys.exit("练手题里的代码题没通过 node 实跑验证（见上）")
    print(f"代码题 {len(codes)} 道 × 全部测试用 node 实跑通过")
    os.remove(tmp)
    os.remove(js)
    return len(codes)


# ---------- 组装 ----------

def official_links(part):
    return [
        {"kind": "website", "label": "官方中文页", "url": f"{SITE}/zh/part{part}"},
        {"kind": "website", "label": "官方英文页", "url": f"{SITE}/en/part{part}"},
    ]


def build():
    errors = []
    os.makedirs(OUT, exist_ok=True)
    practice, perr = load_practice()
    errors += perr
    n_code = verify_code_practice(practice)  # 先用 node 实跑验证，再写 course.json

    # 1. 章节页（只核对在不在，正文不改）
    used_items = []
    for part, sections in SECTIONS.items():
        for letter, title, periods in sections:
            pid = f"fso-{part}{letter}"
            for suffix in (".md", ".en.md"):
                if not os.path.exists(os.path.join(OUT, pid + suffix)):
                    errors.append(f"{pid}：缺页面 {pid}{suffix}")
            used_items.append({"id": pid, "part": part, "letter": letter, "title": title, "periods": periods})
    for item_id in practice:
        if item_id not in {u["id"] for u in used_items}:
            errors.append(f"练手题挂在不存在的条目上：{item_id}")

    # 2. 自编双语页（guide / closing）
    for pid, title in [("guide", "学习指南"), ("closing", "结课指引")]:
        for suffix in (".md", ".en.md"):
            if not os.path.exists(os.path.join(OUT, pid + suffix)):
                errors.append(f"{pid}：缺自编页面 {pid}{suffix}")
        if all(os.path.exists(os.path.join(OUT, pid + s)) for s in (".md", ".en.md")):
            st = compare_structure(open(os.path.join(OUT, pid + ".en.md"), encoding="utf8").read(),
                                   open(os.path.join(OUT, pid + ".md"), encoding="utf8").read())
            if st["headings"][0] != st["headings"][1] or not st["headings"][2]:
                errors.append(f"{pid}：中英标题结构不一致（en {st['headings'][0]} / zh {st['headings'][1]}）")
            if st["paras"][0] != st["paras"][1] or st["code"][0] != st["code"][1] or st["lists"][0] != st["lists"][1]:
                errors.append(f"{pid}：中英结构不一致（段落 en {st['paras'][0]}/zh {st['paras'][1]}，"
                              f"代码 {st['code'][0]}/{st['code'][1]}，列表 {st['lists'][0]}/{st['lists'][1]}）")

    # 3. course.json
    old = json.load(open(os.path.join(OUT, "course.json"), encoding="utf8"))
    modules = [{
        "id": "start", "title": "开始之前",
        "summary": "双语课程怎么在站内学、练习怎么做、证书怎么拿，先看这一页。",
        "items": [{
            "id": "guide", "kind": "reading", "title": "开始之前：这门课怎么学", "periods": 1,
            "pages": [{"id": "guide", "title": "学习指南"}], "videos": [],
            "links": [
                {"kind": "website", "label": "官方中文站", "url": f"{SITE}/zh/"},
                {"kind": "website", "label": "官方英文站", "url": f"{SITE}/en/"},
                {"kind": "repo", "label": "官方内容仓库（GitHub）",
                 "url": "https://github.com/fullstack-hy2020/fullstack-hy2020.github.io"},
                {"kind": "other", "label": "官方证书与学分说明",
                 "url": f"{SITE}/en/part0/general_info#course-certificate"},
                {"kind": "forum", "label": "官方 Discord 社区",
                 "url": "https://study.cs.helsinki.fi/discord/join/fullstack/"},
            ], "practice": [],
        }],
    }]
    for part in sorted(SECTIONS, key=int):
        items = []
        for it in [u for u in used_items if u["part"] == part]:
            item = {
                "id": it["id"], "kind": "reading", "title": f"{it['part']}{it['letter']} {it['title']}",
                "periods": it["periods"],
                "pages": [{"id": it["id"], "title": it["title"]}],
                "videos": [], "links": official_links(part),
                "practice": practice.get(it["id"], []),
            }
            items.append(item)
        theme, summary = PARTS[part]
        modules.append({"id": f"part-{part}", "title": f"Part {part}：{theme}", "summary": summary, "items": items})
    modules.append({
        "id": "finish", "title": "结课",
        "summary": "怎么自查完成度、怎么申请证书、学完之后往哪走。",
        "items": [{
            "id": "closing", "kind": "reading", "title": "结课：完成度自查与证书", "periods": 1,
            "pages": [{"id": "closing", "title": "结课指引"}], "videos": [],
            "links": [
                {"kind": "other", "label": "官方练习提交系统（证书在这里下载）",
                 "url": "https://studies.cs.helsinki.fi/stats/courses/fullstackopen"},
                {"kind": "other", "label": "官方证书与学分说明",
                 "url": f"{SITE}/en/part0/general_info#course-certificate"},
                {"kind": "website", "label": "官方中文站（进阶部分）", "url": f"{SITE}/zh/"},
            ], "practice": [],
        }],
    })

    total_periods = sum(it["periods"] for m in modules for it in m["items"])
    course = {
        "format": "hiana-course@1",
        "slug": "fullstackopen",
        "title": "Full Stack Open：全栈 Web 开发（Full Stack Open）",
        "titleEn": "Full Stack Open",
        "category": old.get("category", "Web开发"),
        "provider": "University of Helsinki",
        "instructors": ["Matti Luukkainen", "Kalle Ilves", "Jami Kousa"],
        "language": "JavaScript, TypeScript, React, Node.js, GraphQL",
        "prerequisites": old.get("prerequisites",
                                 "具备良好的编程技能、基本的网络编程和数据库知识，并且了解使用 Git 这个版本控制系统的基础知识。"),
        "difficulty": 3,
        "hours": f"约 {round(total_periods * 45 / 60)} 小时",
        "summary": old.get("summary", ""),
        "tags": old.get("tags", []),
        "license": ("教材正文为 Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0，见官方内容仓库的 LICENSE）；"
                    "中文为海纳协会机器辅助翻译的非官方译文，按同一协议共享，仅供非商业学习；配图来自官方内容仓库（转为 WebP）；"
                    "导览与练习题 © 海纳协会。"),
        "intro": old.get("intro", {}),
        "links": [
            {"kind": "website", "label": "官方中文站", "url": f"{SITE}/zh/"},
            {"kind": "website", "label": "官方英文站", "url": f"{SITE}/en/"},
            {"kind": "repo", "label": "官方内容仓库（GitHub）",
             "url": "https://github.com/fullstack-hy2020/fullstack-hy2020.github.io"},
            {"kind": "other", "label": "官方证书与学分说明",
             "url": f"{SITE}/en/part0/general_info#course-certificate"},
            {"kind": "forum", "label": "官方 Discord 社区",
             "url": "https://study.cs.helsinki.fi/discord/join/fullstack/"},
        ],
        "modules": modules,
    }

    if errors:
        print("校验没过：", file=sys.stderr)
        for e in errors:
            print("  -", e, file=sys.stderr)
        sys.exit(1)

    for m in course["modules"]:
        for it in m["items"]:
            if it["id"] == "fso-6d":
                it["optional"] = True  # 上游已移出课程的旧教材
    with open(os.path.join(OUT, "course.json"), "w", encoding="utf8") as f:
        json.dump(course, f, ensure_ascii=False, indent=2)
        f.write("\n")

    # 4. 汇报统计
    n_items = sum(len(m["items"]) for m in modules)
    n_all_pages = sum(len(it["pages"]) for m in modules for it in m["items"])
    n_q = sum(len(it["practice"]) for m in modules for it in m["items"])
    print(f"course.json：{len(modules)} 个模块、{n_items} 个条目、{n_all_pages} 个页面；"
          f"练手题 {n_q} 道（其中代码题 {n_code} 道，node 实跑通过）")
    print(f"章节页：{len(used_items)} 章双语；条目 periods 合计 {total_periods}（{round(total_periods * 45 / 60)} 小时）")


if __name__ == "__main__":
    build()
