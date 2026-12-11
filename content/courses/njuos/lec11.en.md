> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 11 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 11: Linking and Loading

### 11.1 From .c to an Executable File

Before studying operating systems, an executable is "the thing that pops up a window when double-clicked"; after studying them, it is an object in the operating system (a file), a byte sequence you can edit like a string, and a data structure describing the initial memory layout of a process. UNIX's earliest a.out ("assembler output") format was just a handful of 32-bit fields: the sizes of the text, data and bss segments, the symbol table size, the entry point, the relocation table sizes... It did not even contain file offsets — the load address of the text segment was a platform-dependent constant. It supported no dynamic linking, no debug information, no alignment, no thread-local storage... Yet artifacts all evolve from the simple, and today's protagonist, ELF, is its modernized descendant: designed for machine efficiency — fast and compact — at the price of bitfields, offsets and cross-references everywhere, quite painful for humans to read.

Getting from .c to an executable takes four steps — preprocess, compile, assemble, link — and the product of each step can be stopped and inspected:

```bash
gcc -E hello.c -o hello.i   # preprocess: expand #include and macros
gcc -S hello.i -o hello.s   # compile: C to assembly
gcc -c hello.s -o hello.o   # assemble: assembly to object file
gcc hello.o -o a.out        # link: objects + libraries -> executable
```

The linker's work boils down to three things. Space allocation: merge the same-kind sections of every object file and arrange them in the final address space. Symbol resolution: every .o carries a symbol table listing both the symbols it defines for others and the ones it expects from elsewhere; each undefined symbol must resolve to exactly one definition at link time — an undefined reference or a multiple definition is the classic link error. Relocation: once symbols resolve, patch the placeholder addresses in call, jmp and mov instructions to their true final addresses.

Once you understand that "an executable is just a description", the format stops being scary. The lecture even "designed" a toy format supporting only static linking — the Funny Little Executable: a piece of readable, writable, executable position-independent code mapped straight into memory together with its data and jumped into; today, one prompt to an AI reproduces an equivalent format-conversion tool for such "clever" engineering efforts. However complex, ELF is just another encoding of the same set of concepts.

### 11.2 Static and Shared Libraries

A static library (.a) is essentially a bundle of .o files, copied into the executable at link time — the program is self-contained and runs on any same-platform machine; the price is that every program carries its own copy of the library (copying the runtime for every game is clearly not a good idea). A shared library (.so) separates the library from the program: the whole system keeps a single copy of glibc that can be upgraded independently; big projects also use it to split into modules (partitions like libjvm.so); the price is "dependency hell" — versions, paths and symbol clashes all need managing.

| Aspect | Static library (.a) | Shared library (.so) |
| --- | --- | --- |
| How it enters the program | copied into the executable at build time | mapped in by the dynamic linker before running |
| Disk and memory | every program carries its own copy | one physical set of pages shared system-wide |
| Upgrading | every program must be relinked | replacing the .so takes effect |
| Deployment | single self-contained file | dependencies must be installed right (dependency hell) |

The sharing can be observed first-hand: build a huge bloat() into libbloat.so, then start a thousand processes that dynamically link it; if every process kept a copy, system memory would have exploded — in reality the usage barely moves, because position-independent code lets the same physical pages be shared by all processes. /proc/[pid]/maps or lsof shows every process mapping the same file; and the library's load address differs on every run — that is the effect of address space layout randomization (ASLR), and the reason position-independent code must exist.

### 11.3 The Dynamic Linker: Chicken or Egg?

A question that gets scarier the longer you think: if libc is dynamically linked, where does _start live? And where is __libc_start_main? The answer: crt1.o is still linked statically into the executable (the program must have a _start), but the first instruction of a dynamically linked executable is not the program's _start — the ELF's INTERP segment hard-codes an interpreter path, ld-linux.so: after the kernel loads the executable it jumps into ld-linux, which mmaps the remaining shared libraries one by one, resolves symbols, applies relocations, and only then hands control to _start. glibc is not loaded by the kernel either — it is ld-linux calling mmap. There is no magic in the computer world.

