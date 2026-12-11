## Background

"How much of the code does this test suite cover?" is the first quantifiable question of software quality assurance. Statement coverage answers "which lines never executed"; branch coverage goes further and asks "did every if take both paths". Coverage-guided testing and fuzzing are both built on this metric. This problem (adapted from the "Software Quality Assurance" lecture and Lab 3 "Distill Yourself" of Nanjing University's Generative Software Engineering course, Fall 2026) asks you to implement the core computation of coverage statistics.

## Task

Read a JSON object from standard input:

```json
{"lines": <total number of lines N>,
 "traces": [[<executed line numbers>, ...], ...],
 "branches": [{"id": <branch id>, "taken": true/false}, ...]}
```

Line numbers are integers in 1..N; each trace is the sequence of lines a test execution passed through (repetitions allowed); a branch's `taken` marks whether that branch was exercised. Print (one item per line):

- `line-coverage <pct>%`: the number of **distinct** lines covered by the union of all traces ÷ N, percentage floored;
- `uncovered: <list>`: line numbers covered by no trace, ascending, comma+space separated; if none, print `uncovered: none`;
- `branch-coverage <pct>%`: branches with taken = true ÷ total branches, likewise floored; with zero branches print `branch-coverage none`;
- `trace <i> <pct>%`: the distinct lines covered by trace i alone (counting from 1) ÷ N.

## Input

The JSON above; N ≤ 10000, at most 100 traces with at most 5000 line numbers each, at most 1000 branches.

## Output

The statistic lines in the order above.

## Examples

Input:

```json
{"lines": 10, "traces": [[1, 2, 3, 2], [1, 2, 5, 6]], "branches": [{"id": 1, "taken": true}, {"id": 2, "taken": false}, {"id": 3, "taken": true}]}
```

Output:

```text
line-coverage 50%
uncovered: 4, 7, 8, 9, 10
branch-coverage 66%
trace 1 30%
trace 2 40%
```

(The union {1, 2, 3, 5, 6} has 5 lines → 50%; trace 1 covers {1, 2, 3} → 30%, trace 2 covers {1, 2, 5, 6} → 40%; branches 2/3 → 66%.)

## Notes

- Sets make union and difference direct; mind "distinct lines" — a repeated line inside one trace counts once;
- Floor all percentages with integer division (`//`), never round;
- Real tools (gcov/coverage.py) count bytecode or basic blocks with finer granularity — this problem simplifies the metric to lines and boolean branches, matching the idealized model in the lecture.

## Constraints

- As in the input format; time limit 2000 ms, memory limit 256 MB.
