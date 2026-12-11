> This page was written by the Haina Association (INAA) based on the MIT 6.1810 (Fall 2024) course materials and the papers cited herein, for in-site bilingual teaching; the course and the papers are copyrighted by MIT and their original authors, and are used for non-commercial study within our school only.

## Lecture 6: Calling Conventions and Stack Frames (RISC-V)

The xv6 kernel entry, the system call path, and the scheduler (`kernel/trampoline.S`, `kernel/swtch.S`) are hand-written assembly, and the labs also ask you to read RISC-V assembly directly. To read them you must first answer three questions: where do a function's arguments live, where does its return value go, and who is responsible for preserving which registers across a call. The contract that answers all three is the calling convention. In Fall 2024, Lecture 6 was taught by the TAs on GDB and calling conventions; these notes follow the official "Calling Convention" reading and pair with the "read the assembly, print the call chain" tasks of lab-traps. Afterwards, you should be able to reduce any passage of xv6 assembly, line by line, to its equivalent C.

### A tour of the RISC-V registers

RV64 has 32 general-purpose 64-bit registers, numbered x0–x31. Assembly almost never uses the numbers; it uses ABI mnemonics, each of which carries a built-in role. The table below is one you will consult for the rest of the semester — learn it by heart:

| Register | ABI name | Role | Preserved by |
| --- | --- | --- | --- |
| x0 | zero | hardwired to zero, writes discarded | n/a |
| x1 | ra | return address | callee |
| x2 | sp | stack pointer | callee |
| x3 | gp | global pointer, unused in the kernel | n/a |
| x4 | tp | thread pointer | n/a |
| x5–x7, x28–x31 | t0–t6 | temporaries | caller |
| x8 | s0 / fp | frame pointer, or a saved register | callee |
| x9 | s1 | saved register | callee |
| x10–x17 | a0–a7 | function arguments / a0, a1 also return values | caller |
| x18–x27 | s2–s11 | saved registers | callee |

How to read the names: the a series holds arguments, the t series are temporaries, the s series are saved across calls, ra is the return address, sp the stack pointer. Hardware register x8 has two names, s0 and fp: when a function uses it to track its own stack frame it is called fp, when it is merely a saved register it is called s0; xv6's compiled C code almost always uses it as the frame pointer.

The "preserved by" column is the heart of the convention: registers are split into two classes. For callee-saved registers, a function that wants to use one must first store it in its own frame and restore it before returning; callers may rely on them surviving. Caller-saved registers may be used freely with no obligation; if a caller still cares about such a value, it must protect it itself (push it to the stack, or move it into an s register). This split keeps both sides from unconditionally saving all 32 registers: the caller bears the cost of protecting the t and a series, the callee the cost of the s series (and ra).

### Arguments and return values: a0–a7

Arguments are placed left to right into a0, a1, ..., a7 — up to eight go in registers; anything more (oversized structures, varargs) goes on the stack, where the callee fetches it at agreed offsets. The return value goes in a0; if there is a second (say a 16-byte return), a1 is used. A minimal example (a leaf function, see below):

```asm
# int add3(int a, int b, int c) { return a + b + c; }
# arguments in a0, a1, a2; result in a0
add3:
    add a0, a0, a1
    add a0, a0, a2
    ret
```

There is not one wasted instruction: the arguments are already in place, so it just computes and returns. No registers are saved, because it neither calls anyone nor touches the s series — exactly the savings available to a leaf function (one that calls no other function), discussed below.

When there are more than eight arguments, the ninth and beyond go on the stack: the caller writes them at agreed offsets above its own sp, and the callee reads them with positive offsets like `sp + 16`, `sp + 24` (they are "above" because once the callee subtracts from sp, those arguments sit just above the new sp). Two notes: first, RISC-V has no x86-style hardware action that pushes arguments as part of the call — every push is an explicit instruction the compiler emits; second, arbitrarily large data (arrays, big structures) never travels in registers by convention — the a series carries its address, which is precisely the assembly-level face of C's "arrays decay to pointers" rule. xv6 kernel functions rarely take more than four arguments, and you can see it on the system call path: `sys_write(fd, buf, n)` fits its three arguments into a0–a2 with room to spare.

Floating-point arguments and returns use a separate set of registers, fa0–fa7 (the xv6 kernel uses no floating point, so we barely meet them); this lecture concerns only the integer convention.

