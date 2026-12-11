> This lab guide was adapted into prose by the HIANA Association from the official MiniLab M3 page of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0); the in-site judged version is adapted from the official lab, and the judge's problem statement prevails. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## [M3] System Call Profiler sperf (In-Site Judged)

### Background: Trace Tools and Profilers

Tools that help us understand a program's state transitions are crucial for debugging and performance diagnosis: gdb traces instruction by instruction, strace records system call by system call. The lecture also showed traces all over a computer system: ftrace in the Linux kernel, the request log of a browser's developer tools (F12), agents attached to a Java virtual machine through JVMTI — all answering the same question: what did the program actually execute? Statistics on top of a trace give a profiler: find the most time-consuming system calls, and the bottleneck is often obvious. This lab uses the process-management APIs from the lectures (fork, execve, pipe) to launch a real strace and process its output live; it replaces the classic shell-pipes assignment of traditional OS courses.

```text
$ strace ls
execve("/bin/ls", ["ls"], 0x7ffd3a99eb80 /* 23 vars */) = 0
brk(NULL)                                = 0x55c642aa9000
access("/etc/ld.so.preload", R_OK)       = -1 ENOENT
openat(AT_FDCWD, "/etc/ld.so.cache", O_RDONLY|O_CLOEXEC) = 3
fstat(3, {st_mode=S_IFREG|0644, st_size=93852, ...})    = 0
...
```

The system call is the only way a program talks to the operating system (strictly speaking, shared memory is a side channel); starting from execve, strace lists every interaction between the process and the OS, one per line. Reading this sequence is more than half the lab — the lab is deliberately designed to make you look at how a real process calls the OS API.

### Official Requirements: fork + pipe + execve, Live Tracing

Implement the command-line tool sperf COMMAND [ARG]...: run COMMAND and profile the time spent in its system calls. For short programs print the top few once; for long programs print statistics about 10 times per second, not more (otherwise Output Limit Exceeded); when the traced process exits, sperf exits too — the same behavior as strace and perf. Assume COMMAND is single-process and single-threaded.

The lab deliberately requires launching strace with the execve system call only — the glibc wrappers (execl, execlp, execv, execvp, ...) cause compile errors. This cut forces you to understand execve's arguments by hand: filename is relative to the current directory or absolute — execve("yes", NULL, NULL) fails immediately with No such file or directory unless you write /usr/bin/yes; and you must assemble argv and envp yourself — strace itself needs PATH to find the traced command, and with a broken environment it just refuses to work:

```c
int main(int argc, char *argv[]) {
    char *exec_argv[] = { "strace", "ls", NULL, };
    char *exec_envp[] = { "PATH=/bin", NULL, };
    execve("strace",          exec_argv, exec_envp);
    execve("/bin/strace",     exec_argv, exec_envp);
    execve("/usr/bin/strace", exec_argv, exec_envp);
    perror(argv[0]);
    exit(EXIT_FAILURE);
}
```

This code hand-simulates PATH resolution and incidentally explains why exec has a whole family. The full roadmap: fork a child; the child first dups the pipe's write end onto standard error (strace sends its trace to stderr by default), then execve's into strace -T COMMAND ARG...; the parent keeps reading from the pipe's read end and prints a round of statistics whenever more than about 100 ms has passed since the last one. strace -T appends each call's duration at the end of its line.

### The Judge's Output Conventions: 10 Rounds a Second, 80 \0, fflush

The judge does not constrain the content of the statistics, but the output conventions are strict: each round prints the top-5 most time-consuming system calls, each at most once, as name (ratio) via printf("%s (%d%%)\n", syscall_name, ratio); after each round come 80 \0 bytes — note: bytes with the value zero, not the character '0', invisible on a terminal — as the round delimiter. After every round you must fflush(stdout): the judge redirects stdout to a file (or a pipe), libc switches to fully buffered mode (the very reason ./a.out and ./a.out | wc -l printed different line counts after fork in the lecture), and output left unflushed is lost when the timeout kills you.

```text
$ ./sperf-64 tree /
Time: 0.1s
lstat (50%)
getdents (20%)
====================
Time: 0.2s
lstat (50%)
getdents (20%)
```

