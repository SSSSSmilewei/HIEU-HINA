> 本讲义由海纳协会依据 CMU 15-213/18-213 Fall 2015 官方幻灯片与《深入理解计算机系统（Computer Systems: A Programmer's Perspective，第 3 版）》自编，用于站内双语教学；概念与例题版权归原课程组与教材作者所有，仅限本校非商业学习交流使用。

## 第 10 讲：程序优化

从第 5 讲到这里，你已经能读懂编译器吐出的任何代码；这一讲反过来问：怎么让编译器替你跑得更快？答案分三层。第一层是认知：编译器的优化保守到什么程度、为什么有些明明「显然」的变换它死活不做——不理解它的难处，就只会抱怨它。第二层是手段：代码移动、强度削减、消除重复访存、打破依赖链、SIMD，这是几十年沉淀下来的手工优化工具箱。第三层是纪律：先测量、再优化、再测量，CPE 是尺，Amdahl 是刹车。本讲的汇编与结论均在本机 gcc 上验证过，能复现的都给了命令。

### 编译器的能与不能

优化编译器有一条铁律：必须对一切可能的输入保持程序的可观察行为。它不是不知道你的循环里 `*dest` 每轮都一样，而是它无法证明「一样」。两个机制把编译器捆住了手脚。

第一个机制是别名（aliasing）：两个不同的名字可能指向同一块内存。看这个把数组连乘进 *dest 的函数：

```c
void combine3(double *d, long n, double *dest)
{
    *dest = 1.0;
    for (long i = 0; i < n; i++)
        *dest = *dest * d[i];
}
```

gcc -O2 的真实输出：

```asm
combine3:                     # gcc -O2, real output
    movsd   .LC0(%rip), %xmm0
    movsd   %xmm0, (%rdx)     # *dest = 1.0
    testq   %rsi, %rsi
    jle     .L11
    leaq    (%rdi,%rsi,8), %rax
.L13:
    mulsd   (%rdi), %xmm0     # acc *= d[i]
    addq    $8, %rdi
    movsd   %xmm0, (%rdx)     # the store CANNOT be hoisted out of the loop
    cmpq    %rax, %rdi
    jne     .L13
.L11:
    ret
```

注意循环体里那条 movsd %xmm0,(%rdx)：累积值明明寄存在 %xmm0 里，编译器却每轮都存回 *dest。为什么？假如调用者让 dest 恰好等于 &d[0]，那么每轮写 *dest 就在改写下一个要乘的元素——语义和 dest 指向别处时完全不同。编译器不能排除这种可能，就必须保守地每轮写回。这一个 store 每循环一次就要占用一次存储端口，吞吐直接减半。

解药在源码层：把累积器搬进局部变量，循环结束后一次性写回：

```c
void combine4(double *d, long n, double *dest)
{
    double acc = 1.0;
    for (long i = 0; i < n; i++)
        acc = acc * d[i];
    *dest = acc;
}
```

局部变量的地址没有外泄，编译器能证明 acc 与 d 不相交，寄存器里一气呵成。一行源码的改动，胜过指望编译器「聪明一点」。

第二个机制是内存副作用：一次普通的内存写入，编译器不能随意增删或挪动顺序——程序可能靠它和信号处理器、其他线程甚至硬件通信。函数调用同理：编译器看不见函数体时，必须假定它会改任何全局状态。再加上浮点运算不许重组（(a+b)+c 和 a+(b+c) 在浮点下不等），三大保守来源齐了：别名、内存副作用、浮点不可结合。理解了这三条，你就明白优化是「编译器与程序员分工」：它做机械的部分（寄存器分配、指令调度、强度削减），而跨越「证明不了」门槛的部分，需要你在源码里推它一把。

优化等级大致分工如下：-O0 不优化（调试用）；-O1 做基础清理（删死代码、简化控制流），我们前几讲用它生成「可读」的汇编；-O2 开全部「安全」优化并启用内联，是发行版默认；-O3 再叠加激进策略（本讲 SIMD 一节的自动向量化就是它的手笔）。等级越高，汇编离源码越远，这也解释了为什么学汇编要配着 -O0/-O1 看、谈性能要配着 -O2/-O3 谈。

### 通用优化技巧

工具箱第一件：代码移动（code motion）——把「每轮都算、结果却不变」的表达式提出循环。最著名的反面教材是把库函数调用写进循环条件：

