# -*- coding: utf-8 -*-
"""生成 content/oj/assignments/cs188/（UC Berkeley CS188 sp26 官方项目 1、2，一道官方题 = 一道 OJ 题）。

用法（在仓库根目录）：
    python3 scripts/oj/cs188.py          # 从缓存生成两个作业包

数据来源（缓存在 .staging/cs188-cache/，不进仓库）：
- 官方起始代码：inst.eecs.berkeley.edu/~cs188/sp26/assets/projects/search.zip 与 multiagent.zip
  （已解压到 .staging/cs188-cache/proj-search/search/ 与 proj-multiagent/multiagent/，
  含官方 test_cases/：.test 是题面与配置、.solution 是官方公开的判分阈值，原样保留）。
- 题面英文原文：.staging/cs188-cache/sp26-proj1.html / sp26-proj2.html（sp26 官方项目页）。
- 判题：tests.kind = "otest"。files/ 里额外打包 hiana_runner.py（本脚本写入）：判题沙箱里
  `/usr/bin/python3 hiana_runner.py qN` 运行官方 autograder.py -q qN --no-graphics，
  解析官方 `Question qX: a/b` 与 `Total: a/b` 行，满分（且总分 > 0）才退出 0 = AC；
  官方输出（含 FAIL 详情）原样带给学员。官方 autograder 的依赖机制保留：
  -q q5 先判 q2、-q q6 / q7 先判 q4（Total 含依赖题的分数）。
- 参考解在 .staging/cs188-refs/（不进公开仓库），逐题本地 autograder 满分 + 真judge 服务
  AC / 骨架 WA 双向验证（2026-12-11）。
- sp26 的 q9（项目 1）/ q6（项目 2）是 Gradescope 上填的 AI 使用反思表单，站内不收，intro 里说明。
"""

import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../.."))
CACHE = os.path.join(ROOT, ".staging/cs188-cache")
OUT = os.path.join(ROOT, "content/oj/assignments/cs188")

LICENSE = ("题目、起始代码与测试 © UC Berkeley CS188（2026 春季），仅供协会内部学习交流；中文翻译 海纳协会")

# 判题包装脚本：官方 autograder.py 无论得分多少都退出 0，必须由它映射成「退出码 0 = AC」。
RUNNER = '''#!/usr/bin/env python3
"""海纳判题包装脚本：跑官方 autograder.py 的单题，把官方总分映射成进程退出码。

用法：python3 hiana_runner.py <题号>   （如 python3 hiana_runner.py q1）

官方 autograder.py 无论得分多少都退出 0，判题服务要求「退出码 0 = 通过」，
所以由本脚本代为转译：解析输出里的 `Question qX: a/b` 与最后的 `Total: a/b`，
当且仅当 Total 达到满分（a >= b 且 b > 0）时退出 0；q7 的官方附加分（5/4）会让
满分解得到 a > b，同样算过。其余（含崩溃、超时、缺 Total 行）退出 1。
官方 autograder 的完整输出（含 FAIL 详情）原样带给学员。
"""
import re
import subprocess
import sys

TIMEOUT_SECONDS = 900


def main() -> int:
    if len(sys.argv) != 2 or not re.fullmatch(r"q\\d+", sys.argv[1]):
        print("用法：python3 hiana_runner.py <题号>，题号形如 q1、q2 …", file=sys.stderr)
        return 1
    question = sys.argv[1]
    cmd = [sys.executable, "autograder.py", "-q", question, "--no-graphics"]
    try:
        proc = subprocess.run(
            cmd, cwd=".", timeout=TIMEOUT_SECONDS,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
    except subprocess.TimeoutExpired as e:
        print("官方 autograder 超过 %d 秒仍未跑完，判为超时。" % TIMEOUT_SECONDS)
        partial = e.stdout or b""
        if isinstance(partial, bytes):
            partial = partial.decode("utf-8", errors="replace")
        sys.stdout.write(partial)
        return 1
    except Exception as e:  # autograder.py 缺失等异常
        print("官方 autograder 无法运行：%s" % e)
        return 1

    output = proc.stdout.decode("utf-8", errors="replace")
    sys.stdout.write(output)
    sys.stdout.flush()

    per_question = re.findall(r"^Question (q\\d+): (\\d+)/(\\d+)\\s*$", output, re.M)
    if per_question:
        summary = ", ".join("%s:%s/%s" % (q, a, b) for q, a, b in per_question)
        print("\\n[HIANA] 各题得分：%s" % summary)
    else:
        print("\\n[HIANA] 输出里没有可解析的得分行（autograder 可能崩溃了）。")
        return 1

    total = re.findall(r"^Total: (\\d+)/(\\d+)\\s*$", output, re.M)
    if not total:
        print("[HIANA] 没有找到 Total 行，判为未通过。")
        return 1
    got, full = int(total[-1][0]), int(total[-1][1])
    ok = got >= full and full > 0
    print("[HIANA] 总分：%d/%d，%s" % (got, full, "通过" if ok else "未通过"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
'''

# ---------- 讲义链接（content/courses/cs188 的教科书页面 id） ----------

K = {
    "agents": ("1.1 智能体", "/courses/cs188/learn/tb-1-1"),
    "state": ("1.2 状态空间与搜索问题", "/courses/cs188/learn/tb-1-2"),
    "uninformed": ("1.3 无信息搜索", "/courses/cs188/learn/tb-1-3"),
    "informed": ("1.4 有信息搜索", "/courses/cs188/learn/tb-1-4"),
    "games": ("3.1 博弈", "/courses/cs188/learn/tb-3-1"),
    "minimax": ("3.2 极大极小算法", "/courses/cs188/learn/tb-3-2"),
    "expectimax": ("3.3 期望极大", "/courses/cs188/learn/tb-3-3"),
}


def knowledge(*keys):
    return [{"label": K[k][0], "href": K[k][1]} for k in keys]


def problem(qid, title, title_en, difficulty, statement, statement_en, focus_file,
            focus_symbol, command_qid, time_ms, hints, know, tags):
    return {
        "id": qid,
        "title": title,
        "titleEn": title_en,
        "kind": "project",
        "languages": ["python"],
        "difficulty": difficulty,
        "statement": statement,
        "statementEn": statement_en,
        "editable": ["search.py", "searchAgents.py"],
        "focus": {"file": focus_file, "symbol": focus_symbol},
        "tests": {"kind": "otest", "command": ["/usr/bin/python3", "hiana_runner.py", command_qid]},
        "timeMs": time_ms,
        "hints": hints,
        "knowledge": know,
        "tags": tags,
    }


# ======================================================================
# 项目 1：搜索（search.zip，q1–q8；官方 q9 是 Gradescope 表单，站内不收）
# ======================================================================

PROJ1_INTRO = """这个项目里，你的吃豆人要在迷宫世界里找路：既要走到指定位置，也要高效地收集豆子。你将实现一组**通用搜索算法**（DFS、BFS、UCS、A*），把它们接到吃豆人的各种场景上，再亲手设计两个新的搜索问题（四角问题、吃豆问题）和配套的启发函数。

**站内怎么提交判题**

- 左侧题目按官方题号 q1–q8 排列，你在编辑器里改 `search.py` 和 `searchAgents.py`（其余文件只读），改完点「提交」。
- 判题就是官方命令 `python autograder.py -q <题号> --no-graphics`：站内的 `hiana_runner.py` 在判题沙箱里运行官方 autograder，把官方完整输出（含每个测试的 FAIL 详情）带回给你；官方总分满分才算 AC。
- **官方 autograder 有依赖机制**：提交 q5 会先判 q2，提交 q6、q7 会先判 q4，依赖题的分数计入 Total。所以请按 q1→q8 顺序做，前序题没 AC，后面的题也 AC 不了（这是官方设计的，不是 bug）。

**官方命令对照**（想在本机跑官方代码时用；站内判题不需要）：

```bash
python autograder.py -q q1                # 只判某一题
python autograder.py -q q1 --no-graphics  # 无图形界面（站内判题同款）
python pacman.py -l mediumMaze -p SearchAgent  # 本地图形界面看吃豆人跑
```

**建议**：一题一提交。q1–q4 是四种搜索算法，写法非常相似，先把 DFS 写对再照葫芦画瓢；q5 起要自己设计状态表示，q6、q7 的启发函数有扩展节点数分级计分，拿满分要动点脑筋。官方 q9（AI 使用反思）是 Gradescope 上的表单，站内不收。"""

