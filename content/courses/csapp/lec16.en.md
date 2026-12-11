> These lecture notes were compiled by the HINA Association from the official CMU 15-213/18-213 Fall 2015 slides and *Computer Systems: A Programmer's Perspective* (3rd ed.) for bilingual teaching on this site; concepts and examples are copyrighted by the original course staff and textbook authors, and are used only for non-commercial learning within our school.

## Lecture 16: System-Level I/O

The preceding lectures stayed inside the process: how instructions are represented and executed, how programs are compiled and linked, how processes are created and scheduled. This lecture moves to the boundary of the process and takes up the one thing no program can avoid: input/output (I/O). In the Unix design, I/O is not a pile of unrelated interfaces but a single abstraction — the file — and that is the famous "everything is a file" philosophy. We start from the file abstraction and file descriptors, then cover open/close, the return-value semantics of read/write and short counts, the robust Rio package, file metadata and directories, dup2 and redirection, and finally put the C standard library's standard I/O back on the same map: how two layers of buffering interact, and which interface to use in which situation. This lecture is also the shared foundation for the two networking lectures and for the labs ahead.

### Everything Is a File: The Unified Unix I/O Model

A Unix file is a sequence of bytes — nothing more. Files carry no records, no types, no internal structure; whatever structure exists is a convention maintained by the applications themselves. To access byte $k$, you give the offset $k$, and the size `ls -l` reports is exactly the length of that byte sequence. The kernel does not distinguish "text files" from "binary files" either — that distinction is folklore: a text file is an ordinary file whose content consists only of ASCII or Unicode characters organized into lines by the newline character (0xa); a binary file is everything else; to the kernel the two are identical. One companion convention is the end-of-line marker: Linux and modern macOS use a single `\n`, while Windows and Internet text protocols use carriage return plus line feed `\r\n`; portable programs must convert.

The real meaning of "everything is a file" shows up at the device level: a regular disk file is only one kind of file, and the same open–read/write–close interface applies equally to directories, network sockets, pipes, terminals, and kernel-provided virtual devices. The sequence of operations is the same for every file type: open it to obtain a file descriptor, read/write some bytes, close it; to the program, code that reads a socket looks exactly like code that reads a regular file — the difference is only in how it was opened. The common file types:

- Regular files: byte sequences on disk, text and binary alike.
- Directories: special files whose content is a table of filename-to-file links; every directory contains at least two links — `.` to itself and `..` to its parent — so directories form a tree rooted at `/`.
- Sockets: endpoints for two-way communication between processes, on one machine or across a network; they star in the two networking lectures ahead.
- Pipes: named or anonymous one-way channels — the vertical bar in the shell's `a | b`.
- Device files: terminals, disks, and other hardware disguised as files, for example `/dev/tty`.

Linux pushes the idea further with pseudo-filesystems such as `/proc` and `/sys`: they occupy no disk space yet expose live process and kernel state under ordinary file names — `/proc/self/maps`, for instance, is the memory map of the very process reading it, a tool the later labs lean on repeatedly.

### File Descriptors: The Process's I/O Handle

After a file is opened, the kernel hands the process a small non-negative integer called a file descriptor (fd). All later operations name the file by that integer; inside the kernel, the process's own descriptor table associates each fd with a specific open file. Descriptors are private to a process: fd 5 in two different processes may point to different files. The descriptor table has a limit (on Linux commonly 1024 by default; check with `ulimit -n`), so long-running programs must remember to close in time.

Every Unix process starts life with three descriptors already open, usually attached to the terminal:

| Descriptor | C standard stream | Common name |
|---|---|---|
| 0 | stdin | standard input |
| 1 | stdout | standard output |
| 2 | stderr | standard error |

Because 0, 1, and 2 are taken by standard input, standard output, and standard error, the first file the process opens itself usually gets descriptor 3 — and thereafter the kernel always returns the lowest available number. That "lowest available" rule looks trivial, yet it is one of the preconditions that make shell redirection work, as we will see with dup2.

