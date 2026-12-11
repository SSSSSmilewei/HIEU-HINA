#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""njuse（南京大学《生成式软件工程》2026 秋）结课限时考核生成脚本。

产物：content/exams/njuse-final.json（hiana-exam@1），item 精确对应课程条目 exam-final。
21 题 / 100 分 / 60 分钟 / 及格线 70%。

数值与可计算答案在生成时逐题重算校验（CHECKS），不靠手算：
  - 空 blob 的对象号前 8 位（真实 git 行为）
  - 覆盖率 5/10 = 50%、精确率 2/3 = 0.6667

用法：python3 scripts/courses/njuse/gen_exam.py
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "content" / "exams" / "njuse-final.json"

CHECKS = []  # (题号, 声明值, 重算值)


def _reg(qid, declared, expr):
    CHECKS.append((qid, declared, expr))


def C(qid, prompt, options, answer, points, explain):
    return {"id": qid, "type": "choice", "prompt": prompt, "choices": options, "answer": answer, "points": points, "explain": explain}


def M(qid, prompt, options, answers, points, explain):
    return {"id": qid, "type": "multi", "prompt": prompt, "choices": options, "answers": answers, "points": points, "explain": explain}


def T(qid, prompt, accept, points, explain):
    return {"id": qid, "type": "text", "accept": accept, "points": points, "prompt": prompt, "explain": explain}


S1 = [
    C("q1", "在课程主线 Intent、Spec、Impl 中，「把意图具体化、能够描述行为与约束」的是？",
      ["Intent", "Spec", "Impl", "Test"], 1, 5,
      "Intent 是真实目标（常连提出者自己都没想清楚），Spec 是具体化后可检验的规格，Impl 是实际执行的计算。从 Intent 到 Spec 靠产品判断，从 Spec 到 Impl 靠设计判断（第 1 讲）。"),
    C("q2", "二维码 Excel 案例给出的、判断 AI slop 的关键判据是什么？",
      ["文件有多大、代码有多丑", "修改有没有局部性：改一处会不会迫使整个系统重来", "用了多少 token", "模型思考了多长时间"], 1, 5,
      "课堂结论：真正改变局面的是让表达算法的模板可复用、不随输入长度膨胀——没有局部性，每次修改都要重新解释全部隐含关系，项目就滑向《人月神话》的焦油坑（第 1 讲）。"),
    C("q3", "站内作业包 context-budget 的裁剪策略：从最后一条消息向前扫描，遇到「装不下」的消息时怎么办？",
      ["一旦装不下就全部停止", "跳过这一条，继续尝试前一条", "把最旧的消息删掉再试", "把 system prompt 也删掉"], 1, 5,
      "策略是「跳过超大消息、继续向前找能装下的」，这是题面规定的唯一确定性策略；system prompt 永远保留并计入预算（第 2 讲与站内题 context-budget）。"),
    C("q4", "「预测下一个 token」只是一个条件概率分布，为什么不能据此判定模型能力的上限？",
      ["因为采样有随机性", "因为模型的输出会进入后续上下文，静态分布可以展开成很长的计算过程", "因为 token 不对应汉字", "因为概率分布会过时"], 1, 5,
      "模型写下的中间结果成为下一步的上下文：先算再基于它继续、发现矛盾再修正——思维链与测试时扩展都建立在这个机制上（第 1 讲）。"),
    M("q5", "关于提示词与上下文工程，下列说法正确的有哪些？",
      ["system prompt 必须保留，并计入总预算",
       "上下文里放的规则越多越好",
       "写清楚「完成」是什么，属于从 Intent 到 Spec 的具体化",
       "站内模板引擎中，对空列表使用 {{#each}} 渲染结果为空"], [0, 2, 3], 5,
      "规则会在上下文里争夺注意力，不是越多越好（B 错）。其余三条分别来自站内题 context-budget、课程主线与 template-render 的规范（第 2 讲）。"),
    C("q6", "课程中 harness（脚手架）指的是什么？",
      ["承载「模型 + 工具 + 环境」反馈循环的外围系统", "模型的提示词模板", "测试框架", "操作系统的内核"], 0, 5,
      "一次对话只能告诉你怎样安装系统；一个 Agent 在 harness 里可以真的开始安装、遇错排查、直到拿到可验收的结果（第 1 讲）。"),
]

