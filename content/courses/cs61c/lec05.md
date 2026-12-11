> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 引言

### 学习目标

* 学习 C 内存布局的特征。
* 区分存储分配与变量声明。
* 了解变量在 C 中存储的位置，即数据被分配到哪个内存段中。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 05.3 讲 - C 内存管理：内存位置》<https://www.youtube.com/embed/Keducx5bp-g?si=tat-NaUsgv7fdlRy>

>
> 直到 8:37

### C 内存布局

到目前为止，我们已经讨论了不同数据类型如何占用空间（即编译期运算符 `sizeof` 如何与不同的局部变量声明配合工作），但还没有讨论 C 中的各种内容在内存中的存放位置。

#### 内存分配

在 C 中，有三种在内存中分配存储空间的方式：

* **局部变量声明**：要指定局部变量，请在函数内部声明它，例如在 `main()` 中。局部变量在其声明所在的函数内可访问；换句话说，C 编译器只会在其函数的**命名空间**中识别局部变量。这些变量在编译期声明并分配（这就是为什么 `sizeof` 能起作用）。
* **全局变量声明**：全局变量在函数外部声明。在全局**命名空间**中声明的变量可被每个子程序访问（`main()`、`foo()` 等）。警告：不要过度使用全局变量！虽然它们对于访问共享常量或大型表很有用，但拥有十亿个全局变量会让你写出世界上最糟糕的代码：你会面临不同例程意外修改它们的风险，并且会失去函数之间的抽象能力。全局变量在编译期声明并分配。
* **动态内存分配**：有时我们直到开始运行程序才知道需要多少空间。例如，我们可能需要从文件加载数据，而只有读取完文件的所有字节后，才知道文件中有多少数据。在这种情况下，我们可以在运行时通过调用分配函数来动态分配内存存储：`malloc` 是常用的一种。更多内容请阅读[我们讨论堆时](#sec-heap)。

根据上述描述，请注意，**存储分配**涉及预留一块内存来存放数据。**变量声明**意味着分配一块内存，并指定一个用于引用该内存的名称。由于变量是有类型的，变量声明会隐式指定要分配的内存块大小。虽然变量声明总是意味着存储分配，但反过来并不成立（例如，动态内存分配）。

#### 内存布局的四个区域

C 程序的地址空间包含 4 个区域，如图 fig-c-mem-layout 所示。

![C 地址空间示意图：text 位于最低地址，data 位于 text 之上，heap 位于 data 之上并向上增长，stack 位于高地址并向下增长。heap 与 stack 之间的阴影间隙表示可供运行时增长使用的空闲空间。](https://notes.cs61c.org/content/c-memory-management/images/c-mem-layout.png)

*C 程序内存布局。*

| 内存段 | 内容 | 内存管理 |
| :--- | :--- | :--- |
| **栈** | 局部变量、参数和返回地址 [^stack-info] | 自动；向 _下_ 增长[^stack-sec] |
| **堆** | 动态分配的存储 | 按需调整大小（例如用 `malloc` 分配存储，用 `free` 释放存储）；向 _上_ 增长[^heap-sec] |
| **数据**（又称 **静态**）[^data-rodata] | 全局变量 | 在整个程序中大小固定（“静态”） |
| **文本**（又称 **代码**）[^text] | 程序代码 | 在整个程序中大小固定；程序启动时加载数据 |

这四个内存段的名称一开始很难记住，因此我们代表所有计算机科学家向你致歉。虽然**栈**的运行方式非常像你在数据结构课程中学到的栈数据结构，但**堆**并不是堆数据结构；它只是“一堆内存”。另外，从技术上讲，一切都是数据，但**数据**段特指全局数据[^data-rodata]。最后，**文本**段可以这样记：程序代码应该是只读数据，就像你在现实生活中读到的许多文本都是只读的一样。

用 C 编程需要知道数据在内存中的位置[^java-python-mem]。否则事情不会按预期工作。特别是，四个区域中的内存以不同方式被**管理**。C 中 bug 的最大来源是对内存的错误假设。本讲完全围绕学习内存如何被管理，以避免常见 bug。我们将讨论重点放在栈和堆上。

[^stack-info]: 因为参数和返回地址对函数调用和返回至关重要，所以在可能时它们通常直接存储在 CPU 中——存储在称为寄存器的特殊硬件上（我们稍后会讨论）。由于这类寄存器数量有限，额外的参数和返回地址会存储在栈上的内存中，直到需要它们为止。
[^stack-sec]: 阅读更多关于[栈](#sec-stack)的内容。

[^heap-sec]: 阅读更多关于[堆](#sec-heap)的内容。

[^data-rodata]: 本课程中我们只讨论 `.data` 段，并忽略只读数据。在 [维基百科](https://en.wikipedia.org/wiki/Data_segment) 上阅读更多内容。

[^text]: 在 [维基百科](https://en.wikipedia.org/wiki/Code_segment) 上阅读更多内容。

[^java-python-mem]: 相比之下，Java 和 Python 都隐藏对象的位置。

## 栈

### 学习成果

* 理解栈指针如何自动分配和释放栈帧。
* 理解在函数之间将指向栈的指针传递何时是安全的。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 05.3 讲 - C 内存管理：内存位置》<https://www.youtube.com/embed/Keducx5bp-g>

>
> 从 8:37 开始

### 栈的工作原理

栈是一块从高地址开始并向下增长的连续内存块。每次调用函数时，都会在栈上分配一个新的 **栈帧**，作为一块连续的内存。该栈帧包含以下内容所需的空间：

* 函数内声明的局部变量
* **返回地址**，即该函数执行完毕后应接下来访问的 text 段中的指令地址 [^stack-info]
* 函数参数 [^stack-info]

[^stack-info]: （与 [前面的小节](#sec-mem-layout) 中的脚注完全相同）由于参数和返回地址对函数调用和返回至关重要，因此在可能的情况下，它们会直接存储在 CPU 中——存储在称为寄存器的特殊硬件上（我们稍后会讨论）。由于这类寄存器数量有限，额外的参数和返回地址会存储在栈上的内存中，直到需要它们时再使用。

得益于 **栈指针**，栈上的分配和释放非常快。**栈指针** 是一个内部跟踪的值[^sp-reg]，它告诉我们“栈顶”的地址，即当前帧的起始地址，从而决定栈上的分配和释放。

[^sp-reg]: 栈指针本身必须存放在某个地方。它不在内存中，而是位于 CPU 上的一个特殊硬件寄存器中，以便能够快速读取和更新。这是我们目前先略过、稍后再详细讨论的细节。

栈段像栈数据结构一样管理栈帧：**后进先出（LIFO）**。
通过将栈指针向下移动到更低的地址来“_增长_”栈，从而压入一个“新栈帧”（即一块新的内存）。通过将栈指针向上移回更高的地址来“_收缩_”栈，从而弹出当前栈帧。

在 fig-c-stack 中，注意栈的 **向下** 增长意味着 `fooB()` 的局部变量比其调用者 `fooA()` 中的变量具有更低的字节地址，依此类推。

![调用链 fooA 到 fooB 再到 fooC 显示在堆叠的栈帧旁边。随着调用链执行，栈向下构建，fooA 在最上方，接着是 fooB，然后是 fooC，最后栈指针 sp 位于当前最低的帧边界处。一个向下的箭头表示新的栈帧向更低地址分配。](https://notes.cs61c.org/content/c-memory-management/images/c-stack.png)

*栈向下增长。栈指针（`sp`）指向栈顶，即当前栈帧的地址。*

fig-c-stack-anim 中的幻灯片通过栈指针演示了栈上的分配和释放。

> 🎥 官方讲座视频（YouTube）：《逐步演示本节中关于内存栈工作原理的逐条说明的动画。访问 [原始 Google Slides](https://docs.google.com/presentation/d/12ZVT3XK4WGY7nm_Z_9FKaTT1h6YxtwCu-sZMBnAROCc/edit?usp=sharing)》<https://docs.google.com/presentation/d/e/2PACX-1vT4VF2QQM8HQDb84y2sg6Bie_PURuJfOZ5yyrFh3AWCJY2lay45Vqy33iN7XIrV1fO2tIb3G7590KcW/pubembed?start=false&loop=false>

*C 语言中栈内存管理的扩展动画。*

> **注**：fig-c-stack-anim 的说明
>
> 1. 程序一加载，`main()` 就会被调用。通过将栈指针 `sp` 向下移动到新帧的起始地址，为 `main` 分配一个栈帧（回想：内存块以其最低地址来指代）。
> 2. `a(0)` 由 `main` 调用。`sp` 向下移动。`a` 的局部变量在栈内存中从 `sp` 开始向上初始化。`sp` 创建了足够的空间来存储局部变量，这些变量的大小在编译时已知。因此，初始化这些变量不会溢出到 `main` 的帧中。
> 3. `b(1)` 由 `a` 调用。为 `b` 分配的栈帧正好位于 `a` 的栈帧下方。栈指针 `sp` 向下移动到新帧的起始地址。
> 4. `c(2)` 由 `b` 调用，依此类推。
> 5. `d(3)` 由 `c` 调用，依此类推。
> 6. 当 `d` 执行完毕时，通过以下方式将控制权“返回”给调用者函数 `c`：（1）将下一条要执行的指令设置为返回地址[^stack-info]；（2）弹出栈帧，即把 `sp` 更新为 `d` 的栈帧末尾，这同时也是 `c` 的栈帧起始地址。现在 `c` 是继续执行的函数。
> 7. 当 `c` 执行完毕时，将控制权返回给 `b`，依此类推。
> 8. 当 `b` 执行完毕时，将控制权返回给 `a`，依此类推。
> 9. 当 `a` 执行完毕时，将控制权返回给 `main`，依此类推。
> 10. 当 `main` 执行完毕时，`sp` 现在指向栈的最高地址，并且栈上不再有任何栈帧。程序结束。
>

> **注意**：栈实现快速内存管理的秘密
>
> 当函数返回且栈指针向上移动时，系统 _**并不会**擦除内存_。它“没有时间”将其清零；C 太忙了。

考虑 fig-c-stack-anim。如果你有一个像 `"Bosco"` 这样的秘密密码存储在函数 `d()` 的局部变量中，并且函数 `d()` 返回，那么那个 `"Bosco"` 字符串仍然在内存中，即使你不应该访问它。如果你沿着指向已返回局部变量的指针去查看，就能看到这一点；第一次打印它时，它可能仍显示旧值（比如 `3`），但下一次你调用像 `printf` 这样的函数时，那个新的函数调用会创建自己的栈帧并覆盖旧数据。

### 将指针传入栈

在你的编程生涯进行到这一步时，你很可能已经发现，将数据从一个函数传递到另一个函数很有用。我们现在还知道，如果对应局部变量所在的函数已经执行完毕，那么指向栈的指针可能指向 _过期数据_！在这些情况下，C 不会抛出错误，但你的程序可能会有未定义行为。

> **注意**：声明的数组名只指代其局部作用域中的数组。
>
> 回想一下，[C 中的数组](#sec-array) 是一种在局部声明大块内存的方式。现在我们知道，这种局部声明意味着数组声明会在栈上分配空间，因此必须计入函数栈帧的固定大小。局部声明的数组在编译时必须有已知大小，如[这个 `sizeof` 示例](#sec-array-sizeof) 所示。
>
> 当数组名作为参数传递给其他函数时，它们会 **退化** 为指向内存的指针。现在我们知道，数组会退化为指向 _栈_ 上内存的指针。

> **提示**：栈中更高的地址
>
> 将指向栈的指针用作 _函数参数_ 是没问题的。

下面的代码片段对应 fig-c-stack-buf-ok 中的栈内存布局。当 `load_buf` 将数据（比如从文件）加载到某个特定的内存 **缓冲区** 时，这种代码结构很常见。`main` 首先在其局部变量 `buf` 中为缓冲区分配 `len` 字节的空间[^size_t-info]，然后调用 `load_buf`，再处理 `buf` 中的数据。

[^size_t-info]: 无符号整数类型，大到足以“计数”内存字节。

```c
void load_buf(char *ptr, size_t len) {
  ...
}

int main() {
  ...
  char buf[...];
  load_buf(buf, BUFLEN);
  ...
}
```

![安全的栈缓冲区模式：main 在自己的栈帧中分配局部数组 buf，并将指针传给下方被调用者栈帧中的 load_buf。由于 main 在调用期间仍处于活动状态，load_buf 可以安全地写入 buf。](https://notes.cs61c.org/content/c-memory-management/images/c-stack-buf-ok.png)

*`main` 将其自己的局部变量 `buf` 传入函数调用 `load_buf`。*

当前位于栈上的所有栈帧都对应尚未执行完毕的函数调用。在 fig-c-stack-buf-ok 中，`main` 栈帧会一直存在，直到 `load_buf`（由 `main` 调用）返回之后还要再存在一段时间。`load_buf` 可以“信任”从 `ptr` 开始的 `len` 字节栈内存会在函数执行期间持续存在，并可以放心地写入栈的这一区域。

> **警告**：栈中更低的地址
>
> 返回指向栈的指针是灾难性的！

下面的代码片段对应 fig-c-stack-buf-bad 中危险的栈内存布局。这里，`main` 仍然想从文件加载并处理数据，但它的做法是先在一个 `make_buf` 函数调用中创建缓冲区，然后调用 `foo` 来处理数据。

```c
char *make_buf(size_t len) {
    char buf[len];
    return buf;
}
void foo(char *ptr2, size_t len) { ... }
int main(){
   char *ptr = make_buf(BUFLEN); 
   foo(ptr, BUFLEN);
   ...
}
```

![不安全返回栈指针模式，分两幅图展示：左侧，make_buf 创建局部 buf 并将其地址返回给 main；右侧，稍后对 foo 的调用复用了该较低栈区域。main 中的指针 ptr 现在悬空，可能引用已被覆盖的数据。](https://notes.cs61c.org/content/c-memory-management/images/c-stack-buf-bad.png)

*左：`make_buf` 返回时的栈布局。右：`foo` 执行时的栈布局。*

`main` 有一个局部变量指针 `ptr`。在第 7 行，`ptr` 被更新为 `make_buf` 内的一个地址，而 `make_buf` _已经返回_。我们称这为**悬空引用**，因为 `ptr` 指向已释放的内存。

存储在 `ptr` 中的地址是栈上位于 `main` 栈帧 _下方_ 的一个位置。当在第 8 行调用 `foo` 时，`foo` 栈帧将引用 `main` 栈帧下方的内存，正是 `ptr` 按理说所指向的位置！无法保证地址 `ptr` 处的 `len` 个字节不会被用于其他数据。 

虽然我们 _可以_ 拼凑出某种能在这个玩具示例中工作的东西，但请考虑，在 `main` 和 `foo` 之间可能还会调用许多其他函数。如果 `foo` 本身调用了一个系统函数，比如 `printf`，那么 `ptr` 不被其他函数调用破坏的可能性就更小了。

最重要的是，请记住，当调用其他函数时，栈中较低位置的内存会被覆盖。

## 堆

### 学习成果

* 对比堆的动态内存与栈内存。
* `free` 每个由 `malloc`、`realloc` 或 `calloc` 分配的块
* 练习阅读 Linux `man` 手册页，以确定 C `stdlib` 函数的具体行为。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 05.1 - C Memory Management: Dynamic Memory Allocation》<https://www.youtube.com/embed/J6mhHw7UTPM?si=uK2zpU_N6wkfs5zv>

>
> 直到 9:36

### 堆上的动态内存分配

当我们需要在函数调用之间维护持久的、可调整大小的内存时，堆上的动态存储就派上用场了，例如当我们编写程序以通过不同的函数调用构建数据结构时。

Java 中最接近的类比是使用 Java 关键字 `new`，它会为对象动态分配内存。然而，Java 有后台垃圾回收器，会在动态分配的对象不再使用时释放它们。在 C 中，我们需要手动释放堆上的空间；如果空间用完，甚至需要手动调整空间大小。这些关键差异导致了 C 内存泄漏的最大来源，以及本课程范围之外更复杂程序中的 bug。

堆上的内存借助 `stdlib.h` 中的标准 C 库函数来管理：

* `malloc`：**m**emory **alloc**ation，即在堆上分配一个内存块
* `free`：释放堆上的内存
* `realloc`：将先前分配的内存块重新分配为堆上更大或更小的内存块。

我们先在高层次描述堆操作，然后深入介绍这些函数各自的函数签名。这将说明一些潜在的陷阱和细节，而这些是我们在使用栈内存时不需要考虑的。

### 堆操作

我们先通过与栈对比来描述堆。动态内存（即堆中的存储）可以在程序运行时被分配（`malloc`-ed）、调整大小（`realloc`-ed）和释放（`free`-d）。因此，我们不一定需要在编译时知道堆上所有内存块的大小；与之相对，对于栈，必须先确定每个局部变量的大小，才能确定每个栈帧的大小。

栈是相对较小的内存池，内存块以栈帧的形式分配，栈帧彼此相邻。相比之下，堆通常**巨大**——比栈大得多——并且内存块不一定按连续顺序分配。

堆内存块的确切位置交由 C 标准库中实现的内置堆分配器决定（更多内容请阅读本章的[可选章节](#sec-heap-allocator)）。fig-c-heap 展示了堆分配器可能如何处理四个内存请求。

1. 请求 R1：`malloc` 100 字节空间。堆分配器在堆的低处找到一个块。
1. 请求 R2：`malloc` 10 字节空间。堆分配器找到一个靠近 R1 的块。
1. `free` 请求 R1 中的 100 字节空间。堆分配器将原来的块标记为已释放，并可供未来请求使用。
1. 请求 R3：`malloc` 50 字节空间。堆分配器可能选择分配最初为 R1 分配的块的一部分，也可能选择把它放在一个全新的位置。这两种做法都有使堆**碎片化**的风险，从而阻止为未来请求提供连续块。

![四步堆分配时间线：请求 R1 分配 100 字节，请求 R2 分配 10 字节，R1 被释放，然后请求 R3 的 50 字节可能被放入复用的低处空洞，或放入单独的高处区域。该图说明了分配器的选择以及潜在的碎片化。](https://notes.cs61c.org/content/c-memory-management/images/c-heap.png)

*一个堆分配器处理请求 R1、R2、R3 以及一个 `free`，可能使堆碎片化。*

我们不期望你了解堆分配器如何决定在哪里分配内存（如果好奇，请参阅本章的[可选章节](#sec-heap-allocator)）。相反，你要知道我们必须小心：不要对从堆函数返回的内存位置做*任何*假设。我们只能相信单个请求会返回一个连续的内存块；然而，接连的堆内存请求可能导致块彼此相距很远。

### 用于堆管理的 C `stdlib` 函数

#### `void *malloc(size_t n)`

`malloc` 是一个函数，它接收你想要的字节数，并返回一个指向 **未初始化空间** 的指针。换句话说，从该指针开始的 `n` 个字节最初包含的是垃圾数据。

* **参数** `size_t n`：一种无符号整数类型，其范围足够大，可以“计数”内存字节。
* **返回值**：`void *` 指针，即指向通用空间的指针（更多内容请阅读[未来章节](#sec-generics)）。返回值 `NULL` 表示堆上已没有更多可用内存。

假设对象的大小可能会导致误导性、不可移植的代码，因此我们在下面的示例中使用 `sizeof`[^explicit-typecast]。

```c
typedef struct { ... } treenode_t; 
treenode_t *tp = malloc(sizeof(treenode_t)); 
if (!tp) { ... }
```

```c
uint32_t *ptr = malloc(20*sizeof(uint32_t));
if (!ptr) { ... }
```

[^explicit-typecast]：本节展示的**隐式类型转换**会将 `malloc` 的返回值从类型 `(void *)` 转换为（比如）`(treenode_t *)`，并假定这样可行。在**现代 C 中，隐式类型转换没有问题**。然而，在 ANSI 之前的 C 中，隐式指针类型转换会产生警告，因此更推荐像 `treenode_t *tp = (treenode_t *) malloc(sizeof(treenode_t)` 这样的**显式**类型转换语法。最后，C++ 是完全不同的语言，这类隐式指针类型转换会产生错误。在系统之间移植 C 代码时，记住这些差异很重要。更多内容请阅读 [StackOverflow](https://stackoverflow.com/questions/605845/should-i-cast-the-result-of-malloc-in-c/33047365#33047365)。

**检查 `NULL`**：我们总是希望检查 `malloc` 是否成功，以便能够安全退出而不是崩溃。请将这种失败模式与 `main` 的失败模式进行对比：在后者中，返回零表示成功。在这里，我们知道恰好有一个值永远不会是有效内存地址：`NULL`，一旦访问它就会使程序崩溃。

**对 `malloc` 的返回值进行类型转换**。通常，我们会将返回的通用指针**类型转换**为有类型的指针。这意味着我们会将 `malloc` 返回的地址解释为某个特定变量类型所在的位置。例如，如果我们正在为 `uint32_t` 数组分配堆空间，那么转换为 `uint32_t *` 指针将便于进行指针运算、数组访问和整数运算。

> **提示**：快速检查
> 考虑上面的结构体分配代码。如果有的话，堆上分配了什么？如果有的话，栈上又分配了什么？

> **注**：显示答案
>
> * 第 1 行：`typedef struct` 不分配内存。它只是定义 `treenode_t`。
> * 第 2 行，RHS（右侧）：`malloc(sizeof(treenode_t))` 在堆上分配 `sizeof(treenode_t)` 字节内存。
> * 第 2 行，LHS（左侧）：`treenode_t *tp` 是一个**局部变量**。此声明至少会在栈帧上分配 `sizeof(tp)`（即指针的大小）。仅根据 C 代码，我们无法确切说明整个栈帧分配了多少数据，但它至少必须是 `sizeof(tp)`，除非 C 编译器决定用硬件寄存器进行优化（后续会讲）。

#### `void free(void *ptr)`

`free` 是一个函数，它接收一个指向堆上要释放内存的指针。

* **参数 `void * ptr`**：一个指针，包含最初由 `malloc`/`realloc` 返回的地址。
* **返回值**：无返回值。

由于 C 堆不会进行自动垃圾回收，作为 C 程序员，我们必须始终 `free` 我们在堆上分配的内存。一个很好的类比来自电影 [_教父_ (1972)](https://www.imdb.com/title/tt0068646/)[^godfather]：

> ... 这几乎就像去找教父帮忙一样。
> 
> 你：[_双手紧扣_] 教父……我想从你这里得到一些些内存……
> 
> 教父：[_抚摸着宠物猫_] 有一天——而那一天可能永远不会到来——我可能会找你帮我一个忙。但在那一天之前，我会把这个带有 `malloc` 的东西给你，条件是你用完后必须释放它……

[^godfather]: 观看讲座视频，欣赏一段精彩的 [_教父_ (1972)](https://www.imdb.com/title/tt0068646/) 模仿。时间戳 3:24

```c
uint32_t *ptr = malloc(20*sizeof(uint32_t));
...
free(ptr); // implicit typecast to (void *)
```

如果你不 `free` 内存，就会面临**内存泄漏**的风险——这意味着内存在堆上被分配但从未被访问，最终你会耗尽内存。对于像服务器这样长时间运行的程序，内存泄漏错误可能导致在运行很久很久之后才出现难以调试的崩溃。

如果你没有_正确地_ `free` 内存，你的程序之后会崩溃或表现得非常奇怪，从而产生极其难以排查的 bug。以下是 Linux 手册页中对应的片段（输入命令 `man free`）：

```
The free() function shall cause the space pointed to by ptr to be
deallocated; that is, made available for further allocation. If
ptr is a null pointer, no action shall occur. Otherwise, if the
argument does not match a pointer earlier returned by a function
in POSIX.1‐2008 that allocates memory as if by malloc(), or if the
space has been deallocated by a call to free() or realloc(), the
behavior is undefined.
```

换句话说，当你释放内存时：传入从 `malloc` 返回的原始地址，并且不要“双重释放”。这些参数会产生未定义行为。上面，经 `malloc` 分配的堆块的起始位置就是存储在 `ptr` 中的地址。虽然将 `ptr+1` 传给 `free` 在技术上仍然会指向这个内存块内的某个位置，但取决于 `free` 的实现方式，`free(ptr+1)` 可能会使程序崩溃……或者更糟……

为什么堆在运行时不会检查这些错误？在 C 中，内存分配对性能实在太关键了，根本没有时间做这件事。通常的结果是，你以某种方式破坏了内存分配器的内部结构，而直到很久以后，在你代码中完全无关的部分才会发现。这就像不经常刷牙；你会在多年后为此付出代价，而且是通过与牙齿无关的症状……

#### `void *realloc(void *ptr, size_t size)`

`realloc` 是一个函数，用于将 ptr 处先前分配的块调整为新的尺寸。在此过程中，它_可能_需要将所有数据复制到新位置。

* **参数 `void *ptr`**：一个指针，包含最初由 `malloc`/`realloc` 返回的地址，或者值 `NULL`。
* **参数 `size_t size`**：一种无符号整数类型，大到足以“计数”内存字节。
* **返回**：`void *` 指针，即指向通用空间的指针。返回值 `NULL` 表示堆上不再有可用内存。

摘自 Linux `man` 手册页：

```
If ptr is a null pointer, realloc() shall be equivalent to
malloc() for the specified size.

If ptr does not match a pointer returned earlier by calloc(),
malloc(), or realloc() or if the space has previously been
deallocated by a call to free() or realloc(), the behavior is
undefined.

The order and contiguity of storage allocated by successive calls
to realloc() is unspecified. The pointer returned if the
allocation succeeds shall be suitably aligned so that it may be
assigned to a pointer to any type of object and then used to
access such an object in the space allocated (until the space is
explicitly freed or reallocated). Each such allocation shall yield
a pointer to an object disjoint from any other object. The pointer
returned shall point to the start (lowest byte address) of the
allocated space. If the space cannot be allocated, a null pointer
shall be returned.

...

RETURN VALUE
Upon successful completion, realloc() shall return a pointer to
the (possibly moved) allocated space. If size is 0, either:

*  A null pointer shall be returned and, if ptr is not a null
    pointer, errno shall be set to an implementation-defined
    value.

*  A pointer to the allocated space shall be returned, and the
    memory object pointed to by ptr shall be freed. The
    application shall ensure that the pointer is not used to
    access an object.
```

下面的代码逐一讨论这些要点：

```c
uint32_t *ip;

/* 1 */
ip = realloc(NULL, 10*sizeof(uint32_t));
if(!ip) { ... } // check for NULL
...

/* 2 */
ip = realloc(ip, 20*sizeof(uint32_t));
if(!ip) { ... } // check for NULL
...

/* 3 */
realloc(ip, 0);
```

> **注**：解释
>
> 与 `malloc` 一样，我们总是要检查从 `realloc` 返回的指针是否为 `NULL`，这意味着我们已经耗尽内存。对于情况 1 和情况 2，我们都这样做。
>
> 1. 第 4 行：等价于 `ip = malloc(10*sizeof(uint32_t));`
> 1. 第 9 行：将原本大小为 10 个 `uint32_t` 的块重新分配为一个可存储 20 个 `uint32_t` 的块。这样做时，更新后的块会保留前 10 个元素的内容，或原块中的任何内容。由于更新后的块的地址可能与原块不同，因此将 `ip` 更新为新地址。如果发生重定位，堆分配器会释放原块，因此程序员只需负责释放新块。
> 1. 第 14 行：对于 `free` 的某些实现，等价于 `free(ip);`。

#### `void *calloc(size_t nelem, size_t elsize);`

许多 C 程序员更喜欢使用 `calloc` 来分配内存，因为与 `malloc` 不同，它会将分配块中的所有位 **初始化** 为零。摘自 `man` 页面：

```
The calloc() function shall allocate unused space for an array of
nelem elements each of whose size in bytes is elsize.  The space
shall be initialized to all bits 0.
```

与 `malloc` 和 `realloc` 一样，由 `calloc` 返回的任何指针都应始终先检查是否为 `NULL`。

### 当堆内存出问题时

使用堆很棘手。内存可以在任何时候分配 / 释放！一些陷阱：

* **内存泄漏**：你忘记释放未使用的堆内存。
* **释放后使用**：你释放了一个内存块，但之后又在某处使用了该指针。
* **双重释放**：你两次释放同一块内存。

> **提示**：快速检查
>
> 这段代码中有多少个内存管理错误？0、1、2、3，还是其他数量？
>

```c
void free_mem_x() {
  int fnh[3];
  ...
  free(fnh); 
}

void free_mem_y() {
  int *fum = malloc(4*sizeof(int));
  free(fum+1);
  ...
  free(fum);
  ...
  free(fum);
  }
```

> **注**：显示答案
>
> 有 3 个错误：
>
> * 第 4 行：对栈分配的内存执行 `free()`
> * 第 9 行：对不是来自 `malloc()` 的指针所指向的内存执行 `free()`
> * 第 13 行：双重 `free()`

#### 内存泄漏 / 未能 `free()`

运行时不会检查程序员是否未能管理内存。内存对性能如此关键，以至于早期 C 语言设计者实际上认定，没有时间在后台检查和管理内存。未能管理好自己内存的常见结果是，你破坏了堆分配器的内部结构，而你在很久之后才会在代码中完全无关的部分发现这一点！

**内存泄漏**是指未能 `free()` 已分配的内存。

* 早期症状。没什么。直到你达到临界点之前，内存泄漏实际上并不是问题。
* 后期症状：性能会莫名其妙地断崖式下降。内存层次结构的行为往往在出问题之前一直很好，然后就会撞上好几个断崖。
* ……然后你的程序就被杀掉了！因为当你请求更多内存时，操作系统（OS）会说“不”。我们在讨论虚拟内存时会讨论这一点。

#### 释放后使用

回想一下，**悬空引用**是指你在指针已被释放后仍继续使用它。在下面的代码中，第 7 行存在悬空引用，因为它在第 5 行已经释放了 `foo` 之后仍使用 `foo`。

```c
int *foo;
… 
foo = malloc(sizeof(int));
…
free(foo);
…
bar(foo); // !!!
```

释放后的读取内容可能已损坏！如果其他东西接管了那块内存，你的程序很可能会读到错误的信息。指向已释放内存的悬空引用还可能破坏其他数据，导致你的程序在 _很久_ 之后才崩溃。

#### 双重释放

摘自 `man` 页面（`man malloc`）：

```
The  free() function frees the memory space pointed to by ptr,
which must have been returned by a previous call to malloc(),
calloc(),  or realloc().  Otherwise, or if free(ptr) has 
already been called before, undefined behavior occurs.  If 
ptr is NULL, no operation is performed.
```

所谓“未定义行为”的确切性质取决于你的程序和体系结构，但可能包括释放后使用（如前所述）或破坏内部堆数据（取决于你机器上的堆分配器是如何实现的）。

#### 忘记 realloc() 可能会移动数据

摘自 `man` 页面（`man malloc`）：

```
The realloc() function returns a pointer to the newly allocated 
memory, which is suitably aligned for any built-in type, or 
NULL if the request failed.  The returned pointer may be the 
same as ptr if the allocation was not moved (e.g., there was 
room to expand the allocation in-place), or different from ptr 
if the allocation was moved to a new address.
```

**示例**：下面的代码在第 3 行调用了 `realloc`，但没有重新给 `nums` 指针赋值。在这种情况下，如果 `realloc` 重新分配了该块，那么 `nums` 现在可能指向无效内存；此外，我们也将不再拥有指向新分配块的指针。

```c
int *nums = malloc(10*sizeof(int));
int *g = nums;
realloc(nums, 20*sizeof(int));
```

下面的代码试图通过在第 3 行正确地重新赋值 `nums` 来修复上述问题。然而，由于 `g` 仍然保存着 `nums` 的旧值，现在 `g` 可能指向无效内存，因为现在无法保证 `g == nums`。

```c
int *nums = malloc(10*sizeof(int));
int *g = nums;
nums = realloc(nums, 20*sizeof(int));
```

### Valgrind

一般来说，要捕获内存管理错误，请使用 [Valgrind](https://valgrind.org/) 之类的工具。Valgrind 会使程序速度降低一个数量级，但对于测试和调试 C 代码非常宝贵。它增加了许多检查来捕获大多数错误（但不是全部），包括本章描述的最常见情况：内存泄漏、误用 `free()`，以及越界写入数组末尾。

## 实现堆内存

### 学习成果

本节作为附加内容收录，不参与测试。如果你对实现自己的堆分配器感兴趣，可以选修 CS 162：操作系统！

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 05.4 - C Memory Management: Memory Management》<https://www.youtube.com/embed/Sq5tSeWfnGY?si=lhSSc2EofyEeO4ar>

>

> 此处官方笔记嵌入了另一节的内容（#sec-os-overview），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/c-memory-management/>

### 设计堆分配器

管理堆很棘手。虽然你不必担心操作系统移动内容，但你必须管理自己的大小请求以及如何使用那块内存。

理想的设计：

* 具有 `malloc` 和 `free` 的快速实现
* 产生最小的开销，即跟踪内存所需的“簿记”工作。
* 避免**碎片化**，即大部分空闲内存位于许多小块中。这意味着有许多空闲字节，但无法满足较大的请求，因为这些空闲字节在内存中不连续。

**外部碎片**：如果你请求 100 字节（R1），然后请求 1 字节（R2），然后释放 R1，你的内存现在被分成两个独立区域。当第三个请求（R3）到来时，系统必须根据过去的模式聪明地决定把它放在哪里。

### K&R 的 malloc/free 实现

堆分配器的一种实现来自 K&R 的第 8.7 节。这段代码使用了一些我们尚未讨论的 C 语言特性，并且以非常简洁的风格编写；如果你无法解读这段代码，不必担心。

簿记：每个内存块都有一个头部，其中包含该块的**大小**以及**指向下一个块的指针**。这会创建一个包含所有空闲块的**循环链表**。

`malloc()`：当你发出请求时，系统会搜索这个空闲链表，看看能否提供你想要的内存。如果它遍历整个链表却什么也没找到，就会向操作系统请求更多内存。如果 OS 无法满足该请求，它就返回 `NULL`，表示请求失败。

`free()`：检查与被释放块相邻的块是否也是空闲的。如果是，则将这些相邻的空闲块合并（**合并**）为一个更大的空闲块。否则，被释放的块只是被添加到空闲链表中。

重要的是要认识到，malloc 并不像栈数组分配那样“瞬时”完成，后者大约只需一个时钟周期。malloc 是一次函数调用，这意味着仅仅为了调用它，栈就必须增长，然后 malloc 还必须执行遍历那个循环链表的内部机制。在最坏情况下，它可能花费很长时间搜索整个链表，却只返回 `NULL`，导致你的程序停顿。

### 在 `malloc` 中选择一个块

如果有多个空闲内存块都足够大，可以满足某个请求，我们该如何选择使用哪一个？有三种常见策略：

1. **最佳适配**：它会搜索整个链表，找到大小最接近你所请求大小的块。虽然这提供了最紧凑的适配，但它常常会留下很小的内存“碎片”（例如，如果你从一个 104 字节的块中请求 100 字节，就会留下 4 字节的间隙），这会使空闲链表变得越来越长。
2. **首次适配**：你抓取找到的第一个足够大的块。它很快，但往往会在链表开头产生许多小的“卵石”或碎片，之后你必须跳过它们。
3. **下次适配**：这类似于首次适配，但不是每次都从链表开头开始，而是从上次停止的地方继续搜索。这有助于让“卵石”更均匀地分布在整个链表中。

## 总结

### 结论$\dots$

C 不会自动为你处理内存，因此需要你——程序员——正确地分配、
使用和释放内存。在每个程序中，都会预留一个地址空间，分为 2
个动态变化的区域和 2 个“静态”区域。

* **栈（The Stack）**：存储函数内部的局部变量。栈上的数据会被自动回收——在定义它的函数返回后立即回收。每次函数调用都会创建一个栈帧，其中保存该函数的参数和局部变量。随着嵌套函数调用，栈向下增长（LIFO 结构），并随着函数返回向上收缩。
* **堆（The Heap）**：存储程序员通过 malloc、calloc 或 realloc 手动分配的内存。用于需要在函数返回后仍然保留的数据。在内存中向上增长以“遇见”栈。堆上的内存只有在程序员显式释放时才会被释放。需要谨慎管理堆，以避免棘手、难以复现的 bug（Heisenbugs）。
* **数据（或静态）**：存储固定大小的数据，例如全局变量和字符串字面量。在函数执行过程中不会增长或收缩。
* **文本（或代码）**：在程序启动时加载，之后不再改变，包含可执行指令和任何预处理器宏。

C 中有许多函数可用于在堆上动态分配内存。以下是我们在本课程中使用的函数：

* `malloc(size_t size)` 分配一个大小为 size 字节的块，并返回该块的起始位置。搜索一个块所需的时间通常不依赖于大小。
* `calloc(size_t count, size_t size)` 分配一个 `count * size` 字节的块，**将该块中的每个值都设置为零**，然后返回该块的起始位置。
* `realloc(void *ptr, size_t size)` 将先前分配的内存块“调整大小”为 `size` 字节，并返回调整大小后块的起始位置。
* `free(void *ptr)` 释放一个从 `ptr` 开始的内存块，该内存块先前由上述三个函数分配。

在栈和堆上分配缓冲区时要小心！堆是 C 代码中微妙 bug 的最大来源。

想了解更多，请选修 CS 162！

### 教材阅读

K&R 7.8.5、8.7

### 其他参考资料

* 荣休教授 Brian Harvey 的 [C 语言笔记](https://inst.eecs.berkeley.edu/~cs61c/resources/HarveyNotesC1-3.pdf)
* 荣休教授 Paul Hilfinger 的 [内存管理笔记](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/pnh.stg.mgmt.pdf)

### 练习

检验你的知识！

#### 概念复习

**官方练习（先自己想一想，再展开解答对照）**

1. **判断题**：内存扇区由硬件定义，不能更改。

<details>
<summary>官方解答</summary>


**错误。** 对于任意给定进程（应用程序），四大内存区域——栈、堆、静态/数据区以及文本/代码区——由操作系统定义，并且可能因运行所需的内存类型不同而有所差异。

</details>

**官方练习（先自己想一想，再展开解答对照）**

2. 这种进程可能需要大量栈空间，但文本、静态数据和堆空间很少，能举一个例子吗？

<details>
<summary>官方解答</summary>


（几乎任何基本的深度递归方案，因为你会一个接一个地发起许多新的函数调用，而不结束之前的调用，因此会产生栈帧。）

</details>

**官方练习（先自己想一想，再展开解答对照）**

3. 一个文本和静态数据占用很大的进程有什么例子？

<details>
<summary>官方解答</summary>

（也许是一个极其复杂，但栈使用效率高且不动态分配内存的进程。）

</details>

**官方练习（先自己想一想，再展开解答对照）**

4. 堆占用很重的进程有什么例子？

<details>
<summary>官方解答</summary>

（也许是大量用户试图访问的动态内存。）

</details>