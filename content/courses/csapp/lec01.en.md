> These lecture notes were compiled by the HINA Association from the official CMU 15-213/18-213 Fall 2015 slides and from Computer Systems: A Programmer's Perspective (3rd edition) for bilingual instruction on this site; concepts and examples remain the copyright of the original course staff and textbook authors, and are provided for on-campus, non-commercial study only.

## Lecture 1: Course Overview

This lecture is the map for the whole course: what the course is about, why you should take it, how the main line is laid out, which labs accompany it, and how to study it. By the end, you should be able to state the question each stop on the course line answers, use Amdahl's Law to reason quantitatively about how much speedup is even possible, and have a first overall picture of the journey of the hello program from source code to execution.

### 1.1 Course Theme: Abstraction Is Good, But Don't Forget Reality

Most CS courses emphasize abstraction: abstract data types (ADTs), asymptotic analysis, and so on. Abstraction is a powerful tool, but it has limits—especially in the presence of bugs: once a program misbehaves, high-level language models break down, and you must dig into the underlying implementation to explain and fix what is happening. A concrete example: a program segfaults on its 30,000th iteration once in a while, and the abstraction of an "array" does not help—you need to know how stack frames are laid out, what an out-of-bounds write hits, and whether the optimizer reordered an access. This course is about pulling these "things beneath the abstraction" out one by one. The theme of this course is exactly that: "Abstraction is good, but don't forget reality."

The course promises two payoffs. First, you become a more effective programmer—able to find and eliminate bugs efficiently, and able to understand and tune program performance. Second, it lays the foundation for later systems courses: compilers, operating systems, networks, and computer architecture.

### 1.2 Course Goal: Become a Better Programmer

"Becoming a better programmer" breaks down into four concrete goals, each backed by one part of the course:

- **Correct**: understand how integers and floating-point numbers are really represented and operated on, so you avoid hidden bugs from overflow, wraparound, and unsigned comparisons; understand memory layout to avoid out-of-bounds references. Lectures 2 through 4 and the textbook's Chapter 2 problems mostly test this goal.
- **Efficient**: understand how code executes on the machine (instructions, caches, branches), learn to measure performance, locate bottlenecks, and optimize for the machine's characteristics. Lectures 9 through 12 revolve around it.
- **Portable**: know the platform differences in word size, byte ordering, and data-type sizes, and write code that does not depend on machine-specific behavior. Next lecture's byte-order discussion and type-size table give living examples.
- **Maintainable**: master the mechanisms of linking, processes, and virtual memory, so that when something breaks you can debug along the mechanism instead of guessing. The linking and virtual-memory lectures directly support this goal.

Behind all four goals runs one theme: make every line of your code **explainable, predictable, and optimizable** for you.

### 1.3 Five Great Realities

The opening lecture presents five "realities" that recur throughout the course, each expanded in Lectures 2 through 26.

Reality #1: Ints are not integers, and floats are not reals. The int result of `50000 * 50000` is not 2500000000 but -1794967296; floating-point addition is not associative—for floats, $(3.14+10^{10})-10^{10}$ evaluates to $0$, while $3.14+(10^{10}-10^{10})$ evaluates to $3.14$. One cause underlies both facts: machine representations are finite, while the mathematical number systems are not. Take "a square is never negative": always true for floats, not always for ints—on this machine $50000 \times 50000$ gives $-1794967296$. Results follow the representation, not the theorem.

Reality #2: You've got to know assembly. You will almost certainly never write assembly by hand—compilers are more patient and make fewer mistakes than you—but you must be able to read it: when debugging, the high-level model has collapsed and only the assembly explains what the program is really doing; performance tuning requires knowing what the compiler did and did not do; writing system software and analyzing malware are impossible without it.

Reality #3: Memory matters. Memory is not unbounded; it must be allocated and managed. Memory-referencing bugs are especially insidious—their effects can be distant in both time and space from the faulty write, so overwriting one array element may surface much later, somewhere else. Memory performance is not uniform either: caches and virtual memory dominate performance. The slides carry a chilling example: in a struct_t where int a[2] sits next to double d, writing a[i] with i out of bounds silently corrupts s.d—fun(0) and fun(1) return 3.14, fun(2) returns 3.1399998664856, fun(3) returns 2.00000061035156, and fun(6) segfaults. Same code, slightly different index, and the victim is an unrelated variable.

