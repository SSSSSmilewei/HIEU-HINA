> This page was written by the Haina Association (INAA) based on the MIT 6.1810 (Fall 2024) course materials and the papers cited herein, for in-site bilingual teaching; the course and the papers are copyrighted by MIT and their original authors, and are used for non-commercial study within our school only.

## Lecture 19: Kernels and High-Level Languages (Paper Reading)

For half a century "what language is a kernel written in" has seemed written in stone: C — close to the hardware, no runtime, manual memory management. Yet kernels are among the bug-densest software in existence, and the largest family of kernel bugs is precisely the kind C lets you make and high-level languages forbid at the root: wild pointers, dangling references, buffer overruns, aliasing races. So turn the question around: if a kernel were written in a garbage-collected high-level language, safety comes free — but will GC pauses and runtime overhead destroy the kernel's real-time behavior? In 2018 MIT's Biscuit (a kernel written in Go) answered the first half with measurements; the reading assigned by the Fall 2024 lecture is 2020's RedLeaf (a kernel written in Rust), which replaces the garbage collector with a type system — a second road. Together the two papers make this lecture's real subject a risk-and-benefit table: the choice of language is one of the kernel's biggest design decisions, and it deserves to be measured as rigorously as any mechanism.

### Paper information

| Item | Content |
| --- | --- |
| Paper one | The benefits and costs of writing a POSIX kernel in a high-level language (Biscuit) |
| Authors one | Cody Cutler, M. Frans Kaashoek, Robert T. Morris (MIT CSAIL), et al. |
| Venue one | 2018, OSDI |
| Paper two | RedLeaf: Isolation and Communication in a Safe Operating System |
| Authors two | Vikram Narayanan, Tianjiao Huang, David Detweiler, Dan Appel, Zhaofeng Li, Gerd Zellweger, Anton Burtsev (University of Utah), et al. |
| Venue two | 2020, OSDI |
| Place in the course | Lecture 19 reading (kernels and high-level languages); Fall 2024 assigned the RedLeaf paper, with Biscuit discussed in class |

### A section-by-section guide to the papers

The two papers read best against each other. Biscuit is a "measurement" paper: first write the kernel (tens of thousands of lines of Go that run nginx and Redis), then answer "how heavy is the high-level-language tax" with three groups of numbers — its structure is "system description → cost breakdown → recommendation", and the payload is in the measurement of Sections 6–7. RedLeaf is a "mechanism" paper: the contribution is a set of new primitives (isolation domains, the exchange heap, remote references), and the measurements only prove feasibility — the payload is the definitions of Section 3. As you read, ask both papers the same question: "which operating-system mechanism does each believe the language can replace" — Biscuit's answer leans "replace manual memory management"; RedLeaf's answer is far more radical: "replace hardware isolation".

### Biscuit: writing a kernel in Go

Biscuit implements enough of POSIX to run real applications: virtual memory and mmap, TCP/IP sockets, a logging file system, and poll — running unmodified real Linux programs such as NGINX and Redis. The authors deliberately and "lavishly" use high-level language features — closures, channels, maps, interfaces, a GC-managed heap — because the whole point of the experiment is to price the tax of using those features at full blast. The pedagogical xv6 and Biscuit relate like a sandbox to a battlefield: xv6 minimizes every mechanism until it is legible; Biscuit turns every language-level capability on to see the engineering bill.

The hardest problem in writing it was not performance but memory. When a user program exhausts its heap it dies; when the kernel heap is exhausted the whole machine panics — and the kernel cannot lean on swap the way user programs do, because paging the pager deadlocks in the recursion of "paging needs paging". Biscuit's solution is the subtlest move of the paper: run static analysis over the kernel source to prove an upper bound on the kernel heap's live data at any instant, reserve headroom accordingly, and add admission control — under memory pressure, refuse new requests instead of crashing. The closing remark, "analyzability is itself a language dividend", deserves chewing: only because Go code is type-disciplined is such a static analysis feasible at all.

The flavor of the kernel code is roughly this (illustrative):

```go
// illustrative flavor of Biscuit kernel code
func (b *Buffer) Fetch() error {
  b.mu.Lock()
  defer b.mu.Unlock()   // panic-proof unlock: impossible to forget
  return b.fill()
}
```

### Biscuit's bill

