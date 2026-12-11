"""生成 data100 作业 2：SQL 数据分析（SQLite，ok 通道）。

数据：官方 DS-100/sp25-student hw07 的 imdbmini.db（10MB）取确定性子集，导出为 SQL 文本
imdbmini.sql 随包发放（.db 二进制过不了 JSON，cs50x 同款做法）。
三道题各写一条查询（q1 年份分布 / q2 高分导演 / q3 合作网络），tests/qN.py 的期望行
由 fill_sql.ts 在判题沙箱里经 sqlite_shell 实跑参考查询、逐行 hmac 锁定后回填。

用法（仓库根）：python3 scripts/courses/data100/gen_oj_sql.py
前置：.staging/course-cache/data100/imdbmini.db（官方库，已下载）
"""

import json
import os
import sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
PACK = os.path.join(ROOT, "content/oj/assignments/data100/hw02")
REFS = os.path.join(ROOT, ".staging/data100-refs/hw02")
CACHE = os.path.join(ROOT, ".staging/course-cache/data100")
SQLITE_SHELL_SRC = os.path.join(ROOT, "content/oj/assignments/cs50x/w7/files/sqlite_shell.py")

OK_KEY = "Data 100 SQL sp25"
YEAR_FROM = 1980
VOTES_MIN = 100000             # 确定性子集的票数门槛：官方库全员高票，取 10 万票以上的热门片
MIN_RATED_MOVIES = 8          # q2 的 HAVING 门槛
TOP_N = 10                    # q2 输出行数
COLLAB_TOP = 5                # q3 输出行数

LICENSE_SQL = (
    "题目与数据库改编自 UC Berkeley Data 100 官方作业 hw07（DS-100/sp25-student，IMDb 数据子集），"
    "© UC Berkeley 数据科学课程组，CC BY-NC-ND 4.0；站内判题用例由海纳协会设计并实跑验证，"
    "仅供本校师生内部非商业学习交流使用。"
)


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf8") as f:
        f.write(text)


def quote(v):
    if v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return repr(v)
    return "'" + str(v).replace("'", "''") + "'"


