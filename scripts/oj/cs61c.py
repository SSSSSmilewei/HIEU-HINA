"""生成 content/oj/assignments/cs61c/（UC Berkeley CS61C fa26 实验包，一道官方题 = 一道 OJ 题）。

用法（在仓库根目录）：
    python3 scripts/oj/cs61c.py            # 从缓存生成（缺仓库会先 clone）
数据来源（缓存在 .staging/course-cache/cs61c/，不进仓库）：
- 官方起始代码：github.com/61c-teach/fa26-lab-starter（CS61C 2026 秋季实验骨架）。
- RISC-V 实验用官方 Venus 模拟器判题（judge/jars/venus.jar，61c.8d3e7f0）：
  lab03 直接跑学员的 .s（或官方 tester，它 .import 学员的文件）比输出；
  lab04 用官方判法 `java -jar venus.jar -cc`：调用约定检查器 0 违规 + 程序自测通过。
  注意：Venus 汇编器对非 ASCII 字符报错，.s 文件里注释只能写英文。
- C 实验里官方自带本地测试的用 ctest 判（学员代码 + 官方测试一起编译运行）；
  单文件、输出确定的练习用 io 判。期望输出全部由参考解在沙箱里实跑得出后冻结在 EXPECTED。
- 只收「官方测试是真测试」且输出确定的练习；判不了的（打印内存地址、要 GDB/valgrind、
  Logisim 电路、官方判分在外部平台的）逐条写进各作业的 intro，不进包。
- HW 1–10 官方在 PrairieLearn（外部平台，测试拿不到），本批不收；项目（proj1-4）体量大、
  真判分在 Gradescope，也不收。
- 题面中文为海纳协会根据官方实验文档与代码注释编写（负责人 12-03：翻译不做，见 PRD 决定 15/20）。
- 参考解在 .staging/course-cache/cs61c/solutions/（不进公开仓库），逐题实跑过 AC。
"""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../.."))
CACHE = os.path.join(ROOT, ".staging/course-cache/cs61c")
REPO = os.path.join(CACHE, "fa26-lab-starter")
OUT = os.path.join(ROOT, "content/oj/assignments/cs61c")
STARTER = "https://github.com/61c-teach/fa26-lab-starter.git"
LICENSE = (
    "题目、起始代码与测试 © UC Berkeley CS61C 课程组（2026 秋季，github.com/61c-teach/fa26-lab-starter）；"
    "判题用官方 Venus 模拟器（github.com/kvakil/venus，GPL-3.0）。仅供协会内部学习交流；中文题面 海纳协会"
)
SP22_LICENSE = (
    "题目、起始代码与测试 © UC Berkeley CS61C 课程组（2022 春季，github.com/61c-teach/sp22-lab-starter）；"
    "判题用改编自官方测试的检查（改动见题面与测试文件内的 HINA 注释）。仅供协会内部学习交流；中文题面 海纳协会"
)

# 旧学期实验骨架（cache-lab 用 sp22 lab07 的缓存转置练习）
SP22_STARTER = "https://github.com/61c-teach/sp22-lab-starter.git"
SP22_REPO = os.path.join(CACHE, "sp22-lab-starter")

# 每个实验收进包的官方文件：路径 → 学员可否编辑（官方测试文件只读）
FILES = {
    "lab01": {"ex1_hello.c": True, "ex2_pointers_and_functions.c": True, "ex6_structs.c": True},
    "lab02": {"ex1_compiler_warnings.c": True, "pwd_checker.c": True, "pwd_checker.h": False,
              "test_pwd_checker.c": False, "ex7_vector.c": True, "ex7_vector.h": False, "ex7_test_vector.c": False},
    "lab03": {"ex1_hello.s": True, "ex4_discrete_fn.s": True, "ex4_discrete_fn_tester.s": False,
              "ex5_factorial.s": True, "utils.s": False},
    "lab04": {"ex1.s": True, "ex2.s": True, "ex3.s": True},
    "lab07": {"ex1.c": True, "ex1.h": False, "ex1_test.c": False,
              "ex2.c": True, "ex2.h": False, "ex2_test.c": False, "openmp_example.c": False},
    "cache-lab": {"transpose.c": True, "transpose.h": False, "test_transpose.c": False},
}

# 起始骨架之外的改编测试文件：官方文件 + 逐条写明的改动（改的是判题口径，不是题目本身）。
# 实测依据见 2026-12-11 的沙箱验证：官方 ex1 的 2× 计时断言在 gcc -O0 下对标准 SIMD 写法
# 只有约 1.1× 加速（-O0 下累加器的 store-to-load 依赖），会误杀正确解，站内只判求和正确性；
# 官方 ex2 用 60 次重复扫全部 32 线程，超出沙箱 20 秒 CPU 预算（GoOMP 屏障自旋烧 CPU）；
# 官方 transpose 测试的 n=12000 要约 1.15 GB 内存（超出题目 1024 MB 上限），绝对 250 ms 加速门
# 在判题机上不可达（naive 只要约 270 ms）。三个测试的正确性检查全部原样保留。
def _adapt_ex1_test(t):
    block1 = '''    if (reft <= simdt * 2) {
        printf("Test Failed! SIMD sum provided less than 2X speedup.\\n\\n");
        success = 1;
    }

'''
    block2 = '''    if (simdt <= simdut) {
        printf("Test Failed! SIMD unrolled function provided no speedup.\\n\\n");
        success = 1;
    }

'''
    assert block1 in t and block2 in t
    t = t.replace(block1, "").replace(block2, "")
    t = t.replace(
        'printf("All tests Passed! Correct values were produced, and speedups were achieved!\\n\\n");',
        'printf("All tests Passed! Correct values were produced.\\n\\n");')
    t = t.replace(
        "/* ***DON'T MODIFY THIS FILE!",
        "/* Adapted by the HINA Association for in-site grading: the two official timing gates\n"
        "   (SIMD >= 2x the scalar reference; unrolled < non-unrolled) are removed. On the\n"
        "   in-site judge (gcc -O0, same as the official Makefile) a correct canonical SIMD\n"
        "   solution does not reliably reach the official 2x threshold, so the gates would\n"
        "   reject correct solutions; correctness (sum equality with the reference) is fully\n"
        "   kept. The timing printfs stay so students can observe their own speedups.\n"
        "   ***DON'T MODIFY THIS FILE!", 1)
    assert "2X speedup" not in t
    return t


def _adapt_ex2_test(t):
    anchor = '#include "ex2.h"'
    assert anchor in t
    t = t.replace(anchor, anchor + '''

/* Adapted by the HINA Association for in-site grading (a 20 s CPU-budget sandbox):
   1. OMP_WAIT_POLICY=passive: GoOMP barriers spin-wait by default; the short parallel
      regions of this benchmark burn the entire CPU budget in spin loops.
   2. REPEAT 60 -> 10 and the thread sweep capped at 16. Every official correctness
      check (|serial - result| <= 0.001) and the official 2.5x speedup gate against
      the naive version is kept. */
#undef REPEAT
#define REPEAT 10
static void hina_omp_passive(void) __attribute__((constructor));
static void hina_omp_passive(void) { setenv("OMP_WAIT_POLICY", "passive", 1); }
''', 1)
    old = "int num_threads = omp_get_max_threads();"
    assert old in t
    t = t.replace(old, old + "\n  if (num_threads > 16) num_threads = 16;  /* HINA: capped sweep for the CPU budget */", 1)
    return t


def _adapt_transpose_test(t):
    old = "int main( int argc, char **argv ) {\n\n    int n = 12000;\n    int blocksize = 80;"
    assert old in t
    t = t.replace(old, """int main( int argc, char **argv ) {

    /* Adapted by the HINA Association for in-site grading:
       1. n/blocksize can be given as argv[1]/argv[2] so the grader can add a
          ragged-edge case (n not a multiple of blocksize).
       2. Default n lowered 12000 -> 10000: the official size needs ~1.15 GB,
          over the in-site sandbox memory budget.
       3. The official absolute speedup gate ((time1 - time2) < 250 ms) was
          calibrated on slower hardware; on the grader host the naive version
          already runs ~270 ms, so the absolute gate is unreachable. Replaced
          with a relative gate: blocked must take at most 75% of naive
          (a correct 80x80 blocking takes ~40%). Correctness checks unchanged. */
    int n = (argc > 1) ? atoi(argv[1]) : 10000;
    int blocksize = (argc > 2) ? atoi(argv[2]) : 80;""", 1)
    t = t.replace("#include <sys/time.h>", "#include <sys/time.h>\n#include <string.h>")
    t = t.replace("if ((time1 - time2) < 250) {",
                  "if (argc <= 1 && time2 > time1 * 0.75) {  /* speed gate only on the default case; extra argv cases focus on correctness */", 1)
    assert "time1 * 0.75" in t
    return t


