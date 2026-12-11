> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS161 官方教材 Computer Security（textbook.cs161.org，David Wagner、Nicholas Weaver、Peyrin Kao 等，CC BY-SA 4.0 署名—相同方式共享），由生成脚本自官方源仓库汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

# 2. x86 汇编与调用栈

我们概述 x86 汇编，它与 CS 61C 中教授的 RISC-V 汇编略有不同。

## 2.1. 数字表示

在最底层，计算机将内存存储为单独的位，其中每个位要么是 0 要么是 1。我们使用几种计量单位来表示位的集合：

- 1 _byte_ = 8 bits
- 1 _word_ = 32 bits（在 32-bit 架构上）

例如，字符串 `1000100010001000` 有 16 bits，即 2 bytes。

“word”是指针的大小，这取决于你的 CPU 架构。为便于教学，本课程除非另有说明，否则使用 32-bit 架构。请注意，许多现代机器已经转向 64-bit 架构。

有时我们使用十六进制作为写出长位串的简写。在十六进制简写中，每个十六进制数字表示 4 bits。下表显示了二进制与十六进制之间的转换。

| 二进制 | 十六进制 | 二进制 | 十六进制 |
| :----: | :---------: | :----: | :---------: |
|  0000  |      0      |  1000  |      8      |
|  0001  |      1      |  1001  |      9      |
|  0010  |      2      |  1010  |      A      |
|  0011  |      3      |  1011  |      B      |
|  0100  |      4      |  1100  |      C      |
|  0101  |      5      |  1101  |      D      |
|  0110  |      6      |  1110  |      E      |
|  0111  |      7      |  1111  |      F      |

为了区分二进制字符串和十六进制字符串，我们在二进制字符串前加上 `0b`，在十六进制字符串前加上 `0x`。

检查一下：将二进制字符串 `0b1100000101100001` 转换为十六进制。[^1]

## 2.2. 编译器、汇编器、链接器、加载器

运行 C 程序主要有四个步骤：

1. _编译器_ 将你的 C 代码翻译成汇编指令。CS 61C 介绍 RISC-V 指令集。在 161 中，我们使用 x86，它在服务器和台式机中比 RISC-V 更常见。
2. _汇编器_ 将编译器生成的汇编指令翻译成机器码（原始比特）。你可能还记得在 CS 61C 中使用 RISC-V 绿表将汇编指令翻译成原始比特。这就是汇编器所做的工作。
3. _链接器_ 解析对外部库的依赖。链接器完成外部库链接后，会输出一个可运行的程序二进制可执行文件。就本课程而言，你基本可以忽略链接器。
4. 当用户运行该可执行文件时，_加载器_ 会在内存中建立地址空间，并运行可执行文件中的机器码指令。

## 2.3. C 内存布局

在运行时，操作系统会为程序分配一个地址空间，用于存储程序执行所需的任何状态。你可以把地址空间看作一大块连续的内存。内存的每个 _字节_ 都有唯一的地址。

地址空间的大小取决于你的操作系统和 CPU 架构。在 32-bit 系统中，内存地址长度为 32 bits，这意味着地址空间有 $$2^{32}$$ 字节的内存。在 64-bit 系统中，内存地址长度为 64 bits。（合理性检查：64-bit 系统中的地址空间有多大？[^2]）在本课程中，除非另有说明，我们将使用 32-bit 系统。

我们可以将内存布局画成一个包含 $$2^{32}$$ 个元素的长数组，其中每个元素是一个字节。最左边的元素地址为 `0x00000000`，最右边的元素地址为 `0xFFFFFFFF`。[^3]

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/1d-address-space.png" alt="1-dimensional address space" width="60%">

然而，这种画法很难阅读，所以我们通常将内存画成字节网格。在网格中，左下角元素的地址为 `0x00000000`，右上角元素的地址为 `0xFFFFFFFF`。当你从左到右、从下到上移动时，地址递增。

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/2d-address-space.png" alt="2-dimensional address space" width="60%">

尽管我们可以将内存画成带有注释和标签的网格，但请记住，程序看到的只是一个巨大的原始字节数组。程序员和编译器负责操作这块原始字节，以创建变量、指针、数组和结构体等对象。

