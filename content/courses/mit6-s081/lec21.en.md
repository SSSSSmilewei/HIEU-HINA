> This page was written by the Haina Association (INAA) based on the MIT 6.1810 (Fall 2024) course materials and the papers cited herein, for in-site bilingual teaching; the course and the papers are copyrighted by MIT and their original authors, and are used for non-commercial study within our school only.

## Lecture 21: Meltdown (Paper Reading)

This course hammers on "isolation": user mode must not touch kernel memory, enforced by privilege levels plus page tables — the PTE_U bit of the textbook's Chapter 3. In January 2018 the Meltdown paper ruled: on the affected Intel CPUs, that isolation was decorative. The attack is a user program using perfectly ordinary instructions, and it reads kernel memory out byte by byte. The reason is not a misconfigured page table but something the CPU does invisibly for performance: out-of-order and speculative execution. The architectural guarantee "an out-of-bounds access traps immediately" still holds, but the microarchitectural layer (caches, pipeline) leaves traces that leak. This lecture reads the paper with three goals: why the attack works, why the KAISER/KPTI page-table patch stops it, and what it permanently changed about how we read "page table isolation" — an operating systems basic skill. This is also the course's only lecture about an attack.

### Paper information

| Item | Content |
| --- | --- |
| Paper | Meltdown: Reading Kernel Memory from User Space |
| Authors | Moritz Lipp, Michael Schwarz, Daniel Gruss, Thomas Prescher, Werner Haas, Stefan Mangard (Graz University of Technology), with Paul Kocher, Daniel Genkin, Yuval Yarom, Mike Hamburg |
| Year and venue | January 2018 (arXiv), formally published at USENIX Security the same year |
| Place in the course | Lecture 21 reading (Meltdown); disclosed contemporaneously with Spectre, together founding the "speculative-execution side channel" family |
| How to read | Sections 3–4 (background and attack) are the core; read Section 5's per-platform results for their conclusions; Sections 7 (countermeasures) and 8 (discussion) must be read closely |

### A section-by-section guide to the paper

The paper unfolds as "phenomenon → mechanism → reproduction → countermeasures"; a good trick is to read Section 4.1's attack pseudocode first, then return to Section 3's out-of-order background carrying the puzzle "how can these three instructions possibly do anything". Section 5 runs the same attack across generations of Intel, ARM, and AMD silicon; the conclusion — every Intel core tested falls, AMD largely does not — is itself proof that the flaw lives in the microarchitecture, not the instruction set. Section 6 shows what can be read: kernel key material, at hundreds of kilobytes per second. Section 7 gives the countermeasures: "blinding" the side channel (cache flushing, instruction serialization) proves unreliable; what finally works is KAISER-style page-table isolation. The paper's technical density is modest, but its industry impact is the largest of the five readings — the contracts at three layers (operating system, instruction set, CPU design) were all re-signed.

### Background: two layers of execution, one contract

Modern CPUs do something bold for speed: they do not execute in program order. An instruction waiting hundreds of cycles on memory? The pipeline speculatively executes the instructions behind it and rolls back on a mispredict. This is out-of-order and speculative execution — Chapter 4 showed what precise traps cost to implement; here you see its other face. The designers' contract: rollback is perfect. Architecturally (registers, memory) it is — a rolled-back instruction leaves no trace; but microarchitecturally (caches, TLB, branch predictor internals) it is not, and microarchitectural state is observable: touched memory is faster, and faster is measurable with a clock.

Meltdown's discovery: on these Intel CPUs the permission check sits in the pipeline's late stage while the data fetch sits early. When user code reads a kernel address with PTE_U clear, the data flows before the permission verdict — subsequent instructions compute with kernel data for a moment; the exception formally fires only when the instruction retires, and the architectural state is rolled back. Rollback erases registers, not caches. The instruction that "never executed" leaves its fingerprint in the cache — and a value that must not exist leaks out. Recall Lecture 2's claim that "C is faithful to the machine" — Meltdown reminds you that the machine is not fully faithful to you either: the instruction-set manual describes only the architectural layer, the microarchitecture keeps a separate hidden ledger, and attackers read the hidden ledger.

### The attack, step by step

The paper's core sequence simplifies to five lines (the course notes' numbering); let buf be the attacker's own 8 KB array, one page per possible byte value:

```asm
1.  r1 = <a kernel virtual address>
2.  r2 = *r1          # permission check bypassed transiently
3.  r2 = r2 & 1
4.  r2 = r2 * 4096
5.  r3 = buf[r2]      # leaves a cache footprint
```

