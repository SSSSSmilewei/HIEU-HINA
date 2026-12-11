> This page was written by the HINA Association based on the official MIT 6.1810 Fall 2024 lab handouts (pdos.csail.mit.edu/6.828/2024/labs/) for bilingual on-campus teaching; the lab content is copyrighted by the MIT course staff and is for on-campus, non-commercial learning use only.

## Lab 3: Page Tables — Inspecting a User Page Table, the USYSCALL Shared Page, vmprint, and Superpages

In the last lab you followed a system call into the kernel; this lab points the camera at one of the kernel's most central data structures: the page table. The 2024 version has four parts: first explain a user process's page table entry by entry using observation interfaces the course added; then, in the spirit of Linux's vDSO, speed up getpid() with a read-only page shared between user space and the kernel; next implement vmprint() to print the entire kernel page table as a tree; and finally add 2MB superpages (called megapages in RISC-V terminology) to xv6, so that large sbrk() growth uses less page-table memory and shakes the TLB less. This lab is not auto-graded on this site; you need to run the real xv6 kernel under QEMU locally.

### Lab Goal and Background

RISC-V's Sv39 scheme splits a 39-bit virtual address into three 9-bit indices plus a 12-bit page offset; each page-table entry (PTE) holds a 44-bit physical page number plus 10 flag bits. In xv6 the kernel uses its own kernel page table (kpgtbl), while every process has a separate user page table, with the trampoline and trapframe each taking a page. The kernel manipulates page tables through three primitives: walk() (which manually descends the levels to find a PTE), mappages(), and uvmunmap(), all in kernel/vm.c. This lab has you use those primitives to do three things real operating systems do: share a read-only page between user space and the kernel (how Linux's vDSO saves a kernel crossing on gettimeofday), turn the page table into human-readable debugging output, and use large pages to cut page-table overhead and TLB misses.

The superpage part carries the most weight in this lab. The hardware lets a level-1 PTE point directly at a 2MB-aligned physical region (set PTE_V and PTE_R, with the physical page number 2MB-aligned), so one PTE replaces 512. You need to set aside a few whole 2MB physical regions in the allocator, make sbrk() take the superpage path when appropriate, and teach existing paths such as fork and exit to recognize superpages.

### Prerequisites

Read the material before touching code; site lecture notes map to the official textbook as follows:

- Chapter 3, "Page Tables" (site book-03): the Sv39 structure, Figure 3-3 (PTE format), Figure 3-4 (process address-space layout), and the walk-through of kernel/vm.c.
- Site Lecture 4, "Page Tables".
- Source: kernel/memlayout.h (address-space layout and the USYSCALL definition), kernel/vm.c (walk, mappages, uvmcreate, uvmunmap, uvmcopy, freewalk), kernel/kalloc.c (kinit, freerange, kalloc, kfree), kernel/riscv.h (the PX/PXSHIFT/PTE2PA macros at the end of the file), kernel/proc.c (allocproc, freeproc, proc_pagetable—note how the trapframe page is allocated and freed).
- Keep the RISC-V privileged architecture manual handy as a dictionary: for superpages search for megapage and superpage (around page 112).

### Preparation

The official course packs all nine labs as nine branches of one repository; this lab uses the pgtbl branch, which carries the test program user/pgtbltest.c and the grading script (conf/lab.mk records LAB=pgtbl):

```bash
git fetch
git checkout pgtbl
make clean
make qemu
```

The course has also added two observation interfaces to the kernel: the system call pgpte() takes a virtual address and returns the raw PTE, and kpgtbl() triggers the vmprint() you will implement. Installing the toolchain (riscv64 cross-compiler, qemu-system-riscv64) is covered in the environment section of the site's study guide. Once inside the lab, first run pgtbltest in the xv6 shell to see the initial output, then run make grade: the ugetpid, print_kpgtbl, and superpg items will fail—treat that list as your to-do list.

### Task Breakdown

#### Subtask 1: Inspect a user-process page table (print_pgtbl in pgtbltest)

Build intuition first. print_pgtbl in pgtbltest uses pgpte() to print the first 10 and last 10 pages of the process's page table, one line per PTE showing "virtual address, raw PTE, physical address, permission bits", like this:

```text
va 0 pte 0x21FCF45B pa 0x87F3D000 perm 0x5B
va 1000 pte 0x21FCE85B pa 0x87F3A000 perm 0x5B
...
va 0xFFFFD000 pte 0x0 pa 0x0 perm 0x0
va 0xFFFFE000 pte 0x21FD80C7 pa 0x87F60000 perm 0xC7
va 0xFFFFF000 pte 0x20001C4B pa 0x80007000 perm 0x4B
```

