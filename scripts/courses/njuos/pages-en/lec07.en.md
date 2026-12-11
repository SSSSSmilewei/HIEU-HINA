> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 7 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 7: Accessing Operating System Objects

### 7.1 There Are Other Objects in the OS

Review the previous two lectures: a process is a "closed world" — once a program is loaded, the registers and memory are the program's "own", and everything else is reached through system calls. We have met two groups of APIs: process management (spawn, fork, execve, exit) and memory management (mmap, munmap, mprotect). But the OS obviously holds other objects — files, devices, network connections, other processes, ... — and they too need a set of APIs to access them. That is this lecture's topic.

What a programmer thinks: "have the OS do a thing for me" — read a network request, write a file, talk to another process, ... In essence, all of it is "accessing objects in the operating system":

```text
Path("/proc/1234/maps").read_text()
GetMemoryMap(pid)
ReadProcessMemory(pid, addr, buf, size)
```

What an OS designer thinks: "provide a small, stable, general-purpose API" — an abstraction layer on which anything else can be built. The two philosophies are embodied by UNIX and Windows: Windows' principle is "developers ask, we deliver", hence CreateFileW, WriteFile, SetFilePointerEx, OpenProcess, VirtualQueryEx, K32EnumProcessModulesEx, ReadProcessMemory, ... — one dedicated API per need; UNIX's answer is the title of this lecture.

Here is a question worth pausing on: to "view the memory map of process 1234", Windows offers a "snapshot API" like GetMemoryMap — call it once and receive a filled-in structure; UNIX instead makes /proc/1234/maps a file — open, read, close, no different from reading plain text. Snapshot APIs are direct and efficient, but every need forces the OS to design a new set of parameters and structures; the file interface is one step slower, yet cat, grep, awk, or any programming language can process it immediately, and the interface itself never changes. Which design is easier to compose into new tools? Which one grows an ecosystem more easily? Keep the question in mind — the shell in the next lecture gives you half of the answer.

### 7.2 Everything Is a File

Step back and ask: what is a file? A concept from elementary-school computer class — a named data object, a sequence of bytes, readable and writable at any position. The abstraction is astonishingly universal: a server connection sending you data, a printer, a terminal or a GPU attached to the system, a lock, a pipe, ... — all of them can "pretend to be files" and be read and written through the same API. Finally, names are managed by directories — the OS could even implement the whole filesystem as a dictionary from paths to byte strings.

Filesystems are powerful enough to build any information system. Take the course website's submission system: submissions are saved under /var/www/filerecv, judging produces a .result file, and refreshing the page simply traverses the directory tree. Why not a database? A directory tree can be cat-ed, grep-ed, ls-ed and tar-ed directly, which makes manual debugging and bulk backup easy; storage ships bytes without interpreting them, so every piece of "information" can be processed with existing tools. In the age of Agentic AI you can even have an LLM translate the filesystem-based implementation into a database one, and automatically prove the two semantically equivalent.

The UNIX world codified the rules. The FHS (Filesystem Hierarchy Standard) lets software and users predict where installed files live, and the UNIX philosophy — Do one thing and do it well; Work together; Handle text streams as a universal interface — turned the composition of "small tools + data" into a culture. The OS also "fakes" some files: /proc reports process and kernel state, /dev hosts devices — real ones such as /dev/sda and /dev/tty, fictional ones such as /dev/urandom and /dev/null (a "black hole" where written bytes vanish). As long as the OS treats them as "readable/writable objects", the file API treats them all alike.

```bash
grep -s VmRSS /proc/*[0-9]/status | awk '{sum += $2} END {print sum " kB"}'
```

This one-liner sums the resident memory of all processes in the system: it uses the status files of every process under /proc as its data source and splices together two small tools, grep and awk — quick & dirty, much maligned, but before the age of Agentic AI it was the daily tool of engineers and scientists, the balance point between natural and programming languages.

### 7.3 File Descriptors: "Pointers" to OS Objects

So how does an application "hold" an object in the OS? In CrazyOS we allow multiple buffers to be open at once by giving each of them a struct FILE:

```c
struct FILE { // Inside CrazyOS
    char *data;
    size_t offset;
};
```

open mallocs a struct FILE, close frees it, read and write touch the data it points to, lseek moves the offset, dup copies the pointer. A real operating system does the same thing, only with the "pointer" replaced by a small non-negative integer — the file descriptor (fd). It is interpreted by the OS: the application holds the integer, and the OS uses it to index the struct FILE it maintains.

File descriptors form another "address space" of the process:

- Numbers 0, 1 and 2 are fixed as standard input (stdin), standard output (stdout) and standard error (stderr);
- open() always allocates the smallest unused number, so newly opened files start from 3;
- Numbers are reusable after files are closed;
- There is a limit on how many files a process can open at once — check it with ulimit -n, then confirm with a small looping program.

Windows calls the same thing a "handle" — a vivid name ("a grip") that you will rarely touch directly. What really separates the designs is inheritance: a UNIX child inherits every open file descriptor of its parent by default — shell redirection relies on exactly this; Windows handles are not inherited by default, CreateProcess needs bInheritHandles to opt in, and lpStartupInfo wires up stdin/stdout/stderr. Both defaults have costs: UNIX's is convenient but violates the "principle of least privilege", which is why Linux later added the O_CLOEXEC flag of open() — descriptors are closed automatically on execve(), keep only what you need. APIs also interact in subtler ways: after fork(), the parent and child share the same open file description — the offset is shared; "copying the state machine" does not copy the offset. This is where fork() looks elegant but is actually tricky, and a reminder that every design decision in a software system must consider its interaction with the rest.

### 7.4 open/read/write/close and the C Standard Library's FILE

The full life cycle of accessing a file has four moves: open, read, write, close.

```c
char buf[64];
int fd = open("a.txt", O_RDONLY);   // get the object from the OS
int n = read(fd, buf, sizeof(buf)); // read bytes from it
write(STDOUT_FILENO, buf, n);       // and forward them to stdout
close(fd);                          // return the object
```

open() asks the OS for an object and yields a file descriptor; read() and write() move a byte stream; close() returns the object. The "files" under /proc walk the same path: when you open("/proc/1234/maps"), the OS generates the content on the spot, and the usual permission checks apply just the same — an ordinary user can inspect their own processes closely but cannot see the memory maps of somebody else's process. The permission model of the file API thus extends "for free" onto operating-system state.

The C standard library's FILE* (fopen, fread, fprintf, fclose) is one more buffered layer on top of file descriptors: fopen() calls open() internally to obtain an fd and attaches a user-space buffer; reads and writes go through the buffer first, and a real read/write is issued only when the buffer fills or is flushed explicitly; fileno(fp) extracts the fd inside a FILE*; the three FILE* stdin, stdout and stderr wrap descriptors 0, 1 and 2. The Lecture 5 exercise — "printf prints a different number of lines after fork" — has its mechanistic answer right here: the buffer lives in the user-space FILE, and fork() copies it together with the unflushed data. Lecture 9 dives into the C standard library's implementation.

### 7.5 Pipes and TestKit: Wiring Processes Together

Descriptor numbers can be "shuffled": dup2() copies a descriptor onto a chosen number, which makes it possible to wire processes together. The anonymous pipe, pipe(int pipefd[2]), returns two file descriptors at once: a read end and a write end. Inside a single process it looks useless; combined with fork() it becomes useful: the parent creates a pipe and forks, parent and child each close the end they do not use, and a one-way byte channel is connected — the UNIX pipe, a classic inter-process communication mechanism where data flows from one process to another. Want to know what really happens? No need to read documentation — debug the example directly and print what the two pipefd integers point to.

The testing framework used by this course's labs, TestKit, is a comprehensive exercise of these APIs: unit tests and system tests are written directly in C, calling internal functions at will; test cases register themselves, and each case runs in a child process — write the most aggressive tests, crash outright if you must; the parent waitpids and prints results as usual. Writing tests with it carries no fear at all, and M1's test cases were in fact AI-generated — fighting magic with magic. Understanding TestKit is understanding fork, execve, waitpid, pipe, and file descriptors.

### 7.6 Takeaways

- The OS must provide mechanisms for applications to access OS objects; UNIX's answer is the file descriptor — a "pointer" to an opened file (an OS object) — while Windows provides the handle mechanism more directly;
- Everything is a file: devices, process state, pipes and locks can all be files; on a stable interface, small tools compose freely over text streams;
- fd is a numbering space of small integers: 0/1/2 are fixed for stdin/stdout/stderr, open allocates the smallest unused number, dup2 shuffles numbers, O_CLOEXEC controls inheritance;
- The C standard library's FILE* = fd + a user-space buffer; the buffering mechanism explains the Lecture 5 exercise, and Lecture 9 opens up the implementation.

### 7.7 Reading

- Textbook Operating Systems: Three Easy Pieces: Chapter 39 (Files and Directories);
- Manual pages: open(2), read(2), write(2), close(2), dup(2), pipe(2), proc(5), stdio(3);
- M2 lab "pstree" on this site: an exercise that traverses /proc with this lecture's APIs and builds the process tree.
