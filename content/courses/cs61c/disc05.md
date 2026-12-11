# 讨论 5：RISC-V 调用约定 — 工作表（节选）

> 本页节选自 UC Berkeley CS61C（2026 秋季）讨论 5 的官方材料，由 HINA Association 转录供站内学习：包含预检及官方答案，以及官方工作表指南。完整官方 PDF（工作表、预检和解答）可从本条目链接获取。© UC Berkeley CS61C 课程团队；仅供本校内部非商业学习使用。本页中文翻译为机器辅助；如有出入，以英文原文为准。此处简化了代码片段、表格和内存图的格式——请以本条目链接的官方 PDF 为准。

## 预检 — RISC-V 调用约定（官方）

**1.1** 调用一个函数并让该函数返回后，t 寄存器可能在函数执行期间被改变，而 a 寄存器不能。

<details><summary>官方答案</summary>

**错误。** a0 和 a1 寄存器常用于存储函数的返回值，因此函数可以在返回前将其值设置为其返回值。

</details>

**1.2** 为了在函数中使用保存寄存器（s0-s11），我们必须在用它们之前保存其值，并在返回前恢复其值。

<details><summary>官方答案</summary>

**正确。** 保存寄存器是被调用者保存的，因此我们必须在函数开头和结尾保存并恢复它们。这通常通过称为“函数序言”和“函数尾声”的有组织代码块来完成。

</details>

**1.3** 栈只应在函数的开头和结尾操作，也就是临时保存被调用者保存寄存器的地方。 2 调用约定 让我们回顾一下我们为 RISC-V 中每种寄存器赋予的特殊含义。 寄存器 约定 保存者 x0 存储零 N/A sp 存储栈指针 被调用者 ra 存储返回地址 调用者 a0 - a7 存储参数和返回值 调用者 t0 - t6 存储函数调用后不会保留的临时值 调用者 s0 - s11 存储函数调用后仍保留的保存值 被调用者 为了保存和恢复寄存器中的值，我们使用 sw 和 lw 指令将字保存到内存以及从内存加载，并且我们通常按如下方式组织函数： # Prologue addi sp, sp, -8 # Room for two registers. (Why?) sw s0, 0(sp) # Save s0 (or any saved register) sw s1, 4(sp) # Save s1 (or any saved register) # Code ommitted # Epilogue lw s0, 0(sp) # Load s0 (or any saved register) lw s1, 4(sp) # Load s1 (or any saved register) addi sp, sp, 8 # Restore the stack pointer 3 代码中的调用约定示例 下面是 RISC-V 函数中调用约定的示例。 被调用者保存寄存器（如 s0）在函数开始时保存，并在返回前恢复，因为这些寄存器必须由函数保留。 调用者保存寄存器（如 t1 和 ra）由调用者在调用另一个函数之前保存，因为被调用者可以修改这些寄存器。 注意：尽管 ra 是调用者保存寄存器，但按照约定，它通常会在函数的最开始和结尾保存，如下所示。 func_a: # Prologue: Save callee-saved registers & the return address addi sp, sp, -8 # Allocate stack space sw ra, 0(sp) # Save return address sw s0, 4(sp) # Save s0 addi t1, x0, 10 # Modify t1 addi s0, x0, 20 # Modify s0 # Save caller-saved registers before function call addi sp, sp, -4 # Allocate more stack space sw t1, 0(sp) # Save t1 (caller-saved register) jal func_b # Call another function # Restore caller-saved registers after function call lw t1, 0(sp) # Restore t1 (caller-saved register) addi sp, sp, 4 # Deallocate space for caller-saved register addi t1, t1, 5 # Modify t1 addi s0, s0, 5 # Modify s0 # Epilogue: Restore callee-saved registers lw ra, 0(sp) # Restore return address lw s0, 4(sp) # Restore s0 addi sp, sp, 8 # Deallocate stack space ret # Return from func_a

<details><summary>官方答案</summary>

**错误。** 虽然创建单独的“序言”和“尾声”来将被调用者寄存器保存到栈上是个好主意，但栈在函数中的任何位置都是可变的。一个很好的例子是，如果你想保留某个临时寄存器的当前值，可以在函数调用之前减小 sp，将该寄存器保存到栈上。

</details>

## 完整练习表

完整练习表会讲解序言/尾声、调用者保存与被调用者保存寄存器，以及带断点的栈帧；然后讲解使用结构体和数组传递参数。在展开官方解答之前，先跟踪每个断点处的寄存器值。

先在不展开答案的情况下完成预检查，然后使用本条目链接的官方 PDF（练习表 + 解答）来完成练习表。本条目中的站内练习题会以交互方式重新测试相同的要点。