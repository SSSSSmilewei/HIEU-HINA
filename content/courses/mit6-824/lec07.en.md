# Lecture 7: Fault Tolerance: Raft (2)

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

## Raft: A Library for Building Replicated State Machines

Raft is a library for building replicated state machines: services whose state is copied onto several
servers, so that the service survives the failure of individual servers. A Raft-based service is
tolerant to network partitions, and it automatically fails over to a new leader (primary) when the
old one dies. The key idea behind this tolerance is the quorum: as long as a majority of the
servers can reach each other, the service keeps making progress.

Raft is a building block for large-scale distributed systems. Some examples: the Raft library is
used in etcd, a configuration service; etcd in turn is used to build services, for example
Kubernetes. Raft is used in CockroachDB, a sharded distributed database (Translator's note: the
official notes spell the name "CockroadDB")... and in many others.

What do we want to ensure? If any server executes a given command in a log entry, then no server
executes something else for that log entry — this is the State Machine Safety property of
Figure 3 in the paper. Why do we care? If the servers disagree on the operations, then a change
of leader might change the client-visible state, which violates our goal of mimicking a single
server. Here is the example from the last lecture:

```
S0: 101 | 102
S1: 101 | 103
```

We can't allow both servers to execute their second log entries!

Last lecture covered election safety: a single leader per term. As long as the leader stays up,
clients only interact with the leader, and clients don't see follower states or logs. But the logs
of replicas may diverge — the made-up example in the last lecture showed how easily that happens.

Today: how to repair log divergence, how to persist state across crashes, and how to compact the
log with snapshots.

## The Raft Log: Repairing Divergence (Lab 2B)

The Lab 2B tests exercise log divergence directly; one of them is TestRejoin3B:

```
make RUN="-run Rejoin3B" raft1
```

What does the test do?

- It commits one entry.
- It disconnects the old leader.
- The old leader appends to its own log anyway (102 at index 2).
- A new leader commits 103 at index 2.
- The new leader is disconnected and the old leader reconnects — and the remaining follower becomes the leader! The old leader's log is overwritten with the new leader's log.

Here is a trace for a correct implementation; other traces are possible too. The lecture draws the
timing diagram for this scenario on the board — it's worth drawing it yourself as you read.

```
=== RUN   TestRejoin3B
Test (3B): rejoin of partitioned leader (reliable network)...
1  0: Start log {[{0 <nil>} {1 101}] 0}
2        1: append args Term 1 Leader 0 PrvLogIndex 0 PrvLogTerm 0 Entries [{T 1}] LeaderCommit 0
3        1: append log {[{0 <nil>} {1 101}] 0}
4              2: append args Term 1 Leader 0 PrvLogIndex 0 PrvLogTerm 0 Entries [{T 1}] LeaderCommit 0
5              2: append log {[{0 <nil>} {1 101}] 0}
test: leader 0 disconnect
6  0: Start log {[{0 <nil>} {1 101} {1 102}] 0}
7  0: Start log {[{0 <nil>} {1 101} {1 102} {1 103}] 0}
8  0: Start log {[{0 <nil>} {1 101} {1 102} {1 103} {1 104}] 0}
9              2: Start log {[{0 <nil>} {1 101} {2 103}] 0}
10       1: append args Term 2 Leader 2 PrvLogIndex 1 PrvLogTerm 1 Entries [{T 2}] LeaderCommit 1
11       1: append log {[{0 <nil>} {1 101} {2 103}] 0}
12       1: append args Term 2 Leader 2 PrvLogIndex 1 PrvLogTerm 1 Entries [{T 2}] LeaderCommit 1
13       1: append log {[{0 <nil>} {1 101} {2 103}] 0}
test: disconnect new leader and connect old leader
14  0: Start log {[{0 <nil>} {1 101} {1 102} {1 103} {1 104} {1 104}] 0}
15  0: append args Term 3 Leader 1 PrvLogIndex 0 PrvLogTerm 0 Entries [{T 1} {T 2}] LeaderCommit 2
16  0: append log {[{0 <nil>} {1 101} {2 103}] 0}
17       1: Start log {[{0 <nil>} {1 101} {2 103} {3 104}] 0}
18  0: append args Term 3 Leader 1 PrvLogIndex 2 PrvLogTerm 2 Entries [{T 3}] LeaderCommit 2
19  0: append log {[{0 <nil>} {1 101} {2 103} {3 104}] 0}
test: connect all
20       1: Start log {[{0 <nil>} {1 101} {2 103} {3 104} {3 105}] 0}
21  0: append args Term 3 Leader 1 PrvLogIndex 3 PrvLogTerm 3 Entries [{T 3}] LeaderCommit 3
22              2: append args Term 3 Leader 1 PrvLogIndex 2 PrvLogTerm 2 Entries [{T 3} {T 3}] LeaderCommit 3
23  0: append log {[{0 <nil>} {1 101} {2 103} {3 104} {3 105}] 0}
24              2: append log {[{0 <nil>} {1 101} {2 103} {3 104} {3 105}] 0}
```

