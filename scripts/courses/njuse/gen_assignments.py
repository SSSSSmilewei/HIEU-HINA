#!/usr/bin/env python3
"""生成南京大学《生成式软件工程》（njuse）站内作业包 content/oj/assignments/njuse/。

数据来源（真实抓取，缓存 .staging/course-cache/gse-2026-md/）：
  - 课程大纲 / 讲义原文：https://jyywiki.cn/GSE/2026/（CC BY-NC 4.0，蒋炎岩）
  - Lab1–Lab3 说明：https://jyywiki.cn/GSE/2026/lab1.md … lab3.md
站内题目均为原创改编（prompt 模板引擎、Git 内部机制、Agent Harness、
质量保障指标），题面注明改编来源。

生成物：
  content/oj/assignments/njuse/<pack>/assignment.json + files/
  隐藏用例占位 + 全文写入 .local/judge-data/njuse__<pack>__<题号>.json。

运行：python3 scripts/courses/njuse/gen_assignments.py
"""
import hashlib
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PACKS_DIR = HERE / "packs"
OUT_DIR = ROOT / "content/oj/assignments/njuse"
JUDGE_DATA = ROOT / ".local/judge-data"

WIKI = "https://jyywiki.cn/GSE/2026/"
LICENSE = (
    "课程与实验题材 © 南京大学《生成式软件工程》课程组（jyywiki.cn，CC BY-NC 4.0）；"
    "站内题目为海纳协会依据课程主题改编设计，判题数据由海纳协会制作。"
    "仅供本校非商业学习交流使用。"
)


def knowledge(item: str, label: str):
    return [{"label": f"{label}（站内讲义）", "href": f"/courses/njuse/learn/{item}"}]


def git_obj(typ: str, body: bytes) -> str:
    return hashlib.sha1(f"{typ} ".encode() + str(len(body)).encode() + b"\0" + body).hexdigest()


def hexdump_bytes(b: bytes) -> str:
    h = b.hex()
    return "\n".join(h[i:i + 64] for i in range(0, len(h), 64))


# ---- 用例 ----
HASH_CASES = [
    {"stdin": "blob\nhello world\n", "hidden": False},
    {"stdin": "blob\n", "hidden": False},
    {"stdin": "commit\nfix the bug\n\nReviewed-by: Tester\n", "hidden": False},
    {"stdin": "tag\nv1.0\n", "hidden": False},
    {"stdin": "tree\nx" * 1000 + "\n", "hidden": True},
    {"stdin": "blob\ntab\there\tand\tcrlf\r\nend\n", "hidden": True},
]

def tree_body(entries):
    out = b""
    for mode, name, sha in entries:
        out += mode.encode() + b" " + name.encode() + b"\0" + bytes.fromhex(sha)
    return out

T1 = tree_body([("100644", "readme.txt", "00" * 20), ("40000", "src", "11" * 20)])
T2 = tree_body([("100755", "run.sh", "ab" * 20)])
T3 = tree_body([("100644", f"file{i}.txt", f"{i:02x}" * 20) for i in range(1, 6)])
T4 = tree_body([("40000", d, f"{i:02x}" * 20) for i, d in enumerate(["src", "docs", "test", "tools", "misc", "bench", "demo", "play"], 1)])
T5 = tree_body([("40000", "顶层目录", "5e" * 20)])
TREE_CASES = [
    {"stdin": hexdump_bytes(T1), "hidden": False},
    {"stdin": hexdump_bytes(T2), "hidden": False},
    {"stdin": hexdump_bytes(T3), "hidden": False},
    {"stdin": hexdump_bytes(T4), "hidden": True},
    {"stdin": hexdump_bytes(T5), "hidden": True},
]

A = "a" * 40
B = "b" * 40
C = "c" * 40
D = "d" * 40
E = "e" * 40
F = "f" * 40
GRAPH1 = f"""6
{F} {E}
{E} {C} {D}
{D} {B}
{C} {B}
{B} {A}
{A}
reachable {F} {A}
reachable {A} {B}
merge-base {E} {D}
merge-base {F} {A}
count {F}
count {A}
"""
GRAPH2 = f"""1
{A}
count {A}
merge-base {A} {A}
reachable {A} {A}
"""
chain_lines = [f"{A}"]
prev = A
pids = [A]
for i in range(1, 10):
    p = f"{i:040x}"
    chain_lines.append(f"{p} {prev}")
    prev = p
    pids.append(p)
