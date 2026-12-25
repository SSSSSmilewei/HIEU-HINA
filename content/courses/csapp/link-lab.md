> 本页由海纳协会依据 CMU 15-213 官方实验讲义（csapp.cs.cmu.edu/3e/labs.html）编写，用于站内双语教学；实验版权归原课程组所有，仅限本校非商业学习交流使用。

## 实验说明：亲手解析 ELF

链接器把一堆 `.o` 文件拼成一个可执行文件，靠的是一种双方都懂的数据格式——ELF（Executable and Linkable Format，可执行可链接格式）。平时我们用 `readelf`、`objdump` 这些工具查看它，但工具内部做的事并不神秘：ELF 就是一份按字节偏移组织起来的表格。本实验把工具收走：不许调用任何现成的 ELF 解析库，你要用 C 亲手把一个给定 ELF64 文件的文件头、节表（section header table）和符号表（symbol table）解析出来，并按标准格式打印 dump。做完之后，`readelf -S`、`readelf -s` 的每一列输出你都知道来自文件的哪个字节。它是第 13 讲（链接）的配套实验，也是全课程里少数「读文件格式」的实验——格式解析是系统编程的基本功，配置文件、目标码、镜像格式都是同一套思路。

站内判题：只读头文件 `elf_hiana.h` 给出 `Elf64_Ehdr`、`Elf64_Shdr`、`Elf64_Sym` 三个结构体定义，你需要在 `symtab.c` 中实现六个待实现函数；判题驱动 `test_symtab_hiana.c` 链接你的实现，内置一个真实的可重定位目标文件 `sample.elf`（运行时现场写入工作目录），把你的解析输出与标准 dump 逐字节比对。你只需要按偏移取字段——所以这一题的难度不在算法，在于对「文件里的偏移」与「内存里的指针」这两件事建立精确的手感。

所谓「标准 dump」，就是把 `sample.elf` 的解析结果按固定格式排成人类可读的列表：先打印节数与每节一行（编号、名字、大小、偏移），再打印符号数与每个符号一行（编号、名字、值、大小）。你的六个函数负责把原始字节解析成这些指针与计数，driver 负责排版与逐字节比对——分工让每一层都可独立排错。本页描述的函数职责与约定如与站内题面有出入，以题面为准；判题不关心你内部怎么组织代码，只看六个函数的返回。

### 一、你要实现什么

`symtab.c` 中的六个函数按职责拆分，覆盖节表与符号表两条索引链：

- `elf_num_sections`：读取 ELF 头的 `e_shnum`，返回节表项数。
- `elf_section`：按 `e_shoff + i * e_shentsize` 定位并返回第 $i$ 个节表项（`Elf64_Shdr *`）。
- `elf_section_name`：通过 `e_shstrndx` 定位 `.shstrtab`，再按该节的 `sh_name` 偏移返回节名字符串。
- `elf_num_symbols`、`elf_symbol`、`elf_symbol_name`：扫描节表找到 `sh_type == 2`（`SHT_SYMTAB`）的符号表节，按 `sh_size / sh_entsize` 计算符号条数、按索引返回第 $i$ 个符号项（`Elf64_Sym *`），并通过该节的 `sh_link` 定位 `.strtab` 再按 `st_name` 返回符号名。

具体的函数原型以站内只读头文件 `elf_hiana.h` 和 `symtab.c` 起始代码为准，「读文件头 → 定位节表 → 索引出节名 → 定位符号表并遍历符号与符号名」这条链路不变。判题时 driver 依次调用这六个函数，把你返回的信息拼成标准 dump 输出。

强烈建议动笔前先「偷看答案」：在本地（或任何 Linux 环境）对一个真实的可执行文件跑 `readelf -h`，把输出和本实验要做的事对上号。重点看这几行：

```text
ELF Header:
  Magic:   7f 45 4c 46 02 01 01 00 00 00 00 00 00 00 00 00
  Class:                             ELF64
  ...
  Start of section headers:          4128 (bytes into file)
  Number of section headers:         31
  Section header string table index: 30
```

三行输出分别对应你要读的 `e_shoff`、`e_shnum`、`e_shstrndx`——也就是说，本实验等于让你写一个只覆盖 `readelf -h` 关键行、再加 `readelf -S` 与 `readelf -s` 名字列的迷你版。用 `readelf -S` 再看一眼节表，你会看到每节的名字、类型、偏移、大小——那就是你的 dump 的目标长相。

### 二、ELF 文件长什么样

先在脑子里装一张全局地图。ELF64 文件从上到下大致是这几块（字节偏移从 0 开始）：