ADAPTED_TESTS = {
    "lab07": {"ex1_test.c": _adapt_ex1_test, "ex2_test.c": _adapt_ex2_test},
    "cache-lab": {"test_transpose.c": _adapt_transpose_test},
}

# 期望输出：参考解在判题沙箱里实跑得出（Venus 61c.8d3e7f0 / gcc 12），冻结在此保证可重生成
EXPECTED = {
    "lab01/ex1": "Hello 61C\n",
    "lab01/ex2": "add_one: 5\nadd_one_pointer: 6\nadd_one_double_ptr: 7\n",
    "lab01/ex6": "Size of a struct Student: 16 bytes\nStudent's ID: 5\n",
    "lab02/ex1": "Welcome to CS161: Computer Security!\n",
    "lab02/pwd": "Running tests...\n\nCongrats! You have passed all of the test cases!\n",
    "lab02/vec": (
        "Calling vector_new()\nCalling vector_delete()\nvector_new() again\n"
        "These should all return 0 (vector_get()): 0 0 0\nDoing a bunch of vector_set()s\nThese should be equal:\n"
        "98 = 98\n15 = 15\n65 = 65\n-123 = -123\n21 = 21\n43 = 43\n0 = 0\n0 = 0\n0 = 0\n3 = 3\nTest complete.\n"
    ),
    "lab03/ex1": "2026\nExited with error code 0\n",
    "lab03/ex4": (
        "f(-3) should be 6, and it is: 6\nf(-2) should be 61, and it is: 61\nf(-1) should be 17, and it is: 17\n"
        "f(0) should be -38, and it is: -38\nf(1) should be 19, and it is: 19\nf(2) should be 42, and it is: 42\n"
        "f(3) should be 5, and it is: 5\n"
    ),
    "lab03/ex5": "40320\n",
    "lab04/ex1": "Tests passed.\n",
    "lab04/ex2": "1024\nExited with error code 0\n",
    "lab04/ex3": "1024\nExited with error code 0\n",
}

# 每道题的题型与判题语言：写代码 function、修官方故意留的 bug fixbug；C 实验用 c，RISC-V 实验用 riscv
PROBLEM_META = {
    "lab01/hello": ("function", ["c"]),
    "lab01/pointers-and-functions": ("function", ["c"]),
    "lab01/structs": ("function", ["c"]),
    "lab02/compiler-warnings": ("fixbug", ["c"]),
    "lab02/pwd-checker": ("fixbug", ["c"]),
    "lab02/vector": ("function", ["c"]),
    "lab03/hello-2026": ("function", ["riscv"]),
    "lab03/discrete-fn": ("function", ["riscv"]),
    "lab03/factorial": ("function", ["riscv"]),
    "lab04/cc-pow-inc-arr": ("fixbug", ["riscv"]),
    "lab04/cc-recursive-s0": ("fixbug", ["riscv"]),
    "lab04/cc-recursive-t": ("fixbug", ["riscv"]),
    "lab07/simd-sums": ("function", ["c"]),
    "lab07/openmp-dotp": ("function", ["c"]),
    "cache-lab/transpose-blocking": ("function", ["c"]),
    "proj1/create-default-game": ("function", ["c"]),
    "proj1/free-game": ("function", ["c"]),
    "proj1/print-board": ("function", ["c"]),
    "proj1/update-game": ("function", ["c"]),
    "proj1/load-board": ("function", ["c"]),
    "proj1/initialize-snakes": ("function", ["c"]),
    "proj1/main-snake": ("project", ["c"]),
    "proj2/abs": ("function", ["riscv"]),
    "proj2/relu": ("function", ["riscv"]),
    "proj2/argmax": ("function", ["riscv"]),
    "proj2/dot": ("function", ["riscv"]),
    "proj2/matmul": ("function", ["riscv"]),
    "proj2/read-matrix": ("function", ["riscv"]),
    "proj2/write-matrix": ("function", ["riscv"]),
    "proj2/classify": ("project", ["riscv"]),
}

# 项目（fa26 的两个大项目）：起始代码在各自的官方仓库，题面在 content/oj/sources/cs61c/。
PROJ_REPOS = {
    "proj1": ("https://github.com/61c-teach/fa26-proj1-starter.git", os.path.join(CACHE, "proj1")),
    "proj2": ("https://github.com/61c-teach/fa26-proj2-starter.git", os.path.join(CACHE, "proj2")),
}
# 项目包里收的官方文件（相对各自仓库根；tests/ 目录整个收，.snk/.bin 都在 8MB 内）
PROJ_FILES = {
    "proj1": {"src/game.c": True, "src/snake.c": True, "src/game.h": False,
              "src/snake_utils.c": False, "src/snake_utils.h": False,
              "src/asserts.c": False, "src/asserts.h": False, "src/unit_tests.c": False,
              "src/custom_tests.c": False, "Makefile": False},
    "proj2": {"src/abs.s": True, "src/relu.s": True, "src/argmax.s": True, "src/dot.s": True,
              "src/matmul.s": True, "src/read_matrix.s": True, "src/write_matrix.s": True, "src/classify.s": True,
              "src/main.s": False, "src/utils.s": False,
              "framework.py": False, "unittests.py": False, "studenttests.py": False,
              "test.sh": False, "convert.py": False, "tools/check_hashes.py": False, "tools/download_tools.sh": False},
}
PROJ_DIRS = {"proj1": ["tests"], "proj2": ["tests"]}  # 整目录收（tests 里的 -out 生成物和 __pycache__ 除外）

# snek 官方单元测试（累积式）的「通过行」与 -m（free_game 泄漏检查）模式的完整期望输出——参考解实跑冻结
SNEK_CFLAGS = ["-Wall", "-Wno-unused-function", "-Wconversion", "-std=c99"]
SNEK_UNIT = {
    "create-default-game": "All create_default_game (Task 1) tests passed!",
    "free-game": None,
    "print-board": "All print_board (Task 3) tests passed!",
    "update-game": "All update_game (Task 4) tests passed!",
    "load-board": "All load_board (Task 5) tests passed!",
    "initialize-snakes": "All initialize_snakes (Task 6) tests passed!",
}
SNEK_M_EXPECTED = (
    "Reminder: These tests are not comprehensive, and passing them does not guarantee that your implementation is working.\n\n"
    "Testing free_game...\n"
    "This test case only checks for leaks in Tasks 1 and 2. Make sure that no Valgrind errors are printed!\n"
)

# proj2 按官方函数分题：官方 unittests.py 的每个测试类 = 一道题（otest，官方测试退出码就是判定）。
# editable 按官方任务顺序累积：matmul 的官方测试要跑学员的 dot，classify（集成）要整条流水线。
PROJ2_OTEST = {  # 题目 id -> (官方测试类, 时长 ms, 可改文件)
    "abs": ("unittests.TestAbs", 5000, ["src/abs.s"]),
    "relu": ("unittests.TestRelu", 5000, ["src/relu.s"]),
    "argmax": ("unittests.TestArgmax", 5000, ["src/argmax.s"]),
    "dot": ("unittests.TestDot", 5000, ["src/dot.s"]),
    "matmul": ("unittests.TestMatmul", 10000, ["src/matmul.s", "src/dot.s"]),
    "read-matrix": ("unittests.TestReadMatrix", 10000, ["src/read_matrix.s"]),
    "write-matrix": ("unittests.TestWriteMatrix", 10000, ["src/write_matrix.s"]),
    "classify": ("unittests.TestClassify unittests.TestChain", 10000,
                 ["src/classify.s", "src/matmul.s", "src/dot.s", "src/relu.s", "src/argmax.s",
                  "src/read_matrix.s", "src/write_matrix.s"]),
}

