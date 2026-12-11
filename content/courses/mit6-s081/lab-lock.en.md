> This page was written by the HINA Association based on the official MIT 6.1810 Fall 2024 lab handouts (pdos.csail.mit.edu/6.828/2024/labs/) for bilingual on-campus teaching; the lab content is copyrighted by the MIT course staff and is for on-campus, non-commercial learning use only.

## Lab 7: Parallelism and Locks — Per-CPU kalloc Freelists and Hash-Bucket bcache

On multi-core machines, poor parallelism usually shows up as lock contention: cores queue up for the same lock and nobody runs fast. This lab practices contention reduction on two xv6 hot spots: the kalloc memory allocator's free list is split per CPU (one list each, stealing when empty), and the disk block cache bcache's global list becomes hash buckets (one lock per bucket). The two halves are independent—you can build and pass them separately. This lab is not auto-graded on this site; you need to run the real xv6 kernel under QEMU locally.

### Lab Goal and Background

Each xv6 spinlock keeps two counters: the number of times acquire's spin loop tried and failed to set the lock (#test-and-set), and the total calls to acquire (#acquire()). The former is a rough contention measure—how often cores spun in vain on the lock. kalloctest and bcachetest manufacture contention on the kmem and bcache locks respectively and print these counters; the lab asks you to push them toward zero without changing the external semantics of the allocator and the cache (allocations still succeed, cache hits still hit, at most one cached copy per block, still exactly NBUF buffers).

The recipe is "split the data structure, split the locks": kalloc's disease is one global free list with one lock, so give each core its own list and lock that stay out of each other's way, and steal pages from another core's list when yours runs dry—stealing still contends, but should be rare. bcache's disease is similar, except buffers are genuinely shared (unlike memory pages, which can be partitioned per core), so hash blocks into buckets by block number with one lock per bucket; the pain is that "lookup hit" and "pick a buffer to replace" are hard to do atomically, and moving a buffer across buckets during replacement means holding two bucket locks, with deadlock waiting. The course also requires every new lock's name to start with kmem or bcache respectively—the tests find locks by name.

Now look at the measurement itself: the lab branch's acquire() (kernel/spinlock.c) grabs the lock with an atomic-exchange instruction in a loop—when another core holds the lock the swap fails and it retries, each failure bumping a counter the course calls #test-and-set (named after the amoswap instruction), while #acquire() counts total entries. Their ratio (spins per entry) is the contention intensity. kalloctest/bcachetest read these two columns for kmem, bcache, and the top five contended locks through a system call; the sum of kmem and bcache's #test-and-set is the tot the tests report—the goal is to drive tot down, not merely to keep the program from crashing.

### Prerequisites

Read the material before touching code; site lecture notes map to the official textbook as follows:

- Chapter 6, "Locking" (site book-07, Lecture 10): spinlocks, deadlock and lock ordering, parallel patterns.
- Section 3.5, "Code: Physical memory allocator", and Sections 8.1–8.3, the buffer cache layer, plus the corresponding code.
- Source: kernel/kalloc.c (kmem, kinit, freerange, kalloc, kfree), kernel/bio.c (bcache, bget, brelse, the LRU list of struct buf), kernel/spinlock.c (acquire, release, push_off/pop_off), kernel/param.h (NCPU, NBUF), kernel/proc.c (the constraints on using cpuid).
- user/kalloctest.c and user/bcachetest.c (shipped with this branch—read how the tests measure first).

### Preparation

The official course packs all nine labs as nine branches of one repository; this lab uses the lock branch:

```bash
git fetch
git checkout lock
make clean
make qemu
```

First run kalloctest and bcachetest once each inside xv6 to record the baseline: kmem's single lock racks up eighty-thousand-plus #test-and-set, and bcache goes five digits too. Two disciplines: first, contention must be measured on a quiet multi-core machine (dedicated laptop, plugged in, background compiles and browsers closed)—otherwise the counters are pure noise, as the course explicitly warns; second, re-run both tests after every change and let the tot number speak. Start with make grade and read the list.