当程序运行时，地址空间被划分为四个区域。从最低（最小）地址到最高（最大）地址，它们分别是：

- _代码_ 区包含程序的可执行指令（即代码本身）。回想一下，汇编器和链接器输出可被解释为机器码的原始字节。这些字节存储在代码区中。
- _静态_ 区包含常量、静态变量和全局变量。
- _堆_ 存储动态分配的数据。当你在 C 中调用 `malloc` 时，内存会在堆上分配并交给你使用，直到你调用 `free`。堆从较低地址开始，并随着分配更多内存而“向上增长”到更高地址：较旧的变量将具有较低的地址。
- _栈_ 存储局部变量以及与函数调用相关的其他信息。栈从较高地址开始，并随着调用更多函数而“向下增长”：较旧的变量将具有较高的地址。注意，结构体的成员存储时，第一个成员位于最低地址。

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/memory-sections.png" alt="Memory sections" width="50%">

变量可以存储在堆或栈中。由于栈向下增长，每个新的局部变量在栈上的地址都会比之前的变量_更低_。

## 2.4. 小端字

x86 是一个_小端_系统。这意味着，当把一个字存储在内存中时，最低有效字节存储在最低地址处，最高有效字节存储在最高地址处。例如，这里我们将字 `0x44332211` 存储在内存中：

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/little-endian.png" alt="Little-endian word format" width="40%">

注意，最低有效字节 `0x11` 存储在最低地址处，最高有效字节 `0x44` 存储在最高地址处。

因为我们经常处理字，所以有时我们会在内存图中写整个字，而不是单个字节。每个字是 4 个字节，因此图中的每一行恰好有一个字。

在内存图中使用字，可以让我们在处理内存图时抽象掉小端序。请记住，字节实际上是以小端格式存储的。

与 _小端_ 字相反，_大端_ 字在内存中的存储方式是将最低有效字节写入最高地址。网络协议通常采用大端。

## 2.5. 寄存器

除了地址空间中的 $$2^{32}$$ 字节内存之外，还有 _寄存器_，它们直接在 CPU 上存储数据。每个寄存器可以存储一个字（4 字节）。与内存不同，寄存器没有地址。相反，我们使用名称来指代寄存器。有三个与这些笔记相关的特殊 x86 寄存器：

- _eip_ 是 _指令指针_，它存储当前正在执行的机器指令的地址。在 RISC-V 中，这个寄存器称为 PC（程序计数器）。
- _ebp_ 是 _基址指针_，它存储当前栈帧顶部的地址。在 RISC 系统中，这个寄存器称为 `FP`（帧指针）[^4]。
- _esp_ 是 _栈指针_，它存储当前栈帧底部的地址。在 RISC-V 中，这个寄存器称为 `SP`（栈指针）。

当前栈帧的顶部是与当前栈帧关联的最高地址，而栈帧的底部是与当前栈帧关联的最低地址。

如果你好奇，寄存器缩写中的 e 代表“extended”，表示我们使用的是 32 位系统（从最初的 16 位系统扩展而来）。

由于这三个寄存器中的值通常是地址，有时我们会说某个寄存器 _指向_ 内存中的某个位置。这意味着寄存器中存储的地址就是该内存位置的地址。例如，如果我们说 eip 指向 `0xDEADBEEF`，这意味着 eip 寄存器存储的值为 `0xDEADBEEF`，该值可以被解释为用于指代内存中某个位置的地址。

在本课程中，我们可能会遇到另外 6 个通用 x86 寄存器：_eax_、_ebx_、_ecx_、_edx_、_esi_ 和 _edi_。对于本课程，你不需要了解关于这些寄存器的任何其他内容。

合理性检查：C 内存的哪个区域（代码、静态、堆、栈）通常由 _eip_、_ebp_ 和 _esp_ 寄存器指向？[^5]

## 2.6. 栈：压栈与出栈

有时我们希望通过将值保存在栈上来记住它。将值存储到栈上分为两步。首先，我们必须通过递减 esp 在栈上分配额外空间。然后，我们将值存储到新分配的空间中。x86 的 `push` 指令会完成这两步，将一个值存储到栈上。

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/push.png" alt="Before and after of pushing an item onto the
stack" />

