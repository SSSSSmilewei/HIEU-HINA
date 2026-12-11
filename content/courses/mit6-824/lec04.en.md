# Lecture 4: Paxos

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

This lecture has no public recording; please rely on the notes and the paper.

The paper for this lecture is *Paxos Made Simple*, by Leslie Lamport (2001). The topic is fault-tolerant agreement — how a set of computers can agree on a value despite failures.

## Remember the GFS Coordinator

Remember the GFS coordinator: what if it fails? The GFS paper did not have much to say about what happens then. Many services are built on top of GFS, so recovery ought to be automatic and reliable. What should we do?

## The Overall Goals

Good overall goals are:

- High availability via replication: keep working even if one server has crashed or can't be contacted — "no single point of failure".
- Strongly consistent: the whole system should look as if it were a single server.

## Why a Fault-Tolerant Coordinator Is Hard

Suppose we want to use primary/backup replication — we want clients to switch to the backup if the primary fails. Here is a broken scheme. Clients ordinarily send all operations to S1; S1 replies, and also forwards each operation to S2, for replication. S1 is the primary, S2 is the backup. If a client gets no response from S1, it re-sends the operation to S2, so the system can tolerate the failure of S1.

The problem: suppose a network failure in which C1 and S1 can communicate, C2 and S2 can communicate, but the C1/S1 side cannot talk to the C2/S2 side:

```
C1 --- S1          S2 --- C2
```

On both sides, it seems like the other side has failed, so both S1 and S2 will independently act as primary. This is a "network partition", and the result is "split brain".

Computers can't distinguish "server crashed" from "network broken" — all they can observe is "no response to my request". This comes up again and again in fault-tolerant designs!

## Fail-Over Seemed Impossible

For a while, automated fault-tolerant fail-over seemed impossible, due to the possibility of partition. A special external agent (a human) was used to switch primaries. But a human is a single point of failure, and not very scalable for big systems.

## Around 1989: Solutions Appear

Around 1989, a few solutions appeared — surprise! Paxos is the simplest and easiest to understand of them. It has inspired many widely used schemes, and we'll see Paxos in multiple papers later in the course. It incorporates ideas worth knowing.

## Paxos Provides Fault-Tolerant Agreement

Paxos provides fault-tolerant "agreement" (also called "consensus"): it allows a set of computers to agree on a single value — for example, who the current primary is. If some Paxos participants agree on X, then no participant will think that some other value was agreed, despite computer or network failures. There is no split brain, even under partition.

Paxos performs just one agreement. Real systems need a sequence of Paxos agreements — e.g. a new agreement to recover after each coordinator failure.

## A Key Idea: Quorums

A key idea is the quorum: an odd number of servers, e.g. 3; responses from a majority are required to do anything — 2 out of 3; if a server cannot contact a majority, it cannot make progress. (The quorum idea is much older than Paxos.)