PROJ_META = {
    "proj1": {"repoDir": "proj/proj1", "source": "https://cs61c.org/fa26/projects/proj1/"},
    "proj2": {"repoDir": "proj/proj2", "source": "https://cs61c.org/fa26/projects/proj2/"},
}

ASSIGNMENTS = [
    {
        "id": "lab01", "item": "lab01", "title": "实验 1：C 语言", "repoDir": "lab/lab01",
        "source": "https://cs61c.org/fa26/labs/lab01/",
        "intro": (
            "这是 CS61C 的第一个 C 语言实验，练习指针、数组、字符串和结构体。站内只收了能自动判对的 3 道题"
            "（官方练习 1、2、6），每道题改自己的文件、单独提交。\n\n"
            "**站内没收录的官方练习**（答案在官方判分平台，站内也自动判不了，请到[官方原文](https://cs61c.org/fa26/labs/lab01/)做）：\n\n"
            "- 练习 3（数组）、4（指针运算）、5（字符串）：官方要求打印变量的**内存地址**（`%p`），"
            "地址每次运行都不同，站内没法自动比对输出；\n"
            "- 练习 7（反馈表）、8（问卷）：不是编程题。\n\n"
            "实验的讲解部分（Review: Pointers / Arrays / Strings）在官方原文里，讲义页「第 3、4 讲」也覆盖了同样内容。"
        ),
        "problems": [
            {
                "id": "hello", "title": "练习 1：Hello 61C", "titleEn": "Exercise 1: Hello!",
                "statement": (
                    "起始代码 `ex1_hello.c` 编译运行后打印 `Hello World`。把它改成打印 `Hello 61C`。\n\n"
                    "官方原文：*Edit ex1_hello.c with your editor of choice and make the program print out the string "
                    "`\"Hello 61C\"` instead of `\"Hello World\"`.*\n\n"
                    "站内提交后会在沙箱里用 gcc 编译运行你的程序，逐字节比对标准输出。"
                ),
                "statementEn": "Edit ex1_hello.c so the program prints out \"Hello 61C\" instead of \"Hello World\".",
                "editable": ["ex1_hello.c"], "focus": {"file": "ex1_hello.c", "symbol": "main"},
                "tests": {"kind": "io", "cases": [{"input": "", "output": EXPECTED["lab01/ex1"]}]},
                "hints": [
                    "看 `main` 里 `printf` 的第一个参数，要改的是那个字符串字面量。",
                    "只改 `Hello World` 这一个词，别动 `\\n`（末尾换行）和其余代码。",
                    "输出必须和 `Hello 61C` 完全一致：注意空格只有一个、`61C` 里的 C 是大写。",
                ],
                "knowledge": [{"label": "第 3 讲：C 语言入门：基础", "href": "/courses/cs61c/learn/lec03"}],
            },
            {
                "id": "pointers-and-functions", "title": "练习 2：指针与函数", "titleEn": "Exercise 2: Pointers and Functions",
                "statement": (
                    "补全 `ex2_pointers_and_functions.c` 里所有 `______` 空格，让程序依次打印：\n\n"
                    "```text\nadd_one: 5\nadd_one_pointer: 6\nadd_one_double_ptr: 7\n```\n\n"
                    "`add_one` 把参数加 1，却在 `main` 里看不出效果——因为 C 的参数是**按值传递**的，"
                    "函数拿到的是副本。后面两个函数要用指针（和指向指针的指针）真正改掉 `main` 里的 `x`。\n\n"
                    "官方原文：*TODO: create a pointer to input / add one to the integer that input points to。*"
                ),
                "statementEn": "Fill in the blanks in ex2_pointers_and_functions.c so that add_one_pointer and add_one_double_ptr actually increment x.",
                "editable": ["ex2_pointers_and_functions.c"], "focus": {"file": "ex2_pointers_and_functions.c", "symbol": "add_one_pointer"},
                "tests": {"kind": "io", "cases": [{"input": "", "output": EXPECTED["lab01/ex2"]}]},
                "hints": [
                    "要在函数里改调用者的变量，必须传**变量的地址**：`add_one_pointer` 的参数类型是 `int *`，"
                    "调用时传 `&x`。",
                    "拿到指针后，改它指向的内容要解引用：`*input += 1;`。",
                    "`add_one_double_ptr` 的参数是 `int **`（指向指针的指针）：先在 `main` 里存好 `int *y = &x;`，"
                    "再传 `&y`；函数里 `**input += 1;`。对照文件里「这行应该打印 5/6/7」的注释逐空检查。",
                ],
                "knowledge": [
                    {"label": "第 4 讲：C 语言入门：指针、数组、字符串", "href": "/courses/cs61c/learn/lec04"},
                    {"label": "第 3 讲：C 语言入门：基础", "href": "/courses/cs61c/learn/lec03"},
                ],
            },
            {
                "id": "structs", "title": "练习 6：结构体", "titleEn": "Exercise 6: Structs",
                "statement": (
                    "补全 `ex6_structs.c` 里的空格：声明一个 `struct Student` 变量、打印结构体的大小、"
                    "把 `id` 字段设成 5 再打印出来。程序应输出：\n\n"
                    "```text\nSize of a struct Student: 16 bytes\nStudent's ID: 5\n```\n\n"
                    "官方原文：*While this may seem out of place now, it will be useful in the future! "
                    "Hint: there's an operator that can calculate this for you!*"
                ),
                "statementEn": "Fill in the blanks in ex6_structs.c: declare a struct Student, print its size, set id to 5 and print it.",
                "editable": ["ex6_structs.c"], "focus": {"file": "ex6_structs.c", "symbol": "main"},
                "tests": {"kind": "io", "cases": [{"input": "", "output": EXPECTED["lab01/ex6"]}]},
                "hints": [
                    "声明写全类型名：`struct Student student;`（本实验不用 typedef 简写）。",
                    "求大小用 `sizeof` 运算符，括号里可以写类型 `struct Student`，也可以写变量 `student`；"
                    "`%lu` 对应它返回的无符号长整数。",
                    "字段用点号访问：`student.id = 5;`，打印同一个 `student.id`。64 位机器上 `int` 加对齐的指针一共 16 字节。",
                ],
                "knowledge": [
                    {"label": "第 4 讲：C 语言入门：指针、数组、字符串", "href": "/courses/cs61c/learn/lec04"},
                    {"label": "第 3 讲：C 语言入门：基础", "href": "/courses/cs61c/learn/lec03"},
                ],
            },
        ],
    },
    {
        "id": "lab02", "item": "lab02", "title": "实验 2：C 语言调试", "repoDir": "lab/lab02",
        "source": "https://cs61c.org/fa26/labs/lab02/",
        "intro": (
            "官方实验 2 教两件事：看懂编译器警告，用 GDB / valgrind 找 bug。站内没有交互式调试器，"
            "收了 3 道能自动判对的题：\n\n"
            "- **练习 1**：修掉 3 处编译器警告（站内编译带 `-Werror`，警告即错误）；\n"
            "- **练习 4**：修好 `check_password` 的 bug，官方测试 `test_pwd_checker.c` 判；\n"
            "- **练习 7**：实现可变长数组 `vector`，官方测试 `ex7_test_vector.c` 判。\n\n"
            "**站内没收录的官方练习**（要在 GDB / valgrind 里做，站内做不了，请到[官方原文](https://cs61c.org/fa26/labs/lab02/)）：\n\n"
            "- 练习 2、3：GDB 命令入门（要记录 `commands.txt`）；\n"
            "- 练习 5：用 GDB 定位段错误（答案填 `ex5_answers.txt`）；\n"
            "- 练习 6：用 valgrind 找段错误；练习 8：用 valgrind 找内存泄漏（官方判的是 valgrind 报告，站内跑不了 valgrind）。\n\n"
            "`bork.c` 是官方的 GDB 演示程序，不是题。"
        ),
        "problems": [
            {
                "id": "compiler-warnings", "title": "练习 1：编译器警告", "titleEn": "Exercise 1: Compiler Warnings",
                "statement": (
                    "官方骨架 `ex1_compiler_warnings.c` 的 `make_course` 里有 3 处会让 gcc 报警告的代码。"
                    "把它们全部修掉，让程序正确打印 `Welcome to CS161: Computer Security!`。\n\n"
                    "站内判题编译时带 `-Werror`：**警告当错误**，代码里残留任何警告都过不了编译。\n\n"
                    "官方原文：*Read the first line of the first warning. The line begins with 文件名:行号:列号 … "
                    "Fix this compiler warning.*（官方用 hive 机器上的 gcc，能看到 3 条警告；站内沙箱的 gcc 同样报。）"
                ),
                "statementEn": "Fix all compiler warnings in ex1_compiler_warnings.c so the program prints Welcome to CS161: Computer Security!",
                "editable": ["ex1_compiler_warnings.c"], "focus": {"file": "ex1_compiler_warnings.c", "symbol": "make_course"},
                "tests": {"kind": "ctest", "testFiles": [], "cflags": ["-Werror"], "cases": [{"input": "", "output": EXPECTED["lab02/ex1"]}]},
                "hints": [
                    "先看第一条警告指向的 13 行：把一个 `char`（`*name` 解引用出来的单个字符）赋给了 `char *`。"
                    "`name` 本来就是 `char *`，整个赋过去就行，不要解引用。",
                    "15 行的 `return &new_course;` 返回的是「指向指针的指针」；`malloc` 给的 `new_course` 本身就是你要的地址。",
                    "修完再看一遍完整输出（`Hello 61C` 那道不需要——这里是 `Welcome to CS161: Computer Security!`）；"
                    "提交时任何警告都会被 `-Werror` 拦下，报错信息里有行号和列号。",
                ],
                "knowledge": [
                    {"label": "第 3 讲：C 语言入门：基础", "href": "/courses/cs61c/learn/lec03"},
                    {"label": "第 4 讲：C 语言入门：指针、数组、字符串", "href": "/courses/cs61c/learn/lec04"},
                ],
            },
            {
                "id": "pwd-checker", "title": "练习 4：修好密码检查器", "titleEn": "Exercise 4: Debug (pwd_checker)",
                "statement": (
                    "`check_password` 的规格（见 `pwd_checker.c` 顶上的注释）：密码至少 10 个字符，"
                    "至少一个大写字母、一个小写字母、一个数字，且不能包含这个人的名或姓（区分大小写）。\n\n"
                    "现在的实现有 bug：`check_upper` 明明有大写字母也返回 false。官方提示：**bug 不一定在 "
                    "`check_upper` 本身**——它在调用的 `check_range` 里。把整条检查链修对，"
                    "让官方测试 `test_pwd_checker.c`（7 组用例，只读）全部通过。\n\n"
                    "官方原文：*Debug check_upper on your own using the commands you just learned. "
                    "Hint: the bug itself may not be in check_upper itself.*"
                ),
                "statementEn": "Fix the bugs in pwd_checker.c so that all 7 test cases in the official test_pwd_checker.c pass.",
                "editable": ["pwd_checker.c"], "focus": {"file": "pwd_checker.c", "symbol": "check_password"},
                "tests": {"kind": "ctest", "testFiles": ["test_pwd_checker.c"], "cflags": [], "cases": [{"input": "", "output": EXPECTED["lab02/pwd"]}]},
                "hints": [
                    "逐个函数对照规格：`check_length` 说「至少 10」，比较符号是哪个方向？",
                    "`check_range` 用了严格不等号，边界字符（`'A'`、`'Z'`）会落在区间外——区间该是闭的。",
                    "`check_number` 检查的是字符 `'0'` 到 `'9'`，它们的编码不是 0 到 9；传给 `check_range` 的应该是字符字面量。"
                    "`check_name` 用 `strstr`（子串查找），不用改。",
                ],
                "knowledge": [
                    {"label": "第 4 讲：C 语言入门：指针、数组、字符串", "href": "/courses/cs61c/learn/lec04"},
                    {"label": "第 3 讲：C 语言入门：基础", "href": "/courses/cs61c/learn/lec03"},
                ],
            },
            {
                "id": "vector", "title": "练习 7：可变长数组", "titleEn": "Exercise 7: Memory Management (vector)",
                "statement": (
                    "实现 `ex7_vector.c` 里的 `vector_new()` 和 `vector_delete()`（`vector_get` / `vector_set` "
                    "官方已给）：一个用堆内存实现的可变长数组。填掉所有 `/* YOUR CODE HERE */`，"
                    "让官方测试 `ex7_test_vector.c`（只读）完整跑通并打印 `Test complete.`。\n\n"
                    "官方原文：*Fill in the functions vector_new() and vector_delete() so that our test code runs "
                    "without any memory management errors.*\n\n"
                    "（这道是官方的选做练习，但对项目 1 很重要。）"
                ),
                "statementEn": "Implement vector_new() and vector_delete() in ex7_vector.c so the official ex7_test_vector.c passes.",
                "editable": ["ex7_vector.c"], "focus": {"file": "ex7_vector.c", "symbol": "vector_new"},
                "tests": {"kind": "ctest", "testFiles": ["ex7_test_vector.c"], "cflags": [], "cases": [{"input": "", "output": EXPECTED["lab02/vec"]}]},
                "hints": [
                    "`vector_new`：先 `malloc` 结构体，判空；再初始化 `size = 1`、`data = malloc(sizeof(int))`，"
                    "再判空（失败要先 `free(retval)` 再报错）；最后把第一个元素置 0、`return retval`。",
                    "`vector_delete`：把申请的内存全还回去——先 `free(v->data)`，再 `free(v)`。",
                    "对照 `bad_vector_new` 想：它错在把结构体放在栈上（函数返回就没了）；你的实现必须每个东西都在堆上。"
                    "官方测试最后会取到下标 501，`vector_get` 越界返回 0，不用改它。",
                ],
                "knowledge": [
                    {"label": "第 5 讲：C 的内存管理", "href": "/courses/cs61c/learn/lec05"},
                    {"label": "第 4 讲：C 语言入门：指针、数组、字符串", "href": "/courses/cs61c/learn/lec04"},
                ],
            },
        ],
    },
    {
        "id": "lab03", "item": "lab03", "title": "实验 3：RISC-V、Venus", "repoDir": "lab/lab03",
        "source": "https://cs61c.org/fa26/labs/lab03/",
        "intro": (
            "从这次实验开始写 RISC-V 汇编，用官方的 Venus 模拟器。站内判题就是在沙箱里跑官方 Venus "
            "（和官方本地判法同一条命令），比对你的程序输出；提交前可以点「运行」先看程序打印什么。\n\n"
            "收了 3 道题：练习 1（Hello，改成打印 2026）、练习 4（离散函数，官方 tester 判）、"
            "练习 5（阶乘，官方标了选做）。\n\n"
            "**站内没收录的官方练习**：练习 2、3 是口头 / 纸面练习（答案在 `ex2_answers.txt`、"
            "`ex3_answers.txt`，`ex3_memcheck.s` 用来配合 Venus 的 memcheck 观察内存，站内自动判不了）；"
            "`fib.s` 是官方写好的演示代码，不是题。请到[官方原文](https://cs61c.org/fa26/labs/lab03/)做这几道。\n\n"
            "**注意**：Venus 的汇编器对非 ASCII 字符会报错，`.s` 文件里的注释只能写英文。"
            "官方要求这几道题只用 `t` 和 `a` 系列寄存器（用了别的「会有奇怪的事发生」——调用约定，下个实验讲）。"
        ),
        "problems": [
            {
                "id": "hello-2026", "title": "练习 1：打印 2026", "titleEn": "Exercise 1: Venus Basics",
                "statement": (
                    "`ex1_hello.s` 现在打印 `1234`。把它改成打印 `2026`。\n\n"
                    "`ecall`（环境调用）是 Venus 提供的服务：`a0` 是服务编号（1 = 打印整数、10 = 结束、"
                    "17 = 带退出码结束），`a1` 是要打印的值。官方原文：*Hint: The value in a1 is printed when "
                    "ecall executes.*"
                ),
                "statementEn": "Edit ex1_hello.s so that the output prints 2026 instead of 1234.",
                "editable": ["ex1_hello.s"], "focus": {"file": "ex1_hello.s", "symbol": "main"},
                "tests": {"kind": "venus", "entry": "ex1_hello.s", "output": EXPECTED["lab03/ex1"]},
                "hints": [
                    "打印哪个数由 `ecall` 前那句 `addi a1 x0 1234` 决定。",
                    "`addi` 的立即数最大 2047，2026 没超，直接改那个数字就行。",
                    "别动 `a0`（1 = 打印整数的服务编号）和后面退出用的两条指令；改完点「运行」应该看到 `2026`。",
                ],
                "knowledge": [{"label": "第 9 讲：RISC-V 入门", "href": "/courses/cs61c/learn/lec09"}],
            },
            {
                "id": "discrete-fn", "title": "练习 4：离散函数查表", "titleEn": "Exercise 4: Array Practice",
                "statement": (
                    "离散函数 `f` 定义在整数集 `{-3, -2, -1, 0, 1, 2, 3}` 上：\n\n"
                    "```text\nf(-3) = 6\nf(-2) = 61\nf(-1) = 17\nf(0)  = -38\nf(1)  = 19\nf(2)  = 42\nf(3)  = 5\n```\n\n"
                    "在 `ex4_discrete_fn.s` 里实现 `f`，**官方要求：不许用任何分支和跳转指令**。"
                    "7 个函数值已经放在 `output` 数组里（`a1` 指向它，tester 会传进来），查表实现。\n\n"
                    "提交时官方 tester（`ex4_discrete_fn_tester.s`，只读）会把每个输入跑一遍，"
                    "期望输出里 `is:` 后面都是对的值。只用 `t` 和 `a` 寄存器。"
                ),
                "statementEn": "Implement f in ex4_discrete_fn.s without any branch or jump instructions, by looking values up in the output array passed in a1.",
                "editable": ["ex4_discrete_fn.s"], "focus": {"file": "ex4_discrete_fn.s", "symbol": "f"},
                "tests": {"kind": "venus", "entry": "ex4_discrete_fn_tester.s", "output": EXPECTED["lab03/ex4"]},
                "hints": [
                    "输入是 `-3..3`，数组下标是 `0..6`——加 3 就把输入变成下标（`addi`）。`lw` 的偏移必须是立即数，"
                    "所以先把「下标 × 4」加到数组地址上，再用偏移 0 取。",
                    "三步：`addi t0, a0, 3`（下标）→ `slli t0, t0, 2`（乘 4 变字节偏移）→ `add t0, t0, a1`（加首地址）→ `lw a0, 0(t0)`。",
                    "返回值放 `a0`，最后 `jr ra`。全程只有这几条指令，没有任何 `beq` / `j` / `jal`。"
                    "站内现在不自动检查「没有分支」（官方要求写在题面里，请自觉遵守）。",
                ],
                "knowledge": [
                    {"label": "第 10 讲：RISC-V 数据传送", "href": "/courses/cs61c/learn/lec10"},
                    {"label": "第 9 讲：RISC-V 入门", "href": "/courses/cs61c/learn/lec09"},
                ],
            },
            {
                "id": "factorial", "title": "练习 5：阶乘（选做）", "titleEn": "Exercise 5: Factorial (Optional)",
                "statement": (
                    "在 `ex5_factorial.s` 的 `factorial` 标签下实现阶乘：`a0` 传入 `n`，返回 `n!` 到 `a0`。"
                    "官方建议写**迭代**解。可以用分支和跳转；只用 `t` 和 `a` 寄存器，并且**把用到的寄存器初始化**"
                    "（官方特别提醒：Venus 里寄存器看起来是 0，实际调用时不一定）。\n\n"
                    "`n` 存在数据段的标签 `n` 处（现在是 8，可以自己改着试）；官方 `main` 会调用 `factorial` "
                    "并打印结果。假设输入都是正数、结果不溢出 32 位。\n\n"
                    "（官方标了 Optional，站内照收，做了就把这道过了。）"
                ),
                "statementEn": "Implement factorial in ex5_factorial.s (iterative solution recommended): a0 holds n, return n! in a0.",
                "editable": ["ex5_factorial.s"], "focus": {"file": "ex5_factorial.s", "symbol": "factorial"},
                "tests": {"kind": "venus", "entry": "ex5_factorial.s", "output": EXPECTED["lab03/ex5"]},
                "hints": [
                    "迭代解：乘积从 1 开始，计数器 `i` 从 1 数到 `n`，每轮乘进乘积。",
                    "两个寄存器都要显式置初值（`li t0, 1`、`li t1, 1`）；循环条件写成 `i > n` 就跳出（`blt a0, t1, done`）。",
                    "循环体：`mul t0, t0, t1`、`addi t1, t1, 1`、`j loop`；结束后 `mv a0, t0` 再 `jr ra`。n = 8 应该打印 40320。",
                ],
                "knowledge": [
                    {"label": "第 9 讲：RISC-V 入门", "href": "/courses/cs61c/learn/lec09"},
                    {"label": "第 12 讲：RISC-V 过程调用", "href": "/courses/cs61c/learn/lec12"},
                ],
            },
        ],
    },
    {
        "id": "lab04", "item": "lab04", "title": "实验 4：RISC-V 调用约定", "repoDir": "lab/lab04",
        "source": "https://cs61c.org/fa26/labs/lab04/",
        "intro": (
            "这次实验练**调用约定**（calling convention）：谁保存寄存器、栈怎么开怎么还。站内判题用官方判法："
            "`java -jar venus.jar -cc <文件>`——官方调用约定检查器必须 **0 违规**，且程序自带的测试要跑通过，"
            "两个条件都满足才算 AC。检查器只查 `.globl` 导出的函数，所以题面里要求修的地方要全部修掉。\n\n"
            "3 道题（`ex1.s` / `ex2.s` / `ex3.s`），官方规定**只能加行，不能改、不能删已有的行**"
            "（每个文件里 `# Note:` 注释写了加在哪一侧）。\n\n"
            "起始代码里 `ex2` / `ex3` 会死循环（官方原文就是这么说的：程序停不下来），"
            "修好调用约定它就能停下来。`example_c_to_riscv.s` 是官方的翻译演示，不是题。\n\n"
            "调用约定的完整规则见第 12 讲和官方的 Calling Convention 附录；讨论课 5 也练这个。"
        ),
        "problems": [
            {
                "id": "cc-pow-inc-arr", "title": "练习 1：修三个函数的调用约定", "titleEn": "Exercise 1: Calling Convention Checker",
                "statement": (
                    "`ex1.s` 里的 `pow`、`inc_arr`、`helper_fn` 都违反调用约定：\n\n"
                    "- `pow` 用了被调用者保存的 `s0`，没保存；\n"
                    "- `inc_arr` 保存了 `ra` 但没保存它要用的 `s0`、`s1`，而且跨 `helper_fn` 调用依赖 `t0`；\n"
                    "- `helper_fn` 写了 `s0`，也没保存。\n\n"
                    "把所有 `BEGIN/END PROLOGUE/EPILOGUE` 里的 `FIXME` 补上，跨调用把 `t0` 存到栈上再取回，"
                    "让程序自测打印 `Tests passed.` 且官方检查器 0 违规。\n\n"
                    "官方原文：*You should fix the bug anyway by filling in the prologue and epilogue as appropriate.*"
                ),
                "statementEn": "Fix the calling convention violations in ex1.s (pow, inc_arr, helper_fn): fill in every FIXME prologue/epilogue and preserve t0 across the helper_fn call.",
                "editable": ["ex1.s"], "focus": {"file": "ex1.s", "symbol": "pow"},
                "tests": {"kind": "venus", "entry": "ex1.s", "cc": True, "output": EXPECTED["lab04/ex1"]},
                "hints": [
                    "被调用者保存的寄存器（`s0`、`s1`、`ra`）在**写它之前**必须存到栈上，返回前按相反顺序恢复；"
                    "栈往低地址长：进函数先把 `sp` 减去帧大小，出函数加回来。",
                    "`inc_arr` 调用 `helper_fn` 时要保住 `t0`：`t0` 是调用者保存的，跨调用要用就先 `addi sp, sp, -4`、"
                    "`sw t0, 0(sp)`，调用回来再 `lw t0, 0(sp)`、`addi sp, sp, 4`。",
                    "帧大小按要存的寄存器算：`inc_arr` 要存 `ra`、`s0`、`s1`，共 12 字节；`pow` 和 `helper_fn` 各存一个 `s0`，4 字节。"
                    "每处的减和加要对称。",
                ],
                "knowledge": [
                    {"label": "第 12 讲：RISC-V 过程调用", "href": "/courses/cs61c/learn/lec12"},
                    {"label": "讨论课 5：RISC-V 调用约定", "href": "/courses/cs61c/learn/disc05"},
                ],
            },
            {
                "id": "cc-recursive-s0", "title": "练习 2：递归幂（s 版）", "titleEn": "Exercise 2: Fixing CC Errors: s Edition",
                "statement": (
                    "`ex2.s` 是一个用 `s0` 保存 `a0` 的递归幂函数，起始代码**停不下来**（跑不完，官方就是这么说的）。"
                    "找出调用约定错误并修好，让程序打印 `2^10 = 1024` 且官方检查器 0 违规。\n\n"
                    "只能**加行**，不能改已有的行。官方原文：*Think about why the program has an infinite loop, "
                    "and look for calling convention violations.*"
                ),
                "statementEn": "Fix the calling convention errors in ex2.s (recursive pow using s0) so the program terminates and prints the correct result.",
                "editable": ["ex2.s"], "focus": {"file": "ex2.s", "symbol": "ex2"},
                "tests": {"kind": "venus", "entry": "ex2.s", "cc": True, "output": EXPECTED["lab04/ex2"]},
                "hints": [
                    "注意 `sw s0 0(sp)` 存完 `sp` 没有动——这行是固定行，栈帧要靠你**加的行**开出来；"
                    "还要想想：`ex2` 里有 `jal`，`jal` 每次会覆盖哪个寄存器？递归函数不保存它会怎么样？",
                    "被 `jal` 覆盖的 `ra` 也必须保存：把帧开到装得下 `s0` 和 `ra`（固定行存的 `s0` 在旧栈顶，"
                    "新帧里放 `ra`），返回前先恢复 `ra`、还栈，再执行固定行 `lw s0 0(sp)`。",
                    "对称检查：进函数 `sp` 减多少、出函数加多少；每层递归的帧不能互相覆盖——固定行 `sw` 的位置在"
                    "你减 `sp` 之前，安排好帧大小让它不会撞到上一层的帧。",
                ],
                "knowledge": [
                    {"label": "第 12 讲：RISC-V 过程调用", "href": "/courses/cs61c/learn/lec12"},
                    {"label": "讨论课 5：RISC-V 调用约定", "href": "/courses/cs61c/learn/disc05"},
                ],
            },
            {
                "id": "cc-recursive-t", "title": "练习 3：递归幂（t 版）", "titleEn": "Exercise 3: Fixing CC Errors: t Edition",
                "statement": (
                    "`ex3.s` 是另一版递归幂：这版把 `a0` 存进 **`t0`**（调用者保存的寄存器）。起始代码同样停不下来。\n\n"
                    "对比练习 2 想清楚两个问题：这版少了什么保存动作（程序为什么停不下来）？"
                    "依赖 `t0` 跨调用跟依赖 `s0` 有什么不同（`t0` 是调用者保存——被调函数随时可以拿它用，"
                    "调用者想跨调用用它就得自己存）？修到程序打印 `2^10 = 1024` 且官方检查器 0 违规。只能加行。"
                ),
                "statementEn": "Fix ex3.s (recursive pow using t0): same ra problem, plus the caller-saved subtlety. Terminate, print 1024, and pass the official CC checker.",
                "editable": ["ex3.s"], "focus": {"file": "ex3.s", "symbol": "ex3"},
                "tests": {"kind": "venus", "entry": "ex3.s", "cc": True, "output": EXPECTED["lab04/ex3"]},
                "hints": [
                    "先解决停不下来：跟练习 2 一样，递归函数里 `jal` 会覆盖 `ra`——给它开一个栈帧保存。",
                    "这份代码每层的 `a0` 都是 2，所以就算 `t0` 被 deeper 层覆盖，结果也「碰巧对」；"
                    "调用约定的角度看，依赖调用者保存寄存器跨调用就是错的——想想怎么把 `t0` 也保住（加行存栈）。",
                    "两个修法都能过站内判题（程序对了 + 检查器干净）；把 `t0` 一起保存的写法在任何调用约定下都站得住。",
                ],
                "knowledge": [
                    {"label": "第 12 讲：RISC-V 过程调用", "href": "/courses/cs61c/learn/lec12"},
                    {"label": "讨论课 5：RISC-V 调用约定", "href": "/courses/cs61c/learn/disc05"},
                ],
            },
        ],
    },
    {
        "id": "lab07", "item": "lab07", "title": "实验 7：并行编程（SIMD 与 OpenMP）", "repoDir": "lab/lab07",
        "source": "https://cs61c.org/fa26/labs/lab07/",
        "intro": (
            "官方实验 7 讲数据级并行（SIMD）和线程级并行（OpenMP），收了 2 道能自动判对的题：\n\n"
            "- **练习 1**：在 `ex1.c` 里用 SSE 的 `__m128i` 内联函数实现 `sum_simd` 和 `sum_simd_unrolled`，"
            "官方测试 `ex1_test.c`（改编版）判三条求和是否和标量参考一致；\n"
            "- **练习 2**：在 `ex2.c` 里用 OpenMP 的 `critical`、`reduction` 和手动归约实现三个并行点积，"
            "官方测试 `ex2_test.c`（改编版）判正确性和对朴素版本的 2.5× 加速。\n\n"
            "**站内判题对官方测试的改编**（改动逐条写在测试文件顶部的注释里）：练习 1 去掉了官方的两条"
            "计时断言（在判题沙箱的 `gcc -O0` 下，标准的 SIMD 写法只有约 1.1× 加速，官方的 2× 门槛会"
            "误杀正确解；求和正确性检查全部保留，程序仍然自己打印各版本耗时，可以自己观察加速比）；"
            "练习 2 把重复次数从 60 降到 10、线程扫描封顶 16，并设置 `OMP_WAIT_POLICY=passive`"
            "（OpenMP 屏障默认自旋等待，会在短短的并行区间里烧光沙箱的 CPU 预算），"
            "官方的正确性检查和 2.5× 加速门全部保留。想在本地跑官方原版判分，见官方实验页面。\n\n"
            "`openmp_example.c` 是官方的 OpenMP「Hello World」演示，不是题。"
        ),
        "problems": [
            {
                "id": "simd-sums", "title": "练习 1：SIMD 条件求和", "titleEn": "Exercise 1: SIMD sums",
                "statement": (
                    "`ex1.c` 里有四个对 65546 个随机整数（0–255）求「大于 127 的元素之和」的函数："
                    "`sum` 和 `sum_unrolled` 是官方给好的标量参考（不要改），`sum_simd` 和 `sum_simd_unrolled`"
                    " 是你要实现的。用 128 位 SSE 向量（`__m128i`，一次处理 4 个 `int`）改写：\n\n"
                    "```c\n__m128i _127 = _mm_set1_epi32(127);  // 骨架里已备好：每 lane 一个 127\n// 你的循环体：装载 4 个数 → 和 127 比较 → 把符合条件的挑出来 → 累加进向量累加器\n```\n\n"
                    "`sum_simd_unrolled` 在同一循环里处理 **8 个**元素（两条向量通路），两个函数都要留好"
                    "**尾部处理**（65546 不是 4 和 8 的倍数）。`sum_simd_unrolled` 开头的 `_127` 只是个"
                    "提示向量——比较指令是「大于」而不是「大于等于」，想想用它和 `vals[i] >= 128` 的条件"
                    "怎么对上。\n\n"
                    "站内判题（改编自官方 `ex1_test.c`）：把你的两个函数和标量参考各跑一遍，**三条和必须完全一致**。"
                    "官方原版还要求 SIMD 至少比标量快 2×，这一条在站内沙箱上对标准写法不稳定，站内不判"
                    "（详见上方「站内判题对官方测试的改编」）；程序自己会打印每个版本的耗时，做完可以看看"
                    "自己的加速比。"
                ),
                "statementEn": (
                    "Implement sum_simd and sum_simd_unrolled in ex1.c using 128-bit SSE vectors (__m128i, 4 ints per "
                    "vector; 8 ints per iteration when unrolled), keeping a tail case for the 65546-element array. "
                    "The in-site (adapted) official test checks that both SIMD sums exactly match the scalar reference."
                ),
                "editable": ["ex1.c"], "focus": {"file": "ex1.c", "symbol": "sum_simd"},
                "tests": {"kind": "ctest", "testFiles": ["ex1_test.c"], "cflags": ["-std=c99", "-Wall", "-O0"],
                          "cases": [{"input": "", "output": "All tests Passed! Correct values were produced."}],
                          "compare": "contains"},
                "timeMs": 20000, "memoryMb": 512,
                "hints": [
                    "先用 `_mm_loadu_si128` 把 4 个 `int` 装进向量，再用 `_mm_cmpgt_epi32` 和 `_127` 比较——"
                    "注意它是严格大于，刚好对应「大于 127」即「≥ 128」。",
                    "比较得到的是全 1 / 全 0 的掩码向量：用 `_mm_and_si128` 把不符合的元素清成 0，"
                    "再 `_mm_add_epi32` 累加。循环结束后把累加器的 4 个 lane 存回普通 `int` 数组再求和。",
                    "尾部：`NUM_ELEMS = 65546 = 4×16386 + 2`，主循环 `i + 4 <= NUM_ELEMS` 走到 65544，"
                    "最后 2 个元素用普通标量代码补上。展开版同理（8 个一组，两套向量累加器）。",
                ],
                "knowledge": [
                    {"label": "第 31 讲：数据级并行（SIMD）", "href": "/courses/cs61c/learn/lec31"},
                    {"label": "第 30 讲：并行与性能", "href": "/courses/cs61c/learn/lec30"},
                ],
            },
            {
                "id": "openmp-dotp", "title": "练习 2：OpenMP 并行点积", "titleEn": "Exercise 2: OpenMP dot product",
                "statement": (
                    "`ex2.c` 给了朴素串行点积 `dotp_naive`（不要改），要实现三个并行版本：\n\n"
                    "1. `dotp_critical`：用 `#pragma omp critical` 保护累加；\n"
                    "2. `dotp_reduction`：用 `#pragma omp parallel for reduction(+:...)`；\n"
                    "3. `dotp_manual_reduction`：**不许**用 `reduction` 指令——每个线程先把各自的局部和"
                    "算进 `local_sum`（`#pragma omp for` 分派工作），再用 `critical` 把局部和合并进全局和。\n\n"
                    "站内判题（改编自官方 `ex2_test.c`）：三个版本都要和串行结果在 0.001 容差内一致，"
                    "且最快的 `reduction`、`manual_reduction` 相对单线程朴素版要有官方要求的 2.5× 加速"
                    "（沙箱有 32 个硬件线程，正确实现通常远超这个数）。`openmp_example.c` 是官方的"
                    " OpenMP 演示程序，编译运行看看就能理解线程是怎么启动的。"
                ),
                "statementEn": (
                    "Implement dotp_critical, dotp_reduction (with the reduction clause) and dotp_manual_reduction "
                    "(no reduction clause: per-thread local sums, merged under critical) in ex2.c. The adapted "
                    "official test checks each against the serial dot product and requires the official 2.5x "
                    "speedup over the naive single-threaded version."
                ),
                "editable": ["ex2.c"], "focus": {"file": "ex2.c", "symbol": "dotp_critical"},
                "tests": {"kind": "ctest", "testFiles": ["ex2_test.c"], "cflags": ["-std=gnu99", "-fopenmp"],
                          "cases": [{"input": "", "output": "Congrats! All dotp tests passed"}],
                          "compare": "contains"},
                "timeMs": 20000, "memoryMb": 512,
                "hints": [
                    "`critical` 版：循环本身放进 `#pragma omp parallel for`，累加那一行单独套 `#pragma omp critical`"
                    "——注意锁的粒度越细越慢，这是官方测试只扫 1 个线程的原因。",
                    "`reduction` 版：`reduction(+:global_sum)` 会让每个线程拿一个私有初值（0），"
                    "并行循环结束后 OpenMP 自动按合并规则加回全局变量。",
                    "手动归约：`#pragma omp parallel` 区块里先声明 `local_sum`，用 `#pragma omp for` 让线程瓜分"
                    "循环，区块末尾用 `#pragma omp critical` 把 `local_sum` 加到 `global_sum`——变量声明在 parallel "
                    "区块里面是私有的，这是关键。",
                ],
                "knowledge": [
                    {"label": "第 32 讲：线程级并行（OpenMP）", "href": "/courses/cs61c/learn/lec32"},
                    {"label": "第 33 讲：数据竞争与缓存一致性", "href": "/courses/cs61c/learn/lec33"},
                ],
            },
        ],
    },
    {
        "id": "cache-lab", "item": "lec29", "title": "缓存实验：分块矩阵转置（官方改编）", "repoDir": "lab/cache-lab",
        "semester": "sp22", "license": SP22_LICENSE, "_repo": SP22_REPO, "_sub": "lab07",
        "source": "https://github.com/61c-teach/sp22-lab-starter/tree/main/lab07",
        "intro": (
            "这是把 CS61C 2022 春季实验 7 的缓存练习（Exercise 3）改编成的站内作业，配第 29 讲"
            "「缓存分块」食用。`transpose.c` 里有官方的朴素转置做参考，你要实现"
            " `transpose_blocking`：把方阵按 `blocksize` 分块转置，让每个小块装进缓存、减少缓存缺失。\n\n"
            "**站内判题对官方测试的改编**（改动逐条写在 `test_transpose.c` 顶部的注释里）：官方在 n=12000"
            " 上测（要约 1.15 GB 内存，超出站内判题的内存上限），站内默认用 n=10000；官方的加速门是"
            "「比朴素版快至少 250 毫秒」（按更慢的机器校准，站内判题机上朴素版本来只要约 270 毫秒），"
            "站内改成相对门槛：分块版耗时不得超过朴素版的 75%（正确的 80×80 分块大约只要 40%）。"
            "**正确性检查原样保留**，另加一个 n=9973（不是块大小倍数）的用例，专查边界处理。\n\n"
            "官方实验里同一章还有两个不收进站内的练习：`cache.s`（手算缓存命中，纸笔题，见讨论课 10）和"
            "`matrixMultiply.c`（六种循环顺序的耗时对比演示，本地跑官方代码观察即可）。"
        ),
        "problems": [
            {
                "id": "transpose-blocking", "title": "分块转置 transpose_blocking", "titleEn": "Cache blocking: transpose_blocking",
                "statement": (
                    "实现 `transpose_blocking(int n, int blocksize, int *dst, int *src)`：和 `transpose_naive` 一样把"
                    " `src` 转置进 `dst`（都是 n×n 方阵、按行存储），但要按 `blocksize` 分块——外两层循环按块走，"
                    "块内两层循环处理小块。**不能假设 n 是块大小的倍数**：判题里有一个 n=9973、块大小 64 的用例，"
                    "边缘的碎块也要转置正确。\n\n"
                    "判题（改编自官方 `test_transpose.c`，`gcc -O3`）两个用例：\n\n"
                    "- n=10000、块 80：结果必须和朴素转置一致，且耗时要低于朴素版的 75%（正确分块约 40%）；\n"
                    "- n=9973、块 64：只查正确性。\n\n"
                    "想清楚为什么分块更快：朴素转置读 `src` 按行（命中）、写 `dst` 按列（每步跨一整行，"
                    "直接映射缓存里反复互相踢），分块后读写都局限在一个小块里。"
                ),
                "statementEn": (
                    "Implement transpose_blocking(n, blocksize, dst, src): block-wise matrix transpose matching the "
                    "naive result, without assuming n is a multiple of blocksize. The adapted official test checks "
                    "correctness on n=10000/bs=80 (plus a relative speedup gate) and on n=9973/bs=64."
                ),
                "editable": ["transpose.c"], "focus": {"file": "transpose.c", "symbol": "transpose_blocking"},
                "tests": {"kind": "ctest", "testFiles": ["test_transpose.c"],
                          "cflags": ["-ggdb", "-Wall", "-pedantic", "-std=gnu99", "-O3"],
                          "cases": [{"input": "", "output": "Speedup sufficient", "args": []},
                                    {"input": "", "output": "Speedup sufficient", "args": ["9973", "64"]}],
                          "compare": "contains"},
                "timeMs": 20000, "memoryMb": 1024,
                "hints": [
                    "外两层循环 `i`、`j` 每次加一个 `blocksize`，块内两层 `ii`、`jj` 从块起点走到"
                    "「块起点 + blocksize」和 n 的较小者。",
                    "块内的下标换算和朴素版完全一样：`dst[jj + ii * n] = src[ii + jj * n]`——只是循环的层次变了。",
                    "n=9973、块 64：每行 9973/64 = 155.8 个块，最右和最下的碎块只有几十列/行，"
                    "边界条件用「min(i + blocksize, n)」这类夹紧写法最不容易错。",
                ],
                "knowledge": [
                    {"label": "第 29 讲：缓存分块", "href": "/courses/cs61c/learn/lec29"},
                    {"label": "第 28 讲：缓存优化", "href": "/courses/cs61c/learn/lec28"},
                ],
            },
        ],
    },
]


