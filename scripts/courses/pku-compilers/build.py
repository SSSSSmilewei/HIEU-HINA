"""北京大学编译原理实践（pku-compilers）课程包构建脚本。

数据来源（官方开源）：
- 官方在线文档 github.com/pku-minic/online-doc（docsify，docs/ 下全是中文 Markdown，
  文档 v2.0.0，© MaxXing，CC BY-NC-SA 4.0）。官方中文原文按 toc.md 的目录结构
  原样搬运为站内讲义 <id>.md（只做三件事：页首加免责声明、图片相对路径改成
  GitHub Pages 绝对地址、docsify 站内链接改成官方站绝对地址），不改写正文。
- 英文对照 <id>.en.md 由 translate.py（ZH→EN 机器翻译管线）生成，与中文页
  逐段 1-to-1 对齐，本脚本绝不覆盖 .en.md。

用法（仓库根目录）：
    python3 scripts/courses/pku-compilers/build.py            # 全量重建
    python3 scripts/courses/pku-compilers/build.py --check    # 只对账不写文件

缓存：官方文档仓库克隆在 .staging/course-cache/pku-compilers/online-doc/
（gitignore，换机器后重跑本脚本会自动重新克隆）。
"""

import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/pku-compilers")
CACHE = os.path.join(ROOT, ".staging/course-cache/pku-compilers/online-doc")
DOCS = os.path.join(CACHE, "docs")
DOC_URL = "https://pku-minic.github.io/online-doc/#"
GH_URL = "https://github.com/pku-minic/online-doc"

ZH_DISCLAIMER = (
    "> 本页是北京大学编译原理实践课程官方在线文档（pku-minic/online-doc，文档 v2.0.0）的中文原文，"
    "由生成脚本自官方仓库原样搬运，仅将图片与站内链接改为绝对地址，未改写内容。"
    "官方文档由 MaxXing 撰写，采用 CC BY-NC-SA 4.0 许可（署名—非商业性使用—相同方式共享），"
    "原文见 pku-minic.github.io/online-doc。本页英文对照由海纳协会借助机器翻译批量生成、经抽查修订，"
    "是非官方译文，如有出入以中文原文为准；两者都仅供本校师生内部非商业学习交流使用，不得对外转载。\n"
)

def fetch_docs():
    if not os.path.isdir(os.path.join(CACHE, ".git")):
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        subprocess.run(
            ["git", "clone", "--depth", "1", "https://github.com/pku-minic/online-doc.git", CACHE],
            check=True,
        )
    if not os.path.isdir(DOCS):
        raise SystemExit("官方文档缺失：%s" % DOCS)


def doc_version():
    footer = open(os.path.join(DOCS, "footer.md"), encoding="utf8").read()
    m = re.search(r"文档 v(\d+\.\d+\.\d+)", footer)
    return m.group(1) if m else "2.0.0"


# ---------------------------------------------------------------- 页面清单（照 toc.md 的目录结构）
# 每项：(item_id, kind, optional, source 相对 docs/ 的路径)；页面 id 与条目 id 一致。
# 标题取自源文件的首个 H1。

