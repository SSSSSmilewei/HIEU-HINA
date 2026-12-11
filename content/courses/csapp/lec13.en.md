> These lecture notes were compiled by the HINA Association from the CMU 15-213/18-213 Fall 2015 official slides and Computer Systems: A Programmer's Perspective (3rd edition) for bilingual teaching on this site; concepts and examples are the copyright of the original course staff and textbook authors, and are used for on-campus non-commercial study only.

## Lecture 13: Linking

Between typing `gcc hello.c` and seeing your program run, the machine quietly does a large piece of work you may never have inspected closely: it assembles the scattered object files produced by compilation into one executable. The assembly is the job of the linker. It is humble enough to be mistaken for part of the compiler, yet it holds several switches that can cause bizarre accidents: what happens when two files define a variable with the same name? Does it matter whether a library appears on the left or the right of the command line? Why does a program's memory footprint far exceed the sum of its code? This lecture brings the linker out from behind the curtain.

The linker deserves a lecture of its own for two reasons. First, it explains a core engineering mechanism — separate compilation — which lets us split a large program into many source files, compile each independently, and stitch them together at the end; with it, changing one file no longer requires rebuilding the entire project, and common functionality can settle into libraries for reuse. Second, it is the first crime scene of many "mysterious phenomena": duplicate symbol definitions, static-library ordering errors, global variables silently merged — with cryptic error messages to match. Half of understanding the linker is to use its benefits; the other half is to understand what it is telling you when it is angry.

### Why Linkers

Without a linker, every program would have to be one gigantic source file, changing one line would mean recompiling everything, and common utilities (printf, the math library, memory allocation) would have to be copied into every program separately. The linker underwrites three engineering pillars. Modularity: programs are decomposed into source files and libraries by function; teaming, reuse, and maintenance all proceed module by module. Incremental compilation: editing one file recompiles one object file, and the linker does the stitching — build times for large projects drop from hours to minutes. Sharing: libraries exist as single copies — a static library is shared on disk, and a dynamic shared library goes further, letting hundreds or thousands of processes share one copy of the code in memory.

The linker also quietly decides a program's size and startup speed: static linking sews everything shut at build time, so the product is self-contained and startup needs a single mapping, at the price of every program carrying its own copy of the libraries; dynamic linking defers the sewing to loading or even run time, adding a few startup steps in exchange for sharing disk and memory. The size comparisons and dependency-chasing problems later in this lecture all stem from this division of labor.

### When Does Linking Happen

"Linking" is not a single event; by timing it falls into three settings, and understanding their boundaries is this lecture's foundation:

- Compile time: static linking. While building, the linker merges relocatable object files and static libraries into a self-contained executable that needs no libraries at run time;
- Load time: dynamic linking. As the program starts, the loader notices the executable declares undefined symbols, maps in the required shared libraries, and binds them one by one;
- Run time: the program is already running and loads shared libraries on demand through the dlopen family of interfaces, resolving symbols as needed — this is how plugin systems work.

The dividing line among the three is "when are symbol references resolved". Static linking rewrites every reference to a concrete address at build time; dynamic linking defers this to loading or even to run time, trading runtime overhead and complexity for sharing of disk and memory. The later the deferral, the greater the flexibility — and the greater the complexity.

### What Linkers Do: Symbol Resolution and Relocation

The linker's job condenses into two great steps. Step one, symbol resolution: each object file carries two tables — definitions and references. Every symbol reference (a call to `printf`, or to `swap` living in another file) must be bound to exactly one symbol definition. Step two, relocation: the linker merges all input sections of each kind, assigns a runtime address to every symbol, and then rewrites each "address field left blank at compile time" in the instructions to the real address.

Why is symbol resolution a "problem" rather than routine bookkeeping? When the compiler meets a name the current file cannot define (say, a call to printf), it leaves an unresolved reference in the symbol table and a placeholder in the instruction. The linker must find a unique definition for every reference, or it reports an undefined reference; multiple candidate definitions also need adjudication, as the strong/weak rules below will explain. For the programmer, every name in C — functions, global variables, static functions, static globals — is a symbol, and all get squared away in this step.

