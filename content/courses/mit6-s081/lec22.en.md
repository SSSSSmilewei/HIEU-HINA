> This page was written by the Haina Association (INAA) based on the MIT 6.1810 (Fall 2024) course materials and the papers cited herein, for in-site bilingual teaching; the course and the papers are copyrighted by MIT and their original authors, and are used for non-commercial study within our school only.

## Lecture 22: Multi-Core Scalability and RCU (Paper Reading)

The final lecture returns to the course's default mechanism: locks. On a multicore machine the kernel is naturally parallel — different processes' system calls are usually independent — but the kernel's shared data structures (allocators, scheduler, block cache, inode cache) eat the parallelism, with several CPUs spinning in acquire(). Production kernels spend enormous effort eliminating these bottlenecks; this lecture reads the most successful trick: RCU (Read-Copy Update), the lock-free read primitive used all over Linux. Its domain has a clear boundary — read-mostly shared data — but inside that boundary it is close to magic: readers take no lock and write no shared state, at a cost approaching an ordinary memory read; writers pay with copying, publishing, and waiting out a "grace period". Read against the xv6 textbook, which collapses every lock into one spinlock, you will see clearly that "a lock is not a synonym for data protection but a family of tools chosen to fit the shape of contention".

### Paper information

| Item | Content |
| --- | --- |
| Paper | RCU Usage In the Linux Kernel: One Decade Later |
| Authors | Paul E. McKenney (IBM Linux Technology Center), Silas Boyd-Wickizer (MIT CSAIL), Jonathan Walpole (Portland State University) |
| Year and venue | 2013, USENIX Annual Technical Conference |
| Place in the course | Lecture 22 (the last): multi-core scalability and RCU |
| How to read | Section 2 gives requirements, Section 3 the API and design, Section 4 the common usage patterns — Section 4 is the heart; read it alongside the lecture notes' analysis of why read/write locks fail, to see what RCU is rescuing |

### A section-by-section guide to the paper

The paper is written requirements-first: it lays out what production kernels demand of a synchronization mechanism (extremely fast readers, tolerably slow writers, reader/writer concurrency, no deadlock or priority trouble), then presents the API and implementation, and validates with a decade of Linux usage — most kernel subsystems use RCU, nearly always citing read-side scalability. The through-line to hold: the paper invents no new theory; it engineers a set of "rules plus mechanisms" to the utmost. What you should learn is which concrete failure each rule prevents (torn reads, dangling pointers, compiler reordering), and why the combination happens to work precisely for read-mostly data. The Section 4 patterns (delayed reclamation, publish-subscribe, existence guarantees) deserve to be mapped one by one onto kernel data structures you have written.

### Background: why the read/write lock loses

First see how the "naive improvement" fails. xv6 guards every shared list with one spinlock, excluding readers from each other. The natural next step is a read/write lock: readers take the read lock, writers the write lock, and reads proceed in parallel. A simplified implementation holds one shared counter n: n=0 unlocked, n=-1 held by a writer, n>0 held by n readers.

```c
struct rwlock { int n; };
// r_lock: readers
while (1) {
  x = l->n;
  if (x < 0) continue;          // a writer holds it
  if (CAS(&l->n, x, x + 1)) return;
}
// w_lock: writers
while (1)
  if (CAS(&l->n, 0, -1)) return;
```

The trouble is CAS (compare-and-swap) itself: an atomic instruction, it executes on one core at a time. N cores call r_lock together, each reads n==0, each issues a CAS — one wins, the rest fail and retry; a round admits one reader, so N readers need O(N) rounds and O(N²) bus-grade atomic operations — while the protected read itself might take a few dozen cycles (the data sits in each core's cache). Adding insult, more cores means slower: double the cores and CAS contention quadruples — scalability running backwards. The root cause in one sentence: a read lock, whatever its name, performs writes to shared memory; on a multicore, writing a word everyone reads drags in every cache line and the bus (Lecture 21's "cache-line ping-pong" as a performance disease rather than a security hole). Conclusion: to read fast, a reader must not write one line of shared memory.

Why does the kernel hold so much read-mostly data? Lay the hot paths out: every system call walks the process's open-file table, every packet walks the routing table and socket matching, every block I/O searches the block cache, every interrupt looks up its registered handlers — all of these are reads, while the modifications to those tables (opening and closing files, adding routes, registering handlers) are far sparser. xv6 meets this shape with one big lock — harmless at low core counts, but as cores grow the hot paths queue up for the same key. RCU is made precisely for this "lookup vastly outnumbers update" shape; before reading its list of mechanisms, fix this "load shape" in mind — it is the reason behind every design decision that follows.

### The three rules of RCU

