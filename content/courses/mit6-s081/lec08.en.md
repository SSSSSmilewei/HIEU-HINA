> This page was written by the Haina Association (INAA) based on the MIT 6.1810 (Fall 2024) course materials and the papers cited herein, for in-site bilingual teaching; the course and the papers are copyrighted by MIT and their original authors, and are used for non-commercial study within our school only.

## Lecture 8: Lab Q&A (Optional)

This page is not a translation of the official Q&A; it is a debugging map that organizes the mistakes students repeatedly make in the 6.S081 labs, lab by lab, in the form "symptom → cause → check". How to use it: find the entry that resembles your symptom, check your code against the cause, and verify with the check. It does not replace debugging the bug yourself — on the contrary, every check requires you to reproduce and confirm with your own hands. This page deliberately omits "reference-solution code": the point of the labs is to arrive at the answer yourself; copying a solution in hands in one assignment and forfeits the whole operating system workout.

The entries here are compiled from the public lab handouts, course Q&A records, and the crash reports of past students; the symptoms are written concretely so that you can match yourself into them rather than memorize them. Each lab's official statement (the in-site lab guide) remains the single normative source; where this page conflicts with it, the official handout wins. "Optional" means: come back when you hit a pit, no need to read it end to end; it pairs best with the C lecture (Lecture 2) and the assembly-and-gdb lecture (Lecture 6).

### First set up your tools: qemu and gdb

Before debugging, make sure you can run this loop smoothly. The commands do not fix bugs by themselves, but they decide whether "seeing the symptom to locating the cause" takes you minutes or hours.

```bash
make qemu        # build and boot the kernel inside qemu
make qemu-gdb    # boot with a gdb stub, then: gdb-multiarch kernel
make grade       # build user programs and run all lab tests
make clean       # start over from a clean tree
```

In the qemu window, press `Ctrl-p` and then `p` to print the process table: each process's PID, state, and name — questions like "is my process still alive" or "where is it stuck" are answered at a glance. On the gdb side the workhorses are `break`, `bt`, `p`, `x`, and `info reg`, as rehearsed in Lecture 6. Put the two windows side by side; that is your standard working posture for the whole semester.

On the gdb side, here are the most useful commands as a quick reference to consult while debugging:

| Command | Effect |
| --- | --- |
| `b file:line` | break at a source line |
| `bt` | print the call chain along the frame list |
| `p expr` | evaluate and print |
| `x/4xg addr` | inspect memory in hexadecimal |
| `info reg` | print all registers |
| `c` / `si` / `ni` | continue / step one instruction / step over calls |

### Reading clues out of scause

When the kernel dies, don't rush to rebuild: the scause register is the incident report — it tells you whether the trap was a system call, a timer interrupt, or one of the page-fault kinds. The most common xv6 values are below; matching them up saves half the blind printfs:

| scause | Meaning | Where it typically shows up |
| --- | --- | --- |
| 8 | ecall from user mode (entering a system call) | the syscall lab's entry path |
| 5 | supervisor timer interrupt | scheduling, the alarm lab |
| 13 | load page fault | page-fault handling, copyin boundaries |
| 15 | store page fault | writing read-only pages: COW, mmap permissions |

The companion move: panic messages usually carry the faulting virtual address (the value of stval); convert it to binary to see which page and which region it falls in, then classify with scause, and most "mysterious crashes" shrink at this step into "which page, which kind of access".

### Three rules that span all the labs

Before entering the specific labs, three rules come first. They are written in every lab handout, but almost everyone has to hit them once personally:

- **Do not modify the user-space tests or the grading scripts.** Your score is whatever make grade says; editing tests to "look better" is cheating by any definition, and the course draws this as a hard red line. When the test says you are wrong and you believe you are right, 90% of the time the test is right — for the remaining 10% ask on the course forum, don't touch the test.
- **Strip every debug printf before submitting.** Grading compares output byte for byte; one extra printed line turns everything red. The disciplined approach is a single switch for your debug macro, flipped off before the final submission.
- **Assume your code will be called concurrently.** The final section of most lab handouts states that your implementation must handle concurrent invocations. Write every kernel path as if two CPUs walk in simultaneously; that requirement is unchanged from util to mmap.