S2 = [
    C("q7", "Git 对象哈希的构成是下面哪一个公式？",
      ["SHA-1(内容)", "SHA-1(类型 + 空格 + 字节数 + \\0 + 内容)", "SHA-256(类型 + 内容)", "MD5(内容 + 日期)"], 1, 5,
      "哈希由「类型 + 空格 + 十进制字节长度 + 空字节 + 原始内容」拼成——字节数是字节不是字符。站内题 hash-object 要求你实现同一条公式（第 3 讲）。"),
    C("q8", "Git tree 对象里一个条目的格式是什么？",
      ["mode 空格 name \\0 加 20 字节子对象哈希", "name 空格 mode 冒号哈希", "mode 冒号 name 换行哈希", "name \\0 mode \\0 哈希"], 0, 5,
      "每个条目是「模式 + 空格 + 名字 + 空字节 + 20 字节哈希」；模式宽度不定（40000 是 5 位），要靠空格与空字节定界（站内题 tree-parse）。"),
    C("q9", "提交图中，C 是 D 的直接父提交。`merge-base D C` 的正确答案是？",
      ["A（根提交）", "C 自己", "D", "none"], 1, 5,
      "merge-base 是「同时从两者可达、且没有任何子节点同时从两者可达」的提交。C 从 D 可达（父指针）、从 C 可达（自身），而 C 的孩子 D 不被 C 可达——所以答案是 C。这与真实 git merge-base 行为一致（站内题 commit-graph 的核心考点）。"),
    C("q10", "「从快照理解分叉与合并」：Git 分支的本质是什么？",
      ["指向某个提交快照的可移动引用", "一份完整目录拷贝", "一串补丁的队列", "一种权限控制"], 0, 5,
      "快照模型下创建分支几乎零成本——只是新建一个指向当前提交的引用；合并要回答的是「两个快照如何合成第三个快照」（第 4 讲）。"),
    T("q11", "Git 的对象类型除 blob、tree、commit 之外还有哪一种？（写小写英文单词）",
      ["tag"], 5,
      "blob 存内容、tree 存目录结构、commit 存快照与父指针、tag 存带签名的标注；站内题 hash-object 对四种类型用同一条哈希公式（第 3–4 讲）。"),
]

S3 = [
    T("q12", "ReAct 协议中，`Action: search[南京 天气]` 的下一行必须是什么类型的行？（写一个英文单词）",
      ["Observation", "observation"], 5,
      "ReAct 循环是 Thought → Action → Observation；Observation 行必须与工具注册的输出逐字节一致，协议校验失败的步数会被站内题 react-harness 判 INVALID（第 8 讲）。"),
    T("q13", "站内题 tool-scheduler 中，两个任务互相依赖（a 依赖 b、b 依赖 a）时输出的英文判定是什么？（一个单词）",
      ["DEADLOCK", "deadlock", "Deadlock"], 5,
      "先做拓扑检查（Kahn 算法）判环，有环输出 DEADLOCK；无环才进入事件驱动的调度模拟（第 9 讲与站内题 tool-scheduler）。"),
    C("q14", "站内题 coverage：代码共 10 行，两条 trace 覆盖行号的并集是 {1, 2, 3, 5, 6}，语句覆盖率是多少？",
      ["50%", "40%", "30%", "60%"], 0, 5,
      "并集 5 行除以共 10 行 = 50%（站内题按向下取整输出百分比）。分支覆盖率则按「至少走过一次的分支 / 全部分支」另算（第 11 讲）。"),
    T("q15", "站内题 eval-metrics：TP = 2、FP = 1、FN = 1、TN = 1。precision 等于多少？（保留 4 位小数）",
      ["0.6667"], 5,
      "precision = TP / (TP + FP) = 2/3 ≈ 0.6667。站内题还要求 recall、f1 与 accuracy 同一套四舍五入格式（第 13 讲与站内题 eval-metrics）。"),
    C("q16", "「一个不变式，抵过无数次运行」的原因是？",
      ["不变式在所有可达状态上成立，一次证明约束了全部执行", "不变式让程序跑得更快", "不变式可以替代需求文档", "运行测试毫无价值"], 0, 5,
      "测试只能覆盖有限次执行；不变式（如「队列长度恒非负」）一旦被证明，就在每一步状态迁移上成立——这是从运行程序走向证明程序的第一步（第 12 讲）。"),
]