P1_Q1_EN = """In `searchAgents.py`, you'll find a fully implemented `SearchAgent`, which plans out a path through Pacman's world and then executes that path step-by-step. The search algorithms for formulating a plan are not implemented – that's your job.

First, test that the `SearchAgent` is working correctly by running:

```bash
python pacman.py -l tinyMaze -p SearchAgent -a fn=tinyMazeSearch
```

The command above tells the `SearchAgent` to use `tinyMazeSearch` as its search algorithm, which is implemented in `search.py`. Pacman should navigate the maze successfully.

Now it's time to write full-fledged generic search functions to help Pacman plan routes! Pseudocode for the search algorithms you'll write can be found in the lecture slides. Remember that a search node must contain not only a state but also the information necessary to reconstruct the path (plan) which gets to that state.

**Important note:** All of your search functions need to return a list of actions that will lead the agent from the start to the goal. These actions all have to be legal moves (valid directions, no moving through walls).

**Important note:** Make sure to use the `Stack`, `Queue` and `PriorityQueue` data structures provided to you in `util.py`! These data structure implementations have particular properties which are required for compatibility with the autograder.

**Hint:** Each algorithm is very similar. Algorithms for DFS, BFS, UCS, and A* differ only in the details of how the fringe is managed. So, concentrate on getting DFS right and the rest should be relatively straightforward. Indeed, one possible implementation requires only a single generic search method which is configured with an algorithm-specific queuing strategy. (Your implementation need not be of this form to receive full credit.)

Implement the depth-first search (DFS) algorithm in the `depthFirstSearch` function in `search.py`. To make your algorithm complete, write the graph search version of DFS, which avoids expanding any already visited states.

Your code should quickly find a solution for:

```bash
python pacman.py -l tinyMaze -p SearchAgent
python pacman.py -l mediumMaze -p SearchAgent
python pacman.py -l bigMaze -z .5 -p SearchAgent
```

The Pacman board will show an overlay of the states explored, and the order in which they were explored (brighter red means earlier exploration). Is the exploration order what you would have expected? Does Pacman actually go to all the explored squares on his way to the goal?

**Hint:** If you use a `Stack` as your data structure, the solution found by your DFS algorithm for `mediumMaze` should have a length of 130 (provided you push successors onto the fringe in the order provided by getSuccessors; you might get 246 if you push them in the reverse order). Is this a least cost solution? If not, think about what depth-first search is doing wrong.

**Grading:** Please run the below command to see if your implementation passes all the autograder test cases.

```bash
python autograder.py -q q1
```"""

P1_Q1 = """在 `searchAgents.py` 里有一个已经写好的 `SearchAgent`：它先规划一条穿过吃豆人世界的路径，再一步步执行。真正用来规划的搜索算法还没实现——这就是你的任务。

先跑下面这条命令，确认 `SearchAgent` 本身工作正常：

```bash
python pacman.py -l tinyMaze -p SearchAgent -a fn=tinyMazeSearch
```

它让 `SearchAgent` 用 `search.py` 里已经实现的 `tinyMazeSearch` 当搜索算法，吃豆人应该能顺利走出迷宫。

接下来写真正的通用搜索函数，帮吃豆人规划路线！算法伪代码在课程幻灯片里。记住：一个搜索节点除了状态之外，还要带上能重建整条路径（规划）的全部信息。

**注意**：所有搜索函数都要返回一个**动作列表**，能从起点一步步走到目标；每个动作都必须合法（方向有效、不穿墙）。

**注意**：一定要用 `util.py` 提供的 `Stack`、`Queue` 和 `PriorityQueue`！这些数据结构的特定性质是 autograder 兼容性要求的。

**提示**：四个算法非常相似——DFS、BFS、UCS、A* 的区别只在边缘（fringe）的管理细节上。先把 DFS 写对，其余应水到渠成。一种写法是只写一个通用搜索方法、配不同算法的排队策略（不这样写也能拿满分）。

在 `search.py` 的 `depthFirstSearch` 里实现深度优先搜索（DFS）。为了让算法**完备**，请写**图搜索**版本：不扩展任何已访问过的状态。

你的代码应该能很快解决下面三个迷宫：

```bash
python pacman.py -l tinyMaze -p SearchAgent
python pacman.py -l mediumMaze -p SearchAgent
python pacman.py -l bigMaze -z .5 -p SearchAgent
```

（本地图形界面）棋盘上会叠加显示探索过的格子及顺序（越红越早）。探索顺序和你预想的一样吗？吃豆人走到目标时真会经过所有探索过的格子吗？

**提示**：如果你用 `Stack`，DFS 在 `mediumMaze` 上找到的解长度应为 130（前提是按 `getSuccessors` 给出的顺序压栈；反着压可能得到 246）。这是代价最小的解吗？如果不是，想想 DFS 哪里做得不对。

**判题**：`python autograder.py -q q1`（站内提交即自动运行）。"""

P1_Q2_EN = """Implement the breadth-first search (BFS) algorithm in the `breadthFirstSearch` function in `search.py`. Again, write a graph search algorithm that avoids expanding any already visited states. Test your code the same way you did for depth-first search.

```bash
python pacman.py -l mediumMaze -p SearchAgent -a fn=bfs
python pacman.py -l bigMaze -p SearchAgent -a fn=bfs -z .5
```

Does BFS find a least cost solution? If not, check your implementation.

**Hint:** If Pacman moves too slowly for you, try the option –frameTime 0.

**Note:** If you've written your search code generically, your code should work equally well for the eight-puzzle search problem without any changes.

```bash
python eightpuzzle.py
```

**Grading:** Please run the below command to see if your implementation passes all the autograder test cases.

```bash
python autograder.py -q q2
```"""

P1_Q2 = """在 `search.py` 的 `breadthFirstSearch` 里实现广度优先搜索（BFS）。同样要写避免扩展已访问状态的**图搜索**版本，测试方法和上一题一样。

```bash
python pacman.py -l mediumMaze -p SearchAgent -a fn=bfs
python pacman.py -l bigMaze -p SearchAgent -a fn=bfs -z .5
```

BFS 找到的是代价最小的解吗？如果不是，检查你的实现。

**提示**：嫌吃豆人走得慢可以加 `--frameTime 0`。

**注意**：如果你的搜索代码写得足够通用，它应该不加修改就能直接解决八数码问题。

```bash
python eightpuzzle.py
```

**判题**：`python autograder.py -q q2`（站内提交即自动运行）。"""

P1_Q3_EN = """While BFS will find a fewest-actions path to the goal, we might want to find paths that are "best" in other senses. Consider `mediumDottedMaze` and `mediumScaryMaze`.

By changing the cost function, we can encourage Pacman to find different paths. For example, we can charge more for dangerous steps in ghost-ridden areas or less for steps in food-rich areas, and a rational Pacman agent should adjust its behavior in response.

Implement the uniform-cost graph search algorithm in the `uniformCostSearch` function in `search.py`. We encourage you to look through `util.py` for some data structures that may be useful in your implementation. You should now observe successful behavior in all three of the following layouts, where the agents below are all UCS agents that differ only in the cost function they use (the agents and cost functions are written for you):

```bash
python pacman.py -l mediumMaze -p SearchAgent -a fn=ucs
python pacman.py -l mediumDottedMaze -p StayEastSearchAgent
python pacman.py -l mediumScaryMaze -p StayWestSearchAgent
```

**Note:** You should get very low and very high path costs for the `StayEastSearchAgent` and `StayWestSearchAgent` respectively, due to their exponential cost functions (see `searchAgents.py` for details).

**Grading:** Please run the below command to see if your implementation passes all the autograder test cases.

```bash
python autograder.py -q q3
```"""

P1_Q3 = """BFS 找的是**步数最少**的路径，但「最好」还可以有别的标准。看看 `mediumDottedMaze` 和 `mediumScaryMaze` 这两张图。

通过改变**代价函数**，可以让吃豆人偏好不同的路线：比如给鬼怪出没的格子定更高的代价、给食物丰富的格子定更低的代价，理性的吃豆人应该随之改变行为。

在 `search.py` 的 `uniformCostSearch` 里实现**一致代价**图搜索算法。建议翻翻 `util.py`，里面可能有对实现有用的数据结构。下面三条命令都应该成功（三个都是 UCS 智能体，只是代价函数不同——智能体和代价函数都替你写好了）：

```bash
python pacman.py -l mediumMaze -p SearchAgent -a fn=ucs
python pacman.py -l mediumDottedMaze -p StayEastSearchAgent
python pacman.py -l mediumScaryMaze -p StayWestSearchAgent
```

**注意**：`StayEastSearchAgent` 和 `StayWestSearchAgent` 的代价函数是指数型的（细节见 `searchAgents.py`），前者的路径代价应该非常低、后者非常高。

**判题**：`python autograder.py -q q3`（站内提交即自动运行）。"""

