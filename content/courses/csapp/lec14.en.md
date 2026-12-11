> These lecture notes were compiled by the HINA Association from the CMU 15-213/18-213 Fall 2015 official slides and Computer Systems: A Programmer's Perspective (3rd edition) for bilingual teaching on this site; concepts and examples are the copyright of the original course staff and textbook authors, and are used for on-campus non-commercial study only.

## Lecture 14: Exceptional Control Flow: Exceptions and Processes

Up to now, every program we have written had a "smooth" control flow: one instruction after another, and even jumps, calls, and returns happened where the program expected. Real computers, however, are full of abrupt changes: the disk finished transferring, the timer fired, you pressed Ctrl-C, the program touched an unmapped address — at all such moments, hardware and the operating system forcibly interrupt the program and yank control flow somewhere the program never wrote. These abrupt changes are collectively called exceptional control flow (ECF), and it exists at every level of the system: hardware exceptions, the operating system's processes and context switches, the signals the kernel sends to processes, and the program's own nonlocal jumps. This lecture starts at the bottom with exceptions and works up to processes.

Why spend two lectures on ECF? Because it underlies every "system" behavior. Without exceptions, the OS could not move the CPU between programs; without the process abstraction, many programs could not share one machine; without signals, programs could not react to asynchronous events (a child finishing, a user interrupting); and without understanding ECF, the "sometimes right, sometimes wrong" behavior you meet when debugging concurrent programs can never be explained. This lecture covers exceptions and processes; the next covers signals and nonlocal jumps.

A study suggestion: the exception mechanism and the four-class taxonomy should be drawable with the book closed; the fork family's semantics should let you explain every line of output; and the sample code is worth typing into a machine and running — for this lecture, watching beats nothing, running beats watching.

### Exceptions: Mutations at the Hardware Level

An exception is defined as a forced transfer of control to a fixed place inside the operating system kernel, triggered when an exceptional event occurs. The full sequence: while executing instructions, the processor meets an event (a change of state); it looks up the exception number — each category of event has one; the number indexes the interrupt vector table, whose entry stores the entry address of the corresponding exception handler; the processor pushes vital context such as the return address and jumps to the handler; when the handler finishes, depending on the class of exception, control either returns to the interrupted spot or the program terminates.

Where does the handler run, and where is the context saved? The processor pushes the vital registers and the return address onto the current process's kernel stack — every process carries its own kernel stack — and then jumps to wherever the vector table points. The handler itself lives in the kernel's code region and has nothing to do with user code; that is why exception handling cannot be dragged down by user-program bugs — inside the wall and outside it, each side keeps its own stack.

Replay the divide-by-zero scene in full: the `div` instruction finds a zero divisor and enters the table-lookup flow with exception number 0; the kernel's handler inspects it, finds no data to load (this is not a page fault), and converts the fault into a SIGFPE signal for the process, which terminates by default. The "Floating point exception" you see in a terminal starts from this hardware fault — the hardware reports the fault, the kernel convicts, the signal carries out the sentence: three layers, seamlessly linked.

Let us also disentangle a commonly confused pair: the exception handler and the signal handler are not the same thing. The former runs in kernel mode, entered by hardware through the vector table, handling hardware events; the latter runs in user mode, scheduled by the kernel, handling software events the kernel hands over. The chain is: hardware exception → kernel decides → upgraded to a signal only when the process must be told — this chain ties this lecture to the next.

By "where the event came from and where control returns", exceptions fall into four classes. This table is worth memorizing line by line:

| Class | Trigger | Sync/async | Return behavior |
|---|---|---|---|
| Interrupt | timer, devices (e.g., disk I/O completes) | async | returns to next instruction |
| Trap | system calls, breakpoints, deliberate triggers | sync | returns to next instruction |
| Fault | page faults, divide by zero, illegal instructions | sync | retry same instruction if fixable, else abort |
| Abort | fatal hardware failures (e.g., memory ECC error) | sync | never returns; program terminates |

