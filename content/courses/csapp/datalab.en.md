> This page was written by the HINA Association based on the official CMU 15-213 lab handouts (csapp.cs.cmu.edu/3e/labs.html) for bilingual teaching on our platform; the labs belong to and are copyrighted by the original course staff, and are used only for non-commercial learning within our school.

## Lab Notes: How to Do Data Lab on This Site

Data Lab is the first lab of CMU 15-213: you get a `bits.c` containing 13 puzzle functions that must each implement some bit-level behavior using an extremely restricted set of operators, and every body is a placeholder `return 2;`. Your job is to replace each body with a rule-compliant implementation. It is not an engineering exercise but a set of carefully designed puzzles—each one pinches exactly where your understanding of two's complement, unsigned numbers, shifts, and bit-level operations is weak. With Chapter 2 of the course behind you, this lab is the perfect check of whether you truly understood it.

The on-site version includes 12 of the official 13 puzzles (omitting `floatPower2`, which requires loops): 10 integer puzzles plus 2 floating-point puzzles, all of which you can code, submit, and get judged on directly in the web OJ with no local setup. This page first explains the rules and how judging works, then goes puzzle by puzzle through semantics, constraints, and first-level hints.

### 1. What This Lab Trains

The soul of this lab is the operator restriction. For example, `bitXor` lets you use only `~` (bitwise NOT) and `&` (bitwise AND) to build XOR—that is not hazing, it forces you back to the most basic identities of Boolean algebra. After finishing these puzzles you should be able to reason about range, overflow, and sign extension of two's complement numbers at the bit level, translate logical questions (equal, less-than, true/false) into bit operations, and decompose a seemingly impossible expression under constraints.

Three words recur below, so let us fix them up front: a mask is a value with 1s only in certain positions, used to select or blank out bits; assembling means building a wide constant from small ones with `|` and shifts; testing means extracting a small group of bits with `&` before deciding. Nearly all 12 puzzles decompose into chains of these three moves.

Each puzzle also carries a Max ops limit: the total number of operators your implementation may contain. The limits are set generously with respect to the reference solutions, so exceeding one means you took a detour. The Rating indicates difficulty—the higher, the harder.

### 2. How It Works on This Site: The Flow

The site moves the official flow into the browser: no unpacking the handout, no installing `dlc` and `btest`—open this lab's assignment page and you are ready. The flow is:

- Open the lab item, enter the online editor; the template is the site edition of the official `bits.c`, with all 12 puzzles keeping their original comments and placeholder bodies.
- Edit each function body; the editor keeps drafts for you.
- On submission the judge immediately runs two checks: correctness and legality (next section); passing puzzles light up green one by one.
- For failed puzzles read the verdict: which test case failed, or which rule fired; fix and resubmit.
- When all pass, the progress is recorded for this course item; the official handout remains available in the item's resources if you want the full local experience.

The correspondence between the official local flow and the on-site flow:

| Official local step | What it does | On-site counterpart |
| --- | --- | --- |
| `btest` | Checks each function's output against many random and fixed cases | Correctness check in the judge (public + hidden edge cases) |
| `dlc` (declaration checker) | Checks the code against the coding rules (operators, constants, declarations) | Legality check in the judge |
| `driver.pl` | Aggregates the score | Per-puzzle pass status and score on the assignment page |

On-site judging has no submission limits and no time pressure: the intended rhythm is 'tweak a little, submit, read the feedback'. The editor keeps your last passing version for easy rollback. Like local `btest`, the judge tolerates leftover `printf` debugging—a few debug prints do not affect scoring.

### 3. How the Judge Judges

#### Correctness

The correctness check mirrors the official `btest`: the judge calls each of your functions and compares results bit-for-bit against expected values. Cases come in two groups: a public set (visible in the verdict details) and a hidden set of edge cases aimed exactly where solutions tend to leak—

- all zeros and all ones (0 and −1), the two's complement endpoints (TMin, TMax);
- special values related to a number's negation or bitwise complement;
- for the float puzzles: NaN, infinities, denormals, zero and negative zero.

#### Legality

Correct alone is not enough—the site also checks that your code follows the official coding rules, identical to the statement inside the official `bits.c`:

- Constants must be integer literals between 0 and 255 (inclusive); big constants like `0xffffffff` are forbidden—build wide masks yourself with shifts and `|`.
- Each puzzle may use only the operators listed in its comment; integer puzzles draw from the set `! ~ & ^ | + << >>` minus exclusions.
- No control constructs of any kind (`if`, `do`, `while`, `for`, `switch`)—except the two float puzzles, which explicitly allow `if` and `while`.
- No macros, no helper functions, no calling any function.
- No `&&`, `||`, `-` (subtraction), or `?:`, unless a puzzle explicitly allows them (the float puzzles allow `&&` and `||`).
- No casting; the only data type is `int` (the float puzzles use `unsigned` as stated); no arrays, structs, or unions.

Each puzzle also has a Max ops limit. The legality check counts the operators in your implementation; exceeding the limit counts as a violation under the same convention as official `btest`. In short: play with legal bricks first, then worry about using fewer of them.

### 4. The Twelve Puzzles, One by One

The table below summarizes each puzzle: semantics, allowed operators, Max ops, and the official rating. After the table, each puzzle shows its official signature comment verbatim and a first-level hint—hints point out where to start thinking, not the derivation itself.

| Puzzle | Task | Allowed operators | Max ops | Rating |
| --- | --- | --- | --- | --- |
| `bitXor` | Compute `x^y` using only `~` and `&` | `~ &` | 14 | 1 |
| `tmin` | Return the minimum two's complement integer | `! ~ & ^ \| + << >>` | 4 | 1 |
| `isTmax` | Return 1 iff x is the two's complement maximum | `! ~ & ^ \| +` | 10 | 1 |
| `allOddBits` | Return 1 iff all odd-numbered bits are 1 | `! ~ & ^ \| + << >>` | 12 | 2 |
| `negate` | Return −x | `! ~ & ^ \| + << >>` | 5 | 2 |
| `isAsciiDigit` | Return 1 iff 0x30 <= x <= 0x39 | `! ~ & ^ \| + << >>` | 15 | 3 |
| `conditional` | Implement `x ? y : z` | `! ~ & ^ \| + << >>` | 16 | 3 |
| `isLessOrEqual` | Return 1 iff `x <= y` | `! ~ & ^ \| + << >>` | 24 | 3 |
| `logicalNeg` | Compute `!x` without using `!` | `~ & ^ \| + << >>` | 12 | 4 |
| `howManyBits` | Minimum bits to represent x in two's complement | `! ~ & ^ \| + << >>` | 90 | 4 |
| `floatScale2` | Bit-level equivalent of 2*f | Any integer/unsigned ops; `if`, `while` allowed | 30 | 4 |
| `floatFloat2Int` | Bit-level equivalent of (int)f | Any integer/unsigned ops; `if`, `while` allowed | 30 | 4 |

#### 4.1 `bitXor`: XOR from NOT and AND

```c
/*
 * bitXor - x^y using only ~ and &
 *   Example: bitXor(4, 5) = 1
 *   Legal ops: ~ &
 *   Max ops: 14
 *   Rating: 1
 */
int bitXor(int x, int y);
```

Return `x ^ y` using only `~` and `&`. XOR means the two operands differ on a bit. Official example: `bitXor(4, 5) = 1`.

Hint: rewrite OR in terms of AND and NOT using De Morgan's laws, then ask what extra condition XOR needs on top.

#### 4.2 `tmin`: The Two's Complement Minimum

```c
/*
 * tmin - return minimum two's complement integer
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 4
 *   Rating: 1
 */
int tmin(void);
```

Return the smallest integer representable in 32-bit two's complement, i.e., $-2^{31}$. No parameters.

Hint: this value has a single 1 in its most significant bit, and shifts are allowed.

#### 4.3 `isTmax`: Recognize the Two's Complement Maximum

```c
/*
 * isTmax - returns 1 if x is the maximum, two's complement number,
 *     and 0 otherwise
 *   Legal ops: ! ~ & ^ | +
 *   Max ops: 10
 *   Rating: 1
 */
int isTmax(int x);
```

Return 1 iff `x` is the two's complement maximum (0x7fffffff, i.e., $2^{31}-1$). Notably, no shifts are allowed here.

Hint: consider what happens to TMax when you add 1; is there a relation between `x + 1` and `~x` around there? Beware: exactly one other input satisfies that same relation—your solution must distinguish it.

#### 4.4 `allOddBits`: All Odd Bits Set

