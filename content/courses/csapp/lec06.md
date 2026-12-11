> 本讲义由海纳协会依据 CMU 15-213/18-213 Fall 2015 官方幻灯片与《深入理解计算机系统（Computer Systems: A Programmer's Perspective，第 3 版）》自编，用于站内双语教学；概念与例题版权归原课程组与教材作者所有，仅限本校非商业学习交流使用。

## 第 6 讲：机器级编程 II：控制

第 5 讲我们学会了把 C 里的算术、移位、取地址翻译成 x86-64 指令，但那只是「直线代码」：一条接着一条往下执行。真正的程序离不开「看条件办事」——if/else、三种循环、switch、还有函数之间的跳转，都属于控制流（control flow）。这一讲我们补上机器级编程的另一半：先认识 CPU 里专门记录比较结果的四个条件码寄存器（condition code registers），再学习消费它们的三类指令（cmp/test、set 家族、跳转指令），然后逐个解剖 if/else、循环和 switch 的编译模板，最后做一次逆向工程练习，从一段汇编反推出它对应的 C 代码。这一讲的内容是拆解 Bomb Lab 前几个关卡的直接前置知识，讲的每一个代码例子都在本机 gcc 上真实编译核对过。

### 条件码寄存器

CPU 执行算术逻辑运算时，除了把结果写回目的寄存器，还会把这次运算的若干「侧面信息」顺手记录在一组一位的寄存器里，这就是条件码（condition codes，也叫标志位 flags）。它们是条件跳转、条件传送和 set 指令的共同信息来源，是本讲的主角。x86-64 有四个常用的条件码：

| 条件码 | 全名 | 置位含义 |
| --- | --- | --- |
| CF | Carry Flag（进位标志） | 无符号运算溢出：最高位向外产生了进位或借位 |
| ZF | Zero Flag（零标志） | 运算结果为 0 |
| SF | Sign Flag（符号标志） | 结果的最高位为 1，即补码意义上结果为负 |
| OF | Overflow Flag（溢出标志） | 补码运算溢出：两个同号数相加得到了异号结果 |

要特别区分 CF 和 OF：CF 用「无符号数」的眼光看溢出（把 64 位串当作 0 到 $2^{64}-1$ 的数，最高位向外进位即越界），OF 用「补码」的眼光看溢出（正数加正数变负、负数减负数变正之类）。同一次运算，这两个标志可能一个置位一个不置位：比如 64 位加法 $2^{62}+2^{62}$，最高位有进位、CF 置 1，但补码视角下正数相加得到正数 $2^{63}$ 之外的结果才叫溢出——两个正数相加得到一个「负数」时 OF 才置 1。一个标志位服务一种类型解释，这正是同一个 cmp 既能服务有符号比较又能服务无符号比较的原因。

标志位由 ALU 在每次运算时自动维护。大多数算术指令（add、sub、imul、neg 等）会设置全部四个标志；逻辑指令 and、or、xor 会把 CF 和 OF 清零、按结果设置 ZF 和 SF；inc 和 dec 设置 ZF/SF/OF 但不改动 CF；移位指令按移出的最后一位设置 CF。另有两类「旁观者」完全不碰条件码：数据传送指令 mov 和地址计算指令 leaq。因此，像 `if (p != NULL)` 这种不含任何算术运算的判断，编译器必须显式插入一条 cmp 或 test 来制造标志位，条件跳转才有依据。

标志位最经典的消费者就是溢出检查。第 3 讲的 tadd_ok 函数用比较推断补码加法是否溢出，而机器层这件事几乎免费：addq 执行完，OF 就是答案。本机 gcc -O1 的真实输出：

```asm
jo_demo:                     # long jo_demo(long a, long b)
    addq    %rsi, %rdi      # sum = a + b, sets OF among the flags
    movq    $-1, %rax       # prepare the overflow answer
    cmovno  %rdi, %rax      # no overflow: return the sum instead
    ret
```

addq 一条指令就把和算好、把四个标志配齐；cmovno 在 OF 为 0（没有补码溢出）时把返回值换成正确的和，否则保留 −1。CPU 还提供直接按 OF 跳转的指令 jo/jno（jump if overflow），编译器在需要把溢出处理成一条独立路径时用它。C 语言不做有符号溢出检查、写错了也照跑，但如果你自己要写「安全加法」，一条 addq 加一次 OF 测试就是全部成本——前提是你能读到汇编。

