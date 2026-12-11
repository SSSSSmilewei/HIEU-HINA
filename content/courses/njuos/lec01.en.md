> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 1 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 1: Course Overview

### 1.1 What This Course Is About

One sentence: **the operating system is the bridge between software and hardware**. You use operating systems every day — Android on your phone, Windows and Linux on your laptop, Linux on servers — but "being able to drive" and "understanding the engine" are different things. This course opens the hood:

- Looking down, the **hardware view**: how the CPU responds to interrupts between instructions, how memory addresses go through the MMU, why disks are slow;
- Looking up, the **application view**: to an application, the operating system is **a set of objects (processes, files, devices, ...) plus the APIs that operate on them (system calls)**;
- Abstracted away, the **mathematical view**: programs are state machines, and the operating system manages a collection of state machines.

These three viewpoints run through the whole course. With them, "understanding operating systems" becomes something you can verify with your own hands: we pick some suitable software (UNIX command-line tools, C programs) and some relatively simple hardware (x86-64/RISC-V CPUs, memory, disks), and run every concept for you on real machines.

**Reference textbook**: Operating Systems: Three Easy Pieces (OSTEP, by the Remzis at Wisconsin; free in English online). Its three parts — virtualization, concurrency, persistence — map exactly onto the three threads of this course; after each lecture we list the matching chapters.

### 1.2 A Program Is a State Machine

The most important perspective of the course, established right here: **a program is a state machine**.

```c
int main() { printf("Hello, OS World!\n"); return 0; }
```

Strip away every detail of a program — what remains? Its "state" and "how the state transitions":

- **State**: the program's entire world at one instant — every register and every byte of memory;
- **Transition**: executing one statement (or one machine instruction) moves the machine from one definite state to another definite state.

```text
initial state s0 --execute statement 1--> s1 --execute statement 2--> s2 --> ...
```

This abstraction seems almost childishly simple, yet it is remarkably powerful:

1. **It defines "what a program does"**: a program's behavior is the sequence of states it passes through. What a debugger (gdb) does is "pause the state machine, take a look, execute one more step";
2. **It makes concurrency precise**: multiple threads are multiple state machines sharing part of their state, and a concurrency bug is an "impossible" state that turns out to be reachable;
3. **It unifies compiler optimization, formal verification, and model checking** — all reasoning in the world of state machines.

You will see this sentence again and again: **Everything is a state machine.**

### 1.3 Course Threads and Grading

The Spring 2026 course is built on a "3-credit" main line of 30 lectures, two per week (Tuesday and Thursday), organized into four threads:

| Thread | Lectures | Content |
| --- | --- | --- |
| Introduction | 1–4 | the three viewpoints; a program is a state machine; OS in the age of Agentic AI |
| Virtualization | 5–12 | processes and address spaces, system calls, the C standard library, linking and loading |
| Concurrency | 13–21 | multiprocessor programming, mutual exclusion and synchronization, concurrency bugs, parallel algorithms, SIMT |
| Persistence | 22–30 | device drivers, file systems, databases, security, virtual machines and containers |

Grading: **closed-book final exam 50% + in-class quiz 10% + labs 40%**. The final exam takes place on July 2, 2026; the hard deadline for labs is one month after the final.

There are 9 MiniLabs (M1–M9), released alongside the lectures. The official Online Judge runs in an Ubuntu 22.04 container (gcc 11.4); the in-site judged versions of this course match that environment. Two honest conventions about the labs:

- **The Online Judge is strict**. Any slip — environment issues, compiler warnings, the smallest output difference — is caught. This helps you drop the "close enough" habit; compile and test locally before submitting.
- **AIGC policy**. The course does not ban AI, but it draws a red line: parts unrelated to the OS (algorithm skeletons, utility scripts) may be AI-generated; for parts touching OS interfaces you may ask an AI "how does this syscall work", but you must **make the calls, debug, and observe the results yourself** — those interfaces are the main content of the closed-book final.

### 1.4 Hands-On: Your First Lab Environment

All labs live in a single Git repository (Nanjing University GitLab):

```bash
git clone https://git.nju.edu.cn/jyy/os2026.git
```

You get a nearly empty working directory (`testkit/`, `oslab.mk`, ...). When a lab is released, run `git pull origin M1` to fetch its framework; run `make submit` inside the lab directory to submit to the Online Judge (tokens are issued to your university email). The default `make` also snapshots your code into `.shadow` — it preserves the evidence of your work.

Prepare a usable UNIX programming environment (bare-metal Linux/macOS, WSL, or a VM), with a compiler, git, and an editor installed. The acceptance test is simple: can you **edit, compile, and debug C code** on this machine?

### 1.5 Takeaways

- The operating system is the bridge between software and hardware; the way to understand it is to "find some suitable software and some relatively simple hardware" and wire them together yourself;
- **A program is a state machine**: states plus transitions — the thinking tool used throughout the course;
- Application view: the OS = a set of objects + APIs that operate on them;
- Grading = final 50% + quiz 10% + labs 40%; labs are judged on the OJ, which is strict — start early.

### 1.6 Reading

- OSTEP preface and Chapters 1–2 (Introduction to Operating Systems);
- Harley Hahn's Guide to Unix and Linux (optional further reading);
- The "study guide" page on this site: how to use the in-site notes, in-site judging, and the assessment.
