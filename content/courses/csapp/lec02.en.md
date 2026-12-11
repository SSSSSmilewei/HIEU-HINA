> These lecture notes were compiled by the HINA Association from the official CMU 15-213/18-213 Fall 2015 slides and from Computer Systems: A Programmer's Perspective (3rd edition) for bilingual instruction on this site; concepts and examples remain the copyright of the original course staff and textbook authors, and are provided for on-campus, non-commercial study only.

## Lecture 2: Bits, Bytes, and Integers (Part 1)

From this lecture the course enters its first technical unit: data representation. Computers have no "numbers", only bits; what those bits mean depends on conventions. This lecture builds the conventions: how bits form bytes and words, how hexadecimal simplifies notation, how multi-byte data is laid out in memory, the standard idioms of Boolean algebra and bit-level operations, and the two most important encodings of integers—unsigned and two's complement. The next lecture builds arithmetic on top of them.

### 2.1 Everything Is Bits

Why binary? Because two well-separated voltages are far more reliable to build with than ten: bistable elements store bits easily, and transmitting 0/1 over a noisy wire does not corrupt them. Each bit (binary digit) is 0 or 1—nothing more.

The same bit string means completely different things under different conventions: as an integer, `0011 0000` is 48; as an ASCII character it is `'0'` (code 0x30); as a machine instruction it might be an add. The computer does not "know" what its bits are—**conventions** (encodings plus program logic) give them meaning. One level deeper, the same integer 15213 has three notations: decimal 15213, binary 11101101101101, hexadecimal 0x3B6D—three spellings of one bit string; the next section's hexadecimal exists precisely so humans can read those bits. Understanding representation means understanding these conventions, and where they collide.

### 2.2 Bytes, Words, and Data Sizes

A byte is 8 bits and the basic addressable unit: number every byte in memory (with an address), and you get one enormous array of bytes. "Everything has an address" is the setup that runs through the course: machine code lives at some address range, global variables in another, locals and call frames on the stack, malloc'd blocks in the heap. An address is a 64-bit (8-byte) number, so pointer types on a 64-bit machine are 8 bytes too. The word size is the nominal size of addresses: a 32-bit machine has 32-bit addresses and at most $2^{32}$ bytes (4 GB) of memory; a 64-bit machine can in principle address $2^{64}$ bytes (about 18 EB).

The sizes of C's data types on typical machines are (the x86-64 column is this course's machine):

| C type | Typical 32-bit | Typical 64-bit | x86-64 |
| --- | --- | --- | --- |
| char | 1 | 1 | 1 |
| short | 2 | 2 | 2 |
| int | 4 | 4 | 4 |
| long | 4 | 8 | 8 |
| float | 4 | 4 | 4 |
| double | 8 | 8 | 8 |
| pointer | 4 | 8 | 8 |

Two notes: first, `long` is 4 bytes on 32-bit machines but 8 bytes on x86-64, so old code that stores pointers in `long` needs care when ported; second, pointer size follows the word size, so pointers in 32-bit and 64-bit programs are entirely different. Addresses of successive objects of the same type differ by the type size: consecutive `int`s are 4 apart, consecutive `long`s 8 apart. Verifying takes one line: printf("%zu %zu %zu\n", sizeof(int), sizeof(long), sizeof(char));—on x86-64 this prints 4 8 1. Remember size_t as well: it is the unsigned type "wide enough for any object's size", 8 bytes on 64-bit machines, and it returns when Section 2.10 discusses conversion traps.

### 2.3 Hexadecimal Notation

A byte has 256 possible values: 8 binary digits are too long to write, decimal digits do not match bits, so we use hexadecimal (base 16): one hex digit is exactly 4 bits, one byte exactly two hex digits. C prefixes hex constants with `0x`, as in `0xFA1D37B`.

