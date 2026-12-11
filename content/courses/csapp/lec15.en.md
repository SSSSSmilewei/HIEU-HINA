> These lecture notes were compiled by the HINA Association from the CMU 15-213/18-213 Fall 2015 official slides and Computer Systems: A Programmer's Perspective (3rd edition) for bilingual teaching on this site; concepts and examples are the copyright of the original course staff and textbook authors, and are used for on-campus non-commercial study only.

## Lecture 15: Exceptional Control Flow: Signals and Nonlocal Jumps

Last lecture's exceptions live in hardware, and process control relied on "waiting actively". This lecture completes the ECF picture with the final two pieces: signals and nonlocal jumps. A signal is the kernel's "software-level exception" delivered to a process: when a child dies, a timer fires, or the user presses Ctrl-C, the kernel need not wait for the process to ask — it pushes the event at the process and forces it to respond before anything else. Nonlocal jumps let a program leap back out of deep nesting in one step instead of returning level by level — the only mechanism in C that breaks the "call always returns" contract.

Together the two pieces are the daily shape of Unix concurrent programming: a server reaps children on SIGCHLD, exits gracefully on SIGINT, and jumps back to its main loop on timeout via siglongjmp. This lecture proceeds as "what a signal is — how to send — how to receive — how to stay safe — how to combine with nonlocal jumps", and every part of it is graded directly in the Shell Lab.

First, a mental model: a signal is a doorbell, and the handler is answering the door. The bell rings only once (same-kind signals do not queue); you may pin a note saying "do not ring" (blocking); or you may rip the bell off the wall (ignoring). All the machinery that follows — pending, blocked, handlers — is just the unfolding of three acts: ring, listen, refuse.

Two threads tie the lecture together: the "mechanism thread" — how pending, blocked, and handler interplay; and the "discipline thread" — the three principles of short, safe, and blocking-protected. Exams test the mechanism; labs test the discipline; grip both firmly.

### Signals: The Kernel's "Software Interrupt" to a Process

The motivation is straightforward: processes must respond to asynchronous events. Nobody knows in advance when a child terminates, when the user presses Ctrl-C, or when a timer expires; polling would be wasteful, so at the moment an event happens the kernel hands the message straight to the process. A signal is in essence a small integer number; the kernel's act of "delivery" is telling the process: "event number k has occurred, please respond by your own rules".

Note that a signal is information-poor: a number and nothing more. The kernel does not tell you which child died or which computation went wrong — it just knocks. For "asynchronous events with content", you must build your own out of pipes, shared memory, or the "signal + waitpid" combination. Understanding the signal's poverty explains why the interfaces look the way they do.

Start with the most common signals. Numbers are for x86-64 Linux:

| Signal | Number | Typical trigger | Default action |
|---|---|---|---|
| SIGINT | 2 | keyboard Ctrl-C | terminate |
| SIGKILL | 9 | kill -9 | terminate (cannot be caught or blocked) |
| SIGSEGV | 11 | illegal memory access | terminate with core dump |
| SIGALRM | 14 | alarm timer expires | terminate |
| SIGCHLD | 17 | a child terminates or stops | ignore |
| SIGUSR1 / SIGUSR2 | 10 / 12 | program-defined uses | terminate |
| SIGTSTP | 20 | keyboard Ctrl-Z | stop the process |

Every signal carries a predefined default action in five kinds: terminate the process; terminate with a core dump (preserving the scene for debugging); stop the process; resume a stopped process; ignore. A process may rewrite the disposition of most signals: keep the default, register ignore, or register its own handler. The two exceptions are SIGKILL and SIGSTOP: one "always kills", the other "always stops", and the kernel deliberately gives the process no way to dodge — administrators must have a means to kill a runaway process, and this design guarantees that a runaway program cannot stand in the way.