One level further down: the code that parses ELF inside execve lives in the Linux kernel (binfmt_elf.c), and every concept from class has its counterpart there — the mapping of PT_LOAD segments, the Initial Process Stack (the layout of argc/argv/envp), the auxiliary vector (auxv); and of course, where there is code, there are bugs. The same machinery also explains Shebang: when execve hits a script file starting with #!, the kernel (binfmt_script.c) sees the two magic bytes, extracts the interpreter path and execves once more — running script S with x y hands the interpreter a command line of "interpreter, arguments, S, x, y"; POSIX happens to omit how the arguments are split, so Linux and macOS's BSD implementation split multi-word arguments each in their own way.

```bash
readelf -l a.out | grep -A1 INTERP   # the interpreter path lives in the ELF
ldd a.out                            # which shared libraries are needed
LD_DEBUG=libs ./a.out 2>&1 | head    # watch ld.so resolve and map them
```

The ld.so manual page (man 8 ld.so) is a gold mine. LD_LIBRARY_PATH extends the library search path just like PATH; LD_DEBUG=libs prints the whole loading and resolution process; LD_BIND_NOW=1 cancels lazy binding and finishes all relocations immediately (lazy binding by default speeds up startup, but binding eagerly is easier to debug); LD_SHOW_AUXV=1 shows the auxiliary vector passed by the kernel, which contains AT_SYSINFO_EHDR — the entry of the vDSO. The most famous of all is LD_PRELOAD: whoever is loaded first and first satisfies an undefined symbol wins — inject your own .so before any library, and you can override any symbol: build a game "speed gear" (rewriting time-related functions), do non-invasive malloc/free tracing, hijack rand()... An elegant, minimal hook mechanism.

### 11.4 GOT/PLT and Run-Time Loading

When compiling main.c, the address of printf is unknown — it lives in another .so; and aarch64's bl has only a 26-bit immediate (about ±128MB), x86-64's call has 32 bits (about ±2GB), so jump displacements must be fixed at link time. The solution is computer science's universal cure: another level of indirection. The PLT (procedure linkage table) holds a small trampoline for each external function: the call lands on a PLT entry, which consults the GOT (global offset table) and jumps indirectly; GOT entries are relocated by the dynamic linker at run time — "addresses fixed at link time" thus become "tables fillable at run time". Data cannot "double-jump" like code: -fPIC adds a level of indirection for all extern data by default (fetch the address from the GOT first, then access), and `__attribute__((visibility("hidden")))` tells the compiler "this symbol is visible only inside this library", saving one table lookup.

The application-level counterpart is dlopen/dlsym: open a shared library at run time and call a symbol fetched by name — the minimal prototype of plugin systems and just-in-time compilation (JIT). Lab M4's crepl is exactly this combination: every line of code is handed to gcc, compiled into a .so, loaded and called with dlopen/dlsym — "there is no clear boundary between compiling and interpreting".

```c
#include <dlfcn.h>
#include <stdio.h>

int main() {
    void *h = dlopen("./libwheel.so", RTLD_NOW);       /* load at run time */
    if (!h) { fprintf(stderr, "%s\n", dlerror()); return 1; }
    int (*spin)(int) = (int (*)(int))dlsym(h, "spin"); /* resolve a symbol */
    printf("%d\n", spin(42));
    dlclose(h);                                         /* unload when done */
    return 0;
}
```

### 11.5 Takeaways

- An executable is essentially "a description of the process's initial state"; ELF is a powerful but complex format designed for machine efficiency, and the core concepts of linking and loading are code, symbols and relocation;
- linking = space allocation + symbol resolution + relocation; the loader lives in the kernel (binfmt_elf), and Shebang (#!) is another kernel-implemented binfmt;
- static libraries are self-contained, shared libraries save memory and can be upgraded; dynamic linking shares code through the GOT/PLT;
- ld-linux.so is the "loader outside the kernel", and the LD_* environment variables are a gold mine for observing and hacking;
- dlopen/dlsym moves "linking" into run time — the cornerstone of plugins and JIT.

### 11.6 Reading

- OSTEP Chapter 17, Free Space Management (the assigned reading for this lecture);
- Optional (not covered by the exam): Chapters 18–23 — paging and the TLB, advanced page tables, swapping mechanisms and policies, complete VM systems;
- the manual pages of man 8 ld.so, man 3 dlopen, readelf(1) and objdump(1).