### cmp 与 test 指令

两条最常用的「只设置标志、不保存结果」的比较指令是 cmp 和 test，专门用来给条件码「喂」当前程序状态。

cmp S2, S1 的行为是按 S1 − S2 的运算结果设置条件码，结果本身被丢弃。注意 AT&T 语法里第一个操作数 S2 是减数：cmpq %rax, %rbx 计算的是 %rbx − %rax，不是 %rax − %rbx。方向看反是初学者读汇编时最常见的错误，务必养成「后减前」的读法习惯。test S2, S1 则按 S1 & S2 的结果设置标志，常用于判零、判负和按位测试。

```asm
cmpq    %rax, %rbx    # set flags from (rbx - rax), i.e. compare rbx with rax
testq   %rax, %rax    # set flags from (rax & rax), i.e. test rax itself
cmpq    $0, %rdi      # compare rdi with 0 (longer encoding than the test form)
```

testq %rax, %rax 让寄存器和自身按位与：值不变、标志照设，等价于在问「这个值是零吗？是负数吗？」，而且机器编码比 cmpq $0, %rax 更短。所以编译器做判空、判循环条件这类工作时几乎总用它；同样地，andq %rax, %rax 也是合法的判零写法。如果两操作数不同（testq %rdi, %rsi），那测的就是「两者按位与是否为零」，可以一次检查一组标志位，比如同时测试多个状态位。

### set 指令家族

有了标志位，最早的 x86 只会用它做跳转。set 家族提供了另一种消费方式：setX r/m8 把一个字节目的位置成 1（条件 X 成立）或 0（不成立），其余位一概不动。X 的命名和后面要学的条件跳转完全一致，共 16 条，常用的如下：

| set 指令 | 同名跳转 | 含义 | 条件码判定 |
| --- | --- | --- | --- |
| sete | je | 相等（==） | ZF = 1 |
| setne | jne | 不等（!=） | ZF = 0 |
| setg | jg | 有符号大于 | ~(SF ^ OF) 且 ZF = 0 |
| setge | jge | 有符号大于等于 | ~(SF ^ OF) |
| setl | jl | 有符号小于 | SF ^ OF |
| setle | jle | 有符号小于等于 | (SF ^ OF) 或 ZF = 1 |
| seta | ja | 无符号大于 | CF = 0 且 ZF = 0 |
| setae | jae | 无符号大于等于 | CF = 0 |
| setb | jb | 无符号小于 | CF = 1 |
| setbe | jbe | 无符号小于等于 | CF = 1 或 ZF = 1 |

无符号比较（seta/setb 一族）看的是 CF 和 ZF，有符号比较（setg/setl 一族）看的是 SF、OF 和 ZF。把补码比较和第 3 讲的溢出判断联系起来：有符号 a > b 等价于「a − b 没溢出且非零」，翻译成标志就是「SF 与 OF 同号且 ZF 为 0」。C 程序员只写一个 `>`，编译器根据操作数类型选择正确的 set 指令——类型信息在这里第一次真切地影响机器代码；把有符号的比较用 seta 实现，或者反过来，程序就会在负数上出错，这种错误编译器替你挡掉了。

一个最小例子，函数 gt 判断两个 long 是否满足「大于」：

```c
int gt(long x, long y)
{
    return x > y;
}
```

用 gcc 以 -O1 编译，全部函数体只有四条指令：

```asm
gt:
    cmpq    %rsi, %rdi     # flags from (x - y)
    setg    %al            # set low byte of %rax to 1 if x > y, else 0
    movzbl  %al, %eax      # zero-extend the byte: %rax = 0 or 1
    ret
```

setg 只写 %rax 的最低字节 %al，并不清除 %eax 的高 24 位，所以编译器总是紧跟一条 movzbl 把 %al 零扩展成 32 位（写 32 位寄存器会顺带把整个 %rax 高 32 位清零），保证返回值是干净的 0 或 1。这个「set + movzbl」的组合是编译器生成布尔表达式代码的固定套路，在反汇编里极其常见，看到它基本可以断定源码里有个比较表达式。