P1_Q4_EN = """Implement A* graph search in the empty function `aStarSearch` in `search.py`. A* takes a heuristic function as an argument. Heuristics take two arguments: a state in the search problem (the main argument), and the problem itself (for reference information). The `nullHeuristic` heuristic function in `search.py` is a trivial example.

You can test your A* implementation on the original problem of finding a path through a maze to a fixed position using the Manhattan distance heuristic (implemented already as `manhattanHeuristic` in `searchAgents.py`).

```bash
python pacman.py -l bigMaze -z .5 -p SearchAgent -a fn=astar,heuristic=manhattanHeuristic
```

You should see that A* finds the optimal solution slightly faster than uniform cost search (about 549 vs. 620 search nodes expanded in our implementation, but ties in priority may make your numbers differ slightly). What happens on `openMaze` for the various search strategies?

**Grading:** Please run the below command to see if your implementation passes all the autograder test cases.

```bash
python autograder.py -q q4
```"""

P1_Q4 = """在 `search.py` 的空函数 `aStarSearch` 里实现 A* 图搜索。A* 接受一个**启发函数**作为参数；启发函数接受两个参数：搜索问题的状态（主参数）和问题本身（供参考）。`search.py` 里的 `nullHeuristic` 是一个最简单的例子。

先用已经替你写好的曼哈顿距离启发（`searchAgents.py` 的 `manhattanHeuristic`），在最初的「走迷宫到定点」问题上测试你的 A*：

```bash
python pacman.py -l bigMaze -z .5 -p SearchAgent -a fn=astar,heuristic=manhattanHeuristic
```

你应该能看到 A* 比一致代价搜索稍快地找到最优解（我们的实现大约扩展 549 个节点对 UCS 的 620 个，优先级并列可能让你的数字略有出入）。在 `openMaze` 上各种搜索策略的表现又如何？

**判题**：`python autograder.py -q q4`（站内提交即自动运行）。"""

P1_Q5_EN = """The real power of A* will only be apparent with a more challenging search problem. Now, it's time to formulate a new problem and design a heuristic for it.

In corner mazes, there are four dots, one in each corner. Our new search problem is to find the shortest path through the maze that touches all four corners (whether the maze actually has food there or not). Note that for some mazes like `tinyCorners`, the shortest path does not always go to the closest food first! Hint: the shortest path through `tinyCorners` takes 28 steps.

**Note:** Make sure to complete Question 2 before working on Question 5, because Question 5 builds upon your answer for Question 2.

Implement the `CornersProblem` search problem in `searchAgents.py`. You will need to choose a state representation that encodes all the information necessary to detect whether all four corners have been reached. Now, your search agent should solve:

```bash
python pacman.py -l tinyCorners -p SearchAgent -a fn=bfs,prob=CornersProblem
python pacman.py -l mediumCorners -p SearchAgent -a fn=bfs,prob=CornersProblem
```

To receive full credit, you need to define an abstract state representation that does not encode irrelevant information (like the position of ghosts, where extra food is, etc.). In particular, do not use a Pacman `GameState` as a search state. Your code will be very, very slow if you do (and also wrong).

An instance of the `CornersProblem` class represents an entire search problem, not a particular state. Particular states are returned by the functions you write, and your functions return a data structure of your choosing (e.g. tuple, set, etc.) that represents a state.

Furthermore, while a program is running, remember that many states simultaneously exist, all on the queue of the search algorithm, and they should be independent of each other. In other words, you should not have only one state for the entire `CornersProblem` object; your class should be able to generate many different states to provide to the search algorithm.

**Hint 1:** The only parts of the game state you need to reference in your implementation are the starting Pacman position and the location of the four corners.

**Hint 2:** When coding up `getSuccessors`, make sure to add children to your successors list with a cost of 1.

Our implementation of `breadthFirstSearch` expands just under 2000 search nodes on `mediumCorners`. However, heuristics (used with A* search) can reduce the amount of searching required.

**Grading:** Please run the below command to see if your implementation passes all the autograder test cases.

```bash
python autograder.py -q q5
```"""

P1_Q5 = """A* 的真正威力要靠更有挑战性的搜索问题才能显现。现在轮到你亲手**表述一个新的搜索问题**了。

四角迷宫（corner maze）的四个角各有一个豆子。新问题是：找一条**触及全部四个角**的最短路径（不管那里是不是真有食物）。注意：有些图（比如 `tinyCorners`）的最短路径并不总是先去最近的食物！提示：`tinyCorners` 的最短路径要 28 步。

**注意**：官方判题有依赖——做这题前先完成第 2 题（BFS），因为本题直接用到你的 BFS；站内提交 q5 时也会先判 q2。

在 `searchAgents.py` 里实现 `CornersProblem` 搜索问题。你要选择一个**状态表示**，把「四个角是否都已到达」所必需的信息全部编码进去。写完后你的搜索智能体应该能解：

```bash
python pacman.py -l tinyCorners -p SearchAgent -a fn=bfs,prob=CornersProblem
python pacman.py -l mediumCorners -p SearchAgent -a fn=bfs,prob=CornersProblem
```

想拿满分，状态表示必须是**抽象**的：不能包含无关信息（鬼怪位置、其他食物等）。特别地，**不要**拿吃豆人的 `GameState` 当搜索状态——那样写会非常非常慢（而且是错的）。

`CornersProblem` 类的一个实例代表整个搜索问题，而不是某个具体状态。具体状态由你写的函数返回，返回的数据结构（元组、集合等）由你自己决定。

另外，程序运行时搜索队列里同时存在**很多**状态，它们要彼此独立。换句话说：不能整个 `CornersProblem` 只有一个状态；你的类要能源源不断生成不同的状态交给搜索算法。

**提示 1**：实现里只需要用到游戏状态的两样东西：吃豆人的起点位置、四个角的坐标（构造函数里已存好）。

**提示 2**：写 `getSuccessors` 时，后继的步代价记得是 1。

我们的 BFS 实现在 `mediumCorners` 上扩展略少于 2000 个节点；配上启发函数（A* 搜索）能大幅减少搜索量（下一题做这件事）。

**判题**：`python autograder.py -q q5`（站内提交即自动运行，会先判依赖题 q2）。"""

P1_Q6_EN = """**Note:** Make sure to complete Question 4 before working on Question 6, because Question 6 builds upon your answer for Question 4.

Implement a non-trivial, consistent heuristic for the `CornersProblem` in `cornersHeuristic`.

```bash
python pacman.py -l mediumCorners -p AStarCornersAgent -z 0.5
```

Note: `AStarCornersAgent` is a shortcut for

```bash
-p SearchAgent -a fn=aStarSearch,prob=CornersProblem,heuristic=cornersHeuristic
```

**Admissibility vs. Consistency:** Remember, heuristics are just functions that take search states and return numbers that estimate the cost to a nearest goal. More effective heuristics will return values closer to the actual goal costs. To be admissible, the heuristic values must be lower bounds on the actual shortest path cost to the nearest goal (and non-negative). To be consistent, it must additionally hold that if an action has cost c, then taking that action can only cause a drop in heuristic of at most c.

Remember that admissibility isn't enough to guarantee correctness in graph search – you need the stronger condition of consistency. However, admissible heuristics are usually also consistent, especially if they are derived from problem relaxations. Therefore it is usually easiest to start out by brainstorming admissible heuristics. Once you have an admissible heuristic that works well, you can check whether it is indeed consistent, too. The only way to guarantee consistency is with a proof. However, inconsistency can often be detected by verifying that for each node you expand, its successor nodes are equal or higher in f-value. Moreover, if UCS and A* ever return paths of different lengths, your heuristic is inconsistent. This stuff is tricky!

**Non-Trivial Heuristics:** The trivial heuristics are the ones that return zero everywhere (UCS) and the heuristic which computes the true completion cost. The former won't save you any time, while the latter will timeout the autograder. You want a heuristic which reduces total compute time, though for this assignment the autograder will only check node counts (aside from enforcing a reasonable time limit).

**Grading:** Your heuristic must be a non-trivial non-negative consistent heuristic to receive any points. Make sure that your heuristic returns 0 at every goal state and never returns a negative value. Depending on how few nodes your heuristic expands, you'll be graded:

| Number of nodes expanded | Grade |
| --- | --- |
| more than 2000 | 0/3 |
| at most 2000 | 1/3 |
| at most 1600 | 2/3 |
| at most 1200 | 3/3 |

Remember: If your heuristic is inconsistent, you will receive no credit, so be careful!

**Grading:** Please run the below command to see if your implementation passes all the autograder test cases.

```bash
python autograder.py -q q6
```"""

