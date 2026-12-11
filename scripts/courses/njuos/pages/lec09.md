> 本页讲义由海纳协会依据蒋炎岩老师 2026 春季学期第 9 讲的官方幻灯片（jyywiki.cn，CC BY-NC 4.0）与 B 站课堂录播整理编纂成文；幻灯片为提纲，本页补全了讲解与例子，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## 第 9 讲：C 标准库和实现（一）

### 9.1 从系统调用到标准库

在汇编/C/Python 程序的世界里，只有寄存器和内存可以通过指令不受监管地「随意访问」，其他所有功能都需要通过系统调用实现：进程管理有 fork、execve、exit，内存管理有 mmap、munmap、mprotect，访问操作系统对象有 open、read、write、lseek。C 语言常被称为「高级汇编」，但它的「完全体」不只是语法——它还有一套国际标准化（ISO C）的标准库 libc，把「翻译成指令」的部分和「依赖操作系统」的部分都封装成可移植的 API，稳定性与移植性世界最佳。libc 是在系统调用和语言机制之上为应用程序提供的「第一级抽象」；在这一级抽象之上，人们构建起了 C++、Java、浏览器世界的万千应用生态。

学习 libc 的实现，先要选对阅读材料。glibc 功能最全，但背负着沉重的历史包袱和大量优化，都对「理解原理」构成阻碍，新手阅读体验极差；课程选择了 musl libc：干净、小巧、忠实于标准。用 -g3 -O1 编译一份自己的 musl-gcc，就能像调试普通代码一样单步进入库函数内部。

### 9.2 Freestanding：哪些功能不依赖操作系统

C 标准把运行环境分成两类：freestanding（独立环境）不依赖任何宿主操作系统的功能，hosted（宿主环境）才是日常使用的完整环境。有一批头文件在任何机器上都有意义：stddef.h、limits.h、stdint.h、float.h、inttypes.h——机器与平台相关的常数和定义都在里面，你所有「不知道」的定义都能在其中找到，还有有趣的 offsetof(T, m)。stdarg.h 描述变参函数的机制；由于参数经由寄存器传递，它在现代体系结构上的实现远比想象中复杂。

另一批「随手可以实现」的函数同样不依赖操作系统：string.h 的 memcpy、memmove、strcpy，stdlib.h 的 rand、atoi、qsort……它们操作的都是进程自己的内存，作为「高级汇编」的课后习题再合适不过。而 putchar、exit 这类函数必须落到系统调用上——于是 stdio 与进程管理成了 libc 中最「重」的部分。还有一对特殊的长跳转原语 setjmp/longjmp：在状态机视角下，setjmp 在栈上留下一个「标记」（记录深度与 pc），longjmp 则把栈砍回标记的深度并跳回记录的位置——C++ 异常的栈回退（stack unwinding）用的正是同样的机制：

```text
case "call setjmp":   buf.depth = len(stack); buf.pc = stack[-1].PC
case "call longjmp":  stack = stack[:buf.depth]; stack[-1].PC = buf.pc
```

### 9.3 stdio：FILE * 背后的缓冲世界

标准 I/O（stdio.h）的主角 FILE * 背后其实是一个文件描述符——C 和 UNIX 的设计就是这样密不可分。fseek、fgetpos、ftell、feof 这些函数封装的正是文件描述符上的 lseek 等系统调用；用 gdb 可以直接查看 stdout 这个 FILE * 变量的内部结构。

stdio 在文件描述符之上加了一层用户态缓冲：一次 write 系统调用无论长短都有固定的开销，把数据攒够一批再写，开销就能摊薄。缓冲有三种模式：无缓冲、行缓冲与全缓冲。连接到终端时是行缓冲——遇到换行符立即刷新；重定向到文件或管道时切换为全缓冲——缓冲区写满或程序正常退出时才刷新；stderr 按约定不缓冲，保证错误消息第一时间可见。

```c
#include <stdio.h>

int main() {
    printf("stdout: hello");             /* buffered, no newline: stays in buffer */
    fprintf(stderr, "stderr: hello\n");  /* stderr: unbuffered, appears at once */
    fflush(stdout);                       /* now the buffered text comes out */
    return 0;
}
```

上面这个程序直连终端运行与重定向到文件运行，两行输出的出现顺序可能不同——这就是「输出乱序」类灵异问题的根源，也是 M3 实验要求在正确时机 fflush 的原因。setvbuf 可以调整缓冲模式；正常退出（exit）会刷新全部 stdio 缓冲；abort 则给自己发送 SIGABRT（从而触发 core dump），缓冲区里未刷新的数据直接丢弃；atexit 注册的退出处理器在正常退出时按注册的相反顺序被调用。与其他进程协同的 system、popen/pclose 也属于进程管理封装：前者启动一个 Shell，后者建立管道通信——不过管道生来是单向的，popen 的模式只能取读或写，这是一个带着历史包袱的 API。

