#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""njuse（南京大学《生成式软件工程》2026 秋，蒋炎岩）站内课程包生成脚本。

学期口径：南京大学 2026 秋（jyywiki.cn/GSE/2026，CC BY-NC 4.0）；讲座录像为
B 站合集「[连载] 2026 南京大学《生成式软件工程》(蒋炎岩)」（season 8942017，
16 讲各一个独立 BV 号，2026-08-27 起每周更新，实测取自 B 站 seasons_archives_list API）。

产物：content/courses/njuse/course.json（hiana-course@1），并把
scripts/courses/njuse/pages/ 下的 <页 id>.md / <页 id>.en.md 同步过去。

练习与考核的数值答案在构建时逐题用 Python 重算校验（CHECKS），不靠手算。

用法：python3 scripts/courses/njuse/build.py
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = Path(__file__).resolve().parent
DEST = ROOT / "content" / "courses" / "njuse"

WIKI = "https://jyywiki.cn/GSE/2026/"

# B 站合集（season 8942017）实测分集：讲次 → BV 号
BILI = [
    "BV1pb8o6yE8f",  # 1  欢迎来到未来            2026-08-27
    "BV1CQt365EzW",  # 2  提示词工程              2026-09-01
    "BV1kybV6DE47",  # 3  软件仓库管理            2026-09-08
    "BV1Q6en6NEUo",  # 4  软件仓库管理 (2)        2026-09-15
    "BV1Nyeq6qEt8",  # 5  软件工程的来龙去脉      2026-09-20
    "BV1Rch76WEfQ",  # 6  需求和架构 (1)          2026-09-22
    "BV1JGap6LE74",  # 7  需求和架构 (2)          2026-09-29
    "BV11LWw6VEHW",  # 8  Agent-native 开发       2026-10-13
    "BV144nc6KEA4",  # 9  DeepSeek Harness        2026-10-20
    "BV1Guxu6EERa",  # 10 软件的演化              2026-10-27
    "BV1ej4g6xESc",  # 11 软件质量保障 (1)        2026-11-03
    "BV1LaW36WErp",  # 12 软件质量保障 (2)        2026-11-10
    "BV1wysu6hEkz",  # 13 软件分析工具            2026-11-17
    "BV1pu1FzKEgk",  # 14 软件发布与运维          2026-11-24
    "BV1RA1YzEE9f",  # 15 开源软件生态            2026-12-01
    "BV1MokZzBEmx",  # 16 软件工程的未来          2026-12-08
]

# 官方讲义页标题（jyywiki.cn/GSE/2026/lectN.md 实测）
LECTURES = [
    ("lec01", "第 1 讲：欢迎来到未来"),
    ("lec02", "第 2 讲：提示词与上下文工程"),
    ("lec03", "第 3 讲：版本管理（一）"),
    ("lec04", "第 4 讲：版本管理（二）"),
    ("lec05", "第 5 讲：软件工程的来龙去脉"),
    ("lec06", "第 6 讲：需求和架构（一）"),
    ("lec07", "第 7 讲：需求和架构（二）"),
    ("lec08", "第 8 讲：Agent Native 开发"),
    ("lec09", "第 9 讲：DeepSeek Harness"),
    ("lec10", "第 10 讲：软件的演化"),
    ("lec11", "第 11 讲：软件质量保障（一）"),
    ("lec12", "第 12 讲：软件质量保障（二）"),
    ("lec13", "第 13 讲：软件分析工具"),
    ("lec14", "第 14 讲：软件发布与运维"),
    ("lec15", "第 15 讲：开源软件与生态"),
    ("lec16", "第 16 讲：软件工程的未来"),
]

CHECKS = []  # (题号, 声明值, 重算值)


def _reg(qid, declared, expr):
    CHECKS.append((qid, declared, expr))


def T(qid, prompt, accept, explain, origin="review"):
    return {"id": qid, "type": "text", "prompt": prompt, "answer": accept, "explain": explain, "origin": origin}


def C(qid, prompt, options, answer, explain, origin="review"):
    return {"id": qid, "type": "choice", "prompt": prompt, "options": options, "answer": answer, "explain": explain, "origin": origin}


