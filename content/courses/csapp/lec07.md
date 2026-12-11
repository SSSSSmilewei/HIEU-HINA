> 本讲义由海纳协会依据 CMU 15-213/18-213 Fall 2015 官方幻灯片与《深入理解计算机系统（Computer Systems: A Programmer's Perspective，第 3 版）》自编，用于站内双语教学；概念与例题版权归原课程组与教材作者所有，仅限本校非商业学习交流使用。

## 第 7 讲：机器级编程 III：过程

到目前为止我们只研究过一个函数内部的代码。真实程序由成千上万个互相调用的函数组成，这一讲研究「过程」（procedure，C 里叫函数）在机器层是怎么实现的：调用者把控制权和参数交给被调用者，被调用者算出结果、恢复现场、把控制权交回来。所有这些配合靠三样东西完成——栈、call/ret 指令、以及一套写进 ABI（Application Binary Interface，应用二进制接口）的寄存器约定。理解了这三样，「函数调用不过是把返回地址压栈」这句话才算真正落地，递归也不再神秘：它不过是同一个机制套了自己一层。本讲的全部汇编片段均在本机 gcc 上编译核对过。

### 栈：过程调用的基础设施

x86-64 的栈在内存里向低地址生长：压入数据时 %rsp 减小，弹出时增大。%rsp（栈指针，stack pointer）永远指向栈顶最新压入的那 8 个字节。读写栈的专用指令是 pushq 和 popq：

```asm
pushq   %rbp                # equivalent to: subq $8,%rsp ; movq %rbp,(%rsp)
popq    %rbp                # equivalent to: movq (%rsp),%rbp ; addq $8,%rsp
```

pushq 先把 %rsp 减 8，再把数据写进新栈顶；popq 反过来，先取数据再把 %rsp 加 8。两条等价展开值得背下来——编译器有时直接用 sub/mov 组合操作栈，反汇编时看到要能认出来。注意 popq 取走数据时并不清空那 8 个字节，只是把指针挪走，栈上的旧数据要等到下次 push 才被覆盖；调试时在「弹出的栈」里还能看到旧值，这不是 bug，是栈的本性。

为什么函数调用要用栈？因为调用关系天然是「后进先出」：最后被调用的函数最先返回。每个函数在栈上占一段连续内存，称为栈帧（stack frame），里面放着它自己的局部变量、保存的寄存器值和返回地址；函数返回，帧作废，%rsp 一抬高就整体回收，不需要任何显式的清理代码。递归之所以「免费」，正是因为每一层调用都自动获得一个全新的栈帧。

有一点必须提前戳破：栈没有边界检查。%rsp 本身只是个普通寄存器，压过界不会有任何警报，数据会悄无声息地踩进别的内存区域。操作系统给每个线程划定的栈空间是有限的（Linux 默认 8 MiB，可用 ulimit -s 查看），越界的写入要么撞上栈底的保护页让程序立刻崩溃，要么更糟——神不知鬼不觉地改写了别处的数据。第 9 讲的缓冲区溢出攻击，攻击的正是「没有边界检查」这一点。

### call 与 ret 指令

过程调用的核心是一对指令。call label 做两件事：把「返回地址」——也就是 call 之前一条指令的地址——压入栈，然后跳到 label。ret 则把栈顶的返回地址弹进 %rip，使执行回到当初 call 的下一条指令。

```asm
main:
    ...
    call    mult2           # push return address, then jump to mult2
    ...                     # execution resumes here after mult2 returns
mult2:
    ...
    ret                     # pop the return address into %rip
```

这对指令的配合解释了一个朴素的问题：CPU 怎么知道函数执行完该回到哪里？答案不在指令里，而在栈上——每层调用都把「回家的路」写进栈。也正因为返回地址就躺在缓冲区旁边的栈上，攻击者覆盖它就能劫持控制流，这是第 9 讲缓冲区溢出攻击的全部前提，先按下不表。