```text
0x0      +----------------------+
         | Elf64_Ehdr           |  file header: 64 bytes
         +----------------------+
         | program headers     |  (for loading; not needed here)
         | sections' content   |  .text, .rodata, .data, ...
         +----------------------+
e_shoff  | Elf64_Shdr[0]        |  section header table
e_shoff  | Elf64_Shdr[1]        |
         | ...                  |  e_shnum entries
         +----------------------+
         | .shstrtab content    |  section-name strings
         | .symtab (Elf64_Sym[]) |  symbol entries
         | .strtab content      |  symbol-name strings
         +----------------------+
```

两件最重要的事都在图里：其一，文件头通过 `e_shoff`（节表偏移）和 `e_shnum`（节表项数）告诉你节表在哪、有几项；其二，「名字」从来不直接存在表项里——节名和符号名都躺在单独的字符串表（`.shstrtab` 和 `.strtab`）里，表项里只存一个偏移。这就是 ELF 省 space 的招数，也是这个实验要你亲手实现的核心机制。

### 三、文件头：入口三件事

文件头（`Elf64_Ehdr`）占文件开头 64 字节，你要用到的字段只有四个半：

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `e_ident[16]` | 字节 | 开头 16 字节：前 4 字节是魔数 `7f 45 4c 46`（elf），后面是类别（64 位）、字节序、版本 |
| `e_shoff` | `Elf64_Off`（8 字节） | 节表在文件中的字节偏移——是「偏移」，不是指针 |
| `e_shnum` | `Elf64_Half`（2 字节） | 节表项的个数 |
| `e_shstrndx` | `Elf64_Half`（2 字节） | 节名字符串表所在节的「索引」——它本身是节表数组的下标 |

校验逻辑很朴素：前 4 字节不等于 `\x7fELF` 就直接判非法。写结构体字段时不用背偏移——头文件里的结构体定义就是布局本身，你从文件缓冲区的起始位置读入一个 `Elf64_Ehdr`，剩下的交给 C 的字段访问。

把 `e_ident` 的 16 字节拆开看一眼，对 ELF 文件头的识别就有谱了：第 0–3 字节是魔数（`0x7f` 加上 `ELF` 三个字母），第 4 字节标类别（1 表示 32 位、2 表示 64 位），第 5 字节标字节序（1 表示小端），第 6 字节是版本，再往后是补齐与 OS 标识。写通用 ELF 解析器时至少要校验前 4 字节魔数和第 4 字节类别；站内本题给定的是合法的 64 位小端目标文件 `sample.elf`，重点练的是按偏移索引节表与符号表，但养成先看清 `e_ident` 布局的习惯很有用。

头文件里还有一批字段本实验用不着——`e_type`（文件类型）、`e_entry`（入口地址）、`e_phoff`/`e_phnum`（程序头表，那是加载器视角的东西）……全都可以先忽略。判题 dump 不要求它们，但建议你顺手读一遍定义、知道每个字段是给谁看的，这能加深「一张文件、两个视角」的理解。

### 四、节表与节名

从 `e_shoff` 处开始是连续 `e_shnum` 个 `Elf64_Shdr`（每个 64 字节），像数组一样排开。本题用到的字段：

| 字段 | 含义 |
| --- | --- |
| `sh_name` | 节名在 `.shstrtab` 中的字节偏移 |
| `sh_type` | 节的类型（`SHT_SYMTAB = 2` 是符号表，`SHT_STRTAB = 3` 是字符串表） |
| `sh_offset` / `sh_size` | 本节内容在文件中的偏移与长度 |
| `sh_link` | 指向关联节的索引（符号表用它指向配套的字符串表） |
| `sh_entsize` | 表项大小——符号表按它步进 |

取节名的流程：先取节表第 `e_shstrndx` 项——它是 `.shstrtab` 这个节的节表项，从它的 `sh_offset`/`sh_size` 得到字符串表在文件里的位置；之后任何一节的节名 = 「`.shstrtab` 起点 + 该节 `sh_name`」处的 C 字符串。用代码说话：

```c
/* buf: the whole file in memory; shdr: the section table */
const char *shstrtab = (const char *)(buf + shdr[ehdr.e_shstrndx].sh_offset);
/* name of section i: */
const char *name = shstrtab + shdr[i].sh_name;   /* a C string ends with \0 */
```

注意两个「是索引不是偏移」的陷阱：`e_shstrndx` 是节表数组的下标，要先取那一项、再从那一项里读 `sh_offset`；`sh_name` 是 `.shstrtab` 里的偏移，两者差着一层间接。把这两层分开想，这题就错不了。

### 五、符号表：链接的真正主角

