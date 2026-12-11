> This page was written by the Haina Association (INAA) based on the MIT 6.1810 (Fall 2024) course materials and the papers cited herein, for in-site bilingual teaching; the course and the papers are copyrighted by MIT and their original authors, and are used for non-commercial study within our school only.

## Lecture 17: OS Organization: Micro-Kernels (Paper Reading)

Lecture 3's map of operating-system organization drew a spectrum: everything — system calls, drivers, file system, network stack — inside one kernel address space is a monolithic kernel; moving as many services as possible to user space, leaving the kernel only the bare necessities, is a micro-kernel. The map is easy to draw; the trouble is the ledger: with services in user space, every "system call" becomes a cross-address-space communication (IPC), and if IPC is expensive, the whole system is slow. The first-generation micro-kernel, Mach, died precisely on this bill. This lecture reads SOSP 1997's "The Performance of micro-Kernel-Based Systems": the L4 team answered "how fast can a micro-kernel actually be" with measurements, and pulled off one of the prettiest comebacks in operating systems history. The paper is also the organizational reference point for the lectures that follow (virtual machines, kernel languages).

### Paper information

| Item | Content |
| --- | --- |
| Paper | The Performance of micro-Kernel-Based Systems |
| Authors | Hermann Härtig, Michael Hohmuth, Jochen Liedtke, Johannes Schönberg, Jean Wolter (TU Dresden; L4 was created by Liedtke at GMD) |
| Year and venue | 1997, SOSP (16th Symposium on Operating Systems Principles) |
| Place in the course | Lecture 17 reading (OS organization) |
| How to read | Read Sections 1–2 first for the setup (L4Linux: an entire Linux running as a user-level server atop L4), then the micro-benchmark decomposition, then the blind-test paragraphs; medium length, the figures carry the argument |

### A section-by-section guide to the paper

Half of this paper's value is in the experimental design, the other half in its narrative discipline. Section 1 states the position: micro-kernels have been dragged down by performance for years, and this paper will not argue philosophy, only answer "after redoing IPC, how much is still missing". Section 2 describes building L4 and L4Linux — notice how the authors treat "Linux unmodified" as a precondition of validity: if Linux had been adapted, the slowdown could no longer be attributed. Sections 3 and 4 are the two layers of evidence, micro- and macro-benchmarks; while reading the figures, ask "which mechanism does each bar correspond to?". Section 5's blind test is the gem: it translates the performance question from "numbers" into "experience", one notch stronger as an argument. Section 6's related work can be skimmed. The paper contains not one formula, yet every conclusion is backed by a reproducible measurement — a model of the systems-paper genre.

### The life of one IPC

As usual, string the mechanism along one concrete path. In L4Linux a user program executes read: the ecall traps into L4; L4 saves the minimal state and checks the communicating parties; the request arguments are already lying in the message registers — no copying; if the target server lives in another address space, switch there (in the small-address-space case, without even flushing the TLB); the Linux server receives the request and does the real file-system work; the reply travels back the same way. The crux: everything except "actually reading the disk" adds up to single-digit microseconds, while the disk itself costs milliseconds. That is where the "few percentage points" arithmetic comes from: IPC overhead is paid only on IPC, not on the work itself. The Mach era was precisely the opposite — crossing the boundary cost more than the work, so every system call became a crossing tax.

### Background: an ideal killed by performance

The micro-kernel's motivations are solid: a small kernel means fewer bugs, easier auditing, and the hope of verification; services in user space mean one buggy driver need not kill the machine, and can even be replaced live. In the late 1980s Mach was the flagship of this camp, built at CMU and adopted by several commercial systems. But measured against its contemporaries, Mach-based systems were glaringly slower than monolithic kernels, and the verdict followed: beautiful idea, infeasible engineering. By the early 1990s, Liedtke's diagnosis was that the problem was not the organization but Mach's lavish IPC implementation — in his 1995 predecessor paper he broke the cost of one cross-address-space IPC into items and found the most expensive single item was the TLB flush caused by switching address spaces, followed by the memory round-trips of layered kernel abstraction. Conclusion: make IPC a first-class performance citizen of the micro-kernel, and the micro-kernel lives. L4 is the second-generation micro-kernel written to that judgment.