def fetch():
    """把官方起始代码仓库取到缓存（没有就 clone，有就拉最新）。"""
    os.makedirs(CACHE, exist_ok=True)
    if not os.path.exists(os.path.join(REPO, ".git")):
        subprocess.run(["git", "clone", "--depth", "1", STARTER, REPO], check=True)
    else:
        subprocess.run(["git", "-C", REPO, "pull", "-q"], check=False)
    if not os.path.exists(os.path.join(SP22_REPO, ".git")):
        subprocess.run(["git", "clone", "--depth", "1", SP22_STARTER, SP22_REPO], check=True)
    for url, dest in PROJ_REPOS.values():
        if not os.path.exists(os.path.join(dest, ".git")):
            subprocess.run(["git", "clone", "--depth", "1", url, dest], check=True)


def collect_tree(root):
    """收一个整目录（PROJ_DIRS）：文件全收，跳过本地跑官方测试生成的 -out 文件和缓存。"""
    out = {}
    for base, _dirs, names in os.walk(root):
        for name in names:
            rel = os.path.relpath(os.path.join(base, name), root).replace(os.sep, "/")
            if name == "__pycache__" or rel.startswith("__pycache__/") or rel.endswith("-out.snk") or rel.endswith(".pyc"):
                continue
            out[rel] = False
    return out