### How a call happens: jal, jalr, and ra

RISC-V has no x86-style call that implicitly pushes onto the stack. Calls come in two flavors. jal (jump and link) jumps to the target and simultaneously writes the address of the next instruction into ra — that is the return address; jalr is the indirect version, with the target taken from a register, used for function pointers, virtual methods, and dynamic linking. Return is one pseudo-instruction, ret, equivalent to jalr x0, 0(ra): jump to where ra points, with x0 as the destination meaning "discard the link".

```asm
jal ra, fact      # call fact; ra = address of next instruction
ret               # pseudo-instruction: jalr x0, 0(ra)
```

Key observation: the return address lives in register ra, not on the stack. Therefore any function that itself calls someone must first save ra into its frame, or the next jal will overwrite it. This is why the callee is responsible for ra: the call chain is strung through it, and issuing a new call breaks the thread.

The assembler also offers a few call-related pseudo-instructions that show up in xv6's hand-written assembly: call target expands to auipc + jalr, used for "far calls" (once the target lies outside the ±1 MiB reach of jal); j target is an unconditional jump; xv6's boot code `kernel/entry.S` enters the C world with exactly `call start` after setting up the stack pointer. Pseudo-instructions change nothing about the convention — in the end they are still "write ra, jump".

### Stack frames: prologue and epilogue

The stack grows from high addresses toward low ones: allocating means subtracting from sp, and the convention requires sp to stay 16-byte aligned. A non-leaf function's standard opening (prologue) and closing (epilogue) look like this:

```asm
# int fact(int n): recursive factorial, n in a0, result in a0
fact:
    addi sp, sp, -16    # allocate the frame
    sd   ra, 8(sp)      # save return address
    sd   s0, 0(sp)      # save callee-saved s0
    mv   s0, a0         # s0 = n (survives the recursive call)
    li   a0, 1
    beq  s0, zero, done
    addi a0, s0, -1     # n - 1
    jal  ra, fact       # recursive call clobbers ra and a0
    mul  a0, a0, s0     # result * n
done:
    ld   ra, 8(sp)
    ld   s0, 0(sp)
    addi sp, sp, 16      # free the frame
    ret
```

Read it line by line: first subtract from sp to carve out a 16-byte frame and store ra and the s0 we will use; the argument n moves into s0, because the recursive call will clobber a0 but, by convention, not s0; after each recursive return, the multiplication uses the n held in s0; finally restore in reverse order, give the frame back, and ret. This "subtract sp — save — work — restore — add sp — ret" skeleton fits almost every non-leaf function.

The frame's memory layout can be drawn as:

```text
high address
+----------------------+
|   caller's frame     |
+----------------------+
|   saved ra           |
|   saved fp (s0)      |   <- current frame, fp points here
|   saved s1...sN      |
|   local variables    |
|   spill slots        |
+----------------------+ <- sp
low address (stack grows downward)
```

When a function keeps a frame pointer, s0/fp points at the top of its own frame (where the saved ra and saved fp sit) while sp points at the bottom; with fp pinned, no matter how sp temporarily shifts inside the function, fp + constant offsets stably address slots such as "saved ra" and "locals". Compilers under optimization often drop fp and hang every offset from sp, saving a register — but in hand-written assembly, and anywhere you need a stack backtrace (exactly what lab-traps asks for), keeping fp makes life far easier.

### What a leaf function can skip

A leaf function calls no one, so: ra cannot be overwritten, no need to save it; if it uses no s registers, there is nothing to save at all; it can even skip the frame entirely if the locals fit in registers. The add3 above is the extreme case: zero-cost entry, zero-cost exit. This explains an everyday phenomenon: rewriting one big function as many small ones does not necessarily slow the code down; a leaf call on a modern CPU costs just a few instructions and no memory traffic.

Conversely, a non-leaf function's obligations are fixed: save ra, save any s registers it uses, and return sp to its original value. Everything else (the t and a series) is free rein. To classify a piece of assembly at a glance, look for a `sd ra` instruction — that alone tells you it is a non-leaf.

### Recursion and the edge of the stack

