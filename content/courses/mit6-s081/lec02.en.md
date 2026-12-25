> This page was written by the Haina Association (INAA) based on the MIT 6.1810 (Fall 2024) course materials and the papers cited herein, for in-site bilingual teaching; the course and the papers are copyrighted by MIT and their original authors, and are used for non-commercial study within our school only.

## Lecture 2: C in xv6

This lecture is the only "language lecture" in all of 6.1810: before taking xv6 apart, we first firm up the C skills needed to read kernel source. The xv6 source is only about ten thousand lines and written in classic K&R-style C, but it leans heavily on pointer arithmetic, structure pointers, bit operations, and macros — precisely the places where readers go astray. This lecture covers The C Programming Language (K&R) Section 2.9 (bitwise operators), Sections 5.1–5.6 (pointers and addresses, pointer arrays), and Section 6.4 (pointers to structures), mapping each topic onto real xv6 source. Work through the K&R reading listed on the Fall 2024 course page, and run the examples on your own machine as you go.

### Why reading kernel C is especially hard

When a user program has a bug, the process crashes and that is the end of it; when kernel code has a bug, the whole machine goes down. Kernel C is therefore "reader-hostile" in three ways. First, it manipulates addresses directly: the allocator returns raw pointers, a page table is literally an array of `uint64`, and the scheduler rewrites other processes' stacks. Second, there is almost no abstraction layer; a single function may juggle structures, pointers, flag bits, and macro expansions at once, and you must peel them apart layer by layer. Third, all resources are managed by hand — no exceptions, no garbage collection — and one missed `release` is a deadlock. To read such code you need the reflex that "a pointer is an address", and when you see `p->field` you must picture the memory layout immediately.

The selection principle of this lecture: every knowledge point is paired with a real snippet of xv6, most of which you can compile directly with gcc; afterwards you should be able to read any passage of `kernel/proc.h`, `kernel/kalloc.c`, or `kernel/fs.c` on your own.

As for study method: copy every snippet from these notes into a `test.c`, compile with `gcc -Wall`, run it, and then deliberately break it — write `x` where `&x` belongs, or `sizeof(*p)` where `sizeof(p)` belongs — and watch how the compiler's warnings and the output change. C has a small semantics; you can build intuition entirely by experiment. This "verify every claim with your hands" attitude is also the keynote of 6.1810 as a whole.

### Pointers and addresses: &, *, and the scale of p++

A pointer is an address. `&x` takes the address of the variable `x`, and `*p` fetches the object that `p` points to; the two are inverse operations. The crucial fact is the scale of pointer arithmetic: `p + 1` does not add one to the address, it advances by "one pointed-to object", i.e., by `sizeof(*p)`. K&R Sections 5.1–5.3 walk an array with `int *ip`; xv6 uses exactly the same idiom.

```c
int x = 42;
int *p = &x;   /* p holds the address of x */
int y = *p;    /* dereference: y == 42 */
p += 1;        /* advance the address by sizeof(int) bytes, not 1 byte */
```

The scaling of pointer arithmetic makes code type-independent: a `char *q` steps one byte, a `struct buf *b` steps one `struct buf`. xv6's allocator takes this to the extreme — `kernel/kalloc.c` returns `void *`, and the caller decides how to interpret that memory. A `void *` is a generic pointer "to something unknown": any pointer can be assigned to it and it can be assigned to any pointer (no explicit cast needed in C), but you cannot do arithmetic on it because its scale is unknown.

A detail often overlooked: because of operator precedence, `*p++` is equivalent to `*(p++)` — first use the value that `p` points to, then advance `p` by one element. This idiom appears constantly in xv6's console driver, pipes, and the code under `user/`; you must be able to parse it precisely on sight.

### Pointers and arrays: two sides of one coin

In C, arrays and pointers are intimately related but not identical. In an expression, an array name "decays" into a pointer to its first element, so `a[i]` is exactly equivalent to `*(a + i)`; when you pass an array to a function you are really passing this pointer, and `sizeof` inside the function yields the pointer's size. But an array name is not a variable: you cannot assign to it, nor make it point elsewhere.

```c
char buf[512];
char *q = buf;        /* array name decays to &buf[0] */
buf[3] = 'a';         /* equivalent to *(buf + 3) = 'a' */
q[3] = 'b';           /* pointers can be subscripted too: *(q + 3) = 'b' */
```

