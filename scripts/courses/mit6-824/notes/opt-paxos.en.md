# Optional: The Paxos Consensus Protocol (Supplement)

> This page follows the official MIT 6.5840 materials (© MIT), lightly edited. For internal study use only.

This page follows MIT 6.824's Lecture 5 note on Paxos — written in 2015 and still used in the spring 2020 course — with *Paxos Made Simple* by Leslie Lamport (2001) as the assigned paper. It complements the main-track Lecture 4, "Consensus: Paxos": Lecture 4 starts from the problem of fault-tolerant agreement itself, while this lecture walks the protocol again from the point of view of using Paxos in a real system — the replicated state machine, the log, the distinction between instances and rounds, and the worked scenarios behind each rule of the official pseudo-code.

## Background and Motivation: Stronger Fault-Tolerant Replication

Here the course starts a new group of lectures on stronger fault tolerance. Today's thread: a cleaner approach to replication — the replicated state machine (RSM) built with Paxos; that year's Lab 3 was built on it. Subsequent lectures cover improved Paxos-like protocols (Raft) and the use of replication in real systems (Harp, and later Spanner).

Recall the RSM: replicas are kept consistent by executing operations in the same order; that requires all replicas to agree on the (set and) order of operations. The point: if one server fails, the others — which hold the state — can keep serving.

A critique of that year's Lab 2, primary/backup with a viewserver: the pro is that only two k/v servers are needed to tolerate one failure, and it handles network partition correctly (the viewserver's partition wins); the con is that the viewserver is itself a single point of failure.

Network partition is the knottiest problem here. Over a network, one cannot distinguish "the primary has crashed, so the backup should take over" from "the primary is up and serving, but the net is partitioned, so the backup must not take over". The viewserver solves this, but it is not fault-tolerant — if it dies, the whole scheme dies with it.

Why Paxos specifically? There are better protocols (Viewstamped Replication, Raft, ZAB), but Paxos is simple (as these things go), many other protocols are easy to view as variants of Paxos, and Paxos and its variants are used a lot in real systems.

## Two Hard Problems

There are two hard topics here. First: how does Paxos work? Second: how do you use Paxos sensibly in a real system? #1 takes thought but is pretty well scoped; #2 has been MUCH harder for people to figure out. This lecture talks about #2 first, for context.

## Replication with Paxos: The Big Picture

The big picture of Paxos-based replication: clients, replicas, a log in each replica, a k/v layer, and a Paxos layer. No viewserver. Three replicas; clients can send RPCs to any replica (not just a primary). Each server appends every client operation (Put, Get, Append) to a replicated log of operations; the entries are numbered — they are called instances — with sequence number seq. Paxos reaches agreement on the content of each log entry. Note: each instance (log entry) is an entirely separate Paxos agreement, with entirely separate proposal numbers.

What does Paxos provide? Take the per-server interface that that year's lab specified as the example:

```
Start(seq, v) -- to propose v as value for instance seq
fate, v := Status(seq) -- to find out the agreed value for instance seq
```

- Correctness: if agreement is reached, all agreeing servers agree on the same value; corollary: once any agreement is reached, it never changes its mind — critical, since after agreement a server may update its state or reply to a client. (With too many lost messages or crashed servers, agreement may fail.)
- Fault tolerance: it can tolerate the non-reachability of a minority of servers.
- Liveness: agreement will be reached when a majority can communicate for long enough.

## Two Examples: A Write and a Read

Example: a client sends Put(a,b) to S1. S1 picks log entry 3, and uses Paxos to get all servers to agree that entry 3 holds Put(a,b). Example: a client sends Get(a) to S2. S2 picks entry 4, and uses Paxos to get all servers to agree that entry 4 holds Get(a); S2 scans the log up to entry 4 to find the latest Put(a, ...), and replies with that value (S2 can cache the database content up through its last log scan).

