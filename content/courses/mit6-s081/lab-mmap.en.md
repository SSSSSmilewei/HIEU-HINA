> This page was written by the HINA Association based on the official MIT 6.1810 Fall 2024 lab handouts (pdos.csail.mit.edu/6.828/2024/labs/) for bilingual on-campus teaching; the lab content is copyrighted by the MIT course staff and is for on-campus, non-commercial learning use only.

## Lab 9: Memory-Mapped Files — mmap and munmap

UNIX's mmap/munmap give programs detailed control over their address space: mapping files, sharing memory, and even user-level page-fault schemes (such as the garbage-collection ideas discussed in lecture). This lab adds the two system calls to xv6, focusing on memory-mapped files, and demands laziness: mmap allocates not a single physical page; only when the process actually reads or writes and triggers a page fault does the kernel allocate a page and read the file into it—that laziness is what makes mmap of a large file fast, and mmap of a file larger than physical memory possible. This lab is not auto-graded on this site; you need to run the real xv6 kernel under QEMU locally.

### Lab Goal and Background

You implement only a subset of mmap: addr is always 0 (the kernel picks the mapping address and returns it), offset is always 0; prot is PROT_READ, PROT_WRITE, or both; flags is MAP_SHARED (modifications get written back to the file) or MAP_PRIVATE (they do not); fd is an open file descriptor; len may differ from the file's length. On success return the mapping address; on failure return 0xffffffffffffffff. munmap(addr, len) removes mappings in the range: first write back any MAP_SHARED modifications, then unmap pages; only "from the start", "from the end", and "the whole region" must work—punching a hole in the middle is not required. On exit, a process must write back MAP_SHARED modifications as if it had called munmap. Processes mapping the same MAP_SHARED file are not required to share physical pages.

For bookkeeping, follow the approach of Lecture 16, "Virtual Memory for Applications": record a VMA (virtual memory area) per mapping—address, length, permissions, a pointer to the struct file, and so on; the kernel has no variable-size allocator, so use a fixed array (16 suffices) inside struct proc. The lifelines of the whole lab are three correspondences: the VMA table versus the page table (filled on demand), the struct file reference count (filedup/fileclose kept in balance), and the permission checks in the fault handler.

### Prerequisites

Read the material before touching code; site lecture notes map to the official textbook as follows:

- Chapter 4, "Traps and System Calls" (site book-04): where usertrap handles page faults; and Lecture 7, "Page Faults", for the full lazy-allocation story.
- Site Lecture 16, "Virtual Memory for Applications": the VMA concept and user-level fault handling—the direct theoretical basis of this lab.
- Source: kernel/proc.h (struct proc, struct trapframe), kernel/trap.c (usertrap; on a fault scause is 13 or 15 and the address is in stval), kernel/vm.c (mappages, uvmunmap, walk), kernel/file.c (filedup, fileclose, filewrite—model the write-back on it), kernel/fs.c (readi, which takes a file offset), kernel/fcntl.h (the PROT_*/MAP_* constants, already defined by the course), kernel/sysfile.c, user/mmaptest.c (shipped with this branch).
- Read man 2 mmap / man 2 munmap alongside, to see the gap between the full interface and this lab's subset.

### Preparation

The official course packs all nine labs as nine branches of one repository; this lab uses the mmap branch:

```bash
git fetch
git checkout mmap
make clean
make qemu
```

The branch ships user/mmaptest.c (remember to add _mmaptest to UPROGS in the Makefile), and PROT_READ/PROT_WRITE/MAP_SHARED/MAP_PRIVATE already live in kernel/fcntl.h. Follow the course's suggested rhythm: first get mmaptest to compile and run until the first mmap call fails—at that point you have the system-call skeleton; then light the tests up one by one. Start with make grade and read the list.

### Task Breakdown

#### Subtask 1: system-call skeleton and the VMA table

- The usual four-piece plumbing: two fresh numbers in kernel/syscall.h (mmap, munmap), the table and prototypes in kernel/syscall.c, two entries in user/usys.pl, two prototypes in user/user.h; make the implementations return errors for now so user/mmaptest.c compiles.
- kernel/proc.h: define struct vma (address, length, prot, flags, struct file pointer, an offset field), and put vma[16] plus a used counter in struct proc.
- sys_mmap(): find a page-aligned unused region in the process's address space (your choice of strategy—just avoid the trampoline, the trapframe, and existing memory; scanning downward from the top is common); record the VMA; filedup() the file so its reference count goes up—the struct file must survive the fd being closed; return the mapping's start address.
- At this point mmaptest's first mmap returns an address, but the first touch of the mapping faults and kills the process—that is the milestone the course predicts, so don't panic.

Acceptance: mmaptest runs up to the first access in test basic mmap without crashing; the make grade mmaptest item advances from "won't compile" to "first mmap fails".

#### Subtask 2: the fault handler — lazy population