MODULES = [
    ("preface", "写在前面", [
        ("preface-lab", "reading", False, "preface/lab.md"),
        ("preface-prereq", "reading", False, "preface/prerequisites.md"),
        ("preface-facing", "reading", False, "preface/facing-problems.md"),
    ]),
    ("lv0", "Lv0. 环境配置", [
        ("lv0-docker", "reading", False, "lv0-env-config/docker.md"),
        ("lv0-koopa", "reading", False, "lv0-env-config/koopa.md"),
        ("lv0-riscv", "reading", False, "lv0-env-config/riscv.md"),
        ("lv0-language", "reading", False, "lv0-env-config/language.md"),
    ]),
    ("lv1", "Lv1. main 函数与词法/语法分析", [
        ("lv1-structure", "reading", False, "lv1-main/structure.md"),
        ("lv1-lexer-parser", "reading", False, "lv1-main/lexer-parser.md"),
        ("lv1-parsing-main", "reading", False, "lv1-main/parsing-main.md"),
        ("lv1-ir-gen", "reading", False, "lv1-main/ir-gen.md"),
        ("lv1-testing", "reading", False, "lv1-main/testing.md"),
    ]),
    ("lv2", "Lv2. 初试目标代码生成", [
        ("lv2-processing-ir", "reading", False, "lv2-code-gen/processing-ir.md"),
        ("lv2-code-gen", "reading", False, "lv2-code-gen/code-gen.md"),
        ("lv2-testing", "reading", False, "lv2-code-gen/testing.md"),
    ]),
    ("lv3", "Lv3. 表达式", [
        ("lv3-unary", "reading", False, "lv3-expr/unary-exprs.md"),
        ("lv3-arithmetic", "reading", False, "lv3-expr/arithmetic-exprs.md"),
        ("lv3-comp-logical", "reading", False, "lv3-expr/comp-n-logical-exprs.md"),
    ]),
    ("lv4", "Lv4. 常量和变量", [
        ("lv4-const", "reading", False, "lv4-const-n-var/const.md"),
        ("lv4-var-assign", "reading", False, "lv4-const-n-var/var-n-assign.md"),
        ("lv4-testing", "reading", False, "lv4-const-n-var/testing.md"),
    ]),
    ("lv5", "Lv5. 语句块和作用域", [
        ("lv5-implementing", "reading", False, "lv5-block-n-scope/implementing.md"),
        ("lv5-testing", "reading", False, "lv5-block-n-scope/testing.md"),
    ]),
    ("lv6", "Lv6. if 语句", [
        ("lv6-if-else", "reading", False, "lv6-if/if-else.md"),
        ("lv6-short-circuit", "reading", False, "lv6-if/short-circuit.md"),
        ("lv6-testing", "reading", False, "lv6-if/testing.md"),
    ]),
    ("lv7", "Lv7. while 语句", [
        ("lv7-while", "reading", False, "lv7-while/while.md"),
        ("lv7-break-continue", "reading", False, "lv7-while/break-n-continue.md"),
        ("lv7-testing", "reading", False, "lv7-while/testing.md"),
    ]),
    ("lv8", "Lv8. 函数和全局变量", [
        ("lv8-func-def-call", "reading", False, "lv8-func-n-global/func-def-n-call.md"),
        ("lv8-lib-funcs", "reading", False, "lv8-func-n-global/lib-funcs.md"),
        ("lv8-globals", "reading", False, "lv8-func-n-global/globals.md"),
        ("lv8-testing", "reading", False, "lv8-func-n-global/testing.md"),
    ]),
    ("lv9", "Lv9. 数组", [
        ("lv9-1d-array", "reading", False, "lv9-array/1d-array.md"),
        ("lv9-nd-array", "reading", False, "lv9-array/nd-array.md"),
        ("lv9-array-param", "reading", False, "lv9-array/array-param.md"),
        ("lv9-testing", "reading", False, "lv9-array/testing.md"),
    ]),
    ("appendix", "附录与参考手册", [
        ("app-why", "reading", True, "misc-app-ref/why.md"),
        ("app-environment", "reading", True, "misc-app-ref/environment.md"),
        ("app-sysy-spec", "reading", True, "misc-app-ref/sysy-spec.md"),
        ("app-sysy-runtime", "reading", True, "misc-app-ref/sysy-runtime.md"),
        ("app-koopa", "reading", True, "misc-app-ref/koopa.md"),
        ("app-libkoopa", "reading", True, "misc-app-ref/libkoopa.md"),
        ("app-riscv-insts", "reading", True, "misc-app-ref/riscv-insts.md"),
        ("app-oj", "reading", True, "misc-app-ref/oj.md"),
        ("app-references", "reading", True, "misc-app-references.md" if False else "misc-app-ref/references.md"),
        ("app-examples", "reading", True, "misc-app-ref/examples.md"),
    ]),
    ("advanced", "进阶：新的开始（Lv9+）", [
        ("adv-overview", "reading", True, "lv9p-reincarnation/README.md"),
        ("adv-go-further", "reading", True, "lv9p-reincarnation/go-further.md"),
        ("adv-reg-alloc", "reading", True, "lv9p-reincarnation/reg-alloc.md"),
        ("adv-ssa", "reading", True, "lv9p-reincarnation/ssa-form.md"),
        ("adv-opt", "reading", True, "lv9p-reincarnation/opt.md"),
        ("adv-awesome", "reading", True, "lv9p-reincarnation/awesome-compiler.md"),
    ]),
]