### Lab 1 (util): the two ends of a pipe

util is the first lab, and nearly every stuck point involves pipes. Three things to check line by line:

- **Symptom: primes freezes after some prime and prints nothing.** The cause is almost always the same: some level's read end is waiting for the "writers closed" EOF (`read` returning 0), while some ancestor process still holds a write end open. The pipe rule is "read sees EOF only when every write end is closed"; as long as one survives, `read` waits forever. Check: in each level's loop, is the write end `close`d after reading? Did the parent close its own write end after the first fork? Use Ctrl-p p to see whether every process is sitting in the sleep state.
- **Symptom: duplicate numbers in the output, or numbers right but order wrong.** Cause: the return value of `read` is unchecked. `read` returning 0 means EOF and should exit the loop; mistaking "read 0" for "read the value zero" (or vice versa) breaks the sieve's recursion. Check: print the return value of `read` after each number and walk the exit condition by hand.
- **Symptom: find or xargs never exits, or the shell behaves oddly.** Cause: forked children are never reaped. Every parent path that calls `fork` must remember to `wait`; `wait` returning `-1` means no children are left to wait for, which is also the loop's exit signal. Check: look for zombie processes piling up in Ctrl-p p; a zombie that never exits usually means the parent exited before waiting.

### Lab 2 (syscall): the registration chain and the argument boundary

syscall lab bugs fall into two classes: the chain is not wired up, and the arguments are fetched wrong.

- **Symptom: calling the new system call does nothing, or panics with `unknown sys call`.** Cause: a system call must be registered as one continuous chain across several files: the user-side entry in `usys.S`, the number in `syscall.h`, the function pointer table in `syscall.c`, and the implementation in `sysproc.c`. Miss one link and the kernel cannot find your number after ecall. Check: grep the new call's name across the whole `kernel/` tree and count how many files it appears in; then add a printf as the first line of your implementation to see how far execution gets.
- **Symptom: after trace, forked children print nothing.** Cause: the mask is a property of the process. `fork` and `exec` must carry it over, or the children's calls stop being traced. Look at `struct proc` in `proc.h` and think about where the field belongs and which two paths must copy it. Check: write a user program that forks right after trace and see whether the child's and grandchild's calls are printed.
- **Symptom: a user-supplied pointer crashes the kernel (panic or garbage reads).** Cause: the kernel must never dereference a user pointer directly. Addresses arriving through system calls must travel via `copyin`/`copyout` or the argument-fetching helpers — those are the functions that check bounds. Any `p->field`-style access of a user address is a time bomb. Check: deliberately pass a wild pointer (say, 0); a correct implementation returns `-1` rather than panicking.

### Lab 3 (pgtbl): recursion levels and page boundaries

Two high-frequency bug families in the page-table lab: printing it wrong, and mis-handling per-page access.

- **Symptom: vmprint's row count, indentation, or order doesn't match.** Cause: the three-level walk must go "all the way down": stop at invalid PTEs, print at leaf tables, and make indentation mirror recursion depth. A common error is failing to distinguish middle levels from leaf levels, or recursing through invalid PTEs. Check: first hand-compute how many lines a process with a few pages should print, compare, or break on `vmprint` in gdb and watch level by level.
- **Symptom: copyin panics occasionally, or only the first half of the data is right.** Cause: user addresses are not necessarily page-aligned and do not respect page boundaries. When slicing the user range into per-page chunks, use `PGROUNDDOWN`/`PGROUNDUP` to compute the usable interval within each page and loop until done. Code that handles only "the first page" fails as soon as the in-page offset is large or the length crosses a boundary. Check: build a user buffer straddling two pages; read the scause value to classify the fault.

### Lab 4 (traps): complete saved state and sret