```c
extern size_t my_strlen(const char *s);

long copy_slow(const char *s, char *out)
{
    long n = 0;
    for (long i = 0; i < (long)my_strlen(s); i++)
        out[n++] = s[i];
    return n;
}
```

gcc -O2 的真实输出（循环头）：

```asm
.L2:
    movq    %rbp, %rdi
    call    my_strlen        # called EVERY iteration: cannot be hoisted
    cmpq    %rbx, %rax
    jg      .L3
```

my_strlen 是个看不见函数体的外部函数，编译器无法证明它每次返回相同值，只能每轮重调——拷贝一个长度 1 万的字符串，strlen 就从头扫到尾一万次，复杂度从 O(n) 荒唐地涨到 O(n²)。修正只需一行：

```c
long copy_fast(const char *s, char *out)
{
    long len = (long)my_strlen(s);   /* hoisted: called once */
    long n = 0;
    for (long i = 0; i < len; i++)
        out[n++] = s[i];
    return n;
}
```

（编译器对 strlen、memcpy 这类「内建已知」的函数会自己外提，所以本例故意用一个不透明的外部函数——真实项目里的 vec_length、哈希函数、配置查询，全是不透明的。）

第二件：强度削减（strength reduction）——用便宜的运算替换昂贵的运算。乘除 2 的幂换成移位，本机验证：

```asm
    salq    $4, %rax      # x * 16
    sarq    $2, %rax      # x / 4  (for x >= 0; signed division adds a fixup)
```

乘 16 编译成左移 4 位；除以 4 编译成右移（带符号时补一个修正）。乘一般常数也不走乘法：x*33 会被算成 (x<<5)+x。这类活编译器全包了，你不需要手写，但读汇编时要知道这是它在替你干活。

第三件：消除重复的内存读写——combine3 到 combine4 的那一改就是全部示范，不再重复。第四件：公共子表达式消除（common subexpression elimination），同一次计算用两次就存进临时变量；编译器在单表达式内做得很好，跨语句的「重复计算」仍以源码层的临时变量最保险。工具箱的共同点：它们都不改算法、不改语义，只是把程序员「写在循环里的懒」抠出来。

### 一个完整案例：小写转换

把工具箱用在一个完整例子上。任务：把字符串里的大写字母转成小写。教科书式的两种写法只差一行：

```c
extern size_t my_strlen(const char *s);   /* opaque, like a real library */

void lower1(char *s)
{
    for (long i = 0; i < (long)my_strlen(s); i++)
        if (s[i] >= 'A' && s[i] <= 'Z')
            s[i] -= 'A' - 'a';
}

void lower2(char *s)
{
    long len = (long)my_strlen(s);        /* hoisted: called once */
    for (long i = 0; i < len; i++)
        if (s[i] >= 'A' && s[i] <= 'Z')
            s[i] -= 'A' - 'a';
}
```

lower1 每轮重调 my_strlen，把 O(n) 的活干成了 O(n²)；lower2 只是把它提出循环。本机实测（20 万个字符的字符串，gcc -O2）：

```bash
$ ./lower
lower2: 0.00 s      # the hoisted version
lower1: 7.94 s      # strlen re-scanned every iteration
```

同一台机器、同一个算法、同一优化等级，一行之差是 0 秒与 8 秒的鸿沟——比率高过一万倍。这就是代码移动的分量，也是「不测量不知道」的分量：两段代码读起来几乎一模一样，profiler 一跑天差地别。这类问题有个通名：隐藏在循环条件（或下标、或哈希查询、或正则匹配）里的 O(n) 工作量，把线性算法悄悄拧成平方复杂度。写循环时养成一个反射：条件里的每个调用、每个表达式，问一句「这轮和上轮结果一样吗」——一样，就提出来。

### 度量：CPE

谈优化先定尺。用秒表度量会混入机器频率、后台负载等噪声，系统圈习惯用「每元素周期数」（Cycles Per Element，CPE）：给不同长度 n 的输入测执行周期数，对结果做线性拟合——

$$T(n) = C_0 + \text{CPE} \cdot n$$

