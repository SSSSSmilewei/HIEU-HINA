#!/usr/bin/env python3
"""生成 MIT 6.1810（原 6.S081）课程包 course.json。

数据来源（2026-12 整理）：
- 课程学期：MIT 6.1810 Fall 2024（pdos.csail.mit.edu/6.828/2024/），22 讲 + 9 个实验。
- 教材：xv6 book（riscv-rev4，© Russ Cox、Frans Kaashoek、Robert Morris，MIT 许可），
  站内讲义正文 = 官方英文原文 + 中文翻译（优先采用 FrankZn/xv6-riscv-book-Chinese
  的社区译本，缺口章节与新增段落由海纳协会补译，全部逐段对齐）。
- 视频：2024 课堂录像不对外公开，站内配 2020 年秋 6.S081 公开录像（主题一一对应，
  学习指南里有映射表）：B 站中文配音版（外影译坊 BV1Kcr9YMEFr）+ 官方 YouTube 链接。
- 实验说明：官方 2024 lab 页 + 站内双语指南；lab-util 与 lab-os-core 做成站内 OJ。
- 练手题：改编自 xv6 教材正文与官方实验说明中的问题（origin: official），
  其余为海纳协会自编复习题（origin: review）。

运行：python3 scripts/courses/mit6-s081/build.py
"""
import json
import os

ROOT = os.path.join(os.path.dirname(__file__), "../../../content/courses/mit6-s081")

SITE24 = "https://pdos.csail.mit.edu/6.828/2024"
BILI = "https://www.bilibili.com/video/BV1Kcr9YMEFr"
BOOK_PDF = f"{SITE24}/xv6/book-riscv-rev4.pdf"
BOOK_GH = "https://github.com/mit-pdos/xv6-riscv-book"
BOOK_ZH = "https://github.com/FrankZn/xv6-riscv-book-Chinese"
XV6_SRC = "https://github.com/mit-pdos/xv6-riscv"


def link(kind, label, url):
    return {"kind": kind, "label": label, "url": url}


def video(label, url):
    return {"kind": "video", "label": label, "url": url}


def q_text(qid, prompt, answer, explain, origin="review"):
    return {"id": qid, "type": "text", "prompt": prompt, "answer": answer, "explain": explain, "origin": origin}


def q_choice(qid, prompt, options, answer, explain, origin="review"):
    return {"id": qid, "type": "choice", "prompt": prompt, "options": options, "answer": answer, "explain": explain, "origin": origin}