返回地址为什么放栈上而不是某个寄存器里？因为调用会嵌套：mult2 内部还要再 call 别人，若返回地址放寄存器，第二次调用就会覆盖第一次的，还得专门保存这个寄存器——保存到哪儿去？还是栈。把返回地址直接放栈上，等于让「保存」这个动作自动发生在 call 指令里，嵌套多少层都不乱，这是用数据结构（LIFO）匹配访问模式（嵌套调用）的教科书式设计。

调用也支持间接形式：call *%rax 通过寄存器里的地址调用（C 的函数指针就是这样实现的），call *(%rax) 先从内存取目标地址再调用。第 6 讲的一切跳转规则在这里同样适用，只是 call 多压了一个返回地址。

### x86-64 的栈帧布局

被 call 进入函数时它看到的栈，从低到高是：自己的部分参数、返回地址、调用者的栈帧。函数接着执行时会在返回地址下方扩展出属于自己的帧。一个典型的 x86-64 栈帧包含：

- 返回地址（由 call 指令压入）；
- 需要保护的被调用者保存寄存器（用到才压）；
- 放不进寄存器的局部变量和临时值；
- 为了满足对齐要求而填充的空白字节；
- 本函数再调用别人时，替被调用者压入的第 7 个及以后的参数。

一个重要的历史变化：32 位时代每个函数都用 %rbp（基指针，base pointer）框住自己的帧——先 push 旧 %rbp，再 mov %rsp,%rbp，局部变量一律以 %rbp 定位，%rsp 则随参数压入弹出自由移动。x86-64 上这层「帧指针」默认被取消了：编译器只用 %rsp 相对寻址就能定位所有局部变量（每个函数自己知道把 %rsp 移了多少），省出的 %rbp 退回通用寄存器池。代价是 %rsp 在函数体内被挪来挪去时，局部变量的偏移要跟着重算——这是编译器的工作，读汇编时你只需要记得「一切相对 %rsp」。当然，编译器仍会在调试信息里记录帧布局，gdb 的回溯靠的是 .cfi 元数据而非 %rbp。

帧指针并没有绝迹。当帧的大小要到运行期才能确定时——函数里用了 alloca 或变长数组——%rsp 会被动态挪动，固定偏移随之失效，gcc 对这类函数会重新竖起 %rbp（本机验证）：

```asm
g:                          # char *p = alloca(n); ... (gcc -O1)
    pushq   %rbp
    movq    %rsp, %rbp      # %rbp is re-established: the frame is dynamic
    pushq   %r12
    pushq   %rbx
    ...
    subq    %rdi, %rsp      # alloca: %rsp moves by a runtime amount
```

所以在现代反汇编里看到 push %rbp; mov %rsp,%rbp 的开场，别急着当成没开优化的老代码——先怀疑函数里有动态栈分配。

另一条硬规矩来自 System V ABI：在执行 call 指令的那一刻，%rsp 必须是 16 的倍数（栈按 16 字节对齐，便于 SSE 指令一次搬 16 字节）。于是你会看到大量「莫名其妙」的 subq $8,%rsp 或 subq $24,%rsp——那些没有对应局部变量的栈调整，多半就是为了凑对齐。call 压入 8 字节返回地址后，函数入口处的 %rsp 恰好差 8 不是 16 的倍数，函数内部再压两个 8 字节值就重新对齐了。后面看到函数指针调用例子里那条突兀的 subq $8,%rsp 时，你就能立刻认出它的身份。

### 参数传递与返回值

x86-64 放弃了「参数全部进栈」的老办法：前 6 个整型或指针参数直接放进寄存器，只有更多参数才进栈。这 6 个寄存器的顺序是规定死的，编译器、汇编器、库全都遵守：

| 参数序号 | 寄存器 | 说明 |
| --- | --- | --- |
| 1 | %rdi | 第一个整型/指针参数 |
| 2 | %rsi | 第二个 |
| 3 | %rdx | 第三个 |
| 4 | %rcx | 第四个 |
| 5 | %r8 | 第五个 |
| 6 | %r9 | 第六个 |
| 7 及以后 | 栈 | 调用者压入，靠 %rsp 相对寻址访问 |
| 返回值 | %rax | 整型/指针返回值（16 字节以内可拆用 %rax 与 %rdx） |

