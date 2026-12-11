> 本页讲义由海纳协会依据蒋炎岩老师 2026 春季学期第 8 讲的官方幻灯片（jyywiki.cn，CC BY-NC 4.0）与 B 站课堂录播整理编纂成文；幻灯片为提纲，本页补全了讲解与例子，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## 第 8 讲：终端和 UNIX Shell

### 8.1 从键盘到终端：一段简史

本讲是课程的选学内容（Aside），但「终端」是你每天敲命令的地方，值得一次讲透。键盘的历史比大家想象的长得多：公元前 3 世纪的水压琴（Hydraulis）被视为鼻祖，管风琴沿用了千百年，16 世纪出现了今天键盘乐器的直系前身。打字机把「按键」变成「字模打击色带」：擒纵机构让按键先储能，松开时带着字车走一个字符的距离；1860 年代定型的 QWERTY 键盘，初衷之一竟是降低打字速度。

打字机时代给今天的键盘留下了几件「遗产」。Shift 和 Caps Lock 的本义是让字锤向上移动一段距离、切换字符集。\r（CR，Carriage Return，回车）把打印头移回行首——在 Python 里试 print('Hel\rlo')，会看到 lo 覆盖了 Hel；\n（LF，Line Feed，换行）把纸向上移动一行；UNIX 的 \n 同时包含回车和换行两个动作。Space 和 Backspace 让打印头移动正负一个位置（Backspace 的原始用途是退回去打一个「-」，把错字杠掉）；Tab 跳到下一个制表位（tabstop），实现竖向对齐——所以中文把它译作「制表符」。

电气化带来了电传打字机（Teletypewriter，简称 TTY）：为发电报设计的设备，收发两端同时打印；1920 年代的 Telex 交换网络比计算机更早，使用 5 比特的 Baudot 编码。「在这里敲字、在远处打印」的本领，让它顺理成章地成了计算机的终端。视频终端是下一个里程碑：DEC 公司 1978 年的 VT100 首次完整实现了 ANSI 转义序列，80×24 的字符布局成为事实标准，终端从打字机手里继承了 putchar。能玩的花样越来越多——有了 Unicode，▁▂▃▄▅▆▇█ 这样的方块字符、Powerline 状态栏、终端里的 TUI 应用都成为可能。

### 8.2 终端：操作系统里的对象

作为输入设备，终端把按键变成字节流送进操作系统：按住 Shift 时没有任何数据被送入计算机，只有「Shift + 字母」才真正产生字节；这些原始字节流是可以直接读到的（终端还支持很多配置，例如关闭回显 echo off）。一切都被编码在 ASCII 表里；表外的行为靠转义序列——以 ESC 字节开头的一串字节——来表达。作为输出设备同理：程序打印的字节流由终端解释，普通字符照印，转义序列被解释成移动光标、改变颜色等动作。

伪终端（Pseudo Terminal，PTY）把「终端」从物理设备变成了一对双向管道：主设备（PTY master）连接到终端模拟器，从设备（PTY slave）连接到 shell 或其他程序；用 /dev/ptmx 就能创建一对——你每天看到的 /dev/pts/0 正是这样来的。伪终端「想要多少就有多少」，也催生了 ttyrec/ttyplay 这样的有趣应用：记录所有流出伪终端的字符和时间戳，就能像录屏一样回放一段终端会话。

终端是用户登录的起点。系统启动后，内核拉起 init，init 拉起 getty，getty 打开一个终端等待登录（远程登录则是 sshd fork 出新进程、用 openpty 分配伪终端）；登录成功后，会话的 stdin、stdout、stderr 全部指向分配到的终端，一个会话（session）就此建立，并关联到它的控制终端（controlling terminal）。还有一个容易忽略的事实：read(STDIN_FILENO, ...) 并不会每按一个键就返回——行编辑、退格、回显这些「编辑器」行为是操作系统模拟出来的。终端之上还可以再盖一层文本用户界面（TUI），试试 python3 -m textual。

### 8.3 Ctrl-C 到底发生了什么

终端是一个「多进程」的设备，这和 Windows 的窗口管理器没有本质区别：一个窗口里往往跑着一组进程。于是问题来了：按下 Ctrl-C，到底是如何「关闭程序」的？

终端自己只是个打字机，它只管传输字符：Ctrl-C 产生的不过是 ASCII 表里的 ETX（End of Text，值为 3 的字节），Ctrl-D 是 EOT（End of Transmission，值为 4）；stty -a 能看到这些按键绑定。但操作系统收到了这个字符，就可以对「当前」的进程采取行动。这需要两个机制。第一是信号：进程可以用 sigaction() 注册信号处理程序，操作系统随时中断程序执行、强行跳转到处理程序——这就是为什么有些程序按 Ctrl-C 退不出去：即便是终止信号，程序也可以先执行清理代码再退出。第二是「信号发给谁」：完整的进程树里，有的进程在前台、有的在后台，一个进程还可能同时打开多个终端，Ctrl-C 必须终止所有前台进程，又不能误伤后台进程。UNIX 的答案是在进程号之外再引入两个编号：

- 会话（Session）：子进程继承父进程的会话号；一个会话关联一个控制终端；会话首进程（Leader）退出时，全体进程收到 SIGHUP；
- 进程组（Process Group）：更小的分组；同一时刻一个终端上只有一个前台进程组；操作系统收到 Ctrl-C，向前台进程组的所有进程发送 SIGINT。

