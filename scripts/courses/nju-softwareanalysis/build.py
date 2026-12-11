#!/usr/bin/env python3
"""nju-softwareanalysis 课程包生成：写 content/courses/nju-softwareanalysis/course.json。

数据来源（换学期可重跑、可替换）：
- 官方课程主页 https://tai-e.pascal-lab.net/lectures.html（2026-12-11 抓取核对）：
  16 讲、每讲的官方幻灯片 PDF 与 B 站官方链接 BV 号全部来自该页。
- 教师组主页 https://pascal-group.bitbucket.io/teaching.html。
- 官方实验作业（太阿 Tai-e 教学版）https://tai-e.pascal-lab.net/intro/overview.html，
  站内作业包按官方 A1–A8 的主题改编（见 content/oj/assignments/nju-softwareanalysis/）。
- 课程介绍与先修来自 csdiy.wiki（MIT 许可），已在 intro.community 里注明。

讲义正文（<页 id>.md / <id>.en.md）由本脚本之外的生产线写入同目录，本脚本只管 course.json。

用法：python3 scripts/courses/nju-softwareanalysis/build.py
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/nju-softwareanalysis/course.json")

BILI = "https://www.bilibili.com/video/"
SLIDES = "https://tai-e.pascal-lab.net/lectures/"

# 官方主页 lectures.html 上逐讲核对的视频 BV 号（2020 春季学期录像，up 主「甜品专家」，
# 官方课程页直接链接这些 BV）
LECTURES = [
    # (id, 标题, periods, BV, 幻灯片文件名, 官方英文讲名)
    ("l01-intro", "第 1 讲 课程介绍与静态分析导论", 2, "BV1b7411K7P4", "1_Intro.pdf", "Course Introduction"),
    ("l02-ir", "第 2 讲 中间表示：三地址码与控制流图", 3, "BV1zE411s77Z", "2_IR.pdf", "Intermediate Representation"),
    ("l03-dfa-applications-1", "第 3 讲 数据流分析应用（上）：到达定值与活跃变量", 3, "BV1oE411K79d", "3-4_DFA-AP.pdf", "Data Flow Analysis - Applications I"),
    ("l04-dfa-applications-2", "第 4 讲 数据流分析应用（下）：可用表达式", 3, "BV19741197zA", None, "Data Flow Analysis - Applications II"),
    ("l05-dfa-foundations-1", "第 5 讲 数据流分析基础（上）：格与不动点", 3, "BV1A741117it", "5-6_DFA-FD.pdf", "Data Flow Analysis - Foundations I"),
    ("l06-dfa-foundations-2", "第 6 讲 数据流分析基础（下）：MOP 与 Worklist 求解器", 3, "BV1964y1M7nL", None, "Data Flow Analysis - Foundations II"),
    ("l07-interprocedural", "第 7 讲 过程间分析：调用图与类层次分析", 3, "BV1GQ4y1T7zm", "Inter.pdf", "Interprocedural Analysis"),
    ("l08-pointer-analysis", "第 8 讲 指针分析导论", 2, "BV1gg4y1z78p", "PTA.pdf", "Pointer Analysis"),
    ("l09-pointer-foundations-1", "第 9 讲 指针分析基础（上）：规则与指针流图", 3, "BV1NS4y1Q7UJ", "PTA-FD.pdf", "Pointer Analysis - Foundations I"),
    ("l10-pointer-foundations-2", "第 10 讲 指针分析基础（下）：字段敏感与算法实现", 3, "BV1fb4y1i7HY", None, "Pointer Analysis - Foundations II"),
    ("l11-context-sensitivity-1", "第 11 讲 上下文敏感指针分析（上）", 3, "BV1wQ4y1v72e", "PTA-CS.pdf", "Pointer Analysis - Context Sensitivity I"),
    ("l12-context-sensitivity-2", "第 12 讲 上下文敏感指针分析（下）", 3, "BV1aR4y1x7Zk", None, "Pointer Analysis - Context Sensitivity II"),
    ("l13-security", "第 13 讲 面向安全的静态分析：污点分析", 3, "BV1Fq4y1B74m", "Security.pdf", "Static Analysis for Security"),
    ("l14-datalog", "第 14 讲 基于 Datalog 的程序分析", 3, "BV1wa411k7Uv", "Datalog.pdf", "Datalog-Based Program Analysis"),
    ("l15-ifds", "第 15 讲 CFL 可达性与 IFDS", 3, "BV1gL411j7vS", "IFDS.pdf", "CFL-Reachability and IFDS"),
    ("l16-soundiness", "第 16 讲 Soundness 与 Soundiness", 2, "BV1d3411s7tt", "Soundiness.pdf", "Soundness and Soundiness"),
]

# 站内作业包（assignment.json 的 item 字段对到这里）
ASSIGNMENTS = [
    ("a1-dataflow", "作业 1：数据流分析（活跃变量与可用表达式）", 3, "l04-dfa-applications-2",
     "官方作业 A1（活跃变量分析与迭代求解器）", "https://tai-e.pascal-lab.net/pa1.html"),
    ("a2-constant", "作业 2：常量传播与死代码检测", 3, "l06-dfa-foundations-2",
     "官方作业 A2（常量传播）与 A3（死代码检测）", "https://tai-e.pascal-lab.net/pa2.html"),
    ("a3-interprocedural", "作业 3：类层次分析与调用图构建", 3, "l07-interprocedural",
     "官方作业 A4（类层次分析与过程间常量传播）", "https://tai-e.pascal-lab.net/pa4.html"),
    ("a4-pointer", "作业 4：指针分析（Andersen 与指针流图）", 3, "l10-pointer-foundations-2",
     "官方作业 A5（非上下文敏感指针分析）", "https://tai-e.pascal-lab.net/pa5.html"),
    ("a5-security", "作业 5：污点分析与 Datalog 求解器", 3, "l14-datalog",
     "官方作业 A8（污点分析）与第 14 讲 Datalog 内容", "https://tai-e.pascal-lab.net/pa8.html"),
]


def vid(n, label):
    return {"kind": "video", "label": label, "url": f"{BILI}{n}"}


def slide(name):
    return {"kind": "slides", "label": "官方幻灯片（英文，PDF）", "url": SLIDES + name}


def lecture_item(lid, title, periods, bv, pdf, en):
    it = {
        "id": lid,
        "kind": "lecture",
        "title": title,
        "periods": periods,
        "pages": [{"id": lid, "title": title}],
        "videos": [vid(bv, f"本讲录像 · B 站（2020 春季，官方链接）")],
        "links": [],
        "practice": [],
    }
    if pdf:
        it["links"].append(slide(pdf))
    return it


def assignment_item(aid, title, periods, note, url):
    return {
        "id": aid,
        "kind": "assignment",
        "title": title,
        "periods": periods,
        "pages": [],
        "videos": [],
        "links": [{"kind": "assignments", "label": f"官方实验文档（{note}）", "url": url}],
        "practice": [],
    }


# ---------------------------------------------------------------- 练手题（讲义理解检查）
# 只检查有没有看懂本讲，不刷题。origin 一律 review（自编复习题），choice 的 answer 是下标。

def choice(qid, prompt, options, answer, explain):
    return {"id": qid, "type": "choice", "origin": "review", "prompt": prompt,
            "options": options, "answer": answer, "explain": explain}


def blank(qid, prompt, answer, explain):
    return {"id": qid, "type": "text", "origin": "review", "prompt": prompt,
            "answer": answer, "explain": explain}


P = {}

P["l01-intro"] = [
    choice("rice-theorem", "关于 Rice 定理，下面哪种说法是对的？",
           ["任何关于程序运行结果的非平凡语义性质都不可判定，静态分析只能给出近似答案",
            "所有程序性质都可以用静态分析精确判定",
            "Rice 定理只适用于函数式语言"], 0,
           "Rice 定理：程序的任何非平凡语义性质都不可判定。所以静态分析不可能既完备（sound）又精确（complete），只能在两者间取舍。"),
    choice("sound-complete", "一个分析是 sound 的（完备的），意味着？",
           ["报告「有」时一定有；但可能有漏报（false negative）",
            "报告「有」时一定有；但可能有误报（false positive）",
            "既无误报也无漏报"], 1,
           "sound（完备）：真实行为 ⊆ 分析结果，宁可误报不可漏报，用于安全审计；complete（精确）：分析结果 ⊆ 真实行为，可用于编译优化。两者不可兼得时按用途取舍。"),
    blank("static-analysis-def", "用一句话写：静态分析是在（　）程序的前提下，分析并推断程序行为、判定程序是否满足给定性质。",
          ["不运行"], "静态 = 不运行程序。这既是它的优势（能提前发现缺陷），也是它必须近似的根源（Rice 定理）。"),
]

P["l02-ir"] = [
    choice("3ac-operands", "三地址码指令 `a = b + c` 里操作数可以是什么？",
           ["只能是常数", "只能是命名变量", "常数、命名变量或编译器生成的临时变量；每条指令至多三个操作数"], 2,
           "三地址码：每条指令至多三个操作数（两个操作数 + 一个结果），操作数可以是常数、命名变量或编译器生成的临时变量。"),
    choice("cfg-nodes", "把三地址码组织成控制流图（CFG）时，最基本的节点单位是什么？",
           ["一条三地址码指令", "一个基本块（basic block）：只能从第一条进入、从最后一条离开的连续指令序列",
            "一个函数"], 1,
           "原子单位是单条指令，但实际分析通常以基本块为节点（块内指令线性排列），边表示可能的控制转移。"),
    blank("ir-advantage", "编译器不直接在源代码或抽象语法树上做分析，而是先转成中间表示（IR），写出两点典型理由：（　）。",
          ["与语言无关、与目标机器无关"], "IR 是「与具体语言解耦、与具体机器解耦」的公共底座，分析、优化、代码生成都建立在它上面，可复用且更贴近机器语义。"),
]

P["l03-dfa-applications-1"] = [
    choice("rd-transfer", "到达定值分析（Reaching Definitions）中，一条 `x = …` 的传递函数是 IN − {x 的旧定值} ∪ {这条新定值}。这体现了什么原则？",
           ["强更新（strong update）：重新定值杀死（kill）所有旧的 x 定值",
            "弱更新：新旧定值都要保留", "与定值无关"], 0,
           "「先 kill 再 gen」：新的定值覆盖同变量的旧定值，这正是到达定值是 may 分析、但仍然强更新的关键。"),
    choice("lv-direction", "活跃变量分析（Live Variables）的数据流方向是？",
           ["前向（forward）", "后向（backward）：从出口往入口推", "双向"], 1,
           "活跃变量问「这个点的值之后还会不会被用」，答案取决于未来，所以必须后向分析；这是课程里第一个后向分析例子。"),
    choice("may-must", "「到达定值」与「可用表达式」分别属于哪类分析？",
           ["都是 may 分析", "到达定值是 may，可用表达式是 must", "到达定值是 must，可用表达式是 may"], 1,
           "may 分析（并集合并）回答「可能」——路径上有即可；must 分析（交集合并）回答「一定」——所有路径都要满足。可用表达式用于公共子表达式消除，误删会算错，所以必须 must。"),
]

P["l04-dfa-applications-2"] = [
    choice("ae-boundary", "可用表达式分析的边界条件是：入口处 IN[entry] 设成什么？",
           ["全集（所有表达式都可用）", "空集", "无所谓"], 1,
           "入口处什么都没算过，任何表达式都不可用，必须初始化为空；而 may 分析的边界初始化为空、其它结点初始化为空或全集则由单调性需要决定。"),
    choice("ae-vs-lv", "可用表达式分析与活跃变量分析都能用于死代码消除。它们的分工是？",
           ["活跃变量找「赋值后再也不会被读」的死赋值；可用表达式找可以删除的重复计算",
            "两者作用完全相同", "可用表达式找死赋值，活跃变量找重复计算"], 0,
           "死赋值消除（删除对死变量的赋值）靠活跃变量分析；公共子表达式消除（重复计算直接用旧值）靠可用表达式分析。"),
    blank("ae-transfer", "可用表达式分析中 `x = a + b` 这条指令的 gen 与 kill 分别是什么（设 e 是表达式、def(e) 是 e 中被定值的变量）？gen(e) - kill(e) 中的 kill 指的是（　）。",
          ["所有含 x 的表达式被杀死"], "kill(e) = {e' : def(e') ∋ x}——凡用到 x 的旧表达式全部失效；gen = {a+b} 本身（x 不在 a+b 里时）。"),
]

P["l05-dfa-foundations-1"] = [
    choice("lattice-join", "数据流分析把「程序的所以可能取值」抽象成格（半格）。格上的 join（⊓/⊔）运算对应程序里的什么？",
           ["控制流汇合点（merge）的近似合并", "循环", "函数调用"], 0,
           "控制流汇合（if 两条分支汇合、循环回边）在格上做 meet/join；may 分析用并（集合并），must 分析用交。"),
    choice("fixpoint-exist", "不动点定理保证迭代算法收敛的条件是？",
           ["格高度有限 + 传递函数单调", "只要格是有限的", "只要传递函数是线性的"], 0,
           "有限高度格保证最多迭代 h×n 次到达不动点，单调传递函数保证迭代序列单调上升（或下降）不会震荡。这两个条件一起给出不动点定理。"),
    blank("monotonicity", "为什么传递函数必须单调？用一句话：若 x ⊑ y 则 f(x) ⊑ f(y)；不单调的话，迭代可能（　）。",
          ["不收敛", "震荡", "不收敛（在格里来回震荡）"], "单调性让迭代序列严格沿格的链爬升，有限高度保证终止；破坏单调性就没有不动点定理的保护。"),
]

P["l06-dfa-foundations-2"] = [
    choice("mop-vs-iter", "MOP（meet-over-all-paths）解与迭代算法得到的解相比？",
           ["迭代解一定等于 MOP 解", "迭代解可能比 MOP 精确度低（sound 但可能不精确），传递函数满足分配律时才相等",
            "迭代解比 MOP 更精确"], 1,
           "迭代算法在汇合点先 meet 再过传递函数，MOP 是每条路径分别过传递函数最后 meet；一般 f(x⊓y) ⊑ f(x)⊓f(y)，只有 f 分配时才相等。这解释了「迭代解 sound 但可能不够精确」。"),
    choice("worklist-why", "Worklist 算法相比朴素迭代，改进在哪？",
           ["结果更精确", "只把「受影响的结点」重新入队，跳过无关计算，收敛更快，结果相同",
            "不需要初始化"], 1,
           "Worklist 是求解顺序的优化：谁被改变谁重算，收敛到同一个最小/最大不动点，但省掉大量无效迭代。"),
    blank("worklist-init", "Worklist 求解器初始化时把哪些结点放进工作表？答案是：全部结点（或从入口按序放入）。may 与 must 分析在结点初值上的差别是：may 初始化为（　），must 初始化为顶元素。",
          ["空集（底元素）"], "初值选取由单调性决定：may 从 ⊥ 出发向上爬，must 从 ⊤ 出发向下走。"),
]

P["l07-interprocedural"] = [
    choice("cha-precision", "类层次分析（CHA）做调用图时，对 `a.f()`（a 的声明类型是 A）解析目标方法的依据是？",
           ["A 及其所有子类里名叫 f 的方法（声明类型的子类型闭包内查找）",
            "只看 A.f 本身", "运行时实际类型"], 0,
           "CHA 忽略数据流、只用类型层次：声明类型 A 的所有子类都可能，解析出 {C.f | C ⊑ A 且 C 链上定义或继承了 f}。它快而不精确。"),
    choice("cha-vs-pta", "CHA、指针分析、RTA 三种调用图构建方法中，精确度与开销的关系是？",
           ["指针分析最精确最贵，CHA 最快最粗", "CHA 最精确", "三者开销相同"], 0,
           "课程给出的顺序：CHA 最快但歧义边最多；指针分析（如指针为空的分支可剪）更精确但开销大。调用图是所有过程间分析的地基。"),
    blank("icfg-parts", "过程间控制流图（ICFG）由每个方法的 CFG 加上两类边构成：调用边（call → 被调方法入口）与（　）。",
          ["返回边", "return 边"], "call-to-return 边之外的两类跨方法边是 call edge 与 return edge；参数沿调用边传、返回值沿返回边传。"),
]

P["l08-pointer-analysis"] = [
    choice("pta-vs-cha", "相对 CHA，指针分析构建调用图的额外收益是？",
           ["能算出变量可能指向哪些对象，从而剪掉不可能的调用（如 v 为空指针类型）",
            "速度更快", "不需要类层次信息"], 0,
           "指针分析回答「v 可能指向哪些堆对象」，虚调用只分派到被指向对象的类上的方法，比 CHA 的子类型闭包精确得多，代价是要解指针。"),
    choice("fs-vs-fsens", "流不敏感（flow-insensitive）指针分析的意思是？",
           ["忽略语句顺序，整个方法里每个变量一个指向集",
            "按语句顺序逐步更新指向集", "只分析控制流图"], 0,
           "Andersen 式分析就是流不敏感：不关心 x=y 在 x=z 之前还是之后，只收集约束。流敏感更精确但开销大得多。"),
    blank("pta-inputs", "指针分析需要处理哪五种核心语句？new（分配）、赋值（copy）、（　）、load、store。",
          ["字段访问", "字段读写", "field access"], "五种：x = new T、x = y、x.f = y（store）、y = x.f（load）、调用（call，做调用图时）。"),
]

P["l09-pointer-foundations-1"] = [
    choice("pfg-node", "指针流图（PFG）的节点和边分别是什么？",
           ["节点是指针变量（与对象），边 x→y 表示 x 指向的对象会流向 y",
            "节点是语句，边是控制流", "节点是堆对象"], 0,
           "PFG 由指针分析规则推导出来：有约束「y 的指向集 ⊆ x 的指向集」就加边 x→y（注意方向与依赖相反），边上流动的是堆对象。"),
    choice("andersen-rule", "Andersen 包含式分析对 `x = y` 建立的约束是？",
           ["pt(x) ⊆ pt(y)", "pt(y) ⊆ pt(x)", "pt(x) = pt(y)"], 1,
           "x = y 意味着 y 指向的对象 x 也指向：pt(y) ⊆ pt(x)。这是一条包含约束，全部约束联立后求最小解。"),
    blank("pta-solve", "把全部包含约束建好后，求最小模型的经典做法是什么？（提示：从空模型开始反复沿约束传播，直到没有任何新对象加入任何指向集）",
          ["不动点迭代", "迭代到不动点", "迭代求解"], "约束求解 = 从空模型开始反复传播（约束图上做可达性/传递闭包），直到没有新对象可加入任何指向集，即最小不动点。"),
]

P["l10-pointer-foundations-2"] = [
    choice("store-load-rules", "字段敏感指针分析中，store `x.f = y` 的传播规则是？",
           ["对每个 o ∈ pt(x)：pt(y) ⊆ pt(o.f)",
            "pt(y) ⊆ pt(x)", "pt(x.f) ⊆ pt(y)"], 0,
           "store：x 指向的对象 o 的字段 f 要接收 y 的指向集；load `y = x.f` 反过来：对每个 o ∈ pt(x)，pt(o.f) ⊆ pt(y)。字段敏感让「同一个对象的不同字段」指向集分开。"),
    choice("pta-worklist", "指针分析求解器把「新指向边」和「新指向对象」分别放进哪个结构处理？",
           ["全部进一个队列", "PFG 变化进 WorkList（处理指针边），对象传播沿 PFG 做 diff 传播",
            "递归即可，不需要队列"], 1,
           "与数据流 worklist 同思想：新增的 PFG 边入队重新处理；每个节点的新对象集沿出边做增量（diff）传播，避免全图重算。"),
    blank("pta-call", "指针分析里的调用规则 Call：对 l: x = k.f(a)，每个接收者对象 o ∈ pt(k) 做两件事：把 o 的类型解析出的方法 m 记为调用目标（构建调用图），再把实参指向集沿参数边传播。这句里的「每个接收者对象」英文术语是（　）。",
          ["receiver object"], "receiver objects（接收者对象）决定虚调用的目标方法，是「指针分析构建调用图」的机制核心。"),
]

P["l11-context-sensitivity-1"] = [
    choice("cs-why", "上下文敏感（call-site sensitivity）指针分析解决什么问题？",
           ["同一方法在不同调用点被分开分析，避免不同上下文的指向集混在一起（context-insensitivity 的不精确）",
            "让分析更快", "让格更低"], 0,
           "无上下文时，foo 被多处调用，其内所有变量的指向集合并成一个大集合，产生「跨调用点污染」；上下文敏感给每个调用点一个独立副本。"),
    choice("kcfa-meaning", "k-CFA 的 k 是什么意思？",
           ["每个上下文保留最近 k 个调用点，k 越大越精确也越贵",
            "分析 k 次迭代", "保留 k 个对象"], 0,
           "k-CFA 把上下文截断为最近 k 个调用点；k=0 即上下文不敏感。实践中 k=2、3 常见，继续加大收益递减。"),
    blank("cs-caller", "构造新上下文的方式：进入被调方法时把（　）拼进当前上下文（call-site sensitivity 的语境下）。",
          ["当前调用点", "调用点标签"], "context' = context ⌢ call-site：新上下文 = 调用者的上下文接上本次调用点；超长就截断保留最近 k 个。"),
]

P["l12-context-sensitivity-2"] = [
    choice("heap-cs", "上下文敏感堆（context-sensitive heap）为什么必要？",
           ["不同上下文里分配的对象合并成一个结点会让指向集无法区分，字段写读互相污染",
            "为了省内存", "只有 C 语言需要"], 0,
           "只对指针上下文敏感、对堆不敏感时，`x = new T` 在两处调用里都指向同一个抽象对象 a；合并的 store/load 让两个上下文的指向集串味，上下文敏感就白做了。"),
    choice("obj-sens", "对象敏感（object sensitivity）与调用点敏感相比？",
           ["对 OO 语言通常更精确更省内存，用接收者对象的分配点当上下文",
            "完全等价", "更粗但更快"], 0,
           "对象敏感以「接收者的分配点」为上下文标签，天然区分同名方法在不同接收者上的调用；实证上对 Java 类语言精度好于 k-CFA 且上下文数更少。"),
    blank("cs-tradeoff", "上下文敏感的代价一句话：分析状态按上下文（　）倍增，时空开销都涨。",
          ["成倍", "指数"], "每个上下文一份指向集与 PFG 副本；k 层调用链上下文数可达方法数^k 量级，所以 k 与截断策略是精度/开销的旋钮。"),
]

P["l13-security"] = [
    choice("taint-model", "污点分析（Taint Analysis）的三大要素是？",
           ["source（污点从哪来）、sink（危险操作在哪）、污点如何在数据流里传播",
            "加密、签名、审计", "格、函数、迭代"], 0,
           "source 引入污点（如用户输入）、sink 是危险用法（如命令执行），分析判定「污点数据能否不经清洗流到 sink」。"),
    choice("taint-vs-pta", "把污点分析架在指针分析上的做法是？",
           ["把污点当「对象」，复用指针分析的传播规则（污点对象沿赋值/字段流动）",
            "与指针分析无关", "污点分析必须在数据流分析之后单独做"], 0,
           "课程实现（官方作业 A8）正是把 source 返回的污点视作对象，指针分析的 PFG 传播自然把污点带到 sink 的实参上，最后查询 sink 实参的指向集。"),
    blank("taint-goal", "污点分析回答的安全问题一句话：来自 source 的不信任数据，能否在未经（　）的情况下到达 sink？",
          ["清洗", "校验", "清洗（校验/净化）"], "sanitizer（清洗/校验）是打断污点流的手段；分析输出「哪些 sink 可能收到污点」即潜在漏洞报告。"),
]

P["l14-datalog"] = [
    choice("datalog-atom", "Datalog 程序由事实（facts）与规则（rules）组成。规则头 H :- B1, B2 的含义是？",
           ["若 B1、B2 都成立则 H 成立（H 里的变量由 B 里的关系约束）",
            "H 与 B 互斥", "H 先执行再执行 B"], 0,
           "Horn 子句：身体为真推出头为真；变量全称量化、每个变量在头里出现前必须在身体里出现（安全约束）。"),
    choice("datalog-why", "用 Datalog 写指针分析相对手写命令式求解器的好处是？",
           ["规则即算法（声明式），执行引擎保证最小不动点；改分析=改规则",
            "运行更快", "不需要初始化"], 0,
           "声明式表达力：规则即算法，执行引擎保证最小不动点、替你管迭代与去重，改分析只需改规则；代价是性能优化交给引擎（魔法集等）。课程用 Doop 的例子说明同一段逻辑写成十几条规则即可。"),
    blank("datalog-fixpoint", "Datalog 的语义是规则的（　）（三个字），从事实出发反复应用规则直到没有新事实。",
          ["最小不动点", "不动点"], "最小不动点模型 = 从已知事实出发单调应用规则到饱和；这和数据流分析的不动点定理同源。"),
]

P["l15-ifds"] = [
    choice("ifds-what", "IFDS 框架把哪类问题统一建模为「图上可满足路径可达性」？",
           ["程序间数据流问题，满足可分配传递函数的（distributive interprocedural dataflow）",
            "任何静态分析", "指针分析"], 0,
           "IFDS = Interprocedural Finite Distributive Subset：把可分配的数据流问题编码成「超图上的 CFL 可达性」（exploded supergraph），可达即「该事实在该程序点成立」。"),
    choice("cfl-reach", "CFL 可达性中的「CFL」指？",
           ["用上下文无关文法定义哪些路径算数（如 realizable path 的调用-返回匹配）",
            "编译器前端语言", "常量折叠语言"], 0,
           "路径的标签串要属于某 CFL：如 `(` `)` 配对才走 return edge，排除「进 A 出 B」的不合法路径——即 realizable paths。"),
    blank("ifds-explode", "IFDS 的关键构造：把每个程序点 d 个事实拆成 d+1 个结点（exploded supergraph），边上按传递函数连；问题变成可达性。这种把（　）问题化归为图可达性的技巧是 IFDS 三个字母里的 F 与 D（distributive、finite）所允许的。",
          ["数据流"], "IFDS 的名字即 Interprocedural, Finite, Distributive, Subset problem；可分配性保证每个事实独立传播，才能炸成单个个体的可达性。"),
]

P["l16-soundiness"] = [
    choice("soundness-def", "说一个分析是 unsound 的，是指？",
           ["存在真实会发生的行为它没覆盖（漏报 false negative）",
            "它报了很多误报", "它很慢"], 0,
           "unsound：真实行为 ⊄ 分析结果。用于编译优化的分析 unsound 会把能改变程序行为的代码删掉；安全分析 unsound 会漏掉真漏洞。"),
    choice("soundiness-why", "Soundiness 主张什么？",
           ["对反射、native 代码、动态加载这类少数「难物」做显式建模或保守处理，而不是把整个分析做成 unsound 或放弃",
            "所有分析必须 100% sound", "soundness 不重要"], 0,
           "现实中完全 sound 代价极高，完全 unsound 不可用；soundiness = 「尽量 sound，对少数顽固语言特性单独处理并如实标注」，是务实路线。"),
    blank("java-hard", "Java 里让静态分析很难做到完全 sound 的语言特性，课程点名的例子是（　）（写出任意一个：反射 / native 代码 / 动态类加载）。",
          ["反射", "native 代码", "动态类加载"], "反射、JNI/native、动态加载、序列化等都会在静态视野之外改变调用图与类型信息，是 soundness 的「天敌」。"),
]

P["guide"] = []


def build():
    modules = []
    # 第一部分：静态分析基础
    m1 = {"id": "part1", "title": "第一部分：静态分析基础",
          "summary": "课程介绍、中间表示、数据流分析的应用与理论基础（第 1–6 讲 + 作业 1、2）",
          "items": []}
    guide = {
        "id": "guide", "kind": "reading", "title": "学习指南：这门课怎么学、作业怎么交",
        "periods": 1,
        "pages": [{"id": "guide", "title": "学习指南"}],
        "videos": [vid("BV1b7411K7P4", "第 1 讲试看 · B 站（2020 春季官方链接）")],
        "links": [
            {"kind": "website", "label": "官方课程主页（含 16 讲全部视频与幻灯片链接）", "url": "https://tai-e.pascal-lab.net/lectures.html"},
            {"kind": "labs", "label": "官方实验作业总览（太阿 Tai-e 教学版）", "url": "https://tai-e.pascal-lab.net/intro/overview.html"},
        ],
        "practice": [],
    }
    m1["items"].append(guide)
    order1 = ["l01-intro", "l02-ir", "l03-dfa-applications-1", "l04-dfa-applications-2",
              "a1-dataflow", "l05-dfa-foundations-1", "l06-dfa-foundations-2", "a2-constant"]
    items_by_id = {}
    for (lid, title, periods, bv, pdf, en) in LECTURES:
        it = lecture_item(lid, title, periods, bv, pdf, en)
        it["practice"] = P.get(lid, [])
        items_by_id[lid] = it
    for (aid, title, periods, _after, note, url) in ASSIGNMENTS:
        items_by_id[aid] = assignment_item(aid, title, periods, note, url)
    m1["items"] += [items_by_id[x] for x in order1]

    m2 = {"id": "part2", "title": "第二部分：过程间分析与指针分析",
          "summary": "调用图、CHA、指针分析、上下文敏感（第 7–12 讲 + 作业 3、4）",
          "items": [items_by_id[x] for x in
                    ["l07-interprocedural", "a3-interprocedural", "l08-pointer-analysis",
                     "l09-pointer-foundations-1", "l10-pointer-foundations-2", "a4-pointer",
                     "l11-context-sensitivity-1", "l12-context-sensitivity-2"]]}

    m3 = {"id": "part3", "title": "第三部分：安全应用与高级主题",
          "summary": "污点分析、Datalog、IFDS、Soundiness（第 13–16 讲 + 作业 5）",
          "items": [items_by_id[x] for x in
                    ["l13-security", "l14-datalog", "a5-security", "l15-ifds", "l16-soundiness"]]}

    exam = {
        "id": "exam-final", "kind": "exam", "title": "结课考核（限时测验）", "periods": 2,
        "pages": [{"id": "exam-final", "title": "结课考核：范围与复习指引"}],
        "videos": [], "links": [], "practice": [],
    }
    m4 = {"id": "final", "title": "结课考核", "summary": "覆盖 16 讲全部内容的限时测验",
          "items": [exam]}
    modules = [m1, m2, m3, m4]

    old = json.load(open(OUT, encoding="utf8"))
    pkg = {
        "format": "hiana-course@1",
        "slug": "nju-softwareanalysis",
        "title": "南京大学《软件分析》：静态程序分析（Static Program Analysis）",
        "titleEn": "NJU Software Analysis: Static Program Analysis",
        "category": old.get("category", "编程语言设计与分析"),
        "provider": "南京大学",
        "instructors": ["李樾（Yue Li）", "谭添（Tian Tan）"],
        "language": old.get("language", "Java"),
        "prerequisites": old.get("prerequisites", ""),
        "difficulty": 3,
        "hours": "60 小时",
        "summary": old.get("summary", ""),
        "tags": ["静态分析", "程序分析", "数据流分析", "指针分析", "软件安全"],
        "license": ("课程讲义、幻灯片与实验框架 © 南京大学李樾、谭添（tai-e.pascal-lab.net，"
                    "课程资料仅供学习；B 站录像由课程官方页面链接）；站内讲义为海纳协会依据课程幻灯片与"
                    "公开讲义整理编写的中文学习笔记，附机器辅助翻译的英文对照，非官方译文；"
                    "介绍文字 © csdiy.wiki（MIT 许可）"),
        "intro": old.get("intro", {}),
        "links": [
            {"kind": "website", "label": "官方课程主页（16 讲视频与幻灯片）", "url": "https://tai-e.pascal-lab.net/lectures.html"},
            {"kind": "website", "label": "教师组主页（PASCAL Group）", "url": "https://pascal-group.bitbucket.io/teaching.html"},
            {"kind": "labs", "label": "实验作业（太阿 Tai-e 教学版）", "url": "https://tai-e.pascal-lab.net/intro/overview.html"},
            {"kind": "exams", "label": "在线评测 OJ（官方）", "url": "https://oj.pascal-lab.net/problem"},
            {"kind": "repo", "label": "实验作业开源仓库（Tai-e-assignments）", "url": "https://github.com/pascal-lab/Tai-e-assignments"},
        ],
        "modules": modules,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf8") as f:
        json.dump(pkg, f, ensure_ascii=False, indent=1)
    n_items = sum(len(m["items"]) for m in modules)
    n_pr = sum(len(it["practice"]) for m in modules for it in m["items"])
    n_periods = sum(it["periods"] for m in modules for it in m["items"])
    print(f"course.json：{len(modules)} 模块、{n_items} 条目、{n_pr} 练手题、{n_periods} 节（约 {round(n_periods*45/60)} 小时）")


if __name__ == "__main__":
    build()