# 各条目预计课时（45 分钟一节），doc 页阅读 + 动手
PERIODS = {
    "preface-lab": 1, "preface-prereq": 1, "preface-facing": 1,
    "lv0-docker": 2, "lv0-koopa": 2, "lv0-riscv": 1, "lv0-language": 1,
    "lv1-structure": 2, "lv1-lexer-parser": 4, "lv1-parsing-main": 4, "lv1-ir-gen": 3, "lv1-testing": 1,
    "lv2-processing-ir": 2, "lv2-code-gen": 4, "lv2-testing": 1,
    "lv3-unary": 2, "lv3-arithmetic": 3, "lv3-comp-logical": 3,
    "lv4-const": 2, "lv4-var-assign": 3, "lv4-testing": 1,
    "lv5-implementing": 3, "lv5-testing": 1,
    "lv6-if-else": 3, "lv6-short-circuit": 2, "lv6-testing": 1,
    "lv7-while": 3, "lv7-break-continue": 2, "lv7-testing": 1,
    "lv8-func-def-call": 5, "lv8-lib-funcs": 1, "lv8-globals": 2, "lv8-testing": 1,
    "lv9-1d-array": 4, "lv9-nd-array": 4, "lv9-array-param": 3, "lv9-testing": 1,
    "app-why": 1, "app-environment": 1, "app-sysy-spec": 2, "app-sysy-runtime": 1,
    "app-koopa": 3, "app-libkoopa": 2, "app-riscv-insts": 1, "app-oj": 1,
    "app-references": 1, "app-examples": 2,
    "adv-overview": 1, "adv-go-further": 1, "adv-reg-alloc": 4, "adv-ssa": 4,
    "adv-opt": 4, "adv-awesome": 1,
}

# ---------------------------------------------------------------- 正文改写

IMG_RE = re.compile(r"(!\[[^\]]*\])\((?!https?://|/|#)([^)\s]+)\)")
LINK_RE = re.compile(r"(\]\()\s*(/(?!/)[^)\s]*)\s*\)")


def rewrite(md, src_rel):
    """图片相对路径 → GitHub Pages 绝对地址；docsify 站内链接 `/a/b` → 官方站绝对地址。"""
    d = os.path.dirname(src_rel)
    md = IMG_RE.sub(lambda m: "%s(https://pku-minic.github.io/online-doc/%s/%s)" % (m.group(1), d, m.group(2)), md)
    # docsify 链接：/lv1-main/ir-gen 或 /preface/lab?id=xxx → https://pku-minic.github.io/online-doc/#/...
    md = LINK_RE.sub(lambda m: m.group(1) + DOC_URL + m.group(2) + ")", md)
    return md


def first_h1(md, fallback):
    m = re.search(r"^#\s+(.+)$", md, re.M)
    return m.group(1).strip() if m else fallback


# ---------------------------------------------------------------- 练手题（改编自官方文档的示例与规范）

