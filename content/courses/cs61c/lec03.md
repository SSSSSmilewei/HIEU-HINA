> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 引言

### 学习目标

* 了解计算机的简史
* 理解为什么用 C 编写程序能让我们利用体系结构的底层特性（有意或无意地）

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 03.1 - C Intro: Basics: Intro and Background》<https://www.youtube.com/embed/p5QYzRGWGKo?si=CUN0igmuK0dZVVR1>

>

### 存储程序计算机

让我们稍微了解一下计算机组成的基础知识。最早的计算机之一是 1945-46 年 UPenn 的 ENIAC。

![一张黑白照片展示了一个大房间，里面摆满了 ENIAC 计算机系统高大的电子面板和缠绕的插线电缆。设备之间站着两个人，其中前景中有一位女性，她站在一个大型控制柜旁，手里拿着一份文件。](https://notes.cs61c.org/content/c-basics/images/eniac.jpg)

*ENIAC（Electronic Numerical Integrator and Computer）是第一台可编程的电子通用数字计算机，于 1945 年完成。（[维基百科](https://en.wikipedia.org/wiki/ENIAC)）*

ENIAC 是第一台电子通用计算机。第二次世界大战后，它常被用于计算弹道轨迹。它做乘法只需 2.8 milliseconds！问题在于，编程要花两三天。

注意 fig-eniac 中的插线；在阅读原理图后，需要由人来连接这些插线。更不用说——真空管还总是损坏。

让我们花点时间也认识一下图片中看到的人。许多最早的程序员是**计算机**：

> **引文**
> 为 NASA 工作的女性……当时在计算方程，以帮助改进飞机的飞行特性。工程师会负责设计并列出方程。然后这些方程会被交给一位“计算机”——也就是一位女性——来进行计算。
>
> -- [_计算机历史_](https://computerhistory.org/blog/hidden-figures-no-longer/)

早期的程序员往往是 UPenn 团队中的女性，而她们作为当时最早一批程序员中的一员，并没有得到足够的媒体报道。观看电影《[_隐藏人物_](https://www.imdb.com/title/tt4846340/)》（2016），了解这些早期女性程序员和数学家。

接下来，剑桥的 **EDSAC**（1949 年）是第一台通用的**存储程序**计算机。

![一张黑白照片展示了 EDSAC 计算机系统的多个高耸垂直机架，上面密集地布满了真空管和电子元件。该图像捕捉了实验室环境中早期存储程序计算机的大规模物理架构。](https://notes.cs61c.org/content/c-basics/images/edsac.jpg)

*EDSAC（Electronic Delay Storage Automatic Calculator，电子延迟存储自动计算器）是最早的通用存储程序计算机之一，于 1949 年完成。[维基百科](https://en.wikipedia.org/wiki/EDSAC)*

注意，fig-edsac 不再有插接线。EDSAC 围绕一个令人惊叹的概念设计：**存储程序**，这意味着数据不必只表示数字；它也可以表示程序本身。这意味着位可以是位，位也可以是一个程序。如今，我们把这个概念视为理所当然；我们在手机上下载一个应用，甚至不会去想它。

旁注：当时，8 位字节的概念还不太标准。EDSAC 使用 35 位二进制补码**字**来表示从整数到程序指令的一系列信息。

### 伟大思想 #1

> 抽象。任何东西都可以是数字：数据、数字、指令等。

在本课程中，我们将看到 fig-great-idea-abstraction 中的所有层次如何通过这一思想联系在一起。

![计算机抽象的层次图，从上到下五个堆叠层级：一个高级语言程序（C 代码片段）、RISC-V 汇编、二进制机器语言、处理器数据通路和内存接口的硬件架构框图，以及带有门级原理图的逻辑电路层。箭头或分组表明每个上层都编译或细化为下一层，最终落到实现 ISA 的物理门。](https://notes.cs61c.org/content/c-basics/images/great-idea-abstraction.png)

*伟大思想 #1：抽象。任何东西都可以是数字（即，位串）：数据、指令等。*

### 高级编程语言

在 fig-great-idea-abstraction 中，我们把 C 称为高级语言。这对你来说会显得很荒谬：毕竟，Python 是高级语言，而 C 是低级语言。**高级编程语言**是一种通常处理变量、循环等，而不是处理器架构具体细节的语言。

高级语言代码会编译为**汇编代码**，然后被汇编为**机器代码**（即位）。我们很快就会重新讨论这两种低级程序表示。

当年，C 是革命性的。它促成了第一个不是用汇编编写的操作系统（Unix）。[Unix](https://en.wikipedia.org/wiki/Unix) 是一个可移植操作系统，意味着你可以编写该操作系统的代码，然后将其迁移到不同的架构上。这很了不起！如果你用汇编编写，就必须针对那台特定机器进行定制。但如果你能从更高层将其编译下来——那就是抽象，本课程中最重要的思想。

### 为什么选择 C？

> **引文**
> C 并不是一种“非常高级”的语言，也不是一种“庞大”的语言，更没有专门针对任何特定应用领域。但它没有限制且具有通用性，这使得它在许多任务上比那些被认为更强大的语言更方便、更有效。
>
> -- [Kernighan 和 Ritchie（K&R），第 2 版，1988](http://9p.io/cm/cs/cbook/)

**1. 学习计算机科学，而不是编程语言**。在 Berkeley，我们为低年级 EECS 课程中采用三种不同语言而自豪：Python、Java 和 C。目标从来不只是教你一门语言；而是教你计算机科学。我们希望你能熟练运用，以便针对特定问题决定选择哪种语言。

**2. 利用体系结构的底层特性。** 我们在这门课中学习 C，因为这样我们就能编写涉及*内存管理、并行以及更多内容*的程序。然而，请注意，C 足够接近硅，因此你可以直接摆弄位并拥有更多控制权。这也让编程变得困难！

我们会向你展示，使用指针和内存泄漏会带来多少麻烦。C 不是强类型的，所以编译器无法检查所有内容。这几乎就像一辆车，你把所有塑料外壳都拆掉了，只剩下电线……然后你通过重新连接这些电线来跨接启动它。真有意思。后面再细说。

**3. 40 多年后，最流行的编程语言之一仍是 C**（及其衍生语言 C++、Objective C、C#）。我们很快会看到，Java 大量借鉴了 C——因为大多数程序员已经熟悉 C 语法。

### C：免责声明

C 比你见过的其他语言“底层”得多。它本质上不安全（后面再细说），[关键字约定很糟糕](https://inst.eecs.berkeley.edu/~cs61c/resources/HarveyNotesC1-3.pdf)，变量作用域奇怪，……，这样的例子还有很多。

综合考虑，C 是教授计算机体系结构入门课程的_合理_选择。然而，当你在现实世界中编写程序时，根据你要编写的程序类型，你有更好的选择。

如果性能很重要：

* **Rust** 就像一种“安全版 C”语言——如果你想要 C 的能力但更安全。当你的 C 程序（理论上）在包含所有必要检查后正确时，它应该不会比 Rust 更快。
* **Go**：“并发”：实用的并发编程利用现代多核微处理器。

如果科学计算很重要：

* **Python** 有很好的库可用于访问 GPU 专用资源。Python 解释器是用 C 编写的。Python 可以使用 Cython 调用底层 C 代码来完成工作。PyTorch 是一个流行的机器学习 Python 库，它使用 C++。
* **Spark** 可以并行管理许多其他机器。

#### C 语言在不断演进

C 编程语言标准自 1972 年诞生以来经历了多次重大修订。
就像 Python 2 与 Python 3——同一种语言，但语法/特性略有不同。

一段历史，来自 [StackOverflow](https://stackoverflow.com/questions/17206568/what-is-the-difference-between-c-c99-ansi-c-and-gnu-c)：

* 1989 年之前：K&R C（注：K&R 第 1 版 1978 年，[第 2 版 1988 年](http://9p.io/cm/cs/cbook/)）
* 1989/1990：ANSI C
* 1999：C99
* 2011：C11
* 2017：C17
* 2024：C23

本课程将教授 C17 标准，这是我们课程服务器上的 `gcc` 所假定的 C 版本。`gcc` 是什么？你马上就会知道！

#### 自己动手试试！

最后声明：你不可能只靠看视频或读书就学会写 C 代码。你必须自己动手尝试。去找一个编辑器，开始把它启动起来吧！

我们会尽力在这些课程笔记中涵盖 C 语言的关键方面。但你仍然应该手边有一本 C 语言参考书。K&R 的书（[Kernighan & Ritchie, 2nd edition, 1988](http://9p.io/cm/cs/cbook/) 带有 ANSI 红色标志的版本）是每位 C 程序员必备的。

## 编译与解释

### 学习成果

* 熟悉执行可编译程序的高层流程。
* 理解编译与解释之间的权衡。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 03.2 - C Intro: Basics: Compile v. Interpret》<https://www.youtube.com/embed/cFN0bX8mlmg?si=BRTt2o6rNEY9crMl>

>

### 编译与解释

计算机运行程序主要有两种方式：编译和解释。

C 是一种编译型语言。C **编译器**将 C 程序直接映射为特定架构的**机器码**，即由 `1`s 和 `0`s 组成的位串。
**可执行文件**是由这种二进制机器码组成、可在你的计算机上执行的文件。可执行文件通过编译源代码创建。

可编译的语言让我们更容易在不同架构之间迁移程序。例如，2020 年，Apple 决定更改其 Mac 电脑系列的架构。他们将基于 Intel 的 x86 处理器换成了 ARM 处理器。即使发生了如此巨大的变动，C 程序并没有改变_那么_多。相反，变化发生在编译器本身，而编译器也是程序。它们被重写，以处理从高级 C 语言到新指令架构的转换。

Python 和 Java 程序相比如何？它们的主要区别在于程序_何时_被转换为低级机器指令。

* Java：转换为与架构无关的字节码，然后由即时编译器（JIT）编译
* Python：**解释型**。在运行时转换为字节码。

#### 编译：优点

**1. 合理的编译时间。** 想象你有两个程序，`foo.c` 和 `bar.c`。对 `foo.c` 进行修改并不意味着 `bar.c` 需要重新编译。这个过程通过 `Makefile`s 协调，你将在未来的课程中看到它们。

**2. 通常快得多的运行时性能。** 与功能等价的 Java 代码相比，编译后的 C 通常运行得更快。毕竟，编译过程会针对给定架构优化代码。

注意，根据你的应用，你可能仍然更偏好 Python，因为有一些为 Python 编写的、针对 GPU 优化的库；C 可能没有等价且可用的库。Python 还有 [Cython](https://en.wikipedia.org/wiki/Cython)，你可能会在未来的课程中见到它。

### 编译：缺点

**1. 编译后的文件（包括可执行文件）是特定于架构的。** 可执行文件取决于处理器类型（例如，MIPS vs. x86 vs. RISC-V）和操作系统（例如，Windows vs. Linux vs. MacOS）。
将你的代码“**移植**”到新架构意味着重新构建可执行文件：复制 `.c` 文件，然后使用 `gcc` 重新编译。

**2. 更慢的开发周期**：与 Python 不同，C 并没有真正的“读取-求值-打印”循环（REPL）。相反，其周期是“编辑文件、编译、链接、运行、发现错误”，这意味着开发可能会慢得多。

**3. 链接是瓶颈。** 当程序的任何部分发生变化时，程序的可执行文件都需要重新编译。编译是一个漫长的过程！虽然编译过程的某些部分可以加速——例如，独立的程序子部分可以并行编译——但其他部分仍然是串行的，比如链接阶段（我们将在很久以后讨论）。这种“串行瓶颈”是**阿姆达尔定律**的一个例子；更多内容稍后再说。

### 作为口语术语的“编译”

**编译**一个 C 程序在口语上指的是使用编译器将 C 程序转换为可执行文件的完整过程。我们暂时将使用这个术语。

实际上，这个完整过程包含多个步骤：

1. 将 `.c` 文件编译为 `.o` 文件
1. 自动汇编
1. 将 .o 文件链接为可执行文件。

我们将在课程后期把这一过程作为四阶段流程（“CALL”：Compile、Assemble、Link、Load）来讨论。

### 编译时错误与运行时错误

在这种两步流程中，用 C 编程时你会遇到两类错误。

**编译时错误**通常基于语法，例如，你忘记了一个分号。因为 C 是一种基于类型的语言，如果你对某个特定变量使用无效操作，也会产生编译时错误。例如，除法运算符（`/`）没有为[指针变量类型](#sec-pointers)定义，这些类型存储地址，尝试这样做的程序会在编译时触发错误。

**运行时错误**发生在程序执行期间。最常见的运行时错误是 **segfault**，即段错误。当你试图访问一块“不属于你”的内存时，就会发生段错误。

用 C 编程时，段错误可能以许多方式发生。需要注意的是，取决于你的具体程序，下面并非每种情况都会导致段错误！

1. 解引用空指针。这会  _总是_ 触发段错误。阅读更多关于[指针](#sec-pointers)的内容。
1. 尝试写入只读内存。这会 _总是_ 触发段错误。阅读更多关于[内存布局](#sec-mem-layout)的内容，并在我们讨论[字符串](#sec-strings)时查看一个示例。
1. 访问数组的越界索引。发生段错误的索引在某种程度上不可预测，因此存在[缓冲区溢出](#sec-array)的安全风险。
1. 访问一个指向此前已被 `free`'d 的堆的指针。这取决于具体实现；阅读更多关于[堆](#sec-heap)的内容。
1. 许多其他潜在情况！

上面的列表看起来会像一堆互不相关的事实，尤其是对不熟悉 C 的学生而言。我们建议你在阅读更多关于指针、数组和内存布局的内容后，再回到这个列表。

## C 与 Java

### 学习成果

* 使用“Hello World”程序直观理解 C 程序结构。
* 对 C 和 Java 进行粗略比较。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 03.3 - C Intro: C v. Java and C Syntax》<https://www.youtube.com/embed/A6ELzsvVEnE?si=PjlUZ4Aisa0PJjle>

>

### Hello World

C 程序：`hello_world.c`

```c
#include <stdio.h>
int main(int argc, char *argv[]) {
  printf("Hello World!\n");
  return 0;
}
```

Java 程序：`hello.java`

```java
public class HelloWorld {
  public static void main(String[] args) {
    System.out.println("Hello world!");
  }
}
```

#### 要点

* 在 C 中，我们使用 `#include` 导入库。这里，我们为 `printf()` 包含 `stdio`，它会打印到 stdout（这里是命令行）。
* 有一个 `main` 函数。
  * C 是**面向函数的**；与 Java 不同，这不是对象的方法。
  * `main` 的返回类型不是 `void`；而是整数。
  * 按照惯例，C 程序在成功时返回 `0`。（主要理由是更容易检查是否等于零；我们很快会回到这一点）

#### 运行演示

下面的说明主要是供参考。请参阅[本节](#compile-vs-interpret-sec)以了解细节。

> **注**：编译并运行 C
>
> 要运行此程序，请使用命令行程序 `gcc` 来编译该程序。这会创建一个默认名称为 `a.out` 的二进制程序（[为什么这样命名？](https://en.wikipedia.org/wiki/A.out#:~:text=out%20is%20a%20file%20format,'s%20PDP%2D7%20assembler.)）。然后，运行该二进制程序。
>

```bash
$ gcc hello_world.c
$ ./a.out
Hello World!
```

>
> 在实践中，将二进制文件重命名为更有意义的名字，例如 `hello_world`：
>

```bash
$ gcc -o hello_world hello_world.c
$ ./hello_world
Hello World!
```

>
> 你还会发现为 `gdb`（我们的调试器）生成调试符号很有用。
>

```bash
$ gcc -d -o hello_world hello_world.c
$ gdb hello_world
```

>

### C 与 Java

下面的 tab-c-vs-java 改编自为普林斯顿大学计算机科学入门课程创建的 [C 编程 vs. Java 编程](https://introcs.cs.princeton.edu/java/faq/c2java.html) 表格。将鼠标悬停在脚注上可了解每一行的更多信息。

| 特性 | C | Java |
| :--- | :--- | :--- |
| 语言范式[^language-paradigm] | 面向函数（编程单元：函数） | 面向对象（编程单元：类 = 抽象数据类型） |
| 编译[^compile-vs-interpret] | `gcc hello.c` 创建机器语言代码 | `javac Hello.java` 创建 Java 虚拟机语言字节码 |
| 执行[^compile-vs-interpret] | `./a.out` 加载、执行程序 | `java Hello` 解释字节码 |
| 动态内存管理[^dmm] | 手动（`malloc`、`free`）（后续详述） | 自动垃圾回收；`new` 同时分配和初始化 |
| 变量声明 | 带类型的声明；先声明后使用 | （相同） |
| 函数声明 | 使用花括号。`void` 表示无返回值 | （相同） |
| 访问库 | `#include <stdio.h>` | `import java.util.*` |
| 注释 | 多行：`/* ... */`，行尾：`// ...` | （相同） |

| 运算符 | C 和 Java |
| :--- | :--- |
| 算术 | `+`、`-`、`*`、`/`、`%` |
| 赋值 | `=` |
| 复合赋值 | `+=`、`-=`、`*=`、`/=`、`%=`、`&=`、`\|=`、`^=`、`<<=`、`>>=` |
| 按位逻辑 | `~`、`&`、`\|`、`^` |
| 按位移位 | `<<`、`>>` |
| 布尔逻辑 | `!`、`&&`、`\|\|` |
| 相等性测试 | `==`、`!=` |
| 子表达式分组 | `()` |
| 大小关系 | `<`、`<=`、`>`、`>=` |
| 自增和自减 | `++`、`--` |
| 成员选择[^member-selection] | `.`、`->` |
| 条件求值[^conditional-evaluation] | `? :` |

[^language-paradigm]:
    Java 是一种面向对象语言；C 主要是一种函数式语言。在 C 中，核心思想是函数，而在 Java 中，核心思想是类或抽象数据类型。虽然可以在 C 中编写类似对象的代码，但如果程序需要对象，那么你确实应该使用 C++。

[^compile-vs-interpret]:
    我们已在[上一节](#compile-vs-interpret-sec)中详细讨论过这一点。

[^dmm]:
    Java 通过垃圾回收为你管理内存。在 C 中，所有安全保护和缓冲都不复存在；所有内存管理都由你自己完成，而且你很快就会陷入麻烦。下次继续讲。

[^member-selection]: 与 Java 略有不同，因为既有结构体，也有指向结构体的指针，下次继续讲

[^conditional-evaluation]: `cond ? body_true : body_false`

### 更多要点

**1. 变量命名约定**：在 C 中，使用 `snake_case`[^snake-case]，而不是 `camelCase` [^camelcase]。

[^snake-case]: [维基百科](https://en.wikipedia.org/wiki/Snake_case)

[^camelcase]: [维基百科](https://en.wikipedia.org/wiki/Camel_case)

**2. 命令行参数**：在我们的 [`hello_world.c`](#hello_world_c) 程序中，`main` 函数可以通过两个参数接收命令行参数：

* `argc` 是一个整数，表示你拥有多少个参数。可执行文件本身也算作一个参数。如果你运行类似 `./hello_world my_file` 的命令，那么 `argc` 就是 `2`。
* `argv`：是一个指针，指向由这些参数本身组成的数组，这些参数是 C 字符串。我们下次会更详细地讨论指针、数组和字符串。现在，如果你运行 `./hello_world my_file`，第一个[^zero-index]参数是程序本身的路径（`./hello_world`），第二个参数是字符串 `my_file`。

[^zero-index]: 与 Python 一样，C 数组和字符串的索引从 0 开始。

**命令行参数**：数组语法中有什么看起来熟悉的地方？

```c
#include <stdio.h>
int main(int argc, char *argv[]) {
  printf("Received %d args\n", argc);
  for (int i = 0; i < argc; i++) {
    printf("arg %d: %s\n", i, argv[i]);
  }
  return 0;
}
```

**3. 花括号**：C 语言允许对单行语句省略一些花括号——甚至对 if-else 和 for 这样的控制结构也是如此。这与 Java 中相同，但我们之前没有告诉你。:-)

但你能这么做，并不意味着你应该这么做。由于控制结构的后续行会被视为位于主体之外，省略花括号会导致许多调试错误[^curly-braces]：

[^curly-braces]: Stack Overflow：[使用不带花括号的 if 语句是不好的做法吗？](https://stackoverflow.com/questions/2125066/is-it-a-bad-practice-to-use-an-if-statement-without-curly-braces)

**省略花括号**：会打印哪些行？

```c
#include <stdio.h>
int main(int argc, char *argv[]) {
    int x = 0;
    if (x == 0)
        printf("x is 0\n");
    if (x != 0) // careful!
        printf("x not 0 line 1\n");
        printf("x not 0 line 2\n");
    return 0;
}
```

## C 变量

### 学习成果

你不需要一开始就学会 C 的许许多多细节。但你应该知道如何声明和初始化变量。

* 在 C 中声明并初始化基本变量类型。
* 尽可能使用 `stdint.h` typedef，因为基本整数类型的宽度取决于处理器。
* 始终记住，未初始化的变量包含垃圾值。
* 记住，C 中的所有值都可以强制转换为布尔值，而唯一的 `false` 值是 `0`、`NULL` 和 `false`。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 03.1 - C Intro: Basics: Intro and Background》<https://www.youtube.com/embed/euf_2BqbdIw?si=a2uoMhvfi4gXmZ2_>

>

### C 基本类型

就像在 Java 中一样，所有 C 变量都是有类型的。

| 类型 | 描述 | 示例 |
| :--- | :--- | :--- |
| `int` | 整数（包括负数） | `0`, `78`, `-217`, `0x7337` |
| `unsigned int` | 无符号整数（即非负数） | `0`, `6`, `35102` |
| `float` | 浮点小数 | `0.0`, `3.14159`, `6.02e23` |
| `double` | 相同或更高精度的浮点数 | `0.0`, `3.14159`, `6.02e23` |
| `char` | 单个字符 | `'a'`, `'D'`, `'\n'` |
| `short` | 较短的 int | `-7` |
| `long` | 较长的 int | `0`, `78`, `-217`, `301720971` |
| `long long` | 更长的 int | `3170519272109251` |

#### 为什么变量要有类型？

变量的类型在编译时固定，并且在程序运行期间不能改变。这实际上有助于编译器确定如何将程序转换为针对计算机体系结构设计的机器码：

* 这个变量在内存中占用多少字节？
* 这个变量可以支持哪些运算符？

`uint16_t y = 38;`

* `y` 存储一个 16 位无符号整数。（关于 `uint16_t`，请参见[下文](#inttypes)）
* `y` 被初始化为 38 的 16 位无符号表示，即 16 位 `0000 0000 0010 0110`。

#### `sizeof`

> **注意**：`sizeof` 是一个编译时运算符
>
> **变量的大小在编译时已知**。我们将在几节课后讨论 C 内存管理时看到原因。
>
> `sizeof(arg)` **不是函数调用**！相反，C 编译器会将每个 `sizeof(arg)` 值解析为数据类型或变量 `arg` 的大小（以**字节**为单位），并继续编译生成的程序。
>

虽然变量的类型不能改变，但你可以对值进行类型转换，并定义新的变量类型。这在[详细清单](sec-laundry-list=)中讨论。

#### 整数类型的大小

> **提示**：快速检查
>
> 以下关于 `int` C 数据类型的说法中，哪些是正确的？
> 选择所有适用项。
>
> * A. 补码整数
> * B. 包含范围 $[−32767, +32767]$ 内的所有整数
> * C. `sizeof(int) = 2`
> * D. `sizeof(int) = 16`
> * E. `sizeof(int) = 4`
> * F. `sizeof(int) = 64`
> * G. 以上都不是
>
> 注：$2^{15} = 32768$。
>

> **注**：显示答案
>
> 只有 (A) 在所有处理器上总是成立。C 标准没有定义 `int` 的大小；它只保证其宽度至少为 8 位。

C 标准并没有定义所有整数类型的绝对大小！标准只定义了 **`char` 为 1 字节宽**。所有其他类型都有_相对_大小保证：

$$
\texttt{sizeof(long long)} \geq \texttt{sizeof(long)}  \geq \texttt{sizeof(int)} \geq \texttt{sizeof(short)}
$$

请记住，C 是为效率而构建的。早期，他们确定 `int` 的大小是对补码数进行读取、写入和运算最高效的大小。因此，如果数据通路是为 32 位值构建的，32 位机器通常会有 4 字节整数（4 字节 = 32 位），而 64 位机器会有 8 字节整数（8 字节 = 64 位），但并非总是如此。

| 语言 | 整数大小（以位为单位） |
|:--- | :--- |
| Python | $\geq$ 32 位（普通整数），无限（长整数） |
| Java | 32 位 |
| C | 取决于计算机；16 或 32 或 64 |

那么，要编写 C 程序，人们就_真的_需要了解硬件的复杂细节。但这会失去可移植性的好处；假设某个 $N$ 位宽数据类型的代码（比如，因为我们想表示 $2^N$ 个非整数对象）可能会使用 `int`，然后需要更改类型才能在另一台机器上工作。

> **提示**：使用 `inttypes.h` 或 `stdint.h`
>
> 我们鼓励你使用 `inttypes.h` 或 `stdint.h`，它们是 C 标准库的一部分[^inttypes-vs-stdint]。它规定了无符号和有符号类型[^typedef-int]，例如 `uint8_t` 和 `int32_t`，其中宽度以位为单位指定。因此，`int32_t x;` 会将 `x` 声明为使用补码表示的 32 位宽有符号整数。
>

[^typedef-int]: 更准确地说，`inttypes.h` 声明了许多形式为 `intN_t` 和 `uintN_t` 的 `typedef` 名称，它们分别指定特定位宽 `N` 的补码和无符号整数类型。

[^inttypes-vs-stdint]: 有关 `inttypes.h` 和 `stdint.h` 之间的区别，请参见 [StackOverflow](https://stackoverflow.com/questions/7597025/difference-between-stdint-h-and-inttypes-h)。就本课程而言，两者都可以。

### 变量声明和初始化

**注意**：C 的许多内容都有“未定义行为”。C 程序完全可能在一台计算机上以一种方式运行，而在另一台计算机上以另一种方式运行。甚至可能在同一台机器上每次执行程序时都运行得不同！[^heisenbug]

[^heisenbug]: “Heisenbugs” 是那些看起来随机/难以复现，并且在调试时似乎会消失或改变的 bug。相比之下，“Bohrbugs” 是可重复且可复现的。

考虑以下代码。会打印什么？

```c
#include <stdio.h>
int main(int argc, char *argv[]) {
    int32_t x = 0;
    int32_t y;
    
    printf("before: x=%d, y=%d\n", x, y);
    x++;
    y += x;

    printf(" after: x=%d, y=%d\n", x, y);
    return 0;
}
```

我在 CS 61C 机器上尝试运行这段代码，第一次得到了以下输出，而在我插入一些注释后得到了不同的输出：

```
before: x=0, y=22621
 after: x=1, y=22622
```

> **注意**：与 Java 不同，C 变量声明**不会**将变量初始化为默认值。
>
> 看看第 4 行。第 4 行只是将 `y` **声明**为 `int` 类型；它并没有将 `y` **初始化**为任何默认值。
>
> 为什么第 8 行不会导致错误？回想一下，任何 32 位值都可以解释为补码整数。在编译时，编译器根据 `x` 和 `y` 的类型识别出 `y += x;` 是有效操作。在运行时，程序只是取出 `y` 处的任意 32 位，并加上 `x` 的值，然后更新这 32 位。

在编辑注释并重新运行后，我第二次得到了不同的输出。发生了什么？

### C 的 `bool` 类型

`bool` 类型从 C23 起是内置类型。对于更早的版本（例如 C17），我们需要 `#include <stdbool.h>` 来获得 `true` 和 `false` 的定义。

C 中的值具有真值性——意思是，每个值都可以被解释为真或假。

* 假值：
  * `0`，即该值的所有位都是 0
  * `NULL`，它也被定义为 `0`，但通常用于指针。稍后详述。
  * `false`，如果使用了 `stdbool.h`
* 真值：其他所有值。[^truthy-python]

[^truthy-python]: Python 也有真值和假值。参见 [Stack Overflow](https://stackoverflow.com/questions/39983695/what-is-truthy-and-falsy-how-is-it-different-from-true-and-false)。

> **提示**：快速检查
>
> 以下代码做什么？
>

```c
if (42) {
  printf("meaning of life\n");
}
```

>

> **注**：显示答案
>
> 它会打印 `meaning of life`（外加一个换行），因为无论使用何种整数宽度，常量 `42` 都会具有非零的位表示。所有非零的位表示都是 `true`。

## C 语法

### 学习成果

在需要之前，可将本笔记视为参考资料。

* 在此浏览 C 主题的冗长清单，并使用 K&R 参考书补充细节。
* 特别关注 `typedef` 和 `struct`，它们用于声明和组织更复杂的数据类型。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 03.1 - C Intro: Basics: Intro and Background》<https://www.youtube.com/embed/euf_2BqbdIw?si=a2uoMhvfi4gXmZ2_>

>

> **注意**
> 在需要之前，可将本笔记的其余部分视为参考资料。`typedef` 和 `struct` 关键字尤其值得尽早了解。

#### `typedef`

`typedef` 允许你为另一种数据类型创建额外的名称（别名）。

```c
typedef uint8_t BYTE;
BYTE b1, b2;
```

上面的代码将 `BYTE` 定义为 `uint8_t` 的另一个名称，使我们能够将 `b1` 和 `b2` 都声明为 `BYTE` 类型。旁注：我们不建议像上面那样在同一个值中声明多个变量；下次介绍指针时，这会导致类型令人困惑。

#### 结构体

`struct`s 是结构化的变量组。`struct` 是一种抽象数据类型定义。它感觉非常像 Python：你有类和点字段，但你有更多的控制权。

结构体和 `typedef`s 经常配合使用[^typedef-struct]。更长的示例：

[^typedef-struct]: 在 [StackOverflow](https://stackoverflow.com/questions/1675351/typedef-struct-vs-struct-definitions) 上阅读更多内容。

```c
typedef struct {
    uint16_t length_in_seconds;
    uint16_t year_recorded;
} SONG;

SONG song1;
song1.length_in_seconds  =  213;
song1.year_recorded      = 1994;

SONG song2;
song2.length_in_seconds  =  248;
song2.year_recorded      = 1988;
```

> **注**：代码说明
>
> * 第 1 - 4 行：`SONG` 是 `typedef struct {uint16_t length_in_seconds; uint16_t year_recorded; }` 的别名。
> * 第 6 行：将 `song1` 声明为一个结构体，它有两个 `uint16_t` 变量：`length_in_seconds` 和 `year_recorded`。
> * 第 7-8 行：在 `song1` 变量中实例化数据。
> * 第 10-12 行：对 `song2` 做类似操作。

重要：

* 结构体**不是**对象。
* 因此，点（`.`）运算符不是方法调用；它仅仅访问特定位置的数据。更多内容见后文。

#### C 预处理器宏，`#define`

`#define PI (3.14159)` 是一个 CPP（C 预处理器）宏。在编译之前，通过基于所有 `#define macros` 在程序中执行字符串替换来进行预处理。上面这一行将所有 `PI` 替换为 `(3.14159)`，实际上使 `PI` 成为一个“常量”。

你经常会看到定义 CPP 宏来创建小型“函数”。但请记住，因为 `#define` 实际上是字符串替换，所以这些并不是真正的函数——相反，你只是在更改程序的文本。

因为 `#define` 实际上是字符串替换，所以这可能会产生有趣的错误。例如：

```c
#define min(X,Y) ((X)<(Y)?(X):(Y))
next = min(w, foo(z));
```

在编译之前会被转换为以下代码：

```c
next = ((w)<(foo(z))?(w):(foo(z)));
```

如果 `foo(z)` 有副作用，那么该副作用会发生两次！

> **注**：关于 CPP 的更多内容
>
> C 源文件在编译器看到代码之前，会先经过宏预处理器（C Preprocessor 或 CPP）。例如，CPP 会把注释替换为一个空格。
>
> 所有 CPP 命令都以 `#` 开头：
> * `#include "file.h"`：将 `file.h` 插入到输出中
> * `#include <stdio.h>`：在标准位置查找 `stdio.h`，除此之外与上一项等价
> * `#define PI (3.14159)`：定义常量
> * `#if/#endif`：有条件地包含文本。如果这个 C 程序将被编译到不同的机器上，因而需要依赖体系结构的库，这会很有用
>
> 要查看预处理结果，可以在 `gcc` 中使用 `-save-temps` 选项。阅读 GCC 文档以了解更多关于 [CPP](http://gcc.gnu.org/onlinedocs/cpp/) 和 [宏](https://gcc.gnu.org/onlinedocs/cpp/Macros.html) 的内容。
>

#### 常量和枚举

关键字 `const` 声明一个**常量**；变量在声明时被赋予一个带类型的值。你可以拥有任何标准 C 变量类型的常量版本，但在程序的整个执行过程中值不能改变。

```c
const float  golden_ratio = 1.618;
const int    days_in_week = 7;
const double the_law      = 2.99792458e8;
```

**enum** 是用于枚举常量的一个很好的特性。它声明一组相关的整数约束，例如 red=0、green=1、blue=2：

```c
enum cardsuit {CLUBS, DIAMONDS, HEARTS, SPADES};
enum color {RED, GREEN, BLUE};
```

我强烈建议：不要窥探底层去弄清楚那些位是什么。相反，应使用抽象；即使你重新排列这个有序集合，你的代码也应该能工作。

#### 控制流

与 Java 非常相似。除了两点之外，这里没有太多可说的：

**花括号**：if-else 条件语句和循环的主体可以用花括号包围，也可以单独存在。参见[上一节](#c-vs-java-sec)。

**while 循环**：除了标准的 `while` 循环之外，C 还有 `do-while` 循环：

```c
do statement while (expression);
```

**switch**：在遇到 `break` 语句之前，你会继续执行语句，甚至是后续 `case` 中的语句。

```c
// this block runs through all statements
switch (expression){
  case const1:    statements
  case const2:    statements
  default:        statements
}

```

在编写 C 代码时，我们不推荐使用 `do-while` 循环，也不推荐使用令人畏惧的 `goto`。但在讨论汇编语言中的控制流时，我们会发现这两种思路都很有用。更多内容（多得多）留待以后。

#### 函数

两个示例函数：

```c
int number_of_people(int class1, int class2) {
  return class1 + class2;
}

float dollars_and_cents(float cost) { return cost; }
```

* 你必须声明计划从函数返回的数据类型。
* `return` 类型可以是任意 C 变量类型（或 `void`），并放在函数名的左侧。`void` 返回类型表示不会返回任何值；我们将在本课程后面再讨论这一点。
* 参数也必须指定类型。

变量和函数必须先声明后使用。在较旧的 C 版本中，这意味着所有函数声明都需要放在文件顶部，或包含在头文件中。函数实现可以在文件后面描述。在较新的 C 中，只要函数在文件中已声明，就可以使用。

### 头文件

头文件允许你在不同源文件之间共享函数和宏。更多信息，请参阅 [GCC 头文件文档](https://gcc.gnu.org/onlinedocs/cpp/Header-Files.html#Header-Files)。

## 总结

### 总结$\dots$

* 选择 C 是为了利用硬件的底层特性。
  * 下次我们将借助指针和数组，开始更详细得多地讨论内存管理。
* C 会被编译和链接以生成可执行文件。
  * 优点：速度
  * 缺点：编辑-编译周期慢
* C 看起来大体像 Java，只是没有面向对象编程
  * 抽象数据类型通过 struct 定义；更多内容下次讲
  * `bool`：`0` 和 `NULL` 为假。其他一切为真。
  * 为了可移植代码，请使用 `intN_t` 和 `uintN_t`！
* 未初始化的变量包含**垃圾值**。
  * “Bohrbugs”（可复现）与“Heisenbugs”（随机）

### 教材阅读

K&R 第 1-5 章

### 补充参考

* [C 参考幻灯片](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/garcia_c_reference_slides.pdf)
* [Brian Harvey 的 C 语言入门](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/HarveyNotesC1-3.pdf)

### 练习

检验一下你的知识！

#### 概念复习

**官方练习（先自己想一想，再展开解答对照）**

1. **判断题**：在编译型语言中，编译时间通常相当快，但运行时间却比解释型语言慢得多。

<details>
<summary>官方解答</summary>


**错误。** 编译时间合理，运行时性能出色。它会针对给定的处理器类型和操作系统进行优化。





<!--See: [Lecture 3 Slide 18](https://docs.google.com/presentation/d/1Wx65MzIzJa-dJvrE2IwTm7EGNP0DmiXi1haFtBj69No/edit?slide=id.g32e1ad37bb7_0_314#slide=id.g32e1ad37bb7_0_314)-->

</details>