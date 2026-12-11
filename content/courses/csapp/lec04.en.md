> These lecture notes were compiled by the HINA Association from the official CMU 15-213/18-213 Fall 2015 slides and from Computer Systems: A Programmer's Perspective (3rd edition) for bilingual instruction on this site; concepts and examples remain the copyright of the original course staff and textbook authors, and are provided for on-campus, non-commercial study only.

## Lecture 4: Floating Point

Integers are done; the real numbers remain. Computers can only approximate them with finitely many bits, and floating point is the scheme of approximation: "scientific notation plus a fixed-length significand". This lecture starts from the innate limitations of binary fractions, then works through the IEEE 754 encoding (sign, exponent, significand), normalized and denormalized numbers, special values, rounding, and the properties of floating-point operations. It closes with two real engineering lessons: the Patriot missile and the Pentium division bug.

### 4.1 The Innate Limitations of Binary Fractions

A binary fraction is positional notation with weights $1/2, 1/4, 1/8, \ldots$ after the binary point: $101.11_2$ denotes $4 + 1 + 1/2 + 1/4 = 5\tfrac{3}{4}$; $010.111_2$ is $2\tfrac{7}{8}$; $001.0111_2$ is $1\tfrac{7}{16}$. A few more for fluency: $0.1_2 = 1/2$, $0.01_2 = 1/4$, $0.11_2 = 3/4$; shifting the point right multiplies by 2, left divides by 2; and numbers like $0.111111\ldots_2$ never quite reach 1.0, written $1.0 - \varepsilon$—a notation that returns when we cap the normalized significand. In general:

$$b = \sum_{i=-n}^{m} 2^i \times b_i$$

It has two incurable limitations. First, it can **exactly represent only numbers of the form $x/2^k$**: $1/3$, $1/5$, and $1/10$ all repeat forever in binary ($1/10 = 0.0001100110011\ldots_2$), just as $1/3$ never terminates in decimal. Second, with the binary point fixed, w bits span a very limited range—neither astronomical numbers nor tiny ones near 0 fit. The first limitation is the dangerous one, because it hides inside the most common decimal fractions:

```c
#include <stdio.h>

int main(void)
{
    printf("%.20f\n", 0.1 + 0.2);      /* 0.30000000000000004441 */
    printf("%d\n", 0.1 + 0.2 == 0.3);  /* 0: not equal! */
    return 0;
}
```

On x86-64 gcc, the first line prints `0.30000000000000004441`—neither 0.1 nor 0.2 is stored exactly, so their sum is not equal to the stored 0.3, and the second line prints 0. Hence the first iron law of floating point in systems programming: **never compare floating-point numbers with `==`**; compare the absolute difference against a tolerance instead. What is 0.1 actually stored as? The answer is the three-field IEEE 754 encoding. The stored double for 0.1 is in fact $0.1000000000000000055511151231257827\ldots$—not "roughly 0.1" but a perfectly determined bit string. Every "weirdness" of floating point traces to this: it represents a value that is **exact, yet different from the decimal you wrote**.

### 4.2 The Three-Field IEEE 754 Encoding

Before 1985, floating-point formats varied wildly between machines, and results changed when programs moved. The IEEE 754 standard (1985) unified all of this; today every major CPU supports it. Numerical analysts dominated the standardization—the rules for rounding, overflow, and underflow took priority over ease of hardware implementation, because "trustworthy numerical results" mattered more than "simple circuits". Before standardization, IBM mainframes, the DEC PDP-11, and Cray supercomputers each had their own floating-point format: different widths, different radices (some base 16!), different rounding—the same numerical code drifted across machines. The IEEE 754 committee put "predictable" first: circuits could get more complex so long as every operation's result was derivable and reproducible.

The core of the standard is scientific notation: $(-1)^s \times M \times 2^E$, where $s$ is the sign bit, the significand $M$ normally lies in $[1.0, 2.0)$, and the exponent $E$ sets the scale. The encoding splits a number into three fields:

$$(-1)^s \times M \times 2^{E}$$