A miniature ledger with just two modules: main.o references swap, and swap.o defines swap. The linker keeps the books: upon main.o, E = {main.o} (files to merge), D = {main} (defined), U = {swap} (unresolved); upon swap.o, E = {main.o, swap.o} and U empties — the books balance, and the reference has an owner. If a second module defining swap arrives now, two strong symbols collide and the error is immediate: the linker's ledger does not allow one debt with two creditors.

And relocation must exist because when the compiler compiles a single file, it has no idea where its code will land in memory, let alone where other files will be. So it writes every instruction that involves absolute addresses or cross-file jumps as a placeholder, and records in a relocation entry "which field of which instruction needs patching, and to which symbol's address". After merging sections and assigning addresses, the linker patches the placeholders one by one, following those entries.

The three kinds of object files the linker handles are really three uses of one data format:

| Kind | Extension | Produced by | Purpose |
|---|---|---|---|
| Relocatable object file | .o | compiler and assembler | merged with other relocatable files and libraries into an executable |
| Executable object file | none (a.out etc.) | linker | loaded into memory and executed directly |
| Shared object file | .so | linker -shared | special relocatable file, linked dynamically at load time or run time |

Points for telling the three apart: a .o's addresses are undetermined, so it cannot run; a .so plays a double role — it can join a static merge as a .o does, or be mapped into memory directly by the loader; and the executable carries one extra table, the program header table (the loading view), making it the only form the kernel can schedule directly. One container plays three roles, and that is what lets the toolchain interlock: compilers emit .o, ar packs .a, ld synthesizes executables or .so.

### The ELF Object File Format

On modern Linux, all three kinds use one container format: ELF (Executable and Linkable Format). It consists of an ELF header (metadata: file class, target machine, program entry point, and so on) followed by a sequence of sections — the smallest independent storage units in ELF, each with a name, a type, and contents. The ones you deal with most:

| Section | Contents |
|---|---|
| .text | assembled machine code |
| .rodata | read-only data: jump tables, string literals |
| .data | initialized (nonzero) global and static variables |
| .bss | uninitialized (or zero-initialized) global and static variables |
| .symtab | symbol table: name, section, size, defined/external attributes |
| .rel.text | list of relocation spots inside .text |
| .rel.data | list of relocation spots inside .data |
| .debug | debug symbol table, generated with -g |
| .line | source-line to machine-code mapping, generated with -g |

.bss deserves its own paragraph: it holds every global and static variable whose value is zero, yet occupies almost no file space — the file merely records "this much zeroed space is needed at run time". Why is that acceptable? Because these variables are zero anyway, and storing bytes and bytes of zeros is pure waste; when the loader brings the program in, it allocates the region and zeroes it in one stroke. The result is smaller files, faster copies, faster loading; the side effect is that .bss variables have no image in the file, so debuggers must locate them via the symbol table.

To see these sections with your own eyes, one line of binutils suffices:

```bash
gcc -c -g main.c        # produce relocatable main.o
readelf -S main.o       # list all sections with sizes
objdump -dx main.o      # disassemble .text with headers
```

The table printed by `readelf -S` gives each section's name, type, start address, and size; `objdump -d` disassembles .text, showing relocated positions as all-zero address fields annotated with symbol names — waiting for the linker to fill them in.

Two spots are worth pausing at when reading a real section table: first, the .bss row shows a Size but a "file size" of zero — direct evidence of the previous paragraph; second, in a relocatable file every section's address is 0 — addresses are born only after the linker merges and lays out sections, and the same table viewed in an executable finally has a meaningful address column.

A side note: the section names and symbol names live in the file too — section names concentrate in .shstrtab (the section-name string table), while the symbol names referenced by .symtab live in .strtab; the name fields in each table are offsets into that table rather than inline strings. When the linking lab parses symbols, it walks exactly this chain of indices.

