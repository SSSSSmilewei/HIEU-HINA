> 本讲义由海纳协会依据 CMU 15-213/18-213 Fall 2015 官方幻灯片与《深入理解计算机系统（Computer Systems: A Programmer's Perspective，第 3 版）》自编，用于站内双语教学；概念与例题版权归原课程组与教材作者所有，仅限本校非商业学习交流使用。

## 第 8 讲：机器级编程 IV：数据

前两讲解决了「控制」：跳转、过程、递归。这一讲解决「数据」：数组、多维数组、指针、结构体、联合体在内存里到底长什么样。C 程序员每天写 a[i]、p->x、sizeof，却很少想过它们在机器层的全部含义——其实一条寻址指令就够表达其中的大部分。学完本讲你应该能徒手画出任何声明对应的内存布局，能从一条 mov 的寻址表达式反推出源码的数据结构，也能回答面试经典题「为什么 sizeof(那个结构体) 是 24 而不是 17」。本讲所有汇编与 sizeof 数字均在 gcc 上实测核对。

### 一维数组

C 的声明 T A[N] 一句话包含两层含义。其一，它在内存里申请了一块 N × sizeof(T) 字节的连续空间；其二，A 这个名字是「指向数组首元素的常量指针」——A 的值就是 A[0] 的地址，不可赋值。数组名和指针的区别只有这一条（以及 sizeof 行为不同），其他场合下数组名都「退化」成指针使用。

$$\text{sizeof}(A) = N \times \text{sizeof}(T)$$

指针运算 T *p + i 的尺度由类型决定：p 前进 i 格，地址前进 i × sizeof(T) 字节。int *p 加 1，地址加 4；double *p 加 1，地址加 8；char *p 加 1，地址才真的加 1。反过来说，两个指向同一数组元素的指针相减，得到的是「相差几个元素」而不是「相差几个字节」。看一个实测例子：

```c
long poffset(int *a, long i)
{
    return (long)(a + i);
}
```

gcc -O1 只生成一条地址计算指令：

```asm
poffset:
    leaq    (%rdi,%rsi,4), %rax   # a + 4*i, ready to be returned as a long
    ret
```

sizeof(int) = 4 被直接编进比例因子 s=4。编译器从类型读出尺度、从声明读出数组大小，然后把这些信息溶进每一条指令的寻址字段——这就是「类型不进机器码、但类型决定机器码」的又一实例。

a[i] 与 *(a+i) 完全等价，翻译成寻址就是「基地址 + 缩放后的下标」。x86-64 把这件事做成了一条通用语法 D(Rb,Ri,s)，读作「地址 = Rb + Ri·s + D」：

| 寻址形式 | 实际地址 |
| --- | --- |
| (Rb) | Reg[Rb] |
| D(Rb) | Reg[Rb] + D |
| D(Rb,Ri) | Reg[Rb] + Reg[Ri] + D |
| (Rb,Ri,s) | Reg[Rb] + Reg[Ri]·s |
| D(Rb,Ri,s) | Reg[Rb] + Reg[Ri]·s + D |

前几讲你已经在到处见它：movzbl 4(%rdi,%rsi,8),%eax（第 7 讲的结构体数组）、jmp *.L4(,%rsi,8)（第 6 讲的跳转表）、movq %fs:40,-8(%rbp)（栈保护）。一维数组下标访问 D=0、s=sizeof(T)，是最简单的特例。

围绕指针还有两条常用结论。其一，指向同一数组元素的两个指针相减，结果是「相差几个元素」，类型是 ptrdiff_t：p2 − p1 的原始字节数会被 sizeof(T) 除掉。其二，「元素个数」的惯用写法 sizeof(A)/sizeof(A[0]) 之所以成立，正是靠了开头的两层含义：整个数组的字节数除以单个元素的字节数。

还有一个新手必踩的坑：数组传进函数就退化成了指针，sizeof 随之失效。`int a[10]` 传给 `f(int a[])` 后，f 里 sizeof(a) 得到的是指针的 8 字节，不是 40。所以任何接收数组的函数都必须「大小另传」，`f(int a[], long n)` 里 n 从头来。C 的数组在类型系统里是「二等公民」，大小这个信息一到函数边界就丢了——这是无数越界 bug 的制度性根源，也是第 9 讲安全话题的第一块背景板。

### 多维数组

二维数组 int P[6][8] 在内存里就是 48 个 int 依次排开，C 采用行主序（row-major order）：先存完第 0 行的 8 个，再存第 1 行。没有「行」这种实体，「二维」只存在于编译器的乘法里：

