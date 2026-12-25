> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Introduction

### Learning Outcomes

* Know terminology: RISC, CISC, ISA.
* Understand that at a high level, RISC architectures support a simple instruction set with fast hardware.

> **Note**: 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 07.1 - RISC-V Intro: RISC-V Assembly Language" <https://www.youtube.com/embed/w7efr8-MRPQ>

>

We are going to dive down to the next level of abstraction and cover the RISC-V instruction set architecture and the RISC-V assembly language. Early in the class, we discussed The Great Idea of Abstraction (see the figure below): layering different levels of abstraction to represent complex compute systems.

![Layered abstraction diagram: compiler, assembler, then machine code above an ISA line, with hardware architecture and logic circuits below. The right side shows matching examples from C and RISC-V assembly through binary, a processor block diagram, and NAND gate logic.](/learn/cs61c/assets/great-ideas-1-abstraction.webp)

*Great Idea #1: Abstraction.*

At the top, there is a high-level language (like C). Below that is the assembly language; below that is the machine code (the machine-readable version); and below that are implementations like block diagrams. Even further down, we find logic gates, which are built then out of transistors.

#### Instruction Set Architecture

There are always _well-defined interfaces_ between these layers. In this unit, we focus on the **instruction set architecture (ISA)**, which defines how software interfaces with hardware.

![Software stack from application and operating system through compiler and assembler down to an Instruction Set Architecture bar, with hardware layers below spanning processor, memory, I/O, datapath, digital and circuit design, transistors, and fabrication. The center region, from Digital Design to Operating Systems is highlighted as a focus for this course.](/learn/cs61c/assets/great-ideas-old-school-machine-structures.webp)

*Great Idea #1: Abstraction.*

