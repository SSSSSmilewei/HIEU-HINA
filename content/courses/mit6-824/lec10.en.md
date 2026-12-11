# Lecture 10: Raft Lab Q&A

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

## About This Lecture

This lecture is a question-and-answer session about the Raft labs — the official notes title it "lab 3 A+B Q&A".

In the official 2026 numbering, the Raft lab is Lab 3, so the session covers the first two parts of the Raft lab. There is no new paper this week; the "assigned reading" is your own Raft code and the Raft paper.

**There is no recording of this exact session; the item's Spring 2021 "Lab 2A/2B Q&A" lecture recording is the official Q&A session on the same topic and makes good supplementary viewing.**

The session covers the questions that come up every year: how to structure the Raft library, what correctness means for a distributed system, how to get started, how to debug, and a tour through the pieces of a typical Raft implementation.

The official instructions for this session ask every student to bring a question about the lab: something you wondered about while doing the lab, something you didn't understand, a memorable bug — or just anything.

## The Labs This Session Covers

Part 3A: leader election and heartbeats — that is, AppendEntries RPCs with no log entries. The goals are for a single leader to be elected, for the leader to remain leader if there are no failures, and for a new leader to take over if the old leader fails or stops answering. Follow the paper's Figure 2.

Part 3B: log — the leader and follower code for appending new log entries. The Raft paper views the log as 1-indexed, but the lab suggests implementing it 0-indexed with a dummy entry at index 0. This is where commitIndex starts advancing and committed entries flow out to the service through applyCh.

You test the parts with `make RUN="-run 3A" raft1` and `-run 3B`, which underneath runs `go test -v -race` — the `-race` flag is part of the official instructions, not an option: a data race counts as a failure even if the test happens to pass.

## Two Ways to Structure a Raft Library

There are two common structures for a Raft library:

- multi-threaded, with locks;
- single-threaded state-machine.

Neither one is strictly better than the other, and other plans are possible.

The lab lets you choose; be deliberate about the choice, since almost every later decision (where to take the lock, when to persist, who writes to applyCh) depends on it.

## Safety and Liveness

Correctness in distributed systems has two parts:

- safety: never returning an incorrect result;
- liveness: eventually returning a result.

A safety bug lets the system do something the protocol forbids — for example, electing two leaders in the same term, or losing a committed log entry.

A liveness bug leaves the system stuck without ever doing anything strictly wrong — for example, elections that fail over and over so that no leader ever emerges. A good exercise, straight from the notes: find an example of each in your own solution.

## Getting Started on the Lab

The recommended way to start is to make the first test case work:

- fill out the RequestVote argument and reply structs;
- get one RPC sent and received.

After that it is much easier to get the lay of the land.

Another strategy: read all the guides, read the test code, and so on, before writing serious protocol code.

## Debugging

Two habits save the most time:

- Run with the race detector, always.
- Log all actions and messages in an easily searchable way, using a standard format: source, destination, opcode, Raft state, and so on.

When a test fails, repeat this loop until it passes:

1. Study the test case, to understand what scenario it is building.
2. Formulate a hypothesis about what might be wrong.
3. Study the log — and Figure 2 of the Raft paper — and run with the race detector.
4. Modify the code and try the test again.

## A Multi-Threaded Raft Library

In this design there are many threads:

- the thread that calls Start(), and a thread reading from applyCh;
- many RPC threads, so that the Raft code can talk to all its peers in parallel;
- many RPC handler threads, started by the RPC package when requests arrive.

The Raft state is protected with a lock. One thread does all the writing to applyCh; use a condition variable (condvar) to signal it when there is something new to send.

The reason there are "many RPC handler threads" is mechanical: the RPC package starts a new goroutine for each arriving request, so handlers must be written as if they might run at any moment, concurrently with everything else.

## Locking

The Raft lock serializes operations. RPC handlers hold the Raft lock while they run, so each handler is atomic — but that leaves little parallelism.

Threads do not hold the lock during RPC calls: holding locks during an RPC risks deadlock. The practical rule that follows: acquire the Raft lock at the start of every handler and helper that touches Raft state, and drop it before doing anything that can take time or block — most importantly, before making an RPC call.

## A Single-Threaded State-Machine Design

The observation behind this design is that there is little parallelism to exploit anyway; the main use of threads is sending RPCs in parallel. So let one thread run the whole Raft protocol:

- it receives input events (e.g., a clock tick, an RPC request, an RPC reply);
- it processes each event, updating the Raft structure without locks, and collects output events (persist, send RPCs);
- it then performs the output events — first persist, then the RPC requests.