For every PTE in the output, the course asks you to explain two things: what it logically contains (text, data, stack, trapframe, trampoline, ...) and what each of its permission bits (V/R/W/X/U/A/D) means. Compare Figure 3-4 in the book; note that the set of pages in the official sample may differ from your run, and that xv6 does not place virtual pages contiguously in physical memory, so the physical addresses look "scrambled"—that is normal. Write the entry-by-entry explanation into answers-pgtbl.txt.

Acceptance: answers-pgtbl.txt explains every line of the sample output; you can tell a classmate why 0xFFFFE000 (the trapframe) and 0xFFFFF000 (the trampoline) have different permissions.

#### Subtask 2: Speed up getpid (the USYSCALL shared page)

The idea is the same as Linux's vDSO: when a process is created, the kernel maps a user-read-only page at the fixed virtual address USYSCALL (defined in kernel/memlayout.h) and places a struct usyscall (also already defined) at its start, filled with the process's pid. The user-space wrapper ugetpid() (provided by the course, which automatically reads this mapping) then skips ecall entirely and reads its pid straight from memory, saving a full trap and return. You only do the kernel side:

- kernel/proc.c: in allocproc(), allocate the physical page, write the pid into the struct usyscall, and map it at USYSCALL inside proc_pagetable(); in freeproc(), unmap it and return the physical page. Model the whole thing on how the trapframe page is handled—it is likewise "process-private, lives and dies with the process".
- Permission bits: only PTE_R|PTE_U|PTE_V, never PTE_W—if user space could edit its own pid, uniqueness would be broken.
- After mapping, you may use uvmclear() the way the trapframe does, to guarantee the page is never user-writable.

The course also leaves a thinking question: which other system calls could be sped up with such a shared page, and how? Put your answer in answers-pgtbl.txt too.

Acceptance: the ugetpid test in pgtbltest passes (it prints ugetpid OK).

#### Subtask 3: Print a page table (vmprint)

The kpgtbl() system call invokes vmprint(pagetable_t) in kernel/vm.c, which you implement, to print the whole kernel page table as a tree. The target output looks like:

```text
page table 0x0000000087f22000
 ..0x0000000000000000: pte 0x0000000021fc7801 pa 0x0000000087f1e000
 .. ..0x0000000000000000: pte 0x0000000021fc7401 pa 0x0000000087f1d000
 .. .. ..0x0000000000000000: pte 0x0000000021fc7c5b pa 0x0000000087f1f000
 .. .. ..0x0000000000001000: pte 0x0000000021fc70d7 pa 0x0000000087f1c000
 .. .. ..0x0000000000002000: pte 0x0000000021fc6c07 pa 0x0000000087f1b000
 .. .. ..0x0000000000003000: pte 0x0000000021fc68d7 pa 0x0000000087f1a000
 ..0xffffffffc0000000: pte 0x0000000021fc8401 pa 0x0000000087f21000
 .. ..0xffffffffffe00000: pte 0x0000000021fc8001 pa 0x0000000087f20000
 .. .. ..0xffffffffffffd000: pte 0x0000000021fd4c13 pa 0x0000000087f53000
 .. .. ..0xffffffffffffe000: pte 0x0000000021fd00c7 pa 0x0000000087f40000
 .. .. ..0xfffffffffffff000: pte 0x000000002000184b pa 0x0000000080006000
```

The first line prints vmprint's argument (the physical address of the page-table root); after that comes one line per valid PTE, with the number of leading " .." showing its level, and each line showing: the partial virtual address implied by the indices so far, the raw PTE, and the physical address extracted with PTE2PA. Hints:

- Recurse over three levels, scanning all 512 PTEs per level, printing only entries with PTE_V set;
- An entry that is a leaf (any of R/W/X set) ends there—do not descend; only interior entries recurse. This kernel page table is all 4KB small pages, and the top level has exactly two valid entries: indices 0 and 255;
- Build the partial virtual address with the PX(level, va) macro instead of hand-shifting;
- Use %p in printf to print full 64-bit hex with leading zeros, matching the 0x0000000087f1e000 style;
- freewalk() is a good reference for the recursion, but it panics on a leaf—vmprint must print, not fault.

The course also asks you to write, for every leaf PTE in the vmprint output, what it logically contains, what its permission bits are, and how the line relates to the print_pgtbl() output from Subtask 1 (same process viewed two ways: one is a slice of the user page table, the other the whole kernel page table; the user-related entries in the kernel table are things like per-process kernel stacks). Put this in answers-pgtbl.txt as well.

Acceptance: the print_kpgtbl test in pgtbltest produces output matching the sample in line count and formatting (physical addresses vary by machine); keep vmprint as a debugging tool for yourself.