# ---------------- 练手题 ----------------

P = {}

P["lec01"] = [
    C("lec01-q1", "课堂用四个节点回看「计算机改变生活」：以下哪一个不在其中？",
      ["1975 年的 Altair 8800", "1993 年的 Mosaic 浏览器", "2007 年的 iPhone", "1981 年的 IBM PC"], 3,
      "四个节点是 Altair 8800、Mosaic、iPhone 与 2022 年的 ChatGPT——共同模式是「少数人才能用的能力逐渐进入日常生活」，「把想法变成能运行的软件」正在经历同样的变化。"),
    C("lec01-q2", "二维码 Excel 案例里，真正让 GLM-5.3 完成正确且可维护版本的，是哪件事？",
      ["换用参数更大的模型", "对计算结构的设计：公式可复用、工作表结构不随文本长度膨胀", "把上下文从 200K 扩到 1M", "由人手工重写全部公式"], 1,
      "课堂的结论：改变局面的不是模型，而是让表达算法的模板不再被逐份复制——输入变长时数据量可以涨，算法结构不应当跟着膨胀。这也是「修改有没有局部性」的判据。"),
    T("lec01-q3", "在 Intent、Spec、Impl 三个概念里，「把意图具体化、能描述行为与约束」的是哪一个（写英文单词）？",
      ["Spec", "spec", "SPEC"], "Intent 是真实目标，Spec 是具体化后可检验的规格，Impl 是实际执行的计算；从 Intent 到 Spec 需要产品判断，从 Spec 到 Impl 需要设计判断。"),
]

P["lec02"] = [
    C("lec02-q1", "站内作业包的模板引擎规范：`{{#if name}}片段{{/if}}` 在 `context[name]` 为真（truthy）时的行为是？",
      ["保留片段（块内再渲染）", "删除片段", "原样输出标签", "报错"], 0,
      "truthy 包括非空字符串、非零数字、true、非空列表；null、缺键、空串、零为假。站内题 template-render 考的就是这套语义。",
      "official"),
    C("lec02-q2", "「写清楚『完成』是什么」，对应课程主线中的哪一步？",
      ["从 Intent 到 Spec 的具体化", "从 Spec 到 Impl 的编码", "代码审查", "性能调优"], 0,
      "模型很大程度靠猜来填补缺口：架构、数据表示、验收标准上的猜测代价最大——把「完成」写成可检验的规格，正是压住这些猜测的第一道手段。"),
    C("lec02-q3", "上下文中的规则太多会发生什么？",
      ["规则之间会争夺模型的注意力，彼此削弱", "规则会自动合并", "模型会逐条严格执行所有规则", "没有任何影响"], 0,
      "课堂用「上下文中的规则，也会争夺注意力」说明：上下文是稀缺资源，system prompt、工具定义、历史消息与检索材料都在争同一段注意力预算。"),
]

P["lec03"] = [
    T("lec03-q1", "Git 对象哈希：`blob` 类型、内容为空（只有第一行的类型行）时，40 位十六进制哈希的前 8 位是什么？（可用 `git hash-object -t blob --stdin` 对空输入验证）",
      ["e69de29b"], "空 blob 的哈希是 e69de29bb2d1d6434b8b29ae775ad8c2e48c5391——Git 里空文件的对象号。站内题 hash-object 要求你实现同一条公式：SHA-1(类型 + 空格 + 字节数 + \\0 + 内容)。",
      "official"),
    C("lec03-q2", "Git tree 对象的条目里，模式 `40000` 表示什么？",
      ["子目录（子树对象）", "普通可执行文件", "符号链接", "只读文件"], 0,
      "100644 普通文件、100755 可执行、120000 符号链接、40000 目录。站内题 tree-parse 要求按「模式 空格 名字 \\0 20 字节哈希」逐条解析并输出整棵树的哈希。",
      "official"),
    C("lec03-q3", "课堂从「我想撤销」推导出了什么数据结构？",
      ["不可变快照：把每个版本存成完整状态，而不是一串补丁", "单向链表", "补丁队列", "数据库日志"], 0,
      "从「撤销」出发，最省心的实现是把每次提交都变成一个可指回的快照；分支与合并因此变成「指向哪个快照」的问题。"),
]

