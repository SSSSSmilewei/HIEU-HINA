> 本页讲义由海纳协会依据蒋炎岩老师 2026 春季学期第 11 讲的官方幻灯片（jyywiki.cn，CC BY-NC 4.0）与 B 站课堂录播整理编纂成文；幻灯片为提纲，本页补全了讲解与例子，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## 第 11 讲：链接和加载

### 11.1 从 .c 到可执行文件

学习操作系统之前，可执行文件是「双击可以弹出窗口的东西」；学了操作系统之后，它是操作系统中的一个对象（文件）、一个可以当字符串编辑的字节序列、一个描述了进程初始内存布局的数据结构。UNIX 最早的 a.out（assembler output）格式只有几个 32 位字段：正文段、数据段、bss 段的长度，符号表大小，入口地址，重定位表大小……连各段在文件中的偏移都没有——正文段的加载位置是平台相关的常数。它不支持动态链接、调试信息、内存对齐、线程局部存储……但人造物都是从简单演变而来的，今天的主角 ELF 正是它的现代化版本：为机器效率设计——高效、紧凑，代价是大量的位域、偏移与交叉引用，人类读起来相当痛苦。

从 .c 到可执行文件要经过预处理、编译、汇编、链接四步，每一步的产物都可以停下来端详：

```bash
gcc -E hello.c -o hello.i   # preprocess: expand #include and macros
gcc -S hello.i -o hello.s   # compile: C to assembly
gcc -c hello.s -o hello.o   # assemble: assembly to object file
gcc hello.o -o a.out        # link: objects + libraries -> executable
```

链接器的工作可以概括成三件事。空间分配：合并各目标文件的同类节，安排它们在最终地址空间里的位置。符号解析：每个 .o 都带着一张符号表，登记「在本文件定义、可供别人引用」与「引用了别处定义」的符号；未定义符号必须在链接时找到唯一的定义，找不到（undefined reference）或找到多处定义（multiple definition）都是经典的链接错误。重定位：符号解析完成后，把代码里 call、jmp、mov 等指令中的占位地址改成真实的最终地址。

理解了「可执行文件只是一份描述」，格式就不再可怕。讲义甚至「自行设计」过一个只支持静态链接的玩具格式 Funny Little Executable：把一段可读、可写、可执行的位置无关代码连同数据直接映射进内存并跳转执行；「聪明」的工程努力，如今一句提示词就能让 AI 做出等价的格式转换工具。ELF 再复杂，也只是同一组概念的另一种编码。

### 11.2 静态库与共享库

静态库（.a）本质上是一组 .o 的打包，链接时被复制进可执行文件——程序自包含，放到哪台同平台的机器都能跑；代价是每个程序都揣着一份库的拷贝（给每个游戏复制一份运行库显然不是好想法）。共享库（.so）把库从程序里分离出来：整个系统只保留一份 glibc 的副本，还能独立升级；大型项目也靠它分解成模块（libjvm.so 这样的划分）；代价是「依赖地狱」——版本、路径、符号冲突都要管理。

| 维度 | 静态库（.a） | 共享库（.so） |
| --- | --- | --- |
| 进入程序的方式 | 构建时复制进可执行文件 | 运行前由动态链接器映射 |
| 磁盘与内存 | 每个程序各带一份 | 全系统共享同一份物理页 |
| 升级 | 必须重新链接每个程序 | 替换 .so 文件即可生效 |
| 部署 | 单文件自包含 | 依赖必须正确安装（依赖地狱） |

共享是可以亲手观察的：构造一个体积很大的 bloat() 编进 libbloat.so，再启动上千个动态链接它的进程；如果每个进程都有一份副本，系统内存早就爆了——实际占用几乎不变，因为位置无关代码让同一份物理页在所有进程间共享。用 /proc/[pid]/maps 或 lsof 能看到所有进程都映射了同一个文件；而且每次运行时库被加载的地址都不相同——这是地址空间布局随机化（ASLR）的效果，也是位置无关代码必须存在的原因。

### 11.3 动态链接器：先有鸡还是先有蛋

一个细思恐极的问题：如果 libc 是动态链接的，_start 在哪里？__libc_start_main 又在哪里？答案是：crt1.o 仍然静态链接进可执行文件（程序必须有 _start），但动态链接的可执行文件的第一条指令并不是程序的 _start——ELF 的 INTERP 段「写死」了一个解释器路径 ld-linux.so：内核加载可执行文件后先跳进 ld-linux，由它把其余共享库逐一 mmap 进来、完成符号解析与重定位，最后才把控制权交给 _start。glibc 也不是内核加载的，是 ld-linux 调用 mmap 加载的。计算机世界没有魔法。