One layer deeper on the five default actions: the core file of "terminate with core dump" is a snapshot of the program's memory and state at the moment of death, and gdb can load it for a post-mortem — the exam answer to "what to do after a segfault" is often "read the core first"; "stop / resume" pairs with the Ctrl-Z and fg/bg job control, and although these two actions carry no "intent to kill", they are often mistaken for termination. The difference between "ignore" and "default" in the dispositions matters too: some signals' default action is to ignore, but registering SIG_IGN explicitly changes behavior — as the SIGCHLD case below will show.

### Sending, Receiving, and Blocking: Signal Mechanics

The life cycle of a signal is described by four terms. Sending: process A has the kernel deliver a signal to process B; the kernel sets the corresponding bit in B's pending set. Receiving: the kernel forces B to respond — executing the default action, ignoring, or jumping to the handler B registered. The pending set: signals marked but not yet responded to. The blocked mask: signals B has explicitly declared "deferred" — a blocked signal can still be sent and marked, but the kernel postpones the response.

A one-minute self-test on three concepts: "received but not handled" is pending; "declared to be held" is blocked; "never to be handled" is ignore (SIG_IGN). Exams love probing these borders — especially SIGCHLD, whose default-ignore and explicit-ignore have different semantics, expanded at the end of this section.

One rule must be carved into memory: signals of the same kind do not queue. The pending set holds exactly one bit per signal; sending SIGCHLD three times has the same effect as sending it once — at most one "to-do" is recorded per signal until handled. That is why a SIGCHLD handler must reap all dead children in a loop with waitpid, rather than reaping exactly one per signal received.

A corollary follows: treat signals as edge events, not counters. One SIGCHLD says only "at least one child changed state"; pressing Ctrl-C three times does not necessarily bank three interruptions. The handler either finishes the job in one pass, or sets a "there are errands" flag and lets the main loop count how many.

One patch outside the standard deserves a mention: POSIX real-time signals (SIGRTMIN through SIGRTMAX) are delivered queued and in order, and sigqueue can carry an integer or a pointer along. The course labs have no use for them, but knowing this branch of the signal family adds a line of attack for engineering problems of "signals losing events".

There are four means of sending, each a line or two: between processes, kill; an alarm for oneself, alarm; from the keyboard, Ctrl-C sends SIGINT and Ctrl-Z sends SIGTSTP to the foreground process group; and a child's state change makes the kernel automatically send SIGCHLD to the parent.

```c
#include <signal.h>
#include <unistd.h>

kill(pid, SIGINT);      /* send SIGINT to process pid */
kill(0, SIGINT);        /* send SIGINT to my process group */
alarm(3);               /* 3 s later the kernel sends me SIGALRM */
```

Two details about alarm are worth memorizing: only one alarm can be pending at a time — calling alarm again replaces the old one and returns the seconds it had remaining; when the alarm expires, the kernel sends SIGALRM, whose default action is to terminate — an alarm without a handler is scheduled suicide. The "timer + default-terminate" combo is a classic watchdog: the task keeps feeding the dog by resetting the alarm, and a timeout kills.

kill's return value must be checked too: a nonexistent target returns -1 with errno ESRCH; insufficient permission sets errno EPERM. For the three-way debugging question "why did kill fail", the answer almost always hides in these two errnos.

The moment of receiving is decided uniformly by the kernel: before every return from kernel mode to user mode, it checks the process's "pending and not blocked" signals; if any, it delivers (runs the handler) first and only then returns; otherwise it returns directly. The check follows system calls, interrupts, and context switches — so a process is never "interrupted inside a handler by the same handler again": while the handler runs, at most one instance of the same signal stays pending, and newly arriving ones merely wait.

The "check before returning" rule has a side effect: a handler may interrupt a slow syscall, and after the handler finishes, the syscall does not resume on its own — it returns EINTR. sigaction's SA_RESTART makes most slow syscalls restart automatically; without the flag, you handle EINTR yourself — yet another layer of controllable behavior that sigaction has over signal.

### Registering Handlers: signal and sigaction