Three canonical x86-64 examples string together the most important classes. Divide by zero: executing `div` with zero divisor raises a fault, exception number 0; the handler finds nothing to fix (this is not a page fault — no data can be loaded), so it converts the fault into a SIGFPE signal for the process, which terminates by default. Page fault: the program touches an unmapped address, raising a fault, exception number 14; the handler (the kernel) loads the page from disk, updates the page table, and returns to re-execute the very same memory instruction — note, the same one, and this time it succeeds; this is the archetype of a fixable fault and the cornerstone of virtual memory in Lecture 17. System call: read, fork, and malloc all need the kernel's help, so the program deliberately raises a trap via the `syscall` instruction (`int 0x80` in older texts); the kernel runs the service routine and returns to the next instruction — the lecture also calls the trap "a planned interruption to wake the kernel".

A closure of this course's viewpoint: a system call is simply a planned trap. To hardware, fork, read, and execve all look like "instruction raises trap → table lookup → kernel code runs → return to next instruction", sharing the same machinery as a page fault, differing only in number and intent. With that understood, the sentence "the user/kernel boundary is guarded by the exception machinery" finally has something to stand on.

The key difference between interrupts and the other three is the word asynchronous: interrupts are produced by devices outside the processor and are unrelated to the currently executing instruction — they can arrive at any moment (the timer interrupt arrives every few milliseconds without fail, and the whole time-sharing system rides on it). Traps, faults, and aborts, by contrast, are raised synchronously by the current instruction: run the same code a hundred times and the fault appears a hundred times. Exception numbers are assigned with a system: numbers 0–31 are defined by the architecture (divide error, page fault, illegal instruction all live here), and 32–255 are reserved for the OS to define interrupts and traps.

### Processes: The Runtime Abstraction of a Program

Only with the exception mechanism in hand can the OS move the processor among programs. The abstraction it offers each program is the process: the complete definition of "a running program", comprising two illusions — a private logical control flow and a private address space.

The process carries a third piece of luggage: the context — registers, program counter, stack pointer, open-file table, signal settings, and all other runtime state. Abstracting "program" into "process" is essentially pairing static code and data with dynamic runtime state: the same program running in three terminals is three processes of one code base — the code is shared, the state is held separately. The semantics of fork's "called once, returns twice" later in this lecture is the direct product of "copy the code, copy the state".

The first illusion: the logical control flow. Every process believes it owns the CPU, executing from main straight to the end; in reality the control flows of many processes interleave in time, and the kernel uses every system call, interrupt, and fault as an opportunity to hand the CPU from one process to another. Two such interleaved flows are called concurrent flows; the slice of continuous time each process gets is its time slice. The interleaving happens too fast for users to notice, which is what creates the experience of "running several programs at once".

Distinguish concurrency from parallelism: interleaved execution on a single core is concurrency; truly simultaneous execution on multiple cores is parallelism. Both impose the same demand on programmers — since the CPU can be snatched away at any instant, code must assume "I can be interrupted at any moment". The reason race-condition thinking starts in this lecture is that whatever number of cores the hardware gives you, races give you that many times the surprises.

If switching costs so much, why not let the CPU idle waiting for the disk? Because the CPU is the machine's most expensive resource — idling one second is one second of money thrown away — better to pay a microsecond-scale switch and run something else. The scheduler exists precisely to do this economics for the system.

The second illusion: the private address space. Each process sees a stretch of memory that "belongs only to itself" and can neither read nor write any other process's space. This is the work of virtual memory, expanded in Lecture 17; for now remember one thing: process isolation is enforced by the kernel with hardware exceptions — a stray access triggers a fault instantly.

The private address space brings an engineering convenience too: each process's address layout can be arranged independently, so relocation and address-space randomization (ASLR) never interfere; and a crashing process dies alone. Browsers run every tab as a separate process, and many servers isolate each session in a child process — all buying the same insurance: one compartment floods, the whole ship does not sink.

Holding up both illusions is the boundary between user mode and kernel mode. The processor carries a mode bit: in user mode, a process can execute only ordinary instructions, and touching any privileged instruction (changing the page-table base, accessing devices directly, disabling interrupts) raises a fault; in kernel mode, everything is permitted. A process normally runs in user mode and can only ask the kernel for help by raising a trap through a system call — the one legitimate gate from user code to privileged resources. The `/proc` filesystem gives programs a peek-hole to query process information from user mode, a cat-flap in the wall.

