#!/usr/bin/env python3
"""生成 MIT 6.1810 期末考核 content/exams/mit6-s081-final.json（hiana-exam@1）。

题目改编自 MIT 6.1810/6.S081 官方往年 quiz 与 xv6 教材（rev4）思考题；
数值答案（Sv39 位宽、xv6 文件大小上限）在本脚本里实算并断言。

运行：python3 scripts/courses/mit6-s081/gen_exam.py
"""
import json
import os

OUT = os.path.join(os.path.dirname(__file__), "../../../content/exams/mit6-s081-final.json")

# ---- 实算并断言 ----
# Sv39：39 位 VA，4KB 页 → VPN = 39 - 12 = 27 位；三级各 9 位
assert 39 - 12 == 27
# xv6（BSIZE=1024, NDIRECT=12, 间接块存 BSIZE/4=256 个块号）
BSIZE, NDIRECT = 1024, 12
NIND = BSIZE // 4
assert NIND == 256
MAX_FILE_KB = (NDIRECT + NIND) * BSIZE // 1024
assert MAX_FILE_KB == 268
MAX_FILE_BYTES = (NDIRECT + NIND) * BSIZE
assert MAX_FILE_BYTES == 274432


def t(pid, pts, prompt, accept, explain):
    return {"id": f"f-{pid}", "type": "text", "points": pts, "prompt": prompt, "accept": accept, "explain": explain}


def c(pid, pts, prompt, options, answer, explain):
    return {"id": f"f-{pid}", "type": "choice", "points": pts, "prompt": prompt, "choices": options, "answer": answer, "explain": explain}


