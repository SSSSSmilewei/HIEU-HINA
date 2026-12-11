"""生成 content/oj/assignments/cs61b/（UC Berkeley CS61B sp26 作业包，一道官方题 = 一道 OJ 题）。

用法（在仓库根目录）：
    python3 scripts/oj/cs61b.py            # 从缓存生成（缺骨架会先 clone）
数据来源（缓存在 .staging/course-cache/cs61b/，不进仓库）：
- 官方起始代码与测试：Berkeley-CS61B/skeleton-sp26（sp26 骨架仓库，JUnit 5 + Truth）。
- 收齐「有真官方本地测试」的作业：hw01、hw02（io 判，官方页面的期望输出）、hw03、hw06、hw08、
  hw09、proj0、proj3、proj4a、proj4c/4d（JUnit；一道官方题 = 一个官方测试类或一组测试方法，
  「类名#方法名」筛选）。判不了的（proj1/proj2 双端队列的本地测试是全注释模板、真判分在
  Gradescope；hw04 在 PrairieLearn；hw05/07/10 理论；proj4b 设计文档；proj5 BYOW）写进各
  作业包说明，按素材政策（PRD hiana-oj-v3 决定 21）回退旧学期的事等负责人拍板。
- 中文题面在 content/oj/sources/cs61b/<作业>.json（与 CS61A 的中文翻译源同一地位），
  生成时和测试/可改文件的接线合并。
- proj4 的数据文件来自官方 Data 页（sp26.datastructur.es/proj4/proj4-data/ 的 Google Drive
  压缩包，缓存在 .staging/course-cache/cs61b/data-extracted-{ngrams,wordnet}/data/）；
  只带官方测试实际用的**小**文件（≤8MB，超仓库单文件上限的大文件对应用例不判、写进说明）。
- 学员要从零新建的文件（hw06 的 BSTMap.java、proj4cd 的 WordNet.java）站内给最小桩，
  标注「站内脚手架」，学员在桩上实现。
- 参考解不进仓库（.staging/course-cache/cs61b/solutions*/），用于逐题验证 AC。
"""

import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../.."))
CACHE = os.path.join(ROOT, ".staging/course-cache/cs61b")
SKEL = os.path.join(CACHE, "skeleton-sp26")
OUT = os.path.join(ROOT, "content/oj/assignments/cs61b")
SOURCES = os.path.join(ROOT, "content/oj/sources/cs61b")
SKELETON_REPO = "https://github.com/Berkeley-CS61B/skeleton-sp26.git"
LICENSE = "题目、起始代码与测试 © UC Berkeley CS61B 课程组（2026 春季，Berkeley-CS61B/skeleton-sp26），仅供协会内部学习交流；中文题面 海纳协会"
# proj1/proj2 的判题测试来自 sp24 官方公开仓库（sp26 的本地测试是全注释模板、真判分不公开），如实写明
LICENSE_SP24 = ("题目与起始代码 © UC Berkeley CS61B 课程组（2026 春季，Berkeley-CS61B/skeleton-sp26）；"
                "判题测试（PreconditionTest、ArrayDeque61BPreconditionTest、MaxArrayDeque61BTest）"
                "© UC Berkeley CS61B 课程组（2024 春季，Berkeley-CS61B/skeleton-sp24，站内仅调整了一行 import 以适配目录结构）。"
                "仅供协会内部学习交流；中文题面 海纳协会")

# 官方骨架里的文件：路径 → 学员可否编辑（tests/、官方支撑代码一律只读）
FILES = {
    "hw01": {"src/Arithmetic.java": True, "tests/ArithmeticTest.java": False},
    "hw02": {"src/StarTriangle5.java": True, "src/StarTriangleN.java": True,
             "src/PrintIndexed.java": True, "src/DoubleUp.java": True},
    "hw03": {"src/IntList.java": True, "src/IntListMystery.java": True,
             "tests/IntListRequiredTests.java": False, "tests/IntListOptionalTests.java": False},
    "hw06": {"src/Map61B.java": False, "src/ULLMap.java": False,
             "tests/TestBSTMap.java": False, "tests/TestBSTMapExtra.java": False,
             "tests/StringUtils.java": False},
    "hw08": {"src/hashmap/Map61B.java": False, "src/hashmap/MyHashMap.java": True, "src/hashmap/ULLMap.java": False,
             "tests/hashmap/MyHashMapFactory.java": False, "tests/hashmap/TestMyHashMap.java": False,
             "tests/hashmap/TestMyHashMapExtra.java": False, "tests/hashmap/TestMyHashMapBuckets.java": False},
    "hw09": {"src/RedBlackTree.java": True, "tests/TestRedBlackTree.java": False},
    "proj0": {"src/Direction.java": False, "src/ParticleFlavor.java": False,
              "src/Particle.java": True, "src/ParticleSimulator.java": True,
              "tests/TestParticle.java": False, "tests/TestParticleSimulator.java": False},
    "proj3": {"src/Percolation.java": True, "tests/PercolationTest.java": False},
    "proj4a": {"src/main/Main.java": False, "src/main/NGramMap.java": True, "src/main/TimeSeries.java": True,
               "src/browser/NgordnetQuery.java": False, "src/browser/NgordnetQueryHandler.java": False,
               "src/browser/NgordnetServer.java": False, "src/browser/Plotter.java": False,
               "src/demo/DummyHistoryHandler.java": False, "src/demo/DummyHistoryTextHandler.java": False,
               "src/demo/FileReadDemo.java": False, "src/demo/PlotDemo.java": False,
               "tests/TimeSeriesTest.java": False, "tests/NGramMapTest.java": False},
    "proj4cd": {"src/main/AutograderBuddy.java": True, "src/main/HyponymsHandler.java": True, "src/main/NGramMap.java": True,
                "src/browser/NgordnetQuery.java": False, "src/browser/NgordnetQueryHandler.java": False,
                "tests/TestOneWordK0Hyponyms.java": False, "tests/TestMultiWordK0Hyponyms.java": False},
    # proj1/proj2：sp26 官方骨架里的文件（本地测试是全注释模板，真判分在 Gradescope 不公开）。
    # 真测试回退到 sp24 的官方公开测试，见 SP24_TESTS。
    "proj1": {"src/Deque61B.java": False, "tests/LinkedListDeque61BTest.java": False},
    "proj2": {"src/Deque61B.java": False, "tests/ArrayDeque61BTest.java": False},
}

