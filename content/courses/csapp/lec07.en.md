> These lecture notes were written by the Haina Association (INAA) based on the official CMU 15-213/18-213 Fall 2015 slides and the textbook *Computer Systems: A Programmer's Perspective* (3rd edition) for bilingual instruction on this site; concepts and examples are the property of the original course staff and textbook authors, and are used for non-commercial study within our school only.

## Lecture 7: Machine-Level Programming III: Procedures

So far we have studied only the code inside a single function. Real programs consist of thousands of mutually calling functions, and this lecture studies how procedures (in C, functions) are implemented at machine level: the caller hands control and arguments to the callee, the callee computes a result, restores the scene, and hands control back. Three things make the cooperation work — the stack, the call/ret instructions, and a set of register conventions codified in the ABI (Application Binary Interface). Once you understand those three, the sentence "a function call is just pushing a return address" truly lands, and recursion stops being mysterious: it is the same mechanism nested one level deeper. Every assembly fragment in this lecture was compiled and checked with gcc on this machine.

### The Stack: Infrastructure for Procedure Calls

The x86-64 stack in memory grows toward lower addresses: pushing data decreases %rsp, popping increases it. %rsp (the stack pointer) always points to the newest 8 bytes on the stack. The dedicated instructions for reading and writing the stack are pushq and popq:

```asm
pushq   %rbp                # equivalent to: subq $8,%rsp ; movq %rbp,(%rsp)
popq    %rbp                # equivalent to: movq (%rsp),%rbp ; addq $8,%rsp
```

pushq first subtracts 8 from %rsp, then writes the data at the new top; popq reverses the order, reading the data first and then adding 8 to %rsp. Memorize the two equivalent expansions — compilers sometimes manipulate the stack with raw sub/mov combinations, and you must recognize them in disassembly. Note that popq does not erase the 8 bytes it reads; it merely moves the pointer, and the old data stays until the next push overwrites it. Seeing stale values in "popped" stack while debugging is not a bug — it is the stack's nature.

Why do function calls use a stack? Because the call pattern is inherently last-in-first-out: the most recently called function returns first. Each function occupies a contiguous stretch of memory called a stack frame, holding its own local variables, saved register values, and return address; when the function returns, the frame is dead, and raising %rsp reclaims it all with no explicit cleanup code. Recursion is "free" precisely because every call level automatically receives a brand-new stack frame.

One thing must be punctured right away: the stack has no bounds checking. %rsp is just an ordinary register; pushing past the end raises no alarm, and data quietly marches into other memory. The operating system gives each thread a limited stack region (Linux defaults to 8 MiB, visible via ulimit -s); writing beyond it either hits the guard page at the bottom and crashes the program immediately, or — worse — silently corrupts someone else's data. The buffer-overflow attacks of Lecture 9 attack exactly this "no bounds checking" property.

### The call and ret Instructions

The heart of procedure calls is an instruction pair. call label does two things: it pushes the return address — the address of the instruction just after the call — onto the stack, then jumps to label. ret pops the return address off the stack into %rip, resuming execution at the instruction that followed the call.

```asm
main:
    ...
    call    mult2           # push return address, then jump to mult2
    ...                     # execution resumes here after mult2 returns
mult2:
    ...
    ret                     # pop the return address into %rip
```

This pair answers a naive question: how does the CPU know where a function should return to? The answer is not in the instruction but on the stack — every call level writes its "way home" onto the stack. It is also precisely because the return address sits on the stack right next to local buffers that overwriting it hijacks control flow; that is the entire premise of the buffer-overflow attacks of Lecture 9, but we set that aside for now.

Why does the return address live on the stack instead of in some register? Because calls nest: mult2 itself calls others, and a register holding the return address would be overwritten by the second call — and saving that register would need... the stack again. Putting the return address directly on the stack makes the "save" happen automatically inside the call instruction, correct no matter how deep the nesting — a textbook case of matching a data structure (LIFO) to an access pattern (nested calls).

Calls also come in indirect forms: call *%rax calls through an address held in a register (this is how C function pointers are implemented), and call *(%rax) fetches the target address from memory first. Every jump rule from Lecture 6 applies here unchanged, except that call pushes one extra return address.

### x86-64 Stack Frame Layout

The stack a function sees when called contains, from low to high addresses: some of its own arguments, the return address, and the caller's frame. As the function executes it extends its own frame below the return address. A typical x86-64 stack frame contains:

