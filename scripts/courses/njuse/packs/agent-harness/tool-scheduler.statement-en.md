## Background

Another piece of groundwork inside an agent harness: scheduling a set of dependent tasks onto k workers. Build-system task graphs (make/ninja), CI pipelines, and datacenter job schedulers are all this problem. This problem (adapted from an engineering case in the "Agent-Native Development" lecture of Nanjing University's Generative Software Engineering course, Fall 2026) asks you to implement a **deterministic** scheduling simulator — the same input always yields the same timeline, which is also the basis of reproducible evaluation.

## Task

Read a JSON object from standard input:

```json
{"workers": <positive integer k>, "tasks": [{"name": "<name>", "ms": <positive integer duration>, "deps": [<dependency task names>, ...]}, ...]}
```

Simulate by these rules (time unit: milliseconds, starting at 0):

- A task becomes "ready" only after all its dependencies finish; every name in `deps` must appear among the tasks, and task names are distinct;
- At every instant, idle workers (numbered 1..k, lowest first) pick up ready tasks in turn; among ready tasks, **input order** wins;
- A task starts at the moment it is picked up, runs for ms milliseconds, and finishes at end = start + ms, freeing its worker;
- Simulate until all tasks finish. If there is a dependency cycle or some task can never become ready, print `DEADLOCK`.

Output one line per task: `<name> <start> <end> <worker>`, in input order; then a final line `makespan <largest end>`.

## Input

The JSON above; at most 200 tasks, ms ≤ 10^4, k ≤ 8.

## Output

One line per task plus the makespan line; or DEADLOCK.

## Examples

Input:

```json
{"workers": 2, "tasks": [{"name": "build", "ms": 5, "deps": []}, {"name": "test", "ms": 3, "deps": ["build"]}, {"name": "docs", "ms": 4, "deps": []}]}
```

At time 0, worker 1 takes build (0–5) and worker 2 takes docs (0–4); at time 4 docs finishes but test is not yet ready; at time 5 build finishes and worker 1 takes test (5–8). Output:

```text
build 0 5 1
test 5 8 1
docs 0 4 2
makespan 8
```

## Notes

- Advance time by events: the next instant is the earliest finish time among running tasks — do not poll millisecond by millisecond (ms up to 10^4 would be too slow);
- "Workers pick up lowest-number-first, tasks win by input order" together guarantee determinism — judging compares byte for byte;
- Cycle detection can be a topological check after parsing (Kahn's algorithm), or, during simulation, "there are idle workers but no ready task while unfinished tasks remain".

## Constraints

- At most 200 tasks, k ≤ 8, ms ≤ 10^4; time limit 2000 ms, memory limit 256 MB.