### Opening and Closing: open and close

The open system call opens (and if necessary creates) a file and returns its descriptor, or -1 on failure. The mode argument sets the permission bits but only when a file is created; permissions are written as three groups — owner, group, others — of read/write/execute bits each: 0644 means the owner reads and writes, group and others only read. The bits actually recorded are first ANDed with the process's umask: requesting 0666 with umask 0022 yields 0644. Typical calls:

```c
int fd;

/* Open an existing file for reading */
fd = open("foo.txt", O_RDONLY);

/* Open an existing file for appending */
fd = open("foo.txt", O_WRONLY | O_APPEND);

/* Create a new file; 0644 = rw-r--r-- */
fd = open("new.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
```

The flags are combined with bitwise OR; the six you need most are:

| Flag | Meaning |
|---|---|
| O_RDONLY | Open for reading only |
| O_WRONLY | Open for writing only |
| O_RDWR | Open for reading and writing |
| O_CREAT | Create the file if it does not exist (mode required) |
| O_TRUNC | Truncate an existing file to length 0 on open |
| O_APPEND | Atomically move the file position to the end before every write |

The first three access-mode flags are mutually exclusive; the rest are modifiers. O_CREAT together with O_TRUNC is the standard "create or empty" recipe; when the new file must be exclusively yours, add O_EXCL so open fails outright if the file exists, closing the race between "check then create". O_APPEND is more than a convenience spelling of "seek to the end, then write": it makes "advance the file position and write" a single atomic kernel operation, which is why concurrent processes appending to one shared log do not clobber one another.

close releases a descriptor; when a process exits, the kernel closes everything still open. Even so, long-running programs should still close explicitly: descriptors are a limited resource, and a program that only opens will one day see open fail with EMFILE (descriptor table full). And like every system call, close deserves a return-value check. One discipline matters even more in threaded programs: never close a descriptor twice — the stray second close may hit a file some other thread opened after the number was reused, a bug that is miserable to track down.

Error handling has a fixed formula that runs through every official example: check the return value, on failure call perror("open") to print the syscall name plus errno in plain words (open: No such file or directory), and exit(1); library code that wants to format its own log lines uses strerror(errno) to fetch the string. Three small lines, but no failure can slip through silently.

### Reading and Writing: read and write

Reading copies bytes from the kernel to a user buffer; writing copies them back — same shape, opposite directions. Every open file carries a file position: read and write locate their starting point there and advance it by the number of bytes actually transferred. The prototypes:

```c
#include <unistd.h>

ssize_t read(int fd, void *buf, size_t count);
ssize_t write(int fd, const void *buf, size_t count);
```

Memorize the return-value semantics: -1 means error, with the cause in the global errno (EBADF: bad descriptor, or not open for reading); for read, 0 means end of file (EOF) — not an error; a positive value is the number of bytes actually transferred, and for write that value may also fall short of the request. Summarized:

| read return value | Meaning |
|---|---|
| -1 | Error; errno says why |
| 0 | End of file (EOF) |
| 0 < n < count | Short count |
| equal to count | Buffer filled completely |

A short count is not an error — it is the everyday behavior of I/O. You ask for 512 bytes and get 100: maybe the read ran into EOF with only that much left in the file; or the data came from a "here is what I have" source — a socket, a pipe, a terminal where each Enter produces one line — and the kernel buffer holds only that many bytes right now. The textbook's rule: short counts can occur when a read encounters EOF, when reading text lines from a terminal, and when reading or writing network sockets; by contrast, reads from disk files (apart from EOF) and writes to disk files never come up short.

One widespread misconception deserves a rebuttal here: EOF is not a character stored at the end of a file, and there is no such thing as an "EOF marker" — it is the library-level abstraction of the event "read returns 0". The NULL that fgets returns and the -1 that getline returns are both translated from that 0. The only reliable way to tell whether a file is exhausted is the return value itself.

