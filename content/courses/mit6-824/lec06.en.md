# Lecture 6: Fault Tolerance: Raft (1)

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

## This Lecture

Today's topic is the replicated state machine, and Raft leader election (Lab 3A in the lab sequence). The next lecture continues with Raft persistence, client behavior, and snapshots (Labs 3B, 3C, and 3D).

The assigned reading for this lecture is the Raft paper — "In Search of an Understandable Consensus
Algorithm" (Ongaro & Ousterhout, 2014) — through the end of Section 5. The paper positions itself as a
more understandable alternative to Paxos, but another way to read it is as a guide to a bigger problem:
not just agreeing on one value, but agreeing on an indefinite sequence of client commands, and
recovering efficiently when servers crash and restart or miss messages. The paper is the primary text
for this material: this page follows the same story, and points you at the parts of the paper to read
carefully.

## High Availability Through Replication

The goal of this part of the course is high availability: even if a machine fails, the service should
still be delivered. That is, there should be no down time even if a machine fails — the failure should
be invisible to the clients using the service. The approach is replication: keep several copies of the
service's state on several servers, so that the failure of any single server leaves the others able
to keep serving.

What kinds of failures can replication deal with? Replication is good for "fail-stop" failure of a
single replica — the machine simply stops, without corrupting anything or misbehaving first. Classic
examples:

- a fan stops working, or a CPU overheats and shuts itself down — the machine halts, but it halts
  cleanly;
- someone trips over the replica's power cord or network cable — the replica disappears from the
  network, but it stops taking part instead of acting wrongly;
- software notices it is out of disk space and stops.

In each case the failure is total, it affects only one replica, and the failed machine does not send
anyone wrong answers on its way down. Those are the properties replication knows how to survive.

Replication may not help with bugs or operator error. Those failures are often not fail-stop, and they
may be correlated — that is, some input causes all of the replicas to crash at once, so every replica
fails together no matter how many copies you keep. What about an earthquake or a city-wide power
failure? Replication helps only if the replicas are physically separated; replicas in the same rack or
the same city share fate.

How many replicas? Often you want few, because many is costly — every extra replica costs hardware,
and usually some performance as well. But you want enough replicas to survive failures during repair:
if the system can lose a replica and keep running while a human replaces it, replication has bought
real availability. Many systems run with 3–5 replicas, as we will see. This paper runs with only 2
replicas, resilient to 1 failure at a time. (Translator's note: the sentence is as written in the
original notes. In the current course order, the assigned reading here is the Raft paper, which
typically runs 3–5 servers; the sentence reads as a leftover from earlier course years, when the
lecture before Raft covered primary-backup replication — a paper such as VMware FT does run a primary
plus a single backup, 2 replicas, tolerant of one failure.)

## Replicated State Machines

A popular approach to replication is the replicated state machine. Clients send operations to a
primary; the primary sequences the operations and sends them to the backups; all replicas execute all
operations. If the replicas have the same start state, see the same operations, in the same order, and
execution is deterministic, then they end in the same end state — every replica walks through the same
sequence of states in lock-step, and a fault in one replica does not disturb the others. The price of
this arrangement is the sequencing: all the hard questions end up concentrated in how the primary is
chosen, and in what happens when it dies.

GFS uses this pattern for its chunks: the primary replica of a chunk sequences the mutations and
forwards them to the secondaries — primary-backup in GFS.

What if the primary fails? In GFS, the coordinator (the master) picks a new primary. But that just
moves the question one level up: what if the coordinator fails? We have replaced "the primary is a
single point of failure" with "the thing that manages the primary is a single point of failure."

## Split Brain: Why This Is Hard

Can we have the replicas themselves elect a new primary, with no outside coordinator? Consider just
two servers, S1 and S2:

- If both are up, S1 is in charge, and forwards decisions to S2.
- If S2 sees that S1 is down, S2 takes over as the coordinator.