The most prominent "pointer used as array" in xv6 is the page table: `kernel/vm.c` defines `pagetable_t` as `uint64 *`, and each step of the three-level lookup computes the index with `i = (va >> shift) & 0x1ff` and then takes `pte = &pagetable[i]`. Being able to read the `walk()` function is your ticket into the page-table lecture, and it uses nothing beyond the pointer material in this section.

A litmus test for telling arrays from pointers is `sizeof`: applying it to the array `buf` gives the whole array's size in bytes, while applying it to the pointer `q` gives just 8 (the width of a pointer on a 64-bit machine). The xv6 disk block cache `struct buf` declares `uchar data[BSIZE];`, so `sizeof(bp->data)` is 1024 — but assign it to some `uchar *` and take `sizeof` again and only 8 remains.

Strings are the most familiar special case of "pointer as array". A C string carries no length field; it is just a character array terminated by `'\0'`: `name[16]` in `struct proc` holds the process name, the kernel's `printf("%s", p->name)` reads from the first address up to the terminator, and `copyinstr` copies a string from the user address space byte by byte until it meets `'\0'`, while also guarding against running past the end of user memory. A string's "length" (up to the terminator) and its "capacity" (the declared array size) are therefore two different quantities: `name[16]` holds at most 15 characters plus the terminator, and one more byte is out of bounds. Whenever you read kernel code that touches strings, first ask "who guarantees the terminator?".

### Pointer array or array pointer: int *p[4] versus int (*p)[4]

This is the classic trap of C declarations and the closing exam point of K&R Chapter 5. There is one rule: look at what `*` binds to first. `[]` binds tighter than `*`, so in `int *p[4]` the name `p` combines with `[4]` first — `p` is an array of 4 elements, each an `int *`, i.e., a "pointer array"; in `int (*p)[4]` the parentheses force `p` to bind to `*` first — `p` is a pointer to "an array of 4 ints", i.e., an "array pointer". The stride of an array pointer is the whole array: `p + 1` skips 16 bytes.

```c
int *p[4];    /* p is an array: 4 pointers to int */
int (*q)[4];  /* q is a pointer: to an array of 4 ints */
```

xv6 has instances of both. The pointer-array example is `struct file *ofile[NOFILE];` inside `struct proc`: 16 slots, each a pointer to an open file, and file descriptor i is simply `p->ofile[i]`. Array pointers are rarer in xv6 (they mostly appear when passing 2-D arrays row by row), but drivers such as `kernel/virtio_disk.c` manipulate "descriptor rings" as fixed-length arrays as a whole. The table below lets you self-check these two declarations and their function-pointer cousins:

| Declaration | How to read it | Kind |
| --- | --- | --- |
| `int *p[4]` | p is an array of pointers to int | Pointer array |
| `int (*p)[4]` | p is a pointer to an array of 4 ints | Array pointer |
| `int *f(void)` | f is a function returning int * | Function returning a pointer |
| `int (*f)(void)` | f is a pointer to a function taking no arguments and returning int | Function pointer |

The xv6 example of a function pointer is the system call table `static uint64 (*syscalls[])(void)`: an "array of function pointers". We will return to this line in Lecture 3 when we trace the system call entry path.

### Pointers as function arguments: by value or by address

C has exactly one argument-passing mechanism — pass by value: the argument is copied into the parameter, and changes to the parameter never affect the caller's variable. If you want the callee to modify the caller's data, you must pass the variable's address as the value. This is the founding example of K&R Section 5.2, the `swap`: passing `x` and `y` is useless; passing `&x` and `&y` is what swaps them.

```c
void swap(int *pa, int *pb) { /* exchange the two ints */
  int t = *pa;
  *pa = *pb;
  *pb = t;
}
/* caller: swap(&x, &y); passes addresses, not values */
```

Half the function signatures in xv6 pass pointers. Locking passes the address of a structure field: `acquire(&p->lock)`; the scheduler hands around `struct proc *`; in the system call implementations, `argint` and `argaddr` fetch the user-supplied values out of the trapframe — Lecture 5 walks that path end to end. Array arguments are a special case of the same thing: although the parameter is written `int a[]`, what is actually received is an `int *`, so `sizeof(a)` inside the function yields the pointer width, not the array size — one of the most common rookie crashes.

Kernels prefer pointers for a performance reason too: a structure can be hundreds of bytes; copying it by value is slow and breaks sharing, while a pointer is 8 bytes. Read-only intent is expressed with `const` (rare in xv6, everywhere in Linux), telling the reader "I will not modify it; aliasing is safe".

