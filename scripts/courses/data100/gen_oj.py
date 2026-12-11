"""data100 OJ 作业包生成器（hw01/hw03/hw04/hw05 的 Python io 题；hw02 SQL 见 gen_oj_sql.py）。

产物三处：
  content/oj/assignments/data100/hwXX/assignment.json + files/（骨架，公开）
  （读入）.staging/data100-refs/hwXX/<file>（参考解：只在本机私有目录，本脚本只核对存在，不内嵌、不写出）
  .local/judge-data/data100__hwXX__<题号>.json（完整用例；公开包里隐藏用例留空占位）

期望输出由 fill_outputs.ts 在判题沙箱里实跑参考解回填（本脚本只写输入）。
用例数据全部固定种子合成，确定性可复现。

用法（仓库根）：python3 scripts/courses/data100/gen_oj.py
"""

import json
import os
import random
import statistics
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
PACKS = os.path.join(ROOT, "content/oj/assignments/data100")
REFS = os.path.join(ROOT, ".staging/data100-refs")
JUDGE = os.path.join(ROOT, ".local/judge-data")

SEMESTER = "sp25"
LICENSE = (
    "题目改编自 UC Berkeley Data 100 官方作业与实验（DS-100/sp25-student），"
    "© UC Berkeley 数据科学课程组，CC BY-NC-ND 4.0；判题数据与用例由海纳协会设计并实跑验证，"
    "仅供本校师生内部非商业学习交流使用。"
)
SOURCE = "https://ds100.org/sp25/"

STATE_NAMES = {
    "california": "CA", "texas": "TX", "new york": "NY", "florida": "FL",
    "washington": "WA", "oregon": "OR", "illinois": "IL", "pennsylvania": "PA",
}
MONTHS = ["january", "february", "march", "april", "may", "june", "july",
          "august", "september", "october", "november", "december"]
MON_ABBR = [m[:3] for m in MONTHS]


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf8") as f:
        f.write(text)


def rnd(rng, a, b, nd=3):
    return round(rng.uniform(a, b), nd)


def fmt(x, nd=6):
    return f"{x:.{nd}f}"


# ================================================================ 数据合成

def baby_names_cases():
    """带引号字段、全半角州名、千分位计数、缺失值的婴儿姓名记录。"""
    rng = random.Random(1001)
    states = list(STATE_NAMES.values())

    def make(n):
        names = ["Emma", "Liam", "Olivia", "Noah", "Ava", "Ethan", "Sophia", "Mason",
                 "Isabella", "Logan", "Mia", "Lucas", "Charlotte", "James", "Amelia",
                 "Benjamin", "Harper", "Elijah", "Evelyn", "Daniel"]
        lines = [str(n)]
        for _ in range(n):
            name = rng.choice(names)
            if rng.random() < 0.06:
                name = f'"{rng.choice(names)}, {rng.choice(["Jr.", "II"])}"'  # 引号内含逗号
            elif rng.random() < 0.08:
                name = f" {name} "  # 前后空白
            sex = rng.choice(["M", "F"])
            if rng.random() < 0.10:  # 千分位
                count = f'"{rng.randint(1, 40) * 100:,}"'
            else:
                count = str(rng.randint(1, 500))
            r = rng.random()
            if r < 0.30:
                state = rng.choice(states)  # 标准缩写
            elif r < 0.55:
                state = rng.choice(states).lower()  # 小写缩写
            elif r < 0.70:
                state = rng.choice(states).title() + "."  # Ca. 这种脏写法
            else:
                state = rng.choice(list(STATE_NAMES))  # 州全名
            if rng.random() < 0.05:
                state = ""  # 缺失州
            if rng.random() < 0.04:
                count = ""  # 缺失计数
            lines.append(f"{name},{sex},{count},{state}")
        return "\n".join(lines) + "\n"

    return [
        {"input": make(24), "hidden": False},
        {"input": make(40), "hidden": False},
        {"input": make(500), "hidden": True},
        {"input": make(1500), "hidden": True},
    ]


def date_cases():
    rng = random.Random(1002)

    def valid_date(y, m, d):
        try:
            import datetime
            datetime.date(y, m, d)
            return True
        except ValueError:
            return False

    def make(n):
        lines = [str(n)]
        for _ in range(n):
            y = rng.randint(1900, 2025)
            m = rng.randint(1, 12)
            d = rng.randint(1, 28) if rng.random() < 0.7 else rng.randint(1, 31)
            style = rng.randint(0, 4)
            if style == 0:
                s = f"{y:04d}-{m:02d}-{d:02d}"
            elif style == 1:
                s = f"{m}/{d}/{y}"
            elif style == 2:
                s = f"{MONTHS[m - 1]} {d}, {y}"
            elif style == 3:
                s = f"{d} {MON_ABBR[m - 1].title()} {y}"
            else:  # 脏输入：大小写 / 空白
                s = rng.choice([
                    f"  {MONTHS[m - 1].upper()} {d}, {y} ",
                    f" {m}-{d}-{y}",
                    f"{MON_ABBR[m - 1].upper()} {d} {y}",
                ])
            lines.append(s)
        # 一定掺几条非法日期
        lines += ["2/30/2021", "February 29, 2021", "2023-13-01", "31 Apr 2020"]
        return "\n".join(lines) + "\n"

    return [
        {"input": make(20), "hidden": False},
        {"input": make(50), "hidden": False},
        {"input": make(400), "hidden": True},
    ]


def word_freq_cases():
    rng = random.Random(1003)
    words = ("data science model feature the a of and regression loss gradient "
             "cluster variance error sample mean median distribution probability "
             "don't isn't it's state-of-the-art pandas numpy sqlite query join").split()

    def make(n, k):
        rng2 = random.Random(n * 31 + k)
        toks = [rng2.choice(words) for _ in range(n)]
        # 掺标点与大小写
        dirty = []
        for t in toks:
            r = rng2.random()
            if r < 0.15:
                dirty.append(t.capitalize() + ".")
            elif r < 0.25:
                dirty.append('"' + t.upper() + '"')
            elif r < 0.32:
                dirty.append("(" + t + "),")
            else:
                dirty.append(t)
        text = " ".join(dirty)
        return f"{k}\n{text}\n"

    return [
        {"input": make(120, 5), "hidden": False},
        {"input": make(300, 10), "hidden": False},
        {"input": make(4000, 15), "hidden": True},
    ]


def slr_cases():
    rng = random.Random(1004)

    def make(n, beta, noise, seed):
        r = random.Random(seed)
        lines = [str(n)]
        for _ in range(n):
            x = round(r.uniform(-10, 10), 3)
            y = round(beta * x + noise * r.gauss(0, 1), 4)
            lines.append(f"{x} {y}")
        return "\n".join(lines) + "\n"

    return [
        {"input": make(30, 2.0, 1.0, 11), "hidden": False},
        {"input": make(80, -1.5, 2.5, 12), "hidden": False},
        {"input": make(300, 0.8, 0.5, 13), "hidden": True},
    ]


def mae_cases():
    rng = random.Random(1005)

    def make(n, seed):
        r = random.Random(seed)
        vals = [round(r.uniform(0, 100), 2) for _ in range(n)]
        return f"{n}\n" + " ".join(map(str, vals)) + "\n"

    return [
        {"input": make(31, 21), "hidden": False},
        {"input": make(101, 22), "hidden": False},
        {"input": make(2001, 23), "hidden": True},
    ]


def ols_cases():
    rng = random.Random(1006)

    def make(n, d, lam, seed):
        r = random.Random(seed)
        lines = [f"{n} {d} {lam}"]
        for _ in range(n):
            xs = [round(r.gauss(0, 1), 3) for _ in range(d)]
            y = round(sum(x * w for x, w in zip(xs, [1.5, -2.0, 0.7, 1.1, -0.4, 2.2][:d])) + r.gauss(0, 0.3), 4)
            lines.append(" ".join(map(str, xs)) + " " + str(y))
        return "\n".join(lines) + "\n"

    return [
        {"input": make(40, 2, 0, 31), "hidden": False},
        {"input": make(60, 3, 0.5, 32), "hidden": False},
        {"input": make(150, 4, 0, 33), "hidden": True},
        {"input": make(200, 6, 2.5, 34), "hidden": True},
    ]


