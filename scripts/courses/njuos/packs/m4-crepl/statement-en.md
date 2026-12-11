## Background

A REPL (Read-Eval-Print Loop) executes code fragments interactively inside a live runtime, cutting the cost of the "edit, run, observe" cycle. Most modern languages ship one; even a compiled language like C can have one — by compiling every line into a shared library and loading it into the address space at run time. This problem is adapted from MiniLab M4 of Nanjing University's Operating Systems course (Spring 2026): build the C REPL, `crepl`.

The judging sandbox has `gcc` (your crepl is itself compiled with gcc), so invoking it again at run time is fine; the dynamic loader `dlopen`/`dlsym` works too (glibc 2.34+ merged the `dl*` functions into libc — no `-ldl` needed).

## Task

Implement a standalone `crepl` program (write your own `main`) that reads standard input line by line:

- If a line **starts with `int `** and is a complete function definition (e.g. `int fib(int n) { if (n <= 1) return 1; return fib(n - 1) + fib(n - 2); }`), compile and load it into the address space, then print `OK.`.
- Otherwise treat the line as an **int expression**: generate a wrapper function (e.g. `int __expr_wrapper_7() { return (expression); }`), compile it together with all previously defined functions, load, call it, and print `= <value>.`.
- Expressions and functions may call **previously defined functions**; no global variables, no C standard library calls (same as the official rules; the test data stays within them).
- `fflush(stdout)` after every line so results appear immediately.

Both kinds of lines must go through "compiled by `gcc`, loaded by the dynamic linker" — the heart of the official lab. Write temporary files into the current directory (the judging working directory is writable).

## Input

Several lines: function definitions (starting with `int`) and expressions, interleaved. Everything is valid single-line C with `int` as the only type.

## Output

Each function definition prints `OK.`; each expression prints `= <integer value>.`.

## Examples

Input:

```text
int fib(int n) { if (n <= 1) return 1; return fib(n - 1) + fib(n - 2); }
fib(10)
int gcd(int a, int b) { return b ? gcd(b, a % b) : a; }
gcd(256, 144) * gcd(56, 84)
1 + 2 || (fib(3) * fib(4))
```

Output:

```text
OK.
= 89.
OK.
= 448.
= 1.
```

## Notes

- The official lab also suggests a deeper "mini linker" route (parsing `.o` relocations and loading by hand); the judged version only checks functional correctness.
- Writing all previously defined functions into the source file each time is the simplest approach: recompile "all functions + wrapper" per line — the O(n²) compile volume is trivial at this scale.
- gcc's stdout/stderr must be redirected to `/dev/null` (or a file), or it pollutes your stdout and fails the judge — a real systems-programming detail of this lab.

## Constraints

- Each line at most 4000 characters; at most 12 lines per case; function names follow C identifier rules.
- Time limit 8000 ms (every line triggers a compile), memory limit 256 MB.