A useful property of majorities is that any two intersect. If some information is known by a majority, then any later majority will contain at least one server that knows it. So each step in a quorum system typically looks like this: send a message to all participants; gather a majority of responses (but don't wait for more); look at the responses to find the latest state; send the updated state to all participants. This is nice: it tolerates a minority of failed or slow servers, and the overlap ensures that state changes aren't lost.

Another property of majorities: at most one network partition can contain a majority of the servers. Servers in the minority partitions won't get a quorum, so they won't proceed. At most one partition will perform operations, which helps avoid split brain.

Note: the majority is out of all servers, not just out of the live ones. We say $2f+1$ servers can tolerate $f$ failed servers, since the remaining $f+1$ form a majority of $2f+1$: 3 servers can tolerate 1 failed server, 5 servers can tolerate 2 failed. So you can get more availability, at some expense!

## What Properties Does Paxos Guarantee?

- Correctness: if agreement is reached, all agreeing servers agree on the same value; once any agreement is reached, the protocol never changes its mind.
- Fault tolerance: Paxos can proceed if $f+1$ of $2f+1$ (a majority) can communicate — i.e. it tolerates up to $f$ failed servers. With no majority it cannot proceed, but it will resume correctly once $f+1$ are again available — e.g. it can survive a site-wide power failure.
- Liveness: agreement will be reached when a majority can communicate for long enough. (This is a weak property.)

## The Paxos Algorithm

Let's look at the Paxos algorithm, in pseudo-code form (this matches the paper). To cope with failures during the agreement protocol, Paxos may go through multiple numbered rounds, each driven by a proposer. Any server can propose if it thinks agreement hasn't yet been reached. There are two message exchanges per round: prepare / prepare_ok, and accept / accept_ok.

Two definitions:

- S accepts n/v: S responded `accept_ok` to `accept(n, v)`.
- n/v is chosen: a majority of acceptors accepted n/v.

The crucial property: if v is chosen, then any subsequent choice will also be v — the protocol will not change its mind. Maybe a different proposer &c, but the same value! This is tricky because "chosen" is a system-wide property: e.g., what if a majority accepts, and then the proposer crashes? No server can tell locally that a value was chosen.

Here is the pseudo-code:

```
--- Paxos Proposer ---

proposer(v):
  while not decided:
    choose n, unique and higher than any n seen so far
    send prepare(n) to all servers including self
    if prepare_ok(n, n_a, v_a) from majority:
      v' = v_a with highest n_a; choose own v otherwise
      send accept(n, v') to all
      if accept_ok(n) from majority:
        send decided(v') to all

--- Paxos Acceptor ---

state on each node (persistent):
  n_p     --- highest prepare seen
  n_a, v_a --- highest accept seen

prepare(n) handler:
  if n > n_p
    n_p = n
    reply prepare_ok(n, n_a, v_a)
  else
    reply reject

accept(n, v) handler:
  if n >= n_p
    n_p = n
    n_a = n
    v_a = v
    reply accept_ok(n)
  else
    reply reject
```

## Example 1: Normal Operation

Three servers, S1, S2, S3 — but S3 is dead or slow. S1 starts a proposal with n=5, v=A:

```
S1: p5    a5A    dA
S2: p5    a5A    dA
S3: dead...
```

"p5" means Sx receives `prepare(n=5)`; "a5A" means Sx receives `accept(n=5, v=A)`; "dA" means Sx receives `decided(v=A)`. These diagrams are not specific about who the proposer is — we only care about what acceptors saw and replied.

The proposer only needs to wait for a majority, so it can continue even though S3 was down. What would happen if S3 was alive, but network partitioned, and S3 wanted to propose value B? S3's prepare would not assemble a majority.

## The Homework Question

The official paper question for this lecture: S1 wants to propose v=X, and crashes after sending two accepts; S2 wants to propose v=Y. How does Paxos ensure the sequence below can't end with Y being chosen? What actually happens, and which value is ultimately chosen?

```
S1: p1 a1X
S2: p1     p2 a2?
S3: p1 a1X p2 a2?
```

S3's `prepare_ok` to `prepare(2)` would have included "X" — thus a2X. Good: X had been chosen in the first round, and it is chosen again in the second.

The point: if the system has already reached agreement, a majority will know the value. Any new majority of prepares will intersect that majority. So a subsequent proposer will learn of the already-agreed-on value, and send it in its accept messages.

## Example 2: Concurrent Proposers

S1 starts proposing n=10, and has sent its first accept with v=X; meanwhile S3 starts proposing n=11 — but S1 does not receive S3's prepare, and S3 only has to wait for a majority of prepare responses:

```
S1: p10 a10X
S2: p10        p11
S3: p10        p11  a11Y
```

At this point S1 is still sending out its accept messages... Has a value been chosen? What will happen? What will S2 do if it gets an a10X accept message from S1? What will S1 do if it gets an a11Y accept message from S3? What if S3 were to crash after just one a11Y (and not restart)?

An important design pattern emerges here: if there's evidence that agreement *might* have been reached already, you must act as if it had been. The proposer may not *know*, since its majority may overlap by just one server with the previous majority. Nevertheless, it must be conservative.

## The Commit Point

How about this scenario:

```
S1: p10  a10X               p12
S2: p10          p11  a11Y
S3: p10          p11        p12   a12X
```

Has the system agreed to a value at this point? After all, a majority have accepted value "X" — S1 accepted X under n=10, and S3 accepted X under n=12. But no single proposal has been accepted by a majority of the acceptors, so in fact nothing is chosen.

So what's the "commit point"? I.e., exactly when has agreement been reached? At what point can a server safely act on the agreement? At what point might *some other* server have already acted? "After a majority has the same `v_a`" is not enough — why not? The scenario above is the counterexample. "After a majority has the same `v_a`/`n_a`" — yes.

## Why Must the Proposer Pick the `v_a` with the Highest `n_a`?

Look at this scenario:

```
S1: p10  a10A               p12
S2: p10          p11  a11B
S3: p10          p11  a11B  p12   a12?
```

n=11 has already agreed on vB; n=12 sees both vA and vB, but it must choose vB. Why does this make sense? Two cases:

1. A value had been chosen before n=11. Then n=11's prepares would have seen that value and re-used it, so it's safe for n=12 to re-use n=11's value.
2. No value had been chosen before n=11. Then n=11 might have obtained a majority — so it's required for n=12 to re-use n=11's value.

## Why Does the Accept Handler Check `n >= n_p`?

Without the `n >= n_p` check, you could get this bad scenario:

```
S1: p1 p2 a1A
S2: p1 p2 a1A a2B
S3: p1 p2     a2B
```

Oops — for a while A was chosen, then the system changed its mind to B!

## Why Does the Accept Handler Update `n_p = n`?

This update is required to prevent earlier n's from being accepted: a server can receive `accept(n, v)` even though it never saw `prepare(n)`. Without `n_p = n`, you can get this bad scenario:

```
S1: p1    a2B a1A p3 a3A
S2: p1 p2         p3 a3A
S3:    p2 a2B
```

Oops — for a while B was chosen, then the system changed its mind to A!

## What If a Proposer Uses a Smaller n?

What if proposer S2 chooses an n smaller than S1's n — e.g. S2 didn't see any of S1's messages? S2 won't make progress, but there's no correctness problem.

## What If an Acceptor Crashes and Reboots After `accept_ok`?

We know X was chosen — but will proposal #2 preserve X?

```
S1: p1  a1X
S2: p1  a1X reboot  p2  a2?
S3: p1              p2  a2?
```

The story: S2 is the only intersection between p1's majority and p2's majority, and thus the only evidence that Paxos already chose X. So S2 *must* return X in `prepare_ok(n=2)` — which means S2 must be able to recover its pre-crash `v_a`/`n_a` (and `n_p`).

Thus: if S2 wants to re-join this Paxos instance after a crash, it must remember its `n_p`/`v_a`/`n_a` on disk. If that state is lost, S2 must not re-join!

## What If an Acceptor Reboots After `prepare_ok`?

Does it have to remember `n_p` on disk? If `n_p` is not remembered, this could happen:

```
S1: p10            a10X
S2: p10 p11 reboot a10X a11Y
S3:     p11             a11Y
```

The n=11 round did not receive a `prepare_ok` containing X, so 11 proposed its own value Y — but just before that, X had been chosen, because S2 did not remember to ignore a10X! So: persisting `n_p` prevents this.

## Can Paxos Get Stuck?

Yes — if there is not a majority that can communicate. Once the network/computers are repaired, Paxos will continue.

## Performance?

Paxos is viewed as slow, due to multiple communication rounds — but there are lots of schemes for optimizing and batching. It is viewed as expensive: you need 3 replicas (not 2) — but that's hard to avoid in serious fault-tolerant systems.

## Many Systems Use Paxos

Many systems use Paxos internally, in a couple of styles:

- To agree on a new coordinator when the old one doesn't respond.
- To agree on when the backup should take over from the primary.
- To agree on the sequence of operations in an RSM (replicated state machine).

## How to Build a Database RSM with Paxos

In a Paxos-replicated database, clients can send operations to any replica. Each replica is, from top to bottom, a Paxos layer, then a log, then the database layer. The servers use Paxos to agree on each next operation to append to the log, and each server then applies the agreed-and-logged operations to its state (e.g. a key/value database) in log order.

Example: a client sends "x=1" to S1. S1 picks log entry 3, and uses Paxos to get all servers to agree that entry 3 holds x=1. After agreement ("commit"), all the databases execute x=1.

Example: a client sends "x?" to S2. S2 picks log entry 4, and uses Paxos to get all servers to agree that entry 4 holds "x?". After agreement, S2's database executes "x?" and replies to the client.

Why a log?

- It helps cope with concurrency: later operations have to be held until earlier ones have committed.
- It helps replicas catch up — briefly offline, not in the majority, &c.
- Usually only the tail of the log is kept, along with the "state".

## What's Next

Next: a guest lecture by a Go wizard, then Raft. Lab 1 is due tomorrow.

## Paper Reading Guide

- Read Sections 2.1–2.2 for the derivation: the three safety requirements (only a proposed value may be chosen; only a single value is chosen; a value is never learned unless it was actually chosen), and how the chain P1 → P2 → P2a → P2b → P2c forces the two-phase prepare/accept protocol. The pseudo-code on this page is exactly that algorithm, plus the optimization of ignoring stale prepare requests (end of Section 2.2).
- Focus on persistence: Sections 2.2 and 2.5 require acceptors to record `n_p`, `n_a`, and `v_a` in stable storage, writing to disk before sending a response — the crash scenarios above show exactly what breaks otherwise. Section 2.5 also explains unique proposal numbers (disjoint ranges per proposer; the FAQ suggests an IP address in the low bits).
- Use Section 2.4 to understand liveness: two dueling proposers can livelock forever; progress requires a single distinguished proposer (a leader), and the FLP result implies that electing one must use randomness or real time — but safety holds no matter how the election goes. The FAQ's performance answer is the other side of this: each agreement costs at least two message exchanges plus two disk writes, so real systems lean on a leader and batching — *Paxos Made Live* is the classic account.
- Finish with Section 3's state-machine view: one consensus instance per log entry, the leader as the distinguished proposer, "no-op" commands to fill gaps in the command sequence, and a normal-case cost of one phase-2 round per command — the sense in which the paper calls Paxos essentially optimal.
