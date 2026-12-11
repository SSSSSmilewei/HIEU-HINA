> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 3 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 3: The Operating System from the Hardware's Perspective

Before the lecture proper, one methodological aside: this is the era of "intelligence is cheap" — if sample code will not run for you, do not panic; hand the context to an AI and let it ask follow-up questions; that too builds correct concepts, and the lecturer does exactly this himself. A quick review of the map left by the previous lecture:

- Software (C/SimpleC, Python, ...): initial state is `stack=[main(argc, argv)] + globals`; transition is executing one statement;
- Hardware (x86, RISC-V, ARM, ...): initial state is CPU Reset; transition is executing one instruction or responding to one interrupt;
- The operating system: the program that lets software run on hardware; the syscall instruction hands control over to it.

### 3.1 The Hardware Has No Idea the OS Exists

The hardware view of the OS compresses into one sentence: **the hardware has no idea whether an operating system exists** — I am a merciless instruction-executing state machine; I execute whatever instruction I see. This is the deepest abstraction in computer systems: abstraction is the fundamental way to isolate complexity; a lower layer need not know how the upper layer uses it, it just "mercilessly provides the service". System calls work this way, instruction sets work this way, and so does every layer of a computer system; the ability to design abstraction layers matters equally to engineers and to Agentic AI.

But the "merciless executor" model skips some important details. If the program is a single `jmp .` (jump to itself), does the machine not deadlock forever? How does the OS ever "squeeze into" the CPU? Through the mechanisms coming up next.

### 3.2 The CPU: Executing Instructions and Answering Interrupts

The state machine model of a computer system is one layer more complex than that of a program: its state splits into "internal" and "external".

- Internal state: the values of registers and memory — small enough to fit in one struct;
- External state: the entire outside world — registers living on devices (reachable through memory-mapped I/O), plus the interrupt and reset lines; the objective reality the computer cannot fully control.

```c
struct CPUState {
    uint32_t regs[32], csrs[CSR_COUNT];
    uint8_t *mem;
    uint32_t mem_offset, mem_size;
};
```

Exchanging data with the outside is how a computer affects the world. The simplest example is GPIO: write a number to a mapped address and a pin of the CPU changes its level. The remaining conceptual questions (which GPIOs this board has, what they can do) can be settled in a chat.

```c
gpio_set_value(GPIO_23, 1);  // write a register, a physical pin changes
```

Interrupts "interrupt" the CPU from outside: after each instruction, the processor checks the interrupt line; if a request is pending, it jumps to the interrupt vector.

```c
if (intr) goto vec;  // checked between every two instructions
```

