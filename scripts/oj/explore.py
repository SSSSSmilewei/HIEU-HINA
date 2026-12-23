"""生成探险模式的模块数据（故事 10.4；2026-12-18 全量重构：三阶宏观路径 + CF/AtCoder 统一难度标尺 + 平滑爬坡）。

用法（仓库根目录）：python3 -I scripts/oj/explore.py

模块 = 题单的扩展（有序、上限 50）：知识点法典（scripts/oj/module-cards/*.md，含 OI Wiki CC BY-SA 4.0 + SATA 署名）
→ 例题（第 1 关）→ 按子专题由浅入深排列的平滑题组（rating 严格非降）→ Boss 压轴关。

三阶宏观学习路径（负责人 2026-12-18 拍板）：
  第一阶 · 基础功：01 枚举与模拟 → 02 字符串基础 → 03 排序与简单处理
  第二阶 · 核心思维：04 贪心 → 05 二分查找
  第三阶 · 数理与高阶建模：06 数学与数论 → 07 图论与搜索 → 08 动态规划入门 → 09 组合数学

选题与防断层机制：
- 现役 9 岛均采用人工逐题核验的精选序列（纳入 AtCoder ABC 优质教学题 + Codeforces 经典真题），
  保证每岛内部按「子专题递进 + 等效评分平滑上升」、跨岛零重复、例题温和典型、Boss 具收官压轴感；
- 自动抽样分支（供后续新增模块使用）改用「100 分档均匀分层抽样」，彻底修复旧版档内底部截断导致的 +300 断层。
"""

import collections
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "content", "oj", "modules")

SATA_NOTE = "> 知识点摘录自 [OI Wiki](https://oi-wiki.org/)（CC BY-SA 4.0 + SATA 许可）：署名、以相同许可共享、[去 GitHub 给 OI Wiki 点一个 star](https://github.com/OI-wiki/OI-wiki)。"

