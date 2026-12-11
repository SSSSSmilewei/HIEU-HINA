> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 9 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 9: The C Standard Library and Its Implementation (I)

### 9.1 From System Calls to the Standard Library

In the world of assembly/C/Python programs, only registers and memory can be accessed "freely" by instructions without supervision; every other feature must go through system calls: process management with fork, execve and exit; memory management with mmap, munmap and mprotect; accessing operating-system objects with open, read, write and lseek. C is often called "portable assembly", but its complete form is more than syntax — it also has an internationally standardized (ISO C) standard library, libc, which wraps both the parts that "compile straight into instructions" and the parts that "depend on the OS" into portable APIs, with the best stability and portability in the world. libc is the "first-level abstraction" built on top of system calls and language mechanisms; on top of it, people built C++, Java, the browser world, and entire application ecosystems.

To study how libc is implemented, first pick the right material to read. glibc is the most complete, but its heavy historical baggage and its many optimizations stand in the way of understanding the principles, and it is painful for newcomers to read; the course picks musl libc: clean, small, and faithful to the standard. Compile your own musl-gcc with -g3 -O1, and you can single-step into library functions as if they were ordinary code.

### 9.2 Freestanding: What Works Without an Operating System

The C standard splits environments into two kinds: a freestanding environment does not depend on any host operating-system feature, while a hosted environment is the complete one we use daily. A batch of headers makes sense on any machine: stddef.h, limits.h, stdint.h, float.h, inttypes.h — the machine- and platform-related constants and definitions live there; every definition you "do not know" can be found in them, including the amusing offsetof(T, m). stdarg.h describes variadic functions; because arguments are passed in registers, its implementation on modern architectures is far more complicated than it looks.

Another batch of "easily implemented" functions does not depend on the OS either: memcpy, memmove and strcpy in string.h, and rand, atoi, qsort in stdlib.h... They all operate on the process's own memory and make perfect exercises for "advanced assembly". But putchar, exit and their kind must land on system calls — which is why stdio and process management are the "heaviest" parts of libc. There is also a special pair of long-jump primitives, setjmp/longjmp: in the state-machine view, setjmp leaves a "mark" on the stack (recording the depth and the pc), while longjmp cuts the stack back to that depth and jumps to the recorded position — C++ exception stack unwinding uses exactly this mechanism:

```text
case "call setjmp":   buf.depth = len(stack); buf.pc = stack[-1].PC
case "call longjmp":  stack = stack[:buf.depth]; stack[-1].PC = buf.pc
```

### 9.3 stdio: The Buffered World Behind FILE *

The protagonist of standard I/O (stdio.h), FILE *, actually wraps a file descriptor — the designs of C and UNIX are simply inseparable. fseek, fgetpos, ftell and feof wrap system calls such as lseek on the underlying descriptor; with gdb you can directly inspect the internals of the FILE * variable stdout.

stdio adds a user-space buffer on top of the file descriptor: a write syscall carries a fixed overhead however short it is, and batching the data amortizes it. There are three buffering modes: unbuffered, line-buffered and fully buffered. Connected to a terminal, the stream is line-buffered — a newline flushes it immediately; redirected to a file or a pipe, it switches to fully buffered — data goes out only when the buffer fills or the program exits normally; stderr is unbuffered by convention, so error messages appear as soon as possible.

```c
#include <stdio.h>

int main() {
    printf("stdout: hello");             /* buffered, no newline: stays in buffer */
    fprintf(stderr, "stderr: hello\n");  /* stderr: unbuffered, appears at once */
    fflush(stdout);                       /* now the buffered text comes out */
    return 0;
}
```

Run the program above directly on a terminal and then redirect it to a file, and the two lines may come out in different orders — this is the root of "mysterious output ordering" bugs, and the reason M3 asks you to fflush at the right moment. setvbuf adjusts the buffering mode; a normal exit (exit) flushes all stdio buffers; abort sends SIGABRT to the process itself (and thus triggers a core dump), discarding whatever was left in the buffers; handlers registered with atexit run in reverse registration order on a normal exit. system, popen/pclose also belong to the process-management wrappers: the former starts a shell, the latter sets up a pipe — but a pipe is by definition unidirectional, so popen's mode can only read or write; this is an API with historical baggage.