- The return address (pushed by the call instruction);
- callee-saved registers that need preserving (pushed only if used);
- local variables and temporaries that do not fit in registers;
- padding bytes inserted to satisfy alignment requirements;
- the 7th and later arguments of functions this one calls, pushed on their behalf.

One important historical change: in the 32-bit era every function fenced its own frame with %rbp (the base pointer) — push the old %rbp, then mov %rsp,%rbp, and locate all locals relative to %rbp while %rsp moved freely with argument pushes. On x86-64 this "frame pointer" is gone by default: the compiler locates every local with %rsp-relative addressing alone (each function knows exactly how far it moved %rsp), and the freed %rbp rejoins the general register pool. The cost is that whenever %rsp shifts inside the body, the offsets of locals shift with it — the compiler's problem, not yours; when reading assembly, just remember "everything is relative to %rsp". The compiler still records the frame layout in debug information, and gdb backtraces rely on .cfi metadata rather than %rbp.

The frame pointer is not extinct, though. When the frame size can only be determined at run time — a function using alloca or a variable-length array — %rsp gets shifted dynamically, fixed offsets break, and gcc re-establishes %rbp for such functions (verified on this machine):

```asm
g:                          # char *p = alloca(n); ... (gcc -O1)
    pushq   %rbp
    movq    %rsp, %rbp      # %rbp is re-established: the frame is dynamic
    pushq   %r12
    pushq   %rbx
    ...
    subq    %rdi, %rsp      # alloca: %rsp moves by a runtime amount
```

So when you see a push %rbp; mov %rsp,%rbp opening in modern disassembly, don't rush to dismiss it as un-optimized legacy code — first suspect a dynamic stack allocation inside.

Another hard rule comes from the System V ABI: at the moment the call instruction executes, %rsp must be a multiple of 16 (stack aligned to 16 bytes so SSE instructions can move 16 bytes at a time). Hence the abundance of "inexplicable" subq $8,%rsp or subq $24,%rsp instructions — stack adjustments with no matching local variable are almost always alignment padding. After call pushes the 8-byte return address, %rsp at function entry is exactly 8 short of a 16-byte boundary; two 8-byte pushes inside the function realign it. When you meet a lone subq $8,%rsp in the function-pointer example later, you will recognize its identity instantly.

### Argument Passing and Return Values

x86-64 abandoned the old "push every argument" scheme: the first 6 integer or pointer arguments go into registers, and only the rest go on the stack. The order of these six registers is fixed and obeyed by compilers, assemblers, and libraries alike:

| Argument | Register | Notes |
| --- | --- | --- |
| 1 | %rdi | First integer/pointer argument |
| 2 | %rsi | Second |
| 3 | %rdx | Third |
| 4 | %rcx | Fourth |
| 5 | %r8 | Fifth |
| 6 | %r9 | Sixth |
| 7 and beyond | stack | pushed by the caller, accessed via %rsp-relative addressing |
| Return value | %rax | integer/pointer return value (up to 16 bytes may split across %rax and %rdx) |

Floating-point arguments travel separately: up to 8 of them use %xmm0–%xmm7, and a floating-point return value comes back in %xmm0. Integer and floating-point arguments number their own independent sequences: in f(int a, double x, int b), a goes to %rdi and b to %rsi (the second integer argument), while x goes to %xmm0 (the first floating-point argument) — the two counters never interfere.

Now a seven-argument example:

```c
long sum7(long a1, long a2, long a3, long a4, long a5, long a6, long a7)
{
    return a1 + a2 + a3 + a4 + a5 + a6 + a7;
}
```

Actual gcc -O1 output:

```asm
sum7:
    addq    %rsi, %rdi     # a1 + a2
    addq    %rdx, %rdi     # + a3
    addq    %rcx, %rdi     # + a4
    addq    %r8, %rdi      # + a5
    leaq    (%rdi,%r9), %rax   # + a6, keep the sum in %rax
    addq    8(%rsp), %rax  # + a7, fetched from the stack
    ret
```

The final addq 8(%rsp) deserves a close look. On entry, %rsp points to the return address, so the 7th argument — pushed by the caller before the call — sits exactly at %rsp + 8. As long as the function has not pushed anything itself, that %rsp-relative position stays valid; an 8th argument would sit at %rsp + 16.

How does the caller place the 7th argument? Here is the real call sequence (lightly abridged):