再往下追一层：execve 里解析 ELF 的代码就在 Linux 内核里（binfmt_elf.c），上课讲过的概念在那里都有对应物——PT_LOAD 段的映射、Initial Process Stack（argc/argv/envp 的排布）、辅助向量（auxv）；当然，有代码的地方就有 bug。同一个机制还解释了 Shebang：execve 一个 #! 开头的脚本文件时，内核（binfmt_script.c）发现前两个字节是 #!，就把解释器路径拆出来再 execve 一次——脚本 S 以 x y 运行时，解释器收到的命令行是「解释器、参数、S、x、y」；POSIX 恰好漏了规定参数如何拆分，于是 Linux 与 macOS 的 BSD 实现对多词参数各有各的拆法。

```bash
readelf -l a.out | grep -A1 INTERP   # the interpreter path lives in the ELF
ldd a.out                            # which shared libraries are needed
LD_DEBUG=libs ./a.out 2>&1 | head    # watch ld.so resolve and map them
```

ld.so 的手册页（man 8 ld.so）是一座金矿。LD_LIBRARY_PATH 像 PATH 一样扩充库的搜索路径；LD_DEBUG=libs 打印加载与解析的完整过程；LD_BIND_NOW=1 取消延迟绑定、立刻完成全部重定位（默认的延迟绑定利于启动速度，调试时立刻绑定看得更清楚）；LD_SHOW_AUXV=1 显示内核传来的辅助向量，里面有 AT_SYSINFO_EHDR——vDSO 的入口地址。最有名的当属 LD_PRELOAD：谁先被加载、谁先满足一个未定义符号，谁就生效——在任何库之前插一个自己的 .so，就能「覆盖」任意符号：实现变速齿轮（改写与时间相关的函数）、做非侵入式的 malloc/free 追踪、劫持 rand()……一个简洁优雅的 hook 机制。

### 11.4 GOT/PLT 与运行时加载

编译 main.c 时并不知道 printf 的地址——它在另一个 .so 里；而 aarch64 的 bl 只有 26 位立即数（约 ±128MB），x86-64 的 call 有 32 位（约 ±2GB），跳转位移必须在链接时确定。解法是计算机科学的万能药：再加一层间接。PLT（过程链接表）里为每个外部函数放一小段 trampoline：call 落到 PLT 条目，条目查 GOT（全局偏移表）再间接跳过去；GOT 的表项由动态链接器在运行时重定位——「链接时确定的地址」于是变成「运行时可填的表」。数据不能像代码那样「两级跳」：-fPIC 默认为所有 extern 数据加一层间接（先从 GOT 取地址再访存），用 `__attribute__((visibility("hidden")))` 告诉编译器「这个符号只在本库内部可见」就能省掉一次查表。

应用层的对应物是 dlopen/dlsym：运行时打开一个共享库、按名字取出符号直接调用——插件系统与即时编译（JIT）的最小雏形。M4 的 crepl 实验正是这个组合：每收到一行代码就调用 gcc 编译成 .so，dlopen/dlsym 加载并调用，「编译和解释没有明确的边界」。

```c
#include <dlfcn.h>
#include <stdio.h>

int main() {
    void *h = dlopen("./libwheel.so", RTLD_NOW);       /* load at run time */
    if (!h) { fprintf(stderr, "%s\n", dlerror()); return 1; }
    int (*spin)(int) = (int (*)(int))dlsym(h, "spin"); /* resolve a symbol */
    printf("%d\n", spin(42));
    dlclose(h);                                         /* unload when done */
    return 0;
}
```

### 11.5 Takeaways

- 可执行文件本质上是「进程初始状态的描述」；ELF 是为机器效率设计的强大但复杂的数据结构，链接和加载的核心概念是代码、符号与重定位；
- 链接 = 空间分配 + 符号解析 + 重定位；加载器在内核里（binfmt_elf），Shebang（#!）也是内核实现的另一个 binfmt；
- 静态库自包含、共享库省内存可升级，动态链接靠 GOT/PLT 实现代码共享；
- ld-linux.so 是「内核之外的加载器」，LD_* 环境变量是观察与 hack 的金矿；
- dlopen/dlsym 把「链接」搬进运行时，是插件与 JIT 的基石。

### 11.6 阅读材料

- OSTEP 第 17 章 Free Space Management（本讲指定阅读）；
- 选读（考试不涉及）：第 18–23 章——分页与 TLB、高级页表、交换的机制与策略、完整虚拟内存系统；
- man 8 ld.so、man 3 dlopen、readelf(1) 与 objdump(1) 的手册。