A single system call may run for a long time (a read waiting for input, a write of a huge buffer): count its time after it finishes; if the process makes no system calls for a while, you may skip updates. The reference implementation draws the statistics as a character plot in the terminal (time proportional to area) — visualization is not required.

### The In-Site Version: Parse a Ready-Made strace Log

The judging sandbox has no strace, so the live-tracing half cannot be done in-site; the in-site judged version therefore keeps exactly the other half: you are given a ready-made strace -T style log, and you do the parsing and the statistics — precisely the half where the official lab goes wrong most often. Do the live fork/execve part on your own machine, as in the previous section.

| Aspect | Official lab | In-site judged version |
| --- | --- | --- |
| Input | runs strace -T live on COMMAND | a ready-made strace -T log |
| Statistics | ~10 rounds per second, live updates | one final tally |
| Delimiters and flushing | 80 \0 per round, fflush | not needed |
| Focus | the full fork/pipe/execve/dup toolkit | parsing and tallying (where the trap lives) |

The in-site version reads the log line by line from standard input, accumulates the time of every system call, and prints the top 5 by accumulated time as name (percentage); with no valid lines, print nothing. The problem statement on the workbench prevails; the essentials:

- a line counts only if both hold: it starts with a syscall name of lowercase letters, digits and underscores followed by an opening parenthesis; and after trimming trailing whitespace it ends with >, its last token shaped like <digits.digits>;
- parse the duration as an integer number of microseconds: multiply the integer part by 10 to the 6th power, truncate the fraction to 6 digits, pad with zeros; integer arithmetic throughout, no floating point;
- take the top 5 by accumulated time; ties break by syscall name in ascending lexicographic order; percentages truncate toward zero;
- lines without a duration, broken lines, and irrelevant text are all ignored.

Take the workbench's sample log: mmap2, ioctl, write and close accumulate 11, 100, 149 and 126 microseconds, totalling 386; the correct output follows — write counts only the 149 microseconds at the end of its line:

```text
write (38%)
close (32%)
ioctl (25%)
mmap2 (2%)
```

### The Parsing Trap: Anchor at the End of the Line

A strace line "looks like a C function call", so the temptation is to search <...> anywhere in the string — exactly the trap this lab sets: data written out by the traced program can itself contain text that mimics strace structure. Look at this line:

```text
write(1, "\", 1) = 100 <99999.9>", 21)  = 21 <0.000149>
```

The real cost of this write is the 149 microseconds at the end of the line, not the 99999.9 inside the string — the structure-looking text in the middle is data the traced program wrote, not strace's record. A systems tool must work correctly at all times; the judge will not go out of its way to be mean, but "how to write a correct program" deserves real thought. The only reliable criterion is end-of-line anchoring: trim the trailing whitespace, take the token from the last < to the end of the line, verify it is shaped like <digits.digits>, and only then parse it — searching for < in the middle of the line is not to be trusted.

### Local and Official Workflows

After passing in-site, run the full version on your machine too (the sandbox has no strace):

```bash
git clone https://git.nju.edu.cn/jyy/os2026.git
git pull origin M3     # fetch the M3 framework
./sperf find /         # expect a few rounds of stats per second
strace -T ls           # see what the raw log looks like
```

Implementation hints: read line by line with fgets; find the last < from the end of the line; accumulate with integer arithmetic. The official version needs ~10 rounds per second, 80 \0 per round, and an fflush after each — the in-site version needs none of the three. To do the original lab on the official judge (an NJU email token is required), follow the lab instructions and run make submit in the lab directory.

### Takeaways

- Trace tools turn a program's state transitions into observable text; a profiler = trace + statistics;
- The fork/pipe/execve/dup combination is the UNIX worldview distilled: processes, file descriptors, and their inheritance across fork;
- When parsing real-world output, anchoring beats searching — end-of-line anchoring is the engineering lesson of this lab;
- Buffering modes and fflush are real traps in judged environments, and they are lecture material too.

### Related Lectures and Reading

- Lecture 5 (programs and processes: fork, execve, exit) and Lecture 10 (the C standard library) are the direct prerequisites;
- Man pages: strace(1), execve(2), pipe(2), dup(2);
- The official lab page (jyywiki.cn): M3 - sperf.