### 9.4 printf 的代价

printf 家族（printf、fprintf、sprintf、vprintf……）理应没有重复代码——它们最终都汇入同一个 vfprintf：

```c
int vfprintf(FILE *, const char *, va_list);
```

「小小」的 printf 是标准库里最昂贵的函数之一：每次调用都要在运行时解析格式字符串、用 va_list 逐个取出变参、把整数或浮点数转换成十进制文本（浮点转换以难写对著称）、锁定 FILE 结构、把结果搬运进缓冲区。参数的类型信息完全由格式字符串提供，传错参数是未定义行为，编译器无能为力。它的昂贵主要发生在用户态：得益于缓冲，成千上万次 printf 可能只对应寥寥几次 write 系统调用。

```bash
# how many write syscalls does a loop of printf actually make?
strace -c -e trace=write ./a.out > /dev/null
```

所以性能敏感的路径上常用 fputs、fwrite 或手工拼接的缓冲代替 printf；但优化之前先测量——用 time 对比有无 printf 的耗时，用 strace -c 数系统调用，让数字说话。

### 9.5 errno 与错误处理约定

所有 API 都可能失败。试试编译一个不存在的文件，这条反复出现的错误消息并不是巧合：

```text
$ gcc nonexist.c
gcc: error: nonexist.c: No such file or directory
```

系统调用失败时返回 -1（或 NULL），并把失败原因记在线程局部存储的整型变量 errno 里；每个手册页的 ERRORS 一节都逐条列出了可能的错误码。错误消息也不是写死的字符串：perror 与 strerror 把 errno 翻译成人类可读的文本，试试 LANGUAGE=zh_CN ls nonexist，还能看到同一份错误经过本地化变成中文。使用 errno 的约定有三条：先检查返回值，确认失败之后才去读 errno；errno 只在失败的系统调用之后立即读取才有意义，成功的调用也可能改写它；errno 从不清零。

```c
FILE *fp = fopen("nonexist.c", "r");
if (fp == NULL) {
    perror("fopen");  /* prints: fopen: No such file or directory */
    return 1;
}
```

把「我认为此刻必然成立」写成 assert，让程序替你检查不变量——断言失败会立即停在出错的那一行，这是这门课反复鼓励的习惯。

### 9.6 进程运行环境：environ 与 C 运行时

环境变量（envp）会影响应用程序的行为，UNIX 通过「环境变量 + 子进程默认继承」的机制传播它（man 7 environ）。main 函数其实有第三个参数 envp；全局变量 environ 是谁赋值的？答案又是 libc：进程启动时，内核按照 System V ABI 的 Initial Process Stack 约定，把 argc、argv、envp 和辅助向量（auxv）依次放在初始栈上，libc 的启动代码把它们接出来。用 watchpoint 观察谁写了 environ，就能亲眼看到这一过程。

「程序终究是从 _start 开始运行的」——_start 同样来自 libc：可执行文件链接了 crt1.o（C 运行时的一部分），由它把控制权交给 __libc_start_main，再由后者调用 main、安排退出处理；链接命令行里还有 crtbegin.o、crtend.o、crtn.o。从第一条指令开始单步调试一个 musl 静态链接的程序，把「程序如何开始运行」完整看一遍，是本讲与下一讲的固定作业。

### 9.7 Takeaways

- libc 是系统调用和语言机制之上的「第一级抽象」，为应用程序提供了稳定且世界最佳的移植性；
- stdio 在文件描述符之上实现用户态缓冲：终端行缓冲、文件全缓冲，理解刷新时机能解释大量「灵异」输出；
- printf 很贵，贵在用户态的格式解析、浮点转换与数据搬运；优化之前先测量；
- 错误处理约定：查返回值、失败后立即读 errno、用 perror/strerror 打印原因；
- 程序不是从 main 开始，而是从 libc 提供的 _start 开始；环境与栈的初始状态由内核和 libc 共同布置。

### 9.8 阅读材料

- man 3 errno、man 3 perror、man 7 environ、man 3 setjmp、man 3 atexit；
- 在 AI 的帮助下调试 musl libc 中你感兴趣的函数；
- 下一讲：用 gdb/strace/ltrace 深入库函数，观察 malloc 与未定义行为的现实。
