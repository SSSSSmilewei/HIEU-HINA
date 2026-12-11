> 本页讲义由海纳协会依据蒋炎岩老师 2026 春季学期第 12 讲的官方幻灯片（jyywiki.cn，CC BY-NC 4.0）与 B 站课堂录播整理编纂成文；幻灯片为提纲，本页补全了讲解与例子，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## 第 12 讲：从零开始构建 Linux 应用世界

本讲是「虚拟化」主线的收束，也是一次 Hacking Day：我们把前十一讲积攒的概念——execve、ELF、动态链接、初始状态——放到一个宏大的问题里检验：Linux 的应用世界是怎么从零「长」出来的？答案分三层：历史层（UNIX 如何演化为 Linux）、机制层（initramfs 与第一个进程）、生态层（包管理与应用发行）。看完这一讲，「操作系统 = 对象 + API」这句话应当在你脑中长出完整的图景。

### 12.1 复习：链接和加载，本质是 execve 的行为

上一讲讲完链接和加载，先做一个收束：**加载一个可执行文件，本质上是 execve 系统调用的行为**。execve 做了什么？

- 继承一部分旧状态：打开的文件描述符、信号处理函数等（这解释了 shell 里重定向为什么能传给子进程）；
- 丢弃其余全部状态：地址空间、全部内存数据——旧的「状态机」就此消失；
- 读入 ELF 文件：解析它的每一个 PT_LOAD、PT_GNU_STACK、PT_TLS 段，把 INTERP 指定的动态链接器（ld-linux.so 或 musl 的 loader）也映射进来；
- 构造新状态机的初始状态：栈上摆好 argc、argv、envp、auxv，寄存器指向 INTERP 的入口点。

```text
execve(path, argv, envp)
  -> old state machine is destroyed
  -> ELF segments are mapped into memory
  -> SP points to [argc, argv, 0, envp, 0, auxv]
  -> PC = ELF entry (usually the interpreter's)
```

把「加载」想成 execve 的一部分，你就能预测各种行为：为什么 `#!`（shebang）脚本也能执行——内核发现文件头两个字节是 `#!`，就把解释器路径取出来，把脚本作为参数传给它；为什么静态链接的程序不依赖 ld-linux.so——没有 INTERP 段，入口点就是程序的 `_start`。加上对 libc 行为的了解，你对「程序在操作系统上如何开始运行」的理解，就已经超过了大多数教科书。

### 12.2 见证历史：从 UNIX 到 Linux

要理解今天的 Linux 应用世界，得先看它是怎么来的。Dennis Ritchie 在《The Evolution of the UNIX Time-Sharing System》里记录了最早的 UNIX：**连 fork() 都没有**——shell 关掉所有打开的文件，给 0、1 两个描述符重新打开终端，读一行命令，就把程序加载进内存并跳转执行（相当于 exec）；进程退出时，再把自己重新加载成 shell。「一切都从简陋开始，然后持续改进」——Takeaway 是：不要害怕「不好」，大胆去做。

第二站是 Minix。Andrew Tanenbaum 的三版 Minix 分别对应三个时代：Minix1（1987）兼容 UNIX v7，是 Linus 写 Linux 时的起点；Minix2（1997）兼容 POSIX 并随书附源码；Minix3（2006）全功能、模块化，一度是世界上装机体量最大的操作系统（藏在 Intel ME 里）。1991 年 8 月 25 日，21 岁的 Linus Torvalds 在 comp.os.minix（相当于当年的「贴吧」）发帖：

```text
Hello, everybody out there using minix -
I'm doing a (free) operating system (just a hobby,
won't be big and professional like gnu) for 386(486) AT clones.
```

翻译成今天的语言就是：「我写了个加强版的课程 OJLab，现在与大家分享。」它依赖 Minix 的工具链、跑着 GNU 的 gcc 和 bash——自由软件社区已经在那里等着了。后来的故事大家都熟悉：Tanenbaum 批评它的宏内核设计「太落后」，Linus 完全不服气；已经拿了图灵奖的 Ken Thompson 还在新闻组里认真回帖。Linux 2.0 引入多处理器支持时还带着大内核锁（内核不能并行），2.4 才允许内核并行，2002 年引入 RCU 无锁同步，2003 年 2.6 发布后随云计算起飞。「时代成就的英雄」——同样的故事在个人电脑（Fire in the Valley）、在 AI（AlexNet 的作者当年还在抱怨 CUDA 编程模型反人类，而 NVIDIA 如今是市值最高的公司之一）反复发生。理解这一点，你对「技术浪潮」的判断会比背年份的人更准。

### 12.3 创造世界：initramfs 与第一个进程

现在回答本讲的核心问题：**按下电源之后，Linux 的应用世界从哪里开始？**计算机系统的初始状态由 CPU Reset（手册指定的行为）开始，运行固件（Firmware）加载操作系统；操作系统完成最小初始化后，执行一次 execve 启动第一个进程，从此变成「服务的提供者」。这个第一个进程在哪里、做什么？