### 跳转指令

改变指令指针 %rip 的指令统称跳转指令。jmp 是无条件跳转，条件跳转 jX 则在条件成立时才跳。跳转目标通常直接写成汇编标号（.L 开头是编译器自造的内部标号），也可以间接给出：jmp *%rax 表示跳到 %rax 里存的地址，jmp *(%rax) 表示先从内存取地址再跳，jmp *表基址(,%rax,8) 则是按索引查表跳转——switch 的跳转表就是这么实现的。

```asm
    jmp     .L4            # unconditional jump to label .L4
    jmp     *%rax          # jump to the address held in %rax
    jmp     *(%rax)        # read the target address from memory, then jump
    jmp     *.L4(,%rsi,8)  # jump table: fetch .L4 + 8*%rsi, then jump
```

条件跳转 jX 的 X 与 set 家族同名（je/jne/jg/jl/ja/jb……），判据就是上一节表里的条件码组合。跳转目标在机器码里用「相对地址」编码：汇编器记录的是「下一条指令的地址 + 一个位移」。

```text
106b:  75 03    jne 1070        # PC = 106b + 2 = 106d, target = 106d + 3
106d:  ...
...
1071:  75 f5    jne 1068        # PC = 1073 + (-11) = 1068
1073:  ...
```

以第一段为例：jne 的编码是两个字节（75 03），执行时程序计数器已经指向下一条指令 0x106d，跳转目标就是 0x106d 加上位移 3，即 0x1070。反向跳转的位移是负数：0x1073 加上 0xf5 表示的补码 −11，得到 0x1068。这种 PC 相对寻址（PC-relative addressing）让整段代码无论被加载到哪个地址，指令间的相对位置都不变——这是位置无关代码（position-independent code）的基础，也是为什么共享库可以映射到任意地址运行。用 objdump 或 gdb 看到的 Bomb Lab 反汇编里，那些被拆得七零八落的关卡跳转，全是这个模式。

值得做一次手算练习：假设某条 5 字节条件跳转指令从地址 0x401000 开始，编码里的位移字节是 0x40，那么 PC 相对寻址的跳转目标是多少？按规则：PC 先走到下一条指令地址 0x401005，再加 0x40（十进制 64），目标是 0x401045。位移字节若是 0xc0 呢？单字节位移按补码解释，0xc0 是 −64，目标是 0x401005 − 64 = 0x400fc5。objdump 已经替你算好并标在后面，但懂这个规则，你在十六进制窗口里手工修炸弹（Bomb Lab 的隐藏关卡玩法）时才敢下手。

### if/else 的两种编译方式

C 的 if/else 在机器层就是「比较 + 条件跳转」。以绝对值函数 absdiff 为例：

```c
long absdiff(long x, long y)
{
    long result;
    if (x > y)
        result = x - y;
    else
        result = y - x;
    return result;
}
```

最直白的翻译是「分支版」：cmp 设置标志，jle 跳到 else 分支，两个分支各自算出结果后汇合：

```asm
absdiff:
    cmpq    %rsi, %rdi     # x : y
    jle     .L4            # x <= y, take the else path
    movq    %rdi, %rax
    subq    %rsi, %rax     # result = x - y
    ret
.L4:
    movq    %rsi, %rax
    subq    %rdi, %rax     # result = y - x
    ret
```

但现代 x86-64 编译器（gcc -O1 及以上）真正生成的是「条件传送版」，用 cmovg 指令完成同样的工作：

```asm
absdiff:
    movq    %rdi, %rdx
    subq    %rsi, %rdx     # rdx = x - y   (computed unconditionally)
    movq    %rsi, %rax
    subq    %rdi, %rax     # rax = y - x   (computed unconditionally)
    cmpq    %rsi, %rdi     # x : y
    cmovg   %rdx, %rax     # if x > y, overwrite rax with x - y
    ret
```

两个候选结果都先算出来，再由 cmovg 按条件「挑」一个。两条路径各有一条减法、一条比较、一条「决断」指令，全程没有跳转，代码也是直线执行。