```asm
g7:                         # long g7(long x) { return sum7(x,1,2,3,4,5,42); }
    pushq   $42             # stack the 7th argument at (%rsp)
    movl    $5, %r9d        # 6th argument
    movl    $4, %r8d        # 5th argument
    movl    $3, %ecx        # 4th argument
    movl    $2, %edx        # 3rd argument
    movl    $1, %esi        # 2nd argument
                            # 1st argument (x) is already in %rdi
    call    sum7            # pushes the return address on top of $42
    addq    $8, %rsp        # caller pops the stack argument
    ret
```

The caller pushes 42 onto the stack top, and call then pushes the return address above it — which is why the callee finds the argument at %rsp+8. When sum7 returns, the caller pops the 8 bytes it pushed (addq $8,%rsp). Whoever pushes, cleans up; this convention returns %rsp to its original position after every call.

Add one more argument and the stack arguments acquire an ordering. Here is a real eight-argument call (gcc -O1):

```asm
g8:                         # long g8(long x) { return sum8(x,1,2,3,4,5,42,43); }
    subq    $8, %rsp        # alignment padding: keep %rsp 16-aligned at the call
    pushq   $43             # 8th argument goes in first, deeper in the stack
    pushq   $42             # 7th argument on top: %rsp+8 inside the callee
    movl    $5, %r9d        # arguments 6 down to 2 go into registers
    movl    $4, %r8d
    movl    $3, %ecx
    movl    $2, %edx
    movl    $1, %esi
    call    sum8
    addq    $24, %rsp       # pop both stack arguments and the padding
    ret
```

Stack arguments are pushed in reverse order: the 8th first, the 7th second, so the 7th argument lands at %rsp+8 and the 8th at %rsp+16 — addresses in increasing order matching argument order. Note the opening subq $8,%rsp: the two pushes consume 16 bytes, and to keep %rsp 16-byte aligned at the call, 8 bytes of padding go in first — the alignment rule from the previous section showing up in person. The closing addq $24,%rsp discards the padding and both arguments in one stroke, leaving %rsp exactly where it started.

### Register Saving Conventions

There are only 16 registers but calls nest arbitrarily deep, so registers inevitably get reused. The ABI splits all registers into two classes and settles the question "will calling someone clobber my data?" once and for all:

| Registers | Role | Saving convention |
| --- | --- | --- |
| %rax | Return value | caller-saved |
| %rdi, %rsi, %rdx, %rcx, %r8, %r9 | Arguments 1–6 | caller-saved |
| %r10, %r11 | Scratch | caller-saved |
| %rbx, %rbp | General purpose | callee-saved |
| %r12–%r15 | General purpose | callee-saved |
| %rsp | Stack pointer | Special: must be restored on return |

caller-saved means "assume it dies at a call": before calling any function, if a value in %rax or friends is still needed, save it yourself, because the callee is entitled to trash them. callee-saved is the mirror image: a callee that wants to use %rbx and friends must save the old values on entry and restore them before returning, so the caller sees no change. In one sentence: caller-saved registers are the caller's responsibility, callee-saved registers are the callee's.

The conventions let the compiler price each call precisely: caller-saved registers never survive a call, so their contents must be spilled or recomputed; callee-saved registers survive calls, but at the price of one push/pop. So code such as "a loop that happens to need 3 live variables" makes the compiler prefer callee-saved registers, letting the values rest undisturbed across calls.

When will you actually see a push %rbx in the wild? Whenever a value must survive a call. A value in a caller-saved register is untrustworthy the instant a call happens, so copying it into %rbx–%r15 (pushing the original first) is the cheapest and most common preservation trick; conversely, a function opening with push %rbx; push %r12; push %r13 tells you immediately it keeps at least three values alive across calls. Although %rbp is now an ordinary callee-saved register, many compilers still favor %rbx out of its historical association with the stack.

### Recursion

Given the stack and the saving conventions, recursion involves no new machinery: every recursive call is an ordinary call, and every level owns its independent stack frame and its private copy of the arguments. Take factorial:

```c
long rfact(long n)
{
    if (n <= 1)
        return 1;
    long t = rfact(n - 1);
    return n * t;
}
```

Actual gcc -O1 output:

```asm
rfact:
    movq    $1, %rax       # return value for the base case
    cmpq    $1, %rdi       # n : 1
    jle     .L1             # n <= 1: return 1
    pushq   %rbx           # save the caller's %rbx (callee-saved)
    movq    %rdi, %rbx     # keep n in %rbx across the recursive call
    leaq    -1(%rdi), %rdi # n - 1
    call    rfact          # recursive call: pushes a fresh return address
    imulq   %rbx, %rax     # n * rfact(n-1), %rbx still holds this frame's n
    popq    %rbx           # restore the caller's %rbx
.L1:
    ret
```