Reality #4: There is more to performance than asymptotic complexity—constant factors matter too. Copying the elements of a 2048×2048 int array row-by-row (`copyij`) takes 4.3 ms measured on a 2.0 GHz Core i7, while column-by-column (`copyji`) takes 81.8 ms—nearly a 20× gap, with the two versions differing only in their memory access pattern. Optimization must happen at multiple levels: algorithm, data structure, procedure, and loop.

Reality #5: Computers do more than execute programs. They must get data in and out: I/O reliability, thousands of machines on a network running concurrently over unreliable media, cross-platform compatibility. The networking and concurrency units in the second half of the course address exactly these issues. Line them up: connections between client and server may drop or reorder packets; hundreds of requests arrive at once; the peer might be 32-bit while you are 64-bit. The moment a program stops being a single-machine toy and becomes a distributed system, everything from this course walks on stage.

### 1.4 The Course Line: From Bits to Concurrency

The course advances through "represent → execute → store → manage → communicate and parallelize", matching the site's units:

| Unit | Core question | Keywords |
| --- | --- | --- |
| Overview & data representation | How do 0s and 1s become numbers? | bits, two's complement, floating point, bit-level ops |
| Machine-level programming | What does the compiler turn C into? | x86-64 assembly, procedures, data structures |
| Optimization & memory hierarchy | Why is the program slow? | locality, cache simulation, blocking |
| Linking | How do object files merge into one program? | symbol resolution, relocation, ELF |
| Exceptional control flow | How do hardware and kernel interrupt programs? | exceptions, processes, signals, nonlocal jumps |
| System-level I/O | How do programs read files and devices? | file descriptors, Unix I/O |
| Virtual memory | Why does every process seem to own all of memory? | page tables, address translation, page faults |
| Dynamic memory allocation | How are malloc/free implemented? | free lists, segregated fitting |
| Network programming | How do processes communicate? | sockets, HTTP, web servers |
| Concurrency | How do we do many things at once? | threads, locks, condition variables |

This table is not ten isolated islands: two's complement determines machine-instruction behavior; the cache dictates what optimization order makes sense; processes set the stage for signals and the Shell Lab; virtual memory underpins malloc; and networking pulls everything into the concurrent world. Each lecture solves a new problem while preparing tools for later units. Walk one real line through it: two's complement and floats (Lectures 2–4) determine what machine instructions can compute; machine-level programming (Lectures 5–9) reveals what the compiler actually generates; optimization (Lectures 10–12) needs the former to read instructions and the latter to read memory patterns; linking (Lecture 13) explains how files share symbols; processes and signals (Lectures 14–15) ground the Shell Lab; virtual memory (Lectures 17–18) makes malloc (Lectures 19–20) meaningful; networking (Lectures 21–22) connects processes; concurrency (Lectures 23–26) ties everything into the final Proxy Lab.

### 1.5 The Limit of Speedup: Amdahl's Law

When you speed up a system, usually only part of it can be accelerated. Let $a$ be the fraction of the original total time spent in the accelerated part ($0$ to $1$), sped up by a factor of $k$ ($k \ge 1$, meaning that part now takes $1/k$ of its old time), while the remaining fraction $1-a$ stays unchanged. The overall speedup $S$—old time over new time—is:

$$S = \frac{1}{(1-a) + a/k}$$

The denominator is the new total time in units of the old: the unaccelerated part still costs $1-a$, the accelerated part now costs $a/k$. The expression is always at least 1 and never reaches $1/(1-a)$—that is the hard ceiling on speedup. Two extremes first: when $k = 1$ nothing changes and $S = 1$; as $k \to \infty$ only the serial $1 - a$ remains, so $S \to 1/(1-a)$. Even a 5% serial fraction caps the speedup at 20×—no fleet of tens of thousands of cores climbs over that wall.