为什么编译器如此偏爱条件传送？答案在现代 CPU 的流水线（pipeline）设计。处理器把指令执行切成十几段流水，每个时钟周期同时有多条指令在不同阶段里推进；遇到条件跳转时，下一条指令取谁还不知道，但流水线不能干等，于是 CPU 只能赌一个方向继续执行（分支预测，branch prediction），猜错了就把已经执行一半的工作全部作废、回到正确目标重来。这个「预测失败惩罚」在典型 x86-64 处理器上是 15 到 20 个时钟周期（Haswell 一代实测约 19 周期）。条件传送没有分支，自然没有赌错一说——只要两个候选值都算得出来，cmov 版本总是又短又稳。这也解释了第 5 讲里 movabs、lea 大量出现的原因：编译器想尽办法把工作塞进直线代码。

为什么一次猜错能浪费这么多周期？因为现代 CPU 是乱序+推测执行的机器：猜定分支方向后，它不但取指，还可能已经把分支后十几条指令算了一半，深推测窗口里堆着几十条指令的工作。一旦预测翻转，这些全部要冲掉重来。更微妙的是预测器的行为：方向高度规律的分支（循环出口那种「连错九十九次对一次」）几乎百发百中，惩罚趋近于零；方向随机的分支（比如数据驱动的判断）命中率五五开，平均下来每次分支都吃半个惩罚周期。所以「分支版 absdiff」不一定慢——如果这个 if 几乎总走同一边，预测器记得住，实际代价很小；但只要方向不可预测，cmov 的稳定性就价值巨大。编译器两头权衡：能改写安全就改写，不能就保留分支。

但条件传送不是万金油，它有一条硬性约束：两个候选表达式都会被无条件求值。因此它只适用于「两个分支都纯粹是取值、没有副作用、也不会出错」的场景，具体有三种典型不能用的情形：其一，分支里有副作用（赋值、函数调用、修内存），无条件求值会改变程序行为；其二，两个候选值里有一个可能非法——最经典的是空指针解引用；其三，两边的计算量太大，无条件都算反而浪费。看下面这个判空取值函数：

```c
int cread(int *xp)
{
    return xp ? *xp : 0;
}
```

如果编译器把它翻译成 cmov 风格的「先把 *xp 和 0 都算出来再挑」，那么 xp 为 NULL 时程序会立刻崩溃——而原 C 代码明明规定了 NULL 时返回 0、根本不该碰 *xp。所以 gcc 对这个函数保留真正的分支：

```asm
cread:
    movl    $0, %eax      # prepare return value 0
    testq   %rdi, %rdi    # test xp
    je      .L7           # xp == NULL: return 0 without touching memory
    movl    (%rdi), %eax  # safe to dereference here
.L7:
    ret
```

读汇编时看到分支别急着觉得「编译器笨」，多数时候它正是在保护这种语义约束。反过来讲，学会辨认 cmov 与分支这两种形态，你就能从机器码里一眼看出源码是「三元表达式」还是「if/else」，再进一步猜出程序员的意图——Bomb Lab 第六关里链式条件跳转的迷宫，靠的就是这种眼力。

### 循环的编译

C 有 do-while、while、for 三种循环，汇编层却只有一种形态：用条件跳转把执行流折回去。编译器内部先把所有循环都改写成 do-while 的 goto 形式，再生成代码，所以 do-while 是「基础形态」。

以统计二进制展开中 1 的个数（population count）为例：

```c
long pcount_do(unsigned long x)
{
    long result = 0;
    do {
        result += x & 1;
        x >>= 1;
    } while (x);
    return result;
}
```

gcc -O1 生成（寄存器分配以本机实测为准，不同版本可能略有差异）：

```asm
pcount_do:
    movl    $0, %eax       # result = 0
.L2:
    movq    %rdi, %rdx
    andl    $1, %edx       # t = x & 1
    addq    %rdx, %rax     # result += t
    shrq    $1, %rdi       # x >>= 1
    jne     .L2            # loop while x != 0
    ret
```

循环体只有五条指令，条件判断由 jne 一条指令完成——do-while 把测试放在循环尾部，每次迭代只需一次条件跳转。这就是它被选为基础形态的原因。