P["lec04"] = [
    C("lec04-q1", "「从快照理解分叉与合并」：分支（branch）在 Git 中的本质是什么？",
      ["指向某个提交快照的可移动引用", "一份完整目录拷贝", "一串补丁的队列", "一种权限控制"], 0,
      "快照模型下，创建分支几乎零成本——只是新建一个指向当前提交的引用；合并要回答的则是「两个快照如何合成第三个快照」。"),
    T("lec04-q2", "Git 的对象类型除了 blob、tree、commit，还有哪一种？（写小写英文单词）",
      ["tag", "Tag", "标签对象"], "blob 存内容、tree 存目录结构、commit 存快照与父指针、tag 存带签名的标注。站内题 hash-object 对四种类型都适用同一条哈希公式。",
      "official"),
    C("lec04-q3", "「先分开做再合并，还是先上锁」——合并式协作（merge-first）与上锁式协作相比的特点是？",
      ["并行度更高，但把困难转移到了合并与冲突处理", "完全避免冲突", "不需要版本管理工具", "只适合单人项目"], 0,
      "课堂把版本管理的演化讲成协作问题的演化：人多以后困难不会消失，只会转移到下一个环节——合并式工作流换来并行度，代价是解决冲突的能力。"),
]

P["lec05"] = [
    C("lec05-q1", "「软件危机」指的是什么？",
      ["软件复杂度的增长超出人类开发能力的驾驭，导致项目大规模失败", "计算机病毒泛滥", "硬件性能不足", "软件专利纠纷"], 0,
      "二十世纪六十年代大型项目（如 OS 360）的失败催生了软件工程这门学科——Royce 论文里真正担心的，恰恰是「写完再测、反馈来得太晚」的流程。"),
    C("lec05-q2", "把开发流程看成「数据依赖」之后，瀑布模型最大的问题是什么？",
      ["反馈来得太晚：错误要到流程末端才暴露，返工代价被放大", "文档太多", "编译太慢", "对编程语言有要求"], 0,
      "需求 → 设计 → 实现 → 测试各阶段是数据依赖链；测试在链尾意味着上游错误最晚发现。Royce 的本意是给每个阶段加上反馈回路，被简化成瀑布后回路没了。"),
]

P["lec06"] = [
    C("lec06-q1", "关于 MVP（最小可行产品），课堂的态度是？",
      ["MVP 帮助发现需求，也会掩盖困难", "MVP 是偷懒的借口", "MVP 能验证一切假设", "MVP 与需求无关"], 0,
      "教务系统的案例说明：每个 MVP 都「能用」，但真实需求（跨校区、并发选课、边界状态）会在规模化时才爆发——MVP 验证过的东西不等于系统的困难已经被理解。"),
    C("lec06-q2", "两千行二维码程序「原来我们需要一个编译器」——这个转变说明什么？",
      ["把重复模式抽象成生成机制，系统才可能可控", "应该引入更多第三方库", "二维码不适合用程序实现", "代码行数越少越正确"], 0,
      "当「变换规则」本身成为程序的主体，把规则写成数据、让通用机制去执行（编译器思路），才是把复杂度关进笼子的做法。"),
]

P["lec07"] = [
    C("lec07-q1", "「好的架构，设计的是一片解空间」是什么意思？",
      ["不锁定唯一实现，而是规定元素与组合规则，让一类问题都可在其中求解", "把所有可能的代码都画出来", "预测未来的全部需求", "让实现尽量少"], 0,
      "架构给出约束与组合规则（解空间），具体实现是在解空间里挑一个点；UNIX 的管道、关系数据库的「数据与存放分离」都是这样的组合规则。"),
    C("lec07-q2", "课堂说 UNIX 的力量主要来自哪里？",
      ["组合规则（管道、一切皆文件）比现成用途更有力量", "内核足够小", "图形界面友好", "有商业公司支持"], 0,
      "UNIX 给的不是「能做什么的清单」，而是「怎样把小工具组合起来」的规则——解空间设计的经典样本。"),
    C("lec07-q3", "「从『一个页面一段 SQL』到 MVC」重构的动力是什么？",
      ["数据、展示与控制纠缠在一起，任何小改动都要连带改动大片代码", "SQL 性能不够", "网页必须美观", "MVC 是法律要求"], 0,
      "一个页面一段 SQL 把三种关注点焊死在一起；分层后数据、展示、控制各自演化——这是「几行代码也有架构」的具体化。"),
]