GRAPH3 = "10\n" + "\n".join(chain_lines) + "\n" + f"reachable {pids[9]} {pids[3]}\nreachable {pids[3]} {pids[9]}\ncount {pids[0]}\nmerge-base {pids[9]} {pids[4]}\n"
GRAPH4 = f"""5
{E} {D}
{D} {B} {C}
{B} {A}
{C} {A}
{A}
merge-base {B} {C}
reachable {D} {A}
count {D}
"""
COMMIT_CASES = [
    {"stdin": GRAPH1, "hidden": False},
    {"stdin": GRAPH2, "hidden": False},
    {"stdin": GRAPH3, "hidden": False},
    {"stdin": GRAPH4, "hidden": False},
    {"stdin": GRAPH1 + GRAPH4.replace("5\n", "").replace("\n", "\n"), "hidden": True},
]

TPL1 = '{"template": "你好，{{user}}！任务：{{#if urgent}}立即处理{{/if}}{{#each items}}- {{this}}；{{/each}}", "context": {"user": "小明", "urgent": true, "items": ["写代码", "写测试"]}}'
TPL2 = '{"template": "{{#if a}}{{name}}: {{#if b}}两真{{/if}}{{/if}}{{#if c}}假分支{{/if}}", "context": {"a": true, "b": true, "c": false, "name": "n"}}'
TPL3 = '{"template": "[{{missing}}][{{#each list}}({{this}}){{/each}}][{{#each empty}}不会出现{{/each}}]", "context": {"list": [1, "two", true, null], "empty": []}}'
TPL4 = '{"template": "{{n}} {{b1}} {{b0}} {{f}} {{o}}", "context": {"n": 42, "b1": true, "b0": false, "f": 3.14, "o": {"k": 1}}}'
TPL5 = '{"template": "{{#each users}}{{#if admin}}管理员:{{/if}}{{name}} {{/each}}", "context": {"users": [{"name": "甲", "admin": true}, {"name": "乙", "admin": false}]}}'
TPL6 = '{"template": "没有任何标签的纯文本", "context": {}}'
TPL_CASES = [
    {"stdin": TPL1, "hidden": False},
    {"stdin": TPL2, "hidden": False},
    {"stdin": TPL3, "hidden": False},
    {"stdin": TPL4, "hidden": False},
    {"stdin": TPL5, "hidden": True},
    {"stdin": TPL6, "hidden": True},
]

CB1 = '{"system": 100, "budget": 300, "messages": [{"id": 1, "tokens": 80}, {"id": 2, "tokens": 150}, {"id": 3, "tokens": 40}, {"id": 4, "tokens": 60}]}'
CB2 = '{"system": 10, "budget": 100, "messages": [{"id": 1, "tokens": 10}, {"id": 2, "tokens": 20}, {"id": 3, "tokens": 30}, {"id": 4, "tokens": 30}]}'
CB3 = '{"system": 10, "budget": 60, "messages": [{"id": 1, "tokens": 10}, {"id": 2, "tokens": 100}, {"id": 3, "tokens": 20}]}'
CB4 = '{"system": 50, "budget": 40, "messages": [{"id": 1, "tokens": 1}]}'
big_msgs = json.dumps({"system": 5, "budget": 5000, "messages": [{"id": i, "tokens": (i * 37) % 91} for i in range(1, 1001)]}, separators=(",", ":"))
CB_CASES = [
    {"stdin": CB1, "hidden": False},
    {"stdin": CB2, "hidden": False},
    {"stdin": CB3, "hidden": False},
    {"stdin": CB4, "hidden": True},
    {"stdin": big_msgs, "hidden": True},
]