$$\text{Addr}(P[i][j]) = P_0 + (i \cdot N + j) \cdot \text{sizeof}(T)$$

其中 N 是列数。P[i] 的类型是 int *，值等于 P_0 + i·N·4；P[i][j] 就是普通的一维访问了。看实测：

```c
long get(int P[6][8], long i, long j)
{
    return P[i][j];
}
```

gcc -O1 输出：

```asm
get:
    salq    $5, %rsi          # i * 32  (one row = 8 * 4 bytes)
    addq    %rsi, %rdi       # P + row offset
    movslq  (%rdi,%rdx,4), %rax   # load P[i][j], scale 4 for int
    ret
```

注意 i·N·4 中的乘法被编译器用移位和加法强度削减掉了：行字节数 8×4=32 是编译期常量，salq $5 一步算出 i·32。这一手成立的前提是 N 在编译期已知；N 一旦变成运行期变量（马上讲的变长数组），乘法就得老老实实用 imul 指令在运行期算。

更高维同理：int Q[2][3][4] 的 Q[i][j][k] 地址是 Q_0 + ((i·3 + j)·4 + k)·4，行主序逐层展开。做题时不必背公式，把「右边下标变化最快」记成「内存里 k 连续、j 次之、i 最慢」就不会错。拿一个具体元素验算：Q[1][2][3] 的偏移是 ((1·3+2)·4+3)·4 = (5·4+3)·4 = 92 字节，画一张 2×3×4 的格子表逐层数过去，答案一致。

遍历多维数组时循环的写法直接决定性能：外层 i、中层 j、内层 k 的顺序正好顺着内存地址增长的方向，缓存一次拿到的整块都被用完；反过来 k 在最外层，每次访问都跳过整行，地址跳来跳去缓存全扑空。这个话题第 11、12 讲会正式展开，这里先把「行主序 + 循环顺序」记进直觉。

### 指针数组与多级指针

int *U[3] 和 int U[3][3] 是两种完全不同的东西：前者是「三个指针」组成的数组，占 3×8=24 字节；后者是九个 int，占 36 字节。前者的每个元素可以指向任何地方，后者的元素被焊死在一张连续表上。C 标准库的 main 参数 char *argv[] 就是指针数组——一个装着字符串地址的数组，最后一个元素是 NULL。

```text
int *U[3]                     int U2[3][3]
U ──▶ [U[0] ──▶ 7 ]           U2 ──▶ [ 1  2  3 ]
      [U[1] ──▶ 9 ]                  [ 4  5  6 ]
      [U[2] ──▶ 2 ]                  [ 7  8  9 ]
      24 bytes total            36 bytes, contiguous
```

多级指针 `int **pp` 是「指向指针的指针」，解引用两次才到 int。访问 U[i] 用一次寻址（取 U[i]），再访问 *U[i] 用第二次（取所指整数）；而访问 U2[i][j] 始终只是一条 D(Rb,Ri,s)。两种「二维结构」在汇编层一看便知：一条寻址的是真二维数组，两次 load 的是指针数组。反汇编时这个差异是你判断数据结构的重要线索。

指针数组最常见的实战是命令行参数：main(int argc, char *argv[]) 的 argv 是「装着字符串地址的数组」，argv[argc] 为 NULL 作为结束哨兵。遍历它就是顺着指针数组逐个解引用，直到撞上 NULL：

```c
for (char **p = argv; *p != NULL; p++)
    printf("%s\n", *p);   /* p is char**, *p is one string */
```

注意 p 的类型是 `char **`：p 走在指针数组上，步长 8；*p 是 `char *`，交给 %s 的是字符串首地址。同一行代码里两级指针各干各的活，正是本节两个概念的合流。

### 变长数组 VLA

C99 允许用运行期才能确定的值声明数组：long a[n]，n 是个变量。这类变长数组（Variable-Length Array，VLA）的存储仍在栈帧里分配（大小在函数入口时按当时的 n 动态扣减 %rsp），但「列数」不再是编译期常量，所以上一节编译器偷偷省掉的乘法必须回到代码里：

```c
long vget(long n, long m, long a[n][m], long i, long j)
{
    return a[i][j];
}
```

gcc -O1 输出：

```asm
vget:
    imulq   %rcx, %rsi       # m * i   (m is a runtime value: real multiply)
    salq    $3, %r8          # j * 8
    leaq    (%r8,%rsi,8), %rax   # (i*m + j) * sizeof(long)
    movq    (%rdx,%rax), %rax   # load a[i][j]
    ret
```