斜率 CPE 才是算法实现的「净成本」，截距 C_0 是固定开销。测量时注意三点：n 取足够大（让固定开销占比可忽略）、重复多次取中位数（滤掉调度抖动）、用性能计数器读周期（perf stat 或 rdtsc 指令）而不是墙钟时间。后面所有结论都用 CPE 表述：combine4 的浮点乘 CPE 是 5.01，意思是每消化一个数组元素平均花 5 个周期——这个数字为什么是 5、能压到多少，正是下一节的主题。

### 指令级并行与依赖链

现代 CPU 一周期可以发射 4 条以上指令、乱序执行（out-of-order execution）：硬件自己在指令流里找互不依赖的操作并行推进。但是有一种程序结构，硬件再强也榨不出并行——依赖链（dependency chain）：

$$\text{CPE} \ge \frac{L}{K}$$

combine4 的循环体是 acc = acc * d[i]：下一轮的乘法必须等上一轮的乘法结果，乘法首尾相接排成一条串行链。链上每个环节的延迟 L 就是每轮的最低耗时。CSAPP 给出的基准延迟表（Haswell 一代）：

| 运算 | 延迟（周期） |
| --- | --- |
| 整数加 | 1 |
| 整数乘 | 3 |
| 浮点加 | 3 |
| 浮点乘 | 5 |

对上号了：浮点乘延迟 5，combine4 的浮点乘 CPE 实测 5.01——性能被依赖链锁死在延迟上，和 SIMD、发射宽度统统无关。整数加只有 1 周期延迟，所以整数加版的 combine4 早就逼近每元素 1 周期。

破链的手段是循环展开（loop unrolling）配合多个累积器（multiple accumulators）：K 个累积器把一条链拆成 K 条独立的短链，硬件同时推进 K 条，CPE 理论下界降为 L/K。展开两倍、两个累积器：

```c
void combine6_2x2(double *d, long n, double *dest)
{
    long limit = n - 1;
    double acc0 = 1.0, acc1 = 1.0;
    long i;
    for (i = 0; i < limit; i += 2) {
        acc0 = acc0 * d[i];
        acc1 = acc1 * d[i + 1];
    }
    for (; i < n; i++)
        acc0 = acc0 * d[i];
    *dest = acc0 * acc1;
}
```

acc0 与 acc1 各养一条链，互不等待。gcc -O2 对 combine4 自己也会做「2×1 展开」（一次迭代乘两个元素、仍用一条链）：

```asm
.L17:
    mulsd   (%rdi), %xmm0     # acc *= d[i]
    addq    $16, %rdi
    mulsd   -8(%rdi), %xmm0   # acc *= d[i+1]   (2x1 unrolling)
    cmpq    %rax, %rdi
    jne     .L17
```

注意展开本身只是减少了循环开销，真正的提速来自「展开 K 份 + K 个累积器」（K×K 展开）。CSAPP 在基准机上实测的浮点乘 CPE 递进：

| 版本 | 结构 | 浮点乘 CPE（实测） | 与延迟下界 L/K 的关系 |
| --- | --- | --- | --- |
| combine4 | 1 个累积器 | 5.01 | 贴着 L/1 = 5.0 |
| 2×2 展开 | 2 个累积器 | 2.51 | 贴着 L/2 = 2.5 |
| 10×10 展开 | 10 个累积器 | 0.54 | 略高于 L/10 = 0.5，停在吞吐上 |

逐步逼近理论下界 5/10 = 0.5 之后，曲线停在乘法器的发射吞吐（每周期一个乘法端口）上。这就是这类优化的终点形态：延迟不再是瓶颈，吞吐成为新的天花板，再堆累积器只会撞墙。

### SIMD 向量

同一招「让一条指令干多份活」还有个硬件级版本：SIMD（Single Instruction, Multiple Data）向量指令。128 位 XMM 寄存器可以装 2 个 double、4 个 int，一条 mulpd 让两条 lane 同时各乘一个。本机 gcc -O3 对前面的 scale 函数自动向量化（真实输出）：

```asm
.L4:                          # gcc -O3 auto-vectorization, real output
    movupd  (%rax), %xmm1    # load 2 doubles at once
    addq    $16, %rax
    mulpd   %xmm2, %xmm1     # multiply both lanes in parallel
    movups  %xmm1, -16(%rax) # store 2 doubles
    cmpq    %rdx, %rax
    jne     .L4
```