# proj4 的官方数据文件（缓存在 data-extracted-*，包里放 data/ 下；超过 8MB 的文件收不进公开仓库）
DATA = {
    "proj4a": [("data-extracted-ngrams", "word_history_size3.csv"), ("data-extracted-ngrams", "word_history_size4.csv"),
               ("data-extracted-ngrams", "word_history_eecs.csv"), ("data-extracted-ngrams", "year_history.csv")],
    "proj4cd": [("data-extracted-ngrams", "word_history_eecs.csv"), ("data-extracted-ngrams", "year_history.csv"),
                ("data-extracted-ngrams", "word_history_size3.csv"),
                ("data-extracted-wordnet", "synsets_eecs.txt"), ("data-extracted-wordnet", "hyponyms_eecs.txt"),
                ("data-extracted-wordnet", "synsets_size16.txt"), ("data-extracted-wordnet", "hyponyms_size16.txt")],
}

# proj1/proj2 的真测试：sp24 学期官方公开的用例（sp26 的本地测试是全注释模板、真判分不公开）。
# 作业 id → [(包内路径, skeleton-sp24 里的路径, 适配)]；适配 "drop-deque-import" 删掉 `import deque.…;`
# 一行（站内把类放在默认包，sp24 的 proj1c 用了 deque 包）。
SP24_REPO = "https://github.com/Berkeley-CS61B/skeleton-sp24.git"
SP24_TESTS = {
    "proj1": [("tests/PreconditionTest.java", "proj1a/tests/PreconditionTest.java", None)],
    "proj2": [
        ("tests/ArrayDeque61BPreconditionTest.java", "proj1b/tests/ArrayDeque61BPreconditionTest.java", None),
        ("tests/MaxArrayDeque61BTest.java", "proj1c/tests/MaxArrayDeque61BTest.java", "drop-deque-import"),
    ],
}