def gd_cases():
    def make(n, theta0, theta1, noise, alpha, iters, seed):
        r = random.Random(seed)
        xs = [round(r.uniform(0, 10), 3) for _ in range(n)]
        ys = [round(theta0 + theta1 * x + noise * r.gauss(0, 1), 4) for x in xs]
        return (f"{n}\n" + " ".join(map(str, xs)) + "\n" + " ".join(map(str, ys))
                + f"\n{alpha} {iters}\n")

    return [
        {"input": make(50, 1.0, 2.0, 0.5, 0.01, 500, 41), "hidden": False},
        {"input": make(80, -2.0, 0.5, 1.0, 0.005, 1000, 42), "hidden": False},
        {"input": make(150, 3.0, -1.2, 0.8, 0.002, 2000, 43), "hidden": True},
    ]


def sigmoid_cases():
    rng = random.Random(1007)

    def make(n, d, seed):
        r = random.Random(seed)
        theta = [round(r.uniform(-1.5, 1.5), 3) for _ in range(d)]
        lines = [f"{n} {d}", " ".join(map(str, theta))]
        for _ in range(n):
            xs = [round(r.uniform(-2, 2), 3) for _ in range(d)]
            z = sum(a * b for a, b in zip(theta, xs))
            p = 1 / (1 + pow(2.718281828459045, -z)) if -500 < z < 500 else (1.0 if z > 0 else 0.0)
            y = 1 if r.random() < p else 0
            lines.append(" ".join(map(str, xs)) + " " + str(y))
        return "\n".join(lines) + "\n"

    return [
        {"input": make(20, 2, 51), "hidden": False},
        {"input": make(50, 3, 52), "hidden": False},
        {"input": make(200, 4, 53), "hidden": True},
    ]


def logreg_gd_cases():
    rng = random.Random(1008)

    def make(n, d, alpha, iters, seed):
        r = random.Random(seed)
        lines = [f"{n} {d}"]
        for _ in range(n):
            xs = [round(r.uniform(-2, 2), 3) for _ in range(d)]
            y = 1 if (sum(xs) / d + r.gauss(0, 0.3)) > 0 else 0
            lines.append(" ".join(map(str, xs)) + " " + str(y))
        lines.append(f"{alpha} {iters}")
        return "\n".join(lines) + "\n"

    return [
        {"input": make(40, 2, 0.5, 300, 61), "hidden": False},
        {"input": make(60, 3, 0.3, 500, 62), "hidden": False},
        {"input": make(120, 4, 0.2, 1000, 63), "hidden": True},
    ]


def confusion_cases():
    rng = random.Random(1009)

    def make(n, seed):
        r = random.Random(seed)
        probs = [round(r.random(), 3) for _ in range(n)]
        labels = [1 if r.random() < p else 0 for p in probs]
        t = round(r.uniform(0.3, 0.7), 2)
        return f"{n}\n" + " ".join(map(str, probs)) + "\n" + " ".join(map(str, labels)) + f"\n{t}\n"

    return [
        {"input": make(30, 71), "hidden": False},
        {"input": make(80, 72), "hidden": False},
        {"input": make(500, 73), "hidden": True},
    ]


def roc_cases():
    rng = random.Random(1010)

    def make(n, seed):
        r = random.Random(seed)
        scores = sorted(round(r.random(), 3) for _ in range(n))
        labels = [1 if r.random() < 0.2 + 0.6 * s else 0 for s in scores]
        return f"{n}\n" + " ".join(map(str, scores)) + "\n" + " ".join(map(str, labels)) + "\n"

    return [
        {"input": make(20, 81), "hidden": False},
        {"input": make(60, 82), "hidden": False},
        {"input": make(300, 83), "hidden": True},
    ]


def cov_cases():
    rng = random.Random(1011)

    def make(n, d, seed):
        r = random.Random(seed)
        lines = [f"{n} {d}"]
        for _ in range(n):
            lines.append(" ".join(str(round(r.gauss(0, 1 + i), 4)) for i in range(d)))
        return "\n".join(lines) + "\n"

    return [
        {"input": make(30, 2, 91), "hidden": False},
        {"input": make(50, 3, 92), "hidden": False},
        {"input": make(200, 4, 93), "hidden": True},
    ]


def power_cases():
    def make(d, seed, iters=100):
        import math
        r = random.Random(seed)
        evals = [10 - 2.5 * i for i in range(d)]  # 10, 7.5, 5, ... 谱间距明显
        # 确定性正交矩阵：Givens 旋转链，保证可复现
        Q = [[1.0 if i == j else 0.0 for j in range(d)] for i in range(d)]
        for a in range(d - 1):
            for b in range(a + 1, d):
                th = 0.3 + 0.11 * b + 0.07 * a
                c, s = math.cos(th), math.sin(th)
                Qa, Qb = Q[a][:], Q[b][:]
                Q[a] = [Qa[j] * c + Qb[j] * s for j in range(d)]
                Q[b] = [Qb[j] * c - Qa[j] * s for j in range(d)]
        A = [[sum(Q[k][i] * evals[k] * Q[k][j] for k in range(d)) for j in range(d)] for i in range(d)]
        A = [[round(x, 9) for x in row] for row in A]
        lines = [str(d)]
        for row in A:
            lines.append(" ".join(f"{x:.9f}" for x in row))
        lines.append(str(iters))
        lines.append(" ".join("1.0" for _ in range(d)))
        return "\n".join(lines) + "\n"

    return [
        {"input": make(2, 101), "hidden": False},
        {"input": make(3, 102), "hidden": False},
        {"input": make(4, 103), "hidden": True},
    ]


def pca_cases():
    rng = random.Random(1013)

    def make(n, d, k, seed):
        r = random.Random(seed)
        lines = [f"{n} {d} {k}"]
        # 每列方差递增明显（列 i 的尺度 = 1+i*1.5），保证主成分方向即坐标轴方向附近、谱间距大
        for _ in range(n):
            xs = [round(r.gauss(0, 1 + 1.5 * i), 4) for i in range(d)]
            lines.append(" ".join(map(str, xs)))
        return "\n".join(lines) + "\n"

    return [
        {"input": make(40, 2, 1, 111), "hidden": False},
        {"input": make(60, 3, 2, 112), "hidden": False},
        {"input": make(150, 3, 2, 113), "hidden": True},
    ]


def kmeans_cases():
    rng = random.Random(1014)

    def make(n, d, k, seed, spread=1.0):
        r = random.Random(seed)
        centers = [[round(r.uniform(-5, 5), 2) for _ in range(d)] for _ in range(k)]
        lines = [f"{n} {d} {k}"]
        for c in centers:
            lines.append(" ".join(map(str, c)))
        for _ in range(n):
            c = r.choice(centers)
            lines.append(" ".join(str(round(x + r.gauss(0, spread), 3)) for x in c))
        return "\n".join(lines) + "\n"

    return [
        {"input": make(30, 2, 3, 121, 0.5), "hidden": False},
        {"input": make(60, 2, 4, 122, 0.8), "hidden": False},
        {"input": make(200, 3, 5, 123, 1.0), "hidden": True},
    ]


# ================================================================ 题目声明

def io_problem(pid, title_zh, title_en, stmt_zh, stmt_en, editable, hints, tags, difficulty, refs, cases, knowledge, focus_sym=""):
    return {
        "pid": pid, "title_zh": title_zh, "title_en": title_en,
        "stmt_zh": stmt_zh, "stmt_en": stmt_en, "editable": editable,
        "hints": hints, "tags": tags, "difficulty": difficulty,
        "ref": refs, "cases": cases, "knowledge": knowledge, "focus_sym": focus_sym,
    }


PACKS_DEF = []  # 由 build_pack() 填

KNOW = lambda pid, label: {"label": label, "href": f"/courses/data100/learn/{pid}"}


# ================================================================ 题面（hw01）

