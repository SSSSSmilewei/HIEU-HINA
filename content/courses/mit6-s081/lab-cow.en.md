> This page was written by the HINA Association based on the official MIT 6.1810 Fall 2024 lab handouts (pdos.csail.mit.edu/6.828/2024/labs/) for bilingual on-campus teaching; the lab content is copyrighted by the MIT course staff and is for on-campus, non-commercial learning use only.

## Lab 5: Copy-on-Write Fork — Shared Pages, Page Faults, and Reference Counts

xv6's fork() is an honest worker: it copies the parent's entire user memory to the child. If the parent is large, copying is slow; worse, fork is usually followed by exec, which throws the fresh copy away—wasted work. This lab implements copy-on-write (COW) fork: fork only builds the child's page table, and the page-table entries (PTEs) of both parent and child point at the parent's original physical pages, marked read-only; whichever side writes first triggers a page fault, and only then does the kernel allocate a page, copy the contents, and mark it writable. The chain has four links to close: uvmcopy becomes shared mapping, usertrap dispatches write faults, physical pages get reference counts, and copyout learns about COW pages. This lab is not auto-graded on this site; you need to run the real xv6 kernel under QEMU locally.

### Lab Goal and Background

Virtual memory's value lies in providing a level of indirection: the kernel can intercept memory accesses by marking PTEs read-only or invalid, and change what addresses mean on demand—copy-on-write is the classic application. As the systems saying goes, "any problem can be solved by adding a level of indirection", and COW is the proof. The hard part is freeing: one physical page may be referenced by several processes' page tables at once, so it can only be reclaimed when the last reference disappears, which requires a per-page reference count. Getting this right is not hard in a small kernel like xv6; in production kernels it is famously delicate—the course cites the paper "Patching until the COWs come home" on the Linux kernel's long history of COW fixes, worth a read.

After this lab you should be able to answer: why does COW pay off most in the fork+exec pattern? Why must the fault handler distinguish "a COW page that was originally writable" from "a page that was always read-only" (writing the latter should kill the process, never hand it a private copy)? And why can a kernel-direct write path like copyout not dodge COW handling?

### Prerequisites

Read the material before touching code; site lecture notes map to the official textbook as follows:

- Chapter 4, "Traps and System Calls" (site book-04): the scause dispatch logic in usertrap; the scause value for a store page fault is 15.
- Chapter 3, "Page Tables" (site book-03) and site Lecture 7, "Page Faults": the latter covers exactly the idea of "lazy allocation/copying via page faults".
- Source: kernel/vm.c (uvmcopy, uvmunmap, walk, mappages, copyout), kernel/trap.c (usertrap), kernel/kalloc.c (kalloc, kfree, freerange, kinit), kernel/riscv.h (PTE flags, end of the file), kernel/proc.c (fork, exit, freeproc), kernel/sysproc.c, user/cowtest.c (the test shipped with this branch).
- The paper "Patching until the COWs come home" (optional; feel a production kernel's pain).

### Preparation

The official course packs all nine labs as nine branches of one repository; this lab uses the cow branch:

```bash
git fetch
git checkout cow
make clean
make qemu
```

The branch ships user/cowtest.c. After switching, run cowtest in the xv6 shell—it cannot even pass the first test:

```text
$ cowtest
simple: fork() failed
```

That is not a bug but the "admission photo": the simple test deliberately grabs more than half of physical memory before forking, and an xv6 that copies everything naturally runs out. This failure list is your task sheet. Toolchain installation is covered in the environment section of the site's study guide.

### Task Breakdown

#### Subtask 1: uvmcopy becomes a shared mapping (write-protected)

fork's copying happens in uvmcopy() in kernel/vm.c. The COW version, for each page of the parent:

- Use walk() to find the parent's PTE for the virtual address and extract the physical address and permission bits; walk() returns a pointer to the PTE, so the parent-side edit is done in place.
- mappages() maps the same physical address into the child's page table: keep PTE_U and PTE_V, drop PTE_W, and add your custom COW flag.
- The parent's PTE must also lose PTE_W and gain the COW flag—marking only the child read-only is not enough, since the parent's writes would sail through.
- Pages that are read-only to begin with (like the text segment) are the exception: they have no PTE_W anyway, so keep sharing them read-only and do not add the COW flag—writing such a page is a program error; the correct behavior (Subtask 2) is to kill the process, not to copy.
- No more kalloc/memmove per page—nobody touches the shared physical page.

Which bit for the COW flag? The RISC-V PTE has RSW (reserved for software) bits that xv6 does not use, for example bit 8; define a PTE_COW macro in kernel/riscv.h. Never use bits the hardware rewrites on its own, like PTE_A or PTE_D.

Acceptance: the simple test no longer fails fork due to memory exhaustion (writes will fault at this stage—that is the next subtask).

#### Subtask 2: handle the write fault in usertrap

Writing a read-only page reaches usertrap() as scause == 15 (store page fault), with the faulting address in the stval register. The flow:

- PGROUNDDOWN(stval) gives the faulting page's virtual address; walk() the PTE and validate item by item: the address is within the process's user memory, the PTE is valid (PTE_V), and the PTE carries the COW flag—all three together make a COW fault.
- A COW fault: kalloc() a fresh page, memmove() the old page's contents over, then repoint the virtual address's PTE at the new page: permissions copied from the old PTE, minus the COW flag, plus PTE_W.
- The physical page has owners: decrement the old page's reference count (Subtask 3); only when nobody owns it anymore may it be reclaimed.
- If any check fails—say the write hit the text segment or an out-of-range address—do not "kindly fix it"; fall through to xv6's existing unexpected-scause path and kill the process. That is the baseline of isolation.
- If kalloc fails (out of memory), kill the process too; the course states this explicitly.

Acceptance: cowtest's simple and three tests pass (three is three processes sharing one batch of pages and taking turns writing).

#### Subtask 3: physical-page reference counts (kalloc.c)

COW pages now have multiple owners, so kfree must grow into "reclaim only when the last owner lets go". The course suggests maintaining a reference-count array indexed by physical address in kernel/kalloc.c:

- Array index: physical address shifted right by 12 (the 4KB page number), or (pa - base) / PGSIZE; size the array to cover every page up to the highest physical address that kinit()'s freerange() covers—one entry per page that could ever hit the free list, fixed size is fine.
- kalloc() sets the count to 1 when allocating; uvmcopy() increments when sharing a page; any process dropping a page (exit's uvmunmap, the COW swap, munmap, ...) decrements.
- kfree() becomes: only when the count reaches 0 does the page go back on the free list; otherwise do nothing.
- Think through the kinit/freerange initialization: free pages enter the list with count 0. One common scheme has freerange just link pages onto the list, kalloc set the count to 1, and kfree do "decrement, reclaim at zero"; another special-cases count-0 pages inside kfree. Either is fine, but it must be consistent everywhere.
- Multiple cores will touch the array concurrently, so lock it; one global lock for the whole array suffices—per-page locks are overkill.

Acceptance: cowtest leaks nothing throughout (the memory-pressure cases in usertests -q also expose both premature reclamation and never-reclaimed pages).

#### Subtask 4: teach copyout about COW pages

There is one more write path that never passes through the user-mode CPU and thus raises no fault: the kernel writing user pages directly, for example write() reaching the user buffer via copyout() in kernel/vm.c. copyout walks the page table in software (walkaddr + memmove) and then writes the physical page directly—write protection is a paper wall. A parent write() into its own COW page would pollute the shared physical page and corrupt the child too. The fix: before copying each page, copyout checks the target PTE; a page carrying the COW flag first goes through exactly the same "allocate, copy, remap" as Subtask 2, and the write then lands in the new page. cowtest's file test targets exactly this path (parent and child each writing files after fork).

When everything passes, the output looks like:

```text
$ cowtest
simple: ok
simple: ok
three: ok
three: ok
three: ok
file: ok
forkfork: ok
ALL COW TESTS PASSED
$ usertests -q
...
ALL TESTS PASSED
```

Acceptance: every cowtest item ok, usertests -q fully green; forkfork's cascading forks are a stress test for your reference counts.

### Grading and Submission

The grading script grade-lab-cow checks the following in order (point details are up to Gradescope; for MIT students the final grade is the online one):

| Test | What it checks |
| --- | --- |
| cowtest simple | fork succeeds under memory pressure; COW triggers on write |
| cowtest three | three processes share the same pages with concurrent writes |
| cowtest file | the copyout write path handles COW correctly |
| cowtest forkfork | reference counts survive cascading fork/exit |
| usertests -q | regression: isolation holds and nothing leaks |
| time.txt | one integer: hours spent |

The submission flow matches the official one: commit your changes (git add the specific files, never add -A), write time.txt, then:

```bash
make grade      # full local self-check until every test is OK
git commit -am "my solution for lab cow"
make zipball    # produces lab.zip (MIT students upload to Gradescope)
```

Association members do not submit to Gradescope; just keep the full make grade output. The official challenge: measure how many bytes and pages your COW saves xv6, then find ways to cut those numbers further.

### Common Pitfalls and Debugging Tips

- Marking only the child's PTE read-only, forgetting the parent: the parent's writes never fault (its PTE still has W) and silently mutate the shared page, corrupting the child; the three test catches exactly this.
- Using PTE_A or PTE_D as the COW flag: the hardware sets both automatically on access, so your flag flips behind your back and every check goes haywire; use the RSW bits (8/9).
- Treating every write fault as fixable COW: out-of-range writes and writes to the text segment get "kindly copied", and isolation evaporates; always verify the COW flag is actually set.
- Copying the old PTE's permission bits wholesale and forgetting to strip the COW flag: the next write is treated as COW again, pages multiply until memory runs out.
- Decrementing the reference count at the wrong moment: every uvmunmap-with-do_free path, exit, and the COW swap must decrement; miss one and a page is reclaimed while still in use (kalloc hands it to someone else) or never reclaimed (memory slowly disappears).
- Vague kinit semantics: decide whether freerange pages start at count 0 or 1 and stick with it everywhere; the classic bug is kfree decrementing a count-0 page into the negatives.
- No lock on the count array: concurrent kalloc/kfree on multiple cores lose updates; one global spinlock modeled on kmem.lock is enough.
- Decrementing the old page before allocating the new one: the old page's count hits zero momentarily and someone else kallocs it away mid-copy; allocate first, copy, then decrement.
- copyout ignoring COW: the file test fails; the symptom is that after the parent writes to a file, the child's mapping changed too.
- The forkfork cascade: grandchildren inherit counts from the parent's pages; do not double-increment in fork (uvmcopy already did).
- No range checks in the fault handler: stval can be anything and walk() can return 0 (page table full); check every return value before dereferencing.
- Do not "pass" the test by editing cowtest: grabbing half of memory is by design—fix the kernel, not the exam.
- make clean after switching branches; when debugging, printk stval, the PTE, and the count at the fault entry—one print beats an hour of guessing; the panic backtrace you wired up in the last lab pays off immediately here.