exam = {
    "format": "hiana-exam@1",
    "id": "mit6-s081-final",
    "course": "mit6-s081",
    "item": "exam-final",
    "title": "期末考核（改编自 MIT 6.1810/6.S081 往年 quiz）",
    "source": "MIT 6.1810 / 6.S081 往年 quiz 与 xv6 教材（rev4）思考题",
    "license": "题目改编自 MIT 6.1810 官方往年 quiz（pdos.csail.mit.edu/6.1810）与 xv6 教材思考题，版权归 MIT 课程组所有；站内中文改编 © 海纳协会，仅限本校非商业学习交流。",
    "minutes": 90,
    "pass": 0.7,
    "certificate": False,
    "intro": (
        "范围：系统调用与进程、页表（Sv39）与陷阱、中断与设备驱动、锁与调度、文件系统与日志、"
        "缺页处理与并发综合——对应 xv6 教材第 1–12 章与 22 讲讲义的全部主线。\n\n"
        "- 限时 90 分钟，点「开始」后计时，到时自动交卷；作答自动保存。\n"
        "- 可以看站内教材双语页、讲义和自己的笔记，**不要**用 AI，也不要讨论。\n"
        "- 填空题写一个数或一个词；十六进制带 `0x` 前缀、字母大写；忽略首尾空白。\n"
        "- 交卷后逐题给分、给标准答案与讲解；可重考，成绩取最好的一次。\n\n"
        "改编说明：官方 quiz 里需要现场读代码/看输出的实验题，站内改成知识口径的客观题；"
        "覆盖历年 quiz 的主干考点。达到 70% 视为结业通过。"
    ),
    "sections": [
        {
            "title": "第 1 大题：系统调用与进程（15 分）",
            "intro": "",
            "questions": [
                c("q1", 3, "xv6（RISC-V）里用户程序进入内核发起系统调用，用的是哪条指令？",
                  ["ecall", "syscall", "int 0x80", "trap"], 0,
                  "ecall 把模式改成 supervisor、PC 存进 sepc，然后跳到 stvec 指向的 uservec——教材第 2 章「trampoline」的入口。（LEC 2/LEC 4。）"),
                c("q2", 3, "xv6 的 fork 对用户内存做什么？",
                  ["完整复制一份父进程内存", "与父进程共享同一份内存", "只复制代码段", "什么都不给，子进程自己分配"], 0,
                  "朴素 fork 全量复制；这正是后面 cow（写时复制）实验要优化的对象——把复制推迟到真正写的那一页。（教材 1.1 节、Lab cow。）"),
                t("q3", 3, "`exec` 成功执行一个新程序后，进程的 PID 会变吗？（答「变」或「不变」）",
                  ["不变"], "exec 换掉的是代码、数据与栈这些用户态内容；PID、打开的文件描述符等内核身份保留。（教材 1.1 节。）"),
                c("q4", 3, "每个 xv6 进程的用户页表顶部都映射了两个特殊页，它们是？",
                  ["trampoline（蹦床）页与 trapframe 页", "内核栈与用户栈", "kalloc 的空闲页与待分配页", "stdout 页与 stderr 页"], 0,
                  "trampoline 放切换模式的代码（两套页表同一虚拟地址），trapframe 保存用户寄存器现场——uservec 靠它恢复/保存 32 个寄存器。（教材 4.3 节。）"),
                c("q5", 3, "父进程调用 wait 的作用，不正确的说法是？",
                  ["wait 用于向内核申请更多内存", "wait 收割已退出的子进程、拿回退出状态", "wait 让父进程阻塞到有子进程退出", "没有子进程时 wait 返回 -1"], 0,
                  "wait 是「收割器」：不收割，退出的子进程就占着进程表的槽位等不到释放。内存管理是 sbrk/kalloc 的事。（教材 1.1 节。）"),
            ],
        },
        {
            "title": "第 2 大题：页表与陷阱（21 分）",
            "intro": "",
            "questions": [
                t("q6", 3, "Sv39 的虚拟地址三级页号 VPN2、VPN1、VPN0 各多少位？（十进制）",
                  ["9"], "39 = 9 + 9 + 9 + 12：三级索引各 9 位（每级 512 个表项），页内偏移 12 位。站内 lab-os-core 的 walk 题就是照这个划分逐层取索引。（教材 3.1 节。）"),
                t("q7", 3, "Sv39 页表项的 V（有效）位在第几位（最低位算第 0 位）？",
                  ["0"], "PTE 低位布局：V(0)、R(1)、W(2)、X(3)、U(4)；高 44 位是物理页号——所以物理地址 = (PTE >> 10) << 12。（教材 3.1 节，walk 实现里天天用。）"),
                t("q8", 3, "RISC-V sv39 模式下 39 位虚拟地址、4KB 页：虚拟页号共多少位？（十进制）",
                  ["27"], "39 − 12 = **27**，即一个进程的完整页表树有 2^27 个叶表项——多级页表让大多数分支根本不存在，这就是它的意义。（教材 3.2 节。）"),
                c("q9", 4, "xv6 把 trampoline 映射在用户页表与内核页表的**同一虚拟地址**，原因是？",
                  ["切换 satp 的瞬间，跳转目标在两套地址翻译下都必须有效", "省内存，一页两用", "RISC-V 硬件规定", "随机选择的地址"], 0,
                  "uservec 里 satp 指令执行后地址翻译立即切换，下一条指令的 PC 不能失效——所以这段代码必须在新旧两套翻译下都指着同一个物理页。（教材 4.3 节。）"),
                c("q10", 3, "satp 寄存器里存的是什么？",
                  ["根页表的物理页号（含模式位）", "当前进程的 PID", "trampoline 的虚拟地址", "下一个空闲页的地址"], 0,
                  "每进程切换 = 换 satp = 换整棵页表树；xv6 在 scheduler 里给每个 proc 配 proc_pagetable。（教材 3.2 节，Lab pgtbl。）"),
                t("q11", 3, "取指或访存缺页时，RISC-V 把「出事的虚拟地址」写进哪个 CSR？（答寄存器名）",
                  ["stval"], "陷阱发生时硬件把原因写 scause、PC 写 sepc、出事地址写 stval——缺页处理程序靠它知道要补哪一页。lazy/cow/mmap 三个实验全从读它开始。（教材 4.4 节、Lab traps/cow/mmap。）"),
                c("q12", 3, "用户态只能访问带哪一位的页表项？",
                  ["U（user）位为 1 的页", "V 位为 0 的页", "RISC-V 没有这个机制", "W 位为 1 的页"], 0,
                  "U=0 的页用户态一碰就缺页——内核正是靠这个把 uservec/trampoline 之外的内核页对用户藏起来。（教材 3.1 节。）"),
            ],
        },
        {
            "title": "第 3 大题：中断与设备驱动（10 分）",
            "intro": "",
            "questions": [
                c("q13", 5, "xv6 的 UART 驱动为什么用读写指针做环形缓冲，而不是中断里直接把字符递给等待进程？",
                  ["中断现场里不能安全地跨进程传递数据，缓冲把生产者（中断）与消费者（进程）解耦", "RISC-V 中断不能访问内存", "缓冲能提高 UART 硬件速率", "xv6 规定所有驱动必须用环形缓冲"], 0,
                  "中断可能打断任何执行流，直接传递会引入竞态；console 的 read 在缓冲空时睡眠、中断填缓冲后 wakeup——sleep/wakeup 配对的标准场景。（教材 5 章。）"),
                c("q14", 5, "xv6 的时钟中断由哪个硬件产生、用于什么？",
                  ["CLINT 定时器，驱动调度器进行时间片轮转", "PLIC，驱动外设中断分发", "UART，驱动键盘输入", "磁盘控制器，驱动读写完成"], 0,
                  "每个 tick 触发一次机器态定时器中断，usertrap 里借机 yield，进程才「轮流」用 CPU。（教材 5.4 节、LEC 8。）"),
            ],
        },
        {
            "title": "第 4 大题：锁、调度与等待（18 分）",
            "intro": "",
            "questions": [
                c("q15", 4, "xv6 在持有自旋锁期间为什么必须关中断？",
                  ["防止中断处理程序在同一 CPU 上再次尝试拿同一把锁，造成死锁", "关中断能让加锁更快", "RISC-V 的锁指令要求关中断", "防止其他 CPU 抢到锁"], 0,
                  "同一 CPU 上中断打断持锁者再去抢锁，永远等不到释放；push_off/pop_off 计数嵌套正是为此。（教材 6.5 节，Lab lock。）"),
                t("q16", 3, "xv6 里切换线程上下文（保存/恢复被保存寄存器）的汇编函数叫什么名字？",
                  ["swtch"], "scheduler 线程与每个进程各有一个 context；yield 一路 swtch 到调度器再 swtch 到别的进程。（教材 7.1 节。）"),
                c("q17", 4, "xv6 的 sleep 必须在**持锁**状态下调用、且锁会传给 sleep，这是为了什么？",
                  ["保证 wakeup 不会发生在「决定要睡」与「真正睡下」之间（防止丢失唤醒）", "让 sleep 的执行更快", "防止其他进程同时 sleep", "RISC-V 硬件要求"], 0,
                  "不持锁就先睡，wakeup 可能在你上床前已过去；sleep 收到锁后在睡下瞬间释放。这是全课最精妙的协议之一。（教材 7.5 节。）"),
                c("q18", 4, "Lab lock（kalloc/bcache 争用优化）里 bcache 瓶颈的根源是什么？",
                  ["所有 CPU 抢一把全局锁，每次块访问都串行", "块缓冲区太小", "LRU 算法算得太慢", "磁盘读速太慢"], 0,
                  "bcache 的结构本身没错，错在一把大锁：为每个缓冲区一把锁 + 一把时间戳锁，冲突立即缓解。（教材 6.4 节 + Lab lock 思考题。）"),
                c("q19", 3, "xv6 的 wakeup(chan) 唤醒的是谁？",
                  ["所有睡在同一个 chan 上的进程（由调度器逐个拉起）", "只有最近睡下的一个进程", "全部睡眠进程不管睡在哪", "父进程"], 0,
                  "chan 只是一个「会议地址」；wake 侧广播、睡侧醒来后重查条件——和站内 lab-os-core 的 queue_close 一个道理。（教材 7.5 节。）"),
            ],
        },
        {
            "title": "第 5 大题：文件系统与日志（18 分）",
            "intro": "xv6 文件系统参数：BSIZE=1024 字节，直接块号 NDIRECT=12，目录项 struct dirent = inum(2 字节) + name[14]。",
            "questions": [
                t("q20", 3, "xv6 目录项 name 字段最多存多少个字符（不含结尾 \\0）？（十进制）",
                  ["14", "DIRSIZ", "14（DIRSIZ）"], "dirent 16 字节：2 字节 inode 号 + 14 字节名字（DIRSIZ），第 15 字节留给 \\0——路径长于 14 的名字 xv6 不支持。（教材 9.2 节。）"),
                t("q21", 5, f"一个 xv6 文件（12 直接块 + 一层间接块）最大是多少 KB？（十进制）",
                  ["268", "268KB", "268 KB"], f"间接块里存 1024/4 = 256 个块号，共 12 + 256 = 268 块 × 1KB = **{MAX_FILE_KB}KB**（{MAX_FILE_BYTES} 字节）。Lab fs 要你给它加一层二级间接块。（教材 9.5 节、Lab fs。）"),
                c("q22", 4, "xv6 日志（log）机制要解决的正确性问题是什么？",
                  ["崩溃时文件系统更新要么全做、要么全不做（原子性/崩溃恢复）", "多进程同时读写同一文件", "磁盘空间不足", "文件描述符泄漏"], 0,
                  "先写 log 区、commit 后 install 再 trunc；崩溃重启时 recover 按日志重放——讲义 log 一章的完整协议。（教材 10.3 节。）"),
                c("q23", 3, "把新文件写盘时，xv6 里「间接」的磁盘写顺序必须保证什么？",
                  ["先写好被指向的块（如 inode、数据块），再写指向它的块（目录项）", "顺序无所谓，log 会兜底", "先写目录项再写 inode", "只写 log 就够了"], 0,
                  "崩溃恢复的窗口依赖写入顺序：指针指向垃圾是致命的。log 吸收了各处写盘，但 install 也要按序。（教材 10.3–10.4 节。）"),
                c("q24", 3, "路径解析 `namei(\"a/b/c\")` 的过程是？",
                  ["从根目录逐级 dirlookup：每次用路径分量在目录文件里找下一级 inode", "把整条路径哈希后直接查表", "先打开 c 再倒推 b 和 a", "问文件系统守护进程"], 0,
                  "递归 namei/dirlookup——教材 9.2 节把它写得很短，但每一步都是一次「读目录文件、按 dirent 匹配名字」。（站内 lab-util 的 find 是它的用户态孪生。）"),
            ],
        },
        {
            "title": "第 6 大题：缺页处理与综合（18 分）",
            "intro": "",
            "questions": [
                c("q25", 4, "COW（写时复制）fork 的关键机制是什么？",
                  ["父子先共享物理页、PTE 都标只读，谁写谁缺页，处理程序复制那一页再放开写", "fork 时立刻复制全部内存", "子进程写任何页都杀死子进程", "内核为每个页面维护一个全局链表"], 0,
                  "把「复制的代价」推迟到必然要写的那一页；sbrk 全量复制瞬间成为历史。（教材 4.6 节、Lab cow。）"),
                c("q26", 4, "lazy allocation（按需分配）的核心思想是什么？",
                  ["sbrk 只扩大地址空间、不分配物理页，访问到该页缺页时才真的分配", "进程启动时预分配全部内存", "把堆搬到磁盘上", "定期回收未用页"], 0,
                  "malloc 100MB 不必立刻付出 100MB——空间的分配推迟到第一次触碰。mmap 的 lazy 版本同构。（Lab mmap 思考题、教材 4.6 节。）"),
                c("q27", 4, "并发内存 Litmus 测试（线程 1 执行 x=1; r1=y；线程 2 执行 y=1; r2=x）两个 r 都读到 0，这证明了什么？",
                  ["存在内存重排（可见性不保序），需要屏障/原子操作约束顺序", "x 和 y 没有初始化", "线程根本没启动", "编译器优化出了 bug"], 0,
                  "这不是程序员 bug 而是体系结构行为：store buffer 让本核先看到自己的写。seqlock/atomic / barrier 由此而来。（教材 8.3 节「sync」场景。）"),
                c("q28", 3, "xv6 里为避免死锁，锁的持有顺序约定是什么？",
                  ["按全局锁序获取（如先 inode 锁、再 buf 锁），绝不反向", "谁先到谁先拿", "拿不到就睡眠等待", "中断里也照样拿锁"], 0,
                  "循环等待是死锁四条件里最可结构化消除的一个——与 CSAPP 第 25 讲的全序加锁同一条原理。（教材 6.5 节。）"),
                c("q29", 3, "kill 一个正在睡眠等管道数据的进程，xv6 怎么保证它退得掉？",
                  ["sleep 睡在可被 kill 打断的 chan 上，wakeup/killed 检查后返回 -1 走 exit", "直接撤销它的内存", "把它的优先级调到最低", "kill 对睡眠进程无效"], 0,
                  "p->killed 标记 + usertrap/syscall 各处检查；exit 自己释放资源——被杀进程也是「自愿配合」退出的，这正是教材最后一章的主题。（教材 8.4–8.5 节。）"),
            ],
        },
    ],
}

with open(OUT, "w", encoding="utf8") as f:
    json.dump(exam, f, ensure_ascii=False, indent=1)
n = sum(len(s["questions"]) for s in exam["sections"])
pts = sum(q["points"] for s in exam["sections"] for q in s["questions"])
print(f"mit6-s081-final.json 已生成：{len(exam['sections'])} 大题 {n} 题，共 {pts} 分")