# 学员要从零新建的文件（站内给最小桩，题面里标注「站内脚手架」）
STUBS = {
    "hw06/src/BSTMap.java": '''public class BSTMap<K extends Comparable<K>, V> implements Map61B<K, V> {
    // 站内脚手架：官方要求学员从零创建这个文件。在下面按官方作业说明实现每个方法。

    @Override
    public void put(K key, V value) {
        throw new UnsupportedOperationException();
    }

    @Override
    public V get(K key) {
        throw new UnsupportedOperationException();
    }

    @Override
    public boolean containsKey(K key) {
        throw new UnsupportedOperationException();
    }

    @Override
    public int size() {
        throw new UnsupportedOperationException();
    }

    @Override
    public void clear() {
        throw new UnsupportedOperationException();
    }

    @Override
    public V remove(K key) {
        throw new UnsupportedOperationException();
    }
}
''',
    "proj4cd/src/main/WordNet.java": '''package main;

/** 站内脚手架：4C 的设计由你决定（官方要求学员自己建图相关类）。在下面按官方作业说明实现。 */
public class WordNet {
}
''',
    "proj1/src/LinkedListDeque61B.java": '''/**
 * 站内脚手架：官方要求学员从零创建这个文件（官方 sp26 小项目 1）。
 * 官方硬性要求：泛型类；恰好一个内部类（节点，不能再有类型参数，数据字段用外层泛型）；
 * 严格双向链接；除节点和基本类型外无其他字段；只有无参构造。
 * 在下面按官方项目说明实现（推荐循环哨兵），实现完删掉这些 throw。
 */
public class LinkedListDeque61B<T> implements Deque61B<T> {

    @Override
    public void addFirst(T x) {
        throw new UnsupportedOperationException();
    }

    @Override
    public void addLast(T x) {
        throw new UnsupportedOperationException();
    }

    @Override
    public java.util.List<T> toList() {
        throw new UnsupportedOperationException();
    }

    @Override
    public boolean isEmpty() {
        throw new UnsupportedOperationException();
    }

    @Override
    public int size() {
        throw new UnsupportedOperationException();
    }

    @Override
    public T getFirst() {
        throw new UnsupportedOperationException();
    }

    @Override
    public T getLast() {
        throw new UnsupportedOperationException();
    }

    @Override
    public T removeFirst() {
        throw new UnsupportedOperationException();
    }

    @Override
    public T removeLast() {
        throw new UnsupportedOperationException();
    }

    @Override
    public T get(int index) {
        throw new UnsupportedOperationException();
    }

    @Override
    public T getRecursive(int index) {
        throw new UnsupportedOperationException();
    }
}
''',
    "proj2/src/ArrayDeque61B.java": '''/**
 * 站内脚手架：官方要求学员从零创建这个文件（官方 sp26 小项目 2）。
 * 官方硬性要求：泛型类；循环数组（建议 Object[] 存、取出转型）；除基本类型和 Object[] 外
 * 无其他字段；容量从 8 起步；使用率低于 25% 时减半（不低于 16）。
 * 在下面按官方项目说明实现，实现完删掉这些 throw。
 */
public class ArrayDeque61B<T> implements Deque61B<T> {

    @Override
    public void addFirst(T x) {
        throw new UnsupportedOperationException();
    }

    @Override
    public void addLast(T x) {
        throw new UnsupportedOperationException();
    }

    @Override
    public java.util.List<T> toList() {
        throw new UnsupportedOperationException();
    }

    @Override
    public boolean isEmpty() {
        throw new UnsupportedOperationException();
    }

    @Override
    public int size() {
        throw new UnsupportedOperationException();
    }

    @Override
    public T getFirst() {
        throw new UnsupportedOperationException();
    }

    @Override
    public T getLast() {
        throw new UnsupportedOperationException();
    }

    @Override
    public T removeFirst() {
        throw new UnsupportedOperationException();
    }

    @Override
    public T removeLast() {
        throw new UnsupportedOperationException();
    }

    @Override
    public T get(int index) {
        throw new UnsupportedOperationException();
    }

    @Override
    public T getRecursive(int index) {
        throw new UnsupportedOperationException();
    }
}
''',
    "proj2/src/MaxArrayDeque61B.java": '''import java.util.Comparator;

/**
 * 站内脚手架：sp24 官方项目 1C 的 MaxArrayDeque61B（站内并入小项目 2）。
 * 官方要求：构造时接收一个 Comparator；max() 用构造时的比较器返回当前最大元素（空表返回 null）；
 * max(Comparator<T> c) 用给定比较器覆盖。在下面实现，实现完删掉这些 throw。
 */
public class MaxArrayDeque61B<T> extends ArrayDeque61B<T> {

    public MaxArrayDeque61B(Comparator<T> c) {
    }

    public T max() {
        throw new UnsupportedOperationException();
    }

    public T max(Comparator<T> c) {
        throw new UnsupportedOperationException();
    }
}
''',
}

# hw02 的官方期望输出：官方页面展示的运行结果，由站内参考解本机实跑核对过
HW02_EXPECTED = {
    "star-triangle-5": "    *\n   **\n  ***\n ****\n*****\n",
    "star-triangle-n": "      *\n     **\n    ***\n   ****\n  *****\n ******\n*******\n",
    "print-indexed": "h4e3l2l1o0\nc2a1t0\n",
    "double-up": "hheelllloo\nccaatt\n",
}

