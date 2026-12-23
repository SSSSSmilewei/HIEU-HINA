> This lab guide was compiled and adapted into prose by the HIANA Association from the official MiniLab M2 page of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lectures; the official page states the requirements, and this page adds background explanations and notes on the in-site judged version — it is not an official transcript. The lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## [M2] Printing the Process Tree, pstree (In-Site Judged)

The operating system offers applications "a set of objects" and APIs to access them. Every modern OS ships a task manager to watch program state — how active each process (each state machine) is, how much memory it holds, and so on. Every process except the root has a unique parent; drawing all processes in a parent-child tree is exactly what M2 asks. It looks simple — but doing it means touching, with your own hands, the claim that "processes are objects of the OS". This page has five parts: background, the official requirements, the in-site judged version, the official judge and local workflow, and the AIGC policy.

### 1.1 Background: Everything is a File

Linux runs many programs at once; a running program is a process. The OS designer faces a choice: which API exposes the process list to applications? One option is a type-safe iterator interface (the road Windows took with WMI):

```text
Snapshot *CreateProcessSnapshot();  // iterator begins
Process *FirstProcess(Snapshot *s);
Process *NextProcess(Process *p);
int ReleaseProcessSnapshot(Snapshot *s);
```

UNIX's designers picked another road: **make the OS state part of the file system**. Everything is a file — the process list can be part of "everything" too. Linux provides procfs, mounted at /proc: inside, besides files like cpuinfo, there are many directories named by numbers — each name is a process ID, and each directory holds that process's runtime data. The parent PID hides in /proc/[pid]/stat (the fourth field); `man 5 proc` documents every field. Many Online Judges read process time and memory through procfs; the ps command is essentially a procfs parser — check with strace if you doubt it:

```text
$ strace ps
openat(AT_FDCWD, "/proc/1/stat", O_RDONLY)  = 6
read(6, "1 (systemd) S 0 1 1 0 -1 ...", 1024) = 190
close(6)                                    = 0
```

One small exercise along the way: the type of a process ID in C is `pid_t` — don't know what it really is? Beyond "grabbing" an answer from an AI, the Internet has a more authoritative definition: the Process Identification section of the glibc manual. From now on, when you meet "what is this type / what does this macro mean", think of the manual first — a habit this course stresses again and again, and it starts here.

This is the living textbook for "Everything is a File": put state into the file system, and applications read it with the open/read/close they already know — and cat, grep, and wc all work on it directly, a freedom a type-safe API cannot give.

### 1.2 Overview of the Official Requirements

The official lab asks for pstree: print the system's processes as a parent-child tree. The system's own pstree command (from the psmisc project, about 1,600 lines of C) formats it beautifully:

```text
systemd-+-accounts-daemon---{gdbus}
        |-acpid
        |-atd
        |-cron
        |-2*[iscsid]
        ...
```

The command-line interface (man-page style):

```text
pstree [-p] [-n] [-V]
```

- `-p` or `--show-pids`: print each process's PID;
- `-n` or `--numeric-sort`: sort each process's direct children by PID ascending;
- `-V` or `--version`: print version information.

Arguments may appear in any combination; merging single letters (like `-np`) is not required. The **correctness standard** is looser than you would guess: just output the system's processes — the shape of the tree is entirely yours: indentation, box-drawing, bracket sequences, all fine; even a slightly imperfect process list is tolerated. The official standard is deliberately loose so you spend your energy on the real point — "reading processes and their parent-child relation out of OS objects". The lab page also carries a warning worth copying down: **beware the capability decay AIGC brings** — one sentence to an AI generates a correct tree, but for a CS graduate, outsourcing everything to AI means losing control entirely; think through the decomposition and design of "build the tree + print the tree" yourself, discuss with the AI, then turn your own design into code — the "low-level" logic and debugging may go to the AI.

The lecture already sketched the algorithm: read the rooted tree as a "bracket sequence" (pre-order traversal); each node's indentation equals its bracket nesting depth; to make it pretty, "walk left" to your ancestor's column drawing `-` as you go, then draw the vertical bars. Correctness first, beauty second.

Keep a minimal complete example at hand — it beats ten pages of algorithm prose. Suppose the snapshot holds this tree (PIDs in parentheses):