| Hex | Decimal | Binary | Hex | Decimal | Binary |
| --- | --- | --- | --- | --- | --- |
| 0 | 0 | 0000 | 8 | 8 | 1000 |
| 1 | 1 | 0001 | 9 | 9 | 1001 |
| 2 | 2 | 0010 | A | 10 | 1010 |
| 3 | 3 | 0011 | B | 11 | 1011 |
| 4 | 4 | 0100 | C | 12 | 1100 |
| 5 | 5 | 0101 | D | 13 | 1101 |
| 6 | 6 | 0110 | E | 14 | 1110 |
| 7 | 7 | 0111 | F | 15 | 1111 |

You need no formulas, just two entry points. Hex to decimal: expand by place value, e.g. $0x164 = 1 \times 256 + 6 \times 16 + 4 = 356$. Decimal to hex: divide by 16 repeatedly; e.g. $35 = 2 \times 16 + 3$, so $0x23$. Converting to or from binary is even easier: group bits by four and read them off; $0xFA1D$ is `1111 1010 0001 1101`. A useful trick: go from decimal to a nearby power of two first and correct afterwards (as in $2047 = 2^{11}-1 = 0x7FF$)—usually faster than long division. Another entry point for fast mental math is memorizing a few anchors: $2^4 = 16$ (one hex digit), $2^8 = 256$ (one byte), $2^{16} = 65536$ (0x10000), $2^{32} \approx 4.29 \times 10^9$. See 0x10000 and instantly think "64 KB"; 0x100000 is "1 MB"—nine out of ten hex constants in systems code look like this.

### 2.4 Addresses and Byte Ordering

A multi-byte object occupies consecutive bytes, which raises a question: **which byte goes at the lowest address?** Two conventions coexist: little endian puts the least significant byte at the lowest address; big endian puts the most significant byte there. x86-64 and ARM chips running Android/iOS/Windows are little endian; many older workstations and the network byte order are big endian. The word "endianness" comes from Gulliver's Travels, satirizing two empires warring over whether eggs should be cracked at the big end or the little end—a meaningless choice elevated to a matter of faith; real byte order is equally innocent, requiring only that both sides agree.

Suppose the variable `x` has the 4-byte value `0x01234567` at address `0x100`; the two kinds of machines store it as:

```text
                    0x100  0x101  0x102  0x103
big endian           01     23     45     67
little endian        67     45     23     01
```

When does byte order bite you? First, network transmission is specified big endian (network byte order); on little-endian machines you must convert with the `htonl`/`ntohl` family, or port 80 is read as 20480 on the other end. Second, when reading disassembly, the machine-code bytes are listed in increasing address order, so multi-byte immediates on little-endian machines must be read **backwards**: in `81 c3 ab 12 00 00`, the 4-byte constant is `0x000012ab`, not `0xab120000`. Third, the same binary data is interpreted differently on machines with different byte orders. The slides demonstrate it live: the machine-code bytes of the instruction `add $0x12ab,%ebx` are `81 c3 ab 12 00 00`—the immediate 0x000012ab appears "reversed" as ab 12 00 00. Reading disassembly on a little-endian machine requires this byte-reversal as muscle memory.

To see for yourself how your machine stores data, cast a pointer to `unsigned char *` and print the object byte by byte:

```c
typedef unsigned char *pointer;

void show_bytes(pointer start, size_t len)
{
    size_t i;
    for (i = 0; i < len; i++)
        printf("%p\t0x%.2x\n", start + i, start[i]);
    printf("\n");
}
```