What could go wrong? A network partition! If the network between S1 and S2 breaks while both are
healthy, each server sees exactly the same evidence as if the other had crashed. S2 takes over as the
coordinator — but S1 is still alive and still believes it is in charge. Now there are two
coordinators making independent, possibly conflicting decisions. This situation is called split brain,
and for a storage system it is catastrophic: the two halves can each accept writes that contradict each
other, and no later reconciliation can make both sets of writes real.

The underlying problem: computers cannot distinguish "server crashed" from "network broken". The
symptom is the same in both cases: no response to a query sent over the network. This difficulty
seemed insurmountable for a long time. It seemed to require an outside agent — a human — to decide
when to switch servers, since only a person could look at both machines and tell a crash apart from a
network failure. We'd prefer an automated scheme!

Two partition-tolerant replication schemes were invented around 1990: Paxos and View-Stamped
Replication. These are called "consensus" or "agreement" protocols. In the last 15 years this
technology has seen a lot of real-world use — it is the foundation of many production configuration
services and databases. The Raft paper is a good introduction to modern techniques: it solves the same
problem, with more explanation than its predecessors.

## State-Machine Replication with Raft

The running example is the lab's replicated key/value service (Labs 2+4 in the 2026 labs). Picture the
deployment: clients on one side; three replicas on the other. Each replica is a server with two
layers: on top, the application — a key/value layer holding the key/value state — and underneath it,
the Raft layer holding the Raft log. Raft is a library included in each replica. Clients submit
commands to the leader's application layer; the Raft layers of the replicas talk to each other and
keep the logs consistent.

The time diagram of one client command goes like this:

1. The client sends a Put/Get "command" to the k/v layer in the leader.
2. The k/v layer calls the Raft layer's `Start()` to invoke Raft.
3. The leader's Raft layer adds the command to its log — the entry is only tentative for now.
4. The leader sends AppendEntries RPCs to the followers, carrying the new entry.
5. The followers add the command to their logs.
6. The leader waits for replies from a bare majority of servers (including itself) — a bare majority
   is enough; the leader does not need to hear from every replica before making progress.
7. The entry is "committed" once a majority have put it in their logs. Committed means the entry
   won't be forgotten even if failures occur — a majority means the entry will be seen by the next
   leader's vote requests, since any two majorities share at least one server.
8. The leader "piggybacks" the commit information in its next AppendEntries, so the followers learn
   which entries are safe to execute.
9. Leader and followers hand the command to their k/v layers once the entry is committed — via an
   `ApplyMsg` delivered on the `applyCh` in the lab.
10. The leader's k/v layer executes the command and sends the response to the client.

Notice what the majority buys in step 7. An entry that a majority of servers have stored cannot be
lost by the election of a new leader: to win, the new leader must collect votes from a majority, and
that majority must overlap the majority that stored the entry — at least one voter knows the entry, so
the entry survives into the new leader's term. That is why "committed" and "replicated on a majority"
are the same notion in Raft. And notice the discipline in steps 8 and 9: a follower applies an entry
to its state machine only once the leader says the entry is committed, through the `leaderCommit` field
of AppendEntries — never before.

Why the logs? The service already keeps the state machine state — the key/value database — so the log
is an alternate representation of the same information: replaying the log from the start state
reconstructs the database. Why have both?

- The log orders the commands: it is what lets replicas agree on a single execution order.
- The log helps the leader ensure the followers have identical logs.
- The log stores tentative commands until they are committed.
- The log stores commands in case the leader must re-send them to followers (e.g., after dropped
  messages).
- The log stores commands persistently, so they can be replayed after a server reboots.

## Are the Servers' Logs Exact Replicas of Each Other?

No. Some replicas may lag behind the others. And we will see below that replicas can temporarily hold
different, conflicting entries. The good news is that the logs will eventually converge to be
identical, and the commit mechanism ensures that servers only execute stable entries — entries that no
future leader can overwrite.

Why is this hard to build? The implementation challenges:

- Failures: network partitions, lost messages, server crashes.
- Concurrency: within a single server, and between servers.

The result is many possible executions and many corner cases. There are many details to work through
— this is what the paper's Figure 2 is for: it is the complete, condensed specification of the
algorithm, and the labs are essentially an exercise in implementing Figure 2 correctly. Today's topic
is electing a new leader, which must handle these challenges.

