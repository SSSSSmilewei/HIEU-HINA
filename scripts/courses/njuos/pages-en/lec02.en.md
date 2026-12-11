> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 2 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 2: The Operating System from the Application's Perspective

### 2.1 A Program Is a State Machine, Down to Every Bit

The previous lecture established the course's most important viewpoint: a program is a state machine. This lecture makes it concrete — this course will tell you exactly what a program is, well-defined down to every bit, and doubles as a first lesson in "formal semantics". The definition of the operating system in OSTEP is a good starting point: an operating system is a body of software responsible for making it easy to run programs (even allowing you to seemingly run many at the same time), allowing programs to share memory, and enabling programs to interact with devices.

For "what is a program", the state machine model gives three things:

- **State**: a sequence of stack frames `[StackFrame, StackFrame, ...]` plus the current values of all global variables — not the vague "variables + stack + PC";
- **Initial state**: exactly one stack frame `main(argc, argv)`, the program counter at the start of the function, and every global variable at its initial value;
- **State transition**: execute the statement at the current PC of the top frame. The step is completely mechanical: many architectures provide a single call instruction that saves the return address, pushes a new frame, and jumps, all at once.

To make "executing one statement" mechanical enough, run a thought experiment: any C program can be rewritten so that each line does exactly one small thing (call it SimpleC). With SimpleC we can interpret a C program one step at a time, exactly like an instruction-set emulator:

```c
while (1) {
    stmt = fetch_statement();   // fetch the next statement
    decode_and_execute(stmt);   // execute it, state moves forward
}
```

We do not have to actually build that interpreter (though spending some tokens to have an LLM write a PicoC would work too); the cheaper way is gdb: rewrite the program in SimpleC style, single-step it in gdb, and you have "collected" the states and transitions of the running program — you have personally served as the interpreter. What gdb does has always been the same three things: pause the state machine, take a look, execute one more step.

### 2.2 Function Calls: A C Function Is Not a Mathematical Function

Many students first hit a wall at the Tower of Hanoi because a C/C++ "function" is nothing like a mathematical function: mathematical functions have no order of evaluation, C functions execute in a strict sequence, and they can carry global side effects (printf being the classic). Take the Fibonacci recursion everyone knows:

```c
int x = f(n - 1);
int y = f(n - 2);
// the C standard does not fix the order of the two calls
return x + y;
```

For Fibonacci, swapping the two calls changes nothing, and `return f(n - 1) + f(n - 2);` is equally fine. Hanoi is different — the side effect of printf makes the order of calls part of the program's behavior. Better still, the C standard does not even guarantee left-to-right evaluation of the two sides of the addition (modern compilers usually call in the natural order and avoid aggressive optimization, so that the behavior stays understandable).

The in-class "ultimate exam question" pushes this to the extreme — two mutually recursive functions:

```c
int f(int n) { return (n <= 1) ? 1 : f(n - 1) + g(n - 2); }
int g(int n) { return (n <= 1) ? 1 : f(n + 1) + g(n - 1); }
```

It does not test cleverness; it tests whether you truly believe "program = stack frames + mechanical transitions": honestly push the frames on paper (or in gdb) and the call sequence comes out right. The slides show a fun comparison table: model generations from late 2022 to the newest ones went from only managing Hanoi to gradually answering this question — machines, too, must first internalize "a function call is a state machine transition" before they can solve it.

### 2.3 The Compiler: Translation Between Two State Machines

Programs ultimately execute on a computer. What is a "compiled" program? Another state machine: the CPU is a merciless executor of instructions — fetch, decode, execute, repeat. Each SimpleC step translates almost verbatim into machine instructions, so the compiler's task becomes precise: given one input state machine, output an equivalent state machine.

"Correct compilation" thereby gets a strict definition: under any input, the compiled program behaves equivalently to the original — same output, same termination behavior, with equivalence judged by an identical sequence of external API calls. The definition leaves the compiler real room to optimize: assuming the program terminates, any computation that never reaches the outside world is dead code (dead code elimination) and can be erased wholesale. The famous quip "compilers cannot turn bubble sort into quicksort" described the conservative optimizers of the past; today that boundary is being redrawn.

There is a charming piece of evidence that "the CPU is just a state machine too": a single-header RISC-V32IMA simulator written in C (derived from mini-rv32ima), because it implements M-mode, can run almost "arbitrarily complex" programs — including a MMU-less Linux. Implement instruction execution as a mechanical loop, and no magic is left in the machine world.

### 2.4 The Minimal Program and System Calls

As Computer Systems Foundations told you: execution begins at `_start`. Can we then build a "minimal" program that owns the machine from the very first moment?

```c
void _start() {
    // the ELF entry point; no libc, no runtime
}
```

A real problem surfaces immediately: a program cannot "stop" by itself. There is no "power off" instruction in the instruction set — so how does the operating system cut the power after all software has shut down? A program cannot exit or halt on its own; it must ask the operating system:

```asm
movq $SYS_exit,  %rax   # syscall number in %rax
movq $1,         %rdi   # argument: exit status = 1
syscall                 # hand the state machine over to the OS
```

That is a system call: syscall on x86-64, ecall on RISC-V, svc on ARM. To an application it is a "special instruction" unlike all others — the only thing that can break the boundary of the program's state (memory + registers): put the arguments in registers, execute the instruction, and the operating system takes over — it may change the program's state arbitrarily or simply terminate it.

The lecturer's analogy is exact: "general anesthesia". You lose all control of yourself and hand your authority to people with higher privileges; the jump target of the "anesthesia" is hard-wired by the operating system and the program has no say; the service returns when done — and in between, the operating system can do anything: you might wake up fine, wake up altered, or never wake again. In state machine terms: a system call is the application's state machine voluntarily requesting the operating system's state machine to modify its transitions. By the lecturer's account, this is the single most important slide of the entire course.

### 2.5 The World of Applications: The OS = Objects + APIs

We talk about operating systems every day, yet we never feel them — what we feel are the programs running on top. They fall into three rough groups:

- **Applications**: editors and IDEs, compilers and debuggers, browsers, office and media software, ...;
- **Utilities**: GNU Coreutils (`ls`, `cat`, `grep`, ...), binutils, package managers and network tools, shells — the Swiss army knife of the system;
- **Daemons**: the systemd family, sshd, dbus, security components, ... — no interface, yet the pillars that keep the system alive.

Are these programs any different from the minimal one you wrote? The short answer: no. Every program is a state machine. An executable (ELF) is a "description of the state machine's initial state": entry address, instruction sequence (ordinary instructions and system call instructions), data. Opened in a text editor it looks like garbage, but its structure is fully determined and parseable with tools. And every program lives the same life: another process's execve sets it to its initial state, it alternates "computation + system calls", and finally exits via exit_group.

What the operating system provides for all of this is a set of objects and APIs that operate on them:

- Process management: fork, execve, exit, ...
- File and device management: open, close, read, write, ...
- Memory management: mmap, brk, ...

Surprised? Browsers, games, antivirus software, window managers — all of them use exactly these APIs: a window manager drives the display device directly (read/write/mmap — if you can draw one pixel you can draw anything); a task manager walks the process objects the OS exposes; antivirus software does static file scanning (read) and proactive defense (ptrace). Application = computation + OS API, nothing else. The operating system's job is to provide abstractions that make applications comfortable — and that is what this whole semester is about.

### 2.6 Opening Programs with strace: Everything Is a File

This course also builds your "toolkit" mindset. Trace literally means "follow from beginning to end"; the most powerful instrument for observing a program is strace — the system call tracer, which prints every interaction between the program and the operating system (the syscall sequence of the state machine's execution):

```bash
strace ./hello                      # every syscall of a minimal hello world
strace -f gcc hello.c               # gcc spawns children; -f follows them
strace -f gcc hello.c 2>&1 | vim -  # pipe the trace into your editor
```

Run it on a minimal hello world and you see the program's "real life": execve loads it, mmap carves out memory, write prints, exit_group quits. `strace -f gcc` is more fun: the compiler keeps spawning new processes, and the UNIX philosophy shows up again — pipe the trace into less or `vim -`, and filter live with `%!grep` inside the editor. This used to be the "magic" of the OS course; today AI knows it too. Graphical programs do not escape either: the lecturer traced an X11 editor, xedit, and what appeared was not "drawing windows" but X11 protocol messages going back and forth over a socket to the X-Window server — a graphical program is still "computation + system calls".

Which leads to the UNIX world's famous line: Everything is a file. Files, devices, pipes, terminals — the operating system abstracts them all into "objects you can open, read, write, and close", one set of APIs for every kind of I/O. Every interaction you will ever have with the computer world bottoms out in these objects and operations.

### 2.7 Takeaways

- A program = a state machine: a sequence of stack frames + globals; executing statements is mechanical transition; gdb is a manual stepping interpreter;
- A C function is not a mathematical function: evaluation order, side effects, and call sequences are part of program behavior;
- A compiler translates between state machines; equivalence is judged by identical external API call sequences;
- The system call (syscall/ecall/svc) is the only boundary between application and OS: arguments in registers, the OS takes over, anything can happen;
- The application view of the OS = a set of objects + APIs; strace confirms that real applications are just computation + system calls, and Everything is a file.

### 2.8 Reading

- Spend some time talking with an AI about GNU Coreutils and Binutils to build a sense of "which command-line tools live within arm's reach", and let it walk you through playing with them;
- Browse the gdb manual's table of contents and read the chapters that interest you, such as Reverse Execution and TUI;
- For a command-line tool you like, read its simplified implementation in busybox or toybox (toybox now ships with Android as its command-line toolkit).