L4's radical minimalism is worth reading in its own right: the kernel keeps only three abstractions — address spaces, threads, and IPC — while I/O, paging policy, even the ability to construct address spaces recursively goes to user space. Liedtke's dictum is a litmus test: a kernel concept is tolerable only if removing it would hurt — anything whose removal doesn't hurt must go.

### Mach's bill: the prequel to the comeback

To appreciate the 1997 comeback, first read the indictment. Mach treated "message passing" as a universal philosophy: client stubs, server stubs, and ports layered one mediation atop another, so one cross-address-space message paid repeated permission checks, buffer copies, and thread switches; the external-pager design made even a page fault detour through the kernel. Liedtke's 1995 predecessor paper added it all up: a short-message IPC on Mach cost on the order of a hundred microseconds on the hardware of the day, while a carefully implemented IPC on the same hardware needed only single digits — the gap was not a few percent but an order of magnitude, and the tax had to be paid on everything: in a micro-kernel, every system call is an IPC.

The predecessor paper also established the method: split IPC into its minimal instruction sequence, time each step, and cut every avoidable memory access — "no lazy instructions, no tax for abstraction". The resulting design discipline became the L4 family's house rule: no indirect calls, no generic containers, no runtime allocation on the hot path; only the shortest message semantics stays. It shares xv6's spirit with a different landing point: xv6 removes functionality; L4 removes instructions.

This prehistory also tells you how to read the 1997 paper: read every figure with the question "which instruction is being paid for in which step". "A few percent slower on average" is the conclusion for users; "why only a few percent" is the knowledge for systems researchers.

### The core experiment: moving all of Linux into user space

The paper's main experiment is refreshingly direct: compile the unmodified Linux kernel into one giant user-level server running on top of L4, called L4Linux. A Linux system call becomes "trap into the micro-kernel, forward an IPC to the Linux server, execute, IPC back". The layout:

```text
native Linux:  user --trap--> kernel does the work
L4Linux:       user --trap--> microkernel forwards IPC --> Linux server
                                                     <-- reply via IPC
```

The controls are native Linux on the same hardware, and the same organization on Mach (MkLinux: Linux as a user-level server on Mach). Thus "L4Linux minus native Linux" prices the organization itself, and "L4Linux minus MkLinux" prices the quality of the IPC. Micro-benchmarks (IPC alone, page-table operations alone) explain where the macroscopic difference comes from — while remembering, as the course stresses, that micro-benchmarks are legible but macro-benchmarks (a full kernel build, a database run) represent reality; you need both.

### Results: a few percent, not a factor

Three layers of results. Macroscopically: L4Linux is only a few percentage points slower than native Linux on average (about 4%–8% depending on the workload), whereas MkLinux is far slower — proving that "Linux as a server" is affordable and that the Mach-era disaster was mostly slow IPC. Microscopically: L4's short IPC takes single-digit microseconds, one to two orders of magnitude faster than Mach; after decomposition, every item of IPC cost lines up (register saving, address-space switching, TLB) — there is no "dark matter". Most persuasive is the interactive blind test: the authors throttled native Linux to run on 90% of the machine, had real users guess "which one is L4Linux" without being told, and nobody could tell reliably — a system that parks the whole kernel in user space feels native in daily use.

There is a detail worth digging out of those "few percentage points": which workloads sit at the 4% end and which at the 8% end? The paper's macro benchmarks include a kernel build — big chunks of computation, few crossings — and also syscall-heavy interactive workloads; the gap between them is precisely the price of "number of boundary crossings". Note the habit: when you see "on average X%", look for what workloads sit at the two ends of the distribution — the endpoints are often more informative than the mean. The remaining lectures of this course (Dune, Biscuit) also hand you "mean plus two endpoints"; train yourself to read all three numbers together.

Several pieces of engineering are worth copying. Message registers: short messages travel in CPU registers directly, with not a single memory copy on the IPC hot path. Small address spaces: on x86, segment registers map several small tasks into different regions of one page table, so switching tasks switches neither page table nor TLB — the most expensive item is simply bypassed. Combined send-and-wait: one IPC call does "send request, await reply" together, fusing two traps into one. Every one of these is a footnote to "measure where the money goes, then design".

### Comparison with xv6: two roads in the same direction

