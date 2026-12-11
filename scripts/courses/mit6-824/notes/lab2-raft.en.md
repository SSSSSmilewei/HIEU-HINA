# Lab 2: Raft Core State Machine (In-Site Judge)

> This page follows the official MIT 6.5840 materials (© MIT), lightly edited. For internal study use only.

## What This Lab Is About

Raft provides fault tolerance through replicated state machines: client requests are arranged into a log, all live replicas are guaranteed to see the same log, every replica executes the requests in the same order, and their states stay identical; as long as a majority survives, the service never stops. The official lab (Lab 3 in the 2026 schedule, lab-raft1.html) asks you to implement complete Raft in Go — goroutines, RPCs, locks, randomized timeouts — delivered in four parts: 3A elections, 3B logs, 3C persistence (including the Figure 8 test), and 3D snapshots; grading runs without `-race`, but you are expected to test yourself with `go test -race`. Most people burn their time debugging concurrency instead of thinking the protocol through.

The in-site version extracts the **three most central rules** of the protocol from that concurrent setting and turns them into three deterministic "input → output" simulations: the RequestVote vote decision (Figure 2 term rules plus the election restriction), the AppendEntries consistency check (log matching plus conflict truncation), and the commitIndex advance (majority plus the Figure 8 current-term check). Getting these three rules right with zero concurrency first makes the official lab's debugging surface much smaller — exactly what the official guidance recommends: when stuck, go back and re-read the whole of Figure 2.

## The In-Site Problems

The three problems are independent, each a single-file Go program: read standard input, write standard output; doing them in order is best. Figure 2 and Figure 8 refer to the Raft paper.

### raft-vote: RequestVote Vote Decision

You are one server in a Raft cluster receiving a RequestVote RPC. Decide whether to grant the vote following Figure 2 (RequestVote receiver implementation) of the Raft paper, and report your current term afterwards. The rules, in Figure 2 order:

- If the candidate's term $ct$ is less than my current term $mt$: deny; my term stays.
- If $ct > mt$: first raise my current term to $ct$ — a vote cast in an older term is void, so my vote state $vf$ no longer matters.
- Grant only if both conditions hold: at most one vote per term ($vf = -1$ not yet voted, or $vf = 0$ already voted for this candidate, a repeated request; $vf = 1$ voted for someone else — no second vote); and the candidate's log is at least as up-to-date as mine (compare the last entries: $clt > mlt$, or $clt = mlt$ with $cli \ge mli$).

**Input**: the first line holds $T$, the number of cases ($1 \le T \le 200$). Each case is one line of 7 integers:

```text
ct clt cli mt vf mlt mli
```

The fields: $ct$ is the candidate's current term; $clt, cli$ the term and index of its last log entry ($(0, 0)$ if the log is empty; indexes start at 1); $mt$ my current term; $vf$ my vote state; $mlt, mli$ my last log entry.

**Output**: for each case one line: `GRANT t` or `DENY t`, where $t$ is my current term after the RPC — a denial may still raise my term (rule 2).

Example: `3 2 5 3 1 2 5` means the candidate is in term 3 with last log entry (2, 5); I am in term 3, already voted for someone else, with last entry (2, 5) — equal terms, but my vote is spent, so the answer is `DENY 3`. And `4 1 2 3 -1 2 5`: the candidate's term 4 beats mine, my term rises to 4, but its log (1, 2) is older than mine (2, 5), so the answer is `DENY 4`.

```text
5
3 2 5 3 -1 2 5
3 2 5 3 1 2 5
3 2 4 3 -1 2 5
2 2 5 3 -1 2 5
4 1 2 3 -1 2 5
```

Sample output:

```text
GRANT 3
DENY 3
DENY 3
DENY 3
DENY 4
```

### raft-logmatch: AppendEntries Consistency Check

You are a Follower receiving an AppendEntries RPC from the leader. Apply Figure 2 (AppendEntries receiver implementation) together with the prefix-matching implementation suggested by the official lab guidance, and print the verdict plus your final log. Let $P$ = prevLogIndex, $PT$ = prevLogTerm, and let the leader carry $E$ new entries:

- If my log length $FL < P$: reject, log unchanged (log too short).
- If the term of my entry at index $P$ differs from $PT$: reject, log unchanged (skip this when $P = 0$: index 0 is a sentinel whose term is always 0).
- Otherwise accept: let $k$ be the largest index where both logs agree — starting from $k = P$, advance while my entry $k+1$ equals the leader's entry $k+1$ (the ($k-P+1$)-th of entries); $k$ stops at $\min(FL, P+E)$. Then truncate everything from index $k+1$ on and append the leader's entries $k+1 \ldots P+E$. If $k = P+E$ (all sent entries matched) and I still have older entries beyond index $P+E$, that tail is kept (a heartbeat with $E = 0$ never changes the log).

**Input**: the first line holds $T$, the number of cases. Each case takes three lines:

```text
P PT E
the terms of the leader's entries P+1..P+E (E integers; an empty line when E = 0)
FL followed by the terms of my entries 1..FL
```