### Multi-level pointers: `char **argv` in exec

A pointer is itself a variable, so there can be "pointers to pointers". The most straightforward xv6 example is `exec` (`kernel/exec.c`): the user program's argument table is declared in C as `char *argv[]`, which is really `char **` — an array whose every element is a pointer to a string. To fetch argument string i, the kernel must first read pointer i out of the `argv` array, then hand that pointer to `copyinstr` to copy the string byte by byte. Two dereferences; neither can be skipped.

```c
char **argv;          /* an array of string pointers */
char *s = argv[i];    /* first dereference: one string pointer */
/* s is then handed to copyinstr, which copies the string bytes */
```

The trick for reading multi-level pointers is to peel the declaration inside out: in `char **argv`, first read "argv is a pointer", pointing at `char *` — an array of pointers; `char *s = *argv` then extracts the first element. `main(int argc, char *argv[])` in `user/echo.c` is the same thing written in array form; keep the two dereferences straight when you print arguments in the labs and you will not mistake a pointer for the string it points to.

### Structure pointers and the -> operator

The `->` operator introduced in K&R Section 6.4 is daily bread when reading kernels: `p->pid` is syntactic sugar for `(*p).pid`. The xv6 process structure `struct proc` (`kernel/proc.h`) is the single most important data structure of the whole course — nearly every lecture refers back to it — and it deserves a slow read:

```c
struct proc {
  struct spinlock lock;

  // p->lock must be held when using these:
  enum procstate state; // Process state
  void *chan;           // If non-zero, sleeping on chan
  int killed;           // If non-zero, have been killed
  int xstate;           // Exit status to be returned to parent's wait
  int pid;              // Process ID

  // wait_lock must be held when using this:
  struct proc *parent;  // Parent process

  // these are private to the process, so p->lock need not be held.
  uint64 kstack;               // Virtual address of kernel stack
  uint64 sz;                   // Size of process memory (bytes)
  pagetable_t pagetable;       // User page table
  struct trapframe *trapframe; // data page for trampoline.S
  struct context context;      // swtch() here to run process
  struct file *ofile[NOFILE];  // Open files
  struct inode *cwd;           // Current directory
  char name[16];               // Process name (debugging)
};
```

Note the three kinds of members inside the structure: plain integers (`pid`, `sz`) record state; pointers (`parent`, `pagetable`, `trapframe`) hook the process into larger structures; fixed-size arrays (`name`) avoid dynamic allocation. The comments next to the fields are xv6's built-in documentation of its lock discipline — "hold p->lock while touching these fields" — which is how kernel code encodes concurrency rules as comments; Lecture 10 develops this formally. Chained `->` access is also common: `myproc()->ofile[fd]` first takes a pointer to the current process, then dereferences twice.

Structures are laid out in memory according to alignment rules: the compiler pads gaps between fields so that each member sits at an address that is a multiple of its own size. `sizeof(struct proc)` is therefore not the plain sum of the fields. Kernel code never relies on a specific struct layout unless it asks for one explicitly (for example, laying a `struct trapframe` onto an agreed-upon page), in which case the linker script or attributes pin the layout down.

### Bit operations: masks, shifts, and x & (x - 1)

The bitwise operators of K&R Section 2.9 are daily routine inside a kernel. There are four recurring idioms: AND to clear bits, OR to set bits, XOR to flip bits, and shifts to build masks. xv6's page table entry definitions are the most direct example (`kernel/riscv.h`):

```c
#define PTE_V (1L << 0) // valid
#define PTE_R (1L << 1)
#define PTE_W (1L << 2)
#define PTE_X (1L << 3)
#define PTE_U (1L << 4) // user can access
```

Each PTE is a 64-bit integer whose low bits are flags and whose high bits hold the physical page number. So "extract the physical page number" is `pte >> 10`, "strip the user bit" is `pte & ~PTE_U`, and "is it writable?" is `pte & PTE_W`. In the Lecture 3 page-table lab, every check you write is a combination of these few macros.

Rounding up to a page boundary is also bit twiddling; you should be able to derive for yourself why the following is correct (PGSIZE is a power of two):

```c
#define PGROUNDUP(sz)  (((sz) + PGSIZE - 1) & ~(PGSIZE - 1))
#define PGROUNDDOWN(a) (((a)) & ~(PGSIZE - 1))
```