浮点参数另走一组：最多 8 个浮点参数用 %xmm0–%xmm7 传递，浮点返回值放 %xmm0。整型和浮点参数各数各的序号，比如 f(int a, double x, int b) 里 a 进 %rdi、b 进 %rsi（第二个整型参数），x 进 %xmm0（第一个浮点参数）——两组编号互不干扰。

看一个 7 参数的例子：

```c
long sum7(long a1, long a2, long a3, long a4, long a5, long a6, long a7)
{
    return a1 + a2 + a3 + a4 + a5 + a6 + a7;
}
```

gcc -O1 的真实输出：

```asm
sum7:
    addq    %rsi, %rdi     # a1 + a2
    addq    %rdx, %rdi     # + a3
    addq    %rcx, %rdi     # + a4
    addq    %r8, %rdi      # + a5
    leaq    (%rdi,%r9), %rax   # + a6, keep the sum in %rax
    addq    8(%rsp), %rax  # + a7, fetched from the stack
    ret
```

最末一条 addq 8(%rsp) 值得细看。进入函数时，%rsp 指向返回地址，所以第 7 个参数——由调用者在 call 之前压进栈——恰好位于 %rsp + 8。只要函数自己没有再压栈，%rsp 的这个相对位置就一直有效。若是第 8 个参数，就在 %rsp + 16。

调用者那边是如何把第 7 个参数放上去的？看真实的调用序列（略作删减）：

```asm
g7:                         # long g7(long x) { return sum7(x,1,2,3,4,5,42); }
    pushq   $42             # stack the 7th argument at (%rsp)
    movl    $5, %r9d        # 6th argument
    movl    $4, %r8d        # 5th argument
    movl    $3, %ecx        # 4th argument
    movl    $2, %edx        # 3rd argument
    movl    $1, %esi        # 2nd argument
                            # 1st argument (x) is already in %rdi
    call    sum7            # pushes the return address on top of $42
    addq    $8, %rsp        # caller pops the stack argument
    ret
```

调用者把 42 压在栈顶，call 随后把返回地址压在它上面——所以被调用者从 %rsp+8 找到参数。sum7 返回后，由调用者负责把压进去的 8 字节弹掉（addq $8,%rsp）。谁压的谁清理，这条约定让 %rsp 在每次调用后都能回到原位。

参数再多一个，栈参数就有了「顺序」问题。看 8 参数的真实调用（gcc -O1）：

```asm
g8:                         # long g8(long x) { return sum8(x,1,2,3,4,5,42,43); }
    subq    $8, %rsp        # alignment padding: keep %rsp 16-aligned at the call
    pushq   $43             # 8th argument goes in first, deeper in the stack
    pushq   $42             # 7th argument on top: %rsp+8 inside the callee
    movl    $5, %r9d        # arguments 6 down to 2 go into registers
    movl    $4, %r8d
    movl    $3, %ecx
    movl    $2, %edx
    movl    $1, %esi
    call    sum8
    addq    $24, %rsp       # pop both stack arguments and the padding
    ret
```

栈参数是逆序压入的：第 8 个先压、第 7 个后压，于是第 7 个参数在 %rsp+8、第 8 个在 %rsp+16，地址从小到大恰好按参数序号排开。注意开头的 subq $8,%rsp：两个 push 压掉 16 字节，要保证 call 那一刻 %rsp 是 16 的倍数，就得先垫 8 字节——上一节的对齐规则在这里露出了真容。结尾的 addq $24,%rsp 一次清掉垫片和两个参数，%rsp 完好如初。

### 寄存器保存约定

寄存器只有 16 个，函数却要层层嵌套，一个寄存器免不了被多处使用。ABI 把所有寄存器分成两类，彻底解决了「调用别人会不会踩坏我的数据」的问题：