P1_Q6 = """**注意**：官方判题有依赖——做这题前先完成第 4 题（A*），因为本题直接用你的 A*；站内提交 q6 时也会先判 q4。

给 `CornersProblem` 实现一个**非平凡且一致（consistent）**的启发函数 `cornersHeuristic`。

```bash
python pacman.py -l mediumCorners -p AStarCornersAgent -z 0.5
```

其中 `AStarCornersAgent` 是下面这条命令的简写：

```bash
-p SearchAgent -a fn=aStarSearch,prob=CornersProblem,heuristic=cornersHeuristic
```

**可采纳 vs. 一致**：启发函数就是「吃进搜索状态、吐出到最近目标代价估计值」的函数，估计得越准越有效。**可采纳（admissible）**要求启发值是到最近目标真实最短路代价的下界（且非负）；**一致（consistent）**还额外要求：若一步动作代价为 c，走这步后启发值最多下降 c。

记住：图搜索里光有可采纳不足以保证正确——需要更强的一致性。不过可采纳的启发通常也是一致的，尤其是从**问题松弛**里推导出来的那些。所以一般先头脑风暴出可采纳的启发，效果好再验证一致性。唯一能保证一致的途径是证明；不一致的常见症状是：你扩展的每个节点，其后继的 f 值有的反而更低；或者 UCS 和 A* 找出的路径长度不一样。这东西很微妙！

**非平凡的启发**：平凡的有两种——处处返回 0（等价 UCS，省不了任何时间）和精确算出真实剩余代价（会让 autograder 超时）。你要的是能真正减少总计算量的启发；本题 autograder 只按**扩展节点数**计分（外加一个宽松的时限）。

**计分**：启发必须非平凡、非负且一致才有分；保证在每个目标状态返回 0、永不返回负值。按扩展节点数分级：

| 扩展节点数 | 得分 |
| --- | --- |
| 多于 2000 | 0/3 |
| 至多 2000 | 1/3 |
| 至多 1600 | 2/3 |
| 至多 1200 | 3/3 |

切记：启发不一致直接 0 分，务必小心！

**判题**：`python autograder.py -q q6`（站内提交即自动运行，会先判依赖题 q4）。"""

P1_Q7_EN = """Now we'll solve a hard search problem: eating all the Pacman food in as few steps as possible. For this, we'll need a new search problem definition which formalizes the food-clearing problem: `FoodSearchProblem` in `searchAgents.py` (implemented for you). A solution is defined to be a path that collects all of the food in the Pacman world. For the present project, solutions do not take into account any ghosts or power pellets; solutions only depend on the placement of walls, regular food and Pacman. (Of course ghosts can ruin the execution of a solution! We'll get to that in the next project.) If you have written your general search methods correctly, A* with a null heuristic (equivalent to uniform-cost search) should quickly find an optimal solution to `testSearch` with no code change on your part (total cost of 7).

```bash
python pacman.py -l testSearch -p AStarFoodSearchAgent
```

Note: `AStarFoodSearchAgent` is a shortcut for

```bash
-p SearchAgent -a fn=astar,prob=FoodSearchProblem,heuristic=foodHeuristic
```

You should find that UCS starts to slow down even for the seemingly simple `tinySearch`. As a reference, our implementation takes 2.5 seconds to find a path of length 27 after expanding 5057 search nodes.

**Note:** Make sure to complete Question 4 before working on Question 7, because Question 7 builds upon your answer for Question 4.

Fill in `foodHeuristic` in `searchAgents.py` with a consistent heuristic for the `FoodSearchProblem`. Try your agent on the `trickySearch` board:

```bash
python pacman.py -l trickySearch -p AStarFoodSearchAgent
```

Our UCS agent finds the optimal solution in about 13 seconds, exploring over 16,000 nodes.

Any non-trivial non-negative consistent heuristic will receive 1 point. Make sure that your heuristic returns 0 at every goal state and never returns a negative value. Depending on how few nodes your heuristic expands, you'll get additional points:

| Number of nodes expanded | Grade |
| --- | --- |
| more than 15000 | 1/4 |
| at most 15000 | 2/4 |
| at most 12000 | 3/4 |
| at most 9000 | 4/4 (full credit; medium) |
| at most 7000 | 5/4 (optional extra credit; hard) |

Remember: If your heuristic is inconsistent, you will receive no credit, so be careful! Can you solve `mediumSearch` in a short time? If so, we're either very, very impressed, or your heuristic is inconsistent.

**Grading:** Please run the below command to see if your implementation passes all the autograder test cases.

```bash
python autograder.py -q q7
```"""

P1_Q7 = """现在来解一个困难的搜索问题：**用尽可能少的步数吃掉所有豆子**。为此要用新的搜索问题定义——`searchAgents.py` 里的 `FoodSearchProblem`（已替你实现）。解定义为一条**收集全部豆子**的路径。本项目里解不考虑鬼怪和能量豆，只取决于墙、普通豆子和吃豆人的位置。（当然鬼怪会搅黄解的执行！那是下一个项目的事。）如果你的通用搜索方法写得没问题，那么 A* 配零启发（等价 UCS）不用改一行代码就能很快找到 `testSearch` 的最优解（总代价 7）。

```bash
python pacman.py -l testSearch -p AStarFoodSearchAgent
```

其中 `AStarFoodSearchAgent` 是下面这条命令的简写：

```bash
-p SearchAgent -a fn=astar,prob=FoodSearchProblem,heuristic=foodHeuristic
```

你会发现 UCS 连表面上很简单的 `tinySearch` 都开始变慢。参考数字：我们的实现扩展 5057 个节点、用 2.5 秒找到长度 27 的路径。

**注意**：官方判题有依赖——做这题前先完成第 4 题（A*），本题直接用你的 A*；站内提交 q7 时也会先判 q4。

在 `searchAgents.py` 的 `foodHeuristic` 里为 `FoodSearchProblem` 填一个**一致**的启发函数。在 `trickySearch` 上试试你的智能体：

```bash
python pacman.py -l trickySearch -p AStarFoodSearchAgent
```

我们的 UCS 智能体大约 13 秒找到最优解，扩展超过 16000 个节点。

任何非平凡、非负且一致的启发都能拿 1 分；保证在每个目标状态返回 0、永不返回负值。按扩展节点数追加得分：

| 扩展节点数 | 得分 |
| --- | --- |
| 多于 15000 | 1/4 |
| 至多 15000 | 2/4 |
| 至多 12000 | 3/4 |
| 至多 9000 | 4/4（满分；中等） |
| 至多 7000 | 5/4（附加分；困难） |

切记：启发不一致直接 0 分，务必小心！能在短时间内解出 `mediumSearch` 吗？能的话，我们要么非常非常佩服你，要么你的启发不一致。

**判题**：`python autograder.py -q q7`（站内提交即自动运行，会先判依赖题 q4）。"""

P1_Q8_EN = """Sometimes, even with A* and a good heuristic, finding the optimal path through all the dots is hard. In these cases, we'd still like to find a reasonably good path, quickly. In this section, you'll write an agent that always greedily eats the closest dot. `ClosestDotSearchAgent` is implemented for you in `searchAgents.py`, but it's missing a key function that finds a path to the closest dot.

Implement the function `findPathToClosestDot` in `searchAgents.py`. Our agent solves this maze (suboptimally!) in under a second with a path cost of 350:

```bash
python pacman.py -l bigSearch -p ClosestDotSearchAgent -z .5
```

**Hint:** The quickest way to complete `findPathToClosestDot` is to fill in the `AnyFoodSearchProblem`, which is missing its goal test. Then, solve that problem with an appropriate search function. The solution should be very short!

Your `ClosestDotSearchAgent` won't always find the shortest possible path through the maze. Make sure you understand why and try to come up with a small example where repeatedly going to the closest dot does not result in finding the shortest path for eating all the dots.

**Grading:** Please run the below command to see if your implementation passes all the autograder test cases.

```bash
python autograder.py -q q8
```"""

