> This page was written by the HINA Association based on the official MIT 6.1810 lab handout (pdos.csail.mit.edu/6.828/2024/labs/util.html) for bilingual teaching on this platform; the lab belongs to and is copyrighted by the MIT course staff, and the on-site judging adaptation was produced by the HINA Association, for non-commercial learning within our school only.

## Lab Notes: How to Do the Unix Utilities Lab on This Site

Lab util is 6.1810's first lab, and the ticket of admission to the whole course: four small utility problems pin you onto the Unix process model—**everything is a process, and processes only talk through pipes and file descriptors**. The official version is written in xv6 user space (with its system calls); the on-site judged version implements the same programs with standard Linux system calls (`fork`/`pipe`/`read`/`write`/`execvp`/`opendir`): the core machinery is identical, but you need no QEMU—open the workbench, write, submit, and see verdicts in seconds.

### 1. What Each Problem Trains

- **pingpong**: parent and child exchange messages over **two pipes**. The smallest, purest problem—testing "what does each side hold after fork, and which pipe end must be closed". The official version prints process IDs; the on-site version fixes the output as `received ping` and `received pong`, with pipe synchronization guaranteeing the order for free.
- **primes**: the concurrent prime sieve—the first process pours 2..N-1 into a pipe; each sieve stage reads its first number (a prime, print it) and forwards the non-multiples downstream. This is the course's first "process as function" jolt: every sieve stage is a recursively forked process. The official version sieves to 35; the on-site version reads N from input.
- **find**: locate files by name in a directory tree. Tests the combination of `opendir`/`readdir`/`stat`: how to tell a directory from a file, how to recurse, how to skip `.` and `..`, and how to assemble full paths. A tree (`a/…`) ships with the assignment; any implementation that prints the right paths passes.
- **xargs**: run a command once per input line with that line appended as arguments. Tests the standard fork + execvp + waitpid trio and argv assembly—while feeling what a shell does on every Enter key.

### 2. How Judging Works

- One `.c` file per problem: `main` reads stdin and writes stdout; the judge compares byte-for-byte (`find` ignores line order).
- Unlimited submissions; the verdict details show each case's input and expected output.
- Hidden cases use a larger N, deeper trees, and arguments with spaces—**think the edges through before submitting**.
- The four problems are independent and can be done in any order; the listed order is the recommended one.

### 3. Mapping Between the Official and On-Site Versions

| Official (xv6 user space) | On-site (Linux) | Differences |
| --- | --- | --- |
| `user/pingpong.c` etc. built into the xv6 image via `make UPROGS` | Write `pingpong.c` and friends in the browser | xv6 headers replaced by standard ones |
| xv6's `pipe`/`read`/`write`/`open`/`fstat` system calls | Standard POSIX calls, slightly different signatures (xv6's `read` returning 0 as EOF matches Linux) | Same semantics |
| `find` reads directory entries with an xv6-specific loop | The site also accepts `opendir`/`readdir` (the book teaches raw directory reads; both are accepted) | Implementation freedom |
| `make grade` runs the official tests | The judge runs public + hidden cases | Same bar |
| xv6 caps processes (NPROC=64) | Linux has no such cap, and hidden cases stay well below ten thousand processes | Slightly different scale |

### 4. Common Pitfalls

- Forgetting to close unused pipe ends means `read` never sees EOF—three of the four problems trip on this.
- In `primes`, be careful with the wire format of ints over pipes: a good approach is first a skeleton pipeline that just prints 2..N-1, then insert the filtering.
- Paths printed by `find` must not start with `./`; `readdir` gives bare file names, not full paths—you assemble them.
- The argv array in `xargs` must be NULL-terminated; clear the appended arguments before reading the next line.
- When doing the official xv6 version later, note that `user/user.h` declares system calls with signatures different from glibc's—do not mix them up.