配套的 API 有一整排：setsid 和 getsid 创建、查询会话（setsid 会脱离当前控制终端），setpgid 和 getpgid 调整进程组，tcsetpgrp 和 tcgetpgrp 查询、设置「谁是前台」。这套 API 的不优雅是公认的——旁边还站着 uid、effective uid、saved uid 这些更迷惑的概念（Setuid Demystified 一文专门讨论）；任何软件都很难逃脱千疮百孔的设计。

### 8.4 作业控制：终端的「窗口管理」

有了会话和进程组，就能在终端上实现类似窗口管理器的「作业控制」（Job Control）：

- 「最小化」是 Ctrl-Z（SIGTSTP）：默认行为是暂停进程，收到 SIGCONT 后恢复；
- 「切换窗口」是 fg 和 bg 命令：它们通过 tcsetpgrp 把某个进程组提回前台。

为了实现这两颗「窗口栏上的按钮」，UNIX 费了很大的周章——的确不如 tmux 直接管理多个伪终端来得痛快，毕竟发明会话和进程组的年代还没有伪终端。是的，这是历史的糟粕；但它是 POSIX 的一部分，而几乎任何人都无法预知软件的未来。回头看，「把进程绑定到设备」其实并不必要：窗口管理器只需要记住进程组，关掉窗口就杀掉整组进程，一个不留；Android 让每个应用以不同的用户身份运行，「强行停止」就是杀掉该用户的所有进程；Snap 则让程序在 AppArmor、seccomp 和 namespaces 搭起的沙箱里运行。

### 8.5 UNIX Shell：一门编程语言

UNIX 哲学的背后是一门编程语言：UNIX Shell。它是一门基于文本替换的极简语言，只有字符串一种类型；它甚至不做算术（想算数？expr 1 + 2），它做的是「把命令翻译成系统调用」——open、dup、pipe、fork、execve、waitpid，全都是你已经认识的 API。语言的核心构件屈指可数：

- 预处理：$(cmd) 与 <(cmd)，把命令的输出插入命令行；
- 重定向：cmd > file < file 2> /dev/null，把描述符接到文件上；
- 顺序结构：cmd1; cmd2，以及 && 与 ||；
- 管道：cmd1 | cmd2，用一条匿名管道把两个进程接起来。

重定向是怎么实现的？利用子进程继承文件描述符的特性：在父进程里打开文件，到子进程里腾挪：

```c
int fd_in  = open(..., O_RDONLY | O_CLOEXEC);
int fd_out = open(..., O_WRONLY | O_CLOEXEC);

int pid = fork();
if (pid == 0) {
    dup2(fd_in, 0);
    dup2(fd_out, 1);
    execve(...);
} else {
    close(fd_in);
    close(fd_out);
    waitpid(pid, &status, 0);
}
```

管道是同一个模式的推广：shell 先 pipe() 出一对描述符，再 fork 出两个子进程，一个把标准输出接到写口，一个把标准输入接到读口，然后各自 execve 到新命令：

```text
shell: pipe(p)                    p[0]=read end, p[1]=write end
  fork --> child A: close(p[0]); dup2(p[1], 1); execve(cmd1)
  fork --> child B: close(p[1]); dup2(p[0], 0); execve(cmd2)
  parent: close(p[0]); close(p[1]); waitpid(A); waitpid(B)
```

Shell 的设计被 1970 年代的算力、算法和工程能力束缚，后人只好将错就错，于是有了一批著名的怪癖：ls > a.txt | cat 中重定向和管道谁先起作用，bash 和 zsh 的行为是不同的——脚本要老老实实写 #!/bin/bash；文本数据「责任自负」，空格是灾难；sudo echo hello > /etc/a.txt 依然会报权限错误——因为重定向是你的 shell 做的，不是 sudo 做的：

```bash
$ echo hello > /etc/a.txt
bash: /etc/a.txt: Permission denied

$ sudo echo hello > /etc/a.txt
bash: /etc/a.txt: Permission denied
```

### 8.6 零依赖的 Shell 与 Shebang

来自 xv6 的一个例子最能体现「Shell 是内核之外的一层壳」：一个用 -ffreestanding 编译、ld 链接、零库函数依赖的 shell，完全基于系统调用 API 实现，支持重定向与管道（ls > a.txt、ls | wc -l）、后台执行（ls &）和命令组合（(echo a; echo b) | wc -l）。操作系统之上、库函数之下的那个位置，就是 shell 的真实位置。

Shebang 是 UNIX 为「把脚本当可执行文件」准备的机制：以 #! 开头的可执行文件，内核会按第一行指定的解释器和参数去执行，并把脚本文件本身作为参数传入。它从 UNIX 早期沿用至今，是脚本能直接 ./run.sh 的原因。

### 8.7 Takeaways

- 终端是操作系统里的对象：一条字节流、一个可配置的设备；背后是伪终端、会话、进程组、信号四个机制的组合；
- Ctrl-C 只是值为 3 的一个字节，是操作系统把它翻译成发给前台进程组的 SIGINT——「当前进程」由会话和进程组机制定义；
- 作业控制把终端做成了「窗口管理器」；有历史包袱，但它是 POSIX 的一部分，今天依然工作得很好；
- Shell 是一门把命令翻译成系统调用的极简语言；零依赖的 shell 证明：操作系统的 API 与应用程序互相成就、螺旋生长，fork、execve、exit、pipe 这组精简稳定的接口撑起了整个应用世界。

### 8.8 阅读材料

- 手册页 sh(1)（dash：一个高效、简洁、精确的「自然」编程语言）、stty(1)、ascii(7)、signal(7)、pty(7)；
- 课堂演示：python3 -m textual、ttyrec 与 ttyplay；
- 下一站：第 9 讲「C 标准库和实现（一）」，从 FILE 的缓冲区讲起。