Device interrupts do not wire straight into the CPU: a real machine has an interrupt controller (from the classic PIC to today's APIC on x86) that collects requests from devices, arbitrates by priority, routes them to a processor, and supplies the vector number. With the two transitions "execute an instruction" and "answer an interrupt", the CPU is at once a sealed state machine and a citizen of the outside world. Multiple processors? Imagine "each time, pick one processor and execute one of its instructions" — we return to this in the concurrency thread (Lecture 13).

The initial state is equally well defined: CPU Reset is behavior specified by the architecture — which values the registers take and from which address fetching begins are all written down. That is why old PCs had a Reset button: however deranged the machine becomes, one press returns it to a definite state. Curious what x86, ARM, and RISC-V each do at reset? Hold the correct concept; the rest you can safely leave to an AI with the manual.

### 3.3 From the 1-Bit Cell to the Disk

The hardware world deserves one "build it from zero" walkthrough. Every memory device starts from a physical gadget that can hold one bit:

- **Registers and SRAM**: transistor circuits with two stable states — fastest, most expensive, and gone at power-off;
- **DRAM**: one capacitor per bit — it leaks, so it must be refreshed periodically; dense and cheap, it is main memory;
- **SSD**: floating-gate transistors trap charge inside an insulator — data survives power-off; fast, but writes wear it out;
- **Magnetic disk**: magnetic domains on platters record the bits; the mechanical motion is what costs milliseconds.

| Medium | Recording principle | Access latency (order of magnitude) | Survives power-off |
| --- | --- | --- | --- |
| Registers/SRAM | transistor bistability | nanoseconds | no |
| DRAM | capacitor charge | hundreds of nanoseconds | no |
| SSD | floating-gate charge | hundreds of microseconds | yes |
| Disk | magnetic recording | milliseconds | yes |

This table is where the persistence thread (Lecture 23) begins: a disk's milliseconds come from mechanics — one access spans seek, rotation, and transfer, and the entire design of file systems and databases is an elaborate cover-up for those milliseconds. Worth admiring: from the 1-bit gadget to the disk, every layer is engineering effort to make "holding two states" bigger, faster, and cheaper; there is no magic in the computer world, only physics.

### 3.4 volatile and Memory Ordering

The first trap of programming devices: accesses to MMIO registers have side effects — one read of a status register "consumes" one datum. Compilers, however, assume "reads are idempotent": they may merge two reads in your loop into one and cache the value in a CPU register.

```c
while (*status == BUSY);                   // may read only once, then spin forever
while (*(volatile int *)status == BUSY);   // volatile: every access really happens
```

volatile tells the compiler: every access here must really happen — no merging, no caching. But note: volatile constrains only the compiler, not the processor. Modern CPUs execute out of order and buffer writes; another processor (or a device) may observe accesses in an order different from the program's. On weakly ordered architectures (ARM, RISC-V) you need memory barriers to pin the order; x86's memory model is stronger, but with exceptions too. Multiprocessor consistency is the proper subject of the concurrency thread (Lectures 14–17); here we only plant a seed.

### 3.5 Programming the CPU vs. Programming the OS

| | Programming the OS | Programming the CPU |
| --- | --- | --- |
| Entry | main(argc, argv) | wherever PC points after CPU Reset |
| Runtime | the C standard library ready to use | implement everything yourself |
| Services | the system call API | direct access to devices and memory maps |
| Who is present | the OS may take over at any moment | just you and the hardware |

Programming the OS (hosted): the world before main is prepared by the runtime and the operating system, and you face a layer of "objects + APIs". Programming the CPU (freestanding, bare metal): no main, no library, no syscalls; startup code, linker scripts, and serial printing are all on you. Firmware, boot loaders, operating system kernels — the protagonists of the rest of this course — all live on the bare-metal side; understanding them means understanding "the world without an operating system".

### 3.6 Firmware: The First Code After CPU Reset

Back to the question we skipped: what code actually sits at the memory PC points to after CPU Reset? The answer: the system vendor's code. The motherboard maps a piece of special read-only memory to the reset address, and this code is born owning the machine's full control — it is the firmware.

Firmware performs hardware scanning, initialization, and configuration (some settings take effect only after a reboot), and — loosely speaking — loads the operating system. Early firmware was ROM; upgrading meant swapping chips. Today firmware updates online, which opened a new class of security problems (see CIH below). QEMU even lets you skip the firmware and load a kernel directly — a convenient back door for watching machines boot.

You have probably met firmware in person: press Del, F2, or F12 at power-on and you get a menu that "sees" the hardware directly — CPU feature switches, fan curves, memory timings. The legacy BIOS was the 16-bit resident I/O routines of the DOS era and powered the golden age of "compatible PCs"; today's UEFI offers far more — device drivers, PXE network boot, Bluetooth keyboards are all its stage.

How does firmware load an operating system? The classic IBM PC convention: the BIOS loads the first sector of the disk (512 bytes, must end with the magic 0x55 0xAA) to 0x7c00 and jumps there. We can handcraft a minimal boot sector:

```bash
# a 512-byte boot image: "jmp ." + 508 zero bytes + the 55 AA magic
(printf "\xeb\xfe"; cat /dev/zero | head -c 508; printf "\x55\xaa") > a.img
```

The leading bytes 0xEB 0xFE encode `jmp .` — an "operating system" that only spins. Want to see exactly which firmware instruction carried those 512 bytes into memory? A computer systems axiom holds: if you can think of it, someone has done it — QEMU plus the watchpoints you learned in Computer Systems Foundations (with an init.gdb to script your gdb) catches the "load" red-handed.

Real booting is a relay: Grub's Stage 1 scans the disk within 446 bytes, finds and loads the next stage (Stage 1.5, depending on the file system), Stage 2 shows the familiar OS selection menu, and finally the Linux kernel gets loaded — suddenly "booting" feels easy. RISC-V's counterpart is the open-source firmware OpenSBI: it implements the Supervisor Binary Interface specification, hands the OS a hardware abstraction, and is widely used on development boards and embedded systems.

A piece of history worth remembering: in 1998 a Taiwanese undergraduate wrote the CIH ("Chernobyl") virus, which exploited the writable firmware of the day to write destruction into the flash — a broken board meant physically replacing the chip. Today's answer is to accept only trusted firmware updates: digital signatures (public-key cryptography, the same lineage as HTTPS) and hardware Boot Guard. Incidentally, firmware-destroying malware has all but vanished — today's attackers care more about privileges, privacy, and wallets. Lecture 28 (security) returns here.

### 3.7 Takeaways

- Hardware is a merciless instruction-executing state machine; it has no idea whether an OS exists;
- Internal state is registers and memory; external state is devices and interrupts — interrupts let a sealed state machine be interrupted by the world;
- Every layer of the storage world is a physical "hold one bit" gadget: SRAM, DRAM, SSD, disk, each an order-of-magnitude trade-off;
- volatile constrains only the compiler; cross-core, cross-device ordering needs memory barriers;
- After CPU Reset the firmware runs: it initializes hardware and loads the OS; the OS itself is just an ordinary program that took over interrupts and I/O — after boot, it becomes a collection of interrupt handlers.

### 3.8 Reading

- With an AI's help, study the execution model of an architecture you like: CPU Reset behavior, interrupt handling, privilege levels;
- Read about how BIOS/UEFI work;
- Try compiling OpenSBI and understand how firmware is built and linked;
- If you have spare energy, page through the Intel SDM ("The Friendly Manual") — the lecturer's old needle-in-a-haystack sanctuary when learning systems programming.