S4 = [
    C("q17", "「好的架构，设计的是一片解空间」的意思是？",
      ["不锁定唯一实现，而是规定元素与组合规则，让一类问题都可在其中求解", "把所有可能的代码提前写好", "预测未来的全部需求", "让实现尽量短"], 0, 4,
      "架构给出约束与组合规则（解空间），实现是在解空间里挑一个点；UNIX 的管道与「一切皆文件」是这种组合规则的经典样本（第 7 讲）。"),
    C("q18", "「Everything Is a Plugin」这句话之后，课堂指出真正难的是什么？",
      ["多个插件之间的协同", "插件的安装过程", "插件的数量", "插件的命名规范"], 0, 4,
      "把一切都做成插件不难，难在插件之间如何组合、谁对组合结果负责——机制易得、协同难求（第 9 讲）。"),
    C("q19", "「航母不是一天长成的」说明软件演化中的什么？",
      ["架构要经得起时间：在持续变化中保持系统可工作，而不是提前猜中一切", "必须每几年整体重写一次", "架构应当在第一天全部定死", "演化没有规律可循"], 0, 4,
      "航母在一次次改装中长成、退役；软件系统的生存之道不是一步到位，而是让每次变化都能被容纳（第 10 讲）。"),
    M("q20", "关于开源软件生态，下列说法正确的有哪些？",
      ["免费拿来的代码仍然需要有人维持秩序：响应问题、评审代码、发布版本",
       "浏览器通过一组标准化的平台能力，成了新的「操作系统」",
       "当贡献成为考核指标，会带来动机与质量的问题",
       "开源等于没有人需要负责"], [0, 1, 2], 4,
      "维护、治理与激励是开源生态的核心问题；「免费」从来不等于「无人负责」（D 错）（第 15 讲）。"),
    C("q21", "「Implementation is just a cache」表达的是哪个判断？",
      ["实现是意图与规格的物化结果：需求变化时可以再生成，真正要守住的是规格与意图", "写好的代码永远不需要再改", "缓存策略是软件工程的核心", "实现比规格更重要"], 0, 4,
      "当生成足够便宜，一份实现更像对意图的一次「缓存命中」；管理好 Intent 与 Spec，实现可以随需重建——软件工程的重心进一步移向规格与验证（第 16 讲）。"),
]