P["lec08"] = [
    T("lec08-q1", "ReAct 协议中，`Action: search[南京 天气]` 的下一行必须是什么类型的行？（写一个英文单词）",
      ["Observation", "observation"], "ReAct 的循环是 Thought → Action → Observation：工具执行结果必须以 Observation 行回到上下文，且与工具注册的输出逐字节一致——站内题 react-harness 校验的正是这条协议。",
      "official"),
    C("lec08-q2", "「工作区是状态，Agent 是状态迁移」这句话强调什么？",
      ["Agent 的每一步动作都应当可检查、可回退，像状态机一样可推理", "Agent 必须常驻内存", "工作区应当只读", "每次迁移都要人工审批"], 0,
      "把工作区看成状态、Agent 看成迁移函数之后，「每次迁移都检查」就是传统软件工程里的 CI/CD 在 Agent 时代的重新发现。"),
    C("lec08-q3", "「每次迁移都检查」重新发现了传统工程的哪个实践？",
      ["持续集成 / 持续交付（CI/CD）", "结对编程", "代码规范检查", "需求评审"], 0,
      "每次状态迁移跑检查、失败即停并修正——Agent-native 开发把 CI/CD 从「发布流程」变成了「Agent 的每一步」。"),
]

P["lec09"] = [
    C("lec09-q1", "MapReduce「用一部分自由，换一类便利」，它限制（换取便利）的是什么？",
      ["程序要写成无状态、可重组的计算形式", "只能用 Java", "数据必须小于 1GB", "网络拓扑"], 0,
      "接受「计算必须表达成 map 与 reduce」这个形式，就换来了框架自动并行、容错、调度的能力——架构就是这类取舍的合同。"),
    C("lec09-q2", "「Everything Is a Plugin」，课堂指出真正难的是什么？",
      ["多个插件之间的协同", "插件的安装", "插件的数量", "插件的命名"], 0,
      "把一切都做成插件不难，难在插件之间如何组合、谁对组合结果负责——DeepSeek Harness 的案例说明机制易得、协同难求。"),
]

P["lec10"] = [
    C("lec10-q1", "「航母不是一天长成的」想说明软件演化中的什么？",
      ["架构要经得起时间：在持续变化中保持系统可工作，而不是提前猜中一切", "必须每几年整体重写", "架构应当在第一天全部定死", "演化没有规律可循"], 0,
      "航母在一次次的改装中长成、退役；软件系统的生存之道同样不是「一步到位」，而是让每次变化都能被容纳。"),
    T("lec10-q2", "课堂用哪个真实工具的提交历史示范「从提交历史里学工程」？（写英文小写工具名）",
      ["dsh"], "从 dsh 的提交历史里能看到一个真实项目怎样修 bug、加功能、处理回归——版本之间的迁移本身就是可阅读、可学习的工程材料。"),
]

P["lec11"] = [
    C("lec11-q1", "「在我机器上能跑」到底说明了什么？",
      ["只证明了一个特定环境下的执行路径，离「能驾驭」还差得很远", "软件没有缺陷", "性能达标", "可以发布上线"], 0,
      "任何程序员都有「幻觉」——对自己代码行为的想象与真实执行不符；质量保障就是系统性地缩小这个差距。"),
    C("lec11-q2", "局部测试与用户验收的关系是？",
      ["局部测试保证部件行为正确，用户验收确认整体满足真实意图", "两者重复，做一个即可", "用户验收是走形式", "局部测试可以替代验收"], 0,
      "「从能运行到能驾驭」：单元测试盯住部件，验收盯住意图——两层都过才敢说「测对了什么」。"),
    T("lec11-q3", "站内题 coverage：10 行代码、两条 trace 覆盖行号的并集是 {1, 2, 3, 5, 6}，语句覆盖率是百分之多少？（只答数字）",
      ["50", "50%"], "并集 5 行 / 共 10 行 = 50%（站内题按向下取整输出）。分支覆盖率则按「至少被走过一次的分支 / 全部分支」计算。",
      "official"),
]

