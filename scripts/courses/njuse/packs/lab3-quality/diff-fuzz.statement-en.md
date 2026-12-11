## Background

Two dependable quality-assurance techniques combined: **differential testing** (feed the same input to two implementations; a mismatch is a caught bug — the mainstay for systems whose correctness is hard to judge, like compilers and databases) and **coverage-guided corpus minimization** (a fuzzing corpus keeps only the inputs that add new coverage — the daily routine of AFL-family tools). This problem (adapted from the "Software Quality Assurance" and "Software Analysis Tools" lectures of Nanjing University's Generative Software Engineering course, Fall 2026) distills both computations into one task.

## Task

Read a JSON object from standard input:

```json
{"differential": {"a": [<output strings>, ...], "b": [<output strings>, ...]},
 "minimize": {"corpus": [{"id": <identifier>, "branches": [<branch ids>, ...]}, ...]}}
```

Print three lines:

1. `diff <i>`: compare a and b position by position and report the 1-based index of the first mismatch; if they agree everywhere print `diff same`; when lengths differ, the longer one's extra tail counts as mismatching an "absent" value — report the first out-of-range position as the mismatch; only equal lengths with all positions equal count as same;
2. `kept <id1, id2, ...>`: one greedy pass over the corpus **in input order** — keep an input if it adds branches not yet in the covered set, discard otherwise; print kept ids comma+space separated; if all are discarded print `kept none`;
3. `branches <n>`: the total number of distinct covered branch ids after the greedy pass.

## Input

The JSON above; a and b each ≤ 10000 string elements; corpus ≤ 1000 items with ≤ 100 branch ids each.

## Output

Three lines as above.

## Examples

Input:

```json
{"differential": {"a": ["ok", "ok", "ok"], "b": ["ok", "FAIL", "ok"]},
 "minimize": {"corpus": [{"id": 1, "branches": [1, 2]}, {"id": 2, "branches": [2, 3]}, {"id": 3, "branches": [3, 4]}, {"id": 4, "branches": [1, 2, 3, 4]}]}}
```

Differential: position 2 mismatches → `diff 2`. Greedy: id 1 adds {1,2}, keep; id 2 adds {3}, keep; id 3 adds {4}, keep; id 4 adds nothing, discard. Output:

```text
diff 2
kept 1, 2, 3
branches 4
```

## Notes

- Mind the boundary when comparing with `zip` — compare the common length first, then handle the uneven tail;
- The greedy "adds something" test is a set difference: keep only when `set(branches) - covered` is non-empty;
- Real fuzzers also mutate, schedule, and deduplicate seeds — this problem keeps only the "coverage feedback" core; the full picture is in the lecture and the AFL paper.

## Constraints

- As in the input format; time limit 2000 ms, memory limit 256 MB.