### Symbols and the Symbol Table

The symbol table .symtab records four key pieces of information per symbol: the name, the value (usually an offset within its section, or an address), the size, and whether the module defines it or merely references it externally. By that last attribute, the symbols of a relocatable module fall into three families. Global symbols: functions and globals defined in this module and visible to others. Local symbols: static functions and static globals, visible only within the module — same names in different modules never collide. External symbols: referenced here but defined elsewhere, recorded as "undefined". A distilled example:

```c
int g = 7;        /* global symbol: defined here, visible everywhere */
static int h;      /* local symbol: visible only in this module       */
extern int e;      /* external reference: defined in another module   */
int f(void) { return g + h + e; }
```

When multiple modules merge, the genuinely tricky case is same-named global symbols, adjudicated by the strong/weak rules. The single criterion: an initialized global variable (like `int x = 1;`) is strong, an uninitialized one (like `int x;`) is weak. Function names are strong by birth. Three rules of adjudication:

- Multiple strong symbols with one name: link error (multiple definition) — two `int x = 1;` fail outright, which is the luckiest kind of failure, since the error is caught on the spot;
- A strong symbol versus weak symbols: the strong one wins, the weak ones silently step aside;
- Only weak symbols: any one may be picked (in practice, usually the first definition).

The danger hides in the second rule: if a.c says `int x = 7;` and b.c says `int x;`, both compilation and linking stay silent, and the two files end up sharing the same x — if the author intended two independent variables, the program has quietly gone wrong in a way no one can see. Such pits dug by "silent weak-symbol merging" are notoriously hard to debug, hence the engineering rule: define and initialize each global in exactly one file, and declare it elsewhere with extern. Modern toolchains have taken the rule's side: GCC 10 and later default to -fno-common, so duplicate weak definitions became errors instead of a silent pick.

Why does the weak-symbol design exist at all? The C standard knows nothing of strong and weak — this is a GNU toolchain extension descended from Fortran's COMMON blocks: several modules could each declare a same-named large array and the linker would merge them into one, saving duplicate memory. It inherited the flexibility, and it inherited the ambiguity — memory is no longer scarce, the ambiguity has become the main problem, and "off by default" is the new generation's verdict.

One more defensive rule matters just as much: make it static whenever possible. The fewer global symbols, the fewer conflicts the linker must adjudicate, and internal changes to a library never splash onto its users; "static-izing" is pulling privately owned names back out of the public symbol space — information hiding as it appears at the linking layer.

### Static Libraries and the Extraction Rule

The oldest way to let every program share common functions is the static library. It is really an "archived bundle": the ar tool packs a set of relocatable object files into one .a file and attaches an index recording which symbol lives in which member. A typical flow: pack addvec.o and multvec.o into libvector.a; when a user's main.o calls addvec, the linker consults the index, finds the member, and pulls in just that one object file for linking.

How does the linker decide whom to extract? It maintains three sets — E (object files to be merged into the executable), U (currently unresolved references), D (symbols defined so far) — and scans the command line left to right. Upon a .o file: add to E, record its definitions into D, and its undefined references into U. Upon an .a file: for each member ask "can you resolve anything still hanging in U?" — if yes, extract that member into E and update U and D; if no, skip the member entirely and never look back. So a library's position on the command line is a matter of life and death:

```bash
# OK: the object file creates unresolved refs, the library resolves them
gcc -static -o prog main.o ./libvector.a

# wrong order: the library is scanned while U is still empty
gcc -static -o prog ./libvector.a main.o
```

Why does the second command fail? While libvector.a is being scanned, U is still empty — main.o has not appeared, so nothing is unresolved; every member is skipped. By the time main.o introduces the unresolved reference addvec, the command line has been fully scanned, and the linker shrugs: undefined reference. Two field rules follow: put libraries at the far right of the command line (referenced after the referencing objects); when libraries reference one another, order them by dependency and repeat them if necessary (as in libx.a liby.a libx.a), or use --start-group/--end-group so the linker rescans the range.

