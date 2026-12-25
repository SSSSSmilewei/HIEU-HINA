> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 引言

> **注意**：⚠️⚠️⚠️ 正在寻找 IEC 前缀？
> 像 MiB、GiB 这样的 IEC 前缀严格来说不属于 C 语言内容，但本讲中有所涉及。它们链接在底部侧边栏中：[IEC 与十进制前缀](#sec-iec-prefixes)。

### 学习目标

* 识别堆内存管理中使用的泛型函数。
* 理解为什么泛型能在 C 中支持通用代码。

在本章中，我们通过另外两个涉及指针的概念来练习 C 内存技能。

正如[上一章](#sec-pointers)中提到的，通常指针只能指向一种类型。声明 `int *p;` 告诉我们 `p` 应指向一个 `int` 值，它还决定了 `p` 在指针运算（按什么字节步长调整）和解引用（读取多少字节）等运算符下的操作。

在本节中，我们讨论 `void *` 指针，这是一种可以指向任何内容的**泛型指针**。泛型通过减少**代码重复**来支持通用代码。泛型在 C 中广泛用于对任意类型的数组排序、搜索任意类型的数组、释放包含任意类型数据的内存等。

通过为每个用例定义一个函数，我们就能跨不同变量类型调用该函数。这有助于我们在单个位置进行改进，而不是在多个非常相似的位置进行改进。这样做时，我们必须进一步理解内存，以便在编写自己的泛型时避免 bug。

对于泛型，我们有两个目标：

1. 泛型通常应当与参数类型无关。
1. 泛型应当通过访问内存块来工作，而不管这些块中存储的是什么数据类型。

其中第一个是不言自明的；第二个将在[稍后](#sec-generic-swap)变得清楚。

### 标准 C 库中的泛型函数

虽然我们说过会少用泛型以避免程序 bug，但你已经遇到了第一批泛型！看看 `stdlib.h` 堆内存管理函数：

* `void *malloc(size_t n)`
* `void free(void *ptr)`
* `void *realloc(void *ptr, size_t size)`

这些函数是**泛型函数**（简称**泛型**[^java]），因为它们不对正在分配或释放的内存类型做任何假设。正如在[上一节](#sec-heap)中所述，我们将 `malloc` 和 `realloc` 调用的返回值强制转换为适当的指针类型，并在局部带类型的指针变量中使用它们。

[^java]: Java 也支持泛型，用途之一是创建可以存放任意引用类型的数据结构，例如 `DataStructure<T>`

### 动机：`swap_int`、`swap_short`、`swap_string`

#### `swap_int`

假设我们编写一个函数 `swap_int` 来交换整数：

```c
void swap_int(int *ptr1, int *ptr2) {
  int temp = *ptr1;
  *ptr1 = *ptr2;
  *ptr2 = temp;
}
```

由于 C 是按值传递的，为了交换在不同函数作用域中声明的整数，我们将参数作为指针传入。例如，我们可以按如下方式调用 `swap_int`：

```c
int x = 2;
int y = 5;
swap_int(&x, &y);
```

下面的幻灯片组逐步追踪了一个简单示例，该示例假设最初 `x` 在地址 `0x100` 处存储 `2`，而 `y` 在 `0x104` 处存储 `5`。调用 `swap_int` 之后，`x` 和 `y` 仍位于相同的地址，但它们的值已分别交换为 `5` 和 `2`。

> 🎥 官方讲座视频（YouTube）：《逐步演示本节中引出 swap_int、swap_short 和 swap_string 的枚举文本的动画。访问 [原始 Google Slides](https://docs.google.com/presentation/d/1pjgFhJh-Rx3CapS7gbUSkjjqCC3OrL9k7MMT14lau8o/edit?usp=sharing)》<https://docs.google.com/presentation/d/e/2PACX-1vSPi9zeMb9_6MHbefYmj3qLUG360ZXXl6jFvy4nCSf5dhSJN7BmIVoT5x2LWBnNAUktlzvhtYoNuZ2G/pubembed?start=false&loop=false>

点击下方以显示动画的说明。

> **注**：说明
>
> 函数 `swap_int` 利用指针解引用及其自身的 `temp` 局部变量来更新内存中的正确值。
>
> * 函数调用：局部变量 `x` 和 `y` 的_地址_分别作为 `ptr1` 和 `ptr2` 传递给 `swap_int` 函数调用。`ptr1` 存储地址 `0x100`，`ptr2` 存储地址 `0x104`。
> * [第 2 行](#code-swap-int)：局部变量 `temp` 复制 `ptr1` 处的值，该值为 `2`（当前存储在地址 `0x100`）。
> * [第 3 行](#code-swap-int)：将 `ptr1` 处的值设置为 `ptr2` 处值的副本。右侧 `*ptr2` 解引用 `ptr2` 并求值为 `5`（因为那些是地址 `0x104` 处的 `int` 个字节）。左侧 `*ptr1` 表示目标位置——地址 `0x100` 处的整数字节。
> * [第 4 行](#code-swap-int)：将 `ptr2` 处的值设置为 `temp` 的副本。右侧求值为一个 `int`——值 `2`。左侧 `*ptr2` 表示用于存储这些字节的目标位置——位于地址 `0x104`。

#### `swap_short`

接下来我们编写一个函数 `swap_short`，用于交换 short（整数类型，不是时尚宣言）：

```c
void swap_short(short *ptr1, short *ptr2) {
  short temp = *ptr1;
  *ptr1 = *ptr2;
  *ptr2 = temp;
}
```

除了 `ptr1`、`ptr2` 和 `temp` 的类型声明外，逻辑仍然类似。

#### `swap_string`

对于 `swap_string`，逻辑仍然类似，它“交换字符串”。

```c
void swap_string(char **ptr1, char **ptr2) {
  char *temp = *ptr1;
  *ptr1 = *ptr2;
  *ptr2 = temp;
}
```

这个函数不复制 `char` 个字节，而是交换两个 `char *` 变量的地址（即指向 C 字符串的指针）。我们可以用下面的代码调用 `swap_string`。

```c
char *s1 = "CS";
char *s2 = "61C";
swap_string(&s1, &s2);
```

下面第一幅图展示了调用 `swap_string` 开始时内存的一个简单示例；第二幅图展示了调用返回前一刻的内存。

![swap_string 初始状态：ptr1 和 ptr2 分别指向变量 s1 和 s2，其中 s1 存储字符串 CS 的地址 0x0FACE0，s2 存储字符串 61C 的地址 0x0ABBA0，二者均以空字符终止。](https://notes.cs61c.org/content/c-generics/images/swap-string-before.png)

*调用 `swap_string`。*

![返回前 swap_string 的最终状态：s1 现在存储 0x0ABBA0 并指向字符串 61C，而 s2 存储 0x0FACE0 并指向字符串 CS；内存中的字符串数据未改变。](https://notes.cs61c.org/content/c-generics/images/swap-string-after.png)

*就在 `swap_string` 调用返回之前。*

点击下方以显示上面两幅图的解释。

> **注**：解释
>
> 交换前：
>
> * [函数调用](#code-swap-string-main)：变量 `s1` 和 `s2` 的_地址_分别作为 `ptr1` 和 `ptr2` 传递给 `swap_string` 函数调用。这些变量的类型为 `char *`，因此指向这些变量的指针类型为 `char **`。`ptr1` 存储地址 `0x7F...F0`；`ptr2` 存储地址 `0x7F...F4`。
> * `s1` 是指向位于 `0x0FACE0` 的字符串的指针。`s1` 将值 `0x0FACE0` 存储在地址 `0x7F...F0` 处。
> * `s2` 是指向位于 `0x0ABBA0` 的字符串的指针。`s2` 将值 `0x0ABBA0` 存储在地址 `0x7F...F4` 处。
>
> 交换后：
>
> * [第 2 行](#code-swap-string)：局部变量 `temp` 复制 `ptr1` 处的值，该值为 `0x0FACE0`。
> * [第 3 行](#code-swap-string)：将 `ptr1` 处的值设置为 `ptr2` 处值的副本。右侧 `*ptr2` 解引用 `ptr2`，求值为 `0x0ABBA0`（因为这些是地址 `0x7F...F4` 处的字节）。左侧 `*ptr1` 表示目标位置——地址 `0x7F...F0` 处的字节。
> * [第 4 行](#code-swap-string)：将 `ptr2` 处的值设置为 `temp` 的副本。右侧求值为值 `0x0FACE0`。左侧 `*ptr2` 表示用于存储这些字节的目标位置——地址 `0x7F...F4` 处。

#### 我们能编写一个泛型交换吗？

这三个函数表明，在高层次上，交换两个相同数据类型的值遵循相同的逻辑。我们希望编写一个能够执行**泛型交换**的函数。继续往下读吧！

## 泛型

> **注意**：⚠️⚠️⚠️ 在找 IEC 前缀吗？
> 像 MiB、GiB 这样的 IEC 前缀严格来说不是 C 语言内容，但本讲座中已涵盖。它们链接在底部侧边栏中：[IEC 和十进制前缀](#sec-iec-prefixes)。

### 学习成果

* 理解为什么泛型指针（`void *`）不能被解引用
* 使用 `memcpy` 和 `memmove` 在泛型函数中访问内存

在本节中，我们重点实现 **泛型** swap。回顾我们在[介绍](#sec-generics)中为泛型函数设定的目标：

1. 泛型应无论参数类型如何都能工作。
1. 泛型应通过访问内存块来工作，无论这些块中存储的数据类型是什么。

我们将这些高层想法转化为泛型 swap 的伪代码：

```c
void swap(void *ptr1, void *ptr2) {
  // 1. store a copy of data1 in temporary storage

  // 2. copy data2 to location of data1

  // 3. copy data in temporary storage to location of data2
}
```

上述参数大致实现了我们为泛型函数设定的第一个目标。通过用 `void *` 将 `ptr1` 和 `ptr2` 声明为泛型指针，我们实际上假设在 `ptr1` 和 `ptr2` 所指向的位置存在需要交换的数据。（我们稍后会看到，需要对该函数签名做一些调整。）

那么函数体呢？我们之前那个 [`swap_int` 函数](#code-swap-int) 函数使用解引用运算符（`*`）来从 `ptr1` 和 `ptr2` 所指向的内存读取数据以及向其中写入数据。我们将在本节中看到，对泛型指针进行解引用 _行不通_，我们必须探索其他访问内存的操作。

### 你不能解引用 `void *`

很自然地，我们会想按照 [之前](#sec-swap-motivation) 中 `swap_int`、`swap_short` 和 `swap_string` 的模式来编写一个泛型 swap 函数。然而，下面的代码 _不会_ 工作：

```c
/* produces compiler errors */
void swap_faulty(void *ptr1, void *ptr2) {
  void temp = *ptr1;
  *ptr1 = *ptr2;
  *ptr2 = temp;
}
```

当我们尝试用 `gcc` 编译时，编译器会 _不高兴_：

```
$ gcc -c -o swap.o swap.c -Wall -std=c99 -g
swap.c: In function ‘swap_faulty’:
swap.c:10:8: error: variable or field ‘temp’ declared void
   10 |   void temp = *ptr1;
      |        ^~~~
swap.c:10:15: warning: dereferencing ‘void *’ pointer
   10 |   void temp = *ptr1;
      |               ^~~~~
swap.c:10:15: error: void value not ignored as it ought to be
   10 |   void temp = *ptr1;
      |               ^
swap.c:11:3: warning: dereferencing ‘void *’ pointer
   11 |   *ptr1 = *ptr2;
      |   ^~~~~
swap.c:11:11: warning: dereferencing ‘void *’ pointer
   11 |   *ptr1 = *ptr2;
      |           ^~~~~
swap.c:11:9: error: invalid use of void expression
   11 |   *ptr1 = *ptr2;
      |         ^
swap.c:12:3: warning: dereferencing ‘void *’ pointer
   12 |   *ptr2 = temp;
      |   ^~~~~
swap.c:12:9: error: invalid use of void expression
   12 |   *ptr2 = temp;
      |         ^
```

这段代码无法运行有两个主要原因。首先，我们不能声明无类型变量，因此像 `void temp;` 这样的声明会报错。其次，解引用 `void *` 指针 _不会得到_ [_任何可用的东西_](https://www.gnu.org/software/c-intro-and-ref/manual/html_node/Void-Pointers.html)。

考虑一下解引用一个指针意味着什么，比如声明并初始化为 `int32_t *p = ...;` 的指针。这意味着 `p` 是一个 `int32_t` 值的地址，因此用 `*p` 解引用会 _访问那 4 bytes 的内存_。这使编译器能够将后续诸如 `(*p) + 4` 的语句转换为整数运算，_因为它知道 `*p` 是一个 `int32_t` 类型的值_。

> **提示**：你只能解引用有类型的指针！
> 要解引用一个指针，我们必须在**编译时**知道要在内存中访问的字节数。泛型指针（`void *`）**不能**使用解引用运算符！

> **注意**：你 _可以_ 解引用 `void **`！
>
> 相比之下，`void **` **不是**泛型指针，因为它指向一个已知类型。以下代码能够编译并正常运行，这非常令人困惑：
>

```c
void **doubleptr = …;
printf("%p\n", *doubleptr);
```

>
> 注意，_任何_指针的大小在编译时都是已知的，因为所有指针都是字长的。`sizeof(*doubleptr)` 是 `sizeof(void *)`，即地址的大小。在这种情况下，在 `printf` 调用中解引用 `doubleptr` 会求值为一个泛型指针，即一个地址。_泛型指针是有类型的_——它们的类型是 `void *`！
>

### 使用 `memcpy`、`memmove` 进行泛型内存访问

泛型不能使用解引用运算符（`*`），因为泛型指针所指向数据的类型未知。相反，泛型使用 C 标准库中的两个函数：`memcpy` 和 `memmove`。

```c
void *memcpy(void *dest, const void *src, size_t n); 
void *memmove(void *dest, const void *src, size_t n); 
```

这些 `string.h` 泛型函数将 `n` 个字节从内存区域 `src` **复制**到内存区域 `dest`。换句话说，它们允许使用 `void *` 指针读写内存中的数据！

> **提示**：出于性能原因，请使用 `memcpy`，除非你知道内存区域会重叠。
>
> 来自 Linux 中关于 `memcpy` 的 `man` 手册页：“内存区域不得重叠。”
>
> 相比之下，`memmove`：“内存区域可以重叠：复制过程就好像先将 `src` 中的字节复制到一个不与 `src` 或 `dest` 重叠的临时数组，然后再将这些字节从临时数组复制到 dest。”
>
> 由于上述原因，`memcpy` 通常更快[^memmove-slow]
>
> [^memmove-slow]: memmove 的 [某些实现](https://clc-wiki.net/wiki/memmove) 实际上会使用临时存储（如 C99 中那样），这有耗尽内存的风险。更多内容请阅读 [StackOverflow](https://stackoverflow.com/questions/4415910/memcpy-vs-memmove)。
>

### 泛型交换

让我们考虑泛型 `memcpy` 将如何替换我们 [`swap_int` 函数](#code-swap-int) 函数中某条语句里的解引用：

```c
// in swap_int:
// ptr1, ptr2 are both declared int *
*ptr1 = *ptr2; 
```

这条语句不过是一个 `memcpy`——它会把位于 `ptr2` 的 `int` 的字节复制到 `ptr1` 处对应的字节中！

```c
// equivalent to swap_int's *ptr1 = *ptr2;
memcpy(ptr1, ptr2, sizeof(int));
```

`memcpy` 需要知道从源到目标要复制多少字节。回想[之前的章节](#sec-array-decay)，对于指针参数，函数_不会知道_所指向的数据有多少。因此，我们必须更新[伪代码](#code-swap-pseudo)，增加一个额外的大小参数：

```c
void swap(void *ptr1, void *ptr2, size_t nbytes) {
  // 1. store a copy of data1 in temporary storage

  // 2. copy data2 to location of data1

  // 3. copy data in temporary storage to location of data2
}
```

#### 实现

最后，我们准备好实现我们的 **通用交换** 函数 `swap`！

通用交换函数

```c
void swap(void *ptr1, void *ptr2, size_t nbytes) {
  // 1. store a copy of data1 in temporary storage
  char temp[nbytes];
  memcpy(temp, ptr1, nbytes);

  // 2. copy data2 to location of data1
  memcpy(ptr1, ptr2, nbytes);

  // 3. copy data in temporary storage to location of data2
  memcpy(ptr2, temp, nbytes);
}
```

上面的 `swap` 函数使用了 `memcpy`，因此假定 `ptr1` 指向内存中的 `nbytes`，且 `ptr2` 指向 nbytes 字节的内存，并假定这两个内存区域没有重叠。

> **注意**：那个 `char temp[nbytes]` 声明是怎么回事？
>
> 我们非泛型的 [`swap_int` 函数](#code-swap-int) 将 `temp` 声明为一个局部变量，其大小足以容纳 `sizeof(int)` 个字节。要在泛型函数中做同样的事，我们必须声明一个类似的临时“泛型”存储。
>
> 由于在 C 中 `sizeof(char)` 被定义为一个字节，我们可以通过声明一个局部 `char` 数组来实现这种泛型存储，即一个**缓冲区**。

现在，让我们使用这个新的泛型 `swap` 来交换两个 `int`：

```c
int data1 = 22;
int data2 = 61; 
swap(&data1, &data2, sizeof(data1));
```

这个函数调用看起来与[我们对 `swap_int` 的非泛型调用](#code-swap-int-main)几乎完全相同！和之前一样，我们传入想要交换的两个值的位置。唯一的修改是，我们现在额外传入值的大小，并假定这些大小相同。

下面的幻灯片组用一个小例子追踪了 `swap` 的实际运行过程。最初，`data1` 在地址 `0x100` 处存储 `22`，而 `data2` 在地址 `0x104` 处存储 `61`。假设 `sizeof(int)` 为 4。

> 🎥 官方讲座视频（YouTube）：《逐步演示 C 节泛型实现中列举文本的动画。访问[原始 Google Slides](https://docs.google.com/presentation/d/1pIqociLW0G65W5Bm4kPh9Kjq7UB64VdcOkhaA1zStxg/edit?usp=sharing)》<https://docs.google.com/presentation/d/e/2PACX-1vTd9HX8X0gtVYXfqM9Fv7-BkzzX7HHsRTjQLMV8zu9FqBTT0-NKepc9RWIJW9lKReYLZAPo16cX3G4V/pubembed?start=false&loop=false>

### 应用：`swap_ends`

最后，让我们考虑对泛型值数组进行操作的泛型。我们将需要进行指针运算！

我们希望使用 `swap` 函数编写一个函数 `swap_ends`，用于交换数组中第一个和最后一个元素。

[下面的代码](#code-swap-ends-main)将更新数组 `arr`，如下图所示：

```c
int main() {
  ...
  int32_t arr[] = {1, 2, 3, 4, 5};
  int32_t n = sizeof(arr)/sizeof(arr[0]);
  swap_ends(arr, n, sizeof(arr[0])); // to implement
  ...
}
```

![swap_ends 后的数组示例：地址 0x100 到 0x110 处的五个连续整数现在依次为 5、2、3、4、1，表明第一个和最后一个元素已交换。](https://notes.cs61c.org/content/c-generics/images/swap-ends.png)

*`swap_ends` 交换 `arr` 数组中的元素 `1` 和 `5`。*

函数 `swap_ends` 具有以下输入和输出：

```c
void swap_ends(void *arr, size_t nelems, size_t nbytes);
```

* `arr`：指向内存块的通用指针（回想所有“数组”参数都会退化为指针）
* `size_t nelems`：数组中元素的数量
* `size_t nbytes`：每个元素的大小，以字节为单位

最后两个参数指定（1）`arr` 处的内存块（“数组”）有多大，以及（2）如何访问该块内的连续元素。结合起来，`nelems` 和 `nbytes` 应能帮助我们访问数组中的最后一个元素。

> **提示**：填空
>
> 考虑下面 `swap_ends` 的部分实现。空白处应填入什么？
>

```c
void swap_ends(void *arr, size_t nelems, size_t nbytes) {
    swap(arr, ______ , nbytes); 
}
```

>
> * **A.** `arr + nelems - 1`
> * **B.** `arr + (nelems - 1)*nbytes`
> * **C.** `(char *) arr + (nelems - 1) * nbytes`
> * **D.** `(char *) (arr + (nelems - 1) * nbytes)`
> * **E.**  其他
>

**答案**：让我们考虑 `swap` 做什么。它接收两个指针并交换这些位置上的 `nbytes`。要交换上图中数组的两端，我们希望传入 `0x100` 和 `0x110` 进行交换。

选项 C 显式地做到了这一点：

* `(char *) arr`：将泛型 `arr` 转换为 `char *`，以执行**按字节算术**。
* 将 `(nelems - 1) * nbytes` 加到 `(char *) arr` 指针上。
  * 这里，由于该指针指向 `char`，指针算术**实际上是按字节进行的**。
  * 要指向最后一个元素，我们先跳到数组末尾（以字节计），然后按一个元素的长度（以字节计）回退。

`swap_ends` 的最终实现：

```c
void swap_ends(void *arr, size_t nelems, size_t nbytes) {
    swap(arr, (char *) arr + (nelems - 1) * nbytes, nbytes); 
}
```

> **注**：其他选项：非标准 C
>
> 选项 B 和 D 也可行（不使用 `(char *)` 强制转换），但属于[非标准 C](https://stackoverflow.com/questions/10058234/void-vs-char-pointer-arithmetic)，它没有定义对 `void *` 指针的指针算术。然而，在课程机器上使用 `gcc` 时，这些选项也能正常编译和运行；`gcc` 是一个 _GNU_ C 编译器。
>

### `string.h` 中的更多泛型

C 标准库中的 `string.h` 头文件包含字符串函数 _以及_ 处理内存的函数，例如 `memcpy`、`memmove` 和 `memset`。

乍一看，你可能会觉得这个头文件的名称有点误导。然而，正如我们所见，内存处理函数是按字节操作的。此外，根据定义，字符串就是恰好以 null 结尾的字节数组！由于字节数组可以通过 `char *` 指针访问，许多字符串函数的实现直接假定操作数是 `char *`。

例如，`strncpy` 的 glibc 实现使用了 `memset` 和 `memcpy`。摘自 Linux `man` 手册页：

```
... at most n bytes of src are copied. Warning: If there is no null byte among
the first n bytes of src, the string placed in dest will not be 
null-terminated. If the length of src is less than n, strncpy() writes 
additional null bytes to dest to ensure that a total of n bytes are written.

...[returns] a pointer to the destination string dest.
```

下面是 glibc 中 [完整实现](https://codebrowser.dev/glibc/glibc/string/strncpy.c.html) 的简化版本：

```c
char *strncpy(char *dest, const char *src, size_t n) {
  size_t size = strnlen(src, n); // min(strlen(src), n)
  if (size != n) 
    memset(dest + size, '\0', n - size);
  return memcpy(dest, src, size);
}
```

> **注**：说明
>
> 逐行解释如下：
>
> 1. 函数声明。
> 1. `size` 被设为 $\min($`strlen(src)`, `n`$)$。摘自 Linux `man` 手册：“若 `s` 所指的前 `maxlen` 个字符中不含空终止符（`'\0'`），`strnlen()` 返回 `maxlen`，否则返回 `strlen(s)`。”
> 1. 回想一下，不带花括号的条件语句会把下一条语句作为条件体的唯一语句（这里即第 4 行）。
> 1. 在超出 `src` 长度的位置写入空终止符。如果 `n` 至少为 `strlen(src) + 1` 字节，这一行会给结果加上空终止符。
> 1. 将 `size` 个字节从 `src` 复制到 `dest`。
>

## 函数指针

> **注意**：⚠️⚠️⚠️ 想找 IEC 前缀？
> MiB、GiB 等 IEC 前缀严格来说并不属于 C 语言内容，但本讲中已经讲过。它们链接在底部的侧边栏中：[IEC 和十进制前缀](#sec-iec-prefixes)。

### 学习目标

* 理解函数指针语法。
* 声明并初始化函数指针，并调用函数指针所指向的函数。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《Lecture 04.4 - C Intro: Pointers, Arrays, Strings: Function Pointer Example》<https://www.youtube.com/embed/PlIYbp0fgY4>

#### 函数指针

在[上一章](#sec-pointers)中，我们简要提到了**函数指针**。

```c
int (*fn) (void *, void *) = &foo;
(*fn)(x, y);
```

在第一行中，`fn` 是一个接受两个 `void *` 指针并返回一个 `int` 的函数。通过这个声明，我们将其设置为指向函数 `foo`。第二行随后用参数 `x` 和 `y` 调用该函数。

函数指针允许我们定义**高阶函数**，例如 map、filter 和泛型排序。

通常，一个指针只能指向一种类型。在[未来的一章](#sec-generics)中，我们讨论 `void *` 指针，这是一种可以指向任何内容的**泛型指针**。在本课程中，我们将少量使用泛型指针，以帮助避免程序 bug……以及安全问题……以及其他问题……话虽如此，在处理 C 标准库（`stdlib`）中的内存管理函数时，我们会遇到泛型指针。

### 示例代码与输出

该程序实现了 `mutate_map`，它将给定函数映射到 `int` 数组的每个元素上。值得注意的是，`mutate_map` 定义了一个函数指针参数。

示例程序 `map_func.c`

```c
#include <stdio.h>

/* map function onto int array */
void mutate_map(int arr[], int n, int(*fp)(int)) {
    for (int i = 0; i < n; i++)  
        arr[i] = (*fp)(arr[i]);
}

/* prints int arrays */
void print_array(int arr[], int n) {
    for (int i = 0; i < n; i++)  
        printf("%d ", arr[i]);
    printf("\n");
}

int multiply2 (int x) {  return  2 * x;    }
int multiply10(int x) {  return 10 * x;   }

int main() {
    int arr[] = {3,1,4}, n = sizeof(arr)/sizeof(arr[0]);
    print_array(arr, n);

    mutate_map(arr, n, &multiply2);
    print_array(arr, n);

    mutate_map(arr, n, &multiply10);
    print_array(arr, n);

    return 0;
}
```

这段代码先将整数数组 `arr` 乘以二，再将 `arr` 乘以十，并连续两次调用 `mutate_map`。这两次 `mutate_map` 调用分别传入指向 `multiply2` 和 `multiply10` 的不同函数指针。

运行编译后的 `map_func` 可执行文件会产生以下输出：

```bash
$ ./map_func
3 1 4 
6 2 8 
60 20 80 
```

> **注**：更多解释
>
> * **第 4 行：声明参数 `fp`。** `fp` 参数是一个函数指针。它接受一个 `int` 实参并返回一个 `int`。
> * **第 23、26 行：传入函数指针实参**。第 23 行和第 26 行中的函数调用分别将 `multiply2` 和 `multiply10` 作为函数指针实参传入。取地址运算符（`&`）用于提高可读性，但严格来说并不需要。[^fn-reference]
> * **第 6 行：调用 `fp`**。语法 `(*fp)(arr[i])` 调用由 `fp` 指向的函数，并传入实参 `arr[i]`。和之前一样，解引用运算符（`*`）用于提高可读性，但对于函数指针严格来说并不需要。[^fn-reference]
>

[^fn-reference]: `(*fp)(arg)` 和
`fp = &fname` 是风格上的选择，C 标准并不要求。然而，为了可读性，强烈建议使用它们。StackOverflow 上有关于此主题的 [多篇](https://stackoverflow.com/questions/7518815/function-pointer-automatic-dereferencing) [文章](https://stackoverflow.com/questions/7518815/function-pointer-automatic-dereferencing)。

## 总结

> **注意**：⚠️⚠️⚠️ 在找 IEC 前缀？
> 像 MiB、GiB 这样的 IEC 前缀严格来说不属于 C 语言内容，但本讲中有所涉及。它们链接在底部侧边栏：[IEC 与十进制前缀](#sec-iec-prefixes)。

### 总结$\dots$

* 泛型函数（即泛型）使用 void * 指针来操作内存。
  * 泛型广泛存在于 C 标准库中！（`malloc`，……）
  * 泛型需要对内存有扎实的理解；通过操作任意字节，你可能会违反数据边界，例如把两个 int 的两半“弗兰肯斯坦”式拼在一起。

* 编写泛型时：
  * 泛型指针不支持解引用。
  * 而应使用字节处理函数（`memcpy`，`memmove`）。
  * 指针运算：先用（`char *`）强制转换为字节数组。

* 函数指针使 C 语言能够实现高阶函数，例如 map、filter、排序等。

### 教材阅读

K&R 7.8.5, 8.7

## IEC 与十进制前缀

### 学习成果

* 使用十进制前缀来描述十的幂。
* 使用二进制前缀来描述二的幂。
* 熟悉涉及二的幂的数学。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 24.1 - 缓存 I：二进制前缀》<https://www.youtube.com/embed/IObh0p5Qe_A>

>

在 32 位架构上，用 4,294,967,296 这样的数字来描述 $2^{32}$ 字节的地址空间很不方便。相反，我们更倾向于使用 2 GiB（“gibibytes”）这样的术语。

这份简短参考介绍了用于十的幂和二的幂的数字前缀。这套术语有助于我们描述各种数量，从缓存和硬盘的大小到网络传输速率。

#### 十进制前缀

我们会发现，使用“kilo”“giga”等前缀来表示大的十进制数非常方便。下表描述了本课程中常用的十进制前缀。

| 前缀 | 缩写 | 幂 | 数值 |
| :--- | :--- | :--- | :--- |
| Kilo | K | $10^3$ | 1,000 |
| Mega | M | $10^6$ | 1,000,000 |
| Giga | G | $10^9$ | 1,000,000,000 |
| Tera | T | $10^{12}$ | 1,000,000,000,000 |
| Peta | P | $10^{15}$ | 1,000,000,000,000,000 |
| Exa | E | $10^{18}$ | 1,000,000,000,000,000,000 |
| Zetta | Z | $10^{21}$ | 1,000,000,000,000,000,000,000 |
| Yotta | Y | $10^{24}$ | 1,000,000,000,000,000,000,000,000 |

这些缩写随后用作单位的前缀：4 KB（四千字节）、10 Mbps（每秒十兆位）等。

这些“常用前缀”与 SI（[国际单位制](https://en.wikipedia.org/wiki/International_System_of_Units)）使用的前缀相近，但“kilo”例外（在 SI 中是小写“k”，而在计算中是大写“K”）。

> **提示**：快速检查
>
> 4 KB 是多少？

> **注**：显示答案
>
> 4,000 字节。4 KB = $ 4 \times 10^3 $ B

### IEC（二进制）前缀

IEC（国际电工委员会）定义了“kibi”、“mebi”等二进制前缀，用于描述较大的二进制数。下表描述了本课程中常用的二进制前缀。

| 前缀 | 缩写 | 幂 | 数值 |
| :--- | :--- | :--- | :--- |
| Kibi | Ki | $2^{10}$ | 1,024 |
| Mebi | Mi | $2^{20}$ | 1,048,576 |
| Gibi | Gi | $2^{30}$ | 1,073,741,824 |
| Tebi | Ti | $2^{40}$ | 1,099,511,627,776 |
| Pebi | Pi | $2^{50}$ | 1,125,899,906,842,624 |
| Exbi | Ei | $2^{60}$ | 1,152,921,504,606,846,976 |
| Zebi | Zi | $2^{70}$ | 1,180,591,620,717,411,303,424 |
| Yobi | Yi | $2^{80}$ | 1,208,925,819,614,629,174,706,176 |

与之前一样，缩写可用作单位的前缀：4 GiB（四 _gibi_ 字节，读作“ghee-bee”）。每个前缀中的“bi”很可能代表二进制，但读作“bee”。

> **提示**：快速检查
>
> 4 KiB 是多少？

> **注**：显示答案
>
> 4,096 字节。4 KiB = $ 4 \times 2^{10} $ B

### 熟悉换算

在较小的数值下，二进制和十进制是可比的，因为一千（kilo，$10^3$）接近 1,024（kibi，$2^{10}$）。这 2.4% 的差异会以指数方式累积，二进制前缀始终表示比其十进制对应前缀更大的数值。[^comparison]。

[^comparison]: 参见 [Wikipedia](https://en.wikipedia.org/wiki/Binary_prefix#Comparison_of_binary_and_decimal_prefixes)

无论如何，为了记住哪些二进制前缀对应哪些十进制前缀，我们建议记住这个近似关系：

$$ 2^{10} \approx 10^3 $$

> **提示**：快速检查
>
> $2^{34}$ B 是多少？
>

> **注**：显示答案
>
> $$
> \begin{align}
> 2^{34} &= 2^{4} \times 2^{30} \\
> &= 16 \times 2^{30}
> \end{align}
> $$
>
> $2^{34}$ B 是 16 GiB。

了解前缀换算有助于确定特定应用所需的内存或存储容量。

> **提示**：Quick Check
>
> 至少需要多少位才能寻址 2.5 TiB 的内存？

> **注**：显示答案
>
> 2.5 TiB 是：
>
> $$
> \begin{align}
> 2.5 \times 2^{40} &= 2^{40+x} \\
> &= 2^x \times 2^{40}
> \end{align}
> $$
>
> 我们需要的总位数是以下各项之和：
>
> * 40 位，用于寻址每个 TiB 块内的字节；以及
> * $x$ 位，用于指明我们处于 2.5 个块中的哪一个。为了用最少的位数表示 0 到 2.5，我们向上取整到最接近的 2 的幂，$2.5 \leq 4 = 2^2$ 个块。所以 $x = 2$（2 的幂）。
>
> 我们至少需要 42 位来寻址 2.5 TiB 的内存。

### 助记符

你应该非常熟悉十进制前缀和二进制前缀。以下是一些助记口诀，由往届学生和讲师提供：

* Kid meets giant Texas people exercising zen yoga. – Rolf O
* Kind men give ten percent extra, zestfully, youthfully. – Hava E
* Kindness means giving, teaching, permeating excess zeal yourself. – Hava E
* Kindergarten means giving teachers perfect examples (of) zeal (&) youth
* Kissing Mel Gibson, Teddy Pendergrass exclaimed: “Zesty, yo!” – Dan G
* Kissing mom gives ten percent extra zeal & youth!

### 该用哪一个？

**Base-10** 前缀常用于硬盘制造商和电信领域。例如，一条 Mbit/s 连接每秒传输 $10^6$ 位。

**Binary** 前缀常用于 RAM 和缓存，因为它们在概念上更接近体系结构。

操作系统在两者之间交替使用，但似乎已经确定采用十进制。

题外话：请记住，十进制数比其二进制对应值小，例如，1TB 约为 1TiB 的 90%。这一数值差异已成为针对存储制造商的多起诉讼的焦点，这些诉讼指控他们[虚假宣传](https://en.wikipedia.org/wiki/Vroegh_v._Eastman_Kodak_Co.)等。

在本课程中，我们将使用上面两张表中的缩写来表示数字。

### 简短练习

**换算**：将下列数字转换为每个术语所表示的字节数（你可以将答案保留
为 2 的幂的形式）。

**官方练习（先自己想一想，再展开解答对照）**
**a) 4 KiB**

<details>
<summary>官方解答</summary>

1 KiB 是 $2^{10}$，而 $4 = 2^2$，所以 $4 \text{ KiB} = 2^2 \times 2^{10} = 2^{12}$ 字节。

</details>

**官方练习（先自己想一想，再展开解答对照）**
**b) 2 MiB**

<details>
<summary>官方解答</summary>

1 MiB 是 $2^{20}$，而 $2 = 2^1$，所以 $2 \text{ MiB} = 2^1 \times 2^{20} = 2^{21}$ 字节。

</details>

**官方练习（先自己想一想，再展开解答对照）**
**c) 8 Kib**

<details>
<summary>官方解答</summary>

注意单位是 Kib（Kibibits）而不是 KiB（Kibibytes）。1 Kib 是 $2^{10}$ 位，所以 $8 \text{ Kib} = 2^3 \times 2^{10} = 2^{13}$ 位。因为一个字节中有 $8 = 2^3$ 位，我们将答案相除得到 $8 \text{ Kib} = 2^{10}$ 字节。  
*（注意 $8 \text{ Kib} = 1 \text{ KiB}$）*

</details>

**官方练习（先自己想一想，再展开解答对照）**
**d) 24 GiB**

<details>
<summary>官方解答</summary>

我们可以因式分解 $24 = 4 \times 6 = 2^2 \times 2 \times 3 = 2^3 \times 3$。1 GiB = $2^{30}$，所以我们可以写成 $24 \text{ GiB} = 2^3 \times 3 \times 2^{30} = 3 \times 2^{33}$ 字节（或者直接写成 $24 \times 2^{30}$ 字节）。

</details>

**官方练习（先自己想一想，再展开解答对照）**
**e) 19 TiB**

<details>
<summary>官方解答</summary>

注意，19 无法分解因数，也不容易用 2 的幂表示。按照与上面相同的过程，我们可以化简为 $19 \text{ TiB} = 19 \times 2^{40}$ 字节 $\approx 19$ 万亿字节。

</details>