# ---------------------------------------------------------------- 讲次定义
# (id, 页面 id, 标题, 课时, B站分集(0=无), YouTube id(空=无), 讲义来源说明, 练手题)
LECTURES = [
    ("lec01", "book-01", "第 1 讲：导论与示例", 2, 1, "L6YqHxYHa7A", "xv6 教材第 1 章《操作系统接口》（官方原文 + 中文翻译）", [
        q_text("fork-exec", "改编自官方作业 1 与教材第 1 章。`fork()` 之后父进程和子进程各拿到几份代码与数据？`exec()` 又会替换哪一份？（用「N 份 + 替换当前进程」这类话简答）",
               ["各一份（父子各一份拷贝）；exec 替换当前进程（调用进程）的映像", "各一份"], "fork 把调用进程复制成两个；exec 丢弃当前进程的内存，载入新程序——shell 就靠 fork+exec 组合运行命令。", "official"),
        q_text("syscall-why", "为什么系统调用不能像普通函数调用那样直接 `call` 内核函数？（两个词以内，指缺少什么隔离机制）",
               ["权限", "特权级", "隔离"], "用户态没有特权指令权限；必须靠 ecall 指令陷入内核，由内核代为检查并执行。"),
    ]),
    ("lec02", "lec02", "第 2 讲：xv6 里的 C 语言", 2, 0, "", "站内自编：从 K&R 到 xv6 源码风格（指针、位运算、结构体）", [
        q_text("ptr-decl", "按 K&R 5 章的读法，`int *p[4];` 声明的是什么？（选「数组」或「指针」，再说清元素类型）",
               ["p 是 4 个元素的数组，元素是 int*（指向 int 的指针）", "指针数组"], "`[]` 优先级高于 `*`：先看 p[4]（数组），再看 int*（元素类型）。"),
        q_text("bitwise", "`x & (x - 1)` 把 x 最右边的 1 清零。想判断 x 是不是 2 的幂，这个表达式的结果应该等于几？",
               ["0"], "2 的幂只有一个 1 位；清掉它就归零。xv6 里大量用位运算打包标志位。"),
    ]),
    ("lec03", "book-02", "第 3 讲：操作系统组织与系统调用", 2, 2, "o44d---Dk4o", "xv6 教材第 2 章《操作系统组织》（官方原文 + 中文翻译）", [
        q_text("modes", "CPU 的用户态/管理态（user/supervisor）里，哪些指令只有管理态能执行？举一类（两个词）。",
               ["特权指令", "特权指令（如关中断、访问页表基址寄存器 satp）"], "用户态进程执行特权指令会触发异常——这就是内核保护的底线。"),
        q_text("trapinto", "xv6 用什么指令主动陷入内核？指令名写英文。",
               ["ecall"], "ecall（environment call）把 CPU 升到管理态并跳到内核设置的入口（stvec）。"),
    ]),
    ("lec04", "book-03", "第 4 讲：页表", 3, 3, "f1Hpjty3TT8", "xv6 教材第 3 章《页表》（官方原文 + 中文翻译）", [
        q_text("sv39-levels", "Sv39 有几级页表？每级用掉虚地址里的几位？",
               ["3 级，每级 9 位", "3级9位"], "39 位 VPN 分成 3 段 × 9 位，每级 512 项；剩余 12 位是页内偏移。"),
        q_text("satp", "管理态切换页表的指令/寄存器是什么？（4 个字母）",
               ["satp"], "satp 保存根页表物理页号；写它等于换地址空间——进程切换的核心动作。"),
        q_text("walk-why", "站内 lab-os-core 的 `walk` 函数要你亲手走三级页表。内核为什么不直接用硬件翻译？",
               ["要创建/修改映射（分配页表页、填 PTE），硬件只做只读翻译", "内核要建映射"], "硬件翻译不存在的页会缺页异常；内核的 walk 要能「顺手把缺失的中间页表补出来」（alloc=1）。", "official"),
    ]),
    ("lec05", "book-04", "第 5 讲：系统调用的进入与返回", 3, 5, "T26UuauaxWA", "xv6 教材第 4 章《陷阱与系统调用》（官方原文 + 中文翻译）", [
        q_text("trampoline", "内核把陷入入口的代码放在每个进程地址空间的哪个特殊页？页名两个词（英文）。",
               ["trampoline", "trampoline page", "蹦床页"], "用户页表也要映射 trampoline：因为 ecall 时硬件还在用用户页表，得先有条指令能落到映射好的地方。"),
        q_text("trapyield", "xv6 在陷入内核时把用户寄存器存到哪？（结构体名，4 个字母）",
               ["trapframe"], "trapframe 保存在进程的 trampoline 旁，返回用户态时再逐个恢复。"),
    ]),
    ("lec06", "lec06", "第 6 讲：调用约定与栈帧（RISC-V）", 2, 4, "s-Z5t_yTyTM", "站内自编：RISC-V 调用约定（依据官方 Calling Convention 讲义）", [
        q_text("rv-args", "RISC-V 调用约定里前几个参数放哪几个寄存器？写出 a0 的伙伴们（a 开头，逗号分隔，写 a0–a7 中的前几个）。",
               ["a0, a1, a2, a3, a4, a5, a6, a7", "a0-a7"], "a0–a7 放前 8 个参数，多出的进栈；返回值放 a0（必要时 a1）。"),
        q_text("rv-ra", "函数返回地址放在哪个寄存器？（两个字母）",
               ["ra"], "ra（return address）：call 指令写入、ret 跳回；叶子函数可以不动它。"),
        q_text("rv-callee", "RISC-V 里哪些寄存器是被调方必须保存的？（类别名 + 一个例子，或直接写 s0–s11）",
               ["s0–s11（saved 寄存器）", "s0-s11"], "caller-saved：t 系列与 a 系列；callee-saved：s 系列（含 fp/s0）。"),
    ]),
    ("lec07", "book-05", "第 7 讲：缺页", 3, 7, "KSYO-gTZo0A", "xv6 教材第 5 章《缺页》（官方原文 + 中文翻译）", [
        q_text("cow-idea", "写时复制（copy-on-write）fork 为什么省？用「谁真正写谁才…」补完。",
               ["谁真正写谁才复制（拷贝页）", "写时才复制"], "fork 只复制页表、页标 COW 只读；第一次写触发缺页，内核才复制那一页。"),
        q_text("lazy-why", "Lazy allocation 为什么可行？分配的内存什么时候才真正给？",
               ["真正触碰（访问）时才分配页", "访问时"], "malloc 只记账不映射；访问到未映射页触发缺页，内核此时才 kalloc 并填表。"),
    ]),
    ("lec08", "lec08", "第 8 讲：实验答疑（选学）", 1, 6, "_WWjNIJAfVg", "站内自编：各实验常见卡点汇编", []),
    ("lec09", "book-06", "第 9 讲：设备驱动", 2, 8, "zRnGNndcVEA", "xv6 教材第 6 章《中断与设备驱动》（官方原文 + 中文翻译）", [
        q_text("uart-buffer", "为什么 UART 驱动要维护一个带锁的缓冲区，而不是每次中断直接输出？（两个字）",
               ["中断", "不能睡"], "中断处理上下文不允许睡眠（没有进程上下文可挂起），输出慢设备面前必须缓冲、异步。"),
        q_text("plic", "PLIC 的职责用一句话？（它替 CPU 做了哪件事）",
               ["告诉 CPU 哪个设备在等待、优先响应哪个中断", "中断路由"], "PLIC（Platform-Level Interrupt Controller）聚合各设备中断，向核报告「是谁在等」。"),
    ]),
    ("lec10", "book-07", "第 10 讲：锁", 3, 9, "NGXu3vN7yAk", "xv6 教材第 7 章《锁》（官方原文 + 中文翻译）", [
        q_text("spin-why", "自旋锁为什么不允许持锁睡眠？（说「睡眠会让谁等」）",
               ["睡眠后其他进程会自旋占着 CPU 等一个不运行的持有者", "别的等锁者空转"], "持锁者睡眠 → 等锁者死转 → 唤醒它的机会也没有——所以 xv6 规定持自旋锁不得睡眠。"),
        q_text("lock-order", "避免死锁最实用的纪律是什么？（按什么加锁）",
               ["固定顺序加锁", "按全局顺序"], "给所有锁定一个顺序、任何代码按序获取，破坏「循环等待」条件。", "official"),
    ]),
    ("lec11", "book-08", "第 11 讲：调度", 3, 10, "vsgrTHY5tkg", "xv6 教材第 8 章《调度》（官方原文 + 中文翻译）", [
        q_text("swtch", "xv6 线程切换的核心函数叫什么？它切的是哪些东西？（函数名 + 一句话）",
               ["swtch（切换保存/恢复被调用者保存的寄存器与栈指针）", "swtch"], "swtch 只换 callee-saved 寄存器和 sp——一换栈，世界就换了一个线程。"),
        q_text("yield-why", "xv6 用时间片定时强制让出 CPU。哪个机制触发的 yield？（中文三个字）",
               ["时钟中断", "定时器中断"], "时钟中断 → usertrap/yield → 调度器挑下一个进程。"),
    ]),
    ("lec12", "book-09", "第 12 讲：协调（睡眠与唤醒）", 3, 12, "gP67sJ4PTnc", "xv6 教材第 9 章《睡眠与唤醒》（官方原文 + 中文翻译）", [
        q_text("lostwakeup", "「丢失唤醒」为什么发生？（谁在谁之前做了什么）",
               ["检查条件之后、睡眠之前，别的线程改了条件并发出了唤醒——睡下就再也等不到了", "先检查后睡，中间被改"], "所以 sleep 必须与「检查条件」在同一把锁内原子进行。", "official"),
        q_text("condvar", "sleep/wakeup 的核心不变式：睡眠者与唤醒者必须共享什么？（一个字）",
               ["锁"], "同一把锁保证「检查 + 睡眠」原子；唤醒者在锁内改条件，睡眠者在锁释放后才真正睡。"),
    ]),
    ("lec13", "book-10", "第 13 讲：文件系统", 3, 13, "ADzLv1nRtR8", "xv6 教材第 10 章《文件系统》（官方原文 + 中文翻译）", [
        q_text("inode-vs-dinode", "inode 与 dinode 的区别？一句话。",
               ["dinode 是磁盘上的静态结构，inode 是内存里的活动副本（带引用计数）", "dinode 在磁盘"], "内存 inode 每个对应一个磁盘 dinode，离开内存时同步写回。"),
        q_text("bcache-why", "块缓存（bio.c）为什么逐块持有自己的睡眠锁而不是一把大锁？（两个字，说并发损失的原因也行）",
               ["并发", "一把大锁串行化"], "按块加锁让不同块的读写互不阻塞——lab-os-core 的 bcache 题就是把这个结构单独抽出来写。"),
    ]),
    ("lec14", "book-11", "第 14 讲：崩溃恢复", 3, 14, "7Hk2dIorDkk", "xv6 教材第 11 章《日志》（官方原文 + 中文翻译）", [
        q_text("log-why", "日志解决崩溃一致性的思路：磁盘上先写什么、再写什么？（「先写 N 再写 T」格式）",
               ["先写日志区，再写真正位置，最后标记完成", "先写日志再写原位"], "先 log write 再 commit 标记，最后 install；崩溃后重放完成的部分。"),
        q_text("log-absorb", "xv6 的 log 写为什么要把多次改动「打包成一次事务」？（两个词：摊薄谁的开销）",
               ["摊薄磁盘往返开销", "批量"], "把多块的修改合成一次 begin_op/end_op 提交，既省旋转磁盘的查找，也保证多步改动的原子性。"),
    ]),
    ("lec15", "lec15", "第 15 讲：文件系统性能与快速崩溃恢复（论文导读）", 2, 15, "CmDcf6rjFb4", "站内自编：Journaling the Linux ext2fs Filesystem（1998）论文导读", []),
    ("lec16", "lec16", "第 16 讲：应用程序视角的虚拟内存（论文导读）", 2, 16, "YNQghIvk0jc", "站内自编：Virtual Memory Primitives for User Programs（1991）论文导读", []),
    ("lec17", "lec17", "第 17 讲：操作系统组织：微内核研究（论文导读）", 2, 17, "dM9PLdaTpnA", "站内自编：The Performance of micro-Kernel-Based Systems（1997）论文导读", []),
    ("lec18", "lec18", "第 18 讲：虚拟机（论文导读）", 2, 18, "R8obXHAIPY0", "站内自编：Dune: Safe User-level Access to Privileged CPU Features（2012）论文导读", []),
    ("lec19", "lec19", "第 19 讲：内核与高级语言（论文导读）", 2, 19, "AAtXWGwxI9k", "站内自编：Biscuit / RedLeaf 论文导读", []),
    ("lec20", "lec20", "第 20 讲：网络（论文导读）", 2, 20, "Fcjychg4Tvk", "站内自编：Receive Livelock（1996）论文导读", []),
    ("lec21", "lec21", "第 21 讲：Meltdown（论文导读）", 2, 21, "WpKVr3p5rjE", "站内自编：Meltdown（2018）论文导读", []),
    ("lec22", "lec22", "第 22 讲：多核可扩展性与 RCU（论文导读）", 2, 22, "KUwyCGMTeq8", "站内自编：RCU（2013）论文导读", []),
]

