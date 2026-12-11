## Background

Commits link into a directed acyclic graph through parent pointers: a branch is a chain, and a merge makes the graph fork and rejoin. Answering "who is whose ancestor" and "where do these two branches meet" is the graph algorithm behind rebase, bisect, and cherry-pick. This problem (adapted from the version-management part of Lab 1 of Nanjing University's Generative Software Engineering course, Fall 2026) gives you a commit graph and asks you to answer queries.

## Task

Read from standard input:

- The first line holds an integer N (number of commits);
- The next N lines each read `<oid> <parent1> <parent2> ...`: commit ids are 40-character hex strings (treat them as identifiers; no validation), followed by 0 to 2 parent ids (ordinary commits have 1, merges 2, roots 0), space-separated;
- Then query lines until EOF, each being one of:
  - `reachable A B`: is B reachable from A by following parent pointers (A reaches itself — answer yes);
  - `merge-base A B`: the nearest common ancestor of A and B — a commit reachable from both A and B whose children are not all... specifically, a commit reachable from both A and B such that none of its children is reachable from both; if several qualify, print the one that appears **earliest in the input**; if none, print `none`;
  - `count A`: the number of commits reachable from A (including A itself).

Output one line per query: reachable answers `yes`/`no`, merge-base answers an oid or `none`, count answers an integer.

## Input

As above. N ≤ 500, at most 500 queries; commit ids are pairwise distinct, all parents refer to declared commits, and the graph has no cycles.

## Output

One line per query, in input order.

## Examples

Input:

```text
5
aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
cccccccccccccccccccccccccccccccccccccccc aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
dddddddddddddddddddddddddddddddddddddddd bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb cccccccccccccccccccccccccccccccccccccccc
eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee dddddddddddddddddddddddddddddddddddddddd
reachable eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
reachable aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
merge-base dddddddddddddddddddddddddddddddddddddddd cccccccccccccccccccccccccccccccccccccccc
count eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee
```

Output:

```text
yes
no
cccccccccccccccccccccccccccccccccccccccc
5
```

## Notes

- For reachable, run one DFS/BFS from A along parent pointers; count takes the size of the visited set;
- A straightforward merge-base: compute the sets reachable from A and from B, then pick nodes in the intersection none of whose children lie in the intersection; at this scale (≤ 500) the straightforward solution suffices;
- Edges point "child → parent" — do not reverse the direction.

## Constraints

- N ≤ 500, at most 500 queries; time limit 2000 ms, memory limit 256 MB.