PRACTICE = {
    "lv1-lexer-parser": [
        {
            "id": "q-lexer-tokens",
            "type": "choice",
            "origin": "official",
            "title": "词法分析的输出",
            "prompt": "按官方文档的讲法，词法分析器（lexer）的输入和输出分别是什么？",
            "options": [
                "输入是正则表达式，输出是 ASCII 字符",
                "输入是字符流，输出是 token 流（记号序列）",
                "输入是 token 流，输出是抽象语法树",
                "输入是字符流，输出是抽象语法树",
            ],
            "answer": 1,
            "explain": "官方文档（Lv1.2）把编译器的第一步描述为：词法分析器读入字符流，输出 token 流；语法分析器再读入 token 流。",
        },
    ],
    "lv5-implementing": [
        {
            "id": "q-scope-shadow",
            "type": "choice",
            "origin": "official",
            "title": "作用域遮蔽（官方示例）",
            "prompt": "官方文档给出的示例程序：\n\n```c\nint main() {\n  int a = 1;\n  {\n    a = 2;\n    int a = 3;\n  }\n  return a;\n}\n```\n\n`main` 的返回值是多少？",
            "options": ["1", "2", "3", "未定义行为"],
            "answer": 1,
            "explain": "内层块先执行 `a = 2;`，此时 `a` 还是外层的 `a`（外层 a 变为 2）；随后声明的 `int a = 3;` 遮蔽外层 `a`，只在块内有效；块结束后返回的是外层的 `a`，即 2。这是官方文档 Lv5.1 的原例。",
        },
    ],
    "lv6-short-circuit": [
        {
            "id": "q-short-circuit",
            "type": "choice",
            "origin": "official",
            "title": "短路求值",
            "prompt": "SysY 里表达式 `0 && (1 / 0 == 0)` 的求值结果是什么？",
            "options": [
                "程序会因除以零崩溃",
                "结果是 0（false）：`&&` 左边为假时右边不再求值",
                "结果是 1（true）",
                "编译器报错，拒绝编译",
            ],
            "answer": 1,
            "explain": "官方文档（Lv6.2）要求逻辑与 `&&`、逻辑或 `||` 按 C 语义短路求值：左边已经能决定结果时，右边不能被求值。所以除零根本不会发生，表达式值为 0。",
        },
    ],
    "lv8-func-def-call": [
        {
            "id": "q-args-reg",
            "type": "choice",
            "origin": "official",
            "title": "函数参数寄存器",
            "prompt": "按官方文档（Lv8.1，RISC-V 调用约定），调用函数时前几个整型参数放在哪几个寄存器里？",
            "options": [
                "t0–t3",
                "a0–a7，共 8 个",
                "s0–s7",
                "全部压栈，不用寄存器",
            ],
            "answer": 1,
            "explain": "RISC-V 调用约定：前 8 个整型参数依次放入 a0–a7，超过 8 个（或聚合类型）的参数通过栈传递。",
        },
    ],
    "lv9-1d-array": [
        {
            "id": "q-array-addr",
            "type": "choice",
            "origin": "official",
            "title": "数组元素的地址",
            "prompt": "`int a[10]` 的首地址存在 `t0` 里，要取 `a[3]` 的地址放到 `t1`，正确的指令序列是？",
            "options": [
                "`li t1 3` 后 `add t1 t0 t1`",
                "`li t1 12` 后 `add t1 t0 t1`（每个 int 4 字节）",
                "`li t1 3` 后 `mul t1 t1 t0`",
                "`lw t1 3(t0)`",
            ],
            "answer": 1,
            "explain": "`a[3]` 的地址 = 首地址 + 3 × 4 字节 = 首地址 + 12。`lw` 是「取该地址上的值」，不是取地址。",
        },
    ],
    "app-koopa": [
        {
            "id": "q-koopa-alloc",
            "type": "choice",
            "origin": "official",
            "title": "读懂 Koopa IR",
            "prompt": "Koopa IR 语句 `%0 = alloc i32` 的含义是？",
            "options": [
                "在栈上分配一个 32 位整型变量的空间，`%0` 指向它",
                "把整数 32 存进变量 `%0`",
                "声明一个名为 i32 的标签",
                "申请 32 字节的堆内存",
            ],
            "answer": 0,
            "explain": "`alloc` 在栈上分配一个指定类型（这里 `i32`，32 位整型）的空间并返回指向它的指针；SysY 的局部变量编译到 Koopa IR 时就是这样分配的。",
        },
    ],
}


# ---------------------------------------------------------------- course.json