### 9.4 The Cost of printf

The printf family (printf, fprintf, sprintf, vprintf, ...) should contain no duplicated code — they all funnel into one vfprintf:

```c
int vfprintf(FILE *, const char *, va_list);
```

The "tiny" printf is among the most expensive functions in the library: every call parses the format string at run time, pulls variadic arguments one by one out of a va_list, converts integers or floating-point numbers into decimal text (floating-point conversion is famously hard to get right), locks the FILE structure, and moves the result into the buffer. Type information comes entirely from the format string; passing the wrong argument is undefined behavior and the compiler cannot help you. Most of this cost is in user space: thanks to buffering, thousands of printf calls may correspond to only a handful of write syscalls.

```bash
# how many write syscalls does a loop of printf actually make?
strace -c -e trace=write ./a.out > /dev/null
```

That is why performance-sensitive paths often replace printf with fputs, fwrite or hand-built buffers; but measure before you optimize — compare run times with time, count syscalls with strace -c, and let the numbers talk.

### 9.5 errno and Error-Handling Conventions

Every API can fail. Try compiling a nonexistent file; this recurring error message is no coincidence:

```text
$ gcc nonexist.c
gcc: error: nonexist.c: No such file or directory
```

When a system call fails it returns -1 (or NULL) and records the reason in errno, an integer living in thread-local storage; the ERRORS section of every manual page lists the possible codes item by item. The message is not a hard-coded string either: perror and strerror translate errno into human-readable text — try LANGUAGE=zh_CN ls nonexist and watch the same error localized into Chinese. Three conventions govern the use of errno: check the return value first and read errno only after a confirmed failure; errno is meaningful only immediately after the failed call, since a successful one may also modify it; errno is never reset to zero.

```c
FILE *fp = fopen("nonexist.c", "r");
if (fp == NULL) {
    perror("fopen");  /* prints: fopen: No such file or directory */
    return 1;
}
```

Write "this must hold here" as an assert and let the program check your invariants for you — a failed assertion stops exactly on the offending line. The course encourages this habit throughout.

### 9.6 The Process Environment: environ and the C Runtime

Environment variables (envp) influence an application's behavior; UNIX propagates them through the "environment variables + inherited by child processes by default" mechanism (man 7 environ). main actually has a third parameter, envp; so who assigns the global variable environ? Again the answer is libc: at startup, the kernel lays out argc, argv, envp and the auxiliary vector (auxv) on the initial stack following the System V ABI's Initial Process Stack layout, and libc's startup code picks them up. Set a watchpoint on environ and you can watch this happen with your own eyes.

"After all, the program starts running at _start" — _start also comes from libc: the executable is linked with crt1.o (part of the C runtime), which hands control over to __libc_start_main, which in turn calls main and arranges the exit processing; the link line also mentions crtbegin.o, crtend.o and crtn.o. Single-step a statically linked musl binary from its first instruction and watch "how a program starts running" end to end — that is the standing homework of this lecture and the next.

### 9.7 Takeaways

- libc is the "first-level abstraction" above system calls and language mechanisms, giving applications stability and the best portability in the world;
- stdio implements a user-space buffer above file descriptors: line-buffered on terminals, fully buffered into files; understanding flush timing explains most "spooky" outputs;
- printf is expensive, mostly in user-space format parsing, floating-point conversion and data movement; measure before optimizing;
- Error-handling convention: check the return value, read errno immediately after a failure, print the reason with perror/strerror;
- A program does not start at main but at _start provided by libc; the initial state of the stack and the environment is laid out jointly by the kernel and libc.

### 9.8 Reading

- man 3 errno, man 3 perror, man 7 environ, man 3 setjmp, man 3 atexit;
- Debug a musl libc function that interests you with the help of AI;
- Next lecture: gdb/strace/ltrace into library functions, observing malloc and the reality of undefined behavior.
