> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 10 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 10: The C Standard Library and Its Implementation (II)

### 10.1 Building a Debuggable libc

The previous lecture picked musl as our reading material; this one actually builds it. The principle goes back to freestanding: in an environment with nothing but "my code", whoever controls _start controls everything; with FFI and inline assembly you can execute any instruction sequence (system calls included), so nothing is impossible to implement. Build your own musl-gcc with -Og -ggdb, and the library and your code both carry debug information. A real lesson here: last time the task was handed to AI "to get it done in one go", and it hallucinated a success; this time the configuration was edited directly and checked item by item before it truly worked — AI output always needs verification.

A binary carries more than instructions and data: it also carries debug information, which maps low-level program state (PC, registers, memory) back to high-level program state (stack frames, variables, source lines). The most primitive form is the .symtab symbol table, good enough for a rough addr2line (gcc also supports the older, more readable .stab tables with -gstabs); today's de facto standard is DWARF — it even contains a small bytecode instruction set able to describe "within this PC range, where the value of this variable lives and how to compute it", recovering partial information even from optimized code. It underpins C++ exception stack unwinding, flame graphs and profilers, crash dump debugging, and AddressSanitizer reports; the source maps of the JavaScript world (the .map files all over node_modules) are the same idea — debug information reconstructs the "meaning" of a program, which is how a leaked bundle restores its source code — the lecture cites a lively example: an AI coding tool shipped its obfuscated program together with its .map, and the community restored readable source almost at the speed of light, the release pipeline having never checked for internal information leaks. Debug information is a double-edged sword.

### 10.2 Debugging Library Functions: gdb, strace, ltrace

What gdb does is exactly what Lecture 1 said: stop the state machine, take a look, execute one more step — only now the state you inspect lives inside libc. Three tools, one per layer — used together they are at their most powerful:

- gdb: breakpoints, single-stepping, watchpoints; inspect FILE structures, registers and stack frames; info proc mappings shows the address map;
- strace: prints the sequence of system calls and their returns — a wiretap on the conversation between the program and the kernel;
- ltrace: traces calls at the library-function level, filling the gap between gdb and strace.

```bash
# step into the library and watch it work
gdb ./a.out
(gdb) break vfprintf
(gdb) run
(gdb) print *stdout
```

When debugging printf, the vfprintf breakpoint reveals the "inside" of struct FILE — including the buffer pointer of the stdout variable — and you can follow it all the way down to the write syscall, which lines up exactly with what strace shows. Variadic functions on modern ABIs such as x86-64, aarch64 and riscv pass arguments in registers, and va_list is a small structure; the old cdecl hack of "walk &n as an array" no longer works on these machines.

The behavior of setjmp/longjmp can also be seen through a fun trick: before setjmp, write recognizable values into all registers; write them again before longjmp; after the jump back, whichever registers were restored are the callee-saved ones — you can even reverse-engineer part of the calling convention this way. Now consider gettimeofday: does it make a system call at all? Debugging shows it never enters the kernel — reading the time is done by the vDSO: the kernel maps a small piece of code into every process, and AT_SYSINFO_EHDR in the auxiliary vector is its entry; LD_SHOW_AUXV=1 shows this entry with your own eyes. There is no magic in the computer world.

Debugging crt1.o is another experiment worth doing by hand: write a minimal program that does nothing, link it statically with musl, and strace shows almost no syscalls; single-step from the first instruction and watch the startup code pick argc, argv, envp and auxv off the stack one by one — you have reverse-engineered the Initial Process Stack the kernel laid out, exactly matching the System V ABI convention from the previous lecture.

### 10.3 Dynamic Memory Allocation: Observing malloc

The malloc/free API is perfectly intuitive: ptr = malloc(n); free(ptr). Nobody writing a linked list or a queue asks "where does the memory come from"; the question only becomes real when there is no malloc at all — in a kernel or on bare metal (exactly the situation of the freestanding allocator in M5). The operating system does not support "allocating a small piece of memory"; the kernel hands out memory in whole pages. An application can "ask for a bit more" each time and then build a data structure of its own on top. libc's approach is to buy memory wholesale from the OS with mmap (anonymous mappings — as much as you want, even beyond physical memory for a while) and sbrk, then resell it in small pieces to applications.