| Field | s | exp | frac | Total bits | Exp range | Typical use |
| --- | --- | --- | --- | --- | --- | --- |
| Single, float | 1 | 8 | 23 | 32 | 1…254 | scientific computing, graphics |
| Double, double | 1 | 11 | 52 | 64 | 1…2046 | default floating type |

The three fields do not each store one of the three factors: **the exp field encodes $E$ but does not equal it; the frac field encodes $M$ but does not equal it**. How exactly depends on the value of exp, which splits all numbers into three classes, covered next.

### 4.3 Normalized Numbers: The Implied Leading 1

When exp is neither all zeros nor all ones, the number is **normalized**—by far the largest class. The exponent is **biased**: $E = \text{Exp} - \text{Bias}$, where Exp is the exp field read as an unsigned integer and $\text{Bias} = 2^{k-1} - 1$ (k being the width of exp): for single precision Bias = 127, with Exp from 1 to 254, giving E from -126 to 127; for double precision Bias = 1023 and E from -1022 to 1023. Biasing makes exponents comparable as unsigned integers—a benefit you will see shortly. One more engineering detail: Exp starts at 1, reserving 0 for denormalized numbers and all-ones for specials, so exponent ordering can go through an unsigned comparator wholesale. The encoding looks like a magic trick, but every step serves circuit simplicity.

The significand exploits the fact that normalized scientific notation always starts with 1: an **implied leading 1**, $M = 1.xxx\ldots x_2$, where $xxx\ldots x$ are the frac bits. One bit of precision gained for free: with frac all zeros, $M = 1.0$; with frac all ones, $M = 2.0 - \varepsilon$. Walk the normalization of 15213 by hand once: its binary expansion is `11101101101101` (14 bits); sliding the point 13 places left gives `1.1101101101101`—exponent 13, fraction field the trailing `1101101101101` after dropping the leading 1. The same number, just re-spelled.

A complete worked example: float F = 15213.0. Now $15213 = 11101101101101_2 = 1.1101101101101_2 \times 2^{13}$, so $M = 1.1101101101101_2$ and frac = `11011011011010000000000` (padded to 23 bits); $E = 13$, so $\text{Exp} = E + 127 = 140 = 10001100_2$; the sign bit is 0. Putting it together:

```text
15213.0f  =  0 10001100 11011011011010000000000
             s exp      frac
hex view  =  0x466DB400  (little endian bytes: 00 B4 6D 46)
```

Two smaller drills: $0.5 = 1.0_2 \times 2^{-1}$, Exp = 126, frac all zeros, encoding `0x3f000000`; and `3.14f` encodes as `0x4048f5c3`—note that this stores an approximation near 3.1400001049041748046875, not exactly 3.14. Reading floating-point bit patterns is a genuinely useful skill when debugging network protocols and file formats. A mnemonic for reading patterns: the top bit is the sign, the next 8 bits minus 127 give the scale, and the remaining 23 bits are the xxx of 1.xxx; among positive numbers, a larger exponent pattern always means a larger value—handing us Section 4.6's "compare as unsigned integers" claim in advance.

### 4.4 Denormalized Numbers: A Smooth Path to Zero

When exp is all zeros, the number is **denormalized**. The exponent is not the biased value but is fixed at $E = 1 - \text{Bias}$, and there is no implied leading 1: $M = 0.xxx\ldots x_2$. This class covers two things: exp and frac all zeros give zero—indeed two zeros, $+0$ and $-0$ ("why two zeros?"—knowing the result approached zero from which side is useful for statistics and branching); with frac nonzero, these are the numbers **closest to zero**, evenly spaced on the number line. Feel the scale of this "near-zero neighborhood" in single precision: denormalized numbers cover $(0, 1.18 \times 10^{-38})$ with fixed spacing $2^{-149}$—magnitudes near $10^{-45}$, yet genuinely useful to keep tiny residues from flushing to zero and turning divisions into infinities.

Why $E = 1 - \text{Bias}$ instead of $0 - \text{Bias}$? For a smooth transition. Take an 8-bit toy float (4-bit exp, 3-bit frac, Bias = 7): the largest denormalized number is $7/512$, the smallest normalized one is $8/512$, and the spacing on both sides of the boundary is $1/512$—the two families join **evenly**; with $E = -\text{Bias}$ there would be a gap. This design is called **gradual underflow**: on underflow, precision decays gradually toward 0 instead of jumping.