我们可能还希望从栈中移除值。x86 的 `pop` 指令会递增 esp，以移除栈上的下一个值。它还会取出刚刚弹出的值，并将该值复制到一个寄存器中。

注意，当我们从栈中弹出一个值时，该值并不会从内存中擦除。然而，我们会递增 esp，使得被弹出的值现在位于 esp 之下。esp 寄存器指向栈底，因此位于 esp 之下的被弹出值现在处于未定义内存中。

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/pop.png" alt="Before and after of popping an item off the
stack" />

## 2.7. x86 调用约定

指令由操作码和零个或多个操作数组成。x86 指令可以是变长的，长度从 1 到 16 字节不等。在指令 `addl $0x8, %ebx` 中，操作码是 `addl`，而 `$0x8` 和 `%ebx` 都是操作数。具体来说，源是 `$0x8`，目标是 `%ebx`，因此在伪代码中可以读作 `EBX = EBX + 0x8`。

本课程使用 AT&T x86 语法（因为 GDB 使用的就是这种语法）。这意味着目标寄存器放在最后。这与 RISC-V 汇编不同，在 RISC-V 汇编中目标寄存器放在最前面。

对寄存器的引用前面会加上百分号，因此如果我们想引用 `eax`，就会写成 `%eax`。立即数（即常量）前面会加上美元符号（即 $1、$0x4 等）。此外，内存引用使用括号：例如，`(%esp)` 指的是 ESP 中所含地址处的内存。也可以在该地址上加上或减去一个常量：例如，`12(%esp)` 解引用 ESP 中所含地址上方 12 字节处的内存。如果使用括号但没有立即数偏移量，则该偏移量可以视为隐含的 0。

假设我们的汇编指令是 `xorl 4(%esi), %eax`；这里，操作码是 `xorl`，源是 `4(%esi)`，目标是 `%eax`。因此，在伪代码中，这可以写成 `EAX = EAX ^ *(ESI + 4)`。由于这是一个内存引用，我们正在解引用 ESI 中存储的地址上方 4 字节处的值。

## 2.8. x86 函数调用

当调用函数时，栈会分配额外空间来存储局部变量以及与该函数相关的其他信息。回想一下，栈向下增长，因此这些额外空间将位于内存中较低的地址处。一旦函数返回，栈上的空间就会被释放，以供将来的函数调用使用。本节解释 x86 中函数调用的步骤。

在函数调用中，_调用者_ 调用 _被调用者_。程序执行从调用者开始，因函数调用而转移到被调用者，然后在函数调用完成后返回到调用者。

当我们在 x86 中调用函数时，需要更新我们已经讨论过的全部三个寄存器中的值：

- eip（指令指针）最初指向调用者的指令。需要将其改为指向被调用者的指令。
- ebp 和 esp 最初分别指向调用者栈帧的顶部和底部。两个寄存器都需要更新为指向被调用者的新栈帧的顶部和底部。

当函数返回时，我们希望恢复寄存器中的旧值，以便能够回到调用者继续执行。_当我们更新某个寄存器的值时，需要将其旧值保存在栈上，以便在函数返回后恢复旧值。_

调用和返回 x86 函数共有 11 个步骤。在此示例中，`main` 是调用者函数，`foo` 是被调用函数。换句话说，我们描述的是当 `main` 调用 `foo` 函数时发生的情况。

下面是函数 `foo` 被调用之前的栈。ebp 和 esp 指向调用者栈帧的顶部和底部。

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/stack0.png" alt="Initial stack diagram, with a stack frame for main at the top" width="50%">

**1. 将参数压入栈。** x86 通过将参数压入栈来传递参数。（这与 RISC-V 不同，RISC-V 通过将参数存入寄存器来传递参数。）当我们把参数压入栈时，esp 会递减。参数按相反顺序压入栈，因此第一个参数具有最低（最小）的地址，最后一个参数具有最高的地址。

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/stack1.png" alt="Next stack diagram, with argument 2 pushed below the stack frame for main and argument 1 pushed below argument 2" width="50%">