```c
/*
 * allOddBits - return 1 if all odd-numbered bits in word set to 1
 *   where bits are numbered from 0 (least significant) to 31 (most significant)
 *   Examples: allOddBits(0xFFFFFFFD) = 0, allOddBits(0xAAAAAAAA) = 1
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 12
 *   Rating: 2
 */
int allOddBits(int x);
```

Bits are numbered 0 (least significant) to 31 (most significant); return 1 iff every odd-numbered bit of `x` is 1. Official example: `allOddBits(0xAAAAAAAA) = 1`.

Hint: the target mask 0xAAAAAAAA cannot be written directly (it exceeds 255). Build the 32-bit mask from the 8-bit seed 0xAA using shifts and ORs; then compress 'every bit matches' into a single-bit test.

#### 4.5 `negate`: Negation

```c
/*
 * negate - return -x
 *   Example: negate(1) = -1.
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 5
 *   Rating: 2
 */
int negate(int x);
```

Return −x. This one is a gift—provided you remember the definition of two's complement. Note `negate(0)` is 0, and `negate(TMin)` wraps back to TMin.

Hint: in two's complement, what is 'invert all bits, then add one'?

#### 4.6 `isAsciiDigit`: Recognize an ASCII Digit

```c
/*
 * isAsciiDigit - return 1 if 0x30 <= x <= 0x39 (ASCII codes for characters '0' to '9')
 *   Example: isAsciiDigit(0x35) = 1.
 *            isAsciiDigit(0x3a) = 0.
 *            isAsciiDigit(0x05) = 0.
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 15
 *   Rating: 3
 */
int isAsciiDigit(int x);
```

Return 1 iff `x` lies in 0x30 to 0x39 inclusive (the ASCII codes of '0' through '9'); otherwise 0. Official examples: `isAsciiDigit(0x35) = 1`, `isAsciiDigit(0x3a) = 0`.

Hint: the standard way to turn a range test into bit logic is to inspect the sign bit of a difference. Subtraction is banned, but addition is allowed—endpoint constants can be negated first.

#### 4.7 `conditional`: The Ternary Expression

```c
/*
 * conditional - same as x ? y : z
 *   Example: conditional(2,4,5) = 4
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 16
 *   Rating: 3
 */
int conditional(int x, int y, int z);
```

Equivalent to `x ? y : z`: pick y when x is nonzero, z when x is zero. Official example: `conditional(2, 4, 5) = 4`.

Hint: first squeeze x into an all-zeros-or-all-ones mask, then compute 'the part of y' and 'the part of z' simultaneously with that mask so no control flow is needed.

#### 4.8 `isLessOrEqual`: Less or Equal

```c
/*
 * isLessOrEqual - if x <= y  then return 1, else return 0
 *   Example: isLessOrEqual(4,5) = 1.
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 24
 *   Rating: 3
 */
int isLessOrEqual(int x, int y);
```

Return 1 iff `x <= y`, else 0. Official example: `isLessOrEqual(4, 5) = 1`. The trap is two's complement overflow: `y - x` wraps when x and y have opposite signs, so testing the sign of the difference alone is wrong.

Hint: look at the signs first. If the signs agree, subtraction cannot overflow and a difference test is safe; if they differ, the sign bits alone settle the answer.

#### 4.9 `logicalNeg`: NOT Without Not

```c
/*
 * logicalNeg - implement the ! operator, using all of
 *              the legal operators except !
 *   Examples: logicalNeg(3) = 0, logicalNeg(0) = 1
 *   Legal ops: ~ & ^ | + << >>
 *   Max ops: 12
 *   Rating: 4
 */
int logicalNeg(int x);
```

Implement `!x`: return 1 for x = 0 and 0 otherwise—without using `!`. Official examples: `logicalNeg(3) = 0`, `logicalNeg(0) = 1`.

Hint: find a property that belongs to 0 alone. What is the sign bit of x OR its own negation?

#### 4.10 `howManyBits`: How Many Bits

```c
/*
 * howManyBits - return the minimum number of bits required to represent x in
 *             two's complement
 *  Examples: howManyBits(12) = 5
 *            howManyBits(298) = 10
 *            howManyBits(-5) = 4
 *            howManyBits(0)  = 1
 *            howManyBits(-1) = 1
 *            howManyBits(0x80000000) = 32
 *  Legal ops: ! ~ & ^ | + << >>
 *  Max ops: 90
 *  Rating: 4
 */
int howManyBits(int x);
```