Three groups of numbers take the tax apart. First, how large: high-overhead language features (chiefly GC and thread-stack growth checks) cost up to 13% of kernel CPU. Second, how long the pauses: under the NGINX stress test the longest single GC pause was 115 microseconds, and the longest total GC delay suffered by one complete client request was about 600 microseconds — the same order of magnitude as network jitter, far from "destroying real-time behavior". Third, how slow the language itself is, GC excluded: the authors wrote nearly identical Go and C versions of the system call, page fault, and context switch code paths; Go was 5% to 15% slower — in the pipe ping-pong, C sustains 536,193 ops/s versus Go's 465,811, with about 16% more instructions, mostly function prologues and bounds/null checks.

| Metric | Value |
| --- | --- |
| High-overhead language features as kernel CPU | up to ~13% |
| Longest single GC pause (NGINX) | 115 microseconds |
| Worst cumulative GC delay for one request | about 600 microseconds |
| Go relative to C, identical code paths | 5%–15% slower |
| GC's share of CPU during benchmarks | ~1%–3% |

The mechanism behind the bill is worth copying: Biscuit's pauses stay short through three disciplines — Go's collector is a non-moving concurrent mark-and-sweep (no full stop of the world); the kernel heap's live data is bounded and given generous headroom (each collection reclaims large tracts of dead objects), so collections are infrequent (a few dozen per benchmark run); and physical memory is ample with swap disabled, so there is no death spiral of "collection triggers paging, paging triggers stalls". In other words, tolerable GC is not a gift of the language — it is an achievement of kernel design.

### RedLeaf: outsourcing isolation to the type system

Biscuit is still a traditional kernel: Go's safety kills memory bugs, but kernel/user and process/process isolation remain the page-table-and-privilege-level machinery. RedLeaf's question: can language safety take over isolation too? Its answer: write the entire system in Rust, run everything in ring 0 with one shared address space, and drop the user/kernel boundary — the unit of isolation is renamed a "domain", playing the role xv6 assigns to processes. Safety is guaranteed statically by Rust's borrow checking and ownership rules: every domain has its own private heap, and no domain can ever hold a pointer into another's private heap. Cross-domain communication is zero-copy: objects live on a global "exchange heap", are passed as RRef<T> (remote references), and ownership moves with each call; the compiler checks that every type crossing a domain interface is exchangeable.

The sharpest corollary is fault isolation: when a domain panics, the system reclaims its entire private heap — no one holds pointers into it, so reclamation is always safe — then restarts the domain and re-issues the failed calls. For stateless drivers (a network card, say) the recovery is fully transparent to the layers above. RedLeaf validates the primitives with Rv6 — a POSIX-subset xv6 reorganized as a set of domains. The honest boundaries must be written down too: the authors concede no defense against Spectre/Meltdown-style hardware side channels (Lecture 21), and recovery of stateful drivers that write persistent storage still needs crash-safe discipline (the logging ideas of Lecture 15 reappear here).

Walk one cross-domain call through the machinery: a client domain wanting to read the disk first allocates the request object on the exchange heap (its type must be exchangeable, pre-checked by the IDL compiler) and hands the RRef, with ownership, to the file-system domain; the calling thread then "migrates" into the file-system domain in place, continuing on the same stack — with the type system guaranteeing it cannot reach anything in the client's private heap; when done, ownership of the result block moves back to the client. No copying, no page-table switch, no kernel/user crossing anywhere in the path. If the file-system domain panics mid-call, the thread unwinds back to the client with an error instead of taking down the machine; restart the domain and replay. Contrast xv6: the same read crosses the system-call trap, kernel-buffer copies, and driver interrupts — and the correctness of the isolation rests entirely on "every line of C being written right".

RedLeaf's domain recovery carries a debt it cannot waive: transparent recovery requires that replaying is safe, which holds for a stateless NIC driver; for a driver that writes disk, replay may perform half a write twice — exactly where Lecture 15's logging discipline steps in. Language safety blocks memory errors, not half-finished logic.

### Comparison: three roads — C, Go, Rust

Now the three roads can be laid side by side. xv6's C road: manage everything by hand, free to be wrong, hazards on every page — Biscuit's paper carries a stinging footnote: forty recent "remotely exploitable code execution" CVEs in Linux that a high-level language's safety mechanisms would have prevented outright. Biscuit's Go road: hand memory safety to the GC, pay 5%–15% of speed and up to 13% of kernel CPU; isolation unchanged. RedLeaf's Rust road: hand memory safety to the type system at zero runtime cost, and hand isolation to the type system as well, zero address-space switches — cross-domain calls drop to tens of instructions — at the price that "the unsafe boundary must be drawn with extreme precision": a small amount of unsafe code remains, and the whole edifice of safety stands on that small foundation. Biscuit's closing decision table deserves near-verbatim memory: choose C when performance is paramount; choose a high-level language when safety is paramount; when performance is important but not paramount, pay 15% and buy the disappearance of an entire bug family — most systems live in this last tier.