P1_Q8 = """有时候即使有 A* 和好启发，找穿过全部豆子的**最优**路径仍然很费劲。这类场景里我们希望快速找到一条**还不错**的路径。这一节你写一个永远贪心先吃**最近豆子**的智能体。`ClosestDotSearchAgent` 已经在 `searchAgents.py` 里替你实现，只缺一个关键函数：找到通往最近豆子的路径。

实现 `searchAgents.py` 里的 `findPathToClosestDot`。我们的智能体解下面这张图（次优地！）用不到一秒、路径代价 350：

```bash
python pacman.py -l bigSearch -p ClosestDotSearchAgent -z .5
```

**提示**：最快的完成方式是补全 `AnyFoodSearchProblem` 缺失的**目标测试**（`isGoalState`），然后用合适的搜索函数解这个问题。解法应该非常短！

`ClosestDotSearchAgent` 不总能找到全场最短路径。想明白为什么，并试着构造一个小例子：反复去最近的豆子，最终吃掉全部豆子的总路径并不是最短的。

**判题**：`python autograder.py -q q8`（站内提交即自动运行）。"""

PROJ1_PROBLEMS = [
    problem("q1", "Q1：用深度优先搜索找固定的豆子", "Q1 (3 pts): Finding a Fixed Food Dot using Depth First Search",
            "easy", P1_Q1, P1_Q1_EN, "search.py", "depthFirstSearch", "q1", 2000,
            ["搜索节点 = 状态 + 从起点到它的动作序列；栈里放 (状态, 路径)，弹出目标状态时直接返回路径。",
             "图搜索：弹出一个状态后先查 visited 集合，没见过才扩展，避免绕圈死循环。",
             "把后继按 getSuccessors 给出的顺序压进 util.Stack；扩展后继时把动作接到当前路径末尾，路径用 元组/列表 存都行。"],
            knowledge("uninformed"), ["搜索", "DFS", "图搜索"]),
    problem("q2", "Q2：广度优先搜索", "Q2 (3 pts): Breadth First Search",
            "easy", P1_Q2, P1_Q2_EN, "search.py", "breadthFirstSearch", "q2", 2000,
            ["和 DFS 只差数据结构：把 util.Stack 换成 util.Queue（先进先出），先扩展浅层节点。",
             "同样做图搜索（visited 集合判重），路径仍然跟着节点一起走。",
             "BFS 找到的解步数最少；在代价全为 1 的迷宫里它就是最优解——这是下一题 UCS 的伏笔。"],
            knowledge("uninformed"), ["搜索", "BFS", "图搜索"]),
    problem("q3", "Q3：变化的代价函数（一致代价搜索）", "Q3 (3 pts): Varying the Cost Function",
            "medium", P1_Q3, P1_Q3_EN, "search.py", "uniformCostSearch", "q3", 2000,
            ["用 util.PriorityQueue：push(节点, 优先级)，优先级是从起点到该节点的累计代价 g。",
             "累计代价 = 父节点代价 + 这一步的 stepCost，别每步都从头重算 getCostOfActions。",
             "弹出时同样判重（图搜索）；代价越小越先扩展，所以第一次弹出目标状态时的路径就是最优的。"],
            knowledge("uninformed"), ["搜索", "UCS", "优先队列"]),
    problem("q4", "Q4：A* 搜索", "Q4 (3 pts): A* search",
            "medium", P1_Q4, P1_Q4_EN, "search.py", "aStarSearch", "q4", 2000,
            ["A* = UCS + 启发：优先级从 g 改成 g + h(状态)，h 是传入的 heuristic 参数。",
             "初始节点的优先级别忘了加 h(起点)；启发函数的调用形式是 heuristic(state, problem)。",
             "h 恒为 0 时 A* 退化为 UCS（先跑通这种情况）；启发可采纳且一致时，图搜索 A* 的第一个弹出目标就是最优解。"],
            knowledge("informed"), ["搜索", "A*", "启发函数"]),
    problem("q5", "Q5：走遍四个角", "Q5 (3 pts): Finding All the Corners",
            "medium", P1_Q5, P1_Q5_EN, "searchAgents.py", "CornersProblem", "q5", 3000,
            ["状态 = (位置, 四个角各到过没有)。第二维用长度 4 的布尔元组最省事，和 problem.corners 的顺序对齐。",
             "getStartState 里别忘起点本身可能就是某个角；isGoalState 就是四格全 True。",
             "getSuccessors 沿用题目注释给的套路：directionToVector 算下一格、查 walls，越界的角标记翻 True，代价 1。"],
            knowledge("state", "uninformed"), ["搜索", "状态表示", "吃豆人"]),
    problem("q6", "Q6：四角问题的启发函数", "Q6 (3 pts): Corners Problem: Heuristic",
            "hard", P1_Q6, P1_Q6_EN, "searchAgents.py", "cornersHeuristic", "q6", 3000,
            ["先把「去掉墙」的松弛版想清楚：只剩曼哈顿距离时，剩余代价的下界是什么？",
             "对剩余的角枚举访问顺序（至多 4 个角，全排列很小），取「从当前位置出发、依次走遍的曼哈顿总长」的最小值——这既是下界又容易证一致。",
             "剩余角为 0 个时必须返回 0；只想拿 1/3 分的话，「到最远未访问角的曼哈顿距离」也可以，但要过 1200 节点这道坎需要上面更强的版本。"],
            knowledge("informed"), ["A*", "启发函数", "可采纳性"]),
    problem("q7", "Q7：吃掉所有豆子", "Q7 (4 pts): Eating All The Dots",
            "hard", P1_Q7, P1_Q7_EN, "searchAgents.py", "foodHeuristic", "q7", 4000,
            ["状态里的食物是 Grid，foodGrid.asList() 给坐标列表；没有剩余食物必须返回 0。",
             "迷宫距离（真实要走几步）比曼哈顿强得多：可以用 BFS 在墙上跑最短路，problem.heuristicInfo 字典可以缓存跨状态不变的东西（比如任意两颗豆子之间的迷宫距离）。",
             "单点下界「到最远豆子的迷宫距离」不够强；把「两颗豆子」配对考虑：先到其中一颗、再走两颗间距，取最大配对值能把 trickySearch 的扩展数压到 9000 以内（7000 以内有附加分）。"],
            knowledge("informed"), ["A*", "启发函数", "迷宫距离"]),
    problem("q8", "Q8：次优搜索", "Q8 (3 pts): Suboptimal Search",
            "easy", P1_Q8, P1_Q8_EN, "searchAgents.py", "findPathToClosestDot", "q8", 3000,
            ["AnyFoodSearchProblem.isGoalState：位置上有豆子就是目标，self.food[x][y] 直接可查。",
             "findPathToClosestDot 里 problem 已经建好了，直接用你在 q2 写的 search.bfs 解它——BFS 保证找到的就是最近豆子的最短路。",
             "整个解法只有两三行；ClosestDotSearchAgent 外层循环会反复调用它，直到豆子吃光。"],
            knowledge("uninformed"), ["搜索", "BFS", "贪心"]),
]

# ======================================================================
# 项目 2：多智能体搜索（multiagent.zip，q1–q5；官方 q6 是 Gradescope 表单）
# ======================================================================

PROJ2_INTRO = """这个项目把**鬼怪**放进吃豆人的世界：你要为经典版吃豆人设计智能体，实现**极小极大（minimax）**、**α-β 剪枝**和**期望极大（expectimax）**搜索，并动手设计评估函数。

**站内怎么提交判题**

- 左侧题目按官方题号 q1–q5 排列，所有代码都写在 `multiAgents.py` 里（其余文件只读），改完点「提交」。
- 判题就是官方命令 `python autograder.py -q <题号> --no-graphics`：站内的 `hiana_runner.py` 在判题沙箱里运行官方 autograder，把官方完整输出（含 FAIL 详情）带回给你；官方总分满分才算 AC。
- q1 和 q5 的官方测试是真打 10 局吃豆人（官方固定随机种子，结果可复现），跑的时间比别的题长，请耐心等判题结果。

**官方命令对照**（想在本机跑官方代码时用；站内判题不需要）：

```bash
python autograder.py -q q2                # 只判某一题
python autograder.py -q q2 --no-graphics  # 无图形界面（站内判题同款）
python pacman.py -p MinimaxAgent -l minimaxClassic -a depth=4  # 本地看对局
```

**建议**：q2–q4 是同一棵博弈树的三种走法，结构几乎一样，先把 q2 的递归骨架搭对；官方 autograder 会核对 generateSuccessor 的调用次数，多调或少调一次都会被判错。官方 q6（AI 使用反思）是 Gradescope 表单，站内不收。"""