def proj_assignments():
    """两个大项目：题面来自 content/oj/sources/cs61c/<项目>.json，判题接线在这里。"""
    out = []
    for pid in ("proj1", "proj2"):
        src = json.load(open(os.path.join(ROOT, "content/oj/sources/cs61c", f"{pid}.json"), encoding="utf8"))
        problems = []
        for p in src["problems"]:
            entry = {
                "id": p["id"], "title": p["title"], "titleEn": p.get("titleEn"),
                "statement": p["statement"], "statementEn": p.get("statementEn"),
                "hints": p["hints"], "knowledge": p["knowledge"],
            }
            kind, langs = PROBLEM_META[f"{pid}/{p['id']}"]
            entry.update(kind=kind, languages=langs, timeMs=5000)
            if pid == "proj1":
                entry["editable"] = ["src/game.c", "src/snake.c"]
                if p["id"] == "main-snake":
                    # 官方集成测试：21 对 in/ref .snk，走官方支持的 --stdin 模式逐个比输出
                    repo = PROJ_REPOS["proj1"][1]
                    names = sorted({n[:-7] for n in os.listdir(os.path.join(repo, "tests")) if n.endswith("-in.snk")})
                    cases = [{"input": open(os.path.join(repo, "tests", f"{n}-in.snk"), encoding="utf8").read(),
                              "output": open(os.path.join(repo, "tests", f"{n}-ref.snk"), encoding="utf8").read(),
                              "args": ["--stdin"]} for n in names]
                    entry["tests"] = {"kind": "ctest", "testFiles": ["src/snake_utils.c"], "cflags": SNEK_CFLAGS,
                                      "cases": cases, "compare": "exact"}
                    entry["timeMs"] = 20000
                else:
                    # 官方单元测试二进制按 Makefile 不含 snake.c（两个 main 冲突）、也不单独编 game.c
                    # （unit_tests.c 里 #include "game.c"，单独编会出现重复定义）
                    entry["tests"] = {"kind": "ctest", "testFiles": ["src/snake_utils.c", "src/unit_tests.c", "src/asserts.c"],
                                      "exclude": ["src/snake.c", "src/game.c"], "cflags": SNEK_CFLAGS,
                                      "compare": "contains" if p["id"] != "free-game" else "exact",
                                      "cases": [{"input": "", "output": SNEK_M_EXPECTED if p["id"] == "free-game" else SNEK_UNIT[p["id"]],
                                                 "args": ["-m"] if p["id"] == "free-game" else []}]}
            else:
                cls, time_ms, editable = PROJ2_OTEST[p["id"]]
                entry["editable"] = editable
                entry["tests"] = {"kind": "otest", "command": ["python3", "-m", "unittest", *cls.split(" ")],
                                  "venus": "tools/venus.jar"}
                entry["timeMs"] = time_ms
                if p["id"] == "classify":
                    # 官方框架给 Venus 传 --maxsteps -1（不限步数），Venus 每步留几 KB 状态，
                    # 分类网络一次前向几十万步，要给足内存（schema 上限 1024 MB）
                    entry["memoryMb"] = 1024
            problems.append(entry)
        out.append({"id": pid, "item": pid, "title": src["title"], "repoDir": PROJ_META[pid]["repoDir"],
                    "source": PROJ_META[pid]["source"], "intro": src["intro"], "problems": problems})
    return out


