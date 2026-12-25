> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## C Bitwise Operations

### Learning Outcomes

* Understand how bitwise operations “flip” or “preserve” bits in an operand.
* Identify use cases for AND, OR, XOR, and NOT.

> **Note:** 🎥 Demo video
>
> Please use your UC Berkeley login to access [this YouTube video](https://www.youtube.com/watch?v=Q7w9wXs8ZBM).
>
> We sincerely thank Adelson Chua for recording this video; he was one of the course staff for our Fall 2022 CS 61C course.

So far, we have learned arithmetic operations involving [binary numbers](/courses/cs61c/learn/lec02#learning-outcomes-2). In this section, we will learn **bitwise operations**.

### Bitwise Operations

We denote the bitwise operations AND, OR, XOR, and NOT by the operators `&`, `|`, `^`, and `~`, respectively. Suppose `a` and `b` are single-bit values; the following **truth table** specifies the result `y` of each operation.[^bool-logic]

[^bool-logic]: The name “truth table” comes from Boolean logic itself. We will discuss logic design in a [later chapter](/courses/cs61c/learn/lec17#learning-outcomes), where we will explain when it is useful to represent signals as “high” or “low”.

The table below is bitwise AND. `a & b` is `1` only when **both** `a` **and** `b` are 1. Otherwise, it is `0`.

| `a` | `b` | `y` |
| :--: | :--: | :--: |
| 0 | 0 | 0 |
| 0 | 1 | 0 |
| 1 | 0 | 0 |
| 1 | 1 | 1 |

The table below is bitwise OR. `a | b` is `1` only when **either** `a` **or** `b` is 1. Otherwise, it is `0`.

| `a` | `b` | `y` |
| :--: | :--: | :--: |
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 1 |

The table below is bitwise NOT. It is a unary operator because it takes only one operand. `~a` is `1` only when `a` is 0. If `a` is 1, then `~a` is 0.

| `a` |`y` |
| :--: | :--: |
| 0 | 1 |
| 1 | 0 |

The table below is bitwise XOR (“exclusive OR”). `a ^ b` is `1` only when **one** of `a` and `b` is 1. Otherwise, if both `a` and `b` are `0` or `1`, then `a^b` is `0`.

| `a` | `b` | `y` |
| :--: | :--: | :--: |
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

#### Properties of Bitwise Operations

The following properties in the table below hold for single-bit values `x`. The proofs are left to you.

| Bitwise operation | Example | Result | In plain terms |
| :--: | :--: | :--: | :-- |
| AND | `x & 0` | `0` | Set to 0 |
| AND | `x & 1` | `x` | Preserve/pass through |
| OR | `x \| 0` | `x` | Preserve/pass through |
| OR | `x \| 1` | `1` | Set to 1 |
| XOR | `x ^ 0` | `x` | Preserve/pass through |
| XOR | `x ^ 1` | `~x` | Flip/invert |

Because of its behavior, we also call XOR a “conditional inverter.” We will discuss this further when designing logic gates (see [later section](/courses/cs61c/learn/lec19#learning-outcomes-1)).

### C: Bitwise and Logical Operations

C uses the bitwise operators `&`, `|`, and `~`. For n-bit operands, bitwise operations act on binary numbers **one bit at a time**; the bit width of the result depends on the input operands. For examples with 8-bit `char` values, see the table below.

| Bitwise operation | C example | Result |
| :---: | :--- | :--- |
| AND| `0b00001001 & 0b00000011` | `0b00000001` |
| OR | `0b00001001 \| 0b00000011` | `0b00001011` |
| XOR | `0b00001001 ^ 0b00000011` | `0b00001010` |
| NOT | `~0b00001001` | `0b11110110` |

However, note that C’s bitwise operators **should not** be confused with C’s **logical operators** `&&`, `||`, and `!`. In contrast, **logical operations** convert bit values into true and false values. Such operations are also called **Boolean compound operators**[^python-bool].

[^python-bool]: In Python, the boolean operators are `and`, `or`, and `not`. Python also supports the bitwise operators `&`, `|`, `~`, and `^`.

> **Note:** Example
>
> Given 4-bit signed integers `0b0101` and `0b0100`:
>
> * Bitwise AND: `0b0101 & 0b0100` is `0b0100`, which is 4.
> * Logical AND: `0b0101 && 0b0100` is true, because both values are true.
> * Bitwise NOT: `~0b0101` is `0b1010`.
> * Logical NOT: `!0b0101` is false.

### Bitmask

This is our first encounter with bitwise operations. Why do we care about it?

Remember, `n` bits can represent $2^n$ things, and we often want to use bits to represent many things far beyond numbers. Suppose we want to use bit patterns to represent whether `n` things exist. Then we can use each of our `n` bits to represent whether each thing exists (`1`) or not `0`.

Using bitwise operations (and [the properties of such bitwise operations](#properties-of-bitwise-operations)), it is very convenient to update state using bit patterns known as **bitmasks**.

> **Note**: Example 1
>
> Suppose the states of four things A, B, C, D are represented by the 4-bit pattern `x`, where A is represented by the leftmost bit, B by the second bit from the left, and so on.
>
> * If `x` is `0b0110`, then B and C exist.
> * Suppose we want to update `D` to exist. `x | 0b0001` can do this. `0b0001` is called a bitmask.
> * Suppose we want to reset A, B, C to not exist. `x & 0b0001` can do this. `0b0001` is also called a bitmask.

> **Note**: Example 2
> Suppose `N` is a 32-bit value (i.e., 4 bytes). We can obtain the least significant byte (LSB) of `N` by using the bitmask `0xFF`: `N & 0xFF`. Please verify that this holds for any 32-bit value of `N`!
>

Bitwise operations will be very useful for Boolean logic later when we introduce logic gates.

### More C Bitwise Operators: Left Shift and Right Shift

The other two operations describe **bit shifts**.

Suppose you have an 8-bit bit pattern (for readability, we have added spaces between the nibbles):

* `x`, with bit pattern `0001 0001`
* `y`, with bit pattern `1111 0001`

**Left shift** `x << n` shifts the bits of `x` to the left by `n` bits, filling the `n` low-order bits with `0` (“shifted in from the right”). Mathematically, this is equivalent to multiplying `x` by $2^{\texttt{n}}$.

  * For example, `x << 2` yields bit pattern `0100 0100`. If we interpret `x` as the signed 8-bit integer 17, then `x << 2` is indeed equal to $17 \times 4 = 68$.
  * Left shift can also encounter overflow: `x << 4` yields bit pattern `0001 0000`, in which the leftmost `1` is “shifted out” of the 8-bit type (producing the signed 8-bit integer 16, which of course is not $17 \times 2^4$).

**Right shift**, `x >> n` shifts the bits of `x` to the right by `n` bits. Mathematically, this is equivalent to rounding down the result of dividing by $2^{\texttt{n}}$. We still need to fill the high-order bits shifted in from the right in some way, but the specific operation in C depends on the type of `x`.

* **Logical right shift** "zero-extends" and fills the high bits with `0`. If `x` is an unsigned 8-bit integer, then `x >> 2` yields the bit pattern `0000 0100`, where the rightmost `1` are shifted out. This is equivalent to `(unsigned char) 17 >> 2` yielding `4`.

* **Arithmetic right shift** "sign-extends" and fills the high bits with the sign bit of `x`. Therefore, when using signed operands, arithmetic right shift preserves the sign bit of the result.

> **Note:** Example
>
> If `y` is a two's complement 8-bit signed integer with bit pattern `1111 0001`, then `y >> 2` yields bit pattern `1111 1100`, where the rightmost `1` are shifted out. This is equivalent to `(char) -15 >> 2` yielding `-4`.
>

> **Warning:** Quick check
>
> Why don't we define logical shift and arithmetic shift for _left_ shifts?

> **Note:** Show answer
>
> Logically, a left shift moves the bit pattern to the left and inserts zeros. Arithmetically, left-shifting a number (regardless of its sign) multiplies it by a power of 2, which also inserts zeros. Therefore, arithmetic left shift and logical left shift are equivalent.

### Exercise

> **Tip:** Exercise
> After executing the code below, what is `y`?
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
> * **F.** Other
>

> **Note**: Show answer
>
> **B.** `0x3400`.
>
> * `N` is `0x000034FF`
> * `N << 0x10` is `0x34FF 0000`. We shift `N` left by 16 bits.
> * `(N << 0x10) >> 0x8` is `0x0034 FF00`. Because `N` is an unsigned integer, an arithmetic right shift by 8 bits inserts zeros, so it is equivalent to a logical right shift.
> * `N & (N << 0x10) >> 0x8` is `0x0000 3400`, as shown in the figure below. Note that both `0x34 & 0x00` and `0xFF & 0x00` are zero, because bitwise ANDing any value with 0 sets all bits to zero.
>

![Bitwise AND operation between 0x000034FF and 0x0034FF00, with the result 0x00003400. The middle byte is highlighted to show the bitwise AND between bytes 0x34 and 0xFF, where only the overlapping 1 bits are retained.](/learn/cs61c/assets/c-odds-and-ends-bit-shift.webp)

*the result of `N & (N << 0x10) >> 0x8`, namely `0x000034FF & 0x0034 FF00`*

>

## Words, Endianness

### Learning Outcomes

* Gain an intuitive understanding of how hardware word size affects the memory layout of compiled C programs.
* Distinguish between 32-bit and 64-bit architectures.
* Read the memory layout of a C program compiled on a little-endian machine.
* Understand how padding and packing affect the memory layout of members within C structs.

> **Note**: 🎥 Lecture video: Endianness
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 07.3 - RISC-V Intro: RISC-V add/sub Instructions" <https://www.youtube.com/embed/wXGhuhLKkqg>

### Word

What is in a word? In computer architecture, a hardware **word** is an important unit of data. Word size determines many aspects of computer structure and operation, from how the computer accesses memory to how the compiler translates a single C arithmetic operation into multiple assembly instructions. A 32-bit architecture has a word size of 32 bits, or 4 bytes. A 64-bit architecture has a word size of 64 bits, or 8 bytes.

In most modern architectures, word size usually determines (among other factors[^word]) the **maximum possible address**, and therefore the size of C pointers (see [Address Space](#words-endianness). A 32-bit architecture has 4-byte pointers; a 64-bit architecture has 8-byte pointers. Word size also usually determines the **smallest addressable or most efficiently addressable unit of memory**. On a 32-bit architecture, memory reads and writes are usually in units of 4 bytes; on a 64-bit architecture, in units of 8 bytes.

[^word]: Hardware word size is the natural unit of access in a computer and corresponds to the hardware register size (discussed in [later chapters](/courses/cs61c/learn/lec09#register-size)). Accordingly, this register size determines the smallest addressable unit of memory, the size of addresses, and so on.

We will discuss hardware words in more detail when we study instruction set architectures. For now, we use the concept of a word to remind ourselves that the memory layout produced by a compiled C program is *architecture-dependent*. Below, we discuss several architecture-dependent features of compiled programs.

### Address Space

**Address space** is the hypothetical range of addressable memory locations on a particular machine. For example, in a 32-bit architecture, a pointer can address $2^{32}$ locations in memory[^in-practice]. Because memory is byte-addressed and contiguous, the size of a program's address space is $2^{32}$ bytes (that is, 4 GiB, or “four gibibytes.” We will introduce this notation later).

[^in-practice]: This is true logically, but not in practice. Some memory regions are read/write protected; for example, accessing memory at address `0` (`NULL`) will cause an error.

> **Tip**: Quick Check
>
> In a 32-bit architecture, what is `sizeof(int *)`? `sizeof(char *)`?

> **Note**: Show Answer
>
> Pointers on a 32-bit architecture must be large enough to represent all possible addresses in the address space. The address space of a 32-bit architecture is $2^{32}$ byte addresses from `0x00000000` to `0xFFFFFFFF`. These addresses correspond to 32-bit bit patterns, so a pointer must be able to store 32 bits of information.
>
> Therefore, all pointers on a 32-bit architecture must be 4 bytes wide[^why-not-larger], so `sizeof(int *)` is `sizeof(char *)` is `sizeof(int **)` is 4.
>
> [^why-not-larger]: Why don't we make pointers on a 32-bit architecture larger than 4 bytes? The primary reason is storage efficiency; if a pointer address will never be larger than 4 bytes, don't waste space by allocating extra bytes. The secondary reason is convention; by definition, a 32-bit architecture defines [word size](#words-endianness), and word size defines pointer size.

### Another View of the Address Space

Before discussing our example, we want to share a memory diagram; it may be confusing at first glance, but it will be extremely useful when explaining the memory layout of any compiled C program.

Recall that memory on a 32-bit architecture is laid out as a very long array of $2^{32}$ bytes. Whether horizontally or vertically, a very long array cannot fit on any page. Instead, we use a visualization similar to the table below, which displays memory as 4 bytes per row, from low addresses to high addresses:

* In the rightmost four columns, the “xx” values refer to the data at each of the four bytes of memory (hypothetical or otherwise). These four bytes have consecutive memory addresses.
* The leftmost column indicates the *lowest* address of the bytes in that row, i.e., the address of the rightmost byte.
* In a given row, the rightmost byte has the lowest address, and the leftmost byte has the highest address. This is explained by the +3, +2, +1, and +0 headers.

| Address | +3 | +2 | +1 | +0 |
| :--- | :--- | :--- | :--- | :--- |
| `0x0` | xx | xx | xx | xx |
| `0x4` | xx | xx | xx | xx |
| `...` | ... | ... | ... | ... |
| `0xFFFFFFF8` | xx | xx | xx | xx |
| `0xFFFFFFFC` | xx | xx | xx | xx |

> **Note**: Example Byte Addresses
>
> * The “xx” in the upper right is at address `0x0000000`, or `0b0000 0000 ... 0000 0000`. This is the lowest possible address in the 32-bit address space.
> * The “xx” in the upper left is at address `0x00000003`, or `0b0000 0000 ... 0000 0011`.
> * The “xx” in the lower right is at address `0xFFFFFFC`, or `0b1111 1111 ... 1111 1100`.
> * The “xx” in the lower left is at address `0xFFFFFFFF`, or `0b1111 1111 ... 1111 1111`. This is the highest possible address in the 32-bit address space.
>

This visualization has a notable feature: the addresses in the left column are all multiples of 4. This layout actually aligns our memory layout by **word**, because a word in a 32-bit architecture is 4 bytes.

This visualization has a confusing feature: “lower” addresses are in earlier rows, while “higher” addresses are in later rows. For those of us who value meaningful naming conventions, this is not ideal. However, when using a debugger like `gdb` to display a large range of memory, command-line output typically shows data starting from lower addresses first, just like in this visualization.

### Compiled Program Example

Suppose the following C program is compiled on a 32-bit architecture and produces the memory layout in the table below.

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

| Address | +3 | +2 | +1 | +0 |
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

> **Tip**: Quick Check
>
> Determine the addresses of `value` and `str1`.

> **Note**: Show Answer
>
> Recall that the address where a value is stored is the **lowest** address among the bytes of that value.
>
> * `value` (the 32-bit signed integer 305419896 in decimal) has four bytes: `0x12`, `0x34`, `0x56`, and `0x78`. The lowest address among these four bytes is the address of byte `0x78`, which is `0x7FFFE168`.
>
> * `str1` is the C string `"hi!"`, which has four bytes, including the null terminator: `'h'`, `'i'`, `'!'`, `'\0'`. The lowest address among these bytes is the address of `'h'`, which is `0x7FFFE16C` + 2, that is, `0x7FFFE16E`.
>

This memory layout has two architecture-dependent aspects:

1. The bytes of `value` appear to be stored in “reverse” order. The least significant byte `0x78` has the lowest address!
1. The address of the word-sized `value` is `0x7FFFE168`, which is a multiple of four.

Combining these two observations, the architecture is **little-endian**, and 32-bit integers (and perhaps other word-sized values) are **word-aligned**.

### Endianness

When data occupies multiple consecutive bytes in memory, the computer must determine which of these bytes is stored at the lowest address. This decision is usually determined by the hardware architecture and the order in which bytes are read from memory.

This property is called **endianness**.[^gulliver] For a given word:

* A **little-endian** machine stores the *least* significant byte first, at the lowest address of the word.
* A **big-endian** machine stores the *most* significant byte first, at the lowest address of the word.

The choice of endianness is a convention[^endianness]. Almost all modern computer architectures are little-endian.

> **Tip**: Quick check
>
> How does the diagram in the table above help us read 32-bit integers?

> **Note**: Show answer
>
> This 32-bit architecture is **little-endian**. We know this because the least significant byte of integer `0x12345678` is `0x78`, which is stored first at the lowest address.
>
> In the table above, the data columns are enumerated in reverse order: +3, +2, +1, +0. This helps us read the number in **human format**, for example, `0x12` on the left and `0x78` on the right.
>

Read more about endianness on [Wikipedia](https://en.wikipedia.org/wiki/Endianness).

[^gulliver]: The terms “little-endian” and “big-endian” originate from Jonathan Swift's _Gulliver's Travels_ (1726) and were coined by Danny Cohen. Read Internet Experiment Note [Holy Wars and a Plea for Peace](https://www.rfc-editor.org/ien/ien137.txt) for more information.

[^endianness]: Endianness can also refer to the order in which bytes are transmitted over networks and other data communication media; most modern Internet networks prefer big-endian. See a relatively interesting discussion on [Reddit](https://www.reddit.com/r/learnprogramming/comments/1emdohb/can_someone_explain_to_me_why_therere_big_endian/).

#### Running the Demo

The following instructions are mainly for reference. We recommend completing Lab 02 first so that you have some experience with `gdb`. Note that to connect `gdb` to the source file, you need to run the `make` command below, which compiles the program with debugging symbols.

> **Note**: Demo gdb commands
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

### Alignment

#### Word Alignment

A key operation defined by the hardware word is memory access. As we will see, many architectures are optimized for *word-aligned* memory access. This means that when a complete word is located at a memory address that is an integer multiple of the word size, accessing it is very fast. For a 32-bit architecture, this means reading 4 bytes, where the first byte is located on a 4-byte boundary.

Among the four variables in the word-program, only `value` is one word in size. Therefore, the compiler has aligned `value` to a word boundary. The values of the other variables `str1`, `str2`, and `short_val` are not word-sized, so they do not have this constraint.

#### Struct Alignment

Let's revisit the concept of `struct` and consider how much space each declared `struct` occupies.

From [Wikipedia](https://en.wikipedia.org/wiki/Data_structure_alignment):
Data structure alignment refers to the way data is arranged and accessed in computer memory. It consists of three separate but related issues: data alignment, data structure padding, and packing.

_Data alignment_ means aligning elements according to their natural alignment. To ensure natural alignment, it may be necessary to insert some _padding_ between structure elements or after the last element of a structure. For example, on a 32-bit machine, a data structure containing a 16-bit value followed by a 32-bit value can have 16 bits of padding between the 16-bit value and the 32-bit value so that the 32-bit value is aligned to a 32-bit boundary. Alternatively, the structure can be _packed_, omitting padding, which may cause slower access but saves 16 bits of memory.

Consider the `foo` struct:

```c
struct foo {
    int32_t a;
    char b;
    struct foo *c;
}
```

Taken individually, a 32-bit integer, a character, and a structure pointer occupy a total of 9 bytes. However, when they are declared together as a structure, the C compiler often chooses to introduce **padding** into the structure itself to align the structure's members. Padding the structure allows operations on its members to take advantage of the same speedup brought by word alignment, just as if these members were declared separately.

| +3 | +2 | +1 | +0 |
| :--- | :--- | :--- | :--- |
| AA | AA | AA | AA |
| xx | xx | xx | BB |
| CC | CC | CC | CC |

> **Note:** Explanation
>
> Suppose we declare `struct foo s;` and compile the program for a 32-bit architecture. We might see the memory layout in the table above.
>
> - AA represents the four bytes occupied by `s.a`. `sizeof(s.a)` is 4.
> - BB represents the single byte occupied by `s.b`. `sizeof(s.b)` is 1. The exact alignment of `s.b` depends on the specific implementation.
> - CC represents the four bytes occupied by `s.c`. `sizeof(s.c)` is 4.

Ultimately, the `struct` declaration is just a guideline for how to arrange a bunch of bytes into a "bucket." The exact size of the struct—and the order of fields within the struct type—depends on the C compiler and whether it is optimizing for padding or packing. We recommend that you always check the size with a debugger such as `gdb`.

## Linked List: add_front

### Learning Objectives

* Write code that uses structs and typedefs with dynamic memory
* Practice using `malloc` to allocate memory on the heap
* Write code that uses functions with double pointers.

In this section and the [next section](https://notes.cs61c.org/content/c-odds-and-ends/ll-full#sec-ll-full), we will see an example that uses structs, pointers, and dynamic memory (the heap) to implement a linked list of C strings.

> **Warning:** Different code, different learning objectives
>
> The code in this section and the [next section](https://notes.cs61c.org/content/c-odds-and-ends/ll-full#sec-ll-full) differs in the declaration of the linked list head. This is intentional, to focus on different learning outcomes:
>
> * This section practices double pointers.
> * The [next section](https://notes.cs61c.org/content/c-odds-and-ends/ll-full#sec-ll-full) intentionally abstracts the definition of the linked list interface from its implementation.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 05.2 - C Memory Management: Linked List Example"<https://www.youtube.com/embed/sJaSIlZzBPk?si=4Ar6Alh95EZZrdg>

>

The code discussed in these course notes differs slightly from the lecture video:

* Naming conventions have been updated to be closer to C style (for example, `snake_case`; typedefs are suffixed with `_t`)
* The course notes code presents a more realistic linked list scenario, in which the `head` pointer is declared in `main` and then updated through the `add_to_front` function (hence the double-pointer parameter)

### `node_t` Struct

**A linked list** is a data structure that can be described recursively, whose definition is given in [the following](#linked-list-add_front):

```c
typedef struct _node node_t;
struct _node {
    char *data;
    node_t *next;
};
```

Each `node_t` has two fields: `data`, which has a pointer (for example, the node “stores” a string), and `next`, which is a pointer to another `node_t`. The recursive structure means that a node's `next` pointer points to another `node_t`, which in turn points to the next `node_t`, and so on, until the `next` member of the last node is `NULL`, indicating the end of the linked list.

To make the code more concise, we use `typedef`. Line 1 declares `node_t` as an alias for `struct _node`, which has been forward-declared but not yet defined. Starting from line 2, the fields of `struct _node` are defined.[^typedef-struct]

[^typedef-struct]: Read about the `typedef` and `struct` conventions on [StackOverflow](https://stackoverflow.com/questions/71270954/how-to-properly-use-typedef-for-structs-in-c).

### Linked List Code: `add_to_front`

Let's look at the code for adding a string to an existing linked list.

In the code [below](#linked-list-code-add_to_front), `head` is defined as a pointer to the first node in the linked list. The linked list starts out empty, i.e., `head` points to nothing (`NULL`). Then, line 4 calls `add_to_front`. After returning from this call, we expect that `head` should now point to a node containing a *copy* of the passed-in string.[^ll-str-malloc]

[^ll-str-malloc]: Students often ask why `add_to_front` creates a node pointing to a _copy_ of the string. After all, the string already exists, so why not just point to it? My view is: `add_to_front` is creating a new node, and ideally the node's data should be controlled by the node itself. If we push allocation/deallocation of node memory to the node function, we can reduce the risk of the node's data containing a dangling pointer. Finally, most linked-list applications modify node data; we first copy string constants into dynamic memory so that they can be modified.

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

Consider the `add_to_front` function above. This function takes two pointers: one pointing to the linked list (a **double pointer** `node_t **head_ptr`) and one to a string `char * data`.
Recall that pointers are a lightweight way to pass data into a function, even when the linked list or string itself is quite large.

But why use a double pointer? We will discuss this after tracing through the code line by line.

#### [Line 4](#linked-list-code-add_to_front): `main`

The first argument passed in is an address (`&head`); in other words, `head_ptr` is a **pointer** to `head`. The second argument passed in is a string constant (i.e., a read-only array). Although C is pass-by-value, array arguments decay to a pointer to the first element, so `data` is a pointer to the first character in that string constant.

![Argument binding for add_to_front: head_ptr receives the address of head, head's current value is NULL, data points to the string constant abc, and the string ends with a terminating null byte.](/learn/cs61c/assets/c-odds-and-ends-ll-line04.webp)

*`add_to_front` Parameter Assignment*

#### [Line 9](#linked-list-code-add_to_front): Allocate heap space for the new node

This `malloc` call creates a new `node_t` struct in dynamic memory (i.e., the heap). In the diagram, `node` points to the newly allocated `node_t` at heap address `0x300`. At this point, the node's contents—including the `data` and `next` fields—are just garbage values, because C does not initialize them for you.

![After the node is allocated, the local pointer node holds the heap address 0x300 of the new node_t, and the data and next fields of that node_t are still uninitialized.](/learn/cs61c/assets/c-odds-and-ends-ll-line09.webp)

*Line 9*

#### [Line 10](#linked-list-code-add_to_front): Allocate heap space for the new node's string

Right side: This `malloc` call creates a new character array in dynamic memory. Before copying the string, we make space for it on the heap[^ll-str-malloc].

A string is defined as a null-terminated character array; therefore, allocating space for a string with `malloc` always involves `strlen(string) + 1`. We use `strlen(string)` to find out how long the string is, but remember that `strlen` does not include the null terminator. If the string is `"abc"`, `strlen` will say three, but you actually need four to include `'\0'`.

Left side: the pointer returned by `malloc` is then set, using arrow notation (`node->data`), to the `data` field of `node`; arrow notation is a pointer-based way to follow `node` to find its `data` field.

![After allocating storage space for the string, node->data is set to heap address 0x350, which points to four uninitialized bytes reserved for abc and the null terminator.](/learn/cs61c/assets/c-odds-and-ends-ll-line10.webp)

*Line 10*

#### [Line 11](#linked-list-code-add_to_front): `strcpy` string data

Once we have reserved that uninitialized space, we call `strcpy` (string copy) to copy the value over. This copies the characters `'a'`, `'b'`, `'c'`, and a null terminator into our newly allocated space.[^ll-str-strcpy]

[^ll-str-strcpy]: `strcpy` is a scary function. From the `man` page: “`strcpy(dst, src)` copies the string pointed to by `src` into the string at the buffer pointed to by `dst`. The programmer is responsible for allocating a destination buffer large enough, that is, `strlen(src) + 1`.”

![After strcpy is executed, the heap bytes at node->data contain a, b, c, and the null terminator, while node->next is still uninitialized.](/learn/cs61c/assets/c-odds-and-ends-ll-line11.webp)

*Line 11*

#### [Line 12](#linked-list-code-add_to_front): Update the new node's next pointer

Next, we set the `next` field of `node`. This is a good example of sharing; the new node's next pointer now points to the original head of the linked list. Note that we use `*head_ptr` (a pointer to a pointer to a node) to dereference. In this case, `head_ptr` _points to_ `NULL`, so dereferencing `head_ptr` yields the address `NULL`, which we copy into the struct.

![Setting node->next to *head_ptr stores NULL in the next field, making the new node the tail node of a single-node linked list.](/learn/cs61c/assets/c-odds-and-ends-ll-line12.webp)

*Line 12*

#### [Line 13](#linked-list-code-add_to_front): Update the linked list head

Finally, we must update the head of the linked list, which is defined as a pointer to the first node in the linked list. “head” is currently `NULL`, but should be updated to `0x300`, which is the address of the struct we just created, and by definition is what `node` points to. Therefore, we just need to set `*head_ptr` (the value pointed to by `head_ptr`) to `node` (0x300).

![Updating *head_ptr to node writes 0x300 into head, so the linked list head now points to the newly allocated node, whose data points to abc.](/learn/cs61c/assets/c-odds-and-ends-ll-line13.webp)

*Line 13*

#### [Line 4](#linked-list-code-add_to_front) Return after function call `main`

Recall that variables declared in a function are reclaimed by the stack after the function exits. The heap-allocated `node_t` struct and string will remain, but the local pointer `node` will disappear. However, we can still keep track of the nodes we created because the double pointer lets us directly update the value of our `head` variable.

![State after returning to main: the local variable node has disappeared, but head now stores 0x300 and can still reach the heap node and the copied string abc.](/learn/cs61c/assets/c-odds-and-ends-ll-line05.webp)

*Returning from the function call on line 4*

### Conclusion

This example shows how to skillfully use structs and pointers in C. We will continue to show you more examples to make you more familiar with how memory management works. Good luck, and see you in the next section!

## Linked List: Complete Implementation

### Learning Outcomes

* Implement a linked list data structure in C.
* Use a header file (`.h`) to abstractly separate the linked list interface from the linked list implementation.

Building on [the previous section](#linked-list-add_front), we implement a complete set of functionality for the linked list.

> **Warning**: Different code, different learning objectives
>
> The code in this section differs from the code in [the previous section](#linked-list-add_front) in the declaration of the linked list head. This is intentional, to focus on different learning outcomes:
>
> * [the previous section](#linked-list-add_front) is an exercise in double pointers.
> * This section intentionally abstracts the linked list definition away from its implementation.
>
> The main takeaway of this section is the separation of header files and source files. At least as of Spring 2026, this course does not expect you to need to define your own header files.[^temperature]
>
> [^temperature]: If you are curious, [Wikibooks](https://en.wikibooks.org/wiki/C_Programming/Headers_and_libraries) provides a comprehensive and up-to-date example of a simple temperature library, with more explanation than is provided here.

### Linked List Library

In this section, we want to implement a linked list in C for others to use.

* **Create** a linked list.
* **Add** a new node (containing a copy of the provided string) to the front of the linked list.
* **Print** all strings in the linked list.
* **Free** and delete the linked list.

#### Header Files and Source Files

Ideally, we want to hide the internal details of the implementation when providing an external description of the linked list. C provides a simple convention to achieve this: **header files** (`.h` header files) and **source files*** (`.c` files).

* Header file: declare `struct` names or `typedef`s, declare function signatures, etc.
* Source file: implement functions, etc.

After doing this, we can compile the source file and distribute our linked list as its header file and a compiled source binary. Another programmer then needs to include the header file (for example, using `#include <linked_list.h>`), but does not need to recompile the source binary.

We will discuss this compilation and linking process in later chapters.

### Specify: `linkedlist.h`

To avoid polluting the global namespace, we will prefix function names with `list_`. The following header file defines the linked list interface:

Header file: `linkedlist.h`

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

Note:

* Lines 1-2: These macros prevent duplicate inclusion, for example, if this header file is included by multiple C files in the project.
* Line 4: This is a **forward** declaration. It is "forward" because we have not yet defined `struct _node` (we define it together with its implementation in the source file).
* Lines 4-5: The struct names `struct _node` and `struct _linked_list` are opaque because library users do not need to explicitly use `_node` and `_linked_list`, so we prefix the names with `_`.

### Implementation: `linkedlist.c`

Source file: `linkedlist.c`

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

**Note:**

* Lines 6-13: Because the header file has already defined `typedef`, we can use `typedef` directly in function declarations. However, the definitions of `struct _node` and `struct _linked_list` must still use their opaque `struct` names.
* Line 31: As mentioned earlier, this implementation differs slightly from `add_to_front` in [the previous section](#linked-list-add_front).
* Lines 49-50: We must free the heap-allocated `data` string before freeing the node `current` itself, not the other way around. Doing so prevents us from using `current` after it has been freed.

### Usage: `list_demo.c`

Now let's use this linked list interface in the program below.

Example program `list_demo.c`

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

Note:

* Line 1: We do not include the `linkedlist.c` source file! Including the header file `linkedlist.h` is enough to forward-declare the required structs and function names for use in `main`.
* Line 4: The `void` in the parameters of `main` specifies that `main` does not accept any command-line arguments.[^main-void]

[^main-void]: Whether this declaration is preferable to, say, `int main()` is debatable. See [StackOverflow](https://stackoverflow.com/questions/12225171/difference-between-int-main-and-int-mainvoid).

#### Running the Demo

The demo below is for reference only.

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

This course does not require you to write Makefiles, so if you're curious, you can click below.

> **Note:** Expand to view the contents of `Makefile`
>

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

### Conclusion

We can implement a library API (application programming interface) in C.

* Header files in `.h` files specify the API. Be careful with naming to avoid polluting the global namespace!
* Implement the API in `.c` files (these files should `#include` `.h` files)
* Use them in other `.c` files (these files should also `#include` `.h` files)

## Summary

### Final Summary$\dots$

### Exercises

Test your knowledge!

#### Short Exercises

**Official Exercises (try it yourself first, then expand the solution to check)**

1. After initializing `arr`, fill in the memory contents for each system. Assume `arr` starts at memory address `0x1000`.

```
uint32_t arr[2] = {0xD3ADB33F, 0x61C0FFEE};
```

**(a)** Little-endian system

|        | +0    | +1    | +2    | +3    |
|--------|-------|-------|-------|-------|
|        | ...                   |
| `0x1000` |       |       |       |       |
| `0x1004` |       |       |       |       |
|        | ...                   |

**(b)** Big-endian system

|        | +0    | +1    | +2    | +3    |
|--------|-------|-------|-------|-------|
|        | ...                   |
| `0x1000` |       |       |       |       |
| `0x1004` |       |       |       |       |
|        | ...                   |

<details>
<summary>Official solution</summary>

**(a)** Little-endian system

|        | +0    | +1    | +2    | +3    |
|--------|-------|-------|-------|-------|
|        | ...                   |
| `0x1000` | `0x3F` | `0xB3` | `0xAD` | `0xD3` |
| `0x1004` | `0xEE` | `0xFF` | `0xC0` | `0x61` |
|        | ...                   |

**(b)** Big-endian system

|        | +0    | +1    | +2    | +3    |
|--------|-------|-------|-------|-------|
|        | ...                   |
| `0x1000` | `0xD3` | `0xAD` | `0xB3` | `0x3F` |
| `0x1004` | `0x61` | `0xC0` | `0xFF` | `0xEE` |
|        | ...                   |

</details>