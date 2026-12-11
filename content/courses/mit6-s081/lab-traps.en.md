> This page was written by the HINA Association based on the official MIT 6.1810 Fall 2024 lab handouts (pdos.csail.mit.edu/6.828/2024/labs/) for bilingual on-campus teaching; the lab content is copyrighted by the MIT course staff and is for on-campus, non-commercial learning use only.

## Lab 4: Traps — RISC-V Assembly, backtrace, and a Periodic Alarm

This lab keeps taking apart the corridor between user space and the kernel. Three parts in sequence: first read the disassembly of an xv6 user program to digest the RISC-V calling convention (answers go into answers-traps.txt); then add a backtrace() to the kernel that walks the stack via the frame pointer, so a panic tells you at a glance "who brought the kernel down"; finally implement a periodic alarm, sigalarm—every n ticks the kernel forces the user process to run a handler, and afterwards the process resumes exactly where it was interrupted. This is the embryo of user-level interrupt/fault handlers. This lab is not auto-graded on this site; you need to run the real xv6 kernel under QEMU locally.

### Lab Goal and Background

System calls, interrupts, and exceptions all travel the same trap path on RISC-V: the hardware switches stack and page table, trampoline.S saves the user registers into the trapframe, and usertrap() inspects the cause and dispatches. You already saw this once from the system-call side in the last lab; this lab goes deeper from three angles. First, reading assembly: kernel debugging is inseparable from reading disassembly, and compilers inline and reorder, so you must know the calling convention first—arguments travel in a0–a7, the return address lives in ra, and s0–s11 are callee-saved. Second, kernel-stack backtracing: GCC maintains a stack frame per function; s0 points to the current frame, the return address sits at a fixed offset of s0-8 and the caller's frame pointer at s0-16, so following that chain walks from the crash site back to the source—this lab has you build that tool into the kernel. Third, the alarm: sigalarm(interval, handler) makes the kernel run the user's handler once every interval ticks of CPU time, and after the handler calls sigreturn the process continues where it was interrupted, with the register state exactly preserved. It is a minimal implementation of "letting user space install its own signal-handling logic".

### Prerequisites

Read the material before touching code; site lecture notes map to the official textbook as follows:

- Chapter 4, "Traps and System Calls" (site book-04): the full trap path, usertrap/usertrapret, and the register-saving conventions.
- Site Lecture 5, "System Call Entry and Return", and Lecture 6, "Calling Conventions and Stack Frames": the latter covers exactly the RISC-V assembly knowledge needed for Subtask 1.
- Source: kernel/trampoline.S (the assembly that switches between user and kernel space), kernel/trap.c (usertrap, usertrapret, devintr—note what which_dev means), kernel/riscv.h (register and PTE macros), kernel/proc.h (struct trapframe, struct proc), user/call.c and its compiled output user/call.asm, user/alarmtest.c (shipped with this branch).
- Keep the RISC-V instruction manual as a dictionary and look up unfamiliar instructions as you meet them.

### Preparation

The official course packs all nine labs as nine branches of one repository; this lab uses the traps branch:

```bash
git fetch
git checkout traps
make clean
make qemu
```

The branch ships user/call.c (make fs.img also produces the readable user/call.asm), user/bttest.c, and user/alarmtest.c. Note that the course explicitly asks you to add alarmtest to UPROGS in the Makefile, or it will not compile later. Toolchain installation is covered in the environment section of the site's study guide. Inside xv6, run make grade first: the alarmtest item must fail, and the backtrace item waits for your backtrace() in kernel/printf.c—that list is your to-do list.

### Task Breakdown

#### Subtask 1: RISC-V assembly warm-up (answers-traps.txt)

First understand where the artifacts come from: when make fs.img compiles user/call.c, the compiler also emits a readable disassembly, user/call.asm. Read the three functions g, f, and main line by line (all short), then answer the following into answers-traps.txt:

- Which registers hold function arguments? In main's call to printf, which register holds the argument 13?
- In the assembly code for main, where is the call to f? Where is the call to g? (Hint: the compiler may inline functions.)
- At what address is the function printf located?
- In main, after the jalr to printf, what value is in the register ra?
- Run the two lines below: what is the output? The RISC-V is little-endian: if it were big-endian instead, what would you set i to in order to yield the same output? Would 57616 need to change? Why?

```c
unsigned int i = 0x00646c72;
printf("H%x Wo%s", 57616, (char *) &i);
```