From [Wikipedia](https://en.wikipedia.org/wiki/Instruction_set_architecture):

> In general, an ISA defines the instructions, data types, registers, and the programming interface for managing main memory such as addressing modes, virtual memory, and memory consistency mechanisms. The ISA also includes the input/output model of the programmable interface.

> **Note:** Modern ISAs
>
> Modern computers adhere to ISA specifications–meaning, an ISA defines operations a particular computer supports, and how it implements them. It specifies several components:
>
> * **Assembly language**: the low-level computer instructions.
> * **Machine language**: how the instructions are represented in bits.
> * Fundamental architectural features and design.
>

On one side, the ISA is used as a standard by which we plan and write computer instructions. On the other side, the ISA is used as a standard by which we design _computers and hardware_ (e.g., CPUs). Instructions written according to an ISA can then be executed by computers designed according to that same ISA.

#### Why learn assembly?

In practice, it is rare that we would write assembly language code ourselves. Most commonly, assembly language is produced by a compiler. An assembler then produces the machine-readable code.

So why learn assembly?

Consider this excerpt of a 2004 post from the forum site [slashdot.org](https://developers.slashdot.org/story/04/02/05/228200/learning-computer-science-via-assembly-language):

> A [new book](https://archive.org/details/programming-from-the-ground-up) was just released which is based on a new concept - teaching computer science through assembly language (Linux x86 assembly language, to be exact). This book teaches how the machine itself operates, rather than just the language. I've found that the key difference between mediocre and excellent programmers is whether or not they know assembly language. Those that do tend to understand computers themselves at a much deeper level. Although unheard of today, this concept isn't really all that new -- there used to not be much choice in years past. Apple computers came with only BASIC and assembly language, and there were books available on assembly language for kids. This is why the old-timers are often viewed as 'wizards': they had to know assembly language programming. Perhaps this current obsession with learning using 'easy' languages is the wrong way to do things. ..."

Understanding assembly means understanding how the computer executes instructions. By doing so, we can write programs in higher-level languages that are high-performing, resource-efficient, and cost-effective.

### RISC vs. CISC

Different CPUs implement different ISAs:

* [x86](https://en.wikipedia.org/wiki/X86): Intel i9, i7, i5, i3, and many AMD processors
* [ARM](https://en.wikipedia.org/wiki/ARM_architecture_family): Used in many cell phones; also the basis of the [Apple silicon series](https://en.wikipedia.org/wiki/Apple_M1)
* [MIPS](https://en.wikipedia.org/wiki/MIPS_architecture), as of 2020 deprecated in favor of
* [RISC-V](https://en.wikipedia.org/wiki/RISC-V): The focus of our course.

In the early 1970s and 1980s, there was a trend to build more and more complex instructions for computers. After all, the world was software! Each instruction would do multiple tasks, like accessing memory and performing arithmetic simultaneously. These complex instruction sets could reduce the size of programs and even the number of memory accesses per program. However, the resulting hardware needed to implement these instruction sets was often more complex to design and expensive to implement. Retroactively, these architectures were called Complex Instruction Set Computers (CISC).

In the early 80s, a different idea emerged from [John Cocke](https://en.wikipedia.org/wiki/John_Cocke_(computer_scientist)), who designed the IBM 801. This was the first **reduced instruction set computer** (RISC): Keep the instruction set small and simple. Complexity was pushed into the software and compiler to compose complicated operations using these simple instructions. This simpler layer made it _much_ easier to build faster hardware!

The RISC[^turing] idea caught on quickly: A given program now would require more assembly instructions but still execute faster than before if the corresponding hardware could be designed to execute many more instructions per second.

This idea was then taken to its full extent by Professors Dave Patterson at UC Berkeley and John Hennessy at Stanford. These two labs developed two very similar projects simultaneously: the RISC project (at UC Berkeley) and the MIPS project (at Stanford). RISC processors were used for a multitude of microprocessor architectures.

Ultimately, both RISC and CISC (i.e., "not RISC" architecture) are still relatively popular. Both architecture paradigms are in rapid development, and industry designs are still racing to improve performance. In the market, many Microsoft-based computers purchase Intel architectures; recently, Apple has developed its own ARM-based silicon.

[^turing]: These three early RISC pioneers eventually won the ACM Turing Award for their contributions to computer architecture: [Cocke](https://amturing.acm.org/award_winners/cocke_2083115.cfm) in 1987, and [Patterson](https://amturing.acm.org/award_winners/patterson_2316693.cfm) and [Hennessy](https://amturing.acm.org/award_winners/hennessy_1426931.cfm) in 2017.

### Why RISC-V?

When teaching, we have to choose an ISA. x86 is very complex, while older or "made-up" ISAs often lack a real software stack or compilers.

The RISC-V[^isa] ISA was developed in 2010 at UC Berkeley. After its emergence about 10 years ago, it has been used to develop all levels of computing systems, from microcontrollers in embedded systems to warehouse-scale supercomputers. It supports many processor variants–most commonly, 32-bit, 64-bit, and 128-bit.

RISC-V is extremely popular for two primary reasons: It is **open-source** and **license-free**. Anyone can use it without paying rights, making it popular for teaching[^teaching], research, _and_ commercial use. The RISC-V development is supported by a growing shared, international ecosystem[^rv-international] of academic and industry leaders. The entire definition of the RISC-V architecture fits on a single page called the "Green Card,"[^green-card] named after the famous IBM 360 green card from the 1960s.

We teach RISC-V in our class because it is simple and elegant–both for understanding assembly language _and_ for designing computer architecture. Go Bears :-)

[^isa]: [RISC-V Unprivileged Instruction Set Architecture Specification](https://docs.riscv.org/reference/isa/unpriv/unpriv-index.html)

[^rv-international]: [RISC-V International](https://riscv.org/)

[^teaching]: Professors Patterson and Krste Asanović began the RISC-V project in 2010 as part of the Par Lab to develop open research and teaching at UC Berkeley. One of the project outputs was a four-course sequence for undergraduate and graduate students, which eventually developed into our UC Berkeley computer architecture curriculum today. Read more on the [RISC-V About page](https://riscv.org/about/) and in the [RISC-V Genealogy Report](https://riscv.org/about/genealogy/).

[^green-card]: The ["RISC-V green card"](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card) in these course notes is longer than one page, due to the accessible web format. For a two-sided reference card with the same information, check out the PDF reference card on our course website.

## Elements of Architecture: Processor, Registers, and Memory

### Learning Outcomes

* Understand that registers are extremely tiny, fast storage located within a processor. In the conceptual layout of a computer, the processor and memory are separately located.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 07.2 - RISC-V Intro: Elements of Architecture: Registers”<https://www.youtube.com/embed/mIDxHr5_sxo>

>

> **Note:** 🎥 Lecture Video - Memory Hierarchy
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 08.2 - RISC-V lw, sw, Decisions I: Data Transfer Instructions”<https://www.youtube.com/embed/Vo2WL9acC5M>

>
> Until 5:00
>

### Conceptual Layout of a Computer

In order to learn an ISA, we must first understand the figure below, which shows a conceptual layout of a computer:

* A **processor** (e.g., a **Central Processing Unit**, or CPU), responsible for computing. Inside the processor, there is a **control unit** and a **data path**. The main elements of the data path are the **registers** and the execution unit, typically called the **Arithmetic Logic Unit** (ALU). We will discuss all these details [soon](#learning-outcomes).
* **Main memory**, responsible for long-term data storage.
* **I/O Devices**, i.e., Input/Output Devices like keyboards, displays, etc.

![Block diagram of a von Neumann-style machine: a processor box contains control and datapath with PC, registers, and ALU; main memory stores bytes; labeled arrows for addresses, read data, write data, and read-write control connect processor and memory, with separate input and output paths to memory.](/learn/cs61c/assets/great-ideas-von-neumann.webp)

*Basic computer layout (See: [von Neumann architecture](https://en.wikipedia.org/wiki/Von_Neumann_architecture)).*

### Registers

Importantly, the processor is designed to be _fast_. For example, if a processor runs at 4 GHz, then it can execute instructions on some data once per cycle, or every 0.25 ns (nanoseconds). This data must also be physically located close to the processor!

Consider that the speed of light (approximately $3.0 \times 10^8$ m/s), which physically defines the fastest speed with which to access data from a certain physical location. In other words, accessing something about 10 cm away will already take 0.3 ns (thankfully most of our integrated chips are much smaller than this distance). Nevertheless, in all modern architectures we have at least two pieces of hardware for data:

* **Registers**, located within the processor itself. These hardware objects have limited space[^register-rv32] but are lightning fast; a processor performs operations on these data using the arithmetic logic unit.
* **Memory**, which is much larger[^memory-laptop] and located external to the processor. Memory access is often assumed to take approximately 100 ns (see the figure below). The processor communicates with memory by issuing addresses to read or write data. The "enable" signal additionally ensures we don't accidentally alter memory values when we only intend to read; we discuss this more later.

[^register-rv32]: 32 x 4B = 128 B of register data on a RV32 architecture.

[^memory-laptop]: 2-64 GB of memory on modern laptops.

![Latency analogy chart mapping memory levels from registers through caches, RAM, disk, and tape to increasing nanosecond delays, paired with human-scale time and distance metaphors such as head versus campus, Sacramento, Pluto, and Andromeda.](/learn/cs61c/assets/great-ideas-3-locality.webp)

*Great Idea 3: The Principle of Locality / Memory Hierarchy*

### Memory Hierarchy

Each ISA specifies a predetermined number of hardware registers, defining how each of the registers should be used for instruction execution. RISC-V defines 32 registers; read more in the [next section](#rv32i-registers).

Remember the picture of the principal memory hierarchy in the figure below:

![Pyramid of the memory hierarchy from CPU core, registers, and L1 through L3 cache at the narrow top, DRAM main memory in the middle, and SSD, flash, magnetic disks, and virtual memory toward the wide base, with notes on speed, cost, and capacity at each tier.](/learn/cs61c/assets/great-ideas-3-memory-hierarchy.webp)

*Great Idea 3: The Principle of Locality / Memory Hierarchy*

At the very top, we have the processor core with its registers. On a separate chip, we typically have the main memory, implemented using DRAM (Dynamic Random Access Memory). You might have heard of flavors like DDR3, 4, or 5, or High Bandwidth Memory (HBM). While DRAM is fast, it is not nearly as fast as registers. At a reasonable price point, you can get many gigabytes for a few tens of dollars, providing medium capacity.

Physics dictates that **smaller is faster**. How big _is_ the gap between registers and memory? While a processor has only about 128 bytes of total register storage, a laptop might have 2 to 64 gigabytes of DRAM, and a server might have a terabyte. On the other hand, if we think in terms of latency, registers are about 50 to 500 times faster than DRAM.

Let's go back to Jim Gray’s storage latency analogy[^great-ideas] in the figure above.  Put another way–if retrieving data from a register in your head takes one minute, retrieving data from memory (which is 100x slower) would be like **driving to Sacramento** to get a piece of paper you forgot. If the gap is 500x, that’s like driving to Los Angeles and back. That is a massive penalty just to retrieve one isolated data item!

[^great-ideas]: At some point, we will go back and write in Great Ideas (our introductory lecture). 

We only have a small number of registers–they are extremely fast and share precious real estate with the processor core, making them extremely expensive.  Designing an ISA (and an associated architecture) therefore involves a careful (?) tango (?) of performing operations on data in registers where possible, and spacing out limited but hefty trips to memory and disk. We revisit this careful tango in a [later section](https://notes.cs61c.org/content/caches-intro/memory-hierarchy#sec-memory-hierarchy-revisited).

## RISC-V ISA

### Learning Outcomes

* Know that the RISC-V 32I ISA specifies 32 32-bit-wide registers. Of these, the zero register `x0` is hardwired to zero.
* Compare and contrast assembly and higher-level languages.
* Know that the RISC-V 32I ISA specifies assembly instructions and how they translate to machine instructions.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 07.2 - RISC-V Intro: Elements of Architecture: Registers" <https://www.youtube.com/embed/mIDxHr5_sxo>

>

Recall from [earlier](#instruction-set-architecture) that an ISA specifies assembly language instructions, machine instructions, and fundamental architecture features.

### Defining the RISC-V Instruction Set

A given architecture (e.g. RISC-V) supports a given **instruction set**, i.e., set of instructions we can use for that architecture.

#### Assembly language

Computer instructions can be precisely specified in **assembly language**. Executing a line of assembly code means executing one instruction on the computer.

In RISC-V, an **assembly instruction** has an **operation name** (**opname**) and **operands** that specify source and destination registers, values, memory locations, other instructions, etc.

```
add x1 x2 x3
```

This instruction is the `add` operation. When executed, the processor will add the values of registers `x2` and `x3` together and store the result in register `x1`. We discuss this convention and _many more instructions_ in the next few lectures!

> **Tip:** Comment your assembly code!
>
> It is always important to have comments to make code readable. Comments in assembly are arguably more important than comments in higher-level languages. After all, in C and Java, we can specify variable names to create syntactically meaningful code. By contrast, there are no variable names in assembly, so uncommented RISC-V code is **practically impossible to debug** properly.
>
> To write a comment in RISC-V,  use a hash mark (`#`)[^apollo]. Everything to the right of the hash is ignored by the assembler. Unlike in C, there are no multi-line comments (like `/* ... */` in C); you must use the hash style for each commented line.
>

[^apollo]: The `#` commenting style has a long history. For example, the 1966 Apollo Guidance Computer code (written by lead programmer [Margaret Hamilton](https://www.smithsonianmag.com/smithsonian-institution/margaret-hamilton-led-nasa-software-team-landed-astronauts-moon-180971575/)) used similar commenting conventions. The printout of the code for the lunar lander was famously taller than Hamilton herself. You can actually find the Apollo landing code on GitHub. As reported on [ABC News](https://abcnews.go.com/Technology/apollo-11s-source-code-tons-easter-eggs-including/story?id=40515222), the [code](https://github.com/chrislgarry/Apollo-11/blob/247dd7d0d1b0e7f9f270750ec08983e0a72e73e1/Luminary099/THE_LUNAR_LANDING.agc#L245) has a [ton](https://github.com/chrislgarry/Apollo-11/blob/247dd7d0d1b0e7f9f270750ec08983e0a72e73e1/Luminary099/LUNAR_LANDING_GUIDANCE_EQUATIONS.agc#L179) of [easter eggs](https://github.com/chrislgarry/Apollo-11/blob/247dd7d0d1b0e7f9f270750ec08983e0a72e73e1/Luminary099/BURN_BABY_BURN--MASTER_IGNITION_ROUTINE.agc#L61) that belie the nature of early computer scientists.

#### Machine language

Remember that a computer only understands `1`s and `0`s; text like `add x1 x2 x3` is somewhat meaningless to hardware. An ISA therefore actually defines instructions for a computer down to the _bit level_; it specifies both assembly language _and_  **machine language**.

A **machine instruction** is the bit representation of an assembly instruction. The RISC-V ISA specifies that the instruction `add x1 x2 x3` translates to the following 32 bits of machine code:

```
00000000001100010000000010110011
```

These machine code bits specify how the computer architecture should perform arithmetic, read/write registers, access memory, transfer control, etc. We discuss machine instruction specifications in a [later section](/courses/cs61c/learn/lec13#learning-outcomes).

### RV32I Registers

What defines "fundamental architecture features"? For now, we introduce **registers**; we leave [memory access](/courses/cs61c/learn/lec10#learning-outcomes) and [instruction execution](/courses/cs61c/learn/lec11#learning-outcomes) to later sections.

The RISC-V ISA specifies **32 registers**.

> **Note:** Why 32 registers?
>
> This choice feels arbitrary but follows a "Goldilocks" principle.[^goldilocks] Too many registers would slow the machine down and be extremely expensive. However, too few registers would require (among other things) extremely complicated compiler logic. 32 registers, at least for the RISC-V architects, was considered "just right."

#### Register size

Remember a concept we discussed earlier in the course: the [hardware word](/courses/cs61c/learn/lec06#words-endianness). Word size also determines **register size**. In the RV32I ISA, the word size is 32 bits, meaning that each RV32I register is **32 bits wide**.

[^goldilocks]: From the [British fairy tale](https://en.wikipedia.org/wiki/Goldilocks_and_the_Three_Bears): "This porridge is too hot; This porridge is too cold; this porridge is just right."

#### Register names and numbers

Unlike high-level languages like C or Java, there are no variables in assembly. Instead, to operate on data, assembly instructions use **register names** or **register numbers**.

In RV32I, registers are numbered from 0 to 31. To refer to a register by number, an assembly instruction can specify `x0`, `x1`, ..., `x31`. Registers can also be referred to by names. These register names are specified by the ISA and facilitate conventions when writing assembly. We discuss more later.

##### The Zero Register

For now, we define one very important register: register `x0`, which has register name `zero`. This special [zero register](https://en.wikipedia.org/wiki/Zero_register) is hardwired to zero, and you cannot change its value. Contrary to intuition, it is extremely helpful to have a register-sized representation of zero handy for a multitude of operations. The RISC-V architects thought so too, and were willing to sacrifice one fewer data register in order to specify zero directly on the processor.

### Assembly Language vs. Higher-Level Language

You may find this section more helpful after you see some examples of assembly [in our next section](#learning-outcomes-3).

The compiler translates from higher-level languages like C and Java down to assembly, so RISC-V instructions are often **closely related** to common higher-level language operations. However, higher-level languages abstract away components of the architecture. The table below notes the key differences.

| Point |C, Java | RISC-V |
|:-: | :--- | :--- |
| 1 | Variables must be declared and typed. | Register contents are just bits. |
| 2 | Variable types determine operation. | Operations determine how to use register contents. |
| 3 | Each operator can denote multiple operations. | Operation names and operation are one-to-one. |
| 4 | Each statement can contain multiple operations. | Each line is a single instruction. |

**Point 1**. In C (and most high-level languages), we declare variables of a specific type; these names can ONLY represent a value of the type it was declared as. By contrast, registers have no type, nor are they declared. They are simply storage containers–a small set of special data locations built directly into the processor hardware. In RV32, registers store 32 bits.

**Points 2 and 3**. In high-level languages, variable types determine operation. In the C code below, Line 1 uses the `+` operator as pointer arithmetic, whereas Line 4 uses `+` as integer arithmetic. Line 4 also has two uses of the `*` operator, for integer multiplication and pointer dereference.

```c
int *p = …; 
p = p + 2;
int x = 42;
x = 3 * x + *p + 4;
```

By contrast, in assembly the operation is precisely determined by the opname. For example, there is only one `add` instruction in RV32I, and `add` always means signed integer addition. The opname further determines how register contents are treated. For example, in RV32I `add` means the contents of the register operands are signed integers. Other instructions treat register operands as unsigned integers, or even memory addresses.

**Point 4**. Each line of C (or more precisely, each _statement_) can contain multiple operations, e.g., `a = b * 2 - (arr[2] + *p);` By contrast, each line in assembly is exactly one computer instruction. A compiler would translate the complicated C code above into half a dozen lines of assembly. We leave this as an exercise to you once you learn more RISC-V.

## RISC-V Arithmetic Instructions I: Arithmetic Operations

### Learning Outcomes

* Write assembly to perform arithmetic operations.
* Write arithmetic instructions involving immediates.
* Understand how pseudoinstructions and the zero register help balance a reduced instruction set with flexibility of operations.

> **Note:** 🎥 Lecture Video: `add`/`sub`
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 07.3 - RISC-V Intro: RISC-V add/sub Instructions" <https://www.youtube.com/embed/-Vv4UaG9o9k>

>

> **Note:** 🎥 Lecture Video: Immediates
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 07.4 - RISC-V Intro: RISC-V Immediates" <https://www.youtube.com/embed/vGIEgP2ZZP8>

>

### `add` and `sub` Instructions

Generally, assembly instructions have a very rigid format. Consider **arithmetic and logical instructions** like addition (`add`), bitwise AND (`and`), etc., which operate on two registers and store the result in a third register. These instructions always follow the same rigid syntax shown in the figure below:

![Syntax template for an R-type instruction: opname rd rs1 rs2 with braces labeling operation, destination register, first source register, and second source register.](/learn/cs61c/assets/rv-intro-r-type-arithmetic.webp)

*R-Type instructions (arithmetic and logical involving two source registers).*

The fields are separated by spaces[^commas], in order:

* `opname`: The operation name
* `rd`: The destination register, i.e., the operand to which we store the result of the operation.
* `rs1`: The "source1" register, i.e., the first source operand for the operation.
* `rs2`: The "source2" register, i.e., the second operand for the operation.

> **Note:** Why rigid syntax?
>
> The rigid syntax of assembly instructions are intentional. Each RV32I assembly instruction directly maps to a 32-bit machine instruction that reflect the order of the instruction fields. This helps the hardware **decode** instructions quickly because it can reliably find the source and destination registers in the same bit fields, no matter the instruction. More later!

[^commas]: Stylistically, assembly instructions can include commas. In RISC-V, commas are not needed. We stick to a space-only convention in this course.

The full set of instructions that follow the format in the figure above are located on the [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card-arithmetic). For now, we focus on two instructions in the table below:

| Instruction | Name | Description[^verilog] |
| :-- | :-- | :-- |
| `add  rd rs1 rs2` | ADD | `R[rd] = R[rs1] + R[rs2]` |
| `sub rd rs1 rs2` | SUBtract | `R[rd] = R[rs1] - R[rs2]` |

[^verilog]: We won't expect you to know Verilog in this course, but the syntax is useful. `R[rs1]` means the data in register `rs1`.

The addition command in assembly is simply `add`, which is easy to remember. The RV32I instruction

```
add x1, x2, x3
```

is equivalent to the C statement `a = b + c;` for 32-bit integers[^signed-unsigned] `a`, `b`, and `c`, where each variable corresponds to a value stored in a register. In the figure below, the variable `a` is in register `x1`, variable `b` is in register `x2`, and variable `c` is in `x3`.

[^signed-unsigned]: You will see later that signed and unsigned addition and subtraction are implemented with the same hardware circuit.

![Addition example pairing RISC-V add x1 x2 x3 with C a = b + c, with arrows from x1 to a, x2 to b, and x3 to c.](/learn/cs61c/assets/rv-intro-rv32i-add.webp)

*Addition instruction `add` in RISC-V and C.*

Subtraction works _almost_ the same way, using the operation sub. If you want to subtract the values in `x5` and `x6` and store the result in `x4`, you would write the below, which is equivalent to the C integer arithmetic statement `d = e - f;` (see the figure below).

```
sub x4 x5 x6
```

![Subtraction example pairing RISC-V sub x4 x5 x6 with C d = e - f, with arrows linking destination and source registers to variables and a note that operand order matters.](/learn/cs61c/assets/rv-intro-rv32i-sub.webp)

*Subtraction instruction `sub` in RISC-V and C.*

> **Tip:** Operand order matters
>
> One key difference to keep in mind is that addition is commutative, so it doesn't matter which order you place your source operands for `add`. However, subtraction is not commutative, so order matters. The `sub` instruction will always subtract value of the second source operand from the first.
>

#### RISC Arithmetic: Examples

As mentioned [earlier](#assembly-language-vs-higher-level-language), a single line of C may translate into several lines of RISC-V. Consider the C integer arithmetic statement:

```c
a = b + c + d - e;
```

Suppose that variables `a`, `b`, `c`, `d`, and `e` mapped to registers `x10`, `x1`, `x2`, `x3`, and `x4`, respectively. We can use `x10` as a running sum to compute the correct value of `a` after three instructions:

```
add x10  x1 x2   # a_temp = b + c
add x10 x10 x3   # a_temp = a_temp + d
sub x10 x10 x4   # a = a_temp - e
```

> **Tip:** Quick check
>
> Your turn! Assume the below mapping of C variables to RISC-V registers in the figure below for the below C integer arithmetic statement:
>

```c
f = (g + h) - (i + j);
```

>

![C line f = (g + h) - (i + j) with register names under each variable: x19 for f, x20 through x23 for g through j.](/learn/cs61c/assets/rv-intro-example-2.webp)

*Mapping of C variables to RISC-V registers.*

>
> Which of the below translations work? Why?
>

```
# Approach A
add  x5 x20 x21
add  x6 x22 x23
sub x19  x5  x6
```

>

```
# Approach B
add x19 x20 x21
sub x19 x19 x22
sub x19 x19 x23
```

>

> **Note:** Show Answer
>
> Both solutions are valid. Tradeoffs:
>
> * Approach A uses **temporary registers** `x5` and `x6` and more directly follows the C order of operations. However, any existing data in registers `x5` and `x6` will now be overwritten.
>
> * Approach B leverages **algebra** to avoid any temporary registers. For more complicated algebra (e.g., distributing a multiply), we may need more clever compilers.
>

### Immediates

**Immediates** are numerical constants in RISC-V. Immediates are called as such because their bit patterns are directly encoded into the machine instruction—thus their values are "immediately" available to the computer.

Immediates appear often in code; hence, they have separate instructions (see the figure below).

![Syntax template for an I-type arithmetic or logical instruction: opname rd rs1 imm with braces labeling operation, destination, first source register, and immediate operand.](/learn/cs61c/assets/rv-intro-i-type-arithmetic.webp)

*Arithmetic and Logical I-Type instructions involving one source register and one immediate.*

Like [before](/courses/cs61c/learn/lec13#r-type-fields), fields are separated by spaces[^commas], in order:

* `opname`: The operation name
* `rd`: The destination register, i.e., the operand to which we store the result of the operation.
* `rs1`: The "source1" register, i.e., the first source operand for the operation.
* `imm`: The immediate (numeric constant).

The full set of instructions that follow the format in the figure above are located on the [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card-arithmetic). 

#### `addi` instruction

Let's discuss the **Add Immediate** instruction (see the table below).

| Instruction | Name | Description[^verilog] |
| :-- | :-- | :-- |
| `addi rd rs1 imm` | ADD Immediate | `R[rd] = R[rs1] + imm` |

The RV32I instruction

```
addi x3, x4, 10
```

is equivalent to the C statement `f = g + 10;`, where `f` and `g` are 32-bit integers (see the figure below).

![Add-immediate example pairing RISC-V addi x3 x4 10 with C f = g + 10, with arrows from x3 to f and x4 to g and matching emphasis on constant 10.](/learn/cs61c/assets/rv-intro-rv32i-addi.webp)

*Add immediate instruction in RISC-V and C.*

> **Note:** Similar formats
>
> The format of `addi` and `add` are very similar and differ only in the last operand (register vs. immediate).
> [^signed-unsigned] This similarity is intentional; when we implement both of these instructions, we want to reuse as much of the hardware as possible.
>

> **Note:** No `subi` instruction!
>
> Recall the "R" in RISC is **Reduced**. If an operation can be decomposed into equivalent or simpler operations, don’t include it in the ISA.
>
> RISC-V Immediates are **signed**. There is therefore **no "subtract immediate" instruction**–there is just `addi`. The instruction
>

```
addi x3 x4 -10
```

>
> is equivalent to the C statement `f = g - 10;` where `f` and `g` are 32-bit integers (see the figure below).
>

![Subtraction via add-immediate example pairing RISC-V addi x3 x4 -10 with C f = g - 10, showing negative immediate as the subtracted constant.](/learn/cs61c/assets/rv-intro-rv32i-subi.webp)

*Add immediate instruction in RISC-V and C with negative values.*

>

### Using `x0` to reduce our instruction set

We have [previously discussed](#the-zero-register) the zero register `x0`. Hardwiring register `x0` to the value zero proves extremely useful for reusing `add` and `addi` for very common C operations.
Two toy examples are shown in the two figures below:

![Register-move idiom showing RISC-V add x3 x4 x0 equivalent to C f = g, with x0 highlighted as zero and arrows from x3 and x4 to f and g.](/learn/cs61c/assets/rv-intro-rv32i-x0-mv.webp)

*To assign the C integer variable `f` to the value of another integer variable `g`, we _could_ use `add` with `x0` as a source operand (though we don't in practice[^mv]).*

![Load-immediate idiom showing RISC-V addi x3 x0 0xff equivalent to C f = 0xff, with an arrow from destination register x3 to variable f and x0 as the source register with zero value.](/learn/cs61c/assets/rv-intro-rv32i-x0-li.webp)

*To assign the variable `f` to a numeric constant, use `addi` with `x0` as the source register operand.*

### Pseudoinstructions

We have just seen several cases where common C statements translate into other instructions in our reduced instruction set architecture. While this is fine and dandy for designing architecture, compilers (and you, as a human assembly instruction-writer) will find it useful to use **pseudoinstructions**. 

**Pseudoinstructions** are convenient instructions in RISC-V. Pseudoinstructions help compilers more directly translate higher-level language code into assembly instructions (really!), but by themselves they are not real instructions.

Consider two examples below (and see the full set in the [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-pseudoinstructions)).

| Pseudoinstruction | Name | Description | Translation |
| :--- | :--- | :--- | :--- |
| `mv rd rs1` | MoVe | `R[rd] = R[rs1]` | `addi rd rs1 0`[^mv] |
| `li rd imm` | Load Immediate | `R[rd] = imm` | `addi rd x0 imm`[^lui] |
| `nop` | No OPeration | do nothing[^nop] | `addi x0 x0 0` |

[^mv]: Why `addi` with immediate `0` and not `add` with `x0` (as in the figure below)? See the [ASM manual on GitHub](https://github.com/riscv-non-isa/riscv-asm-manual/blob/main/src/asm-manual.adoc#pseudoinstructions).
[^lui]: This description is incomplete given the range of `imm` in `addi`. See the [green-card](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-pseudoinstructions) and a [later section](/courses/cs61c/learn/lec14#load-immediate-pseudoinstruction) for the full translation of load immediates.
[^nop]: We will see later how a "no-op" instruction can improve hardware performance (really).

When assembling to machine instructions, the assembler replaces pseudoinstructions with their real instruction counterpart.

## RISC-V Arithmetic Instructions II: Bitwise Operations

### Learning Outcomes

* Write assembly to perform bitwise operations.
* Understand why there are only three RISC-V bitshift operations: `sll`, `srl`, and `sra` (and their immediate equivalents `slli`, `srli`, `srai`).

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 09.1 - RISC-V Decisions II: Logical Instructions" <https://www.youtube.com/embed/WQQlcC3btmM>

>

We recommend reviewing the [C Bitwise Operations](/courses/cs61c/learn/lec06#learning-outcomes) before continuing.

We have [previously discussed](#assembly-language-vs-higher-level-language) that in RISC-V, operations determine “type,” i.e., how register contents are treated (see [this table](#assembly-language-vs-higher-level-language)). Next, we will see how this concept applies to RISC-V's instruction set for bitwise operations.

### Bitwise Operations

As [before](/courses/cs61c/learn/lec06#c-bitwise-operations), **bitwise operations** are performed on n-bit operands **one bit at a time**.

The RV32I ISA provides instructions for common bitwise operations.[^green-card] the table below shows that most bitwise operations correspond to two instructions:

* **RISC-V: Register**. Perform the bitwise operation on two register operands `rs1` and `rs2`, and store the result in a destination register `rd`.
* **RISC-V: Immediate**. Perform the bitwise operation on one register operand `rs1` and an immediate `imm`, and store the result in a destination register `rd`.

[^green-card]: See the full set of arithmetic instructions on the [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card).

In the table below, hover over each footnote to jump to the corresponding section on this page.

| Bitwise Operation | RISC-V: Register | RISC-V: Immediate |
| :--- | :--- | :--- |
| **AND** | `and rd rs1 rs2` | `andi rd rs1 imm` |
| **OR** | `or rd rs1 rs2` | `ori rd rs1 imm` |
| **XOR** | `xor rd rs1 rs2` | `xori rd rs1 imm` |
| **NOT**[^not] | `not rd rs1` (pseudo) | |
| **Shift left**[^sll] | `sll rd rs1 rs2` | `slli rd rs1 imm` |
| **Shift right**[^srl-sra] | `srl rd rs1 rs2` <br> `sra rd rs1 rs2` | `srli rd rs1 imm` <br> `srai rd rs1 imm` |

[^not]: See the [`not` pseudoinstruction](#the-not-pseudoinstruction).

[^sll]: See [shift left](#shift-left).

[^srl-sra]: See [shift right](#shift-right).

#### The `not` pseudoinstruction

In RISC-V, bitwise NOT is a [pseudoinstruction](#pseudoinstructions) and corresponds to a bitwise XOR with the immediate `-1`:

| Pseudoinstruction | Name | Description | Translation |
| :--- | :--- | :--- | :--- |
| `not rd rs1` | bitwise NOT | `R[rd] = ~(R[rs1])` | `xori rd rs1 -1` |

Notes:

* A bitwise NOT of the value `R[rs1]` is defined as a bitwise inversion of all 32 bits of register `rs1`.
* Recall from our discussion of [XOR properties](/courses/cs61c/learn/lec06#properties-of-bitwise-operations) that for a single bit `x`, the expression `x XOR 1` (`x ^ 1`) **inverts** `x`.
* The immediate `-1` has 32-bit two's complement signed integer representation `0b 1111 1111 1111 1111 1111 1111 1111 1111`.

These three notes together explain the figure below.

![Three aligned 32-bit patterns labeled rs1, minus one, and rd showing how the XOR operation with an all-one immediate flips every bit of rs1, turning a value ending in 0111 into a result ending in 1000 in the destination register rd.](/learn/cs61c/assets/rv-intro-rv32i-not.webp)

*Bitwise NOT is equivalent to XOR with an all-ones immediate.*

> **Note:** Show Explanation
>
> * The source register `rs1` has value `0b 1111 1111 1111 1111 1111 1111 1111 0111`.
> * Destination register `rd` has value `0b 0000 0000 0000 0000 0000 0000 0000 1000`.
> * By definition, this operation is both NOT (a bitwise inversion) and XOR with the 32-bit two's complement representation of `-1`.
>

> **Note:** Why no `noti` instruction?
>
> Hypothetically, a `noti` instruction would invert the bits of an immediate and store it into a register. This is equivalent to specifying the inverted immediate to begin with, so RISC-V does not "spend" an instruction on this operation.
>

#### Shift left

Like all RISC-V arithmetic instructions, the left-shift operation `sll` must write all 32 bits of the destination register. Recall our discussion of the [left shift operation](/courses/cs61c/learn/lec06#c-bitwise-operations): the expression `x << n` shifts the bits of `x` left by `n` bits, filling the `n` lower bits with zero. The `sll` operation therefore fills in these new bits with `0`.

> **Note:** Why no `sla` instruction?
>
> `sll` stands for **S**hift **L**eft **L**ogical. See [this note](/courses/cs61c/learn/lec06#c-bitwise-operations) for why shift left logical and shift left arithmetic are equivalent.
>

#### Shift right

Recall our discussion of the [right shift operation](/courses/cs61c/learn/lec06#c-bitwise-operations): the expression `x >> n` shifts the bits of `x` right by `n` bits, filling the `n` lower bits with zero or one. In C, this was determined by `x`'s **type**. In RISC-V, the **instruction** determines what the lower bits are filled in with.

* `srl`, or **S**hift **R**ight **L**ogical (`srli` for immediate). "Zero-extend" and fill the upper bits with `0`. This instruction effectively interprets register `rs1`'s contents as an unsigned integer. Read more in an [earlier section](/courses/cs61c/learn/lec06#c-bitwise-operations).
* `sra`, or **S**hift **R**ight **A**rithmetic (`srai` for immediate). Fill in the upper bits with the sign bit of register `rs1`. This instruction effectively interprets register `rs1`'s contents as a signed integer. Read more in an [earlier section](/courses/cs61c/learn/lec06#c-bitwise-operations).

### Other RISC-V arithmetic instructions

General multiplication is not included in the base RISC-V ISA but is specified as part of common RISC-V extensions. See the `mul` instruction on the [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-extension).

The circuitry for general multiplication is significantly more complicated than the bitwise left- and right-shift operations discussed above. For similar reasons, we do not discuss division, modulo, and floating point operations.[^curious]

[^curious]: We encourage you to read the RISC-V unprivileged ISA for the [M Extension](https://docs.riscv.org/reference/isa/unpriv/m-st-ext.html) and the [F extension](https://docs.riscv.org/reference/isa/unpriv/f-st-ext.html).

### Practice

> **Tip:** Practice
> After the below instructions are executed, what is in register `x12`?
>

```bash
li    x10 0x34FF
slli  x12 x10 0x10
srli  x12 x12 0x08
and   x12 x12 x10
```

>
> * **A.** `0x0`
> * **B.** `0x3400`
> * **C.** `0x4F0`
> * **D.** `0xFF00`
> * **E.** `0x34FF`
> * **F.** Something else
>

> **Note:** Show Answer
>
> **B.** `0x3400`.
>
> These instructions are the RISC-V translation of the [C practice example](/courses/cs61c/learn/lec06#c-bitwise-operations) when we discussed C bitwise operations. We recommend reviewing that first.
>
> Each line, explained:
>
> 1. Write value `0x000034FF` to register `x10`.
>
> 2. `R[x10] << 0x10` is `0x34FF0000`. Write this value to register `x12`.
>
> 3. `R[x12] >> 0x8` is `0x0034FF00` because the sign bit of `R[x12]` is initially `0`.
>
> 4. `R[x12] & R[x10]` is `0x000034FF & 0x0034FF00` is `0x00003400`. See the figure below from the [C practice example](/courses/cs61c/learn/lec06#c-bitwise-operations).
>

## Summary

### And in Conclusion$\dots$

#### RISC-V Instructions

RISC-V is an assembly language composed of simple instructions that each perform a single task such as addition of two numbers or storing data to memory. Below is a comparison between RISCV code and its equivalent C code:

```
//x in s0, &y in s1

addi s0, x0, 5  // int x = 5;
sw s0, 0(s1)    // y[0] = x;
mul t0, s0, s0
sw t0, 4(s1)    // y[1] = x * x;
```

For your reference the tables below show some of the basic arithmetic/bitwise instructions which can also be found on the [61C reference card](https://cs61c.org/sp26/pdfs/resources/reference-card.pdf).

The below are abbreviations that will be used in the table:

* `rs1`: Argument register 1
* `rs2`: Argument register 2
* `rd`: Destination register
* `imm`: Immediate value (integer literal constant)
* `R[register]`: Value contained in register
* `inst`: One of the instructions in the table

[See: Reprint of the RV32I basic arithmetic R-type and I-type instruction table including add, sub, and immediate variants from the RISC-V arithmetic section.](#add-and-sub-instructions)

*Basic Arithmetic Instructions (reprint of the table above from [this section](#learning-outcomes-3)).*

[See: Reprint of the RV32I bitwise logical and shift instruction table with register and immediate forms from the bitwise section.](#bitwise-operations)

*Basic Bitwise Instructions (reprint of the table above from [this section](#learning-outcomes-4)).*

A RISC-V "immediate" is any numeric constant. For example, `addi t0, t0, 20`, `sw a4, -8(sp)`, and `lw a1, 0x44(t2)` have immediates `20`, `-8`, and `0x44` respectively. Note that there is a limit to the size (number of bits) of an immediate in any given instruction (depends on what type of instruction, more on this soon!). You may also see that there is an “i” at the end of certain instructions, such as `addi`, `slli`, etc. This means that `rs2` becomes an “immediate” or an integer instead of a register. There are immediates in instructions which use an offset such as `sw` and `lw`. When coding in RISC-V, always use the [61C reference card](https://cs61c.org/sp26/pdfs/resources/reference-card.pdf) for the details of each instruction (the reference card is your friend)!

### Textbook Readings

P&H 2.1-2.3

### Additional References

See the RISC-V manual links on our [RISC-V green card page](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card).

### Exercises

Check your knowledge!

#### Conceptual Review

**Official exercise (think it through yourself first, then expand the solution to compare)**

1. **True or False**: Types are associated with declaration in C (normally), but are associated with instructions (operators) in RISC-V.

<details>
<summary>Solution (official)</summary>

True. See the table above.

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

2. **True or False**: Since there are only 32 registers, we can’t write RISC-V for C expressions that contain > 32 variables.

<details>
<summary>Solution (official)</summary>

False. We have seen [a few examples](#risc-arithmetic-examples) on how to break up longer equations to smaller ones already.

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

3. **True or False**: If `p` (stored in `x9`) were a pointer to an array of `int`s, then `p++;` would be translated to `addi x9,x9, 1`.

<details>
<summary>Solution (official)</summary>

False. Don’t forget that `int`s are `4` bytes wide on RV32I, so instruction would be `addi x9, x9, 4`.

</details>