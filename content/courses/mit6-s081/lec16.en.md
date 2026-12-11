> This page was written by the Haina Association (INAA) based on the MIT 6.1810 (Fall 2024) course materials and the papers cited herein, for in-site bilingual teaching; the course and the papers are copyrighted by MIT and their original authors, and are used for non-commercial study within our school only.

## Lecture 16: Virtual Memory for Applications (Paper Reading)

When Lecture 7 introduced page faults you already glimpsed this direction: xv6 treats the fault as the kernel's private tool, using it only for lazy allocation — a process asks for a big address space, the kernel takes note, and pages are granted only when actually used. This lecture asks the bolder, opposite question: if "flip a page's protection bits and catch the fault" were handed directly to the application, what could programs do with them? In 1991 Appel and Li gave a systematic answer: garbage collection, checkpointing, persistence, distributed shared memory... all implementable efficiently with one shared set of virtual-memory primitives — provided the operating system makes those primitives fast enough. It is the classic case study of "applications forcing an interface redesign", and the intellectual ancestor of the next two topics (Dune, the mmap lab). One more note: the three-letter acronyms in this paper (GC, RPC, DSM) were fresh coinages at the time and are all résumé vocabulary now — the paper drew the map of runtime systems thirty years early.

### Paper information

| Item | Content |
| --- | --- |
| Paper | Virtual Memory Primitives for User Programs |
| Authors | Andrew W. Appel, Kai Li (Princeton University) |
| Year and venue | 1991, ASPLOS-IV |
| Place in the course | Lecture 16 reading (virtual memory for applications) |
| How to read | Read the algorithm survey and the primitive definitions first to build vocabulary, then the measurement section; the paper's VM-PUP benchmark source is still downloadable |

### A section-by-section guide to the paper

Section 2 is the paper's skeleton: a dozen user-level algorithms (GC, checkpointing, persistence, distributed shared memory, compression...) are taken apart one by one, with a table marking which primitives each algorithm uses. That table is the best demonstration of "interfaces reverse-engineered from applications" and is worth copying out. Section 3 walks through the algorithms individually — no need to read all of them; pick two and read them thoroughly (the AEL collector and checkpointing are good choices). Section 4 is the measurement and normalization, the core of the argument. The closing "lessons" section is short and punchy; every line is addressed at OS implementers: flush the TLB properly, support map2, support small pages, and stop treating faults as nothing but a prelude to paging. You will find that more than half of this 1991 checklist is still a blind spot for systems programmers today.

### Background: a mechanism monopolized by the operating system

Page tables, protection bits, and faults were, in the conventional wisdom of 1990, the operating system's internal machinery for demand paging, out of the application's reach. The OS's memory interface to programs was astonishingly coarse: fork copies the whole address space, exec replaces it wholesale, brk nudges the heap boundary. For most programs that suffices — but a whole family of applications needs operations at the granularity of "per page, per protection bit":