Two examples give a feel for the magnitudes. First: if 60% of a program can be sped up 3×, then $S = 1/(0.4 + 0.2) \approx 1.67$—three-fold effort yields only a 1.67-fold overall gain. Second: even if 90% of a program could be accelerated **infinitely** ($k \to \infty$), $S$ tops out at 10. Working backwards: with 90% accelerated, for a 5× overall speedup you need $0.1 + 0.9/k = 0.2$, so $k = 9$—the accelerated part itself must become 9× faster. One more reverse solve: to quadruple overall speed with $a = 0.8$, what $k$ is needed? The equation $0.2 + 0.8/k = 0.25$ gives $k = 16$—the accelerated part must get 16 times faster. This style of "from target back to cost" estimation plays out in every architecture review and project plan.

The lesson: look at the serial fraction first. Even if you make 99% of the code blazingly fast, the remaining 1% caps your speedup. This law is the quantitative backdrop for the Cache Lab and the optimization lectures: why cache-aware optimization pays so well (memory dominates time), and why some out-of-hotspot optimizations are not worth doing.

### 1.6 The Life of the hello Program

Every program walks the same road. Take the simplest case, hello:

```c
#include <stdio.h>

int main(void)
{
    printf("hello, world\n");
    return 0;
}
```

From source to executable, four translation stages are involved. The preprocessor (program cpp) replaces each `#include` directive with the full contents of the named header, yielding the modified source hello.i. The compiler (program cc1) translates hello.i into the assembly file hello.s, containing the assembly instructions for main (from Lecture 5 on, you will be able to read this directly). The assembler (program as) turns the assembly into machine instructions, packed into a relocatable object file hello.o. Finally the linker (program ld) merges hello.o with the library code it uses (such as the implementation of printf) plus startup code, producing the executable file hello. Every intermediate artifact can be opened and inspected: hello.i is plain-text C with stdio.h expanded; hello.s is assembly text, with main only a dozen lines; hello.o is already binary—garbage in a text editor, readable only to a disassembler; hello differs from hello.o in that all unresolved library addresses are filled in and it runs on its own. Once you can see the intermediates, compilation is no longer a black box.

```text
hello.c ──cpp──> hello.i ──cc1──> hello.s ──as──> hello.o ──ld──> hello
```

You can drive the four stages step by step with gcc and inspect each intermediate artifact yourself:

```bash
gcc -E hello.c -o hello.i   # preprocess: expand #include
gcc -S hello.i -o hello.s   # compile: C -> assembly
gcc -c hello.s -o hello.o   # assemble: assembly -> object file
gcc hello.o -o hello        # link: merge startup code and libraries
./hello                    # run it
```

The run-time part is just as interesting: you type `./hello` in the shell; the shell recognizes it is not a built-in command, creates (forks) a new process, and loads (execs) hello into it. The loader copies the executable's code and data into the new process's address space, jumps to `_start`, and eventually calls `main`. `printf` hands the characters to the operating system, which sends them to the display driver. Lecture 14 on exceptional control flow takes this whole path apart. Behind the prompt, the shell does this in sequence: reads the line, splits it into words, checks for built-in commands, finds ./hello on the PATH, calls fork to duplicate itself, calls execve in the child to load hello, and then waits for it to exit. That black window you use every day is itself a program built from exactly the mechanisms of Lectures 14 and 15.

### 1.7 Two Key Abstractions: The ISA and the Memory Hierarchy

The Instruction Set Architecture (ISA) is a contract between hardware and software: it specifies which instructions the processor executes, the names and number of registers, how memory is addressed (on x86-64, memory is **byte-addressable**), how the Program Counter (PC) advances, and how condition codes record recent arithmetic results. Assembly programmers deal only with the ISA layer.

Keep the ISA distinct from the microarchitecture: the ISA is the "instruction set specification," while the microarchitecture is "a particular circuit implementation of that specification"—a Core i7 and a Ryzen both implement x86-64 with fully compatible instructions, yet their cache sizes and circuitry differ completely. This course uses x86-64 throughout; other ISAs such as ARM work by the same principles, just with different instruction names. The boundary of the ISA matters: it specifies which instructions exist and how they encode, not how fast they run or how big the caches are; those belong to the microarchitecture. So the same x86-64 binary runs unchanged on a 2008 Core i7 and on today's newest CPU—the foundation on which decades of PC software accumulated, at the price of an instruction set full of fossils from every era.