# ---------------------------------------------------------------- 实验定义
# (id, 标题, 课时, 页面标题, 额外 links, 练手题)
LABS = [
    ("lab-util", "实验 1：Unix 工具（站内判题）", 6, "实验说明：pingpong、primes、find、xargs", [
        link("labs", "官方实验说明（2024，英文）", f"{SITE24}/labs/util.html"),
        link("labs", "官方实验指南：Git 与调试方法（guidance）", f"{SITE24}/labs/guidance.html"),
    ], [
        q_text("util-primes", "官方 primes 的管道筛法里，每个进程把「本进程的素数」打印后，把剩下不能整除的数继续往下游写。第一个写出素数 2 的进程退出前要做什么收尾？（两个字）",
               ["关写端", "关闭写端"], "父进程先关掉自己那端的写端（close(p[1])），下游 read 才能读到 EOF 结束退出——不关写端会永远阻塞。", "official"),
    ]),
    ("lab-syscall", "实验 2：系统调用（站内指南 + 本地实验）", 8, "实验指南：trace 与 sysinfo", [
        link("labs", "官方实验说明（2024，英文）", f"{SITE24}/labs/syscall.html"),
        link("repo", "xv6 源码 kernel/sysproc.c（GitHub）", f"{XV6_SRC}/blob/riscv/kernel/sysproc.c"),
    ], [
        q_text("syscall-argraw", "官方要求从 `argraw` 取系统调用参数而不是直接用寄存器。系统调用的参数是用户传来的，直接信会有什么问题？（两个字）",
               ["校验", "没校验"], "用户可传任意值（含坏指针），内核必须逐个校验——教材 1.9 节的教训。", "official"),
    ]),
    ("lab-pgtbl", "实验 3：页表（站内指南 + 本地实验）", 8, "实验指南：读懂用户页表、USYSCALL 与 2MB 大页", [
        link("labs", "官方实验说明（2024，英文）", f"{SITE24}/labs/pgtbl.html"),
        link("repo", "xv6 源码 kernel/vm.c（GitHub）", f"{XV6_SRC}/blob/riscv/kernel/vm.c"),
    ], [
        q_text("pgtbl-pte", "PTE 里 PTE_V 位没置的页表项代表什么？",
               ["该虚页未映射，访问会缺页", "未映射"], "walk 遇到 invalid 的 PTE 且 alloc=0 就返回 0；alloc=1 则新分配一页填上。", "official"),
    ]),
    ("lab-os-core", "实验：内核核心数据结构（站内判题：walk、kalloc、bcache）", 6, "实验说明：把 xv6 的核心结构拆出来亲手写", [], []),
    ("lab-traps", "实验 4：陷阱（站内指南 + 本地实验）", 8, "实验指南：RISC-V 汇编、backtrace 与 alarm", [
        link("labs", "官方实验说明（2024，英文）", f"{SITE24}/labs/traps.html"),
        link("repo", "xv6 源码 kernel/trap.c（GitHub）", f"{XV6_SRC}/blob/riscv/kernel/trap.c"),
    ], [
        q_text("traps-sret", "从内核返回用户态的核心指令是什么？它和 sret 语义有什么联系？",
               ["sret（userret 跳到 trampoline 用它回用户态，恢复 sepc）", "sret"], "sret 把 sepc 写回 pc 并降到用户态（sstatus 处理位）；trampoline 里一跳完就回用户了。", "official"),
    ]),
    ("lab-cow", "实验 5：写时复制（站内指南 + 本地实验）", 8, "实验指南：COW fork 的引用计数", [
        link("labs", "官方实验说明（2024，英文）", f"{SITE24}/labs/cow.html"),
        link("repo", "xv6 源码 kernel/kalloc.c（GitHub）", f"{XV6_SRC}/blob/riscv/kernel/kalloc.c"),
    ], [
        q_text("cow-refcount", "官方提示：COW 页的引用计数什么时候增加？（两个字以内回答「fork 时」）",
               ["fork 时", "映射时"], "fork 复制页表时对每个映射页 ref++；缺页处理中复制后 ref--，归零才能 kfree。", "official"),
    ]),
    ("lab-net", "实验 6：网络栈（站内指南 + 本地实验）", 8, "实验指南：E1000 网卡驱动与 UDP 接收", [
        link("labs", "官方实验说明（2024，英文）", f"{SITE24}/labs/net.html"),
        link("repo", "xv6 源码 kernel/net.c（GitHub）", f"{XV6_SRC}/blob/riscv/kernel/net.c"),
    ], []),
    ("lab-lock", "实验 7：并行与锁（站内指南 + 本地实验）", 6, "实验指南：kalloc/bcache 的锁竞争", [
        link("labs", "官方实验说明（2024，英文）", f"{SITE24}/labs/lock.html"),
        link("repo", "xv6 源码 kernel/bio.c（GitHub）", f"{XV6_SRC}/blob/riscv/kernel/bio.c"),
    ], [
        q_text("lock-kalloc", "官方 kalloc 的锁竞争问题：全局一把锁在多核下为什么慢？（两个字）",
               ["争用", "串行"], "所有核抢一把锁互相自旋；改成每 CPU 一张空闲表（用 steals 逻辑跨表偷页）把竞争摊薄。", "official"),
    ]),
    ("lab-fs", "实验 8：文件系统（站内指南 + 本地实验）", 8, "实验指南：大文件与符号链接", [
        link("labs", "官方实验说明（2024，英文）", f"{SITE24}/labs/fs.html"),
        link("repo", "xv6 源码 kernel/fs.c（GitHub）", f"{XV6_SRC}/blob/riscv/kernel/fs.c"),
    ], []),
    ("lab-mmap", "实验 9：内存映射（站内指南 + 本地实验）", 6, "实验指南：mmap 系统调用", [
        link("labs", "官方实验说明（2024，英文）", f"{SITE24}/labs/mmap.html"),
        link("repo", "xv6 源码 kernel/sysfile.c（GitHub）", f"{XV6_SRC}/blob/riscv/kernel/sysfile.c"),
    ], []),
]