EXAM = {
    "format": "hiana-exam@1",
    "id": "njuse-final",
    "course": "njuse",
    "item": "exam-final",
    "title": "结课考核（覆盖《生成式软件工程》第 1–16 讲核心考点）",
    "source": "南京大学《生成式软件工程》2026 秋（jyywiki.cn，官方讲义与站内作业包改编；考核题为站内命制，非官方试卷）",
    "license": "考核题由海纳协会依据南京大学《生成式软件工程》课程内容改编命制（官方材料 © 课程组，蒋炎岩，jyywiki.cn，CC BY-NC 4.0）；仅协会内部非商业学习交流使用。",
    "minutes": 60,
    "pass": 0.7,
    "certificate": False,
    "intro": "范围：课程主线（Intent/Spec/Impl）、提示词与上下文工程、Git 对象模型与版本管理、Agent-native 开发与 ReAct 协议、质量保障与覆盖率、评测指标、架构思想与开源生态——对应讲义第 1–16 讲与站内四份作业包。\n\n- 限时 60 分钟，点「开始」后计时，到时自动交卷\n- 开卷（可翻站内讲义），但须独立完成，不得让 AI 代答\n- 成绩取最好的一次，交卷后每题有讲解\n",
    "sections": [
        {"title": "第 1 大题：课程主线与提示词工程（30 分）", "intro": "", "questions": S1},
        {"title": "第 2 大题：版本管理与 Git 对象（25 分）", "intro": "", "questions": S2},
        {"title": "第 3 大题：Agent 与质量保障（25 分）", "intro": "", "questions": S3},
        {"title": "第 4 大题：架构、演化与生态（20 分）", "intro": "", "questions": S4},
    ],
}


def main() -> None:
    # ---- 构建期答案验算 ----
    empty_blob = hashlib.sha1(b"blob 0\x00").hexdigest()
    assert empty_blob == "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391", empty_blob
    _reg("q14 选项", "50%", "str(100 * len({1, 2, 3, 5, 6}) // 10) + '%'")
    _reg("q15 accept", "0.6667", "format(2 / 3, '.4f')")
    # merge-base D C（C 为 D 的直接父）按题面定义推演：交集 {C, A} 中，
    # A 的孩子 C 落在交集里（不合规），C 的孩子 D 不在交集里 → 答案 C
    parents = {"D": ["B", "C"], "C": ["A"], "B": ["A"], "A": []}
    reach_d, reach_c = {"D", "C", "B", "A"}, {"C", "A"}
    both = reach_d & reach_c
    # children[n] = 节点 n 的孩子中落在交集里的那些
    children = {n: [k for k in parents if n in parents[k] and k in both] for n in both}
    candidates = [n for n in both if not children[n]]
    assert candidates == ["C"], candidates

    bad = 0
    ns = {}
    for qid, declared, expr in CHECKS:
        got = eval(expr, ns)  # noqa: S307 — 构建期自检表达式，全部由本文件硬编码
        if str(got) != str(declared):
            print(f"✗ {qid}: 声明 {declared!r}，重算 {got!r}")
            bad += 1

    # ---- 结构断言 ----
    qs = [q for s in EXAM["sections"] for q in s["questions"]]
    total = sum(q["points"] for q in qs)
    if total != 100:
        print(f"✗ 总分 {total} ≠ 100")
        bad += 1
    if len(qs) < 20:
        print(f"✗ 题数 {len(qs)} < 20")
        bad += 1
    if EXAM["minutes"] != 60:
        print("✗ 时长不是 60 分钟")
        bad += 1
    if EXAM["item"] != "exam-final":
        print("✗ item 不是 exam-final")
        bad += 1
    ids = [q["id"] for q in qs]
    if len(ids) != len(set(ids)):
        print("✗ 题号重复")
        bad += 1
    for q in qs:
        if q["type"] in ("choice", "multi"):
            ans = q["answer"] if q["type"] == "choice" else q["answers"]
            ans = ans if isinstance(ans, list) else [ans]
            if any(a >= len(q["choices"]) or a < 0 for a in ans):
                print(f"✗ {q['id']}: 答案下标超出选项")
                bad += 1
        if q["type"] == "text" and not q["accept"]:
            print(f"✗ {q['id']}: 填空题没有 accept")
            bad += 1

    if bad:
        print(f"{bad} 项自检不过，不写出考核 JSON")
        sys.exit(1)

    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(json.dumps(EXAM, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    from collections import Counter
    kinds = Counter(q["type"] for q in qs)
    print(f"✓ njuse-final.json 写出：{len(EXAM['sections'])} 大题 / {len(qs)} 题 / {total} 分 / 60 分钟；题型 {dict(kinds)}")


if __name__ == "__main__":
    main()