The second abstraction is the memory hierarchy. Processors are much faster than memory, so modern machines interleave layers: registers and caches (SRAM, a few nanoseconds or less), main memory (DRAM, on the order of 100 ns), and disks (milliseconds). Programs tend to re-access recently touched addresses (temporal locality) and their neighbors (spatial locality), and the hierarchy exploits exactly that to keep "most accesses on the fastest layer." The 20× gap between copyij and copyji in Section 1.3 is the difference between access patterns that use the hierarchy well or badly; Lectures 11 and 12 quantify all of this. A feel for the magnitudes: registers and L1 caches are around 1 nanosecond, main memory on the order of 100 nanoseconds, SSDs in microseconds, spinning disks in milliseconds—a six-order-of-magnitude spread, all hiding under the single abstraction word "memory". The copyij/copyji example (4.3 ms versus 81.8 ms) is exactly this spread projected into code.

### 1.8 The Labs at a Glance

The labs are the heart of this course. Each is designed around a clear goal, and finishing it should earn you a new skill. The seven labs on this site are:

| Lab | One-line description |
| --- | --- |
| Data Lab | Solve a series of bit-level puzzles using restricted operations (no loops, no conditionals), mastering two's complement and bit tricks |
| Bomb Lab | Defuse a binary bomb: no source code, find the passwords level by level via disassembly; wrong input and it "explodes" |
| Attack Lab | Launch code-injection and ROP attacks on your own program via buffer overflow, learning stack frames and defenses |
| Cache Lab | Build a cache simulator, then optimize matrix transposition with blocking, turning locality into points |
| Shell Lab | Implement a Unix shell with job control: process control, signals, nonlocal jumps |
| Malloc Lab | Implement your own malloc/free: explicit free lists and segregated fitting, chasing throughput and utilization |
| Proxy Lab | Write a concurrent web proxy: threads, I/O multiplexing, caching |

Lab grading follows "a reasonable full-credit bar plus an anonymous scoreboard": reaching full credit is the goal, but someone on the scoreboard is always grinding for extra glory. The course staff believes this healthy competition pushes you from "can use" across the line to "thoroughly understands." The lab-to-lecture mapping is worth remembering too: Data Lab goes with Lectures 2–3 on bits and integers; Bomb Lab and Attack Lab with Lectures 5–9 on machine-level programming; Cache Lab with 10–12; Shell Lab with 14–15; Malloc Lab with 17–20; Proxy Lab with 21–25. After finishing a lab, rereading the notes clears up many things that did not click the first time.

### 1.9 How to Study This Course

- **Compute by hand first, verify by machine second.** Work the bit-operation and two's-complement examples on paper, then check with a small program; every claim of Lectures 2 through 4 can be verified in a few lines of C. The worked examples in each lecture's notes are the starting points.
- **Learn to *read* assembly, not to write it.** From Lecture 5 on, generate assembly with `gcc -S` and `objdump -d` and read it line by line against the notes, rather than memorizing an instruction table. Every phase of Bomb Lab drills exactly this.
- **Start labs early.** Each lab spans one to two weeks; interleave them and do not save them for the end—Bomb Lab and Attack Lab in particular need patient, iterative debugging.
- **Do the labs independently.** Solutions are easy to find online, but copied points buy no systems skill; the payoff of this course is in the process.
- **Measure instead of guessing.** Run a profiler to see the data before changing code for performance; re-measure afterwards, and let numbers do the talking. The Cache Lab scoreboard quantifies every optimization for you.
- **Pair each lecture with the textbook.** The Practice Problems in each chapter of Computer Systems: A Programmer's Perspective match the exam style and are the best self-check.

This course is the common foundation for all later systems courses. The next lecture enters the first stop of the main line: bits, bytes, and integers—the starting point of every representation. If this course leaves you with one sentence: treat no layer as magic—every layer can be taken apart, understood, and fixed.
