> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## C 位运算

### 学习成果

* 理解位运算如何“翻转”或“保留”操作数中的位。
* 识别 AND、OR、XOR 和 NOT 的使用场景。

> **注**：🎥 演示视频
>
> 请使用 UC Berkeley 登录访问[此 YouTube 视频](https://www.youtube.com/watch?v=Q7w9wXs8ZBM)。
>
> 我们衷心感谢 Adelson Chua 录制此视频，他是我们 2022 年秋季 CS 61C 课程工作人员之一。

到目前为止，我们已经学习了涉及[二进制数](/courses/cs61c/learn/lec02#学习成果-1)的算术运算。在本节中，我们将学习**位运算**。

### 位运算

我们将位运算 AND、OR、XOR 和 NOT 分别表示为运算符 `&`、`|`、`^` 和 `~`。假设 `a` 和 `b` 是单比特值，以下**真值表**规定了每种运算的结果 `y`。[^bool-logic]

[^bool-logic]: “真值表”这一名称来自布尔逻辑本身。我们将在[后续章节](/courses/cs61c/learn/lec17#学习成果)中讨论逻辑设计，届时会说明将信号表示为“高”或“低”在何时有用。

tab-and 是按位 AND。仅当 **两者** `a` **和** `b` 都为 1 时，`a & b` 才为 `1`。否则，它为 `0`。

| `a` | `b` | `y` |
| :--: | :--: | :--: |
| 0 | 0 | 0 |
| 0 | 1 | 0 |
| 1 | 0 | 0 |
| 1 | 1 | 1 |

tab-or 是按位 OR。仅当 **要么** `a` **要么** `b` 为 1 时，`a | b` 才为 `1`。否则，它为 `0`。

| `a` | `b` | `y` |
| :--: | :--: | :--: |
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 1 |

tab-not 是按位 NOT。它是一元运算符，因为它只接受一个操作数。仅当 `a` 为 0 时，`~a` 才为 `1`。如果 `a` 为 1，那么 `~a` 为 0。

| `a` |`y` |
| :--: | :--: |
| 0 | 1 |
| 1 | 0 |

tab-xor 是按位异或（“exclusive OR”）。仅当 `a` 和 `b` 中**有一个**为 1 时，`a ^ b` 才为 `1`。否则，如果 `a` 和 `b` 都是 `0` 或 `1`，则 `a^b` 为 `0`。

| `a` | `b` | `y` |
| :--: | :--: | :--: |
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

#### 按位运算的性质

tab-bitwise-props 中的以下性质对单比特值 `x` 成立。证明留给你完成。

| 按位运算 | 示例 | 结果 | 通俗地说 |
| :--: | :--: | :--: | :-- |
| AND | `x & 0` | `0` | 置为 0 |
| AND | `x & 1` | `x` | 保持/透传 |
| OR | `x \| 0` | `x` | 保持/透传 |
| OR | `x \| 1` | `1` | 置为 1 |
| XOR | `x ^ 0` | `x` | 保持/透传 |
| XOR | `x ^ 1` | `~x` | 翻转/取反 |

由于其行为，我们也把 XOR 称为“条件反相器”。我们会在设计逻辑门时进一步讨论这一点（见[后续章节](/courses/cs61c/learn/lec19#学习目标)）。

### C：按位运算与逻辑运算

C 中使用按位运算符 `&`、`|` 和 `~`。对于 n 位操作数，按位运算会**一次一位地**作用于二进制数；结果的位宽取决于输入操作数。有关 8 位 `char` 值的示例，见 tab-bitwise。

| 按位运算 | C 示例 | 结果 |
| :---: | :--- | :--- |
| AND| `0b00001001 & 0b00000011` | `0b00000001` |
| OR | `0b00001001 \| 0b00000011` | `0b00001011` |
| XOR | `0b00001001 ^ 0b00000011` | `0b00001010` |
| NOT | `~0b00001001` | `0b11110110` |

然而，请注意，C 的按位运算符**不应**与 C 的**逻辑运算符** `&&`、`||` 和 `!` 混淆。相比之下，**逻辑运算**会将位值转换为真值和假值。这类运算也称为**布尔复合运算符**[^python-bool]。

[^python-bool]: 在 Python 中，布尔运算符是 `and`、`or` 和 `not`。Python 也支持按位运算符 `&`、`|`、`~` 和 `^`。

> **注**：示例
>
> 给定 4 位有符号整数 `0b0101` 和 `0b0100`：
>
> * 按位 AND：`0b0101 & 0b0100` 为 `0b0100`，即 4。
> * 逻辑 AND：`0b0101 && 0b0100` 为真，因为两个值都为真。
> * 按位 NOT：`~0b0101` 为 `0b1010`。
> * 逻辑 NOT：`!0b0101` 为假。

### 位掩码

这是我们第一次接触按位运算。我们为什么关心它？

记住，`n` 位可以表示 $2^n$ 个事物，而我们常常希望用位来表示远不止数字的许多事物。假设我们想用位模式表示 `n` 个事物是否存在。那么我们可以用我们的 `n` 个位中的每一位来表示每个事物是否存在（`1`）或不是 `0`。

使用按位运算（以及[此类按位运算的性质](#按位运算的性质)）将非常方便地使用称为**位掩码**的位模式来更新状态。

> **注**：示例 1
>
> 假设四个事物 A、B、C、D 的状态由 4 位模式 `x` 表示，其中 A 由最左边的位表示，B 由左数第二位表示，依此类推。
>
> * 如果 `x` 是 `0b0110`，那么 B 和 C 存在。
> * 假设我们想将 `D` 更新为存在。`x | 0b0001` 可以做到这一点。`0b0001` 称为位掩码。
> * 假设我们想将 A、B、C 重置为不存在。`x & 0b0001` 可以做到这一点。`0b0001` 也称为位掩码。

> **注**：示例 2
> 假设 `N` 是一个 32 位值（即 4 字节）。我们可以通过使用位掩码 `0xFF`：`N & 0xFF` 来获取 `N` 的最低有效字节（LSB）。请验证这对 `N` 的任意 32 位值都成立！
>

按位运算在之后我们介绍逻辑门时将对布尔逻辑非常有用。

### 更多 C 按位运算符：左移和右移

另外两个运算描述**位移**。

假设你有 8 位位模式（为了可读性，我们在半字节之间加了空格）：

* `x`，位模式为 `0001 0001`
* `y`，位模式为 `1111 0001`

**左移** `x << n` 将 `x` 的位向左移动 `n` 位，用 `0` 填充 `n` 个低位（“从右侧移入”）。在数学上，这等价于将 `x` 乘以 $2^{\texttt{n}}$。

  * 例如，`x << 2` 得到位模式 `0100 0100`。如果我们将 `x` 解释为有符号 8 位整数 17，那么 `x << 2` 确实等于 $17 \times 4 = 68$。
  * 左移也会遇到溢出：`x << 4` 得到位模式 `0001 0000`，其中最左边的 `1` 被“移出”8 位类型（产生有符号 8 位整数 16，这当然不是 $17 \times 2^4$）。

**右移**，`x >> n` 将 `x` 的位向右移动 `n` 位。在数学上，这等价于对除以 $2^{\texttt{n}}$ 的结果向下取整。我们仍然需要以某种方式填充从右侧移入的高位，但 C 中的具体操作取决于 `x` 的类型。

* **逻辑右移**“零扩展”，并用 `0` 填充高位。如果 `x` 是无符号 8 位整数，那么 `x >> 2` 得到位模式 `0000 0100`，其中最右边的 `1` 被移出。这等价于 `(unsigned char) 17 >> 2` 得到 `4`。

* **算术右移**“符号扩展”，并用 `x` 的符号位填充高位。因此，在使用有符号操作数时，算术右移会保留结果的符号位。

> **注**：示例
>
> 如果 `y` 是一个补码 8 位有符号整数，位模式为 `1111 0001`，那么 `y >> 2` 得到位模式 `1111 1100`，其中最右边的 `1` 被移出。这等价于 `(char) -15 >> 2` 得到 `-4`。
>

> **注意**：快速检查
>
> 为什么我们不为 _左_ 移定义逻辑移位和算术移位？

> **注**：显示答案
>
> 从逻辑上看，左移会将位模式向左移动并插入零。从算术上看，左移一个数（无论其符号如何）会将其乘以 2 的幂，这同样会插入零。因此，算术左移和逻辑左移是等价的。

### 练习

> **提示**：练习
> 执行下面的代码后，`y` 是什么？
>

```c
uint32_t N = 0x34FF;
uint32_t y = N & ((N << 0x10) >> 0x8);
```

>
> * **A.** `0x0`
> * **B.** `0x3400`
> * **C.** `0x4F0`
> * **D.** `0xFF00`
> * **E.** `0x34FF`
> * **F.** 其他
>

> **注**：显示答案
>
> **B.** `0x3400`。
>
> * `N` 是 `0x000034FF`
> * `N << 0x10` 是 `0x34FF 0000`。我们将 `N` 左移 16 位。
> * `(N << 0x10) >> 0x8` 是 `0x0034 FF00`。因为 `N` 是无符号整数，算术右移 8 位会插入零，因此等价于逻辑右移。
> * `N & (N << 0x10) >> 0x8` 是 `0x0000 3400`，如 fig-bit-shift 所示。注意，`0x34 & 0x00` 和 `0xFF & 0x00` 都为零，因为任何值与 0 进行按位与都会将所有位设置为零。
>
>

![0x000034FF 与 0x0034FF00 之间的按位与运算，结果为 0x00003400。中间字节被高亮显示，以展示字节 0x34 与 0xFF 之间的按位与，其中仅保留重叠的 1 位。](/learn/cs61c/assets/c-odds-and-ends-bit-shift.webp)

*`N & (N << 0x10) >> 0x8` 的结果，即 `0x000034FF & 0x0034 FF00`*

>

## 字、字节序

### 学习成果

* 获得关于硬件字长如何影响已编译 C 程序内存布局的直观理解。
* 区分 32 位和 64 位架构。
* 读懂在小端机器上编译的 C 程序的内存布局。
* 理解填充和打包如何影响 C 结构体中成员的内存布局。

> **注**：🎥 讲座视频：字节序
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 07.3 讲 - RISC-V 简介：RISC-V add/sub 指令》<https://www.youtube.com/embed/wXGhuhLKkqg>

### 字

一个字里有什么？在计算机体系结构中，硬件**字**是一种重要的数据单位。字长决定计算机结构和运行的许多方面，从计算机如何访问内存，到编译器如何将单个 C 算术运算转换为多条汇编指令。32 位体系结构的字长为 32 位，即 4 字节。64 位体系结构的字长为 64 位，即 8 字节。

在大多数现代体系结构中，字长通常决定（除其他因素外[^word]）**最大可能地址**，并因此决定 C 指针的大小（参见 [地址空间](#字字节序)。32 位体系结构具有 4 字节指针；64 位体系结构具有 8 字节指针。字长通常还决定**最小可访问或最高效可访问的内存单位**。在 32 位体系结构上，内存读写通常以 4 字节为单位；在 64 位体系结构上，以 8 字节为单位。

[^word]: 硬件字长是计算机中自然的访问单位，并对应于硬件寄存器大小（将在[后续章节](/courses/cs61c/learn/lec09#寄存器大小)中讨论）。相应地，这个寄存器大小决定最小可访问的内存单位、地址的大小等。

我们将在学习指令集体系结构时更详细地讨论硬件字。现在，我们使用字的概念来提醒自己：编译后的 C 程序产生的内存布局是*依赖于体系结构的*。下面我们讨论编译后程序的几个依赖于体系结构的特征。

### 地址空间

**地址空间**是特定机器上可寻址内存位置的假想范围。例如，在 32 位体系结构中，一个指针可以寻址内存中的 $2^{32}$ 个位置[^in-practice]。因为内存是按字节寻址且连续的，所以程序地址空间的大小为 $2^{32}$ 字节（即 4 GiB，也就是“四个吉比字节”。我们稍后介绍这种记法）。

[^in-practice]: 逻辑上如此，实践中并非如此。某些内存区域受读/写保护，例如，访问地址 `0`（`NULL`）处的内存会导致错误。

> **提示**：快速检查
>
> 在 32 位体系结构中，`sizeof(int *)` 是什么？`sizeof(char *)`？

> **注**：显示答案
>
> 32 位体系结构上的指针必须足够大，以表示地址空间中的所有可能地址。32 位体系结构的地址空间是从 `0x00000000` 到 `0xFFFFFFFF` 的 $2^{32}$ 个字节地址。这些地址对应于 32 位的位模式，因此指针必须能够存储 32 位信息。
>
> 因此，32 位体系结构上的所有指针都必须为 4 字节宽[^why-not-larger]，所以 `sizeof(int *)` 为 `sizeof(char *)` 为 `sizeof(int **)` 为 4。
>
> [^why-not-larger]: 为什么我们不把 32 位体系结构的指针做得大于 4 字节？主要原因是存储效率；如果指针地址永远不会大于 4 字节，就不要通过分配额外字节来浪费空间。次要原因是约定；根据定义，32 位体系结构定义了[字长](#字字节序)，而字长定义了指针大小。

### 地址空间的另一种视图

在讨论我们的示例之前，我们想分享一张内存示意图；它乍看可能令人困惑，但在解释任何编译后的 C 程序的内存布局时都将极其有用。

回想一下，32 位体系结构上的内存被布置成一个由 $2^{32}$ 字节组成的非常长的数组。无论水平还是垂直，非常长的数组都无法放入任何页面。相反，我们使用类似 tab-mem-layout 的可视化方式，它将内存显示为每行 4 字节，从低地址到高地址：

* 在最右侧四列中，“xx”值指代内存四个字节中每个字节处的数据（假设的或其他情况）。这四个字节具有连续的内存地址。
* 最左侧列表示该行中字节的*最低*地址，即最右侧字节的地址。
* 在给定行中，最右侧字节具有最低地址，最左侧字节具有最高地址。这由 +3、+2、+1 和 +0 表头解释。

| 地址 | +3 | +2 | +1 | +0 |
| :--- | :--- | :--- | :--- | :--- |
| `0x0` | xx | xx | xx | xx |
| `0x4` | xx | xx | xx | xx |
| `...` | ... | ... | ... | ... |
| `0xFFFFFFF8` | xx | xx | xx | xx |
| `0xFFFFFFFC` | xx | xx | xx | xx |

> **注**：示例字节地址
>
> * 右上角的“xx”位于地址 `0x0000000`，或 `0b0000 0000 ... 0000 0000`。这是 32-bit 地址空间中可能的最低地址。
> * 左上角的“xx”位于地址 `0x00000003`，或 `0b0000 0000 ... 0000 0011`。
> * 右下角的“xx”位于地址 `0xFFFFFFC`，或 `0b1111 1111 ... 1111 1100`。
> * 左下角的“xx”位于地址 `0xFFFFFFFF`，或 `0b1111 1111 ... 1111 1111`。这是 32-bit 地址空间中可能的最高地址。
>

这个可视化有一个显著特点：左列中的地址都是 4 的倍数。这种布局实际上将我们的内存布局按 **字** 对齐，因为 32-bit 架构的字是 4-byte 的。

这个可视化有一个令人困惑的特点：“较低”的地址位于较靠前的行，而“较高”的地址位于较靠后的行。对于我们这些重视有意义命名约定的人来说，这并不理想。然而，当使用像 `gdb` 这样的调试器显示大范围内存时，命令行输出通常先显示从较低地址开始的数据，就像这个可视化中一样。

### 编译后程序示例

假设以下 C 程序在 32-bit 架构上编译，并产生 tab-word-program 中的内存布局。

```c
#include <stdio.h>
#include <stdint.h>

int main(int argc, char *argv[]) {
  int32_t value = 0x12345678;
  char str1[] = "hi!";
  char str2[] = "cs61c";
  int16_t short_val = 0xaabb;
  …

  return 0;
}
```

| 地址 | +3 | +2 | +1 | +0 |
| :--- | :--- | :--- | :--- | :--- |
| `0x0` | xx | xx | xx | xx |
| `0x4` | xx | xx | xx | xx |
| `...` | ... | ... | ... | ... |
| `0x7F...FE164` | `0xaa` | `0xbb` | xx | xx |
| `0x7F...FE168` | `0x12` | `0x34` | `0x56` | `0x78` |
| `0x7F...FE16C` | `'i'` | `'h'` | xx | xx |
| `0x7F...FE170` | `'s'` | `'c'` | `'\0'` | `'!'` |
| `0x7F...FE174` | `'\0'` | `'c'` | `'1'` | `'6'` |
| `0x7F...FE178` | xx | xx | xx | xx |
| `...` | ... | ... | ... | ... |
| `0xFFFFFFFC` | xx | xx | xx | xx |

> **提示**：快速检查
>
> 确定 `value` 和 `str1` 的地址。

> **注**：显示答案
>
> 回想一下，存储值的地址是该值各字节中的 **最低** 地址。
>
> * `value`（十进制下的 32-bit 有符号整数 305419896）有四个字节：`0x12`、`0x34`、`0x56` 和 `0x78`。这四个字节中的最低地址是字节 `0x78` 的地址，即 `0x7FFFE168`。
>
> * `str1` 是 C 字符串 `"hi!"`，它有四个字节，包括空终止符：`'h'`、`'i'`、`'!'`、`'\0'`。这些字节中的最低地址是 `'h'` 的地址，即 `0x7FFFE16C` + 2，也就是 `0x7FFFE16E`。
>

这个内存布局有两个依赖于架构的方面：

1. `value` 的字节似乎以“反向”顺序存储。最低有效字节 `0x78` 具有最低地址！
1. 字大小的 `value` 的地址是 `0x7FFFE168`，它是四的倍数。

综合这两个观察结果可知，该架构是 **小端序**，并且 32-bit 整数（也许还有其他字大小的值）是 **字对齐** 的。

### 字节序

当数据在内存中占据多个连续字节时，计算机必须确定这些字节中哪一个存储在最低地址。这一决定通常由硬件架构以及从内存读取字节的顺序决定。

这种属性称为**字节序**。[^gulliver] 对于给定的字：

* **小端**机器先存储*最低*有效字节，位于该字的最低地址处。
* **大端**机器先存储*最高*有效字节，位于该字的最低地址处。

字节序的选择是一种约定[^endianness]。几乎所有现代计算机架构都是小端。

> **提示**：快速检查
>
> tab-word-program 中的图示如何帮助我们读取 32 位整数？

> **注**：显示答案
>
> 该 32 位架构是**小端**。我们知道这一点，因为整数 `0x12345678` 的最低有效字节是 `0x78`，它最先存储在最低地址处。
>
> 在 tab-word-program 中，数据列按相反顺序枚举：+3、+2、+1、+0。这有助于我们以**人类格式**读取数字，例如，`0x12` 在左侧，`0x78` 在右侧。
>

在 [Wikipedia](https://en.wikipedia.org/wiki/Endianness) 上阅读更多关于字节序的内容。

[^gulliver]: “小端”和“大端”术语源自 Jonathan Swift 的 _Gulliver's Travels_（1726），由 Danny Cohen 创造。阅读 Internet Experiment Note [Holy Wars and a Plea for Peace](https://www.rfc-editor.org/ien/ien137.txt) 以获取更多信息。

[^endianness]: 字节序也可以指字节在网络和其他数据通信介质上传输的顺序；大多数现代互联网网络偏好大端。参见 [Reddit](https://www.reddit.com/r/learnprogramming/comments/1emdohb/can_someone_explain_to_me_why_therere_big_endian/) 上一个相对有趣的讨论。

#### 运行演示

以下说明主要供参考。我们建议先完成 Lab 02，以便对 `gdb` 有一些经验。注意，为了将 `gdb` 连接到源文件，你需要运行下面的 `make` 命令，该命令会使用调试符号编译程序。

> **注**：演示 gdb 命令
>

```bash
$ make clean
$ gdb endianness
(gdb) b 9 # set breakpoint at line 9
(gdb) r     # run, initializing all vars
(gdb) p/x str  # see string bytes
(gdb) p/x str2
(gdb) # print one word, show in hex
(gdb) x/1wx 0x7fffffffe164
(gdb) <enter> # repeat last action
(gdb) … # keep pressing <enter>
(gdb) # LSB in lowest address/word
(gdb) # print 4 bytes, show in hex
(gdb) x/4bx 0x7fffffffe164
(gdb) <enter> # repeat last action
(gdb) … # keep pressing <enter>
(gdb) q
```

### 对齐

#### 字对齐

硬件字所定义的一项关键操作是内存访问。正如我们将看到的，许多架构都针对 *字对齐* 的内存访问进行了优化。这意味着，当一个完整的字位于字长的整数倍的内存地址时，访问它会非常快。对于 32-bit 架构，这意味着读取 4 bytes，其中第一个字节位于 4-byte 边界上。

在 word-program 的四个变量中，只有 `value` 是一个字的大小。因此，编译器已将 `value` 按字边界对齐。其他变量 `str1`、`str2` 和 `short_val` 的值不是字大小，因此没有这种约束。

#### 结构体对齐

让我们重新审视 `struct` 的概念，并考虑每个声明的 `struct` 占用多少空间。

摘自[Wikipedia](https://en.wikipedia.org/wiki/Data_structure_alignment)：
数据结构对齐是指数据在计算机内存中排列和访问的方式。它包含三个相互独立但又彼此相关的问题：数据对齐、数据结构填充和打包。

_数据对齐_是指按照元素的自然对齐来对齐元素。为确保自然对齐，可能需要在结构体元素之间或结构体最后一个元素之后插入一些_填充_。例如，在 32-bit 机器上，一个包含 16-bit 值后跟 32-bit 值的数据结构，可以在 16-bit 值和 32-bit 值之间留有 16 bits 的填充，以使 32-bit 值对齐到 32-bit 边界。或者，可以_打包_结构体，省略填充，这可能导致访问变慢，但节省 16 bits 的内存。

考虑 `foo` 结构体：

```c
struct foo {
    int32_t a;
    char b;
    struct foo *c;
}
```

单独来看，一个 32 位整数、一个字符和一个结构体指针共占用 9 个字节。然而，当它们一起声明为一个结构体时，C 编译器常常会选择在结构体本身中引入**填充**，以对齐结构体的成员。对结构体进行填充，使得对其成员的操作能够利用字对齐带来的同样加速效果，就像这些成员是分别声明的一样。

| +3 | +2 | +1 | +0 |
| :--- | :--- | :--- | :--- |
| AA | AA | AA | AA |
| xx | xx | xx | BB |
| CC | CC | CC | CC |

> **注**：说明
>
> 假设我们声明 `struct foo s;` 并将程序编译到 32-bit 架构上。我们可能会看到如上所示的 tab-struct。
>
> - AA 表示 `s.a` 占用的四个字节。`sizeof(s.a)` 为 4。
> - BB 表示 `s.b` 占用的单个字节。`sizeof(s.b)` 为 1。`s.b` 的精确对齐方式取决于具体实现。
> - CC 表示 `s.c` 占用的四个字节。`sizeof(s.c)` 为 4。

归根结底，`struct` 声明只是关于如何把一堆字节安排进一个“桶”里的指导原则。struct 的精确大小——以及 struct 类型内部的字段顺序——取决于 C 编译器，以及它是在针对填充（padding）还是打包（packing）进行优化。我们建议你始终用像 `gdb` 这样的调试器检查大小。

## 链表：add_front

### 学习目标

* 编写在动态内存中使用结构体和 typedef 的代码
* 练习使用 `malloc` 在堆上分配内存
* 编写使用带双指针的函数的代码。

在本节和[下一节](https://notes.cs61c.org/content/c-odds-and-ends/ll-full#sec-ll-full)中，我们将看到一个使用结构体、指针和动态内存（堆）来实现 C 字符串链表的示例。

> **注意**：不同的代码，不同的学习目标
>
> 本节和[下一节](https://notes.cs61c.org/content/c-odds-and-ends/ll-full#sec-ll-full)中的代码在链表头部的声明上有所不同。这是有意为之，以聚焦于不同的学习成果：
>
> * 本节练习双指针。
> * [下一节](https://notes.cs61c.org/content/c-odds-and-ends/ll-full#sec-ll-full)有意将链表接口的定义与其实现抽象分离。
>

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 05.2 讲 - C 内存管理：链表示例》<https://www.youtube.com/embed/sJaSIlZzBPk?si=4Ar6Alh95EZZrdg>

>

本课程笔记中讨论的代码与讲座视频略有不同：

* 命名约定已更新为更接近 C 的风格（例如，`snake_case`；typedef 以 `_t` 为后缀）
* 课程笔记代码呈现了一个较为真实的链表场景，其中 `head` 指针在 `main` 中声明，然后通过 `add_to_front` 函数更新（因此使用双指针参数）

### `node_t` 结构体

**链表**是一种可以递归描述的数据结构，其定义见[下文](#链表add_front)：

```c
typedef struct _node node_t;
struct _node {
    char *data;
    node_t *next;
};
```

每个 `node_t` 有两个字段：`data`，它有一个指针（例如，节点“存储”一个字符串），以及 `next`，它是指向另一个 `node_t` 的指针。递归结构意味着一个节点的 `next` 指针指向另一个 `node_t`，后者又指向下一个 `node_t`，依此类推，直到最后一个节点的 `next` 成员为 `NULL`，表示链表的结束。

为了让代码更简洁，我们使用 `typedef`。第 1 行将 `node_t` 声明为 `struct _node` 的别名，后者已被前向声明但尚未定义。从第 2 行开始，则定义 `struct _node` 的字段。[^typedef-struct]

[^typedef-struct]: 在 [StackOverflow](https://stackoverflow.com/questions/71270954/how-to-properly-use-typedef-for-structs-in-c) 上阅读有关 `typedef` 和 `struct` 约定的内容。

### 链表代码：`add_to_front`

让我们看看将字符串添加到现有链表的代码。

在[下面](#链表代码add_to_front)的代码中，`head` 被定义为指向链表中第一个节点的指针。链表一开始为空，即 `head` 不指向任何内容（`NULL`）。然后，第 4 行调用 `add_to_front`。从这次调用返回后，我们期望 `head` 现在应指向一个节点，该节点含有传入字符串的*副本*。[^ll-str-malloc]

[^ll-str-malloc]: 学生常问，为什么 `add_to_front` 要创建一个指向字符串 _副本_ 的节点。毕竟字符串已经存在，为什么不直接指向它呢？我的看法是：`add_to_front` 正在创建一个新节点，理想情况下该节点的数据应由它自己控制。如果我们把节点内存的分配/释放推给节点函数，就能降低节点数据包含悬空指针的风险。最后，大多数链表应用都会修改节点数据；我们先把字符串常量复制到动态内存中，以便修改它们。

```c

# include <string.h>
int main() {
  node_t *head = NULL;
  add_to_front(&head, "abc");
  …  // free nodes, strings here…
}

void add_to_front(node_t **head_ptr, char *data) {
  node_t *node = (node_t *) malloc(sizeof(node_t));
  node->data = (char *) malloc(strlen(data) + 1); // extra byte
  strcpy(node->data, data);  // strcpy also copies null terminator
  node->next = *head_ptr;
  *head_ptr = node;
}
```

考虑上面的 `add_to_front` 函数。该函数接收两个指针：一个指向链表（一个**二级指针** `node_t **head_ptr`）和一个字符串 `char * data`。
回想一下，指针是将数据传入函数的轻量方式，即使链表或字符串本身相当大也是如此。

但为什么要用二级指针？我们会在逐行跟踪代码后讨论这一点。

#### [第 4 行](#链表代码add_to_front)：`main`

传入的第一个参数是一个地址（`&head`）；换句话说，`head_ptr` 是一个指向 `head` 的**指针**。传入的第二个参数是一个字符串常量（即只读数组）。虽然 C 是按值传递，但数组参数会退化为指向首元素的指针，因此 `data` 是指向该字符串常量中第一个字符的指针。

![add_to_front 的参数绑定：head_ptr 接收 head 的地址，head 的当前值为 NULL，data 指向字符串常量 abc，该字符串以终止空字节结尾。](/learn/cs61c/assets/c-odds-and-ends-ll-line04.webp)

*`add_to_front` 参数赋值*

#### [第 9 行](#链表代码add_to_front)：为新节点分配堆空间

这次 `malloc` 调用在动态内存（即堆）中创建了一个新的 `node_t` 结构体。在示意图中，`node` 指向堆地址 `0x300` 处新分配的 `node_t`。此时，该节点的内容——包括 `data` 和 `next` 字段——都只是垃圾值，因为 C 不会为你初始化它们。

![节点分配后，局部指针 node 保存新 node_t 的堆地址 0x300，该 node_t 的 data 和 next 字段仍未初始化。](/learn/cs61c/assets/c-odds-and-ends-ll-line09.webp)

*第 9 行*

#### [Line 10](#链表代码add_to_front)：为新节点的字符串分配堆空间

右侧：这个 `malloc` 调用会在动态内存中创建一个新的字符数组。在复制字符串之前，我们在堆上为它[^ll-str-malloc]腾出空间。

字符串被定义为以 null 结尾的字符数组；因此用 `malloc` 为字符串分配空间时总是涉及 `strlen(string) + 1`。我们使用 `strlen(string)` 来查明字符串有多长，但请记住 `strlen` 不包括 null 终止符。如果字符串是 `"abc"`，`strlen` 会说是三，但你实际上需要四才能包含 `'\0'`。

左侧：由 `malloc` 返回的指针随后使用箭头表示法（`node->data`）被设置为 `node` 的 `data` 字段，箭头表示法是一种基于指针的方式，用于沿着 `node` 找到其 `data` 字段。

![在分配字符串存储空间后，node->data 被设置为堆地址 0x350，该地址指向为 abc 和空字符终止符预留的四个未初始化字节。](/learn/cs61c/assets/c-odds-and-ends-ll-line10.webp)

*第 10 行*

#### [第 11 行](#链表代码add_to_front)：`strcpy` 字符串数据

一旦我们预留了那块未初始化的空间，就调用 `strcpy`（字符串复制）把值复制过来。这会将字符 `'a'`、`'b'`、`'c'` 以及一个空终止符复制到我们新分配的空间中。[^ll-str-strcpy]

[^ll-str-strcpy]: `strcpy` 是一个可怕的函数。摘自 `man` 页面：“`strcpy(dst, src)`将 `src` 所指向的字符串复制到 `dst` 所指向缓冲区处的字符串中。程序员负责分配足够大的目标缓冲区，即 `strlen(src) + 1`。”

![执行 strcpy 后，node->data 处的堆字节包含 a、b、c 和空终止符，而 node->next 仍未初始化。](/learn/cs61c/assets/c-odds-and-ends-ll-line11.webp)

*第 11 行*

#### [第 12 行](#链表代码add_to_front)：更新新节点的 next 指针

接下来，我们设置 `node` 的 `next` 字段。这是一个很好的共享示例；新节点的 next 指针现在指向链表原来的头。注意，我们用 `*head_ptr`（一个指向节点的二级指针）来解引用。在这种情况下，`head_ptr` _指向_ `NULL`，因此解引用 `head_ptr` 会得到地址 `NULL`，我们将其复制到结构体中。

![将 node->next 设置为 *head_ptr 会把 NULL 存入 next 字段，使新节点成为单节点链表的尾节点。](/learn/cs61c/assets/c-odds-and-ends-ll-line12.webp)

*第 12 行*

#### [第 13 行](#链表代码add_to_front)：更新链表头

最后，我们必须更新链表的头，它被定义为指向链表中第一个节点的指针。“head”当前是 `NULL`，但应更新为 `0x300`，即我们刚刚创建的结构体的地址，按定义也就是 `node` 所指向的内容。因此，只需将 `*head_ptr`（`head_ptr` 所指向的值）设置为 `node`（0x300）即可。

![将 *head_ptr 更新为 node 会把 0x300 写入 head，因此链表头现在指向新分配的节点，该节点的 data 指向 abc。](/learn/cs61c/assets/c-odds-and-ends-ll-line13.webp)

*第 13 行*

#### [第 4 行](#链表代码add_to_front) 函数调用后返回 `main`

回想一下，函数中声明的变量在函数退出后会被栈回收。堆分配的 `node_t` 结构体和字符串会保留下来，但局部指针 `node` 会消失。不过，我们仍然可以跟踪我们创建的节点，因为双重指针让我们能够直接更新我们的 `head` 变量的值。

![返回 main 后的状态：局部变量 node 已消失，但 head 现在存储 0x300，并且仍能到达堆节点和复制后的字符串 abc。](/learn/cs61c/assets/c-odds-and-ends-ll-line05.webp)

*从第 4 行的函数调用返回*

### 结论

这个例子展示了如何在 C 中熟练地使用结构体和指针。我们会继续向你展示更多示例，让你更熟悉内存管理的工作方式。祝你好运，我们下一节见！

## 链表：完整实现

### 学习成果

* 用 C 实现链表数据结构。
* 使用头文件（`.h`）将链表接口与链表实现抽象分离。

我们在[上一节](#链表add_front)的基础上，为链表实现一整套功能。

> **注意**：不同的代码，不同的学习目标
>
> 本节中的代码与[上一节](#链表add_front)中的代码在链表头部的声明上有所不同。这是有意为之，以聚焦不同的学习成果：
>
> * [上一节](#链表add_front)是对双指针的练习。
> * 本节有意将链表定义与其实现抽象分离。
>
> 本节的主要收获是头文件与源文件的分离。至少截至 2026 年春季，本课程不期望你需要定义自己的头文件。[^temperature]
>
> [^temperature]: 如果你好奇，[Wikibooks](https://en.wikibooks.org/wiki/C_Programming/Headers_and_libraries) 提供了一个全面且最新的简单温度库示例，其解释比这里提供的更多。

### 链表库

在本节中，我们希望用 C 实现一个供他人使用的链表。

* **创建**一个链表。
* **添加**一个新节点（包含所提供字符串的副本）到链表前端。
* **打印**链表中的所有字符串。
* **释放**并删除链表。

#### 头文件与源文件

理想情况下，我们希望在对链表进行对外说明时隐藏实现的内部细节。C 提供了一种简单的约定来实现这一点：**头文件**（`.h` 头文件）和 **源文件***（`.c` 文件）。

* 头文件：声明 `struct` 名称或 `typedef`s，声明函数签名等。
* 源文件：实现函数等。

这样做后，我们可以编译源文件，并将我们的链表作为其头文件和一个已编译的源二进制文件分发。另一位程序员随后需要包含该头文件（例如使用 `#include <linked_list.h>`），但不需要重新编译源二进制文件。

我们将在后续章节中讨论这个编译和链接过程。

### 指定：`linkedlist.h`

为了避免污染全局命名空间，我们将在函数名前加上 `list_`。下面的头文件定义了链表接口：

头文件：`linkedlist.h`

```c
#ifndef LINKEDLIST_H
#define LINKEDLIST_H

typedef struct _node node_t;           // forward declaration
typedef struct _linked_list linked_list_t;  // opaque list type

// Create a new empty list
linked_list_t* list_create(void);

// Add a node to the front of the list
void list_add_front(linked_list_t *list, const char* data);

// Print the list
void list_print(const linked_list_t *list);

// Free the list and all associated memory
void list_free(linked_list_t *list);

#endif
```

注：

* 第 1-2 行：这些宏防止重复包含，例如，如果此头文件被项目中的多个 C 文件包含。
* 第 4 行：这是一个**前向**声明。之所以是“前向”，是因为我们尚未定义 `struct _node`（我们在源文件中连同其实现一起定义它）。
* 第 4-5 行：结构体名称 `struct _node` 和 `struct _linked_list` 是不透明的，因为库用户不需要显式使用 `_node` 和 `_linked_list`，因此我们在名称前加上 `_`。

### 实现：`linkedlist.c`

源文件：`linkedlist.c`

```c

#include "linkedlist.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct _node {
   char *data;
   node_t *next;
};

struct _linked_list {
   node_t *head;
};

// Create a new empty list
linked_list_t *list_create(void) {
   linked_list_t *list = malloc(sizeof(linked_list_t));
   if (!list) return NULL;
   list->head = NULL;
   return list;
}

// Add a node to the front, assumes list not NULL
void list_add_front(linked_list_t* list, const char* data) {
   node_t* node = malloc(sizeof(node_t));
   if (NULL == node) { printf("Error in list_add_front: Couldn't allocate node_t\n"); exit(1);}
   node->data = (char *) malloc(strlen(data) + 1); // extra byte
   if (NULL == node->data) { printf("Error in list_add_front: Couldn't allocate string\n"); exit(1);}
   strcpy(node->data, data);
   node->next = list->head;
   list->head = node; // different from before
}

// Print the list
void list_print(const linked_list_t *list) {
   node_t *current = list->head;
   while (current) {
       printf("%s -> ", current->data);
       current = current->next;
   }
   printf("NULL\n");
}

// Free the list storage and the data
void list_free(linked_list_t *list) {
   node_t *current = list->head;
   while (current) {
       node_t *next = current->next;
       free(current->data);
       free(current);
       current = next;
   }
   free(list);
}
```

注：

* 第 6-13 行：因为头文件已经定义了 `typedef`，我们可以在函数声明中直接使用 `typedef`。然而，`struct _node` 和 `struct _linked_list` 的定义仍必须使用它们不透明的 `struct` 名称。
* 第 31 行：如之前所述，此实现与[上一节](#链表add_front)中的 `add_to_front` 略有不同。
* 第 49-50 行：我们必须先释放堆分配的 `data` 字符串，再释放节点 `current` 本身，而不是反过来。这样做可以避免我们在释放后使用 `current`。

### 使用：`list_demo.c`

现在让我们在下面的程序中使用这个链表接口。

示例程序 `list_demo.c`

```c
#include "linkedlist.h"
#include <stdio.h>

int main(void) {
   linked_list_t *list = list_create();
   if (NULL == list) { printf("Error in main: Couldn't allocate linked_list_t`\n"); return(1);}

   list_add_front(list, "Alice");
   list_add_front(list, "Bob");
   list_add_front(list, "Cara");

   list_print(list);  // Cara -> Bob -> Alice -> NULL

   list_free(list);
   return 0;
}
```

注：

* 第 1 行：我们不包含 `linkedlist.c` 源文件！包含头文件 `linkedlist.h` 就足以前向声明所需的结构体和函数名，以便在 `main` 中使用。
* 第 4 行：`main` 的参数中的 `void` 指定 `main` 不接受任何命令行参数。[^main-void]

[^main-void]: 这种声明是否比，比如说，`int main()` 更可取，尚有争议。参见 [StackOverflow](https://stackoverflow.com/questions/12225171/difference-between-int-main-and-int-mainvoid)。

#### 运行演示

下面的演示仅供参考。

```bash
$ ls
linkedlist.c linkedlist.h list_demo.c Makefile
$ make
gcc -Wall -Wextra -std=c17 -c list_demo.c -o list_demo.o
gcc -Wall -Wextra -std=c17 -c linkedlist.c -o linkedlist.o
gcc -Wall -Wextra -std=c17 -o list_demo list_demo.o linkedlist.o
$ ./list_demo 
Cara -> Bob -> Alice -> NULL
```

本课程不要求你们编写 Makefile，所以如果好奇，可以点击下方。

> **注**：展开查看 `Makefile` 内容

```bash
# Compiler
CC = gcc

# Compiler flags
CFLAGS = -Wall -Wextra -std=c17

# Target executable
TARGET = list_demo

# Source files
SRC = list_demo.c linkedlist.c

# Object files (replace .c with .o)
OBJ = $(SRC:.c=.o)

# Default rule
all: $(TARGET)

# Link object files into executable
$(TARGET): $(OBJ)
	$(CC) $(CFLAGS) -o $(TARGET) $(OBJ)

# Compile .c files to .o and generate dependencies
%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

# Include dependency files (if they exist)
-include $(DEP)

# Clean up build files
clean:
	rm -f $(OBJ) $(TARGET) $(DEP)
```

### 结论

我们可以用 C 实现库 API（应用程序接口）。

* `.h` 文件中的头文件指定 API。注意命名，避免污染全局命名空间！
* 在 `.c` 文件中实现该 API（这些文件应 `#include` `.h` 文件）
* 在其他 `.c` 文件中使用它们（这些文件也应 `#include` `.h` 文件）

## 总结

### 最后总结$\dots$

### 练习

检验你的知识！

#### 简短练习

**官方练习（先自己想一想，再展开解答对照）**

1. 在初始化 `arr` 后，填写每个系统的内存内容。假设 `arr` 从内存地址 `0x1000` 开始。

```
uint32_t arr[2] = {0xD3ADB33F, 0x61C0FFEE};
```

**(a)** 小端系统

|        | +0    | +1    | +2    | +3    |
|--------|-------|-------|-------|-------|
|        | ...                   |
| `0x1000` |       |       |       |       |
| `0x1004` |       |       |       |       |
|        | ...                   |

**(b)** 大端系统

|        | +0    | +1    | +2    | +3    |
|--------|-------|-------|-------|-------|
|        | ...                   |
| `0x1000` |       |       |       |       |
| `0x1004` |       |       |       |       |
|        | ...                   |

<details>
<summary>官方解答</summary>


**(a)** 小端系统

|        | +0    | +1    | +2    | +3    |
|--------|-------|-------|-------|-------|
|        | ...                   |
| `0x1000` | `0x3F` | `0xB3` | `0xAD` | `0xD3` |
| `0x1004` | `0xEE` | `0xFF` | `0xC0` | `0x61` |
|        | ...                   |

**(b)** 大端系统

|        | +0    | +1    | +2    | +3    |
|--------|-------|-------|-------|-------|
|        | ...                   |
| `0x1000` | `0xD3` | `0xAD` | `0xB3` | `0x3F` |
| `0x1004` | `0x61` | `0xC0` | `0xFF` | `0xEE` |
|        | ...                   |


</details>