RH1 = '{"tools": [{"name": "search", "outputs": {"南京 天气": "晴，12 度"}}], "script": ["Thought: 查天气\\nAction: search[南京 天气]", "Observation: 晴，12 度", "Final Answer: 南京今天晴"], "max_steps": 8}'
RH2 = '{"tools": [{"name": "calc", "outputs": {}}], "script": ["Thought: x\\nAction: calc[1+1]", "Observation: ERROR: tool returned nothing", "Final Answer: 2"], "max_steps": 8}'
RH3 = '{"tools": [{"name": "run", "outputs": {"ls": "a.py b.py"}}], "script": ["Thought: 列目录\\nAction: run[ls]", "Observation: a.py b.py", "Thought: 看文件\\nAction: run[ls]", "Observation: a.py b.py", "Final Answer: 完成两次列目录"], "max_steps": 8}'
RH4 = '{"tools": [{"name": "a", "outputs": {"x": "y"}}], "script": ["Thought: x\\nAction: a[x]", "Observation: y"], "max_steps": 8}'
RH5 = '{"tools": [{"name": "git", "outputs": {"log": "ok"}}], "script": ["Thought: t\\nAction: grep[log]"], "max_steps": 8}'
RH6 = '{"tools": [{"name": "a", "outputs": {"[x]": "nested"}}], "script": ["Thought: 带括号的参数\\nAction: a[[x]]", "Observation: nested", "Final Answer: 括号参数可用"], "max_steps": 8}'
RH_CASES = [
    {"stdin": RH1, "hidden": False},
    {"stdin": RH2, "hidden": False},
    {"stdin": RH3, "hidden": False},
    {"stdin": RH4, "hidden": False},
    {"stdin": RH5, "hidden": True},
    {"stdin": RH6, "hidden": True},
]

TS1 = '{"workers": 2, "tasks": [{"name": "build", "ms": 5, "deps": []}, {"name": "test", "ms": 3, "deps": ["build"]}, {"name": "docs", "ms": 4, "deps": []}]}'
TS2 = '{"workers": 1, "tasks": [{"name": "a", "ms": 2, "deps": []}, {"name": "b", "ms": 3, "deps": ["a"]}, {"name": "c", "ms": 1, "deps": ["b"]}]}'
TS3 = '{"workers": 2, "tasks": [{"name": "a", "ms": 1, "deps": ["b"]}, {"name": "b", "ms": 1, "deps": ["a"]}]}'
TS4 = json.dumps({"workers": 3, "tasks": [{"name": f"t{i}", "ms": (i * 13) % 7 + 1, "deps": [f"t{i-1}"] if i else []} for i in range(12)]}, ensure_ascii=False)
TS5 = '{"workers": 2, "tasks": [{"name": "x", "ms": 10, "deps": ["ghost"]}]}'
TS_CASES = [
    {"stdin": TS1, "hidden": False},
    {"stdin": TS2, "hidden": False},
    {"stdin": TS3, "hidden": False},
    {"stdin": TS4, "hidden": True},
    {"stdin": TS5, "hidden": True},
]

COV1 = '{"lines": 10, "traces": [[1, 2, 3, 2], [1, 2, 5, 6]], "branches": [{"id": 1, "taken": true}, {"id": 2, "taken": false}, {"id": 3, "taken": true}]}'
COV2 = '{"lines": 5, "traces": [[1, 2, 3, 4, 5]], "branches": []}'
COV3 = '{"lines": 8, "traces": [], "branches": [{"id": 1, "taken": false}]}'
COV4 = '{"lines": 100, "traces": [[i for i in range(1, 101, 3)], [i for i in range(2, 101, 3)]], "branches": [{"id": i, "taken": i % 2 == 0} for i in range(1, 11)]}'
COV4 = '{"lines": 100, "traces": [' + json.dumps(list(range(1, 101, 3))) + ', ' + json.dumps(list(range(2, 101, 3))) + '], "branches": ' + json.dumps([{"id": i, "taken": i % 2 == 0} for i in range(1, 11)]) + '}'
COV_CASES = [
    {"stdin": COV1, "hidden": False},
    {"stdin": COV2, "hidden": False},
    {"stdin": COV3, "hidden": False},
    {"stdin": COV4, "hidden": True},
]