xv6 is a monolithic kernel — but a tiny one: ten thousand lines holding system calls, page tables, drivers, and a file system. It faces the same question as L4 — "how small can a kernel be" — along two parallel roads: xv6 shrinks the whole kernel by keeping every mechanism in minimal form, with isolation from privilege modes and page tables (the textbook's Chapters 2–3); L4 shrinks by moving mechanisms out, with isolation from "what is not in the kernel cannot corrupt the kernel". Lecture 3 said the system call interface puts trust inside the kernel; this lecture flips that sentence over: everything you admit into the kernel pays a performance fare for being there. Together the two lectures form the complete organizational story: xv6 proved "small and complete" feasible; L4 proved "small and delegated" feasible; which road you take depends on whether the property you most want to prove is "simple behavior" or "fault isolation".

Three closing remarks. First, do not read "4%–8%" without noting its scope: the micro-kernel did not get faster, the slow part got smaller; on IPC-heavy workloads (frequent small operations, each crossing the boundary several times) the number looks far worse, and the paper's honesty shows in reporting such sensitive scenarios too. Second, "Linux unmodified" means the Linux server gains no isolation internally — L4Linux is a measuring instrument, not the micro-kernel's victory declaration; services truly organized per the micro-kernel ideal (one server per driver) still have to pay the granularity tax today. Third, pairing this lecture with Lecture 16 is rewarding: Appel and Li complained about the kernel mechanism's price list; L4 simply wholesales the mechanisms out to user space — one paper asks the interface for efficiency, the other asks the organization; two sides of the same coin.

### Legacy and the present

The paper directly seeded the L4 family: from original L4 to L4Ka::Pistachio, OKL4, and NOVA, up to seL4 — fully formally verified in 2009. The old slogan "a kernel small enough to audit" was eventually redeemed as "a kernel small enough to prove", which may be the micro-kernel movement's finest legacy. Industrially, micro-kernels live on in safety-critical and embedded settings: automotive, avionics, baseband processors, the QNX line. And Linux remains monolithic, for reasons the course FAQ states bluntly: the software ecosystem lives on monolithic kernels and migration is expensive; monolithic kernels absorbed the micro-kernel's good ideas (loadable modules, user-space driver frameworks, FUSE); and "running a complete Linux atop a micro-kernel" dissolves the isolation the organization was for — inside the server is still one big blob. The organizational debate has no winner, only different bills to pay: monolithic kernels pay in "no internal isolation", micro-kernels pay in "crossing boundaries", and the size of each bill depends on IPC speed and service granularity.

Looking back, the most interesting thing about the debate is that it was ended not by arguments but by measurement. Before 1997, "micro-kernels are slow" was a textbook fact; after the paper, the fact's magnitude was rewritten from "several times" to "a few percent", and the argument moved on — from "can micro-kernels work at all" to "what is isolation worth". Systems research has more than one such episode: organizational questions rarely settle by words, because each side has its own qualitative reasons; what ends them is the price list laid on the table. That is the shared reason this course schedules five paper-reading lectures — each demonstrates how one measurement answers one organizational question.

### Questions to think about

- Moving read(fd, buf, n) into the "file system in user space" organization: how many address-space crossings does one call take? Which links are the new costs?
- Liedtke says a concept may stay in the kernel only if removing it hurts. Audit xv6 with that test: which of its mechanisms "wouldn't hurt to remove"?
- Why did Mach's IPC evolve to be so heavy? List at least two design decisions that "looked general but were expensive".
- Why does the small-address-space trick avoid TLB flushes? Which x86 feature does it depend on? With x86-64 weakening segmentation, what replaced the trick? (Hint: think of RISC-V's ASID and the ASID field of satp in the textbook's Chapter 3.)
- What can micro-benchmarks and macro-benchmarks each answer? Why does the paper run both?
- The blind test pits L4Linux against native Linux throttled to 90% — what makes that design clever? Why is it more persuasive than reporting "5% slower on average"?
- Why does seL4's verifiability depend on an extremely small kernel? Is it the same property pursued in Lecture 19 (using type systems to rule out bugs)?
- L4Linux treats the whole of Linux as one server. If drivers, the file system, and the network were split into separate servers, which operations would slow down noticeably, judging by the paper's measurements, and why?
- xv6 and L4 both achieve "small". How many points is each kind of smallness worth for fault isolation? Take one "driver bug" scenario and walk through both sides.
- The paper's microbenchmarks time one IPC down to individual instructions. Pick one trap path in xv6 and list the measurement points you would put into the same price list.