Line by line. Line 2 reads the kernel address: architecturally doomed to fault, but speculation gets the data first. Lines 3–4 "encode" the byte into a page offset — multiplying by 4096, exactly the page size, so different byte values land on different pages of buf. Line 5 pulls that page into the cache. Then the exception arrives, lines 2–5 are rolled back entirely, and no register holds anything. But one extra page sits in the cache: the attacker times each of buf's 256 pages with "flush, then timed access" (Flush+Reload); whichever page is fast tells it the value of that kernel byte. What about the exception? Two common answers: swallow it inside an Intel TSX transaction (a convenience on older CPUs), or simply register a SIGSEGV handler and keep running (the OS allows a process to clean up after its own segmentation fault). Repeat per byte, and whole stretches of kernel memory can be read out — the paper demonstrates it on key material.

Note that "encode + time" is the universal skeleton of every side channel: convert data you cannot take out into a physical quantity you can measure. Once you see this, Lecture 20's cache-line ping-pong and every later microarchitectural side channel are the same craft.

### KAISER / KPTI: moving the kernel out of the user page table

The attack has one hard precondition: the user page table must actually map the kernel. For decades nearly everyone did map it — system calls are fast because entering the kernel needs no page-table switch (the trampoline design of Chapter 5 walked this path). In 2017, Gruss et al. proposed KAISER against a different side channel: while a process runs in user mode it uses a "shadow page table" containing almost nothing of the kernel except a trampoline page; on kernel entry the full page table is restored. When Meltdown dropped in early 2018, Linux productized the scheme as KPTI (kernel page table isolation). Its logic cuts the root: with no kernel mapping in the user page table, the r1 of line 1 cannot even translate — the attack truly breaks at line 2. The cost is a page-table switch on every entry and exit, perceptible on I/O-heavy workloads (single-digit percent on average, tens of percent at worst), with PCID/INVPCID hardware to soften the blow. On your own machine, check with:

```bash
grep . /sys/devices/system/cpu/vulnerabilities/*
```

One point deserves emphasis: KASLR (kernel address space layout randomization) is not a fix. Randomly shifting the kernel only forces the attacker first to scan for the offset; addresses can be hidden, contents cannot.

### Comparison with xv6