- **Symptom: backtrace prints two addresses in a loop forever, or prints garbage addresses.** Cause: the frame chain is walked wrong. The standard recipe: 8 bytes below the frame pointer lies the return address, 16 bytes below lies the caller's frame pointer; update the frame pointer each step, and stop when it leaves the current kernel stack's page range. Forgetting to advance the frame pointer gives an infinite loop; an inverted boundary test prints too much or too little. Check: run gdb's `bt` on the same kernel stack and compare its address sequence with yours — the first frame that disagrees is where the bug is.
- **Symptom: in the alarm lab the user program crashes randomly and variables change randomly.** Cause: a timer interrupt interrupts "any instruction", with user registers in any intermediate state. When the handler returns, the interrupted state must match the pre-interrupt state bit for bit — which registers to save, where, and when to restore must be symmetric. Saving only "the ones my handler uses" is guaranteed wrong, because the handler cannot know whose computation it interrupted. Check: write a user program that packs many variables into registers and verifies them, and triggers alarm repeatedly; print the save area and compare with the pre-trigger values one by one.
- **A reminder on sret semantics.** Returning to user mode from a system call relies on the sret at the end of the trampoline, which moves sepc back into pc. If your experiment modifies the trap return path, any register write before the sret is left visible to user code — many "spooky" crashes in this lab trace back to treating sret as an ordinary function return.

### Lab 5 (cow): who owns the reference count

- **Symptom: cowtest passes single-threaded, but panics `freeing free block` or corrupts counts under multi-process load.** Cause: the reference count is a property of the physical page, not of a process — it must live somewhere all CPUs can safely access, and reads and writes of it must be mutually exclusive with the whole kalloc/kfree path under a lock. Putting the count inside a process's own structure, or leaving "check whether the count hit zero" and "free the page" unguarded, breaks under concurrency. Check: run cowtest and usertests repeatedly and see whether the panic always lands in the same function; raise the CPU count in the Makefile and race conditions surface faster.
- **Symptom: after some fork, the memory books don't balance — free pages grow or shrink.** Cause: one of the three copy-on-write steps — allocate the page, copy the contents, rewrite the mapping — was skipped or duplicated. Check: print the number of free pages before and after each fork and compare with what you compute by hand.

### Lab 6 (net): the interrupt context never sleeps

- **Symptom: it freezes after the first packet, or panics about sleeping while holding a lock.** Cause: the interrupt context is not a process. It cannot sleep, and it cannot call anything that might sleep — and `kalloc`, `bread`, and friends all sleep. The correct division of labor: in the interrupt (or polling) path, do only "move the packet from the DMA ring into the socket buffer", then wake the waiting process and leave the heavy lifting to process context. Check: walk every call on your packet-receive path and ask "can this sleep?"; the function named in the panic message is your lead.
- **Symptom: no packets arrive at all.** Cause: the e1000's RX and TX rings are queues shared between hardware and kernel; after software finishes with a buffer it must write the new tail index back to the hardware register, or the hardware thinks the queue is still full. Forget the write-back and the ring never moves. Check: print the ring indices and the hardware register step by step and confirm the index advances after each packet.

### Lab 7 (lock): granularity is the grade

- **Symptom: kalloctest's score doesn't budge; lock contention is unchanged.** Cause: after replacing one lock with several, the hot path still touches a single lock — the split did nothing. The allocator lab wants free lists split per CPU with their own locks; the buffer cache wants buckets keyed by block number. Check: read the per-lock contention statistics printed by kalloctest, find your hottest lock name, then ask: inside its protected region, is there a part that could move to another lock?
- **Symptom: bcachetest deadlocks.** Cause: once buckets exist, "evicting a free block" may cross buckets; if bucket locks are ever acquired in different orders, two CPUs holding one lock each will wedge. The common safety rule: one CPU holds at most one bucket lock at any moment. Check: attach gdb when it deadlocks and see which acquire each CPU is spinning on — the lock order will be plain.

### Lab 8 (fs): the disk format is frozen

