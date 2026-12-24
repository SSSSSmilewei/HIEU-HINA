# On-Site Judge 3 (OJ-3): Linearizable Key/Value Service

> This page follows the official MIT 6.5840 materials (© MIT), lightly edited. For internal study use only.

## What This Lab Is About

The official key/value lab (Lab 4 in the 2026 schedule, kvraft) builds a fault-tolerant KV store on top of Raft: the 2025/2026 edition of `kvraft` uses the same versioned `Put(key, value, version) / Get(key)` interface as Lab 2 (dropping `Append`), whereas the classic 2020–2023 edition used `Put / Append / Get` with a `(clerkId, seqId)` dedup table. In either edition, requests are replicated through Raft so the service stays available while a majority of servers is alive, and two hard requirements hold: writes must be at-most-once, and the full operation history must be linearizable. On-site `kv-dedup` uses the classic `Put / Append / Get` dedup model because duplicate `Append` execution is immediately visible in the output.

These two are not bookkeeping chores — they are the genuinely hard parts of this lab:

- at-most-once: a client whose reply times out will **resend** its request; what was lost may be the request or the reply. The service must guarantee, via a dedup table, that each request executes only once — skip that and a single Append concatenates twice, plainly visible in the history check.
- linearizability: the official tests (random clients, partitions, restarts, plus a linearizability checker) test exactly this: operations may run concurrently, yet results must look as if operations executed one at a time in some order, without violating real-time precedence.

The on-site version extracts each of these two protocol cores into a **deterministic "input → output" problem**: no network, no goroutines, no Raft — pure simulation. Get the rules right in a zero-concurrency setting first, and in the official lab only concurrency and Raft itself remain to debug.

## The On-site Problems

### Problem 1: kv-dedup (At-Most-Once Deduplication)

The hardest part of the official kv service to get right: a client whose reply times out will resend the same request, and the service must guarantee that each `(clerkId, seqId)` request executes **at most once**. Implement the dedup table.

For each clerk, the dedup table remembers the most recent executed `(seq, reply)`. On request `(clerk, seq)`:

- if the table has this clerk and seq is not greater than the recorded seq — a retry or stale request: do **not** execute; return the recorded reply **verbatim**;
- otherwise execute and record the reply.

Each clerk numbers its requests with monotonically increasing seq, so "equal" must be a timeout retry and "smaller" must be stale — neither should execute again.

The operations and replies follow the classic `kvraft` `Put / Append / Get` interface (as distinct from the 2026 versioned `Put/Get`, though both enforce at-most-once semantics); keys and values are lowercase letters and digits with no spaces:

```text
P clerk seq key value   Put(key, value): reply = key's value before this op
A clerk seq key value   Append(key, value): concatenate value to key; reply as above
G clerk seq key         Get(key): reply = key's current value
```

A missing key has an empty old/current value; **print an empty reply as `-`**.

**Input**: the first line holds an integer $Q$ ($1 \le Q \le 500$); then $Q$ request lines. **Output**: $Q$ lines, one reply per request.

Sample input (the first public test case):

```text
7
P 1 1 k1 hello
A 1 2 k1 world
G 2 1 k1
P 1 1 k1 again
A 1 3 k1 !
G 2 2 k1
G 3 1 k2
```

Sample output:

```text
-
hello
helloworld
hello
helloworld
helloworld!
-
```

Watch the 4th request: clerk 1 resends the seq=1 Put; the server does not execute it and replays the previous reply verbatim. The problem statement carries a second public sample (clerk 7 resending an Append) — try both before submitting.

Core data structures (the assignment skeleton `kv-dedup.go` already provides the frame):

```go
type entry struct {
    seq   int
    reply string
}

kv    := map[string]string{} // key -> value
dedup := map[int]*entry{}    // clerkId -> latest executed (seq, reply)
```

### Problem 2: kv-linearize (Linearizability Checking)

The official lab verifies the kv service with a linearizability checker: given a concurrent history (every operation has a start and end time), it searches for a legal linearization. This problem splits the checker open — you get both the history and a **candidate** order, and you decide whether it is legal.

Legal = both of these hold:

1. **Sequential semantics**: simulate the candidate order. Every key starts at `0`; a write (W) updates the key; every read (R) must have declared exactly the value written by the **last write before it** in the order (`0` if none).
2. **Real-time constraint**: every operation in the order must be placeable at some instant inside its own $[start, end]$ interval, and these instants must be **monotonically non-decreasing** along the order. Greedy check:

```text
last = -inf
for each op o in the candidate order:
    at = max(last, o.start)
    if at > o.end: illegal; otherwise last = at
```

The real-time constraint encodes the definition of linearizability: an operation that finished before another one started must precede it in any linearization. Two minimal examples: "W x=5 over [1,3]" plus "R x=5 over [2,6]" with order [W, R] is legal (place the write at 1 and the read at 2, and the values agree); if the read declares 7 instead, the sequential semantics fail and it is illegal.

**Input**: the first line holds an integer $T$ (the number of cases). Each case starts with an integer $n$ ($1 \le n \le 200$), followed by $n$ lines of the form `id typ key val start end` (ids are 1..n in shuffled order; typ is R or W; for R the val is the declared return value, for W the written value; $0 \le start < end \le 10^9$), and a final line with the $n$ ids in the candidate linearization order. **Output**: one line per case, `VALID` or `INVALID`.

Sample input (the first public test case, three cases):

```text
3
3
2 W x 5 1 3
1 R x 5 2 6
3 W x 7 5 8
2 1 3
3
2 W x 5 1 3
1 R x 7 2 6
3 W x 7 5 8
1 2 3
2
1 W x 3 1 2
2 R x 3 4 5
1 2
```

Sample output:

```text
VALID
INVALID
VALID
```

How to read the three cases: case 1's order is W(x,5), R, W(x,7) — R declared 5, matching the preceding write, and the instants 1, 2, 5 all fit inside their intervals, so `VALID`. Case 2 only changes the read's declared value to 7 and puts R first — no write precedes the read, so declaring 7 violates the sequential semantics: `INVALID`. Case 3 has the write over [1,2] and the read over [4,5], not overlapping at all; order [W, R] has correct values and placeable instants: `VALID`.

Core data structures (the assignment skeleton `kv-linearize.go` already provides the frame):

```go
type op struct {
    typ        string // "R" or "W"
    key, val   string
    start, end int
}
```

## Submitting and Judging

- Entry: from the course page, open the "On-Site Judge 3 (OJ-3)" item to reach the on-site assignment; edit `kv-dedup.go` and `kv-linearize.go` online (only those two files are editable), and submit for automatic judging.
- Judging: Go, `io`-style problems — read standard input, write standard output, compared line by line. Each problem currently ships with 2 public test cases (visible in the statements).
- Self-test locally first: save a sample as `in.txt`, run `go run kv-dedup.go < in.txt`, compare against the expected output, then submit.

## Relation to the Official Local Lab

- The official lab (Lab 4, `kvraft`) = the Raft library (official Lab 3) + a replicated-state-machine layer (rsm) + a kv state machine + a retrying Clerk: RPCs and goroutines throughout, judged by `go test -race` under partitions, restarts, random clients, and a linearizability checker. The on-site version cuts the concurrency out entirely and keeps only the protocol rules.
- The two on-site problems are deterministic versions of the official exam points: kv-dedup corresponds to "Clerk retry on timeout + the server dedup table" (classic `Put/Append/Get` model; the 2026 lab achieves equivalent at-most-once semantics via versioned `Put`); kv-linearize corresponds to the decision subroutine inside the official linearizability checker.
- For the full challenge: follow the on-site page "Official Local Lab 4: Fault-Tolerant Key/Value Service (Raft)" to do the official Lab 4 (https://pdos.csail.mit.edu/6.824/labs/lab-kvraft1.html ).

## Common Pitfalls

- The dedup test is "seq not greater than the recorded seq", not strictly less: equal (timeout retry) and smaller (stale) both skip execution; write it strictly-less and duplicates execute again, so an Append concatenates twice.
- Take the old value **before** mutating: first `reply = kv[key]`, then update `kv[key]`; the other way round, Put replies with the new value.
- A resent request must return the **recorded old reply**, not the current value: whatever was recorded at first execution is replayed verbatim; otherwise the same request yields different replies.
- Print empty replies uniformly as `-`: a missing key and a never-written key both print `-`; do a final `if reply == "" { reply = "-" }`.
- In kv-linearize the two checks are independent; failing either one means `INVALID`; do not sort the intervals — the candidate order is given, follow it.
- A read may declare `0` (equal to the initial value — still legal); two operations with identical intervals can still be ordered one before the other — the instants just have to be non-decreasing after the max.
- The official perspective: executing a retransmitted request at most once is necessary for linearizability — a double-executed write lets a later read "see the past", Lecture 8 Example 6, exactly the history the official checker catches.