def build_course(pages_meta, exam_item_id):
    old_path = os.path.join(OUT, "course.json")
    old = json.load(open(old_path, encoding="utf8")) if os.path.exists(old_path) else {}
    old_items = {it["id"]: it for m in old.get("modules", []) for it in m.get("items", [])}

    modules = []
    seen_pages = set()
    # 学习指南必须是第一个条目（docs/learning.md 第 9.8 节）
    modules.append({
        "id": "start",
        "title": "开始之前",
        "items": [{
            "id": "guide",
            "kind": "reading",
            "title": "学习指南：怎样走完这门课",
            "periods": 1,
            "pages": [{"id": "guide", "title": "学习指南：怎样走完这门课"}],
            "videos": [],
            "links": [
                {"kind": "website", "label": "官方在线文档", "url": "https://pku-minic.github.io/online-doc"},
                {"kind": "repo", "label": "官方文档仓库", "url": GH_URL},
                {"kind": "repo", "label": "课程主页（北大）", "url": "https://pku-compilers.github.io/course/public/"},
            ],
            "practice": [],
        }],
    })
    for mod_id, mod_title, items_src in MODULES:
        items = []
        for item_id, kind, optional, src in items_src:
            meta = pages_meta[item_id]
            practice = PRACTICE.get(item_id, [])
            # 练手题沿用旧版里的同 id 题（保学员作答记录），题目内容以本脚本为准
            items.append({
                "id": item_id,
                "kind": kind,
                "title": meta["title"],
                "periods": PERIODS.get(item_id, 2),
                **({"optional": True} if optional else {}),
                "pages": [{"id": item_id, "title": meta["title"]}],
                "videos": [],
                "links": [
                    {"kind": "notes", "label": "官方原文", "url": meta["official_url"]},
                ],
                "practice": practice,
            })
            seen_pages.add(item_id)
        modules.append({"id": mod_id, "title": mod_title, "items": items})

    # 站内作业条目（挂在对应 Lv 模块里）
    def find_module(mid):
        return next(m for m in modules if m["id"] == mid)

    for mid, item_id, title, periods, assign_id, note in [
        ("lv1", "hw-lv1-lexer", "站内作业：SysY 子集词法分析器", 3, "lv1-lexer",
         "把 Lv1 学到的词法分析做成能在站内判题的编程题（多语言输入输出题）。"),
        ("lv3", "hw-lv3-expr", "站内作业：表达式求值与三地址 IR 生成", 3, "lv3-expr",
         "递归下降解析算术/一元/逻辑表达式，求值并输出线性三地址 IR（多语言输入输出题）。"),
        ("lv4", "hw-lv4-symtab", "站内作业：嵌套作用域符号表与常量传播", 3, "lv4-symtab",
         "实现带块作用域的静态符号表，对 SysY 子集程序做常量传播求值（多语言输入输出题）。"),
        ("lv9", "hw-lv8-regalloc", "站内作业：线性扫描寄存器分配", 3, "lv8-regalloc",
         "实现活跃区间线性扫描寄存器分配（Linear Scan）的核心算法（多语言输入输出题）。"),
    ]:
        find_module(mid)["items"].append({
            "id": item_id,
            "kind": "assignment",
            "title": title,
            "periods": periods,
            "pages": [{"id": item_id, "title": title}],
            "videos": [],
            "links": [],
            "practice": [],
        })

    # 结课考核
    modules.append({
        "id": "final",
        "title": "结课考核",
        "items": [{
            "id": exam_item_id,
            "kind": "exam",
            "title": "结课限时考核（词法 / 文法 / IR / RISC-V）",
            "periods": 2,
            "pages": [{"id": exam_item_id, "title": "考核说明"}],
            "videos": [],
            "links": [
                {"kind": "exams", "label": "官方文档目录（备考范围）", "url": "https://pku-minic.github.io/online-doc/#/"},
            ],
            "practice": [],
        }],
    })

    course = {
        "format": "hiana-course@1",
        "slug": "pku-compilers",
        "title": "北京大学编译原理实践（PKU Compilers Practice）",
        "category": old.get("category", "编译原理"),
        "provider": "北京大学",
        "instructors": [],
        "language": "C/C++/Rust 任选其一",
        "prerequisites": "计算机系统基础、数据结构与算法、编程基础",
        "difficulty": 4,
        "hours": "60 小时",
        "summary": old.get("summary", ""),
        "tags": old.get("tags", []),
        "license": (
            "介绍文字 © csdiy.wiki，MIT 许可；讲义与附录 © MaxXing（pku-minic/online-doc，文档 v%s，"
            "CC BY-NC-SA 4.0），中文页为官方原文、站内仅作路径改写；英文对照为海纳协会的非官方机器翻译，"
            "仅供本校非商业学习交流" % doc_version()
        ),
        "intro": old.get("intro", {}),
        "links": [
            {"kind": "website", "label": "官方在线文档", "url": "https://pku-minic.github.io/online-doc"},
            {"kind": "repo", "label": "官方文档仓库", "url": GH_URL},
            {"kind": "repo", "label": "课程主页（北大）", "url": "https://pku-compilers.github.io/course/public/"},
        ],
        "modules": modules,
    }
    return course, old_items