```c
#include <stdio.h>
#include <stdlib.h>

int main() {
    void *big = malloc(1 << 20);   /* large: served by a fresh mmap */
    void *small = malloc(32);      /* small: carved from the existing heap */
    printf("%p %p\n", big, small);
    free(big);                     /* munmap pair, if it was mmap-backed */
    free(small);                   /* stays in the heap for reuse */
    return 0;
}
```

Run the program above under strace to verify it: allocating the big block produces a matching pair of mmap/munmap, while the small allocation causes almost no syscalls — the space comes from the previously purchased "heap". An allocator is therefore essentially a user-space data structure, and its API carries an implicit contract: on every possible path there must be a matching free, after which the pointer is never used again. Humanity has taken countless detours trying to keep this contract — managed runtimes, RAII, ownership — yet the CVEs never end: use after free, concurrent use after free, memory leaks... Tony Hoare called the null reference he invented in 1965 his "billion-dollar mistake" — what malloc(0) should return, and the convention of returning NULL on failure, are both extensions of this scar.

To build an efficient malloc/free, first observe real programs: after a large object is allocated, it should be read and written far more than its own size, otherwise it is a performance bug; the smaller the objects, the more frequently they are created and allocated — the scalability of small-object allocation and recycling is the main bottleneck, and linked lists or interval trees are poor choices. The shared wisdom of modern allocators is fast/slow paths (the fast path covers most cases, failures fall back to the slow path) plus size-class-based segregated free lists (one slab per size class, allocated thread-locally, recycled in nearly O(1)) — the latter idea was proposed more than half a century ago. Knuth's reminder deserves copying here: "Premature optimization is the root of all evil" — optimizing away from the workload is just cheating. There is one more gap between theory and practice: real systems usually do not consider adversarial worst-case inputs — real applications are "normal", so the allocator may optimize for common cases; but this also opens the door to denial-of-service attacks. The lecture quotes a researcher's warning, to the effect that understanding real program behavior remains the essential first step toward a theory of memory management; skip it and you get ad hoc engineering.

### 10.4 The Reality of Undefined Behavior in C

The C standard deliberately leaves a large set of behaviors unspecified; they are all undefined behavior (UB). The compiler is allowed to assume UB never happens and to optimize on that basis; under UB any outcome is "correct" — including "it runs on my machine". Common UB includes:

- out-of-bounds array reads and writes;
- dereferencing dangling pointers (using after free) or null pointers;
- signed integer overflow (unsigned wraparound is well-defined);
- accessing the same data from multiple threads without synchronization (data races);
- reading uninitialized automatic variables;
- violating the strict aliasing rule.

The realistic attitude is to assume UB lurks in your code and to force it out with tools: -fsanitize=address and -fsanitize=undefined catch it at run time, and valgrind checks for memory errors; assert heavily to state your invariants (disabled in release builds with NDEBUG); turn on every compiler warning. AI-generated code must pass the same checkpoints — "it runs" has never been evidence of correctness.

Why doesn't the standard simply pin all these behaviors down? Because "check every access" would make every program pay a performance price for buggy code; declaring the "should never happen" forms UB hands the checking duty back to tools — sanitizers, debuggers, model checkers — so correctly written programs run at full speed. The price is that there is no clear line between UB and "happens to run", which is exactly why those tools are standard equipment for modern C programmers, not optional.

### 10.5 Takeaways

- libc hides almost every instruction-set and ABI detail; many of its "corners" must be implemented with machine-level hacking, not just as syscall wrappers;
- debug information plus a debugger equals the power to reconstruct the "meaning" of a program: backtraces, flame graphs, crash dumps and ASan reports are all built on it;
- malloc is a user-space data structure: buy wholesale from the kernel (mmap/sbrk), resell to applications; fast/slow paths and size classes are the shared choice of modern allocators;
- the right posture toward UB is to assume it exists and to force it out with tools and assertions.

### 10.6 Reading

- Debug a musl libc function that interests you with the help of AI (the standing homework of this lecture);
- man 3 malloc, man 3 setjmp, man 1 strace, man 1 ltrace;
- Daniel Kahneman, Thinking, Fast and Slow — the inspiration behind fast/slow paths (optional);
- toolchain docs: gcc's -g options and a brief introduction to the DWARF standard.