Return the minimum number of bits needed to represent x in two's complement. Official examples: `howManyBits(12) = 5` (01100), `howManyBits(-5) = 4` (1011), `howManyBits(0) = 1`, `howManyBits(-1) = 1`, `howManyBits(0x80000000) = 32`. With a 90-op allowance, this is the hardest puzzle of the lab.

Hint: flip negative numbers first, unifying the task to 'locate the most significant 1, then add one sign bit'. Binary-search in segments of decreasing width: does the top half contain a 1? then halve again... accumulating counts along the way. Both 0 and −1 must come out as 1 bit.

Before touching the two float puzzles, sketch the three single-precision fields from memory: sign s on top, then the 8-bit exponent exp, then the 23-bit fraction frac. Get the field extraction and reassembly shifts and masks fluent first, then start the case analysis.

```text
 31  30      23 22                    0
+---+-----------+---------------------+
| s |  exp (8)  |     frac (23)       |
+---+-----------+---------------------+
exp == 0        : zero / denormal   (E = 1 - 127)
exp == 255      : infinity / NaN    (frac == 0 ? inf : NaN)
otherwise       : normalized        (E = exp - 127, M = 1.frac)
```

Memorize the discriminant: exp all zeros means zero or a denormal (true exponent $E = 1 - \text{bias}$), exp all ones means infinity (frac zero) or NaN (frac nonzero), everything else is normalized (implicit leading 1). Every branch of both puzzles is decided by these three lines.

#### 4.11 `floatScale2`: Float Times Two

```c
/*
 * floatScale2 - Return bit-level equivalent of expression 2*f for
 *   floating point argument f.
 *   Both the argument and result are passed as unsigned int's, but
 *   they are to be interpreted as the bit-level representation of
 *   single-precision floating point values.
 *   When argument is NaN, return argument
 *   Legal ops: Any integer/unsigned operations incl. ||, &&. also if, while
 *   Max ops: 30
 *   Rating: 4
 */
unsigned floatScale2(unsigned uf);
```

The argument `uf` is the bit pattern of a single-precision float viewed as unsigned; return the bit pattern of $2 \times f$. NaN is returned unchanged. `if`, `while`, `&&`, and `||` are allowed.

Hint: split into fields (1 sign, 8 exponent, 23 fraction) and handle three classes: denormals (exponent all zero)—shifting the fraction left, including the carry into the exponent; normals—bump the exponent; specials (exponent all ones)—per the spec.

#### 4.12 `floatFloat2Int`: Float to Int

```c
/*
 * floatFloat2Int - Return bit-level equivalent of expression (int) f
 *   for floating point argument f.
 *   Argument is passed as unsigned int, but
 *   it is to be interpreted as the bit-level representation of a
 *   single-precision floating point value.
 *   Anything out of range (including NaN and infinity) should return
 *   0x80000000u.
 *   Legal ops: Any integer/unsigned operations incl. ||, &&. also if, while
 *   Max ops: 30
 *   Rating: 4
 */
int floatFloat2Int(unsigned uf);
```

Return the bit-level result of `(int) f`: the single-precision value rounded toward zero. Anything out of int range (including NaN and infinities) returns 0x80000000u. `if` and `while` are allowed.

Hint: the true exponent is $E = e - 127$. If $E < 0$ the result rounds to 0; if $0 \le E \le 23$, shift the fraction (with the implicit leading 1) into place; $E \ge 31$ is out of range. Don't forget to reattach the sign for negative values.

### 5. Worked Thinking Paths

Three puzzles below demonstrate how to approach a fresh puzzle. The examples show the reasoning path, not something to copy—please walk each one yourself.

#### Worked Example 1: `bitXor` via De Morgan

Read XOR off the truth table: a result bit is 1 exactly where x and y differ on that bit. Split that into two clauses: 'at least one of them is 1' AND 'they are not both 1'.

$$
x \oplus y = (x \lor y) \land \neg(x \land y)
$$

The second clause is already in NOT/AND form. The OR in the first clause is illegal, so flip it with De Morgan:

$$
x \lor y = \neg(\neg x \land \neg y)
$$