Constraints: $0 \le P \le 100$, $0 \le E \le 50$, $0 \le FL \le 100$, terms at most $10^9$.

**Output**: per case, two lines: `ACCEPT` or `REJECT`, then the term sequence of my final log (an empty line for an empty log).

Example: $P=2$, $PT=2$, $E=3$, entries `2 3 4`, my log `[1, 2, 2, 3, 4]`: entry 2 matches, and 2, 3, 4 all agree beyond it, so $k$ reaches 5 and the output is `ACCEPT` and `1 2 2 3 4`. If my log were `[1, 2, 9, 3, 4]`: entry 2 still matches, but entry 3 (9 vs 2) conflicts, so I truncate and append the leader's 2, 3, 4, ending with `1 2 2 3 4`.

```text
4
2 2 3
2 3 4
5 1 2 2 3 4
0 0 3
5 6 7
3 5 6 7
3 3 2
3 4
4 1 3 3 3
1 1 2
2 2
2 2 1
```

Sample output:

```text
ACCEPT
1 2 2 3 4
ACCEPT
5 6 7
ACCEPT
1 3 3 3 4
REJECT
2 1
```

### raft-commit: Majority and commitIndex

You are the leader (current term $T$) with a log of $L$ entries and commitIndex $C$; every follower's matchIndex (the highest index where its log matches yours) is known. Advance commitIndex by the Figure 2 leader rule:

> For $N$ from $L$ down to $C+1$: if a majority of servers (the leader counts itself) have log entries up through index $N$, and the term of your entry $N$ equals the current term $T$, set commitIndex to $N$ and stop. If no such $N$ exists, commitIndex stays.

The second check is the heart of the paper's Figure 8: an entry from an old term must not be committed merely because a majority holds it — it commits only when a current-term entry above it gets committed and drags it along. Skip that rule and you get the classic 3B disaster of committing a doomed old-term entry that a new leader later overwrites.

**Input**: the first line holds the number of cases $T_0$. Each case takes three lines:

```text
S T C
L followed by the terms of leader log entries 1..L
S-1 integers: every follower's matchIndex
```

Constraints: $3 \le S \le 7$ servers, $1 \le L \le 100$, $0 \le C \le L$, and every matchIndex between $0$ and $L$.

**Output**: per case, one line: the new commitIndex.

Example: $S=5$, $T=3$, $C=0$, log `[1, 2, 1, 3, 3]`, matchIndex `[3, 3, 0, 0]`: entry 3 has a majority (leader plus two = 3 servers), but its term 1 ≠ 3, so it cannot commit; no higher index has a majority either, and the answer is `0`. With the same log and matchIndex `[5, 5, 0, 0]`: entry 5 has a majority and term 3 == 3, so commitIndex jumps to 5 — entry 3 is committed along the way — and the answer is `5`.

```text
3
5 3 0
5 1 2 3 3 3
4 4 2 2
5 3 0
5 1 2 1 3 3
3 3 0 0
5 3 0
5 1 2 1 3 3
5 5 0 0
```

Sample output:

```text
4
0
5
```

## Submitting and Judging

Submitting works as in Lab 1: on this item's page click "打开作业台" (open the assignment workbench) — statement on the left, code editor on the right, one editable Go file per problem; after you submit, the judge compiles and runs it, comparing standard input/output case by case, with per-case results.

All public samples (inputs and expected outputs) are visible on the problem page; a set of hidden cases also counts toward the final verdict. Self-test each problem locally with `go run` before submitting; the three problems are independent, so you can move on and come back.

## Relation to the Official Lab

The official lab (Lab 3 in the 2026 schedule) uses labrpc to simulate an unreliable network — delayed, reordered, dropped RPCs — and `go test -race` to catch data races, in four escalating parts: 3A elections and heartbeats, 3B log replication, 3C persistence (home of the Figure 8 test), and 3D snapshots plus InstallSnapshot. The three in-site problems are exactly the three rules that are hardest to think straight about in 3A/3B/3C; with them correct in a zero-concurrency setting, what remains in the official lab is mostly concurrent engineering — lock granularity, heartbeat pacing (no more than ten per second), and the election timeout (well above the heartbeat interval, yet a new leader within five seconds). For the full challenge, follow the official lab-raft1.html.

## Common Pitfalls

- A denial may still raise your term: when the candidate has a higher term but a staler log, you must reply `DENY` and step up to the new term — Figure 2's "reply with currentTerm" is exactly what makes a stale leader step down.
- After a term bump, a vote cast in the old term no longer constrains you: "one vote per term" is counted in the current term.
- The two rejection paths of AppendEntries are separate: log too short ($FL < P$) versus prevLogTerm mismatch; when $P = 0$ the second check never happens (index 0 is the sentinel).
- Don't forget the leader itself when counting a majority — start the count at 1. The two checks, majority and current-term, are inseparable; if the term check fails, keep scanning downward instead of giving up — that is exactly Figure 8's behavior.
- A reminder from the official lab: Figure 2's full logic is spread across the figure's sections (Arguments, Receiver implementation, Rules for Servers, State); when stuck, re-read the whole figure instead of staring at one cell.
