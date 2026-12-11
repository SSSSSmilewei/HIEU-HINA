> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 6 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 6: The Address Space of a Process

### 6.1 A Process Has "Memory"

The previous lecture established the three syscalls of process management: fork(), execve() and _exit(), which copy, reset and delete the program state. Back in CrazyOS, a look at the process struct reveals a detail we glossed over: a process has "memory".

```c
#define MEM_SIZE   (1 << 20)
#define MEM_OFFSET 0x80000000u
#define STACK_TOP  (MEM_OFFSET + MEM_SIZE)

struct proc {
    struct CPUState cpu;  // points to mem[MEM_SIZE]
    uint8_t mem[MEM_SIZE];

    // OS-internal state (pid, buf, buf_len, ...)
};
```

Code (the instruction sequence), data, the heap, the stack, ... — they all live inside the same "memory". It is addressed starting from 0x80000000, and STACK_TOP marks its very top, where the stack sits and grows downward. This "exclusive, contiguous memory" of every process is today's protagonist: the address space of a process.

### 6.2 Address Spaces and Pointers

The textbook definition: the address space is the independent, contiguous range of virtual memory addresses the OS provides to each process — hence "virtual address space". Its core roles are three: isolation and protection — address spaces of different processes are independent, and one process's wild pointer cannot reach anyone else; manageability and extensibility — the program believes it owns a huge contiguous memory, while the OS actually provides it on demand; controlled sharing — limited sharing is allowed on the premise of isolation. But rather than reciting the definition, build the understanding from a more intuitive angle: the address space is exactly the mem array inside struct proc in CrazyOS, and pointers are the way to access it. The definition is "summarized backwards"; below we take a "construct forward" angle and re-invent it.

```c
volatile char *ptr = input();
*ptr;  // load
*ptr = 1;  // store
```

(Quick Quiz: why volatile? — without it, the compiler optimizes away a memory access with no side effects, and the load/store we want to observe disappears.) Try an experiment: point a pointer at code, at data, and at the stack; print the addresses and read bytes out of them; then verify that the bytes read through a pointer to main really are main's machine code. You will find that every byte exists for a reason.

So where does every byte of a process's memory actually come from? Who decided? There is no magic in the computer world, and this question has an exact answer:

- What a byte "is": a byte carries no type by itself; whether a stretch of bytes is treated as instructions or data is decided by the CPU's instruction set (ISA);
- Where a byte "lives": decided by linking and the executable file format — compiling and assembling produce sections (.text, .rodata, ...), and the linker decides where each of them finally lands;
- What a byte "initially contains": decided by the OS loader and the ABI conventions — the loader maps the executable's PT_LOAD segments, zeroes the bss, sets the initial CPU state (PC, SP), arranges argc, argv, envp and auxv on the stack, and delimits dynamic regions such as the heap and the stack.

At the instant right after execve(): the "Process Initialization" section of the System V ABI specifies part of the registers and the initial stack (the strings inside argv and envp live on the stack), the PT_LOAD segments of the executable specify which parts of the file land at which addresses, and memory is divided into segments, each carrying its own access permissions (rwx). Concept is concept, implementation is implementation — write a tool that parses /proc/[pid]/maps, print a real process's address space, and check it segment by segment.

In class we ran exactly that exploration: a command-line tool takes a PID, parses its address space, prints what each segment is, and disassembles the first few bytes of every executable region. The picture you get is roughly this: at the low end sit the read-only code and read-only data, then the read-write global data, with the heap growing upward above them; across a huge gap lie the mappings of the shared libraries; and at the very top sits the stack. "Code, data, heap, stack" turns from a slogan into a real map you can check line by line.

### 6.3 The Address-Space API: The mmap Family

What if the program starts from minimal.S — a tiny assembly program that only calls the exit syscall? The address space then holds almost "nothing"; where does the memory you malloc() come from? The MMU is the pair of "VR goggles" the OS forces onto every process: the memory a process sees is an illusion mapped by the OS, and since the OS configures the illusion, there should be a syscall to configure it. (Quick Quiz: if this API were yours to design, what would it look like?) UNIX's earliest answer was brk/sbrk — set a "break" right after .bss and move it to extend the region; the modern answer is the mmap family:

```c
// map
void *mmap(void *addr, size_t length, int prot, int flags,
           int fd, off_t offset);
int munmap(void *addr, size_t length);

// change permissions of a mapping
int mprotect(void *addr, size_t length, int prot);
```