P2_Q1_EN = """Improve the `ReflexAgent` in `multiAgents.py` to play respectably. The provided reflex agent code provides some helpful examples of methods that query the `GameState` for information. A capable reflex agent will have to consider both food locations and ghost locations to perform well. Your agent should easily and reliably clear the `testClassic` layout:

```bash
python pacman.py -p ReflexAgent -l testClassic
```

Try out your reflex agent on the default `mediumClassic` layout with one ghost or two (and animation off to speed up the display):

```bash
python pacman.py --frameTime 0 -p ReflexAgent -k 1
```

```bash
python pacman.py --frameTime 0 -p ReflexAgent -k 2
```

How does your agent fare? It will likely often die with 2 ghosts on the default board, unless your evaluation function is quite good.

**Note:** Remember that `newFood` has the function `asList()`

**Note:** As features, try the reciprocal of important values (such as distance to food) rather than just the values themselves.

**Note:** The evaluation function you're writing is evaluating state-action pairs; in later parts of the project, you'll be evaluating states.

**Note:** You may find it useful to view the internal contents of various objects for debugging. You can do this by printing the objects' string representations. For example, you can print `newGhostStates` with `print(newGhostStates)`.

**Options:** Default ghosts are random; you can also play for fun with slightly smarter directional ghosts using `-g DirectionalGhost`. If the randomness is preventing you from telling whether your agent is improving, you can use `-f` to run with a fixed random seed (same random choices every game). You can also play multiple games in a row with `-n`. Turn off graphics with `-q` to run lots of games quickly.

**Grading:** We will run your agent on the `openClassic` layout 10 times. You will receive 0 points if your agent times out, or never wins. You will receive 1 point if your agent wins at least 5 times, or 2 points if it wins all 10 games. You will receive an additional 1 point if your agent's average score is greater than 500, or 2 points if it is greater than 1000. You can try your agent out under these conditions with

```bash
python autograder.py -q q1
```

To run it without graphics, use:

```bash
python autograder.py -q q1 --no-graphics
```

Don't spend too much time on this question, though, as the meat of the project lies ahead."""

P2_Q1 = """改进 `multiAgents.py` 里的 `ReflexAgent`，让它打得像样一点。官方给的反射智能体代码示范了怎么从 `GameState` 里查信息。一个能干的反射智能体必须**同时考虑食物位置和鬼怪位置**。你的智能体应该能轻松、稳定地清空 `testClassic`：

```bash
python pacman.py -p ReflexAgent -l testClassic
```

再到默认的 `mediumClassic` 上配一两只鬼怪试试（关掉动画加快速度）：

```bash
python pacman.py --frameTime 0 -p ReflexAgent -k 1
```

```bash
python pacman.py --frameTime 0 -p ReflexAgent -k 2
```

表现如何？除非你的评估函数写得很好，否则两只鬼怪时它多半经常死。

**注意**：`newFood` 有 `asList()` 方法。

**注意**：特征别只放原始值，试试放重要量（比如到食物的距离）的**倒数**。

**注意**：这里写的评估函数评估的是「状态-动作」对；项目后面评估的才是状态。

**注意**：调试时可以直接打印对象看内部内容，比如 `print(newGhostStates)`。

**选项**：默认鬼怪随机游走；也可以用 `-g DirectionalGhost` 换成稍聪明的定向鬼怪。随机性干扰判断时，`-f` 用固定随机种子跑（每局同样的随机选择）；`-n` 连打多局；`-q` 关图形快速跑很多局。

**计分**：官方在 `openClassic` 上跑 10 局。超时或一局都不赢 = 0 分；赢至少 5 局得 1 分、全赢 10 局得 2 分；平均分超 500 加 1 分、超 1000 加 2 分。验证条件就是官方判题命令：

```bash
python autograder.py -q q1
```

无图形界面运行：

```bash
python autograder.py -q q1 --no-graphics
```

别在这题上花太多时间，重头戏在后面。"""

P2_Q2_EN = """Now you will write an adversarial search agent in the provided `MinimaxAgent` class stub in `multiAgents.py`. Your minimax agent should work with any number of ghosts, so you'll have to write an algorithm that is slightly more general than what you've previously seen in lecture. In particular, your minimax tree will have multiple min layers (one for each ghost) for every max layer.

Your code should also expand the game tree to an arbitrary depth. Score the leaves of your minimax tree with the supplied `self.evaluationFunction`, which defaults to `scoreEvaluationFunction`. `MinimaxAgent` extends `MultiAgentSearchAgent`, which gives access to `self.depth` and `self.evaluationFunction`. Make sure your minimax code makes reference to these two variables where appropriate as these variables are populated in response to command line options. (Do not hardcode calls to `scoreEvaluationFunction` since we will be writing a better evaluation function later in the project.)

**Important:** A single search ply is considered to be one Pacman move and all the ghosts' responses, so depth 2 search will involve Pacman and each ghost moving two times (see diagram below).

**Grading:** We will be checking your code to determine whether it explores the correct number of game states. This is the only reliable way to detect some very subtle bugs in implementations of minimax. As a result, the autograder will be very picky about how many times you call `GameState.generateSuccessor`. If you call it any more or less than necessary, the autograder will complain. To test and debug your code, run

```bash
python autograder.py -q q2
```

This will show what your algorithm does on a number of small trees, as well as a pacman game. To run it without graphics, use:

```bash
python autograder.py -q q2 --no-graphics
```

**Hints and Observations**

- Implement the algorithm recursively using helper function(s).
- The correct implementation of minimax will lead to Pacman losing the game in some tests. This is not a problem: as it is correct behaviour, it will pass the tests.
- The evaluation function for the Pacman test in this part is already written (`self.evaluationFunction`). You shouldn't change this function, but recognize that now we're evaluating states rather than actions, as we were for the reflex agent. Look-ahead agents evaluate future states whereas reflex agents evaluate actions from the current state.
- The minimax values of the initial state in the `minimaxClassic` layout are 9, 8, 7, -492 for depths 1, 2, 3 and 4 respectively. Note that your minimax agent will often win (665/1000 games for us) despite the dire prediction of depth 4 minimax.

```bash
python pacman.py -p MinimaxAgent -l minimaxClassic -a depth=4
```

- Pacman is always agent 0, and the agents move in order of increasing agent index.
- All states in minimax should be `GameStates`, either passed in to `getAction` or generated via `GameState.generateSuccessor`. In this project, you will not be abstracting to simplified states.
- On larger boards such as `openClassic` and `mediumClassic` (the default), you'll find Pacman to be good at not dying, but quite bad at winning. He'll often thrash around without making progress. He might even thrash around right next to a dot without eating it because he doesn't know where he'd go after eating that dot. Don't worry if you see this behavior, question 5 will clean up all of these issues.
- When Pacman believes that his death is unavoidable, he will try to end the game as soon as possible because of the constant penalty for living. Sometimes, this is the wrong thing to do with random ghosts, but minimax agents always assume the worst:

```bash
python pacman.py -p MinimaxAgent -l trappedClassic -a depth=3
```

Make sure you understand why Pacman rushes the closest ghost in this case."""

