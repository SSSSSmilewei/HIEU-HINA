"""生成探险模式的模块数据（故事 10.4，PRD v4 第 4 节：模块 = 知识点 = 一关）。

用法（仓库根目录）：python3 -I scripts/oj/explore.py

模块 = 题单的扩展（有序、上限 50）：知识点卡（OI Wiki，CC BY-SA 4.0 + SATA：署名 + 原链 + star）
→ 例题 → 题组（难度层层累积：easy → medium → hard）→ 通关标记。

知识点卡是 OI Wiki 的**原文摘录**（2026-12-06 评审要求，不是 AI 改写）——素材抓取存
.staging/oj-cache/oiwiki-paragraphs.json，下面 card 字段逐字选自对应页面段落，
只清理了 KaTeX 渲染伪影（比如「±1±1」写成「±1」）；改卡片去对应 OI Wiki 页面找原文。

选题规则：
- 只从刷题区题库（content/oj/problems/）选，按模块 tags 过滤（CF 官方标签，英文原样）；
- 模块内按难度层层累积排序，同一档内按 rating 升序；
- 一道题最多进两个模块（先到的模块优先），避免进度到处重复；
- 精确类模块（二分、动态规划、图论搜索、组合数学）**跳过同时带 implementation / brute force
  标签的题**：CF 给入门题乱挂精确标签很常见（2026-12-06 评审举例「图论与搜索」里的纯模拟题），
  宁可题少，不收错题；最终选题清单仍需人工复核；
- 每个模块的第一题是例题（examples），配讲解是后续工作。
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
        "limit": 30,
        "card": "枚举（Enumerate）是基于已有知识来猜测答案的一种问题求解策略。\n\n枚举的思想是不断地猜测，从可能的集合中一一尝试，然后再判断题目的条件是否成立。",
        "source": "https://oi-wiki.org/basic/enumerate/",
    
        # 章节收尾：这一类题的通用思路（学习路径参照 OI Wiki 基础篇）
        "outro": "模拟题没有万能公式：先把「状态」和「每一步会发生什么」用纸笔推清楚，再动手写；写完拿样例逐步核对。下一站学贪心——先猜策略再证明。",
    },
    {
        "id": "greedy",
        "title": "贪心",
        "tags": ["greedy"],
        "limit": 30,
        "card": "贪心算法（greedy algorithm），是用计算机来模拟一个「贪心」的人做出决策的过程。这个人十分贪婪，每一步行动总是按某种指标选取最优的操作。而且他目光短浅，总是只看眼前，并不考虑以后可能造成的影响。\n\n可想而知，并不是所有的时候贪心法都能获得最优解，所以一般使用贪心法的时候，都要确保自己能证明其正确性。\n\n常见的证明思路包括交换论证和数学归纳法，两者也可以结合使用。",
        "source": "https://oi-wiki.org/basic/greedy/",
    
        # 章节收尾：这一类题的通用思路（学习路径参照 OI Wiki 基础篇）
        "outro": "贪心题的套路：先大胆猜一个「每步取最优」的策略，再用交换论证说服自己（交换任意两步不会更优），过了这两关再写代码。下一站学二分——「答案有单调性就二分」。",
    },
    {
        "id": "sorting",
        "title": "排序与简单处理",
        "tags": ["sortings"],
        "limit": 20,
        "card": "排序算法（Sorting algorithm）是一种将一组特定的数据按某种顺序进行排列的算法。排序算法多种多样，性质也大多不同。\n\n稳定性是指相等的元素经过排序之后相对顺序是否发生了改变。",
        "source": "https://oi-wiki.org/basic/sort-intro/",
    
        # 章节收尾：这一类题的通用思路（学习路径参照 OI Wiki 基础篇）
        "outro": "排序题的通用思路：想清楚「按什么键排、排完之后怎么用」（贪心去重、二分前提、中位数……），再决定手写还是库函数。下一站学排序——贪心常常要先排序再选取。",
    },
    {
        "id": "binary-search",
        "title": "二分查找",
        "tags": ["binary search"],
        "limit": 20,
        "card": "二分查找（binary search），也称折半搜索（half-interval search）、对数搜索（logarithmic search），是用来在一个有序序列中查找某一元素的算法。\n\n它每次访问数组当前部分的中间元素，如果中间元素刚好是要找的，就结束搜索过程；如果中间元素小于所查找的值，那么左侧的元素都不大于中间元素，不可能有所查找的元素，只需到右侧查找；如果中间元素大于所查找的值同理，只需到左侧查找。",
        "source": "https://oi-wiki.org/basic/binary/",
    
        # 章节收尾：这一类题的通用思路（学习路径参照 OI Wiki 基础篇）
        "outro": "二分的关键永远是两件事：确认答案区间有单调性，然后把边界条件写对（左闭右开还是双闭合，死循环检查）。下一站把「分步决策」升级成「状态图」——图论与搜索。",
    },
    {
        "id": "graph-search",
        "title": "图论与搜索",
        "tags": ["dfs and similar", "graphs", "trees", "shortest paths"],
        "limit": 22,
        "card": "在搜索算法中，该词常常指利用递归函数方便地实现暴力枚举的算法，与图论中的 DFS 算法有一定相似之处，但并不完全相同。\n\n该类搜索算法的特点在于，将要搜索的目标分成若干「层」，每层基于前几层的状态进行决策，直到达到目标状态。",
        "source": "https://oi-wiki.org/search/dfs/",
        # 2026-12-06 评审 + 人工逐题核对：CF 标签的图论题大半是错标（纯模拟/数学），
        # 这组是逐题看过题意的真图论/搜索题，按难度排序；池子太小，等 CSES 图论章节补。
        "problems_override": ["cf-1033a", "cf-370a", "cf-94b", "cf-520b", "cf-475b", "cf-128a", "cf-431c"],
    
        # 章节收尾：这一类题的通用思路（学习路径参照 OI Wiki 基础篇）
        "outro": "搜索的本质：把问题变成状态图上的遍历（DFS 深入、BFS 层层扩散），难的不是写遍历，而是设计「什么是点、什么是边」。下一站学动态规划——它就是「不重复访问状态的搜索」。",
    },
    {
        "id": "dp-intro",
        "title": "动态规划入门",
        "tags": ["dp"],
        "limit": 29,
        "card": "本页面主要介绍了动态规划的基本思想，以及动态规划中状态及状态转移方程的设计思路，帮助各位初学者对动态规划有一个初步的了解。\n\n注意到这样一个事实，一条最优的路径，它的每一步决策都是最优的。",
        "source": "https://oi-wiki.org/dp/basic/",
    
        # 章节收尾：这一类题的通用思路（学习路径参照 OI Wiki 基础篇）
        "outro": "动态规划三件套：定义状态（不漏不重）、写转移方程、安排计算顺序（保证算它时它依赖的都算好了）。想不出就先写暴力搜索再加记忆化。下一站补数学工具——数学与数论。",
    },
    {
        "id": "math",
        "title": "数学与数论",
        "tags": ["math", "number theory"],
        "limit": 30,
        "card": "最大公约数即为 Greatest Common Divisor，常缩写为 gcd。\n\n一组整数的公约数，是指同时是这组数中每一个数的约数的数。±1 是任意一组整数的公约数。\n\n一组整数的最大公约数，是指所有公约数里面最大的一个。",
        "source": "https://oi-wiki.org/math/number-theory/gcd/",
    
        # 章节收尾：这一类题的通用思路（学习路径参照 OI Wiki 基础篇）
        "outro": "数学题的节奏：小范围打表找规律 → 猜结论 → 证明或对拍验证；gcd、质数、模运算这些工具要熟到手写。下一站换换口味——字符串基础。",
    },
    {
        "id": "strings",
        "title": "字符串基础",
        "tags": ["strings"],
        "limit": 25,
        "card": "一个字符串 S 是将 n (n≥0) 个字符顺次排列形成的序列，n 称为 S 的长度，表示为 |S|。特别地，n=0 时 S 不含任何字符，称为空串，记作 ε。\n\n字符串 S 的子串 S[i..j]，i≤j，表示 S 串中从 i 到 j 这一段，也就是顺次排列 S[i], S[i+1], …, S[j] 形成的字符串。",
        "source": "https://oi-wiki.org/string/basic/",
    
        # 章节收尾：这一类题的通用思路（学习路径参照 OI Wiki 基础篇）
        "outro": "字符串题大多从暴力匹配开始想，想清楚「比较什么、什么时候可以跳过」，自然引出哈希和自动机。下一站是组合数学，也是这条路线的最后一站。",
    },
    {
        "id": "combinatorics",
        "title": "组合数学",
        "tags": ["combinatorics"],
        "limit": 21,
        "card": "排列组合是组合数学中的基础。排列就是指从给定个数的元素中取出指定个数的元素进行排序；组合则是指从给定个数的元素中仅仅取出指定个数的元素，不考虑排序。排列组合的中心问题是研究给定要求的排列和组合可能出现的情况总数。排列组合与古典概率论关系密切。\n\n完成一个工程可以有 n 类办法，aᵢ (1≤i≤n) 代表第 i 类方法的数目，那么完成这件事共有 S = a₁ + a₂ + ⋯ + aₙ 种不同的方法（加法原理）。\n\n完成一个工程需要分 n 个步骤，aᵢ (1≤i≤n) 代表第 i 个步骤的不同方法数目，那么完成这件事共有 S = a₁ × a₂ × ⋯ × aₙ 种不同的方法（乘法原理）。",
        "source": "https://oi-wiki.org/math/combinatorics/combination/",
    
        # 章节收尾：这一类题的通用思路（学习路径参照 OI Wiki 基础篇）
        "outro": "组合计数的心法：按「不重不漏」的规则把方案分类，加法原理乘法原理串起来；想不清就先写暴力数一遍对照。到这里九个模块走完了——回题库页按标签继续刷，或回头把没拿满的模块补完。",
    },
]

# 精确类模块：跳过同时带 implementation 标签的题（CF 给入门模拟题乱挂精确标签很常见，评审指出）。
# brute force 不排除——「dp / 暴力双解」「搜索即有序暴力」的组合常见且合理。
PRECISE_SKIP = {"binary-search", "dp-intro", "graph-search", "combinatorics"}
SKIP_TAGS_IF_PRECISE = {"implementation"}


def main():
    os.makedirs(OUT, exist_ok=True)
    problems = []
    for f in sorted(glob.glob(os.path.join(ROOT, "content/oj/problems/*", "problem.json"))):
        d = json.load(open(f, encoding="utf-8"))
        if "exam" in d:
            continue
        problems.append({
            "id": d["id"],
            "difficulty": d.get("difficulty"),
            "rating": d.get("rating") or 0,
            "tags": d.get("tags", []),
        })
    used = collections.Counter()
    rank = {"easy": 0, "medium": 1, "hard": 2}
    report = {}
    for m in MODULES:
        if m.get("problems_override"):
            # 人工核对过的固定题单（只过滤已下架/不存在的）
            picked = [p for p in problems if p["id"] in m["problems_override"]]
            picked.sort(key=lambda p: m["problems_override"].index(p["id"]))
            for p in picked:
                used[p["id"]] += 1
        else:
            cand = [p for p in problems if p["tags"] and set(p["tags"]) & set(m["tags"])]
            if m["id"] in PRECISE_SKIP:
                cand = [p for p in cand if not (set(p["tags"]) & SKIP_TAGS_IF_PRECISE)]
            # 难度层层累积，同档按 rating 升序；一题最多进两个模块
            cand = [p for p in cand if used[p["id"]] < 2]
            cand.sort(key=lambda p: (rank.get(p["difficulty"], 9), p["rating"], p["id"]))
            # 分层取题：每档按池子里的占比分配名额（保证「层层累积」而不是截断后全是最简单的），
            # 再按 easy → medium → hard 的顺序拼起来
            pool = collections.Counter(p["difficulty"] for p in cand)
            picked = []
            if cand:
                total = len(cand)
                quota = {d: min(pool[d], max(1, round(m["limit"] * pool[d] / total))) for d in ("easy", "medium", "hard") if pool[d]}
                # 名额多了从大的档里减回来
                excess = sum(quota.values()) - m["limit"]
                for d in sorted(quota, key=lambda x: -quota[x]):
                    if excess <= 0:
                        break
                    cut = min(excess, quota[d] - 1) if len(quota) > 1 else min(excess, quota[d])
                    quota[d] -= cut
                    excess -= cut
                for d in ("easy", "medium", "hard"):
                    if d in quota:
                        picked += [p for p in cand if p["difficulty"] == d][: quota[d]]
            for p in picked:
                used[p["id"]] += 1
        data = {
            "format": "hiana-oj-module@1",
            "id": m["id"],
            "title": m["title"],
            "card": (open(os.path.join(HERE, "module-cards", f"{m['id']}.md"), encoding="utf-8").read().strip()
                     if os.path.exists(os.path.join(HERE, "module-cards", f"{m['id']}.md"))
                     else SATA_NOTE + "\n\n" + m["card"]),
            "source": m["source"],
            "outro": m.get("outro", ""),
            "order": MODULES.index(m),
            "examples": [picked[0]["id"]] if picked else [],
            "problems": [p["id"] for p in picked],
        }
        with open(os.path.join(OUT, f"{m['id']}.json"), "w", encoding="utf-8") as f:
            f.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        dist = collections.Counter(p["difficulty"] for p in picked)
        report[m["id"]] = {"count": len(picked), "difficulty": dict(dist)}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