**2. 将旧的 eip（rip）压入栈。** 我们即将更改 eip 寄存器中的值，因此需要在其被新值覆盖之前，将其当前值保存在栈上。当我们将这个值压入栈时，它被称为 _old eip_ 或 _rip_（返回指令指针）。[^6]

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/stack2.png" alt="Next stack diagram, with the old eip pushed below argument 1" width="50%">

**3. 更新 eip。** 既然我们已经保存了 eip 的旧值，就可以安全地将 eip 改为指向被调用函数代码的起始位置。

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/stack3.png" alt="Next stack diagram, with the eip moved to the code for foo" width="50%">

**4. 将旧的 ebp（sfp）压入栈。** 我们即将更改 ebp 寄存器中的值，因此需要在其被新值覆盖之前，将其当前值保存到栈上。当我们将这个值压入栈时，它被称为 _旧 ebp_ 或 _sfp_（保存的帧指针）。由于我们向栈压入了一个新值，esp 已被递减。

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/stack4.png" alt="Next stack diagram, with the old ebp pushed below the old eip" width="50%">

**5. 下移 ebp。** 既然我们已经保存了 ebp 的旧值，就可以安全地将 ebp 改为指向新栈帧的顶部。新栈帧的顶部就是 esp 当前指向的位置，因为我们即将在 esp 下方为新栈帧分配新空间。

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/stack5.png" alt="Next stack diagram, with the ebp moved to the esp" width="50%">

**6. 下移 esp。** 现在我们可以通过递减 esp 来为新栈帧分配新空间。编译器会查看函数的复杂度，以确定 esp 应递减多少。例如，一个只有少量局部变量的函数不需要在栈上占用太多空间，因此 esp 只会递减几个字节。另一方面，如果一个函数声明了一个大数组作为局部变量，那么为了将数组放入栈中，esp 需要大幅递减。

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/stack6.png" alt="Next stack diagram, with the esp down by 8 bytes" width="50%">

**7. 执行函数。** 现在可以将局部变量和任何其他必要数据保存在新的栈帧中。此外，由于 ebp 始终指向栈帧顶部，我们可以将其作为参考点来查找栈上的其他变量。例如，参数将位于从 ebp 中存储的地址加 8 开始的位置。

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/stack7.png" alt="Next stack diagram, with the 8 bytes previously allocated now having been used for local variables" width="50%">

**8. 向上移动 esp。** 一旦函数准备返回，我们就递增 esp，使其指向栈帧顶部（ebp）。这实际上擦除了栈帧，因为栈帧现在位于 esp 下方。（esp 下方的栈上任何内容都是未定义的。）

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/stack8.png" alt="Next stack diagram, with the esp moved back up by 8 bytes" width="50%">

**9. 恢复旧的 ebp（sfp）**。栈上的下一个值是 sfp，即我们开始执行函数之前 ebp 的旧值。我们将 sfp 从栈中弹出，并将其存回 ebp 寄存器。这使 ebp 返回到函数被调用之前的旧值。

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/stack9.png" alt="Next stack diagram, with the old ebp popped off the stack and the ebp moved to its location" width="50%">

**10. 恢复旧的 eip（rip）**。栈上的下一个值是 rip，即我们开始执行函数之前 eip 的旧值。我们将 rip 从栈中弹出，并将其存回 eip 寄存器。这使 eip 返回到函数被调用之前的旧值。[^7]

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/stack10.png" alt="Next stack diagram, with the old eip popped off the stack and the eip moved to its location" width="50%">

**11. 从栈中移除参数。** 由于函数调用已经结束，我们不再需要存储这些参数。我们通过递增 esp 来移除它们（回想一下，栈上位于 esp 以下的内容是未定义的）。

<img src="https://textbook.cs161.org/assets/images/memory-safety/x86/stack11.png" alt="Next stack diagram, with the esp moved up by 8 bytes to now be above the arguments" width="50%">

你可能注意到，我们在函数调用期间保存了 eip 和 ebp 的旧值，但没有保存 esp 的旧值。这种函数调用设计的一个很好的结果是，当我们把值压入栈时，esp 会自动移动到栈底；当我们从栈中移除值时，esp 会自动回到原来的位置。因此，在函数调用期间不需要保存 esp 的旧值。