Here the course's finest planted reveal comes home: xv6 has been "KPTI before KPTI". In the design of the textbook's Chapter 3, the user page table maps only two kernel-adjacent pages — the trampoline and the trapframe — and nothing else of the kernel; a user process cannot even form an address that refers to kernel memory. The course FAQ says it in so many words: xv6 "implements KAISER, if you will". xv6 does not do this to defend against Meltdown (qemu's emulated RISC-V in 2024 is not affected either), but to make the mechanism "entering the kernel means switching satp" plainly visible — you paid the comprehension cost in Chapter 5, and now you learn that this "extra switch" is a security necessity on real hardware. A pedagogical simplification turned out, two decades later, to be the right answer against a real attack; "the simple design is often also the secure design" is here not a proverb but archival fact.

### Blast radius and relatives

Meltdown's close relative is the contemporaneous Spectre: likewise speculative execution plus cache timing, but Spectre needs no "late permission check" hardware flaw — it induces victim code (in the kernel or in another process) to speculatively step past its own bounds check; hence KPTI does nothing against Spectre, which to this day is only partially mitigated by software patches, recompilation, and hardened speculation barriers. In the years since, this class of attack became a small industry: leaks through branch predictors, the BTB, the TLB, prefetchers. The course places it next to the last lecture with clear intent: the boundary of operating systems research never stopped at software — every performance trick accumulated in the Moore's-law era (out-of-order, caches, speculation) is an unwritten clause in the security contract. What you should take away is a vigilance: beyond the architectural guarantees, treat every implementation detail as a potential leak by default.

### The life of one leak

Compress the attack into a timeline to see how narrow the "speculation window" is — and why it suffices. T = 0: user mode executes line 2; the data fetch and the permission check set out simultaneously. Nanoseconds 1–3: the data returns first, and the three following instructions (mask, multiply by 4096, load buf) have completed in the pipeline — all in "pending" state, awaiting the permission verdict. Around nanosecond 5: the verdict arrives and the exception is marked; the pipeline flushes, registers roll back, and the handler takes over. The window is a few nanoseconds — but the cache write already happened at nanosecond 3 and the flush does not undo it: that is the entire attack surface. The attacker's engineering problem reduces to two items: make the window stable (give the out-of-order engine something to chew on, with an unresolved branch or TSX), and amplify the signal until it is measurable (read the same kernel address a hundred times, ten thousand times; the noise vanishes into the statistical average). This is the universal shape of a side-channel attack: a physically tiny leak window × an unbounded number of measurements = complete exfiltration of the secret. It is also why "leaking just a little" is, in engineering terms, equal to "leaking everything".

### Replay of the history: disclosure and remediation

The sequence is worth memorizing once; it demonstrates how the modern security ecosystem runs. June 2017: the Graz team publishes the KAISER paper, still motivated by defending KASLR against prefetch side channels; around the same time several groups (including Google Project Zero) independently discover the full attacks internally. January 3, 2018: the coordinated disclosure lifts, the Meltdown and Spectre papers go public the same day, and Linux's KPTI patches — finished in secret weeks earlier — ship to the world that very day; microcode patches, compiler barriers, browsers coarsening their timers — each layer moves within weeks. Mid-2018 Foreshadow/L1TF, 2019 the ZombieLoad family of MDS, then the parade of Spectre variants: proof that the leakage in these CPUs' speculation subsystems is a surface, not a point. Note how the storm was organized: months of white-hat/vendor collaboration, one synchronized embargo lift, several operating systems patching in parallel. An operating systems student should pick up this whole "modern vulnerability management" procedure as a by-product — most systems you write later will have to go through it too.

### A three-item checklist for kernel authors

The paper leaves kernel writers three sentences worth taping to the monitor. First, do not map secrets into any context wider than they need — the page table is attack surface, and the minimal-mapping discipline (xv6's way) became doctrine in the attack era. Second, treat every performance mechanism as attack surface by default — out-of-order, caches, prefetch: everything that "guesses to be fast" leaks what was guessed; write sensitive code either in constant time, or keep secrets completely separated from any measurable physical quantity. Third, defense in depth is not a slogan — the complete mitigation for Meltdown spans four layers (CPU microcode, page-table layout, compiler barriers, process isolation), and no single layer is enough; a system author's instinct should be "build one more cheap wall".

### Three common misreadings

The first misreading: "Meltdown proves page-table isolation is useless". Exactly the opposite — the fact that KPTI blocks it shows the page table is the only wall standing at the right layer: the attack's entrance is "the user page table maps the kernel", and removing that premise breaks the attack. xv6's long-standing minimal-mapping discipline looks, in hindsight, like the textbook form of precisely this wall. The second misreading: "swap out the affected CPUs and it's over". The Spectre family crosses vendors, and software-induced speculation is unconstrained by KPTI; the episode's conclusion is not "one vendor had a bug" but "the architectural contract of the speculation era had to be re-signed", which is why mitigations remain layered and still growing. The third misreading: "microarchitectural leakage is hardware's business, unrelated to OS writers". The operating system keeps its own checklist in this fight: minimal mapping, isolating secrets onto dedicated pages, constant time on sensitive paths, cache partitioning and huge-page trade-offs — all routine kernel-engineering considerations today. Reread the paper's countermeasures carrying these three corrections, and you will find that section was written for operating systems engineers.

### Questions to think about

- "Architectural state rolls back, microarchitectural state does not" — list what belongs to each layer. Why must caches belong to the second?
- Why do lines 3–4 multiply the byte by 4096? What would break about plain buf[r2]?
- How does Flush+Reload turn "which page got cached" into "which byte was stolen"? Write the timing decision rule.
- Why is KPTI effective against Meltdown and useless against Spectre? Which removable premise does each attack depend on?
- Why doesn't xv6's user page table map the kernel? How much is that decision worth in the Meltdown era?
- Why doesn't KASLR stop Meltdown? Against which class of attacks does it still help?
- The reported attack must handle the exception (TSX or SIGSEGV). Why is the exception handling itself no obstacle?
- State in your own words whether "Meltdown is a hardware bug or a design choice" — on what evidence do you judge, and how would the judgment affect a CPU vendor's liability?
- Following the "encode + time" skeleton, what other measurable physical quantities besides the cache could carry the secret out? List the channels you can think of, and say which is hardest to erase in software.
- KPTI adds a page-table switch to every kernel entry and exit. Estimate with Lecture 6: satp is swapped and the TLB invalidated — which class of workload slows first? Why can hardware tags like PCID soften the blow?
- Connect this lecture with Lecture 17: both raise the price on the "context switch" line of the price list — what are the respective new charges?