```text
1 systemd
  2 acpid
  3 accounts-daemon
    7 gdbus
    9 gmain
```

Written as a bracket sequence it is `1(2, 3(7, 9))`; printed with depth-based indentation it is the five lines above; rendered "drawing lines to the left" it becomes the original pstree tree shape. Three forms, one tree — the data structure never changed, only the rendering did. Keep this example in your test directory: after every change, run it first, then move to the big snapshots.

### 1.3 The In-Site Judged Version: Doing the Lab in the Workbench

M2 ships with an in-site judging package: open the "[M2] Process Tree pstree (In-Site Judge)" item in the course catalog to reach the workbench — one problem, pstree, editing pstree.c.

The biggest difference from the official lab: **the official one scans the live /proc; the in-site one reads a process snapshot from standard input**. The reason is practical: a live process list differs on every run, so judging could never have a deterministic expected output; while "read a snapshot from a file" is precisely the design the lecture imagined — the OS writes its state into a text file (say /system/processes.json) and applications read it with file APIs. The in-site judged version makes that vision real: the first line of stdin is the process count N, then one line per process, `pid ppid comm` — a textual snapshot of procfs.

The exact conventions (matching the official semantics one to one): one line per process, indented 2 spaces per depth; a process's children sorted by name in byte order by default (with `-n`, by numeric PID); with `-p`, append ` (<pid>)` after the name; `-V` prints one line `pstree (hiana-1.0)`; all output compared byte for byte. Input guarantees: PIDs pairwise distinct; each ppid is either 0 (a root) or a PID present in the table; no cycles; possibly several trees (a forest). Having finished the in-site version, you should be able to swap "read stdin" for "enumerate /proc's numeric directories + parse the stat field" and get the full pstree the official lab wants — a dozen lines of change.

The judging environment matches the official judge (an Ubuntu container + gcc, single-file compile). Three levels of hints; "Run" takes your own input, "Submit" runs every case (including hidden ones). Time limit 2000 ms, memory limit 256 MB.

### 1.4 The Official Judge and Working Locally

To do the original lab on the official Online Judge (requires a Nanjing University email to receive a token):

```bash
git clone https://git.nju.edu.cn/jyy/os2026.git
git pull origin M2      # fetch the M2 lab framework
# ... implement your pstree.c ...
make submit             # run inside the lab directory; TOKEN required
```

M2's soft deadline is April 12, 2026 — submitting before it earns +5%. The judge runs an Ubuntu 22.04 container (gcc 11.4.0); grading follows M1's scheme: Rejected 10%; some easy tests 60%; all easy 80%; everything 100%. The judge collects only what is in os-workbench/.git — no lab report needed; the default make snapshots your code into .shadow.

A local tip: procfs is the best test data source — write a small script that dumps /proc as `pid ppid comm` lines (or just use the in-site input format), then compare your pstree against the system's pstree -p on the same snapshot: the two trees should agree in shape (character-level agreement is unnecessary — the official standard already allows freedom of shape). Automating the "compile → run → edit" loop pays off: one Makefile line `make test` beats retyping commands; the tool-call history of an AI agent is full of such good habits — watch it and learn. Novices retype every command; practiced hands write `gcc a.c && ./a.out`; beyond that, a Makefile; beyond that, file changes trigger tests automatically — the evolution of your toolchain is the story of your growth.

### 1.5 AIGC Policy and Hints

The AIGC policy matches the official one: parts unrelated to the OS (algorithm skeletons, utility scripts) may be AI-generated; for the parts touching OS interfaces — here, traversing and parsing procfs — you may ask an AI "which field of that file is the parent PID", while making the calls, debugging, and observing the results yourself. Nothing stops you from using an AI: let it teach you, let it review your design; what must not be outsourced is your understanding of the operating system. The judge does not collect understanding; the closed-book final does.

Hints: sort children by name in **byte order**, not locale-collated alphabetical order — memcmp suffices, and strcoll will surprise you across locales; with a forest, emit trees in ascending root PID; and "does `-V` followed by other arguments count as an error?" — the in-site judged version pins all such ambiguities down in the statement; read the Task and Output sections fully before coding; and keep `man 5 proc` at hand as the contract between you and the real system when checking the stat fields.