def main():
    fetch()
    for a in ASSIGNMENTS + proj_assignments():
        d = os.path.join(OUT, a["id"])
        os.makedirs(os.path.join(d, "files"), exist_ok=True)
        files = dict(FILES.get(a["id"]) or PROJ_FILES.get(a["id"]) or {})
        for extra_dir in PROJ_DIRS.get(a["id"], []):
            files.update({f"{extra_dir}/{rel}": editable for rel, editable in collect_tree(os.path.join(PROJ_REPOS[a["id"]][1], extra_dir)).items()})
        # 源仓库和子目录：默认 fa26 实验骨架，个别作业用 _repo/_sub 覆盖（cache-lab 用 sp22）
        if a["id"].startswith("lab") or "_repo" in a:
            repo = a.get("_repo", REPO)
            sub = a.get("_sub", ("lab" + a["id"][-2:]) if a["id"].startswith("lab") else "")
        else:
            repo = PROJ_REPOS[a["id"]][1]
            sub = ""
        adapt = ADAPTED_TESTS.get(a["id"], {})
        for rel, _editable in files.items():
            src_path = os.path.join(repo, sub, rel)
            dst = os.path.join(d, "files", rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if rel.endswith(".bin"):
                open(dst, "wb").write(open(src_path, "rb").read())
            else:
                content = open(src_path, encoding="utf8", newline="\n").read()
                if rel in adapt:
                    content = adapt[rel](content)
                open(dst, "w", encoding="utf8", newline="\n").write(content)
        doc = {
            "format": "hiana-assignment@1", "course": "cs61c", "id": a["id"], "title": a["title"],
            "semester": a.get("semester", "fa26"), "language": "zh", "source": a["source"],
            "license": a.get("license", LICENSE),
            "item": a["item"], "repoDir": a["repoDir"], "intro": a["intro"],
            "problems": [dict(p, kind=PROBLEM_META[f"{a['id']}/{p['id']}"][0], languages=PROBLEM_META[f"{a['id']}/{p['id']}"][1]) for p in a["problems"]]
            if a["id"] in FILES else a["problems"],
        }
        open(os.path.join(d, "assignment.json"), "w", encoding="utf8").write(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
        print(f"cs61c/{a['id']}: {len(a['problems'])} 题，起始文件 {len(files)} 个")


if __name__ == "__main__":
    main()