| 寄存器 | 角色 | 保存约定 |
| --- | --- | --- |
| %rax | 返回值 | caller-saved（调用者保存） |
| %rdi、%rsi、%rdx、%rcx、%r8、%r9 | 参数 1–6 | caller-saved |
| %r10、%r11 | 临时值 | caller-saved |
| %rbx、%rbp | 通用 | callee-saved（被调用者保存） |
| %r12–%r15 | 通用 | callee-saved |
| %rsp | 栈顶指针 | 特殊：返回时必须恢复原值 |

caller-saved（调用者保存）的含义是「转正不留」：你调用任何函数之前，若 %rax 等寄存器里还有用，必须自己压栈保存，因为被调用者有权随便改它们。callee-saved 则相反：被调用者如果要用 %rbx 等寄存器，必须先压栈保存、返回前恢复，保证调用者看到的值不变。一句话总结：caller-saved 的「锅」在调用者，callee-saved 的「锅」在被调用者。

这套约定让编译器能精确计算每次调用的成本：caller-saved 寄存器跨调用必失，值要么落栈要么重算；callee-saved 寄存器跨调用可用，但要付一次 push/pop 的代价。所以「循环里恰好需要 3 个活跃变量」这种代码，编译器会优先塞进 callee-saved 寄存器，让它们安稳地活过函数调用。

什么时候你会亲眼看到 push %rbx？当函数要跨 call 使用一个值时。caller-saved 寄存器里的值过一道 call 就不可信，把它复制到 %rbx-%r15 之一并 push 原值，就成了最便宜、最常见的保存手法；反过来说，反汇编里看到一个函数开头连着 push %rbx; push %r12; push %r13，可以直接推断它内部至少有三处「跨调用的活跃值」。%rbp 现在虽然是普通 callee-saved 寄存器，但因为它与栈的历史渊源，很多编译器仍然偏爱用 %rbx。

### 递归

有了栈和保存约定，递归没有任何新机制：每个递归调用都是一次普普通通的 call，每层都有自己独立的栈帧、自己的参数副本。以阶乘为例：

```c
long rfact(long n)
{
    if (n <= 1)
        return 1;
    long t = rfact(n - 1);
    return n * t;
}
```

gcc -O1 的真实输出：

```asm
rfact:
    movq    $1, %rax       # return value for the base case
    cmpq    $1, %rdi       # n : 1
    jle     .L1             # n <= 1: return 1
    pushq   %rbx           # save the caller's %rbx (callee-saved)
    movq    %rdi, %rbx     # keep n in %rbx across the recursive call
    leaq    -1(%rdi), %rdi # n - 1
    call    rfact          # recursive call: pushes a fresh return address
    imulq   %rbx, %rax     # n * rfact(n-1), %rbx still holds this frame's n
    popq    %rbx           # restore the caller's %rbx
.L1:
    ret
```

这里能看清 callee-saved 约定的实际用法：n 在 %rdi 里是 caller-saved 的，递归调用一返回就作废，所以先把 n 复制进 %rbx 保住；而 %rbx 属于被调用者保存，rfact 有义务先 push 原值、返回前 pop 还原。每次递归调用压一个返回地址、再压一个 %rbx，%rsp 就往低地址挪一段，各层的 n 互不干扰。

画出 rfact(3) 展开时的栈（从上到下地址递减）：

```text
              stack while rfact(3) is unwinding
 ─────────────────────────────────────────────────────────
 high   │ main's frame (the caller of rfact(3))
        ├──────────────────────────────────────────────
        │ return address (back into main)        ← pushed by call rfact(3)
        │ saved %rbx (main's original value)      ← pushed by pushq %rbx
        ├──────────────────────────────────────────────
        │ return address (back into rfact(3))
        │ saved %rbx = 3 (rfact(3)'s n)
        ├──────────────────────────────────────────────
        │ return address (back into rfact(2))    ← %rsp points here
 low    └──────────────────────────────────────────────
```

rfact(1) 满足 n ≤ 1 直接 ret，不再压栈。最深一层返回后，每层执行 imul、pop %rbx、ret，%rsp 一路抬高，三个乘法沿原路算回去。反过来说，递归没有免费的深度：每层固定消耗 16 字节左右，8 MiB 的默认栈大概够撑到数十万层 factorial——前提是每层像 rfact 这样精瘦；要是函数里有局部数组，帧会迅速膨胀。递归深度耗尽栈空间，%rsp 一头扎进别的内存区域，这就是「栈溢出」（stack overflow，指栈空间耗尽），与下一讲要讲的「缓冲区溢出」是两回事，但常常结伴出现。