### Why a "GC kernel" sounds scary

First build the intuition, then the measurements taste of something. The fear that "kernels cannot GC" has three sources. First, history: GC languages for kernels are not a new idea — the 1970s Lisp machines and Mesa/Cedar, later Singularity (C#/Sing#) all tried, but they were either islands on dedicated hardware or never produced convincing pause measurements, so their persuasiveness stopped at "it runs". Second, circular dependence: the pager itself cannot depend on paging, and collection usually needs to scan the whole heap — in a kernel the two stack up into a self-lock. Third, the worst-case intuition: the kernel's latency promise is "never stall", while the classic image of early GCs was exactly "stops sometime, for who knows how long". Biscuit's contribution is to convert the three fears into numbers one by one: it runs (NGINX/Redis measured), it does not page (swap disabled plus admission control), and its pauses are bounded (a hundred microseconds). Dismantling fears item by item with measurements is this lecture's most learnable form of argument.

### The bridge between Biscuit and RedLeaf

What happened in the two years between the papers? In essence, "safety" got subdivided. Biscuit's safety is memory safety: the GC blocks wild pointers, but the kernel/user and process/process boundaries still rest on hardware. RedLeaf's safety is isolation safety: the type system takes over the boundary itself, so hardware isolation can retire entirely. In between stands a third reading — why not be content with memory safety? Because the blast radius of kernel bugs is asymmetric: a memory bug in a user program kills one process; in a kernel it is a privilege-escalation vulnerability. The kernel's demands on a language are therefore naturally one tier higher than an application's, and that is why RedLeaf accepts severe engineering constraints to "compile isolation away" as well.

The price must also be stated plainly: Rust's ownership rules buy zero runtime overhead, but draw the unsafe boundary one inch wrong and RedLeaf's edifice of safety fails as a whole — language safety is a contract of "pay once, maintain forever", and what you maintain is precisely the boundary. Biscuit takes the opposite road: accept a large but battle-tested runtime (Go's GC), and get "almost no unsafe code, and no boundary to draw". Neither road is higher; they differ only in "which part of the compiler you trust": RedLeaf trusts the borrow checker, Biscuit trusts the garbage collector, and xv6 trusts your own hands.

### The ecosystem dimension of language choice

The third dimension, which both papers deliberately avoid but the course Q&A fields endlessly, is ecosystem. A language is not just a tax rate and a safety story: it decides who can read your kernel, whether driver vendors will write for it, whether auditing tooling already exists, and how long newcomers take to come up to speed. Linux merging Rust support from 2022 onward is exactly a probe along the ecosystem axis — not rewriting the kernel in Rust, but allowing new drivers to be written in it; and the resistance came, tellingly, not from performance measurements but from ecosystem friction (interoperating data structures across the two languages, bending kernel idioms to the borrow checker). Conversely, part of why the Biscuit team chose Go over Rust was also ecosystem (fast compiles, pleasant concurrency primitives). With this dimension added, the lecture's decision table grows from two axes to three — safety, performance, ecosystem — and in engineering reality the third axis is frequently a veto. As a side note, Linux absorbing Rust is not in contradiction with Biscuit's measurements: precisely because measurements came first and proved the tax payable, the ecosystem-level "whether" debate could matter at all.

### Questions to think about

- Why can't kernel heap exhaustion be solved with paging? Biscuit replaces it with static analysis plus admission control — which scenario does each prevent?
- Why are Biscuit's GC pauses only on the order of a hundred microseconds? List at least three disciplines acting together.
- Why did the "Go is 5%–15% slower than C" experiment write nearly identical code paths? If the variables were uncontrolled, which way would the conclusion drift?
- How do RedLeaf's domains and xv6's processes differ in "what does the isolation rest on"? What sits inside each one's trusted computing base?
- Why can RedLeaf reclaim a panicked domain's entire heap outright? Which language rule guarantees there are no dangling references?
- How does RRef<T>'s move semantics achieve zero-copy and fault isolation at once? Compare against the price of an x86 page-table switch.
- RedLeaf's cross-domain calls let the calling thread "migrate" into the callee and continue on the same stack. What does that decision buy, and what does it cost?
- Biscuit's admission control refuses new requests under memory pressure; Lecture 15's ext3 stops accepting work when the journal fills to install old transactions. What do the two "backpressure" spirits share?
- In the three systems (xv6, Biscuit, RedLeaf), at which layer does untrusted code run? Draw each one's trust boundary.
- If you were choosing a kernel language, what would your trade be by Biscuit's decision table? Which workload would change your choice?