第 13 讲讲过：链接的本质是符号解析。符号表 `.symtab` 里躺着每个函数、每个全局变量一行记录，每行一个 `Elf64_Sym`（24 字节）。找到它不靠名字——靠类型：遍历节表，找到 `sh_type == SHT_SYMTAB`（值为 2）的那节。它的 `sh_link` 指向配套字符串表 `.strtab` 的节索引（别假设 `.strtab` 紧跟在后面，永远走 `sh_link`）；它的 `sh_size / sh_entsize` 就是符号的条数，按 `sh_entsize` 步进逐个取。关键字段：

| 字段 | 含义 |
| --- | --- |
| `st_name` | 符号名在 `.strtab` 中的字节偏移 |
| `st_info` | 一字节两半：高 4 位绑定（`LOCAL = 0`、`GLOBAL = 1`、`WEAK = 2`），低 4 位类型（函数、对象等） |
| `st_value` | 符号的地址或偏移（可执行文件里是虚拟地址，重定位文件里是节内偏移） |
| `st_size` | 符号指向内容的大小 |

取绑定和类型用位运算拆开 `st_info` 即可，不需要库宏：绑定 = `st_info >> 4`，类型 = `st_info & 0xf`。遍历骨架：

```c
for (off = 0; off + sh_entsize <= sh_size; off += sh_entsize) {
    const Elf64_Sym *sym = (const Elf64_Sym *)(buf + symtab_off + off);
    /* sym->st_name: offset into .strtab for the name
       sym->st_info >> 4: binding;  sym->st_info & 0xf: type
       sym->st_value / st_size: value and size columns        */
}
```

把 `Elf64_Sym` 的 24 字节铺开看更直观：

```text
Elf64_Sym (24 bytes)
+---------+---------+---------------------+---------+
| st_name | st_info | (unused)            | st_shndx|
| 4 bytes | 1 byte  | (1+2) bytes         | 2 bytes |
+---------+---------+---------------------+---------+
| st_value                        | st_size            |
| 8 bytes                         | 8 bytes            |
+---------------------------------+-------------------+
```

还有一个没进必做清单但值得看一眼的字段：`st_shndx`——符号「住在哪个节」的索引（2 字节），特殊的 `SHN_UNDEF = 0` 表示「本文件未定义、等着链接时从别的文件找」；`SHN_ABS` 表示绝对符号。看到 `UND` 就想起链接错误「undefined reference」，这就是它的源头。

还有两个约定俗成值得知道：符号表第 0 项永远是「空符号」（名字为空串，全 0），dump 时照抄不误；字符串表开头的第 0 字节永远是空字节，所以 `st_name = 0` 的符号名就是空串——这不是错误，是设计。

### 六、站内判题

判题驱动 `test_symtab_hiana.c` 编译时链接你的 `symtab.c`，在工作目录写出内置的真实可重定位目标文件 `sample.elf`（共 15 个节、9 个符号，包含 `.text`、`.data`、`.bss`、`.rodata`、`.symtab`、`.strtab`、`.shstrtab` 等常见节），依次调用你实现的六个函数，把输出与标准 dump 做逐字节比对（当前为 1 个公开用例，没有隐藏用例）。

推荐的推进顺序：

1. 先实现 `elf_num_sections` 与 `elf_section`，核对节数是否为 15、各节的 `sh_size` 与 `sh_offset` 是否合理。
2. 再实现 `elf_section_name`，通过 `e_shstrndx` 找到 `.shstrtab`，把全部节名打印出来与预期对照。
3. 接着实现 `elf_num_symbols` 与 `elf_symbol`，扫描节表找到 `sh_type == 2`（`SHT_SYMTAB`）的节并按 `sh_entsize` 步进。
4. 最后实现 `elf_symbol_name`，通过符号表节的 `sh_link` 定位 `.strtab` 并取出符号名。
5. 四个阶段逐步验证，出问题时范围就缩小在当前函数内。

### 七、调试技巧

这一题的 bug 十有八九是「读到了错误的字节」。三个排错习惯能救命：

- 每一层都打印中间量：拿到 `buf` 先打印 `e_shoff`、`e_shnum`、`e_shstrndx` 的数值，与 `readelf -h` 对照；三行对了再往下走。
- 用 `od -Ax -tx1z file` 看原始字节，把 hexdump 与你结构体里的字段逐个对上——魔数、类别字节、`e_shoff` 的八字节都能亲眼看到。
- 把「取名字」单独测：写完 shstrtab 索引逻辑后，先打印全部节名与 `readelf -S` 对照，全部一致后再碰符号表——分阶段验证，别一次写完才调。这个实验没有算法难点，把节奏放慢反而最快。

另一个思路是「反向学习」：在本地找别的 `.o` 文件或故意改坏某个偏移再喂给自己的测试程序——崩溃或输出异常的位置会准确暴露你的代码哪层假设不成立。

### 八、常见坑