与固定尺寸的 get 相比，多了一条货真价实的 imulq：因为 m 是参数，编译器无法在编译期算出行的步长。VLA 方便，但坑也实在：栈空间有限、大小不可控、数组太大直接把栈打穿（还记得第 7 讲「栈没有边界检查」吗）。生产代码里 VLA 通常被 malloc + 手动下标取代，但面试和读代码时你得认识它。

### 结构体：成员的排布

结构体 struct 把不同类型的成员装进一块连续内存，编译器为每个成员记下偏移量。成员访问 r->i 翻译成「基地址 + 常数偏移」，比数组还简单——偏移在编译期定死。看实测：

```c
struct rec {
    int a[3];
    int i;
};

int geta(struct rec *r, long k) { return r->a[k]; }
int geti(struct rec *r)        { return r->i; }
```

gcc -O1 输出：

```asm
geta:
    movl    (%rdi,%rsi,4), %eax   # r->a[k]: base + 4*k, offset 0
    ret
geti:
    movl    12(%rdi), %eax       # r->i: offset = 3 * sizeof(int) = 12
    ret
```

r->a[k] 落到 D=0 的寻址；r->i 的偏移 12 是「前面数组占 3×4 字节」推出来的。嵌套结构体、结构体数组都是同一套加法：A[i].c 上一讲已经见过（4(%rdi,%rsi,8)），再深的成员链 p->q.r.s 只是偏移量的逐级累加，机器层没有任何「链」。

嵌套时对齐规则照样层层生效。看一个实测过的两层结构体：

```c
struct inner { char c; int i; };          /* size 8, align 4 */
struct outer { char a; struct inner in; long d; };
```

outer 的大小是 24，成员偏移分别是 a 在 0、in 在 4、d 在 16。推算过程：a 占 0；in 的对齐值是 4（继承 inner 里 int 的对齐），所以从 4 开始，c 在 4、i 在 8，in 占满 4–11；d 对齐 8，占 16–23 这 8 个字节；总大小 24。内层结构体的「自身对齐」就这样穿透到外层布局里——把规则当递归定义用，多大的嵌套都能手算。

### 对齐：sizeof 的隐藏规则

为什么结构体成员不紧凑排列？为什么 sizeof 算出来总带着「零头」？答案是对齐（alignment）：x86-64 要求（准确说是强烈偏好）每个 K 字节大小的对象放在 K 的倍数地址上——int 放 4 的倍数地址、指针和 double 放 8 的倍数地址、char 随便。编译器因此给结构体立了三条规矩：

- 任何大小为 K 的成员，偏移量必须是 K 的倍数（自身对齐）；
- 结构体的总大小必须补齐到「最大成员对齐值」的倍数（圆整）；
- 结构体整体的对齐值等于其最大成员的对齐值，嵌套时逐层向上继承。

三个经典例子（本机 gcc 实测）：

```c
struct S1 { char c; int i[2]; double v; };
struct S2 { double v; int i[2]; char c; };
struct S3 { short s[3]; char c; };
```

| 结构体 | sizeof | 关键偏移 | 布局解读 |
| --- | --- | --- | --- |
| S1 | 24 | i 在 4，v 在 16 | c 占 0，补 1–3；i 占 4–11；补 12–15；v 占 16–23 |
| S2 | 24 | i 在 8，c 在 16 | v 占 0–7；i 占 8–15；c 占 16，尾部补 17–23 |
| S3 | 8 | c 在 6 | s 占 0–5；c 占 6，按 2 圆整到 8 |

S1 和 S2 成员相同、只换了声明顺序，大小恰好都是 24，但填充的位置不同；S3 的尾部填充最容易被忽视——c 之后看似只用了 7 字节，但结构体大小必须圆整到最大对齐值 2 的倍数。再练两个：struct {char c; int i; char d;} 大小 12（0、4–7、8，尾部补到 12）；struct {double v; int i; char c;} 大小 16（0–7、8–11、12，尾部补到 16）。手法就是画格子：每个成员从满足自身对齐的最早位置起放，最后按最大对齐值补尾。

为什么硬件要这么讲究？内存系统按「对齐的字」取数：现代接口一次传输 8 或 16 字节，且天然以对齐块为单位；一个跨两个对齐块的 4 字节 int 得拆成两次访问再拼装。SIMD 向量指令（第 10 讲会用到）更是严格要求 16/32 字节对齐，不对齐直接触发异常。所以「对齐换性能」是写进指令集的硬约束，struct 的填充就是编译器替你交的税。也正因如此，把成员从大到小声明（先 double 再 int 再 char）通常能把填充压到最少，这是系统编程里流传最广的一条经验法则。