### Task Breakdown

#### Subtask 1: kalloc — one free list per CPU

Rework kernel/kalloc.c; the key points:

- Replace the single global struct kmem with a kmems[NCPU] array (NCPU in kernel/param.h), one freelist and one lock per core; every lock name starts with kmem (pass the name at initlock—naming them all kmem is fine).
- In kinit(), follow the course's hint: freerange() gives all free pages to "the core that happens to run kinit"; the other cores' lists start empty.
- kalloc() wraps cpuid() with push_off()/pop_off()—cpuid() is only trustworthy with interrupts off, since the process may be migrated at any moment—then pops a page from its own list; when its own list is empty, steal from another core's list: take that core's lock, pull a batch (how much is your call: small steals mean frequent stealing, big steals mean one big contention), add them to your own list, and allocate.
- kfree() likewise disables interrupts, finds the right core, and pushes onto that core's list. If you ever hold multiple steal locks, take them in a fixed order (by core number) or trylock and move on, to avoid mutual-steal deadlock.
- kalloctest's three tests divide the labor: test1 has three processes repeatedly growing and shrinking their address spaces and requires the kmem/bcache #test-and-set sum to be 0; test2 checks that the total free-page count is preserved (all memory still allocatable); test3 measures kmem/bcache contention after a long run and demands it stay below a threshold (the pre-change baseline fails with numbers like FAIL m 11720 n 28002). A trimmed baseline before the change:

```text
$ kalloctest
start test1
test1 results:
--- lock kmem/bcache stats
lock: kmem: #test-and-set 83375 #acquire() 433015
lock: bcache: #test-and-set 0 #acquire() 1260
--- top 5 contended locks:
lock: kmem: #test-and-set 83375 #acquire() 433015
...
tot= 83375
test1 FAIL
```

Acceptance: all three kalloctest tests OK; usertests sbrkmuch can still allocate all of memory (usertests -q must also be green); the kalloctest item in make grade passes. To check yourself for data races, run kalloctest under make KCSAN=1 qemu—xv6's built-in race detector prints two backtraces, which you translate with addr2line; it slows the system a lot, so never run usertests with it.

#### Subtask 2: bcache — hash buckets, one lock per bucket

Rework kernel/bio.c; the course's plan and boundaries:

- Hash blocks into buckets by block number (a prime count, 13 works well), one lock and one linked list per bucket; delete the global bcache list (the bcache.head machinery) and LRU—the course explicitly says any refcnt==0 buffer is a legal replacement, no least-recently-used bookkeeping needed. brelse() therefore no longer touches any global lock.
- A fixed bucket count is fine; no dynamic resizing required; the hash is just block number modulo the bucket count.
- "Find the block in the cache" and "pick an unused buf on a miss" are hard to do atomically: the course allows releasing the locks and starting over, or serializing the "pick an unused buf" step under a single lock; the invariant to hold is—at most one cached copy of each block at any time, and still exactly NBUF (30) buffers. Adding buffers is forbidden.
- On replacement a struct buf moves from the old bucket to the new one: you hold two bucket locks at once, so acquire them in a fixed order (say, by bucket index) to avoid deadlock; especially when the old and new blocks hash to the same bucket, never take the same lock twice.
- Some contention is officially excusable: two processes using the same block number, two concurrent misses hunting for a replacement, or hash collisions—collisions can be tamed by adjusting the bucket count. bcachetest's test0 probes contention-free lookup; test1 uses more distinct blocks than there are buffers and exercises many file-system paths; test2/test3 pile on. A trimmed test0 output after the change (tot must be 0; the official bar is that the #test-and-set sum over all bcache locks is ideally 0, and below 500 passes):

```text
$ bcachetest
start test0
test0 results:
--- lock kmem/bcache stats
lock: bcache.bucket: #test-and-set 0 #acquire() 6229
...
--- top 5 contended locks:
...
tot= 0
test0: OK
```

Acceptance: all four bcachetest tests OK; usertests -q green; the bcachetest item in make grade passes.

### Grading and Submission

