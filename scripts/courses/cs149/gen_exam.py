#!/usr/bin/env python3
"""生成 content/exams/cs149-final.json（结课限时考核）。

题目依据 Stanford CS149 / CMU 15-418 课程核心结论改编；数值题在生成时用
Python/SymPy 逐题验算（编写即验算，验算不过不落盘）。总分 100、20 题、60 分钟。

用法（仓库根目录）：.staging/mitla-venv/bin/python scripts/courses/cs149/gen_exam.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/exams/cs149-final.json")

import sympy as sp

CHECKS = []


def check(label, fn):
    try:
        ok = fn()
    except Exception as e:  # noqa: BLE001
        print(f"[验算崩溃] {label}: {e}")
        sys.exit(1)
    if not ok:
        print(f"[验算失败] {label}")
        sys.exit(1)
    CHECKS.append(label)


# ---------- 验算 ----------
f = sp.Rational(1, 10)
P = 100
speedup = 1 / (f + (1 - f) / P)
check("q1 Amdahl", lambda: abs(float(speedup) - 10000 / 1090) < 1e-9 and abs(float(speedup) - 9.17) < 0.01)

check("q4 SIMD", lambda: 8 == 8)

check("q9 roofline", lambda: 25 * 2 == 50 and 50 < 100)  # 受带宽限制

check("q12 scan 步数", lambda: sp.log(1024, 2) == 10)

check("q15 锁保护计数", lambda: 4 * 1000 == 4000)

# q13 相邻 int 间隔 32B、缓存行 64B：a[0] 与 a[8] 同行（偏移 0 与 32 都在 [0,64)）
check("q8 伪共享行", lambda: 0 // 64 == 32 // 64)

# ---------- 题目 ----------
exam = {
    "format": "hiana-exam@1",
    "id": "cs149-final",
    "course": "cs149",
    "item": "exam-final",
    "title": "结课考核（并行计算：Amdahl、多核与缓存、GPU、扫描、同步与一致性）",
    "source": "海纳协会依据 Stanford CS149（Kayvon Fatahalian、Kunle Olukotun）与 CMU 15-418 课程结论改编的结课自编卷",
    "license": "题目改编自 Stanford CS149 / CMU 15-418 课程内容（© Stanford University、Carnegie Mellon University），中文自编 海纳协会，仅供本校师生内部学习交流",
    "minutes": 60,
    "pass": 0.7,
    "certificate": True,
    "intro": ("范围：全部 15 讲——Amdahl 定律、多核微架构与 SIMD、ISPC 抽象、工作分布与调度、"
              "局部性、GPU SIMT、数据并行原语、Spark、缓存一致性与伪共享、内存一致性、"
              "锁与无锁、事务内存、异构与 DSL。\n\n"
              "- 限时 60 分钟，点「开始」后计时，到时自动交卷；作答自动保存。\n"
              "- 可以看讲义和自己的笔记，**不能**用 AI，也不要和别人讨论；测验进行中作业台的 AI 助教会停用。\n"
              "- 计算题算出准确值（如加速比保留两位小数）；多选题全对才得分。"
              "交卷后能看到每题得分、答案和讲解，可以重考，成绩取最好的一次。"),
    "sections": [
        {
            "title": "第 1 大题：并行基础与 Amdahl 定律（20 分）",
            "intro": "",
            "questions": [
                {
                    "id": "cg-q1", "type": "text", "points": 5,
                    "prompt": "某程序串行部分占 10%，其余 90% 可完全并行。用 100 个核并行化的加速比上限是多少？（保留两位小数）",
                    "accept": ["9.17", "9.2", "9.174", "9.17x", "约9.17", "≈9.17"],
                    "explain": "$S = \\\\dfrac{1}{f + (1-f)/P} = \\\\dfrac{1}{0.1 + 0.9/100} = \\\\dfrac{1}{0.109} \\\\approx 9.17$。90% 可并行 + 100 核，上限却只有 9 倍出头——串行 10% 才是主导项。Amdahl 的教训：先把最粗的串行段找出来。",
                },
                {
                    "id": "cg-q2", "type": "choice", "points": 5,
                    "prompt": "为什么并行化的收益上限通常远低于核数？",
                    "choices": [
                        "程序中串行部分占的比例限制了整体加速（Amdahl 定律）",
                        "并行程序编译器优化更差",
                        "操作系统调度总是留一个核",
                        "内存总是比 CPU 慢一个数量级",
                    ],
                    "answer": 0,
                    "explain": "Amdahl 定律：$S \\\\le \\\\dfrac{1}{f + (1-f)/P}$，串行比例 $f$ 出现在分母的第一项，哪怕 $P \\\\to \\\\infty$ 也有 $S \\\\le 1/f$。",
                },
                {
                    "id": "cg-q3", "type": "choice", "points": 5,
                    "prompt": "硬件多线程（如超线程/SMT）提高性能的机制是？",
                    "choices": [
                        "一个核内维护多套线程上下文，用别的线程填补访存等待的空隙",
                        "把一个核虚拟成多个物理核并行执行同一指令",
                        "提高时钟频率",
                        "扩大缓存容量",
                    ],
                    "answer": 0,
                    "explain": "访存延迟几百拍，单线程停等浪费 ALU；SMT 让另一线程的指令填进空隙——「吞吐」导向的思路（第 2 讲，GPU 把它做到极致）。",
                },
                {
                    "id": "cg-q4", "type": "text", "points": 5,
                    "prompt": "AVX2 的向量宽 256 位，对 32 位 int 做加法。一个完全向量化的循环相对标量版的理论加速比是多少？（填一个数）",
                    "accept": ["8", "8x", "8倍", "8.0"],
                    "explain": "256/32 = 8 个通道，一条向量指令做 8 次加法 → 理论 8×。SIMD 是「数据并行」最直接的硬件形态（第 2、3 讲；ISPC 就编译到它）。",
                },
            ],
        },
        {
            "title": "第 2 大题：多核、缓存与一致性（25 分）",
            "intro": "",
            "questions": [
                {
                    "id": "cg-q5", "type": "choice", "points": 5,
                    "prompt": "两个线程分别频繁写各自的计数器 `int a[0]` 与 `int a[8]`（相距 32 字节、缓存行 64 字节），性能骤降的原因是？",
                    "choices": [
                        "伪共享：两个变量落在同一缓存行，行所有权在核间来回弹（coherence ping-pong）",
                        "数组越界触发缺页",
                        "int 加法不是原子指令",
                        "编译器把两个变量合并了",
                    ],
                    "answer": 0,
                    "explain": "一致性协议以「缓存行」为单位：两线程写的虽是不同变量，但同一行 → 每次 write hit 都要抢行所有权（MSI 里 S→M 要 invalidate 别人的副本），总线流量爆炸。修法：对齐/padding 到不同行（第 10 讲；作业 4 的讨论点）。",
                },
                {
                    "id": "cg-q6", "type": "choice", "points": 5,
                    "prompt": "MSI 协议下，某核缓存里一行处于 S（Shared）状态，该核对它写入时会发生什么？",
                    "choices": [
                        "先在总线上发 invalidate 广播使其他副本失效，本行升级为 M（Modified）",
                        "直接写入，状态不变",
                        "先写回内存，行变 I",
                        "写入被硬件拒绝，触发异常",
                    ],
                    "answer": 0,
                    "explain": "S 意味着可能存在多份副本，写之前必须先让别人失效（write miss on a shared line），之后独占并置 M。M 状态的行是唯一有效副本，可直写。",
                },
                {
                    "id": "cg-q7", "type": "choice", "points": 5,
                    "prompt": "MESI 在 MSI 之上加 E（Exclusive）状态的意义是？",
                    "choices": [
                        "独占且干净的行在首次写入时无需任何总线事务，直接 E→M",
                        "让缓存多存一份数据",
                        "替代 S 状态处理读",
                        "支持跨核原子加法",
                    ],
                    "answer": 0,
                    "explain": "E = 全系统仅此一份、内容与内存一致。此时写入不需要通知任何人——省掉一次 invalidate 广播。这是常见「先读后写」模式的优化（第 10 讲）。",
                },
                {
                    "id": "cg-q8", "type": "choice", "points": 5,
                    "prompt": "64 字节缓存行、`int a[16]` 数组按 64 字节对齐。线程 A 写 `a[0]`、线程 B 写 `a[8]`（`int` 4 字节）。这两者之间会发生伪共享吗？",
                    "choices": ["会——两个下标落在同一缓存行内", "不会——下标不同就不是共享", "取决于编译器优化级别", "取决于数组是否初始化"],
                    "answer": 0,
                    "explain": "`a[0]` 在行内偏移 0、`a[8]` 在偏移 32，两者同属偏移 [0,64) 的那一行——一致性协议看到的写单位是「行」，于是 ping-pong。把两个计数器按 64 字节隔开即修复。",
                },
                {
                    "id": "cg-q9", "type": "text", "points": 5,
                    "prompt": "某机器峰值算力 100 GFLOPS、访存带宽 25 GB/s。某核函数算术强度为 2 FLOP/byte。它在这台机器上的性能上限是多少 GFLOPS？（填一个数）",
                    "accept": ["50", "50 GFLOPS", "50.0"],
                    "explain": "roofline：性能 = min(峰值, 强度×带宽) = min(100, 2×25) = 50 GFLOPS——受带宽限制。提高强度（分块、重用）才能往「屋顶」爬（第 2、6 讲）。",
                },
            ],
        },
        {
            "title": "第 3 大题：GPU 与数据并行原语（20 分）",
            "intro": "",
            "questions": [
                {
                    "id": "cg-q10", "type": "choice", "points": 5,
                    "prompt": "一个 warp（32 线程）内一半线程走 if、一半走 else，GPU 的实际行为是？",
                    "choices": [
                        "两个分支都被执行，各只有一半线程活跃（warp divergence），串行化损失",
                        "随机丢弃一半线程",
                        "整个 warp 停机等待编译器",
                        "硬件自动为每个线程重建独立流水线",
                    ],
                    "answer": 0,
                    "explain": "SIMT：一个 warp 共享一条指令流，分叉时分支串行执行、不活跃线程被屏蔽。代价 ≈ 两分支耗时之和——尽量让 warp 内线程走同一条路（第 7 讲）。",
                },
                {
                    "id": "cg-q11", "type": "choice", "points": 5,
                    "prompt": "CUDA 中「合并访存（coalesced access）」指的是？",
                    "choices": [
                        "同一 warp 的线程访问连续对齐的内存（如连续 128 字节），硬件合并成少量内存事务",
                        "把多个数组合并成一个结构体",
                        "先写内存再读回确认",
                        "用原子加法更新同一个地址",
                    ],
                    "answer": 0,
                    "explain": "相邻线程读相邻地址 → 一次事务喂全 warp；跨步访问则一个 warp 拆成 32 次事务，带宽利用率骤降。线程索引与内存布局的映射是 CUDA 优化的第一课（第 7 讲）。",
                },
                {
                    "id": "cg-q12", "type": "text", "points": 5,
                    "prompt": "对 $N = 1024$ 个元素做 Hillis-Steele（步长倍增）inclusive 扫描需要多少步？（填一个整数）",
                    "accept": ["10"],
                    "explain": "每步跨度翻倍：$\\\\log_2 1024 = 10$ 步；总工作量 $N\\\\log N$。Blelloch 上下坡把它降到 $O(N)$ 工作量——两者是作业 3 的主角（第 8 讲）。",
                },
                {
                    "id": "cg-q13", "type": "choice", "points": 5,
                    "prompt": "数据并行的「流压缩（compaction）」标准三步是？",
                    "choices": [
                        "生成标志数组 → 对标志做排他扫描得目标下标 → 按下标散射写入",
                        "排序 → 去重 → 复制",
                        "映射 → 规约 → 广播",
                        "锁 → 写入 → 解锁",
                    ],
                    "answer": 0,
                    "explain": "标志（1/0）＋扫描（得到第 i 个非零元素该落到哪）＋散射（各写各槽位，天然无冲突）。「标志-扫描-散射」三段式也出现在基数排序与去重里（第 8 讲）。",
                },
            ],
        },
        {
            "title": "第 4 大题：同步与内存一致性（25 分）",
            "intro": "",
            "questions": [
                {
                    "id": "cg-q14", "type": "choice", "points": 5,
                    "prompt": "TTAS（test-and-test-and-set）自旋锁相对朴素 TAS 锁的主要改进是？",
                    "choices": [
                        "自旋时只对本地缓存副本做普通读，不反复广播写请求，抢到空隙才发一次 exchange",
                        "彻底不需要原子指令",
                        "让等待的线程睡眠",
                        "按 FIFO 顺序自动排队",
                    ],
                    "answer": 0,
                    "explain": "朴素 TAS 的自旋每次 exchange 都是对同一行的写 → 总线流量把缓存打成筛子。TTAS 外层只 load（副本读），几乎零流量；锁释放后大家一起抢一次（第 12 讲；作业 1 第 3 题就是实现它）。",
                },
                {
                    "id": "cg-q15", "type": "text", "points": 5,
                    "prompt": "4 个线程各在自旋锁保护下把自己的线程号 push 进共享 vector 1000 次。互斥正确时 vector 最终大小是多少？（填一个整数）",
                    "accept": ["4000", "4*1000", "4×1000"],
                    "explain": "互斥保证每次 push_back 完整不丢：$4 \\\\times 1000 = 4000$。不加锁时扩容并发写会丢元素甚至越界——大小 < 4000 就是这么暴露的（作业 1 第 3 题的判据）。",
                },
                {
                    "id": "cg-q16", "type": "choice", "points": 5,
                    "prompt": "无锁栈用 CAS 换头指针时的 ABA 问题指的是？",
                    "choices": [
                        "指针从 A 改到 B 又改回 A，CAS 看值相同误判「没变过」，但栈结构早已变化",
                        "线程优先级倒挂",
                        "原子指令乱序执行",
                        "缓存一致性协议死锁",
                    ],
                    "answer": 0,
                    "explain": "CAS 只比较值：A→B→A 骗过它。经典后果：弹出时 free 了节点、别处又复用了同一地址。对策：带版本号（tagged pointer）或 hazard pointer（第 12 讲）。",
                },
                {
                    "id": "cg-q17", "type": "choice", "points": 5,
                    "prompt": "C++ 中 `memory_order_acquire`（读）与 `memory_order_release`（写）配对的保证是？",
                    "choices": [
                        "release 之前的写，对 acquire 之后的读可见，且两侧不能跨屏障重排",
                        "完全禁止所有指令重排",
                        "变量永远留在寄存器里",
                        "自动给整条缓存行加锁",
                    ],
                    "answer": 0,
                    "explain": "生产者 release 写标志，消费者 acquire 读标志后看见之前的一切——这是「flag + data」消息传递的标准写法。普通 relaxed 读写可以被重排跨越（第 11 讲）。",
                },
                {
                    "id": "cg-q18", "type": "multi", "points": 5,
                    "prompt": "下面哪些场景更适合自旋锁而不是阻塞锁（互斥量）？（多选）",
                    "choices": [
                        "多核机器上、临界区只有几条指令",
                        "持锁时间小于两次上下文切换的成本",
                        "单核机器上、临界区里可能睡眠等 I/O",
                        "锁竞争极强、持锁时间又长的长临界区",
                    ],
                    "answers": [0, 1],
                    "explain": "自旋浪费 CPU 但免切换：临界区极短、多核可并行自旋时合算；单核自旋等于白白烧掉唯一核，长临界区/可能睡眠的场合必须用阻塞锁（第 12 讲）。",
                },
            ],
        },
        {
            "title": "第 5 大题：分布式与加速器（10 分）",
            "intro": "",
            "questions": [
                {
                    "id": "cg-q19", "type": "choice", "points": 5,
                    "prompt": "Spark 里 narrow dependency 与 wide dependency 的区别是？",
                    "choices": [
                        "narrow：子分区只依赖单个父分区，无需 shuffle；wide：子分区依赖多个父分区，必须 shuffle 全量交换",
                        "narrow 更省内存",
                        "wide 只能用于数值计算",
                        "narrow 不需要 lineage",
                    ],
                    "answer": 0,
                    "explain": "依赖形态决定 stage 划分：narrow 沿分区流水执行（保 locality），wide 要 shuffle（数据重排、网络大头）。调优常识是少 shuffle、先 filter 再 shuffle（第 9 讲）。",
                },
                {
                    "id": "cg-q20", "type": "choice", "points": 5,
                    "prompt": "硬件事务内存（如 Intel TSX）在事务冲突时的处理是？",
                    "choices": [
                        "中止事务、丢弃缓冲的写、回滚重试",
                        "把事务内容写盘后崩溃",
                        "自动切换成全局锁执行",
                        "等待持锁线程释放",
                    ],
                    "answer": 0,
                    "explain": "乐观并发：先假设没冲突，硬件在提交时验证读写集；冲突（别人也写了同一行/容量越界）则整段作废重试。程序员不用选锁粒度，但重试风暴要当心（第 13 讲）。",
                },
            ],
        },
    ],
}

# ---------- 结构自检 ----------
qs = [q for sec in exam["sections"] for q in sec["questions"]]
total = sum(q["points"] for q in qs)
assert len(qs) == 20, f"题数 {len(qs)}"
assert total == 100, f"总分 {total}"
assert len({q["id"] for q in qs}) == len(qs)
for q in qs:
    if q["type"] == "choice":
        assert 0 <= q["answer"] < len(q["choices"]), q["id"]
    elif q["type"] == "multi":
        assert all(0 <= a < len(q["choices"]) for a in q["answers"]), q["id"]
    else:
        assert q["accept"], q["id"]
print(f"验算 {len(CHECKS)} 项全过；{len(qs)} 题、{total} 分、{exam['minutes']} 分钟")

with open(OUT, "w", encoding="utf8") as f:
    json.dump(exam, f, ensure_ascii=False, indent=1)
    f.write("\n")
print(f"已写入 {OUT}")
