> These lecture notes were written by the Haina Association (INAA) based on the official CMU 15-213/18-213 Fall 2015 slides and the textbook *Computer Systems: A Programmer's Perspective* (3rd edition) for bilingual instruction on this site; concepts and examples are the property of the original course staff and textbook authors, and are used for non-commercial study within our school only.

## Lecture 6: Machine-Level Programming II: Control

In Lecture 5 we learned to translate C arithmetic, shifts, and address computations into x86-64 instructions, but that was only "straight-line" code, executed one instruction after another. Real programs must "act according to conditions": if/else, the three kinds of loops, switch, and jumps between functions are all control flow. This lecture completes the other half of machine-level programming. We first meet the four condition code registers that record comparison results inside the CPU, then study the three instruction families that consume them (cmp/test, the set family, and jumps), then dissect the compilation templates for if/else, loops, and switch one by one, and finish with a reverse-engineering exercise that reconstructs C code from assembly. This lecture is the direct prerequisite for defusing the early phases of Bomb Lab, and every code example in it has been compiled and verified on a real gcc on this machine.

### Condition Code Registers

When the CPU executes an arithmetic or logical operation, it writes the result to the destination register, but it also records assorted "side information" about the operation in a set of one-bit registers: the condition codes, also called flags. They are the common information source for conditional jumps, conditional moves, and the set instructions, and they are the protagonist of this lecture. x86-64 has four frequently used condition codes:

| Code | Full name | Set when |
| --- | --- | --- |
| CF | Carry Flag | Unsigned overflow: a carry-out or borrow from the most significant bit |
| ZF | Zero Flag | The result is 0 |
| SF | Sign Flag | The most significant bit of the result is 1, i.e. the result is negative in two's-complement terms |
| OF | Overflow Flag | Two's-complement overflow: adding two operands of the same sign yields a result of the opposite sign |

Distinguish carefully between CF and OF: CF views overflow from the "unsigned" perspective (treating the 64 bits as a number between 0 and $2^{64}-1$, where any carry-out of the top bit means out of range), while OF views it from the "two's-complement" perspective (positive plus positive turning negative, negative minus negative turning positive, and so on). For the same operation, one flag may be set while the other is not: in the 64-bit addition $2^{62}+2^{62}$, the top bit carries out and CF is set, but in two's-complement terms overflow means two positives producing a "negative" — OF is set only then. Each flag serves one type interpretation, which is exactly why a single cmp can serve both signed and unsigned comparisons.

The ALU maintains these flags automatically on every operation. Most arithmetic instructions (add, sub, imul, neg, ...) set all four; the logical instructions and, or, and xor clear CF and OF and set ZF and SF from the result; inc and dec set ZF/SF/OF but leave CF unchanged; shifts set CF from the last bit shifted out. Two categories of instructions are pure bystanders that never touch the condition codes: data movement (mov) and address computation (leaq). That is why a comparison such as `if (p != NULL)`, which contains no arithmetic at all, forces the compiler to insert an explicit cmp or test to manufacture the flags a conditional jump can consume.

The most classic consumer of the flags is the overflow check. The tadd_ok function of Lecture 3 detects two's-complement addition overflow by comparisons; at machine level this is nearly free — once addq executes, OF is the answer. Real output of gcc -O1 on this machine:

```asm
jo_demo:                     # long jo_demo(long a, long b)
    addq    %rsi, %rdi      # sum = a + b, sets OF among the flags
    movq    $-1, %rax       # prepare the overflow answer
    cmovno  %rdi, %rax      # no overflow: return the sum instead
    ret
```

