> 本页讲义由海纳协会依据蒋炎岩老师 2026 春季学期第 7 讲的官方幻灯片（jyywiki.cn，CC BY-NC 4.0）与 B 站课堂录播整理编纂成文；幻灯片为提纲，本页补全了讲解与例子，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## 第 7 讲：访问操作系统对象

### 7.1 操作系统里还有别的对象

复习前两讲：进程是一个「封闭的世界」——加载了一个程序之后，寄存器和内存是程序「自己的」，除此之外的一切都要通过系统调用访问。我们已经见过两组 API：进程管理（spawn、fork、execve、exit）和内存管理（mmap、munmap、mprotect）。但操作系统里显然还有其他对象——文件、设备、网络连接、其他进程……它们同样需要一套 API 来访问。这正是本讲的主题。

程序员想的是「请操作系统帮我做一件事」：读取一个网络请求、写入一个文件、和另一个进程通信……本质上都是「访问操作系统中的对象」：

```text
Path("/proc/1234/maps").read_text()
GetMemoryMap(pid)
ReadProcessMemory(pid, addr, buf, size)
```

操作系统设计者想的是「提供一套简单、稳定的通用 API」：一个能支撑二次开发的抽象层。两种思路的代表分别是 UNIX 和 Windows：Windows 的哲学是「开发者要什么我就给什么」，于是有了 CreateFileW、WriteFile、SetFilePointerEx、OpenProcess、VirtualQueryEx、K32EnumProcessModulesEx、ReadProcessMemory……每个需求一个专用 API；UNIX 的回答则是本讲的标题。

这里有一道值得停下来想想的思考题：同样是「查看进程 1234 的内存映射」，Windows 提供 GetMemoryMap 这样的「快照 API」——调用一次，拿回一个填充好的结构体；UNIX 却把 /proc/1234/maps 做成一个文件——open、read、close，与读普通文本没有任何区别。快照 API 直白高效，但每种需求都要操作系统设计一套参数和结构体；文件接口慢一步，却能立刻用 cat、grep、awk 或任何编程语言处理，接口本身千年不变。哪种设计更容易被脚本组合出新玩法？哪种更容易长出生态？带着这个问题读下去，下一讲的 shell 会给出它的一半答案。

### 7.2 Everything is a File

先退一步问：什么是文件？一个小学电脑课就学过的概念——一个有名字的数据对象、一个字节序列，可以对任意位置读取或写入。这个抽象普适得惊人：一个正在向你发送数据的服务器连接、连接到系统的打印机、终端和显卡，一把锁、一个管道……都可以「假装自己是文件」，用同一套 API 读写。最后用「目录」来管理名字——操作系统内部甚至可以直接用一个「路径到字节串」的字典来实现整个文件系统。

文件系统强大到可以构建任何信息系统。以课程网站的提交系统为例：提交被保存到 /var/www/filerecv，评测完毕后生成一个 .result 文件，页面刷新时遍历目录树即可。为什么不用数据库？目录树可以直接 cat、grep、ls、tar，便于人工调试和整体备份；存储不做解释、只做搬运，每个「信息」都能用现成的工具流处理。在 Agentic AI 时代甚至可以让大模型把基于文件系统的实现翻译成数据库实现，并自动证明两者的语义等价。

UNIX 世界为此立了规矩。FHS（Filesystem Hierarchy Standard，文件系统层次结构标准）让软件和用户都能预测已安装文件的位置；UNIX 哲学——Do one thing and do it well；Work together；Handle text streams as a universal interface——则把「小工具 + 数据」的组合变成了文化。操作系统还会「假装」一些文件：/proc 报告进程和内核状态，/dev 挂着设备——真实的设备如 /dev/sda、/dev/tty，虚构的设备如 /dev/urandom、/dev/null（写入的数据凭空消失的「黑洞」）。只要操作系统把它们当成「可读写的对象」，文件 API 就一视同仁。

```bash
grep -s VmRSS /proc/*[0-9]/status | awk '{sum += $2} END {print sum " kB"}'
```

这行命令统计了全系统进程的驻留内存：把 /proc 下所有进程的 status 文件当数据源，交给 grep 和 awk 两个小工具拼接——quick & dirty，广受诟病，但在 Agentic AI 时代之前，它一直是工程师和科学家的日常工具，是自然语言和编程语言之间的平衡点。

### 7.3 文件描述符：访问操作系统对象的「指针」

那么，应用程序怎样「持有」操作系统里的对象？在 CrazyOS 里允许同时打开多个缓冲区，做法是为每个缓冲区分配一个 struct FILE：

```c
struct FILE { // Inside CrazyOS
    char *data;
    size_t offset;
};
```

open 就是 malloc 一个 struct FILE，close 就是 free 掉它，read 和 write 就是访问它指向的数据，lseek 就是挪动 offset，dup 就是复制一份指针。真实操作系统做的是同一件事，只是把「指针」换成了一个小小的非负整数——文件描述符（fd）。它由操作系统解读：应用程序拿着整数，操作系统用它索引自己维护的 struct FILE。

文件描述符构成了进程的另一个「地址空间」：

