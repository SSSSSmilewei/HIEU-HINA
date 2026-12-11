# Discussion 4: RISC-V — Worksheet (selected)

> This page is a selection from the official UC Berkeley CS61C (Fall 2026) Discussion 4 materials, transcribed by the HINA Association for in-site study: the precheck with the official answers, plus a guide to the official worksheet. The complete official PDFs (worksheet, precheck, and solutions) are linked from this entry. © UC Berkeley CS61C course staff; for internal, non-commercial study use within our school only. The Chinese translation of this page is machine-assisted; in case of any discrepancy the English original prevails. Formatting of code snippets, tables and memory diagrams is simplified here—work from the official PDFs linked from this entry.

## Worksheet — RISC-V (official)

The official precheck PDF for this discussion is reading material only (RISC-V instruction tables, no questions), so this page selects problems from the official worksheet instead, with the official solutions folded in.

**1.1** Assume we have an array in memory that contains int *arr = {1,2,3,4,5,6,0}. Let register s0 hold the address of the element at index 0 in arr. You may assume integers are four bytes and our values are word-aligned. What do the following snippets of RISC-V code do? Assume that all the instructions are run one after the other in the same context. (a) lw t0, 12(s0) (b) sw t0 16(s0) (c) slli t1, t0, 2 add t2, s0, t1 lw t3, 0(t2) addi t3, t3, 1 sw t3, 0(t2) (d) lw t0, 0(s0) xori t0, t0, 0xFFF addi t0, t0, 1 2 Lost in Translation

<details><summary>Official answer</summary>

1.1 Assume we have an array in memory that contains int *arr = {1,2,3,4,5,6,0}. Let register s0 hold the address of the element at index 0 in arr. You may assume integers are four bytes and our values are word-aligned. What do the following snippets of RISC-V code do? Assume that all the instructions are run one after the other in the same context. (a) lw t0, 12(s0) Sets t0 equal to arr[3] (b) sw t0 16(s0) Stores t0 into arr[4] (c) slli t1, t0, 2 add t2, s0, t1 lw t3, 0(t2) addi t3, t3, 1 sw t3, 0(t2) Increments arr[4] by 1. 1st line sets t1 = 16 2nd line adds it to s0 so that it now points at arr[4] 3rd-5th line loads the value at arr[4], increments by one, and stores it back (d) lw t0, 0(s0) xori t0, t0, 0xFFF addi t0, t0,

</details>

**2.1** Translate the code verbatim between C and RISC-V. The comments above the code indicate which registers to store the variables. C RISC-V // s0 -> a // s1 -> b // s2 -> c // s3 -> z int a = 4, b = 5, c = 6; int z = a + b + c + 10; // int *p = intArr; // s0 -> p; // s1 -> a; *p = 0; int a = 2; p[1] = p[a] = a; // s0 -> a, // s1 -> b int a = 5; int b = 10; if (a + a == b) { a = 0; } else { b = a - 1; } // Compute s1 = 2^30 int s0 = 0; int s1 = 1; for (; s0 != 30; s0 += 1) { s1 *= 2; } // s0 -> n // s1 -> sum for (int sum = 0; n > 0; n--) { sum += n; } 3 RISC-V Memory Access For Q3.1 – Q3.2, use the instructions and memory to figure out what the code does. Recall that RISC-V is little-endian and byte addressable. For any unknown instructions, use the CS 61C reference card!

<details><summary>Official answer</summary>

2.1 Translate the code verbatim between C and RISC-V. The comments above the code indicate which registers to store the variables. C RISC-V // s0 -> a addi s0, x0, 4 // s1 -> b addi s1, x0, 5 // s2 -> c addi s2, x0, 6 // s3 -> z add s3, s0, s1 int a = 4, b = 5, c = 6; add s3, s3, s2 int z = a + b + c + 10; addi s3, s3, 10 // int *p = intArr; sw x0, 0(s0) // s0 -> p; addi s1, x0, 2 // s1 -> a; sw s1, 4(s0) *p = 0; slli t0, s1, 2 int a = 2; add t0, t0, s0 p[1] = p[a] = a; sw s1, 0(t0) // s0 -> a, start: // s1 -> b addi s0, x0, 5 int a = 5; addi s1, x0, 10 int b = 10; add t0, s0, s0 if (a + a == b) { bne t0, s1, else a = 0; add s0, x0, x0 } else { jal x0, exit b = a - 1; else: } addi s1, s0, -1 exit: ... // Compute s1 = 2^30 start: int s0 = 0; addi s0, x0, 0 int s1 = 1; addi s1, x0, 1 for (; s0 != 30; s0 += 1) { addi t0, x0, 30 s1 *= 2; loop: } beq s0, t0, exit slli s1, s1, 1 addi s0, s0, 1 jal x0, loop exit: ... C RISC-V // s0 -> n start: // s1 -> sum addi s1, x0, 0 for (int sum = 0; n … (full reasoning in the official solutions PDF)