想知道某个类型到底按几对齐，C11 给了 _Alignof 运算符：_Alignof(struct S1) 是 8、_Alignof(struct S3) 是 2（本机实测）。想反过来强制紧凑布局，可以用 #pragma pack(1) 或 __attribute__((packed)) 把填充压掉——协议解析、文件格式这类「必须逐字节精确」的场合确实需要它，但代价是成员可能不对齐：在 x86-64 上只是慢（拆两次访存），换到要求严格对齐的架构（某些 ARM、老 MIPS）就是直接硬件异常。packed 结构体尽量不要直接解引用成员，先 memcpy 到一个正常结构体再操作，是跨平台代码的稳妥姿势。

### 联合体：一块内存，多种解释

联合体 union 的所有成员共享同一段内存，大小等于最大成员（同样要按对齐圆整），任何时刻只有一个成员的值是有意义的。它的杀手锏是「位级重解释」：同一串比特，按不同类型读。C 明面上禁止 int 直接转 float，但通过 union 绕道是合法且被广泛依赖的惯例：

```c
union U { float f; unsigned u; };

float u2f(unsigned u) { union U x; x.u = u; return x.f; }
unsigned f2u(float f) { union U x; x.f = f; return x.u; }
```

gcc -O1 的翻译毫不含糊——连搬运都省了，只是换了个寄存器组名：

```asm
u2f:
    movd    %edi, %xmm0     # the same 32 bits, now a float
    ret
f2u:
    movd    %xmm0, %eax     # the same 32 bits, now an unsigned
    ret
```

movd 在整数寄存器和 XMM 寄存器间原样搬运 32 个比特。这正是第 4 讲浮点格式实验的底层钥匙：f2u(1.5f) 拿到的 0x3FC00000，就是 IEEE 754 的符号、指数、尾数排排坐。需要留心字节序：union 按字节重解释（比如 char 数组读 int）时，小端机上低位字节在前，大端机相反——依赖字节序的代码不可移植。

字节序不用背，union 一步就能探明（本机实测，输出证明这台机器是小端）：

```bash
$ cat endian.c
#include <stdio.h>
int main(void) {
    union { unsigned u; unsigned char c[4]; } x;
    x.u = 0x11223344;
    printf("c[0]=%02x c[1]=%02x c[2]=%02x c[3]=%02x\n",
           x.c[0], x.c[1], x.c[2], x.c[3]);
    return 0;
}
$ gcc endian.c && ./a.out
c[0]=44 c[1]=33 c[2]=22 c[3]=11
```

x.u 的最低位字节 0x44 落在 c[0]：低位字节存在最低地址，小端机。把同一程序放到大端机上跑，会输出 c[0]=11。网络传输规定先传高位字节（网络字节序即大端），所以套接字编程里 htonl/htons 一族的转换函数，干的就是这个小实验展示的活。

union 更日常的用法是「带判别字段的记录」：用一个 tag 成员声明当前哪个解读是有效的，同一块空间在不同时刻扮演不同角色。例如一个既存整数又存指针的字段：

```c
enum tag_t { T_INT, T_PTR };

struct value {
    enum tag_t tag;         /* which member is live right now */
    union {
        long i;
        void *p;
    } as;
};
```

access 前先看 tag，tag 说 T_INT 就读 as.i，说 T_PTR 就读 as.p 并把它当指针用。所有带「类型标签」的运行时系统（解释器的值栈、JSON 对象、动态类型语言的变量）底层都是这个模式。省空间是顺带的，本质是用「谁来解释」这一信息换来了类型安全。

把判别字段和 union 装进同一个结构体，是 sizeof 练习题的高频变式。实测一个：struct tagged { char tag; union { double v; char s[9]; } u; }，大小 24、对齐 8。推算：tag 占 0；u 的对齐值是 8（由 double 决定），所以补 1–7，u 从 8 开始；u 自己的大小是 9 圆整到 16（对齐 8），占 8–23；总大小 24。注意「union 大小 = 最大成员按对齐圆整」这条规则和结构体一样从内部生效，所以 char s[9] 硬生生把 union 撑到了 16。这类题的通用套路：先算内层（union 或嵌套 struct）的大小和对齐，再把内层当成一个「大小已知、对齐已知」的普通成员放进外层做第二次布局。

### 结构体内的数组与柔性数组