Recursion needs no special machinery: every call builds a fresh frame under the same convention, so n levels of recursion are n frames stacked up. The fact frame is 16 bytes, but real functions commonly use tens or hundreds of bytes per frame. The stack is finite: as you will see in the page-table lecture, an xv6 user stack is a single 4096-byte page, and each process's kernel stack (`kstack`) is one page too; a too-deep recursion does not grow the stack — it writes past it, often straight through an unprotected guard page into a mysterious page fault. Inside a kernel, overflow usually manifests as "corrupted the neighbor's data", which is harder to debug than a crash. The lesson of this lecture: before recursing, estimate bytes-per-frame times maximum depth — a small 16-byte frame like fact's stacks over two hundred deep in a single page, while a frame of a hundred-plus bytes survives only a few dozen levels, an order of magnitude apart.

### A piece of C as the compiler sees it

The best way to nail down the convention is to watch the compiler apply it. This function is entirely harmless:

```c
int sum(int *a, int n) {
  int t = 0;
  for (int i = 0; i < n; i++)
    t += a[i];
  return t;
}
```

With no optimization (`-O0`), the compiler produces textbook code: every local variable has its own home in the frame, every access goes through memory, and the loop variables t, i together with the parameters a, n are all spilled into the frame and reloaded (illustrative below; instruction selection varies by compiler version):

```asm
sum:
    addi sp, sp, -32     # allocate the frame
    sd   ra, 24(sp)      # save return address
    sd   s0, 16(sp)      # save callee-saved s0
    addi s0, sp, 32      # fp = old sp
    sd   a0, -32(s0)     # spill a into the frame
    sw   a1, -36(s0)     # spill n
    sw   zero, -40(s0)   # t = 0
    sw   zero, -44(s0)   # i = 0
loop:
    lw   t1, -44(s0)     # i
    lw   t2, -36(s0)     # n
    bge  t1, t2, done    # i >= n -> leave the loop
    ld   t3, -32(s0)     # a
    slli t4, t1, 2       # 4*i
    add  t3, t3, t4      # &a[i]
    lw   t5, 0(t3)       # a[i]
    lw   t6, -40(s0)     # t
    add  t6, t6, t5      # t += a[i]
    sw   t6, -40(s0)
    lw   t1, -44(s0)
    addi t1, t1, 1       # i++
    sw   t1, -44(s0)
    j    loop
done:
    lw   a0, -40(s0)     # return value goes in a0
    ld   ra, 24(sp)
    ld   s0, 16(sp)
    addi sp, sp, 32
    ret
```

Three points worth checking: first, the parameters a0 and a1 are immediately poured into the frame — by convention they may be clobbered at any time, so the compiler cannot expect them to survive the loop, whereas s0 is a register you can trust. Second, the function saves only ra and s0, because the loop runs entirely on t registers (which nobody mourns). Third, the return value is placed in a0 before the frame is torn down. With optimization (`-O2`) all of this collapses to a handful of instructions, the loop variables live in registers, and the frame often disappears entirely — so build your lab code with `-O0 -g`, where every step can be pointed at in GDB.

The same lens works in reverse: given unfamiliar assembly, first find the prologue (what is saved), then the epilogue (what is restored, and whether the return value lands in a0), then check whether memory accesses hang off s0 or sp — three steps recover the skeleton of the function.

### A trap is not a call

An ordinary call is a convention "agreed by both sides"; a trap is an ambush. When the user program executes ecall, the hardware writes no ra and saves no registers; control jumps straight into the kernel code that stvec points to, and the kernel cannot possibly predict what the 32 registers will contain on arrival. So the "caller-saved" rules are useless for traps: the user program has no idea it "called the kernel", and never gets a chance to save anything first.

xv6's answer is to shoulder the whole burden inside the kernel: uservec in `kernel/trampoline.S` stores all 32 registers, one by one, into the per-process trapframe page, and userret restores them verbatim after the system call completes. Remember the contrast: the calling convention saves "the part the convention allows to be broken", trap handling saves "everything". This distinction is the key to the alarm experiment in lab-traps — a timer interrupt interrupts arbitrary register state at an arbitrary instruction, so the saved state must be complete; do not assume the calling convention's "minimal set" is enough.

### swtch: a "call" that moves only the callee-saved registers

`kernel/swtch.S`, which the scheduler uses to switch from one kernel thread to another, is the convention's most elegant application. What it saves is precisely ra, sp, and s0–s11 — exactly the callee-saved group:

```asm
# kernel/swtch.S (excerpt)
# void swtch(struct context *old, struct context *new);
swtch:
        sd ra, 0(a0)
        sd sp, 8(a0)
        sd s0, 16(a0)
        # ... sd s1 through s10 at 24(a0)..96(a0)
        sd s11, 104(a0)

        ld ra, 0(a1)
        ld sp, 8(a1)
        ld s0, 16(a1)
        # ... ld s1 through s10
        ld s11, 104(a1)

        ret
```

Why dare it skip the a and t series? Because swtch itself is called by an ordinary C function (such as `sched`) under the very same convention: before making the call, the caller has already moved everything that must survive into callee-saved registers or the stack frame, and the t and a series never promised to survive calls in the first place. So a "context switch" has to move only fourteen 64-bit values. The final ret is the delicate part: it jumps not to swtch's caller, but to the ra the new thread saved when it was last switched out — each thread revives exactly where it "called swtch". Lecture 11 returns here for scheduling; for now just confirm that this lecture has already given you every piece of knowledge needed to read it.

### RISC-V instruction quick reference

The table below covers 95% of the instructions you will meet in xv6 assembly. Mind the "pseudo-instruction" entries: the assembler expands them into real instructions (mv becomes addi rd, rs, 0), and that real form is what the disassembler shows.

| Instruction | Effect | Example |
| --- | --- | --- |
| `ld` / `sd` | 64-bit load / store | `ld a0, 8(sp)` |
| `lw` / `sw` | 32-bit load / store | `sw a0, 0(sp)` |
| `mv` | register copy (pseudo-instruction) | `mv s0, a0` |
| `li` | load immediate (pseudo-instruction, may expand) | `li a0, 1` |
| `la` | load symbol address (pseudo-instruction) | `la sp, stack0` |
| `jal` | call, writing ra | `jal ra, fact` |
| `jalr` | indirect call, writing ra | `jalr ra, 0(a1)` |
| `ret` | return (= `jalr x0, 0(ra)`) | `ret` |
| `beq` / `bne` / `blt` | conditional branches | `beq s0, zero, done` |
| `addi` / `add` | addition | `addi sp, sp, -16` |

### Structures and large return values

When a C structure is passed by value, the compiler splits it per the RISC-V psABI rules: a sufficiently small structure (say, up to two pointer-widths) goes directly into the a registers; a larger one is placed on the stack, and the callee reads it at fixed offsets in the argument area. Returns are symmetric: a value that does not fit in a0 (plus a1 at most) is handled by having the caller allocate a buffer and pass its address as a hidden first argument (x86-64 does the same); the callee writes the result there, and a0 ends up holding the buffer address. So "a function returning a 200-byte structure" is, at the assembly level, really "the caller digs a hole in its stack and asks the callee to fill it". The xv6 kernel almost never passes large structures by value (it passes pointers everywhere); you will meet these edge cases in user programs and lab code.

### Comparison with x86-64

Most workstations run x86-64, and you have probably already read its disassembly; learning RISC-V against it is half the work. The two share a philosophy: registers split into caller/callee-saved piles, arguments in registers with overflow on the stack, stack growing downward. The differences are mostly names and counts:

| Item | x86-64 (System V) | RISC-V (RV64) |
| --- | --- | --- |
| Argument registers | rdi, rsi, rdx, rcx, r8, r9 (7th onward on stack) | a0–a7 (9th onward on stack) |
| Return value | rax (second in rdx) | a0 (second in a1) |
| Callee-saved | rbx, rbp, r12–r15 | s0–s11 |
| Caller-saved | other general registers | t0–t6, a0–a7 |
| Return address | call pushes it automatically | jal writes it into ra; saving it is the callee's job |
| Frame pointer | rbp | s0/fp |
| Stack alignment | sp must be 16-byte aligned | sp must be 16-byte aligned |

The easiest trap is the return address: x86-64's call pushes it on the stack and ret pops it; RISC-V keeps it in ra, and whether and when it goes on the stack is entirely the callee's decision. When a backtrace "doesn't add up", the first thing to check is how the callee saved ra.

### Watching the call chain with GDB

Every abstraction deserves hands-on verification: start the kernel with `make qemu-gdb`, and in another terminal run `riscv64-unknown-elf-gdb kernel` (or the wrapper make provides). The most useful commands for the calling convention are `bt` (backtrace: print the chain of frames following ra/fp), `info reg`, and `frame N`.