# 新作业的判题接线：题目 id → tests、可改文件、focus、kind、timeMs。题面在 SOURCES 里。
WIRING = {
    "hw02": {
        "repoDir": "hw/hw02", "source": "https://sp26.datastructur.es/homeworks/hw02/",
        "problems": {
            "star-triangle-5": {"kind": "function", "file": "src/StarTriangle5.java", "symbol": "starTriangle5"},
            "star-triangle-n": {"kind": "function", "file": "src/StarTriangleN.java", "symbol": "starTriangle"},
            "print-indexed": {"kind": "function", "file": "src/PrintIndexed.java", "symbol": "printIndexed"},
            "double-up": {"kind": "function", "file": "src/DoubleUp.java", "symbol": "doubleUp"},
        },
    },
    "hw06": {
        "repoDir": "hw/hw06", "source": "https://sp26.datastructur.es/homeworks/hw06/",
        "problems": {
            "bstmap": {"kind": "function", "tests": {"kind": "junit", "classes": ["TestBSTMap"]}, "file": "src/BSTMap.java"},
            "bstmap-optional": {"kind": "function", "tests": {"kind": "junit", "classes": ["TestBSTMapExtra"]}, "file": "src/BSTMap.java"},
        },
    },
    "hw08": {
        "repoDir": "hw/hw08", "source": "https://sp26.datastructur.es/homeworks/hw08/",
        "problems": {
            "my-hash-map": {"kind": "function", "tests": {"kind": "junit", "classes": ["hashmap.TestMyHashMap", "hashmap.TestMyHashMapBuckets"]}, "file": "src/hashmap/MyHashMap.java"},
            "my-hash-map-optional": {"kind": "function", "tests": {"kind": "junit", "classes": ["hashmap.TestMyHashMapExtra"]}, "file": "src/hashmap/MyHashMap.java"},
        },
    },
    "hw09": {
        "repoDir": "hw/hw09", "source": "https://sp26.datastructur.es/homeworks/hw09/",
        "problems": {
            "flip-colors": {"kind": "function", "tests": {"kind": "junit", "classes": ["TestRedBlackTree#testInsertFlipColor"]}, "file": "src/RedBlackTree.java", "symbol": "flipColors"},
            "rotations": {"kind": "function", "tests": {"kind": "junit", "classes": ["TestRedBlackTree#testBasicRotateRight", "TestRedBlackTree#testInsertRotateLeft", "TestRedBlackTree#testInsertRotateRight"]}, "file": "src/RedBlackTree.java", "symbol": "rotateRight"},
            "insert": {"kind": "function", "tests": {"kind": "junit", "classes": ["TestRedBlackTree#testInsertSimple", "TestRedBlackTree#testInsertAllFixes", "TestRedBlackTree#testInsertUpwardPropagation", "TestRedBlackTree#testLeftMostInsertion"]}, "file": "src/RedBlackTree.java", "symbol": "insert"},
        },
    },
    "proj0": {
        "repoDir": "proj/proj0", "source": "https://sp26.datastructur.es/projects/proj0/",
        "problems": {
            "color": {"kind": "function", "tests": {"kind": "junit", "classes": ["TestParticle#testColor"]}, "file": "src/Particle.java", "symbol": "color"},
            "move-into": {"kind": "function", "tests": {"kind": "junit", "classes": ["TestParticle#testMoveInto"]}, "file": "src/Particle.java", "symbol": "moveInto"},
            "fall": {"kind": "function", "tests": {"kind": "junit", "classes": ["TestParticle#testFall"]}, "file": "src/Particle.java", "symbol": "fall"},
            "action-gravity": {"kind": "function", "tests": {"kind": "junit", "classes": ["TestParticleSimulator#testFallVisual", "TestParticleSimulator#testBarrierDoesntFall", "TestParticleSimulator#testTick_updatesParticlesBottomUp", "TestParticleSimulator#testConstructor_initializesEmptyGrid_usingIndices", "TestParticleSimulator#testValidIndex"]}, "file": "src/Particle.java", "symbol": "action"},
            "flow": {"kind": "function", "tests": {"kind": "junit", "classes": ["TestParticle#testFlow", "TestParticleSimulator#testTickWithFlow", "TestParticleSimulator#testFallingWaterDoesNotFlow"]}, "file": "src/Particle.java", "symbol": "flow"},
            "grow": {"kind": "function", "tests": {"kind": "junit", "classes": ["TestParticleSimulator#testGrow", "TestParticle#testGrow"]}, "file": "src/Particle.java"},
            "lifespan": {"kind": "function", "tests": {"kind": "junit", "classes": ["TestParticleSimulator#testLifeSpan"]}, "file": "src/Particle.java", "extra": ["src/ParticleSimulator.java"]},
            "burn": {"kind": "function", "tests": {"kind": "junit", "classes": ["TestParticleSimulator#testBurn"]}, "file": "src/Particle.java", "symbol": "burn"},
        },
    },
    "proj3": {
        "repoDir": "proj/proj3", "source": "https://sp26.datastructur.es/projects/proj3/",
        "problems": {
            "percolation": {"kind": "function", "tests": {"kind": "junit", "classes": ["PercolationTest#basicTest", "PercolationTest#oneByOneTest"]}, "file": "src/Percolation.java", "symbol": "Percolation"},
        },
    },
    "proj4a": {
        "repoDir": "proj/proj4a", "source": "https://sp26.datastructur.es/proj4/proj4a/", "timeMs": 8000,
        "problems": {
            "time-series": {"kind": "function", "tests": {"kind": "junit", "classes": ["TimeSeriesTest"]}, "file": "src/main/TimeSeries.java"},
            "ngram-map": {"kind": "function", "tests": {"kind": "junit", "classes": ["NGramMapTest#testCountHistory", "NGramMapTest#testOnShortFile"]}, "file": "src/main/NGramMap.java", "extra": ["src/main/TimeSeries.java"]},
        },
    },
    "proj4cd": {
        "repoDir": "proj/proj4cd", "source": "https://sp26.datastructur.es/proj4/proj4c/", "timeMs": 8000, "item": "proj4c",
        "problems": {
            "hyponyms-k0-single": {"kind": "function", "tests": {"kind": "junit", "classes": ["TestOneWordK0Hyponyms"]}, "file": "src/main/HyponymsHandler.java", "extra": ["src/main/AutograderBuddy.java", "src/main/WordNet.java"]},
            "hyponyms-k0-multi": {"kind": "function", "tests": {"kind": "junit", "classes": ["TestMultiWordK0Hyponyms"]}, "file": "src/main/HyponymsHandler.java", "extra": ["src/main/AutograderBuddy.java", "src/main/WordNet.java"]},
        },
    },
    # proj1/proj2：sp26 骨架 + sp24 官方公开真测试（见 SP24_TESTS；sp26 的本地测试是全注释模板）。
    "proj1": {
        "repoDir": "proj/proj1", "source": "https://sp26.datastructur.es/projects/proj1/", "timeMs": 8000,
        "problems": {
            "linked-list-deque": {"kind": "function", "tests": {"kind": "junit", "classes": ["PreconditionTest"]}, "file": "src/LinkedListDeque61B.java"},
        },
    },
    "proj2": {
        "repoDir": "proj/proj2", "source": "https://sp26.datastructur.es/projects/proj2/", "timeMs": 8000,
        "problems": {
            "array-deque": {"kind": "function", "tests": {"kind": "junit", "classes": ["ArrayDeque61BPreconditionTest"]}, "file": "src/ArrayDeque61B.java"},
            "max-array-deque": {"kind": "function", "tests": {"kind": "junit", "classes": ["MaxArrayDeque61BTest"]}, "file": "src/MaxArrayDeque61B.java", "extra": ["src/ArrayDeque61B.java"]},
        },
    },
}