def main():
    db = sqlite3.connect(os.path.join(CACHE, "imdbmini.db"))
    cur = db.cursor()

    # ---- 1. 确定性子集：1980 年及以后上映、票数 ≥ 10 万的 movie；演员/导演名单；评分；被引用的姓名
    movies = cur.execute(
        "SELECT T.tconst, T.titleType, T.primaryTitle, T.isAdult, T.startYear, T.runtimeMinutes "
        "FROM Title T JOIN Rating R ON R.tconst = T.tconst "
        "WHERE T.titleType='movie' AND CAST(T.startYear AS INTEGER) >= ? "
        "AND CAST(T.startYear AS INTEGER) <= 2025 AND CAST(R.numVotes AS INTEGER) >= ? "
        "ORDER BY T.tconst",
        (YEAR_FROM, VOTES_MIN),
    ).fetchall()
    mv_ids = {r[0] for r in movies}
    print(f"movie(>= {YEAR_FROM}): {len(movies)} 部")
    assert movies, "子集为空：官方库结构或年份分布与预期不符"

    roles = cur.execute(
        "SELECT tconst, ordering, nconst, category FROM Role WHERE category IN "
        "('actor','actress','director') ORDER BY tconst, ordering"
    ).fetchall()
    roles = [r for r in roles if r[0] in mv_ids]
    used_names = {r[2] for r in roles}
    print(f"role 行：{len(roles)}")

    ratings = cur.execute("SELECT tconst, averageRating, numVotes FROM Rating ORDER BY tconst").fetchall()
    ratings = [r for r in ratings if r[0] in mv_ids]
    print(f"rating 行：{len(ratings)}")

    names = cur.execute("SELECT nconst, primaryName, birthYear, deathYear FROM Name").fetchall()
    names = [r for r in names if r[0] in used_names]
    print(f"name 行：{len(names)}")

    # ---- 2. 导出 SQL 文本 dump
    lines = [
        "-- data100 作业 2 的迷你 IMDb 数据库（imdbmini）。",
        "-- 来源：UC Berkeley Data 100 sp25 官方作业 hw07 的 imdbmini.db，取确定性子集：",
        f"--   全部 titleType='movie'、{YEAR_FROM} ≤ startYear ≤ 2025 且票数 ≥ {VOTES_MIN} 的影片；",
        "--   这些影片的 actor/actress/director 名单与评分，以及被引用到的姓名。各题答案以本数据为准。",
        "CREATE TABLE Name (nconst INTEGER, primaryName TEXT, birthYear TEXT, deathYear TEXT);",
        "CREATE TABLE Role (tconst INTEGER, ordering TEXT, nconst INTEGER, category TEXT);",
        "CREATE TABLE Rating (tconst INTEGER, averageRating TEXT, numVotes TEXT);",
        "CREATE TABLE Title (tconst INTEGER, titleType TEXT, primaryTitle TEXT, isAdult TEXT, "
        "startYear TEXT, runtimeMinutes TEXT);",
    ]
    for tbl, rows in (("Name", names), ("Role", roles), ("Rating", ratings), ("Title", movies)):
        for r in rows:
            lines.append(f"INSERT INTO {tbl} VALUES ({', '.join(quote(v) for v in r)});")
    dump = "\n".join(lines) + "\n"
    size = len(dump.encode())
    print(f"imdbmini.sql：{size} 字节")
    assert size < 2_000_000, "子集太大，会撑爆作业包"

    w(os.path.join(PACK, "files/imdbmini.sql"), dump)
    w(os.path.join(PACK, "files/sqlite_shell.py"), open(SQLITE_SHELL_SRC, encoding="utf8").read())
    w(os.path.join(PACK, "files/data100.ok"), json.dumps({"name": OK_KEY, "src": ["q1.sql", "q2.sql", "q3.sql"]}, indent=1))

    # ---- 3. q3 的主角：子集中出演影片最多的演员（确定性）
    from collections import Counter
    cnt = Counter()
    for r in roles:
        if r[3] in ("actor", "actress"):
            cnt[r[2]] += 1
    name_by_id = {r[0]: r[1] for r in names}
    best = min(cnt.items(), key=lambda kv: (-kv[1], name_by_id.get(kv[0], "")))
    ACTOR, ACTOR_MOVIES = name_by_id[best[0]], best[1]
    print(f"q3 主角：{ACTOR}（{ACTOR_MOVIES} 部）")

    # ---- 4. 参考解只在本机 .staging/data100-refs/hw02/（出题材料不进公开仓库；本脚本只核对、不内嵌、不写出）
    for name in ("q1.sql", "q2.sql", "q3.sql"):
        ref = os.path.join(REFS, name)
        if not os.path.isfile(ref):
            raise SystemExit(f"参考解缺失：{ref}（出题材料只放本机 .staging，不进公开仓库）")
    with open(os.path.join(REFS, "q3.sql"), encoding="utf8") as f:
        if f"'{ACTOR}'" not in f.read():
            raise SystemExit(f"q3 参考查询里的主角与本次算出的 {ACTOR} 不一致：数据子集变了，先在 .staging 更新 q3.sql")
    for name in ("q1.sql", "q2.sql", "q3.sql"):
        titles = {"q1.sql": "年份分布", "q2.sql": "高分导演", "q3.sql": "合作网络"}
        w(os.path.join(PACK, "files", name),
          f"-- 在这里写你的 SQL 查询（{titles[name]}）。本行注释可以保留或替换。\n")

    # ---- 5. tests：sqlite 套件，期望行先留空（fill_sql.ts 沙箱实跑后锁定）
    for q in ("q1", "q2", "q3"):
        test = (
            "test = {\n"
            f"  'name': '{q}',\n"
            "  'points': 1,\n"
            "  'suites': [\n"
            "    {\n"
            "      'cases': [\n"
            "        {\n"
            "          'code': r\"\"\"\n"
            "sqlite> .read imdbmini.sql\n"
            f"sqlite> .read {q}.sql\n"
            "# locked\n"
            "          \"\"\",\n"
            "          'hidden': False,\n"
            "          'locked': True,\n"
            "          'multiline': False\n"
            "        }\n"
            "      ],\n"
            "      'ordered': True,\n"
            "      'scored': True,\n"
            "      'setup': '',\n"
            "      'teardown': '',\n"
            "      'type': 'sqlite'\n"
            "    }\n"
            "  ]\n"
            "}\n"
        )
        w(os.path.join(PACK, "files", f"tests/{q}.py"), test)

    # ---- 6. assignment.json
    q1_stmt = (
        "数据库 `imdbmini`（`Name`、`Role`、`Rating`、`Title` 四张表）是官方 hw07 IMDb 迷你库的站内确定性子集"
        "（全部 `titleType='movie'` 的影片、它们的演员/导演名单与评分）。"
        "在 `q1.sql` 里写**单独一条查询**：统计每个上映年份（`startYear`）的影片数量，"
        "输出两列 `startYear` 与 `total`，按 `startYear` **升序**排列。\n\n"
        "判题：提交后逐行核对查询结果（期望行已加密，看不到答案）。\n"
    )
    q1_stmt_en = (
        "The `imdbmini` database (tables `Name`, `Role`, `Rating`, `Title`) is an on-site deterministic subset of the "
        "official hw07 IMDb mini database (all `titleType='movie'` titles with their actor/actress/director credits and ratings). "
        "In `q1.sql` write a **single query**: count the movies released in each `startYear`, "
        "outputting columns `startYear` and `total`, ordered by `startYear` **ascending**.\n\n"
        "Grading: rows are compared line by line on submit (expected rows are locked).\n"
    )
    q2_stmt = (
        "在 `q2.sql` 里写**单独一条查询**：找出平均评分最高的导演。导演 = 在 `movie` 影片上"
        "担任 `category='director'` 的人；平均评分取其全部**有评分**影片的 `averageRating` 平均值"
        "（提示：`averageRating` 是文本列，先 `CAST(… AS REAL)`）；**只统计至少 "
        f"{MIN_RATED_MOVIES} 部**有评分影片的导演（`HAVING`）；输出两列 `director` 与 `avgRating`，"
        "按 `avgRating` **降序**、同名按 `director` 升序，取**前 "
        f"{TOP_N} 行**（`LIMIT`）。不要对评分做四舍五入。\n\n"
        "判题：提交后逐行核对查询结果（期望行已加密，看不到答案）。\n"
    )
    q2_stmt_en = (
        f"In `q2.sql` write a **single query**: find the directors with the highest average ratings. "
        "A director is anyone credited with `category='director'` on a `movie`; the average rating is the mean of "
        "`averageRating` over their rated movies (hint: `averageRating` is a text column — `CAST(… AS REAL)` first); "
        f"keep only directors with **at least {MIN_RATED_MOVIES}** rated movies (`HAVING`); output columns `director` and "
        f"`avgRating`, ordered by `avgRating` **descending** then `director` ascending, taking the **top {TOP_N} rows** (`LIMIT`). "
        "Do not round the ratings.\n\n"
        "Grading: rows are compared line by line on submit (expected rows are locked).\n"
    )
    q3_stmt = (
        f"在 `q3.sql` 里写**单独一条查询**：统计与 **{ACTOR}** 合作次数最多的其他演员。"
        "「合作」= 两人以 `actor`/`actress` 身份出演了**同一部**影片（先在 `Name` 里用**子查询**"
        f"按姓名找出这位演员的 `nconst`，再用 `Role` **自连接**配对）；输出两列 `collaborator` 与 `movies`"
        f"（共同出演的影片数），按 `movies` **降序**、同名按 `collaborator` 升序，取**前 {COLLAB_TOP} 行**，"
        "不含本人。\n\n"
        "判题：提交后逐行核对查询结果（期望行已加密，看不到答案）。\n"
    )
    q3_stmt_en = (
        f"In `q3.sql` write a **single query**: find the actors who collaborated most often with **{ACTOR}**. "
        "A collaboration means both appeared (as `actor`/`actress`) in the **same** movie "
        f"(use a **subquery** on `Name` to look up the actor's `nconst` by name, then **self-join** `Role` to pair co-stars); "
        f"output columns `collaborator` and `movies` (the number of shared movies), ordered by `movies` **descending** then "
        f"`collaborator` ascending, taking the **top {COLLAB_TOP} rows**, excluding the actor themselves.\n\n"
        "Grading: rows are compared line by line on submit (expected rows are locked).\n"
    )

    def problem(pid, title, title_en, statement, statement_en, hints, src_link):
        return {
            "format": "hiana-problem@1",
            "id": pid,
            "title": title,
            "titleEn": title_en,
            "kind": "sql",
            "languages": ["sql"],
            "difficulty": "medium",
            "license": LICENSE_SQL,
            "source": src_link,
            "statement": statement,
            "statementEn": statement_en,
            "editable": [f"{pid}.sql"],
            "focus": {"file": f"{pid}.sql", "symbol": ""},
            "tests": {"kind": "ok", "question": pid},
            "timeMs": 2000,
            "memoryMb": 256,
            "knowledge": [
                {"label": "第 20 讲：SQL（一）", "href": "/courses/data100/learn/lec20"},
                {"label": "第 21 讲：SQL（二）", "href": "/courses/data100/learn/lec21"},
            ],
            "hints": hints,
            "tags": ["SQL", "SQLite"],
        }

    assignment = {
        "format": "hiana-assignment@1",
        "course": "data100",
        "id": "hw02",
        "title": "作业 2：SQL 数据分析（SQLite）",
        "semester": "sp25",
        "language": "zh",
        "source": "https://ds100.org/sp25/",
        "license": LICENSE_SQL,
        "item": "hw02",
        "repoDir": "hw/hw02",
        "intro": (
            "改编自官方 hw07 的 SQL 部分：同一份 IMDb 迷你数据库（`Name`、`Role`、`Rating`、`Title` 四张表），"
            "把第 20、21 讲的子集选取、聚合、连接、子查询逐个用上。三道题各在自己的 `qN.sql` 里写"
            "**一条**查询，提交后判题沙箱在真库上执行你的查询、与加密锁定的参考结果逐行比对"
            "（期望行已加密，看不到答案）。"
            "数据库以 SQL 文本 `imdbmini.sql` 随题发放（官方 `imdbmini.db` 的确定性子集，"
            "见文件头注释）；`sqlite_shell.py` 是判题用的 SQLite 命令行模拟器。"
            "查询要以分号结尾；想自己探索数据，可以在查询文件里先写探索性 `SELECT` 用「运行」查看结果，"
            "最后把答案查询留在文件里再「提交」。"
        ),
        "problems": [
            problem("q1", "第 1 题：年份分布", "Task 1: Movies per Year", q1_stmt, q1_stmt_en,
                    ["单表查询：FROM Title + WHERE titleType='movie'。",
                     "GROUP BY startYear；COUNT(*) 命名成 total。",
                     "别忘了 ORDER BY startYear ASC——判题按行序比对。"],
                    "https://ds100.org/sp25/"),
            problem("q2", "第 2 题：高分导演", "Task 2: Best-Rated Directors", q2_stmt, q2_stmt_en,
                    ["三表连接：Role（category='director'）JOIN Name JOIN Rating，影片类型过滤放在 JOIN Title 或 WHERE 里。",
                     "HAVING COUNT(*) >= 8 过掉影片太少的导演；AVG 的参数记得 CAST 成 REAL。",
                     "ORDER BY avgRating DESC, director ASC，LIMIT 10。"],
                    "https://ds100.org/sp25/"),
            problem("q3", "第 3 题：合作网络", "Task 3: Collaboration Network", q3_stmt, q3_stmt_en,
                    [f"先写子查询：SELECT nconst FROM Name WHERE primaryName='{ACTOR}'。",
                     "Role 自连接：R1（本人）JOIN R2 ON R2.tconst = R1.tconst AND R2.nconst <> R1.nconst。",
                     "COUNT(DISTINCT tconst) 去重同一部影片的重复参与；ORDER BY movies DESC, collaborator ASC LIMIT 5。"],
                    "https://ds100.org/sp25/"),
        ],
    }
    w(os.path.join(PACK, "assignment.json"), json.dumps(assignment, ensure_ascii=False, indent=1))
    print(f"hw02 → {PACK}（锁定行待 fill_sql.ts 沙箱实跑回填）")


if __name__ == "__main__":
    main()