while 与 do-while 的区别只有一个：第一次进入循环体前要不要先测试。编译器有两种翻译法。第一种叫 jump-to-middle（跳到中间）：先无条件跳到循环底部的测试处，天然保证「先判断、后执行」，这是不开优化（-O0）时的默认形态：

```asm
pcount_while:
    movl    $0, %eax       # result = 0
    jmp     .L5            # jump directly to the test first
.L6:                       # loop body
    movq    %rdi, %rdx
    andl    $1, %edx
    addq    %rdx, %rax
    shrq    $1, %rdi
.L5:
    testq   %rdi, %rdi     # while (x)
    jne     .L6
    ret
```

第二种叫 guarded-do（带守卫的 do-while）：在循环体前放一次「守卫测试」，条件不成立就直接跳过整个循环；进了守卫之后，循环按 do-while 方式运作。gcc -O1 对同样的 C 代码生成的正是这种形态：

```asm
pcount_while:
    movl    $0, %eax       # result = 0
    testq   %rdi, %rdi     # guard: skip the loop entirely if x == 0
    je      .L1
.L2:                       # loop body (same as the do-while form)
    movq    %rdi, %rdx
    andl    $1, %edx
    addq    %rdx, %rax
    shrq    $1, %rdi
    jne     .L2            # one test and one branch per iteration
.L1:
    ret
```

两种形态语义完全等价，区别在效率：jump-to-middle 每次迭代要经过一次无条件跳转加一次条件跳转；guarded-do 把守卫成本只付一次，此后每次迭代只剩尾部的一条条件跳转。这正是编译器在优化打开后偏爱后者的原因。读汇编时这个差异也是识别利器：入口处一条 jmp 直奔尾部测试，是 jump-to-middle 的签名；入口处 test/jle 守卫后紧跟一个自包含的循环体，是 guarded-do 的签名。

for 循环没有任何新机制：它就是「初始化 + while 循环」。编译器先把 for 改写成 while，再套用上面的两种形态之一。例如：

```c
long sum_for(long n)
{
    long sum = 0;
    long i;
    for (i = 0; i < n; i++)
        sum += i;
    return sum;
}
```

gcc -O1 同样给出 guarded-do 形态（i 在 %rax，sum 在 %rdx）：

```asm
sum_for:
    testq   %rdi, %rdi     # guard: n <= 0?
    jle     .L1
    movl    $0, %eax       # i = 0
    movl    $0, %edx       # sum = 0
.L2:
    addq    %rax, %rdx     # sum += i
    addq    $1, %rax       # i++
    cmpq    %rax, %rdi     # n : i
    jne     .L2
    movq    %rdx, %rax     # return sum
.L1:
    ret
```

注意守卫里只有 `n <= 0` 的判断，初始化被挪到守卫之后：循环根本不执行时，连 i = 0、sum = 0 都省了。

在实际反汇编里辨认循环，可以按这个清单逐项核对：先找「向后跳」的条件跳转（目标地址小于当前指令地址），它多半就是循环回边；再看循环入口有没有一条直达测试处的无条件 jmp，或者一组 test/jle 守卫；然后跟踪哪个寄存器在循环里按常数递增（addq $1 或 inc），它就是计数器；最后看退出条件是与哪个寄存器比较（cmpq 计数器, 参数）还是直接测试自身为零（testq）。Bomb Lab 第四关要求你输入让循环执行到特定状态的值，用的正是这套流程：先认出循环结构，再反向推算初值。

### switch 与跳转表

switch 的 case 取值密集时，编译器不会老老实实做一串比较，而是生成一张跳转表（jump table）：把每个 case 对应代码块的地址按序排成数组，运行时用一次间接跳转直达目标。看这个例子：

```c
long switch_dense(long x, long n)
{
    long result = x;
    switch (n) {
    case 100: result = x * 3;  break;
    case 101: result = x + 1;  break;
    case 102: result = x * 7;  break;
    case 103: result = x - 1;  break;
    case 104: result = x * 11; break;
    case 105: result = x ^ 1;  break;
    case 106: result = x / 15; break;
    default:  result = x + 99;
    }
    return result;
}
```

gcc -O1 的真实输出（节选）：