ASSIGNMENTS = [
    {
        "id": "hw01", "item": "hw01", "title": "作业 1：算术练习", "repoDir": "hw/hw01",
        "source": "https://sp26.datastructur.es/homeworks/hw01",
        "intro": (
            "这是第一份 Java 作业，也是第一次用站内作业台：左边是题目，右边是编辑器，"
            "改完点「提交」，官方测试会一个方法一个方法地判给你看。\n\n"
            "官方 sp26 的作业 1 本来是环境配置（装 git、IntelliJ、Java），站内环境是现成的，这部分跳过；"
            "作业里的编程内容是修好 `Arithmetic.java` 的 `sum`。官方测试 `ArithmeticTest` 有两个测试方法，"
            "站内按官方题拆成两道：`product` 是官方写好的示范（读代码 + 第一次提交），`sum` 才是要动手改的。\n\n"
            "想在自己电脑上配本地环境（git、IntelliJ）再看官方原文。"
        ),
        "problems": [
            {
                "id": "product", "title": "product：官方示范", "titleEn": "Arithmetic.product (worked example)",
                "statement": (
                    "官方骨架 `src/Arithmetic.java` 里，`product` 已经**写对了**——它是这道作业的示范，不用改。\n\n"
                    "这道题的任务是：\n\n"
                    "1. 读一遍 `product` 的实现和官方测试 `ArithmeticTest.testProduct`（4 条断言，含负数和 0 的用例）；\n"
                    "2. 什么都不改，直接点「提交」，看官方测试怎么一个用例一个用例地判。\n\n"
                    "这也是第一次走通「打开作业台 → 提交 → 看结果」的流程。"
                ),
                "statementEn": (
                    "In the official skeleton `src/Arithmetic.java`, `product` is **already written correctly** — it "
                    "is the worked example for this assignment and needs no changes.\n\nYour task in this problem:\n\n1. "
                    "Read the implementation of `product` and the official test `ArithmeticTest.testProduct` (4 "
                    "assertions, including negative and zero cases);\n2. Without changing anything, click \"Submit\" "
                    "and watch how the official test judges one case at a time.\n\nThis is also the first time you "
                    "complete the flow of \"open the assignment workbench → submit → read the result\"."
                ),
                "editable": ["src/Arithmetic.java"],
                "focus": {"file": "src/Arithmetic.java", "symbol": "product"},
                "tests": {"kind": "junit", "classes": ["ArithmeticTest#testProduct"]},
                "timeMs": 4000,
                "hints": [
                    "这道题不用写代码。点开右边的 tests/ArithmeticTest.java，看 testProduct 验证了哪些输入（正数、负数、0）。",
                    "提交后结果区会列出官方测试的每个用例；全过（AC）就完成了这道题。",
                    "唯一会判错的情况：把本来就对的 product 改坏了。改坏了就还原成 `return a * b;`。",
                ],
                "knowledge": [
                    {"label": "第 1 讲：欢迎来到 61B，Java 入门", "href": "/courses/cs61b/learn/lec01"},
                    {"label": "第 4 讲：测试", "href": "/courses/cs61b/learn/lec04"},
                ],
            },
            {
                "id": "sum", "title": "sum：修好故意的 bug", "titleEn": "Arithmetic.sum (fix the bug)",
                "statement": (
                    "官方骨架 `src/Arithmetic.java` 里，`sum` 是**故意写错的**（现在返回的是乘积）。"
                    "把 `sum` 修对，让官方测试 `ArithmeticTest.testSum` 全部通过：\n\n"
                    "- `sum(int a, int b)` 要返回两个整数的**和**，对零和负数都要成立（官方测试里有负数用例）。\n\n"
                    "文件里官方自带的 `main`（从标准输入读两个数再打印）不用动；`product` 也不用改（它在上一道题里已经判过）。\n\n"
                    "官方原文：*Edit the code in Arithmetic.java so that the tests pass.*"
                ),
                "statementEn": (
                    "In the official skeleton `src/Arithmetic.java`, `sum` is **deliberately written wrong** (it "
                    "currently returns the product). Fix `sum` so that the official test `ArithmeticTest.testSum` "
                    "passes in full:\n\n- `sum(int a, int b)` must return the **sum** of the two integers, and it must "
                    "hold for zero and negative numbers too (the official test has negative cases).\n\nThe official "
                    "`main` in the file (which reads two numbers from standard input and prints them) needs no "
                    "change; neither does `product` (it was already judged in the previous problem).\n\nOfficial text: "
                    "*Edit the code in Arithmetic.java so that the tests pass.*"
                ),
                "editable": ["src/Arithmetic.java"],
                "focus": {"file": "src/Arithmetic.java", "symbol": "sum"},
                "tests": {"kind": "junit", "classes": ["ArithmeticTest#testSum"]},
                "timeMs": 4000,
                "hints": [
                    "先读官方测试 testSum 的 5 条断言：5+6、5+(-6)、0+(-6)、6+(-6)、(-5)+(-5)——负数也要对。",
                    "现在 `return a * b;` 才错；加法用什么运算符？",
                    "改成 `return a + b;` 后提交，5 条断言全过。别动 product 和 main。",
                ],
                "knowledge": [
                    {"label": "第 1 讲：欢迎来到 61B，Java 入门", "href": "/courses/cs61b/learn/lec01"},
                    {"label": "第 4 讲：测试", "href": "/courses/cs61b/learn/lec04"},
                ],
            },
        ],
    },
    {
        "id": "hw03", "item": "hw03", "title": "作业 3：IntList", "repoDir": "hw/hw03",
        "source": "https://sp26.datastructur.es/homeworks/hw03",
        "intro": (
            "官方作业 3 的三个 Task 各对应站内一道题，每道题只判它自己的官方测试方法：\n\n"
            "- **Task 1**：写递归方法 `IntList.incrRecursiveDestructive`（`src/IntList.java`）；\n"
            "- **Task 2、3**：用调试器（站内用「自己跑一遍、打印观察」代替 IntelliJ 调试器）找出"
            "`IntListMystery` 链表里**最先加入的五个数**和**第 500 个加入的数**，把观察到的值填进返回值"
            "（`src/IntListMystery.java`）。\n\n"
            "官方没有给测试的部分：`IntList` 的三个选做方法（官方标注 optional，`tests/IntListOptionalTests.java` "
            "是空模板）站内不判，可以自己练手。\n\n"
            "官方作业里的调试器练习（断点、条件断点）在本机 IntelliJ 里做最有感觉，站内做不了交互式调试，"
            "可以照官方原文在本地配好环境再练。"
        ),
        "problems": [
            {
                "id": "incr-recursive-destructive", "title": "Task 1：incrRecursiveDestructive", "titleEn": "Task 1: incrRecursiveDestructive",
                "statement": (
                    "实现 `IntList.incrRecursiveDestructive(IntList L, int x)`（`src/IntList.java`）：\n\n"
                    "- 返回一条「每个元素都加了 x」的链表；\n"
                    "- **就地修改**原来的链表（不许用 `new`）；\n"
                    "- 用**递归**实现（官方测试会同时检查返回值和原链表都变对了）。\n\n"
                    "官方原文：*Returns an IntList identical to L, but with each element incremented by x. "
                    "Modifies the original list. You are not allowed to use \\\"new\\\" in this method.*"
                ),
                "statementEn": (
                    "Implement `IntList.incrRecursiveDestructive(IntList L, int x)` in `src/IntList.java`:\n\n- return "
                    "a list in which every element has had x added to it;\n- **modify the original list in place** "
                    "(you are not allowed to use `new`);\n- implement it **recursively** (the official test checks "
                    "both the returned list and the original list).\n\nOfficial text: *Returns an IntList identical to "
                    "L, but with each element incremented by x. Modifies the original list. You are not allowed to "
                    "use \"new\" in this method.*"
                ),
                "editable": ["src/IntList.java"],
                "focus": {"file": "src/IntList.java", "symbol": "incrRecursiveDestructive"},
                "tests": {"kind": "junit", "classes": ["IntListRequiredTests#testIncrRecursiveDestructive"]},
                "timeMs": 4000,
                "hints": [
                    "基本情况：`L == null` 时返回 `null`。否则先把 `L.first` 加上 x（这就是「就地修改」）。",
                    "递归处理 `L.rest`，把返回的链表接回 `L.rest`，然后返回 `L` 本身——从头到尾没有 new。",
                    "两行核心：`L.first += x; L.rest = incrRecursiveDestructive(L.rest, x); return L;`（空表判断在前）。",
                ],
                "knowledge": [
                    {"label": "第 5 讲：包、递归与 IntList", "href": "/courses/cs61b/learn/lec05"},
                ],
            },
            {
                "id": "mystery-first-five", "title": "Task 2：最先加入的五个数", "titleEn": "Task 2: First Five Numbers",
                "statement": (
                    "官方的 `IntListMystery.mystery()` 用固定随机种子（829）生成一条 1000 个数的链表。"
                    "补上 `firstFiveNumbers()`：返回这条链表**最先加入的五个数**（一个 `int[5]`，按加入顺序）。\n\n"
                    "官方的做法是用调试器在生成过程里观察；站内没有交互式调试器，做法一样，只是换成「自己生成、打印观察」：\n\n"
                    "- 照抄 `mystery()` 的生成代码（同样的 `Random(829)`、同样的 `nextInt(0, 800)`、同样往前拼接），"
                    "在 `main` 里生成同一条链表；\n"
                    "- 打印出最先加入的五个数（提示：链表是**往前拼接**的，最先加入的数在链表**尾部**）；\n"
                    "- 把观察到的值填进 `firstFiveNumbers()` 的返回值，这个方法里不要再调用 `mystery()`。\n\n"
                    "官方测试只校验这五个数的和与乘积，不看你的过程；官方自动判分系统才校验每个数，站内跟官方测试同一口径。"
                ),
                "statementEn": (
                    "The official `IntListMystery.mystery()` generates a list of 1000 numbers with a fixed random "
                    "seed (829). Complete `firstFiveNumbers()`: return the **first five numbers added** to this list "
                    "(an `int[5]`, in insertion order).\n\nThe official approach is to observe the generation with a "
                    "debugger; the station has no interactive debugger, so the approach is the same except that it "
                    "becomes \"generate the list yourself and observe with prints\":\n\n- copy the generation code of "
                    "`mystery()` (the same `Random(829)`, the same `nextInt(0, 800)`, the same front-insertion) and "
                    "generate the same list in `main`;\n- print out the first five numbers added (hint: the list is "
                    "built by **prepending**, so the numbers added first end up at the **tail**);\n- fill the values "
                    "you observed into the return value of `firstFiveNumbers()`; do not call `mystery()` again "
                    "inside this method.\n\nThe official test only checks the sum and the product of these five "
                    "numbers, not your process; the official autograder is what checks each number, and the station "
                    "follows the same scope as the official test."
                ),
                "editable": ["src/IntListMystery.java"],
                "focus": {"file": "src/IntListMystery.java", "symbol": "firstFiveNumbers"},
                "tests": {"kind": "junit", "classes": ["IntListRequiredTests#testFirstFiveNumbers"]},
                "timeMs": 4000,
                "hints": [
                    "别手算 1000 个随机数：照抄 mystery() 的循环（new Random(829)，nextInt(0, 800)，循环 1000 次），在 main 里生成同一条链表。",
                    "往前拼接（L = new IntList(nextInt, L)）意味着第 1 个加入的数最后在链表尾部；沿 rest 走到底，最后五个元素就是最先加入的五个数（顺序要倒回来：最先加入的在前）。",
                    "打印链表最后五个元素，按加入顺序填进 return new int[]{a, b, c, d, e};——填完把打印用的 main 还原或留着都行，测试不跑 main。",
                ],
                "knowledge": [
                    {"label": "第 5 讲：包、递归与 IntList", "href": "/courses/cs61b/learn/lec05"},
                ],
            },
            {
                "id": "mystery-middle", "title": "Task 3：第 500 个加入的数", "titleEn": "Task 3: Middle Number",
                "statement": (
                    "同一条 mystery 链表（固定种子 829，1000 个数）。补上 `middleNumber()`：返回**第 500 个加入**的数"
                    "（一个 `int`）。\n\n"
                    "做法跟 Task 2 一样：自己生成同一条链表，想清楚「第 500 个加入的数」落在链表的哪个位置"
                    "（往前拼接 ⇒ 第 k 个加入的数在从头数第 1000−k 个），把它打印出来，把观察到的值填进返回值。"
                    "这个方法里不要再调用 `mystery()`。\n\n"
                    "官方测试只校验这个数对 7、11、13、31、37 的余数；官方自动判分系统才校验数值本身，站内跟官方测试同一口径。"
                ),
                "statementEn": (
                    "The same mystery list (fixed seed 829, 1000 numbers). Complete `middleNumber()`: return the "
                    "**500th number added** (an `int`).\n\nThe approach is the same as in Task 2: generate the same "
                    "list yourself, work out where the \"500th number added\" sits in the list (with prepending, the "
                    "k-th number added is the (1000−k)-th counted from the head), print it out, and fill the "
                    "observed value into the return value. Do not call `mystery()` again inside this method.\n\nThe "
                    "official test only checks this number's remainders modulo 7, 11, 13, 31 and 37; the official "
                    "autograder is what checks the value itself, and the station follows the same scope as the "
                    "official test."
                ),
                "editable": ["src/IntListMystery.java"],
                "focus": {"file": "src/IntListMystery.java", "symbol": "middleNumber"},
                "tests": {"kind": "junit", "classes": ["IntListRequiredTests#testMiddleNumber"]},
                "timeMs": 4000,
                "hints": [
                    "第 k 个加入的数 = 从链表头数第 (1000 − k) 个元素（下标从 0 开始）；第 500 个加入的数就是下标 500 的元素。",
                    "在 main 里生成链表后，沿 rest 走 500 步（或写成循环数下标），打印那个元素。",
                    "把观察到的值填进 return 语句；两个 Mystery 方法都填好后，整份作业的官方测试就都过了。",
                ],
                "knowledge": [
                    {"label": "第 5 讲：包、递归与 IntList", "href": "/courses/cs61b/learn/lec05"},
                ],
            },
        ],
    },
]


