# -*- coding: utf-8 -*-
"""生成 content/courses/fullstackopen/（赫尔辛基大学 Full Stack Open，Part 0–13）。

用法（仓库根目录）：python3 scripts/courses/fullstackopen/build.py

数据来源（不进仓库）：
- .staging/fso-repo        官方内容仓库（分支 source），src/content/<part>/{zh,en}/part<N><字母>.md
- .staging/fso-cache/vintage_map.json  每个章节中文翻译对应的英文版本（head 或 git 历史 commit）；
  缺失或不全时自动重跑 .staging/fso-cache/match_vintages.py 补齐（约 10 分钟）。

产物（content/courses/fullstackopen/）：
- fso-<N><字母>.md / .en.md   58 个章节的中英双语页（中文=官方中文翻译，英文=对应版本的官方英文原文），
  顶部各带一行来源说明引用块；清洗规则：去 frontmatter、去 <div class="content"/"intro"> 包装、
  中文去全部 <!-- --> 英文注释、图片改 jsdelivr CDN 绝对链接、站内相对链接改官方站绝对链接。
- guide.md / guide.en.md、closing.md / closing.en.md   自编双语页（人工维护，本脚本校验对齐）。
- course.json（hiana-course@1）：start + part-0..part-13 + finish 共 16 个模块，
  练手题挂在各部分第一个（或对应）阅读条目上，来自 practice/p<N>.json。

校验：中英结构对齐统计（标题/代码块/列表/段落）；练手题 JSON 有效性；代码题用 node 按站内
浏览器判题的口径（new Function + console.log/readLine/input，stdout 逐行去尾空白比对）实跑验证。
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
REPO = os.path.join(ROOT, ".staging/fso-repo")
CACHE = os.path.join(ROOT, ".staging/fso-cache")
VINTAGE = os.path.join(CACHE, "vintage_map.json")
OUT = os.path.join(ROOT, "content/courses/fullstackopen")

CDN = "https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source"
SITE = "https://fullstackopen.com"

# 官方中文翻译落后于英文新版的两处补丁：补译缺失段落，让 alignBilingualBlocks 能逐段配对。
# clean_md 之后、写盘之前按精确锚点替换；官方上游更新导致锚点失效时会报错而不是静默丢补丁。
ZH_PATCHES = {
    # part5b：英文新版新增「更新后的全栈开发者誓言」一节，官方中文缺失；练习编号也落后一节
    "5b": [(
        '<div class="tasks">\n\n### Exercises 5.5.-5.10.\n',
        '### 更新后的全栈开发者誓言\n\n'
        '需要协调的部件数量在增加，与此同时，「在一个错误的地方找 bug」这种情况出现的概率也在上升。'
        '所以我们要更加系统化。\n\n'
        '所以我们应当再一次扩展我们的誓言：\n\n'
        '全栈开发<i>极其困难</i>，因此我要使用一切可能的手段让它变得简单\n\n'
        '- 我会始终让浏览器的开发者控制台保持打开\n'
        '- 我会使用浏览器开发者工具的网络标签页，确保前端和后端按照我的预期进行通信\n'
        '- 我会时刻关注服务器的状态，确保前端发送的数据按照我的预期被保存\n'
        '- 我会时刻关注数据库：后端是否以正确的格式把数据保存在那里\n'
        '- 我会以小步前进\n'
        '- <i>当我怀疑前端有 bug 时，我会先确认后端工作正常</i>\n'
        '- <i>当我怀疑后端有 bug 时，我会先确认前端工作正常</i>\n'
        '- 我会写很多 _console.log_ 语句，确保我理解代码和测试的行为，并帮助定位问题\n'
        '- 如果我的代码不能工作，我不会继续写更多代码，而是开始删代码，直到它能工作，'
        '或者回退到一切正常的那个状态\n'
        '- 如果某个测试没有通过，我会先确认被测试的功能在应用中工作正常\n'
        '- 当我在课程 Discord 频道或其他地方寻求帮助时，我会好好组织我的问题，'
        '参见[这里](https://fullstackopen.com/en/part0/general_info#how-to-get-help-in-discord)\n\n'
        '<div class="tasks">\n\n### Exercises 5.5.-5.11.\n',
    )],
    # part8a：英文新版把「运行脚本」段落挪进 Apollo Studio Explorer 一节，官方中文还留在旧位置
    "8a": [(
        '() => persons\n```\n\n通过在终端运行`node index.js`来启动服务器。\n\n### Apollo Studio Explorer\n',
        '() => persons\n```\n\n### Apollo Studio Explorer\n\n'
        '让我们在<i>package.json</i>中添加以下脚本来运行应用：\n\n'
        '```json\n'
        '{\n'
        '  //...\n'
        '  "scripts": {\n'
        '    "start": "node index.js", // highlight-line\n'
        '    "dev": "node --watch index.js", // highlight-line\n'
        '    // ...\n'
        '  }\n'
        '}\n'
        '```\n',
    )],
}

ZH_NOTE = ("> 本页是 Full Stack Open 官方教材（© University of Helsinki，CC BY-NC-SA 3.0）"
           "对应章节的官方中文翻译，按原样收录，仅供本校内部非商业学习交流；"
           "右侧/下方英文为同一章节的官方英文原文。\n\n")
EN_NOTE = ("> This page is the official Chinese translation of the corresponding chapter of the "
           "Full Stack Open course material (© University of Helsinki, CC BY-NC-SA 3.0), "
           "reproduced as-is for non-commercial study within our school only; "
           "the English shown beside/below is the official English original of the same chapter.\n\n")

# 官方已废弃（part 6e）或英文独有（part 9e，无中文）的章节不收录
SKIP = {"6e"}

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
    "5": [("a", "登录表单与令牌", 3), ("b", "组件进阶与表单状态", 3),
          ("c", "React 组件测试", 4), ("d", "Playwright 端到端测试", 3),
          ("e", "Cypress 端到端测试", 2)],
    "6": [("a", "Flux 架构与 Redux", 3), ("b", "Redux Toolkit 进阶", 3),
          ("c", "异步操作与 redux-thunk", 3), ("d", "React Query 数据管理", 3)],
    "7": [("a", "React Router 路由", 3), ("b", "自定义 Hook", 3),
          ("c", "UI 组件库", 2), ("d", "Webpack 与打包", 3),
          ("e", "类组件与虚拟 DOM", 2), ("f", "综合练习 7.9–7.21", 2)],
    "8": [("a", "GraphQL 与 Apollo Server", 3), ("b", "Apollo Client 与缓存", 3),
          ("c", "GraphQL 后端与用户", 3), ("d", "登录与缓存更新", 2),
          ("e", "Fragments 与订阅", 3)],
    "9": [("a", "TypeScript 核心概念", 2), ("b", "类型系统入门", 3),
          ("c", "类型进阶与工具链", 3), ("d", "React 与 TypeScript", 3)],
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
    "5": ("React 测试与登录",
          "我们回到前端：学习测试 React 代码的不同方式，并实现基于令牌的认证，让用户可以登录我们的应用。"),
    "6": ("Redux 状态管理",
          "应用变大后，状态管理应该移出 React 组件。这一部分介绍目前最流行的 React 应用状态管理方案 Redux。"),
    "7": ("路由、样式与打包",
          "这一部分涉及几个主题：React Router 与应用导航、更多添加 CSS 样式的办法、"
          "Webpack 打包原理，以及钩子函数与自定义 Hook。"),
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


# ---------- vintage map ----------

def ensure_vintage_map():
    expected = 59  # 官方仓库 zh 全部章节（含 6e、7e、7f）
    if os.path.exists(VINTAGE):
        try:
            if len(json.load(open(VINTAGE, encoding="utf8"))) >= expected:
                return
        except Exception:
            pass
    script = os.path.join(CACHE, "match_vintages.py")
    if not os.path.exists(script):
        sys.exit(f"缺 {VINTAGE}，也找不到 {script}，先按任务说明把匹配脚本放好")
    print("vintage_map 不全，重跑匹配脚本（约 10 分钟）……", flush=True)
    subprocess.run([sys.executable, "-u", script], check=True,
                   stdout=open(os.path.join(CACHE, "match.log"), "w"),
                   stderr=subprocess.STDOUT)


# ---------- 清洗 ----------

FENCE_RE = re.compile(r"^ {0,3}(```+|~~~+)")


def strip_frontmatter(t):
    return re.sub(r"\A---\n.*?\n---\n", "", t.strip(), count=1, flags=re.S)


def split_fences(t):
    """把文本拆成 [(is_fence, text), ...]，注释/包装处理只作用于非围栏段。"""
    out, buf, fence = [], [], False
    for line in t.split("\n"):
        if FENCE_RE.match(line):
            if fence:
                out.append((False, "\n".join(buf)))
                out.append((True, line))
                buf, fence = [], False
            else:
                out.append((False, "\n".join(buf)))
                out.append((True, line))
                buf, fence = [], True
        else:
            buf.append(line)
    out.append((False, "\n".join(buf)))
    return out


def remove_comments(t):
    """去掉全部 <!-- ... --> HTML 注释（中文里是英文底稿，英文里按原样没有）。"""
    return re.sub(r"<!--.*?-->", "", t, flags=re.S)


def strip_wrappers(t):
    """去掉页面外层包装 div（content/intro），保留语义块（tasks 等练习框）。围栏内不碰。"""
    lines = t.split("\n")
    stack, out, dropped = [], [], 0
    fence = False
    for line in lines:
        if FENCE_RE.match(line):
            fence = not fence
            out.append(line)
            continue
        if fence:
            out.append(line)
            continue
        s = line.strip()
        if re.fullmatch(r'<div class="(content|intro)">', s):
            stack.append(s)
            dropped += 1
            continue
        if re.fullmatch(r'<div class="tasks">', s):
            stack.append(s)
            out.append(line)
            continue
        if s == "</div>" and stack:
            kind = stack.pop()
            if "tasks" in kind:
                out.append(line)
            else:
                dropped += 1
            continue
        # 注释删掉后剩下的空标题（“### ”）一并去掉
        if re.fullmatch(r"#{1,6}\s*", s):
            continue
        # 官方中文行首常带一个空格，去掉它（围栏外）
        if line.startswith(" ") and not line.startswith("  "):
            line = line[1:]
        out.append(line)
    return "\n".join(out), (len(stack), dropped)


def fix_images(t):
    def repl(m):
        path = m.group(1)
        base = "src/images/" if path.startswith("part-") else "src/content/images/"
        return f"]({CDN}/{base}{path})"
    t = re.sub(r"\]\((?:\.\./)+images/([^)\s]+)\)", repl, t)
    # ../../assets/teht/44.png 这类练习图，在官方仓库 src/content/assets/ 下
    t = re.sub(r"\]\((?:\.\./)+assets/([^)\s]+)\)",
               lambda m: f"]({CDN}/src/content/assets/{m.group(1)})", t)
    t = re.sub(r'src="(?:\.\./)+images/([^"]+)"',
               lambda m: f'src="{CDN}/src/content/images/{m.group(1)}"', t)
    return t


def fix_links(t, lang):
    """站内相对链接 → 官方站绝对链接（否则在本站会 404）。"""
    def repl(m):
        url = m.group(2)
        if url.startswith("/zh/") or url.startswith("/en/"):
            return f"]({SITE}{url}"
        return f"]({SITE}/{'zh' if lang == 'zh' else 'en'}{url}"
    t = re.sub(r"(\]\()(/[^)#\s]*)", repl, t)
    # ](../part2) 这种指向前后一部分页面的相对链接
    lang_seg = "zh" if lang == "zh" else "en"
    t = re.sub(r"(\]\()((?:\.\./)+)((?:zh/|en/)?part\d[^)#\s]*)",
               lambda m: f"]({SITE}/{lang_seg}/{m.group(3)}", t)
    return t


def clean_md(src, lang):
    t = strip_frontmatter(src)
    # 1) 注释删除按围栏分段做（不碰代码示例）
    texts = []
    for is_fence, seg in split_fences(t):
        texts.append(seg if is_fence else remove_comments(seg))
    t = "\n".join(texts)
    # 2) 包装 div 剥除要通篇做（开标签和闭标签可能隔着代码围栏）
    t, (unclosed, dropped) = strip_wrappers(t)
    t = fix_images(t)
    t = fix_links(t, lang)
    t = re.sub(r"\n{3,}", "\n\n", t)  # 连续空行压成一个
    return t.strip() + "\n", unclosed, dropped


def en_text(part, letter, entry):
    path = f"src/content/{part}/en/part{part}{letter}.md"
    if entry["mode"] == "head":
        with open(os.path.join(REPO, path), encoding="utf8") as f:
            return f.read()
    r = subprocess.run(["git", "-C", REPO, "show", f"{entry['commit']}:{path}"],
                       capture_output=True, text=True, check=True)
    return r.stdout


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
    errors, warns, stats = [], [], []
    os.makedirs(OUT, exist_ok=True)
    ensure_vintage_map()
    vintage = json.load(open(VINTAGE, encoding="utf8"))
    practice, perr = load_practice()
    errors += perr
    n_code = verify_code_practice(practice)  # 先用 node 实跑验证，再写 course.json

    # 1. 章节页
    n_pages, para_equal = 0, 0
    used_items = []
    for part, sections in SECTIONS.items():
        for letter, title, periods in sections:
            key = f"{part}{letter}"
            if key in SKIP:
                continue
            if key not in vintage:
                errors.append(f"{key}：vintage_map 里没有（先跑 match_vintages.py）")
                continue
            entry = vintage[key]
            pid = f"fso-{part}{letter}"
            zh_src = open(os.path.join(REPO, f"src/content/{part}/zh/part{part}{letter}.md"), encoding="utf8").read()
            zh, zh_u, _ = clean_md(zh_src, "zh")
            # 官方中文翻译落后于英文新版的两处：由我们补译，保证逐段对齐（锚点失效时报错，不静默）
            for old, new in ZH_PATCHES.get(key, []):
                if old not in zh:
                    errors.append(f"{pid}：ZH_PATCH 锚点没找到，补丁没法应用")
                else:
                    zh = zh.replace(old, new, 1)
            en_src = en_text(part, letter, entry)
            en, en_u, _ = clean_md(en_src, "en")
            if zh_u or en_u:
                warns.append(f"{pid}：包装 div 未配平（zh {zh_u} / en {en_u}）")
            open(os.path.join(OUT, pid + ".md"), "w", encoding="utf8").write(ZH_NOTE + zh)
            open(os.path.join(OUT, pid + ".en.md"), "w", encoding="utf8").write(EN_NOTE + en)
            st = compare_structure(EN_NOTE + en, ZH_NOTE + zh)
            stats.append((pid, entry["mode"], entry["score"], st))
            if st["paras"][0] == st["paras"][1]:
                para_equal += 1
            elif st["paras"][2] > 0.10:
                warns.append(f"{pid}：中英段落数偏差 >10%（en {st['paras'][0]} / zh {st['paras'][1]}）")
            if st["headings"][0] != st["headings"][1] or not st["headings"][2]:
                warns.append(f"{pid}：标题数或层级不一致（en {st['headings'][0]} / zh {st['headings'][1]}）")
            used_items.append({"id": pid, "part": part, "letter": letter, "title": title,
                               "periods": periods})
            n_pages += 1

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
        "summary": "官方双语课程怎么在站内学、练习怎么做、证书怎么拿，先看这一页。",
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
        "license": ("教材正文为 Full Stack Open 官方内容（© University of Helsinki，CC BY-NC-SA 3.0），"
                    "官方中文翻译与官方英文原文均按原样收录，仅供校内非商业学习交流；"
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

    with open(os.path.join(OUT, "course.json"), "w", encoding="utf8") as f:
        json.dump(course, f, ensure_ascii=False, indent=1)

    # 4. 汇报统计
    n_items = sum(len(m["items"]) for m in modules)
    n_all_pages = sum(len(it["pages"]) for m in modules for it in m["items"])
    n_q = sum(len(it["practice"]) for m in modules for it in m["items"])
    print(f"course.json：{len(modules)} 个模块、{n_items} 个条目、{n_all_pages} 个页面；"
          f"练手题 {n_q} 道（其中代码题 {n_code} 道，node 实跑通过）")
    print(f"章节页：{n_pages} 章双语；条目 periods 合计 {total_periods}（{round(total_periods * 45 / 60)} 小时）")
    print(f"中英段落数一致的章节：{para_equal}/{n_pages}")
    if warns:
        print(f"警告 {len(warns)} 条：")
        for w in warns:
            print("  -", w)
    # 每部分章节数
    by_part = {}
    for it in used_items:
        by_part.setdefault(it["part"], []).append(it["letter"])
    print("各部分章节：", {p: "".join(ls) for p, ls in sorted(by_part.items(), key=lambda x: int(x[0]))})
    return stats


if __name__ == "__main__":
    build()
