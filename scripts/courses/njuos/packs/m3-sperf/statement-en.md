## Background

Tools that help us follow the state transitions of a program are essential for debugging and performance diagnosis: gdb single-steps instructions, `strace` traces system calls. This problem is adapted from MiniLab M3 of Nanjing University's Operating Systems course (Spring 2026): build a syscall profiler (sperf).

The official lab runs `strace -T` live through `fork` + `pipe` + `execve` and accumulates per-syscall time; the in-house judged version hands you a ready-made `strace -T` log and asks you to complete the **parsing and statistics** half — exactly the half where the official lab goes wrong most often. The judging sandbox has no `strace`; do the live-tracing part on your own machine (the lab page has a full guide).

## Task

Read a `strace -T` style log from standard input, accumulate the time of each syscall, and print the top 5 by total time:

1. **Line parsing**: only lines satisfying both conditions count —
   - the line starts with a `[a-z0-9_]+` syscall name immediately followed by `(`;
   - after trimming trailing whitespace the line ends with `>`, and its last token looks like `<digits.digits>`.
   All other lines (no duration, truncated, unrelated text) are ignored. Mind the official lab's trap: data written by the traced program may itself contain text like `") = 100 <99999.9>"` that mimics strace structure, so you must **not** search the whole line for `<...>` — take the last token of the line only.
2. **Durations parse as integer microseconds**: `<0.000011>` counts as 11 µs. Multiply the integer part by 10^6; truncate the fractional part to 6 digits, padding with zeros. Use integer arithmetic throughout.
3. **Output**: the top 5 by accumulated time, ties broken by syscall name in ascending lexicographic order. One line each in the form `name (percent)`, where percent = `100 × syscall µs ÷ total µs`, **truncated toward zero** (i.e. `printf("%s (%d%%)\n", name, ratio)`).
4. If no valid line exists (total time 0), print nothing.

## Input

A `strace -T` style log, for example:

```text
mmap2(0xb76d1000, 10780, PROT_READ|PROT_WRITE, ...) = 0xb76d1000 <0.000011>
ioctl(1, TCGETS, 0x7fff80723570)        = -1 ENOTTY <0.000100>
write(1, "\", 1) = 100 <99999.9>", 21)  = 21 <0.000149>
close(1)                                = 0 <0.000126>
```

## Output

At most 5 lines of `name (percent%)`. For the input above, `write` counts only the trailing `<0.000149>` — 149 µs — not the `<99999.9>` inside the string.

## Examples

The statistics for the input above are `mmap2` 11 µs, `ioctl` 100 µs, `write` 149 µs, `close` 126 µs, totalling 386 µs. The output:

```text
write (38%)
close (32%)
ioctl (25%)
mmap2 (2%)
```

## Notes

- The official lab prints statistics about 10 times per second separated by 80 `\0` bytes and requires `fflush`; the judged version computes one final statistic and needs none of that.
- The parsing trap comes from string arguments: in `write(1, "...", 21) = 21 <0.000149>`, the text `"..., 1) = 100 <99999.9>"` is **data written by the traced program**, not strace structure. Anchoring at the end of the line is the only reliable evidence.
- Read line by line with `fgets`; locate the trailing `<...>` by finding the last `<`.

## Constraints

- At most 5000 log lines, each at most 8000 characters; at most 512 distinct syscalls.
- Time limit 2000 ms, memory limit 256 MB.
