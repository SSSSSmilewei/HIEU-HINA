> 本讲义由海纳协会依据 CMU 15-213/18-213 Fall 2015 官方幻灯片与《深入理解计算机系统（Computer Systems: A Programmer's Perspective，第 3 版）》自编，用于站内双语教学；概念与例题版权归原课程组与教材作者所有，仅限本校非商业学习交流使用。

## 第 9 讲：机器级编程 V：高级主题与缓冲区溢出

机器级编程的主干（数据传送、算术、控制、过程、数据布局）已经讲完，这一讲收两个高级主题：一是把指针放回机器级的显微镜下——它到底是什么、越界写为什么无声无息；二是顺着这个话题直奔安全：栈上的缓冲区一旦能被写越界，返回地址就暴露在攻击者面前，整条「攻击—防御—再攻击」的演化链就此展开。gets 与蠕虫、金丝雀与栈不可执行、ROP 与数据驱动攻击，本讲把这些攻防史上的关键节点一次讲透。所有汇编与实验现象都在本机 gcc 上复现核对过，其中那个「越界写改掉邻居变量」的实验你可以亲手重跑。

### 指针的机器级视图

去掉一切抽象，指针就是两样东西：一个内存地址，加上一个解释它的类型。地址是 64 位无符号数（x86-64 上 8 字节），类型决定解引用时读几个字节、怎么编码、指针运算步长多少。第 8 讲的 D(Rb,Ri,s) 已经把「类型决定步长」演示到极致；本讲要盯住的是更原始的事实：机器层面没有「合法区间」这回事。

编译器不生成任何下标检查。a[i] 就是「a 的值 + i×sizeof(T)」这一条地址算术，i 是几都照算不误：

```asm
oob:                        # void oob(long i) { int a[3]; ... a[i] = 17; }
    subq    $40, %rsp
    movq    %rdi, 8(%rsp)   # spill i
    movl    $99, 28(%rsp)   # int j = 99
    movq    8(%rsp), %rax
    movl    $17, 16(%rsp,%rax,4)   # a[i] = 17: no check, any i is accepted
    movl    28(%rsp), %eax  # read j back
    ...
```

在这段真实的 -O0 输出里，a 在 16(%rsp)，j 在 28(%rsp)，恰好紧挨着。算一下地址：a[3] 落在 16 + 3×4 = 28，正中 j。于是「越界一个元素」的后果是改写邻居变量。本机实测：

```bash
$ cat oob_run.c
int main(void) {
    int a[3];
    int j = 99;
    a[3] = 17;   /* out of bounds: one slot past the end */
    printf("j = %d\n", j);
    return 0;
}
$ gcc -O0 oob_run.c && ./a.out
j = 17
```

j 原值 99，打印出来是 17——一个从未对 j 赋过 17 的程序，输出了 17。这就是「越界写」（out-of-bounds write）的全部恐怖之处：没有报错、没有崩溃、没有日志，程序笑眯眯地用错误的数据继续跑。下标为负的「数组下溢」（index underflow）同理：a[-1] 只是往前挪 4 字节，写到谁头上全看栈帧里谁住在那儿。C 把边界责任完全交给程序员，机器只负责做加法。

### 缓冲区溢出：机理

把越界写放到栈帧里，事情就从「静默的逻辑错误」升级成「可以被武器化的漏洞」。经典肇事故 C 标准库函数 gets：它从标准输入一直读到换行，能读多少读多少，全部塞进调用者给的小数组——目标缓冲区有多大，它问都不问。1988 年以来的整整一代安全漏洞由此而来（现代 C 标准已把 gets 删除，但它是最干净的教学案例）：

```c
void echo(void)
{
    char buf[4];
    gets(buf);
    puts(buf);
}
```

gcc -O0（本机真实输出）：

```asm
echo:
    subq    $24, %rsp       # 24-byte frame: 16 usable + 8 for alignment
    leaq    12(%rsp), %rax
    movq    %rax, %rdi      # rdi = &buf
    call    gets            # reads as many bytes as the user types
    leaq    12(%rsp), %rax
    movq    %rax, %rdi
    call    puts
    addq    $24, %rsp
    ret
```

画出栈帧（地址向下递减）：

```text
%rsp+24  ┌──────────────────────┐  saved return address (pushed by call)
%rsp+16  │ padding (unused)      │  ← overwriting these 8 bytes changes
%rsp+12  │ buf[4]  (echo's)      │    nothing; 16 bytes are harmless
%rsp+0   └──────────────────────┘
```