作为对照，看同一个 rfact 不开优化（-O0）的样子，它展示了「局部变量落栈」的完整形态：

```asm
rfact:                      # compiled with -O0
    subq    $40, %rsp       # reserve a 40-byte frame for locals
    movq    %rdi, 8(%rsp)   # spill n to the stack
    cmpq    $1, 8(%rsp)     # n : 1
    jg      .L4
    movl    $1, %eax        # return 1
    jmp     .L5
.L4:
    movq    8(%rsp), %rax
    subq    $1, %rax
    movq    %rax, %rdi      # n - 1
    call    rfact
    movq    %rax, 24(%rsp)  # spill the temporary t
    movq    8(%rsp), %rax
    imulq   24(%rsp), %rax  # n * t
.L5:
    addq    $40, %rsp
    ret
```

-O0 版把参数 n 落在 8(%rsp)、临时变量 t 落在 24(%rsp)，每次用到都从栈上现取现存，每层帧 40 字节，是 -O1 版的 2.5 倍大。两个版本对照着读收获很大：-O1 的寄存器分配、值在寄存器间「寄存」的写法，本质上就是把 -O0 那些 -8(%rsp)、24(%rsp) 的栈槽换成寄存器名。

### 数组、结构体与指针作为参数

C 的数组在传参时自动「退化」为指向首元素的指针——数组内容从不整体拷贝。结构体按值传递时会被拆开装进寄存器（小的结构体甚至全部进寄存器），大的则整体压栈，所以实践中要么传指针、要么就地把结构体定义成局部的。看一个把「结构体数组」传给函数的例子：

```c
struct S {
    int i;
    char c;
};

char sc(struct S *A, long i)
{
    return A[i].c;
}
```

gcc -O1 的输出只有一条访存指令：

```asm
sc:
    movzbl  4(%rdi,%rsi,8), %eax   # byte at A + 8*i + 4
    ret
```

函数收到的 %rdi 是 A[0] 的地址，不是数组本身。寻址表达式 4(%rdi,%rsi,8) 一步算出「A 首地址 + 8·i + 4」：8 是 sizeof(struct S)（4 字节 int + 1 字节 char + 3 字节填充，对齐的知识下一讲展开），偏移 4 是成员 c 在结构体内的位置。数组求下标、结构体取成员、指针运算，在汇编层全部融进这一条复合寻址——没有「数组访问」这种指令，只有地址计算。

### 函数指针与间接调用

C 里函数名用在表达式中就是函数的地址，函数指针把「过程」变成了可以传递、存储、比较的数据。qsort 的比较器、回调注册、菜单表驱动，全都建立在它之上：

```c
long leaf3(long x) { return x * 3; }

long apply(long (*fp)(long), long x)
{
    return fp(x);
}
```

gcc -O1 的输出：

```asm
apply:
    subq    $8, %rsp        # alignment padding only: no frame data needed
    movq    %rdi, %rax      # the function pointer
    movq    %rsi, %rdi      # shift the 2nd argument into the 1st slot
    call    *%rax           # call through the function pointer
    addq    $8, %rsp
    ret
```

call *%rax 就是函数指针的全部秘密：目标地址在寄存器里，与 jmp *%rax 一脉相承。注意两个细节：fp 在 %rdi（第一个参数），但被调函数也用 %rdi 收自己的第一个参数，所以先用 movq %rsi,%rax 系列倒腾寄存器——编译器必须把「我的参数」翻译成「它的参数」；另外那条 subq $8,%rsp 依然只为对齐服务，这个函数没有局部变量。读反汇编时看到 call 后面跟 * 形式，源码里八成有函数指针或虚函数调用。

### 局部变量与寄存器缓存