Why a log? Why not require all replicas to agree on each operation in lock-step? If the state is small it doesn't matter — you could agree on the entire state; with very large state the log is a big win — a log describes changes. The log also helps replicas catch up: the slow ones, the ones that missed messages, and the ones that crashed and restarted.

## Why Agreement Is Hard

Hard problem one: there may be multiple proposals for the operation in a particular log slot. Sx initially hears of one, Sy of another — clearly Sx or Sy must change its mind. Thus multiple rounds, tentative at first. How do we know when agreement is permanent — no longer tentative?

Hard problem two: if S1 and S2 are happy with a value, and S3 and S4 don't respond, are we done? Agreement has to be able to complete even with failed servers; we can't distinguish a failed server from a network partition — maybe S3 and S4 are partitioned off and have "agreed" on a different value!

## The Two Main Ideas of Paxos

- Idea one: many rounds may be required, but they will converge on one value.
- Idea two: a majority is required for agreement — this prevents split brain. A key point: any two majorities overlap; so any later majority shares at least one server with any earlier majority, and can always find out what the earlier majority decided.

Each server consists of three logical entities: a proposer, an acceptor, and a learner. There may be more than one proposer — e.g. when multiple clients submit requests at the same time to different servers. Each proposer wants to get agreement on its own value: it contacts acceptors and tries to assemble a majority; if it can't, it starts a new round.

The basic message exchange looks like this:

```
proposer        acceptors
    prepare(n) ->
  <- prepare_ok(n, n_a, v_a)
    accept(n, v') ->
  <- accept_ok(n)
    decided(v') ->
```