The rules deserve one hands-on reproduction: link in both the correct and the wrong order and read the errors against the flow of the U set; then compare the size of the same program linked statically versus dynamically with size — the static product drags in all of libc and comes out more than an order of magnitude bigger; finally list the dynamic product's dependencies with ldd, the number-one diagnostic in deployment troubleshooting.

### Relocation

With symbols settled, relocation begins. Step one, merge same-kind sections: all input modules' .text pieces are concatenated into one big .text, likewise .data and .bss; after merging, each section has a definite start address and every symbol's runtime address is settled. Step two, patch: the compiler long ago logged every spot to fix in .rel.text and .rel.data; each entry reads "offset (which spot), symbol (whose address), type (how), addend A". On x86-64 the two most common types correspond exactly to two addressing styles. R_X86_64_PC32: PC-relative references used by calls and jumps, where the patched value is "the target's displacement from the next instruction"; R_X86_64_32: absolute references, where the patched value is the symbol's 32-bit absolute address. Let S be the symbol's final address, A the entry's addend, and P the address of the field being patched; the two types compute:

$$\text{PC32:} \quad \text{patched} = S + A - P$$

$$\text{ABS32:} \quad \text{patched} = S + A$$

Work a PC32 example. Suppose that after linking, main contains a 5-byte `call swap` at 0x4004e0: the opcode e8 takes the first byte, the 4-byte displacement field sits at 0x4004e1, and the next instruction is at 0x4004e5. The relocation entry says: field 0x4004e1, symbol swap, type R_X86_64_PC32, addend A = -4. The linker looks up swap's address S = 0x400500 and substitutes: patched = 0x400500 + (-4) - 0x4004e1 = 0x1B. Verify the execution semantics: a call's target is "address of next instruction plus displacement", i.e., 0x4004e5 + 0x1B = 0x400500 — exactly swap. The role of A = -4 is to compensate for the 4-byte gap between the field's own address and the next instruction.

ABS32 is far more direct. Suppose the data symbol buf lands at 0x6009a8; the placeholder in `mov $buf, %edi` is patched to patched = S + A = 0x6009a8 + 0 = 0x6009a8, and an instruction pointing to an absolute address is done. Relative references are compact and let code slide around in memory — ideal for calls; absolute references are direct and need no arithmetic — ideal for data addresses. The two types coexisting is the everyday shape of x86-64 code.

On a real machine you will mostly meet names like R_X86_64_PLT32 and R_X86_64_GOTPCREL in modern toolchains: they are variants of PC32 and "address via the GOT", serving position-independent executables (PIE). Modern distributions enable PIE by default — even the main program can be mapped at any base address like a shared library, at the cost of routing cross-global references through the GOT. The principle is unchanged; only the detour differs.