HW01 = {
    "id": "hw01", "item": "hw01", "repo": "hw/hw01",
    "title": "作业 1：数据清洗与正则表达式（纯 Python）",
    "intro": (
        "改编自官方 lab02（婴儿姓名数据）与 hw03（《纽约时报》文本分析）里的数据清洗与正则部分"
        "（DS-100/sp25-student）。判题环境只有 Python 标准库：解析字段用 `csv` 与 `str` 方法，"
        "日期与词元用 `re`。每题从标准输入读数据、往标准输出写结果；浮点/整型口径以题面为准。"
        "第 6 讲（文本清洗与正则表达式）的笔记是这组题的全部背景。"
    ),
    "problems": [
        {
            "id": "baby-names", "file": "names.py", "difficulty": "easy",
            "title": "第 1 题：清洗婴儿姓名记录",
            "titleEn": "Task 1: Cleaning Baby-Name Records",
            "tags": ["数据清洗", "正则表达式", "聚合"],
            "knowledge": [KNOW("lec05", "第 5 讲：数据清洗与探索性数据分析"),
                          KNOW("lec06", "第 6 讲：文本清洗与正则表达式")],
            "cases": lambda: baby_names_cases(),
            "statement": (
                "逐行解析逗号分隔的婴儿姓名记录，清洗后按州聚合计数（改编自官方 lab02 的姓名数据）。\n\n"
                "**输入**：第 1 行是记录数 $n$；随后 $n$ 行每行 4 个字段：姓名、性别（`M`/`F`）、计数、州。\n\n"
                "字段的脏法（全部要处理）：\n\n"
                "- 字段可能带引号，且引号内可能含逗号（如 `\"Liam, Jr.\"`）；不带引号的字段可能有前后空白；\n"
                "- 计数可能带千分位分隔符（如 `\"1,234\"`）或为空；\n"
                "- 州可能是标准缩写（`CA`）、小写缩写（`ca`）、带点脏写法（`Ca.`）或英文全名（`California`）；"
                "只有 8 个州会出现：CA、TX、NY、FL、WA、OR、IL、PA。\n\n"
                "**清洗规则**：去掉姓名的前后空白；空姓名、空计数、空州或无法识别的州的记录整行丢弃；"
                "计数去掉千分位分隔符后按整数累加；州规范化为两位大写缩写。\n\n"
                "**输出**：按州字母序，每行输出 `州 该州总计数 该州去重姓名数`（空格分隔，"
                "总计数是清洗后记录的计数之和，去重姓名数是不同姓名字符串的个数、不区分性别）。\n\n"
                "**示例**：输入 `\"Liam, Jr.\",M,250,ca` 与 `Liam,F,120,California` "
                "清洗后都归入 `CA`，`CA` 的总计数为 370、去重姓名数为 2（`Liam, Jr.` 与 `Liam`）。\n"
            ),
            "statementEn": (
                "Parse comma-separated baby-name records line by line, clean them, and aggregate counts by state "
                "(adapted from the baby-names data of official lab02).\n\n"
                "**Input**: line 1 is the number of records $n$; then $n$ lines, each with 4 fields: name, sex (`M`/`F`), count, state.\n\n"
                "How the fields get dirty (handle all of these):\n\n"
                "- Fields may be quoted, and quoted fields may contain commas (e.g. `\"Liam, Jr.\"`); unquoted fields may have leading/trailing spaces;\n"
                "- Counts may carry thousands separators (e.g. `\"1,234\"`) or be empty;\n"
                "- States may appear as standard abbreviations (`CA`), lowercase (`ca`), dotted (`Ca.`), or full English names (`California`); "
                "only 8 states occur: CA, TX, NY, FL, WA, OR, IL, PA.\n\n"
                "**Cleaning rules**: trim whitespace around names; drop whole records with empty name, empty count, empty state, or an unrecognized state; "
                "strip thousands separators from counts and accumulate as integers; normalize states to two-letter uppercase abbreviations.\n\n"
                "**Output**: for each state in alphabetical order, one line `state total distinct_names` (space-separated; "
                "total is the sum of cleaned counts, distinct_names counts distinct name strings regardless of sex).\n\n"
                "**Example**: `\"Liam, Jr.\",M,250,ca` and `Liam,F,120,California` both clean into `CA`; `CA` gets total 370 and 2 distinct names.\n"
            ),
            "hints": [
                "Python 标准库的 csv 模块天然处理带引号与引号内逗号的字段；也可以手写状态机逐字符解析。",
                "州名规范化先 strip + 去掉末尾的点 + 转小写，再查全名映射表与两位缩写集合。",
                "丢弃规则在聚合之前应用；去重姓名用 set 统计即可。",
            ],
        },
        {
            "id": "date-normalize", "file": "dates.py", "difficulty": "medium",
            "title": "第 2 题：日期规范化",
            "titleEn": "Task 2: Date Normalization",
            "tags": ["正则表达式", "日期解析", "数据清洗"],
            "knowledge": [KNOW("lec06", "第 6 讲：文本清洗与正则表达式")],
            "cases": lambda: date_cases(),
            "statement": (
                "用正则表达式把多种写法的日期统一成 ISO 8601（`YYYY-MM-DD`）。\n\n"
                "**输入**：第 1 行是条数 $n$；随后 $n$ 行每行一个日期字符串，可能是下列四种写法之一"
                "（月名大小写任意、允许首尾空白）：\n\n"
                "1. `YYYY-MM-DD`；\n2. `M/D/YYYY`（美式，如 `3/15/2023`）；\n"
                "3. `Month D, YYYY`（完整月名，如 `March 15, 2023`）；\n"
                "4. `D Mon YYYY`（三位缩写月名，如 `15 Mar 2023`）。\n\n"
                "**输出**：每行输出规范化结果 `YYYY-MM-DD`（月、日补零）；"
                "不是合法日历日期（如 `2/30/2021`、`February 29, 2021`）或四种写法都不匹配的行输出 `INVALID`。"
                "合法性要按真实日历校验（闰年规则：能被 4 整除且不被 100 整除，或能被 400 整除）。\n"
            ),
            "statementEn": (
                "Use regular expressions to normalize dates written in several formats into ISO 8601 (`YYYY-MM-DD`).\n\n"
                "**Input**: line 1 is the count $n$; then $n$ lines, each a date string in one of the four formats below "
                "(month names case-insensitive; leading/trailing whitespace allowed):\n\n"
                "1. `YYYY-MM-DD`;\n2. `M/D/YYYY` (US style, e.g. `3/15/2023`);\n"
                "3. `Month D, YYYY` (full month name, e.g. `March 15, 2023`);\n"
                "4. `D Mon YYYY` (three-letter month abbreviation, e.g. `15 Mar 2023`).\n\n"
                "**Output**: one normalized `YYYY-MM-DD` per line (zero-padded month and day); "
                "print `INVALID` for lines that are not valid calendar dates (e.g. `2/30/2021`, `February 29, 2021`) or match none of the four formats. "
                "Validate against the real calendar (leap years: divisible by 4 but not 100, or by 400).\n"
            ),
            "hints": [
                "四种格式各写一条正则，用捕获组取出年、月、日；月名先 lower() 再查表。",
                "先用 datetime.date(y, m, d) 试构造，抛 ValueError 就是非法日期（闰年不用手写）。",
                "注意 `2023-13-01` 这类格式对但数值越界的输入：正则匹配成功不等于日期合法。",
            ],
        },
        {
            "id": "word-frequency", "file": "words.py", "difficulty": "easy",
            "title": "第 3 题：文本词频统计",
            "titleEn": "Task 3: Word Frequency",
            "tags": ["正则表达式", "文本清洗", "排序"],
            "knowledge": [KNOW("lec06", "第 6 讲：文本清洗与正则表达式")],
            "cases": lambda: word_freq_cases(),
            "statement": (
                "小写化、去标点、压空白后统计文本词频，输出频次最高的前 $k$ 个词（改编自官方 hw03 的《纽约时报》文本分析）。\n\n"
                "**输入**：第 1 行是 $k$；其余行是待统计文本（读到文件末尾）。\n\n"
                "**词元定义**：全部转小写后，用正则 `[a-z0-9']+` 抽取词元——"
                "标点与空白全部丢弃（`state-of-the-art` 拆成三个词，`it's` 是一个词，`\"Data\"` 与 `data` 同词）。\n\n"
                "**输出**：$k$ 行，每行 `词 频次`；按频次从高到低排，频次相同的按字典序升序排。\n"
            ),
            "statementEn": (
                "Lowercase, strip punctuation, squeeze whitespace, and count word frequencies in a text; print the top $k$ "
                "(adapted from the New York Times text analysis of official hw03).\n\n"
                "**Input**: line 1 is $k$; the remaining lines are the text (read until EOF).\n\n"
                "**Token definition**: after lowercasing, extract tokens with the regex `[a-z0-9']+` — "
                "punctuation and whitespace are dropped (`state-of-the-art` splits into three words, `it's` is one token, `\"Data\"` equals `data`).\n\n"
                "**Output**: $k$ lines of `word count`; sorted by count descending, ties in lexicographic ascending order.\n"
            ),
            "hints": [
                "re.findall(r\"[a-z0-9']+\", text.lower()) 一行完成分词。",
                "collections.Counter 统计；不足 k 个词时输出全部。",
                "排序键：sorted(items, key=lambda x: (-x[1], x[0]))。",
            ],
        },
    ],
}

