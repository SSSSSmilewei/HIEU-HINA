#!/usr/bin/env python3
"""CMU 15-445 HW1 风格 SQL 判题驱动（站内改编）。
用法：python3 check.py <题号>，如 q1。
在内存 SQLite 中载入 setup.sql 建库，执行学员的 <题号>.sql 查询，
与期望结果逐行比对（浮点列按 1e-9 容差）。退出码 0 = 通过。"""
import json
import sqlite3
import sys

EXPECTED = {
 "q1": [
  [
   "青屿",
   "青屿",
   2022
  ],
  [
   "Midnight FM",
   "Neon Parade",
   2021
  ],
  [
   "Tokyo Drizzle",
   "Mika Sato",
   2021
  ],
  [
   "潮汐信号",
   "回声计划",
   2021
  ],
  [
   "North Light",
   "Anna Vinter",
   2020
  ],
  [
   "海雾",
   "北岸电台",
   2020
  ]
 ],
 "q2": [
  [
   "中国",
   5,
   2009
  ],
  [
   "英国",
   2,
   1989
  ]
 ],
 "q3": [
  [
   "潮汐信号",
   "潮汐信号 · 第1轨",
   217,
   1
  ],
  [
   "潮汐信号",
   "潮汐信号 · 第2轨",
   208,
   2
  ],
  [
   "城市夜行",
   "城市夜行 · 第2轨",
   243,
   1
  ],
  [
   "城市夜行",
   "城市夜行 · 第1轨",
   217,
   2
  ],
  [
   "海雾",
   "海雾 · 第1轨",
   282,
   1
  ],
  [
   "海雾",
   "海雾 · 第2轨",
   227,
   2
  ],
  [
   "北岸一号",
   "北岸一号 · 第2轨",
   257,
   1
  ],
  [
   "北岸一号",
   "北岸一号 · 第1轨",
   212,
   2
  ],
  [
   "北岸一号",
   "北岸一号 · 第3轨",
   186,
   3
  ],
  [
   "慢车去群星",
   "慢车去群星 · 第1轨",
   282,
   1
  ],
  [
   "慢车去群星",
   "慢车去群星 · 第2轨",
   271,
   2
  ],
  [
   "慢车去群星",
   "慢车去群星 · 第3轨",
   160,
   3
  ],
  [
   "站台故事",
   "站台故事 · 第2轨",
   203,
   1
  ],
  [
   "站台故事",
   "站台故事 · 第1轨",
   174,
   2
  ],
  [
   "青屿",
   "青屿 · 第1轨",
   300,
   1
  ],
  [
   "青屿",
   "青屿 · 第2轨",
   300,
   1
  ],
  [
   "Highlands",
   "Highlands · 第1轨",
   271,
   1
  ],
  [
   "Highlands",
   "Highlands · 第2轨",
   189,
   2
  ],
  [
   "Stone & Rain",
   "Stone & Rain · 第2轨",
   273,
   1
  ],
  [
   "Stone & Rain",
   "Stone & Rain · 第3轨",
   249,
   2
  ],
  [
   "Stone & Rain",
   "Stone & Rain · 第1轨",
   173,
   3
  ],
  [
   "Voltage",
   "Voltage · 第1轨",
   279,
   1
  ],
  [
   "Voltage",
   "Voltage · 第2轨",
   211,
   2
  ],
  [
   "Voltage",
   "Voltage · 第3轨",
   160,
   3
  ],
  [
   "Midnight FM",
   "Midnight FM · 第3轨",
   253,
   1
  ],
  [
   "Midnight FM",
   "Midnight FM · 第2轨",
   180,
   2
  ],
  [
   "Midnight FM",
   "Midnight FM · 第1轨",
   169,
   3
  ],
  [
   "Winter Letters",
   "Winter Letters · 第2轨",
   281,
   1
  ],
  [
   "Winter Letters",
   "Winter Letters · 第3轨",
   169,
   2
  ],
  [
   "Winter Letters",
   "Winter Letters · 第1轨",
   154,
   3
  ],
  [
   "North Light",
   "North Light · 第2轨",
   267,
   1
  ],
  [
   "North Light",
   "North Light · 第1轨",
   183,
   2
  ],
  [
   "Kupfer",
   "Kupfer · 第3轨",
   288,
   1
  ],
  [
   "Kupfer",
   "Kupfer · 第1轨",
   207,
   2
  ],
  [
   "Kupfer",
   "Kupfer · 第2轨",
   160,
   3
  ],
  [
   "Tokyo Drizzle",
   "Tokyo Drizzle · 第1轨",
   313,
   1
  ],
  [
   "Tokyo Drizzle",
   "Tokyo Drizzle · 第3轨",
   270,
   2
  ],
  [
   "Tokyo Drizzle",
   "Tokyo Drizzle · 第2轨",
   181,
   3
  ],
  [
   "Costa",
   "Costa · 第2轨",
   260,
   1
  ],
  [
   "Costa",
   "Costa · 第3轨",
   206,
   2
  ],
  [
   "Costa",
   "Costa · 第1轨",
   179,
   3
  ],
  [
   "第一封",
   "第一封 · 第3轨",
   320,
   1
  ],
  [
   "第一封",
   "第一封 · 第2轨",
   319,
   2
  ],
  [
   "第一封",
   "第一封 · 第1轨",
   313,
   3
  ],
  [
   "Orbit II",
   "Orbit II · 第3轨",
   273,
   1
  ],
  [
   "Orbit II",
   "Orbit II · 第1轨",
   213,
   2
  ],
  [
   "Orbit II",
   "Orbit II · 第2轨",
   159,
   3
  ]
 ],
 "q4": [
  [
   "城市夜行 · 第1轨",
   "回声计划",
   11
  ],
  [
   "北岸一号 · 第3轨",
   "北岸电台",
   9
  ],
  [
   "Tokyo Drizzle · 第2轨",
   "Mika Sato",
   9
  ],
  [
   "青屿 · 第1轨",
   "青屿",
   7
  ],
  [
   "Midnight FM · 第2轨",
   "Neon Parade",
   7
  ],
  [
   "Costa · 第1轨",
   "Cerro Azul",
   7
  ],
  [
   "潮汐信号 · 第1轨",
   "回声计划",
   6
  ],
  [
   "北岸一号 · 第2轨",
   "北岸电台",
   6
  ],
  [
   "Voltage · 第1轨",
   "Neon Parade",
   6
  ],
  [
   "North Light · 第2轨",
   "Anna Vinter",
   6
  ]
 ],
 "q5": [
  [
   "North Light · 第2轨",
   "Anna Vinter",
   1.2
  ],
  [
   "Costa · 第1轨",
   "Cerro Azul",
   1.1666666666666667
  ],
  [
   "Tokyo Drizzle · 第2轨",
   "Mika Sato",
   1.125
  ],
  [
   "北岸一号 · 第3轨",
   "北岸电台",
   1.125
  ],
  [
   "城市夜行 · 第1轨",
   "回声计划",
   1.1
  ],
  [
   "Costa · 第2轨",
   "Cerro Azul",
   1.0
  ],
  [
   "Kupfer · 第2轨",
   "Emil Sturm",
   1.0
  ],
  [
   "Midnight FM · 第2轨",
   "Neon Parade",
   1.0
  ],
  [
   "North Light · 第1轨",
   "Anna Vinter",
   1.0
  ],
  [
   "Orbit II · 第1轨",
   "Orbit Line",
   1.0
  ],
  [
   "Stone & Rain · 第3轨",
   "The Rolling Hills",
   1.0
  ],
  [
   "Tokyo Drizzle · 第3轨",
   "Mika Sato",
   1.0
  ],
  [
   "Voltage · 第1轨",
   "Neon Parade",
   1.0
  ],
  [
   "Winter Letters · 第2轨",
   "Anna Vinter",
   1.0
  ],
  [
   "北岸一号 · 第2轨",
   "北岸电台",
   1.0
  ],
  [
   "慢车去群星 · 第3轨",
   "银河车站",
   1.0
  ],
  [
   "潮汐信号 · 第1轨",
   "回声计划",
   1.0
  ],
  [
   "第一封 · 第2轨",
   "月亮邮局",
   1.0
  ],
  [
   "青屿 · 第1轨",
   "青屿",
   1.0
  ]
 ]
}