Why the n? To distinguish among multiple rounds — a proposer may crash, proposals may be simultaneous; we want later rounds to supersede earlier ones, and numbers let us compare early vs. late. The n values must be unique and roughly follow time: `n = <time, server ID>` (the ID can be the server's IP address). Note that a "round" is the same as a "proposal" but completely different from an "instance": round/proposal numbers matter WITHIN a particular instance.

## Two Definitions and the Crucial Property

- Definition (S accepts n/v): S responded accept_ok to accept(n, v).
- Definition (n/v is chosen): a majority of servers accepted n/v.

The crucial property: if a value was chosen, any subsequent choice must be the same value — the protocol must not change its mind. Maybe a different proposer &c, but the same value! This is what lets us freely start new rounds after crashes, and what lets a server safely execute a chosen command or reply to a client. It is tricky because "chosen" is a system-wide property: e.g. a majority accepts, and then the proposer crashes — no server can tell locally that agreement was reached.

Hence the design: the proposer doesn't send a value with prepare; the acceptors send back any value they have already accepted; if there is one, the proposer proposes that value — to avoid changing an existing choice; if none, the proposer may propose any value (e.g. a client request). The proposer must get prepare_ok from a majority — to guarantee intersection with any previous majority, and thus to guarantee it hears of any previously chosen value.

## The Official Pseudo-Code

Now the protocol itself — the official handout carries the same pseudo-code (paxos-code):

```
--- Paxos Proposer ---

proposer(v):
  choose n, unique and higher than any n seen so far
  send prepare(n) to all servers including self
  if prepare_ok(n, n_a, v_a) from majority:
    v' = v_a with highest n_a; choose own v otherwise
    send accept(n, v') to all
    if accept_ok(n) from majority:
      send decided(v') to all

--- Paxos Acceptor ---

state on each node (persistent):
  n_p (highest prepare seen)
  n_a, v_a (highest accept seen)

prepare(n) handler:
  if n > n_p
    n_p = n
    reply prepare_ok(n, n_a, v_a)
  else
    reply prepare_reject

accept(n, v) handler:
  if n >= n_p
    n_p = n
    n_a = n
    v_a = v
    reply accept_ok(n)
  else
    reply accept_reject
```

## Example 1: Normal Operation and Partition

Example 1 (normal operation): three servers S1, S2, S3 — but S3 is dead or slow. S1 starts a proposal, n=1, v=A:

```
S1: p1    a1A    dA
S2: p1    a1A    dA
S3: dead...
```

Notation: "p1" means Sx receives prepare(n=1); "a1A" means Sx receives accept(n=1, v=A); "dA" means Sx receives decided(v=A). These diagrams are not specific about who the proposer is — it doesn't really matter; proposers are logically separate from acceptors, and we only care about what acceptors saw and replied. The proposer only ever needs to wait for a majority — so it can continue even though S3 is down; and it must not wait forever for any one acceptor's response. What if S3 is alive, but partitioned off, and wants to propose value B? S3's prepare would not assemble a majority.

## The Homework Question: A Chosen Value Never Changes

This is the lecture's official question: proposer 1 wants to propose v=X, and crashes after sending two accepts; proposer 2 wants v=Y. How does Paxos ensure the sequence below can't happen? What actually happens, and which value is ultimately chosen?

```
S1: p1 a1X
S2: p1     p2 a2?
S3: p1 a1X p2 a2?
```

S3's prepare_ok to proposer 2 really included "X" — thus a2X, and no problem. The point: if the system has already reached agreement, a majority will know the value; any new majority of prepares will intersect that majority; so the subsequent proposer learns of the already-agreed-on value, and sends it in its accept messages.

## Example 2: Concurrent Proposers and the Commit Point

Example 2 (concurrent proposers): S1 starts proposing n=10, and has sent out just one accept with v=X; meanwhile S3 starts proposing n=11 — S1 does not receive S3's proposal, and S3 only has to wait for a majority of prepare responses:

```
S1: p10 a10X
S2: p10        p11
S3: p10        p11  a11Y
```

At this point S1 is still sending out its accept messages... Has a value been chosen? Could it still go either way, X or Y? What will happen? What will S2 do if it gets an a10X accept message from S1? What will S1 do if it gets an a11Y accept message from S3? What if S3 crashes at this point (and doesn't restart)? Now look at this scenario:

```
S1: p10  a10X               p12
S2: p10          p11  a11Y
S3: p10          p11        p12   a12X
```

Has the system agreed to a value at this point? After all, a majority have accepted value "X" — S1 accepted X under n=10, and S3 accepted X under n=12. But no single proposal has been accepted by a majority, so in fact nothing is chosen. So where is the "commit point" — exactly when has agreement been reached? At what point can a server safely act on the agreement, and at what point might some other server already have acted? "A majority has the same v_a" is not enough — the scenario above is the counterexample. "A majority has the same v_a/n_a" — yes. Why is that sufficient? Acceptors will reject accepts with a lower n; and any higher n's prepares must have seen our majority's v_a/n_a (overlap).

## Why Must the Proposer Pick the v_a with the Highest n_a?

Look at this scenario:

```
S1: p10  a10A               p12
S2: p10          p11  a11B
S3: p10          p11  a11B  p12   a12?
```

n=11 has already agreed on vB; n=12 sees both vA and vB, but it must choose vB. Why? Two cases: (1) a value had been chosen before n=11 — then n=11's prepares would have seen that value and re-used it, so it's safe for n=12 to re-use n=11's value; (2) no value had been chosen before n=11 — then n=11 might have obtained a majority, so it's required for n=12 to re-use n=11's value.

## Why Those Two Checks on n?

Why does the prepare handler check n > n_p? It doesn't have to — a proposer that fails this check in the prepare handler will fail the same check in the accept handler. Why does the accept handler check n >= n_p? To ensure a later proposer sees any possibly-chosen value: once an acceptor has responded to a new proposer's prepare, it will no longer accept an older proposal's value. Without this check, you could get this bad scenario:

```
S1: p1 p2 a1A
S2: p1 p2 a1A a2B
S3: p1 p2     a2B
```

Oops — for a while A was chosen, then the system changed its mind to B!

Why does the accept handler also update n_p = n? This is required to prevent earlier n's from being accepted: a server can receive accept(n, v) even though it never saw prepare(n). Without this update, you could get this bad scenario:

```
S1: p1    a2B a1A p3 a3A
S2: p1 p2         p3 a3A
S3:    p2 a2B
```

Oops — for a while B was chosen, then the system changed its mind to A!

## Smaller Proposal Numbers, Crashes and Reboots

What if proposer S2 chooses an n smaller than S1's n — e.g. S2 didn't see any of S1's messages? S2 won't make progress, but there's no correctness problem.

What if an acceptor crashes and reboots after sending accept_ok? We know X was chosen — but will proposal #2 preserve X?

```
S1: p1  a1X
S2: p1  a1X reboot  p2  a2?
S3: p1              p2  a2?
```

The story: S2 is the only intersection between p1's majority and p2's majority, and thus the only evidence that Paxos already chose X. So S2 *must* return X in prepare_ok(n=2) — which means S2 must be able to recover its pre-crash n_a/v_a (and n_p). Thus: if S2 wants to re-join this Paxos instance after a crash, it must remember its n_p/v_a/n_a on disk.

What if an acceptor reboots after sending prepare_ok — does it have to remember n_p on disk? If n_p is not remembered, this could happen:

```
S1: p10            a10X
S2: p10 p11 reboot a10X a11Y
S3:     p11             a11Y
```

The n=11 proposer did not see value X in its prepare_ok, so it proposed its own value Y — but just before that, X had been chosen, because S2 did not remember to ignore a10X! Persisting n_p prevents this.

## Can Paxos Get Stuck? Livelock and Random Backoff

Can Paxos get stuck? Yes — if there is not a majority that can communicate, it sits still. But what if a majority is available? If proposers immediately retry with a higher n after an accept_reject, they can all keep each other from getting accepts accepted — so don't retry immediately! Pause a random amount of time, then re-try.

## How This Page Relates to Lecture 4

This page and the main-track Lecture 4, "Consensus: Paxos", complement each other. Lecture 4 starts from the problem: what if the GFS coordinator fails, split brain, quorums; this page follows the spring 2020 Lecture 5, starting from "how to use it": the replicated state machine, the log, that year's lab Start/Status interface, and a rule-by-rule dissection of the pseudo-code. The protocol core is identical in both — the official pseudo-code, majority intersection, "once chosen, never changed". A good order is Lecture 4 first, then this page, working through the commit point, the two n checks, crash-and-reboot, and livelock by hand; the following Lectures 6 and 7 cover Raft, a more understandable Paxos variant.

## Key Points from the Paper and the FAQ

- The paper: Leslie Lamport, "Paxos Made Simple" (2001) — a short piece deriving the two-phase prepare/accept protocol; the official handout paxos-code carries the same pseudo-code copied on this page.
- From the official FAQ, "How does Paxos prevent split-brain?": the two places where Paxos waits for a majority (prepare replies and accept replies) mean two proposers' majorities overlap in at least one server; the reply from that server either tells the losing proposer it has lost, or tells the later proposer the already-agreed value. Under partition, at most one partition can contain a majority; the other side agrees on nothing.
- From the FAQ, unique proposal numbers: put a per-proposer ID in the low bits (e.g. the IP address) and the time in the high bits; or the time in the high bits and a large random number in the low bits; and each proposer should remember the highest number it has used so far, so new numbers are higher.
- From the FAQ, "How fast is Paxos?": each agreement costs at least two message exchanges and two disk writes (one for prepare, one for accept); unoptimized Paxos is relatively slow, so real systems lean on a single active proposer and batching — *Paxos Made Live* is the classic engineering account.
- From the FAQ, "the distinguished proposer": trying to have at most one active proposer at a time is not a correctness requirement but advice for speed; having each proposer wait a random amount of time before sending prepares likely breaks the symmetry and lets one proposer finish first.