P["lec12"] = [
    C("lec12-q1", "「一个不变式，抵过无数次运行」的原因是？",
      ["不变式在所有可达状态上成立，一次证明约束了全部执行", "不变式让程序跑得更快", "不变式可以当作文档", "运行测试没有任何价值"], 0,
      "测试只能覆盖有限次执行，不变式（例如「队列长度恒非负」）一旦被证明，就在每一步状态迁移上都成立——这是从「运行程序」走向「证明程序」的第一步。"),
    C("lec12-q2", "「Everything is a state machine」的主张是？",
      ["程序行为可以看成状态迁移，因而能被系统地建模与检查", "系统里的状态越少越好", "一切设计都要画状态图存档", "状态机只适用于硬件设计"], 0,
      "把程序看成状态机之后，「模型」（状态空间）、「路径」（执行轨迹）、「完整证明」（覆盖全部路径）就有了共同语言。"),
    C("lec12-q3", "「命题即类型，证明即程序」描述的是哪一对应关系？",
      ["Curry–Howard 对应", "CAP 定理", "图灵停机问题", "大 O 记号"], 0,
      "Curry–Howard 对应把逻辑命题与程序类型、证明与程序对应起来——证明助手提供的正是这种「铁面无私的反馈」。"),
]

P["lec13"] = [
    C("lec13-q1", "「每一种工具保留了什么，又忘掉了什么」想说明什么？",
      ["每种分析都是对程序的一种抽象：取舍不同，能得出的结论也不同", "分析工具都不可靠", "静态分析已经过时", "工具输出就是全部事实"], 0,
      "调试器保留执行细节、忘掉全局；反了过来的静态分析保留结构、忘掉具体值——用工具前先知道它丢掉了什么。"),
    C("lec13-q2", "「把程序作为概率分布的采样」指的是哪类视角？",
      ["动态执行：把运行轨迹看成程序行为分布的样本", "静态类型检查", "词法分析", "链接期优化"], 0,
      "有限次的运行只是程序可能行为分布中的样本——这是「测了很多次」仍然不等于「证明」的概率语言表述。"),
]

P["lec14"] = [
    C("lec14-q1", "「教务系统不能停，校区字段怎么加」背后的主题是？",
      ["在线系统的数据迁移要兼容新旧版本、可验证、可回滚", "必须安排停机维护窗口", "字段越多越好", "换用 NoSQL 就没有这个问题"], 0,
      "升级不是「把旧表删了建新表」：新版本上线时旧版本可能还在跑，双写、灰度、回滚都是发布工程的一部分。"),
    C("lec14-q2", "「升级成功了，选课一开始又崩了」提醒验收要看什么？",
      ["真实负载与真实用户路径，而不只是冒烟测试", "代码行数", "文档完整性", "模型的自评分数"], 0,
      "发布后的前几分钟是系统的第一次真实考试——可观测性（指标、日志、追踪）决定了你能不能在崩溃扩散前看到它。"),
]

P["lec15"] = [
    C("lec15-q1", "「免费拿来的代码，谁来维持秩序」指向开源的核心问题是什么？",
      ["维护责任与治理：谁来响应问题、审代码、发版本", "许可证的价格", "商业模式是否清晰", "代码风格是否统一"], 0,
      "免费 ≠ 无人负责：生态的健康取决于维护者的激励与治理结构——「当贡献成了考核指标」正是激励被扭曲的样本。"),
    C("lec15-q2", "「浏览器怎样成了新的『操作系统』」的理由是？",
      ["它提供了一组标准化的平台能力（渲染、存储、网络、设备接口），应用构建其上", "它的渲染速度最快", "它是用 C++ 写的", "它完全免费"], 0,
      "操作系统的定义是「提供平台能力 + 让应用互相组合」；浏览器通过标准把这套能力开放给了任何网页——底座的形态变了，生态逻辑没变。"),
]

