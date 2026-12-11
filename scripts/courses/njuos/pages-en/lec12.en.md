> This lecture note was compiled and written by the HIANA Association from the official slides of Lecture 12 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lectures; the slides are an outline and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 12: Building the Linux Application World from Scratch

This lecture closes the "virtualization" thread with a Hacking Day: we take the concepts accumulated over the past eleven lectures — execve, ELF, dynamic linking, initial states — and test them against one grand question: how did the Linux application world "grow" out of nothing? The answer has three layers: history (how UNIX evolved into Linux), mechanism (initramfs and the first process), and ecosystem (package management and app distribution). After this lecture, "an OS = objects + API" should bloom into a complete picture in your mind.

### 12.1 Review: Linking and Loading Are the Behavior of execve

Having covered linking and loading last time, let us first close that loop: **loading an executable is, in essence, the behavior of the execve system call**. What does execve do?

- It inherits parts of the old state: open file descriptors, signal handlers, and so on (which is why shell redirection propagates to child processes);
- It discards everything else: the address space, all memory data — the old "state machine" vanishes;
- It reads the ELF file: parses every PT_LOAD, PT_GNU_STACK, and PT_TLS segment, and maps the interpreter named by INTERP (ld-linux.so, or musl's loader) as well;
- It constructs the new machine's initial state: argc, argv, envp, and auxv laid out on the stack, registers pointing at the INTERP's entry point.

```text
execve(path, argv, envp)
  -> old state machine is destroyed
  -> ELF segments are mapped into memory
  -> SP points to [argc, argv, 0, envp, 0, auxv]
  -> PC = ELF entry (usually the interpreter's)
```

Once you see "loading" as part of execve, you can predict behaviors: why `#!` (shebang) scripts execute at all — the kernel spots the `#!` magic, extracts the interpreter path, and passes the script to it as an argument; why statically linked binaries need no ld-linux.so — there is no INTERP segment, so the entry point is the program's own `_start`. Add your knowledge of libc's behavior, and your understanding of "how a program starts running on an OS" already exceeds most textbooks.

### 12.2 Witnessing History: From UNIX to Linux

To understand today's Linux application world, first see where it came from. Dennis Ritchie's The Evolution of the UNIX Time-Sharing System records the earliest UNIX: **there was not even a fork()** — the shell closed all open files, reopened the terminal on descriptors 0 and 1, read one command line, loaded the program into memory and jumped to it (an exec); when the process exited, it reloaded itself as the shell. "Everything starts crude, then keeps improving" — the takeaway: do not fear being bad; go build, then keep improving.

The second stop is Minix. Tanenbaum's three versions each mark an era: Minix1 (1987) was UNIX v7-compatible and Linus's starting point; Minix2 (1997) was POSIX-compatible with the source shipped with the book; Minix3 (2006) was fully featured and modular, and for a while the most widely deployed operating system on the planet (hidden inside Intel ME). On August 25, 1991, 21-year-old Linus Torvalds posted to comp.os.minix (the era's "forum"):

```text
Hello, everybody out there using minix -
I'm doing a (free) operating system (just a hobby,
won't be big and professional like gnu) for 386(486) AT clones.
```

Translated into today's language: "I wrote an upgraded course OJLab and am sharing it with everyone." It depended on Minix's toolchain and ran GNU gcc and bash — the free software community was already waiting there. The rest is familiar: Tanenbaum dismissed its monolithic design as "obsolete", and Linus was having none of it; Turing Award winner Ken Thompson was still earnestly replying on the newsgroups. Linux 2.0 introduced multiprocessor support with a big kernel lock (the kernel could not run in parallel), 2.4 allowed kernel parallelism, RCU lock-free synchronization landed in 2002, and after 2.6 shipped in 2003, Linux took off with cloud computing. "Heroes made by their era" — the same story repeats with personal computers (Fire in the Valley) and with AI (the authors of AlexNet once complained loudly about CUDA's programming model, while NVIDIA is now among the most valuable companies on Earth). Grasp this, and your judgment of "technology waves" will beat anyone who merely memorizes dates.

### 12.3 Creating a World: initramfs and the First Process

Now the core question of this lecture: **after you press the power button, where does the Linux application world begin?** A computer system's initial state starts at CPU Reset (a behavior specified by the manual); the firmware runs and loads the operating system; after minimal initialization, the OS performs one execve to start the first process and becomes a "service provider" from then on. But where is that first process, and what does it do?

Linux's answer is a "root file system in memory": the initramfs (init RAM File System). The kernel unpacks it wholesale into memory at boot, then tries execve on `/sbin/init`, `/etc/init`, `/bin/init`, `/bin/sh` in order; the executable that succeeds comes from the initramfs. We can absolutely build a Linux with "only one init file" — with two details to mind: the kernel also creates `/dev/console` automatically, giving stdin/stdout/stderr a place to live; and the initramfs can hold anything: applications, kernel modules (drivers), scripts...

```bash
# unpack the current system's initramfs and take a look
mkdir /tmp/initramfs && cd /tmp/initramfs
zcat /boot/initrd.img-$(uname -r) | cpio -idmv
ls -la    # this tiny world once booted your entire machine
```

The initramfs is not the Linux we "see" day to day. Real boot has two stages: stage one, inside the initramfs, loads disk and network drivers and mounts the real root file system (guided by /proc/cmdline boot parameters and /etc/fstab); stage two invokes the `pivot_root` system call to switch roots, handing control to the distribution's real init (systemd) — driver loading, NetworkManager, tty font changes are all pulled up by systemd after switch_root.

```c
int pivot_root(const char *new_root, const char *put_old);
```

This system call swaps the calling process's root mount for new_root and moves the old root to put_old — "a world switch inside a mount namespace". Think about what the first process means: it is the ancestor of every other process in the OS world; after it execves a user-space program, the kernel steps into the background, and from then on everything in the system is the story of "applications + system calls". At this point the "application view of the OS" closes its loop:

| One class of objects | Representative APIs |
| --- | --- |
| Process management | fork, execve, exit, waitpid, getpid |
| Access to OS objects | open, close, read, write, pipe, mount, stat, socket |
| Address-space management | mmap, munmap, mprotect, msync |
| Other mechanisms | pivot_root, chmod, chown, uname |

procfs, devfs, and the other "OS state as files" are objects created and managed by system calls, too. On top of the Linux API, nothing cannot be done.

### 12.4 The Application Ecosystem: The Root of Prosperity

An operating system never prospers on its kernel alone, but on its **ecosystem**: vendors and individuals release new applications daily, and the OS needs a core toolset to support them — runtime libraries, coreutils, installers, system administration tools. The pre-Internet era distributed on floppy disks and CDs (DOS/Windows 95: double-click the installer, type the CD-Key); in the Internet era, AppStore, apt, rpm, PyPI, npm, and HuggingFace turned "release — install" into a network service.

Debian is the textbook case. Its mission statement is plain: "we want to create a free operating system, freely available for everyone" — free as in software freedom. apt (Advanced Packaging Tool, 1998) was a design decades ahead: `apt-get install firefox` resolves dependencies, downloads, verifies, and installs in one line. A deb package is essentially an archive: control.tar.xz holds the control file (Package, Version, Depends, Maintainer, and other metadata), data.tar.xz holds the actual files at absolute paths; dpkg does the installing — and dpkg itself is just an ordinary program on the OS, using system calls to "install" things.

The install lifecycle (Preinstall → Unpack → Configure → Triggers → Postinstall) is worth a note too: **it hands the package manager the power to run arbitrary code before and after installation**. A recent real event: the npm package axios, with over 300 million weekly downloads, was poisoned — the attack surface was exactly the postinstall hook. Supply-chain security is not a theoretical threat. Keeping lab evidence in `.shadow` and commit history in git follows the same idea: **traceability is a system's immune system**.

Looking back from the AI era, the application ecosystem is morphing again: developers remain the key to ecosystems, yet "qualified developers are too few"; will applications degrade into "tools" and "services"? Will GUIs disappear (A2UI, a protocol for agent-driven interfaces, is already on the way)? The answers will decide the shape of the next generation of operating-system courses.

### 12.5 Takeaways

- Loading an executable is execve's behavior: inherit fds and signal handlers, rebuild the address space, lay out the argc/argv/envp/auxv initial stack; shebang is a kernel special case for scripts;
- The UNIX→Minix→Linux history: every great system starts crude — "do not fear being bad; go build";
- The initramfs is the initial state for processes: the kernel unpacks a minimal file system in memory and execves the first process; pivot_root switches to the real root file system;
- Ecosystems prosper on package management: the deb structure, the install lifecycle, and supply-chain security are all stories atop "objects + API";
- On top of the Linux API, nothing cannot be done.

### 12.6 Reading Materials

- OSTEP Chapters 13–14 (the process API and execve semantics in detail);
- Dennis Ritchie, The Evolution of the UNIX Time-Sharing System;
- The kernel's command-line parameters (Linux documentation, man 7 bootparam);
- Linus Torvalds, Just for Fun (book);
- This site's Lecture 11 (linking and loading) and Lecture 5 (programs and processes).