There are two generations of API for registering dispositions. The old one is signal(sig, handler): one line to register, plain and direct, but implementation details differ across Unixes (some restore the default after one delivery, some auto-restart syscalls, some do not), so the same program drifts across platforms. The new one is sigaction: a structure spells out the disposition — who the handler is, which signals to block additionally while the handler runs, and whether interrupted slow syscalls should auto-restart. The course explicitly requires sigaction, precisely because its behavior is specified and does not drift.

Where exactly does signal's historical baggage sit? Early Unixes spoke different dialects about "should syscalls restart when a signal arrives" and "is the handler one-shot or permanent": System V and BSD went separate ways, and POSIX later unified the rules via sigaction. Writing new code with sigaction and recognizing signal's ambiguities when reading old code is basic craftsmanship.

The one philosophy of handler writing is: keep it as short as possible. The ideal handler does exactly one thing — set a flag — and all real logic happens back in the main loop:

```c
#include <signal.h>
#include <unistd.h>

volatile sig_atomic_t got_int = 0;

void int_handler(int sig) {
    got_int = 1;                    /* just set the flag */
}

int main(void) {
    struct sigaction sa;
    sa.sa_handler = int_handler;
    sigemptyset(&sa.sa_mask);       /* no extra signals blocked */
    sa.sa_flags = SA_RESTART;       /* auto-restart interrupted syscalls */
    sigaction(SIGINT, &sa, NULL);
    while (!got_int)
        pause();                    /* sleep until a signal arrives */
    return 0;
}
```

This snippet also shows pause: it sleeps until "any signal is delivered". The value of SA_RESTART is visible at a glance: after the handler returns, interrupted slow syscalls (read, waitpid, and friends) restart automatically, so the main loop needs no EINTR branches scattered about.

While the handler runs, the kernel by default also masks the same signal (to prevent recursion); sigaction's sa_mask field can add other signals to be masked during handling, and SA_NODEFER lifts the self-masking. These knobs precisely control "can the handler be interrupted again" — one of the few corners of signal programming where reading the manual end to end is required.

Waiting synchronously for a specific signal has an official posture: sigsuspend. First block the target signal with sigprocmask, settle whatever shared state needs settling, then call sigsuspend — it atomically performs "unblock and sleep until a signal arrives". The old idiom "unblock, then pause" has a seam between the two steps: if the signal arrives exactly there, pause sleeps forever — the textbook cause of the "sleeps-forever" bug. sigsuspend welds the two steps into one; it is the canonical solution.

A frequently asked beginner question: can a handler take parameters? No — the signature is fixed at void handler(int), and the only information it carries is the signal number. Passing more context requires global variables, which must then obey the sig_atomic_t discipline. The signal API's awkward corners all trace back to the same three facts: "asynchronous, information-poor, non-repeatable".

### Blocking and Querying: sigprocmask

Every process maintains its own pending set and blocked mask — they are part of the process context, copied on fork and reset on execve. The mask-changing interface is sigprocmask with three actions: SIG_BLOCK adds a set of signals to the blocked set, SIG_UNBLOCK removes a set, SIG_SETMASK replaces it wholesale. The set itself is the sigset_t type, built with sigemptyset, sigaddset, and friends; sigpending(&set) queries which signals are currently pending:

```c
#include <signal.h>

sigset_t mask, prev;
sigemptyset(&mask);
sigaddset(&mask, SIGCHLD);

sigprocmask(SIG_BLOCK, &mask, &prev);   /* block SIGCHLD now */
/* critical section: SIGCHLD stays pending, never delivered */
sigprocmask(SIG_SETMASK, &prev, NULL); /* restore the old mask */
```

The immediate use of blocking is to create critical sections where "signals cannot be delivered": inside the section you can modify shared data structures without fearing interruption by a handler. It is both a tool for writing safe handlers and the remedy for the classic race in the second half of this lecture. Note the difference: blocking is not ignoring — ignoring means "received, then discarded", blocking means "held, to be handled later".