### 4.5 Special Values: Infinities and NaN

When exp is all ones, the encoding is special. With frac all zeros it represents **infinity** $\pm\infty$, produced by overflow or division by zero (e.g. $1.0/0.0 = +\infty$); with frac nonzero it is **NaN** (Not a Number), the result of operations where no numeric value can be determined: $\sqrt{-1}$, $\infty - \infty$, $\infty \times 0$, and so on. NaN has a defining habit: it contaminates everything—any operation involving NaN yields NaN—which is also a common way to detect corrupted data. Two easily-missed rules in the arithmetic tables: dividing any number by a nonzero finite number is always well-defined; whereas most operations involving $\infty$ produce NaN or $\infty$—a NaN in your program almost always means a logic error upstream (an uninitialized value, say), and treating it as a sentinel to trace beats treating it as noise.

### 4.6 The Three Classes and Their Boundary Values

Laid out on the number line, the classes read: $-\infty$, negative normalized, negative denormalized, $-0$, $+0$, positive denormalized, positive normalized, $+\infty$, with NaNs at both ends. The encoding rules in one table:

| exp | frac | Value represented | Notes |
| --- | --- | --- | --- |
| 0…0 | 0…0 | $\pm 0$ | two signed zeros |
| 0…0 | nonzero | $\pm 0.frac_2 \times 2^{1-\text{Bias}}$ | closest to zero, evenly spaced |
| other | any | $\pm 1.frac_2 \times 2^{\text{Exp}-\text{Bias}}$ | normalized, most reals |
| 1…1 | 0…0 | $\pm\infty$ | overflow, division by zero |
| 1…1 | nonzero | NaN | undefined operations |

A few elegant properties: floating zero is bit-identical to integer zero (all zeros); comparing two floats as unsigned integers (after handling sign bits) is almost the same as comparing their values—among positive normalized numbers, larger bit patterns mean larger values. This is why IEEE chose this design: **the comparison circuit can reuse the integer comparator**. Stated precisely, in three parts: among numbers of the same sign, bit-pattern order equals value order; with mixed signs, compare the sign bits first and the rest follows; the only exceptions are $-0$ (different pattern from $+0$, equal value) and NaN (equal to nothing, not even itself). Engineering rule: handle the sign, then 0 and NaN, then let the unsigned comparator do the rest.

Some boundary values are worth memorizing (single precision):

| Description | exp | frac | Value |
| --- | --- | --- | --- |
| Smallest positive denormalized | 0…0 | 0…01 | $2^{-23} \times 2^{-126} \approx 1.4 \times 10^{-45}$ |
| Largest denormalized | 0…0 | 1…11 | $(1-\varepsilon) \times 2^{-126} \approx 1.18 \times 10^{-38}$ |
| Smallest positive normalized | 0…1 | 0…0 | $2^{-126} \approx 1.18 \times 10^{-38}$ |
| One | 01…1 | 0…0 | $1.0$ |
| Largest normalized | 1…0 | 1…11 | $(2-\varepsilon) \times 2^{127} \approx 3.4 \times 10^{38}$ |

Double precision pushes the boundaries to about $4.9 \times 10^{-324}$ and $1.8 \times 10^{308}$. Within a dynamic range from $10^{-45}$ to $10^{38}$, single precision offers only about $2^{32}$ representable points—the overwhelming majority of the real line can never be stored exactly.

### 4.7 Rounding: Go to Even

Since most real numbers cannot be stored, every operation must **round**. IEEE defines four modes; the default is **round-to-even**: pick the nearest candidate; if exactly halfway, pick the one whose least significant digit is even. Rounding dollars makes it concrete:

| Amount | Toward 0 | Toward $-\infty$ | Toward $+\infty$ | Nearest even |
| --- | --- | --- | --- | --- |
| $1.40 | $1 | $1 | $2 | $1 |
| $1.60 | $1 | $1 | $2 | $2 |
| $1.50 | $1 | $1 | $2 | $2 |
| $2.50 | $2 | $2 | $3 | $2 |
| -$1.50 | -$1 | -$2 | -$1 | -$2 |