These three syscalls add, remove and modify stretches of accessible memory on struct proc: mmap() creates a new mapping, munmap() removes one, and mprotect() changes permissions. The parameters hide the ingenuity of the design: prot specifies the rwx permissions; MAP_ANONYMOUS in flags requests "anonymous" memory unrelated to any file, while passing an fd "moves a file into" the address space; addr is merely a hint and the OS may choose another address, and only with MAP_FIXED does the mapping land on the exact address — overwriting whatever mapping was there, so be careful. For the remaining behaviors, have an AI read the manpage for you, or read man mmap yourself.

### 6.4 "Fake" Memory: Allocation on Demand

The most magical property of mmap() is how "instantly" it completes: request several gigabytes of memory and the syscall returns at once — while at that very moment the process may hold no physical memory at all. Everything is merely "booked on the ledger"; the first real access to a page raises a page-fault exception, and only then does the OS hand over physical pages. That is the point of virtual memory: the address space records a promise, while the physical world may temporarily hold nothing; isolation lets every process do as it pleases inside its own space, and "fake memory" makes those promises almost free.

Almost every memory-related feature bottoms out in mmap:

- Memory allocation: the allocator asks the OS for huge chunks and slices them up for malloc(); brk/sbrk is retained, but is itself implemented over mmap;
- Memory-mapped I/O: map a device as if it were a file, for example /dev/gpiomem;
- Shared memory between processes: shm_open() returns a file descriptor, and after mmap the two processes share the same memory;
- Just-in-time compilation (JIT): generated code sits in writable pages until mprotect() marks them executable and execution jumps in.

AddressSanitizer's shadow memory is allocated with mmap — one strace shows it. Another direction is "treat a huge file as an array": map the entire file into the address space and touch only a small part of it — one more footnote to "Everything is a File". The in-class demo maps an entire block device (a 128 GiB /dev/sda) and reads only the first 512 bytes: the mapping itself moves no data at all — the bytes actually touched are fetched from disk on demand.

### 6.5 "Invading" Address Spaces

Since every process has its own address space, can a process reach into someone else's? Yes — that is exactly how gdb works. The OS provides procfs, ptrace, process_vm_writev, shared memory and other mechanisms for cross-address-space access, and understanding them is understanding debuggers. The OS course holds no mystery: once you understand these mechanisms, what a debugger can do, you can do too. Game trainers are the "civilian application" of the same principle: the Game Genie of the cartridge era was a look-up table plugged between the cartridge and the console — when the CPU read address a it should have gotten x, and the table replaced it with y, physically hijacking memory; and "plugging in the cartridge" itself looks a lot like an mmap(NULL, rom_size, PROT_READ | PROT_EXEC, MAP_PRIVATE, rom_fd, 0). On the software side, Game Wizard, Cheat Engine and Kingsoft's game wizard behave like "gdb scripts customized for a particular game": you enter a game with EXP 4,950, kill one monster and it becomes 5,100; scanning the whole address space finds exactly one int *p that matches, you overwrite it with 1,000,000, and one more small monster takes you to the top level.

Memory scanning does not work on every game, though — if the state is rebuilt into a fresh object every frame, "finding the changed number" fails; "speed hack" tools simply patch every time-related syscall (sleep, alarm). In the end, all of these are cheats that "need a deeper understanding of the program's semantics". AI is driving that understanding's cost off a cliff: retro-replaying any old game (reverse the game state, re-render, alter the game process), AI game assistants, and software-hardware hybrid applications are all within reach; the ultimate "cheat" is a fake memory controller (double-write memory mirroring) — long since more than a game cheat.

### 6.6 Takeaways

- Through virtual memory the OS gives every process an independent address space, achieving isolation and protection between processes; the "huge contiguous memory" a process believes in is mapped fake memory, allocated on demand;
- mmap/munmap/mprotect are the address-space management APIs: allocate, free, change permissions; nearly every memory feature is built on them;
- The OS also offers procfs, ptrace, process_vm_writev, shared memory and other mechanisms to reach into other address spaces — gdb and game trainers are their applications;
- The best way to understand the address space is hands-on: read /proc/[pid]/maps, read your own code through a pointer, and strace malloc.

### 6.7 Reading

- Textbook Operating Systems: Three Easy Pieces: Chapter 12 (Dialogue), Chapter 13 (Address Spaces), Chapter 14 (Memory API);
- Manual pages: mmap(2), mprotect(2), proc(5);
- The "Process Initialization" section of the System V ABI: the authoritative rules for initial registers and stack layout.