# ================================================================ 题面与参考解（hw03）

HW03 = {
    "id": "hw03", "item": "hw03", "repo": "hw/hw03",
    "title": "作业 3：最小二乘、梯度下降与正则化（纯 Python）",
    "intro": (
        "改编自官方 lab05（小费数据的 MSE/MAE 建模）、lab08（模型选择）与第 12、13、16 讲："
        "闭式解、正规方程、梯度下降与岭回归全部亲手实现。判题环境没有 numpy，矩阵运算就是嵌套循环。"
        "数值题按浮点容差判题（`1e-6`），输出统一保留 6 位小数。"
        "先读第 12 讲（普通最小二乘）与第 13 讲（梯度下降）的笔记再动手。"
    ),
    "problems": [
        {
            "id": "simple-linear-regression", "file": "slr.py", "difficulty": "easy",
            "title": "第 1 题：简单线性回归",
            "titleEn": "Task 1: Simple Linear Regression",
            "tags": ["最小二乘", "相关系数"],
            "knowledge": [KNOW("lec12", "第 12 讲：普通最小二乘法（多元回归）")],
            "cases": lambda: slr_cases(),
            "statement": (
                "从 $(x, y)$ 样本计算简单线性回归的斜率、截距与决定系数 $R^2$（闭式解）。\n\n"
                "**输入**：第 1 行是样本数 $n$（$3 \\le n \\le 300$）；随后 $n$ 行每行 `x y` 两个浮点数。\n\n"
                "**输出**（每行一个数，保留 6 位小数）：\n\n"
                "1. 斜率 $\\hat{\\theta}_1$；2. 截距 $\\hat{\\theta}_0$；3. $R^2$。\n\n"
                "**公式**：$\\hat{\\theta}_1 = \\dfrac{\\sum (x_i-\\bar{x})(y_i-\\bar{y})}{\\sum (x_i-\\bar{x})^2}$，"
                "$\\hat{\\theta}_0 = \\bar{y} - \\hat{\\theta}_1 \\bar{x}$，"
                "$R^2 = \\dfrac{\\left[\\sum (x_i-\\bar{x})(y_i-\\bar{y})\\right]^2}{\\sum (x_i-\\bar{x})^2 \\sum (y_i-\\bar{y})^2}$"
                "（即相关系数的平方）。测试数据保证分母非零。\n"
            ),
            "statementEn": (
                "Compute the slope, intercept, and coefficient of determination $R^2$ of a simple linear regression from $(x, y)$ samples (closed form).\n\n"
                "**Input**: line 1 is the sample count $n$ ($3 \\le n \\le 300$); then $n$ lines, each `x y` (two floats).\n\n"
                "**Output** (one number per line, 6 decimal places):\n\n"
                "1. slope $\\hat{\\theta}_1$; 2. intercept $\\hat{\\theta}_0$; 3. $R^2$.\n\n"
                "**Formulas**: $\\hat{\\theta}_1 = \\dfrac{\\sum (x_i-\\bar{x})(y_i-\\bar{y})}{\\sum (x_i-\\bar{x})^2}$, "
                "$\\hat{\\theta}_0 = \\bar{y} - \\hat{\\theta}_1 \\bar{x}$, "
                "$R^2 = \\dfrac{\\left[\\sum (x_i-\\bar{x})(y_i-\\bar{y})\\right]^2}{\\sum (x_i-\\bar{x})^2 \\sum (y_i-\\bar{y})^2}$ "
                "(the squared correlation coefficient). Test data guarantees nonzero denominators.\n"
            ),
            "hints": [
                "先算 x̄ 与 ȳ，再累计 Sxx、Syy、Sxy 三个和。",
                "截距用 θ̂0 = ȳ − θ̂1·x̄ 收尾，不要另起一套公式。",
                "R² 就是相关系数 r 的平方，分子分母都别再除 n（会约掉）。",
            ],
        },
        {
            "id": "mae-ternary", "file": "mae.py", "difficulty": "medium",
            "title": "第 2 题：常数模型的 MAE（三段式搜索）",
            "titleEn": "Task 2: MAE of the Constant Model (Ternary Search)",
            "tags": ["损失函数", "数值优化", "平均绝对误差"],
            "knowledge": [KNOW("lec11", "第 11 讲：常数模型、损失函数与变换")],
            "cases": lambda: mae_cases(),
            "statement": (
                "常数模型 $\\hat{y} = c$ 在平均绝对误差（MAE）下的最优常数 $c^*$ 与最小 MAE（改编自官方 lab05；"
                "本题要求用**三段式搜索**数值求最小，不许直接套中位数公式——虽然答案确实是中位数）。\n\n"
                "**输入**：第 1 行是 $n$（保证为**奇数**）；第 2 行是 $n$ 个浮点数 $y_i$。\n\n"
                "**输出**（每行一个数，保留 6 位小数）：\n\n"
                "1. 最优常数 $c^*$；2. 最小平均绝对误差 $\\dfrac{1}{n}\\sum |y_i - c^*|$。\n\n"
                "**算法要求**：在区间 $[\\min y, \\max y]$ 上做三段式搜索：取三分点 $m_1 = l + (r-l)/3$、"
                "$m_2 = r - (r-l)/3$，若 $\\text{MAE}(m_1) < \\text{MAE}(m_2)$ 则舍去 $[m_2, r]$，否则舍去 $[l, m_1]$；"
                "重复到区间宽度小于 $10^{-7}$，取区间中点为 $c^*$。MAE 是关于 $c$ 的凸函数，三段式搜索必定收敛。\n"
            ),
            "statementEn": (
                "Find the optimal constant $c^*$ of the constant model $\\hat{y} = c$ under mean absolute error (MAE), and the minimal MAE "
                "(adapted from official lab05; you are asked to find the minimum with **ternary search** rather than the median formula — though the answer is indeed the median).\n\n"
                "**Input**: line 1 is $n$ (guaranteed **odd**); line 2 holds $n$ floats $y_i$.\n\n"
                "**Output** (one number per line, 6 decimal places):\n\n"
                "1. the optimal constant $c^*$; 2. the minimal $\\dfrac{1}{n}\\sum |y_i - c^*|$.\n\n"
                "**Algorithm**: ternary search on $[\\min y, \\max y]$: with $m_1 = l + (r-l)/3$ and $m_2 = r - (r-l)/3$, "
                "if $\\text{MAE}(m_1) < \\text{MAE}(m_2)$ drop $[m_2, r]$, otherwise drop $[l, m_1]$; "
                "repeat until the interval is narrower than $10^{-7}$ and take its midpoint as $c^*$. MAE is convex in $c$, so the search converges.\n"
            ),
            "hints": [
                "MAE(c) = sum(abs(y - c)) / n，一次 O(n)，每个候选点都要重算。",
                "三分点写 m1 = l + (r - l) / 3、m2 = r - (r - l) / 3，别用 (2l+r)/3 浮点写法以免边界抖动。",
                "迭代次数约 log(区间宽度/1e-7)/log(1.5) ≈ 40 次，固定跑 100 次也行。",
            ],
        },
        {
            "id": "ols-ridge", "file": "ols.py", "difficulty": "hard",
            "title": "第 3 题：多元 OLS 与岭回归",
            "titleEn": "Task 3: Multiple OLS and Ridge Regression",
            "tags": ["正规方程", "岭回归", "高斯消元"],
            "knowledge": [KNOW("lec12", "第 12 讲：普通最小二乘法（多元回归）"),
                          KNOW("lec16", "第 16 讲：交叉验证与正则化")],
            "cases": lambda: ols_cases(),
            "statement": (
                "用正规方程 $\\hat{\\theta} = (X^TX + \\lambda I)^{-1} X^Ty$ 拟合多元线性回归（$\\lambda = 0$ 即普通 OLS，"
                "$\\lambda > 0$ 即岭回归；模型不含截距项，$X$ 就是输入的特征矩阵）。\n\n"
                "**输入**：第 1 行是 `n d lambda`（$n$ 样本数、$d$ 特征数 $\\le 6$、正则系数 $\\lambda \\ge 0$）；"
                "随后 $n$ 行每行 $d+1$ 个浮点数：$d$ 个特征与标签 $y$。\n\n"
                "**输出**（保留 6 位小数）：\n\n"
                "1. 一行 $d$ 个系数 $\\hat{\\theta}_1 \\dots \\hat{\\theta}_d$（空格分隔）；\n"
                "2. 一行训练集均方误差 $\\dfrac{1}{n}\\sum (X\\hat{\\theta} - y)^2$。\n\n"
                "线性方程组用**高斯消元**（带部分主元选取）解；$\\lambda > 0$ 保证 $X^TX+\\lambda I$ 可逆。"
                "建议把 $X^TX$、$X^Ty$ 的累加与消元分开写清楚。\n"
            ),
            "statementEn": (
                "Fit multiple linear regression via the normal equation $\\hat{\\theta} = (X^TX + \\lambda I)^{-1} X^Ty$ "
                "($\\lambda = 0$ is plain OLS, $\\lambda > 0$ is ridge; the model has no intercept — $X$ is exactly the input feature matrix).\n\n"
                "**Input**: line 1 is `n d lambda` ($n$ samples, feature count $d \\le 6$, regularization $\\lambda \\ge 0$); "
                "then $n$ lines of $d+1$ floats: $d$ features and the target $y$.\n\n"
                "**Output** (6 decimal places):\n\n"
                "1. one line with $d$ coefficients $\\hat{\\theta}_1 \\dots \\hat{\\theta}_d$ (space-separated);\n"
                "2. one line with the training MSE $\\dfrac{1}{n}\\sum (X\\hat{\\theta} - y)^2$.\n\n"
                "Solve the linear system with **Gaussian elimination** (with partial pivoting); $\\lambda > 0$ keeps $X^TX+\\lambda I$ invertible. "
                "Keep the accumulation of $X^TX$ and $X^Ty$ separate from the elimination.\n"
            ),
            "hints": [
                "A = XᵀX + λI 是 d×d，b = Xᵀy 是 d 维；三重循环先算 A，两重循环算 b。",
                "高斯消元每步选当前列绝对值最大的行做主元（部分主元），消完回代。",
                "MSE 用求出的 θ 重新算预测值，不要拿消元过程的残差凑。",
            ],
        },
        {
            "id": "gradient-descent", "file": "gd.py", "difficulty": "medium",
            "title": "第 4 题：一元线性回归的梯度下降",
            "titleEn": "Task 4: Gradient Descent for Univariate Linear Regression",
            "tags": ["梯度下降", "学习率", "MSE"],
            "knowledge": [KNOW("lec13", "第 13 讲：梯度下降")],
            "cases": lambda: gd_cases(),
            "statement": (
                "对一元线性回归 $\\hat{y} = \\theta_0 + \\theta_1 x$ 实现批量梯度下降，输出收敛后的参数。\n\n"
                "**输入**：第 1 行是 $n$（$\\le 200$）；第 2 行 $n$ 个浮点数是 $x$；第 3 行 $n$ 个浮点数是 $y$；"
                "第 4 行是 `alpha iters`（学习率与迭代次数，$\\text{iters} \\le 2000$）。\n\n"
                "**输出**：一行两个数（空格分隔，保留 6 位小数）：迭代 `iters` 步后的 $\\theta_0$ 与 $\\theta_1$。\n\n"
                "**公式**（初始 $\\theta_0 = \\theta_1 = 0$，损失 $J = \\dfrac{1}{2n}\\sum (\\theta_0 + \\theta_1 x_i - y_i)^2$）：\n"
                "$\\dfrac{\\partial J}{\\partial \\theta_0} = \\dfrac{1}{n}\\sum (\\theta_0 + \\theta_1 x_i - y_i)$，"
                "$\\dfrac{\\partial J}{\\partial \\theta_1} = \\dfrac{1}{n}\\sum (\\theta_0 + \\theta_1 x_i - y_i)x_i$，"
                "每步 $\\theta \\leftarrow \\theta - \\alpha \\nabla J$（两分量同步更新）。\n"
            ),
            "statementEn": (
                "Implement batch gradient descent for univariate linear regression $\\hat{y} = \\theta_0 + \\theta_1 x$ and output the converged parameters.\n\n"
                "**Input**: line 1 is $n$ ($\\le 200$); line 2 holds $n$ floats $x$; line 3 holds $n$ floats $y$; "
                "line 4 is `alpha iters` (learning rate and iteration count, $\\text{iters} \\le 2000$).\n\n"
                "**Output**: one line with two numbers (space-separated, 6 decimal places): $\\theta_0$ and $\\theta_1$ after `iters` steps.\n\n"
                "**Formulas** (start from $\\theta_0 = \\theta_1 = 0$, loss $J = \\dfrac{1}{2n}\\sum (\\theta_0 + \\theta_1 x_i - y_i)^2$): "
                "$\\dfrac{\\partial J}{\\partial \\theta_0} = \\dfrac{1}{n}\\sum (\\theta_0 + \\theta_1 x_i - y_i)$, "
                "$\\dfrac{\\partial J}{\\partial \\theta_1} = \\dfrac{1}{n}\\sum (\\theta_0 + \\theta_1 x_i - y_i)x_i$; "
                "each step does $\\theta \\leftarrow \\theta - \\alpha \\nabla J$ (both components updated together).\n"
            ),
            "hints": [
                "每轮先算全部残差 e_i = θ0 + θ1·x_i − y_i，再算两个梯度。",
                "θ0 与 θ1 必须同时更新（先算好两个梯度再赋值），别用新 θ0 去算 θ1 的梯度。",
                "iters 可能到 2000：把每步的循环写进 for 里就行，数据规模很小。",
            ],
        },
    ],
}