A small self-check: where can you see pending signals? sigpending returns the current pending set; the SigPnd (pending) and SigBlk (blocked) fields of /proc/<pid>/status are the same information in text form. When debugging signal problems, look at these two first and reach for the supernatural later.

One more division of labor among the details: sigprocmask governs only this process's own mask; the mask is inherited across fork (which is precisely why the race fix works), and reset by execve; the mask during handler execution is managed automatically by sigaction's machinery. Keep the three sources straight, and "why hasn't the signal arrived" acquires a roadmap.

### Writing Safe Handlers

A handler may cut the main program in half between any two instructions, so "safety" has a dedicated definition. Async-signal-safe: a function is async-signal-safe if calling it inside a handler is safe even while the main program is calling it too. The man page signal-safety(7) gives the complete allowlist. In practice, four rules:

- inside a handler call only functions on the allowlist: write, waitpid, and _exit are on it; printf, malloc, fopen, and syslog are not — use write when output is needed;
- on entering a handler save errno first and restore it before returning: errno is a global the main program may be relying on to test a syscall's failure;
- any flag shared between the handler and the main program must be declared volatile sig_atomic_t: volatile stops the compiler from caching it in a register, and sig_atomic_t guarantees indivisible reads and writes;
- share as little as possible: the handler only sets flags; the logic happens back in the main loop; never touch linked lists, hash tables, or any complex structure inside a handler.

Combining the first two rules:

```c
#include <errno.h>
#include <unistd.h>

void handler(int sig) {
    int saved = errno;               /* errno is global: save it */
    write(STDOUT_FILENO, "caught\n", 7);  /* async-signal-safe */
    errno = saved;                   /* restore before returning */
}
```

Why is printf dangerous? It internally keeps buffers and locks: the main program may be mid-print with buffer state half-updated when the handler calls printf again; the two writers interleave, producing garbled output at best or a deadlock at worst (the main program holds the lock, the handler grabs the same one). The same goes for malloc — if a heap's metadata is mid-update and a handler calls malloc, the heap is corrupted. Async-signal-safe functions either touch no shared state at all (write goes straight to a syscall) or are designed to be reentrant.

Why is "share nothing" also hard to achieve? A counter-example: both the main program and the handler execute cnt++, with cnt an ordinary int. The increment is "read-modify-write", and the handler lands exactly between the main program's read and write — that increment is erased: a lost update. The fix: declare the counter volatile sig_atomic_t and let only one side write it; more complicated sharing must be guarded by blocking windows.

Hence the course's house rule: a handler does only three things — set a sig_atomic_t flag, write a short message, and loop waitpid to reap children; everything else goes back to the main loop. Carve this discipline into muscle memory and half your signal bugs disappear.

Why is waitpid on the allowlist? Because its implementation is reentrant — it depends on no global state that an interruption could corrupt; the same goes for write, which goes straight to the kernel buffer. Whereas printf's buffers and locks are process-global. Set side by side, the allowlist's admission standard is reentrancy.

### The Classic Race: The Window After fork

Deploying everything above, let us cure this course's most famous race. The scene is from the Shell Lab: after the shell forks a child, it records the child's PID in its job list (jobs, a global linked list); meanwhile the shell has registered a SIGCHLD handler that removes a dead child from the job list. The naive version:

```c
pid_t pid = fork();          /* the race window opens here */
if (pid == 0)
    execve(cmd, argv, envp); /* the child may die instantly    */
addjob(jobs, pid);           /* SIGCHLD may have arrived already */
```

The race: the child may terminate right after fork, before the parent's addjob, so SIGCHLD is delivered at once and the handler's deletejob runs first — but the job is not registered yet, and the deletion hits nothing; the handler runs in vain, and only then does the parent leisurely addjob. Both endings are bad: the job list keeps a zombie entry that will never be deleted; and later reaping cannot match jobs. The textbook fix is "block the door first, register, then open it": block SIGCHLD before fork, unblock after registering:

```c
sigprocmask(SIG_BLOCK, &mask, &prev);   /* block SIGCHLD first */
pid_t pid = fork();
if (pid == 0)
    execve(cmd, argv, envp);
addjob(jobs, pid);                      /* job listed before delivery */
sigprocmask(SIG_SETMASK, &prev, NULL);  /* now SIGCHLD can be handled */
```

Why does this cure it: during the blocked window, even if the child dies instantly, SIGCHLD can only pend — the handler cannot cut in line; after addjob completes, unblocking lets the handler finally run deletejob, and the job list it sees is guaranteed complete. The companion habit: inside the handler, use a while loop with waitpid(-1, …, WNOHANG) to reap every dead child at once — signals do not queue, so treat one delivered signal as a batch. The same "block the door" maneuver also protects direct waitpid usage: if both the main program and a handler might reap, block SIGCHLD before waitpid, reap, then unblock, and neither side finds the cradle empty.

The fix abstracts into a general pattern: "block before fork → fork → register/initialize → unblock". It fits every scenario where "the thing forked will be referenced by an asynchronous handler": job lists, timer tables, connection lists — no exceptions. The Shell Lab's addjob/deletejob is merely the training ground; the pattern travels far beyond shells.

The same race has a mirror version: the parent wants to reap synchronously with waitpid while also running a SIGCHLD handler; the handler reaps first, and the parent's waitpid returns -1 with nothing to find. The fix is the same — block SIGCHLD before waitpid, unblock after. Two versions, one root cause: the synchronous reaper and the asynchronous reaper must be mutually exclusive.

Three supplements about SIGCHLD. First, its default action is ignore, but explicitly registering SIG_IGN means something different: POSIX specifies that children then never become zombies — the kernel reaps them on your behalf (Linux follows this) — "declining to manage" is a legitimate hands-off posture. Second, a child being stopped or resumed (Ctrl-Z, fg) also sends SIGCHLD, and only checking with WUNTRACED separates "terminated" from "suspended". Third, this is why the Shell Lab handler must test every state: one SIGCHLD can correspond to several kinds of change, and the loop-plus-macros routine is the only robust reading.

### Nonlocal Jumps: setjmp/longjmp

Ordinary control transfers — jumps, calls, returns — all honor the "call always returns" contract. Nonlocal jumps break it: setjmp(env) marks the current position and returns 0; later, from anywhere, longjmp(env, 1) flies control back to the setjmp spot — but this time setjmp "returns" the second argument of longjmp (nonzero), like "setjmp returning a second time". The jump crosses all intermediate stack frames, no level-by-level returns required:

```c
#include <setjmp.h>
#include <stdio.h>

jmp_buf env;

void deep(void) {
    printf("deep: before longjmp\n");
    longjmp(env, 1);       /* jump back to the setjmp point */
    printf("deep: never printed\n");
}

int main(void) {
    if (setjmp(env) == 0)  /* first pass: returns 0 */
        deep();
    else                   /* after longjmp: returns 1 */
        printf("main: back from deep\n");
    return 0;
}
```

Two disciplines of use. First, longjmp may only target a setjmp that is "still alive": if the function containing the setjmp has already returned and its stack frame is defunct, jumping back is undefined behavior. Second, at the instant of the jump, local variables are not guaranteed to be in sync — register-cached variables revert to their old values from setjmp time; any variable written after setjmp but needed after longjmp must be declared volatile, forcing the compiler to re-read from memory each time.

What does setjmp actually save? Inside jmp_buf is a snapshot of the register set, stack pointer, and program counter — enough to restore "position", but it does not save the values of variables in memory. Hence the rule is a two-piece puzzle: position is guaranteed by the jmp_buf, values by volatile. And note: jmp_buf is an opaque structure — copying it elsewhere for use is meaningless across functions or processes, and setjmp must appear as a direct call in the form if (setjmp(...)); burying it deep inside complex expressions is undefined behavior — it is one of the few "odd functions" the C standard treats specially.

