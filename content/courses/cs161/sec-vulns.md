> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS161 官方教材 Computer Security（textbook.cs161.org，David Wagner、Nicholas Weaver、Peyrin Kao 等，CC BY-SA 4.0 署名—相同方式共享），由生成脚本自官方源仓库汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

# 3. 内存安全漏洞

## 3.1. 缓冲区溢出漏洞

我们将从最常见的一类错误——_缓冲区溢出_（也称为_缓冲区越界_）漏洞——开始讨论漏洞。缓冲区溢出漏洞在 C 中尤其危险，而由于 C 是一种使用尤为广泛的系统编程语言，听到缓冲区溢出是周围最普遍的一类实现缺陷之一，你可能不会感到惊讶。然而，缓冲区溢出并非 C 独有，因为 C++ 和 Objective-C 也同样受这些漏洞影响。

C 是一种低级语言，这意味着程序员始终直接面对裸机，这也是 C 成为如此流行的系统语言的原因之一。此外，C 也是一种非常古老的语言，这意味着存在若干遗留系统，它们是用 C 编写的旧代码库，仍在被维护和更新。我们将讨论的一个特定弱点是数组或指针访问缺少自动边界检查。例如，如果程序员声明一个数组 `char buffer[4]`，那么当程序员尝试访问 `buffer[5]` 时，C 不会自动抛出错误。程序员有责任仔细检查每次内存访问都在边界内。随着代码变得越来越复杂（例如 for 循环、用户输入、多线程程序），这会变得困难。

缓冲区溢出正是利用了这种自动边界检查的缺失。缓冲区溢出缺陷是指程序员未能执行充分的边界检查，从而触发越界内存访问，写入超出某个内存区域的边界。攻击者可以利用这些越界内存访问来破坏程序的预期行为。

让我们从一个简单的例子开始。

```c
char buf[8];
void vulnerable() {
    gets(buf);
}
```

在这个例子中，`gets()` 会读取用户（通过标准输入）提供的任意多字节输入，并将其存储到 `buf[]` 中。如果输入包含超过 8 字节的数据，那么 `gets()` 将写到 `buf` 末尾之后，覆盖内存的其他某个部分。这是一个缺陷。

<img src="https://textbook.cs161.org/assets/images/memory-safety/vulnerabilities/overflow1.png" alt="Two words of memory for buf overwritten and two more words of memory above it overwritten" width="30%" />

注意，`char buf[8]` 定义在函数外部，因此它位于内存的静态部分。还要注意，图中的每一行表示 4 个字节，所以 `char buf[8]` 占用 2 行。

`gets(buf)` 将用户输入从较低地址写入较高地址，从 `buf` 开始，并且由于没有边界检查，攻击者可以覆盖地址高于 `buf` 的部分内存。

为了说明这个 bug 可能造成的一些危险，让我们稍微修改一下示例：

```c
char buf[8];
int authenticated = 0;
void vulnerable() {
    gets(buf);
}
```

注意，`char buf[8]` 和 `authenticated` 都定义在函数外部，因此它们都位于内存的静态部分。在 C 中，静态内存按照变量定义的顺序填充，所以 `authenticated` 在内存中的地址高于 `buf`（因为静态内存向上增长，并且 `buf` 先定义，所以 `buf` 位于较低的内存地址）。

想象一下，在代码的其他地方有一个登录例程，只有当用户证明自己知道密码时，它才会设置 `authenticated` 标志。不幸的是，`authenticated` 标志在内存中紧挨着 `buf` 之后存储。注意，我们这里所说的“之后”是指“在更高的内存地址”。

<img src="https://textbook.cs161.org/assets/images/memory-safety/vulnerabilities/overflow2.png" alt="Two words of memory for buf overwritten and an authenticated above it overwritten" width="30%" />

如果攻击者能向 `buf` 写入 9 字节数据（第 9 个字节设为非零值），那么这会将 `authenticated` 标志设置为 true，攻击者就能获得访问权限。

上面的程序允许这种情况发生，因为 `gets` 函数没有进行边界检查；它会将用户提供给它的任意多数据写入 `buf`。换句话说，上面的代码是_存在漏洞的_：能够控制程序输入的攻击者可以绕过密码检查。

现在考虑另一种变体：

```c
char buf[8];
int (*fnptr)();
void vulnerable() {
    gets(buf);
}
```

`fnptr` 是一个_函数指针_。在内存中，它是一个 4 字节的值，存储着某个函数的地址。换句话说，调用 `fnptr` 会使程序解引用该指针，并开始在该地址处执行指令。

与上一个示例中的 `authenticated` 一样，`fnptr` 在内存中直接存储在 `buf` 的上方。

