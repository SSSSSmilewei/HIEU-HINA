## Background

The operating system provides applications with "a set of objects" and the APIs to access them. Task managers (such as Linux `pstree`) display the parent-child relationships between processes — the most direct window into into "a process is a state machine". This problem is adapted from MiniLab M2 of Nanjing University's Operating Systems course (Spring 2026): print the process tree.

The official lab reads the live process list from `/proc`; the in-house judged version reads a **snapshot from standard input** instead — exactly the idea from the lecture of "exposing OS state as a file like `/system/processes.json`": the OS puts its state into the file system, and applications read it with the familiar file APIs. This is what makes byte-exact expected outputs possible; after finishing this problem you should be able to write the full `/proc`-reading version yourself.

## Task

Implement a standalone `pstree` program (write your own `main`) with the command-line interface:

```text
pstree [-p|--show-pids] [-n|--numeric-sort] [-V|--version]
```

- `-p` or `--show-pids`: append each process's PID after its name.
- `-n` or `--numeric-sort`: print each process's direct children sorted by pid ascending (default: by process name ascending).
- `-V` or `--version`: print one line `pstree (hiana-1.0)` and exit immediately (ignore standard input).
- Options may be freely combined; merged short options (e.g. `-np`) are not required.

## Input

The first line holds an integer N (1 ≤ N ≤ 4096); the next N lines each hold three fields: `pid ppid comm` — the process ID, the parent process ID, and the process name. A name is a single whitespace-free token (≤ 15 characters). `ppid = 0` marks a root; the input guarantees distinct pids, ppid equal to 0 or an existing pid, no cycles, and possibly several trees (a forest).

## Output

- Print the roots of all trees in ascending pid order; print each tree recursively.
- Each process occupies one line: 2 spaces per depth of indentation, then the process name; with `-p`, append ` (<pid>)`.
- Children of the same process: ascending by `comm` bytes by default (ties by pid), or ascending by pid with `-n`.
- No extra whitespace beyond the indentation and the single newlines.

## Examples

Input:

```text
4
1 0 systemd
3 1 accounts-daemon
2 1 acpid
4 3 gdbus
```

Default output (sorted by name; `gdbus`, the child of `accounts-daemon`, is indented under it):

```text
systemd
  accounts-daemon
    gdbus
  acpid
```

With `-n`, children are sorted by pid, so `acpid` (pid 2) comes before `accounts-daemon` (pid 3); with `-p` the first line is `systemd (1)`.

## Notes

- The official `pstree` draws pretty trees with `|` and `├` and merges identical names into `2*[iscsid]`; the in-house version uses the plain indentation format above and does **not** merge — the official lab likewise allows any tree layout as long as all processes appear.
- The lecture asks a question worth pondering: Windows exposes the process list through type-safe APIs like WMI, while UNIX puts OS state into files under `/proc` — what are the trade-offs of each design?
- When you do read `/proc`, the 4th field of each process's `stat` file is the ppid; enumerate the numeric directories with `opendir`/`readdir`.

## Constraints

- 1 ≤ N ≤ 4096, process names ≤ 15 characters; time limit 2000 ms, memory limit 256 MB.