Writes can be short too (a socket peer may accept only so much at this moment). Any program that wants the requested bytes actually moved must loop: advance by the actual return value, decrement what remains, until done, EOF, or error. Looping is not optional robustness — it is a semantic requirement, and the next section's Rio package industrializes it.

A worked example for "must loop". Read a 912-byte message from a socket with a 512-byte buffer: the first read asks for 512 and returns 512, filling the buffer; the second asks for 512 and returns only 400 — a short count, because that is all the peer has left; the third returns 0, announcing EOF. The three calls total exactly 912 bytes. If the second call throws the 400 away as an error, or stops early because "the peer sent less than promised", a corner of the data is lost. The loop places each of the three return-value cases in its proper slot — no more, no less. Note the official phrasing: rio_readn can come up short only at EOF — so use it only when you already know how many bytes to read.

### Robust I/O: The Rio Package

CSAPP's Rio (Robust I/O) package wraps "must loop" into two groups of functions: rio_readn and rio_writen for unbuffered fixed-length transfers, and rio_readlineb and rio_readnb for buffered line and block input. Unless they hit EOF or an error, they guarantee the full n bytes are transferred — the caller never sees a short count. rio_readnb reads up to n bytes from a buffered stream and interleaves with rio_readlineb on the same descriptor — but do not mix it with rio_readn, because the two mechanisms keep separate books.

```c
#include "csapp.h"

ssize_t rio_readn(int fd, void *usrbuf, size_t n);
ssize_t rio_writen(int fd, void *usrbuf, size_t n);
/* Return: number of bytes transferred if OK,
   0 on EOF (rio_readn only), -1 on error */
```

There is no magic in rio_readn; its implementation is a faithful loop over the raw read until n bytes accumulate: on EOF it returns with the bytes read so far, and on error it returns -1.

```c
ssize_t rio_readn(int fd, void *usrbuf, size_t n)
{
    size_t nleft = n;
    ssize_t nread;
    char *bufp = usrbuf;

    while (nleft > 0) {
        if ((nread = read(fd, bufp, nleft)) < 0)
            return -1;              /* errno set by read() */
        if (nread == 0)
            break;                  /* EOF */
        nleft -= nread;
        bufp += nread;
    }
    return (n - nleft);            /* total bytes read */
}
```

A socket example makes the point concrete: the protocol says the peer sends a 100-byte header; you read asking for 100; the peer ships it in two pieces of 50, and the first read returns after 50. A program that treats "what I got" as "all of it" mis-parses the protocol immediately. rio_writen loops over write the same way. Both may be interleaved arbitrarily on the same descriptor.

rio_readlineb supplies a different capability: line input — read up to a newline (or maxlen-1 bytes, or EOF), '\0'-terminate, ready to use as a C string. Internally it keeps a private read buffer per descriptor (the rio_fd, rio_cnt, rio_bufptr, and rio_buf fields of the rio_t struct): big blocks come from the kernel into the buffer, and bytes are handed out one at a time. The byte-at-a-time pattern of line input therefore does not pay a syscall (tens of thousands of cycles each) per byte. The networking lectures will lean on it heavily.

```c
#include "csapp.h"

void rio_readinitb(rio_t *rp, int fd);

ssize_t rio_readlineb(rio_t *rp, void *usrbuf, size_t maxlen);
ssize_t rio_readnb(rio_t *rp, void *usrbuf, size_t n);
/* Return: number of bytes read if OK, 0 on EOF, -1 on error */
```

The official cpfile example strings these functions into a complete program: copy standard input to standard output, line by line.

```c
#include "csapp.h"

int main(int argc, char **argv)
{
    int n;
    rio_t rio;
    char buf[MAXLINE];

    rio_readinitb(&rio, STDIN_FILENO);
    while ((n = rio_readlineb(&rio, buf, MAXLINE)) != 0)
        rio_writen(STDOUT_FILENO, buf, n);
    exit(0);
}
```

Two details are worth noticing: the echo uses rio_writen rather than raw write, so short writes are handled too, and the loop terminates on "returns 0", which exploits exactly the "0 means EOF" semantics. This "read a line, answer a line" skeleton is the embryo of request-response handling in network programming.

