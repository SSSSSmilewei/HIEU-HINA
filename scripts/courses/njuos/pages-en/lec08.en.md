> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 8 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 8: Terminals and the UNIX Shell

### 8.1 From Keyboards to Terminals: A Short History

This lecture is an optional aside — but the terminal is where you type commands every day, so it deserves a proper walkthrough. Keyboards have a longer history than most people imagine: the water organ (Hydraulis) of the 3rd century BC is regarded as the ancestor, the pipe organ carried on for centuries, and the 16th century saw the direct forerunners of today's keyboard instruments. The typewriter turned "keys" into "type bars striking a ribbon": the escapement stores energy on keypress and, when released, moves the carriage by one character; the QWERTY layout, settled in the 1860s, was partly designed to slow typing down.

The typewriter era left today's keyboards a few "legacies". Shift and Caps Lock literally meant shifting the type hammer up a notch to switch character sets. \r (CR, Carriage Return) moves the print head back to the start of the line — try print('Hel\rlo') in Python and watch lo overwrite Hel; \n (LF, Line Feed) moves the paper up one line; UNIX's \n combines both moves. Space and Backspace move the head plus or minus one position (Backspace originally existed so you could back up, print a "-", and strike out a mistake); Tab jumps to the next tab stop for vertical alignment — hence the Chinese translation, "the tabulating character".

Electrification brought the teletypewriter (TTY): built for telegraphy, printing at both the sending and the receiving ends; the Telex exchange network of the 1920s predates the computer and used the 5-bit Baudot code. Its ability to "type here, print there" made it a natural computer terminal. The video terminal was the next milestone: DEC's VT100 (1978) was the first to fully implement ANSI escape sequences, the 80×24 layout became the de facto standard, and the terminal inherited putchar from the typewriter. The fun only grew — with Unicode, block characters like ▁▂▃▄▅▆▇█, Powerline status bars, and TUI applications in the terminal all became possible.

### 8.2 The Terminal as an OS Object

As an input device, the terminal turns keystrokes into a byte stream fed into the OS: holding Shift sends no data at all; only "Shift + letter" produces bytes; the raw stream can be read directly (terminals support many configuration knobs, such as turning echo off). Everything is encoded in the ASCII table; what the table cannot express is expressed by escape sequences — a byte string headed by the ESC byte. The same holds on output: the byte stream a program prints is interpreted by the terminal — plain characters are printed, escape sequences become cursor moves, color changes and other actions.

The pseudo terminal (PTY) turns the "terminal" from a physical device into a pair of bidirectional pipes: the master side connects to a terminal emulator, the slave side to the shell or another program; opening /dev/ptmx creates a pair — that is exactly where your everyday /dev/pts/0 comes from. Pseudo terminals are "as many as you want", which enabled fun applications like ttyrec/ttyplay: record every byte flowing out of the pty with its timestamps, and a terminal session can be replayed like a screen recording.

The terminal is where user login begins. At boot the kernel starts init, init starts getty, and getty opens a terminal waiting for a login (remote login instead has sshd fork and allocate a pty with openpty); after login, the session's stdin, stdout and stderr all point to the allocated terminal, and a session is established and associated with its controlling terminal. One easily overlooked fact: read(STDIN_FILENO, ...) does not return on every keypress — line editing, erase and echo are an "editor" simulated by the OS. Above that sits one more layer, the text user interface (TUI) — try python3 -m textual.

### 8.3 What Actually Happens on Ctrl-C

A terminal is a "multi-process" device, no different in essence from Windows' window manager: a window often hosts a whole group of processes. So the question: when you press Ctrl-C, how exactly does it "close the program"?

The terminal itself is just a typewriter; it only transports characters: Ctrl-C produces nothing but ETX (End of Text, the byte with value 3) from the ASCII table, and Ctrl-D is EOT (End of Transmission, value 4); stty -a shows these key bindings. But the OS receives the byte and can act on the "current" processes. Two mechanisms are needed. The first is signals: a process can register a signal handler with sigaction(), and the OS can interrupt execution at any moment and force a jump to the handler — which is why some programs refuse to die on Ctrl-C: even for a termination signal, the program may run cleanup code before exiting. The second is "whom to send it to": in a full process tree some processes are in the foreground, some in the background, and a process may hold several terminals at once; Ctrl-C must kill all the foreground processes without hurting the background ones. UNIX's answer adds two more numbers beside the PID:

- The session: children inherit the session ID from their parent; one session is associated with one controlling terminal; when the session leader exits, every process receives SIGHUP;
- The process group: a finer grouping; at any moment a terminal has exactly one foreground process group; when the OS receives Ctrl-C, it sends SIGINT to every process of the foreground group.

The supporting APIs form a whole row: setsid and getsid create and query sessions (setsid detaches from the current controlling terminal), setpgid and getpgid adjust process groups, and tcsetpgrp and tcgetpgrp query and set "who is the foreground". That these APIs are inelegant is universally acknowledged — next to them stand the even more confusing uid, effective uid and saved uid (the subject of Setuid Demystified); almost no software escapes a hole-riddled design.