Substituting one into the other expresses XOR purely with `~` and `&`. What is worth remembering is not the endpoint but the method: first write the semantics in whatever logical words feel natural, then replace every illegal word one by one. You will find the 14-op budget generous for this route.

#### Worked Example 2: `isTmax` from the Off-by-One Property

TMax has a peculiar arithmetic behavior: it is the only positive number whose 'add one' flips the sign—TMax + 1 equals TMin exactly. That suggests testing the candidate relation 'is x + 1 equal to ~x'. Verify on scratch paper first: it holds for TMax. But don't code yet—sweep the relation across edge values: x = 0, x = −1, x = TMin, x = TMax.

The sweep reveals that −1 also satisfies the relation (adding one gives 0, and so does complementing). A complete solution must tell TMax and −1 apart—think about what other bit-level property separates them, then fold that distinction in. The 10-op budget forces you to merge both steps into one compact expression.

#### Worked Example 3: `howManyBits` by Halving

First eliminate negatives: in two's complement the bit-length question for a negative number mirrors 'where is the highest 1' for a positive one, and applying `~` unifies the two cases (with 0 and −1 as special bottoms). What remains is 'find the highest 1, then count the bits'.

Do not test bit by bit. Halve: is the top half nonzero? If yes, the answer includes at least 16 and you keep the top half; if no, you discard it. Each step costs one shift plus one test, and five halvings cover all 32 bits. Accumulate the per-step contributions and finally add the sign bit. Chaining the expressions along this skeleton fits comfortably in 90 ops—but only if you think through how each step's share is accumulated.

### 6. General Tactics When Stuck

Being stuck usually means you lack a systematic line of attack, not that you are not smart enough. Ask yourself the questions below in order; most deadlocks loosen within three steps:

- Translate the semantics into a truth table—write a few key inputs and expected outputs on scratch paper and look at the pattern.
- Find an identity—De Morgan, distributivity, or localization tricks like `x & 0xff` to replace illegal words with legal ones.
- Check the endpoints—plug TMin, TMax, 0, −1 into your draft expression and watch for overflow or missed cases; those are usually the hidden tests.
- Count operators—exceeding the limit means the logic is right but the route is roundabout; simplify instead of forcing it.
- If stuck for half an hour, move on and come back—the puzzles share many tricks.

One more habit worth forming: name your intermediates as local variables (the rules allow declarations), turning the expression into 'named steps'—it makes counting operators easier and lets you verify each segment on paper. The official style example `pow2plus1` is written exactly this way.

### 7. Common Mistakes

- Using `&&`, `||`, `!`, `-`, or `?:` in puzzles that ban them—the legality check fails the attempt, however correct the results.
- Writing big constants like `0xffffffff` or `0x80000000`. Only 0 through 255 are legal.
- Using `if`, `while`, or the ternary operator in integer puzzles (only the two float puzzles allow `if` and `while`).
- Forgetting that signed right shift is arithmetic—the high bits fill with the sign, not with zeros.
- Confusing `!` (logical not: 0 maps to 1, nonzero to 0) with `~` (bitwise complement).
- Reaching for arrays or structs to stash intermediates—everything beyond int/unsigned is banned.
- Submitting after testing only a few 'nice' numbers, then dying on hidden edge cases: 0, −1, TMin, TMax, single-bit values.
- In the float puzzles, forgetting NaN, infinities, denormals, or negative zero—one miss fails the hidden cases.
- Exceeding Max ops: the idea is right but the route is roundabout; the verdict names the puzzle, so simplify it.

### 8. Pre-Submission Checklist

- All 12 placeholder `return 2;` bodies are replaced; nothing half-finished remains.
- No banned operator, big constant, control construct, or extra type appears anywhere.
- Each puzzle is within its Max ops; when unsure, count your operators.
- You have hand-checked the edges: 0, 1, −1, TMin, TMax, 0x80000000, 0x7fffffff, plus the official examples in each comment.
- Both float puzzles return the required bit patterns for NaN, infinities, denormals, and zero.
- You have read every failure reason in the verdict instead of assuming 'just not tested yet'.

The official writeup PDF and the self-study handout (`datalab-handout.tar`) are in this lab item's resources. After clearing all 12 puzzles on-site, if you want the full official experience (including the 13th puzzle `floatPower2` and the `dlc`-style checking), download the handout and run `./driver.pl` after a local `make`.
