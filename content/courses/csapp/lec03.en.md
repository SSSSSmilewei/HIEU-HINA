> These lecture notes were compiled by the HINA Association from the official CMU 15-213/18-213 Fall 2015 slides and from Computer Systems: A Programmer's Perspective (3rd edition) for bilingual instruction on this site; concepts and examples remain the copyright of the original course staff and textbook authors, and are provided for on-campus, non-commercial study only.

## Lecture 3: Bits, Bytes, and Integers (Part 2)

The previous lecture built the representations—unsigned and two's complement. This lecture puts them into arithmetic. There is really only one core fact: **w-bit arithmetic is "compute the mathematical result, then truncate it back to w bits"**. From this single fact follow the wraparound of unsigned addition, overflow of two's-complement addition, the bit-level equivalence of multiplication, the shift-based implementation of division by powers of two, and finally two engineering lessons: real historical unsigned-number vulnerabilities, and the classic trap of unsigned loop variables in C.

### 3.1 Unsigned Addition and Wraparound

Add two w-bit unsigned numbers and the true sum may need w+1 bits; the machine truncates back to w bits—discarding the carry. Picture the number line bent into a ring to build intuition: unsigned values from $0$ to $2^w - 1$ form a circle, addition walks clockwise, and crossing the top wraps back to 0—wraparound has no error state, only "crossed the summit". The result is addition mod $2^w$:

$$\mathrm{UAdd}_w(u, v) = (u + v) \bmod 2^w$$

Small widths make this vivid: with w=4, $9 + 12 = 21 = 10101_2$; truncated to 4 bits it is $0101 = 5$, i.e. 21 mod 16. The same holds for 8 bits: `unsigned char` gives $200 + 100 = 300 \bmod 256 = 44$; and $0 - 1$ yields $UMax = 255$—"subtracting too far" wraps around to the largest value, hence the name wraparound. Two more w=4 drills: $15 + 1$ has true sum 16, written $10000_2$, which truncates to all zeros—adding 1 to UMax yields 0; and $8 + 8 = 16 \bmod 16 = 0$. Whenever the true sum exceeds UMax, subtract one $2^w$:

```c
unsigned char u = 200, v = 100;
printf("%u\n", (unsigned char)(u + v));   /* 44, not 300 */

unsigned int z = 0;
printf("%u\n", z - 1);                    /* 4294967295 = UMax */
```

Overflow is detectable: if $s = u +^u_w v$, unsigned addition overflowed if and only if $s < u$ (equivalently $s < v$)—the true sum had $2^w$ subtracted, so it must be smaller than either addend. The C standard guarantees unsigned arithmetic is modular, so this test holds on every machine; checking whether a length wrapped after a malloc, or whether a buffer-size computation overflowed, uses exactly this. In real systems the test appears wherever lengths are added: before adding two size_t values, check that the sum is below either addend; before allocating `a + b` bytes, confirm the sum did not wrap. Secure-coding standards (the CERT INT rules) turn these checks into checklists, and every incident in Section 3.7 reduces to skipping one of them.

### 3.2 Two's-Complement Addition and Overflow

At the bit level, two's-complement addition is **identical** to unsigned addition: same adder, same truncation—only the w-bit result is re-read as a signed value. Mathematically, take the sum mod $2^w$, then apply U2T:

$$\mathrm{TAdd}_w(u, v) = \mathrm{U2T}_w\big((u + v) \bmod 2^w\big)$$

But re-reading introduces overflow: when the true sum falls outside the representable range $[-2^{w-1}, 2^{w-1})$, the result jumps to the opposite end. One line proves the two additions are bit-identical: `int s = (int)((unsigned)u + (unsigned)v);` always equals `int t = u + v;`—the slides use exactly this contrast to show "there is only one adder". Overflow can only happen when **two operands of the same sign are added**:

| Operand signs | True sum range | Can overflow? | Overflow result |
| --- | --- | --- | --- |
| positive + positive | $[2^{w-1}, 2^w)$ | yes (PosOver) | becomes negative |
| negative + negative | $[-2^w, -2^{w-1})$ | yes (NegOver) | becomes positive |
| positive + negative | $(-2^{w-1}, 2^{w-1})$ | never | always safe |

Why are mixed signs always safe? Let the positive be $p \le TMax$ and the negative be $-q \le 0$ (with $q \le TMax + 1$); the true sum lies in $[-q, p]$, which sits entirely inside the legal range—if the extremes cannot overflow, no mixed-sign pair can. This interval argument beats case enumeration; it is worth learning to wield.

Check with 8-bit two's complement: the true sum of $100 + 100$ is 200, outside $[-128, 128)$; the encoding `11001000` reads as $-56$—two positives added to a negative. The detection rule follows immediately: same-sign operands whose sum has the opposite sign means overflow.

```c
int s = a + b;
int overflow = ((a > 0 && b > 0 && s < 0) ||
                (a < 0 && b < 0 && s >= 0));
```

This test uses no "non-portable" tricks, only the same-sign characterization of overflow, so it works at every word size. Verify at 16 bits: $32767 + 1 = -32768$ (positive plus positive gives negative, PosOver); $-32768 + (-1) = 32767$ (negative plus negative gives positive, NegOver)—the three-line check is guaranteed at every width by exactly these two boundaries. The opening claim—ints are not integers—now has its full explanation: two's-complement addition forms an algebraic structure mod $2^w$ with commutativity and associativity, but not "adding makes bigger".

### 3.3 Negation and the Specialness of TMin

Negation in two's complement (two's-complement negation) has a bit-level formula: **complement all bits, then add one**.

$$-x = \sim\!x + 1$$

For example, with w=16: for $x = 0$, $\sim\!x = -1$ (encoding `FFFF`) and $\sim\!x + 1 = 0$; for $x = -15213$, complementing and adding one yields exactly $+15213$. Hardware multiply-divide units and compilers expanding `-a` rely on this identity.

The formula has one famous exception: TMin. Complementing $-2^{w-1}$ and adding one returns $-2^{w-1}$: `1000...0` complements to `0111...1`, and adding one brings back `1000...0`. In other words, $\,-TMin = TMin$. The intuition is the asymmetry from last lecture: $|TMin| = TMax + 1$, so $-TMin$ is outside the range and wraps back onto itself. The practical consequences are real: `abs(INT_MIN)` stays negative, `-TMin` is unchanged, and taking the absolute value of TMin is undefined behavior—GCC options like `-ftrapv`, plus boundary cases in Data Lab and Malloc Lab, all hide this trap. A scenario that really bites: taking the absolute value of a possibly-TMin number and then a square root or modulo—`abs(INT_MIN)` returns a negative and every following branch goes wrong. The fix is to widen first (`(long long)x`) and only then take the absolute value; `labs` and `llabs` fail the same way on their own minimum values.

### 3.4 Multiplication as Bit-Level Truncation

Multiply two w-bit numbers and the true product may need $2w$ bits; the machine keeps only the low w. Unsigned multiplication is thus multiplication mod $2^w$. The remarkable fact: **two's-complement and unsigned multiplication are bit-level identical**—the same pair of bit patterns, multiplied under either interpretation, truncates to the same w bits; only the values read out differ. The reason is that both interpretations equal "true product mod $2^w$" followed by their own re-interpretation (U2T for signed). More strictly: the congruence $(u \cdot v) \bmod 2^w$ depends only on the bit pattern, so both multiplications share the low $w$ bits; signedness re-enters only when testing the high bits for overflow (carry for unsigned, sign combinations for two's complement), done via dedicated flags—a machine-level topic.

A w=16 example: $15213 \times 30426 = 462870738$; the low 16 bits of the true product read as $-10030$ in two's complement, while the same truncation read unsigned gives the same bit pattern:

| 16-bit truncated product | As two's complement | As unsigned |
| --- | --- | --- |
| $15213 \times 30426$ | -10030 | 55506 |
| $TMax + 1$ | -32768 | 32768 |

The second line is the famous $TMax + 1 = TMin$: the same bit pattern read unsigned is $2^{w-1}$. The practical corollary of bit-level equivalence: **one machine, one circuit, computes the low w bits of a product without caring about signedness**; signs matter only when interpreting the result or inspecting the high bits.

Compilers also prefer shifts and adds over "multiply by a constant": multiplying by 12 costs far more than one `leaq` plus one shift.

```asm
# long m12(long x) { return x * 12; }
m12:
    leaq  (%rdi,%rdi,2), %rax   # x + x*2
    salq  $2, %rax               # (3x) << 2 = 12x
    ret
```

More generally, multiplication by a constant of the form $2^a + 2^b$ becomes one shift plus one add; more complex constants (e.g. multiply by 7 as (x << 3) - x) are combinations of shifts and subtracts. Line up the "shift recipes" for common constants: times 3 is $x + (x \ll 1)$, times 5 is $x + (x \ll 2)$, times 7 is $(x \ll 3) - x$, times 12 is $(x \ll 3) + (x \ll 2)$, times 48 is $(x \ll 5) + (x \ll 4)$. The pattern: write the constant in binary—one instruction per 1 bit, and runs of 1s collapse into one add and one subtract. The optimization lectures lean on this heavily.

### 3.5 Dividing by Powers of Two

Division is much slower than multiplication in hardware (dozens of cycles), so compilers always turn "divide by a power of two" into a right shift. For scale: on modern x86-64, a 64-bit multiply takes about 3 cycles, a divide anywhere from 20 to 90, while a shift costs 1—the entire motivation for "see a power-of-two divide, emit a shift" lives in those three numbers. For unsigned there is no subtlety: a logical right shift by k bits is exactly division by $2^k$ rounded down. With $x = 15213$ (w=16):

| Expression | Mathematical result | Shift result |
| --- | --- | --- |
| x / 2 | 7606.5 | 7606 |
| x / 16 | 950.8125 | 950 |
| x / 256 | 59.425… | 59 |

The two's-complement trouble is direction: C99 specifies integer division rounds toward **zero**, while arithmetic right shift rounds **down** (toward more negative). A cross-language aside: Python's `//` floors (`-17 // 8` gives `-3`) while C99's `/` truncates (`-17 / 8` gives `-2`)—the mismatch is a classic pitfall when porting statistical code. With $y = -15213$:

| Expression | Mathematical result | C division (toward 0) | Arithmetic shift (down) |
| --- | --- | --- | --- |
| y / 2 | -7606.5 | -7606 | -7607 |
| y / 16 | -950.8125 | -950 | -951 |
| y / 256 | -59.425… | -59 | -60 |

The fix is the **bias**: for negative numbers, add $2^k - 1$ before shifting. The derivation is short: rounding toward zero means rounding up for negatives, and $\lceil x/2^k \rceil = \lfloor (x + 2^k - 1)/2^k \rfloor$. Therefore

$$(x < 0 ?\; x + (1 \ll k) - 1 :\; x) \gg k$$

is the shift implementation of "two's-complement division by $2^k$, rounded toward zero". Verify with $x = -17, k = 3$: $(-17 + 7) \gg 3 = -10 \gg 3 = -2$, exactly C's `-17 / 8` = -2; whereas a plain `-17 >> 3` gives -3. Note the bias is meant **only for negatives**: for the positive 34, $(34+7) \gg 3 = 5$ but the right answer is 4—nonnegatives shift directly. That is exactly why the compiler tests the sign first: two branches, two correct formulas.

Compilers emit exactly this pattern (branch version, as in the Fall 2015 slides; newer gcc usually substitutes the conditional move `cmovns`):