One more thing to remember about the mode bit: privileged instructions have no gray zone. A user program wanting to read the disk must go through open/read and have the kernel do it; wanting to write video memory or change the interrupt vectors means a fault, every time. The single gate in the wall is the trap, and the gatekeeper is the kernel — system security stands on this iron line.

The kernel also runs one more big thing: the context switch. The scheduler is the kernel code deciding "who gets the CPU next"; a process's context is the full state a switch must save and restore: registers, program counter, stack pointer, page-table base, open files, and so on. A switch can happen only in kernel mode: process A enters the kernel via a system call or interrupt; the kernel saves A's context, restores B's, and returns to user mode to run B — A sees nothing, believing its time never broke. There are two kinds of switching moments: a process blocks (waiting on disk, say) and yields voluntarily, or the timer interrupt arrives and the exhausted time slice gets preempted.

Context switches send a bill. The switch itself takes only microseconds; the real expense is in the caches: after A is switched out and back in, its hot data in L1/L2 has long been flushed away by whoever ran in between, and the hit rate needs a cold ramp-up (cache pollution). The root reason threads (Lecture 25) are lighter than processes lies exactly here: a shared address space spares the page-table switch, and the shared parts of the cache remain warm.

Another practical angle: how long the time slice should be is itself a trade-off — too short and switching overhead dominates, too long and interactive response turns sluggish. Modern desktop systems sit in the few-to-tens of milliseconds range, balancing throughput against responsiveness.

### Process Control: fork, execve, and waitpid

The OS provides a small set of system calls for process control. The two most basic are getpid and getppid, returning this process's PID and its parent's PID. Every process has a unique positive-integer PID; every process was forked by another, and the genealogy traces up to process number 1 (init or systemd).

PIDs do get reused: the kernel hands out ever-increasing PIDs and wraps around when exhausted. A parent that stores a child's PID and uses it a while later could in theory hit "same name, different person" — POSIX guarantees waitpid is immune to wrap-around, but a user program holding a stale PID and sending signals to it may hit an innocent bystander. The lesson is plain: a PID is a temporary identity, not a permanent handle.

The single most important point of this lecture is the semantics of fork: called once, it returns twice. The parent calls fork; the kernel creates a nearly complete copy — same code, same data, same open files, even "where execution has got to"; afterwards parent and child run independently. The only difference is the return value: the parent receives the child's PID, the child receives 0. Programs use this difference to assign roles:

```c
#include <unistd.h>
#include <stdio.h>

int main(void) {
    pid_t pid = fork();
    if (pid == 0)
        printf("child: my pid = %d\n", getpid());
    else if (pid > 0)
        printf("parent: child pid = %d, my pid = %d\n",
               pid, getpid());
    return 0;
}
```

Both printfs will execute, but their order is not guaranteed — parent and child are two concurrent processes, and whoever gets scheduled prints first; different runs may show different orders. That is not a bug; it is a feature. Modern implementations do not actually copy all memory on fork: parent and child share physical pages, and a page is copied only when written (copy-on-write), making fork very cheap — "the child is a full copy" holds at the semantic level, which is all we need.