- 把偏移当指针用：`buf + e_shoff` 才是节表首地址，直接解引用 `e_shoff` 会段错误。所有字段拿来做指针前都要先加 `buf`。
- 两层间接搞混：`e_shstrndx` 是节表下标、`sh_name` 是字符串表偏移，两者都差「一次跳转」才到目标。
- 假设 `.strtab` 紧跟 `.symtab`：必须读 `sh_link`，位置没有约定。
- 用 `sizeof(Elf64_Sym)` 步进而不用 `sh_entsize`：两者当前相等，但判题按 `sh_entsize` 的语义走，养成读字段的习惯。
- 忘了文件用二进制模式打开（Windows 上文本模式会改写字节；Linux 也请统一 `"rb"` 表达意图）。
- 第 0 个符号、第 0 个节名输出为空就以为是自己 bug，其实那是规范规定的空串。
- 结构体对齐想当然：直接用题给定义，不要自己重排字段、也不要 `#pragma pack`——按平台 ABI 来，题给定义就是对的。
- mag数只查了前 3 字节（`elf`），忘了最前面的 `0x7f`。
- 输出格式：空格对不齐、少打一列、十进制与十六进制混用——判题是逐字节比对，先抄标准 dump 的样子。
- `readelf` 里节表下标从 0 数起，但名字列的字符串表偏移从 1 数起才有内容——两套坐标系搞混会差一格。
- 在 32 位机器或用 32 位编译选项编出了 `Elf32_*` 的尺寸直觉：本实验固定 ELF64，结构体尺寸 64/64/24，动手前先打印 `sizeof` 验证。

### 九、把表放回链接的语境

为了不让实验沦为「取偏移练习」，把三张表放回第 13 讲的故事里：编译器为每个 `.c` 编译出 `.o`，每个 `.o` 都带着自己的 `.symtab`——里面是本文件定义的符号（给出去的）和引用的外部符号（要进来的，标记为 `UND`）。静态链接器做符号解析时，干的就是把各文件 `.symtab` 里的 `UND` 与别的文件里的 `GLOBAL` 定义配对；强弱规则（`WEAK` 让位给 `GLOBAL`、多重强定义报错）正对应你 dump 出来的绑定那一列。所以「看懂符号表」不只是会数偏移，而是能回答：这个文件引用了谁的函数？谁在定义？

再看节表：重定位是链接的后半步——链接器把各文件的代码节合并成最终的 `.text`、把数据合并成 `.data`，这离不开每个节表项里的 `sh_offset`/`sh_size`/对齐信息；你 dump 出的「符号的值」在 `.o` 里还是节内偏移，链接完成后才变成运行时虚拟地址。亲手解析一遍之后，`nm`、`objdump -t` 的输出你都能逐列认领；遇到「undefined reference to ...」的链接错误，你脑中出现的也不再是黑盒报错，而是一张没有配上对的符号表。

如果想再走远一点：系统头文件 `/usr/include/elf.h` 是所有常量取值的权威出处（`man elf` 可查整体说明），你的起始头文件正是它的子集；拿一个有动态链接的程序研究 `.dynsym`/`.dynstr`（动态符号表，加载器在运行时用的那张）与本实验的 `.symtab` 的差异，就能讲清楚「静态链接视图」与「执行视图」为什么是两套表。

### 十、自查清单

- 对 `sample.elf`，你的 dump 与标准输出逐行一致（包括空名字和第 0 项）。
- 你能画出「buf → Ehdr → Shdr[] → shstrtab → 名字」的指针链，并用三种颜色的笔画出来。
- 你的代码里没有任何对文件布局的硬编码偏移（如「`.symtab` 大概在 0x300」这类猜测）。
- 所有节都找得到名字，包括 `.shstrtab` 自己。
- 试过用本地编译出的另一个 `.o` 文件（甚至 `.shstrtab` 位置不同的文件）跑一遍，确认代码完全依靠头字段与 `sh_link` 而非写死下标。
- 确认六个函数（`elf_num_sections`、`elf_section`、`elf_section_name`、`elf_num_symbols`、`elf_symbol`、`elf_symbol_name`）各自边界条件清晰。
- 试过用一个真实系统的 `/bin/true`（或任何小可执行文件）跑自己的实现，没崩、输出结构合理。
- 代码里没有任何 `readelf`、`libelf`、`elfutils` 的调用——判题器会静态扫描。

做完这个实验，回头看第 13 讲里「符号解析」「重定位」的幻灯片会顺畅很多——那些概念操作的正是你刚刚亲手摸过的这几张表。官方讲义在第 13 讲幻灯片（见条目资源区）；想继续深入，可以给本实验加一个自己的「迷你 readelf」前端：把你解析出的信息按人类可读的格式排版打印。