The bitmap is the other main stage for bit operations. The xv6 file system records free data blocks in an on-disk bitmap, and `balloc` in `kernel/fs.c` scans it for a zero bit:

```c
m = 1 << (bi % 8);
if ((bp->data[bi / 8] & m) == 0) { // Is block free?
  bp->data[bi / 8] |= m;           // Mark block in use.
  log_write(bp);
```

`bi / 8` locates the byte, `bi % 8` locates the bit within it, and `1 << (bi % 8)` builds the mask. Freeing (`bfree`) clears the bit with `&= ~m`. This "divide by 8 for the byte, mod 8 for the bit" idiom pervades operating system code; learn to see through it at a glance.

The classic trick `x & (x - 1)` clears the lowest set bit: subtracting one borrows through the rightmost 1, turning it into 0 and setting all bits below it to 1, so the AND leaves only the higher bits. Looping until `x` becomes 0 counts the 1-bits in `x`. xv6 does not use it directly, but it belongs to the same family of bit tricks as PGROUNDUP, and it shows up constantly in interviews and in other people's code. Another must-know trick is "extracting a bit field": take bits 30 through 39 with `(x >> 30) & 0x3ff` — shift first, then mask — which is exactly the `(va >> 30) & 0x1ff` you will meet in the page table walk.

### Shifts and signs: three easy ways to crash

The first detail is shifts and signedness. Shifting an unsigned value right fills with zeros (logical shift); the behavior for signed values is implementation-defined (GCC fills the sign bit for negative numbers, i.e., an arithmetic shift). xv6 defines virtual and physical addresses as `uint64` precisely to prevent addresses with high bits set from being treated as negative numbers in a signed context and shifted into garbage. The same discipline applies to your lab code: any "address" that will later be shifted or masked belongs to an unsigned type.

The second detail is shift amount versus width. Shifting a 32-bit `int` by 32 or more is undefined behavior, and an optimizing compiler may produce completely counterintuitive results; shift counts should themselves be unsigned. Also, `x << 3` is the idiomatic way to multiply by 8, but on overflow an unsigned value silently wraps modulo $2^{64}$ — confirm the range before using a shift as a "multiplication".

The third detail is sign extension. When a 32-bit value is stored into a 64-bit variable, a signed source with the top bit set fills the high half with ones. That is why xv6's driver code writes an explicit `(uint64)` cast wherever a 32-bit device register value or length field goes into a `uint64`. If your lab prints an address with an unexpected run of `f`s in it, your first suspicion should be an implicit signed-to-unsigned conversion.

### List fields: putting next inside the data

xv6's free-page allocator (`kernel/kalloc.c`) is barely a dozen lines, yet it demonstrates the kernel's most common linked-list style — the intrusive list: the next pointer of the list is not stored in a separately allocated node, but embedded in the free memory itself.

```c
struct run {
  struct run *next;
};
```

A free page has no content to store, so `kalloc` interprets the freed page as a `struct run` and stores the address of the next free page in its first 8 bytes. This avoids any extra allocation and keeps both `kfree` and `kalloc` at $O(1)$. The `prev`/`next` fields of `struct buf` in the block cache work the same way: list pointers are fields of the buffered object itself, not nodes wrapping it. Whenever you see `*next` or `*prev` inside an xv6 structure, your first thought should be "these are intrusive fields stringing the objects together".

### Some conventions of kernel C

xv6 follows (and you would do well to follow) a set of general kernel C conventions; treat them as signals, not noise, when you read the code.

- **static**: prefixed to a function or global variable, it restricts visibility to the current file. The overwhelming majority of xv6's internal functions are `static`; this both prevents name collisions and declares to the reader "used only in this file".
- **typedef**: xv6 uses aliases such as `typedef uint64 pde_t;` and `typedef uint64 *pagetable_t;` to name both a width and an intended use. When you see `pagetable_t` you know it is "the root of a page table", not just any integer.
- **volatile**: tells the compiler "this variable may be changed by someone else at any moment; do not cache it in a register". In kernels it is mainly for memory-mapped device registers. xv6 uses it sparingly for simplicity, but you will want it when you talk to hardware registers in the driver lab.
- **__attribute__**: a GCC extension that xv6 almost never uses directly, but xv6's linker script and boot code depend on it to place certain symbols; know that it "makes the compiler lay out functions or variables under special rules".
- **Return value conventions**: xv6 functions return `-1` on error and 0 or a positive number on success, and every caller must check each one; `panic()` is for "impossible" internal consistency errors and halts the machine when triggered.
- **Macros**: all-uppercase constant macros (`PGSIZE`, `PTE_V`) are everywhere; parenthesizing macro parameters is an iron rule, so that expansions keep the intended precedence.