每次迭代处理两个元素，CPE 直接减半；AVX 的 256 位寄存器一次四个 double，AVX-512 八个。编译器 -O3 下能对「无依赖、连续访问、对齐良好」的循环自动向量化，但归约（像 combine 那样折算成一个数）、跨迭代依赖、花哨的下标都会让它放弃——又一个「源码写得规整，机器才有机会」的实例。手写 SIMD（intrinsics）是图像、音视频、AI 框架的日常，但对一般程序，「让 -O3 看得懂你的循环」性价比最高。

### memory-bound 与 compute-bound

优化到深处会遇到分水岭：一个程序是受计算能力限制（compute-bound），还是受内存搬运限制（memory-bound）。判断方法是做「口算测试」：算出每元素需要的运算数与字节数，与机器的每周期运算能力和带宽各自比较，哪个先饱和就是哪个瓶颈。combine 系列、向量乘 scale 是典型 compute-bound，改乘法链、上 SIMD 都有效；而大数组按大步长乱序访问、或一元素只算一步却要搬一个字节组的程序是 memory-bound——继续优化运算毫无意义，得改数据布局和访问模式（第 8 讲的行主序、第 11、12 讲的缓存命中是正题）。这给手工优化定了纪律：动手之前先测量，确定瓶颈类别，再对症下药；对错误瓶颈的「优化」是在给不疼的地方贴膏药。

### 剖析器：gprof 与 perf

测量不是拿秒表掐整个程序就完了——得知道时间花在哪。剖析器（profiler）干这个活。经典工具 gprof 三步走（需要 -pg 编译）：

```bash
$ gcc -O2 -pg prog.c -o prog
$ ./prog              # produces gmon.out
$ gprof prog gmon.out # per-function time and call graph
```

现代 Linux 的 perf 更轻量，不用改编译，采样即可：

```bash
$ perf stat ./prog               # total cycles, instructions, IPC, branch rates
$ perf record ./prog && perf report   # hotspots by function and source line
```

读报告的姿势只有一条：只优化最热的那一两个函数，其余先放着。这一条背后的数学是下一节。

### Amdahl 定律回顾

把程序的一部分加速 k 倍，整体能快多少？设该部分原占比 α，则：

$$S = \frac{1}{(1-\alpha) + \alpha / k}$$

代入两个数找感觉：把占 90% 的热点加速 3 倍，整体 1/(0.1+0.3) = 2.5 倍；把同一部分加速到无限快，整体顶多 10 倍——被剩下的 10% 死死拖住。Amdahl 定律给优化划出两条纪律：一，冷代码优化得再漂亮也不动大盘，profiler 指哪打哪；二，整机的提速上限由未优化部分决定，「全靠缓存调优把程序救活」在数学上就不成立。它同时解释了为什么 K×K 展开到 10 个累积器就停：乘法环节占比被压到很小后，加载与循环开销的占比自然凸起，继续卷同一个环节收益归零——Amdahl 的刹车踩下了。

### 小结

- 编译器必须对一切输入保守：别名（combine3 的循环内 store）、内存副作用、浮点不可结合，是它「不聪明」的三大原因；跨过证明门槛要靠源码改写（局部累积器）。
- -O1 清理、-O2 全面安全优化、-O3 含自动向量化；读汇编配 -O0/-O1，谈性能配 -O2/-O3。
- 手工三板斧：循环不变量外提（strlen 例）、强度削减（移位替乘除）、临时变量消灭重复访存与公共子表达式。
- 度量用 CPE：T(n) = C₀ + CPE·n 的斜率；perf stat / rdtsc 读周期。
- 依赖链决定下界 CPE ≥ L/K：浮点乘 L=5，故单累积器 5.01；K×K 展开配 K 个累积器实测压到 0.54（吞吐封顶）。
- SIMD 一条指令多份数据：-O3 可自动向量化规整循环；归约、依赖、花哨下标除外。
- 先判断 compute-bound 还是 memory-bound，再动手；memory-bound 的解药是数据布局，不是运算技巧。
- gprof / perf 找热点，Amdahl 定律定上限：优化永远打占比最大的环节。

官方为这一讲配有 Performance Lab 性能实验（站内未单列页面），题目就是拿本讲的思维方式优化几个图像核函数；真正的功课不在题目，而在「测量—定位—改写—再测量」的闭环本身。下一讲开始进入存储器层次：为什么「离 CPU 越近越快越贵」，以及这门物理学的账怎么算到你每一行代码上。