The two halfway cases ($1.50 and $2.50) show "to even": the former rounds up to the even $2, the latter rounds down to the even $2. The other three modes all carry **systematic bias**—summing many positive numbers drifts consistently high or low—while round-to-even keeps errors symmetric. Decimal drills: rounding to hundredths, 7.8949999 → 7.89 (less than halfway, down), 7.8950001 → 7.90 (more than halfway, up), 7.8950000 → 7.90 (exactly halfway; 9 is odd, round up to make the last digit even), 7.8850000 → 7.88 (exactly halfway; 8 is already even, stay).

Binary follows the same rule: check whether the dropped tail equals exactly $1000\ldots_2$ (one half); if so, choose the direction making the kept least significant bit 0. Why does "to even" avoid bias? Across a thousand halfway cases, "always round up" drifts the average one way; "to even" rounds half up and half down, expectation exactly zero. Finance and scientific computing are extremely sensitive to this rule—it is not a preference but a mathematical requirement of unbiasedness. Rounding to quarters (two fraction bits):

| Value | Binary | Versus half | Action | Result |
| --- | --- | --- | --- | --- |
| 2 3/32 | 10.00011 | less than half | down | 2 |
| 2 3/16 | 10.00110 | more than half | up | 2 1/4 |
| 2 7/8 | 10.11100 | exactly half | up (to even) | 3 |
| 2 5/8 | 10.10100 | exactly half | down (to even) | 2 1/2 |

### 4.8 Floating-Point Operations: Exact First, Then Round

IEEE defines $x +_F y = \text{Round}(x + y)$ and $x \times_F y = \text{Round}(x \times y)$—compute the exact real result first, then round into the target format; if the exponent does not fit, overflow to $\infty$. Note that rounding happens on **every operation**: not when printing, but immediately after each add, subtract, multiply, or divide—errors seep into long computations step by step. Multiplication: XOR the signs, multiply the significands, add the exponents, renormalize $M$ into $[1,2)$ incrementing $E$ if needed, then round. Addition is more work: shift the smaller significand right to align the binary points, add the significands with their signs, then renormalize and round—the alignment and renormalization **discard low-order bits**, which is where precision loss enters. Zoom into the alignment: the exponent gap between $3.14$ and $10^{10}$ is about 33, while the significand register holds 24 bits—3.14's leading bits would have to shift right 33 places, far out of the window, so 3.14 vanishes. **When the exponent gap exceeds the significand width, the smaller operand is annihilated**; with similar exponents the loss is small. That single rule draws the safe and danger zones of floating-point addition.

For properties: floating-point addition is commutative but **not associative**; multiplication is commutative, not associative, and does not distribute over addition. Measured with floats (verified on x86-64 gcc):

| Expression | float result | Why |
| --- | --- | --- |
| $(3.14+10^{10})-10^{10}$ | 0 | 3.14 is shifted clean out of the significand |
| $3.14+(10^{10}-10^{10})$ | 3.14 | subtract first, no loss |
| $10^{20} \times (10^{20}-10^{20})$ | 0 | the parenthesis computes 0 first |
| $10^{20} \times 10^{20} - 10^{20} \times 10^{20}$ | NaN | both terms overflow to $\infty$; $\infty-\infty$ undefined |
| $(10^{20} \times 10^{20}) \times 10^{-20}$ | $\infty$ | overflows first |
| $10^{20} \times (10^{20} \times 10^{-20})$ | $10^{20}$ | the parenthesis cancels first |

The good news is that two **monotonicity** properties survive (excluding $\infty$ and NaN): if $a \ge b$ then $a + c \ge b + c$; if $a \ge b$ and $c \ge 0$ then $ac \ge bc$. Real arithmetic cannot even manage full monotonicity for computer addition (overflow), yet floating point keeps these two—this is the handiwork of the numerical analysts in the IEEE process, and the foundation of "imprecise but predictable" floating-point behavior. Monotonicity matters in algorithms: floating-point binary search is correct precisely because "adding c preserves order"; but commutativity without associativity means **the order of floating-point summation changes the result**—experts tune summation order (pairwise summation, Kahan compensation) to shave orders of magnitude off the error, a theme returning in the optimization lectures.

