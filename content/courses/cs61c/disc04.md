# 讨论 4：RISC-V — 工作表（节选）

> 本页节选自 UC Berkeley CS61C（2026 年秋季）Discussion 4 官方材料，由 HINA Association 转录供站内学习使用：包含带官方答案的 precheck，以及官方工作表的指南。完整的官方 PDF（工作表、precheck 和解答）可从本条目链接获取。© UC Berkeley CS61C 课程团队；仅限本校内部非商业学习使用。本页中文翻译由机器辅助完成；如有任何出入，以英文原文为准。此处代码片段、表格和内存图的格式已简化——请以本条目链接的官方 PDF 为准。

## 工作表 — RISC-V（官方）

本次讨论的官方 precheck PDF 仅为阅读材料（RISC-V 指令表，无题目），因此本页改为从官方工作表中选取题目，并附上官方解答。

**1.1** 假设内存中有一个数组，包含 int *arr = {1,2,3,4,5,6,0}。设寄存器 s0 保存 arr 中索引 0 处元素的地址。你可以假设整数为四字节，且我们的值是字对齐的。以下 RISC-V 代码片段分别做什么？假设所有指令都在同一上下文中依次执行。(a) lw t0, 12(s0) (b) sw t0 16(s0) (c) slli t1, t0, 2 add t2, s0, t1 lw t3, 0(t2) addi t3, t3, 1 sw t3, 0(t2) (d) lw t0, 0(s0) xori t0, t0, 0xFFF addi t0, t0, 1 2 迷失在翻译中

<details><summary>官方答案</summary>

1.1 假设内存中有一个数组，包含 int *arr = {1,2,3,4,5,6,0}。设寄存器 s0 保存 arr 中索引 0 处元素的地址。你可以假设整数为四字节，且我们的值是字对齐的。以下 RISC-V 代码片段分别做什么？假设所有指令都在同一上下文中依次执行。(a) lw t0, 12(s0) 将 t0 设为 arr[3] (b) sw t0 16(s0) 将 t0 存入 arr[4] (c) slli t1, t0, 2 add t2, s0, t1 lw t3, 0(t2) addi t3, t3, 1 sw t3, 0(t2) 将 arr[4] 加 1。第 1 行设置 t1 = 16 第 2 行将其加到 s0，使其现在指向 arr[4] 第 3–5 行加载 arr[4] 处的值，加一，然后存回 (d) lw t0, 0(s0) xori t0, t0, 0xFFF addi t0, t0,

</details>

**2.1** 在 C 和 RISC-V 之间逐字翻译代码。代码上方的注释指明了用于存储变量的寄存器。C RISC-V // s0 -> a // s1 -> b // s2 -> c // s3 -> z int a = 4, b = 5, c = 6; int z = a + b + c + 10; // int *p = intArr; // s0 -> p; // s1 -> a; *p = 0; int a = 2; p[1] = p[a] = a; // s0 -> a, // s1 -> b int a = 5; int b = 10; if (a + a == b) { a = 0; } else { b = a - 1; } // Compute s1 = 2^30 int s0 = 0; int s1 = 1; for (; s0 != 30; s0 += 1) { s1 *= 2; } // s0 -> n // s1 -> sum for (int sum = 0; n > 0; n--) { sum += n; } 3 RISC-V 内存访问 对于 Q3.1 – Q3.2，请使用指令和内存来判断代码做了什么。回想一下，RISC-V 是小端序且按字节寻址。对于任何未知指令，请使用 CS 61C 参考卡！

<details><summary>官方答案</summary>

2.1 在 C 和 RISC-V 之间逐字翻译代码。代码上方的注释指明了用于存储变量的寄存器。C RISC-V // s0 -> a addi s0, x0, 4 // s1 -> b addi s1, x0, 5 // s2 -> c addi s2, x0, 6 // s3 -> z add s3, s0, s1 int a = 4, b = 5, c = 6; add s3, s3, s2 int z = a + b + c + 10; addi s3, s3, 10 // int *p = intArr; sw x0, 0(s0) // s0 -> p; addi s1, x0, 2 // s1 -> a; sw s1, 4(s0) *p = 0; slli t0, s1, 2 int a = 2; add t0, t0, s0 p[1] = p[a] = a; sw s1, 0(t0) // s0 -> a, start: // s1 -> b addi s0, x0, 5 int a = 5; addi s1, x0, 10 int b = 10; add t0, s0, s0 if (a + a == b) { bne t0, s1, else a = 0; add s0, x0, x0 } else { jal x0, exit b = a - 1; else: } addi s1, s0, -1 exit: ... // Compute s1 = 2^30 start: int s0 = 0; addi s0, x0, 0 int s1 = 1; addi s1, x0, 1 for (; s0 != 30; s0 += 1) { addi t0, x0, 30 s1 *= 2; loop: } beq s0, t0, exit slli s1, s1, 1 addi s0, s0, 1 jal x0, loop exit: ... C RISC-V // s0 -> n start: // s1 -> sum addi s1, x0, 0 for (int sum = 0; n …（完整推理见官方 solutions PDF）