# ================================================================ 题面与参考解（hw04）

HW04 = {
    "id": "hw04", "item": "hw04", "repo": "hw/hw04",
    "title": "作业 4：逻辑回归与分类评估（纯 Python）",
    "intro": (
        "改编自官方 lab11（逻辑回归与分类评估）与第 22、23 讲：交叉熵、梯度下降训练、混淆矩阵、"
        "查准查全与 ROC/AUC 全部手写。判题环境没有 sklearn；数值题按浮点容差判题（`1e-6`），"
        "输出统一保留 6 位小数。第 22、23 讲笔记里有全部公式。"
    ),
    "problems": [
        {
            "id": "sigmoid-crossentropy", "file": "sigmoid.py", "difficulty": "easy",
            "title": "第 1 题：Sigmoid 与交叉熵",
            "titleEn": "Task 1: Sigmoid and Cross-Entropy",
            "tags": ["逻辑回归", "交叉熵", "Sigmoid"],
            "knowledge": [KNOW("lec22", "第 22 讲：逻辑回归（一）")],
            "cases": lambda: sigmoid_cases(),
            "statement": (
                "给定向量 $\\theta$ 与样本，计算 $\\sigma(X\\theta)$ 与平均交叉熵损失。\n\n"
                "**输入**：第 1 行是 `n d`；第 2 行是 $d$ 个浮点数（$\\theta$）；随后 $n$ 行每行 $d+1$ 个数："
                "$d$ 个特征与标签 $y \\in \\{0, 1\\}$。\n\n"
                "**输出**（保留 6 位小数）：\n\n"
                "1. 一行 $n$ 个数：每个样本的 $\\sigma(z_i)$，$z_i = \\sum_j \\theta_j x_{ij}$（空格分隔）；\n"
                "2. 一行：平均交叉熵 $-\\dfrac{1}{n}\\sum_i \\left[y_i \\ln p_i + (1-y_i)\\ln(1-p_i)\\right]$。\n\n"
                "**公式**：$\\sigma(z) = \\dfrac{1}{1+e^{-z}}$。测试数据保证 $|z| \\le 12$，"
                "`math.exp` 不会溢出、对数不会取到 0。\n"
            ),
            "statementEn": (
                "Given the vector $\\theta$ and samples, compute $\\sigma(X\\theta)$ and the average cross-entropy loss.\n\n"
                "**Input**: line 1 is `n d`; line 2 holds $d$ floats ($\\theta$); then $n$ lines of $d+1$ numbers: "
                "$d$ features and the label $y \\in \\{0, 1\\}$.\n\n"
                "**Output** (6 decimal places):\n\n"
                "1. one line of $n$ values: $\\sigma(z_i)$ per sample, $z_i = \\sum_j \\theta_j x_{ij}$ (space-separated);\n"
                "2. one line: the average cross-entropy $-\\dfrac{1}{n}\\sum_i \\left[y_i \\ln p_i + (1-y_i)\\ln(1-p_i)\\right]$.\n\n"
                "**Formula**: $\\sigma(z) = \\dfrac{1}{1+e^{-z}}$. Test data guarantees $|z| \\le 12$, "
                "so `math.exp` never overflows and the logarithm never sees zero.\n"
            ),
            "hints": [
                "z 是行向量点乘 θ；σ 用 math.exp 直接算（|z| ≤ 12 没有溢出问题）。",
                "交叉熵按定义求和，y=1 只取 −ln p、y=0 只取 −ln(1−p)。",
                "输出第 1 行 n 个数用 ' '.join 串起来，别打成 n 行。",
            ],
        },
        {
            "id": "logreg-gd", "file": "logreg.py", "difficulty": "hard",
            "title": "第 2 题：梯度下降训练逻辑回归",
            "titleEn": "Task 2: Training Logistic Regression with Gradient Descent",
            "tags": ["逻辑回归", "梯度下降", "交叉熵"],
            "knowledge": [KNOW("lec23", "第 23 讲：逻辑回归（二）与决策边界")],
            "cases": lambda: logreg_gd_cases(),
            "statement": (
                "用批量梯度下降训练逻辑回归，输出收敛后的参数与最终损失。\n\n"
                "**输入**：第 1 行是 `n d`；随后 $n$ 行每行 $d+1$ 个数（$d$ 个特征与标签 $y \\in \\{0,1\\}$）；"
                "最后一行是 `alpha iters`（$\\text{iters} \\le 1000$）。\n\n"
                "**输出**（保留 6 位小数）：\n\n"
                "1. 一行 $d$ 个数：最终的 $\\theta$（空格分隔）；\n"
                "2. 一行：最终的平均交叉熵损失。\n\n"
                "**公式**（初始 $\\theta = 0$）：每步梯度 $\\dfrac{\\partial}{\\partial \\theta} "
                "\\dfrac{1}{n}\\sum_i \\text{CE}_i = \\dfrac{1}{n} X^T(\\sigma(X\\theta) - y)$，"
                "更新 $\\theta \\leftarrow \\theta - \\alpha \\cdot \\text{grad}$；"
                "$\\text{CE}_i = -\\left[y_i \\ln p_i + (1-y_i)\\ln(1-p_i)\\right]$。"
                "模型不含截距项。\n"
            ),
            "statementEn": (
                "Train logistic regression with batch gradient descent; output the converged parameters and the final loss.\n\n"
                "**Input**: line 1 is `n d`; then $n$ lines of $d+1$ numbers ($d$ features and label $y \\in \\{0,1\\}$); "
                "the last line is `alpha iters` ($\\text{iters} \\le 1000$).\n\n"
                "**Output** (6 decimal places):\n\n"
                "1. one line of $d$ values: the final $\\theta$ (space-separated);\n"
                "2. one line: the final average cross-entropy loss.\n\n"
                "**Formulas** (start from $\\theta = 0$): per-step gradient $\\dfrac{1}{n} X^T(\\sigma(X\\theta) - y)$, "
                "update $\\theta \\leftarrow \\theta - \\alpha \\cdot \\text{grad}$; "
                "$\\text{CE}_i = -\\left[y_i \\ln p_i + (1-y_i)\\ln(1-p_i)\\right]$. No intercept term.\n"
            ),
            "hints": [
                "每轮先算全部 p_i = σ(x_i·θ)，再算 grad_j = (1/n)Σ(p_i − y_i)·x_ij。",
                "θ 全部分量同步更新；用新 θ 重算 p 再算最终损失。",
                "iters ≤ 1000、d ≤ 4，双重循环套三层就够，不用担心超时。",
            ],
        },
        {
            "id": "confusion-matrix", "file": "confusion.py", "difficulty": "medium",
            "title": "第 3 题：混淆矩阵与查准查全",
            "titleEn": "Task 3: Confusion Matrix, Precision and Recall",
            "tags": ["分类评估", "混淆矩阵", "查准率"],
            "knowledge": [KNOW("lec23", "第 23 讲：逻辑回归（二）与决策边界")],
            "cases": lambda: confusion_cases(),
            "statement": (
                "按判定阈值计算混淆矩阵与查准率、查全率、准确率、F1。\n\n"
                "**输入**：第 1 行是 $n$；第 2 行 $n$ 个浮点数是模型输出的概率；第 3 行 $n$ 个整数是真实标签"
                "（0/1）；第 4 行是阈值 $t$。\n\n"
                "**预测规则**：概率 $\\ge t$ 判为正类。\n\n"
                "**输出**：前 4 行依次是 `TP FP FN TN`（整数）；随后 4 行（保留 6 位小数）依次是：查准率 "
                "$\\dfrac{TP}{TP+FP}$、查全率 $\\dfrac{TP}{TP+FN}$、准确率 $\\dfrac{TP+TN}{n}$、"
                "F1 $= \\dfrac{2PR}{P+R}$。分母为 0 时该指标输出 `0.000000`（测试数据不触发这一分支）。\n"
            ),
            "statementEn": (
                "Compute the confusion matrix and precision, recall, accuracy, F1 at a decision threshold.\n\n"
                "**Input**: line 1 is $n$; line 2 holds $n$ floats (predicted probabilities); line 3 holds $n$ integer labels (0/1); "
                "line 4 is the threshold $t$.\n\n"
                "**Decision rule**: probability $\\ge t$ predicts positive.\n\n"
                "**Output**: the first 4 lines are `TP FP FN TN` (integers); then 4 lines (6 decimal places): precision "
                "$\\dfrac{TP}{TP+FP}$, recall $\\dfrac{TP}{TP+FN}$, accuracy $\\dfrac{TP+TN}{n}$, "
                "F1 $= \\dfrac{2PR}{P+R}$. If a denominator is 0, print `0.000000` for that metric (test data never triggers this).\n"
            ),
            "hints": [
                "一次遍历：真实为 1 且预测为 1 计 TP，以此类推四个桶。",
                "precision 的分母是预测为正的个数（TP+FP），recall 的分母是真实为正的个数（TP+FN）。",
                "F1 用求出的 P 与 R 代公式，别用 2TP/(2TP+FP+FN) 之外的变体。",
            ],
        },
        {
            "id": "roc-auc", "file": "roc.py", "difficulty": "hard",
            "title": "第 4 题：ROC 曲线与 AUC",
            "titleEn": "Task 4: ROC Curve and AUC",
            "tags": ["ROC", "AUC", "分类评估"],
            "knowledge": [KNOW("lec23", "第 23 讲：逻辑回归（二）与决策边界")],
            "cases": lambda: roc_cases(),
            "statement": (
                "扫阈值生成 ROC 曲线上的点，用梯形法则算 AUC。\n\n"
                "**输入**：第 1 行是 $n$；第 2 行 $n$ 个浮点数是模型分数；第 3 行 $n$ 个整数是真实标签（0/1）。\n\n"
                "**算法**：以每个**不同的**分数 $s$（从高到低）为阈值——分数 $\\ge s$ 判为正类——"
                "得到一列 (FPR, TPR) 点；曲线从 $(0, 0)$ 出发（阈值高于最大分数），"
                "最后一个阈值（最小分数）处恰好到达 $(1, 1)$。AUC 为相邻两点之间的梯形面积之和：\n"
                "$$\\text{AUC} = \\sum \\tfrac{1}{2}\\left(\\text{TPR}_{i+1} + \\text{TPR}_i\\right)"
                "\\left(\\text{FPR}_{i+1} - \\text{FPR}_i\\right)$$\n\n"
                "**输出**（保留 6 位小数）：第 1 行是 AUC；随后每行依次输出各 ROC 点 `FPR TPR`"
                "（从 $(0, 0)$ 开始、到 $(1, 1)$ 结束，含两端，共「不同分数数 + 1」个点）。\n"
            ),
            "statementEn": (
                "Sweep thresholds to generate ROC points and compute AUC with the trapezoidal rule.\n\n"
                "**Input**: line 1 is $n$; line 2 holds $n$ floats (model scores); line 3 holds $n$ integer labels (0/1).\n\n"
                "**Algorithm**: use each **distinct** score $s$ (from high to low) as the threshold — score $\\ge s$ predicts positive — "
                "producing a sequence of (FPR, TPR) points; the curve starts at $(0, 0)$ (threshold above the maximum score) "
                "and the last threshold (the minimum score) lands exactly at $(1, 1)$. AUC is the sum of trapezoid areas between adjacent points: "
                "$$\\text{AUC} = \\sum \\tfrac{1}{2}\\left(\\text{TPR}_{i+1} + \\text{TPR}_i\\right)"
                "\\left(\\text{FPR}_{i+1} - \\text{FPR}_i\\right)$$\n\n"
                "**Output** (6 decimal places): line 1 is the AUC; then one line per ROC point `FPR TPR` "
                "(from $(0, 0)$ to $(1, 1)$, both ends included, `#distinct scores + 1` points in total).\n"
            ),
            "hints": [
                "阈值集合 = sorted(set(scores), reverse=True)；每个阈值下数 TP 与 FP。",
                "FPR = FP / 负样本数，TPR = TP / 正样本数（先数出正负样本总数）。",
                "点列从 (0,0) 开始；相邻 FPR 相同（同分并列已在同一阈值合并）时梯形退化、面积 0。",
            ],
        },
    ],
}