MODULES = [
    {
        "id": "enum-simulate",
        "title": "枚举与模拟",
        "tags": ["implementation", "brute force"],
        "limit": 22,
        "source": "https://oi-wiki.org/basic/enumerate/",
        "card": "枚举（Enumerate）是基于已有知识来猜测答案的一种问题求解策略。",
        # 子专题递进：循环/条件模拟 → 网格与状态过程模拟 → 全排列/二进制枚举 → 复杂多状态模拟压轴
        "problems_override": [
            "abc156c",   # 600  [EX] Rally：一维坐标范围枚举，零基础最友好起步
            "abc081b",   # 700  Shift only：经典循环模拟入门
            "abc158c",   # 700  Tax Increase：税前价格区间枚举
            "cf-1099a",  # 800  Snowball：逐层下落状态模拟
            "cf-110a",   # 800  Nearly Lucky Number：数位统计判定
            "cf-1097a",  # 800  Gennady and a Card Game：牌面枚举匹配
            "abc086c",   # 900  Traveling：二维坐标与奇偶可达性模拟
            "cf-1169a",  # 900  Circle Metro：环形双指针同步模拟
            "cf-1084a",  # 1000 The Fair Nut and Elevator：枚举停靠楼层
            "cf-1100a",  # 1000 Roman and Browser：枚举起始偏移模拟
            "abc128c",   # 1100 Switches：二进制位掩码子集枚举
            "cf-242a",   # 1100 Heads or Tails：二重循环枚举合法对
            "cf-287a",   # 1100 IQ Test：4x4 网格子块枚举
            "cf-304a",   # 1200 Pythagorean Theorem II：勾股数降维枚举
            "cf-431b",   # 1200 Shower Line：5! 全排列枚举
            "abc074c",   # 1300 Sugar Water：四维枚举降维优化
            "cf-304b",   # 1300 Calendar：日历与闰年日期差模拟
            "cf-175a",   # 1400 Robot Bicorn Attack：切分枚举 + 细节边界模拟
            "cf-550b",   # 1400 Preparing Olympiad：二进制子集枚举与多条件筛选
            "cf-676b",   # 1500 Pyramid of Glasses：经典香槟塔二维模拟
            "cf-887c",   # 1500 Solution for Cube：魔方状态与旋转模拟
            "cf-149b",   # 1600 [BOSS] Martian Clock：进制枚举与合法时间综合模拟
        ],
        "outro": "模拟与枚举没有万能公式：先把「状态」和「每一步会发生什么」用纸笔推清楚，再把枚举范围和边界算准。下一站进入字符串基础——把循环和数组的功底练到字符与文本上。",
    },
    {
        "id": "strings",
        "title": "字符串基础",
        "tags": ["strings"],
        "limit": 20,
        "source": "https://oi-wiki.org/string/basic/",
        "card": "一个字符串 S 是将 n (n≥0) 个字符顺次排列形成的序列。",
        # 子专题递进：字符遍历与大小写 → 回文/桶计数/旋转 → 子串与子序列匹配 → 解析与字符串贪心压轴
        "problems_override": [
            "abc172b",   # 500  [EX] Minor Change：逐位比较计数入门
            "abc146b",   # 600  ROT N：凯撒移位与 ASCII 运算
            "abc147b",   # 600  Palindrome-philia：回文对称检查
            "abc103b",   # 700  String Rotation：循环移位匹配
            "cf-41a",    # 800  Translation：反转字符串比对
            "cf-59a",    # 800  Word：大小写统计与转换
            "cf-112a",   # 800  Petya and Strings：字典序比较
            "cf-520a",   # 800  Pangram：26 字母桶计数
            "cf-96a",    # 900  Football：连续相同字符段扫描
            "cf-981a",   # 900  Antipalindrome：最长非回文子串
            "cf-118a",   # 1000 String Task：元音过滤与格式化输出
            "cf-58a",    # 1000 Chat room：经典子序列双指针匹配
            "abc058c",   # 1000 Dubious Document：多串公共字符频次交集
            "abc122c",   # 1000 GeT AC：字符串前缀和区间统计子串
            "abc076c",   # 1100 Dubious Document 2：通配符匹配与最小字典序还原
            "cf-723b",   # 1100 Text Document Analysis：括号内外单词解析
            "abc049c",   # 1200 Daydream：逆向后缀匹配经典题
            "abc110c",   # 1200 String Transformation：字符双射同构判定
            "cf-34c",    # 1300 Page Numbers：逗号串解析与去重区间合并
            "cf-448b",   # 1400 Suffix Structures：子序列/重排综合判定
            "cf-1321c",  # 1600 [BOSS] Remove Adjacent：高阶字符消除贪心
        ],
        "outro": "字符串题大多从逐字扫描和桶计数出发，想清楚「要比较什么、能不能用双指针或前缀和跳过重复检查」。下一站学排序与简单处理——排好序是贪心与二分的共同地基。",
    },
    {
        "id": "sorting",
        "title": "排序与简单处理",
        "tags": ["sortings"],
        "limit": 19,
        "source": "https://oi-wiki.org/basic/sort-intro/",
        "card": "排序算法（Sorting algorithm）是一种将一组特定的数据按某种顺序进行排列的算法。",
        # 子专题递进：基础排序与中位数 → 去重与频次排序 → 多关键字自定义排序 → 排序结合窗口/贪心压轴
        "problems_override": [
            "abc171b",   # 500  [EX] Mix Juice：排序取前 K 小之和
            "abc085b",   # 600  Kagami Mochi：排序去重
            "abc132c",   # 600  Divide the Problems：排序与中位数分界
            "abc154c",   # 600  Distinct or Not：排序判重
            "abc155c",   # 800  Poll：字符串排序统计最高频次
            "cf-339a",   # 800  Helpful Maths：数字提取排序重组
            "cf-937a",   # 800  Olympiad：排序去重（忽略 0）
            "cf-405a",   # 900  Gravity Flip：经典数组升序排
            "cf-149a",   # 900  Business trip：降序排序凑目标前缀和
            "cf-160a",   # 900  Twins：降序排序超半数
            "cf-909a",   # 1000 Generate Login：字典序最小构造
            "cf-166a",   # 1100 Rank List：经典多关键字自定义排序
            "cf-160b",   # 1100 Unlucky Ticket：前后半段分别排序逐位比较
            "cf-624b",   # 1100 Making a String：降序排序防重递减
            "cf-940a",   # 1200 Points on the line：排序 + 滑动窗口
            "cf-1185c1", # 1200 Exam in BerSU (easy version)：维护有序前缀和
            "cf-347a",   # 1300 Difference Row：排序后首尾交换构造
            "cf-334b",   # 1400 Eight Point Sets：坐标去重排序校验 3x3 网格
            "cf-388a",   # 1400 [BOSS] Fox and Box Accumulation：经典排序+贪心叠箱子
        ],
        "outro": "排序题的通用思路：先想清楚「按什么关键字排、排完后相邻元素有什么性质」（去重、中位数、多关键字排名、滑动窗口），再选用库函数实现。下一站学贪心——很多贪心题的第一步正是先排序再选取。",
    },
    {
        "id": "greedy",
        "title": "贪心",
        "tags": ["greedy"],
        "limit": 22,
        "source": "https://oi-wiki.org/basic/greedy/",
        "card": "贪心算法（greedy algorithm），是用计算机来模拟一个「贪心」的人做出决策的过程。",
        # 子专题递进：直观局部最优 → 排序后贪心 → 区间/差分/匹配贪心 → 交换论证与反推压轴
        "problems_override": [
            "abc176c",   # 600  [EX] Step：从左向右维护前缀最大值，最直观单步贪心
            "abc140c",   # 700  Maximal Value：相邻约束取 min 构造最优
            "abc121c",   # 800  Energy Drink Collector：按单价排序贪心购买
            "abc135c",   # 800  City Savers：从左向右优先消耗当前怪物
            "cf-996a",   # 800  Hit the Lottery：整除面额换零贪心
            "cf-1348a",  # 800  Phoenix and Balance：2 的幂次分组贪心
            "abc083c",   # 900  Multiple Gift：每次乘 2 的最长倍增链
            "abc116c",   # 900  Grand Garden：区间抬高差分贪心
            "abc071c",   # 1000 Make a Rectangle：贪心选最长两对边
            "abc117c",   # 1000 Streamline：排序删最大 K-1 个相邻间隔
            "cf-1060b",  # 1100 Maximum Sum of Digits：尽量凑 9 最大化数位和
            "cf-402a",   # 1100 Nuts：最大化每盒隔板利用
            "cf-514a",   # 1200 Chewbaсca and Number：逐位翻转数字经典贪心
            "abc107c",   # 1200 Candles：数轴区间选 K 根蜡烛最小路程
            "abc048c",   # 1300 Boxes and Candies：相邻超限优先减右侧元素
            "abc091c",   # 1300 2D Plane 2N Points：二维点按 x 排序配最大可行 y
            "cf-435b",   # 1400 Pasha Maximizes：有限次交换选窗口内最大数字
            "cf-489c",   # 1400 Given Length and Sum of Digits...：逐位构造最小/最大数
            "cf-940b",   # 1400 Our Tanya is Crying Out Loud：除法与减法代价贪心抉择
            "cf-864c",   # 1500 Bus：经典加油站贪心
            "cf-712c",   # 1600 Memory and De-Evolution：逆向思维三角形边长贪心
            "cf-913c",   # 1600 [BOSS] Party Lemonade：预处理单价下界 + 二进制拆分贪心
        ],
        "outro": "贪心题的套路：先大胆猜一个「每步取最优」的策略，再用交换论证或反例检验说服自己，通过这两关再落笔写代码。下一站学二分查找——「答案有单调性就对半切」。",
    },
    {
        "id": "binary-search",
        "title": "二分查找",
        "tags": ["binary search"],
        "limit": 15,
        "source": "https://oi-wiki.org/basic/binary/",
        "card": "二分查找（binary search），也称折半搜索，是用来在一个有序序列或单调区间中高效查找目标的算法。",
        # 子专题递进：单调入门热身 → 有序表 lower_bound / 前缀和二分 → 经典「二分答案」阶梯压轴
        "problems_override": [
            "cf-750a",   # 800  [EX] New Year and Hurry：温和热身，练单调性与边界
            "cf-195a",   # 1000 Let's Watch Football：直观最小等待时间二分答案
            "cf-1195b",  # 1000 Sport Mafia：单调递增函数二分求根
            "abc113c",   # 1100 ID：排序 + lower_bound 二分查找排名
            "cf-1042a",  # 1100 Benches：最小化最大值，二分答案经典模型
            "abc172c",   # 1200 Tsundoku：前缀和 + 二分查找最多读书数
            "cf-1011b",  # 1200 Planning The Expedition：二分答案「最多撑几天」
            "cf-192a",   # 1300 Funky Numbers：有序三角形数表内二分查找补数
            "cf-233b",   # 1400 Non-square Equation：枚举数位和 + 二分求方程正根
            "cf-386b",   # 1400 Fly, freebies, fly!：排序 + 二分右端点求最大窗口
            "cf-760b",   # 1500 Frodo and pillows：二分答案 + 等差数列 check
            "cf-991c",   # 1500 Candies：教科书级二分答案（最少每天吃 k 颗）
            "cf-237c",   # 1600 Primes on Interval：素数前缀和 + 二分最小区间长
            "cf-373b",   # 1600 Making Sequences is Fun：按位数分段计数 + 二分答案
            "cf-371c",   # 1600 [BOSS] Hamburgers：经典 CF 二分答案压轴
        ],
        "outro": "二分的关键永远是两件事：先证明 check(mid) 具备单调性，再把区间开闭与死循环边界写死。下一站补齐算法必备的数理工具——数学与数论。",
    },
    {
        "id": "math",
        "title": "数学与数论",
        "tags": ["math", "number theory"],
        "limit": 22,
        "source": "https://oi-wiki.org/math/number-theory/gcd/",
        "card": "最大公约数、素数与同余运算是算法竞赛最常用的数论工具。",
        # 子专题递进：整除与 GCD/LCM → 素数判定与约数枚举 → 质因数分解/快速幂/同余 → 综合数论压轴
        "problems_override": [
            "abc148c",   # 600  [EX] Snack：求 lcm(A, B)，直接练辗转相除法 gcd
            "abc120b",   # 600  K-th Common Divisor：枚举公约数
            "abc149c",   # 700  Next Prime：试除法判素数
            "abc162c",   # 700  Sum of gcd of Tuples (Easy)：三元 GCD 枚举
            "abc144c",   # 800  Walk on Multiplication Table：O(sqrt N) 枚举因数对
            "abc179c",   # 800  A x B + C：调和级数/整除计数
            "cf-822a",   # 800  I'm bored with life：gcd(A!, B!) = min(A, B)!
            "abc109c",   # 900  Skip：差分数组全局 GCD
            "abc131c",   # 900  Anti-Division：倍数计数 + 容斥 lcm(C, D)
            "cf-26a",    # 900  Almost Prime：素数筛与质因数个数统计
            "abc070c",   # 1000 Multiple Clocks：多项 LCM 防溢出写法
            "cf-742a",   # 1000 Arpa’s hard exam：快速幂取模 / 周期规律
            "abc174c",   # 1100 Repsept：同余递推与鸽巢原理
            "cf-1033b",  # 1100 Square Difference：平方差分解 + 素性判定
            "abc052c",   # 1200 Factors of Factorial：N! 质因数分解 + 约数个数取模
            "cf-1068b",  # 1200 LCM：约数个数定理
            "abc125c",   # 1300 GCD on Blackboard：前后缀 GCD 维护
            "cf-236b",   # 1300 Easy Number Challenge：批量预处理约数个数
            "cf-1091c",  # 1400 New Year and the Sphere Transmission：约数枚举与等差求和
            "cf-1242a",  # 1500 Tile Painting：质因数分解与周期同色
            "cf-735d",   # 1600 Taxes：哥德巴赫猜想 + 素数判定
            "cf-235a",   # 1600 [BOSS] LCM Challenge：互质三元组最大 LCM 压轴
        ],
        "outro": "数论题的节奏：先小范围打表找规律，再靠 gcd、质因数分解与同余把结论证明并写成 O(√n) 或 O(log n) 代码。下一站把思维从数值升级到「点与边的状态空间」——图论与搜索。",
    },
    {
        "id": "graph-search",
        "title": "图论与搜索",
        "tags": ["dfs and similar", "bfs", "graphs", "trees", "shortest paths"],
        "limit": 15,
        "source": "https://oi-wiki.org/search/dfs/",
        "card": "搜索与图论把问题抽象为顶点与边构成的状态空间，通过 DFS 深入探索或 BFS 层层扩散求解。",
        # 子专题递进：图/树邻接表示入门 → 路径/网格遍历 → DFS 回溯与连通性 → 状态空间 BFS 与剪枝搜索压轴
        "problems_override": [
            "abc061b",   # 700  [EX] Counting Roads：无向图顶点度数统计，零基础图论第一关
            "abc166c",   # 800  Peaks：无向图邻接关系检查
            "abc163c",   # 800  management：有根树父子关系与子节点计数
            "abc065b",   # 900  Trained?：有向函数图路径遍历与判环
            "cf-1033a",  # 1000 King Escape：棋盘网格连通性 DFS/BFS 练习
            "abc075c",   # 1200 Bridge：删边 + DFS/BFS 判无向图连通性求割边
            "abc114c",   # 1200 755：经典递归 DFS 构造搜索树
            "abc054c",   # 1300 One-stroke Path：教科书级无向图 DFS 回溯哈密顿路径
            "abc165c",   # 1300 Many Requirements：多叉递归 DFS 枚举递增序列
            "cf-94b",    # 1300 Friends：邻接矩阵建图与三元团/独立集检验
            "abc119c",   # 1400 Synthetic Kadomatsu：4 分支状态递归 DFS
            "cf-475b",   # 1400 Strongly Connected City：有向网格图全源 DFS/BFS 连通性
            "cf-520b",   # 1400 Two Buttons：教科书级隐式状态图 BFS 最短路
            "cf-128a",   # 1500 Statues：带时间维度的二维状态空间 BFS
            "cf-150b",   # 1600 Quantity of Strings：对称约束建图 + DFS 数连通块
            "cf-244b",   # 1600 [BOSS] Undoubtedly Lucky Numbers：剪枝 DFS 搜索 10^9 双数字数
        ],
        "outro": "搜索的本质是把问题抽象成状态图上的遍历（DFS 深入回溯、BFS 层层求最短路），难的往往不是遍历模板，而是定义「什么是点、什么是边」。下一站学动态规划——它就是「不重复访问状态的记忆化搜索」。",
    },
    {
        "id": "dp-intro",
        "title": "动态规划入门",
        "tags": ["dp"],
        "limit": 20,
        "source": "https://oi-wiki.org/dp/basic/",
        "card": "动态规划把大问题拆成重叠子问题，通过定义状态与转移方程自底向上或记忆化求解。",
        # 子专题递进：网格与一维基础递推 → 爬楼梯/背包/Kadane → 多状态线性与记忆化 → 同余/博弈/约束计数 DP 压轴
        "problems_override": [
            "abc087c",   # 800  [EX] Candies：2xN 网格路径最大和，最直观 DP 起手
            "cf-1180a",  # 800  Alex and a Rhombus：基础一维递推关系
            "cf-894a",   # 800  QAQ：子序列线性状态机 DP
            "cf-1182a",  # 1000 Filling Shapes：铺砖计数递推
            "abc129c",   # 1100 Typical Stairs：教科书级避障爬楼梯 DP
            "cf-651a",   # 1100 Joysticks：二维记忆化搜索 / DP
            "abc099c",   # 1200 Strange Bank：经典完全背包最少硬币数 DP
            "cf-327a",   # 1200 Flipping Game：最大子段和 Kadane DP 变形
            "cf-998b",   # 1200 Cutting：奇偶平衡切分 + 背包/选择
            "cf-189a",   # 1300 Cut Ribbon：完全背包求恰好装满最大件数
            "cf-626b",   # 1300 Cards：三维状态可达性记忆化搜索
            "cf-534b",   # 1400 Covered Path：时间-速度二维状态 DP
            "cf-698a",   # 1400 Vacations：教科书级多状态线性 DP dp[i][0/1/2]
            "cf-1105c",  # 1500 Ayoub and Lost Array：同余模 3 计数 DP
            "cf-166e",   # 1500 Tetrahedron：四面体步数转移 DP
            "cf-417a",   # 1500 Elimination：经典背包最小代价 DP
            "cf-859c",   # 1500 Pie Rules：经典博弈逆推 DP
            "cf-991d",   # 1500 Bishwock：2xN 状压/状态转移 DP
            "cf-209a",   # 1600 Multicolored Marbles：交替子序列计数 DP
            "cf-431c",   # 1600 [BOSS] k-Tree：教科书级带约束路径和计数 DP
        ],
        "outro": "动态规划三件套：定义状态（不漏不重）、写出转移方程、安排计算顺序；一时推不出就先写暴力递归再加记忆化缓存。最后一站前往组合数学——把数论取模与计数思维融会贯通。",
    },
    {
        "id": "combinatorics",
        "title": "组合数学",
        "tags": ["combinatorics"],
        "limit": 16,
        "source": "https://oi-wiki.org/math/combinatorics/combination/",
        "card": "排列组合研究在给定约束下满足条件的方案总数，核心工具是加法原理、乘法原理与容斥原理。",
        # 子专题递进：基础组合对与分类计数 → 乘法原理与容斥 → 组合数预处理与高阶排列计数压轴
        "problems_override": [
            "abc159a",   # 500  [EX] The Number of Even Pairs：C(N,2) + C(M,2) 零门槛起手
            "abc175b",   # 700  Making Triangle：枚举不重不漏计数合法三元组
            "cf-554a",   # 900  Kyoya and Photobooks：简单去重计数
            "abc046b",   # 1000 Painting Balls with AtCoDeer：乘法原理 K*(K-1)^(N-1)
            "abc089c",   # 1000 March：5 类选 3 类加法+乘法原理
            "abc137c",   # 1000 Green Bin：分组统计 + C(k, 2) 组合对数
            "abc178c",   # 1000 Ubiquity：经典二元容斥原理 10^N - 2*9^N + 8^N
            "cf-610a",   # 1000 Pasha and Stick：矩形边长拆分计数
            "cf-535b",   # 1100 Tavas and SaDDas：按位二进制组合计数
            "abc050c",   # 1200 Lining Up：合法分布判定 + 2^(N/2) 乘法计数
            "cf-1514b",  # 1200 AND 0, Sum Big：按位独立乘法原理 n^k
            "cf-478b",   # 1300 Random Teams：极值分组与 C(k, 2)
            "cf-617b",   # 1300 Chocolate：相邻 1 间距乘法原理
            "cf-131c",   # 1400 The World is a Theatre：杨辉三角预处理组合数求和
            "cf-1081c",  # 1500 Colorful Bricks：组合数 C(n-1, k) * m * (m-1)^k
            "cf-1436c",  # 1500 Binary Search：模拟二分路径 + 排列组合计数
            "cf-1284c",  # 1600 [BOSS] New Year and Permutation：经典贡献法阶乘排列计数
        ],
        "outro": "组合计数的心法：按「不重不漏」的规则把方案分类拆步，加法原理、乘法原理与容斥串起来；拿不准就先写小范围暴力数一遍对拍。到这里九座算法群岛已全部走完——回题库页按标签自由探索，或回头把没加冕的岛补满。",
    },
]