- For `printf("x=%d y=%d", 3);`, what is going to be printed after 'y='? (Hint: the answer is not a specific value.) Why?

Acceptance: answers-traps.txt has a written answer for every question; the course reviews them by hand and the answers item in make grade no longer reports a missing file. Verify each answer against call.asm line by line instead of writing from memory.

#### Subtask 2: backtrace (kernel stack unwinding)

When the kernel panics and leaves you a single line, what you want most is the call stack. GCC generates a stack frame for each function: the frame stores the return address and a frame pointer to the caller's frame, and register s0 always holds the current frame pointer (it actually points 8 past the saved return address). Implement a backtrace() in kernel/printf.c: starting from s0, print the saved return address frame by frame. The course provides the standard way to read s0—add this function to the `#ifndef __ASSEMBLER__` section of kernel/riscv.h and call it from backtrace() to fetch the current frame pointer:

```c
static inline uint64
r_fp()
{
  uint64 x;
  asm volatile("mv %0, s0" : "=r" (x) );
  return x;
}
```

The frame-layout mantra: the return address sits at frame-pointer minus 8, and the previous frame pointer at frame-pointer minus 16; climb the minus-16 chain, printing the minus-8 return address per frame. Work out the stopping condition yourself: each xv6 kernel stack is exactly one page-aligned page, so all the frames of a call chain live on that one page—PGROUNDDOWN(fp) from kernel/riscv.h tells you when you have climbed off the page, and that is where you stop. Then add the prototype for backtrace() to kernel/defs.h, call it once at the start of sys_sleep, and run bttest inside xv6 (it simply calls sys_sleep); the output looks like:

```text
backtrace:
0x0000000080002cda
0x0000000080002bb6
0x0000000080002898
```

Your numbers will likely differ; the shape is what matters. Then quit QEMU and translate the addresses back to source lines on the host:

```text
$ addr2line -e kernel/kernel
0x0000000080002de2
0x0000000080002f4a
0x0000000080002bfc
kernel/sysproc.c:74
kernel/syscall.c:224
kernel/trap.c:85
```

Finally, following the course's advice, wire backtrace() into panic (kernel/printf.c) as well: kernel crashes then print their call stack automatically, which you will lean on in every later lab.

Acceptance: bttest prints an address chain like the sample; addr2line maps the addresses to lines in sysproc.c/syscall.c/trap.c; panics show a backtrace.

#### Subtask 3: the periodic alarm (alarm, test0–test3)

Requirement: add the system call sigalarm(interval, handler). After a process calls sigalarm(n, fn), the kernel forces it to execute fn once for every n ticks of CPU time it consumes; when fn returns, the process continues where it was interrupted. sigalarm(0, 0) cancels the alarm. A tick is xv6's unit of time, driven by hardware timer interrupts. The course has made a design decision for you: the user-space handler must finish by calling the sigreturn system call (see periodic in alarmtest.c), and the kernel cooperates through usertrap and sys_sigreturn to restore the state. The user-space declarations of the two system calls are:

```c
int sigalarm(int ticks, void (*handler)());
int sigreturn(void);
```

Pass test0 first—getting into the handler is half the battle. The places to touch:

- Makefile: add $U/_alarmtest to UPROGS.
- user/user.h: the two prototypes above; user/usys.pl gets entry("sigalarm"); and entry("sigreturn");; kernel/syscall.h takes two fresh numbers following the existing ones; the syscalls[] table and prototypes in kernel/syscall.c follow.
- kernel/proc.h: new fields in struct proc—alarm interval, handler address, ticks elapsed; initialize them in allocproc() in kernel/proc.c.
- kernel/trap.c's usertrap(): timer interrupts arrive here; only which_dev == 2 means a timer tick, so update the tick count only then; when the count fills and a handler is set, overwrite the process's p->trapframe->epc with the handler address so the trap "returns" into the handler. Note the handler address may be 0—do not use it as the "no alarm" sentinel; test the interval instead.
- For now sys_sigreturn() may just return 0; test0 tolerates a crash after printing "alarm!".

After test0 passes you will most likely crash in test1 or see "test1 failed": when you jumped into the handler, the interrupted code's register state lived entirely in the trapframe—and you overwrote it, so the state is gone. To pass test1/test2/test3, the process must resume at the interrupted instruction with the interrupted registers after the handler returns, and the alarm must be re-armed after each firing. The key points:

- At the moment usertrap() decides to jump to the handler, save the entire struct trapframe into the process's own storage (a block or a pointer in struct proc), and restore it wholesale in sys_sigreturn()—the whole frame, not a few registers.
- Remember a0 when restoring: sigreturn is itself a system call, and its return value conventionally lands in trapframe->a0; after restoring, a0 must hold what the interrupted code had.
- Prevent re-entrancy: never fire again while the handler has not returned (test2 checks exactly this)—add an "in handler" flag.
- Reset the tick counter after each firing so the period is stable (test3 keeps probing restoration and timing).
- The course grades against the original alarmtest.c from the repository; you may modify it to help debugging, but the original version must pass in the end.

When everything passes, the output looks like this (usertests -q must also be green):

```text
$ alarmtest
test0 start
........alarm!
test0 passed
test1 start
...alarm!
..alarm!
...alarm!
..alarm!
...alarm!
..alarm!
...alarm!
..alarm!
...alarm!
...alarm!
..alarm!
test1 passed
test2 start
................alarm!
test2 passed
test3 start
test3 passed
$ usertests -q
...
ALL TESTS PASSED
```

Acceptance: all four alarmtest tests print passed; usertests -q passes; the alarmtest item in make grade passes. The code is small (the course says "only a few lines"), but getting save/restore right is the real work.

### Grading and Submission

The grading script grade-lab-traps checks the following in order (point details are up to Gradescope; for MIT students the final grade is the online one):

| Test | What it checks |
| --- | --- |
| answers-traps.txt | the six assembly questions, reviewed by humans |
| bttest | backtrace prints an address chain that maps back to source lines |
| alarmtest test0 | the user-space handler is entered |
| alarmtest test1/test2/test3 | state fully restored, no re-entrancy, alarm re-armed |
| usertests -q | your changes break nothing else in the kernel |
| time.txt | one integer: hours spent |

The submission flow matches the official one: commit your changes (git add the specific files, never add -A), write time.txt and answers-traps.txt, then:

```bash
make grade      # full local self-check until every test is OK
git commit -am "my solution for lab traps"
make zipball    # produces lab.zip (MIT students upload to Gradescope)
```

Association members do not submit to Gradescope; just keep the full make grade output. Commit a checkpoint each time another test passes.

### Common Pitfalls and Debugging Tips

- Counting ticks without checking which_dev==2: system calls and device interrupts all get counted, the interval drifts, and test1 fails. In usertrap, only which_dev equal to 2 is a timer tick.
- Using "handler address is 0" to mean "no alarm": in the alarmtest disassembly periodic happens to sit at address 0, flipping your logic; test the interval instead.
- Not resetting the tick counter after firing: the alarm sounds once and goes silent; the official requirement is periodic.
- Saving state only at sys_sigreturn time: too late—the handler has already trashed the registers; the trapframe must be saved wholesale at the instant usertrap decides to jump.
- Saving only scattered registers: a few registers never match after restore, and intermittent test1 failures are the hardest to chase—copying the whole trapframe is the robust way.
- Forgetting to restore a0 in sigreturn: sigreturn is a system call whose normal return writes a0, clobbering the saved a0 and handing the interrupted code a wrong value.
- Skipping the test2 re-entrancy guard: firing again before the handler returns rewrites the stack repeatedly; symptoms are crashes or "test2 failed".
- alarmtest missing from UPROGS: the shell says command not found—you should have noticed at compile time.
- New struct proc fields not initialized in allocproc(): after fork/exec they hold leftover values and the alarm misfires.
- Debug tip: run make CPUS=1 qemu-gdb: timing is far simpler on one core; single-step in gdb with alarmtest.asm open and watch the instant epc gets overwritten.
- backtrace prints zeros forever: you almost certainly lack a stopping condition and fp walks off the stack page; stop when PGROUNDDOWN changes.
- addr2line maps imprecisely: inlining merges several lines onto one address, which is normal; make sure you passed kernel/kernel (the kernel ELF), not fs.img.
- Answering the assembly questions from memory: verify each answer against call.asm; question 6's "not a specific value" is exactly the point—when an argument is missing, a2 holds a leftover value, and the answer that scores is "some garbage value plus where it came from".
- After editing usys.pl, not re-running make: the stub assembly is never generated and linking fails with undefined reference.