# ================================================================ 题面与参考解（hw05）

HW05 = {
    "id": "hw05", "item": "hw05", "repo": "hw/hw05",
    "title": "作业 5：主成分分析与聚类（纯 Python）",
    "intro": (
        "改编自官方 lab12（PCA）与第 24—26 讲：中心化、协方差、幂迭代、投影与 K-means 全部亲手实现。"
        "矩阵维数 $\\le 10$，嵌套循环就够。数值题按浮点容差判题（`1e-6`），输出统一保留 6 位小数；"
        "PCA 的符号歧义在题面里给了消歧规则。第 24、25 讲是完整推导。"
    ),
    "problems": [
        {
            "id": "center-covariance", "file": "cov.py", "difficulty": "easy",
            "title": "第 1 题：中心化与协方差矩阵",
            "titleEn": "Task 1: Centering and the Covariance Matrix",
            "tags": ["协方差", "中心化", "PCA"],
            "knowledge": [KNOW("lec24", "第 24 讲：主成分分析（一）")],
            "cases": lambda: cov_cases(),
            "statement": (
                "按列去均值，计算总体协方差矩阵（改编自官方 lab12 的矩阵中心化步骤）。\n\n"
                "**输入**：第 1 行是 `n d`（$n$ 行 $d$ 列，$d \\le 4$）；随后 $n$ 行每行 $d$ 个浮点数。\n\n"
                "**输出**（全部保留 6 位小数）：\n\n"
                "1. 一行 $d$ 个数：各列均值（空格分隔）；\n"
                "2. $d$ 行：协方差矩阵 $\\Sigma$ 的各行，$\\Sigma_{jk} = \\dfrac{1}{n}\\sum_i (x_{ij}-\\bar{x}_j)(x_{ik}-\\bar{x}_k)$"
                "（除以 $n$，不是 $n-1$）。\n"
            ),
            "statementEn": (
                "Center the columns and compute the population covariance matrix (adapted from the centering step of official lab12).\n\n"
                "**Input**: line 1 is `n d` ($n$ rows, $d \\le 4$ columns); then $n$ lines of $d$ floats.\n\n"
                "**Output** (all with 6 decimal places):\n\n"
                "1. one line of $d$ values: the column means (space-separated);\n"
                "2. $d$ lines: the rows of the covariance matrix $\\Sigma$, with $\\Sigma_{jk} = \\dfrac{1}{n}\\sum_i (x_{ij}-\\bar{x}_j)(x_{ik}-\\bar{x}_k)$ "
                "(divide by $n$, not $n-1$).\n"
            ),
            "hints": [
                "先把每列均值算出来，再整体平移；别在求和里重复减均值。",
                "Σ 是对称矩阵，算上三角再镜像可省一半时间（直接双重循环也不会超时）。",
                "除的是 n（总体协方差），与讲义口径一致。",
            ],
        },
        {
            "id": "power-iteration", "file": "power.py", "difficulty": "medium",
            "title": "第 2 题：幂迭代求最大特征对",
            "titleEn": "Task 2: Power Iteration for the Dominant Eigenpair",
            "tags": ["特征值", "幂迭代", "PCA"],
            "knowledge": [KNOW("lec25", "第 25 讲：主成分分析（二）")],
            "cases": lambda: power_cases(),
            "statement": (
                "对对称矩阵用幂迭代求最大特征值对应的单位特征向量（PCA 的引擎）。\n\n"
                "**输入**：第 1 行是 $d$（$\\le 4$）；随后 $d$ 行是 $d \\times d$ 对称矩阵；"
                "倒数第 2 行是迭代步数 $T$（$T = 100$）；最后一行是 $d$ 个浮点数：初始向量 $v^{(0)}$。\n\n"
                "**算法**：每步 $w = Av$，$v \\leftarrow w / \\lVert w \\rVert_2$；共 $T$ 步。"
                "之后特征值取瑞利商 $\\lambda = v^T A v$（$v$ 已单位化）。\n\n"
                "**符号消歧**：若最终 $v$ 的**第一个分量**为负，把 $v$ 整体取反（$\\lambda$ 不变）。\n\n"
                "**输出**（保留 6 位小数）：第 1 行 $\\lambda$；第 2 行 $d$ 个数：$v$（空格分隔）。"
                "测试矩阵的最大特征值严格大于其余特征值（瑞利商按题目口径用题目算出的 $v$）。\n"
            ),
            "statementEn": (
                "Use power iteration on a symmetric matrix to find the unit eigenvector of the largest eigenvalue (the engine of PCA).\n\n"
                "**Input**: line 1 is $d$ ($\\le 4$); then $d$ lines of the $d \\times d$ symmetric matrix; "
                "the second-to-last line is the iteration count $T$ ($T = 100$); the last line holds $d$ floats: the initial vector $v^{(0)}$.\n\n"
                "**Algorithm**: each step does $w = Av$, $v \\leftarrow w / \\lVert w \\rVert_2$, for $T$ steps total. "
                "The eigenvalue is then the Rayleigh quotient $\\lambda = v^T A v$ ($v$ is unit).\n\n"
                "**Sign convention**: if the **first component** of the final $v$ is negative, negate the whole vector ($\\lambda$ unchanged).\n\n"
                "**Output** (6 decimal places): line 1 is $\\lambda$; line 2 holds $d$ values: $v$ (space-separated). "
                "Test matrices have a strictly dominant eigenvalue (use the $v$ you computed for the Rayleigh quotient).\n"
            ),
            "hints": [
                "每步先算 w = A·v（双重循环），再除以 sqrt(Σw²)。",
                "瑞利商 vᵀAv 用最终 v，别用上一步的。",
                "符号规则：v[0] < 0 时整体取反，先取反再输出。",
            ],
        },
        {
            "id": "pca-project", "file": "pca.py", "difficulty": "hard",
            "title": "第 3 题：PCA 降维与投影",
            "titleEn": "Task 3: PCA Dimensionality Reduction and Projection",
            "tags": ["PCA", "幂迭代", "方差解释量"],
            "knowledge": [KNOW("lec24", "第 24 讲：主成分分析（一）"),
                          KNOW("lec25", "第 25 讲：主成分分析（二）")],
            "cases": lambda: pca_cases(),
            "statement": (
                "完整实现 PCA：中心化 → 总体协方差 → 幂迭代取前 $k$ 个主成分 → 投影，"
                "输出方差占比与降维坐标。\n\n"
                "**输入**：第 1 行是 `n d k`（$d \\le 3$，$k \\le d$）；随后 $n$ 行每行 $d$ 个浮点数。\n\n"
                "**算法**（每一步都要按这个口径，保证与判题一致）：\n\n"
                "1. 各列去均值（总体协方差，除以 $n$）；\n"
                "2. 对协方差矩阵 $\\Sigma$ 求**前 $k$ 个**特征对：第 $i$ 个成分用幂迭代——"
                "初始向量取全 1 向量、迭代 200 步、每步归一化、瑞利商为特征值；"
                "求得 $(\\lambda_i, v_i)$ 后做通缩 $\\Sigma \\leftarrow \\Sigma - \\lambda_i v_i v_i^T$，再求下一个；\n"
                "3. 符号消歧：每个 $v_i$ 若**第一个分量**为负则整体取反；\n"
                "4. 方差占比 $r_i = \\lambda_i / \\text{tr}(\\Sigma)$（$\\text{tr}$ 是 $\\Sigma$ 对角线之和、"
                "即各列方差之和，用**通缩前**的原矩阵算）。\n\n"
                "**输出**（全部保留 6 位小数）：\n\n"
                "1. 一行 $k$ 个数：各方差占比 $r_1 \\dots r_k$（空格分隔）；\n"
                "2. $n$ 行：每个样本的降维坐标 $v_1^T(x-\\bar{x}) \\;\\dots\\; v_k^T(x-\\bar{x})$（空格分隔）。"
                "测试数据各列方差差距明显，幂迭代 200 步收敛裕度充足。\n"
            ),
            "statementEn": (
                "Implement PCA end to end: centering → population covariance → power iteration for the top $k$ components → projection; "
                "output variance ratios and reduced coordinates.\n\n"
                "**Input**: line 1 is `n d k` ($d \\le 3$, $k \\le d$); then $n$ lines of $d$ floats.\n\n"
                "**Algorithm** (follow exactly, to match the grader):\n\n"
                "1. center the columns (population covariance, divide by $n$);\n"
                "2. extract the **top $k$** eigenpairs of the covariance $\\Sigma$: component $i$ comes from power iteration — "
                "start vector all-ones, 200 steps, normalize each step, Rayleigh quotient for the eigenvalue; "
                "after obtaining $(\\lambda_i, v_i)$ deflate $\\Sigma \\leftarrow \\Sigma - \\lambda_i v_i v_i^T$ and continue;\n"
                "3. sign convention: negate any $v_i$ whose **first component** is negative;\n"
                "4. variance ratio $r_i = \\lambda_i / \\text{tr}(\\Sigma)$ ($\\text{tr}$ = sum of the diagonal of the **original, "
                "non-deflated** $\\Sigma$, i.e. the total column variance).\n\n"
                "**Output** (all with 6 decimal places):\n\n"
                "1. one line of $k$ values: the variance ratios $r_1 \\dots r_k$ (space-separated);\n"
                "2. $n$ lines: each sample's reduced coordinates $v_1^T(x-\\bar{x}) \\;\\dots\\; v_k^T(x-\\bar{x})$ (space-separated). "
                "Test data has well-separated column variances, so 200 power-iteration steps converge with a wide margin.\n"
            ),
            "hints": [
                "先做第 1 题：中心化与协方差；通缩矩阵 = Σ − λ·v·vᵀ（外积逐元素减）。",
                "每个成分都从全 1 向量重新开始迭代，不是接着上一个成分的向量。",
                "投影坐标 = Σ_j v_i[j]·(x[j] − mean[j])，注意用消歧后的 v。",
            ],
        },
        {
            "id": "k-means", "file": "kmeans.py", "difficulty": "medium",
            "title": "第 4 题：K-means 聚类",
            "titleEn": "Task 4: K-means Clustering",
            "tags": ["K-means", "聚类", "无监督学习"],
            "knowledge": [KNOW("lec26", "第 26 讲：聚类")],
            "cases": lambda: kmeans_cases(),
            "statement": (
                "从给定初始中心出发，交替「分配—更新」直到不动点，输出最终中心与各簇样本数"
                "（改编自官方第 26 讲的 K-means）。\n\n"
                "**输入**：第 1 行是 `n d k`（$k \\le 5$）；随后 $k$ 行是初始中心（每行 $d$ 个浮点数）；"
                "再 $n$ 行是数据点。\n\n"
                "**算法**：每轮先把每个点分配给**欧氏距离平方**最小的中心（距离相同取下标小的中心）；"
                "再把每个中心更新为该簇全部点的均值；某簇为空时该中心保持不变；"
                "当所有点的分配不再变化时停止（最多 100 轮）。**簇的编号继承自初始中心的下标**。\n\n"
                "**输出**（保留 6 位小数）：前 $k$ 行依次是簇 $0 \\dots k-1$ 的最终中心（每行 $d$ 个数，空格分隔）；"
                "最后一行是 $k$ 个整数：各簇的样本数（空格分隔）。\n"
            ),
            "statementEn": (
                "Starting from the given initial centroids, alternate assign-update steps until a fixed point; output the final centroids and cluster sizes "
                "(adapted from the K-means of Lecture 26).\n\n"
                "**Input**: line 1 is `n d k` ($k \\le 5$); then $k$ lines of initial centroids ($d$ floats each); "
                "then $n$ lines of data points.\n\n"
                "**Algorithm**: each round assigns every point to the centroid with the smallest **squared Euclidean distance** (ties go to the smaller index), "
                "then updates each centroid to the mean of its points; a centroid with no points stays unchanged; "
                "stop when no assignment changes (at most 100 rounds). **Cluster numbering inherits the index of the initial centroid**.\n\n"
                "**Output** (6 decimal places): the first $k$ lines are the final centroids of clusters $0 \\dots k-1$ ($d$ values per line, space-separated); "
                "the last line holds $k$ integers: the cluster sizes (space-separated).\n"
            ),
            "hints": [
                "分配比较 d² 距离：Σ(a−b)²，不用开方。",
                "均值 = 簇内点的逐维平均；空簇保留旧中心是边界情况。",
                "终止条件是「分配不变」而非「中心不变」，两者等价但按分配判更稳。",
            ],
        },
    ],
}


