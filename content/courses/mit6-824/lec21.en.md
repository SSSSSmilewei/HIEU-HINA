# Lecture 21: Byzantine Fault Tolerance

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

This lecture has no public recording; please rely on the notes and the paper.

The paper is "Practical Byzantine Fault Tolerance" by Castro and Liskov (OSDI '99).

## Why Are We Reading This Paper?

It is an impressive result: it solves a strictly harder problem than Raft — namely state-machine replication in the presence of malicious replicas — and it has spawned many follow-on papers.

BFT is not widely used today: people rely on prevention and detection of compromised nodes instead.

But BFT is seeing a comeback for Bitcoin-like systems: Bitcoin solves consensus with malicious participants, but via proof-of-work and long delays to resolve forks; Stellar generalizes PBFT for federated deployments; and IBM's Hyperledger uses PBFT.

Last week we saw two attempts to replicate state in an open system — SUNDR's fork consistency and Bitcoin — both solving a problem that had been thought impossible, but with limitations: throughput of roughly 1,000 payments per minute and latency of about an hour (6-block depth) for Bitcoin, and no linearizability guarantee. Raft, by contrast, has a linearizability guarantee — but it tolerates only fail-stop failures, and rides out network problems by waiting for them to heal.

So the question for this lecture: can we implement a replicated state machine (RSM) with malicious replicas?

PBFT is similar in outline to Raft: leaders ≈ primaries, terms ≈ views, and timeouts trigger recovery. The "Byzantine" formulation goes back to Lamport, Shostak and Pease (1982). But PBFT needs additional ingredients:

1. Authenticity of messages (digital signatures).
2. More honest nodes (3f+1 replicas rather than 2f+1).
3. Leadership "fairness" (rotating primaries).

## From Crash Faults to Byzantine Faults

We have considered many fault-tolerance protocols, and have always assumed "fail-stop" failures — like a power failure — i.e. servers follow the protocol. Even that has been hard enough: telling a crashed server apart from a network that is down; network partitions.

Can one handle a larger class of failures?

- buggy servers, that compute incorrectly rather than stopping;
- servers that *don't* follow the protocol;
- servers that have been modified by an attacker.

Faults like these are often called "Byzantine" faults.

The paper's approach:

- replicated state machine;
- assumes 2f+1 of 3f+1 replicas are non-faulty;
- use voting to select the right results;
- not as easy as it might sound.

Let's assume the worst case: a single attacker controls the f faulty replicas, and is actively trying to break the system. If we can handle this, we can handle bugs in f replicas too.

What are the attacker's powers?

- supplies the code that the faulty replicas run;
- knows the code the non-faulty replicas are running;
- knows the faulty replicas' crypto keys;
- can read network messages;
- can temporarily force messages to be delayed via DoS.

What faults *can't* happen?

- no more than f out of 3f+1 replicas can be faulty;
- no client failure — clients never do anything bad (the paper assumes honest clients);
- no guessing of crypto keys or breaking of cryptography.

The network assumptions, and how realistic they are: the attacker can reorder messages, and can delay them for a limited time (denial of service); cryptography protects the messages of honest machines.

Aside: digital signatures (see 6.5610 or 6.5620 for details):

```
KeyGen(randomness) -> (public key, private key)
Sign(private key, message) -> signature
Verify(public key, message, signature) -> ok?

Correctness: a signature from a non-faulty node always Verifies ok.
Security: if Verify says ok, the signature came from that non-faulty node.
```

## A Motivating Example

Example use scenario — a replicated grades file shared by the registrar (RM) and the TA (FK):

```
RM:
  echo A > grade
  echo B > grade
  tell FK "the grade file is ready"
FK:
  cat grade
```

A faulty system could:

- totally make up the file contents;
- execute write("A") but ignore write("B");
- show "B" to RM and "A" to FK;
- execute write("B") on only some of the replicas.

## Design 1: Signed Messages, Unanimity

Let's try to design our own Byzantine-fault-tolerant RSM — starting simple (and broken), and working toward the paper's design.

Design 1: n servers, which don't have the same exploits — different OSes, different service implementations, etc. The client and the servers have public-key pairs; every message is signed by its sender, and recipients authenticate each message. The client sends a request to all n servers, waits for all n to reply, authenticates the replies, and only proceeds if all n agree.

What's wrong with design 1? One server may have been compromised — and that one server can stop all progress by disagreeing.

## Design 2: Voting with 2f+1 Servers

Design 2: let's have replicas vote. Use 2f+1 servers, and assume no more than f are faulty. The client waits for f+1 matching replies — if only f are faulty, and the network works eventually, the client must get them.

What's wrong with design 2's 2f+1? The f+1 matching replies might be f bad nodes plus just one good one — so maybe only one good node got the operation! The *next* operation also waits for f+1 matching replies, and might *not* include that one good node. Example (f is faulty; g1 and g2 are good):

```
everyone hears and replies to write("A")
f and g1 hear and reply to write("B"); g2 misses it
  (the client can't wait for g2, since it may be the one faulty server)
f and g2 hear and reply to read(); g1 misses it
f lies, sending "A" too -> read() yields "A"
```

Result: the client is tricked into accepting a reply based on out-of-date state — e.g. the TA reads "A" instead of "B" from the grades file. This breaks correctness: the service should provide linearizability (return "B").

The lesson: we need replies to include a majority of the good nodes, so that at least one will return "B" later.

## Design 3: 3f+1 Servers and Detection

Design 3: 3f+1 servers, of which at most f are faulty. The client waits for 2f+1 matching replies — that's the f bad nodes plus a majority of the good nodes, so all sets of 2f+1 overlap in at least one good node.

Example (f is faulty; g1, g2, g3 are good; translator's note: the official notes' list here reads "f g1 g2 g2", an evident typo for f, g1, g2, g3):

- everyone hears write("A");
- f, g1, and g2 process write("B"); g3 misses it;
- now the read(): the client waits for 2f+1 = 3 matching replies; f and g3 will reply "A", while g1 and g2 will reply "B".

The client doesn't know what to believe (neither answer has 2f+1 replies) — but it is guaranteed to see that there's a problem. So the client can *detect* that some good nodes missed an operation. We'll see how to repair this in a bit.

In general, with quorums of 2f+1 out of n = 3f+1 replicas (fewer than n/3 Byzantine faults cannot be tolerated, i.e. n ≥ 3f+1 is required):

- Safety: every quorum of 2f+1 contains an honest majority — any two quorums intersect in at least one honest replica, so at most one value can be agreed on.
- Liveness: a quorum can be gathered from |Q| ≤ n − f replicas, so progress does not depend on the faulty replicas.

## Multiple Clients and a Primary

What about handling multiple clients? The non-faulty replicas must process operations in the same order!

Let's have a primary pick the order for concurrent client requests. But then we have to worry about a faulty primary. What can a faulty primary do?

1. ignore a client op;
2. send different ops to different replicas;
3. send a wrong result to the client.

The general approach to handling a faulty primary:

1. clients notify the replicas of each operation, as well as the primary;
2. replicas exchange info about the ops sent by the primary;
3. replicas send results directly to the client;
4. each replica watches the progress of each operation; if there is no progress, it forces a change of primary.

Can a replica execute an operation when it first receives it from the primary? No: maybe the primary gave different ops to different replicas, and if we execute before we're sure, we've wrecked the replica's state. We need a 2nd round of messages to make sure all good replicas got the same op.

## Design 4: Pre-Prepare and Prepare

Design 4: 3f+1 servers, one of which is primary; f are faulty; the primary might be faulty.

1. The client sends the request to the primary AND to each replica.
2. The primary chooses the next op and assigns it op number n.
3. The primary sends PRE-PREPARE(op, n) to the replicas.
4. Each replica sends PREPARE(op, n) to all replicas.
5. If a replica gets matching PREPARE(op, n) from 2f+1 replicas (including itself), and n is the next operation number: execute the operation, possibly modifying state, and send a reply to the client.
6. Otherwise: keep waiting.
7. The client is happy when it gets f+1 matching replies.

A compressed view of the message flow:

```
C -> p and all:  request (op)
p -> all:        PRE-PREPARE(op, n)
all -> all:      PREPARE(op, n)
a replica:       execute when it holds 2f+1 matching PREPAREs (incl. itself)
replica -> C:    reply
C:               happy at f+1 matching replies
```

Remember our strategy:

- primary follows the protocol => progress;
- no progress => replicas detect it and force a change of primary.

If the primary is non-faulty, can the faulty replicas prevent correct progress?

- they can't forge the primary's messages;
- they can delay messages, but not forever;
- they can do nothing — but then they aren't needed for the 2f+1 matching PREPAREs;
- they can send correct PREPAREs, and DoS f good replicas to prevent them from hearing ops — but those replicas will eventually hear the ops from the primary;
- the worst outcome is delays.

If the primary is faulty, will the replicas detect any problem, or can the primary cause an undetectable one? The primary can't forge client ops — they're signed. It can't ignore client ops — the client sends to all the replicas. It can try to send ops in a different order to different replicas, or try to trick replicas into thinking an op has been processed even though it hasn't. Will the replicas detect such an attack?

The results of the primary sending different ops to different replicas:

- Case 1: all good nodes get 2f+1 matching PREPAREs. Did they all get the same op? Yes — everyone who got 2f+1 matching PREPAREs must have gotten the same op, since any two sets of 2f+1 share at least one good server. Result: all good nodes execute the op, client happy.
- Case 2: at least f+1 good nodes get 2f+1 matching PREPAREs. Again, no disagreement is possible. Result: f+1 good nodes execute the op, client happy. BUT up to f good nodes don't execute it — can they be used to effectively roll back the op, e.g. send write("B") to f+1 replicas and read() to the remaining f? No: the attacker won't be able to find 2f+1 replicas with the old state, so there won't be enough PREPAREs.
- Case 3: fewer than f+1 good nodes get 2f+1 matching PREPAREs. Result: the client never gets a reply; the system stops, since f+1 replicas are stuck waiting for this op.

## View Changes

How can the system resume operation after a faulty primary? We need a view change to choose a new primary. (This view change only chooses the primary; there is no notion of a set of live servers.)

When does a replica ask for a view change? If it sees a client op but doesn't see 2f+1 matching PREPAREs, after some timeout period.

Is it OK to trigger a view change if just one replica asks? No: faulty replicas might cause constant view changes. (We defer the question of how many replicas must ask for a view change.)

Who is the next primary? We need to make sure faulty replicas can't always make themselves the next primary. The view number is v, and the primary is replica v mod n — so the primary rotates among the servers, and there can be at most f faulty primaries in a row.

View change design 1 (not correct):

1. replicas send VIEW-CHANGE requests to the *new* primary;
2. the new primary waits for enough view-change requests;
3. the new primary announces the view change with NEW-VIEW, which includes the VIEW-CHANGE requests as proof that enough replicas wanted to change views;
4. the new primary starts numbering operations at the last op number it saw + 1.

Will all non-faulty replicas agree about operation numbering across the view change? Here is the problem:

- I saw 2f+1 PREPAREs for operation n, so I executed it;
- the new primary did not, so it did not execute it;
- thus the new primary may start numbering at n, yielding two different op #n.

Can the new primary just ask all the replicas for the set of operations they have executed? That doesn't work: the new primary can only wait for 2f+1 replies, and faulty replicas may reply — so the new primary may not wait for me.

Solution: don't execute an operation until you are sure a new primary will hear about it. Add a third phase — PRE-PREPARE, PREPARE, then COMMIT — and only execute after commit.

The operation protocol:

1. the client sends the op to the primary;
2. the primary sends PRE-PREPARE(op, n) to all;
3. all send PREPARE(op, n) to all;
4. after a replica receives 2f+1 matching PREPARE(op, n), it sends COMMIT(op, n) to all;
5. after receiving 2f+1 matching COMMIT(op, n), it executes the op.

The view change:

1. each replica sends the new primary its 2f+1 PREPAREs for recent ops;
2. the new primary waits for 2f+1 VIEW-CHANGE requests, and fixes up its log based on the info in them;
3. the new primary sends a NEW-VIEW message to all the replicas, containing the complete set of VIEW-CHANGE messages, and the list of every op for which some VIEW-CHANGE contained 2f+1 PREPAREs — if an op doesn't have 2f+1 PREPAREs, the new primary makes that op a no-op. That is, the list of final ops from the last view.

If a replica executes an op, will the new primary know of that op?

- The replica only executed after receiving 2f+1 COMMITs.
- Maybe f of those were lies, from faulty replicas, who won't tell the new primary.
- But f+1 of the COMMITs were from replicas that got 2f+1 matching PREPAREs.
- The new primary waits for view-change requests from 2f+1 replicas; ignoring the f faulty nodes, f+1 sent COMMITs and f+1 sent VIEW-CHANGE — they must overlap.

Can the new primary omit some of the reported recent operations? No: NEW-VIEW must include the signed VIEW-CHANGE messages.

Notes from the lecture slides that round out the protocol:

- Like Raft, the system needs a primary with a sufficiently fresh view (a missing entry behaves like view 0).
- Unlike Raft, liveness means you can't just elect any eligible candidate: primaries have "term limits" — the primary rotates (v mod n) — and the view-change protocol must be all-to-all as well, with exponential timeouts.
- Recovery messages must be justified ("signature stapling"): every claim a replica makes during recovery must be backed by signed messages from other replicas.

## From One Operation to a Full RSM

Extending from a single operation to a full replicated state machine (like Raft):

- the primary pipelines many client requests;
- low- and high-water marks prevent sequence-number exhaustion;
- each view is a new "log".

Checkpoints allow log compaction (cf. Raft snapshots); the commit phase is all-to-all as well. Clients get f+1 matching replies — that is sufficient, since f+1 replies contain at least one honest replica.

The paper also discusses:

- checkpoints and logs to help good nodes recover;
- various cryptographic optimizations;
- optimizations to reduce the number of messages in the common case, e.g. MACs instead of public-key signatures;
- fast read-only operations.

Further optimizations from the slides: hashing of values (cf. Bitcoin), tentative replies, and network NACKs.

## Summary

- PBFT is an RSM, securely: redundant state redundantly replicated for redundancy.
- Never lose evidence of commit.
- Cryptography limits the attacker's influence — under some assumptions!
- Design limits any node's influence — a good idea for robust systems, digital or not.

## Discussion Questions

- What are the consequences of more than f corrupt servers? Can the system recover?
- What if the client is corrupt?
- Suppose an attacker can corrupt one of the servers — exploits a bug, or steals a password, or has physical access, &c. Why can't the attacker corrupt them all?

## References

- Castro's PhD thesis: https://dspace.mit.edu/bitstream/handle/1721.1/86581/48116479-MIT.pdf
- Proactive recovery: http://dl.acm.org/citation.cfm?id=571640
- BASE: http://dl.acm.org/citation.cfm?id=859718
- Stellar: https://www.stellar.org/papers/stellar-consensus-protocol.pdf
- Hyperledger: https://www.zurich.ibm.com/dccl/papers/cachin_dccl.pdf
- A funny perspective on BFT: https://www.usenix.org/system/files/login-logout_1305_mickens.pdf

## Paper Reading Guide

- Focus on the resiliency bound: why 3f+1 is the minimum number of replicas (the short argument on page 3 of the paper, also highlighted in the course FAQ). The system must be able to proceed after hearing from only n−f replicas, yet f of those that answered might be faulty — so the honest answers (n−2f) must still outnumber the faulty ones (f), which forces n > 3f.
- Follow the three phases of Section 4.2 — pre-prepare, prepare, commit — together with the prepared / committed-local predicates: the pre-prepare and prepare phases totally order requests within a view even when the primary is faulty; the commit phase ensures that requests that commit are totally ordered across views.
- Read the view-change protocol of Section 4.4 with the lecture's overlap argument in mind: an executed operation is backed by 2f+1 COMMITs, of which f+1 come from replicas that held 2f+1 matching PREPAREs — so the new primary is guaranteed to hear of it, and unprepared sequence numbers become null requests.
- Note the practical claims: safety without synchrony, but liveness from a weak synchrony assumption (delay(t) doesn't grow faster than t indefinitely); MACs instead of signatures in the common case; and the BFT NFS service ran only about 3% slower than a standard unreplicated NFS daemon.