DF1 = '{"differential": {"a": ["ok", "ok", "ok"], "b": ["ok", "FAIL", "ok"]}, "minimize": {"corpus": [{"id": 1, "branches": [1, 2]}, {"id": 2, "branches": [2, 3]}, {"id": 3, "branches": [3, 4]}, {"id": 4, "branches": [1, 2, 3, 4]}]}}'
DF2 = '{"differential": {"a": ["x"], "b": ["x", "y"]}, "minimize": {"corpus": []}}'
DF3 = '{"differential": {"a": [], "b": []}, "minimize": {"corpus": [{"id": 9, "branches": [7]}]}}'
DF4 = '{"differential": {"a": ["a", "b"], "b": ["a", "b", "c", "d"]}, "minimize": {"corpus": [{"id": 1, "branches": []}, {"id": 2, "branches": [5, 5, 5]}]}}'
DF_CASES = [
    {"stdin": DF1, "hidden": False},
    {"stdin": DF2, "hidden": False},
    {"stdin": DF3, "hidden": False},
    {"stdin": DF4, "hidden": True},
]

EM1 = '{"positive": "spam", "items": [{"label": "spam", "pred": "spam"}, {"label": "spam", "pred": "ham"}, {"label": "ham", "pred": "spam"}, {"label": "ham", "pred": "ham"}, {"label": "spam", "pred": "spam"}]}'
EM2 = '{"positive": "bug", "items": [{"label": "bug", "pred": "bug"}, {"label": "clean", "pred": "clean"}]}'
EM3 = '{"positive": "pos", "items": [{"label": "neg", "pred": "neg"}, {"label": "neg", "pred": "neg"}]}'
EM4 = '{"positive": "p", "items": [{"label": "p", "pred": "p"}, {"label": "p", "pred": "n"}]}'
EM5 = '{"positive": "defect", "items": [{"label": "defect", "pred": "defect"}, {"label": "ok", "pred": "defect"}, {"label": "ok", "pred": "ok"}, {"label": "defect", "pred": "ok"}, {"label": "defect", "pred": "ok"}]}'
EM_CASES = [
    {"stdin": EM1, "hidden": False},
    {"stdin": EM2, "hidden": False},
    {"stdin": EM3, "hidden": False},
    {"stdin": EM4, "hidden": True},
    {"stdin": EM5, "hidden": True},
]