def cells_equal(a, b):
    if isinstance(a, float) or isinstance(b, float):
        try:
            return abs(float(a) - float(b)) <= 1e-9
        except (TypeError, ValueError):
            return False
    return a == b


def rows_equal(got, want):
    if len(got) != len(want):
        return False
    for g, w in zip(got, want):
        if len(g) != len(w):
            return False
        for ga, wa in zip(g, w):
            if not cells_equal(ga, wa):
                return False
    return True


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in EXPECTED:
        print("用法：check.py <q1-q5>")
        sys.exit(2)
    qid = sys.argv[1]
    con = sqlite3.connect(":memory:")
    with open("setup.sql", encoding="utf-8") as f:
        con.executescript(f.read())
    with open(qid + ".sql", encoding="utf-8") as f:
        sql = f.read()
    try:
        rows = con.execute(sql).fetchall()
    except sqlite3.Error as e:
        print("SQL 执行错误：" + str(e))
        sys.exit(1)
    want = [tuple(r) for r in EXPECTED[qid]]
    if rows_equal(rows, want):
        print(f"{qid}: 答案正确（{len(want)} 行）")
        sys.exit(0)
    print(f"{qid}: 结果不符。期望 {len(want)} 行，实际 {len(rows)} 行。")
    for i, (g, w) in enumerate(zip(rows, want)):
        if not rows_equal([g], [w]):
            print(f"第 {i + 1} 行不一致：")
            print("  期望:", w)
            print("  实际:", g)
            break
    sys.exit(1)


if __name__ == "__main__":
    main()
