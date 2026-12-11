#!/usr/bin/env python3
"""生成南京大学《操作系统》（njuos）站内结课限时考核 content/exams/njuos-final.json。

口径：hiana-exam@1；20 题 100 分（4 大题 × 5 分）；item 精确匹配课程条目 exam-final；
minutes=90、pass=0.7、certificate=true。题面出自站内讲义 Takeaways 与站内判题实验的判题口径
（讲义内容依据 jyywiki.cn/OS/2026/ 官方幻灯片与 B 站录播编纂）。

Exam schema 铁律（src/shared/exam.ts）：
  choice: choices + answer（选项序号，从 0 起）
  multi:  choices + answers（全部正确选项的序号数组）
  text:   accept（可接受写法数组；不写 answer）
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "content/exams/njuos-final.json"

LICENSE = (
    "考核命题依据蒋炎岩老师 2026 春季学期《操作系统》课程讲义（jyywiki.cn，CC BY-NC 4.0）与课堂录播整理的站内讲义、"
    "以及站内判题改编实验的题目口径，由海纳协会命题，与官方期末考试题无关。"
    "课程版权归南京大学《操作系统》课程组所有，站内改编仅限本校非商业学习交流使用。"
)


def C(qid, prompt, choices, answer, explain, points=5):
    return {"id": qid, "type": "choice", "prompt": prompt, "choices": choices,
            "answer": answer, "explain": explain, "points": points}


def M(qid, prompt, choices, answers, explain, points=5):
    return {"id": qid, "type": "multi", "prompt": prompt, "choices": choices,
            "answers": answers, "explain": explain, "points": points}


def T(qid, prompt, accept, explain, points=5, multiline=False):
    return {"id": qid, "type": "text", "prompt": prompt, "accept": accept,
            "explain": explain, "points": points, "multiline": multiline}


SECTIONS = [
    {
        "title": "一、绪论与虚拟化（第 1–12 讲）",
        "intro": "程序是状态机；操作系统 = 对象 + API。虚拟化主线：进程、地址空间、文件描述符与链接加载。",
        "questions": [
            C("a1-state-machine",
              "按本课的定义，「程序的状态」包括哪些内容？",
              ["所有寄存器的取值与全部内存字节的取值", "所有变量的取值", "进程号、打开的文件与当前目录", "程序计数器与全局变量"],
              0,
              "状态 = 全部寄存器 + 全部内存字节；pid 与 fd 是操作系统管理的进程级元数据，不是程序自身状态的一部分。fork 后子进程状态机的初始状态正是父进程的完整拷贝。（LEC 1）"),
            C("a2-fork-return",
              "C 语言里调用 fork() 之后，新创建的进程（子进程）中 fork 的返回值是什么？",
              ["父进程的 pid", "0", "1", "-1"],
              1,
              "一次调用、两次返回：父进程拿到子进程 pid，子进程拿到 0——这是区分两个状态机的唯一记号。（LEC 5）"),
            T("a3-execve-keep",
              "execve 成功之后，进程的哪些「打开的文件描述符」会怎样？（用不超过 20 个字回答：它们被保留还是被关闭？）",
              ["保留", "保留。", "被保留", "继承", "继承下来", "保留下来了"],
              "execve 丢弃地址空间与全部内存状态，但继承打开的文件描述符和信号处理设置——shell 的重定向 `./a.out > out.txt` 正是靠这个约定实现的。（LEC 5 / LEC 12）"),
            M("a4-everything-file",
              "下列哪些是 UNIX「一切皆文件（Everything is a File）」设计哲学的体现？",
              ["procfs 把每个进程的信息放进 /proc 的目录", "管道用 read/write 的文件 API 在进程间传数据", "设备的驱动程序", "printf 输出到屏幕"],
              [0, 1, 2],
              "procfs、管道、设备文件都统一在 open/read/write 的 API 之下；printf 只是 libc 的格式化输出，跟设计哲学无关。（LEC 7 / LEC 8 / M2）"),
            C("a5-mmap-lazy",
              "mmap(NULL, size, PROT_READ|PROT_WRITE, MAP_ANONYMOUS|MAP_PRIVATE, -1, 0) 返回时，进程拿到了什么？",
              ["一段已经分配好物理内存的地址区间", "一段虚拟地址区间，物理内存在首次访问（缺页异常）时才分配", "一个文件描述符", "一段不可访问的保留地址"],
              1,
              "「假内存」：系统调用只登记了虚拟地址区间；第一次读写触发缺页，内核那时才给页。这是虚拟化「按需分配」的日常形态。（LEC 6）"),
            C("a6-dylib-share",
              "1000 个进程动态链接同一个 10MB 的共享库，为什么系统内存不会多占 10GB？",
              ["动态库每次使用时都从磁盘重新读入", "库的只读代码页在物理内存里只有一份，由所有进程共享映射", "内核会把库压缩存储", "动态库不占用内存"],
              1,
              "共享只读页：所有进程的虚拟地址映射到同一份物理页。这是虚拟存储对应用生态的直接馈赠。（LEC 11 / LEC 12）"),
            C("a7-shebang",
              "一个文本文件以 `#!/usr/bin/env python3` 开头且带可执行权限，直接执行时内核做什么？",
              ["报告格式错误并退出", "识别 #! 魔数，把解释器路径取出来，将本文件作为参数传给它执行", "调用 shell 解释每一行", "把它当作静态链接的 ELF 加载"],
              1,
              "shebang 是内核对脚本的一个特判——execve 发现文件头两个字节是 #!，就换成解释器来执行。脚本因此成为「一切皆可执行」的一部分。（LEC 11 / LEC 12）"),
        ],
    },
    {
        "title": "二、并发（第 13–21 讲）",
        "intro": "多处理器编程：互斥、同步、并发缺陷与并行算法。",
        "questions": [
            C("b1-data-race",
              "数据竞争（data race）的准确定义是？",
              ["两个线程同时执行", "两个线程访问同一内存位置，没有 happens-before 关系，且至少有一个是写", "程序输出结果不确定", "两个线程竞争同一个锁"],
              1,
              "TSan 检测的就是它：同址、无 happens-before、至少一个写。竞争的是内存，不是锁。（LEC 17）"),
            M("b2-deadlock-cond",
              "死锁发生的四个必要条件是？",
              ["互斥（资源不可共享）", "持有并等待", "不可剥夺", "循环等待", "优先级反转", "时间片耗尽"],
              [0, 1, 2, 3],
              "教科书四条件：互斥、持有并等待、不可剥夺、循环等待——打破任意一个即可预防死锁（如哲学家问题限制上桌人数打破「循环等待」）。（LEC 16 / LEC 17）"),
            C("b3-spin-vs-mutex",
              "临界区极短（几条指令）时，更合理的互斥实现是？",
              ["睡眠并让出处理器的互斥锁", "自旋锁（忙等，不睡眠）", "条件变量", "信号量"],
              1,
              "短临界区里睡眠/唤醒的代价超过自旋的代价；长临界区反之。「先正确，再高效」——但这是正确之上的第一个性能直觉。（LEC 14）"),
            C("b4-condvar-wait",
              "条件变量 wait 必须在持有对应互斥锁时调用，原因是？",
              ["不持锁调用会编译失败", "wait 需要原子地「释放锁并睡眠」，否则检查条件与睡眠之间可能错过唤醒", "wait 会隐式加锁", "规定如此，没有原因"],
              1,
              "「检查条件 → 睡觉」两步必须原子，否则唤醒发生在检查之后、睡眠之前，线程就永远睡死。wait 的原子释放+睡眠正是为此设计。（LEC 15）"),
            C("b5-tsan-detect",
              "ThreadSanitizer（TSan）判断「有竞争」的依据是？",
              ["插桩比较两次运行的输出", "存在没有 happens-before 关系、同地址、至少一个是写的内存访问", "统计锁的持有时间", "检测到自旋"],
              1,
              "TSan 在运行时维护 happens-before 图，报告违反它的访问对。它也不万能：竞争仍需特定调度才触发。（LEC 17）"),
            T("b6-thread-create",
              "写出 POSIX 线程库中创建线程的函数名。",
              ["pthread_create", "pthread_create()"],
              "pthread_create(&tid, NULL, fn, arg)：迷你线程库 spawn(fn) 的底层正是它。（LEC 13）"),
        ],
    },
    {
        "title": "三、持久化（第 22–30 讲）",
        "intro": "设备与驱动、文件系统、崩溃一致性、数据库、安全与虚拟机。",
        "questions": [
            C("c1-fat-survive",
              "FAT32「快速格式化」（mkfs.fat）后，镜像里原样幸存的是？",
              ["FAT 表和根目录", "引导扇区（BPB）与数据区的簇", "全部内容都被清零", "只有文件名幸存"],
              1,
              "快速格式化只清 FAT 链表与根目录簇；BPB 原样、数据区簇（子目录项与文件内容）原样幸存——这就是 fsrecov 能恢复照片的前提。（LEC 26 / M8）"),
            C("c2-fsync",
              "fsync(fd) 的作用是？",
              ["把文件数据与元数据的脏页强制写回磁盘，返回时已落盘", "把文件缓冲区刷新到内核的页缓存", "同步两个文件的内容", "压缩文件"],
              0,
              "write 只到页缓存，掉电即丢；fsync 把数据与必要的元数据真正写到存储设备。崩溃一致性的一切都从「write 不保证落盘」开始。（LEC 26）"),
            M("c3-dir-mutate",
              "下列哪些系统调用会改变「目录」的内容（文件系统的树结构）？",
              ["mkdir", "unlink", "rename", "open(…, O_CREAT)", "read"],
              [0, 1, 2, 3],
              "mkdir/unlink/rename/O_CREAT 直接改变目录里的目录项——它们因此都需要额外的崩溃一致性保障；read 不动结构。（LEC 24–26）"),
            C("c4-wal-reason",
              "数据库系统「先写日志、再改数据页」（Write-Ahead Logging）的目的是？",
              ["日志更小，写入更快", "崩溃后能重放/回滚，把「数据文件的不一致」修复成一致状态", "加密数据", "减少磁盘碎片"],
              1,
              "日志是「意图」，数据是「结果」；崩溃后按日志重放（redo/undo）即可恢复一致性。文件系统的 journaling 同理。（LEC 27）"),
            C("c5-vm-container",
              "虚拟机与容器（如 Docker）的本质区别是？",
              ["虚拟机只能跑 Linux", "虚拟机虚拟出完整的硬件并运行独立的内核；容器共享宿主内核，只隔离进程的视图（namespace/cgroup）", "容器更安全所以取代了虚拟机", "容器没有文件系统"],
              1,
              "虚拟机：hypervisor 虚拟硬件，guest 带内核；容器：同一个内核上的隔离视图（OverlayFS 与 namespace 是其底层机制）。两者都是「虚拟化」的延伸。（LEC 29）"),
        ],
    },
    {
        "title": "四、实验与工程口径（站内判题细节）",
        "intro": "MiniLab 的接口约定与判题口径也是考点：它们就是操作系统的 API 约定。",
        "questions": [
            T("d1-exit-code",
              "命令行工具 labyrinth 移动成功（正常完成使命）时，main 的返回值应当是多少？",
              ["0"],
              "POSIX 约定：0 表示成功（EXIT_SUCCESS）、非 0 表示失败。评测机按退出码判对错——忘了它，程序「看起来对」也过不了。（M1）"),
            C("d2-pstree-version",
              "站内判题版的 pstree，`-V`（或 `--version`）应当输出什么？",
              ["任意包含版本号的文本即可", "恰好一行 `pstree (hiana-1.0)`，然后以退出码 0 结束", "进程树的版本", "操作系统版本"],
              1,
              "站内判题把官方「输出必须包含版本信息」的宽松口径钉死成逐字节确定的输出——读题面的「实验要求」两节是站内实验的第一课。（M2）"),
        ],
    },
]

EXAM = {
    "format": "hiana-exam@1",
    "id": "njuos-final",
    "course": "njuos",
    "item": "exam-final",
    "title": "南京大学《操作系统》结课限时考核",
    "source": "南京大学《操作系统原理：设计与实现》2026 春（站内命题）",
    "license": LICENSE,
    "minutes": 90,
    "pass": 0.7,
    "certificate": True,
    "intro": (
        "覆盖绪论与虚拟化、并发、持久化三条主线与站内判题实验细节。多选题需选出全部正确选项"
        "（漏选、错选均不得分）；程序填空按文本归一化比对（去首尾空白、合并连续空白）。"
        "闭卷：考试期间不查资料、不翻讲义、不用 AI。"
    ),
    "sections": SECTIONS,
}


def main() -> None:
    n = sum(len(s["questions"]) for s in SECTIONS)
    pts = sum(q["points"] for s in SECTIONS for q in s["questions"])
    assert n == 20, f"题数 {n} != 20"
    assert pts == 100, f"分值 {pts} != 100"
    for s in SECTIONS:
        for q in s["questions"]:
            assert q["type"] != "text" or (q.get("accept") and not q.get("answer"))
            assert q["type"] != "multi" or all(0 <= a < len(q["choices"]) for a in q["answers"])
            assert q["type"] != "choice" or 0 <= q["answer"] < len(q["choices"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(EXAM, ensure_ascii=False, indent=1) + "\n")
    print(f"[ok] njuos-final.json：{n} 题 {pts} 分，4 sections，minutes=90 pass=0.7")


if __name__ == "__main__":
    main()