## 2.9. 汇编中的 x86 函数调用

考虑以下 C 代码：

```c
int main(void) {
    foo(1, 2);
}

void foo(int a, int b) {
    int bar[4];
}
```

编译器会将 `foo` 函数调用转换为以下汇编指令：

```shell
main:
    # Step 1. Push arguments on the stack in reverse order
    push $2
    push $1

    # Steps 2-3. Save old eip (rip) on the stack and change eip
    call foo

    # Execution changes to foo now. After returning from foo:

    # Step 11: Remove arguments from stack
    add $8, %esp

foo:
    # Step 4. Push old ebp (sfp) on the stack
    push %ebp

    # Step 5. Move ebp down to esp
    mov %esp, %ebp

    # Step 6. Move esp down
    sub $16, %esp

    # Step 7. Execute the function (omitted here)

    # Step 8. Move esp
    mov %ebp, %esp

    # Step 9. Restore old ebp (sfp)
    pop %ebp

    # Step 10. Restore old eip (rip)
    pop %eip
```

注意，步骤 1--3 发生在调用者函数（`main`）中。步骤 3 将 eip 改为指向被调用者函数（`foo`）。一旦 eip 被改变，程序执行现在位于 `foo` 中，步骤 4--10 在此发生。步骤 10 将 eip 改为指回调用者函数（`main`）。一旦 eip 被改回，程序执行现在位于 `main` 中，步骤 11 在此发生。

步骤 2--3 中的 `call` 指令将旧的 eip（rip）压入栈，然后将 eip 改为指向 `foo` 函数的指令。

在步骤 6 中，esp 向下移动 16 bytes。数字 16 由编译器根据被调用的函数决定。在此情况下，编译器决定需要 16 bytes 来容纳局部变量以及函数执行所需的任何其他数据。

本课程使用 AT&T x86 语法，这意味着在 `mov` 指令中，源是第一个参数，目标是第二个参数。例如，步骤 5 中的 `mov %esp, %ebp` 表示取出 esp 中的值并将其放入 ebp。[^8]

由于函数调用非常常见，汇编程序员有时使用简写来编写函数返回。步骤 8 和 9 中的两条指令有时缩写为 `leave` 指令，步骤 10 中的指令有时缩写为 `ret` 指令。这使得 x86 程序员只需在每个函数后写 "`leave ret`"。

步骤 4-6 有时称为 _函数序言_，因为它们必须出现在任何 C 函数汇编代码的开头。类似地，步骤 8-10 有时称为 _函数尾声_。

## 历年考题

这里我们整理了一份涵盖 x86 的历年考题列表。这些题目也确实需要理解内存安全漏洞，因此我们建议先理解那些题目，然后再回来看这些题目。

- [2023 年秋季期中考试第 3 题：Homecoming](https://assets.cs161.org/exams/fa23/fa23mt.pdf#page=4)

[^1]：答案：使用表格查找每个 4 位序列，我们得到 `0xC161`。
[^2]：答案：$$2^{64}$$ 字节。
[^3]：现实中，你的程序可能并没有所有这些内存，但操作系统会给程序一种它能够访问所有这些内存的假象。请参考 CS 61C 中的虚拟内存单元，或选修 CS 162 以了解更多。
[^4]：RISC 系统通常省略这个寄存器，因为在 RISC 栈设计中它并不是必需的。例如，在 RISC-V 中，`FP` 有时会被重命名为 `s0`，并用作通用寄存器
[^5]：答案：eip 指向代码段，指令存储在那里。ebp 和 esp 指向栈段。
[^6]：现实中，我们压入栈的值是 eip 中的当前值加上 1 条指令后的值。这是因为函数返回后，我们希望执行 eip 当前所指向指令之后的那条指令。
[^7]：现实中，eip 现在指向它原先所指向指令之后的那条指令。这让我们能够在当初离开去调用该函数的位置之后，继续执行调用者函数。
[^8]：请注意，如果你在网上搜索 x86 资料，可能会遇到 Intel 语法，其中源操作数和目标操作数是相反的。百分号 `%` 通常意味着你正在阅读 AT&T 语法。