<img src="https://textbook.cs161.org/assets/images/memory-safety/vulnerabilities/overflow3.png" alt="Two words of memory for buf overwritten and a function pointer above it overwritten" width="30%" />

假设函数指针 `fnptr` 在程序的其他地方被调用（未显示）。这使更严重的攻击成为可能：攻击者可以用他们选择的任意地址覆盖 `fnptr`，从而将程序执行重定向到其他某个内存位置。

注意，在这种攻击中，攻击者可以选择用任意他们选定的地址覆盖 `fnptr`——例如，他们可以选择用存储某些恶意机器指令的地址覆盖 `fnptr`。这是一种_恶意代码注入_攻击。

当然，这种攻击有许多变体：攻击者可以将恶意代码存储在内存中的任何位置，并将执行重定向到该地址。

恶意代码注入攻击使攻击者能够夺取程序的控制权。攻击结束时，程序仍在运行，但此时它执行的是攻击者选择的代码，而不是原始代码。

例如，考虑一个 Web 服务器，它接收来自网络中客户端的请求并处理这些请求。如果 Web 服务器处理此类请求的代码中存在缓冲区溢出，恶意客户端就能够夺取 Web 服务器进程的控制权。如果 Web 服务器以 root 身份运行，那么一旦攻击者夺取控制权，攻击者就能做 root 能做的任何事情；例如，攻击者可以留下一个后门，使其之后能够以 root 身份登录。此时，系统已经被“_owned_”[^1]。

上面展示的攻击只有在代码满足某些特殊条件时才可能发生：可被溢出的缓冲区在内存中后面必须紧跟某些对安全至关重要的数据（例如，函数指针，或对程序后续执行流程有关键影响的标志）。由于这些条件在实践中很少出现，攻击者已经开发出更有效的恶意代码注入方法。

## 3.2. 栈粉碎

一种利用缓冲区溢出漏洞的强大方法利用了局部变量在栈上的布局方式。