There is also a signal-aware version: sigsetjmp(env, savesigs) and siglongjmp(env, val). The difference is that sigsetjmp additionally saves the signal mask then in effect, and siglongjmp restores it — a handler runs "carrying the signal-handling context", and a plain longjmp out of it would leave the mask in the handling state, possibly blocking some signals inexplicably afterwards. The signal version's classic use is "Ctrl-C restarts":

```c
#include <signal.h>
#include <setjmp.h>

sigjmp_buf restart;
volatile sig_atomic_t nrestart = 0;

void int_handler(int sig) {
    nrestart++;
    siglongjmp(restart, 1);    /* jump out of the handler */
}

int main(void) {
    signal(SIGINT, int_handler);
    while (1) {
        if (sigsetjmp(restart, 1) == 0)
            do_work();          /* Ctrl-C jumps back to here */
        else
            printf("restarted %d times\n", nrestart);
    }
}
```

do_work stands for any long, interruptible task. The two applications map exactly onto the two halves of the setjmp family: first, recovering from deep errors — no error branches needed at every call level, one setjmp catches them all; second, jumping out of a signal handler — as above, Ctrl-C no longer "terminates the program" but "returns to the start and retries". C++ exceptions and Java's try/catch are semantically descendants of setjmp/longjmp.

One discriminating exam question also recurs: what separates longjmp from goto? A goto jumps only within one function body, and the compiler can validate its target label at compile time; a longjmp jumps across functions, skipping the normal returns of every frame along the way, and its target must still be a "living" setjmp. In one sentence: goto is a jumper wire inside a function, longjmp is an airdrop across functions — greater capability, and correspondingly stricter discipline.

A boundary warning for "retry" built on nonlocal jumps: retry must be idempotent. When the code jumps back and runs again, the outside world does not roll back automatically — files already written and packets already sent stay written and sent. The textbook's Ctrl-C restart is safe because do_work is assumed reentrant; turn it into a bank-transfer program, and you must design the rollback before you design the jump.

The longjmp "time machine" has one final discipline: when the jump leaves, resources held by the skipped-over functions on the stack — memory from malloc, open files, held locks — clean up neither automatically nor ever; there is no destructor and no finally. So deep cleanup must finish before the jump, or give way to structured error handling. C++ later introduced stack-unwinding exceptions precisely out of this lesson written in blood.

### Summary

Two lectures assemble the full ECF panorama: hardware-level exceptions hand the processor to the kernel; processes give each program the illusions of a private control flow and address space; fork, execve, and waitpid let programs be created, replaced, and reaped; signals let the kernel push asynchronous events into processes — handlers must be short, safe, and shielded by blocking windows when sharing state; and nonlocal jumps add the ability to step out of deep nesting. The unit closes here, and the Shell Lab is its single exam: assemble these mechanisms into a tiny shell that runs jobs concurrently, responds to signals, and contains no races.

A pocket checklist for exams and debugging — every line a real Shell Lab deduction of years past:

- calling printf or malloc inside a handler — they are not on the async-signal-safe allowlist;
- forgetting to declare a flag shared between the handler and the main program as volatile sig_atomic_t;
- modifying errno inside a handler without restoring it, so the main program's error tests drift;
- not blocking SIGCHLD between fork and job registration — walking straight into the classic race;
- calling waitpid only once inside the handler — signals do not queue, so children go unreaped;
- using signal() instead of sigaction() — drifting behavior across platforms, slow syscalls not restarted;
- longjmp targeting a stack frame whose function has already returned — undefined behavior.

Read the checklist backwards and every line points at the same principle: the handler is a concurrent unit that can parachute in at any moment — defend against it as against the least reliable thread. Enter the Shell Lab with that mindset, and the races will surface on their own. Run through the checklist line by line after writing each handler; it is the best self-audit, and the grader's first stop too.

## Official Materials and Corresponding Textbook Sections

This lecture covers textbook section 8.5 (signals), section 8.6 (nonlocal jumps), and section 8.7 (tools for manipulating processes); the handler-safety rules come from section 8.5.5 and the signal-safety(7) man page.