### File Metadata: stat and fstat

Beyond its content, a file has data about the file — its metadata: device number, inode number, type and permission bits, link count, owner, size, timestamps. Applications read it with stat (by path) or fstat (by descriptor) into a struct stat:

```c
struct stat {
    dev_t     st_dev;      /* Device */
    ino_t     st_ino;      /* inode */
    mode_t    st_mode;     /* Protection and file type */
    nlink_t   st_nlink;    /* Number of hard links */
    uid_t     st_uid;      /* User ID of owner */
    gid_t     st_gid;      /* Group ID of owner */
    off_t     st_size;     /* Total size, in bytes */
    blksize_t st_blksize;  /* Block size for filesystem I/O */
    blkcnt_t  st_blocks;   /* Number of blocks allocated */
    time_t    st_atime;    /* Time of last access */
    time_t    st_mtime;    /* Time of last modification */
    time_t    st_ctime;    /* Time of last change */
};
```

Here st_ino is the file's inode number — the unique identifier of a file within one filesystem, shared by all of its hard links. The workhorses are st_mode and st_size. st_mode is a bit field: the low 9 bits are the owner/group/others read-write-execute permissions, and higher bits encode the file type. Use the macros for type tests, and bitwise AND for permission tests:

```c
S_ISREG(m)    /* is this a regular file? */
S_ISDIR(m)    /* directory? */
S_ISSOCK(m)   /* socket? */
```

The official statcheck example sketches the pattern: branch on S_ISREG/S_ISDIR for the type, test `st_mode & S_IRUSR` for owner readability, and print conclusions like "type: regular, read: yes". The file size st_size is the standard tool for "stat first, then send the file in blocks" in network programming. A side note: st_blocks times 512 is the true on-disk usage — a sparse file can have a huge st_size and a tiny st_blocks. Recall from Lecture 8 that the kernel checks these 9 permission bits against the process's credentials (uid/gid) on every open.

### Reading Directories: opendir and readdir