The two-step relocation mantra is worth memorizing: merge and assign addresses first, then patch per the entries. What the linker does here is "batch homework completion": the homework was assigned by the compiler (placeholder fields plus relocation entries), the answers come from the layout (every symbol's final address), and filling them in one by one closes the books — which is why relocation is the most mechanical step inside the linker: an error here almost always means symbol resolution or layout went wrong upstream.

### Executable Object Files and Loading

Linking complete, the executable object file emerges. It is still an ELF, but with the viewpoint switched: after the ELF header comes the program header table, describing the file's contents as a set of contiguous segments — say, a read-only executable code segment (.text merged with .rodata) and a writable data segment (.data merged with .bss), each entry recording file offset, memory address, size, and permissions. The kernel and loader work in segments; the linker and compiler work in sections; the two viewpoints are layered over the same file.

Turning it into a running program is loading. After you type ./prog, the shell forks a child, which calls execve and triggers the kernel's loader: create the process's virtual address space; map the executable's segments per the program header table — the code segment read-only and shared, the data segment private and writable; zero the .bss region; and finally arrange the environment variables and argument array (argv) on top of the stack and hand control to the entry point. That entry is not main but the startup code _start (from crt1.o), which calls __libc_start_main to initialize the runtime and then calls main — so main was never the true beginning.

A high-frequency misconception gets corrected here: "execve creates a new process". It does not create — it only changes clothes — PID, parent, and open file descriptors stay, and creating processes is forever fork's job. The shell's fork + execve combo is semantically a "new program" but physically "the old process in new clothes"; for the same reason, a child whose execve fails still must exit, or the parent's waitpid finds nothing.

### Dynamic Linking and Shared Libraries

Static libraries carry an inborn waste: every program using printf embeds its own copy of printf in its executable, duplicating it on disk and in memory; fix one bug in the library and every program using it must be relinked. Dynamic shared libraries defer linking into the running system: the library is no longer embedded in the executable, which instead carries only the note "I need libvector.so"; at startup the dynamic linker maps the library in and binds the symbols, and hundreds of processes can share the same physical copy of the library code.

The build-and-use commands:

```bash
gcc -shared -fPIC -o libvector.so vector.c
gcc -o prog main.o ./libvector.so
```

The first command produces the shared library; -fPIC requests position-independent code: the address where the library will be mapped is unknown, so instructions may not hard-code absolute addresses — every cross-module reference must be indirect. Data references go through the GOT (global offset table): once the loader knows the library's exact location, it fills the GOT's entries with the real addresses of the library's global data and external symbols, and the code merely fetches addresses from the GOT. Function calls detour through the PLT (procedure linkage table) with lazy binding: the address of an external function is resolved only on its first call, then written into the GOT, after which calls jump straight through — functions never called never pay any resolution cost.

There is a laziest tier too: run-time linking. The running program calls dlopen to load a .so, dlsym to look up symbols, and dlclose to unload when done — plugin and extension systems (browser plugins, dynamic modules of scripting languages, database extensions) almost uniformly work this way.

Flexibility is not free. Every cross-module call at run time either detours through the PLT or leans on binding done in a batch at startup; and at startup each .so must be found along a fixed order (rpath, LD_LIBRARY_PATH, the /etc/ld.so.cache list) — miss one file and the program refuses to start, the famous "dependency hell". Missing-library errors are the number-one deployment failure, and the remedies are either to complete the dependencies or to repackage statically: static deployment wins on self-containment, dynamic deployment wins on sharing and upgrading — each holds its own ground.

One more practical switch: setting the environment variable LD_BIND_NOW (or compiling with -Wl,-z,now) binds all GOT entries in one pass at startup, disabling lazy binding. A little startup time is traded for predictable call latency and a safer relocation mode — a common configuration for services sensitive to latency jitter.

### Library Interpositioning in One Paragraph

The linking machinery leaves a back door called library interpositioning: a program's calls to some library function get intercepted by your own wrapper, which does private work and then calls the real function. malloc statistics and leak hunting are built on it. Interposition can happen at compile time (-D macro substitution), at link time (--wrap), or at run time (LD_PRELOAD makes your library resolve before the real one) — once you understand the rules of symbol resolution, you can see exactly at which step of the linking pipeline each of these switches operates.

### Summary

The linker stitches together the world of separate compilation: symbol resolution binds each reference to a unique definition (the strong/weak rules and library extraction rules do the adjudicating), relocation patches placeholder addresses into real ones (PC32 relative, ABS32 absolute), and ELF is the container shared by all three kinds of object files; static libraries embed wholesale, shared libraries share at run time, and GOT/PLT underpin position independence and lazy binding. The next lecture leaves "how programs are stitched" for "how the operating system interrupts and schedules programs" — exceptional control flow.

## Official Materials and Corresponding Textbook Sections

This lecture covers textbook sections 7.1–7.6 (linkers, object files, symbols, relocation, executables, static and dynamic libraries); section 7.10 (library interpositioning) is optional further reading.