buf 只有 4 字节，但 gets 会把输入的每个字节依次填进 buf，填满了继续往高地址写。对照布局：输入的前 12 字节落在 buf 和填充区，无害；第 13 字节起就写进返回地址，输入到 20 字节时整个返回地址被完全替换。而 ret 指令毫无怀疑地弹出新地址跳过去——攻击者此刻成了 CPU 的导演。

攻击者要往哪儿跳？经典注入式攻击（injected code attack）把「恶意代码 + 新返回地址」打包成一段普通输入：代码部分是精心构造的机器指令字节序列（比如调用 execve 启动 shell 的小片段），布局在缓冲区里；结尾放上一串指向这段代码的地址。gets 一口气把整串写进栈，ret 于是跳进缓冲区，CPU 开始执行攻击者留在那里的指令。

```text
             bytes of the attack string written into buf and beyond
             ┌─────────────────────────────────────────────┐
             │ [ injected code ] [ padding ] [ addr of buf ]│
             └─────────────────────────────────────────────┘
                                     └── ret jumps here: into buf
```

「注入代码 + 改返回地址指向它」，这就是 1998–2010 年间海量漏洞利用的完整原理。它威力惊人，因为数据与指令在这一刻失去了界限：栈上的字节既是输入，又成了程序。

这个原理的实战后果载入史册。1988 年的 Morris 蠕虫利用 fingerd 的 gets 类缺陷感染了当时互联网上约百分之十的主机（约六千台），催生了 CERT；2001 年的 Code Red 蠕虫用 IIS 服务器一个索引组件的缓冲区溢出，一天之内感染了三十多万台服务器。它们都没有带任何文件，只是一段穿越网络、复制自身的输入——「数据即程序」的最好注脚。

### 防线一：栈金丝雀（Stack Protector）

现代工具链默认布下的第一道防线，是在缓冲区与返回地址之间埋一个「金丝雀」（canary）——一个每次进程启动都随机生成的 8 字节值。函数序言把它压入栈帧紧贴缓冲区上方，尾声在 ret 前核对：值变了，说明有东西越过了缓冲区，程序立即终止。这是对「煤矿里的金丝雀」的致敬：鸟先死，人得救。

```asm
echo:                       # compiled with -fstack-protector
    subq    $24, %rsp
    movq    %fs:40, %rax    # fetch the random canary
    movq    %rax, 8(%rsp)   # store it just above buf
    xorl    %eax, %eax
    leaq    4(%rsp), %rax
    movq    %rax, %rdi      # rdi = &buf (buf at %rsp+4, canary at %rsp+8)
    call    gets
    leaq    4(%rsp), %rax
    movq    %rax, %rdi
    call    puts
    movq    8(%rsp), %rax
    subq    %fs:40, %rax    # compare against the saved copy
    je      .L2             # unchanged: safe to return
    call    __stack_chk_fail   # changed: abort instead of returning
.L2:
    addq    $24, %rsp
    ret
```

对照上一段无保护的汇编，变化有三：帧里多存了一个 8 字节值；buf 被挪到紧贴金丝雀下方的位置（这样越过 buf 的写入立刻先撞上金丝雀）；ret 前多出核对与失败分支。金丝雀放在 %fs:40 这个段寄存器偏移处，由内核与动态加载器协作写好，普通程序读写不到它的存放处。攻击者若想改写返回地址，必须先跨过金丝雀；要跨过就得知道它的值才能在覆盖后填回原样——而这正是随机的意义。顺带一提，主流发行版早已默认开启 -fstack-protector-strong，本节的汇编就是真实默认行为，不是特殊选项。

### 防线二：栈不可执行（NX）

第二道防线治本：注入式攻击的最后一跳，是把控制流引向栈上的数据字节。那就让栈页永远不能被执行——这正是 NX bit（No-eXecute，AMD 后来称作 Enhanced Virus Protection，Windows 家族称 DEP）的职责。页表里每页多了一位属性，数据页标成「不可执行」；CPU 的取指单元一旦从这种页取指令，立刻触发异常，程序崩溃而不是变成攻击载体。

这道防线的效果立竿见影地「治好了」经典注入：攻击代码确实写进了缓冲区，返回地址也确实指向它，但跳过去的第一条取指就是 SIGSEGV。数据回到了数据的岗位上。代价几乎为零，这也是它随硬件普及得最快的原因。

### 防线三：地址空间随机化（ASLR）

前两道防线分别堵「改返回地址」与「执行注入代码」，第三道防线堵的是攻击的瞄准环节：攻击字符串末尾必须填一个具体地址——缓冲区在哪、库函数在哪，都曾是定数。地址空间布局随机化（Address Space Layout Randomization，ASLR）让栈的起始位置、共享库的加载地址在每次运行时都随机偏移，攻击者要么一次次盲试，要么先偷看一次实际布局。Linux 用 /proc/sys/kernel/randomize_va_space 控制强度，本机实测为 2（完全随机化）：