- 编号 0、1、2 固定为标准输入（stdin）、标准输出（stdout）、标准错误（stderr）；
- open() 总是分配当前最小的未使用编号，所以新打开的文件从 3 号开始；
- 文件关闭后编号可以重复利用；
- 每个进程能同时打开的文件数有上限，用 ulimit -n 查看，再写个小循环程序验证。

Windows 把同样的东西叫「句柄」（Handle，直译「把手」），一个形象的名字，只是你几乎不会直接用到。真正体现设计差异的是继承：UNIX 的子进程默认继承父进程全部打开的文件描述符，shell 的重定向正依赖于此；Windows 的句柄默认不继承，CreateProcess 要用 bInheritHandles 显式打开，再用 lpStartupInfo 配置标准输入输出。两种默认各有代价：UNIX 方便但违背「最小权限原则」，于是 Linux 后来给 open() 加上了 O_CLOEXEC 标志——execve() 时自动关闭，需要哪个留哪个。API 之间会互相影响，还有一个更隐蔽的例子：fork() 之后父子进程共享同一个打开文件描述，offset 是共享的，「复制状态机」并没有复制 offset——这正是 fork() 看似优雅、实则复杂的地方；软件系统的每一处设计都要小心考虑与其他部分的交互。

### 7.4 open/read/write/close 与 C 标准库的 FILE

访问一个文件的完整生命周期只有四个动作：打开、读、写、关闭。

```c
char buf[64];
int fd = open("a.txt", O_RDONLY);   // get the object from the OS
int n = read(fd, buf, sizeof(buf)); // read bytes from it
write(STDOUT_FILENO, buf, n);       // and forward them to stdout
close(fd);                          // return the object
```

open() 向操作系统申请对象，拿到一个文件描述符；read() 和 write() 以字节流的方式读写；close() 把对象还回去。/proc 里的「文件」同样走这条路：open("/proc/1234/maps") 时操作系统现场生成内容，而且和普通文件一样受权限检查约束——普通用户能细看自己的进程，却看不到别人进程的内存映射。文件 API 的权限模型因此「免费」延伸到了操作系统状态上。

C 标准库的 FILE*（fopen、fread、fprintf、fclose）是在文件描述符之上再包一层的带缓冲对象：fopen() 内部调用 open() 拿到 fd，再附加一个用户态缓冲区；读写先走缓冲区，缓冲区填满或显式刷新时才真正发起 read/write；fileno(fp) 可以取出 FILE* 里的 fd；stdin、stdout、stderr 三个 FILE* 分别包着 0、1、2 号描述符。第 5 讲那道「fork 之后 printf 行数不同」的习题，机制层面的答案就藏在这里：缓冲区住在用户态的 FILE 里，fork() 会把它连同未刷新的数据一并复制。第 9 讲将深入 C 标准库的实现。

### 7.5 管道与 TestKit：把进程接起来

文件描述符的编号可以被「腾挪」——dup2() 把一个描述符复制到指定编号上，这让进程之间的连接成为可能。匿名管道 pipe(int pipefd[2]) 一次返回两个文件描述符：读口和写口。在单个进程里它看起来毫无用处，配合 fork() 就有用了：父进程创建管道再 fork，父子进程各关闭不用的那一端，一条单向的字节流通道就接通了——这就是 UNIX 管道，一种典型的进程间通信机制：数据从一个进程流向另一个进程。想知道究竟发生了什么？不需要读文档，直接调试示例代码，把 pipefd 两个整数的指向打印出来即可。

本课程实验使用的测试框架 TestKit 是这些 API 的综合练习：单元测试和系统测试直接写在 C 代码里，随时调用内部函数；测试用例自动注册，每个用例都在子进程中运行——写得再激进、直接 crash 也无妨，父进程 waitpid 之后照常打印结果。用它写测试毫无心理负担，而 M1 实验的测试用例正是 AI 生成的——用魔法打败魔法。理解 TestKit 的原理，就是理解 fork、execve、waitpid、pipe 和文件描述符。

### 7.6 Takeaways

- 操作系统必须提供机制供应用程序访问操作系统对象；UNIX 的答案是文件描述符——表示打开文件（操作系统对象）的「指针」，Windows 则更直接地提供句柄机制；
- Everything is a File：设备、进程状态、管道、锁都可以是文件；稳定接口之上，小工具可以用文本流任意组合；
- fd 是一个由小整数构成的编号空间：0/1/2 固定给标准输入、标准输出、标准错误，open 分配最小未用编号，dup2 腾挪编号，O_CLOEXEC 控制继承；
- C 标准库的 FILE* = fd + 用户态缓冲；缓冲机制解释了第 5 讲的习题，第 9 讲展开实现。

### 7.7 阅读材料

- 教材 Operating Systems: Three Easy Pieces：第 39 章（Files and Directories）；
- 手册页：open(2)、read(2)、write(2)、close(2)、dup(2)、pipe(2)、proc(5)、stdio(3)；
- 本站 M2 实验「打印进程树 pstree」：用本讲的 API 遍历 /proc、构造进程树的练习。