P["lec16"] = [
    C("lec16-q1", "「Implementation is just a cache」表达的判断是？",
      ["实现是意图与规格的物化结果：需求变化时可以再生成，真正要守住的是规格与意图", "代码一旦写好就永远不变", "缓存无关紧要", "实现比规格更重要"], 0,
      "当生成足够便宜，一份实现更像「对意图的一次缓存命中」；管理好 Intent 与 Spec，实现可以随需重建——这把软件工程的重心进一步推向规格与验证。"),
    C("lec16-q2", "课堂追问「谁来做没有及时反馈的事」，强调的是什么？",
      ["缺乏及时反馈的工作（长期维护、验证、责任承担）仍然需要人与制度", "全部交给模型即可", "这类工作不重要", "等模型自己学会"], 0,
      "有清晰反馈的任务最先被 AI 加速；恰恰是没有及时反馈的部分——维护、责任、品味——是这门课留给「人」的问题。"),
]


# 数值/事实答案构建期自检
_reg("lec03-q1", "e69de29b", 'hashlib.sha1(b"blob 0\\x00").hexdigest()[:8]')
_reg("lec11-q3", 50, "100 * len({1,2,3,5,6}) // 10")


def lecture_item(n: int, item_id: str, title: str, practice):
    return {
        "id": item_id,
        "kind": "lecture",
        "title": title,
        "periods": 2,
        "pages": [{"id": item_id, "title": title.split("：", 1)[1]}],
        "videos": [
            {"kind": "video", "label": f"讲座录像 · 2026 秋 第 {n} 讲（B 站）", "url": f"https://www.bilibili.com/video/{BILI[n - 1]}"},
        ],
        "links": [
            {"kind": "notes", "label": "官方讲义（jyywiki，中文原文）", "url": f"{WIKI}lect{n}.md"},
        ],
        "practice": practice,
    }