- **Symptom: writing a file fails past a certain size, or reads back garbage.** Cause: enlarging files means adding indirection levels, and the number of block-mapping slots in `struct inode`/`struct dinode` is part of the on-disk format — how many slots you declare and how you split them decides your maximum file size. When you change that array, `bmap`, `itruncate`, and everything else that reads the disk format must change in sync; miss one and you "read garbage". Check: first compute the theoretical maximum file size with your new level of indirection, then push a file to the boundary and `stat` it before and after; then run make grade's bigfile test.
- **Symptom: symlinks behave oddly (loops forever, or doesn't follow when it should).** Cause: path resolution's "follow or not, and how deep" must match the open flag's semantics; whether O_NOFOLLOW applies only to the last component or to every component is the core design decision of this exercise. Check: build both a "link to a link" and a "link to itself" case and confirm your behavior matches the semantics you wrote down when designing.

### Lab 9 (mmap) preview: step on the mines early

mmap is the last lab; the shape of the solution is "record the mapping, let page faults do the work", and the mines are all at the boundaries:

- **Symptom: the first read or write after mmap panics or reads garbage.** Cause: the mapping allocates nothing up front; the real work happens in the page-fault path. The fault handler must first decide "which registered mapping does this address belong to", then read the file's corresponding page in and install it with the right permissions. Get the interval or the file offset wrong in any of those steps and you read wrong data. Check: factor the alignment check and the interval lookup into small helper functions, then use a minimal user program that touches only the first byte of the mapping — confirm the shortest path before scaling up.
- **Symptom: after munmap, the pages still don't fault, or you freed pages you shouldn't have.** Cause: unmapping must remove PTEs page by page over the range and decide which physical pages to return — "unmap half the range" is the easiest boundary to miss. Check: build a "map two pages, unmap one" case; touching the remaining page should still work.
- **Symptom: the file is shorter than the mapping and you read garbage or run off the end.** Cause: the mapping length and the file length are independent; bytes past the end of the file are defined to read as zero. Check: build a "file of one page, mapping of three pages" case and inspect the last two pages.

### A general debugging recipe

Finally, a general recipe worth more than any single tip. Step one, shrink the bug to a minimal reproduction: most labs have single tests — don't validate changes by "run everything". Step two, bisect with probes: put a printf at each end of the suspect path and cut half the code based on whether execution reaches it. Delete debug printfs as soon as they have served; leftovers in your final submission corrupt test output. Step three, make the kernel talk: read the panic message, the scause value, and the Ctrl-p p table; only move to gdb when all three are opaque. Step four, regress immediately: after every fix run a full make grade to be sure fixing one thing didn't break three. Follow this loop and every hour you spend on this course is an effective one.

Two more notes about grading. Every OK/FAIL line in make grade is backed by an independent test script; when things fail, fix starting from the first FAIL instead of agonizing over the cascade behind it, and after each fix rerun just that one test before running the whole suite. usertests is long — after a crash, rerunning the single failing test from that point is an order of magnitude faster. Reading the grading scripts for ten minutes before writing any code is worth it: knowing "what action will eventually judge me" settles many design decisions by itself.

### Three last resorts when truly stuck

If none of the entries match, try these three in order. First, minimize: revert your changes block by block until you are back at the last commit that worked, then add them back one at a time — the first block that breaks the system is the culprit. Second, falsify: write down every "I assumed" (the address must be aligned, the lock must be held, the return value must be nonzero) and disprove them one by one with gdb prints; bugs almost always hide inside an unverified assumption. Third, ask for help: write "reproduction steps, symptom, what I have tried" in three lines before posting — half the time, the answer surfaces while you are still writing.

### Self-check list

- When can a pipe's read end see EOF? What do you check first when primes hangs?
- Which links make up the registration chain of a new system call, and which command verifies them one by one?
- Why must the kernel never dereference a user pointer directly? Which family of functions does the copying?
- What happened when scause is 8, 5, 13, or 15? How do you use the stval in a panic message?
- When does vmprint's recursion stop, and what determines the indentation?
- Where in each frame does backtrace find the return address and the previous frame pointer? What is the termination test?
- Why must the timer-interrupt state be saved completely? What does sret do on the return path?
- Does the reference count attach to the physical page or to the process? Why must the kalloc/kfree lock cover the count's reads and writes?
- Why can't the interrupt context sleep? Which familiar functions do sleep?
- What commonly causes deadlock after bucketing locks?
- When you change the inode's block-mapping array, which functions must be updated in step?
- In mmap's "record the mapping, page faults do the work", what are the three steps of the fault handler?