```bash
$ cat /proc/sys/kernel/randomize_va_space
2
```

随机化的强度取决于「随机几位」。32 位时代栈位置可漂移的区间有限，攻击者用「NOP 滑板」把命中率放大：在攻击代码前垫上几千条单字节 NOP 指令，只要返回地址落在滑板任意位置，滑行下来就是攻击代码，数千次重试即可命中。到了 x86-64，地址空间一下子大了几万倍，盲试在统计上宣告破产——除非攻击者能先泄漏一次真实地址（信息泄漏因此成为现代漏洞利用的先手棋）。

### 攻防升级：返回到 libc 与 ROP

三道防线叠加后，「在栈上放代码并跳过去」的路线被堵死，但「劫持返回地址」这个支点仍然存在——攻击者只是换了弹药：不注入代码，改用内存里现成的代码。

第一代变体叫 return-to-libc：把返回地址改到 libc 里现成的函数，比如 system。攻击字符串的最后几字节不再是代码地址，而是 system 的地址加一个指向 "/bin/sh" 字符串的地址——ret 一跳，等于替攻击者调了一次 system("/bin/sh")。全程没有执行任何非指令页，NX 防线形同虚设；金丝雀若已被绕过（或该函数没有可爆的缓冲区），libc 的地址又因 ASLR 未开或已泄漏而可知，攻击照样成立。

第二代变体把「复用现有代码」推向系统化，称为 ROP（Return-Oriented Programming，返回导向编程）：攻击者把内存中所有以 ret 结尾的指令小片段（称为 gadget，例如 pop %rdi; ret）当积木用，通过精心安排的返回地址链，让每条 ret 弹出栈上的下一个地址，CPU 就像顺着剧本跳格子一样，把一个个 gadget 串成一段完整的逻辑——弹栈设参数、调系统调用、结束。栈上没有指令字节，只有一串返回地址，指令本身全部来自程序原有的合法代码段，所以 NX 与金丝雀都拦不住。

```text
stack after the overflow (no code, only addresses):
 ┌────────────────────────────┐
 │ addr of gadget 1 (pop %rdi; ret)  ┐
 │ value for %rdi ("sh" string addr) ┤ gadget 1 sets the argument
 │ addr of system                    ┤ gadget 1's ret goes here
 │ ...                              ┘
 └────────────────────────────┘
```

ROP 的历史意义在于它证明了「不可执行」治标不治本——只要「数据能被解释成控制流」这个根源在，攻击就能永远升级。本站的 Attack Lab 就是官方对这场攻防的复盘作业：CTARGET 复现注入式攻击与 ROP 的入门，RTARGET 要求你在随机化、NX、金丝雀全开的环境下拼出 ROP 链，亲手体会每一道防线各自挡住了什么。

### 数据驱动的攻击

还有一类攻击连「控制流劫持」都不需要：不执行任何新代码、甚至不改变任何指令地址，只越界改写相邻的数据，让程序用攻击者选好的值继续「正常」跑。本讲开头那个 a[3]=17 改掉 j 的实验就是最小版。一个典型示意：

```c
int login(const char *user)          /* sketch: stack-adjacent flag */
{
    int auth = 0;                    /* must become 1 to pass */
    char name[8];
    strcpy(name, user);              /* no bound: an overlong name... */
    if (check_password(user)) auth = 1;
    return auth;                     /* ...can overwrite auth itself */
}
```

编译器把 auth 和 name 排在同一个栈帧里，一个超长的 user 就能越过 name 直接踩到 auth——把 0 写成 1，鉴权函数替攻击者把门打开了。整个过程没有执行任何新指令，返回地址、金丝雀都原封未动。实战化的版本比比皆是：覆盖邻居的布尔标志、覆盖邻居的指针（free 释放的不是自己 malloc 的块，或写文件的路径指针指向别处）、覆盖邻接的字符串（普通用户的登录名覆写成管理员名）。

这类攻击对金丝雀免疫（返回地址没动）、对 NX 无感（没有执行新代码）、对 ASLR 无视（不需要猜地址），防御只剩下唯一手段：源头上把边界写对。它提醒我们，防线是纵深，不是赦免——第一行代码里的边界检查没有任何替代品。

### 安全编码清单

把防御收成可执行的工程习惯：