# ---------------------------------------------------------------- 主流程

def main():
    check_only = "--check" in sys.argv
    fetch_docs()

    # 学习指南（人工维护的双语页，本脚本原样复制）
    pages_meta = {}
    for mod_id, _mod_title, items_src in MODULES:
        for item_id, _kind, _optional, src in items_src:
            path = os.path.join(DOCS, src)
            if not os.path.exists(path):
                raise SystemExit("官方文档缺页：%s" % src)
            md = open(path, encoding="utf8").read()
            title = first_h1(md, item_id)
            rel = src.replace(".md", "")
            pages_meta[item_id] = {
                "title": title,
                "official_url": "https://pku-minic.github.io/online-doc/#/" + rel,
                "body": rewrite(md, src),
            }

    course, old_items = build_course(pages_meta, "exam-final")

    if check_only:
        print("条目 %d，其中练习题 %d 道" % (
            len(course["modules"][0]["items"]) and sum(len(m["items"]) for m in course["modules"]),
            sum(len(it.get("practice", [])) for m in course["modules"] for it in m["items"])))
        return

    os.makedirs(OUT, exist_ok=True)
    # 备份旧 course.json（build.py 把它既当输入又覆写，迭代时从备份恢复）
    shutil.copy(os.path.join(OUT, "course.json"), "/tmp/pku-compilers-course-backup.json")

    # 写正文：官方中文原文 + 免责声明头。.en.md 归 translate.py 管，绝不动。
    for item_id, meta in pages_meta.items():
        with open(os.path.join(OUT, item_id + ".md"), "w", encoding="utf8") as f:
            f.write(ZH_DISCLAIMER + "\n" + meta["body"].rstrip() + "\n")

    # 学习指南 + 考核说明 + 作业说明（人工双语）
    for name in ("guide.md", "guide.en.md", "exam-final.md", "exam-final.en.md",
                 "hw-lv1-lexer.md", "hw-lv1-lexer.en.md",
                 "hw-lv3-expr.md", "hw-lv3-expr.en.md",
                 "hw-lv4-symtab.md", "hw-lv4-symtab.en.md",
                 "hw-lv8-regalloc.md", "hw-lv8-regalloc.en.md"):
        src = os.path.join(HERE, name)
        if os.path.exists(src):
            shutil.copy(src, os.path.join(OUT, name))
        else:
            raise SystemExit("缺源文件：%s" % src)

    with open(os.path.join(OUT, "course.json"), "w", encoding="utf8") as f:
        json.dump(course, f, ensure_ascii=False, indent=1)

    n_items = sum(len(m["items"]) for m in course["modules"])
    n_pages = 1 + len(pages_meta) + 1  # guide + 讲义 + 考核说明
    n_practice = sum(len(it.get("practice", [])) for m in course["modules"] for it in m["items"])
    print("pku-compilers 重建完成：%d 模块 / %d 条目 / %d 页面（不含 .en.md）/ 练手题 %d 道"
          % (len(course["modules"]), n_items, n_pages, n_practice))
    old_ids = set(old_items)
    new_ids = {it["id"] for m in course["modules"] for it in m["items"]}
    dropped = old_ids - new_ids - {"guide"}  # guide 由本脚本继续保留
    if dropped:
        print("警告：旧条目被删除（学员进度会悬空）：%s" % sorted(dropped))
    if "guide" not in new_ids:
        print("警告：学习指南条目缺失")


if __name__ == "__main__":
    main()