To read the trace, it helps to know where the print statements are:

- In `Start()`: printed when the leader appends a new command to its own log ("Start log").
- In the AppendEntries handler: printed when a request is received ("append args"), and when the handler appends entries to its log ("append log").

Highlights of the trace, line by line:

- Lines 1–5: server 0 is the leader and appends 101 to all servers. Server 0 may deliver 101 to the application, assuming it received the replies from servers 1 and 2.
- Line 6: leader 0 is disconnected, but keeps appending to its own log. The result is an election, because the other servers no longer receive heartbeats.
- Line 9: server 2 becomes leader and appends 103 at index 2. Servers 0 and 1 now have different logs.
- Line 11: server 1 appends 103 at index 2. Servers 1 and 2 may send 103 to the application — 103 might commit. So leader 0 should definitely not deliver 102 to the application in index 2. It won't, because 102 isn't on a majority of servers yet.
- Line 14: the tester asks the old leader 0 to start another attempt for 104. It doesn't work; servers 1 and 2 will reject the append request.
- Line 15: the new leader for term 3 is server 1. Why a new term? Because the leader for term 2 is disconnected. The new leader forces server 0 to agree on its log. Server 0 forgets about some log entries — that's OK, because they didn't commit. And why didn't server 0 become leader, even though it has a longer log?
- Line 20 and up: 105 is added with all servers online.

## Leader Enforcement and the Election Restriction

Leader 1 in term 3 forces the logs to become identical: each live follower deletes the tail of
its log that differs from the leader's, and then accepts the leader's entries after that point.
Now the followers' logs are identical to the leader's log.

Could a new leader roll back *committed* entries from the end of the previous term? That is: could
a committed entry be missing from the new leader's log? That would be a disaster — the old leader
might have already said "yes" to a client. So Raft needs to ensure that the elected leader has
all committed log entries.

Why not simply elect the server with the longest log as leader? In the trace, that would be server
0 — and it would overwrite 103 at index 2, which could already have been committed by servers 1
and 2. So who should be the next leader?

The end of Section 5.4.1 of the paper explains the "election restriction": the RequestVote
handler only votes for a candidate that is "at least as up to date" as the voter:

- The candidate has a higher term in its last log entry, or
- The candidate has the same last term, and a log that is the same length or longer.

So S1 and S2 won't vote for P0 (Translator's note: the notes write "P0"; this is server 0, the
old leader from the trace), and S1 and S2 will vote for each other. So only S1 or S2 can be
leader, and it will force S0 to discard 102, 103, and 104 — OK, since those are not on a
majority, not committed, and no reply was ever sent to the clients; the clients will resend the
discarded commands.

The point: the "at least as up to date" rule ensures that the new leader's log contains all
potentially committed entries, so the new leader won't roll back any committed operation.

"A committed operation" has two meanings in 6.5840:

- The operation cannot be lost, even due to (allowable) failures. In Raft: when a majority of servers persist it in their logs. This is the "commit point" (though see Figure 8).
- The system knows the operation is committed. In Raft: the leader saw a majority in the *current* term.

Two rules, once more:

- We cannot reply "yes" to a client before the commit.
- We cannot forget an operation that may have been committed.

## The Question, Revisited: Figure 7

Back to the question left over from the last lecture: in Figure 7 of the paper, the top server
is dead — which of the remaining servers could be elected? The notes call the six live servers a
through f, and a candidate needs 4 votes to become leader.

- a: yes — votes from a, b, e, f.
- b: no — only b, f; e has the same last term, but its log is longer.
- c: yes — votes from a, b, c, e, f.
- d: yes — votes from a, b, c, d, e, f.
- e: no — only b, f.
- f: no — only f.

Why won't d prevent a from becoming leader, even though d's log has a higher term than a's log?
Because a doesn't need d's vote in order to get a majority — a doesn't even need to wait for
d's vote.