LAB_BY_ID = {spec[0]: spec for spec in LABS}


def lecture_item(spec):
    lid, page, title, periods, part, yt, src, practice = spec
    videos = []
    if part:
        videos.append(video("哔哩哔哩：中文配音（2020 年秋 6.S081 录像）", f"{BILI}?p={part}"))
    if yt:
        videos.append(video("YouTube：官方录像（2020 年秋）", f"https://youtu.be/{yt}"))
    return {
        "id": lid,
        "kind": "lecture",
        "title": title,
        "periods": periods,
        "pages": [{"id": page, "title": "讲义"}],
        "videos": videos,
        "links": [
            link("notes", f"讲义来源：{src}", BOOK_PDF),
        ],
        "practice": practice,
    }


def lab_item(lid):
    _, title, periods, page_title, extra_links, practice = LAB_BY_ID[lid]
    links = list(extra_links) + [link("website", "MIT 6.1810 官方实验总览（2024）", f"{SITE24}/schedule.html")]
    return {
        "id": lid,
        "kind": "lab",
        "title": title,
        "periods": periods,
        "pages": [{"id": lid, "title": page_title}],
        "videos": [],
        "links": links,
        "practice": practice,
    }


MODULES = [
    {"id": "start", "title": "开始之前", "items": [
        {
            "id": "guide",
            "kind": "reading",
            "title": "学习指南：这门课怎么学",
            "periods": 1,
            "pages": [{"id": "guide", "title": "学习指南"}],
            "videos": [],
            "links": [
                link("website", "MIT 6.1810 官网（最新学期）", "https://pdos.csail.mit.edu/6.1810/"),
                link("website", "2024 秋课程表（站内课程按这学期整理）", f"{SITE24}/schedule.html"),
                link("textbook", "xv6 教材 PDF（rev4，MIT 许可）", BOOK_PDF),
                link("translation", "xv6 教材中文翻译（FrankZn，社区版）", BOOK_ZH),
                link("translation", "课程视频翻译文档（gitbook，社区版）", "https://mit-public-courses-cn-translatio.gitbook.io/mit6-s081/"),
            ],
            "practice": [],
        },
    ]},
    {"id": "w1", "title": "第 1 周：进入 xv6", "items": [
        lecture_item(LECTURES[0]),
        lab_item("lab-util"),
    ]},
    {"id": "w2", "title": "第 2 周：xv6 里的 C 与系统调用", "items": [
        lecture_item(LECTURES[1]),
        lecture_item(LECTURES[2]),
        lab_item("lab-syscall"),
    ]},
    {"id": "w3", "title": "第 3 周：页表与陷入", "items": [
        lecture_item(LECTURES[3]),
        lecture_item(LECTURES[4]),
        lab_item("lab-pgtbl"),
        lab_item("lab-os-core"),
    ]},
    {"id": "w4", "title": "第 4 周：调用约定与缺页", "items": [
        lecture_item(LECTURES[5]),
        lecture_item(LECTURES[6]),
        lab_item("lab-traps"),
    ]},
    {"id": "w5", "title": "第 5 周：设备驱动与写时复制", "items": [
        lecture_item(LECTURES[7]),
        lecture_item(LECTURES[8]),
        lab_item("lab-cow"),
    ]},
    {"id": "w6", "title": "第 6 周：锁与调度", "items": [
        lecture_item(LECTURES[9]),
        lecture_item(LECTURES[10]),
    ]},
    {"id": "w7", "title": "第 7 周：协调", "items": [
        lecture_item(LECTURES[11]),
    ]},
    {"id": "w8", "title": "第 8 周：文件系统", "items": [
        lecture_item(LECTURES[12]),
        lab_item("lab-net"),
    ]},
    {"id": "w9", "title": "第 9 周：崩溃恢复与性能", "items": [
        lecture_item(LECTURES[13]),
        lecture_item(LECTURES[14]),
    ]},
    {"id": "w10", "title": "第 10 周：并行实验周", "items": [
        lab_item("lab-lock"),
    ]},
    {"id": "w11", "title": "第 11 周：应用视角的虚拟内存", "items": [
        lecture_item(LECTURES[15]),
        lab_item("lab-fs"),
    ]},
    {"id": "w12", "title": "第 12 周：虚拟机研究前沿", "items": [
        lecture_item(LECTURES[16]),
        lecture_item(LECTURES[17]),
        lab_item("lab-mmap"),
    ]},
    {"id": "w13", "title": "第 13 周：内核与高级语言", "items": [
        lecture_item(LECTURES[18]),
    ]},
    {"id": "w14", "title": "第 14 周：网络", "items": [
        lecture_item(LECTURES[19]),
    ]},
    {"id": "w15", "title": "第 15 周：前沿专题", "items": [
        lecture_item(LECTURES[20]),
        lecture_item(LECTURES[21]),
    ]},
    {"id": "assessment", "title": "考核", "items": [
        {
            "id": "exam-final",
            "kind": "exam",
            "title": "期末测验（改编自 MIT 6.1810/6.S081 往年 quiz）",
            "periods": 3,
            "pages": [{"id": "exam-final", "title": "考核说明"}],
            "videos": [],
            "links": [
                link("exams", "MIT 6.1810 往年 quiz（官方）", f"{SITE24}/quiz.html"),
            ],
            "practice": [],
        },
    ]},
]

