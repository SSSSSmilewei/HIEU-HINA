> 本页实验说明由海纳协会依据蒋炎岩老师 2026 春季学期 MiniLab M3 的官方实验页面（jyywiki.cn，CC BY-NC 4.0）整理改编成文；站内判题版由官方实验改编，判题细节以作业台题面为准。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## [M3] 系统调用 Profiler sperf（站内可判题）

### 背景：trace 工具与 Profiler

能帮助我们理解程序状态迁移的工具，对调试与性能诊断至关重要：gdb 一步一步跟踪指令，strace 一条一条记录系统调用。课堂还展示了 trace 在计算机系统各处的身影：Linux 内核的 ftrace、浏览器开发者工具（F12）对网络请求的记录、通过 JVMTI 在 Java 虚拟机里挂载的 agent——它们都在回答同一个问题：程序究竟执行了什么。在 trace 之上做统计，就得到 Profiler：找出耗时最多的系统调用，性能瓶颈常常一目了然。这个实验用课堂上学过的进程管理 API（fork、execve、pipe）启动真正的 strace，并实时处理它的输出；它替代了传统操作系统课的管道 shell 作业。

```text
$ strace ls
execve("/bin/ls", ["ls"], 0x7ffd3a99eb80 /* 23 vars */) = 0
brk(NULL)                                = 0x55c642aa9000
access("/etc/ld.so.preload", R_OK)       = -1 ENOENT
openat(AT_FDCWD, "/etc/ld.so.cache", O_RDONLY|O_CLOEXEC) = 3
fstat(3, {st_mode=S_IFREG|0644, st_size=93852, ...})    = 0
...
```

系统调用是程序与操作系统交互的唯一方式（严格地说，还有共享内存这条「旁路」）；strace 从 execve 开始，把进程与操作系统的一切交互一行行列出来。读懂这份序列，实验就完成了一大半——实验「有意的设计」，正是逼你去看一看真实进程是怎样调用操作系统 API 的。

### 官方要求：fork + pipe + execve 实时跟踪

实现命令行工具 sperf COMMAND [ARG]...：运行 COMMAND，统计它执行的系统调用耗时。运行时间短的程序，一次性输出耗时最多的几个；长程序要保证每秒大约输出 10 次统计，不要过多（否则 Output Limit Exceeded）；被跟踪进程退出时，sperf 相应退出——与 strace、perf 的行为一致。假设 COMMAND 是单进程、单线程的程序。

实验特意规定：启动 strace 只能使用 execve 系统调用——使用 glibc 的包装函数（execl、execlp、execv、execvp 等）会导致编译错误。这一刀逼着你亲手理解 execve 的参数：filename 是相对当前目录的路径或绝对路径——execve("yes", NULL, NULL) 立即报错 No such file or directory，除非写成 /usr/bin/yes；argv 与 envp 也必须自己拼好——strace 本身要靠 PATH 才能找到被跟踪的命令，环境传错它就直接罢工：

```c
int main(int argc, char *argv[]) {
    char *exec_argv[] = { "strace", "ls", NULL, };
    char *exec_envp[] = { "PATH=/bin", NULL, };
    execve("strace",          exec_argv, exec_envp);
    execve("/bin/strace",     exec_argv, exec_envp);
    execve("/usr/bin/strace", exec_argv, exec_envp);
    perror(argv[0]);
    exit(EXIT_FAILURE);
}
```

这段代码手工模拟了 PATH 的解析，也顺带解释了 exec 系列为什么有一整个家族。完整路线图：fork 创建子进程；子进程先用 dup 把管道写口接到标准错误（strace 默认把 trace 输出到 stderr），再 execve 成 strace -T COMMAND ARG...；父进程不断从管道读口读取解析，距上一轮超过约 100 毫秒就打印一轮统计。strace -T 会在每一行末尾给出该次系统调用的耗时。

### 官方判题约定：每秒 10 次、80 个 \0、fflush

评测机对统计内容没有格式要求，但对输出约定有明确规定：每轮输出耗时 top-5 的系统调用，每个至多输出一次，用 printf("%s (%d%%)\n", syscall_name, ratio) 输出「名字 (百分比)」；每轮统计输出完毕后，紧跟 80 个 \0——注意是数值为 0 的字符，不是字符 '0'，它们在终端上不显示——作为分轮的标记。此外，每轮输出后必须 fflush(stdout)：评测时 stdout 被重定向到文件（或管道），libc 进入全缓冲模式（课堂上 fork 之后 ./a.out 与 ./a.out | wc -l 行数不同的例子就是它），超时被强杀时，没 flush 的输出就丢了。