One separate thread runs the applier. You need to separate the state used by the applier from the state used by the state machine, and protect the shared state (e.g., the log) with a lock.

The event-loop shape has a pleasant property: each event is processed to completion before the next event is looked at, so the protocol logic never interleaves with itself. The races that the lock-based design must think about one by one simply cannot occur inside the loop — at the price of being careful never to block inside the loop.

## The Applier and applyCh

The applier is the piece of Raft that hands committed log entries to the service layer through the applyCh channel. In the multi-threaded design, dedicate one thread to this and only this — never write to applyCh from an RPC handler — and use a condition variable to wake that thread when commitIndex advances.

Figure 2's "Rules for Servers" govern this: if commitIndex > lastApplied, increment lastApplied and apply log[lastApplied] — always in log order, and only entries that are known committed. A follower that is behind applies entries as its own commitIndex advances.

In the single-threaded design the protocol thread and the applier are two threads, so they share the log: that shared state is the one place the design needs a lock, as noted above.

## A Tour Through the Raft Code

A typical Raft implementation has these pieces; use the list as a map of your own code.

**Raft struct.** All the state from Figure 2: the persistent trio (currentTerm, votedFor, log) and the volatile fields (commitIndex, lastApplied, leader identity, nextIndex/matchIndex).

**Ticker.** The loop that drives time: it fires election timeouts and periodic heartbeats.

**Election timeout.** Randomized, from a fixed interval; reset when the server hears from a valid leader or candidate.

**Start election.** Increment currentTerm, vote for yourself, send RequestVote to all peers in parallel.

**VoteRequest handling.** Grant a vote only if the candidate's term is current (or newer) and its log is at least as up-to-date as yours; persist votedFor before replying.

**becomeLeader.** Initialize nextIndex and matchIndex for each peer, then send heartbeats to assert the new leadership.

**send appends.** Build AppendEntries from nextIndex — entries if any, none for a heartbeat.

**AppendEntries request handling.** The consistency check on the prev entry, appending new entries or truncating conflicts, and resetting the election timer.

**AppendEntries reply handling.** On success advance matchIndex and nextIndex; on inconsistency decrement nextIndex and retry; on a higher term, step down.

**commit.** Advance commitIndex once a majority of matchIndex values have reached an index — only for the current term's entries.

**applier.** Send committed entries to applyCh, in order, exactly once.

**Start().** The client interface: append a command to the local log, tell the client the index and term, and whether this server is leader.

## Three Classic Pitfalls

Three pitfalls account for a large share of Raft lab pain; all of them are straight from the Raft paper:

- **Fixed election timeouts.** If every server uses the same election timeout, several servers time out together, all become candidates at once, and the votes split so that nobody gets a majority. Without extra measures, split votes could repeat indefinitely (§5.2). Choose election timeouts randomly from a fixed interval (e.g., 150–300ms), and restart the randomization at the start of each election, so that usually only a single server times out, wins the election, and sends heartbeats before any other server times out.
- **Heartbeats and log backtracking.** Leaders must send periodic heartbeats — AppendEntries RPCs that carry no log entries — to maintain their authority (§5.2; Figure 2: on election, send initial empty AppendEntries, and repeat them during idle periods). Followers must reset their election timers on hearing from a valid leader. The timing requirement is broadcastTime ≪ electionTimeout ≪ MTBF (§5.6): if heartbeats do not reliably arrive before followers' election timeouts expire, you get endless spurious elections. And when AppendEntries fails because the follower's log is inconsistent, the leader must decrement nextIndex and retry (Figure 2), stepping down if a reply carries a higher term.
- **Forgetting to persist before responding.** Figure 2 requires the persistent state — currentTerm, votedFor, log[] — to be written to stable storage before the server responds to an RPC. A server that grants a vote and then reboots, having forgotten votedFor, can vote twice in the same term — which is how you get two leaders in one term. Both designs above say "first persist, then send" for exactly this reason.

## Paper Reading Guide

- Re-read Figure 2 with your own Raft code open next to it; the lab tests mostly check that you follow Figure 2 exactly.
- From §5.2: randomized election timeouts, heartbeats as empty AppendEntries, and what a server must do when it sees a term higher than its own.
- From Figure 2's state rules: currentTerm, votedFor, and log[] must be persisted before responding to RPCs — this is where the single-threaded design's "first persist, then send" ordering comes from.
- The lab instructions and the test code are part of the reading: each test name describes the specific scenario it builds.