最后一块拼图：局部变量放哪？答案取决于优化等级和寄存器余量。开优化时，编译器把热点变量直接缓存（cache）在寄存器里，连一次访存都不留；-O0 时为了方便调试，所有局部变量老老实实落在栈上，用 %rsp 相对寻址读写，于是代码里满是 movq %rdi,-8(%rsp) 这类「先落栈再取回」的来回搬运——上一节 rfact 的对照已经把两种形态摆在了一起。同一个函数，-O0 和 -O2 的汇编可能面目全非，所以拿到一段汇编，第一件事永远是确认它是以什么优化等级编译的。

最能体现「寄存器即一切」的是不碰栈的函数。叶函数（leaf function，不再调用任何函数）连返回地址以下的栈都不用扩展：

```c
long leaf3(long x)
{
    return x * 3;
}
```

gcc -O1 输出，连 push 都没有：

```asm
leaf3:
    leaq    (%rdi,%rdi,2), %rax   # x + x*2 == x*3
    ret
```

%rsp 原封未动，返回地址也没人碰。对比 rfact 每层压 16 字节，可以看出栈帧的伸缩完全是按需的：编译器精确知道每个函数需要哪些寄存器、几个栈上临时位，帧越小越好。Bomb Lab 拆到第五、六关时，你会在 objdump 里同时见到这两种极端，届时回头翻这一节，感觉会完全不同。

### 动手验证

同样的方法适用于本讲所有片段。以 sum7 为例，在本机复现一遍：

```bash
$ cat p.c
long sum7(long a1, long a2, long a3, long a4, long a5, long a6, long a7) {
    return a1+a2+a3+a4+a5+a6+a7;
}
$ gcc -O1 -c p.c && objdump -d p.o

0000000000000000 <sum7>:
   0:  48 01 f7               add    %rsi,%rdi
   3:  48 01 d7               add    %rdx,%rdi
   6:  48 01 cf               add    %rcx,%rdi
   9:  4c 01 c7               add    %r8,%rdi
   c:  4a 8d 04 0f            lea    (%rdi,%r9,1),%rax
  10:  48 03 44 24 08         add    0x8(%rsp),%rax
  15:  c3                     ret
```

每条指令左侧的十六进制是机器编码：48 前缀表示 64 位寄存器操作，末尾指令 48 03 44 24 08 里的字节 08 正是 8(%rsp) 里的那个 8。给自己布置一个练习：给 sum7 加上第八个参数，重新编译，看 0x10(%rsp) 怎么出现——这是检验你是否真懂栈参数位置的最好办法。递归栈帧的变化则适合用 gdb 亲自走一遍：break rfact 之后连续单步，每次 call 前后各 print 一次 $rsp，观察上一节那张栈图如何在眼前一格格长出来。

### 小结

把这一讲收进工具箱：

- 栈向低地址生长，%rsp 指向栈顶；pushq/popq 的语义等价于「sub/mov 与 mov/add」的组合；栈没有边界检查，Linux 默认只给 8 MiB。
- call 压返回地址再跳转，ret 弹出返回地址；函数「知道回哪」全靠栈上这 8 个字节，嵌套调用天然匹配 LIFO 结构。
- x86-64 不再用 %rbp 当帧指针，一切局部变量相对 %rsp 寻址；call 时刻 %rsp 须 16 字节对齐，多余的 subq $8 多半是垫片。
- 前 6 个整型参数在 %rdi %rsi %rdx %rcx %r8 %r9，第 7 个起进栈且逆序压入（第 7 个在 %rsp+8、第 8 个在 %rsp+16），返回值在 %rax，浮点走 %xmm 系列。
- 寄存器分 caller-saved 与 callee-saved 两类；递归没有特殊机制，每层一个栈帧，靠保存约定维持各层变量互不踩踏。
- 数组传参传的是首地址，A[i].c 这样的访问在汇编层就是一条复合寻址 D(Rb,Ri,s)；函数指针调用是 call *%rax。

下一讲把镜头从控制流移向数据：数组怎么用一条寻址指令取到任意元素，多维数组怎么排布，结构体为什么会有「填充」，以及对齐规则如何决定 sizeof 的答案。