Rule one: writers do not modify in place — they build a copy and publish it with a single "committing write". To change the string in list element E2, the writer allocates a new element, fills its contents, wires its next, and only then swings E1->next to it in one pointer write. That write is the commit point: before it readers see the old version, after it the new — never a half-updated string. RCU fits structures whose whole change can be committed by one pointer write — lists and trees qualify. The prerequisite is that aligned 64-bit loads and stores are atomic (true on modern 64-bit CPUs), so a reader never sees a pointer of half-old, half-new bits.

Rule two: memory barriers pin the order. Both the compiler and the CPU reorder: if the content-filling writes slipped after the publishing write, the commit point would leak. The writer places a barrier before publishing (rcu_assign_pointer), the reader before dereferencing (rcu_dereference), nailing the order down.

Rule three: the grace period delays reclamation. The hard case is deletion: after the writer unlinks an element, a reader on another core may still hold its pointer and be strolling through it. Freeing immediately is use-after-free — the memory may already be reallocated and overwritten. RCU's convention: a reader must not hold an RCU pointer across a context switch (the programmer is on honor system); hence "every CPU has passed through one context switch" proves all pre-existing readers have exited. The writer waits out that grace period and only then frees — and even the waiting is engineered to near-zero cost (next section).

```c
// writer: replace the first element of an RCU list
acquire(&lock);
e = alloc();
e->x   = ...;                   // 1. fully prepare the copy
e->next = head->next;
rcu_assign_pointer(&head, e);   // 2. single committing write
release(&lock);
synchronize_rcu();              // 3. wait out the grace period
free(head_old);                 // 4. now safe to free
```

### Interface and implementation: readers free, writers queue

Linux's read-side interface is an empty pair of shells: rcu_read_lock() / rcu_read_unlock(). Lock is in the name, but no locking happens — they merely forbid preemption on this CPU (disabling the timer interrupts that would trigger it), since "a context switch has occurred" is precisely the grace-period criterion; incidentally they serve as documentation marking "RCU pointers held in this region are valid". Together with rcu_dereference(p): the compiler evaluates the pointer expression exactly once, and a read-side barrier is inserted. The total read-side cost approaches zero — the point of the paper's Figure 2: against read/write locks' hundreds or thousands of cycles (the upper curve of Figure 8), an RCU reader barely notices the mechanism — and reads proceed concurrently with writes, deadlock-free by construction (readers lock nothing, so no lock cycles).