```bash
(gdb) break syscall
(gdb) continue
(gdb) bt
#0  syscall () at kernel/syscall.c:100
#1  0x0000003fffff9f0e in usertrap () at kernel/trap.c:67
(gdb) info reg a0 a1 sp
(gdb) frame 1
(gdb) x/8gx $sp
```

Try to answer: what is a7 when you enter `syscall`? (Hint: the system call number.) And a0, a1? Switch to the caller's frame and see how much sp changed — that is the previous frame's size. Match these numbers against the C function signatures you see, and the calling convention will have truly landed.

### Where the convention comes from, and why it must be kept

The calling convention is one part of the ABI (application binary interface). It is not enforced by hardware; it is a protocol written down by the community: the RISC-V integer register convention comes from the RISC-V psABI document, and compilers, assemblers, linkers, debuggers — and every .S file you write by hand — all assume the other side keeps it. That is exactly why it must be kept: the kernel is a hybrid of C and hand-written assembly — trampoline.S interfaces on one side with compiler-generated usertrap and on the other with the hardware — and if either side misplaces an argument or skips a preservation duty, the seam quietly splits, usually without an error message, leaving only a maddening "occasionally off by one" symptom.

Debuggers make the value of the contract tangible: GDB's bt can walk the stack and print function names precisely because it follows the agreed frame layout to find ra and fp; a disassembler can annotate "a0 is assigned the return value here" by reading the same rules. The convention is the dictionary connecting "the bytes the machine sees" to "the functions the programmer sees" — and this whole lecture is the thirty most-consulted lines of that dictionary.

A spoiler for later: one passage of xv6 deliberately stands outside the convention — uservec in trampoline.S. The kernel stack does not exist yet when it runs, sp points nowhere legal, so "store the 32 registers into the trapframe" cannot rely on any register; it is done with hard-coded tricks such as "a0 already points at the trapframe" and one swap through sscratch. Reading that assembly you will keep thinking of this lecture: the convention explains the larger half of it, and the remaining half is exactly the boundary of the convention — before the world of convention begins, someone must build the stage bare-handed.

### Connection to lab-traps

The first part of lab-traps has you hand-assemble a small user program and read its machine code; the second part asks you to implement backtrace in the kernel — printing the return address of each frame on the current call chain, using exactly the fp and frame layout from this lecture. The third experiment (alarm) asks which registers form the machine state that a trap path must restore untouched. When the time comes, every task is a direct corollary of the register table and the frame diagram above.

### A three-step recipe for reading assembly

At this point we can summarize a general recipe for reading any piece of xv6 assembly. Step one, identify the entrance and exit: where is the function label, where is ret; if instructions like csrr that touch control-status registers appear in the middle, this is not an ordinary function but a trap or boot path. Step two, count which registers it saves: saving nothing means a leaf; saving ra plus a few s registers means an ordinary non-leaf; saving all 32 means trap handling; saving only ra, sp, and the s series means a "context mover" like swtch. Step three, classify memory accesses by whether offsets are fp-relative or sp-relative, and reconstruct the local-variable layout. After those three steps, whatever remains in a .S file is just a matter of looking instructions up in the table.

A note on provenance: the assembly snippets in this lecture are written in standard RISC-V assembly syntax (no RISC-V toolchain was installed on the machine that produced them, so they were not assembled and verified), while the swtch.S and entry.S quotes are faithful to the xv6 source; when you disassemble your own compiled kernel with `objdump -d` in the labs, the instruction shapes you see will match the examples here, and you can verify them line by line.

### Self-check list

- What are a0–a7, t0–t6, and s0–s11? Which values must survive a call, and who preserves them?
- Why must a non-leaf function save ra, and why may a leaf function skip it?
- Draw the frame layout of fact(2) with its two recursive invocations, marking saved ra and saved s0 in each frame.
- What real instruction is ret, and what role does x0 play in it?
- For a function with five integer arguments returning a 16-byte structure, where do the arguments and the return value live?
- Why must system-call trap handling save all 32 registers while an ordinary call saves only some?
- Why can swtch get away with saving only ra, sp, and s0–s11? Where does the new thread "return" to from ret?
- Where do x86-64 and RISC-V differ on the return address, and how does that affect implementing backtrace?