This shows the callee-saved convention in action: n travels in %rdi, which is caller-saved and dies the moment the recursive call happens, so n is first copied into %rbx for safekeeping; and since %rbx is callee-saved, rfact must push the original value and pop it back before returning. Every recursive level pushes a return address and a %rbx, moving %rsp down one notch, so each level's n stays untouched.

Drawing the stack while rfact(3) unfolds (addresses decrease downward):

```text
              stack while rfact(3) is unwinding
 ─────────────────────────────────────────────────────────
 high   │ main's frame (the caller of rfact(3))
        ├──────────────────────────────────────────────
        │ return address (back into main)        ← pushed by call rfact(3)
        │ saved %rbx (main's original value)      ← pushed by pushq %rbx
        ├──────────────────────────────────────────────
        │ return address (back into rfact(3))
        │ saved %rbx = 3 (rfact(3)'s n)
        ├──────────────────────────────────────────────
        │ return address (back into rfact(2))    ← %rsp points here
 low    └──────────────────────────────────────────────
```

rfact(1) satisfies n ≤ 1 and returns immediately, pushing nothing. Once the deepest level returns, each level executes imul, pop %rbx, ret, %rsp climbs back up, and the three multiplications unwind along the way. The flip side: recursion has no free depth — at roughly 16 bytes per level, the default 8 MiB stack sustains hundreds of thousands of factorial levels, provided each level is as lean as rfact; a local array fattens the frame fast. When the depth exhausts the stack region, %rsp plows into other memory — that is stack overflow (running out of stack space), a different phenomenon from the buffer overflow of the next lecture, though the two often appear together.

For contrast, here is the same rfact compiled without optimization (-O0), showing the full "locals on the stack" form:

```asm
rfact:                      # compiled with -O0
    subq    $40, %rsp       # reserve a 40-byte frame for locals
    movq    %rdi, 8(%rsp)   # spill n to the stack
    cmpq    $1, 8(%rsp)     # n : 1
    jg      .L4
    movl    $1, %eax        # return 1
    jmp     .L5
.L4:
    movq    8(%rsp), %rax
    subq    $1, %rax
    movq    %rax, %rdi      # n - 1
    call    rfact
    movq    %rax, 24(%rsp)  # spill the temporary t
    movq    8(%rsp), %rax
    imulq   24(%rsp), %rax  # n * t
.L5:
    addq    $40, %rsp
    ret
```

The -O0 version stores parameter n at 8(%rsp) and temporary t at 24(%rsp), loading and storing from memory at every use; each frame is 40 bytes, 2.5 times the -O1 version. Reading the two side by side pays off: the register allocation of -O1 is, in essence, renaming the -8(%rsp)-style stack slots of -O0 into registers.

### Arrays, Structs, and Pointers as Arguments

A C array "decays" into a pointer to its first element when passed — array contents are never copied wholesale. A struct passed by value gets split across registers (small structs fit entirely in registers), a large one is copied onto the stack, so in practice you either pass a pointer or keep the struct local. Here is a function receiving an "array of structs":

```c
struct S {
    int i;
    char c;
};

char sc(struct S *A, long i)
{
    return A[i].c;
}
```

The entire gcc -O1 output is one memory-access instruction:

```asm
sc:
    movzbl  4(%rdi,%rsi,8), %eax   # byte at A + 8*i + 4
    ret
```

What arrives in %rdi is the address of A[0], not the array itself. The addressing expression 4(%rdi,%rsi,8) computes "base of A + 8·i + 4" in one step: 8 is sizeof(struct S) (a 4-byte int plus a 1-byte char plus 3 bytes of padding, alignment territory for the next lecture), and the offset 4 is the position of member c inside the struct. Array subscripting, member selection, and pointer arithmetic all melt into this single compound addressing mode at assembly level — there is no "array access" instruction, only address computation.

### Function Pointers and Indirect Calls

In C, a function name used in an expression is the function's address, and a function pointer makes a "procedure" into data you can pass, store, and compare. qsort comparators, callback registration, and table-driven menus all stand on it:

```c
long leaf3(long x) { return x * 3; }

long apply(long (*fp)(long), long x)
{
    return fp(x);
}
```

gcc -O1 output:

```asm
apply:
    subq    $8, %rsp        # alignment padding only: no frame data needed
    movq    %rdi, %rax      # the function pointer
    movq    %rsi, %rdi      # shift the 2nd argument into the 1st slot
    call    *%rax           # call through the function pointer
    addq    $8, %rsp
    ret
```

call *%rax is the entire secret of function pointers: the target address sits in a register, a direct cousin of jmp *%rax. Two details deserve attention: fp arrives in %rdi (first argument), but the callee also expects its own first argument in %rdi, hence the register shuffle — the compiler must translate "my arguments" into "its arguments"; and that subq $8,%rsp serves alignment only, since this function has no locals. Whenever a call in disassembly has a * form, the source almost surely involves a function pointer or a virtual call.

### Local Variables and Register Caching

The final puzzle piece: where do local variables live? The answer depends on the optimization level and register pressure. With optimization on, the compiler caches hot variables directly in registers, leaving not one memory access; at -O0, for debuggability, every local sits dutifully on the stack, read and written via %rsp-relative addressing, so the code is full of movq %rdi,-8(%rsp)-style "spill and reload" round trips — the rfact comparison above already displayed both shapes. The same function can look completely different at -O0 versus -O2, so the first thing to establish about any disassembly is the optimization level it was built with.

Nothing illustrates "registers are everything" like a function that never touches the stack. A leaf function (one that calls nothing) does not even extend the stack below the return address:

```c
long leaf3(long x)
{
    return x * 3;
}
```

gcc -O1 output — not even a push:

```asm
leaf3:
    leaq    (%rdi,%rdi,2), %rax   # x + x*2 == x*3
    ret
```

%rsp is untouched and the return address is undisturbed. Compared with rfact's 16 bytes per level, stack frames shrink and grow strictly on demand: the compiler knows exactly which registers and how many stack slots each function needs, and smaller is better. When you reach phases 5 and 6 of Bomb Lab, you will meet both extremes in the same objdump run; revisit this section then and it will read differently.

### Try It Yourself

The same method works for every fragment in this lecture. Reproduce sum7 on your machine:

```bash
$ cat p.c
long sum7(long a1, long a2, long a3, long a4, long a5, long a6, long a7) {
    return a1+a2+a3+a4+a5+a6+a7;
}
$ gcc -O1 -c p.c && objdump -d p.o

0000000000000000 <sum7>:
   0:  48 01 f7               add    %rsi,%rdi
   3:  48 01 d7               add    %rdx,%rdi
   6:  48 01 cf               add    %rcx,%rdi
   9:  4c 01 c7               add    %r8,%rdi
   c:  4a 8d 04 0f            lea    (%rdi,%r9,1),%rax
  10:  48 03 44 24 08         add    0x8(%rsp),%rax
  15:  c3                     ret
```

The hex on the left of each instruction is its machine encoding: the 48 prefix marks 64-bit register operations, and in the last instruction 48 03 44 24 08 the byte 08 is exactly the 8 in 8(%rsp). A worthwhile exercise: add an eighth argument to sum7, recompile, and watch 0x10(%rsp) appear — the best test of whether you truly understand stack arguments. The changing frames of recursion are best walked through in gdb: set break rfact, single-step, and print $rsp right before and after each call, watching the stack diagram from the previous section grow before your eyes.

### Summary

Pack this lecture into the toolbox:

- The stack grows toward lower addresses with %rsp on top; pushq/popq are equivalent to "sub/mov and mov/add" combinations; the stack has no bounds checking, and Linux grants only 8 MiB by default.
- call pushes the return address then jumps, ret pops it; a function "knows the way home" entirely through these 8 stack bytes, and nested calls match the LIFO structure naturally.
- x86-64 no longer uses %rbp as a frame pointer; every local is addressed relative to %rsp; %rsp must be 16-byte aligned at the call, and stray subq $8 instructions are usually padding.
- The first 6 integer arguments travel in %rdi %rsi %rdx %rcx %r8 %r9; from the 7th onward they go on the stack in reverse order (7th at %rsp+8, 8th at %rsp+16); the return value rides in %rax, floating point in the %xmm series.
- Registers split into caller-saved and callee-saved classes; recursion has no special mechanism — one stack frame per level, kept mutually undisturbed by the saving conventions.
- Arrays pass as first-element addresses, an A[i].c access compiles to a single compound addressing D(Rb,Ri,s), and a function-pointer call is call *%rax.

The next lecture turns the camera from control flow to data: how an array reaches any element in one addressing instruction, how multidimensional arrays are laid out, why structs contain "padding", and how alignment rules decide the answer to sizeof.