```asm
# long idiv8(long x) { return x / 8; }
idiv8:
    movq  %rdi, %rax
    testq %rdi, %rdi
    js    L4          # if x < 0 ...
L3:
    sarq  $3, %rax    # x >> 3 (with bias if negative)
    ret
L4:
    addq  $7, %rax    # x += 7
    jmp   L3
```

To summarize this section in one sentence: shifting left by k multiplies by $2^k$ under both encodings (zeros come in from the right); shifting right by k divides by $2^k$ with floor rounding for unsigned (which matches C's toward-zero), and with floor rounding for two's complement—so the bias is mandatory to obtain C semantics for negative dividends. Note this shift-to-divide trick **only works for powers of two**; general constant division has no cheap shortcut, and compilers use the "magic number multiply" trick instead—that is a later story.

### 3.6 Machine-Level Implementation of the Two Comparisons

Unsigned and signed comparison are **two different instructions** in machine code. The compare instruction `cmp` just subtracts and sets flags: carry flag CF, sign flag SF, overflow flag OF, zero flag ZF; the following conditional set instruction picks what it needs: signed "less than" tests $SF \oplus OF$, unsigned "less than" tests CF directly.

```asm
# int  less_s(int x, int y)         { return x < y; }
less_s:
    cmpl  %esi, %edi
    setl  %al          # signed:   uses SF^OF
    ret

# unsigned less_u(unsigned x, unsigned y) { return x < y; }
less_u:
    cmpl  %esi, %edi
    setb  %al          # unsigned: uses CF
    ret
```

`setl` (less) and `setb` (below) differ by one suffix, yet their semantics are worlds apart: `-1 < 1` is true under `setl` but false under `setb` (unsigned -1 is 4294967295). Get acquainted with the four flags: ZF marks a zero result, SF the top bit of the result (meaningless for unsigned), OF two's-complement overflow (same signs in, different sign out), CF unsigned carry or borrow. After one `cmp`, signed and unsigned comparisons each pick their own flags—the hardware takes no sides; the language picks the table for you. Which one C generates is decided by operand types—this is exactly why `-1 > 0U` was true in the previous lecture. The full condition-code machinery arrives in Lecture 6.

The unsigned-index trap also belongs here. Iterating an array downward is a common need, but an `unsigned` counter produces an always-true condition:

```c
unsigned int i;
for (i = cnt - 2; i >= 0; i--)   /* i >= 0 is ALWAYS true! */
    a[i] += a[i + 1];
```

After `i` reaches 0, the next decrement wraps to UMax, `i >= 0` holds forever, and the loop marches through memory far beyond the array. The idiomatic fix is an unsigned comparison, exploiting the determinism of modular arithmetic: `for (i = cnt - 2; i < cnt; i--)`—when i wraps, it is at least cnt, and the loop stops naturally; using `size_t` is even more robust and stays correct even when cnt is UMax. When *should* you use unsigned? For modular arithmetic (multi-precision) and for bit vectors representing sets—not merely to "indicate non-negativity". The size_t version has a hidden virtue too: if cnt is negative, `cnt - 2` computes a negative in the int domain and converts to a huge size_t—yet the loop still stops, because the test is the unsigned comparison `i < cnt`, not `i >= 0`. If a negative cnt should be an error, check it explicitly before the loop. Defensive-programming rule of thumb: the error hides on the line where the conversion happens.

### 3.7 Historical Lessons: When Unsigned Numbers Bite

The first case comes from FreeBSD. Its system calls such as `getpeername` (which returns the peer's address) handled length arguments as **signed** ints, while boundary checks assumed they were non-negative. The course slides abstract the incident into this kernel code:

```c
/* Kernel memory region holding user-accessible data */
#define KSIZE 1024
char kbuf[KSIZE];

/* Copy at most maxlen bytes from kernel region to user buffer */
int copy_from_kernel(void *user_dest, int maxlen) {
    /* Byte count len is minimum of buffer size and maxlen */
    int len = KSIZE < maxlen ? KSIZE : maxlen;
    memcpy(user_dest, kbuf, len);
    return len;
}
```

A legitimate call with `maxlen = 528` is fine. A malicious call passes **`maxlen = -1`**: `1024 < -1` is false, so `len = -1`; but `memcpy`'s third parameter is `size_t` (unsigned), so -1 turns into $2^{32}-1$ instantly, and the function starts copying kernel memory into the user's buffer—the boundary check is worthless. FreeBSD published security advisory FreeBSD-SA-02:38 (CVE-2002-0973) in August 2002: `accept`, `getsockname`, `getpeername`, and one display-driver ioctl were all affected—"the boundary checking code would fail if the system call were entered with a negative argument"—letting attackers read sensitive kernel memory. The fix had nothing to do with algorithms: change the length parameter to the proper unsigned type and check it fully. The fixed version: change `int len` to `socklen_t` (essentially unsigned), and negative lengths no longer exist at the type level; or add `if (maxlen < 0) return -1;` at the top. Either way, the interception must happen **before the conversion**—after it, you are checking a number that is no longer the original.

The second case is Sun's XDR library (the standard library for transferring data between machines). Its `copy_elements` needs to "allocate a buffer for ele_cnt objects of ele_size bytes each, then copy them one by one":

```c
void *copy_elements(void *ele_src[], int ele_cnt, size_t ele_size) {
    void *result = malloc(ele_cnt * ele_size);
    if (result == NULL)      /* malloc failed */
        return NULL;
    void *next = result;
    int i;
    for (i = 0; i < ele_cnt; i++) {
        memcpy(next, ele_src[i], ele_size);
        next += ele_size;
    }
    return result;
}
```

On old platforms where `size_t` was still 32 bits, an attacker picks ele_cnt equal to $2^{20}+1$ and ele_size equal to $2^{12}$: the product $2^{32} + 2^{12}$ overflows 32 bits, `malloc` allocates only 4096 bytes, while the loop copies $(2^{20}+1) \times 4096$ bytes—the heap buffer is completely overrun. The lesson: **the product that computes a length must be checked for overflow explicitly** (or computed in 64 bits); checking the factors alone is not enough.

The third case is Knuth's TeX. TeX-82 was written in Pascal, and its large internal arrays (the dynamic memory `mem` and the hyphenation-pattern `trie`) are indexed by narrow integer types. Knuth's paper "The Errors of TeX" logs more than 850 changes over ten years, several of which are precisely index- and range-computation errors—for example entry #860 of May 1988, "Guarantee that trie_pointer cannot be out of range", and entry #529, "decreased h mod a quarterword when it should have been decreased mod trie_op_hash_size"; in 2020, David Fuchs, re-checking with an instrumented range-checking build of TeX, found that the variable `hn` in the hyphenation routine could exceed its declared 0..63 range. If even the most careful programmer in history trips over index ranges, so will we. The engineering value of these records lies in the trade-off: TeX-82's index types were Pascal subrange types (quarterword, halfword), where the compiler could have inserted range checks at the cost of a few instructions per access; Knuth chose manual guarantees without checks, so correctness rested entirely on human care. That is the trade-off this course keeps surfacing—**speed or checks, pick one**; the compiler will not hand you both for free.

Together with the previous lecture, this lecture fully answers "Reality #1" from the opening. The other half of the numeric world—floating point—has conventions of its own; the next lecture starts with "why 0.1 cannot be stored in a double". Floating point switches to a wholly different approximation strategy: instead of forcing integer semantics into fixed widths, it treats precision as a spendable resource—heavily allocated to large magnitudes, borrowed from small ones. Once you accept that premise, none of IEEE 754's rules read like witchcraft anymore.