PACKS = {
    "lab1-git": {
        "item": "lec03",
        "title": "Git 内部机制（Lab1 版本管理主题）",
        "titleEn": "Git internals (Lab1 version-management theme)",
        "problems": [
            {
                "id": "hash-object", "title": "hash-object：Git 对象哈希", "titleEn": "hash-object: git object hashing",
                "kind": "io", "diff": "easy", "cases": HASH_CASES,
                "timeMs": 2000,
                "hints": [
                    "读入用 sys.stdin.buffer.read()，一次拿全部字节，再找第一个换行切类型。",
                    "头部是 类型 + 空格 + 十进制长度 + \\0，长度是字节数不是字符数。",
                    "本地用 git hash-object --stdin 对拍是最直接的验证。",
                ],
                "knowledge": knowledge("lec03", "第 3 讲：软件仓库管理（一）"), "tags": ["Git", "SHA-1"],
            },
            {
                "id": "tree-parse", "title": "tree-parse：解析 Git 树对象", "titleEn": "tree-parse: parsing a git tree",
                "kind": "io", "diff": "medium", "cases": TREE_CASES,
                "timeMs": 2000,
                "hints": [
                    "先去空白、两位一组还原字节，再从头扫描。",
                    "每个条目到 \\0 为止是「模式 名字」，其后固定 20 字节子对象哈希。",
                    "模式宽度不定（40000 是 5 位）——靠空格和 \\0 定界，别按固定长度切。",
                ],
                "knowledge": knowledge("lec03", "第 3 讲：软件仓库管理（一）"), "tags": ["Git", "解析"],
            },
            {
                "id": "commit-graph", "title": "commit-graph：提交图的可达性与公共祖先", "titleEn": "commit-graph: reachability and merge-base",
                "kind": "io", "diff": "medium", "cases": COMMIT_CASES,
                "timeMs": 2000,
                "hints": [
                    "边是「孩子 → 父」，reachable 就是一次 DFS。",
                    "merge-base：两个可达集合的交集里，挑没有孩子在交集里的节点；多个取输入序最前。",
                    "count 用 len(可达集合)；N ≤ 500，朴素 DFS 完全够。",
                ],
                "knowledge": knowledge("lec04", "第 4 讲：软件仓库管理（二）"), "tags": ["Git", "图算法"],
            },
        ],
    },
    "prompt-context": {
        "item": "lec02",
        "title": "提示词与上下文工程（模板引擎与窗口裁剪）",
        "titleEn": "Prompts and context engineering (template engine and window trimming)",
        "problems": [
            {
                "id": "template-render", "title": "template-render：微型模板引擎", "titleEn": "template-render: a miniature template engine",
                "kind": "io", "diff": "medium", "cases": TPL_CASES,
                "timeMs": 2000,
                "hints": [
                    "扫描器找下一个 {{，标签类型看前缀（#if/#each/普通变量/this）。",
                    "if 支持嵌套：块配对要数同层开闭标签，递归下降最省心。",
                    "each 里的 {{this}} 指当前元素；字符串化规则见题面（bool → true/false）。",
                ],
                "knowledge": knowledge("lec02", "第 2 讲：提示词工程"), "tags": ["模板", "字符串"],
            },
            {
                "id": "context-budget", "title": "context-budget：上下文窗口裁剪", "titleEn": "context-budget: trimming the context window",
                "kind": "io", "diff": "medium", "cases": CB_CASES,
                "timeMs": 2000,
                "hints": [
                    "从最后一条向前扫，装得下就累加保留。",
                    "装不下的那条跳过、继续看前一条——这是与「一停全停」的关键差别。",
                    "输出用 json.dumps(..., separators=(',', ':'))，kept 升序。",
                ],
                "knowledge": knowledge("lec02", "第 2 讲：提示词工程"), "tags": ["上下文", "贪心"],
            },
        ],
    },
    "agent-harness": {
        "item": "lec08",
        "title": "Agent Harness（ReAct 循环与任务调度）",
        "titleEn": "Agent harness (the ReAct loop and task scheduling)",
        "problems": [
            {
                "id": "react-harness", "title": "react-harness：ReAct 执行器与协议校验", "titleEn": "react-harness: the ReAct executor with protocol checks",
                "kind": "io", "diff": "hard", "cases": RH_CASES,
                "timeMs": 2000,
                "hints": [
                    "步数按 script 下标算：第 i 条（0 基）是第 i+1 步。",
                    "Action 后下一条必须逐字节等于 Observation 行——空格、标点都算。",
                    "检查顺序：形态 → 工具注册 → 查表 → 下一条 Observation。",
                ],
                "knowledge": knowledge("lec08", "第 8 讲：Agent-native 开发"), "tags": ["ReAct", "Agent", "协议"],
            },
            {
                "id": "tool-scheduler", "title": "tool-scheduler：确定性任务调度模拟", "titleEn": "tool-scheduler: deterministic task scheduling",
                "kind": "io", "diff": "medium", "cases": TS_CASES,
                "timeMs": 2000,
                "hints": [
                    "时间推进用「最早的完成时刻」事件，别逐毫秒轮询。",
                    "worker 空闲按编号从小到大领任务；就绪任务按输入顺序。",
                    "先做拓扑检查（Kahn）判 DEADLOCK，再模拟。",
                ],
                "knowledge": knowledge("lec09", "第 9 讲：DeepSeek Harness"), "tags": ["调度", "图", "模拟"],
            },
        ],
    },
    "lab3-quality": {
        "item": "lab3",
        "title": "软件质量保障（覆盖率、差分测试与评测指标）",
        "titleEn": "Software quality assurance (coverage, differential testing, evaluation metrics)",
        "problems": [
            {
                "id": "coverage", "title": "coverage：语句与分支覆盖率统计", "titleEn": "coverage: statement and branch coverage",
                "kind": "io", "diff": "medium", "cases": COV_CASES,
                "timeMs": 2000,
                "hints": [
                    "每条 trace 建一个 set；并集用 set().union。",
                    "百分比全部向下取整（//），输出顺序见题面。",
                    "branches 为空时 branch-coverage none；uncovered 无则 none。",
                ],
                "knowledge": knowledge("lec11", "第 11 讲：软件质量保障（一）"), "tags": ["覆盖率", "测试"],
            },
            {
                "id": "diff-fuzz", "title": "diff-fuzz：差分测试与语料库最小化", "titleEn": "diff-fuzz: differential testing and corpus minimization",
                "kind": "io", "diff": "medium", "cases": DF_CASES,
                "timeMs": 2000,
                "hints": [
                    "差分先比公共长度，再看长尾——第一个越界位置就是差异位置。",
                    "贪心用集合差判断「新增」，按输入顺序一遍过。",
                    "kept 为空输出 none，别输出空行。",
                ],
                "knowledge": knowledge("lec12", "第 12 讲：软件质量保障（二）"), "tags": ["差分测试", "模糊测试"],
            },
            {
                "id": "eval-metrics", "title": "eval-metrics：混淆矩阵与精确率/召回率/F1", "titleEn": "eval-metrics: confusion matrix, precision/recall/F1",
                "kind": "io", "diff": "medium", "cases": EM_CASES,
                "timeMs": 2000,
                "hints": [
                    "四个计数一次遍历；先判 TP 再判 FP/FN/TN。",
                    "分母为 0 输出 none；格式化一律 f\"{v:.4f}\"。",
                    "f1 只有 P、R 都有定义且 P+R>0 才有值。",
                ],
                "knowledge": knowledge("lec13", "第 13 讲：软件分析工具"), "tags": ["评测", "指标"],
            },
        ],
    },
}