The grading script grade-lab-lock checks the following in order (point details are up to Gradescope; for MIT students the final grade is the online one):

| Test | What it checks |
| --- | --- |
| kalloctest test1 | the #test-and-set sum over kmem locks is 0 |
| kalloctest test2 | the free-page total is conserved; all memory allocatable |
| kalloctest test3 | kmem/bcache contention stays below the threshold after a long run |
| bcachetest test0 | the contention sum over bcache locks is 0 (below 500 acceptable) |
| bcachetest test1–test3 | correctness under replacement, over-capacity blocks, and file-system paths |
| usertests sbrkmuch and usertests -q | regression: allocator and cache semantics unchanged |
| time.txt | one integer: hours spent |

The submission flow matches the official one: commit your changes (git add the specific files, never add -A), write time.txt, then:

```bash
make grade      # full local self-check until every test is OK
git commit -am "my solution for lab lock"
make zipball    # produces lab.zip (MIT students upload to Gradescope)
```

Association members do not submit to Gradescope; just keep the full make grade output. The official challenges: bring true LRU back, or make cache lookup lock-free with gcc's __sync_* primitives.

### Common Pitfalls and Debugging Tips

- Lock names not starting with kmem/bcache: the tests filter statistics by name prefix, so your locks are simply not counted—beware the "fake pass" where tot stays 0; some designs fail outright because the test cannot find the locks.
- Calling cpuid() with interrupts on: the process migrates to another core and operations meant for core A's list land on core B, corrupting the structures on the spot; push_off/pop_off must wrap the whole "get the core number and operate" region in pairs.
- Unordered lock-taking while stealing: two cores steal from each other and deadlock; take locks in ascending core order, or trylock and move to the next candidate.
- Only the boot core has pages after freerange: the other cores' first kalloc immediately takes the steal path; polish that path first, and debug single-core with make CPUS=1 qemu.
- Steal granularity: stealing one page at a time means constantly grabbing others' locks; stealing half means your list empties faster; the course only asks that stealing be infrequent—let test3 data decide.
- kalloc/kfree forgetting the interrupt discipline: interrupt handlers also touch the allocator, and both counters and lists corrupt.
- A non-prime bucket count: block numbers with regularity skew the distribution and one bucket lock's contention explodes; a small prime like 13 suffices.
- Lookup and replacement not atomic: two processes miss on the same block number concurrently and two cached copies appear—violating the invariant and desynchronizing later disk reads; the course allows serializing the "find an unused buf" step, or releasing the locks and re-searching.
- Same-bucket replacement deadlock: you take the old bucket lock then the "new" bucket lock, but the new bucket is the old one, and acquiring the same lock twice panics in acquire; special-case the same-bucket move.
- brelse still grabbing the global lock: free contention; once the global list is gone, brelse touches at most the bucket lock.
- Itching to add LRU: the course explicitly does not need it—any refcnt==0 buffer is legal; more complexity, more bugs.
- Enlarging NBUF to dodge the test: the rules say there must be exactly NBUF buffers.
- The two backtraces a KCSAN report prints need addr2line -e kernel/kernel to read; KCSAN is glacial—only run kalloctest/bcachetest under it.
- A noisy machine makes every number noise: close background jobs, plug in, own the machine, or you will spend the day tuning noise.
- Recommended bcache route: first implement bucket locks but temporarily keep the global lock at the top of bget for serialization, confirm correctness, then remove the global lock and face the concurrency—one risk class at a time.
- Read test2's page-count line carefully: total free number of pages: 32497 (out of 32768) is the official sample; lose pages between per-CPU lists and the total shrinks and test2 FAILs—page loss is the easiest mistake while splitting the lists.
- Unbalanced push_off/pop_off: every early-return branch in kalloc must settle the interrupt-disable books, or interrupts stay off and the whole machine freezes; count the return paths one by one.
- bcachetest test1 uses more distinct blocks than there are buffers: it deliberately forces the miss/replacement path, where bucket-lock ordering and find-an-unused-buf serialization bugs usually surface—do not pack up after test0 passes.