</details>

**3.1** Fill in the registers with the values they contain after the code finishes executing. li t0 0x00FF0000 t0 0xFFFFFFFF lw t1 0(t0) ... addi t0 t0 4 t1 0x00FF0004 0x000C561C lh t2 2(t0) lw s0 0(t1) 0x00FF0000 36 t2 lb s1 3(t2) ... s0 0x00000036 0xFDFDFDFD ... s1 0x00000024 0xDEADB33F ... 0x0000000C 0xC5161C00 ... 0x00000000

<details><summary>Official answer</summary>

3.1 Fill in the registers with the values they contain after the code finishes executing. li t0 0x00FF0000 t0 0x00FF0004 0xFFFFFFFF lw t1 0(t0) ... addi t0 t0 4 t1 36 0x00FF0004 0x000C561C lh t2 2(t0) lw s0 0(t1) 0x00FF0000 36 t2 0x0000000C lb s1 3(t2) ... s0 0xDEADB33F 0x00000036 0xFDFDFDFD ... s1 0xFFFFFFC5 0x00000024 0xDEADB33F ... 0x0000000C 0xC5161C00 ... 0x00000000 • t0: Line 3 adds 4 to the initial address. • t1: Line 2 loads the 4-byte word from address 0x00FF0000. • t2: Line 4 loads two bytes starting at the address 0x00FF0004 + 2 = 0x00FF0006. This returns 0x000C, sign-extended to 0x0000000C. • s0: Line 5 loads the word starting at address 36 = 0x24 which is 0xDEADB33F. • s1: Line 6 loads the MSB starting of the 4-byte word at address 0xC. The value is 0xC5 which is sign-extended to 0xFFFFFFC5.

</details>

**3.2** Fill in the memory diagram and t3 register with the values contained in them after the code finishes executing. The values in the t0, t1, and t2 registers at the start of program execution have been provided to you. Assume that all memory starts out initialized to zeros. sw t0 0(t1) t0 0xABADCAF8 0xFFFFFFFF 0x00000000 addi t0 t0 4 ... sh t1 2(t0) t1 0xF0120504 0xF0120504 sh t2 0(t0) lw t3 0(t1) ... t2 0xBEEFDAB0 sb t1 1(t3) 0xBEEFDAB0 sb t2 3(t3) ... t3 0xABADCAFC 0xABADCAF8 ... 0x00000000 0x00000000

<details><summary>Official answer</summary>

3.2 Fill in the memory diagram and t3 register with the values contained in them after the code finishes executing. The values in the t0, t1, and t2 registers at the start of program execution have been provided to you. Assume that all memory starts out initialized to zeros. sw t0 0(t1) t0 0xABADCAF8 0xFFFFFFFF 0x00000000 addi t0 t0 4 ... sh t1 2(t0) t1 0xF0120504 0xF0120504 0xABADCAF8 sh t2 0(t0) lw t3 0(t1) ... t2 0xBEEFDAB0 sb t1 1(t3) 0xBEEFDAB0 0x00000000 sb t2 3(t3) ... t3 0xABADCAF8 0xABADCAFC 0x0504DAB0 0xABADCAF8 0xB0000400 ... 0x00000000 0x00000000

</details>

## The full worksheet

The full worksheet translates C loops and functions to RISC-V and back, then asks you to trace register values. Keep the official Reference Card open; the solutions show idiomatic register usage.

Do the precheck first without unfolding the answers, then work through the worksheet from the official PDFs (worksheet + solutions) linked from this entry. The in-site practice questions on this entry re-test the same points interactively.