Linux 的答案是一个「内存里的根文件系统」：initramfs（init RAM File System）。内核启动时把它整体展开到内存中，然后按 `/sbin/init`、`/etc/init`、`/bin/init`、`/bin/sh` 的顺序逐个尝试 execve；成功者的可执行文件就来自 initramfs。我们完全可以构建一个「只有一个 init 文件」的 Linux——但要注意两个细节：内核还会自动创建 `/dev/console`，给 stdin/stdout/stderr 一个着落；initramfs 里可以放任意的数据：应用程序、内核模块（驱动）、脚本……

```bash
# unpack the current system's initramfs and take a look
mkdir /tmp/initramfs && cd /tmp/initramfs
zcat /boot/initrd.img-$(uname -r) | cpio -idmv
ls -la    # this tiny world once booted your entire machine
```

initramfs 并不是我们日常「看到」的 Linux。真正的启动分两级：第一级在 initramfs 里加载磁盘、网卡等驱动，挂载真正的根文件系统（依据 /proc/cmdline 启动参数与 /etc/fstab）；第二级用 `pivot_root` 系统调用换根，把控制权交给真正的发行版 init（systemd）——驱动加载、NetworkManager、tty 字体变化，都是 switch_root 之后 systemd 拉起来的。

```c
int pivot_root(const char *new_root, const char *put_old);
```

这个系统调用把调用进程的根挂载点换成 new_root、旧根挪到 put_old——「mount namespace 里的世界切换」。想一想第一个进程的意义：它是操作系统世界里所有其他进程的祖先，execve 一个用户态程序之后，内核退居幕后，从此系统里发生的一切都是「应用 + 系统调用」的故事。到这里，「应用视角的操作系统」闭环了：

| 一类对象 | 代表 API |
| --- | --- |
| 进程管理 | fork, execve, exit, waitpid, getpid |
| 操作系统对象访问 | open, close, read, write, pipe, mount, stat, socket |
| 地址空间管理 | mmap, munmap, mprotect, msync |
| 其他机制 | pivot_root, chmod, chown, uname |

procfs、devfs 这些「操作系统状态文件」，也都是系统调用创建和管理的对象。在 Linux API 之上，没有什么东西是不能做的。

### 12.4 应用生态：繁荣的根基

操作系统的繁荣从来不是内核单打独斗，而是**生态**：厂商和个人每天都在发布新应用，操作系统需要一套核心工具集支撑它们——运行库、coreutils、安装工具、系统管理工具。前互联网时代靠软盘光盘发行（DOS/Windows 95 双击安装、输入 CD-Key），进入互联网时代后，AppStore、apt、rpm、PyPI、npm、HuggingFace 把「发布—安装」变成了网络服务。

Debian 是教科书级的例子。它的使命宣言直白：「我们要创造一个完全自由的操作系统，对所有人可用」——这里的 free 指软件自由。1998 年的 apt（Advanced Packaging Tool）是跨时代的设计：`apt-get install firefox` 一行命令解决依赖、下载、校验、安装。deb 包本质上是一个压缩包：control.tar.xz 里有 control 文件（Package、Version、Depends、Maintainer 等元数据），data.tar.xz 里是实际按绝对路径存放的文件；dpkg 负责安装——而 dpkg 自己也只是操作系统上的一个普通程序，用系统调用完成「安装」这件事。

安装的生命周期（Preinstall → Unpack → Configure → Triggers → Postinstall）也值得记一笔：**它给了包管理器在安装前后执行任意代码的能力**。最近的真实事件：周下载量超过 3 亿次的 npm 包 axios 被投毒，攻击面正是 postinstall hook——供应链安全不是理论威胁。你在 `.shadow` 里保留实验证据、在 git 里保留提交历史，其实都在沿用同一个思想：**可追溯性是系统的免疫系统**。

站在 AI 时代回看，应用生态正在再次变形：开发者依然是生态的关键，但「合格的开发者太少了」；应用程序会退化为「工具」和「服务」吗？GUI 会不复存在吗（A2UI：Agent 驱动界面的协议已经在路上）？这些问题的答案，将决定下一代操作系统课程的形态。

### 12.5 Takeaways

- 加载可执行文件是 execve 的行为：继承 fd 与信号处理、重建地址空间、构造 argc/argv/envp/auxv 初始栈；shebang 是内核对脚本的一个特判；
- UNIX→Minix→Linux 的历史：一切伟大的系统都从简陋开始，「不要害怕不好，大胆去做」；
- initramfs 是进程运行的初始状态：内核在内存里展开一个最小文件系统、execve 第一个进程；pivot_root 完成到真实根文件系统的切换；
- 应用生态靠包管理繁荣：deb 的结构、安装生命周期与供应链安全，都是「对象 + API」之上的故事；
- 在 Linux API 之上，没有什么不能做。

### 12.6 阅读材料

- OSTEP 第 13–14 章（进程 API 与 execve 的语义细节）；
- Dennis Ritchie, The Evolution of the UNIX Time-Sharing System；
- The kernel's command-line parameters（Linux 文档，man 7 bootparam）；
- Linus Torvalds, Just for Fun（书）；
- 本站第 11 讲（链接和加载）与第 5 讲（程序和进程）。