Why is the Figure 7 analysis important? The choice of leader determines which entries are
preserved versus discarded. This is critical: if the service responded positively to a client,
it is promising not to forget that operation! Raft must be conservative: if a client *could*
have seen a "yes", a leader change *must* preserve that log entry. The Election Restriction does
this via majority intersection.

Check your understanding against Figure 7: why is it OK to discard e's last entries (terms 4, 4)?
Why is it OK to (perhaps) preserve c's last entry (term 6)? For each case, ask: could a client
have seen a "yes" for those operations?

## Faster Roll-Back

The Figure 2 design backs up `nextIndex` by one entry per rejected AppendEntries — slow! The lab
tester may require faster roll-back. The paper outlines a scheme towards the end of Section 5.3,
but gives no details; here is the lecturer's guess at filling them in (better schemes are
possible):

```
      Case 1      Case 2       Case 3
  S1: 4 5 5       4 4 4        4
  S2: 4 6 6 6 or  4 6 6 6  or  4 6 6 6
```

S2 is the leader for term 6. S1 comes back to life, and S2 sends an AppendEntries for its last
term-6 entry — an RPC with prevLogTerm = 6. S1's rejection can then include:

- XTerm: the term of the conflicting entry (if any).
- XIndex: the index of the first entry with that term (if any).
- XLen: the log length.

The leader then jumps `nextIndex` straight to the right place:

- Case 1 (the leader doesn't have XTerm): nextIndex = XIndex.
- Case 2 (the leader has XTerm): nextIndex = the leader's last entry for XTerm.
- Case 3 (the follower's log is too short): nextIndex = XLen.

## Persistence (Lab 2C)

What would we like to happen after a server crashes? Raft can continue with one missing server,
but the failed server must be repaired soon, to avoid dipping below a majority. There are two
repair strategies:

- Replace the crashed server with a fresh (empty) server. This requires transferring the entire log (or a snapshot) to the new server — slow. We must support this, in case the failure is permanent.
- Or reboot the crashed server, let it re-join with its state intact, and catch up. This requires state that persists across crashes. We must support this too, for the simultaneous power failure scenario.

Let's talk about the second strategy — persistence.

If a server crashes and restarts, what must Raft remember? Figure 2 lists the "persistent
state": `log[]`, `currentTerm`, `votedFor`. A Raft server can only re-join after a restart if
these are intact; thus it must save them to non-volatile storage — non-volatile means disk, SSD,
battery-backed RAM, and so on. Save them after each point in the code that changes persistent
state, or before sending any RPC or RPC reply.

- Why `log[]`? If a server was in the leader's majority for committing an entry, it must remember the entry despite the reboot, so that the next leader's vote majority includes the entry, and so that the Election Restriction ensures the new leader also has the entry.
- Why `votedFor`? To prevent a server from voting for one candidate, then rebooting, and then voting for a different candidate in the same term — that could lead to two leaders for the same term.
- Why `currentTerm`? To avoid following a superseded leader, and to avoid voting in a superseded election.

Some Raft state is volatile: `commitIndex`, `lastApplied`, `nextIndex[]`/`matchIndex[]`. Why is
it OK not to save these?

Persistence is often the bottleneck for performance. A hard disk write takes 10 ms, an SSD write
takes 0.1 ms, so persistence limits us to 100 to 10,000 operations per second. (The other
potential bottleneck is the RPC, which takes well under 1 ms on a LAN.) There are lots of tricks
for coping with the slowness of persistence:

- Batch many new log entries into each disk write.
- Persist to battery-backed RAM instead of disk.
- Be lazy, and risk losing the last few committed updates.

How does the service (for example, the key/value server) recover its state after a crash and
reboot? The easy approach: start with empty state and re-play Raft's entire persisted log.
`lastApplied` is volatile and starts at zero, so you may need no extra code at all — this is
what Figure 2 does. But re-play will be too slow for a long-lived system. The faster approach:
use a Raft snapshot, and replay just the tail of the log.

## Log Compaction and Snapshots (Lab 2D)

Problem: the log will get to be huge — much larger than the state-machine state! It will take a
long time to re-play on reboot, or to send to a new server.

Luckily, a server doesn't need *both* the complete log *and* the service state. The executed part
of the log is already captured in the state, and clients only see the state, not the log. The
service state is usually much smaller, so let's keep just that.

What log entries *can't* a server discard?

- Entries that are committed but not yet executed.
- Entries not yet known to be committed.

Solution: the service periodically creates a persistent "snapshot" — a copy of the service state
as of the execution of a specific log entry, for example the key/value table. The service hands
the snapshot to Raft, along with the last included log index. Raft persists its own state and
the snapshot, and then discards the log before the snapshot index. Every server snapshots, not
just the leader.

What happens on crash and restart? The service reads the snapshot from disk, and Raft reads the
persisted log from disk. Raft sets `lastApplied` to the snapshot's last included index, to avoid
re-applying log entries that have already been applied.

Problem: what if a follower's log ends before the leader's log starts? That happens when the
follower was offline while the leader discarded the early part of its log. `nextIndex[i]` will
back up to the start of the leader's log, so the leader can't repair that follower with
AppendEntries RPCs. Thus the InstallSnapshot RPC.

A philosophical note: state is often equivalent to operation history. One or the other may be
better to store or to communicate; we'll see examples of this duality later in the course.

Practical notes:

- Raft's snapshot scheme is reasonable if the state is small.
- For a big database — say, replicating gigabytes of data — it's not so good: it's slow to create the snapshot and write the entire database to disk.
- Perhaps the service data should live on disk in a B-Tree — then there's no need to snapshot explicitly, since the data is already on disk.
- Dealing with lagging replicas is hard, though. The leader should save the log for a while, or remember which parts of the state have been updated.

## Read-Only Operations (End of Section 8)

Question: does the Raft leader have to commit read-only operations into the log before replying —
for example, `Get(key)`? That is, could the leader respond immediately to a Get() using the
current content of its key/value table?

Answer: no, not with the scheme in Figure 2, or in the labs. Suppose S1 thinks it is the leader
and receives a Get(k). It might have recently lost an election without realizing it, due to lost
network packets. The new leader — say S2 — might have processed Put()s for the key, so the value
in S1's key/value table is stale. Serving stale data is not linearizable; it's split-brain.

So Figure 2 requires Get()s to be committed into the log. If the leader is able to commit a
Get(), then (at that point in the log) it is still the leader. In the S1 case above — a leader
that unknowingly lost leadership — it won't be able to collect the majority of positive
AppendEntries replies required to commit the Get(), so it won't reply to the client.

But: many applications are read-heavy. Committing Get()s takes time. Is there any way to avoid
the commit for read-only operations? This is a huge consideration in practical systems.

Idea: leases. Modify the Raft protocol as follows. Define a lease period, for example 5 seconds.
After each time the leader gets an AppendEntries majority, it is entitled to respond to read-only
requests for a lease period without adding read-only requests to the log — that is, without
sending AppendEntries. A new leader cannot execute Put()s until the previous lease period has
expired, so the followers keep track of the last time they responded to an AppendEntries, and
tell the new leader (in the RequestVote reply). The result: faster read-only operations, still
linearizable.

Note: for the labs, you should commit Get()s into the log; don't implement leases.

In practice, people are often (but not always) willing to live with stale data in return for
higher performance.

The lecture notes end with a pointer to further discussion of Raft's behavior under harsher
failure models: https://decentralizedthoughts.github.io/2020-12-12-raft-liveness-full-omission/

## Paper Reading Guide

- Section 7 (Log compaction) is the paper counterpart of this lecture's snapshot discussion: Figure 13's InstallSnapshot RPC is what a leader sends when a follower's log ends before the leader's log starts. The official FAQ adds what the figure leaves out: the receiver must reject stale snapshots (RPCs can be delivered out of order — a snapshot for index 100 can arrive after one for 110), installing a snapshot must be atomic, and no information is lost when a snapshot covers a prefix of the log, because the snapshot already contains the effects of every operation in that prefix.
- Section 8 (Client interaction) is where the paper handles exactly-once for clients whose requests get retransmitted: clients tag their commands with serial numbers, and the state machine tracks the latest command per client. The FAQ explains the no-op a new leader commits at the start of its term — a leader cannot know whether entries from previous terms are committed until it commits an entry in its own term (the Figure 8 situation) — and why a leader needs exactly that before it can serve read-only Get()s straight from its key/value table.
- Section 9 (Implementation and performance) describes the reference implementation and why persistence dominates: batching log writes and snapshotting are the main levers, matching this lecture's 100-to-10,000 ops/second arithmetic. Section 9.1 reflects on Raft versus Paxos; the FAQ notes the course's Raft labs ended up more ambitious than its old Paxos labs (leader, persistence, snapshots).
- Sections 10–12 (evaluation, related work, conclusion): skim the evaluation to see the measurements behind the paper's understandability claims, and the discussion of how Raft relates to the Paxos family.