def build() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    JUDGE_DATA.mkdir(parents=True, exist_ok=True)
    n_problems = 0
    for pack, cfg in PACKS.items():
        src = PACKS_DIR / pack / "files"
        dst = OUT_DIR / pack
        if dst.exists():
            shutil.rmtree(dst)
        (dst / "files").mkdir(parents=True)
        for f in src.iterdir():
            shutil.copy2(f, dst / "files" / f.name)
        problems = []
        for p in cfg["problems"]:
            tests = {"kind": "io", "compare": "exact"}
            public_cases, full_cases = [], []
            for c in p["cases"]:
                if c.get("hidden"):
                    public_cases.append({"input": "", "output": "", "hidden": True})
                else:
                    public_cases.append({"input": c["stdin"], "output": ""})
                full = {"input": c["stdin"], "output": "__FILL__"}
                if c.get("hidden"):
                    full["hidden"] = True
                full_cases.append(full)
            problems.append({
                "format": "hiana-problem@1",
                "id": p["id"],
                "title": p["title"],
                "titleEn": p["titleEn"],
                "kind": p["kind"],
                "languages": ["python"],
                "difficulty": p["diff"],
                "source": WIKI,
                "license": LICENSE,
                "statement": (PACKS_DIR / pack / f"{p['id']}.statement.md").read_text(),
                "statementEn": (PACKS_DIR / pack / f"{p['id']}.statement-en.md").read_text(),
                "editable": ["main.py"],
                "focus": {"file": "main.py", "symbol": "main"},
                "tests": {**tests, "cases": public_cases},
                "timeMs": p["timeMs"],
                "memoryMb": 256,
                "knowledge": p["knowledge"],
                "hints": p["hints"],
                "tags": p["tags"],
            })
            flat = f"njuse__{pack}__{p['id']}"
            (JUDGE_DATA / f"{flat}.json").write_text(
                json.dumps({"id": flat, "tests": {**tests, "cases": full_cases}}, ensure_ascii=False, indent=1) + "\n"
            )
            n_problems += 1
        assignment = {
            "format": "hiana-assignment@1",
            "course": "njuse",
            "id": pack,
            "title": cfg["title"],
            "semester": "fa26",
            "language": "zh",
            "source": WIKI,
            "license": LICENSE,
            "item": cfg["item"],
            "repoDir": f"lab/{pack}",
            "intro": "",
            "problems": problems,
        }
        (dst / "assignment.json").write_text(json.dumps(assignment, ensure_ascii=False, indent=1) + "\n")
        print(f"[ok] {pack}: {len(problems)} 题，cases {sum(len(p['tests']['cases']) for p in problems)}")
    print(f"共 {len(PACKS)} 包 {n_problems} 题")


if __name__ == "__main__":
    build()