#### Subtask 4: Superpages (megapages)

Sv39 lets a level-1 PTE map 2MB directly: set PTE_V and PTE_R, point the physical page number at a 2MB-aligned region, and that one PTE equals 512 small pages. Superpages save page-table memory and reduce TLB misses. The requirement: when a user program calls sbrk() to grow by 2MB or more and the new range contains a 2MB-aligned area of at least 2MB, the kernel should map it with a single superpage (not hundreds of small pages).

Plan of attack:

- Read the chain sys_sbrk() (kernel/sysproc.c) → growproc() (kernel/proc.c) → the kernel/vm.c function that actually grows user memory, and pin down where allocation happens;
- Add superalloc()/superfree() to kernel/kalloc.c to set aside several whole 2MB regions. The set-aside must happen before kinit() scatters free pages into the 4KB free list—once scattered, 512 contiguous pages can never be reassembled; a few regions with a start address and an in-use flag each are enough for the tests;
- A superpage PTE's physical address must be 2MB-aligned; permission bits include PTE_U plus read/write; after mapping, user accesses to the region behave like ordinary pages;
- uvmcopy() and uvmunmap() must recognize superpages: on fork the child shares/copies the superpage the same way, on exit it is returned whole; sub-2MB remainders still take the small-page path;
- Recommended reading: Navarro et al., "Practical, transparent operating system support for superpages" (the SOSP 2002 classic), which explains why dynamically promoting runs of small pages into superpages is worth doing and where the difficulty lies.

Acceptance: the superpg test in pgtbltest passes; usertests -q is fully green. To go further, try the official challenges: make superpage allocation closer to the paper's design, or add a system call that reports dirty pages using PTE_D.

### Grading and Submission

The grading script grade-lab-pgtbl checks the following in order (point details are up to Gradescope; for MIT students the final grade is the online one):

| Test | What it checks |
| --- | --- |
| ugetpid | the USYSCALL read-only shared page works; the pgtbltest item passes |
| print_kpgtbl | vmprint output matches the official sample format |
| superpg | large sbrk() growth uses 2MB superpages; the pgtbltest item passes |
| usertests -q | your changes break nothing else in the kernel |
| answers-pgtbl.txt | the two write-ups (explanations for Subtasks 1 and 3) |
| time.txt | one integer: hours spent |

The submission flow matches the official one: commit your changes (git add the specific files, never add -A), write time.txt and answers-pgtbl.txt, then:

```bash
make grade      # full local self-check until every test is OK
git commit -am "my solution for lab pgtbl"
make zipball    # produces lab.zip (MIT students upload to Gradescope)
```

Association members do not submit to Gradescope; just keep the full make grade output. Committing a checkpoint after each subtask is a good habit—you can roll back when you break something.

### Common Pitfalls and Debugging Tips

- Giving the USYSCALL page PTE_W: ugetpid still passes, but a user process can edit its own pid, which is unacceptable security-wise; only R|U|V.
- Mapping in proc_pagetable() but forgetting to unmap and free in freeproc(): when the process exits, the page-table teardown hits the leftover leaf mapping and freewalk() panics (the leaf check), or pages silently leak until kalloc fails after several runs.
- vmprint prints entries with PTE_V clear, or recurses into a leaf: line counts mismatch; count valid entries first.
- Wrong indentation: the sample has exactly one " .." per level; the diff is byte-exact and extra spaces count as wrong.
- Hand-rolling 0x%lx drops leading zeros: use %p so the width aligns to 16 hex digits automatically.
- Superpage physical address not 2MB-aligned: the hardware interprets the PTE's physical page number directly, so the mapping "succeeds" but faults on first access.
- Calling freerange() before reserving 2MB regions: memory is already scattered; put the set-aside logic at the very top of kinit().
- Reusing the "walk every page to the bottom" pattern in uvmcopy/uvmunmap: walk() returns the leaf PTE at level one for a superpage, and continuing to treat it as small pages tears it apart; both paths must check for leaves level by level.
- Handling sbrk remainders: if a sub-2MB tail is still treated as a superpage, addresses that should not be mapped get included, and sbrkmuch-style cases in usertests explode.
- Not running make clean after switching branches: mixed old and new object files cause endless ghost bugs.
- User programs not rebuilt after changing memlayout.h: ugetpid reads the old address and faults mysteriously.
- Don't memorize answers for the write-up: explain "what the page logically is and why the permissions are set that way"; physical addresses differ from the sample every run, so copying sample numbers gives you away.
- If vmprint prints nothing, suspect the recursion bounds first: printk a counter to check whether the 512-entry loop runs, then check the levels.