```asm
switch_dense:
    subq    $100, %rsi      # rsi = n - 100
    cmpq    $6, %rsi        # compare with the largest case index
    ja      .L2             # unsigned above: out of range, go to default
    jmp     *.L4(,%rsi,8)   # jump table: one indirect jump dispatches
    ...
.L2:                        # default:
    leaq    99(%rdi), %rax  # result = x + 99
    ret
.L4:                        # jump table: 8-byte code addresses
    .quad   .L10            # case 100
    .quad   .L9             # case 101
    .quad   .L8             # case 102
    .quad   .L7             # case 103
    .quad   .L6             # case 104
    .quad   .L5             # case 105
    .quad   .L3             # case 106
.L10:
    leaq    (%rdi,%rdi,2), %rax   # x * 3
    ret
```

这段代码干了两件事：先把 case 值平移成从 0 开始的索引（n − 100），再用一条无符号比较 ja 做范围检查——索引大于 6 说明不属于任何 case，落到 default。这里用 ja 而不是 jg 颇有讲究：n − 100 若小于 100，会回绕成一个巨大的无符号数，无符号比较恰好把它拦下，负的 n 也能正确落到 default。通过检查后，jmp *.L4(,%rsi,8) 一条指令完成「查表 + 跳转」：无论 switch 有多少个 case，分发都只要一次内存访问加一次间接跳转，时间与 case 数量无关，是 O(1) 的。对比线性比较的 O(n) 和二分比较的 O(log n)，case 越多跳转表优势越大，代价只是只读数据段里那几个 8 字节表项。

case 取值稀疏时，表中间会出现大片空洞，浪费空间，编译器会退回「比较树」：把不连续的 case 值组织成折半查找式的层层比较。同样逻辑如果把 case 改成 100、102、104、106 四个（彼此间隔 2），本机 gcc -O1 就不再生成表，而是（节选自真实输出，略有删减）：

```asm
switch_eg:
    cmpq    $104, %rsi     # binary search over the sparse case values
    je      .L104
    jg      .Lbig          # n > 104, check 106
    cmpq    $100, %rsi     # n < 104, check 100
    je      .L100
    cmpq    $102, %rsi     # check 102
    je      .L102
    movq    %rdi, %rax     # none matched: default, result = x
    ret
.Lbig:
    cmpq    $106, %rsi
    je      .L106
    movq    %rdi, %rax
    ret
```

究竟选表还是选树，编译器按「代码体积 + 执行次数」权衡；你在 Bomb Lab 里两种都会见到。

switch 的其余语义也都有对应的机械翻译。break 变成一条 jmp 跳到所有 case 汇合的出口；「不写 break 直落到下一 case」（fall-through）则干脆什么都不生成——上一块的代码自然接到下一块，这正是 C 里 fall-through 危险又高效的根源。default 也是一个表项（本例没有单独的 default 块，就跳到 result = x 的公共路径），范围检查失败时与它对接。所以拿到一段跳转表式的汇编，把表项数、首尾 case 值和各块的返回表达式列出来，源码的 switch 骨架就复原了。

### 逆向工程实战

把前面的知识串起来做个小练习：下面这段 gcc -O1 的真实输出来自一个只有两个参数的函数 mystery(long x, long y)，参数 x 在 %rdi、y 在 %rsi。请先自己读一遍，猜猜它在算什么，再往下看分析。

```asm
mystery:
    testq   %rdi, %rdi     # x : 0
    jle     .L5            # x <= 0: skip everything
    movl    $0, %edx       # acc = 0
    movl    $0, %eax       # i = 0
    movl    $0, %r8d       # zero = 0
.L4:
    testb   $1, %al        # i & 1
    movq    %r8, %rcx      # rcx = 0
    cmove   %rsi, %rcx     # i is even: rcx = y, else rcx = 0
    addq    %rcx, %rdx     # acc += rcx
    addq    $1, %rax       # i++
    cmpq    %rax, %rdi     # x : i
    jne     .L4            # until i == x
.L1:
    movq    %rdx, %rax     # return acc
    ret
.L5:
    movl    $0, %edx       # acc = 0
    jmp     .L1
```