_栈粉碎_攻击利用 x86 函数调用约定。有关 x86 函数调用如何工作的复习，请参见[第 2 章](https://textbook.cs161.org/memory-safety/x86.html)。

假设代码如下所示：

```c
void vulnerable() {
    char buf[8];
    gets(buf);
}
```

当调用 `vulnerable()` 时，一个栈帧会被压入栈中。栈看起来会像这样：

<img src="https://textbook.cs161.org/assets/images/memory-safety/vulnerabilities/overflow4.png" alt="Two words of memory for buf overwritten and the rip and sfp above it overwritten" width="30%" />

如果输入过长，代码会写到 `buf` 的末尾之后，覆盖 sfp，并覆盖 rip。这是一种 _栈粉碎_ 攻击。

注意，尽管我们位于栈上，而栈是“向下增长”的，我们的输入仍然从较低地址向较高地址写入。只有当我们调用新函数并需要分配额外内存时，栈才会向下增长。当我们调用 `gets` 时，用户输入仍然像之前一样从较低地址向较高地址写入。

栈粉碎可用于恶意代码注入。首先，攻击者设法将一段恶意代码序列注入程序地址空间中的某个已知地址处（也许使用前面提到的技术）。假设在地址 `0xDEADBEEF` 处存在一些恶意代码。

接下来，攻击者提供一个精心选择的输入：`AAAAAAAAAAAA\xef\xbe\xad\xde`。

这段输入的第一部分是一个垃圾字节 `A` 重复多次。由于 `gets` 调用从 `buf` 开始写入我们的用户输入，我们首先需要用垃圾数据覆盖 `buf` 的全部 8 个字节。此外，我们不关心 sfp 中的值，因此需要用垃圾数据覆盖 sfp 的 4 个字节。总的来说，我们需要在输入开头放置 8 + 4 = 12 个垃圾字节。

写入 12 个垃圾字节后，我们接下来的输入字节将覆盖 rip。回想一下，rip 包含该函数返回后将执行的下一条指令的地址。如果我们用其他地址覆盖 rip，那么当函数返回时，它将开始执行该地址处的指令！这与上一节的示例非常相似，当时我们用恶意代码的地址覆盖了函数指针。

由于恶意代码位于地址 `0xDEADBEEF`，我们输入中用于覆盖 rip 的第二部分就是地址 `0xDEADBEEF`。注意，由于 x86 是小端，我们必须按相反顺序输入字节：先输入字节 `0xEF`，最后输入字节 `0xDE`。

<img src="https://textbook.cs161.org/assets/images/memory-safety/vulnerabilities/overflow5.png" alt="Two words of memory for buf and the sfp overwritten with 0xAAAA and the rip overwritten with 0xDEADBEEF" width="50%" />

现在，当 `vulnerable()` 函数返回时，程序将开始执行 rip 中地址处的指令。由于我们用地址 `0xDEADBEEF` 覆盖了 rip，程序将开始执行该地址处的恶意指令。这实际上将程序的控制权转移给了攻击者的恶意代码。

假设恶意代码尚未存在于内存中，我们必须在栈破坏攻击期间自行注入它。有时我们将这种恶意代码称为 _shellcode_，因为恶意代码通常被编写用来生成一个交互式 shell，使攻击者能够执行任意操作。

现在假设我们要注入的 shellcode 长度为 8 个字节。我们可能如何将这些字节放入内存？我们的新输入可能如下所示：

`[shellcode] + [4 bytes of garbage] + [address of buf]`

输入的第一部分将我们的 8 字节 shellcode 放在缓冲区的起始位置。

此时，我们已经输入了 8 个字节，因此已经填满了整个 `buf`。我们的下一个输入将覆盖 sfp，但我们想要覆盖 rip。和之前一样，我们需要写入一些垃圾字节来覆盖 sfp，以便之后能够覆盖 rip。我们需要 4 个垃圾字节来覆盖 sfp。

最后，和之前一样，我们用 shellcode 的地址覆盖 rip。然而，这一次 shellcode 位于缓冲区中，因此我们用 `buf` 的地址覆盖 rip。当函数返回时，它将从 `buf` 开始执行指令，从而使 shellcode 执行。

<img src="https://textbook.cs161.org/assets/images/memory-safety/vulnerabilities/overflow6.png" alt="buf overwritten with shellcode, the sfp overwritten with 0xAAAA, and the rip overwritten with the address of buf" width="50%" />

现在假设我们的 shellcode 有 100 字节长。如果我们尝试之前的输入，shellcode 将无法放入缓冲区和 rip 之间的 12 个字节中。事实证明，我们仍然可以构造一个输入来利用该程序：

`[12 bytes of garbage] + [address of rip + 4] + [shellcode]`

在这个输入中，我们将 shellcode 直接放在内存中 rip 的上方。rip 长 4 字节，因此 shellcode 起始地址比 rip 的地址大 4 字节。当函数返回时，它将从 rip 地址上方 4 字节处开始执行指令，而那里正是我们放置 shellcode 的位置。

<img src="https://textbook.cs161.org/assets/images/memory-safety/vulnerabilities/overflow7.png" alt="Two words of buf and the sfp overwritten with 0xAAAA, the rip overwritten with the address of rip + 4, and the shellcode overwritten above it" width="50%" />

上面的讨论仅仅触及了利用缓冲区溢出漏洞技术的皮毛。栈粉碎至少可以追溯到 20 世纪 80 年代末，当时 [Morris Worm](https://en.wikipedia.org/wiki/Morris_worm) 利用缓冲区溢出漏洞感染了数千台计算机。1998 年，随着 ["Smashing the Stack for Fun and Profit" by Aleph One](https://inst.eecs.berkeley.edu/~cs161/fa08/papers/stack_smashing.pdf) 的发表，缓冲区溢出获得了更广泛的关注。

现代方法要复杂和强大得多。这些攻击可能看起来很深奥，但攻击者已经非常熟练地利用它们。事实上，你可以在网上找到教程，解释如何应对如下复杂情况：

- 恶意代码存储在未知位置。
- 缓冲区存储在堆上而不是栈上。
- 可以写入缓冲区的字符受到限制（例如，仅限小写字母）。想象编写一段恶意指令序列，其中机器码的每个字节都必须在 0x61 到 0x7A（'a' 到 'z'）的范围内。是的，这已经有人做到了。
- 无法将_任何_恶意代码引入程序的地址空间。

缓冲区溢出攻击可能显得神秘、复杂或难以利用，但实际上，它们都不是。攻击者一直在利用这些漏洞。例如，_Code Red_ 蠕虫通过利用 IIS Web 服务器中的缓冲区溢出漏洞，攻陷了 369,000 台机器。过去，许多安全研究人员低估了隐蔽且复杂攻击的机会，后来才发现攻击者找到巧妙方法利用这些漏洞的能力超出了他们的想象。曾经被认为深奥而值得担忧的攻击，现在被认为很容易，并且攻击者经常发动。

底线是：_如果你的程序存在缓冲区溢出漏洞，你应当假定该漏洞可被利用，并且攻击者能够控制你的程序。_

## 3.3. 格式化字符串漏洞

让我们通过逐步分析一次普通的 printf 调用来开始本节。假设我们有下面这段代码：

```c
void not_vulnerable() {
    char buf[8];
    if (fgets(buf, sizeof(buf), stdin) == NULL)
        return;
    printf(buf);
}
```

这个函数的栈图大致如下：

<img src="https://textbook.cs161.org/assets/images/memory-safety/vulnerabilities/printfnotvulnerable.png" alt="Initial non vulnerable code with printf" width="35%" />

这通常是我们选择表示栈图的另一种方式，其中每个单独的值或变量占一行，我们在左侧的方括号中指明它占多少字节。例如，`[8] char buf` 表示 `buf` 字符数组占用 8 个字节。

当 `printf()` 函数执行时，它会在位于 `printf()` 的 RIP 上方 4 字节处的第一个参数中查找由“%”表示的格式字符串修饰符。如果找到该修饰符，它随后会在 RIP 上方 8 字节处查找“实际”参数（即格式修饰符将作用于的对象）。

`printf()` 函数的行为通常由传入该函数的格式修饰符控制。`printf()` 函数从栈中取回格式字符串所请求的参数。例如，以下代码行：`printf("x has the value %d, y has the value %d, z has the value %d \n", x, y, z);` 这行代码的栈帧将如下所示：

<img src="https://textbook.cs161.org/assets/images/memory-safety/vulnerabilities/printfnotvulnerable2.png" alt="Not vulnerable printf statement" width="35%" />

请记住，函数的参数按相反顺序压入栈中，这就是为什么格式字符串的地址相比 `x`、`y` 和 `z` 的值位于更低的地址。

由于至少存在一个格式字符串修饰符，`printf()` 的内部指针指向栈上 `printf()` 的 RIP 上方 8 字节处的位置。这个内部指针告诉函数在哪里找到将被修改并最终打印出来的实际参数。

你可能会问自己一个合乎逻辑的问题：“好吧，当一切正常运行时，这些都很好，但如果第一个参数中格式字符串修饰符的数量与额外参数的数量不匹配，会发生什么？”换句话说，假设我们的 printf 语句改为如下所示：`printf("x has the value %d, y has the value %d, z has the value %d \n", x, y);` 请密切注意，格式字符串通过三个 `%d` 修饰符要求 3 个参数，但我们只传入了 2 个参数（即 `x` 和 `y`）。

你可能会想，C 编译器肯定足够聪明，能发现这种错误。好吧，不幸的是你错了。`printf()` 被定义为一个参数数量可变的函数；这意味着只要 `printf()` 至少接收一个参数，编译器看来一切就都没问题！为了真正发现这种不匹配，编译器必须理解 `printf()` 函数实际如何工作以及什么是格式字符串修饰符——然而，编译器并没有那么复杂，而且大多数编译器根本不会执行这类分析。

好吧，那么如果 C 编译器不捕获这类错误，`printf()` 函数本身又如何呢？`printf()` 只是根据存在的格式修饰符数量从栈中获取参数。在不匹配的情况下，它会从栈中获取一些并不属于该函数调用的数据。

以我们之前那个同样不匹配的 `printf()` 示例为例：`printf("x has the value %d, y has the value %d, z has the value %d \n", x, y);` `printf()` 函数的内部指针会从 RIP 上方 8 字节处开始（因为它意识到至少存在一个格式修饰符）。因此，`printf()` 函数取 RIP 上方 8 字节处的值，并打印出位于那里的内容；换句话说，第一个 `%d` 消耗位于 `printf()` 的 RIP 上方 8 字节处的值。一旦发生这种情况，`printf()` 函数会定位下一个格式字符串修饰符（第二个 `%d`），并将其内部指针向上移动 4 字节（所以现在，内部指针指向 `printf()` 的 RIP 上方 12 字节处），然后打印出位于那里的值。最后，`printf()` 函数会定位第三个格式字符串修饰符，并再次将其内部指针向上移动 4 字节（内部指针现在指向 `printf()` 的 RIP 上方 16 字节处）。然而，我们实际上从未向 `printf()` 函数传入第三个参数，因此位于 `printf()` 的 RIP 上方 16 字节处的值与 `printf()` 函数完全无关，而是上一个栈帧遗留的某个值。然而，由于 `printf()` 函数并不知道这一点，它会查看 `printf()` 的 RIP 上方 16 字节处，并打印出位于那里的值。

与 `%d` 格式修饰符只是让 `printf()` 函数打印位于预期地址处的值类似，各种格式字符串修饰符有不同的用途。以下是几个可能有用的示例：

- %s → 将参数视为地址，并打印该地址处的字符串，直到第一个空字节

- %n → 将参数视为地址，并将到目前为止已打印的字符数写入该地址

- %c → 将参数视为一个值，并将其作为字符打印出来

- %x → 查看栈，并读取格式字符串之后的第一个变量

- %[b]u → 从参数开始打印 [b] 个字节

底线是：_如果你的程序存在格式字符串漏洞，就假定攻击者能够获知内存中存储的任何值，并能够控制你的程序。_

## 3.4. 整数转换漏洞

这段代码有什么问题？

```c
char buf[8];
void vulnerable() {
    int len = read_int_from_network();
    char *p = read_string_from_network();
    if (len > 8) {
        error("length too large: bad dog, no cookie for you!");
        return;
    }
    memcpy(buf, p, len);
}
```

这里有一个提示。`memcpy()` 的函数定义是：

```c
void *memcpy(void *dest, const void *src, size_t n);
```

而 `size_t` 的定义是：

```c
typedef unsigned int size_t;
```

你现在看出这个 bug 了吗？如果攻击者为 `len` 提供一个负值，`if` 语句不会发现任何问题，而 `memcpy()` 将带着一个负的第三个参数被执行。C 会把该负值转换为 `unsigned int`，它就会变成一个非常大的正整数。因此，`memcpy()` 会把大量内存复制到 `buf` 中，导致缓冲区溢出。

请注意，C 编译器不会对 `signed int` 和 `unsigned int` 之间的类型不匹配发出警告；它会静默地插入一个隐式转换。这类 bug 可能很难发现。上面的例子尤其棘手，因为从表面上看，程序员似乎已经应用了正确的边界检查，但这些检查是有缺陷的。

这是另一个例子。这段代码有什么问题？

```c
void vulnerable() {
    size_t len;
    char *buf;

    len = read_int_from_network();
    buf = malloc(len+5);
    read(fd, buf, len);
    ...
}
```

这段代码似乎避免了缓冲区溢出问题（确实，它比所需多分配了 5 个字节）。但是，存在一个微妙的问题：如果 `len` 太大，`len+5` 可能会回绕。例如，如果 `len = 0xFFFFFFFF`，那么在 32 位平台上，`len+5` 的值是 `4`。在这种情况下，代码分配了一个 4 字节的缓冲区，然后向其中写入远多于 4 字节的数据：这是典型的缓冲区溢出。你必须非常了解你所使用编程语言的语义，才能避免所有陷阱。

## 3.5. 差一错误漏洞

差一错误在编程中非常常见：例如，你可能不小心使用了 `<=` 而不是 `<`，或者你可能不小心让循环从 `i=0` 开始而不是从 `i=1` 开始。事实证明，即使是差一错误也可能导致危险的内存安全漏洞。

考虑一个边界检查差一的缓冲区。这意味着我们可以向大小为 `n` 的缓冲区写入 `n+1` 个字节，溢出缓冲区紧后面的那个字节（但不会超过那个字节）。

作为一个简化的玩具示例，假设可能有这样的代码：

```c
void vulnerable(void) {
    char buf[12];
    fread(buf, 13, 1, stdin); // reads 13 bytes into buf
}

int main(void) {
    vulnerable();
    return 0;
}
```

这段代码在 `buf` 末尾之后写入一个字节。这足以利用该漏洞吗？乍看之下似乎并非如此：它可以覆盖 buf 之后（“上方”）的一个字节，而这个字节恰好是 SFP 的最低有效字节。但无法覆盖存储在栈中的 RIP，因此我们目前掌握的漏洞利用技术不足以利用这样的漏洞。

尽管如此，漏洞利用仍然是可能的。令人惊讶的是，能够覆盖 SFP 的一个字节就足以让攻击者使程序执行其恶意 shellcode。细节很复杂；我们将在下面逐步分析。

粗略的直觉是，攻击者在栈上的其他地方创建一个“伪造栈帧”，然后设法迷惑代码，使其使用这个伪造栈帧而不是真实栈帧。由于栈帧包含 RIP，攻击者可以在其伪造栈帧中创建一个伪造的 RIP（指向恶意 shellcode），如果程序使用了这个伪造栈帧，它就会使用伪造的 RIP 并开始执行 shellcode。具体来说，当 `vulnerable()` 返回时，EBP 将从该 SFP 恢复，但此时 SFP 已被轻微破坏（其最低有效字节已被覆盖），因此 EBP 也受到轻微破坏，指向的位置不太正确。回想一下，EBP 有助于确定当前栈帧所在的位置。这意味着，当 `main()` 继续执行时，它会在错误的位置查找栈帧；它会将该位置的解释为栈帧的一部分，尽管该位置实际上原本是别的东西。如果我们对 SFP 做出恰到好处的修改，就可以安排 `main()` 查找 RIP 的位置（回想一下，由于 `main()` 的 EBP 已被破坏，它将在错误的位置查找）成为攻击者控制的栈的一部分，然后攻击者可以通过在该位置放入 shellcode 的地址，让程序开始执行 shellcode。

让我们进一步深入探讨。下面两张图展示了覆盖单个字节如何让你开始在内存 [^2] 中的任意地址执行指令。

<img src="https://textbook.cs161.org/assets/images/memory-safety/vulnerabilities/offbyone1.png" alt="Stack diagrams showing the exploitation of an off-by-one
vulnerability for the first return" />

**步骤 1**：这是 `vulnerable()` 正常执行时的样子。栈中有 rip（保存的 eip）、sfp（保存的 ebp）以及局部变量 `buf`。esp 寄存器指向栈底。ebp 寄存器指向栈顶的 sfp。sfp（保存的 ebp）指向前一个函数的 ebp，后者位于内存中更高的位置。rip（保存的 eip）指向代码段中的某个位置。

**步骤 2**：`vulnerable()` 中的漏洞允许攻击者覆盖 `buf` 的全部内容，以及紧跟在 `buf` 之后的一个字节，也就是紧挨在 `buf` 上方的 sfp 的最低有效字节。（记住 x86 是小端，因此最低有效字节存储在内存中的最低地址。例如，如果 sfp 是 `0x12345678`，我们就会覆盖字节 `0x78`。）如果攻击者巧妙地选择字节值，就可以改变 sfp 的最后一个字节，使 sfp 指向 `buf` 内部的某个位置

最终，在 `vulnerable()` 执行完毕后，它会返回。回想本笔记的 x86 部分：当函数返回时，它会执行以下 3 条指令：

`mov %ebp, %esp`：将 esp 寄存器改为指向 ebp 当前指向的位置。

`pop %ebp`：取出栈上的下一个值（即 esp 当前指向的位置，因为 esp 始终指向栈底），并将其放入 ebp 寄存器。将 esp 向上移动 4，以将该值从栈中删除。

`pop %eip`：取出栈上的下一个值并放入 eip 寄存器。将 esp 向上移动 4，以将该值从栈中“删除”。

正常执行时，`mov %ebp, %esp` 使 esp 指向 sfp（回想一下，在函数执行期间 ebp 始终指向 sfp）。`pop %ebp` 将栈上的下一个值（sfp）放入 ebp 寄存器（换句话说，你正在将保存的 ebp 恢复回 ebp）。`pop %eip` 将栈上的下一个值（rip，紧挨在 sfp 上方）放入 eip 寄存器（换句话说，你正在将保存的 eip 恢复回 eip）。

那么现在来看看，如果当 sfp 的最低有效字节已被覆盖时执行这同样的 3 条指令会发生什么，此时 sfp 会错误地指向缓冲区内部。

**步骤 3**：`mov %ebp, %esp`：esp 现在指向 ebp 所指向的位置，即指向伪造的 sfp。

**步骤 4**：`pop %ebp`：取出栈上的下一个值，即伪造的 sfp，并将其放入 ebp 寄存器。现在 ebp 指向缓冲区内部。

**步骤 5**：`pop %eip`：取出栈上的下一个值，即 rip，并将其放入 eip 寄存器。由于我们没有恶意修改 rip，旧的 eip 被正确恢复，执行返回到 `main()`。

在第 5 步之后，几乎一切都像没有发生攻击一样——只不过 ebp 现在指向缓冲区内部。这很合理：我们只更改了 sfp（保存的 ebp），因此当 ebp 被恢复时，它将指向伪造的 sfp 所指向的位置（缓冲区内部）。

这个漏洞利用的关键洞见是，一次函数返回还不够。然而，最终如果发生第二次函数返回，它将允许我们开始在任意位置执行指令。在上面的代码示例中，当 `main()` 返回时，现在攻击者的 shellcode 会被执行。让我们再次走一遍同样的 3 条指令，但这次 ebp 错误地指向缓冲区内部。

<img src="https://textbook.cs161.org/assets/images/memory-safety/vulnerabilities/offbyone2.png" alt="Stack diagrams showing the exploitation of an off-by-one
vulnerability for the second return" />

**第 6 步**：`mov %ebp, %esp`：esp 现在指向 ebp 所指向的位置，也就是缓冲区内部。在正常执行的这一点上，ebp 和 esp 都认为它们指向 sfp。

**第 7 步**：`pop %ebp`：取栈上的下一个值（程序认为它是 `main()` 的 sfp，但实际上它是缓冲区内部某个由攻击者控制的值），并将其放入 ebp 寄存器。这里的问号表示，尽管攻击者控制着放入 ebp 寄存器的内容，我们并不关心该值实际上是什么。

**第 8 步**：`pop %eip`：取栈上的下一个值（程序认为它是 `main()` 的 rip，但实际上它是缓冲区内部某个由攻击者控制的值），并将其放入 eip 寄存器。这里就是你放置 shellcode 地址的地方，因为你控制着 `buf` 中的值，而程序正从 `buf` 中取出一个地址并跳转到那里执行指令。

在第 8 步中，请注意，从伪造的 sfp 所指向的位置到你应当放置 shellcode 地址的位置之间存在 4 的偏移量。这是因为伪造的 sfp 指向的位置是程序最终会尝试将其解释为 sfp 的位置，但我们关心的是程序最终会尝试将其解释为 rip 的位置（该位置高 4 个字节）。

另外，请注意，仅仅把 shellcode 放在伪造的 sfp 所指向位置上方 4 个字节处是不够的。你需要在那里放入 shellcode 的地址，因为程序会把那部分内存解释为 rip。

最终，这表明即使是一个 off-by-one 错误——它可能看起来相当微小且无害——仍然可以让攻击者控制程序并执行恶意代码。确保代码内存安全很棘手，需要避免哪怕很小的错误。

## 3.6. 其他内存安全漏洞

缓冲区溢出、格式化字符串漏洞以及上面的其他示例都是_内存安全_缺陷的例子：攻击者可以读取或写入超出内存区域有效范围的情况。内存安全违规的其他例子包括使用悬空指针（指向已释放且不再有效的内存区域的指针）和双重释放缺陷（动态分配的对象被显式释放多次）。

“释放后使用”（use-after-free）缺陷，即内存中的对象或结构被解除分配（释放）后仍被使用，是特别有吸引力的漏洞利用目标。利用这些漏洞通常涉及攻击者触发创建两个独立对象，而由于第一个对象上的释放后使用，这两个对象实际上共享同一块内存。攻击者现在可以使用第二个对象来操纵对第一个对象的解释。

C++ vtable 指针是_堆溢出_的经典示例。在 C++ 中，程序员可以在堆上声明一个对象。存储一个对象需要存储一个 _vtable 指针_，即指向指针数组的指针。数组中的每个指针包含该对象某个方法的地址。对象的实例变量直接存储在 vtable 指针上方。

<img src="https://textbook.cs161.org/assets/images/memory-safety/vulnerabilities/vtable.png" alt="A diagram of a C++ object allocated in the heap, with its instance variables above its vtable" width="60%" />

如果程序员未能正确检查边界，攻击者就可以使对象 `x` 的某个实例变量溢出。如果内存中在 `x` 上方还有另一个对象，比如本图中的对象 `y`，那么攻击者就可以覆盖那个对象的 vtable 指针。

攻击者可以用内存中某处由攻击者控制的缓冲区的地址覆盖 vtable 指针。在这个缓冲区中，攻击者可以写入某段恶意代码的地址。现在，当程序调用对象 `y` 上的方法时，它会尝试在 `y` 的 vtable 中查找该方法代码的地址。然而，`y` 的 vtable 指针已被覆盖为指向攻击者控制的内存，并且攻击者已在该内存位置写入了某段恶意代码的地址。这会导致程序开始执行攻击者的恶意代码。

这种注入方法与栈破坏（stack smashing）非常相似，攻击者会覆盖 rip，使其指向某些恶意代码。然而，覆盖 C++ vtable 需要覆盖一个指向指针的指针。

## 历年考题

这里我们整理了一份涵盖内存安全漏洞的历年考题列表。

- [2024 年春季期末第 3 题：人人都爱 PIE](https://assets.cs161.org/exams/sp24/sp24final.pdf#page=4)
- [2024 年春季期末第 4 题：破解 Bot](https://assets.cs161.org/exams/sp24/sp24final.pdf#page=6)
- [2024 年春季期中第 3 题：不过是擦伤](https://assets.cs161.org/exams/sp24/sp24mt.pdf#page=4)
- [2024 年春季期中第 4 题：我把这段 shellcode 锯成两半！](https://assets.cs161.org/exams/sp24/sp24mt.pdf#page=7)
- [2023 年秋季期末第 3 题：exec](https://assets.cs161.org/exams/fa23/fa23final.pdf#page=4)
- [2023 年秋季期末第 4 题：来龙去脉](https://assets.cs161.org/exams/fa23/fa23final.pdf#page=6)
- [2023 年秋季期中第 3 题：返校](https://assets.cs161.org/exams/fa23/fa23mt.pdf#page=4)
- [2023 年秋季期中第 4 题：禁用指令](https://assets.cs161.org/exams/fa23/fa23mt.pdf#page=7)
- [2023 年夏季期末第 3 题：来自 EvanBot 的信](https://assets.cs161.org/exams/su23/su23final.pdf#page=4)
- [2023 年夏季期末第 4 题：最后一舞](https://assets.cs161.org/exams/su23/su23final.pdf#page=5)
- [2023 年夏季期中第 3 题：穿越安全宇宙](https://assets.cs161.org/exams/su23/su23mt.pdf#page=4)
- [2023 年夏季期中第 4 题：点心时间](https://assets.cs161.org/exams/su23/su23mt.pdf#page=6)
- [2023 年春季期末第 3 题：毫无疑问](https://assets.cs161.org/exams/sp23/sp23final.pdf#page=4)
- [2023 年春季期末第 4 题：Andor，还是 XOR？](https://assets.cs161.org/exams/sp23/sp23final.pdf#page=6)
- [2023 年春季期中第 6 题：没有烤盘的蛋糕](https://assets.cs161.org/exams/sp23/sp23mt.pdf#page=12)
- [2023 年春季期中第 7 题：情人节](https://assets.cs161.org/exams/sp23/sp23mt.pdf#page=14)

内存安全漏洞题目中有很大一部分是识别代码中存在哪种类型的漏洞。不过，如果你想练习某一特定类型的题目，可以随意切换下面的选项。请使用上面的链接。

<details>
    <summary>缓冲区溢出</summary>

- <a href="https://assets.cs161.org/exams/fa23/fa23mt.pdf#page=7">2023 年秋季期中第 4 题：禁用指令</a><br>
- 涉及栈金丝雀（canary）：<a href="https://assets.cs161.org/exams/sp23/sp23final.pdf#page=6">2023 年春季期末第 4 题：Andor，还是 XOR？</a><br>
- 涉及 ASLR：<a href="https://assets.cs161.org/exams/sp23/sp23mt.pdf#page=14">2023 年春季期中第 7 题：情人节</a>
</details>

<details>
    <summary>格式化字符串漏洞</summary>

- <a href="https://assets.cs161.org/exams/sp24/sp24mt.pdf#page=7">2024 年春季期中第 4 题：我把这段 shellcode 锯成两半！</a><br>
- <a href="https://assets.cs161.org/exams/su23/su23mt.pdf#page=6">2023 年夏季期中第 4 题：点心时间</a><br>
- <a href="https://assets.cs161.org/exams/sp23/sp23mt.pdf#page=12">2023 年春季期中第 6 题：没有烤盘的蛋糕</a>
</details>

<details>
    <summary>整数转换漏洞</summary>
    
- <a href="https://assets.cs161.org/exams/sp24/sp24mt.pdf#page=4">2024 年春季期中第 3 题：不过是擦伤</a><br>
- <a href="https://assets.cs161.org/exams/su23/su23final.pdf#page=4">2023 年夏季期末第 3 题：来自 EvanBot 的信</a>
</details>

<details>
    <summary>差一漏洞</summary>

- <a href="https://assets.cs161.org/exams/sp24/sp24final.pdf#page=4">2024 年春季期末考试第 3 题：人人都爱 PIE</a><br>
- <a href="https://assets.cs161.org/exams/fa23/fa23final.pdf#page=6">2023 年秋季期末考试第 4 题：来龙去脉</a><br>
- <a href="https://assets.cs161.org/exams/fa23/fa23mt.pdf#page=4">2023 年秋季期中考试第 3 题：返校节</a><br>
- <a href="https://assets.cs161.org/exams/su23/su23mt.pdf#page=4">2023 年夏季期中考试第 3 题：穿越安全宇宙</a>
</details>

<details>
    <summary>其他漏洞</summary>

- <a href="https://assets.cs161.org/exams/sp24/sp24final.pdf#page=6">释放后使用：2024 年春季期末考试第 4 题：击破 Bot</a><br>
- <a href="https://assets.cs161.org/exams/su23/su23final.pdf#page=5">2023 年夏季期末考试第 4 题：最后一舞</a>
</details>

[^1]: 你有时会看到它的变体，比如 pwned、0wned、ownzored 等。

[^2]: 这些图受到 [“ASLR Smack & Laugh Reference”，作者 Tilo Müller](http://www.icir.org/matthias/cs161-sp13/aslr-bypass.pdf) 第 10 节的启发。