- In usertrap() in kernel/trap.c, when scause is 13 (read fault) or 15 (write fault), don't kill immediately: PGROUNDDOWN(stval) and look through the VMA table; only if some VMA covers the address is this an mmap fault.
- Check permissions first: a write fault requires PROT_WRITE in the VMA, a read fault requires PROT_READ; otherwise fall through to the kill path (the writes-to-read-only test depends on this).
- Only then allocate: kalloc a page (kalloc'd pages come zeroed—when the file is shorter than len, the unread tail simply stays zero); read 4096 bytes from the file into the page with readi(), wrapping the inode with ilock/iunlock around the call; the page's file offset = page address − VMA address + the VMA's offset.
- Map the page into the user page table with mappages(), translating the VMA's prot into PTE_R/PTE_W, plus PTE_U and PTE_V.
- Check walk/mappages return values: they fail when the page table is full (512 entries exhausted); on failure kill the process instead of dereferencing null.

Acceptance: mmaptest's test basic mmap, test lazy access, and friends reach the munmap step; usertests -q is not yet required to pass.

#### Subtask 3: munmap and write-back

- sys_munmap(): find the VMA covering the address and decide whether this unmap is from the start, from the end, or the whole region; uvmunmap() the pages in range (do_free releases the physical pages).
- For start/end partial unmaps, shrink the VMA's address and length (the course explicitly excludes middle holes—treat them as errors).
- MAP_SHARED pages must be written back: model your code on filewrite() in kernel/file.c, using writei() (again with ilock/iunlock) to write each page to its file offset. Ideally you write back only dirty pages—the RISC-V PTE's D bit tells you; the course notes mmaptest does not check this, so writing everything back passes, but checking D is the better implementation.
- When a VMA is fully unmapped, fileclose() the file and return the VMA slot; fileclose itself walks the reference count, so do not decrement manually on top.

Acceptance: test mmap read/write, test mmap dirty, and test not-mapped unmap (munmap on an unmapped address must succeed quietly) pass.

#### Subtask 4: exit and fork bookkeeping

- exit() in kernel/proc.c: finish all the process's VMAs the way munmap would—write back MAP_SHARED modifications, unmap pages, fileclose. Skip this and both test mmap dirty and test fork lose data.
- fork(): the child copies the parent's VMA table, filedup'ing each VMA's struct file; on fault the child allocates its own physical pages—sharing with the parent is not required (the course says so explicitly). Model it on the existing dup handling in exec/fork.
- When everything passes, the output looks like this (the two usertrap(): unexpected scause lines are expected test behavior, not bugs):

```text
$ mmaptest
test basic mmap
test basic mmap: OK
...
test fork
test fork: OK
test munmap prevents access
usertrap(): unexpected scause 0xd pid=7
test munmap prevents access: OK
test writes to read-only mapped memory
usertrap(): unexpected scause 0xf pid=9
test writes to read-only mapped memory: OK
mmaptest: all tests succeeded
$ usertests -q
usertests starting
...
ALL TESTS PASSED
```

Acceptance: mmaptest prints all tests succeeded; usertests -q fully green; the mmaptest item in make grade passes.

### Grading and Submission

The grading script grade-lab-mmap checks the following in order (point details are up to Gradescope; for MIT students the final grade is the online one):

| Test | What it checks |
| --- | --- |
| mmaptest basics | basic mapping, private/read-only mappings, read/write correctness |
| mmaptest lazy & unmap group | lazy faults, two files at once, dirty write-back, unmapped unmap, access prevention after unmap, killing writes to read-only pages |
| mmaptest fork | the child inherits mappings and exit writes back |
| usertests -q | regression: existing paths like sbrk unbroken |
| time.txt | one integer: hours spent |

The submission flow matches the official one: commit your changes (git add the specific files, never add -A), write time.txt, then:

```bash
make grade      # full local self-check until every test is OK
git commit -am "my solution for lab mmap"
make zipball    # produces lab.zip (MIT students upload to Gradescope)
```

Association members do not submit to Gradescope; just keep the full make grade output. The official challenges run long: share physical pages across processes mapping the same file (page refcounts), reuse buffer-cache memory instead of fresh kallocs (BSIZE becomes 4096 with pinned blocks), unify lazy sbrk with mmap via VMAs, demand-paged exec, all the way to paging out to disk.

### Common Pitfalls and Debugging Tips

- sys_mmap forgetting filedup: after close(fd) the struct file is reclaimed and the fault handler's readi chases a dangling pointer; correspondingly, munmap/exit must fileclose when the VMA is fully released—keep both sides balanced.
- The fault handler skipping VMA permission checks: a write fault on a PROT_READ page gets a writable page anyway, and the "writes to read-only are killed" test passes hollowly—permissions must follow the VMA's prot.
- stval not page-aligned: the hardware hands you the exact byte address; PGROUNDDOWN before the VMA lookup.
- Unchecked walk()/mappages() return values: they return 0 when the page table is full, and dereferencing panics the kernel; on failure, kill the process.
- readi without ilock/iunlock: concurrent access corrupts the inode's data; the course explicitly says to lock the inode around readi, whose offset argument is the file offset.
- Wrong write-back offset: the page's file offset is "page address − VMA start + VMA offset"—reuse the same arithmetic you wrote for readi; misplaced writes show up as mismatched data in the dirty test.
- Supporting middle holes in munmap: the course explicitly does not require it—treating hole-shaped requests as errors is correct; and if you do support head/tail unmaps, remember to shrink the VMA.
- exit forgetting write-back and fileclose: the data loss surfaces only when the parent exits in the fork test; exit's VMA cleanup should run through the same code as munmap.
- fork forgetting to copy VMAs or to filedup: the child is killed by its first access; both must be done.
- VMA slots never recycled: 16 slots run out quickly and mmap fails forever; free the slot on release.
- Mapping region collisions: hitting the trampoline/trapframe or the sbrk heap causes endless usertests poltergeists; pick page-aligned regions and check against p->sz.
- Treating usertrap(): unexpected scause 0xd/0xf as bugs: they are the expected output of the access-prevention and read-only-write tests—access after unmap and writes to read-only mappings are supposed to be killed.
- The dirty bit is skippable, but skip it sanely: writing everything back passes mmaptest, though the cost shows when files vastly exceed memory; if you have energy, check PTE_D and write back only dirty pages.
- When debugging faults, print stval, the VMA hit or miss, and the allocated page number—one clean run of test lazy access beats ten blind edits.