## Figure 2: The Complete Algorithm

Figure 2 of the paper is the one-page summary of the whole algorithm — state, both RPCs, and the rules
for servers — and the paper describes the server behavior in it "as a set of rules that trigger
independently and repeatedly." Every server keeps the following state (the first three variables are
persistent, saved to stable storage before responding to RPCs):

| Variable | Meaning |
|---|---|
| `currentTerm` | latest term the server has seen (initialized to 0, increases monotonically) |
| `votedFor` | candidate that received this server's vote in the current term (or null) |
| `log[]` | log entries; each entry holds a command and the term when the leader received it |
| `commitIndex` | index of the highest log entry known to be committed |
| `lastApplied` | index of the highest log entry applied to the state machine |
| `nextIndex[]` | (leader) index of the next log entry to send to each follower |
| `matchIndex[]` | (leader) index of the highest entry known to be replicated on each follower |

The RequestVote RPC is invoked by candidates to gather votes. It carries the candidate's
`term`, `candidateId`, and the index and term of the candidate's last log entry. The receiver replies
false if the candidate's term is smaller than its own `currentTerm`; otherwise it grants the vote only
if it has not yet voted this term (or voted for this same candidate) *and* the candidate's log is at
least as up-to-date as its own.

The AppendEntries RPC is invoked by the leader to replicate entries and as a heart-beat (with no
entries). It carries the leader's term and id, the index and term of the entry immediately preceding
the new ones (the consistency check), the entries themselves, and the leader's `leaderCommit`. The
receiver replies false on a smaller term or a failed consistency check; on success it appends the new
entries, deletes any conflicting entries after them, and advances its `commitIndex` to the minimum of
`leaderCommit` and its last new entry.

The rules for servers cover the state transitions. All servers: apply `log[lastApplied]` whenever
`commitIndex` advances past `lastApplied`, and if an RPC carries a term `T` greater than
`currentTerm`, immediately set `currentTerm = T` and convert to follower. Followers respond to RPCs,
and convert to candidate when an election timeout passes without hearing from a leader or voting.
Candidates increment `currentTerm`, vote for themselves, reset the election timer, and send
RequestVote RPCs to all other servers; a majority of votes makes them leader. Leaders send initial
empty AppendEntries heart-beats, append client commands to their logs, and manage per-follower
`nextIndex`/`matchIndex` to repair log inconsistencies — the subject of the next lecture.

One detail worth knowing before you code the labs: the log is 1-indexed (the paper's Figure 2 says
the first index is 1). A convenient way to think about it is that there is a sentinel entry at index
0 with term 0, so the very first AppendEntries a leader sends can carry `prevLogIndex = 0` and still
name a valid position in the log.

## Why a Leader, and What Is a Term?

Why have a leader at all? The leader ensures that all replicas execute the same commands, in the same
order — it is the component that imposes a single order on the client commands. If a client contacts
a follower instead, the follower simply redirects it to the leader, so all clients end up going
through one server. Some designs — Paxos, for example — don't have a leader.

At any moment, each Raft server is in one of three states: leader, follower, or candidate. In normal
operation there is exactly one leader and all other servers are followers. Followers are passive: they
issue no requests on their own, and simply respond to requests from leaders and candidates. The
candidate state exists only to elect a new leader. A typical cluster has five servers, which lets the
system tolerate two failures; the servers communicate with just the two RPCs above, retrying them when
no timely response arrives and issuing them in parallel.

Raft numbers the sequence of leaders. Each new leader means a new term: a term is the interval during
which one leader holds authority. A term has at most one leader; a term might also have no leader at
all, if the election fails. The numbering helps servers follow the latest leader rather than a
superseded one: term numbers act as a logical clock that lets a server detect stale information — such
as an outdated leader — by comparing numbers instead of guessing.

## Starting an Election

When does a Raft peer start a leader election? When it doesn't hear from the current leader for an
"election timeout" — an interval during which the peer expected the leader's heart-beats and received
none. The peer then increments its local `currentTerm`, becomes a candidate, and tries to collect
votes from the other servers.