The parent-child similarities and differences on other resources also deserve a word: parent and child each keep an independent PID and pending-signal set (the child's pending set is cleared, the signal mask retained), while open file descriptors truly share one file-table entry — parent and child writing the same file descriptor in turn continue from each other's offset, another quietly shared state after fork.

Add a small experiment to verify that "after the copy, the two are independent":

```c
int x = 1;
pid_t pid = fork();
if (pid == 0) {
    x = 2;
    printf("child: x = %d\n", x);
} else {
    waitpid(pid, NULL, 0);
    printf("parent: x = %d\n", x);
}
```

The output is fixed: one line from the child with x = 2 and one from the parent with x = 1 (their order still varies). The child's x = 2 modifies only its own copy (a fresh page via copy-on-write), while the x in the parent's memory does not budge. After fork, the two address spaces go their separate ways for good.

Fork can clone a program, but it cannot "swap programs" — that is execve's job. execve(path, argv, envp) replaces the current process's entire image with the new program at path: code, data, heap, and stack are all reset, while the PID and open file descriptors stay; the new program starts at its main. execve returns only on failure (-1); on success the old program no longer exists. Each of the arrays ends with NULL.

One common question deserves an answer: how does the shell know ls lives at /bin/ls? execve only accepts absolute paths and does no searching; it is the shell that takes each directory in PATH, assembles candidate paths, and tries execve one by one until one succeeds. PATH search is the shell's private chore — which also explains why some commands "vanish into thin air" after you change PATH.

Stitching fork, execve, and waitpid together gives the full skeleton of a shell executing a command:

```c
#include <unistd.h>
#include <sys/wait.h>
#include <stdio.h>

extern char **environ;

int main(void) {
    char *argv[] = { "/bin/ls", "-l", NULL };
    pid_t pid = fork();
    if (pid == 0) {                    /* child runs the command */
        execve(argv[0], argv, environ);
        fprintf(stderr, "execve failed\n");  /* only on error */
        _exit(1);
    }
    if (waitpid(pid, NULL, 0) > 0)     /* parent reaps the child */
        printf("command finished\n");
    return 0;
}
```

Reading the skeleton: the parent forks a child and goes on to wait; the child immediately execves into ls; ls prints the directory and exits; the parent's waitpid returns. A real shell implements redirection and pipes by manipulating file descriptors in the child before execve (Lecture 16) — the skeleton stays the same.

A terminated child does not vanish immediately. It becomes a zombie: the process is dead, but the kernel still keeps a process-table slot for it — its PID and exit status — waiting for the parent to inquire. The parent performs this reaping with waitpid: waitpid blocks until a child terminates, fills in the exit status, and returns the child's PID. Decoding the status takes a family of macros:

```c
#include <sys/wait.h>

int status;
pid_t pid = waitpid(-1, &status, 0);   /* wait for any child */
if (pid > 0) {
    if (WIFEXITED(status))
        printf("exited normally, code %d\n", WEXITSTATUS(status));
    else if (WIFSIGNALED(status))
        printf("killed by signal %d\n", WTERMSIG(status));
}
```

WIFEXITED reports "did it exit normally", and WEXITSTATUS extracts the exit code (main's return or exit's argument); WIFSIGNALED reports "was it killed by a signal", and WTERMSIG extracts the signal number. Passing a concrete PID as the first argument waits for that specific child; adding WNOHANG to the options means "return 0 immediately if no child has died yet, don't block", and adding WUNTRACED means "also report stopped children" — used together, they are the standard posture of a shell controlling jobs.

The first argument defines the waiting scope: -1 waits for any child, a concrete PID for that child, 0 for the same process group, and a negative PID for a process group. The standard posture for "reaping every zombie" is a loop: call repeatedly with WNOHANG — a return of 0 means no fresh bodies for now, a return of -1 means no children remain. This loop will take the stage again inside the SIGCHLD handler of the next lecture.

What happens if you never wait? Zombies keep occupying process-table slots: a long-running server that keeps forking without reaping will exhaust the table with hundreds of zombies. Two remedies: first, the parent remembers to waitpid; second, if the parent exits before the child, the orphan is adopted by init/systemd (process 1), which reaps it — which explains why a child survives its parent's death.

One sentence separates orphans from zombies: a zombie is a child that "died first and was never reaped", an orphan is a child "whose parent died first". The orphan's fate is good — adopted and reaped by init; the zombie's fate hangs on the parent's attitude. In the ps status column, Z and <defunct> are the zombie's signature.

Debugging zombies has its trick too: a zombie is already dead — killing it is a meaningless operation — cleanup means treating its parent: have the parent wait, or kill the parent and let init adopt. When the screen fills with <defunct>, first look up the parent's PID.

sleep(seconds) makes a process voluntarily nap for a few seconds — the kernel parks it on a timer queue and wakes it when due. A few supporting actors fill out the family: exit terminates the caller and hands over a status code; abort terminates abnormally (as if sending itself SIGABRT); system() is the ready-made wrapper of "fork + execve + waitpid", but its implementation steps on the toes of signal handlers, so use it with caution in serious programs. The skeleton of the process-control API is now complete: fork to create, execve to replace, waitpid to reap, sleep to rest.

One final set of mnemonics: fork's return value — "child sees zero, parent gets the number"; execve's temperament — "leaves and never returns"; waitpid's duty — "no reaping without a status"; and the zombie-orphan rhyme — "a child dead and unreaped is a zombie; an orphan with a dead parent is someone's ward". Write them out once before the exam, and the concepts string themselves together.

### Analyzing fork Programs with Process Graphs

The most examined kind of problem: how many times does a program full of forks actually print? The standard tool is the process graph: every vertex is a process, and every fork draws an edge from the parent vertex to the child vertex; the number of printf executions equals the print events summed over all vertices in topological order. First nail the most basic case:

```c
int main(void) {
    fork();
    fork();
    fork();
    printf("hello\n");
    return 0;
}
```

Three forks double the process count in turn: 1 → 2 → 4 → 8, and the 8 processes each print once — 8 lines of hello. Note that the second and third forks are executed by the children as well — exactly why every vertex in the graph branches.

Do not forget fork's third return value: -1 (failure). When the process table or memory runs out, fork returns -1 and sets errno; careful code writes all three branches: 0 takes the child path, >0 the parent path, -1 reports and exits. The most common deduction in homework is a missing -1 branch.

Now one order-sensitive problem, to train the hand for topological counting:

```c
int main(void) {
    fork();
    fork();
    printf("x\n");
    fork();
    printf("y\n");
    return 0;
}
```

Following the process graph: start with 1 process; after the first fork, 2; after the second, 4; each process prints x once — 4 lines; then each process forks once more, making 8; each prints y once — 8 lines. The answer: x is printed 4 times, y 8 times. The trick is to count processes segment by segment, annotating each printf with "how many processes exist now"; any program where forks and prints alternate can be solved this way, with zero chance of drawing it wrong.

Practice one more variant with if and execve — the standard shape of shell-like programs:

```c
int main(void) {
    if (fork() == 0) {
        printf("a\n");
        fork();
        printf("b\n");
    } else {
        printf("c\n");
    }
    return 0;
}
```

Following the graph: the parent takes the else branch and prints c once; the child prints a, then forks, and both it and the grandchild print b — a once, b twice, c once, 4 lines in all. The key point: if an execve replaces some branch, all subsequent forks and printfs of the replaced process vanish — the vertex remains on the graph but never prints anything again; that is exactly how shell-like programs are analyzed.

Raise the process-graph method one level: it is essentially topological counting on an ever-growing graph — each fork grows an edge, each execve seals a vertex, each printf tallies a print on a vertex. On fork mazes in exams, draw first and count second; it is ten times more reliable than mental simulation.

### Races and a Preview of the Next Lecture

The concurrent execution order of parent and child is guaranteed by no one — it cannot be repeated too often. This breeds a classic family of problems, the race condition: the program's correctness depends on the relative order of two concurrent events, and that order is not under your control. Example: the parent forks a child to write a file, then immediately reads the file — if the read happens before the write, it reads an empty file; over repeated runs, the result is sometimes right and sometimes wrong. Such "Schrödinger bugs" are races. The one principle for curing them: wherever order matters, pin it down with explicit synchronization (such as waitpid).

The race-hunting method can be templated: list every concurrent unit (parent and child, multiple processes, and next lecture's handler-versus-main pairs), find every object shared by each pair (files, pipes, globals, job lists), and ask one question about each shared object: "can the two sides' accesses interleave?" If yes, add synchronization; only a confirmed no lets you sleep well. This checklist will gain value again in Lecture 25 on threads.

A preview of synchronization means: explicit synchronization between processes, besides waitpid, includes pipes (Lecture 16), signals (next lecture), and semaphores and mutex locks (Lecture 26, concurrency). The principle is uniform: whoever needs order is responsible for establishing it.

But waitpid can only "wait for one known child". When a shell runs several jobs at once, demands that Ctrl-C interrupt the whole job group, and must reap whichever child dies first — synchronous waiting is no longer enough. That leads straight to the next lecture's protagonist: the signal, the kernel's asynchronous event to a process, which lets a process be "woken from the other direction". The Shell Lab of this course will grade both lectures together: a tiny shell that can fork, execve, waitpid, and handle signal races.

## Official Materials and Corresponding Textbook Sections

This lecture covers textbook sections 8.1–8.4 (exceptions, processes, process control) plus all background needed before section 9.8; sections 8.5 (signals) and 8.6–8.7 are left to Lecture 15.