The write side offers synchronize_rcu() (returns only after a grace period, potentially milliseconds) and call_rcu(f, x) (queues the callback on this core's list and returns immediately; f(x) runs in batch after the grace period). The classic grace-period implementation (McKenney–Slingwine) is elegant in its batching: each core keeps a count of its own context switches; a writer records all cores' counts and thereafter each core, on each context switch, glances at the others' counts — all changed means the grace period has passed, and the whole batch of waiters wakes. Inter-core communication happens only at switches, and one communication settles every outstanding synchronize_rcu(). The FAQ carries a question worth memorizing: could the wait be made precise, waiting only for the cores actually reading? It could — but precision requires readers to write state to shared memory, the very class of writes RCU exists to eliminate. Rather wait coarse than charge the readers: that is RCU's temperament.

### Two real use cases

Section 4's patterns are best digested through two examples. The first is unregistering an NMI (non-maskable interrupt) handler: NMIs serve profiling and watchdogs and arrive often; registration is rare — classic read-mostly. Unregister removes the handler from the list (future interrupts stop seeing it), then synchronize_rcu() waits out any core still executing it (a core must context-switch before leaving the interrupt), and only then frees its memory. The beauty: NMIs cannot even be disabled, so spinlocks cannot keep them out — here RCU is not just faster; it is the only workable tool. The second is IP options: socket options are copied into every outgoing packet, and the send path (udp_sendmsg) reads them locklessly; setsockopt publishes a fresh copy and defers freeing the old one with call_rcu(kfree, old). Both examples share the same three-line safety argument: the copy is prepared before publication, barriers order the writes, and reclamation waits for existing readers to exit. Note that readers may see stale data — a packet flies with one-second-old options, harmless here; in a strong-consistency setting (database transactions, say) it would not stand — that is the applicability boundary.

### The price list and its boundary

Read RCU as a price list. Read side: nearly free, scalable, deadlock-proof. Write side: locking, copying, publishing, and a grace-period wait of possibly milliseconds; once writes grow frequent the bill sours fast (call_rcu lists can eat memory), so it pays off only when "reads vastly outnumber writes, or writes are not time-sensitive". Structural requirement: the change must commit with a single pointer write — doubly linked lists scanned from both ends, or data that must be updated in place, do not fit. Semantic price: readers can see old values; code must not carry an RCU pointer across sleep/yield (relaxable, but only with extra machinery). Engineering price: the FAQ says flatly that RCU may be more bug-prone than locking — one missed barrier or bent rule means silent corruption, and the kernel keeps a dedicated RCU patch review checklist. The last boundary is user space: grace periods rely on the kernel's visibility into context switches; a user process cannot see core switches, so porting RCU needs a different criterion.

### The life of one grace period

Walk the full deletion of one element along a timeline, from the vantage of all three participants. t=0: the writer on core A unlinks the element, publishes the new head, and calls synchronize_rcu() to sleep. t=1: a reader on core B still holds the old element's pointer and is reading its fields — what it reads is self-consistent (the copy was never modified in place); only the chain is "out of date" for an instant. t=2: core B finishes, exits its read-side critical section, and is then preempted by the timer interrupt — its context-switch count ticks up by one. t=3: a process on core C that never touched the list also context-switches once — the grace period does not care "who read"; it accepts only the coarse criterion "every core has switched". t=4: at some switching point, the cores notice that all their peers' counts have changed, and the whole batch of backlogged writers on core A wakes. t=5: the writer frees the old element. Through it all, the reader never wrote one line of shared memory, and the writer performed one pointer write and one sleep; the only "cost" is that between deletion and reclamation the old memory must stay alive. That irrelevant process at t=3 also contributes to the criterion — "rather wait coarse than charge the readers" as seen on a timeline: the coarse criterion concentrates the cost on the writer side, and batch settlement then spreads that cost over all simultaneously waiting writers.

### Three common misreadings

First, "RCU is lock-free synchronization". Not accurate: writers still exclude each other with spinlocks, and the write path is full of locks and barriers; what RCU removes is the read side only, and the removal pays only for read-mostly data. Second, "RCU is just garbage collection". The paper labels the IP-options example "reference counting" though no count exists anywhere — the course FAQ corrects that "delayed reclamation" is the better name; but the difference from a real GC matters: a GC is backed by the runtime and transparent to the program, while RCU is a set of rules the programmer must keep (never carry a pointer across a context switch), with no runtime checking — breaking them yields only silent bugs. Third, "reads are free, so use RCU everywhere". The free read side rests on three premises: the change commits with one pointer write, writes are rare enough, and stale values are harmless — fail any one and the bill flips to the other column. Deciding whether to use RCU means checking these three questions one by one, not being smitten by the two characters "lock-free".

### Comparison with xv6

xv6's bcache is one global lock guarding the whole bucket array — on a few dozen cores it is the textbook specimen of this lecture's disease. The lock lab has you split it into a lock per hash bucket, thinning contention — the "divide and rule" route outside the paper; kalloc partitioned per core and statistics counters kept per core and summed are variations on the same idea. RCU is the complementary route: partitioned locks suit data with plenty of writes, RCU suits data where reads dominate, and "share nothing" is always the first choice. One sentence for seqlock (sequence lock), Linux's other read-side optimization: readers read entirely locklessly and check a version number before and after, retrying if it changed; it prevents torn reads but not dangling reclamation — seqlock and RCU each own one quadrant. Having finished the lock lab, come back to this paper and you will hold a full map of "which key opens which lock".

### Questions to think about

- In cache-coherence terms, explain why N cores CAS-ing the same word simultaneously is O(N²). What exactly does a read lock "write"?
- Why must the committing write be a single pointer write? What goes wrong publishing two pointers?
- Why does "readers must not hold an RCU pointer across a context switch" make the grace period sound? What enforces this convention?
- synchronize_rcu() waits only for read critical sections started before the call — why is a reader starting during the wait safe? Write the timing argument.
- Which writers suit synchronize_rcu() and which call_rcu()? What happens to an ever-growing call_rcu list?
- Why not make the grace period "precise, waiting only for cores actually reading"? Which performance promise of RCU would that precision break?
- In the NMI example, why does a spinlock not work while RCU does? Does the same argument survive for soft interrupts (which can be disabled)?
- bcache goes from one lock to per-bucket locks to RCU — what does each step fix and what does it leave? Which step buys xv6 the most?
- seqlock versus RCU: which failure does each prevent? Why is seqlock right for counters and RCU for lists?
- The coarse criterion (every core has switched) versus the precise one (only cores actually reading): whose account does each charge? How does batched waking amortize the grace period's cost?
- Why does the grace-period implementation (per-core counts, a glance at each switch) happen to require readers to write no shared variable? What would be missing if you transplanted the criterion into a user-space process?
- When is "reading stale data" unacceptable? Give a kernel example and say what should replace RCU there.
