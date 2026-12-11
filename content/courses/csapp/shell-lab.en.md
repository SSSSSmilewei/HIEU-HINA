> This page was written by the HINA Association based on the official CMU 15-213 lab handouts (csapp.cs.cmu.edu/3e/labs.html) for bilingual teaching on our platform; the labs belong to and are copyrighted by the original course staff, and are used only for non-commercial learning within our school.

## Lab Notes: Processes, Pipes, and Signals

The command-line shell you use every day—bash, zsh—looks like a 'big' program, yet its skeleton is astonishingly small: a loop of 'read a line → parse the command → fork a child → wait for it'. In this lab you write such a mini shell yourself, putting every core system call of Lectures 14–15 (exceptional control flow, signals) to real use: `fork` to create processes, `execvp` to swap in programs, `waitpid` to reap, `pipe` and `dup2` for pipelines, `SIGCHLD` for asynchronous reaping, and `open` for redirection. Afterward, 'what is a process', 'how does the shell relate to the commands it runs', and 'where do zombies come from' are no longer words on a slide. The code volume is modest (two or three hundred lines), but the thinking density is among the highest of the course labs—every line wrestles with a system call.

The on-site version is called mysh—a simplified edition of the official Shell Lab (tsh): it keeps the four core features—external commands, built-in commands, background jobs, and two-stage pipelines—while dropping tsh's more tedious job-control signaling (SIGTSTP suspension, fg/bg switching). You edit and submit online; the judging driver feeds fixed scripts into your shell and byte-compares its stdout against expected output. This page covers the spec, the ideas, the pitfalls, and how to check yourself; judging details follow the site's problem statement.

### 1. Three Mental Models Before You Type

Model one: a process is 'a running program plus a private state'. `fork` nearly completely duplicates the parent—code, data, stack, the open-file-descriptor table all identical—with only the return value distinguishing them (the child pid in the parent, 0 in the child); modern kernels make this 'copy' almost free via copy-on-write. `exec` is the opposite: it swaps the program entirely but keeps the 'shell' of pid and open descriptors. 'Fork duplicates the body, exec swaps the soul'—every external command in mysh benefits from this pair.

Model two: everything is a file descriptor. A process is born with three: 0 standard input, 1 standard output, 2 standard error. `dup2` photocopies any descriptor onto 0 or 1, which unifies pipes and redirection into one motion: prepare a descriptor, then dup2 it onto a standard slot. Memorize this table and the pipeline wiring needs no mnemonics:

```text
pipe(fd)  fd[0]=read end, fd[1]=write end

child A: dup2(fd[1], 1)   -> stdout now flows into the pipe
child B: dup2(fd[0], 0)   -> stdin now flows out of the pipe
everyone closes fd[0], fd[1] once dup2 is done  <- the classic bug lives here
```

Model three: a signal is 'a doorbell the kernel presses on someone's behalf'. When a child exits, the kernel delivers `SIGCHLD` for it; your registered handler runs by asynchronously interrupting whatever is going on—which dictates two things: the handler must be safe to run at any instant (short, reaping only), and data shared between the handler and the main flow needs race protection. The trio `sigemptyset`/`sigaddset`/`sigprocmask` gives you the power to 'mute the doorbell for a moment': muting does not discard, it merely queues delivery until unmuted—exactly the protection needed while registering a job in the table. All the signal knowledge this lab needs compresses into one line: register with `sigaction`, reap in a `WNOHANG` loop, and mask around critical sections—three moves cover everything.

### 2. The mysh Specification

mysh reads commands line by line from standard input (during judging, the input is a script file), processes each line, then reads on until EOF or `exit`. Four feature blocks:

- External commands: `fork` a child, `execvp` the target program, and the parent `waitpid`s for it. The command splits into an argument array by spaces; `execvp` searches the `PATH` for the executable.
- Built-in commands: `cd` (change the shell's own working directory), `exit` (terminate the whole shell), and `jobs` (print one line `[jobid] running` for each running background job). Built-ins run directly in the parent—never fork for them.
- Background jobs: when a line ends with `&`, do not wait; print `[jobid] started` immediately at launch; when the child exits, a `SIGCHLD` handler reaps it and prints `[jobid] exited status <exit-code>`.
- Two-stage pipeline: `A | B` wires A's standard output into B's standard input; both run concurrently, and the command is done when both are.

The output format is judging-critical, so be exact: job numbers start at 1, one event per line, `started` and `exited` lowercase, `exited` followed by the literal word `status` and the decimal exit code (the value of `WEXITSTATUS`, e.g. a whole line like `[1] exited status 0`). The expected output in the judging scripts contains exactly these lines—so mysh must never print a prompt or decoration to stdout (put a prompt on stderr if you really want one). A background job's life looks like:

```text
sleep 1 &        <- what the script feeds to mysh's stdin
[1] started      <- mysh prints immediately
[1] exited status 0     <- printed by the SIGCHLD handler when the child is reaped
```

`jobs` lists every running background job, one line `[jobid] running` each; an empty table prints nothing. The judging scripts guarantee that all background jobs use 'silent' commands (like `sleep`), making the ordering of stdout fully deterministic. The job-numbering rule matches bash: a new job takes the smallest positive integer currently unused; recycled numbers may be reused, though the judging scripts never probe that deep—the plainest increasing assignment passes.

### 3. External Commands: fork + execvp + waitpid

The external-command skeleton is a few steps: the parent `fork`s; the child calls `execvp(argv[0], argv)`; on success the child's entire image is replaced by the target program and the old code ceases to exist—'execvp does not return on success' is not a metaphor but literal fact; it returns only on failure, when you print an error and exit nonzero. The parent blocks in `waitpid(pid, &status, 0)`, then reads the next line.

```c
pid = fork();
if (pid == 0) {                 /* child */
    execvp(argv[0], argv);
    perror("execvp");           /* reached only on failure */
    _exit(127);
}
/* parent: waitpid(pid, &status, 0); then read the next line */
```

'Command not found' follows the failure path: `execvp` returns -1, the child prints an error and exits, and the parent's `waitpid` returns as usual—a shell never crashes because one command failed; that is basic shell manners. Errors go to stderr; never pollute the stdout the judge compares.

### 4. Built-ins: Why cd Must Not Fork

`cd` is the touchstone for whether you truly understand fork: calling `chdir` in the child changes only that soon-to-die child's directory, leaving the shell untouched. So `cd` must call `chdir()` in the parent; this also explains why built-ins and external commands need separate handling—the former mutate the shell's own process state (working directory, lifetime, job table), the latter must replace the whole process image. `exit` likewise terminates the shell itself. `jobs` reads the parent's job table, so it too runs in the parent.

### 5. Background Jobs and SIGCHLD: Asynchronous Reaping

Foreground waiting is 'synchronous': the parent sleeps inside `waitpid`. Background jobs invert this: the parent does not sleep; the child announces its own death—`SIGCHLD` is exactly the 'obituary' the kernel delivers on behalf of an exited child. Install a `SIGCHLD` handler that reaps in a loop:

```c
/* SIGCHLD handler: reap every finished child, not just one */
while ((pid = waitpid(-1, &status, WNOHANG)) > 0) {
    /* job = lookup by pid;  code = WEXITSTATUS(status); */
    /* printf("[jobid] exited status <code>");  remove job from table; */
}
```

Two design points you must think through. First, why a `while` and not an `if`: signals do not queue—two children exiting at once merge their two `SIGCHLD`s into one delivery, so the handler must reap 'everyone who has exited' in one sweep; missing one means missing it forever (`WNOHANG` means 'do not block; return 0 if none', and the loop ends naturally). Second, the race: the parent returns from `fork`, the child exits at lightning speed, and `SIGCHLD` arrives before the job-table registration completes—the handler looks up a pid that is not there yet and silently loses a reap. The defensive posture is 'block, register, unblock': block `SIGCHLD` with `sigprocmask` before `fork`, finish the job-table registration, then unblock; the signal merely queues and is never lost.

A note on 'zombies': after a child exits, the kernel must keep its exit status until someone collects it; during that window its corpse hanging in the process table is a zombie process. Your `SIGCHLD` reaping is the standing army that clears zombies; a missed reap shows up instantly in `ps aux` (state column `Z`)—and the on-site judge checks exactly that.

### 6. Pipes: Wiring Two Processes Together

`pipe(fd)` creates a pair of file descriptors: `fd[0]` the read end, `fd[1]` the write end; bytes written to the write end stream out of the read end in order. The wiring order for `A | B`: `pipe` first, then `fork` twice; child A calls `dup2(fd[1], 1)` to splice its standard output onto the pipe's write end, child B calls `dup2(fd[0], 0)` to splice standard input onto the read end; finally, the parent and both children close whichever ends they do not use. The checklist:

1. `pipe(fd)` yields the pair.
2. `fork` child A: `dup2(fd[1], STDOUT_FILENO)`, close both `fd[0]` and `fd[1]`, then `execvp` A.
3. `fork` child B: `dup2(fd[0], STDIN_FILENO)`, likewise close both ends, then `execvp` B.
4. The parent closes `fd[0]` and `fd[1]` immediately—skip this and B never sees EOF (a live reference to the write end keeps `read` from returning 0).
5. The parent `waitpid`s twice, until both A and B finish.

Worth reciting `dup2`'s semantics: it duplicates 'old descriptor' onto the number of 'new descriptor', displacing whatever the new number pointed to. It creates no new pipe; it merely re-aims the standard input (0) and standard output (1) numbers the process was born with—once this clicks, 'redirection' is merely another application of it.

### 7. Output Redirection (Optional Bonus): `> file`

`cmd > file` means 'write cmd's standard output into the file': in the child, `open(file, O_WRONLY|O_CREAT|O_TRUNC, 0644)`, then `dup2(that descriptor, STDOUT_FILENO)`, then `execvp`. Opening the file in the child is enough—open descriptors survive the image replacement by default and remain in effect after `exec`. All the new knowledge in this feature is the three `open` flags and the fact that 'descriptors live across exec'.

### 8. The Life of One Command (a Trace)

Wire everything together by walking one line through it. The script line `sleep 1 &` enters your read loop: the parser sees the trailing `&`, flags a background job, and blocks `SIGCHLD` first; `fork` produces a child that runs `execvp("sleep", {"sleep","1",NULL})`, swapping its image for sleep; the parent writes 'pid → job 1' into the job table, prints `[1] started`, unblocks `SIGCHLD`, and returns to reading. Every step here has a reason for existing—the blocking protects the registration from racing, and register-before-print keeps the ordering stable.

One second later the child exits, the kernel delivers `SIGCHLD`, and the handler wakes: the `waitpid(-1, &st, WNOHANG)` loop reaps, looks up job 1 by pid, extracts exit code 0 via `WEXITSTATUS`, prints `[1] exited status 0`, deletes the entry, and the loop ends when no other child has finished. The main flow never touched sleep—the two execution streams (the synchronous command loop and the asynchronous reaper) talk only through the job table and signals. This little concurrency sketch is exactly what this lab wants to build in your head.

### 9. On-Site Judging

The judging driver feeds fixed scripts into your mysh (via stdin) and byte-compares stdout. Script categories include: pure built-ins, the external-command failure path, the background-job lifecycle, pipeline data flow, and mixed stress scripts. Two extra classes of checks run alongside:

- Zombie check: when the driver finishes it scans the process table to confirm no zombie or orphan processes linger.
- Behavioral consistency: the same script must produce byte-identical output on every run—implementations whose asynchronous printing order is unstable (see the pitfalls below) are exposed here.

The verdict reports three things: the byte-level diff against expected output (the first mismatching line), the zombie/orphan scan, and whether you timed out. A recommended triage order: inspect the format diff first (usually spaces or ordering), then the zombie scan (usually a missing wait or a missing WNOHANG loop), and only then suspect the mechanism itself.

### 10. Common Pitfalls

- Forgetting to close the parent's pipe ends (the all-time classic): B waits forever for EOF and the judge times out. After dup2, children must close both ends too.
- Forgetting to wait: zombies pile up in the table and the zombie check fails outright.
- `waitpid` without the `WNOHANG` loop: one `SIGCHLD` reaps only one child; batched exits get skipped.
- Both parent and child printing the same message after fork (the `printf` buffer is inherited by the child)—when you see 'duplicated output', think of this first.
- Doing heavy logic in the handler: `printf` is not async-signal-safe; the site's scripts tame the timing so it works, but know it is a trap in production code. The handler should do exactly three things: reap, look up, print.
- The race: `SIGCHLD` slips in between fork and job-table registration; block with `sigprocmask` to fix it.
- Forking for `cd`: the directory never changes, or you try `execvp("cd")` and find no such program (cd is a shell built-in concept, not an executable).
- Printing the started line later than the child's exited line: fork, register, print—in that order—before moving on; the scripts place a synchronizing command after each background launch, and your output order must match the script's.
- Naive line parsing: the `&` of `sleep 1 &` is its own token; handle multiple spaces and trailing spaces, and terminate the argument array with `NULL`.
- End-of-script timing: when the last line is a background launch, the shell must wait for all background jobs (or at least print their exited lines) before exiting, or the last expected lines never appear.
- Registering with non-portable `signal()` and no `SA_RESTART`: a `SIGCHLD` interrupts a blocked `read`/`waitpid` into returning `EINTR`, and the main flow wanders into the wrong branch; use `sigaction` and mind `errno`.
- Leaving the trailing carriage return in the line, so empty strings or a newline sneak into the argument array and `execvp` finds nothing—write the parser as a proper module and test it first.

### 11. Self-Check Checklist

- Each of the four features has been exercised by a minimal script: `ls`, `cd /tmp` plus `pwd`, `sleep 1 &`, `cat file | head -n 1`.
- The same script five times in a row produces identical output; `ps` shows no zombies you left behind.
- The two background lines—ordering, job number, exit code—match the expected output byte for byte.
- In a pipeline, B's output is genuinely A's output through the pipe, not A writing straight to the screen.
- You can draw the descriptor table of the pipeline wiring: before fork, after A's dup2, and after the parent's closes—what ports each process holds at each moment.
- The handler is at most five lines; the race defense (block / register / unblock) is in place and you can explain why.

The official Shell Lab writeup (`shlab.pdf`) and the self-study handout are in this lab item's resources. For a second helping, continue to the official tsh: add `fg`/`bg` and `SIGTSTP` suspension on top of mysh—essentially another extension of the same signal machinery—and by finishing mysh you have already laid seventy percent of its foundation. As a bonus, the `jobs`, `&`, `|`, and `>` you see in bash stop being magic—they are all things you just built with your own hands.