- **Garbage collectors** want read and write barriers between generations, to observe which pages the mutator (the user program) touches.
- **Checkpointing** wants to snapshot a process's address space and later resume from it, rescuing hours of long computation from a crash.
- **Persistent object stores** want objects to outlive processes, turning "save" into an operation on pages.
- **Distributed shared memory** (Li's own IVY system) wants processes on several machines to share one address space, propagating writes via page invalidation.
- **Data compression and memory multiplexing**: keep cold pages compressed and decompress on fault.

The needs differ, but peeled open they all use the same few moves: make a page inaccessible, wait for the program to step on it, hand control to a piece of user-level code, and let it resolve the situation before resuming. Appel and Li's contribution was to distill those moves out of the individual systems, name them as a set of primitives, and then ask: how seriously must an operating system take this set, to serve these applications well?

Take checkpointing as a worked example: to snapshot a long computation mid-flight, the naive approach copies the whole address space — seconds to tens of seconds, with the computation frozen. With the primitives it becomes graceful: mark the whole address space copy-on-write and let the program keep running; only the pages actually written need to be copied out, and the copying can proceed slowly in the background. Recovery from the snapshot means turning "take a snapshot" from one big pause into a background stream. Distributed shared memory is the same idea pointed the other way: ownership of a page moves between machines; whoever wants to write first invalidates the copies elsewhere, and the other side's write request becomes a fault. Both examples share one skeleton — protect, fault, handle in user mode — which is precisely the paper's unifying viewpoint.

### Six primitives

| Primitive | Meaning |
| --- | --- |
| trap | on a protection violation such as a page fault, hand control to a piece of user-level handler code |
| prot1 | lower the protection of one page (e.g., to read-only or none) |
| protN | lower the protection of N pages in one call |
| unprot | raise the protection of one page back |
| dirty | report the set of pages written since the last call |
| map2 | map the same physical page at two virtual addresses in one address space, with different protections |

Two design details deserve attention. First, prot1 versus protN exist because the cost structures differ: protecting a batch can flush the TLB once, amortizing to much less per page, and several algorithms work precisely in the "protect in bulk, unprotect one by one" mode. Second, map2 solves the self-trip problem of "one thread must write while other threads must fault": the same physical page is mapped twice — one writable, one protected — and the program picks which door to walk through.

On Unix these primitives roughly correspond to mprotect, signal handling (SIGSEGV), and the shared-memory interfaces; sketch:

```c
void on_fault(int sig) {           /* user-level fault handler (sketch) */
  /* locate the faulting page, do the work, then: */
  mprotect(page, 4096, PROT_READ | PROT_WRITE);
}
p = memalign(4096, 1 << 20);
mprotect(p, 1 << 20, PROT_NONE);  /* protect the whole region */
signal(SIGSEGV, on_fault);
*p = 1;                            /* fault -> on_fault -> resumes */
```

### Building a garbage collector out of the primitives

The paper's centerpiece is the Appel-Ellis-Li real-time incremental garbage collector (the same three authors). The core observation: generational collection must maintain the invariant "every pointer from the young generation into the old generation is accounted for"; the classical way is explicit checks compiled into the program (a write barrier), whereas AEL makes the entire old generation write-protected: when the user program writes an old object, the fault fires, and the user-level handler records the page (into a remembered set), unprotects it, and lets the write proceed. Each page is accounted at most once; afterwards, writing old objects is as fast as an ordinary write. In the same spirit, non-recursive marking slices the object graph page by page and walks each slice with an explicit stack, avoiding deep recursion.

The whole design stands or falls on the cost ledger: handling one fault does useful work proportional to the page size (a 4 KB page is roughly one or two thousand words of scanning), while the operating system's cost of delivering the fault to user mode is independent of page size — and can exceed the computation itself. Hence the paper's refrain: if these primitives are even a little slow, the entire algorithm collapses. Which leads straight to the measurements.

Let us price the barrier more finely. An explicit write barrier costs "a few extra instructions on every pointer write", spread evenly across all writes; a page-protection barrier costs "a few hundred microseconds of stall on each page's first write", concentrated on a few pages. The two cost curves have completely different shapes: the former is a persistent small tax on write-heavy programs; the latter is nearly free for the old generation and heavy for programs that "write everywhere". AEL's wager is built on the generational hypothesis: writes to the old generation are naturally rare, so the page-protection barrier's total bill is smaller. Note as you read how the authors argue feasibility with inequalities of the form "fault count × fault cost < write count × barrier cost" — a contest between mechanisms is, in the end, a contest between cost curves.

### Measurement: the VM-PUP benchmark

The authors built a tiny benchmark, VM-PUP (one full service per millisecond scores 1): measuring "fault into user-mode handler and return" (trap), "protect one page, fault, unprotect" (prot1+trap+unprot), and "protect one hundred pages, then fault them one by one" (protN+trap+unprot). Representative early-1990s numbers (microseconds, rounded):

| Machine / system | trap | prot1+trap+unprot | protN+trap+unprot (per page) |
| --- | --- | --- | --- |
| DEC 3100 / Ultrix | 210 | 393 | 344 |
| Sun 3/60 / SunOS | 760 | 1238 | 1016 |
| Sun 3/60 / Mach 2.5 | 3300 | 2540 | 2200+ |
| i386 / NX/2 | 172 | 302 | 252 |

Three conclusions. First, the same hardware can host a ten-fold spread between operating systems — Ultrix beats Mach by an order of magnitude, proving slowness is not destiny but negligence (Mach's message-forwarding path is too long). Second, the best and worst systems overall also differ by ten times. Third, the authors caught a SunOS 4.0 bug along the way: mprotect did not flush the TLB after changing protection bits. The paper also normalizes: converting time into "how many add instructions could execute instead", one prot+trap+unprot on NX/2 costs about 300 instructions, while the worst Mach costs on the order of ten thousand.

One more number deserves chewing on its own: even on the best system, a single prot1+trap+unprot costs three to five hundred microseconds — about a million times an ordinary write instruction. This ledger dictates the design posture of every algorithm in the paper: faults are a scarce resource to be wholesaled per page, not a daily operation retailed per object. The paper's recurring mantra — "protect in bulk, process in batches, release in one go" — is in essence bargaining with this price list. It still holds today: before building anything that uses faults as fine-grained events, run this multiplication first.

From the measurements the paper reasons backwards to design: the largest cost inside fault handling is the TLB flush and the context switch — which is exactly what protN amortizes; page size is the most important degree of freedom — paging faults wait milliseconds for a disk so bigger pages are better, while these algorithms handle faults entirely inside the CPU with cost proportional to page size, so smaller pages are more flexible. The paper goes on to propose "one machine, two page sizes".

### Comparison with xv6

In the textbook's Chapter 5 (page faults), xv6's answer to all this is essentially "not provided". Fault handling is the kernel's private business; user programs get no interface for changing protection bits; the dirty bit is not readable through any system call; the one respectable application is lazy allocation. This is not laziness but pedagogy: xv6 wants the complete fault-handling path visible in a few hundred lines, so it pulls all the complexity into the kernel. The course then has you build "application-driven virtual memory" with your own hands in the mmap lab — record the interval, catch faults, install content page by page — which is essentially a simplified Appel-Li primitive set, except the handler code runs inside the kernel.

Draw the boundary line clearly: Appel and Li want the handler code in the user program (the handler is part of the application, the kernel merely relays); xv6 and the mmap lab put the handler in the kernel (the application files a request, the kernel cleans up after it). The two placements decide "who gets to innovate": user-mode handling means any application can invent its own page semantics without touching the kernel; kernel-mode handling means every new semantics needs the kernel's approval. The paper's whole indignation is aimed at the price list of the second placement — what it measures is precisely the price of the relay itself.

### Why the vision was never fully adopted

The paper's 1991 prediction was that these primitives would be optimized as a first-class performance problem. Thirty years later, partly true: Linux has mmap/mprotect/sigaction, and added userfaultfd in 2016, formally productizing "deliver the fault to user-mode code" (migration, compaction, and fast snapshots all build on it); databases still use mmap to borrow the kernel's page cache. But the application the paper cared about most — fault-driven garbage collection — lost to a different route in mainstream language runtimes: the compiler inserts an explicit barrier at each write, a few nanoseconds, two orders of magnitude cheaper than a microsecond-scale fault. The reason is not hard to see: the fault path crosses into the kernel, saves state, and may flush the TLB — no amount of tuning makes that faster than one inlined comparison. Fault-driven schemes survive only in niches: when the barrier logic is complicated and writes are extremely skewed, and in page-granular hardware work like persistent memory. The paper's durable legacy is its way of asking: list the kernel's mechanisms as primitives, put a price on each — that is how the application/kernel interface should be audited.

### Following the thread onward

The paper's ending leaves one question open: even with the relay made as fast as possible, the primitives still have to "pass through the kernel". Could an application reach the page-table hardware directly and eliminate the relay altogether? That question is exactly the entry to Lecture 18's Dune — lending privileged instructions safely to user processes via hardware virtualization — and the shared starting point of the mmap lab, userfaultfd, and the later family of kernel-bypass designs. As you read, notice the authors' cost consciousness: they never treat the fault path as a tax to be taken for granted, but price it item by item and ask "where does this money go, and can we avoid paying it?". Carry that cost consciousness into the next five lectures and you will see another flavor of operating systems research: no new mechanism for its own sake — only for a bill worth paying.

### Questions to think about

- Which of the six primitives has Unix provided continuously to this day? Which one does userfaultfd finally fill in?
- Why must prot1 and protN be distinguished? Give an example of a "protect in bulk, unprotect one by one" algorithm.
- AEL write-protects the entire old generation; why does each page fault at most once? Explain why writing young-generation objects never triggers the barrier.
- The useful work of fault handling is proportional to page size while the system overhead is not. Derive: what does halving the page size do to total cost?
- SunOS 4.0's mprotect did not flush the TLB — why would this family of algorithms be bitten by that bug immediately?
- Why did compiler-inserted write barriers eventually beat fault-driven ones? Under what conditions would the scales tip back?
- xv6 refuses these primitives to user programs: what does it lose, what does it gain? In the mmap lab, which layer separates your fault handler from AEL's user-level one?