def fetch():
    """把官方骨架仓库取到缓存（没有就 clone，有就拉最新）。"""
    os.makedirs(CACHE, exist_ok=True)
    if not os.path.exists(os.path.join(SKEL, ".git")):
        subprocess.run(["git", "clone", "--depth", "1", SKELETON_REPO, SKEL], check=True)
    else:
        subprocess.run(["git", "-C", SKEL, "pull", "-q"], check=False)
    sp24 = os.path.join(CACHE, "skeleton-sp24")
    if not os.path.exists(os.path.join(sp24, ".git")):
        subprocess.run(["git", "clone", "--depth", "1", SP24_REPO, sp24], check=True)


def new_assignments():
    """8 份新作业：题面来自 content/oj/sources/cs61b/<作业>.json，判题接线来自 WIRING。"""
    out = []
    for aid, wiring in WIRING.items():
        src = json.load(open(os.path.join(SOURCES, f"{aid}.json"), encoding="utf8"))
        problems = []
        for p in src["problems"]:
            w = wiring["problems"][p["id"]]
            tests = {"kind": "io", "cases": [{"input": "", "output": HW02_EXPECTED[p["id"]]}]} if p["id"] in HW02_EXPECTED else w["tests"]
            problems.append({
                "id": p["id"], "title": p["title"], "titleEn": p.get("titleEn"),
                "kind": w["kind"], "languages": ["java"],
                "statement": p["statement"], "statementEn": p.get("statementEn"),
                "editable": [w["file"], *w.get("extra", [])], **({"focus": {"file": w["file"], "symbol": w["symbol"]}} if w.get("symbol") else {}),
                "tests": tests, "timeMs": wiring.get("timeMs", 4000),
                "hints": p["hints"], "knowledge": p["knowledge"],
            })
        out.append({
            "id": aid, "item": wiring.get("item", aid), "title": src["title"], "repoDir": wiring["repoDir"],
            "source": wiring["source"], "intro": src["intro"], "problems": problems,
        })
    return out