On a little-endian machine (this course's x86-64), the bytes of `int a = 15213;` print as `6d 3b 00 00`—least significant byte `0x6d` at the lowest address; the same code on a big-endian machine prints `00 00 3b 6d`. Strings are unaffected: the character codes of `"15213"` (`31 35 32 31 33 00`) appear in the same order on both machines, which is why plain text files are portable. Call the same function on an int a = 15213, a long b = -15213, a pointer p = &b, and a string, and you can lay out each type's byte pattern with your own hands; this is the classic use of show_bytes, and printing bit patterns is a common debugging tool in the on-site Data Lab.

### 2.5 Boolean Algebra

Encode true as 1 and false as 0, and logical reasoning becomes algebra. This is the Boolean algebra founded by George Boole in the 19th century, with four basic operations: AND (written `&`), OR (`|`), NOT (`~`), and exclusive-or (XOR, `^`).

| a | b | a AND b | a OR b | a XOR b | NOT a |
| --- | --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | 0 | 1 |
| 0 | 1 | 0 | 1 | 1 | 1 |
| 1 | 0 | 0 | 1 | 1 | 0 |
| 1 | 1 | 1 | 1 | 0 | 0 |

C adopted all four operators for any integral type, operating **bit-wise**: treat the operands as equal-length bit vectors and compute each position independently. For example, `~0x41` (0100 0001, complemented) gives `0xBE`; `0x69 & 0x55` gives `0x41`; `0x69 | 0x55` gives `0x7D`. Distinguish the bit-wise operators `& | ~ ^` from the logical operators `&& || !`: the latter treat any nonzero value as true, return exactly 0 or 1, and short-circuit—hence the idiom `p && *p` for pointer checks.

XOR has several everyday properties: $x \oplus x = 0$, $x \oplus 0 = x$, plus commutativity and associativity. That is why XOR-ing twice with the same value restores the original—classic in-place swaps, zeroing bit vectors, and simple ciphers all rely on it. One more easily-confused pair: `~x` is "complement every bit" (0x41 becomes 0xBE), while `!x` is "logical not" (any nonzero becomes 0, zero becomes 1). The interview favorite "swap two integers without a temporary" is three XORs: `a ^= b; b ^= a; a ^= b;`—essentially "restore by xoring twice" applied twice.

### 2.6 Masks and Bit-Level Tricks

A mask is a constant that selects or screens particular bits, usually paired with `&`. These patterns are everywhere in systems code:

```c
x & 0xFF        /* extract the low-order byte */
x | 0x80        /* set bit 7 */
x & ~0x7F       /* clear the low-order 7 bits */
x ^ 0x55        /* flip the even-numbered bits */
x & (x - 1)     /* clear the lowest set bit */
```

The first four lines in one sentence: AND-ing a bit with 1 keeps it, with 0 clears it; OR-ing with 1 sets it; XOR-ing with 1 flips it. The last line is the famous "clear the lowest set bit": `x - 1` turns the lowest 1 of x into 0 and all the 0s to its right into 1s, so the AND wipes exactly that bit. It tests powers of two (`x & (x-1)` is 0 iff x is a power of two or 0), counts set bits (repeatedly clear the lowest until zero), finds free slots in bitmaps, and more. Half the puzzles in Data Lab are combinations of these tricks. Work through clearing the lowest set bit with $x = 40$ (0b101000): $x - 1 = 39$ is 0b100111; AND them to get 0b100000 = 32—the lowest set bit vanishes exactly. In the other direction, $x \& (-x)$ keeps only the lowest set bit (the core trick of binary indexed trees). Do not memorize these identities; compute them twice by hand and they become instinct.

### 2.7 Shift Operations

Left shift `x << k`: the bit vector moves left k positions; fill 0s on the right, discard the high bits. Right shift `x >> k` comes in two flavors: the **logical shift** fills 0s on the left; the **arithmetic shift** fills copies of the original most significant (sign) bit. For unsigned values the two look the same; for negative values they differ dramatically.

```text
Argument x:            01100010
x << 3                 00010000
Log. >> 3              00001100
Arith. >> 3            00001100

Argument y:            10100010
y << 3                 00010000
Log. >> 3              00010100
Arith. >> 3            11110100
```

C's rules: left shift always fills 0s; right shift is logical for unsigned, and implementation-defined for signed—in practice, mainstream compilers (including this course's gcc) use the arithmetic shift. Java spells the two apart as `>>>` versus `>>`. The shift amount is taken modulo the word width: on x86-64, shifting a `w`-bit operand only looks at the low $\log_2 w$ bits of the count, so `x >> 36` on an int is really `x >> 4`. What a signed right shift of a negative number *means* mathematically—dividing by $2^k$ with floor or with truncation—is a central topic of the next lecture. Two trappable details: first, the shift count must be nonnegative and less than the width—the modulo behavior is wiring, not permission; second, left-shifting a negative value, or any out-of-range count, is undefined behavior in C, and code-audit tools flag it on sight. Java is stricter; the distinction between `>>>` and `>>` is written into the language specification.