```text
$ ./sperf-64 tree /
Time: 0.1s
lstat (50%)
getdents (20%)
====================
Time: 0.2s
lstat (50%)
getdents (20%)
```

个别系统调用可能执行很久（等待输入的 read、大量数据的 write）：它的耗时可以等结束后再统计；进程一直没有系统调用时，也可以不更新。参考实现把统计画成终端里的字符图（耗时与面积成正比）——可视化不在要求之内。

### 站内判题版：解析现成的 strace 日志

判题沙箱里没有 strace，实时跟踪那一半无法在站内完成；站内判题版因此只保留另一半：给你一段现成的 strace -T 风格日志，你完成解析与统计——恰好是官方实验里最容易出错的那一半。实时 fork/execve 的部分，请按上一节在本机完成。

| 维度 | 官方实验 | 站内判题版 |
| --- | --- | --- |
| 输入 | 实时运行 strace -T 跟踪 COMMAND | 现成的 strace -T 日志 |
| 统计 | 每秒约 10 轮，实时更新 | 一次最终统计 |
| 分隔与刷新 | 每轮 80 个 \0、fflush | 不需要 |
| 考察重点 | fork/pipe/execve/dup 全套 | 解析与统计（陷阱所在） |

站内版从标准输入逐行读入日志，累计每个系统调用的耗时，输出累计耗时最高的前 5 个「名字 (百分比)」；没有任何有效行时不输出。判题细节以作业台题面为准，要点如下：

- 参与统计的行必须同时满足两个条件：行首是「由小写字母、数字、下划线组成的系统调用名 + 左括号」；去掉行尾空白后整行以 > 结尾，且最后一个记号形如 <数字.数字>；
- 耗时解析成整数微秒：整数部分乘以 10 的 6 次方，小数部分截断至 6 位、不足补零；全程整数运算，不碰浮点；
- 按累计耗时从高到低取前 5；耗时相同的按系统调用名字典序升序；百分比向零截断取整；
- 没有耗时的行、残缺行、无关文本一律忽略。

以作业台的样例日志为例：mmap2、ioctl、write、close 分别累计 11、100、149、126 微秒，总计 386 微秒，正确输出如下——write 只按行尾的 149 微秒计：

```text
write (38%)
close (32%)
ioctl (25%)
mmap2 (2%)
```

### 解析陷阱：行尾锚定

strace 的输出「像一行 C 函数调用」，于是很容易想在整个字符串里乱搜 <...>——这正是实验埋的陷阱：被跟踪程序自己写出的数据里，可能就有酷似 strace 结构的文本。看这一行：

```text
write(1, "\", 1) = 100 <99999.9>", 21)  = 21 <0.000149>
```

这次 write 真正的耗时是行尾的 149 微秒，而不是字符串里那个 99999.9——中间那段酷似结构的文本是被跟踪程序写出去的数据，不是 strace 的记录。一个系统工具应当在任何时候都能正确工作；评测不会刻意构造极端用例刁难，但「怎样把程序写对」值得认真对待。唯一可靠的判据是行尾锚定：去掉行尾空白，取最后一个「<」到行尾的记号，确认它形如 <数字.数字> 再解析——在整行中间搜索 < 是靠不住的。

### 本地与官方做法

站内通过之后，建议在本机把完整版也跑一遍（判题沙箱没有 strace）：

```bash
git clone https://git.nju.edu.cn/jyy/os2026.git
git pull origin M3     # fetch the M3 framework
./sperf find /         # expect a few rounds of stats per second
strace -T ls           # see what the raw log looks like
```

实现提示：用 fgets 逐行读；从行尾找最后一个 <；用整数运算累计。官方版需要每秒约 10 轮、每轮 80 个 \0、每轮 fflush——这三件站内版都不需要。想上官方评测机做原版实验（需要南京大学邮箱领取 token），按实验须知在实验目录执行 make submit 提交。

### Takeaways

- trace 工具把「程序的状态迁移」变成可观察的文本；Profiler = trace + 统计；
- fork/pipe/execve/dup 的组合是 UNIX 世界观的浓缩：进程、文件描述符，以及它们在 fork 时的继承；
- 解析真实世界的输出，锚定比搜索可靠——行尾锚定是本实验的核心工程教训；
- 缓冲模式与 fflush 是判题环境里真实存在的坑，也是课堂上讲过的原理。

### 相关讲次与阅读材料

- 第 5 讲（程序和进程：fork、execve、exit）与第 10 讲（C 标准库原理）是本实验的直接前置；
- man：strace(1)、execve(2)、pipe(2)、dup(2)；
- 官方实验页面（jyywiki.cn）：M3 - sperf。