A directory cannot be open'ed and then read like a regular file; you walk it with the opendir/readdir family: opendir returns a `DIR *`, and each readdir returns a pointer to a dirent whose d_name is the entry's filename, or NULL at the end. Paths come in absolute form (starting from `/`) and relative form (starting from the process's current working directory, which the kernel remembers per process).

```c
#include <dirent.h>

DIR *dp;
struct dirent *ent;

dp = opendir(".");
while ((ent = readdir(dp)) != NULL)
    printf("Found file: %s\n", ent->d_name);
closedir(dp);
```

Two cautions: readdir's ordering is undefined, and other processes may add or remove files while you walk; collect the names first if you need a stable list. And every directory holds at least two links of its own (`.` and `..`), plus the one from its parent, so a directory's st_nlink is at least 2 — which is also why deleting a directory needs the dedicated rmdir: it has one more layer of link accounting to settle than an ordinary file.

### Redirection: dup2 and the Shell's Secret

What actually happens inside the kernel for an ordinary `linux> ls > foo.txt`? The shell forks a child; the child, before exec, rewires standard output (descriptor 1) to foo.txt; then exec replaces the code with ls, which knows nothing of the switch — it just writes to "descriptor 1". The rewiring call is dup2:

```c
#include <unistd.h>

int dup2(int oldfd, int newfd);
/* Copy oldfd onto newfd (closing newfd's old target first).
   Returns newfd on success, -1 on error. */
```

dup2(oldfd, newfd) copies descriptor-table entry oldfd onto entry newfd: if newfd was open, its old target is closed first; from then on both descriptors point at the same open-file-table entry and share the file position. Combine this with "lowest available": open yields fd 3 and 4, close(fd3), and the next open reuses 3 — hence the fixed rhythm of redirection code: open, dup2(fd, 1), close(fd), in one breath:

```c
pid_t pid;
int fd;

if ((pid = fork()) == 0) {              /* child */
    fd = open("out.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    dup2(fd, STDOUT_FILENO);             /* fd becomes stdout */
    close(fd);                           /* one reference is enough */
    execve("/bin/ls", argv, environ);
    exit(1);                             /* only if execve fails */
}
waitpid(pid, NULL, 0);                   /* parent reaps the child */
```

execve replaces the code but not the descriptor table (unless a descriptor carries the FD_CLOEXEC flag), so the child's ls inherits every rewiring — redirection is completely transparent to the program. The shell's `2>&1` is dup2 applied directly: it rewires descriptor 2 to whatever descriptor 1 currently points at, and the order of the operators decides the outcome — `> file 2>&1` sends both streams to the file, while `2>&1 > file` still leaves errors on the terminal. The pipe `a | b` works the same way: the parent creates a pipe first, then dup2s a's descriptor 1 and b's descriptor 0 to the two pipe ends. With dup2 in hand, you hold the shell's entire bag of tricks.

### Two Layers of Buffering: Standard I/O and System-Level I/O

The C standard library wraps another layer above the syscalls: standard I/O is a set of higher-level ready-made functions in libc (K&R Appendix B has the full list); the everyday ones:

- fopen/fclose: open and close a stream.
- fread/fwrite: read and write byte blocks.
- fgets/fputs: read and write text lines.
- fscanf/fprintf: formatted reading and writing.
- fflush/fseek: flush the buffer and reposition the stream.

The layer models an open file as a stream (FILE *) and maintains an application-level buffer for you. There are three buffering policies: fully buffered (flush when the buffer fills), line buffered (flush at a newline — a terminal-attached stdout is usually line buffered), and unbuffered (stderr defaults to unbuffered so errors appear at once). You can adjust a stream's policy and buffer size with setvbuf, though the defaults suit almost every program. The subtlety: stdout's policy depends on what it is attached to — line buffered to a terminal, fully buffered when redirected to a file. The same printf line can behave differently.

You need not take the textbook's word for it — the buffer is plain to see. The official demo prints hello with five one-letter printfs and then traces the program with strace: until the fflush, the process never entered the kernel for any single letter; the six bytes leave together as one write(1, "hello\n", 6).

```c
#include <stdio.h>

int main()
{
    printf("h");
    printf("e");
    printf("l");
    printf("l");
    printf("o");
    printf("\n");
    fflush(stdout);
    exit(0);
}
```

In the output of `strace ./hello`, that write sits right next to exit_group(0) — six bytes leaving the city in one convoy, which is the point of application-level buffering: five trips into the kernel saved.

That user-space buffer sets a classic fork trap. fork duplicates the whole user address space — including stdio bytes not yet written out:

```c
printf("before fork\n");   /* may still sit in the stdio buffer */
fork();
printf("after fork\n");
/* With stdout fully buffered (redirected to a file), the buffered
   "before fork\n" is inherited by BOTH processes and flushed twice. */
```

With output redirected to a file (fully buffered), the first printf's bytes still sit in the buffer when fork happens; parent and child each hold a copy of the same buffer contents; both flush at exit, and the file contains "before fork" twice and "after fork" twice. Attached to a terminal, the first line flushes immediately and "before fork" appears once. The fix is direct: fflush(stdout) on the streams that matter before fork, or use write, which carries no application-level buffer. The "printf output vanished halfway" mystery you meet in debugging is usually this same buffer at work — fflush or printing to stderr sidesteps it. This is also exactly why Lecture 8 banned printf from signal handlers: the handler and the main program manipulate the same stdio buffer concurrently and garble the output; a handler should only use async-signal-safe write.

So which I/O should you use? The textbook's guidance: in general, use the highest-level functions you can — for most programs, standard I/O suffices, and on disk and terminal files its buffering and automatic short-count handling are both efficient and convenient. Three exceptions: inside signal handlers only system-level I/O is async-signal-safe; metadata (stat) and redirection (dup2) exist only as syscalls; and on network sockets prefer Rio — some poorly documented restrictions of standard I/O interact badly with socket restrictions (textbook §10.11), so stay away. One hard rule to finish: never mix standard I/O and system-level I/O on the same open file; the two layers keep separate file positions and buffers, and data will be duplicated or lost.

### Three Kernel Tables: The Truth about Sharing and Isolation

To really understand redirection, fork, and file sharing you need the three tables the kernel keeps for open files:

| Table | Ownership | Contents |
|---|---|---|
| Descriptor table | One per process | fd → open-file-table entry |
| Open file table | Shared kernel-wide | file position, refcount, open flags |
| v-node table | Shared kernel-wide | file metadata (type, size, inode) |

After fork: the child copies the parent's descriptor table, so parent and child fds point at the same open-file-table entries, and each entry's reference count goes up by one. Parent and child therefore share the file position. close merely decrements the refcount; the kernel releases the entry only when it reaches zero, so the parent closing its fd does not invalidate the child's. The official demo (file contents abcde) plays the phenomenon out in full view:

```c
int fd1 = open(fname, O_RDONLY, 0);
read(fd1, &c1, 1);
if (fork()) {                     /* parent */
    sleep(1);
    read(fd1, &c2, 1);
    printf("Parent: c1 = %c, c2 = %c\n", c1, c2);
} else {                          /* child */
    read(fd1, &c2, 1);
    printf("Child: c1 = %c, c2 = %c\n", c1, c2);
}
```

Walk it through: before the fork the parent has already read 1 byte, so c1 is `'a'` and the position points at the 2nd byte; after the fork parent and child share that position — the child, running first, reads c2 as `'b'` and advances the position to the 3rd byte; the parent, waking from its sleep, then reads c2 as `'c'`, not `'b'`. The output: Child: c1=a, c2=b and Parent: c1=a, c2=c.

Contrast the "not shared" case: if parent and child had not inherited the same fd but had each opened the file independently, the two positions would be unrelated and both would start reading at `'b'`. Whether accesses are shared never depends on the file itself — it depends on whether the two fds point at the same open-file-table entry, and the three tables turn that question into mechanical bookkeeping.

Reference counting is the other half of the mechanism. After the parent's close(fd1), the open-file-table entry survives and the child reads on; only when the child also closes, driving the count to zero, is the entry released along with its position. Whether the file actually vanishes from disk is a separate ledger the filesystem keeps on link counts — descriptor refcounts and directory links are two independent accounts, each minding its own moment of cleanup.

The complementary inference: processes that independently open the same file get two different open-file-table entries and two independent file positions: A writes its 100 bytes, B writes from its own position, and the two ranges overwrite each other in mutual ignorance. That is exactly why concurrent appenders to one log file must all use O_APPEND — only its "advance and write" is atomic. The three tables thus compress all the phenomena into one sentence: fork and dup2 copy the descriptor-to-entry pointers, never the entries themselves.

### Summary

- Unix unifies all I/O as open–read/write–close on files; descriptors are small per-process integers, 0/1/2 are fixed for standard input/output/error, and new descriptors start from the lowest available number.
- read/write return values have three semantics: -1 error, 0 EOF on read, and a positive value that may fall short of the request; short counts are the norm, looping until done is a semantic requirement, and the Rio package industrializes it — the later labs and the networking lectures reuse it directly.
- stat/fstat read metadata, the S_ISREG macros test types; directories are walked with readdir only, and fstat takes a descriptor directly, skipping the path lookup.
- dup2 rewires descriptors between fork and exec — the entire principle behind shell redirection, `2>&1`, and pipes.
- Standard I/O keeps its own application-level buffer: not flushing before fork duplicates output, it is forbidden in signal handlers, and never mix the two I/O layers on one file.
- The descriptor table, open file table, and v-node table explain all sharing and isolation: fork shares the position, independent opens go their own ways, and O_APPEND makes concurrent appends safe; sketch the three tables on paper and any sharing or redirection question can be answered by reading them off.