### 2.8 Unsigned and Two's Complement

The simplest encoding of integers is unsigned: read the $w$ bits directly as a binary number.

$$B2U_w(\vec{x}) = \sum_{i=0}^{w-1} x_i \cdot 2^i$$

Nearly every machine in the world encodes signed integers with two's complement: the most significant bit carries a negative weight. Given the bit vector $\vec{x} = x_{w-1} \cdots x_1 x_0$:

$$B2T_w(\vec{x}) = -x_{w-1} \cdot 2^{w-1} + \sum_{i=0}^{w-2} x_i \cdot 2^i$$

A 16-bit `short` makes the contrast concrete. The unsigned encoding of 15213 is `3B 6D`; the two's-complement encoding of -15213 is `C4 93`, with the top bit 1, exactly equal to $65536 - 15213$:

| Value | Hex | Binary |
| --- | --- | --- |
| x = 15213 | 3B 6D | 00111011 01101101 |
| y = -15213 | C4 93 | 11000100 10010011 |

Check y digit by digit: $-32768 + 16384 + 4096 + 512 + 256 + 64 + 32 + 16 + 2 + 1 = -15213$. The elegance of two's complement: the addition circuitry is shared with unsigned, and negative numbers need no special handling. The name "two's complement" hides in this table too: the encoding of -15213 is exactly the complement-and-add-one transform of 15213, i.e. the encoding of $2^{16} - 15213$—"complement" means completed to the modulus. The bit-level identity $-x = \sim\!x + 1$ from last lecture now has a visible instance.

The boundary values of both encodings are worth memorizing (for w=16 and w=32):