### 4.9 Floating-Point Conversions in C

C guarantees only two levels of floating point: float (single) and double (double); long double is platform-dependent. Casting among int, float, and double **changes the bit representation**, with these rules:

| Direction | Behavior |
| --- | --- |
| int → float | may round: int has 32 significant bits, float only 24 |
| int → double | exact: a 32-bit int fits in double's 53-bit significand |
| float → double | exact |
| double → float | may round; out of range becomes $\pm\infty$ |
| float / double → int | truncate the fraction (toward zero); out of range or NaN is undefined behavior |

A two-line verification (measured on x86-64 gcc):

```c
printf("%.1f\n", (float)2147483647);  /* 2147483648.0, rounded! */
printf("%d %d\n", (int)3.7, (int)-3.7); /* 3 -3: truncate toward zero */
```

The first line prints `2147483648.0`—the largest int actually grows by one when converted to float, because 24 significand bits cannot hold 31 significant bits. The final trap: when float/double → int goes out of range, the C standard says **undefined behavior**; on x86-64 it manifests as the "integer indefinite" value 0x80000000 (INT_MIN), and NaN does the same. So check the range yourself before `(int)x`; never lean on this "undefined" fallback. To see where the "integer indefinite" comes from: the x86-64 conversion instruction cvttsd2si, faced with a source out of int range or a NaN, has no integer to return and answers with the bit pattern 0x80000000—not a designed convention but the hardware's "no answer" fallback; code relying on it gets a different value on other architectures such as ARM.

### 4.10 Two Engineering Lessons

The first lesson is from the Gulf War. On February 25, 1991, a Patriot missile battery deployed at Dhahran, Saudi Arabia, failed to track an incoming Scud after operating continuously for more than 100 hours; the Scud hit an Army barracks and killed 28 American soldiers. The U.S. General Accounting Office investigation (report IMTEC-92-26) found the cause: the Patriot's system clock counted in tenths of a second, but one tenth is an infinitely repeating binary fraction, truncated into a 24-bit register, introducing an error of about $9.5 \times 10^{-8}$ seconds every tenth; the error accumulated linearly with running time, reaching **0.3433 seconds** after 100 hours—by GAO's estimate the radar's range gate had drifted **687 meters**, and the system looked in the wrong place. The bitter irony: Israeli forces had reported accuracy loss after 8 hours of continuous operation two weeks earlier, and periodic reboots (which reset the clock) were a known workaround; the fixed software arrived the day after the incident. Lesson one: **fixed-length timing errors accumulate with time**—0.1 seconds not fitting in a 24-bit register is not a math curiosity but a fatal system parameter.

The second lesson is from Intel. In 1994, Thomas Nicely, a mathematics professor at Lynchburg College in Virginia, noticed that his Pentium processor occasionally produced **wrong results** in floating-point division while computing reciprocals of twin primes. The cause: the Pentium divider used the SRT algorithm, which picks quotient digits from a lookup table; of the 1066 entries the table should have had, **5 cells that should have contained +2 were left as 0** (lost when the design was compiled into lithography masks), and division straying into any of those cells produced a wrong quotient. Intel initially called the impact minimal and offered replacement only to users who could "prove" they were affected; after the story exploded and IBM halted shipments of Pentium machines on December 12, Intel switched on December 20 to **unconditionally replacing** all affected chips and booked a **$475 million** charge—the first full recall of a computer chip. Lesson two: a floating-point error is not only a precision issue but an **engineering and business event**; and the arrogance of "let users decide whether they need a replacement" cost far more than the chips themselves.

This lecture completes the second half of "Reality #1": neither integers nor floating-point numbers are the mathematician's numbers. The next lecture changes perspective and looks at what the compiler turns C into—machine-level programming, starting with the history of x86-64 and its registers. With the first four lectures done, you can explain any line of C at the bit level; from the next lecture the camera pulls back from bits to instructions—how the compiler translates this arithmetic and these conversions, one x86-64 instruction at a time.