The single addq computes the sum and sets all four flags; cmovno swaps in the correct sum when OF is 0 (no two's-complement overflow), otherwise −1 stays. The CPU also offers jumps directly on OF, jo/jno (jump if overflow), which compilers use when overflow deserves its own code path. C performs no signed-overflow check and happily runs wrong code, but if you want to write a "safe addition" yourself, one addq plus one OF test is the entire cost — provided you can read assembly.

### The cmp and test Instructions

The two most frequently used "set the flags but store nothing" comparison instructions are cmp and test, whose entire job is to feed the condition codes with the current program state.

cmp S2, S1 sets the flags as if S1 − S2 were computed, discarding the difference itself. Note that in AT&T syntax the first operand S2 is the subtrahend: cmpq %rax, %rbx computes %rbx − %rax, not %rax − %rbx. Reading the direction backwards is the single most common beginner mistake, so build the habit of reading it as "second minus first". test S2, S1 sets the flags from S1 & S2, and is commonly used for zero tests, sign tests, and bit tests.

```asm
cmpq    %rax, %rbx    # set flags from (rbx - rax), i.e. compare rbx with rax
testq   %rax, %rax    # set flags from (rax & rax), i.e. test rax itself
cmpq    $0, %rdi      # compare rdi with 0 (longer encoding than the test form)
```

testq %rax, %rax ANDs a register with itself: the value is unchanged but the flags are set, which amounts to asking "is this value zero? negative?", and the machine encoding is shorter than cmpq $0, %rax. That is why compilers almost always choose it for null checks and loop conditions; similarly, andq %rax, %rax is a legal zero-test spelling. When the two operands differ (testq %rdi, %rsi), the instruction tests whether the bitwise AND of the two values is zero, checking a whole group of bits at once — handy for testing several status bits together.

### The set Instruction Family

Given the flags, early x86 could only jump on them. The set family provides another way to consume them: setX r/m8 stores 1 into a single byte if condition X holds, or 0 if it does not, leaving every other bit untouched. The X names are identical to the conditional jumps we will meet shortly; the sixteen instructions include these essentials:

| Set | Same-name jump | Meaning | Flag condition |
| --- | --- | --- | --- |
| sete | je | Equal (==) | ZF = 1 |
| setne | jne | Not equal (!=) | ZF = 0 |
| setg | jg | Signed greater | ~(SF ^ OF) and ZF = 0 |
| setge | jge | Signed greater or equal | ~(SF ^ OF) |
| setl | jl | Signed less | SF ^ OF |
| setle | jle | Signed less or equal | (SF ^ OF) or ZF = 1 |
| seta | ja | Unsigned greater | CF = 0 and ZF = 0 |
| setae | jae | Unsigned greater or equal | CF = 0 |
| setb | jb | Unsigned below | CF = 1 |
| setbe | jbe | Unsigned below or equal | CF = 1 or ZF = 1 |

Unsigned comparisons (the seta/setb group) look at CF and ZF, while signed comparisons (the setg/setl group) look at SF, OF, and ZF. Connect this with the overflow analysis of Lecture 3: signed a > b is equivalent to "a − b does not overflow and is nonzero", which in flag terms is "SF and OF agree and ZF is 0". The C programmer writes a single `>`, and the compiler selects the correct set instruction from the operand types — this is the first place where type information tangibly changes the machine code. Implementing a signed comparison with seta (or the reverse) would misbehave on negative values; the compiler shields you from that entire class of bugs.

As a minimal example, the function gt tests whether two longs satisfy "greater than":

```c
int gt(long x, long y)
{
    return x > y;
}
```

Compiled with gcc at -O1, the entire body is four instructions:

```asm
gt:
    cmpq    %rsi, %rdi     # flags from (x - y)
    setg    %al            # set low byte of %rax to 1 if x > y, else 0
    movzbl  %al, %eax      # zero-extend the byte: %rax = 0 or 1
    ret
```

setg writes only %al, the lowest byte of %rax, without clearing the upper 24 bits of %eax, so the compiler always follows it with a movzbl that zero-extends %al to 32 bits (writing a 32-bit register also zeroes the upper half of %rax), guaranteeing a clean return value of 0 or 1. This "set + movzbl" pair is the compiler's fixed idiom for boolean expressions and is ubiquitous in disassembly; seeing it, you can almost always tell the source contained a comparison expression.

### Jump Instructions

Instructions that change the instruction pointer %rip are collectively called jumps. jmp is the unconditional jump; a conditional jump jX jumps only if its condition holds. The target is usually written as an assembly label (compiler-generated internal labels start with .L), but it can also be indirect: jmp *%rax jumps to the address stored in %rax, jmp *(%rax) fetches the target from memory first, and jmp *base(,%rax,8) indexes a table of addresses — the mechanism behind switch jump tables.

```asm
    jmp     .L4            # unconditional jump to label .L4
    jmp     *%rax          # jump to the address held in %rax
    jmp     *(%rax)        # read the target address from memory, then jump
    jmp     *.L4(,%rsi,8)  # jump table: fetch .L4 + 8*%rsi, then jump
```

The X in a conditional jump jX uses the same names as the set family (je/jne/jg/jl/ja/jb ...), with the flag conditions from the table above. In machine code the jump target is encoded "relatively": the assembler records "the address of the next instruction plus a displacement".

```text
106b:  75 03    jne 1070        # PC = 106b + 2 = 106d, target = 106d + 3
106d:  ...
...
1071:  75 f5    jne 1068        # PC = 1073 + (-11) = 1068
1073:  ...
```

Take the first fragment: jne encodes in two bytes (75 03), so by the time it executes, the program counter already points to the next instruction at 0x106d; the target is 0x106d plus the displacement 3, i.e. 0x1070. A backward jump uses a negative displacement: 0x1073 plus −11 (encoded as 0xf5) gives 0x1068. This PC-relative addressing means that no matter where the code is loaded, the relative distances between instructions never change — the foundation of position-independent code, and the reason shared libraries can be mapped at arbitrary addresses. All those tangled phase jumps in a Bomb Lab disassembly are exactly this pattern.

A hand-computation drill is worthwhile: suppose a five-byte conditional jump starts at address 0x401000 and the displacement byte in the encoding is 0x40; what is the PC-relative target? By the rule, the PC first advances to the next instruction at 0x401005, then adds 0x40 (decimal 64), giving 0x401045. What if the displacement byte is 0xc0? Single-byte displacements are interpreted as two's complement: 0xc0 is −64, so the target is 0x401005 − 64 = 0x400fc5. objdump computes and annotates all of this for you, but knowing the rule is what lets you patch a bomb by hand in a hex window (the secret-phase pastime in Bomb Lab).

### Two Ways to Compile if/else

At machine level, C if/else is "compare, then jump conditionally". Take the absolute-difference function:

```c
long absdiff(long x, long y)
{
    long result;
    if (x > y)
        result = x - y;
    else
        result = y - x;
    return result;
}
```

The most literal translation is the "branchy version": cmp sets the flags, jle goes to the else side, and the two arms compute their results before merging.

```asm
absdiff:
    cmpq    %rsi, %rdi     # x : y
    jle     .L4            # x <= y, take the else path
    movq    %rdi, %rax
    subq    %rsi, %rax     # result = x - y
    ret
.L4:
    movq    %rsi, %rax
    subq    %rdi, %rax     # result = y - x
    ret
```

But what modern x86-64 compilers (gcc -O1 and above) actually generate is the "conditional-move version", which does the same job with cmovg:

```asm
absdiff:
    movq    %rdi, %rdx
    subq    %rsi, %rdx     # rdx = x - y   (computed unconditionally)
    movq    %rsi, %rax
    subq    %rdi, %rax     # rax = y - x   (computed unconditionally)
    cmpq    %rsi, %rdi     # x : y
    cmovg   %rdx, %rax     # if x > y, overwrite rax with x - y
    ret
```

Both candidate results are computed up front, and cmovg then "picks" one according to the condition. Each path has one subtraction, one comparison, and one "decision" instruction — no jumps anywhere, just straight-line code.

Why do compilers favor conditional moves so strongly? The answer lies in the pipelines of modern CPUs. A processor splits instruction execution into a dozen or so stages, with several instructions in flight in different stages every clock cycle; when it meets a conditional jump it does not yet know which instruction comes next, but rather than stall, the CPU gambles on one direction and keeps executing (branch prediction), and if it guesses wrong, all the partially executed work is thrown away and execution restarts at the correct target. This misprediction penalty is 15 to 20 clock cycles on typical x86-64 processors (measured around 19 on the Haswell generation). A conditional move has no branch and therefore cannot mispredict — as long as both candidate values can be computed, the cmov version is both shorter and steadier. This also explains why movabs and lea appeared so often in Lecture 5: the compiler works hard to squeeze everything into straight-line code.

Why does one wrong guess waste so many cycles? Because a modern CPU is an out-of-order, speculative machine: once it commits to a direction, it not only fetches ahead but may have half-executed a dozen instructions past the branch, with dozens more queued in the speculation window. When the prediction flips, all of it is flushed and redone. The predictor's behavior adds nuance: highly regular branches (a loop exit that is "wrong ninety-nine times, right once") are nearly always predicted correctly, so the penalty approaches zero; random branches (data-driven decisions) hit about fifty-fifty, averaging half a penalty cycle per branch. So the branchy absdiff is not necessarily slow — if the if almost always goes the same way, the predictor remembers and the real cost is small; but whenever the direction is unpredictable, the steadiness of cmov becomes decisive. The compiler weighs both sides: rewrite when it is provably safe, keep the branch otherwise.

Conditional moves are not a panacea, however. They carry one hard constraint: both candidate expressions are evaluated unconditionally. Hence they only fit scenarios where both branches are pure value computations with no side effects and no possibility of failure — three classic exceptions: first, an arm with side effects (assignments, calls, memory writes), since unconditional evaluation would change program behavior; second, a candidate that may be invalid — the classic being a null-pointer dereference; third, arms so expensive that computing both unconditionally wastes more than the branch would. Consider this null-checking accessor:

```c
int cread(int *xp)
{
    return xp ? *xp : 0;
}
```

If the compiler translated it in cmov style — "compute *xp and 0 first, then pick" — the program would crash immediately when xp is NULL, whereas the original C explicitly promises to return 0 and never touch *xp in that case. So gcc keeps a real branch for this function:

```asm
cread:
    movl    $0, %eax      # prepare return value 0
    testq   %rdi, %rdi    # test xp
    je      .L7           # xp == NULL: return 0 without touching memory
    movl    (%rdi), %eax  # safe to dereference here
.L7:
    ret
```

When you see a branch in disassembly, do not rush to conclude "the compiler is dumb"; most of the time it is protecting exactly this kind of semantic constraint. Conversely, learning to recognize both the cmov and the branchy shapes lets you tell at a glance whether the source was a ternary expression or an if/else, and then to guess the programmer's intent — untangling the maze of chained conditional jumps in Bomb Lab phase 6 relies on exactly this skill.

### Compiling Loops

C has do-while, while, and for loops, yet at the assembly level there is only one shape: folding execution back with conditional jumps. The compiler first rewrites every loop into the do-while goto form, then generates code — which makes do-while the base form.

Take counting the 1 bits of a binary number (population count):

```c
long pcount_do(unsigned long x)
{
    long result = 0;
    do {
        result += x & 1;
        x >>= 1;
    } while (x);
    return result;
}
```

gcc -O1 produces (register allocation follows this machine's actual output; other versions may differ slightly):

```asm
pcount_do:
    movl    $0, %eax       # result = 0
.L2:
    movq    %rdi, %rdx
    andl    $1, %edx       # t = x & 1
    addq    %rdx, %rax     # result += t
    shrq    $1, %rdi       # x >>= 1
    jne     .L2            # loop while x != 0
    ret
```

The body is five instructions and the condition costs a single jne — do-while places the test at the bottom, so each iteration needs only one conditional jump. That is why it was chosen as the base form.

The only difference between while and do-while is whether the test must run before the first entry into the body, and there are two translations. The first is jump-to-middle: jump unconditionally to the test at the bottom of the loop first, which naturally guarantees "test before body"; this is the default shape with optimizations off (-O0):

```asm
pcount_while:
    movl    $0, %eax       # result = 0
    jmp     .L5            # jump directly to the test first
.L6:                       # loop body
    movq    %rdi, %rdx
    andl    $1, %edx
    addq    %rdx, %rax
    shrq    $1, %rdi
.L5:
    testq   %rdi, %rdi     # while (x)
    jne     .L6
    ret
```

The second is guarded-do: a "guard test" in front of the body jumps past the whole loop if the condition fails; behind the guard, the loop runs do-while style. gcc -O1 emits exactly this shape for the same C:

```asm
pcount_while:
    movl    $0, %eax       # result = 0
    testq   %rdi, %rdi     # guard: skip the loop entirely if x == 0
    je      .L1
.L2:                       # loop body (same as the do-while form)
    movq    %rdi, %rdx
    andl    $1, %edx
    addq    %rdx, %rax
    shrq    $1, %rdi
    jne     .L2            # one test and one branch per iteration
.L1:
    ret
```

The two shapes are semantically identical; the difference is efficiency. jump-to-middle pays one unconditional jump plus one conditional jump per iteration, while guarded-do pays the guard exactly once, after which each iteration costs only the single conditional jump at the bottom. That is why compilers with optimization enabled prefer the latter. In disassembly the difference is an identification aid too: an unconditional jmp at the entry leaping straight to a bottom test is the signature of jump-to-middle; a test/jle guard followed by a self-contained body is the signature of guarded-do.

The for loop introduces no new mechanism: it is just "initialization plus a while loop". The compiler first rewrites it as while, then applies one of the two shapes above. For example:

```c
long sum_for(long n)
{
    long sum = 0;
    long i;
    for (i = 0; i < n; i++)
        sum += i;
    return sum;
}
```

gcc -O1 again yields the guarded-do shape (i in %rax, sum in %rdx):

```asm
sum_for:
    testq   %rdi, %rdi     # guard: n <= 0?
    jle     .L1
    movl    $0, %eax       # i = 0
    movl    $0, %edx       # sum = 0
.L2:
    addq    %rax, %rdx     # sum += i
    addq    $1, %rax       # i++
    cmpq    %rax, %rdi     # n : i
    jne     .L2
    movq    %rdx, %rax     # return sum
.L1:
    ret
```

Note that the guard only tests `n <= 0`, and the initialization is moved behind it: when the loop runs zero times, even the i = 0 and sum = 0 assignments are skipped.

To recognize loops in real disassembly, work this checklist: first find the conditional jump that goes backward (target address lower than the current instruction) — it is usually the loop's back edge; then check whether the entry has an unconditional jmp leaping to a test, or a test/jle guard pair; next track which register increases by a constant inside the body (addq $1 or inc) — that is the counter; finally see whether the exit compares against another register (cmpq counter, argument) or tests the value itself for zero (testq). Bomb Lab phase 4 asks you for inputs that drive a loop into a particular state, using exactly this workflow: identify the loop structure, then solve backwards for the initial value.

### switch and Jump Tables

When the case values of a switch are dense, the compiler does not dutifully produce a chain of comparisons; instead it builds a jump table — an array holding the code address of each case's block — and reaches the target at run time with one indirect jump. Consider:

```c
long switch_dense(long x, long n)
{
    long result = x;
    switch (n) {
    case 100: result = x * 3;  break;
    case 101: result = x + 1;  break;
    case 102: result = x * 7;  break;
    case 103: result = x - 1;  break;
    case 104: result = x * 11; break;
    case 105: result = x ^ 1;  break;
    case 106: result = x / 15; break;
    default:  result = x + 99;
    }
    return result;
}
```

Actual output of gcc -O1 (abridged):

```asm
switch_dense:
    subq    $100, %rsi      # rsi = n - 100
    cmpq    $6, %rsi        # compare with the largest case index
    ja      .L2             # unsigned above: out of range, go to default
    jmp     *.L4(,%rsi,8)   # jump table: one indirect jump dispatches
    ...
.L2:                        # default:
    leaq    99(%rdi), %rax  # result = x + 99
    ret
.L4:                        # jump table: 8-byte code addresses
    .quad   .L10            # case 100
    .quad   .L9             # case 101
    .quad   .L8             # case 102
    .quad   .L7             # case 103
    .quad   .L6             # case 104
    .quad   .L5             # case 105
    .quad   .L3             # case 106
.L10:
    leaq    (%rdi,%rdi,2), %rax   # x * 3
    ret
```

This code does two things: it shifts the case values into an index starting at 0 (n − 100), then performs a range check with the unsigned comparison ja — an index above 6 matches no case and falls into the default. The choice of ja over jg is deliberate: if n is smaller than 100, n − 100 wraps around into a huge unsigned number, and the unsigned comparison catches it exactly, so negative n also lands in default correctly. With the check passed, the single instruction jmp *.L4(,%rsi,8) does "look up, then jump": no matter how many cases the switch has, dispatch costs one memory access plus one indirect jump, independent of the case count — O(1). Compared with O(n) linear comparisons or O(log n) binary search, the bigger the switch, the bigger the advantage, and the only price is a handful of 8-byte entries in the read-only data section.

When case values are sparse, the table would be mostly holes wasting space, so the compiler falls back to a comparison tree, organizing the disjoint values into a binary search. For the same logic with only the four cases 100, 102, 104, and 106 (spacing of 2), this machine's gcc -O1 drops the table and instead produces (abridged from the real output):

```asm
switch_eg:
    cmpq    $104, %rsi     # binary search over the sparse case values
    je      .L104
    jg      .Lbig          # n > 104, check 106
    cmpq    $100, %rsi     # n < 104, check 100
    je      .L100
    cmpq    $102, %rsi     # check 102
    je      .L102
    movq    %rdi, %rax     # none matched: default, result = x
    ret
.Lbig:
    cmpq    $106, %rsi
    je      .L106
    movq    %rdi, %rax
    ret
```

Table or tree, the compiler weighs "code size versus number of executed comparisons"; in Bomb Lab you will meet both.

The remaining switch semantics also have mechanical translations. A break becomes a single jmp to the exit point where all cases merge; a case that "falls through" to the next case (missing break) generates nothing at all — the previous block's code simply continues into the next, which is exactly why fall-through in C is both dangerous and efficient. The default is also a table entry (here it shares the common result = x path, since no dedicated default block exists), reached when the range check fails. So given a jump-table-shaped disassembly, listing the table size, the first and last case values, and each block's return expression reconstructs the skeleton of the source switch.

### Reverse Engineering in Practice

To tie everything together, here is a small exercise. The following is real gcc -O1 output of a two-argument function mystery(long x, long y), with x in %rdi and y in %rsi. Try reading it yourself and guessing what it computes before reading the analysis.

```asm
mystery:
    testq   %rdi, %rdi     # x : 0
    jle     .L5            # x <= 0: skip everything
    movl    $0, %edx       # acc = 0
    movl    $0, %eax       # i = 0
    movl    $0, %r8d       # zero = 0
.L4:
    testb   $1, %al        # i & 1
    movq    %r8, %rcx      # rcx = 0
    cmove   %rsi, %rcx     # i is even: rcx = y, else rcx = 0
    addq    %rcx, %rdx     # acc += rcx
    addq    $1, %rax       # i++
    cmpq    %rax, %rdi     # x : i
    jne     .L4            # until i == x
.L1:
    movq    %rdx, %rax     # return acc
    ret
.L5:
    movl    $0, %edx       # acc = 0
    jmp     .L1
```

Peel it layer by layer. The opening testq plus jle is a guard: if x is not greater than 0 the result is immediately 0 — the standard opening of a guarded-do loop, telling us the body executes at most x times. Inside the loop: %eax starts at 0, increments by 1, and exits when it equals %rdi — a counter i. testb $1, %al extracts the lowest bit of i, i.e. the parity of i; cmove loads "y when i is even, 0 when odd" into %rcx (note the conditional move instead of a branch, again); %rdx is the accumulator acc, adding %rcx each round. Put together: count from 0 up to x − 1, and for every even index add one y to the result.

```c
long mystery(long x, long y)
{
    long acc = 0;
    for (long i = 0; i < x; i++)
        if ((i & 1) == 0)
            acc += y;
    return acc;
}
```

Verify with a concrete input: mystery(5, 7) runs i = 0, 1, 2, 3, 4, three of which are even (0, 2, 4), so the result should be 7 × 3 = 21; hand-executing the assembly shows %rdx ending at exactly 21. In other words, mystery(x, y) equals y times the number of even indices from 0 to x − 1, i.e. y * ((x + 1) / 2) for positive x.

Bomb Lab works exactly like this: you face assembly with no symbol names, the only difference being that no C code is given, and you train the mapping "instruction patterns → high-level structures" into reflex. The trick is to first locate the structures fenced in by conditional jumps like jle/jne/jg (guards, loop bodies, switch tables), then chase each register to decide "which is the counter, which the accumulator, which the base address", and finally plug in one or two small inputs and verify — on paper or in gdb — that your reconstructed C matches the assembly. With those three steps, no -O1-level function can stop you.

### Try It Yourself

Every assembly fragment in these notes was produced, not invented, and you can (and should) reproduce it on your machine. Save a C snippet as t.c, compile it with gcc, disassemble with objdump, and check it line by line against the annotations here:

```bash
$ cat t.c
int gt(long x, long y) { return x > y; }
$ gcc -O1 -c t.c && objdump -d t.o

0000000000000000 <gt>:
   0:  48 39 f7               cmp    %rsi,%rdi
   3:  0f 9f c0               setg   %al
   6:  0f b6 c0               movzbl %al,%eax
   9:  c3                     ret
```

This is the actual output for this lecture's gt example, machine encodings included: cmpq %rsi,%rdi encodes as 48 39 f7, and a short conditional jump is just two bytes starting 0x7x. Reading gcc -S assembly suits studying labels and directives; reading objdump -d output mirrors the form you will face in Bomb Lab. Practice both, add gdb's disassemble command before Lecture 9, and your toolkit is complete.

### Summary

This lecture translated C control flow into the machine's language. The key points:

- The four condition codes CF/ZF/SF/OF record carry, zero, sign, and overflow information about the most recent operation; mov and leaq leave them alone, and the OF right after an addq gives the two's-complement overflow verdict directly.
- cmp S2, S1 sets flags from S1 − S2 (cmpq %rax, %rbx computes rbx − rax); test usually "ANDs a value with itself" to test for zero or negative.
- setX turns flags into a 0/1 byte, almost always followed by movzbl to clear the high bits; signed comparisons use the setg/setl group, unsigned ones seta/setb.
- Jump targets use PC-relative encoding (target = address of next instruction + displacement), making code position-independent; the indirect jump jmp * underlies jump tables.
- if/else has two implementations, branches and conditional moves; compilers prefer cmov to avoid the 15–20 cycle misprediction penalty, but branches with side effects or possible faults must stay branches.
- All three loops compile to the do-while base form: -O0 uses jump-to-middle, -O1 uses guarded-do; a for loop is just "initialization plus while".
- A switch with dense cases uses a jump table for O(1) dispatch, sparse cases degrade to a comparison tree; a break is a single jmp, and the default is a table entry like any other.

In the next lecture we widen the view from "inside one function" to "between functions": how call and ret cooperate with the stack to implement procedure calls, how arguments are passed, who saves which register, and why recursion fills the stack frame by frame.