Two things to note. First, this can lead to un-needed elections: a single dropped heart-beat can
trigger an election even though the leader is fine. That's slow but safe — an unnecessary election
costs a pause in service but never produces two leaders. Second, the old leader may still be alive and
still think it is the leader; we'll return to this problem below.

## At Most One Leader per Term

How does Raft ensure there is at most one leader in a term? The guarantee comes from the Figure 2
RequestVote RPC and the Rules for Servers. A candidate becomes leader only if it collects "yes" votes
from a majority of servers. And each server can cast only one vote per term: a candidate votes for
itself, and a server that is not a candidate votes for the first candidate that asks (within the
Figure 2 rules). The `votedFor` check enforces this one-vote rule: if two candidates start an
election at the same time for the same new term, a follower will only vote for one of them.

Put the two rules together: any two majorities of servers share at least one server, and that shared
server can only have voted for one candidate in the term. So at most one server can get a majority of
the votes for a given term:

- There is at most one leader per term, even if the network is partitioned — a minority partition
  cannot manufacture a majority.
- At the same time, the election can still succeed even if some servers have failed, since the
  remaining live servers can still form a majority.

Note carefully: the majority is out of *all* servers, not just the live servers. A cluster of 7
servers requires 4 votes to elect, even if some of the 7 are crashed or unreachable — the "failed"
servers might in fact be alive in another partition, and letting each side count only its own live
servers is exactly how you would get split brain. If enough servers fail that no majority can be
assembled, the service simply makes no progress until enough servers come back.

One practical consequence for your lab code: a candidate can declare itself the leader as soon as it
receives votes from a majority, without waiting for further RequestVote replies — a majority is
sufficient, and waiting longer would be a mistake, because some peers might have failed and never
reply at all.

## Learning About a New Leader

How does a server learn about a newly elected leader? The leader sends out AppendEntries heart-beats —
AppendEntries RPCs carrying no log entries — stamped with the new, higher term number. Only the
leader sends AppendEntries, and there is only one leader per term, so if you see an AppendEntries with
term T, you know who the leader for term T is.

The heart-beats also suppress any new election: a server that keeps receiving heart-beats keeps
resetting its election timer and never becomes a candidate. For this to work, the leader must send
heart-beats more often than the election timeout.

## When Elections Fail

An election may not succeed for two reasons:

- Less than a majority of servers are reachable — too many failures, or a partition that leaves no
  side with a majority.
- Simultaneous candidates split the vote, and none of them gets a majority.

What happens if an election doesn't succeed? No heart-beats arrive, so another election timeout
expires somewhere, and a new election starts for a new term. The higher term takes precedence:
candidates for older terms quit when they learn of the newer term, and the cycle repeats until some
candidate collects a majority. A failed election is not a disaster: it only delays the service until a
leader emerges — the protocol never enters a state from which it cannot recover while a majority of
servers remains alive and connected.

## Split Votes and Randomized Timeouts

Without special care, elections would often fail due to split votes. All the servers' election timers
are likely to expire at around the same time, since they all started waiting at about the same moment.
Every candidate votes for itself, so no-one will vote for anyone else: everyone gets exactly one vote
— its own — and no-one has a majority. The election fails, the timers restart, and the same stalemate
repeats.

How does Raft avoid split votes? Each server adds some randomness to its election timeout, so the
timers expire spread out over an interval instead of simultaneously. The randomness breaks the symmetry
among the servers: one server will pick the lowest random delay, and hopefully it manages to collect
its votes and start sending heart-beats before the next timer expires. The remaining servers then see
the new leader's AppendEntries heart-beats and return to being followers instead of becoming
candidates. If a split vote happens anyway, each candidate restarts its randomized election timeout
at the start of its next election, which makes back-to-back repeats unlikely as well. Randomized
delays are a common pattern in network protocols generally — you will see them again later in the
course.

How should you choose the election timeout? The constraints:

- At least a few heart-beat intervals, in case the network drops a heart-beat. This avoids needless
  elections, which cause an unnecessary pause in service.
