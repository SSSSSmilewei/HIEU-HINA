#!/usr/bin/env python3
"""CS50x 作业包生成器：官方 pset → 站内 OJ 作业包（content/oj/assignments/cs50x/）。

数据来源（构建缓存 .staging/cs50x-en/，不进仓库；换学期可按 README 重新抓取）：
  raw2026/   哈佛 CS50x 2026 官方页面（cs50.harvard.edu/x/…）
  distros/   官方 pset 发行包（cdn.cs50.net/2026/x/psets/…）
  check50/   官方 check50 判题脚本（github.com/cs50/problems，分支 2026/x）
  dumps/     由官方 SQLite 库导出的 SQL 文本（songs、fiftyville 全量；movies 为确定性子集）

参考解在 .staging/cs50x-refs/（绝不进公开仓库；判题期望由它们在判题沙箱实跑得出）。
隐藏用例全文只写进 .local/judge-data/cs50x__<作业>__<题目>.json（判题服务的 JUDGE_DATA_DIR）。

判题通道（与 judge/src/judge.ts 的能力对应）：
  C 题：ctest —— 学员 .c 与只读 cs50.c/cs50.h 一起 gcc（兼容库见 scripts/courses/cs50x/support/）
  volume：otest —— 二进制 WAV 起始文件（base64 走 go-judge 文件缓存），逐字节比对输出
  w6 Python：io（stdin/stdout）；dna：otest（带命令行参数，自带测试脚本）
  w7 SQL：ok 的 sqlite 通道 —— sqlite_shell.py + SQL 文本库 + hmac 加锁的期望行
  fiftyville：otest —— 官方 check50 同款的 answers.txt 校验脚本（官方仓库本身公开该检查）

运行：python3 scripts/oj/cs50x.py            生成全部作业包与判题数据
      python3 scripts/oj/cs50x.py w1        只生成一个作业
"""

import hashlib
import hmac
import json
import os
import shutil
import sqlite3
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DISTROS = os.path.join(ROOT, ".staging/cs50x-en/distros")
DUMPS = os.path.join(ROOT, ".staging/cs50x-en/dumps")
REFS = os.path.join(ROOT, ".staging/cs50x-refs")
SUPPORT = os.path.join(ROOT, "scripts/courses/cs50x/support")
DEST = os.path.join(ROOT, "content/oj/assignments/cs50x")
JUDGE_DATA = os.path.join(ROOT, ".local/judge-data")
SQLITE_SHELL = os.path.join(ROOT, "content/oj/assignments/cs61a/lab11/files/sqlite_shell.py")

OK_KEY = "CS50x SQL 2026"
MANIFEST_PATH = os.path.join(ROOT, ".staging/cs50x-en/expect-manifest.json")

SRC_URL = "https://cs50.harvard.edu/x/psets/{}/"
LICENSE = (
    "题目、起始代码与数据 © Harvard CS50（CS50x 2026），CC BY-NC-SA 4.0；"
    "题面中文翻译与判题改造 海纳协会，同协议。仅供协会内部学习交流。"
)
CS50_LIB_NOTE = "站内附带只读的 cs50.h/cs50.c 为海纳协会按官方文档行为实现的兼容库（官方 libcs50 为 GPL-3.0，未直接收录）。"

# ---------------------------------------------------------------------------
# 工具
# ---------------------------------------------------------------------------


def lock(line):
    """ok 通道的期望行加密：hmac(md5, key=作业名, msg=期望行)。"""
    return hmac.new(OK_KEY.encode(), line.encode(), hashlib.md5).hexdigest()


def sql_rows(dump_path, query):
    """把 SQL 文本库装进内存库，跑参考查询，返回 sqlite_shell 风格的输出行（列用 | 连接）。"""
    con = sqlite3.connect(":memory:")
    con.executescript(open(dump_path, encoding="utf-8").read())
    stmt = "\n".join(l for l in query.split("\n") if not l.strip().startswith("--")).strip().rstrip(";")
    rows = con.execute(stmt).fetchall()
    lines = []
    for row in rows:
        cells = []
        for v in row:
            if v is None:
                cells.append("")
            elif isinstance(v, float):
                cells.append(repr(v))
            else:
                cells.append(str(v))
        lines.append("|".join(cells))
    con.close()
    return lines


def ok_test(name, dump_file, student_file, rows):
    """一个 SQL 查询的 ok 测试文件（期望行 hmac 加锁，公开仓库看不到答案）。"""
    hashes = "\n".join(lock(r) for r in rows)
    code = "sqlite> .read {dump}\nsqlite> .read {f}\n{hashes}\n# locked\n".format(dump=dump_file, f=student_file, hashes=hashes)
    return (
        "test = {\n"
        "  'name': '%s',\n"
        "  'points': 1,\n"
        "  'suites': [\n"
        "    {\n"
        "      'cases': [\n"
        "        {\n"
        "          'code': r\"\"\"\n"
        "%s"
        "          \"\"\",\n"
        "          'hidden': False,\n"
        "          'locked': True,\n"
        "          'multiline': False\n"
        "        }\n"
        "      ],\n"
        "      'ordered': False,\n"
        "      'scored': True,\n"
        "      'setup': '',\n"
        "      'teardown': '',\n"
        "      'type': 'sqlite'\n"
        "    }\n"
        "  ]\n"
        "}\n"
    ) % (name, code)


def build_dumps():
    """把官方 SQLite 库导出成 SQL 文本（songs、fiftyville 全量；movies 确定性子集）。"""
    os.makedirs(DUMPS, exist_ok=True)
    songs = os.path.join(DUMPS, "songs.sql")
    fifty = os.path.join(DUMPS, "fiftyville.sql")
    movies = os.path.join(DUMPS, "movies.sql")
    if not os.path.exists(songs):
        dump_db(os.path.join(DISTROS, "songs/songs.db"), songs, "CS50x 2026 习题集 7 Songs 的官方 songs.db 全量数据")
    if not os.path.exists(fifty):
        dump_db(os.path.join(DISTROS, "fiftyville/fiftyville.db"), fifty, "CS50x 2026 习题集 7 Fiftyville 的官方 fiftyville.db 全量数据")
    if not os.path.exists(movies):
        build_movies_subset(os.path.join(DISTROS, "movies/movies.db"), movies)
    return songs, fifty, movies