- 永远不用 gets（现代 libc 已删除它）；用 fgets(buf, sizeof buf, stdin) 并检查返回值。
- 长度已知的拷贝用 memcpy，长度未知用 snprintf、strncpy、strlcpy 一类带上限的 API；组装字符串永远选 snprintf 而不是 sprintf。
- 打开编译器自带的防御：-fstack-protector-strong（主流发行版默认）与 -D_FORTIFY_SOURCE（需配 -O，启用后会在编译期或运行前拦住可判定的溢出）。本机实测，-D_FORTIFY_SOURCE=3 让编译器当场叫停一个 21 字节写进 8 字节缓冲区的 sprintf：

```bash
$ gcc -O2 -D_FORTIFY_SOURCE=3 -c fort.c
.../stdio2.h: warning: '__builtin___sprintf_chk'
  writing 21 bytes into a region of size 8
  overflows the destination [-Wstringop-overflow=]
```

- 循环与下标处写显式边界检查；对外部输入（网络、文件、用户）的长度先验证再使用。
- 危险 API 保持条件反射：strcpy、strcat、sprintf、vsprintf、scanf("%s")、gets，见到就要想到「有没有上限」。
- 心里给每个数组画一条线：所有写入必须落在线内；宏 offsetof 与 sizeof 的知识（第 8 讲）在这里是安全工具而不仅是布局工具。

最后把 32 位与 64 位的攻防差异列清楚，它们全是本讲机制的自然推论：其一，返回地址与金丝雀从 4 字节变 8 字节，覆盖成本翻倍；其二，金丝雀来源从 %gs:20 变为 %fs:40，仍由内核写入；其三，64 位下栈参数罕见（前 6 个参数走寄存器），32 位下大量参数躺栈上，溢出更易殃及；其四，ASLR 的随机空间从 32 位的一小段跃升到 40 余位熵，盲试与 NOP 滑板全面失效；其五，主流 64 位系统的栈默认不可执行已是出厂设置。64 位没有消灭漏洞，但把「脚本小子」的路堵掉了大半——剩下的，就是 ROP 与信息泄漏的主场。

### 动手验证

缓冲区溢出不是传说，两道防线的效果在本机就能完整复现。把 gets 换成它的现代替身——无界的 scanf("%s")，写一个 echo：

```c
#include <stdio.h>

void echo(void)
{
    char buf[4];
    scanf("%s", buf);       /* unbounded %s: today's gets */
    puts(buf);
}

int main(void) { echo(); return 0; }
```

关掉金丝雀编译（gcc -O0 -fno-stack-protector），输入 40 个 A：返回地址被 0x4141414141414141 覆盖，ret 一跳就是段错误；开上金丝雀（gcc -O0 -fstack-protector-all），同样的输入换来一次体面的中止：

```bash
$ python3 -c "print('A'*40)" | ./ovf_noprot     # no canary
Segmentation fault (core dumped)                # exit code 139
$ python3 -c "print('A'*40)" | ./ovf_prot       # canary enabled
*** stack smashing detected ***: terminated     # exit code 134
```

第一个实验里程序是「跳向被改写的返回地址然后死」——设想地址换成 buf 的真实地址（gdb 里 p buf 可查）、后面垫好注入指令，就是一次成功劫持，正是 Attack Lab CTARGET 的玩法；第二个实验里金丝雀在 ret 之前把这次越界写入拦下，程序死得清清楚楚。建议把两条命令都亲手跑一遍，再在 gdb 里看看崩溃时刻 %rip 的值——它正是你输入的 0x41 串。对机器级「控制流不过是指针」的理解，没有比这更直观的一课。

### 小结

- 指针 = 地址 + 类型；机器没有边界检查，a[i] 对任何 i 都只是地址算术，越界写与下浮都无声无息。
- gets 无界写入是缓冲区溢出的原型：越过缓冲区先撞保存的寄存器，再撞返回地址，ret 忠实跳向攻击者选的地址。
- 经典注入式攻击把「代码 + 新返回地址」打包成输入；Morris 蠕虫与 Code Red 是其历史注脚。
- 现代三板斧：金丝雀在缓冲区上方埋随机值并在 ret 前核对；NX 让数据页不可执行；ASLR 随机化栈与库的地址。
- 绕过手段：return-to-libc 复用库函数，ROP 用「以 ret 结尾的 gadget 链」在 NX 下拼出任意逻辑；Attack Lab 的 RTARGET 即此。
- 数据驱动攻击不碰控制流只改数据，对三道防线全部免疫，唯一解是把边界写对。
- 工程习惯：fgets/snprintf、边界检查、-fstack-protector-strong、-D_FORTIFY_SOURCE，危险 API 见名警觉。

写对了边界，程序只是慢不慢的问题；写错了边界，程序是谁的都成问题。下一讲暂别攻防，回到性能：程序优化的基本原则、度量方法（CPE）、指令级并行与 SIMD——把「正确」的程序变得「快」。