COURSE = {
    "format": "hiana-course@1",
    "slug": "mit6-s081",
    "title": "MIT 6.1810（原 6.S081）：操作系统工程（Operating System Engineering）",
    "titleEn": "Operating System Engineering (MIT 6.1810, formerly 6.S081)",
    "category": "操作系统",
    "provider": "Massachusetts Institute of Technology（麻省理工学院）",
    "instructors": ["Frans Kaashoek", "Robert Morris"],
    "language": "C、RISC-V 汇编",
    "prerequisites": "扎实的 C 语言功底（指针、结构体、位运算），最好先修过计算机系统基础（如 CSAPP 或 CS61C）",
    "difficulty": 5,
    "hours": "约 150 小时",
    "mapBiome": "autumn",
    "summary": "MIT PDOS 实验室的名课：跟着教学操作系统 xv6 逐周拆开操作系统——系统调用、页表、陷阱、中断、锁、调度、文件系统，一周一个 lab 在真内核上动刀。站内讲义是 xv6 官方教材（MIT 许可）的英文原文与中文翻译逐段对照，lab-util 与内核核心数据结构实验可以直接在网页里写、判题。",
    "tags": ["xv6", "操作系统", "RISC-V", "系统编程"],
    "license": "xv6 教材 © Russ Cox、Frans Kaashoek、Robert Morris（MIT），英文原文来自 mit-pdos/xv6-riscv-book（MIT 许可）；中文翻译优先采用 FrankZn/xv6-riscv-book-Chinese（社区非官方译本），缺口章节由海纳协会补译，均为非官方翻译、仅限本校非商业学习交流使用，版权归原作者所有。课程安排与实验说明 © MIT 6.1810 课程组（pdos.csail.mit.edu/6.828/2024/）；视频 © MIT（2020 年秋 6.S081 录像），B 站中文配音版为社区搬运。",
    "intro": {
        "community": "这门课自 2022 年秋季学期起，课程编号由 6.S081 变更为 6.1810，课程内容保持不变。\n\n麻省理工学院大名鼎鼎的 PDOS 实验室开设的面向 MIT 本科生的操作系统课程。开设这门课的教授之一——Robert Morris 教授曾是一位顶尖黑客，世界上第一个蠕虫病毒 Morris 就是出自他之手。\n\n这门课的前身是 MIT 著名的课程 6.828，MIT 的几位教授为了这门课曾专门开发了一个基于 x86 的教学用操作系统 JOS。随着 RISC-V 的横空出世，几位教授又基于 RISC-V 开发了新的教学用操作系统 xv6，并开设了这门课。学生不需要纠结于众多 x86 为兼容而遗留下的复杂机制，而可以专注于操作系统层面的开发。\n\n几位教授还专门写了配套教材，详细讲解 xv6 的设计思想和实现细节。每周都会有一个 lab，让你在 xv6 上增加新的机制和特性，非常注重动手能力的培养。整个学期一共有 9 个 lab，而且所有 lab 都有完善的测试框架。课程后半程讲授操作系统领域的多篇经典论文，涉及文件系统、崩溃恢复、网络、虚拟化、安全等主题。",
        "communitySource": {"kind": "website", "label": "csdiy.wiki", "url": "https://csdiy.wiki/%E6%93%8D%E4%BD%9C%E7%B3%BB%E7%BB%9F/MIT6.S081/"},
        "official": "操作系统工程课程（Operating System Engineering，课程编号 6.1810，原 6.S081）。课程以 MIT 自研的教学操作系统 xv6 为核心，讲授操作系统的基本设计与实现：系统调用、进程与隔离、页表、陷阱与中断、锁与并行、调度、协调（睡眠/唤醒）、文件系统与崩溃恢复、网络与虚拟内存应用，后半学期研读操作系统领域的经典论文。每个实验都要求学生在真实的 xv6 内核上动手扩展机制，全程有自动测试评分。",
        "officialSource": {"kind": "website", "label": "pdos.csail.mit.edu/6.828/2024", "url": f"{SITE24}/schedule.html"},
    },
    "links": [
        link("website", "MIT 6.1810 官网（最新学期入口）", "https://pdos.csail.mit.edu/6.1810/"),
        link("website", "2024 秋课程表（站内课程按这学期整理）", f"{SITE24}/schedule.html"),
        link("textbook", "xv6 教材 PDF（rev4，MIT 许可）", BOOK_PDF),
        link("translation", "xv6 教材英文源码（GitHub，MIT 许可）", BOOK_GH),
        link("translation", "xv6 教材中文翻译（FrankZn，社区版）", BOOK_ZH),
        link("repo", "xv6-riscv 源码（GitHub，MIT 许可）", XV6_SRC),
        link("video", "B 站：中文配音全套（2020 年秋录像，23 集）", BILI),
        link("translation", "课程视频翻译文档（gitbook，社区版）", "https://mit-public-courses-cn-translatio.gitbook.io/mit6-s081/"),
        link("assignments", "官方实验总览（util、syscall、pgtbl、traps、cow、net、lock、fs、mmap）", f"{SITE24}/labs/guidance.html"),
    ],
    "modules": MODULES,
}

if __name__ == "__main__":
    os.makedirs(ROOT, exist_ok=True)
    with open(os.path.join(ROOT, "course.json"), "w", encoding="utf-8") as f:
        json.dump(COURSE, f, ensure_ascii=False, indent=1)
    items = sum(len(m["items"]) for m in MODULES)
    print(f"course.json 已生成：{len(MODULES)} 个模块、{items} 个条目、22 讲、10 个实验")
