> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 过程调用

### 学习成果

* 记住过程调用的六个基本步骤。
* 区分调用者与被调用者。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 09.3 - RISC-V Decisions II: RISC-V Function Calls》<https://www.youtube.com/embed/XZAHwb7Smj0>

>
> 直到 9:10
>

作为 RISC-V 讨论的收尾，我们来讨论 RISC-V 如何实现**过程调用**[^procedures]。

[^procedures]: 术语说明：RISC-V 手册称为**过程**调用和返回，而 C 称为**函数**调用和返回。更多信息，请参见[这个 Wikipedia 页面](https://en.wikipedia.org/wiki/Function_(computer_programming))和[这个 C wikibooks 页面](https://en.wikibooks.org/wiki/C_Programming/Procedures_and_functions)。

本节我们先概述过程调用的基本步骤。然后我们再详细回顾几个主题：

| 主题 | 前几章 | 本章 |
| :-- | :--: | :--: |
| 无条件跳转 | [在分支中的使用](/courses/cs61c/learn/lec11#学习成果) | [通用跳转指令](#跳转指令) |
| 栈帧 | [栈数组](/courses/cs61c/learn/lec10#学习目标) | [压入/弹出栈帧](#risc-v-栈帧) | 
| 寄存器约定 | [寄存器名称](/courses/cs61c/learn/lec09#寄存器名称和编号), <br/>[寄存器约定](/courses/cs61c/learn/lec10#寄存器约定与寄存器名称) | [调用约定](#学习目标) |

最后，我们看一些 RISC-V 中递归过程的示例。

### C 中的函数调用

我们首先建立直觉：在 C 的函数调用过程中，**状态**是如何变化的。
考虑这段略显滑稽的 C 代码。编译器或程序员必须跟踪哪些信息，才能执行 `main` 中的两次 `mult` 调用？

```c
int main() {
  int j = ...;
  int k = ...;

  int i = mult(j, k); // first call to mult
  int m = mult(i, i); // second call to mult
}

/* very silly mult function with parameters,
   local variables, and return value */
int mult(int mcand, int mlier) {
  int product = 0;
  while (mlier > 0) {
    product = product + mcand;
    mlier = mlier - 1;
  }
  return product;
}
```

一些说明：

* 参数：`j` 和 `k` 需要作为实参复制给 `mult`
* `mult` 可以访问自己的局部变量（例如 `product`）
* `mult` 应该能够执行指令
* `mult` 指令位于某处，而 `main` 指令位于另一处
* 在 `mult` 返回到 `main` 后，`main` 的局部变量（例如 `j` 和 `k`）仍应留在那里，未受影响

#### 看家类比

回想一下，在我们的计算机布局中，**只有一台计算机**，它有一组固定的寄存器。因此，过程调用涉及对计算和存储空间的“共享”。当我们进行过程调用时，需要跟踪程序的**数据**（例如，哪些局部变量属于谁）、过程的**控制**（例如，哪个过程正在执行、哪个在等待）以及**参数传递**。

过程调用有点像帮人看家。想象一下，你有父母[^out-of-state]请求（“调用”）你帮他们看一晚上房子。

[^out-of-state]: 或者其实可以是任何人。想象这个类比适用于任何一群叫你去为他们做某事的人，而你必须使用他们的财产来完成任务。假设有合理的报酬。:-)

1. **准备。** 在你到达之前，你的父母会准备一些他们知道你会需要的必需品；他们把这些东西放在桌子上。
1. **转移控制。** 你的父母把钥匙藏起来。他们把你叫过来然后离开；他们还告诉你他们把钥匙藏在哪里（在盆栽下面。）
1. **序言。** 你做的第一件事（在打开门锁之后）是为自己的东西腾出空间。你的父母在桌子上留下了一些不是给你的东西；你把这些东西放进壁橱。你知道你还要用一些东西，而它们并不能全都放在桌子上，所以你在走廊壁橱里再腾出一些空间。
1. **执行所需任务。** 你照看宠物狗（或猫）。留宿。吃晚饭。做作业。看电视。上网。
1. **尾声。** 为了清理，你把父母的东西从壁橱里放回桌子上。你把房子恢复到原来的状态（包括壁橱）。你给他们留了一份不错的礼物，也放在桌子上。
1. **尾声：将控制返回到起点。** 你把钥匙放回约定的位置（盆栽下面）。你离开后，打电话告诉你的父母可以回来了。

在这个类比中，你父母的家就是计算机。寄存器是桌子。壁橱/垃圾桶/房屋储物空间是内存。你父母为你准备的必需品是参数。你留下的不错礼物是返回值。你的父母是**调用者**过程，而你是**被调用者**过程。

#### 基本步骤

> **提示**：过程调用通常涉及两方：
>
> * **CalleR**：发起调用的过程
> * **CalleE**：被调用的过程
>

> **注**：过程调用的六个基本步骤
>
> 1. [Caller] **设置参数**。将参数放入寄存器。
> 1. [Caller] **将控制转移到过程**。使用 `jal`（jump-and-link）指令：`jal ra fnLabel`
> 1. [Callee] **序言**。获取（局部）存储资源：栈空间（例如，将栈帧压入栈）、保存寄存器值等。
> 1. [Callee] **执行所需任务**。
> 1. [Callee] **尾声**。将返回值放到调用者可以访问的位置，恢复寄存器值，并释放栈上的局部存储（例如，将栈帧从栈中弹出）。
> 1. [Callee] **尾声：将控制返回到起点**。使用 `jr` 指令：`jr ra`
>

我们将在[后续章节](#重新审视基本步骤)中重新讨论这六个基本步骤。

## 跳转与栈帧

### 学习成果

* 识别无条件跳转指令和伪指令的使用场景——特别是，知道如何跳转到过程以及从过程返回。
* 比较 RISC-V 栈帧与 C 栈帧。
* 编写分配和释放栈帧的 RISC-V 指令。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 10.3 - RISC-V Procedures: Memory Allocation》<https://www.youtube.com/embed/XPlSOQKV8mM>

>

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 09.3 - RISC-V Decisions II: RISC-V Function Calls》<https://www.youtube.com/embed/XZAHwb7Smj0>

>
> 9:10 起
>

### 跳转指令

在过程之间转移控制权，简单来说就是无条件跳转到不同的程序指令。值得注意的是，如果一个过程（**调用者**）调用另一个过程（**被调用者**），那么被调用者必须知道如何**返回**调用者。

回顾一下，无条件跳转是指令，执行时会将 PC 设置为另一条指令。因此，我们需要能够记录指令**返回地址**的跳转指令。

> **注**：一个重要指令对
>
> 使用名为 `ra` 的寄存器（实际上是寄存器编号 `x1`）配合以下指令：
>
> * **将控制权转移到过程。** 使用 `jal ra fnLabel` 同时将返回地址保存到寄存器 `ra`，并跳转到 `fnLabel` 的地址，从而将控制权转移给被调用者。
> * **将控制权返回到起始点。** 使用 `jr ra` 跳转到保存在寄存器 `ra` 中的返回地址。
>

在上文中，“保存返回地址”是指将**下一条指令**的地址 `PC + 4` 保存到指定寄存器 `ra` 中。“跳转到一个地址”是指更新 `PC`，使得在下一个周期，计算机执行另一条不同的、非顺序的指令。

下面我们将更详细地讨论这一点。

#### 跳转伪指令与真实指令

无条件跳转理解起来并不特别困难（我们希望如此）。然而，需要注意的是，尽管它们有许多用例，但 tab-rv-jumps 中展示的**真正**的无条件跳转指令只有两条：`jal` 和 `jalr`。其余（`jr`、`ret`、`j,`，另一个 `jal`）都是**伪指令**。

| 指令或伪指令 | 名称 | 描述 | 若为伪指令，则展开为 |
| --- | --- | --- | --- |
| `jal rd label` | Jump And Link | `R[rd] = PC + 4;`<br/>`PC = PC + offset` |  - |
| `jalr rd rs1 imm` | Jump And Link Register | `R[rd] = PC + 4;`<br/>`PC = R[rs1] + imm` | - |
| `j label` | Jump | `PC = PC + offset` | `jal x0 label` |
| `jal label` | Jump And Link (Pseudo) | `R[ra] = PC + 4`<br/>`PC = PC + offset` | `jal ra label` |
| `jr rs1` | Jump Register | `PC = R[rs1]` | `jalr x0 rs1 0` |
| `ret` | RETurn (`jr ra`) | `PC = R[ra]` | `jalr x0 ra 0` |

上面有两条真正的指令。

**J**ump **a**nd **L**ink（`jal rd label`）。将**下一条指令**的地址 `PC + 4` 写入寄存器 `rd`。然后通过将 `PC` 设置为标号为 `label` 的指令的地址，执行一次到 `label` 的无条件跳转。**链接**意味着我们形成一条可用于返回调用者的链接。（在这方面，`jal` 实际上应该称为“Link and Jump”）。

* 伪指令 `j label` 用于实现条件语句和循环，如[前面的章节](/courses/cs61c/learn/lec11#学习成果)所述。`jal x0 label` 实际上丢弃了链接/返回地址，因为寄存器 `x0` 硬连线为零。
* 伪指令 `jal label` 展开为 `jal ra label`，其中寄存器名 `ra` 是**返回地址**或寄存器编号 `x1`。我们将在下面讨论这一推理。

**J**ump **a**nd **L**ink **R**egister（`jalr rd rs1 imm`）。将“返回地址”（`PC + 4`）链接到寄存器 `rd`。然后通过将 `PC` 设置为 `R[rs1] + imm` 来执行无条件跳转。

* 伪指令 `jr rs1` 就是指令 `jalr x0 rs1 0`，这意味着我们丢弃链接并直接跳转到寄存器 `rs1` 中的地址。
* 伪指令 `ret` 就是指令 `jalr x0 ra 0`，等价于 `jr ra`。丢弃链接并直接跳转到命名寄存器 `ra` 中的返回地址。

> **提示**：快速检查
>
> 为什么同时需要 `jal` 和 `jalr`？
>

> **注**：显示解释
>
> `jal` 通过**标号**指定跳转目标。`jal` 支持过程调用，因为按理说，你应该知道正在调用的过程的名称。
>
> `jalr` 通过**寄存器**指定跳转目标。`jalr` 支持过程返回，因为你不一定知道调用你的过程的名称（也不应期望你是在该过程开头被调用的）；相反，你只需要知道要返回的地址。我们将在后面的章节中看到 `jalr` 如何支持使用*绝对寻址*的跳转。

### `leaf` 函数示例

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 10.1 讲 - RISC-V 过程：函数调用示例》<https://www.youtube.com/embed/THhKfRlQTyU>

### RISC-V 栈帧

在[上一节](/courses/cs61c/learn/lec10#学习目标)中，我们已经看到了如何将数组存入栈以及从栈中加载数组。**栈指针**保存栈顶的地址。在本节中，我们讨论在**函数调用**之间如何分配和释放栈帧。

当我们讨论[C 栈](/courses/cs61c/learn/lec05#学习成果)时，我们看到一个[动画](/courses/cs61c/learn/lec05#栈的工作原理)，它在函数调用之间压入和弹出栈帧。重要的是：

> 栈向下增长。栈指针（`sp`）指向栈顶，即当前栈帧的地址。

RISC-V 栈帧（大多数情况下）像 C 栈帧一样工作。根据[RV32I 寄存器约定](/courses/cs61c/learn/lec10#寄存器约定与寄存器名称)，栈指针存储在 **`sp` 寄存器**中，其寄存器编号为 `x2`。

RISC-V 过程可以通过操作 sp 来选择使用栈帧：

* 当被调用者获得控制权时，在**序言**中，通过**递减** `sp` 来分配/压入栈帧（同样，栈向下增长）。

* 当被调用者在**尾声**中收尾时，通过**递增** `sp` 来释放/弹出栈帧。

fig-rv-stack-anim 中的幻灯片通过栈指针演示了栈上的分配和释放动画。

> 🎥 官方讲座视频（YouTube）：《使用栈指针逐步演示内存栈上分配和释放的动画，如本节所述。访问[原始 Google Slides](https://docs.google.com/presentation/d/1Ns11j8poIPDE7Bwg-qg5Dk6pokKuU-LdP_c8SwWpFTU/edit?usp=sharing)》<https://docs.google.com/presentation/d/e/2PACX-1vRmZPYooswNdpDJwrvmnf4LB5h0emERgb162lLWy88ytNPuWI-qcS0X_HiNt5XQgIPvtQ4Ed-6nW2I2/pubembed?start=false&loop=false>

*RISC-V 中栈内存管理的扩展动画。*

> **注**：fig-rv-stack-anim 的说明
>
> 1. `main` 通过将 `sp` 递减 `12`，为其栈帧分配 12B 空间。这发生在 `main` 的第一行，意味着栈帧分配是 `main` 的序言的一部分。从 `main` 的角度看，栈指针 `sp` 保存 `0xFFFFFFD4`，即 `main` 的栈帧底部。在某个时刻，`main` 调用 `fooA`。
> 1. 在 `fooA` 的序言中，`fooA` 通过将 `sp` 递减 `8` 来分配 8B 栈空间。从 `fooA` 的角度看，栈指针 `sp` 保存 `0xFFFFFFCC`，即 `foo` 的栈帧底部。
> 1. 在 `fooA` 的尾声中，它通过将 `sp` 递增 `8` 来释放同样的 8B 空间。在使用 `jr ra` 返回之前，`fooA`（作为被调用者）已将 `main` 的栈指针恢复为 `0xFFFFFFD4`。
> 1. 当 `main` 重新获得“控制权”时，它看到正确的栈指针 `0xFFFFFFD4`。
>
> 在函数调用过程中，调用者 `main` 的栈指针保持不变。我们在[另一节](#寄存器调用约定) 中讨论这种寄存器调用约定。

> **注意**：并非所有 RISC-V 过程都需要栈空间！
>
> 有些过程的本地存储占用很小；也许它们对应的 C 代码只使用几个 32 位变量。在翻译这些过程时，我们可以避免昂贵的加载/存储内存操作，并使用[寄存器约定](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-calling-convention) 将逻辑限制在易失/临时寄存器中。

与 C 中一样，压入和弹出栈帧只是对应于递减和递增栈指针。因此，先前被调用者的数据可能仍留在被标记为“空闲”的内存中，供下一个被调用者随意覆盖。有关潜在安全问题，请参阅 [C 栈讨论](/courses/cs61c/learn/lec05#学习成果)。

## 调用约定

<!-- do not reference this one generally; reference sec-rv-calling-convention-->

### 学习目标

* 解释寄存器调用约定为何有助于在 RISC-V 中实现过程调用。
* 判断在过程调用的六个基本步骤中，每一步由调用者还是被调用者负责。
* 使用 RISC-V 绿卡判断寄存器是调用者保存、被调用者保存，还是两者都不是。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 10.2 - RISC-V Procedures: Register Conventions》<https://www.youtube.com/embed/TLskZ9Ic-T8>

>

我们之前已经讨论过[寄存器名称](/courses/cs61c/learn/lec09#寄存器名称和编号)和[寄存器约定](/courses/cs61c/learn/lec10#寄存器约定与寄存器名称)：

> 寄存器名称定义了**约定**——也就是说，规定了汇编指令应如何为特定的常见功能使用特定寄存器。这些限制有助于就如何转换程序的各个独立组成部分建立“一致意见”，从而使汇编指令能够相互衔接。

考虑 RISC-V 绿卡上的[寄存器约定表](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-calling-convention)。到目前为止，我们只讨论了几条寄存器约定——即栈指针 `sp` 和返回地址 `ra`。

本课程中我们将讨论的其余寄存器约定[^gp-tp]涉及如何在**过程调用**之间使用寄存器。

[^gp-tp]: 超出范围：`gp`（全局指针，用于存储指向堆的引用）和 `tp`（线程指针，用于为线程存储独立的栈）。请将这些寄存器视为“禁区”——使用它们会违反寄存器约定！

### 动机

> **注意**：避免覆盖
>
> 因为所有指令都使用相同的 RISC-V 寄存器约定，在嵌套过程调用中，寄存器的值可能会被**覆盖**——这意味着这些值可能会被改写。

在下面的 C 代码中，`main` 调用 `sum_square`，而 `sum_square` 又对 `mult` 进行了两次调用。

```c

int main() {
  int z = sum_square(3, 4);
  ...
}

int mult(int x, int y) {
  return x * y;
}

int sum_square(int x, int y) {
  return mult(x, x) + mult(y, y);
}
```

正如我们在[上一节](#学习成果)中讨论的那样，`jal ra Label` 和 `jr ra` 是一对常见指令，它们将返回地址保存到寄存器 `ra` 中。寄存器命名约定意味着，在这两条指令中，`ra` 都指同一个寄存器编号 `x1`。然而，`sum_square` 必然希望跳回某个 `ra`，但这个返回地址会被对 `mult` 的两次调用覆盖。因此，我们需要在调用 `mult` 之前把 `sum_square` 的返回地址保存到某个地方——让我们使用栈吧！

> **提示**：快速检查
>
> 假设我们没有使用栈来存储寄存器的值。根据 RISC-V 绿卡中的[寄存器约定](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-calling-convention)，我们知道：
>
> * 寄存器 `ra` 是寄存器 `x1`，其中保存着被调用者返回调用者时应使用的返回地址。
> * 寄存器 `a0` 是寄存器 `x10`，并且是被调用者的第零个参数。
> * 寄存器 `a0` **也**是当被调用者返回调用者时保存返回值的寄存器。
>
> 如果我们_没有_向栈中存储任何内容，那么当我们尝试使用下面的阶乘声明调用 `factorial(2)` 时，可能会出什么问题？
>

```c
// assume non-negative numbers
int factorial(int n) {
  if (n == 1) return 1;
  int a = n*factorial(n-1);
  return a;
}
```

>

> **注**：显示解释
>
> 使用前面章节讨论过的[过程调用的基本步骤](#基本步骤)，我们说明从 **调用者** `factorial(2)` 的角度会发生什么。
>
> 1. `factorial(2)` 通过将参数 `1` 放入寄存器 `a0` 来为 **被调用者** `factorial(1)` 做准备。
> 1. 通过执行一条 `jal ra factorial` 指令，将控制权转移给被调用者 `factorial(1)`。
> 1. （省略；`factorial(1)` 的任务）
> 1. （省略；`factorial(1)` 的任务）
> 1. （省略；`factorial(1)` 的任务）
> 1. （省略；`factorial(1)` 的任务）
>
> 此时，`factorial(2)` 已重新获得控制权，并期望 `a0` 已拥有来自 `factorial(1)` 的返回值。
>
> 接下来，`factorial(2)` 想将这个返回值与其自己的参数 `2` 相乘。不幸的是，此时寄存器 `a0` 已被覆盖！

### 寄存器调用约定

考虑[函数调用的基本步骤](#基本步骤)。作为第 2 步（调用者将控制权和执行权转移给被调用者）的一部分，调用者可能如何“保存”其当前寄存器？

> **注意**：稻草人方案
>
> 我们 _可以_ 在过程调用之间将调用者的 31 个寄存器 `x1` 到 `x31` 压入栈并从栈中弹出。虽然简单，但这种方法代价高昂：考虑到寄存器约定，我们很少使用全部 31 个寄存器，因此可能会用昂贵的内存操作复制多余数据。

相反，RISC-V 定义了**调用约定**：

> 一组普遍接受的规则，规定过程调用后哪些寄存器将保持不变，以及哪些寄存器可能被改变。

换句话说，为了尽量减少过程调用之间昂贵的加载和存储，RISC-V 调用约定将寄存器分为两类：

* 易失的临时寄存器，在过程调用期间**不会**保留。
* 保存寄存器，在过程调用期间**会**保留。

> **提示**：调用约定并不意味着任何寄存器都是禁区！
>
> 一个过程既可以作为调用者 _也_ 可以作为被调用者！当一个过程处于控制中时，它可以访问所有寄存器。调用约定*隐含*的是一种双向契约：
>
> 1. **调用者预期**：当被调用者执行完毕返回时，调用者应预期易失寄存器可能已改变，但保存寄存器保持不变。
> 1. **被调用者预期**：被调用者可以改变保存寄存器中的值，但必须在返回前恢复原始值。被调用者可以改变临时寄存器中的值而无需恢复这些值。

有多种方式可以说明这一约定。[ASM Manual](https://github.com/riscv-non-isa/riscv-asm-manual/blob/main/src/asm-manual.adoc#general-registers) 将该约定说明为寄存器在过程调用期间是否保留（“是”或“否”）。tab-calling-convention-copy 中的约定说明了谁必须**保存**寄存器值（“调用者”或“被调用者”）。

* **调用者保存的易失寄存器**。调用者负责在调用被调用者之前为自身保存这些寄存器值。被调用者返回后，调用者随后可以在需要时恢复这些值。
* **被调用者保存的保存寄存器**。被调用者负责保存和恢复这些寄存器值。这两个步骤通常分别在[序言和尾声](#基本步骤)中执行。

| 寄存器 | 名称 | 描述 | 保存者 |
| :--- | :--- | :--- | :---: |
| `x0` | `zero` | 常量 0 | - |
| `x1` | `ra` | 返回地址 | 调用者 |
| `x2` | `sp` | 栈指针 | 被调用者 |
| `x3` | `gp` | 全局指针[^gp-tp] | - |
| `x4` | `tp` | 线程指针[^gp-tp] | - |
| `x5-7` | `t0-2` | 临时寄存器 | 调用者 |
| `x8` | `s0` / `fp` | 保存寄存器 0 / 帧指针 | 被调用者 |
| `x9` | `s1` | 保存寄存器 | 被调用者 |
| `x10-11` | `a0-1` | 过程参数 / 返回值 | 调用者 |
| `x12-17` | `a2-7` | 过程参数 | 调用者 |
| `x18-x27` | `s2-11` | 保存寄存器 | 被调用者 |
| `x28-31` | `t3-6` | 临时寄存器 | 调用者 |

> **注**：保存和恢复寄存器
>
> 调用者可以使用保存寄存器来保存/恢复寄存器值；同时，被调用者可以使用临时寄存器来保存/恢复调用者的寄存器。
>
> 调用者和被调用者也都可以使用栈来保存/恢复寄存器值：
>
> * **保存寄存器**。首先通过递减 `sp` 在栈帧上分配空间，然后将寄存器值存储到栈内存。
> * **恢复寄存器**。从栈内存将值加载到寄存器中，然后（通过递增 `sp`）释放栈帧上的空间。
>
> 通常，寄存器的保存和恢复被视为栈帧的一部分。许多设计者发现，在序言和尾声中分别恰好递减和递增一次栈指针很有用——这对应于压入和弹出栈帧。
>

### 重新审视基本步骤

鉴于调用约定，我们更详细地重新审视来自[上一节](#学习成果)的[过程调用的六个基本步骤](#基本步骤)：

> **注**：过程调用的六个基本步骤（重访）
>
> | 步骤 | 谁 | 原始描述 | 重新审视后的描述 |
> | :---: | :--- | :--- | :--- |
> | 1 | 调用者 | **设置参数**。将参数放入寄存器。 | **为被调用者做准备**。如有需要，保存调用者保存寄存器，可以复制到 `s0-s11` 或栈中。将参数放入 `a0`、…、`a7`、栈等。 |
> | 2 | 调用者 | **将控制权转移到过程**。使用 `jal`（跳转并链接）指令：`jal ra fnLabel` | - |
> | 3 | 被调用者 | **序言**。获取（局部）存储资源：栈空间（例如，在栈上压入一个栈帧），保存寄存器值等。 | **序言。** 通过递减 `sp` 压入新的栈帧。如果被调用者需要使用 `s0-s11` 等寄存器，则保存它们。如果被调用者将调用子程序，则保存 `ra`。为局部非寄存器变量（如栈数组）分配足够空间。 |
> | 4 | 被调用者 | **执行所需任务。** | - |
> | 5 | 被调用者 | **尾声**。将返回值放到调用者可以访问的位置，恢复寄存器值，并释放栈上的局部存储（例如，从栈中弹出栈帧）。 | 将返回值放入 `a0`（如有必要放入 `a1`）。如果被调用者调用了子程序，则恢复 `ra`。通过递增 `sp` 弹出当前栈帧。 |
> | 6 | 被调用者 | **尾声：将控制权返回起始点**。使用 `jr` 指令：`jr ra` | **尾声：将控制权返回调用者。** 使用 `jr` 指令：`jr ra` |
>

## 递归过程调用

### 学习成果

* 识别过程的序言和尾声。
* 以递归过程为例，练习过程调用。
* 识别无条件跳转指令和伪指令的使用场景——特别是，知道如何跳转到过程以及从过程返回。

我们建议打开 [寄存器约定部分](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-calling-convention) 的 [RISC-V Green Card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card)。我们还建议参考过程调用的 [基本步骤](#基本步骤)（[重访版本](#重新审视基本步骤)）。

> 此处官方笔记嵌入了另一节的内容（#sec-rv-procedure-call-steps-revisited），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/rv-procs/>

### 递归示例：`factorial`

考虑下面 `factorial` 的汇编实现。为简单起见，我们省略了一些行；完整代码见本节末尾。

```bash
main:
  li a0 3
  jal ra factorial
  …
factorial:
  addi sp sp -8
  sw ra 0(sp)
  sw s0 4(sp)
  mv s0 a0
  li t0 1
  bne s0 t0 recurse
  li a0 1
  j epilogue
recurse:
  addi a0 s0 -1
  jal ra factorial
  mul a0 s0 a0
epilogue:
  lw ra 0(sp)
  lw s0 4(sp)
  addi sp sp 8
  jr ra
```

> **提示**：快速检查
> 哪些行对应于 `factorial` 过程的序言和尾声？

> **注**：显示答案
>
> 从 **尾声** 开始，它被标记（第 18 行的标签 `epilogue` 与第 19 行的 `lw` 指令相关联）。第 19、20 和 21 行的指令将值重新加载到保存寄存器 `s0` 和返回地址 `ra` 中，然后递增栈指针 `sp`。最后，第 22 行的 `jr ra` 返回到调用者函数。
>
> 如果尾声是“拆除”，那么 **序言** 就是“建立”。我们可以看到，第 6、7 和 8 行的指令递减栈指针 `sp`，并将 **被调用者保存** 寄存器 `s0` 和 `ra` 存储到栈上，这些寄存器在该过程本身中被使用。

#### 讨论问题

[将鼠标悬停在此处](#递归示例factorial)以查看 RISC-V 汇编。

> **注**：展开以查看等效的 C 代码

```c
// assume positive numbers
int factorial(int n) {
  if (n == 1) return 1;
  int a = n * factorial(n-1);
  return a;
}
```

> **提示**：序言
>
> 1. 栈帧有多大？
> 1. 哪些寄存器会被保存到栈上？

> **注**：显示答案
>
> 1. 8B
> 1. 我们自己的 `ra`，因为我们（可能）会进行递归函数调用。我们调用者的 `s0`

> **提示**：递归调用
> [Line 16](#递归示例factorial)：作为调用者，为什么我们在进行递归调用之前保存 `s0`？

> **注**：显示答案
>
> 递归阶乘（对于正数）计算 $\text{factorial}(n) = n! = n \cdot (n - 1)!$，对于 $n > 1$。$\text{factorial}(1) = 1! = 1.$
>
> [调用约定](#寄存器调用约定) 意味着像 `s0` 这样的保存寄存器在递归调用期间会被保留，因此将参数 `a0`（$n$）复制到保存寄存器 `s0`，以便在递归调用 $(n-1)!$ 完成后我们仍能使用这个值。
>

> **提示**：临时寄存器
> [Lines 10-11](#递归示例factorial)：为什么我们使用临时寄存器 `t0`？

> **注**：显示答案
>
> 分支指令 `bne` 比较两个寄存器。这条指令检查我们的基本情况，该情况（根据第 10 行）是 `1`。因此，我们将立即数 `1` 加载到寄存器 `t0` 中。[^a0-s0] [^base-case-zero]
>
> [^a0-s0]: 给定 `mv s0 a0` 指令，我们本可以等价地将分支指令 `bne s0 t0 recurse` 替换为 `bne a0 t0 recurse`。代码很可能使用前者来区分寄存器 `a0` 的寄存器命名约定，该寄存器既是第一个函数参数，也是返回值。寄存器 `s0` 在 $\text{factorial}(n)$ 中被指定为 $n$ 的值，而寄存器 `a0` 很快将成为返回值（根据第 12 行）。
> [^base-case-zero]: 阶乘在所有非负数上都有[数学定义](https://en.wikipedia.org/wiki/Factorial)，包括 $0!= 1$。课堂代码出于教学目的选择忽略零的情况，以向你展示具有两个非零寄存器值的 `bne`。

> **提示**：尾声
> [Lines 18-22](#递归示例factorial) 我们先恢复寄存器还是先弹出栈帧？

> **注**：显示答案
>
> 首先恢复寄存器，其值存储在栈上。然后，就在返回调用者之前，弹出栈帧。

> **提示**：[Line 13](#递归示例factorial)
> 为什么是 `j epilogue`？为什么不是 `jr ra`？

> **注**：显示答案
>
> 返回时，**被调用者**始终负责维护调用约定：恢复保存的寄存器并释放栈帧（例如恢复 `sp`）。虽然第 12 行和第 13 行表明被调用者已到达基本情况，但基本情况也必须在返回调用者之前完成收尾（epilogue）。
>

#### 运行演示

以下代码仅供参考。

> **注**：展开查看 `recursive.s`
>

```bash
#### Recursive factorial
.globl factorial

.text
main:
    li a0 4
    jal ra, factorial

    addi a1, a0, 0
    addi a0, x0, 1
    ecall # Print Result

    addi a1, x0, '\n'
    addi a0, x0, 11
    ecall # Print newline

    addi a0, x0, 10
    ecall # Exit

# factorial takes one argument:
# a0 contains the number which we want to compute the factorial of
# The return value should be stored in a0

factorial:
    # Prologue
    addi sp sp -8
    sw ra 0(sp)
    sw s0 4(sp)
    
    # Body
    mv s0 a0
    li t0 1
    
    bne s0 t0 recurse
    
    # Base Case
    li a0 1
    j epilogue
    
recurse:
    addi a0 s0 -1
    jal ra factorial
    mul a0 s0 a0

epilogue:
    lw ra 0(sp)
    lw s0 4(sp)
    addi sp sp 8
    jr ra
```

>

> **注**：展开查看建议的 Venus 模拟器设置
>
> * 在 `main` 中：
>   * `jal ra, factorial`（例如 `factorial(4)` 函数调用）
>   * 更新 `li a0 3` 以模拟 `factorial(3)`
> * 在 `factorial` 中设置断点：
>   * 过程开始处，即 `factorial` 标签
>   * 基本情况
>   * 递归调用
>
> 检查寄存器值 `a0` 和 `s0`；建议切换到 `Decimal` 的寄存器值视图

### 另一个递归示例

快来看看！

```c
int foo(int i) {
  if (i == 0) return 0;
  int a = i + foo(i-1);
  return a;
}
int j = foo(3);
int k = foo(100);
int m = j+k;
```

```bash
  j main
foo:          # int foo(int i)
  addi sp sp -8 # Prologue
  sw ra 0(sp)   # Prologue
  sw s0 4(sp)   # Prologue
  mv s0 a0      # Move i
  bne s0 x0 Next # if i != 0, skip this
  li a0 0       # int a = 0;
  j Epilogue    # Go to Epilogue
              # (to restore stack)
Next: 
  addi a0 s0 -1 # int j = i - 1;
  jal ra foo    # j = foo(j);
  add a0 s0 a0  # int a = i + j;
Epilogue: 
  lw ra 0(sp)   # Epilogue
  lw s0 4(sp)   # Epilogue
  addi sp sp 8  # Epilogue
  jr ra         # return a;
main:
  li a0 3       # int j = foo(3);
  jal ra foo    # call foo
  mv s0 a0      # mv rd rs1 sets rd = rs1
  li a0 100     # int k = foo(100);
  jal ra foo    # call foo
  mv s1 a0      # Saves return value in s1
  add a0 s0 s1  # int m = j+k;
```

## 总结

### 总结$\dots$

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 10.4 - RISC-V Procedures: Summary》<https://www.youtube.com/embed/E2QbJ3pOnts>

>

<table border="1" style="border-collapse: collapse; width: 100%;">
  <thead>
    <tr>
      <th style="padding: 10px; text-align: left;">类别</th>
      <th style="padding: 10px; text-align: left;">指令</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="padding: 10px; vertical-align: middle;">算术</td>
      <td style="padding: 10px;">
        <ul style="margin: 0;">
          <li><code>add</code></li>
          <li><code>sub</code></li>
          <li><code>and</code></li>
          <li><code>or</code></li>
          <li><code>xor</code></li>
          <li><code>sll</code></li>
          <li><code>srl</code></li>
          <li><code>sra</code></li>
        </ul>
      </td>
    </tr>
    <tr>
      <td style="padding: 10px; vertical-align: middle;">立即数</td>
      <td style="padding: 10px;">
        <ul style="margin: 0;">
          <li><code>addi</code></li>
          <li><code>andi</code></li>
          <li><code>ori</code></li>
          <li><code>xori</code></li>
          <li><code>slli</code></li>
          <li><code>srli</code></li>
          <li><code>srai</code></li>
          <li><code>li</code>（伪指令）</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td style="padding: 10px; vertical-align: middle;">加载/存储</td>
      <td style="padding: 10px;">
        <ul style="margin: 0;">
          <li><code>lw</code></li>
          <li><code>lb</code></li>
          <li><code>lbu</code></li>
          <li><code>sw</code></li>
          <li><code>sb</code></li>
        </ul>
      </td>
    </tr>
    <tr>
      <td style="padding: 10px; vertical-align: middle;">分支/跳转</td>
      <td style="padding: 10px;">
        <ul style="margin: 0;">
          <li><code>beq</code></li>
          <li><code>bne</code></li>
          <li><code>bge</code></li>
          <li><code>blt</code></li>
          <li><code>bgeu</code></li>
          <li><code>bltu</code></li>
          <li><code>j</code>（伪指令）</li>
          <li><code>jalr</code></li>
          <li><code>jal</code></li>
          <li><code>jr</code>（伪指令）</li>
        </ul>
      </td>
    </tr>
  </tbody>
</table>

#### 调用约定

让我们回顾一下，在 RISC-V 中我们为每种寄存器赋予了什么特殊含义。

| **寄存器** | **约定** | **保存方** |
|---|----|-----|
| `x0` | 存储 **零** | 不适用 |
| `sp` | 存储**栈指针** | 被调用者 |
| `ra` | 存储**返回地址** | 调用者 |
| `a0` - `a7` | 存储**参数**和**返回值** | 调用者 |
| `t0` - `t6` | 存储函数调用后*不会保留*的**临时**值 | 调用者 |
| `s0` - `s11` | 存储函数调用后*会保留*的**保存**值 | 被调用者 |

为了在寄存器中保存和恢复值，我们使用 `sw` 和 `lw` 指令向内存保存字以及从内存加载字，并且我们通常按如下方式组织函数：

```
# Prologue
addi sp, sp, -8 # Room for two registers. (Why?)
sw s0, 0(sp) # Save s0 (or any saved register)
sw s1, 4(sp) # Save s1 (or any saved register)

# Code omitted

# Epilogue
lw s0, 0(sp) # Load s0 (or any saved register)
lw s1, 4(sp) # Load s1 (or any saved register)
addi sp, sp, 8 # Restore the stack pointer
```

#### 代码示例中的调用约定

下面是 RISC-V 函数中调用约定的一个示例。

被调用者保存寄存器（如 `s0`）在函数开始时保存，并在返回前恢复，因为这些寄存器必须由函数保留。

调用者保存寄存器（如 `t1` 和 `ra`）由调用者在调用另一个函数之前保存，因为被调用者可以修改这些寄存器。**注**：尽管 `ra` 是调用者保存寄存器，但按照约定，它通常会在函数的开头和结尾处保存，如下所示。

```
func_a:

 # Prologue: Save callee-saved registers & the return address
 addi sp, sp, -8 # Allocate stack space
 sw ra, 0(sp) # Save return address
 sw s0, 4(sp) # Save s0

 addi t1, x0, 10 # Modify t1
 addi s0, x0, 20 # Modify s0

 # Save caller-saved registers before function call
 addi sp, sp, -4 # Allocate more stack space
 sw t1, 0(sp) # Save t1 (caller-saved register)

 jal func_b # Call another function

 # Restore caller-saved registers after function call
 lw t1, 0(sp) # Restore t1 (caller-saved register)
 addi sp, sp, 4 # Deallocate space for caller-saved register
 addi t1, t1, 5 # Modify t1
 addi s0, s0, 5 # Modify s0

 # Epilogue: Restore callee-saved registers
 lw ra, 0(sp) # Restore return address
 lw s0, 4(sp) # Restore s0
 addi sp, sp, 8 # Deallocate stack space

 ret # Return from func_a
 ```

### 教材阅读

P&H 2.8

<!-- ## Additional References -->

### 练习

检验你的知识！

#### 概念复习

**官方练习（先自己想一想，再展开解答对照）**

1. 调用一个函数并让该函数返回后，`t` 寄存器可能在函数执行期间已被改变，而 a 寄存器不能。

<details>
<summary>官方解答</summary>


**错误。** `a0` 和 `a1` 寄存器常用于存储函数的返回值，因此函数可以在返回前将其值设置为其返回值。


</details>

**官方练习（先自己想一想，再展开解答对照）**

2. 为了在函数中使用保存寄存器（`s0`-`s11`），我们必须在使​​用它们之前存储它们的值，并在返回之前恢复它们的值。

<details>
<summary>官方解答</summary>


**正确。** 保存寄存器是被调用者保存的，因此我们必须在函数的开头和结尾保存并恢复它们。这通常通过称为“函数序言”和“函数尾声”的有组织的代码块来完成。


</details>

**官方练习（先自己想一想，再展开解答对照）**

3. 只应在函数的开头和结尾操作栈，在那里临时保存被调用者保存寄存器。

<details>
<summary>官方解答</summary>


**错误。** 虽然创建单独的“序言”和“尾声”来将被调用者寄存器保存到栈上是个好主意，但栈在函数中的任何位置都是可变的。一个很好的例子是，如果你想保留临时寄存器的当前值，可以在函数调用之前立即递减 sp，将该寄存器保存到栈上。


</details>