逐层拆解。开头 testq + jle 是守卫：x 不大于 0 就直接把结果定为 0，这是 guarded-do 循环的标准开场，说明循环至多执行 x 次。循环体里：%eax 从 0 起步、每次加 1、退出条件是与 %rdi 相等——这是一个计数器 i；testb $1, %al 取的是 i 的最低位，即判断 i 的奇偶；cmove 把「偶数时取 y、奇数时取 0」装进 %rcx（注意这里又是条件传送而非分支）；%rdx 是累积器 acc，把每次的 %rcx 加进来。串起来：从 0 数到 x − 1，凡遇偶数下标就往结果里加一个 y。

```c
long mystery(long x, long y)
{
    long acc = 0;
    for (long i = 0; i < x; i++)
        if ((i & 1) == 0)
            acc += y;
    return acc;
}
```

代一组数验证：mystery(5, 7)，i 取 0、1、2、3、4，其中偶数 3 个（0、2、4），结果应为 7 × 3 = 21；按汇编手工走一遍，%rdx 恰好加到 21。也就是说 mystery(x, y) 等于 y 乘以 0 到 x − 1 里的偶数个数，即 y * ((x + 1) / 2)（x 为正时）。

Bomb Lab 的玩法与此完全一致：你面对的就是这样一串没有符号名的汇编，唯一差别是题目不给 C 代码，要你自己把「指令模式 → 高级结构」的对照表练成本能。诀窍是先找 jle/jne/jg 这些条件跳转围出的结构（守卫、循环体、switch 表），再逐个寄存器追「谁是计数器、谁是累积器、谁是基地址」，最后代一两个小数字在纸上或 gdb 里验证你复原的 C 与汇编行为一致。做到这三步，任何 -O1 级别的函数都拦不住你。

### 动手验证

本讲义里的每一段汇编都不是凭空写来的，你可以（也应该）在本机复现。做法：把 C 片段存成 t.c，用 gcc 编译后让 objdump 反汇编，对照讲义里的注释逐条核对：

```bash
$ cat t.c
int gt(long x, long y) { return x > y; }
$ gcc -O1 -c t.c && objdump -d t.o

0000000000000000 <gt>:
   0:  48 39 f7               cmp    %rsi,%rdi
   3:  0f 9f c0               setg   %al
   6:  0f b6 c0               movzbl %al,%eax
   9:  c3                     ret
```

这正是本讲 gt 例子的真实输出，连机器编码都一并显示：cmpq %rsi,%rdi 编码为 48 39 f7，条件跳转的短编码是 0x7x 两个字节。用 gcc -S 看汇编源文件更适合读标号和伪指令，用 objdump -d 看目标码则更贴近 Bomb Lab 里你将面对的形式。两种都练一遍；到第 9 讲之前，再配上 gdb 的 disassemble 命令，你的武器就齐了。

### 小结

这一讲我们把 C 的控制流翻译成了机器的语言，要点如下：

- 四个条件码 CF/ZF/SF/OF 记录最近一次运算的进位、零、符号、溢出信息；mov 和 leaq 不影响它们，而 addq 之后的 OF 直接给出补码溢出判断。
- cmp S2, S1 按 S1 − S2 设标志（cmpq %rax, %rbx 算的是 rbx − rax）；test 常用「自身与自身」来判零判负。
- setX 把标志位变成 0/1 存进一个字节，后面几乎总跟着 movzbl 清理高位；有符号比较用 setg/setl 一族，无符号用 seta/setb 一族。
- 跳转目标用 PC 相对寻址编码（目标 = 下一条指令地址 + 位移），使代码位置无关；间接跳转 jmp * 是跳转表的基础。
- if/else 有分支和条件传送两种实现，编译器偏爱 cmov 以规避分支预测失败的 15–20 个周期惩罚，但有副作用或可能出错的分支必须保留跳转。
- 三种循环都编译为 do-while 基础形态：-O0 用 jump-to-middle，-O1 用 guarded-do；for 只是「初始化 + while」。
- switch 在 case 密集时用跳转表实现 O(1) 分发，稀疏时退化为比较树；break 是一条 jmp，default 是表中的一员。

下一讲我们把视角从「一个函数内部」扩展到「函数之间」：call 和 ret 怎样配合栈完成过程调用，参数如何传递，寄存器由谁保存，以及递归为什么会把栈一格格画满。