# ================================================================ 装配与落盘

SKELETON_HEAD = "# 作业 {hw} · 第 {idx} 题：{title}\n# 在这里写你的代码：从标准输入读数据，往标准输出写结果。\n# 判题环境是 Python 3.11 标准库（无 numpy/pandas）。\n\n"


def require_ref(hw, file):
    """参考解（出题材料）不进公开仓库：只在 .staging/data100-refs/<hw>/<file>，期望输出由 fill_outputs.ts 沙箱实跑回填。"""
    path = os.path.join(REFS, hw, file)
    if not os.path.isfile(path):
        raise SystemExit(f"参考解缺失：{path}（出题材料只放本机 .staging，不进公开仓库）")


def build_pack(spec):
    hw = spec["id"]
    problems = []
    for idx, p in enumerate(spec["problems"], 1):
        cases = p["cases"]()
        public = [{"input": c["input"], "output": "", "hidden": False}
                  for c in cases if not c["hidden"]]
        hidden = [{"input": "", "output": "", "hidden": True}
                  for c in cases if c["hidden"]]
        problems.append({
            "format": "hiana-problem@1",
            "id": p["id"],
            "title": p["title"],
            "titleEn": p["titleEn"],
            "kind": "function",
            "languages": ["python"],
            "difficulty": p["difficulty"],
            "license": LICENSE,
            "statement": p["statement"],
            "statementEn": p["statementEn"],
            "editable": [p["file"]],
            "focus": {"file": p["file"], "symbol": ""},
            "tests": {"kind": "io", "cases": public + hidden, "compare": "exact",
                      "checker": {"kind": "float", "epsilon": 1e-6}},
            "timeMs": 2000,
            "memoryMb": 256,
            "knowledge": p["knowledge"],
            "hints": p["hints"],
            "tags": p["tags"],
        })
        # 骨架（公开包）；参考解只在本机 .staging（本脚本只核对存在，不内嵌、不写出）
        w(os.path.join(PACKS, hw, "files", p["file"]),
          SKELETON_HEAD.format(hw=hw, idx=idx, title=p["title"]))
        require_ref(hw, p["file"])
        # 判题数据（完整用例；期望输出由 fill_outputs.ts 回填）
        all_cases = [{"input": c["input"], "output": "", "hidden": bool(c["hidden"])} for c in cases]
        w(os.path.join(JUDGE, f"data100__{hw}__{p['id']}.json"),
          json.dumps({"id": f"data100/{hw}/{p['id']}",
                      "tests": {"kind": "io", "cases": all_cases, "compare": "exact",
                                "checker": {"kind": "float", "epsilon": 1e-6}}},
                     ensure_ascii=False, indent=1))
    assignment = {
        "format": "hiana-assignment@1",
        "course": "data100",
        "id": hw,
        "title": spec["title"],
        "semester": SEMESTER,
        "language": "zh",
        "source": SOURCE,
        "license": LICENSE,
        "item": spec["item"],
        "repoDir": spec["repo"],
        "intro": spec["intro"],
        "problems": problems,
    }
    w(os.path.join(PACKS, hw, "assignment.json"), json.dumps(assignment, ensure_ascii=False, indent=1))
    print(f"[{hw}] {len(problems)} 题 → {os.path.join(PACKS, hw)}")


def main():
    for spec in (HW01, HW03, HW04, HW05):
        build_pack(spec)
    print("完成：hw01/hw03/hw04/hw05（hw02 SQL 见 gen_oj_sql.py）")


if __name__ == "__main__":
    main()