P2_Q2 = """在 `multiAgents.py` 的 `MinimaxAgent` 类骨架里写一个对抗搜索智能体。你的极小极大智能体要能应对**任意数量**的鬼怪，所以算法要比课上讲的更一般：博弈树里每个 max 层（吃豆人）下面有**多个 min 层**（每只鬼怪一层）。

代码还要能展开到**任意深度**。叶子用现成的 `self.evaluationFunction` 打分（默认是 `scoreEvaluationFunction`）。`MinimaxAgent` 继承 `MultiAgentSearchAgent`，可以用 `self.depth` 和 `self.evaluationFunction`；务必在正确的位置引用这两个变量，它们由命令行选项填充。（不要硬编码调用 `scoreEvaluationFunction`，项目后面会写更好的评估函数。）

**重要**：一个搜索**层（ply）= 吃豆人动一次 + 所有鬼怪各回应一次。所以深度 2 意味着吃豆人和每只鬼怪各动两次。

**判分**：官方会检查你的代码**探索的游戏状态数是否正确**——这是揪出极小极大实现里那些隐蔽 bug 的唯一可靠办法。因此 autograder 对 `GameState.generateSuccessor` 的调用次数非常挑剔，多一次少一次都会报错。测试与调试：

```bash
python autograder.py -q q2
```

它会在若干小博弈树和一局吃豆人上展示你的算法行为。无图形界面：

```bash
python autograder.py -q q2 --no-graphics
```

**提示与观察**

- 用辅助函数**递归**实现。
- 正确的极小极大实现在某些测试里会让吃豆人**输掉**——这不是 bug，是正确行为，测试照样过。
- 这部分吃豆人测试的评估函数已写好（`self.evaluationFunction`），别改它。注意现在评估的是**状态**（前瞻式智能体评估未来状态），不再是反射智能体那种「当前状态的动作」。
- `minimaxClassic` 图上初始状态的极小极大值在深度 1、2、3、4 时分别是 9、8、7、-492。注意尽管深度 4 的预测很惨，你的智能体仍然经常赢（我们测了 1000 局赢 665 局）：

```bash
python pacman.py -p MinimaxAgent -l minimaxClassic -a depth=4
```

- 吃豆人永远是 0 号智能体，按编号从小到大轮流动。
- 极小极大里的所有状态都应是 `GameState`（要么传进 `getAction`，要么由 `GameState.generateSuccessor` 生成），本项目不抽象成简化状态。
- 在 `openClassic`、`mediumClassic`（默认图）这类大图上，吃豆人擅长不死、但很不擅长赢：经常原地打转不推进，甚至贴着豆子打转也不吃（它不知道吃了之后往哪走）。看到这种现象别慌，第 5 题会解决。
- 当吃豆人判断死亡不可避免时，因为活着的持续扣分，它会尽快结束游戏。对随机鬼怪这常常是错的，但极小极大永远假设最坏情况：

```bash
python pacman.py -p MinimaxAgent -l trappedClassic -a depth=3
```

想明白这种情形下吃豆人为什么直冲最近的鬼怪。"""

P2_Q3_EN = """Make a new agent that uses alpha-beta pruning to more efficiently explore the minimax tree, in `AlphaBetaAgent`. Again, your algorithm will be slightly more general than the pseudocode from lecture, so part of the challenge is to extend the alpha-beta pruning logic appropriately to multiple minimizer agents.

You should see a speed-up (perhaps depth 3 alpha-beta will run as fast as depth 2 minimax). Ideally, depth 3 on `smallClassic` should run in just a few seconds per move or faster.

```bash
python pacman.py -p AlphaBetaAgent -a depth=3 -l smallClassic
```

The `AlphaBetaAgent` minimax values should be identical to the `MinimaxAgent` minimax values, although the actions it selects can vary because of different tie-breaking behavior. Again, the minimax values of the initial state in the `minimaxClassic` layout are 9, 8, 7 and -492 for depths 1, 2, 3 and 4 respectively.

**Grading:** Because we check your code to determine whether it explores the correct number of states, it is important that you perform alpha-beta pruning **without reordering children**. In other words, successor states should always be processed in the order returned by `GameState.getLegalActions`. Again, do not call `GameState.generateSuccessor` more than necessary.

You must **not prune on equality** in order to match the set of states explored by our autograder. (Indeed, alternatively, but incompatible with our autograder, would be to also allow for pruning on equality and invoke alpha-beta once on each child of the root node, but this will not match the autograder.)

The pseudo-code below represents the algorithm you should implement for this question.

To test and debug your code, run

```bash
python autograder.py -q q3
```

This will show what your algorithm does on a number of small trees, as well as a pacman game. To run it without graphics, use:

```bash
python autograder.py -q q3 --no-graphics
```

The correct implementation of alpha-beta pruning will lead to Pacman losing some of the tests. This is not a problem: as it is correct behaviour, it will pass the tests."""

P2_Q3 = """写一个用 **α-β 剪枝**更高效地探索极小极大树的新智能体 `AlphaBetaAgent`。同样，你的算法要比课上的伪代码更一般：难点之一就是把 α-β 剪枝正确地扩展到**多个极小层**（多只鬼怪）。

你应该能看到加速（也许深度 3 的 α-β 和深度 2 的极小极大一样快）。理想情况下 `smallClassic` 上深度 3 每步只要几秒甚至更快。

```bash
python pacman.py -p AlphaBetaAgent -a depth=3 -l smallClassic
```

`AlphaBetaAgent` 的极小极大值应与 `MinimaxAgent` 完全一致（平局时的选择可以不同）。`minimaxClassic` 初始状态的值同样在深度 1、2、3、4 时分别是 9、8、7、-492。

**判分**：官方靠探索状态数检查代码，所以 α-β 剪枝**不能重排子节点**——后继必须按 `GameState.getLegalActions` 返回的顺序处理，`generateSuccessor` 也不能多调。

还**不能在相等时剪枝**（no pruning on equality），否则探索集合和 autograder 对不上。（在相等也剪枝、并在根节点每个子节点单独跑一次 α-β 是另一种可行写法，但和 autograder 不兼容。）

官方页面上这道题附了应该实现的伪代码（MAX-VALUE / MIN-VALUE 带 α、β 参数那套）。

测试与调试：

```bash
python autograder.py -q q3
```

无图形界面：

```bash
python autograder.py -q q3 --no-graphics
```

正确的 α-β 实现会让吃豆人输掉部分测试——这不是问题，是正确行为，测试照样过。"""

P2_Q4_EN = """Minimax and alpha-beta are great, but they both assume that you are playing against an adversary who makes optimal decisions. As anyone who has ever won tic-tac-toe can tell you, this is not always the case. In this question you will implement the `ExpectimaxAgent`, which is useful for modeling probabilistic behavior of agents who may make suboptimal choices.

As with the search and problems yet to be covered in this class, the beauty of these algorithms is their general applicability. To expedite your own development, we've supplied some test cases based on generic trees. You can debug your implementation on the small game trees using the command:

```bash
python autograder.py -q q4
```

Debugging on these small and manageable test cases is recommended and will help you to find bugs quickly.

Once your algorithm is working on small trees, you can observe its success in Pacman. Random ghosts are of course not optimal minimax agents, and so modeling them with minimax search may not be appropriate. `ExpectimaxAgent` will no longer take the min over all ghost actions, but the expectation according to your agent's model of how the ghosts act. To simplify your code, assume you will only be running against an adversary which chooses amongst their `getLegalActions` uniformly at random.

To see how the ExpectimaxAgent behaves in Pacman, run:

```bash
python pacman.py -p ExpectimaxAgent -l minimaxClassic -a depth=3
```

You should now observe a more cavalier approach in close quarters with ghosts. In particular, if Pacman perceives that he could be trapped but might escape to grab a few more pieces of food, he'll at least try. Investigate the results of these two scenarios:

```bash
python pacman.py -p AlphaBetaAgent -l trappedClassic -a depth=3 -q -n 10
```

```bash
python pacman.py -p ExpectimaxAgent -l trappedClassic -a depth=3 -q -n 10
```

You should find that your `ExpectimaxAgent` wins about half the time, while your `AlphaBetaAgent` always loses. Make sure you understand why the behavior here differs from the minimax case.

The correct implementation of expectimax will lead to Pacman losing some of the tests. This is not a problem: as it is correct behaviour, it will pass the tests."""

P2_Q4 = """极小极大和 α-β 都很好，但它们都假设对手**永远走出最优着**。但凡赢过井字棋的人都知道，现实并非如此。这一题实现 `ExpectimaxAgent`，用来给「可能走出次优着」的智能体建模概率行为。

这类算法的美妙之处在于普适性。为了帮你提效，官方准备了基于通用小树的测试用例，可以先用它们调试：

```bash
python autograder.py -q q4
```

推荐先在这些小而可控的用例上调通，能很快发现 bug。

小树跑通后再到吃豆人里观察效果。随机鬼怪当然不是最优的极小极大对手，用极小极大去建模它们并不合适。`ExpectimaxAgent` 不再对鬼怪的动作取 min，而是按你方对鬼怪行为的模型取**期望**。为简化代码，假设对手在 `getLegalActions` 里**均匀随机**选择。

看看 ExpectimaxAgent 在吃豆人里的表现：

```bash
python pacman.py -p ExpectimaxAgent -l minimaxClassic -a depth=3
```

你会发现它与鬼怪近身时明显更「莽」：如果吃豆人判断自己可能被围、但还有机会逃出去顺路多吃几颗豆子，它至少会试一试。对比这两个场景：

```bash
python pacman.py -p AlphaBetaAgent -l trappedClassic -a depth=3 -q -n 10
```

```bash
python pacman.py -p ExpectimaxAgent -l trappedClassic -a depth=3 -q -n 10
```

你应该会发现 `ExpectimaxAgent` 大约赢一半，而 `AlphaBetaAgent` 全输。想清楚这里的行为为什么和极小极大不同。

正确的期望极大实现会让吃豆人输掉部分测试——这不是问题，是正确行为，测试照样过。"""