结构体的成员可以是数组：int a[3] 嵌在 struct 里，就是 12 字节的内嵌区间，访问 r->a[k] 依旧一条寻址。但 C 里还有一种「不写死大小」的数组写法——柔性数组成员（flexible array member，C99）：结构体最后一个成员写成空方括号：

```c
struct line {
    long len;
    char chars[];
};

struct line *mkline(long n)
{
    struct line *p = malloc(sizeof(struct line) + n);
    p->len = n;
    return p;
}
```

sizeof(struct line) 只算到 chars 之前（本机实测 8），真正的字符区要靠 malloc 时多要 n 字节拼在后面。gcc -O1 的 mkline 也把这层关系写得很直白：

```asm
mkline:
    pushq   %rbx
    movq    %rdi, %rbx       # save n
    leaq    8(%rdi), %rdi    # sizeof(struct line) + n
    call    malloc
    movq    %rbx, (%rax)     # p->len = n
    popq    %rbx
    ret
```

leaq 8(%rdi),%rdi 里的 8 就是 sizeof(struct line)：头部一个 long，数据区紧贴其后、长度由 len 记录。变长缓冲、零拷贝协议头、数据库行记录，全是这个「定长头 + 柔性尾」的模式。访问 chars[k] 时编译器只做 8(%rdi) + k 的加法——数组不存在，存在的只有约定。

### 内存布局鸟瞰

把本讲的所有对象放进一张图，x86-64 小端机：

```text
int a[4]              struct T { int x; char c; }    union V { int i; float f; char s[8]; }

0 : [ a[0] ]          0 : [ x        ]               0 : [ i | f ]  <- all overlap
4 : [ a[1] ]          4 : [ c  | pad ]               4 : [ s[4..7] ]
8 : [ a[2] ]            sizeof = 8, align 4          sizeof = 8, align 4
12: [ a[3] ]            (3 bytes of tail padding)
  sizeof = 16, align 4
```

三个对象、三种性格：数组是「同类型等距排列」，寻址永远是 base + s·i；结构体是「异类型拼盘」，偏移由声明顺序和对齐规则唯一决定；联合体是「多演员一个舞台」，谁出场由 tag 说了算。读反汇编时，看到 movl (%rdi,%rsi,4),%eax 是 int 数组或 int 成员数组；看到 movl 12(%rdi),%eax 是结构体第 N 个成员；看到两次 load 隔着 store，中间多半是个指针数组。机器不藏数据，只等你按图索骥。

### 动手验证

本讲的 sizeof 和偏移量结论全部可以复现。把三个结构体写进一个程序，用 printf 逐个打印：

```bash
$ gcc align.c && ./a.out
S1 24 8
S2 24 8
S3 8 2
P1 12 P2 24 P3 24 P4 8
offsets: S1.i=4 S1.v=16 | S2.i=8 S2.c=16 | S3.c=6
```

每行依次是 sizeof 与 _Alignof。改动成员顺序重新编译，看填充怎么搬家：把 S1 改成 {double v; int i[2]; char c;}（即 S2），大小不变、偏移全变。再对照 gcc -S 或 objdump 里的寻址表达式（比如 movq 16(%rdi),%rax 取 v），确认「偏移表」与「指令」一一对应。做 Data Lab 的位运算题时你练的是比特；这一讲练的是字节排布，两者合起来，数据在机器里的形态就没有死角了。

### 小结

- T A[N] 既是 N·sizeof(T) 字节的连续内存，也是「指向首元素的常量指针」；指针运算按 sizeof(T) 缩放。
- 一切下标访问都化成 D(Rb,Ri,s) 一条寻址：地址 = 基址 + 下标 × 尺度 + 偏移。
- 多维数组按行主序平铺，Addr(P[i][j]) = P₀ + (i·N + j)·sizeof(T)；N 为常量时编译器用移位削掉乘法。
- 指针数组 ≠ 二维数组：前者每行一个指针（访问要两次寻址），后者整块平铺（一次寻址）。
- VLA 把数组大小推迟到运行期，代价是寻址里出现真实的 imul 和栈上动态分配。
- 对齐三规则（成员自身对齐、尾部圆整、对齐值继承）决定 sizeof；「成员从大到小声明」能把填充压到最少。
- 联合体共享存储，配合 tag 做判别字段，配合 movd 做位级重解释；柔性数组实现「定长头 + 变长尾」。

数据布局清楚了，栈上「数据被越界写入会发生什么」就有了一幅精确的地图——下一讲把这张地图带到安全领域：缓冲区溢出的机理、现代操作系统的三道防线，以及攻击者与防御者的攻防史。