def dump_db(src, dst, note):
    con = sqlite3.connect(src)
    lines = ["-- %s（© Harvard CS50，CC BY-NC-SA 4.0；由官方 SQLite 数据库导出为 SQL 文本）" % note]
    for (sql,) in con.execute("SELECT sql FROM sqlite_master WHERE type='table' AND sql IS NOT NULL ORDER BY name"):
        lines.append(sql + ";")
    tables = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    for t in tables:
        cur = con.execute('SELECT * FROM "%s"' % t)
        while True:
            rows = cur.fetchmany(500)
            if not rows:
                break
            for row in rows:
                lines.append('INSERT INTO "%s" VALUES (%s);' % (t, sql_values(row)))
    with open(dst, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    con.close()
    print("  导出", os.path.basename(dst), os.path.getsize(dst), "字节")


def sql_values(row):
    out = []
    for v in row:
        if v is None:
            out.append("NULL")
        elif isinstance(v, int):
            out.append(str(v))
        elif isinstance(v, float):
            out.append(repr(v))
        else:
            out.append("'" + str(v).replace("'", "''") + "'")
    return ",".join(out)


def build_movies_subset(src, dst):
    """官方 movies.db 有 135MB（200 万人、48 万部电影），进不了仓库也判不动。
    取确定性子集：关键人物的全部电影 + 全部满分片 + 高分样本 + Harry Potter / Toy Story
    + 各年份按 id 抽样。带全量星系关系，保证关于具体人物的题目与官方数据一致。"""
    src_con = sqlite3.connect(src)
    dst_con = sqlite3.connect(":memory:")
    for (sql,) in src_con.execute("SELECT sql FROM sqlite_master WHERE type='table' AND sql IS NOT NULL ORDER BY name"):
        dst_con.execute(sql)

    movie_ids = set()
    for crit, lim in [("year = 2004", 120), ("year = 2008", 120), ("year = 2010", 120), ("year = 2012", 120), ("year >= 2018", 150)]:
        for (i,) in src_con.execute("SELECT id FROM movies WHERE %s ORDER BY id LIMIT %d" % (crit, lim)):
            movie_ids.add(i)
    for (i,) in src_con.execute("SELECT movie_id FROM ratings WHERE rating = 10.0"):
        movie_ids.add(i)
    for (i,) in src_con.execute("SELECT movie_id FROM ratings WHERE rating >= 9.0 ORDER BY rating DESC, movie_id LIMIT 60"):
        movie_ids.add(i)
    for (i,) in src_con.execute("SELECT id FROM movies WHERE title LIKE 'Harry Potter and the %%' OR title = 'Toy Story'"):
        movie_ids.add(i)

    person_ids = set()
    for name in ["Emma Stone", "Chadwick Boseman", "Bradley Cooper", "Jennifer Lawrence"]:
        for (i,) in src_con.execute("SELECT id FROM people WHERE name = ?", (name,)):
            person_ids.add(i)
    for (i,) in src_con.execute("SELECT id FROM people WHERE name = 'Kevin Bacon' AND birth = 1958"):
        person_ids.add(i)
    for pid in person_ids:
        for (mid,) in src_con.execute("SELECT movie_id FROM stars WHERE person_id = ?", (pid,)):
            movie_ids.add(mid)

    def insert_rows(table, key, ids):
        for i in ids:
            for row in src_con.execute("SELECT * FROM %s WHERE %s = ?" % (table, key), (i,)):
                dst_con.execute("INSERT INTO %s VALUES (%s)" % (table, ",".join("?" * len(row))), row)

    insert_rows("movies", "id", movie_ids)
    people_needed = set(person_ids)
    for t in ("stars", "directors"):
        for mid in movie_ids:
            for row in src_con.execute("SELECT * FROM %s WHERE movie_id = ?" % t, (mid,)):
                dst_con.execute("INSERT INTO %s VALUES (?, ?)" % t, row)
                people_needed.add(row[1])
    for mid in movie_ids:
        for row in src_con.execute("SELECT * FROM ratings WHERE movie_id = ?", (mid,)):
            dst_con.execute("INSERT INTO ratings VALUES (?, ?, ?)", row)
    insert_rows("people", "id", people_needed)
    dst_con.commit()

    lines = [
        "-- CS50x 2026 习题集 7 Movies 数据库：官方 movies.db 的确定性子集（海纳协会构建）。",
        "-- 官方数据 © Harvard CS50，CC BY-NC-SA 4.0。子集构成：关键人物（Emma Stone、",
        "-- Chadwick Boseman、Bradley Cooper、Jennifer Lawrence、Kevin Bacon（1958 年生））",
        "-- 的全部电影，全部评分为 10.0 的电影，评分最高的 60 部高分电影，Harry Potter 与",
        "-- Toy Story，以及 2004、2008、2010、2012、2018 及以后各年份按 id 顺序抽取的样本。",
    ]
    for t in ["movies", "people", "stars", "directors", "ratings"]:
        cur = dst_con.execute("SELECT * FROM %s" % t)
        while True:
            rows = cur.fetchmany(500)
            if not rows:
                break
            for row in rows:
                lines.append("INSERT INTO %s VALUES (%s);" % (t, sql_values(row)))
    with open(dst, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    src_con.close()
    print("  导出 movies.sql（子集）", os.path.getsize(dst), "字节")


def case(args=(), stdin="", hidden=False):
    """一条 ctest / io 用例。output 由判题沙箱实跑参考解后回填。"""
    return {"args": list(args), "input": stdin, "output": "", "hidden": hidden}


# ---------------------------------------------------------------------------
# 作业定义
# ---------------------------------------------------------------------------

C_CFLAGS = ["-O2", "-std=c17", "-I/w"]

def cs50_files():
    """只读的官方兼容库，随 C 作业一起进沙箱。"""
    return {
        "cs50.h": open(os.path.join(SUPPORT, "cs50.h"), encoding="utf-8").read(),
        "cs50.c": open(os.path.join(SUPPORT, "cs50.c"), encoding="utf-8").read(),
    }


NOTES = "/courses/cs50x/learn/notes-%s"
K = lambda week, label: {"label": label, "href": NOTES % week}


def c_problem(id_, title, title_en, statement, statement_en, hints, knowledge, editable, cases, test_files=(), exclude=(), cflags=None, source="", files=None, ref=None, kind="function", difficulty="easy", time_ms=None, focus_symbol="main", binary_files=None):
    tests = {
        "kind": "ctest",
        "testFiles": list(test_files),
        "exclude": list(exclude),
        "cflags": cflags or C_CFLAGS,
        "cases": cases,
        "compare": "exact",
    }
    p = {
        "id": id_,
        "title": title,
        "titleEn": title_en,
        "kind": kind,
        "languages": ["c"],
        "difficulty": difficulty,
        "statement": statement,
        "statementEn": statement_en,
        "editable": list(editable),
        "focus": {"file": editable[0], "symbol": focus_symbol},
        "tests": tests,
        "hints": hints,
        "knowledge": knowledge,
        "source": source,
    }
    p["timeMs"] = time_ms or 2000
    p["memoryMb"] = 256
    return {"problem": p, "files": files or {}, "ref": ref or {}, "binary_files": binary_files or {}}


MARIO_LESS_PYRAMID = "       #\n      ##\n     ###\n    ####\n   #####\n  ######\n #######\n########"
PYRAMID_SAMPLE = "  #\n ##\n###"

W1 = {
    "id": "w1",
    "title": "习题集 1：C",
    "item": "w1-pset",
    "repoDir": "pset/1",
    "problems": [
        c_problem(
            "mario-less",
            "Mario（简单版）",
            "Mario (Less Comfortable)",
            "在《超级马力欧兄弟》第 1-1 关接近结尾处，马力欧必须爬上一座**右对齐**的砖块金字塔。"
            "在 `mario-less/mario.c` 中实现一个程序，用井号（`#`）当砖块重现这个金字塔：\n\n```\n"
            + MARIO_LESS_PYRAMID + "\n```\n\n"
            "先提示用户输入一个介于 1 到 8（含）之间的 `int` 作为高度；如果输入不在这个范围、不是 `int`，"
            "就一次又一次地重新提示，直到输入合格为止。\n\n"
            "站内判题说明：\n\n- 程序没有命令行参数，从标准输入读高度。\n"
            "- 提示语必须是 `Height: `（用 `get_int(\"Height: \")` 与官方一致；`cs50.h` 已随作业附带，直接可用）。\n"
            "- 输出只包含提示和金字塔本身，每行末尾换行，不要多余空格。\n\n"
            "样例（输入 `8`）：\n\n```text\nHeight: 8\n" + MARIO_LESS_PYRAMID + "\n```\n\n"
            "官方原文：[Mario (Less)](" + SRC_URL.format("1/mario/less/") + ")。" + CS50_LIB_NOTE,
            "Toward the end of World 1-1 in Nintendo's Super Mario Bros., Mario must ascend a right-aligned pyramid of bricks. "
            "In `mario-less/mario.c`, implement a program that recreates that pyramid, using hashes (`#`) for bricks:\n\n```\n"
            + MARIO_LESS_PYRAMID + "\n```\n\n"
            "Prompt the user for an `int` between 1 and 8, inclusive, re-prompting as needed if the input is out of range or not an `int`.\n\n"
            "Notes on grading on this site:\n\n- The program takes no command-line arguments; the height is read from standard input.\n"
            "- The prompt must be `Height: ` (as with `get_int(\"Height: \")`; a compatible `cs50.h` ships with this assignment).\n"
            "- Output consists of the prompt and the pyramid only, one newline per row, no trailing spaces.\n\n"
            "Example (input `8`): as shown above.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/1/mario/less/",
            [
                "循环输入可以用 do-while：先执行一次提示，再判断 1 到 8 的条件，不满足就回到提示。",
                "第 i 行（从 1 数起）先打印 n - i 个空格，再打印 i 个 `#`，最后换行。",
                "两个内层循环分别管空格和井号；printf(\" \") 与 printf(\"#\") 各自一个循环，行末 printf(\"\\n\")。",
            ],
            [K("1", "第 1 讲：C")],
            ["mario-less/mario.c"],
            [
                case(stdin="1\n"),
                case(stdin="8\n"),
                case(stdin="4\n", hidden=True),
                case(stdin="2\n", hidden=True),
                case(stdin="-1\n5\n", hidden=True),
                case(stdin="foo\n3\n", hidden=True),
            ],
            test_files=["cs50.c"],
            source=SRC_URL.format("1/mario/less/"),
            files={"mario-less/mario.c": "#include <cs50.h>\n#include <stdio.h>\n\nint main(void)\n{\n\n}\n"},
            ref={"mario-less/mario.c": open(os.path.join(REFS, "w1/mario.c")).read()},
        ),
        c_problem(
            "mario-more",
            "Mario（进阶版）",
            "Mario (More Comfortable)",
            "在《超级马力欧兄弟》第 1-1 关的开头附近，马力欧必须跳过**相邻的两座**方块金字塔。"
            "在 `mario-more/mario.c` 中实现一个程序，用井号（`#`）当砖块重现这个金字塔：\n\n```\n"
            "   #  #\n  ##  ##\n ###  ###\n####  ####\n```\n\n"
            "先提示用户输入一个介于 1 到 8（含）之间的 `int` 作为高度，输入不合法就重新提示。\n\n"
            "站内判题说明：提示语必须是 `Height: `；第 i 行是 n - i 个空格、i 个 `#`、两个空格、再 i 个 `#`，行末换行。\n\n"
            "官方原文：[Mario (More)](" + SRC_URL.format("1/mario/more/") + ")。" + CS50_LIB_NOTE,
            "Near the beginning of World 1-1 in Nintendo's Super Mario Bros., Mario must hop over adjacent pyramids of blocks. "
            "In `mario-more/mario.c`, implement a program that recreates those pyramids using hashes (`#`), prompting the user "
            "for an `int` between 1 and 8, inclusive.\n\n"
            "Notes on grading: the prompt must be `Height: `; row i consists of n - i spaces, i `#`s, two spaces, and i more `#`s.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/1/mario/more/",
            [
                "结构同简单版，只是每行打印两组井号，中间隔两个空格。",
                "第 i 行：n - i 个空格 + i 个 # + \"  \" + i 个 #。",
                "仍然用 do-while 检查 1 到 8；printf(\"  \") 输出中间的两个空格。",
            ],
            [K("1", "第 1 讲：C")],
            ["mario-more/mario.c"],
            [
                case(stdin="4\n"),
                case(stdin="8\n"),
                case(stdin="1\n", hidden=True),
                case(stdin="2\n", hidden=True),
                case(stdin="0\n7\n", hidden=True),
            ],
            test_files=["cs50.c"],
            source=SRC_URL.format("1/mario/more/"),
            files={"mario-more/mario.c": "#include <cs50.h>\n#include <stdio.h>\n\nint main(void)\n{\n\n}\n"},
            ref={"mario-more/mario.c": open(os.path.join(REFS, "w1/mario-more.c")).read()},
        ),
        c_problem(
            "cash",
            "Cash",
            "Cash",
            "假设你在一家商店工作，一位顾客买了 0.50 美元的商品，付了 1.00 美元。找零时要尽量少用硬币。"
            "在 `cash.c` 中实现一个程序：先提示用户输入找零金额（**以美分为单位**的 `int`，比如 25 表示 0.25 美元），"
            "然后打印凑出这笔零钱所需的最少硬币数。\n\n```\nChange owed: 25\n1\n```\n\n"
            "如果输入是负数或不是 `int`，就一次又一次地重新提示。提示语必须是 `Change owed: `。\n\n"
            "样例：\n\n```text\nChange owed: 70\n4\n```\n\n"
            "官方原文：[Cash](" + SRC_URL.format("1/cash/") + ")。" + CS50_LIB_NOTE,
            "Suppose you work at a store and a customer pays for a $0.50 purchase with $1.00. Implement in `cash.c` a program that "
            "prompts the user for an `int` amount of change, in cents (e.g. 25 means $0.25), and prints the minimum number of coins "
            "needed to make that amount of change:\n\n```\nChange owed: 25\n1\n```\n\n"
            "Re-prompt the user, again and again as needed, if the input is negative or not an `int`. The prompt must be `Change owed: `.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/1/cash/",
            [
                "贪心算法：每次优先用面值最大的硬币（25 → 10 → 5 → 1）。",
                "每一步只要求「最多能给几枚这种硬币」：整数除法 cents / 25 直接给出 25 美分硬币的枚数。",
                "分别算出四种硬币的枚数再相加；输入循环用 do-while（cents < 0 时重新提示）。",
            ],
            [K("1", "第 1 讲：C")],
            ["cash.c"],
            [
                case(stdin="41\n"),
                case(stdin="25\n"),
                case(stdin="1\n", hidden=True),
                case(stdin="15\n", hidden=True),
                case(stdin="160\n", hidden=True),
                case(stdin="2300\n", hidden=True),
                case(stdin="-1\n42\n", hidden=True),
                case(stdin="foo\n70\n", hidden=True),
            ],
            test_files=["cs50.c"],
            source=SRC_URL.format("1/cash/"),
            files={"cash.c": "#include <cs50.h>\n#include <stdio.h>\n\nint main(void)\n{\n\n}\n"},
            ref={"cash.c": open(os.path.join(REFS, "w1/cash.c")).read()},
        ),
        c_problem(
            "credit",
            "Credit",
            "Credit",
            "信用卡通过 Luhn 算法校验：从右往左，把偶数位（从 0 数起的第 2、4、…位）乘 2 后把各位数字相加，"
            "再加上其余各位；总和的个位是 0 才算合法。在 `credit.c` 中实现一个程序，提示用户输入卡号（`long`），"
            "判断它是 AMEX（15 位，开头 34 或 37）、MASTERCARD（16 位，开头 51–55）、VISA（13 或 16 位，开头 4）"
            "还是 `INVALID`。\n\n提示语必须是 `Number: `。样例：\n\n```text\nNumber: 4003600000000014\nVISA\n```\n\n"
            "官方原文：[Credit](" + SRC_URL.format("1/credit/") + ")。" + CS50_LIB_NOTE,
            "Credit cards use Luhn's algorithm: starting from the right, double every other digit, sum the digits of those products, "
            "add the remaining digits; the total's last digit must be 0. Implement in `credit.c` a program that prompts the user for "
            "a card number (`long`) and prints whether it is AMEX (15 digits, starts 34 or 37), MASTERCARD (16 digits, starts 51–55), "
            "VISA (13 or 16 digits, starts 4), or `INVALID`.\n\nThe prompt must be `Number: `.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/1/credit/",
            [
                "用两个计数器从右往左拆位：当前是第几位？这一位是否要乘 2？",
                "乘 2 后可能得到两位数（例如 8 × 2 = 16），把十位和个位分别加进去（16 → 1 + 6）。",
                "先校验 Luhn，再看长度和开头两位：开头两位可以在拆位过程中不断把卡号除以 10 保留下来。",
            ],
            [K("1", "第 1 讲：C")],
            ["credit.c"],
            [
                case(stdin="378282246310005\n"),
                case(stdin="4111111111111111\n"),
                case(stdin="371449635398431\n", hidden=True),
                case(stdin="5555555555554444\n", hidden=True),
                case(stdin="5105105105105100\n", hidden=True),
                case(stdin="4012888888881881\n", hidden=True),
                case(stdin="4222222222222\n", hidden=True),
                case(stdin="1234567890\n", hidden=True),
                case(stdin="369421438430814\n", hidden=True),
                case(stdin="5673598276138003\n", hidden=True),
                case(stdin="4111111111111113\n", hidden=True),
                case(stdin="3400000000000620\n", hidden=True),
                case(stdin="430000000000000\n", hidden=True),
            ],
            test_files=["cs50.c"],
            source=SRC_URL.format("1/credit/"),
            files={"credit.c": "#include <cs50.h>\n#include <stdio.h>\n\nint main(void)\n{\n\n}\n"},
            ref={"credit.c": open(os.path.join(REFS, "w1/credit.c")).read()},
        ),
    ],
}

W2 = {
    "id": "w2",
    "title": "习题集 2：数组",
    "item": "w2-pset",
    "repoDir": "pset/2",
    "problems": [
        c_problem(
            "scrabble",
            "Scrabble",
            "Scrabble",
            "在 Scrabble 拼字游戏中，玩家拼出单词得分，得分是每个字母分值之和（A=1、B=3、C=3、D=2……见官方题面表格）。"
            "在 `scrabble.c` 中实现一个程序：依次提示两位玩家输入各自的单词，比较总分，"
            "打印 `Player 1 wins!`、`Player 2 wins!` 或 `Tie!`。\n\n"
            "提示语必须是 `Player 1: ` 和 `Player 2: `；非字母的字符（标点、空格）不计分，大小写同分。\n\n"
            "官方原文：[Scrabble](" + SRC_URL.format("2/scrabble/") + ")。" + CS50_LIB_NOTE,
            "In the game of Scrabble, players form words and score points: each letter is worth 1–10 points (A=1, B=3, C=3, D=2, …). "
            "Implement in `scrabble.c` a program that prompts the two players for words, computes each word's score, and prints "
            "`Player 1 wins!`, `Player 2 wins!`, or `Tie!`.\n\n"
            "The prompts must be `Player 1: ` and `Player 2: `; non-letter characters score nothing; case does not matter.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/2/scrabble/",
            [
                "把 26 个分值放进一个数组 POINTS[26]，字母的分数就是 POINTS[toupper(c) - 'A']。",
                "写一个 compute_score 函数：遍历字符串，只对 isalpha 的字符累加。",
                "最后 if/else if/else 比较两个分数，注意感叹号和换行。",
            ],
            [K("2", "第 2 讲：数组")],
            ["scrabble.c"],
            [
                case(stdin="pig\ndog\n"),
                case(stdin="Oh,\nhai!\n"),
                case(stdin="LETTERCASE\nlettercase\n", hidden=True),
                case(stdin="Question?\nQuestion!\n", hidden=True),
                case(stdin="drawing\nillustration\n", hidden=True),
                case(stdin="COMPUTER\nscience\n", hidden=True),
                case(stdin="Scrabble\nwiNNeR\n", hidden=True),
                case(stdin="figure?\nSkating!\n", hidden=True),
            ],
            test_files=["cs50.c"],
            source=SRC_URL.format("2/scrabble/"),
            files={"scrabble.c": "#include <ctype.h>\n#include <cs50.h>\n#include <stdio.h>\n#include <string.h>\n\nint main(void)\n{\n\n}\n"},
            ref={"scrabble.c": open(os.path.join(REFS, "w2/scrabble.c")).read()},
        ),
        c_problem(
            "readability",
            "Readability",
            "Readability",
            "Coleman-Liau 指数：`index = 0.0588 × L − 0.296 × S − 15.8`，其中 L 是每 100 个字母的平均字母数、"
            "S 是每 100 个单词的平均句子数。在 `readability.c` 中实现一个程序：提示用户输入一段文本，"
            "打印它的年级水平 `Grade X`（小于 1 打印 `Before Grade 1`；大于等于 16 打印 `Grade 16+`）。\n\n"
            "字母 = isalpha 的字符；单词 = 空格分隔，句子 = `.`、`!`、`?` 结尾。提示语必须是 `Text: `。\n\n"
            "样例：\n\n```text\nText: Congratulations! Today is your day. You're off to Great Places! You're off and away!\nGrade 3\n```\n\n"
            "官方原文：[Readability](" + SRC_URL.format("2/readability/") + ")。" + CS50_LIB_NOTE,
            "The Coleman-Liau index is `index = 0.0588 × L − 0.296 × S − 15.8`, where L is the average number of letters per 100 words "
            "and S the average number of sentences per 100 words. Implement in `readability.c` a program that prompts the user for "
            "text and prints its grade level as `Grade X` (below 1: `Before Grade 1`; 16 and above: `Grade 16+`).\n\n"
            "Letters are alphabetic characters, words are space-separated, sentences end with `.`, `!`, or `?`. The prompt must be `Text: `.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/2/readability/",
            [
                "三个计数函数分别统计字母、单词、句子；单词数可以按空格个数 + 1 估。",
                "L = letters / words × 100；S = sentences / words × 100，注意用浮点除法。",
                "index 用 round(…) 四舍五入（math.h），再按三段区间打印。",
            ],
            [K("2", "第 2 讲：数组")],
            ["readability.c"],
            [
                case(stdin="One fish. Two fish. Red fish. Blue fish.\n"),
                case(stdin="Harry Potter was a highly unusual boy in many ways. For one thing, he hated the summer holidays more than any other time of year. For another, he really wanted to do his homework, but was forced to do it in secret, in the dead of the night. And he also happened to be a wizard.\n"),
                case(stdin="In my younger and more vulnerable years my father gave me some advice that I've been turning over in my mind ever since.\n", hidden=True),
                case(stdin="There are more things in Heaven and Earth, Horatio, than are dreamt of in your philosophy.\n", hidden=True),
                case(stdin="Alice was beginning to get very tired of sitting by her sister on the bank, and of having nothing to do: once or twice she had peeped into the book her sister was reading, but it had no pictures or conversations in it, \"and what is the use of a book,\" thought Alice \"without pictures or conversation?\"\n", hidden=True),
                case(stdin="Congratulations! Today is your day. You're off to Great Places! You're off and away!\n", hidden=True),
                case(stdin="A large class of computational problems involve the determination of properties of graphs, digraphs, integers, arrays of integers, finite families of finite sets, boolean formulas and elements of other countable domains.\n", hidden=True),
            ],
            test_files=["cs50.c", "math_shim.c"],
            source=SRC_URL.format("2/readability/"),
            files={"readability.c": "#include <cs50.h>\n#include <ctype.h>\n#include <math.h>\n#include <stdio.h>\n#include <string.h>\n\nint main(void)\n{\n\n}\n"},
            ref={"readability.c": open(os.path.join(REFS, "w2/readability.c")).read()},
        ),
        c_problem(
            "caesar",
            "Caesar",
            "Caesar",
            "凯撒密码把明文中每个字母在字母表里往后移 k 位（Z 绕回 A）。在 `caesar.c` 中实现一个程序："
            "命令行第一个参数是**非负整数密钥**；不合法（缺少参数、不是数字）时打印 `Usage: ./caesar key` 并返回 1；"
            "合法时提示输入明文（`plaintext: `），打印 `ciphertext: ` 加密结果。非字母字符原样保留，大小写保持。\n\n"
            "样例：\n\n```text\n$ ./caesar 1\nplaintext: a\nciphertext: b\n```\n\n"
            "官方原文：[Caesar](" + SRC_URL.format("2/caesar/") + ")。" + CS50_LIB_NOTE,
            "Caesar's cipher shifts each letter in the plaintext k positions later in the alphabet, wrapping from Z back to A. "
            "Implement in `caesar.c` a program that takes a non-negative integer key as a command-line argument; "
            "if missing or non-numeric, print `Usage: ./caesar key` and return 1. Otherwise prompt for plaintext (`plaintext: `) "
            "and print `ciphertext: ` followed by the ciphertext, preserving case and non-letters.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/2/caesar/",
            [
                "先校验参数：argc == 2 且每个字符都是 isdigit，否则打印用法并 return 1。",
                "字母移位公式：c - 'a' + k) % 26 + 'a'（大写用 'A'）。",
                "密钥可能大于 26，取模后结果不变；提示语 plaintext: 后面打印 ciphertext: 时注意格式。",
            ],
            [K("2", "第 2 讲：数组")],
            ["caesar.c"],
            [
                case(args=["1"], stdin="a\n"),
                case(args=["12"], stdin="world, say hello!\n"),
                case(args=["23"], stdin="barfoo\n", hidden=True),
                case(args=["3"], stdin="BARFOO\n", hidden=True),
                case(args=["4"], stdin="BaRFoo\n", hidden=True),
                case(args=["65"], stdin="barfoo\n", hidden=True),
            ],
            test_files=["cs50.c"],
            source=SRC_URL.format("2/caesar/"),
            files={"caesar.c": "#include <cs50.h>\n#include <ctype.h>\n#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n\nint main(int argc, string argv[])\n{\n\n}\n"},
            ref={"caesar.c": open(os.path.join(REFS, "w2/caesar.c")).read()},
        ),
        c_problem(
            "substitution",
            "Substitution",
            "Substitution",
            "替换密码用一个 26 个字母的「密钥」决定每个字母映射到哪个字母。在 `substitution.c` 中实现一个程序："
            "命令行参数是 26 个字母的密钥；长度不是 26、含非字母或有重复时打印 `Key must contain 26 characters.` 并返回 1。"
            "合法时提示输入明文（`plaintext: `），打印 `ciphertext: ` 密文（大小写按明文保持，非字母原样）。\n\n"
            "样例：\n\n```text\n$ ./substitution YTNSHKVEFXRBAUQZCLWDMIPGJO\nplaintext: Hello, world!\nciphertext: Ehbbq, tphvj!\n```\n\n"
            "官方原文：[Substitution](" + SRC_URL.format("2/substitution/") + ")。" + CS50_LIB_NOTE,
            "A substitution cipher maps each letter to another letter given by a 26-letter key. Implement in `substitution.c` a program "
            "whose command-line argument is a 26-letter key; if the key is not 26 characters, contains non-letters, or repeats a letter, "
            "print `Key must contain 26 characters.` and return 1. Otherwise prompt for plaintext (`plaintext: `) and print "
            "`ciphertext: ` followed by the ciphertext, preserving case and non-letters.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/2/substitution/",
            [
                "校验三件事：长度 26、每个字符 isalpha、没有重复（两两比较 toupper 后的字母）。",
                "明文字母 c 映射到 key[c - 'a']（大写对应大写：转换 key 的大小写）。",
                "输出时保持其它字符不动；ciphertext: 后没有空格。",
            ],
            [K("2", "第 2 讲：数组")],
            ["substitution.c"],
            [
                case(args=["ZYXWVUTSRQPONMLKJIHGFEDCBA"], stdin="a\n"),
                case(args=["YUKFRNLBAVMWZTEOGXHCIPJSQD"], stdin="This is CS50\n"),
                case(args=["ZYXWVUTSRQPONMLKJIHGFEDCBA"], stdin="A\n", hidden=True),
                case(args=["NJQSUYBRXMOPFTHZVAWCGILKED"], stdin="ABC\n", hidden=True),
                case(args=["NJQSUYBRXMOPFTHZVAWCGILKED"], stdin="XyZ\n", hidden=True),
                case(args=["yukfrnlbavmwzteogxhcipjsqd"], stdin="This is CS50\n", hidden=True),
            ],
            test_files=["cs50.c"],
            source=SRC_URL.format("2/substitution/"),
            files={"substitution.c": "#include <cs50.h>\n#include <ctype.h>\n#include <stdio.h>\n#include <string.h>\n\nint main(int argc, string argv[])\n{\n\n}\n"},
            ref={"substitution.c": open(os.path.join(REFS, "w2/substitution.c")).read()},
        ),
    ],
}

W3 = {
    "id": "w3",
    "title": "习题集 3：算法",
    "item": "w3-pset",
    "repoDir": "pset/3",
    "problems": [
        c_problem(
            "plurality",
            "Plurality",
            "Plurality",
            "简单多数制选举：得票最多的候选人获胜（可能并列）。起始代码 `plurality.c` 已给出 `main`，"
            "你要实现两个函数：`vote(string name)`（投票有效返回 true 并计票）和 `print_winner(void)`"
            "（打印所有得票最多的候选人，每人一行）。候选人是命令行参数，投票数和选票从标准输入读入。\n\n"
            "样例：\n\n```text\n$ ./plurality Alice Bob\nNumber of voters: 3\nVote: Alice\nVote: Bob\nVote: Alice\nAlice\n```\n\n"
            "官方原文：[Plurality](" + SRC_URL.format("3/plurality/") + ")。" + CS50_LIB_NOTE,
            "A plurality election: the candidate(s) with the most votes win. The starter code `plurality.c` provides `main`; "
            "implement `vote(string name)` (return true and record the vote if valid) and `print_winner(void)` (print every "
            "candidate with the most votes, one per line). Candidates are command-line arguments; the voter count and ballots "
            "are read from standard input.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/3/plurality/",
            [
                "vote 里线性查找名字（strcmp），找到就把那一票加到 candidates[i].votes。",
                "print_winner 先扫一遍找最大票数，再扫一遍打印所有等于最大值的候选人。",
                "投票无效时 main 会打印 Invalid vote.，vote 返回 false 即可，不用自己打印。",
            ],
            [K("3", "第 3 讲：算法")],
            ["plurality.c"],
            [
                case(args=["Alice", "Bob"], stdin="3\nAlice\nBob\nAlice\n"),
                case(args=["Alice", "Bob", "Charlie"], stdin="5\nAlice\nBob\nCharlie\nAlice\nBob\n"),
                case(args=["Alice", "Bob"], stdin="2\nAlice\nDave\nBob\n", hidden=True),
                case(args=["Alice"], stdin="2\nAlice\nAlice\n", hidden=True),
            ],
            test_files=["cs50.c"],
            source=SRC_URL.format("3/plurality/"),
            files={"plurality.c": open(os.path.join(DISTROS, "plurality/plurality.c")).read()},
            ref={"plurality.c": open(os.path.join(REFS, "w3/plurality.c")).read()},
        ),
        c_problem(
            "runoff",
            "Runoff",
            "Runoff",
            "排序复选制选举：选民给候选人排名；没有过半赢家时淘汰得票最少的候选人重新计票。起始代码 `runoff.c` "
            "已给出 `main`，你要实现 `vote`、`tabulate`、`print_winner`、`find_min`、`is_tie`、`eliminate` 六个函数。"
            "候选人是命令行参数，选民数与排名从标准输入读入；程序最后打印获胜者。\n\n"
            "样例：\n\n```text\n$ ./runoff Alice Bob Charlie\nNumber of voters: 5\nRank 1: Alice\nRank 2: Bob\n...\nAlice\n```\n\n"
            "官方原文：[Runoff](" + SRC_URL.format("3/runoff/") + ")。" + CS50_LIB_NOTE,
            "A runoff election: voters rank candidates; if no candidate has a majority, the candidate(s) with the fewest votes "
            "are eliminated and the election is re-tabulated. The starter `runoff.c` provides `main`; implement `vote`, `tabulate`, "
            "`print_winner`, `find_min`, `is_tie`, and `eliminate`. Candidates are command-line arguments; the voter count and "
            "rankings come from standard input; the program ends by printing the winner.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/3/runoff/",
            [
                "vote：把候选人的下标记进 preferences[voter][rank]。",
                "tabulate：对每个选民，从排名第 1 开始找第一个还没被淘汰的候选人，把票计给他。",
                "print_winner 判断是否有人得票严格过半；find_min 找未淘汰者中的最小票数；is_tie 判断所有未淘汰者票数是否都等于最小值；eliminate 把等于最小票数的未淘汰者淘汰。",
            ],
            [K("3", "第 3 讲：算法")],
            ["runoff.c"],
            [
                case(args=["Alice", "Bob", "Charlie"], stdin="5\n" + "Alice\nBob\nCharlie\n" + "Bob\nCharlie\nAlice\n" + "Charlie\nAlice\nBob\n" + "Alice\nBob\nCharlie\n" + "Bob\nCharlie\nAlice\n"),
                case(args=["Alice", "Bob", "Charlie"], stdin="9\n" + "Alice\nBob\nCharlie\n" * 3 + "Bob\nCharlie\nAlice\n" * 3 + "Charlie\nAlice\nBob\n" * 3),
                case(args=["Alice", "Bob", "Charlie"], stdin="3\n" + "Alice\nBob\nCharlie\n" + "Bob\nCharlie\nAlice\n" + "Charlie\nAlice\nBob\n", hidden=True),
                case(args=["Alice", "Bob"], stdin="4\n" + "Alice\nBob\n" * 2 + "Bob\nAlice\n" * 2, hidden=True),
            ],
            test_files=["cs50.c"],
            source=SRC_URL.format("3/runoff/"),
            files={"runoff.c": open(os.path.join(DISTROS, "runoff/runoff.c")).read()},
            ref={"runoff.c": open(os.path.join(REFS, "w3/runoff.c")).read()},
            time_ms=4000,
        ),
    ],
}

VOLUME_CHECK_SH = """#!/bin/bash
# volume 判题脚本：编译学员的 volume.c，用三个缩放系数跑同一份 input.wav，
# 输出文件与参考解实跑得到的期望文件逐字节比对（cmp）。
set -e
gcc -O2 -std=c17 -I/w -o vol volume.c
./vol input.wav output.wav 0.5
cmp -s output.wav expected_half.wav
./vol input.wav output.wav 0.1
cmp -s output.wav expected_tenth.wav
./vol input.wav output.wav 2.0
cmp -s output.wav expected_double.wav
echo PASS
"""

DNA_CHECK_PY = """\"\"\"dna 判题脚本：用官方 20 组数据（databases/*.csv + sequences/*.txt）跑学员的 dna.py，
期望结果与官方 check50 相同（Bob、No match、Alice、Lavender……）。\"\"\"
import io
import contextlib
import runpy
import sys

CASES = [
    ("databases/small.csv", "sequences/1.txt", "Bob"),
    ("databases/small.csv", "sequences/2.txt", "No match"),
    ("databases/small.csv", "sequences/3.txt", "No match"),
    ("databases/small.csv", "sequences/4.txt", "Alice"),
    ("databases/large.csv", "sequences/5.txt", "Lavender"),
    ("databases/large.csv", "sequences/6.txt", "Luna"),
    ("databases/large.csv", "sequences/7.txt", "Ron"),
    ("databases/large.csv", "sequences/8.txt", "Ginny"),
    ("databases/large.csv", "sequences/9.txt", "Draco"),
    ("databases/large.csv", "sequences/10.txt", "Albus"),
    ("databases/large.csv", "sequences/11.txt", "Hermione"),
    ("databases/large.csv", "sequences/12.txt", "Lily"),
    ("databases/large.csv", "sequences/13.txt", "No match"),
    ("databases/large.csv", "sequences/14.txt", "Severus"),
    ("databases/large.csv", "sequences/15.txt", "Sirius"),
    ("databases/large.csv", "sequences/16.txt", "No match"),
    ("databases/large.csv", "sequences/17.txt", "Harry"),
    ("databases/large.csv", "sequences/18.txt", "No match"),
    ("databases/large.csv", "sequences/19.txt", "Fred"),
    ("databases/large.csv", "sequences/20.txt", "No match"),
]

failed = 0
for db, seq, want in CASES:
    sys.argv = ["dna.py", db, seq]
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            runpy.run_path("dna.py", run_name="__main__")
    except SystemExit:
        pass
    got = buf.getvalue().strip()
    if got != want:
        failed += 1
        print(f"FAIL {db} {seq}: got {got!r}, want {want!r}")

if failed:
    print(f"{failed} of {len(CASES)} cases failed")
    sys.exit(1)
print(f"PASS ({len(CASES)}/{len(CASES)})")
"""

FIFTYVILLE_CHECK_PY = """\"\"\"fiftyville 判题脚本：与官方 check50 同款校验（官方检查本身在其公开仓库中可查）。
答案以十六进制存放（与官方一致），避免在题面里直接剧透。\"\"\"
import re
import sys

try:
    answers = open("answers.txt", encoding="utf-8", errors="replace").read().lower()
    log = open("log.sql", encoding="utf-8", errors="replace").read().lower()
except OSError as e:
    print(f"missing file: {e}")
    sys.exit(1)

thief = bytes.fromhex("6272756365").decode("utf-8")
city = bytes.fromhex("6e657720796f726b").decode("utf-8")
accomplice = bytes.fromhex("726f62696e").decode("utf-8")

problems = []
for q in ["thief is", "escaped to", "accomplice is"]:
    if answers.count(q) > 1:
        problems.append(f"answers.txt 里 {q!r} 出现了不止一次")
if "select" not in log:
    problems.append("log.sql 里没有任何 SELECT 查询")
if not re.search(rf"thief\\s*is\\s*:?\\s*{thief}", answers):
    problems.append("窃贼不对")
if not re.search(rf"escaped\\s*to\\s*:?\\s*{city}", answers):
    problems.append("逃往的城市不对")
if not re.search(rf"accomplice\\s*is\\s*:?\\s*{accomplice}", answers):
    problems.append("同伙不对")

if problems:
    for p in problems:
        print(p)
    sys.exit(1)
print("PASS")
"""

SPELLER_TEST_C = """/**
 * speller 判题用的字典测试（站内自制，替代官方 speller.c 的计时输出）：
 * 装载命令行参数指定的词典，报告词数，检查一组「在/不在词典」的词，再卸载。
 * 学员要实现的正是 load / hash / size / check / unload 这组函数。
 */
#include <ctype.h>
#include <stdio.h>

#include "dictionary.h"

int main(int argc, char *argv[])
{
    if (argc != 2)
    {
        printf("Usage: ./test DICTIONARY\\n");
        return 1;
    }

    if (!load(argv[1]))
    {
        printf("load failed\\n");
        return 1;
    }
    printf("size: %u\\n", size());

    const char *in_dict[] = {"a", "zoo", "pneumonoultramicroscopicsilicovolcanoconiosis"};
    const char *not_in_dict[] = {"zzz", "hellozzz", "C"};
    for (int i = 0; i < 3; i++)
    {
        printf("check %s: %d\\n", in_dict[i], check(in_dict[i]));
    }
    for (int i = 0; i < 3; i++)
    {
        printf("check %s: %d\\n", not_in_dict[i], check(not_in_dict[i]));
    }
    // 大小写不敏感：CS50 与 cs50 应当都能查到
    printf("check CS50: %d\\n", check("CS50"));
    printf("check cs50: %d\\n", check("cs50"));

    if (!unload())
    {
        printf("unload failed\\n");
        return 1;
    }
    printf("unloaded\\n");
    return 0;
}
"""

W4 = {
    "id": "w4",
    "title": "习题集 4：内存",
    "item": "w4-pset",
    "repoDir": "pset/4",
    "problems": [
        c_problem(
            "volume",
            "Volume",
            "Volume",
            "WAV 文件 = 44 字节的头 + 一串 16 位（2 字节）采样值。在 `volume.c` 中实现一个程序："
            "命令行参数是输入文件、输出文件、缩放系数，把输入文件按系数调整音量后写进输出文件"
            "（头原样复制；每个采样值乘以系数，注意 16 位有符号整数）。\n\n"
            "样例：\n\n```text\n$ ./volume input.wav output.wav 2.0\n```\n\n"
            "站内判题：作业自带的 `input.wav` 是官方发行包的样例音频；提交后会在判题沙箱里用 0.5、0.1、2.0 三个系数"
            "分别运行你的程序，输出文件与参考解的输出逐字节比对。`expected_*.wav` 是参考输出，仅用于比对，不能修改。\n\n"
            "官方原文：[Volume](" + SRC_URL.format("4/volume/") + ")。",
            "A WAV file is a 44-byte header followed by a sequence of 16-bit (2-byte) samples. Implement in `volume.c` a program "
            "that takes an input file, an output file, and a scaling factor as command-line arguments, and writes a scaled copy of "
            "the input (header copied verbatim; each sample multiplied by the factor, as a signed 16-bit integer).\n\n"
            "Grading: `input.wav` is the sample audio from the official distro; your program is run with factors 0.5, 0.1, and 2.0, "
            "and each output file is compared byte-for-byte with the reference output (`expected_*.wav`, read-only).\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/4/volume/",
            [
                "头 44 字节：uint8_t header[44]，fread 一次读入、fwrite 一次写出。",
                "采样用 int16_t buffer，fread/fwrite 每次一个（或一批）样本。",
                "缩放 buffer *= factor; —— int16_t 会自动截断到 16 位。",
            ],
            [K("4", "第 4 讲：内存")],
            ["volume.c"],
            [case()],  # otest 不用 cases；占位随后会被替换
            source=SRC_URL.format("4/volume/"),
            files={"volume.c": open(os.path.join(DISTROS, "volume/volume.c")).read()},
            ref={"volume.c": open(os.path.join(REFS, "w4/volume.c")).read()},
        ),
        c_problem(
            "filter-less",
            "Filter（简单版）",
            "Filter (Less Comfortable)",
            "起始代码 `helpers.c` 里是四个图像处理函数的空壳。你要实现它们：`grayscale`（灰度）、`sepia`（棕褐色调）、"
            "`reflect`（水平镜像）、`blur`（模糊）。图像用 `bmp.h` 里的 `RGBTRIPLE image[height][width]` 表示。\n\n"
            "灰度：三个通道取平均（四舍五入）；sepia：按官方公式计算并夹在 255 以内；reflect：左右互换；"
            "blur：每个像素取周围 3×3 邻域（越界忽略）的平均值。\n\n"
            "站内判题：`testing.c` 是官方的测试程序（站内随作业附带），提交后会对四个函数各跑几组小图，"
            "逐字节比对输出的像素值。\n\n"
            "官方原文：[Filter (Less)](" + SRC_URL.format("4/filter/less/") + ")。",
            "The starter `helpers.c` contains empty stubs for four image filters: `grayscale`, `sepia`, `reflect`, and `blur`, "
            "operating on `RGBTRIPLE image[height][width]` (see `bmp.h`).\n\n"
            "Grayscale: average the three channels (rounded). Sepia: apply the official formula, capping at 255. Reflect: flip "
            "horizontally. Blur: average each pixel's (clipped) 3×3 neighborhood.\n\n"
            "Grading: `testing.c` is the official test harness (bundled read-only); several small images are run for each function "
            "and pixel outputs are compared exactly.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/4/filter/less/",
            [
                "灰度用 round((r + g + b) / 3.0)，注意 / 3 是整除，要写成 3.0。",
                "sepia 官方公式：red = .393r + .769g + .189b 等，结果用 fmin(255, …) 夹住，再 round。",
                "blur 一定要先把原图拷贝一份，用拷贝算平均，再写回；邻域越界就跳过。",
            ],
            [K("4", "第 4 讲：内存")],
            ["helpers.c"],
            [
                case(args=["0", "0"]),
                case(args=["1", "0"]),
                case(args=["2", "0"]),
                case(args=["3", "0"]),
                case(args=["0", "1"], hidden=True),
                case(args=["0", "2"], hidden=True),
                case(args=["0", "3"], hidden=True),
                case(args=["0", "4"], hidden=True),
                case(args=["1", "1"], hidden=True),
                case(args=["1", "2"], hidden=True),
                case(args=["2", "1"], hidden=True),
                case(args=["2", "2"], hidden=True),
                case(args=["3", "1"], hidden=True),
                case(args=["3", "2"], hidden=True),
            ],
            test_files=["testing.c", "cs50.c", "math_shim.c"],
            exclude=["filter.c"],
            cflags=["-O2", "-std=c17", "-I/w"],
            source=SRC_URL.format("4/filter/less/"),
            files={
                "helpers.c": open(os.path.join(DISTROS, "filter-less/helpers.c")).read(),
                "helpers.h": open(os.path.join(DISTROS, "filter-less/helpers.h")).read(),
                "bmp.h": open(os.path.join(DISTROS, "filter-less/bmp.h")).read(),
                "filter.c": open(os.path.join(DISTROS, "filter-less/filter.c")).read(),
                "testing.c": open(os.path.join(ROOT, ".staging/cs50x-en/check50/filter-testing.c")).read(),
            },
            ref={"helpers.c": open(os.path.join(REFS, "w4/helpers.c")).read()},
            focus_symbol="grayscale",
        ),
    ],
}

W5 = {
    "id": "w5",
    "title": "习题集 5：数据结构",
    "item": "w5-pset",
    "repoDir": "pset/5",
    "problems": [
        c_problem(
            "inheritance",
            "Inheritance",
            "Inheritance",
            "模拟血型遗传：每个人有两个等位基因（A、B、O 之一），最老的一代随机，之后每代人从**双亲各随机取一个**等位基因。"
            "起始代码 `inheritance.c` 已给出 `main` 和打印函数，你要实现 `create_family(int generations)`"
            "（递归建家族树，返回新的人）和 `free_family(person *p)`（递归释放整棵树）。\n\n"
            "站内调整：起始代码把随机种子固定为 1（官方版用当前时间），这样同一份代码输出固定、可以自动判题；"
            "递归逻辑与官方完全一致。程序没有输入，输出是打印出的家族树。\n\n"
            "官方原文：[Inheritance](" + SRC_URL.format("5/inheritance/") + ")。" + CS50_LIB_NOTE,
            "Simulate blood-type inheritance: each person has two alleles (one of A, B, O); the oldest generation is random, "
            "and each later person inherits one allele at random from each parent. The starter `inheritance.c` provides `main` "
            "and the printing helpers; implement `create_family(int generations)` (build the tree recursively) and "
            "`free_family(person *p)` (free the whole tree recursively).\n\n"
            "On-site adjustment: the starter seeds the random generator with 1 (the official uses the current time) so output is "
            "deterministic and auto-gradable; the recursive logic is identical. The program takes no input and prints the family tree.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/5/inheritance/",
            [
                "create_family(1) 是基本情况：malloc 一个人，双亲指针置 NULL，两个等位基因都用 random_allele()。",
                "generations > 1 时先递归建两个双亲，再从每位双亲的等位基因里 random() % 2 取一个。",
                "free_family 的基本情况是 p == NULL；先递归释放双亲，再 free(p)。",
            ],
            [K("5", "第 5 讲：数据结构")],
            ["inheritance.c"],
            [case()],
            test_files=["cs50.c"],
            source=SRC_URL.format("5/inheritance/"),
            files={"inheritance.c": open(os.path.join(DISTROS, "inheritance/inheritance.c")).read().replace("srandom(time(0));", "srandom(1);")},
            ref={"inheritance.c": open(os.path.join(REFS, "w5/inheritance.c")).read()},
            focus_symbol="create_family",
        ),
        c_problem(
            "speller",
            "Speller",
            "Speller",
            "拼写检查器：起始代码 `speller.c` 是官方的主程序（读入词典和文本、逐词报错），`dictionary.c` 里是空壳，"
            "你要用**哈希表**实现五个函数：`load`（把词典装进哈希表）、`hash`（把词映射到桶编号）、`size`（词典词数）、"
            "`check`（大小写不敏感地查词）、`unload`（全部释放）。\n\n"
            "站内判题：`test_dictionary.c` 是站内自制的测试程序（带 main），装载 `dictionaries/large`（官方 14 万词大词典）"
            "与 `dictionaries/small`，报告词数、查一组词、卸载，逐行比对输出。"
            "注意：站内用 gcc 编译，哈希表数组的大小要用 `#define N 26` 这类常量表达式（写 `const unsigned int N` 会让 gcc 报错，起始代码已改好）。\n\n"
            "官方原文：[Speller](" + SRC_URL.format("5/speller/") + ")。",
            "A spell-checker: the official starter `speller.c` is the main program; `dictionary.c` contains stubs for you to implement "
            "with a hash table: `load` (load the dictionary), `hash` (map a word to a bucket), `size` (word count), `check` "
            "(case-insensitive lookup), and `unload` (free everything).\n\n"
            "Grading: `test_dictionary.c` is an on-site harness (with its own main) that loads `dictionaries/large` (the official "
            "143k-word dictionary) and `dictionaries/small`, reports the size, looks up several words, unloads, and compares output line by line. "
            "Note: grading compiles with gcc, so the bucket count must be a constant expression (`#define N 26`, as in the starter) rather than a `const` variable.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/5/speller/",
            [
                "load 逐行 fscanf 词表，malloc 节点、strcpy 词，头插法放进 table[hash(word)]。",
                "hash 越简单越可靠：首字母（26 个桶）也行，更好的做法乘一个质数取模。",
                "check 一定把词转小写再比；unload 沿链表逐个 free，别丢 next。",
            ],
            [K("5", "第 5 讲：数据结构")],
            ["dictionary.c"],
            [
                case(args=["dictionaries/large"]),
                case(args=["dictionaries/small"], hidden=True),
            ],
            test_files=["test_dictionary.c"],
            exclude=["speller.c"],
            cflags=["-O2", "-std=gnu17", "-I/w"],
            source=SRC_URL.format("5/speller/"),
            files={
                "dictionary.c": open(os.path.join(DISTROS, "speller/dictionary.c")).read().replace(
                    "// TODO: Choose number of buckets in hash table\nconst unsigned int N = 26;",
                    "// TODO: Choose number of buckets in hash table\n// 站内判题用 gcc：文件级数组的大小必须是常量表达式，请用 #define（写 const 变量 gcc 会报错）\n#define N 26",
                ),
                "dictionary.h": open(os.path.join(DISTROS, "speller/dictionary.h")).read(),
                "speller.c": open(os.path.join(DISTROS, "speller/speller.c")).read(),
                "test_dictionary.c": SPELLER_TEST_C,
            },
            binary_files={
                "dictionaries/large": os.path.join(DISTROS, "speller/dictionaries/large"),
                "dictionaries/small": os.path.join(DISTROS, "speller/dictionaries/small"),
            },
            ref={"dictionary.c": open(os.path.join(REFS, "w5/dictionary.c")).read()},
            time_ms=4000,
            focus_symbol="load",
        ),
    ],
}


def py_case(stdin, hidden=False):
    return {"input": stdin, "output": "", "hidden": hidden}


def py_problem(id_, title, title_en, statement, statement_en, hints, knowledge, editable, cases, source, files, ref, difficulty="easy"):
    return {
        "problem": {
            "id": id_,
            "title": title,
            "titleEn": title_en,
            "kind": "function",
            "languages": ["python"],
            "difficulty": difficulty,
            "timeMs": 2000,
            "memoryMb": 256,
            "statement": statement,
            "statementEn": statement_en,
            "editable": list(editable),
            "focus": {"file": editable[0], "symbol": "main"},
            "tests": {"kind": "io", "cases": cases, "compare": "exact"},
            "hints": hints,
            "knowledge": knowledge,
            "source": source,
        },
        "files": files,
        "ref": ref,
    }


W6 = {
    "id": "w6",
    "title": "习题集 6：Python",
    "item": "w6-pset",
    "repoDir": "pset/6",
    "problems": [
        py_problem(
            "mario-more",
            "Mario（Python 版）",
            "Mario (Sentimental)",
            "把[习题集 1 的进阶版 Mario](/courses/cs50x/learn/pset-1-mario-more) 用 Python 重写：提示输入 1 到 8 之间的高度，"
            "打印两座相邻的金字塔（每行：空格 + `#` + 两个空格 + `#`）。提示语必须是 `Height: `。\n\n"
            "站内附带只读的 `cs50.py`（`from cs50 import get_int` 可用，行为与官方库一致），也欢迎直接用 `input()`。\n\n"
            "官方原文：[Sentimental Mario (More)](" + SRC_URL.format("6/mario/more/") + ")。",
            "Re-implement the more-comfortable Mario pyramid from Problem Set 1 in Python: prompt for a height from 1 to 8 and print "
            "two adjacent pyramids (spaces, `#`s, two spaces, `#`s). The prompt must be `Height: `.\n\n"
            "A read-only `cs50.py` ships with this assignment (`from cs50 import get_int` works exactly like the official library); "
            "using plain `input()` is equally fine.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/6/mario/more/",
            [
                "循环输入：while True 里 get_int，1 <= n <= 8 就 break。",
                "第 i 行：\" \" * (n - i) + \"#\" * i + \"  \" + \"#\" * i。",
                "打印用 print()，每行末尾自动换行。",
            ],
            [K("6", "第 6 讲：Python")],
            ["mario.py"],
            [
                py_case("4\n"),
                py_case("8\n"),
                py_case("1\n", True),
                py_case("2\n", True),
                py_case("0\n7\n", True),
            ],
            SRC_URL.format("6/mario/more/"),
            {"mario.py": "# TODO\n"},
            {"mario.py": open(os.path.join(REFS, "w6/mario.py")).read()},
        ),
        py_problem(
            "cash",
            "Cash（Python 版）",
            "Cash (Sentimental)",
            "把[习题集 1 的 Cash](/courses/cs50x/learn/pset-1-cash) 用 Python 重写。注意 Python 版输入的是**美元**"
            "（例如 0.50，不是 50 美分）：提示用户输入一个非负浮点数，把它换算成美分后用贪心算法算最少硬币数。"
            "提示语必须是 `Change owed: `。\n\n"
            "样例：\n\n```text\nChange owed: 0.41\n4\n```\n\n"
            "官方原文：[Sentimental Cash](" + SRC_URL.format("6/cash/") + ")。",
            "Re-implement Problem Set 1's Cash in Python. Note the Python version takes **dollars** (e.g. 0.50, not 50 cents): "
            "prompt for a non-negative float, convert to cents, and compute the minimum number of coins greedily. "
            "The prompt must be `Change owed: `.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/6/cash/",
            [
                "用 get_float 循环，cents = round(change * 100)，负数就重新提示。",
                "// 是整除：quarters = cents // 25，再从 cents 里减掉。",
                "最后把四种硬币数相加打印。",
            ],
            [K("6", "第 6 讲：Python")],
            ["cash.py"],
            [
                py_case("0.41\n"),
                py_case("0.50\n"),
                py_case("0.01\n", True),
                py_case("0.15\n", True),
                py_case("1.6\n", True),
                py_case("23\n", True),
                py_case("-1\n0.25\n", True),
            ],
            SRC_URL.format("6/cash/"),
            {"cash.py": "# TODO\n"},
            {"cash.py": open(os.path.join(REFS, "w6/cash.py")).read()},
        ),
        py_problem(
            "readability",
            "Readability（Python 版）",
            "Readability (Sentimental)",
            "把[习题集 2 的 Readability](/courses/cs50x/learn/pset-2-readability) 用 Python 重写：提示输入一段文本，"
            "按 Coleman-Liau 公式打印年级（`Grade X` / `Before Grade 1` / `Grade 16+`）。提示语必须是 `Text: `。\n\n"
            "官方原文：[Sentimental Readability](" + SRC_URL.format("6/readability/") + ")。",
            "Re-implement Problem Set 2's Readability in Python: prompt for text and print the Coleman-Liau grade "
            "(`Grade X` / `Before Grade 1` / `Grade 16+`). The prompt must be `Text: `.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/6/readability/",
            [
                "Python 的 str 自带工具：c.isalpha()、text.split()、c in \".!?\"。",
                "L 和 S 用浮点除法（Python 3 的 / 就是），index = round(0.0588 * L - 0.296 * S - 15.8)。",
                "round 是银行家舍入，官方 Python 版同样如此，不用担心。",
            ],
            [K("6", "第 6 讲：Python")],
            ["readability.py"],
            [
                py_case("One fish. Two fish. Red fish. Blue fish.\n"),
                py_case("Harry Potter was a highly unusual boy in many ways. For one thing, he hated the summer holidays more than any other time of year. For another, he really wanted to do his homework, but was forced to do it in secret, in the dead of the night. And he also happened to be a a wizard.\n"),
                py_case("In my younger and more vulnerable years my father gave me some advice that I've been turning over in my mind ever since.\n", True),
                py_case("Congratulations! Today is your day. You're off to Great Places! You're off and away!\n", True),
                py_case("Would you like them here or there? I would not like them here or there. I would not like them anywhere.\n", True),
            ],
            SRC_URL.format("6/readability/"),
            {"readability.py": "# TODO\n"},
            {"readability.py": open(os.path.join(REFS, "w6/readability.py")).read()},
        ),
    ],
    "extra_problems": [
        {
            "id": "dna",
            "title": "DNA",
            "titleEn": "DNA",
            "timeMs": 20000,
            "memoryMb": 256,
            "kind": "function",
            "languages": ["python"],
            "difficulty": "medium",
            "statement": "DNA 指纹识别：给定一个 STR 序列文件和一个「姓名 → 各 STR 最长连续重复次数」的 CSV 数据库，"
            "找出序列属于谁。在 `dna.py` 中实现：命令行参数是数据库和序列两个文件；先算出序列里每个 STR 的最长连续重复数，"
            "再和数据库里每一行比对；找到就打印姓名，找不到打印 `No match`。\n\n"
            "起始代码 `dna.py` 已带 `longest_match` 函数和 `main` 的空壳；序列文件（`sequences/1.txt` 到 `20.txt`）"
            "和数据库（`databases/small.csv`、`large.csv`）都是官方数据。\n\n"
            "站内判题：`__dna_check.py` 是站内的测试脚本，会用全部 20 组官方数据运行你的程序并核对结果。\n\n"
            "官方原文：[DNA](" + SRC_URL.format("6/dna/") + ")。",
            "statementEn": "DNA profiling: given a DNA sequence file and a CSV database of (name → longest run of each STR), identify to whom the "
            "sequence belongs. Implement `dna.py`: the command-line arguments are the database and the sequence; compute the longest "
            "run of each STR in the sequence, compare with each database row, print the name on a match or `No match`.\n\n"
            "The starter `dna.py` includes `longest_match` and an empty `main`; the sequence files (`sequences/1.txt`–`20.txt`) and "
            "databases (`databases/small.csv`, `large.csv`) are the official data.\n\n"
            "Grading: `__dna_check.py` runs your program on all 20 official cases and checks the results.\n\n"
            "Official spec: https://cs50.harvard.edu/x/psets/6/dna/",
            "hints": [
                "sys.argv 检查长度是否为 3；csv.DictReader 读数据库，open().read() 读序列。",
                "数据库每行：把每个 STR 的 int(row[s]) 和 longest_match 的结果全部对上才算匹配。",
                "注意 first row 的键：dict(row) 的键就是 STR 名（还有一个 name）。",
            ],
            "knowledge": [K("6", "第 6 讲：Python")],
            "editable": ["dna.py"],
            "focus": {"file": "dna.py", "symbol": "main"},
            "tests": {
                "kind": "otest",
                "command": ["python3", "__dna_check.py"],
                "output": "PASS (20/20)",
            },
            "source": SRC_URL.format("6/dna/"),
            "files": dict(
                {"dna.py": open(os.path.join(DISTROS, "dna/dna.py")).read(), "__dna_check.py": DNA_CHECK_PY},
                **{
                    rel: open(os.path.join(DISTROS, "dna", rel), encoding="utf-8").read()
                    for rel in ["databases/small.csv", "databases/large.csv"] + ["sequences/%d.txt" % i for i in range(1, 21)]
                },
            ),
            "ref": {"dna.py": open(os.path.join(REFS, "w6/dna.py")).read()},
        },
    ],
}

W7_INTRO = (
    "CS50x 的 SQL 作业。每道题写 SQL 查询，**站内直接判题**：打开作业台编辑对应的 `N.sql` 文件，"
    "提交后在判题沙箱里对官方数据执行你的查询、逐行核对结果（期望结果已加密，看不到答案）。\n\n"
    "- `sqlite_shell.py` 是判题用的 SQLite 命令行模拟器（只读）；`songs.sql`、`movies.sql`、`fiftyville.sql` "
    "是从官方数据库导出的数据文本。\n"
    "- **movies 数据库为官方数据的确定性子集**（官方全库 135MB，站内保留约 900 部电影与全量关键人物，"
    "见 `movies.sql` 头部注释），各题答案以站内数据为准。\n"
    "- 查询要以分号结尾；想自己探索数据，可以在查询文件里先写探索性 SELECT 用「运行」查看结果，最后把答案查询留在文件里再「提交」。\n\n"
    "官方原文：[习题集 7](" + SRC_URL.format("7/") + ")。"
)

W7_INTRO_EN = (
    "CS50x's SQL problem set. Write SQL queries and let the site grade them: edit the matching `N.sql` file, submit, and your "
    "query runs against the official data in the judging sandbox, compared row by row with locked expected results.\n\n"
    "- `sqlite_shell.py` is the SQLite shell used for grading (read-only); `songs.sql`, `movies.sql`, and `fiftyville.sql` are "
    "text exports of the official databases.\n"
    "- **The movies database is a deterministic subset of the official data** (the full database is 135MB; this site keeps "
    "about 900 movies with complete filmographies for key people — see the header of `movies.sql`); answers are defined by the "
    "on-site data.\n"
    "- End each query with a semicolon; to explore, put exploratory SELECTs in the file and use Run, then leave the answer query "
    "before Submitting.\n\n"
    "Official spec: https://cs50.harvard.edu/x/psets/7/"
)

SONGS_QUESTIONS_ZH = [
    "列出数据库中所有歌曲的名称。",
    "按速度（tempo）从低到高列出所有歌曲的名称。",
    "按时长从长到短列出最长的 5 首歌曲的名称。",
    "列出可舞性（danceability）、能量（energy）和愉悦度（valence）都大于 0.75 的歌曲的名称。",
    "返回所有歌曲的平均能量。",
    "列出 Post Malone 演唱的歌曲的名称（不要假设他的 artist_id）。",
    "返回 Drake 演唱的歌曲的平均能量（不要假设他的 artist_id）。",
    "列出有其他艺术家参与（歌名中含 “feat.”）的歌曲的名称。",
]

SONGS_QUESTIONS_EN = [
    "List the names of all songs in the database.",
    "List the names of all songs in increasing order of tempo.",
    "List the names of the top 5 longest songs in decreasing order of duration.",
    "List the names of songs with danceability, energy, and valence greater than 0.75.",
    "Return the average energy of all songs.",
    "List the names of songs performed by Post Malone (assume nothing about his artist_id).",
    "Return the average energy of songs performed by Drake (assume nothing about his artist_id).",
    "List the names of songs that feature other artists (the name contains \"feat.\").",
]

MOVIES_QUESTIONS_ZH = [
    "列出 2008 年上映的所有电影的标题。",
    "求出 Emma Stone 的出生年份。",
    "按字母顺序列出上映日期在 2018 年或之后的所有电影的标题。",
    "求出 IMDb 评分为 10.0 的电影数量。",
    "按时间顺序列出所有 Harry Potter 电影的标题和上映年份。",
    "求出 2012 年上映的所有电影的平均评分。",
    "列出 2010 年上映的所有电影及其评分，按评分降序排列；评分相同的按标题字母顺序排列。",
    "列出所有主演 Toy Story 的人的姓名。",
    "列出所有主演过 2004 年上映的电影的人的 ID 和姓名，按出生年份排序。",
    "列出所有执导过评分至少为 9.0 的电影的人的姓名。",
    "列出 Chadwick Boseman 主演的评分最高的五部电影的标题，从评分最高的开始。",
    "列出 Bradley Cooper 和 Jennifer Lawrence 同时主演的所有电影的标题。",
    "列出所有与 1958 年出生的 Kevin Bacon 共同主演过同一部电影的人的姓名。",
]

MOVIES_QUESTIONS_EN = [
    "List the titles of all movies released in 2008.",
    "Determine the birth year of Emma Stone.",
    "List the titles of all movies released in 2018 or later, in alphabetical order.",
    "Determine the number of movies with an IMDb rating of 10.0.",
    "List the titles and years of all Harry Potter movies, in chronological order.",
    "Determine the average rating of all movies released in 2012.",
    "List the titles and ratings of all movies released in 2010 in descending order by rating, with ties broken alphabetically by title.",
    "List the names of all people who starred in Toy Story.",
    "List the names and IDs of all people who starred in a movie released in 2004, ordered by birth year.",
    "List the names of all people who directed a movie rated at least 9.0.",
    "List the titles of the five highest-rated movies that Chadwick Boseman starred in, starting with the highest rated.",
    "List the titles of all movies in which both Bradley Cooper and Jennifer Lawrence starred.",
    "List the names of all people who starred in a movie with Kevin Bacon, born in 1958 (Kevin Bacon himself excluded).",
]

FIFTYVILLE_STATEMENT_ZH = (
    "CS50 小鸭被偷了！盗窃案**发生在 2025 年 7 月 28 日**、**地点在 Humphrey Street**。"
    "你的目标是凭 `fiftyville.sql`（官方 fiftyville.db 的完整导出）里的数据查出：**窃贼是谁**、**逃到了哪座城市**、"
    "**帮他逃走的同伙是谁**。\n\n"
    "- 把你的侦查过程写进 `log.sql`：每条查询上面用 `--` 注释说明你为什么查它（判题会检查其中确有 SELECT 查询）。\n"
    "- 把结论填进 `answers.txt`（模板三行已给：`The THIEF is:`、`The city the thief ESCAPED TO:`、`The ACCOMPLICE is:`，"
    "在冒号后面填答案，别改动已有文字）。\n"
    "- 站内可以用「运行」执行 `log.sql` 里的探索查询（结果会显示出来）；提交时校验 answers.txt 与 log.sql。\n\n"
    "官方原文：[Fiftyville](" + SRC_URL.format("7/fiftyville/") + ")。"
)

FIFTYVILLE_STATEMENT_EN = (
    "The CS50 duck has been stolen! The theft **took place on July 28, 2025** on **Humphrey Street**. Using only the data in "
    "`fiftyville.sql` (the full export of the official fiftyville.db), determine **who stole the duck**, **which city the thief "
    "escaped to**, and **who the accomplice was**.\n\n"
    "- Record your detective work in `log.sql`: above each query, a `--` comment explaining why you ran it (grading checks that "
    "SELECT queries are present).\n"
    "- Put your conclusions in `answers.txt` (the three-line template is given; fill in after each colon and change nothing else).\n"
    "- Use Run to execute exploratory queries in `log.sql`; Submit checks answers.txt and log.sql.\n\n"
    "Official spec: https://cs50.harvard.edu/x/psets/7/fiftyville/"
)

# ---------------------------------------------------------------------------
# 生成
# ---------------------------------------------------------------------------


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def manifest_entry(assignment_id, entry):
    """给期望填充脚本（.staging/cs50x-en/fill_expect.mts）用的用例清单。"""
    p = entry["problem"]
    t = p["tests"]
    cases = []
    if t["kind"] == "ctest":
        for c in t["cases"]:
            cases.append({"args": c["args"], "stdin": c["input"], "hidden": c["hidden"]})
    elif t["kind"] == "io":
        for c in t["cases"]:
            cases.append({"stdin": c["input"], "hidden": c["hidden"]})
    return {
        "assignment": assignment_id,
        "problem": p["id"],
        "kind": t["kind"],
        "editable": p["editable"],
        "testFiles": t.get("testFiles", []),
        "exclude": t.get("exclude", []),
        "cflags": t.get("cflags", []),
        "cases": cases,
        "ref": dict(entry.get("ref") or {}),
    }


def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(content, bytes):
        with open(path, "wb") as f:
            f.write(content)
    else:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)


def emit_assignment(assignment, manifest):
    aid = assignment["id"]
    base = os.path.join(DEST, aid)
    files_dir = os.path.join(base, "files")
    if os.path.isdir(base):
        shutil.rmtree(base)
    os.makedirs(files_dir, exist_ok=True)

    problems_json = []
    entries = list(assignment["problems"]) + list(assignment.get("extra_problems", []))

    for raw in entries:
        if "problem" in raw:
            entry = raw
        else:
            entry = {
                "problem": {k: v for k, v in raw.items() if k not in ("files", "ref")},
                "files": raw.get("files") or {},
                "ref": raw.get("ref") or {},
            }
        p = dict(entry["problem"])
        pid = p["id"]
        all_files = dict(entry.get("files") or {})
        for rel, path in (entry.get("binary_files") or {}).items():
            with open(path, "rb") as f:
                all_files[rel] = f.read()
        t = p["tests"]

        if aid == "w6":
            # Python 作业带只读的 cs50 兼容库
            all_files["cs50.py"] = open(os.path.join(SUPPORT, "cs50.py"), encoding="utf-8").read()

        if t["kind"] == "ctest" and any(f in ("cs50.c", "cs50.h") for f in t.get("testFiles", [])):
            all_files.update(cs50_files())
        if t["kind"] == "ctest" and "math_shim.c" in t.get("testFiles", []):
            all_files["math_shim.c"] = open(os.path.join(SUPPORT, "math_shim.c"), encoding="utf-8").read()

        if pid == "volume":
            # otest：命令与检查脚本不含答案，公开即可；期望文件由参考解实跑后回填
            all_files["input.wav"] = open(os.path.join(DISTROS, "volume/input.wav"), "rb").read()
            all_files["__check.sh"] = VOLUME_CHECK_SH
            p["tests"] = {"kind": "otest", "command": ["/bin/bash", "__check.sh"], "output": "PASS"}
            manifest["cs50x/w4/volume"] = {
                "assignment": "w4",
                "problem": "volume",
                "kind": "volume",
                "cases": [{"factor": f} for f in ["0.5", "0.1", "2.0"]],
                "ref": {"volume.c": open(os.path.join(REFS, "w4/volume.c")).read()},
            }
        elif t["kind"] == "ctest" and t.get("cases") and t["cases"][0].get("args") == ["dictionaries/large"]:
            pass  # speller：正常 ctest
        if pid == "speller":
            for rel, path in (entry.get("binary_files") or {}).items():
                all_files[rel] = open(path, "rb").read()

        problems_json.append(p)
        if p["tests"]["kind"] in ("ctest", "io") and pid != "volume":
            manifest["cs50x/%s/%s" % (aid, pid)] = manifest_entry(aid, entry)

        for rel, content in all_files.items():
            write_file(os.path.join(files_dir, rel), content)

    doc = {
        "format": "hiana-assignment@1",
        "course": "cs50x",
        "id": aid,
        "title": assignment["title"],
        "semester": "fa25",
        "language": "zh",
        "source": SRC_URL.format(assignment["id"].replace("w", "") + "/"),
        "license": LICENSE,
        "item": assignment["item"],
        "repoDir": assignment["repoDir"],
        "intro": assignment.get("intro", ""),
        "problems": problems_json,
    }
    write_json(os.path.join(base, "assignment.json"), doc)
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    print("%s: %d 题" % (aid, len(problems_json)))


SONGS_KEY_HINT_ZH = [
    "只查一列：SELECT name FROM songs；ORDER BY tempo 升序。",
    "LIMIT 5 配 ORDER BY duration_ms DESC。",
    "先过滤三列都 > 0.75（AND 连接），AVG(energy) 用聚合函数。",
    "别假设 artist_id：用子查询 SELECT id FROM artists WHERE name = 'Post Malone'。",
    "歌名含 “feat.” 用 LIKE '%feat.%'（百分号是任意字符串通配符）。",
]

SONGS_KEY_HINT_EN = [
    "One column: SELECT name FROM songs; ORDER BY tempo ASC.",
    "LIMIT 5 with ORDER BY duration_ms DESC.",
    "Filter with AND on the three columns; AVG(energy) is an aggregate.",
    "Assume nothing about artist_id: use a subquery on the artists table.",
    "Names containing \"feat.\" match with LIKE '%feat.%'.",
]

MOVIES_KEY_HINT_ZH = [
    "每题只输出题目要求的列；不要对 id 做任何假设。",
    "JOIN stars/people/movies 的公共键：stars.movie_id = movies.id、stars.person_id = people.id。",
    "去重用 DISTINCT；排序用 ORDER BY；平均值/计数用 AVG / COUNT。",
    "同一部电影的多个条件可以两次 JOIN stars 表（用不同的别名），或用 INTERSECT。",
    "与某人共同出演：把 stars 表自连接（两个人都连同一部 movie_id），排除本人。",
]

MOVIES_KEY_HINT_EN = [
    "Return only the columns the question asks for; assume nothing about ids.",
    "Joins go through stars/directors: movie_id and person_id.",
    "Use DISTINCT, ORDER BY, AVG, and COUNT where asked.",
    "Two conditions on the same movie: join stars twice with aliases, or INTERSECT two subqueries.",
    "Co-stars: self-join stars on the same movie_id, excluding the person themself.",
]


def sql_questions_block(qs_zh, qs_en, folder, count):
    zh = "\n".join("%d. 在 `%s/%d.sql` 中，编写一条 SQL 查询：%s" % (i + 1, folder, i + 1, q) for i, q in enumerate(qs_zh[:count]))
    en = "\n".join("%d. In `%s/%d.sql`, write a SQL query that %s" % (i + 1, folder, i + 1, q) for i, q in enumerate(qs_en[:count]))
    return zh, en


def emit_w7(dumps):  # 返回 w7 的额外 manifest 条目（sql 锁定任务）
    songs_dump, fifty_dump, movies_dump = dumps
    aid = "w7"
    base = os.path.join(DEST, aid)
    files_dir = os.path.join(base, "files")
    if os.path.isdir(base):
        shutil.rmtree(base)
    os.makedirs(os.path.join(files_dir, "tests"), exist_ok=True)

    # 判题基础设施
    shutil.copyfile(SQLITE_SHELL, os.path.join(files_dir, "sqlite_shell.py"))
    for dump, name in [(songs_dump, "songs.sql"), (movies_dump, "movies.sql"), (fifty_dump, "fiftyville.sql")]:
        shutil.copyfile(dump, os.path.join(files_dir, name))
    write_json(os.path.join(files_dir, "cs50x.ok"), {"name": OK_KEY, "src": ["songs/1.sql"]})

    def stub_sql(folder, i):
        return "-- 在这里写你的 SQL 查询（本行注释可以保留或替换）\n"

    # 学员起始文件
    for i in range(1, 9):
        write_file(os.path.join(files_dir, "songs/%d.sql" % i), stub_sql("songs", i))
    for i in range(1, 14):
        write_file(os.path.join(files_dir, "movies/%d.sql" % i), stub_sql("movies", i))
    shutil.copyfile(os.path.join(DISTROS, "fiftyville/log.sql"), os.path.join(files_dir, "log.sql"))
    shutil.copyfile(os.path.join(DISTROS, "fiftyville/answers.txt"), os.path.join(files_dir, "answers.txt"))
    write_file(os.path.join(files_dir, "__check.py"), FIFTYVILLE_CHECK_PY)

    # ok 测试：先写占位，期望行由 fill_and_verify 在判题沙箱里跑参考查询后 hmac 锁定回填
    songs_sql_cases = []
    for i in range(1, 9):
        q = open(os.path.join(REFS, "w7/songs/%d.sql" % i), encoding="utf-8").read()
        write_file(os.path.join(files_dir, "tests/songs-%d.py" % i), ok_test("songs-%d" % i, "songs.sql", "songs/%d.sql" % i, []))
        songs_sql_cases.append({"name": "songs-%d" % i, "dump": "songs.sql", "file": "songs/%d.sql" % i, "query": q})
    movies_sql_cases = []
    for i in range(1, 14):
        q = open(os.path.join(REFS, "w7/movies/%d.sql" % i), encoding="utf-8").read()
        write_file(os.path.join(files_dir, "tests/movies-%d.py" % i), ok_test("movies-%d" % i, "movies.sql", "movies/%d.sql" % i, []))
        movies_sql_cases.append({"name": "movies-%d" % i, "dump": "movies.sql", "file": "movies/%d.sql" % i, "query": q})
    SQL_MANIFEST = {
        "cs50x/w7/sql-songs": {"assignment": "w7", "problem": "songs", "kind": "sql", "cases": songs_sql_cases},
        "cs50x/w7/sql-movies": {"assignment": "w7", "problem": "movies", "kind": "sql", "cases": movies_sql_cases},
    }

    songs_q_zh, songs_q_en = sql_questions_block(SONGS_QUESTIONS_ZH, SONGS_QUESTIONS_EN, "songs", 8)
    movies_q_zh, movies_q_en = sql_questions_block(MOVIES_QUESTIONS_ZH, MOVIES_QUESTIONS_EN, "movies", 13)

    songs_problem = {
        "id": "songs",
        "timeMs": 2000,
        "memoryMb": 256,
        "title": "Songs",
        "titleEn": "Songs",
        "kind": "sql",
        "languages": ["sql"],
        "difficulty": "medium",
        "statement": "数据库是 Spotify 2018 年 100 首最热歌曲（`songs` 表：歌名、artist_id、可舞性、能量等；`artists` 表：艺术家 id 和姓名）。"
        "对下面每个问题编写一条 SQL 查询；你的答案必须是**单独一条查询**（内部可以嵌套子查询），"
        "不要对任何歌曲或艺术家的 `id` 做假设，每条查询只返回回答问题所需的列，以分号结尾。\n\n" + songs_q_zh + "\n\n"
        "站内判题：编辑 `songs/1.sql` 到 `songs/8.sql`，提交后逐行核对查询结果（期望结果已加密）。\n\n"
        "官方原文：[Songs](" + SRC_URL.format("7/songs/") + ")。",
        "statementEn": "The database holds the 100 most-streamed songs on Spotify in 2018 (tables `songs` and `artists`). "
        "For each question below, write a single SQL query (subqueries allowed); assume nothing about ids, return only the "
        "columns asked for, and end with a semicolon.\n\n" + songs_q_en + "\n\n"
        "Grading: edit `songs/1.sql` through `songs/8.sql`; results are compared row by row on submit (expected rows are locked).\n\n"
        "Official spec: https://cs50.harvard.edu/x/psets/7/songs/",
        "editable": ["songs/%d.sql" % i for i in range(1, 9)],
        "focus": {"file": "songs/1.sql", "symbol": ""},
        "tests": {"kind": "ok", "question": " ".join("songs-%d" % i for i in range(1, 9))},
        "hints": SONGS_KEY_HINT_ZH[:3],
        "knowledge": [K("7", "第 7 讲：SQL")],
        "source": SRC_URL.format("7/songs/"),
    }
    movies_problem = {
        "id": "movies",
        "timeMs": 2000,
        "memoryMb": 256,
        "title": "Movies",
        "titleEn": "Movies",
        "kind": "sql",
        "languages": ["sql"],
        "difficulty": "medium",
        "statement": "数据库是 IMDb 数据（`movies`、`people`、`ratings`、`stars`、`directors` 五张表；movies.db 的站内子集）。"
        "对下面每个问题编写一条 SQL 查询；答案必须是**单独一条查询**，不要对 id 做假设，只返回要求的列，以分号结尾。\n\n" + movies_q_zh + "\n\n"
        "站内判题：编辑 `movies/1.sql` 到 `movies/13.sql`，提交后逐行核对查询结果（期望结果已加密）。"
        "**站内 movies 数据是官方全库的确定性子集**（约 900 部电影、全量关键人物，见 `movies.sql` 头部注释），各题答案以站内数据为准。\n\n"
        "官方原文：[Movies](" + SRC_URL.format("7/movies/") + ")。",
        "statementEn": "The database holds IMDb data (tables `movies`, `people`, `ratings`, `stars`, `directors`; an on-site subset of "
        "movies.db). For each question below, write a single SQL query; assume nothing about ids, return only the columns asked "
        "for, and end with a semicolon.\n\n" + movies_q_en + "\n\n"
        "Grading: edit `movies/1.sql` through `movies/13.sql`; results are compared row by row on submit (expected rows are locked). "
        "**The on-site movies data is a deterministic subset of the official database** (about 900 movies with complete "
        "filmographies for key people; see the header of `movies.sql`); answers are defined by the on-site data.\n\n"
        "Official spec: https://cs50.harvard.edu/x/psets/7/movies/",
        "editable": ["movies/%d.sql" % i for i in range(1, 14)],
        "focus": {"file": "movies/1.sql", "symbol": ""},
        "tests": {"kind": "ok", "question": " ".join("movies-%d" % i for i in range(1, 14))},
        "hints": MOVIES_KEY_HINT_ZH[:3],
        "knowledge": [K("7", "第 7 讲：SQL")],
        "source": SRC_URL.format("7/movies/"),
    }
    fiftyville_problem = {
        "id": "fiftyville",
        "timeMs": 2000,
        "memoryMb": 256,
        "title": "Fiftyville",
        "titleEn": "Fiftyville",
        "kind": "sql",
        "languages": ["sql"],
        "difficulty": "hard",
        "statement": FIFTYVILLE_STATEMENT_ZH,
        "statementEn": FIFTYVILLE_STATEMENT_EN,
        "editable": ["answers.txt", "log.sql"],
        "focus": {"file": "log.sql", "symbol": ""},
        "tests": {"kind": "otest", "command": ["python3", "__check.py"], "output": "PASS"},
        "hints": [
            "从 crime_scene_reports 开始：按日期 2025-07-28 和 street Humphrey Street 找案发现场报告。",
            "证词（interviews）、面包店门禁（bakery_security_logs）、ATM 与航班（flights、passengers）逐层缩小嫌疑人范围。",
            "窃贼逃走的线索：他乘出租车去机场、电话记录里打给同伙；最后一关是把航班、乘客与目击者证词对上。",
        ],
        "knowledge": [K("7", "第 7 讲：SQL")],
        "source": SRC_URL.format("7/fiftyville/"),
    }

    doc = {
        "format": "hiana-assignment@1",
        "course": "cs50x",
        "id": aid,
        "title": "习题集 7：SQL",
        "semester": "fa25",
        "language": "zh",
        "source": SRC_URL.format("7/"),
        "license": LICENSE,
        "item": "w7-pset",
        "repoDir": "pset/7",
        "intro": W7_INTRO,
        "problems": [songs_problem, movies_problem, fiftyville_problem],
    }
    write_json(os.path.join(base, "assignment.json"), doc)
    print("w7: 3 题（songs 8 查询、movies 13 查询、fiftyville 解谜）")
    return SQL_MANIFEST


def main():
    which = sys.argv[1:] or ["w1", "w2", "w3", "w4", "w5", "w6", "w7"]
    tables = {"w1": W1, "w2": W2, "w3": W3, "w4": W4, "w5": W5, "w6": W6}
    manifest = {}
    if os.path.exists(MANIFEST_PATH):
        manifest = json.load(open(MANIFEST_PATH, encoding="utf-8"))
    dumps = None
    for key in which:
        if key in tables:
            emit_assignment(tables[key], manifest)
        elif key == "w7":
            dumps = build_dumps()
            manifest.update(emit_w7(dumps))
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    print("完成；用例清单 %s（%d 题）" % (MANIFEST_PATH, len(manifest)))


if __name__ == "__main__":
    main()