P2_Q5_EN = """Write a better evaluation function for Pacman in the provided function `betterEvaluationFunction`. The evaluation function should evaluate **states**, rather than actions like your reflex agent evaluation function did. With depth 2 search, your evaluation function should clear the `smallClassic` layout with one random ghost more than half the time and still run at a reasonable rate (to get full credit, Pacman should be averaging around 1000 points when he's winning).

**Grading:** the autograder will run your agent on the smallClassic layout 10 times. We will assign points to your evaluation function in the following way:

- If you win at least once without timing out the autograder, you receive 1 points. Any agent not satisfying these criteria will receive 0 points.
- +1 for winning at least 5 times, +2 for winning all 10 times
- +1 for an average score of at least 500, +2 for an average score of at least 1000 (including scores on lost games)
- +1 if your games take on average less than 30 seconds on the autograder machine, when run with `--no-graphics`.
- The additional points for average score and computation time will only be awarded if you win at least 5 times.
- Please do not copy any files from Project 1, as it will not pass the autograder on Gradescope.

You can try your agent out under these conditions with

```bash
python autograder.py -q q5
```

To run it without graphics, use:

```bash
python autograder.py -q q5 --no-graphics
```"""

P2_Q5 = """在给定的 `betterEvaluationFunction` 里为吃豆人写一个**更好的评估函数**。它评估的是**状态**，不再是反射智能体那种「状态-动作」对。配上深度 2 搜索，你的评估函数应该能在一半以上的对局里清空 `smallClassic`（一只随机鬼怪），同时保持合理的运行速度（想拿满分，赢的时候平均分要有 1000 左右）。

**计分**：官方在 smallClassic 上跑 10 局，按下面方式给分：

- 不超时且至少赢 1 局：1 分（做不到就是 0 分）。
- 赢至少 5 局 +1 分，全赢 10 局 +2 分。
- 平均分至少 500 再 +1 分，至少 1000（含输掉局的得分）再 +2 分。
- `--no-graphics` 下平均每局不到 30 秒再 +1 分。
- 平均分和耗时两项只有在至少赢 5 局时才给。
- 别把项目 1 的文件抄过来，官方 Gradescope 上过不了。

验证条件就是官方判题命令：

```bash
python autograder.py -q q5
```

无图形界面：

```bash
python autograder.py -q q5 --no-graphics
```"""


def problem2(qid, title, title_en, difficulty, statement, statement_en, focus_symbol, time_ms, hints, know, tags):
    return {
        "id": qid,
        "title": title,
        "titleEn": title_en,
        "kind": "project",
        "languages": ["python"],
        "difficulty": difficulty,
        "statement": statement,
        "statementEn": statement_en,
        "editable": ["multiAgents.py"],
        "focus": {"file": "multiAgents.py", "symbol": focus_symbol},
        "tests": {"kind": "otest", "command": ["/usr/bin/python3", "hiana_runner.py", qid]},
        "timeMs": time_ms,
        "hints": hints,
        "knowledge": know,
        "tags": tags,
    }


PROJ2_PROBLEMS = [
    problem2("q1", "Q1：反射智能体", "Q1 (4 pts): Reflex Agent",
             "easy", P2_Q1, P2_Q1_EN, "ReflexAgent", 4000,
             ["评估函数在 successorGameState 上工作：先 generatePacmanSuccessor(action)，再从后继状态里取 newPos、newFood、newGhostStates。",
              "食物项用「到最近食物距离的倒数」这类特征（1/(d+1)），比直接放距离有效；别忘了 newFood.asList()。",
              "鬼怪项：距离 1–2 格内要重罚（撞上就是 -500 分量级）；scaredTimer 大于距离时反而该去追。"],
             knowledge("agents", "games"), ["反射智能体", "评估函数"]),
    problem2("q2", "Q2：极小极大", "Q2 (5 pts): Minimax",
             "medium", P2_Q2, P2_Q2_EN, "MinimaxAgent", 3000,
             ["写一个递归辅助函数，参数 (state, agentIndex, depth)：吃豆人（0 号）取 max，鬼怪轮转取 min。",
              "深度按「层」算：最后一个鬼怪走完后 depth+1；agentIndex 用 (i+1) % numAgents 轮转。到深度上限或胜负已分时用 self.evaluationFunction(state) 收尾。",
              "根节点单独处理：对每个动作算后继的值取最大，动作按 getLegalActions 顺序遍历，generateSuccessor 一次都不能多调。"],
             knowledge("minimax"), ["博弈树", "极小极大", "多智能体"]),
    problem2("q3", "Q3：α-β 剪枝", "Q3 (5 pts): Alpha-Beta Pruning",
             "medium", P2_Q3, P2_Q3_EN, "AlphaBetaAgent", 3000,
             ["在极小极大的骨架上加 α、β 两个参数向下传；max 层更新 α，min 层更新 β。",
              "只在严格越界时剪枝：max 层 v > beta 才返回，min 层 v < alpha 才返回——相等不剪，否则探索状态数对不上 autograder。",
              "子节点按 getLegalActions 原顺序处理，不能重排；根节点循环里逐步抬高 α。"],
             knowledge("minimax"), ["博弈树", "α-β 剪枝"]),
    problem2("q4", "Q4：期望极大", "Q4 (5 pts): Expectimax",
             "medium", P2_Q4, P2_Q4_EN, "ExpectimaxAgent", 3000,
             ["和极小极大只差鬼怪层：min 换成对合法动作**均匀分布取期望**（平均值）。",
              "平均值要用浮点：sum(values) / len(actions)，别整除了。",
              "叶子、深度控制、根节点写法和 q2 完全一致，直接复用你的递归骨架。"],
             knowledge("expectimax"), ["博弈树", "期望极大"]),
    problem2("q5", "Q5：更好的评估函数", "Q5 (6 pts): Evaluation Function",
             "hard", P2_Q5, P2_Q5_EN, "betterEvaluationFunction", 8000,
             ["评估**状态**：从 currentGameState 直接取 Pacman 位置、食物、鬼怪、能量豆，别再 generateSuccessor（它在搜索里被调用，太贵）。",
              "以 getScore() 为底，加「到最近食物距离的倒数」类特征；鬼怪分两种：受惊（scaredTimer）且够得着就加成去追，否则近身重罚。",
              "想拿满 6 分：10 局全赢 + 平均分 1000+。能量豆吃掉有连带收益，可以在评估里对剩余能量豆数量扣分，鼓励顺手清豆。"],
             knowledge("expectimax", "games"), ["评估函数", "期望极大"]),
]


def build_package(pkg_id, title, source_url, repo_dir, intro, problems, cache_dir):
    doc = {
        "format": "hiana-assignment@1",
        "course": "cs188",
        "id": pkg_id,
        "title": title,
        "semester": "sp26",
        "language": "zh",
        "source": source_url,
        "license": LICENSE,
        "item": pkg_id,
        "repoDir": repo_dir,
        "intro": intro,
        "problems": problems,
    }
    dst = os.path.join(OUT, pkg_id, "files")
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(cache_dir, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    with open(os.path.join(dst, "hiana_runner.py"), "w", encoding="utf8", newline="\n") as f:
        f.write(RUNNER)
    d = os.path.join(OUT, pkg_id)
    with open(os.path.join(d, "assignment.json"), "w", encoding="utf8") as f:
        f.write(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
    n_files = sum(len(fs) for _, _, fs in os.walk(dst))
    print(f"{pkg_id}: assignment.json + {n_files} 个起始文件")


def main():
    build_package(
        "proj1-search", "项目 1：搜索",
        "https://inst.eecs.berkeley.edu/~cs188/sp26/projects/proj1/", "search",
        PROJ1_INTRO, PROJ1_PROBLEMS,
        os.path.join(CACHE, "proj-search/search"),
    )
    build_package(
        "proj2-multiagent", "项目 2：多智能体搜索",
        "https://inst.eecs.berkeley.edu/~cs188/sp26/projects/proj2/", "multiagent",
        PROJ2_INTRO, PROJ2_PROBLEMS,
        os.path.join(CACHE, "proj-multiagent/multiagent"),
    )


if __name__ == "__main__":
    main()