MODULES = [
    {
        "id": "start",
        "title": "开始之前",
        "items": [
            {
                "id": "guide",
                "kind": "reading",
                "title": "学习指南：这门课怎么学",
                "periods": 1,
                "pages": [{"id": "guide", "title": "学习指南：这门课怎么学"}],
                "videos": [],
                "links": [
                    {"kind": "website", "label": "官方课程页（jyywiki，2026 秋）", "url": WIKI},
                ],
                "practice": [],
            },
        ],
    },
    {
        "id": "m1",
        "title": "模块一 · 课程与提示词（第 1–2 讲）",
        "items": [lecture_item(1, *LECTURES[0], P["lec01"]), lecture_item(2, *LECTURES[1], P["lec02"])],
    },
    {
        "id": "m2",
        "title": "模块二 · 版本管理（第 3–4 讲）",
        "items": [lecture_item(3, *LECTURES[2], P["lec03"]), lecture_item(4, *LECTURES[3], P["lec04"])],
    },
    {
        "id": "m3",
        "title": "模块三 · 软件工程基础（第 5–7 讲）",
        "items": [lecture_item(5, *LECTURES[4], P["lec05"]), lecture_item(6, *LECTURES[5], P["lec06"]), lecture_item(7, *LECTURES[6], P["lec07"])],
    },
    {
        "id": "m4",
        "title": "模块四 · Agent-native 开发（第 8–9 讲）",
        "items": [lecture_item(8, *LECTURES[7], P["lec08"]), lecture_item(9, *LECTURES[8], P["lec09"])],
    },
    {
        "id": "m5",
        "title": "模块五 · 演化与质量保障（第 10–12 讲）",
        "items": [lecture_item(10, *LECTURES[9], P["lec10"]), lecture_item(11, *LECTURES[10], P["lec11"]), lecture_item(12, *LECTURES[11], P["lec12"])],
    },
    {
        "id": "m6",
        "title": "模块六 · 分析与运维（第 13–14 讲）",
        "items": [lecture_item(13, *LECTURES[12], P["lec13"]), lecture_item(14, *LECTURES[13], P["lec14"])],
    },
    {
        "id": "m7",
        "title": "模块七 · 生态与未来（第 15–16 讲）",
        "items": [lecture_item(15, *LECTURES[14], P["lec15"]), lecture_item(16, *LECTURES[15], P["lec16"])],
    },
    {
        "id": "labs",
        "title": "实验（Lab 1–3）",
        "items": [
            {
                "id": "lab1",
                "kind": "lab",
                "title": "实验 1：会成长的个人助手",
                "periods": 12,
                "pages": [{"id": "lab1", "title": "实验 1：会成长的个人助手"}],
                "videos": [],
                "links": [
                    {"kind": "labs", "label": "官方实验 1 说明（jyywiki，中文原文）", "url": f"{WIKI}lab1.md"},
                ],
                "practice": [],
            },
            {
                "id": "lab2",
                "kind": "lab",
                "title": "实验 2：Deeper Research",
                "periods": 10,
                "pages": [{"id": "lab2", "title": "实验 2：Deeper Research"}],
                "videos": [],
                "links": [
                    {"kind": "labs", "label": "官方实验 2 说明（jyywiki，中文原文）", "url": f"{WIKI}lab2.md"},
                ],
                "practice": [],
            },
            {
                "id": "lab3",
                "kind": "lab",
                "title": "实验 3：蒸馏你自己",
                "periods": 10,
                "pages": [{"id": "lab3", "title": "实验 3：蒸馏你自己"}],
                "videos": [],
                "links": [
                    {"kind": "labs", "label": "官方实验 3 说明（jyywiki，中文原文）", "url": f"{WIKI}lab3.md"},
                ],
                "practice": [],
            },
        ],
    },
    {
        "id": "final",
        "title": "结课考核",
        "items": [
            {
                "id": "exam-final",
                "kind": "exam",
                "title": "结课考核（限时测验）",
                "periods": 3,
                "pages": [{"id": "exam-final", "title": "结课考核：要做什么与复习指引"}],
                "videos": [],
                "links": [],
                "practice": [],
            },
        ],
    },
]

COURSE = {
    "format": "hiana-course@1",
    "slug": "njuse",
    "title": "生成式软件工程（南京大学 2026 秋）",
    "titleEn": "Generative Software Engineering (Nanjing University, Fall 2026)",
    "category": "软件工程",
    "provider": "南京大学",
    "instructors": ["蒋炎岩"],
    "language": "Python（实验语言自选）",
    "prerequisites": "会用 Git 与命令行、修过数据结构与一门系统课；能独立编写数百行规模的程序；对大语言模型有基本了解（会调用对话或补全接口即可）",
    "difficulty": 3,
    "hours": "约 50 小时",
    "summary": "蒋炎岩老师的实验课：当 AI 把写代码的成本压到前所未有地低，软件工程课要教的是规格、验证与驾驭——从提示词与上下文工程、Git 内部机制，到 Agent-native 开发、质量保障与开源生态，十六讲回答一个问题：实现变便宜之后，什么能力还值得训练。",
    "tags": ["软件工程", "大语言模型", "Agent", "提示词工程", "版本管理"],
    "license": "官方讲义与实验说明 © 南京大学《生成式软件工程》课程组（蒋炎岩，jyywiki.cn，CC BY-NC 4.0）；站内讲义由海纳协会依据官方材料整理编写；站内作业包与考核为海纳协会依据课程主题的改编（判题数据由海纳协会制作）；仅供本校非商业学习交流使用。",
    "intro": {
        "community": "这是全站第一门把「AI 时代的软件工程」当正经工程课讲的课：不讲怎么调模型参数，讲当实现变得便宜之后，规格、验证、反馈与驾驭为什么成了工程师的核心资产。站内版本配了双语讲义、四份可在浏览器里判题的作业包和一场结课限时考核，适合任何会写代码、想弄清楚「AI 改变了软件工程的哪一半」的同学。",
        "officialSource": {"kind": "website", "label": "官方课程页（jyywiki，2026 秋）", "url": WIKI},
        "official": "官方介绍（译自 jyywiki.cn/GSE/2026）：生成式软件工程（2026 年秋季学期）。课时：每周二上午 10:00–12:00；有课堂直播与视频回放。讲义以 CC BY-NC 4.0 授权发布，随课程推进持续更新。课程以案例与讨论为主，配三个开放式实验（个人数字助手、Deeper Research、蒸馏你自己）。",
    },
    "links": [
        {"kind": "website", "label": "官方课程页（jyywiki，2026 秋）", "url": WIKI},
        {"kind": "video", "label": "B 站视频合集 · 2026 秋 16 讲（每讲一个独立 BV，条目内已挂对应分集）", "url": "https://www.bilibili.com/video/BV1pb8o6yE8f"},
    ],
    "modules": MODULES,
}


