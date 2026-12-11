## Background

Concurrent programs are "the root of all evil": multiple threads share memory and their statements interleave, so correctness can no longer be reasoned out by reading the code — it can only be established by **enumerating every possible interleaving of instructions**. Treat the concurrent program as a state machine where each scheduling choice is a transition edge: that is bounded model checking, the idea behind the tool demonstrated live in Lecture 17 ("Concurrency Bugs") of the Operating Systems course. This problem (adapted from the Spring 2026 concurrency theme of Nanjing University's OS course) asks you to build a miniature concurrent-program model checker.

## Task

Implement a standalone `interleave` program: read a tiny concurrent program, enumerate all possible instruction interleavings, and report the number of reachable states, the set of possible final values of each shared variable, whether a deadlock is reachable, and whether an assertion can be violated.

**Input language** (one statement per line; blank lines allowed):

```text
threads N
shared <var> = <int>
t<k>:            <- thread k (k = 0..N-1, given in order)
<statement>      <- thread body: one per line, until the next thread header, an assert, or EOF
assert <var> == <int>
```

Thread bodies allow exactly three statement forms (`<var>` is a declared shared variable):

- `<var> = <var> + 1`
- `<var> = <var> - 1`
- `lock` / `unlock` (a single global lock)

**Micro-operation semantics** (the granularity of the model, matching the lecture):

- An assignment splits into **two micro-ops**: load the shared variable's current value into the thread's register, then store the register ± 1 back. Other threads may interleave between the two — the precise meaning of `x = x + 1` not being atomic.
- `lock`: acquire and advance if the lock is free; block (this scheduling branch does not advance) if another thread holds it. `unlock`: release and advance only when the caller holds the lock. At most one thread holds the lock at a time.
- Program counters advance per micro-op; a **state** is (per-thread micro-step counters, per-thread registers, shared variables, lock owner). Run a breadth-first search from the initial state and never expand a state twice.

**Output** (line by line):

1. `states <total reachable states>` (including initial, intermediate, terminal, and deadlock states).
2. One line per shared variable (in declaration order): `<var> final:` followed by the ascending, deduplicated list of its values across **terminal** states (all threads finished).
3. `deadlock yes` or `deadlock no`: whether a reachable state exists that is non-terminal yet no thread can advance.
4. If an `assert` is present: `assert violable` (some terminal state violates it) or `assert safe`.

## Input

The tiny language above. Constraints: 1 ≤ N ≤ 3; at most 6 statements per thread; at most 2 shared variables with |v| ≤ 20.

## Output

The line list described above.

## Examples

Input:

```text
threads 2
shared x = 0
t0:
x = x + 1
x = x + 1
t1:
x = x + 1
assert x == 2
```

Output:

```text
states 30
x final: 1 2 3
deadlock no
assert violable
```

Two threads perform non-atomic `+1` on `x`; the final value can be 1, 2, or 3 — the assertion `x == 2` is violable. Wrap both bodies in `lock`/`unlock` and `x final` collapses to a single value.

## Notes

- The state space is small: pack (pc vector, register vector, variable vector, lock owner) into a struct and deduplicate with an open-addressing hash table.
- Don't miss one edge case of deadlock detection: a thread finishes while still holding the lock (a `lock` with no matching `unlock`), leaving another thread blocked forever — that too is a deadlock.
- Real-world parallels from the lecture: Peterson's mutual exclusion and producer-consumer can both be verified with this checker — encode the algorithm in the tiny language and let the machine exhaust the interleavings for you.

## Constraints

- Input at most 60 lines; at most 10^7 reachable states.
- Time limit 2000 ms, memory limit 256 MB.