</details>

**3.1** 填写寄存器，填入代码执行完毕后它们所包含的值。 li t0 0x00FF0000 t0 0xFFFFFFFF lw t1 0(t0) ... addi t0 t0 4 t1 0x00FF0004 0x000C561C lh t2 2(t0) lw s0 0(t1) 0x00FF0000 36 t2 lb s1 3(t2) ... s0 0x00000036 0xFDFDFDFD ... s1 0x00000024 0xDEADB33F ... 0x0000000C 0xC5161C00 ... 0x00000000

<details><summary>官方答案</summary>

3.1 填写寄存器，填入代码执行完毕后它们所包含的值。 li t0 0x00FF0000 t0 0x00FF0004 0xFFFFFFFF lw t1 0(t0) ... addi t0 t0 4 t1 36 0x00FF0004 0x000C561C lh t2 2(t0) lw s0 0(t1) 0x00FF0000 36 t2 0x0000000C lb s1 3(t2) ... s0 0xDEADB33F 0x00000036 0xFDFDFDFD ... s1 0xFFFFFFC5 0x00000024 0xDEADB33F ... 0x0000000C 0xC5161C00 ... 0x00000000 • t0：第 3 行将初始地址加 4。 • t1：第 2 行从地址 0x00FF0000 加载 4 字节字。 • t2：第 4 行从地址 0x00FF0004 + 2 = 0x00FF0006 开始加载两个字节。这返回 0x000C，符号扩展为 0x0000000C。 • s0：第 5 行加载从地址 36 = 0x24 开始的字，即 0xDEADB33F。 • s1：第 6 行加载地址 0xC 处 4 字节字的起始 MSB。该值为 0xC5，符号扩展为 0xFFFFFFC5。

</details>

**3.2** 填写内存示意图和 t3 寄存器，填入代码执行完毕后其中包含的值。程序开始执行时 t0、t1 和 t2 寄存器中的值已提供给你。假设所有内存在初始时都为零。 sw t0 0(t1) t0 0xABADCAF8 0xFFFFFFFF 0x00000000 addi t0 t0 4 ... sh t1 2(t0) t1 0xF0120504 0xF0120504 sh t2 0(t0) lw t3 0(t1) ... t2 0xBEEFDAB0 sb t1 1(t3) 0xBEEFDAB0 sb t2 3(t3) ... t3 0xABADCAFC 0xABADCAF8 ... 0x00000000 0x00000000

<details><summary>官方答案</summary>

3.2 填写内存示意图和 t3 寄存器，填入代码执行完毕后其中包含的值。程序开始执行时 t0、t1 和 t2 寄存器中的值已提供给你。假设所有内存在初始时都为零。 sw t0 0(t1) t0 0xABADCAF8 0xFFFFFFFF 0x00000000 addi t0 t0 4 ... sh t1 2(t0) t1 0xF0120504 0xF0120504 0xABADCAF8 sh t2 0(t0) lw t3 0(t1) ... t2 0xBEEFDAB0 sb t1 1(t3) 0xBEEFDAB0 0x00000000 sb t2 3(t3) ... t3 0xABADCAF8 0xABADCAFC 0x0504DAB0 0xABADCAF8 0xB0000400 ... 0x00000000 0x00000000

</details>

## 完整练习表

完整练习表将 C 循环和函数转换为 RISC-V，再转换回来，然后要求你跟踪寄存器值。请保持官方 Reference Card 打开；解答展示了惯用的寄存器用法。

先做预检查，不要展开答案，然后根据本条目链接的官方 PDF（练习表 + 解答）完成练习表。本条目中的站内练习题会以交互方式重新测试相同的要点。