# 精确类模块自动抽样回退过滤（仅在未配置 problems_override 时生效）
PRECISE_SKIP = {"binary-search", "dp-intro", "graph-search", "combinatorics"}
SKIP_TAGS_IF_PRECISE = {"implementation"}


def load_exam_ids():
    """与 scripts/oj.mjs 一致：从 content/exams/*.json 识别考试题，避免误入探险模块。"""
    exam_text = ""
    for f in glob.glob(os.path.join(ROOT, "content/exams/*.json")):
        exam_text += open(f, encoding="utf-8").read() + "\n"
    return exam_text


def stratified_by_rating_band(cand, limit):
    """按 100 分档均匀分层抽样（修复旧版档内截断只取 800/1100/1400 的断层问题）。"""
    if len(cand) <= limit:
        return sorted(cand, key=lambda p: (p["rating"], p["id"]))
    by_band = collections.defaultdict(list)
    for p in sorted(cand, key=lambda x: (x["rating"], x["id"])):
        band = (p["rating"] // 100) * 100 if p["rating"] else 800
        by_band[band].append(p)
    bands = sorted(by_band)
    picked = []
    # 轮询各 100 分档各取 1 题直到满足 limit，确保全程覆盖所有可用分档
    idx = {b: 0 for b in bands}
    while len(picked) < limit:
        progressed = False
        for b in bands:
            if idx[b] < len(by_band[b]) and len(picked) < limit:
                picked.append(by_band[b][idx[b]])
                idx[b] += 1
                progressed = True
        if not progressed:
            break
    picked.sort(key=lambda p: (p["rating"], p["id"]))
    return picked


def main():
    os.makedirs(OUT, exist_ok=True)
    exam_text = load_exam_ids()
    problems = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "content/oj/problems/*", "problem.json"))):
        d = json.load(open(f, encoding="utf-8"))
        if f'"{d["id"]}"' in exam_text or d.get("exam"):
            continue
        problems[d["id"]] = {
            "id": d["id"],
            "difficulty": d.get("difficulty"),
            "rating": d.get("rating") or 0,
            "tags": d.get("tags", []),
        }

    used = collections.Counter()
    report = {}
    for order, m in enumerate(MODULES):
        if m.get("problems_override"):
            missing = [pid for pid in m["problems_override"] if pid not in problems]
            if missing:
                raise SystemExit(f"模块 {m['id']} 引用了不存在或考试题：{missing}")
            picked = [problems[pid] for pid in m["problems_override"]]
            # 校验单调非降与跨岛去重
            for i in range(1, len(picked)):
                if picked[i]["rating"] < picked[i - 1]["rating"]:
                    raise SystemExit(
                        f"模块 {m['id']} 评分倒挂：{picked[i-1]['id']}({picked[i-1]['rating']}) -> {picked[i]['id']}({picked[i]['rating']})"
                    )
            for p in picked:
                if used[p["id"]] > 0:
                    raise SystemExit(f"跨模块重复收录：{p['id']} 在 {m['id']} 再次出现")
                used[p["id"]] += 1
        else:
            cand = [p for p in problems.values() if p["tags"] and set(p["tags"]) & set(m["tags"])]
            if m["id"] in PRECISE_SKIP:
                cand = [p for p in cand if not (set(p["tags"]) & SKIP_TAGS_IF_PRECISE)]
            cand = [p for p in cand if used[p["id"]] == 0]
            picked = stratified_by_rating_band(cand, m["limit"])
            for p in picked:
                used[p["id"]] += 1

        card_file = os.path.join(HERE, "module-cards", f"{m['id']}.md")
        data = {
            "format": "hiana-oj-module@1",
            "id": m["id"],
            "title": m["title"],
            "card": open(card_file, encoding="utf-8").read().strip() if os.path.exists(card_file) else SATA_NOTE + "\n\n" + m["card"],
            "source": m["source"],
            "outro": m.get("outro", ""),
            "order": order,
            "examples": [picked[0]["id"]] if picked else [],
            "problems": [p["id"] for p in picked],
        }
        with open(os.path.join(OUT, f"{m['id']}.json"), "w", encoding="utf-8") as f:
            f.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")

        ratings = [p["rating"] for p in picked]
        max_jump = max((ratings[i] - ratings[i - 1] for i in range(1, len(ratings))), default=0)
        abc_cnt = sum(1 for p in picked if p["id"].startswith("abc"))
        dist = collections.Counter(p["difficulty"] for p in picked)
        report[m["id"]] = {
            "order": order,
            "count": len(picked),
            "abc": abc_cnt,
            "cf": len(picked) - abc_cnt,
            "difficulty": dict(dist),
            "span": f"{min(ratings)}-{max(ratings)}",
            "max_jump": max_jump,
        }

    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Total unique problems across 9 islands: {len(used)} (duplicates: {sum(1 for c in used.values() if c > 1)})")


if __name__ == "__main__":
    main()