### 8.4 Job Control: The Terminal's "Window Manager"

With sessions and process groups, the terminal can host a window-manager-like job control:

- "Minimize" is Ctrl-Z (SIGTSTP): the default action suspends the process, and SIGCONT resumes it;
- "Switch windows" are the fg and bg commands: they bring a process group back to the foreground via tcsetpgrp.

To implement these two "buttons on the window bar", UNIX went to great lengths — tmux simply managing several pseudo terminals is more straightforward, but sessions and process groups predate the pty. Yes, this is historical baggage; but it is part of POSIX, and almost nobody can predict the future of software. In hindsight, "binding processes to devices" was never necessary: a window manager only needs to remember the process group and kill the whole group when the window closes, leaving none behind; Android runs every app as a different user, so "force stop" kills all processes of that user; Snap runs programs in a sandbox built from AppArmor, seccomp and namespaces.

### 8.5 The UNIX Shell as a Programming Language

Behind the UNIX philosophy is a programming language: the UNIX shell. It is a minimal language based on text substitution, with only one type — strings; it does not even do arithmetic (want numbers? expr 1 + 2); what it does is "translate commands into syscalls" — open, dup, pipe, fork, execve, waitpid, all APIs you already know. Its core constructs can be counted on one hand:

- Preprocessing: $(cmd) and <(cmd) splice a command's output into the command line;
- Redirection: cmd > file < file 2> /dev/null wires descriptors to files;
- Sequencing: cmd1; cmd2, plus && and ||;
- Pipelines: cmd1 | cmd2, connecting two processes with one anonymous pipe.

How is redirection implemented? By exploiting the inheritance of file descriptors: the parent opens the files, and the child shuffles them:

```c
int fd_in  = open(..., O_RDONLY | O_CLOEXEC);
int fd_out = open(..., O_WRONLY | O_CLOEXEC);

int pid = fork();
if (pid == 0) {
    dup2(fd_in, 0);
    dup2(fd_out, 1);
    execve(...);
} else {
    close(fd_in);
    close(fd_out);
    waitpid(pid, &status, 0);
}
```

A pipeline generalizes the same pattern: the shell first pipe()s a pair of descriptors, then forks two children, one wiring its stdout to the write end and one its stdin to the read end, before each execve()s into the new command:

```text
shell: pipe(p)                    p[0]=read end, p[1]=write end
  fork --> child A: close(p[0]); dup2(p[1], 1); execve(cmd1)
  fork --> child B: close(p[1]); dup2(p[0], 0); execve(cmd2)
  parent: close(p[0]); close(p[1]); waitpid(A); waitpid(B)
```

The shell's design was constrained by the compute, algorithms and engineering of the 1970s, and later generations kept patching over it, which produced a batch of famous quirks: whether the redirection or the pipeline takes effect first in ls > a.txt | cat differs between bash and zsh — scripts should honestly start with #!/bin/bash; text data comes with "responsibility on yourself", and spaces are a disaster; sudo echo hello > /etc/a.txt still fails with a permission error — because the redirection is performed by your shell, not by sudo:

```bash
$ echo hello > /etc/a.txt
bash: /etc/a.txt: Permission denied

$ sudo echo hello > /etc/a.txt
bash: /etc/a.txt: Permission denied
```

### 8.6 A Zero-Dependency Shell, and Shebang

An example from xv6 best shows that "the shell is the shell outside the kernel": a shell compiled with -ffreestanding, linked with ld, with zero library dependencies, implemented purely on the syscall API — supporting redirection and pipelines (ls > a.txt, ls | wc -l), background execution (ls &) and command grouping ((echo a; echo b) | wc -l). The position between the OS and the libraries — that is where the shell really lives.

Shebang is UNIX' mechanism for "running scripts as executables": for an executable file starting with #!, the kernel executes the interpreter named on the first line with the given arguments, passing the script file itself as an argument. It dates back to the early days of UNIX and is the reason a script can be run with a plain ./run.sh.

### 8.7 Takeaways

- The terminal is an OS object: a byte stream, a configurable device, backed by the combination of pseudo terminals, sessions, process groups and signals;
- Ctrl-C is just the byte with value 3; it is the OS that translates it into a SIGINT to the foreground process group — "the current processes" are defined by sessions and process groups;
- Job control turned the terminal into a "window manager"; there is historical baggage, but it is part of POSIX and still works well today;
- The shell is a minimal language that translates commands into syscalls; a zero-dependency shell proves that OS APIs and applications grow together in a spiral, and that this small, stable set of interfaces — fork, execve, exit, pipe — holds up the whole application world.

### 8.8 Reading

- Manual pages sh(1) (dash: an efficient, compact and precise "natural" programming language), stty(1), ascii(7), signal(7), pty(7);
- In-class demos: python3 -m textual, ttyrec and ttyplay;
- Next stop: Lecture 9, "The C Standard Library (I)", starting from the buffering inside FILE.