| Name | Formula | w = 16 | w = 32 |
| --- | --- | --- | --- |
| UMax (largest unsigned) | $2^w - 1$ | 65535 | 4294967295 |
| TMax (largest two's complement) | $2^{w-1} - 1$ | 32767 | 2147483647 |
| TMin (smallest two's complement) | $-2^{w-1}$ | -32768 | -2147483648 |

Note the famous **asymmetry**: $|TMin| = TMax + 1$—the negative direction has one more value than the positive; and $UMax = 2 \times TMax + 1$. Every w-bit pattern corresponds to **exactly one** integer under each encoding, and each representable integer maps back to exactly one pattern—so the two maps invert cleanly. The asymmetry has a single cause: with a negative top-bit weight, the pattern "all zeros with a single top 1" (TMin) has no positive counterpart.

### 2.9 Sign Extension and Truncation

Converting a small type to a larger one (e.g. `short` to `int`) must preserve the value. For unsigned, pad with zeros; for two's complement, use **sign extension**: replicate the most significant (sign) bit k times into the new high bits. For example, `short y = -15213` (`C4 93`) becomes `FF FF C4 93` as an `int`—high bytes all ones, value unchanged—while the positive 15213 extends with zeros (`00 00 3B 6D`). It is easy to verify the algebra: the added high bits contribute $2^{w-1} - 2^{w-1}$ terms that cancel exactly, leaving the value intact. C compilers do this automatically; the bit pattern "turns red", but the value does not change. Set the two encoding tables side by side and an exact relation appears: the unsigned readings of x and y sum to $15213 + 50323 = 2^{16}$—the encoding of y is precisely "$2^{16}$ minus 15213". This difference structure also powers Section 2.10's conversion rules: the signed-versus-unsigned gap can only be 0 or $2^w$, never a third value.

In the other direction, converting a large type to a small one (truncation) simply discards the top $w-k$ bits and reinterprets the rest: for unsigned the result equals the value mod $2^k$; for two's complement the bits equal that remainder (re-read as a signed value). For example, the `int` 0x00007BAC truncated to `char` is 0xAC, i.e. -84 as a signed char. Small values usually survive truncation unchanged, so the program "looks fine"—until the numbers grow and it silently breaks, a classic source of hidden bugs. A sneakier form appears in protocol parsing: stuff a 16-bit length field from a network packet into an 8-bit unsigned char, and 300 becomes 44 (300 mod 256), which the peer then parses as 44—"sporadic" packet corruption is very often exactly this silent truncation. At the assembly level (Lecture 5) you will meet these two conversions again: promoting a signed char to int emits movsbq, an unsigned char emits movzbl—two instructions matching this section's sign and zero extension.

### 2.10 Conversion Rules in C and Two Classic Traps

Casting between signed and unsigned in C **preserves the bit pattern and reinterprets it**: numerically that means adding or subtracting $2^w$. For instance, `11111110` as a `short` is -2 in two's complement; cast to unsigned it reads 65534—same bits, value 65536 apart.

Worse is the **implicit conversion**: when signed and unsigned appear in one expression, the signed operand is silently converted to unsigned—including for the comparison operators `<`, `>`, `==`. For 32-bit ints:

| Expression | Comparison type | Result | Why |
| --- | --- | --- | --- |
| -1 < 0 | signed | true | as expected |
| -1 > 0U | unsigned | true | -1 becomes 4294967295 |
| 2147483647 < 2147483648U | unsigned | true | right side is unsigned |
| 2147483647 > (int)2147483648U | signed | true | right side is -2147483648 again |
| (unsigned)-1 > -2 | unsigned | true | both go unsigned |

The most classic trap catches even veterans: `sizeof` returns `size_t` (unsigned), so the following "obviously true" condition is actually false—`-1` becomes a huge unsigned value:

```c
int main(void)
{
    /* Both operands "look" fine, but sizeof yields size_t
       (unsigned), so -1 becomes a huge unsigned value. */
    if (sizeof(int) > -1)
        printf("branch A: looks right\n");
    else
        printf("branch B: actually taken\n");
    return 0;
}
```

On x86-64 gcc this prints `branch B: actually taken`: `sizeof(int)` is the `unsigned long` 4, `-1` converts to $2^{64}-1$, and of course 4 is smaller. Likewise, `-1 < sizeof(int)` is also false.

Finally, the companion rules for writing and printing constants. C integer constants are signed by default (promoted to long etc. if they do not fit); a `U` suffix makes them unsigned, as in `0U` or `4294967259U`. They must match the printf conversion specifiers: `%d` for int, `%u` for unsigned, `%ld`/`%lu` for long, `%f` for double. On mismatch, printf does no conversion of its own—it simply misreads the bits as declared: printing -1 with `%u` gives 4294967295, which is exactly the T2U conversion demonstrated live. In systems code, whenever an unsigned type takes part in a comparison, an index, or a length computation, ask one extra question: "what does a negative value turn into here?" Two more frequent specifiers: %zu is for size_t (the return type of sizeof), and %p prints pointers. When debugging, follow this section's order: first confirm the types (signed or unsigned, 32-bit or 64-bit), then the comparisons, and only then the arithmetic—most "spooky numbers" give themselves away at step one.

The next lecture puts these representations into arithmetic: wraparound in addition, detecting two's-complement overflow, truncation in multiplication, implementing division by powers of two with shifts, and real historical incidents where these details caused failure.