def run_checks() -> int:
    bad = 0
    ns = {"hashlib": hashlib, "len": len, "set": set}
    for qid, declared, expr in CHECKS:
        got = eval(expr, ns)  # noqa: S307 — 构建期自检表达式，全部由本文件硬编码
        if str(got) != str(declared) and got != declared:
            print(f"✗ {qid}: 声明答案 {declared!r}，重算 {got!r}")
            bad += 1
    # 选择题答案下标自检
    for m in MODULES:
        for it in m["items"]:
            for q in it.get("practice", []):
                if q["type"] == "choice":
                    a = q["answer"] if isinstance(q["answer"], list) else [q["answer"]]
                    if any(x >= len(q["options"]) or x < 0 for x in a):
                        print(f"✗ {it['id']}/{q['id']}: 答案下标超出选项")
                        bad += 1
    # 作业包 item 与课程条目对账
    item_ids = {it["id"] for m in MODULES for it in m["items"]}
    for pack, item in [("lab1-git", "lec03"), ("prompt-context", "lec02"), ("agent-harness", "lec08"), ("lab3-quality", "lab3")]:
        if item not in item_ids:
            print(f"✗ 作业包 {pack} 的 item={item} 不在课程条目里")
            bad += 1
    # guide 必须是第一个条目、exam-final 条目在位
    first = MODULES[0]["items"][0]
    if first["id"] != "guide":
        print("✗ 第一个条目不是 guide")
        bad += 1
    if not any(it["kind"] == "exam" for m in MODULES for it in m["items"]):
        print("✗ 没有 kind=exam 的考核条目")
        bad += 1
    return bad


def main() -> None:
    bad = run_checks()
    if bad:
        print(f"{bad} 项自检不过，不写出 course.json")
        sys.exit(1)

    DEST.mkdir(parents=True, exist_ok=True)
    (DEST / "course.json").write_text(json.dumps(COURSE, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    pages_dir = SRC / "pages"
    want = {p["id"] for m in MODULES for it in m["items"] for p in it["pages"]}
    have, missing_zh, missing_en = set(), [], []
    for f in sorted(pages_dir.glob("*.md")):
        shutil.copyfile(f, DEST / f.name)
        if f.name.endswith(".en.md"):
            have.add(f.name[:-6])
        else:
            have.add(f.name[:-3])
    for pid in sorted(want):
        if not (pages_dir / f"{pid}.md").exists():
            missing_zh.append(pid)
        if not (pages_dir / f"{pid}.en.md").exists():
            missing_en.append(pid)
    bad += len(missing_zh) + len(missing_en)
    if missing_zh:
        print(f"✗ 缺中文页：{missing_zh}")
    if missing_en:
        print(f"✗ 缺英文页：{missing_en}")

    n_items = sum(len(m["items"]) for m in MODULES)
    n_practice = sum(len(it.get("practice", [])) for m in MODULES for it in m["items"])
    periods = sum(it["periods"] for m in MODULES for it in m["items"])
    print(f"✓ course.json 写出：{len(MODULES)} 模块 / {n_items} 条目 / {n_practice} 练习题 / {periods} 节（约 {periods * 45 // 60} 小时）")
    print(f"✓ 页面同步：{len(have)} 个页 id 已复制；缺中文 {len(missing_zh)}；缺英文 {len(missing_en)}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
