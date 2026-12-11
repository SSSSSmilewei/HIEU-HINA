> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 5 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 5: Programs and Processes

### 5.1 Virtualization: The Main Feature Begins

The previous lectures established the two viewpoints of this course: in the application view, the operating system is a set of objects plus the APIs that operate on them; in the hardware view, the operating system is "a program that executes instructions starting from CPU reset". Both have precise mathematical models — an application executes statements one by one starting from main(argc, argv), and the machine executes firmware instructions one by one from the reset state. With these models in hand, the course now enters its first thread, virtualization, and one of the most fundamental abstractions the OS provides: the process.

Virtualization sounds like a crazy idea: abstract the physical computer into multiple virtual computers, so that every program runs as if it owned the whole machine. The good news is that we are fully capable of implementing it ourselves. Recall the non-recursive Tower of Hanoi: if we can simulate "another program" inside our own program — pick a program, execute one statement — haven't we just implemented "an operating system"?

```c
while (1) {
    p = pickup_one();
    p->single_step();
}
```

That is the main loop of an operating system; a real OS merely replaces "single step" with "run on a CPU for a while". In class we take the idea seriously: CrazyOS, built on the mini-rv32ima emulator, loads the binaries named by argv, executes RISC-V instructions one by one, and handles the system calls they issue. From this lecture on, the course runs in "implement something every lecture" mode — every class pushes the capability boundary of your programming a bit further.

### 5.2 Programs and Processes: A Running State Machine

Start from the simplest possible program:

```c
#include <unistd.h>

int main() {
    while (1) {
        write(1, "Hello, World!\n", 13);
    }
}
```

A program is a static description of a state machine's semantics: it spells out the initial state and the transition rules, but the program itself is only a file on disk — nothing has "happened" yet. When a program runs, it becomes a process: a state machine instance in progress. The same program can run in several copies at the same time, and each copy is an independent process.

A process is the runtime state of a program as it evolves over time. Besides the program-visible state (registers and memory), the OS maintains additional state for every process that applications cannot see directly: the PID, the parent PID, open files, signal settings, ... In CrazyOS these are exactly the fields of the process struct other than the memory buffer.

Ask the right question and you get the best answer: in a real operating system, what state does a process actually have? Don't memorize the answer — explore: write a C program that, without calling external tools, gathers and displays as much of the invisible OS state of a process as possible:

- The /proc filesystem keeps a directory /proc/[pid]/ for every process; with the ordinary file APIs readdir, open and read you can read a process's command line, memory maps and open files — a treasure trove;
- A set of ready-made syscalls: getpid(), getppid(), getpgrp(), getsid(), getuid(), geteuid(), getgid(), getegid(), ... They belong to different OS subsystems and will be introduced as they become relevant.

### 5.3 The Three Process-Management Syscalls

The OS is the manager of state machines, so process management is state-machine management. The intuitive design is a pair of APIs: spawn(path, argv) creates a new state machine, and _exit() destroys one. That is a reasonable design — roughly what Windows does. But UNIX gave a very different, and much crazier, answer:

| Syscall | Semantics | Key details |
| --- | --- | --- |
| fork() | Copy the state machine | Returns 0 in the child, the child's PID in the parent; -1 plus errno on failure |
| execve() | Reset the state machine | Where argv and envp come from; OS state (PID, cwd, open files) is kept |
| _exit(status) | Destroy the state machine | Exits immediately, leaving the exit status for the parent to read |

fork() immediately copies the current state machine, and the copy is complete: every register and every byte of memory. Three points deserve attention. First, a process also has OS-side state (the parent PID, open files, signals, ...), and what exactly gets copied must be checked item by item. Second, on failure fork() returns -1 with the reason in errno (man fork). Third, once two identical state machines exist, the return value tells them apart: fork() returns 0 in the newly created process, while the process that called fork() receives the child's PID — and the "parent-child relationship" is thereby established.

The creation relations of processes form a process tree. Suppose A creates B and B creates C: if B terminates, what is C's parent? It looks simple — "just move C up one level"; in reality it is subtle — a terminating child notifies its parent through the SIGCHLD signal, the parent may catch that signal and decide what to do, and blindly "moving up" may deliver the notification to the wrong process. The only way to find out is an experiment: build a five-level process tree, exit some of the processes at random, and observe how the parent-child relations change.

### 5.4 Uses (and Costs) of fork()

fork() copies an entire state machine at once, which looks both brutal and expensive — but it is precisely a "snapshot" primitive, with far more uses than you would expect:

- Fork bombs: 1 becomes 2, 2 becomes 4 — exponential growth that devours resources like "nuclear fission". They used to freeze systems completely; today Linux's OOM protection keeps machines from dying so easily;
- Preprocessing shared data: compute a prime table in the parent first, then fork children to process segments of it, each born with that read-only data. A cooler example is Android's Zygote process, which turns cold app starts into warm ones;
- Parallel search: depth-first search must save the "current search state" for every branch, and fork() happens to take a complete snapshot per branch, enabling parallel search;
- Fault tolerance and sandboxes: fork a checkpoint periodically, and after a crash resume from the checkpoint.

### 5.5 execve(): The Only Way to "Execute a Program"

```c
int execve(const char *filename,
           char *const argv[], char *const envp[]);
```

execve() resets the current process to the initial state of "the state machine described by filename". "Reset" has a precise meaning. The program-side state is replaced wholesale: argv becomes the arguments of main — the years-old question "where do main's arguments come from" is answered right here; envp is the environment (PATH, PWD, HOME, DISPLAY, ...; inspect it with the env command), and the shell's export is precisely its instruction to set these variables when creating children; code and data are loaded into memory, with the PC placed at the program entry. The OS-maintained state, on the other hand, is untouched: the PID, the current directory and open files all survive — and since programmers keep forgetting to close files, the O_CLOEXEC flag of open() was added later.

execve() is the only syscall that can "execute a program", which is why it is also the first syscall in the strace of every process. The PATH environment variable is a ready-made example: run strace on gcc and watch the assembler being tried one by one:

```text
execve("/usr/local/sbin/as", ["as", "--64", ...
execve("/usr/local/bin/as", ["as", "--64", ...
execve("/usr/sbin/as", ["as", "--64", ...
execve("/usr/bin/as", ["as", "--64", ...
```

The search order is exactly the order of the directories in PATH. Empty the PATH and run gcc, and it immediately loses the assembler:

```bash
$ PATH="" /usr/bin/gcc a.c
gcc: error trying to exec 'as': execvp: No such file or directory
$ PATH="/usr/bin/" gcc a.c
```

There is no magic in computer systems — the machine is always right.

### 5.6 Exit Status and the UNIX Process Life Cycle

```c
void _exit(int status);
```

Destroying a state machine is uncontroversial: _exit() tears down the current process immediately and may carry a return value that the parent can retrieve — the "exit status". The convention runs through the whole UNIX world: 0 means success, non-zero means failure; the shell's $?, script if-statements, and test frameworks deciding whether a case passed are all built on it. Real exits are more complicated than they look: once threads exist, Linux has two syscalls — exit, which exits one thread, and exit_group, which exits the whole thread group — a piece of "historical baggage" visible in the syscalls(2) manual.

So the standard way to "create a new state machine" in UNIX is a combination:

```c
int pid = fork();
if (pid == -1) { // error
    perror("fork"); goto fail;
} else if (pid == 0) { // child
    execve(...);
    perror("execve"); exit(EXIT_FAILURE);
} else { // parent
    int status;
    waitpid(pid, &status, 0); // as in testkit.c
}
```

The parent forks a child, the child immediately execve()s into the new program, and the parent calls waitpid() to wait and retrieve the exit status. This is exactly the core logic a shell follows for every command line — the entire secret of a "minimal shell". Three syscalls that look unremarkable in isolation compose into the way everything is born.

### 5.7 Understanding fork(): An Exercise

Read the program and write down its output:

```c
for (int i = 0; i < 2; i++) {
    fork();
    printf("Hello\n");
}
```

Running ./a.out directly and piping it through ./a.out | cat produce different numbers of lines. There is no magic in computer systems: the machine is always right — what is wrong is our mental model. Processes execute in parallel inside the OS, and the exact behavior of the program is not obvious; a model checker can enumerate the possible executions and help us understand it. Starting from the anomaly "the counts differ", form the right hypothesis (the stdio buffer is at work: stdout is line-buffered to a terminal but fully buffered to a pipe, and fork() copies the unflushed buffer into the child), then compare the number and content of write syscalls with strace, control the buffering with setbuf(3) and stdbuf(1) — and every byte of the output becomes explainable.

### 5.8 Takeaways

- Through the "process" abstraction the OS gives every application an independent execution environment; the process is the most basic unit of resource allocation in the OS, carrying both the program's own state and the OS's internal state;
- fork() copies the state machine, execve() resets it, and _exit() destroys it while leaving an exit status; waitpid() retrieves the status; spawn = fork + execve;
- The "minimal shell" = fork + execve + waitpid — flexible combinations of these syscalls recur throughout the course;
- The machine is always right: when behavior defies explanation, approach the truth with strace, model checking, and controlled experiments.

### 5.9 Reading

- Textbook Operating Systems: Three Easy Pieces: Chapter 3 (Dialogue), Chapter 4 (Processes), Chapter 5 (Process API);
- Manual pages: fork(2), execve(2), wait(2), _exit(2), proc(5), syscalls(2);
- testkit.c in the lab framework repository: where the standard waitpid() idiom in this lecture's example comes from.