What these conventions share: the discipline is written into the code, not into your head. When reading xv6, first scan the `struct`s and `#define`s at the top of the file, then read the functions — it is far more efficient.

### Watching pointers and memory with gdb

Reading is not enough; you must also verify. After starting xv6, open another terminal and run `make qemu-gdb`, then use GDB to pin this lecture's abstractions onto concrete numbers. Frequently used commands: `p &x` prints a variable's address, `p p` prints a pointer's value, `x/4xg p` prints 4 consecutive 64-bit words in hexadecimal at `p`, `p sizeof(struct proc)` asks the compiled binary for a structure's size, and `p *p` dereferences a pointer.

```bash
(gdb) target remote localhost:26000
(gdb) b kalloc
(gdb) c
(gdb) p/x kmem.freelist
$1 = 0x87fd9000
(gdb) x/4xg kmem.freelist
```

At the breakpoint, compare the value of `p` with the output of `x`; line up "address — contents — stride" and pointer arithmetic stops being abstract. Lecture 6 uses the same setup to show calling conventions, with GDB as the main character.

Two more habits worth building: `ptype p` prints the complete definition of the structure that `p` points to — run `ptype` once before reading an unfamiliar structure; and `watch *p` stops the machine the instant the target memory is written, which nails "who is trampling this memory" questions. Everything is printable in GDB; treat it as "a printf that can freeze and X-ray the kernel at any moment" and your debugging speed will jump by an order of magnitude.

### Common C traps

The following four kinds of errors recur throughout the 6.1810 labs (and all systems programming); checking for them before you write code will save hours of debugging.

- **Uninitialized memory**: local variables (including structures and pointers) start as leftover garbage on the stack. xv6's kernel stacks are freshly allocated zeroed pages, but user stacks are not. Declaring a `struct` does not zero it; assign field by field or use `memset`.
- **Out of bounds**: `p[i]` never checks the range of i; writing past the end does not fail immediately, it silently tramples a neighbor's memory. When looping over structure arrays in xv6, the bounds are constants like `NPROC` and `NOFILE` — off-by-one is the number one killer.
- **Aliasing**: two pointers naming the same object (aliasing) means a write through one and a read through the other can go wrong in the presence of `const` caching or compiler reordering; on multiple cores it is the main battlefield of concurrency (Lecture 10).
- **Precedence and sizeof**: `*p++`, `int *p[4]`, and `sizeof(arr)` versus `sizeof(ptr)` are the three most misread combinations. The remedy is not to memorize the precedence table but to parenthesize anything suspicious and to print and verify key assertions by hand.
- **Strings and the terminator**: C strings end with `'\0'`, so `char name[16]` really holds only 15 characters plus the terminator; the standard library's `strncpy` does not guarantee a terminator when it truncates, and `printf`'s `%s` reads on and on until it happens to meet one. Capacity of the array and length of the string are two different quantities; confusing them guarantees a bug.

### Self-check list

After this lecture you should be able to answer the following on the spot; for anything you cannot, go back to the corresponding section.

- What is the address increment of `p + 1`? Answer once each for `char *`, `int *`, and `struct buf *`.
- What are `int *p[4]` and `int (*p)[4]`, and what is `sizeof(p)` in each case?
- What does `x & (x - 1)` do, and why does PGROUNDUP hold for power-of-two page sizes?
- Explain why `struct run { struct run *next; }` needs no separately allocated nodes.
- State the equivalence of `p->pid` and `(*p).pid`, and note that `->` binds tighter than `*`.
- What is the relationship between `char *argv[]` and `char **argv`? How many dereferences does it take to obtain argument string i?
- Why must `swap` take `&x` rather than `x`? Explain in terms of pass by value.
- List at least three pointer questions from your own lab code that you could verify with GDB.

Companion exercises: K&R Chapter 5 exercises 5-2 through 5-5 (getint and the pointer versions of strcat) and the keytab lookup example from Section 6.4 are worth writing out by hand; then walk the xv6 snippets quoted in this lecture — all of `kernel/kalloc.c` and `balloc`/`bfree` in `kernel/fs.c` — under gdb, and confirm that every address is where you expect it to be.