- Short enough to react quickly to a real failure and avoid long pauses.
- Short enough to allow a few re-tries before the tester gets upset — the lab tester requires an
  election to complete in 5 seconds or less.
- The random part should be long enough to let one candidate succeed before the next one starts — too
  little spread and split votes come right back.

## The Old Leader Problem

What if the old leader isn't aware that a new leader has been elected? Perhaps the old leader didn't
see the election messages because it was disconnected; perhaps the old leader sits in a minority
network partition. Remember what the new leader's election implies: a majority of servers have
incremented their `currentTerm`. From there, two things can happen:

- Either the old leader will see the new term in an AppendEntries reply — a follower rejects its RPC
  and reports the higher term in the reply — and the old leader updates its term and steps down to
  follower;
- Or the old leader won't be able to get a majority of replies at all, so it won't be able to commit
  or execute any new log entries.

Thus no split brain: the old leader may still believe it is the leader, but it cannot make progress —
it can no longer turn its beliefs into committed, executed state. Either way, the term numbers do the
work: the new leader's majority has seen a term the old leader has not, and the next time the two
sides communicate, the bigger number wins. But a minority partition may still accept the old leader's
AppendEntries into their logs, so the logs may diverge at the end of the old term.

## An Example of Log Divergence

Here is the simplest way logs can diverge: a leader crashes before sending AppendEntries to all the
replicas. In these tables, each cell holds the term number of that log entry:

| log entry index | 10 | 11 |
|---|---|---|
| S1 | 3 |   |
| S2 | 3 | 3 |
| S3 | 3 | 3 |

S2 and S3 have entry 11, which S1 is missing. Worse: after a series of leader crashes, the logs might
hold *different commands* in the same entry:

| log entry index | 10 | 11 | 12 |
|---|---|---|---|
| S1 | 3 |   |   |
| S2 | 3 | 3 | 4 |
| S3 | 3 | 3 | 5 |

How could this happen? Step by step:

1. S2 is the leader in term 3. It appends entry 10 to S1, S2, and S3.
2. S1 crashes; S2 appends entry 11 to S2 and S3 only.
3. S2 crashes, reboots quickly, and becomes the leader in term 4; it appends entry 12 to its own log.
4. S2 crashes again before replicating entry 12.
5. S3 becomes leader in term 5, with the help of S1, and appends a different entry for index 12 to its
   own log.

Now S2's entry 12 and S3's entry 12 are different commands at the same index — a conflict that must be
resolved before anyone can execute index 12.

Next lecture we will see how Raft handles this log divergence, including an additional restriction on
leader election that makes the repair safe. You can pass Lab 3A without this restriction — but you
will need it for the full protocol.

## Paper Reading Guide

- Read the paper through the end of Section 5, keeping Figure 2 open beside you: Figure 2 is the
  complete algorithm — the RequestVote and AppendEntries RPCs plus the Rules for Servers — and all the
  "many details" from this lecture live there. Section 5.1 covers Raft basics (server states, terms),
  5.2 leader election, 5.3 log replication and the commit rule: an entry is committed once the leader
  has replicated it to a majority, and the leader informs followers through `leaderCommit` in later
  AppendEntries. (The paper's most important sections overall are 2, 5, 7, and 8; this lecture covers
  2 and 5.)
- Section 5.4.1 contains the additional restriction on leader election previewed at the end of this
  lecture: a server grants its vote only if the candidate's log is at least as up-to-date as its own —
  "more up-to-date" compares the term of the last log entry first, then the length of the log. This
  restriction guarantees a new leader's log contains every committed entry, and it is exactly the
  mechanism you need for this lecture's practice problems about the paper's Figure 7.
- From the FAQ: a majority is always a majority of *all* servers, not of the live ones — with 5 peers
  in total but 2 failed, a candidate still needs 3 votes. That is what makes any two majorities
  overlap, so the new leader's majority always includes a server from the old leader's majority.
- The paper picks election timeouts randomly from a fixed interval (e.g., 150–300ms). Per the FAQ, a
  bad timeout choice affects liveness only, never safety: too small and Raft spends all its time
  electing new leaders; too large and a leader failure causes a needlessly long pause.