def main():
    if not os.path.exists(os.path.join(SKEL, ".git")):
        fetch()
    for a in ASSIGNMENTS + new_assignments():
        d = os.path.join(OUT, a["id"])
        os.makedirs(os.path.join(d, "files"), exist_ok=True)
        for rel in FILES[a["id"]]:
            dst = os.path.join(d, "files", rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "w", encoding="utf8", newline="").write(open(os.path.join(SKEL, a["id"], rel), encoding="utf8").read())
        for dst_rel, src_rel, adapt in SP24_TESTS.get(a["id"], []):
            src = open(os.path.join(CACHE, "skeleton-sp24", src_rel), encoding="utf8").read()
            if adapt == "drop-deque-import":
                src = re.sub(r"^import deque\.[^;\n]+;\n", "", src, flags=re.M)
            dst = os.path.join(d, "files", dst_rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "w", encoding="utf8", newline="").write(src)
        for cache_dir, name in DATA.get(a["id"], []):
            dst = os.path.join(d, "files", "data", name)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "w", encoding="utf8", newline="").write(open(os.path.join(CACHE, cache_dir, "data", name), encoding="utf8").read())
        for stub_rel, stub in STUBS.items():
            aid, _, rel_path = stub_rel.partition("/")
            if aid != a["id"]:
                continue
            dst = os.path.join(d, "files", rel_path)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "w", encoding="utf8", newline="").write(stub)
        doc = {
            "format": "hiana-assignment@1", "course": "cs61b", "id": a["id"], "title": a["title"],
            "semester": "sp26", "language": "zh", "source": a["source"],
            "license": LICENSE_SP24 if a["id"] in SP24_TESTS else LICENSE,
            "item": a["item"], "repoDir": a["repoDir"], "intro": a["intro"],
            "problems": [dict(p, languages=["java"], kind="function") if "kind" not in p else p for p in a["problems"]],
        }
        open(os.path.join(d, "assignment.json"), "w", encoding="utf8").write(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
        n_files = len(FILES[a["id"]]) + len(DATA.get(a["id"], [])) + len(SP24_TESTS.get(a["id"], [])) \
            + sum(1 for s in STUBS if s.startswith(a["id"] + "/"))
        print(f"cs61b/{a['id']}: {len(a['problems'])} 题，起始文件 {n_files} 个")


if __name__ == "__main__":
    main()
