# Optional: Causal Consistency with COPS

> This page follows the official MIT 6.5840 materials (© MIT), lightly edited. For internal study use only.

This page follows 6.824's spring 2020 Lecture 17, "Causal Consistency, COPS". The paper is Lloyd et al., "Don't Settle for Eventual: Scalable Causal Consistency for Wide-Area Storage with COPS" (SOSP 2011). The topic is causal consistency for geo-replicated storage: keep the performance of local reads and writes, while sparing application programmers the traps of eventual consistency. A recording of this 2020 lecture with Chinese subtitles is available.

## Background and Motivation: Geo-Replication

The setting is geo-replication for big web sites: three datacenters, each with its own users, web servers, and sharded storage servers; each datacenter holds a complete copy of all the data. Reads are local — the fast common case. The real questions are about writes: when will a value written in one datacenter be visible in the others? What consistency will clients see?

We have already seen two solutions for geo-replication in this course, and neither lets a single datacenter complete a write on its own:

- Spanner: writes involve Paxos and perhaps two-phase commit; a write's Paxos quorum must wait for some remote sites, so no single datacenter can write on its own. The upside: read transactions, consistency, fairly fast.
- Facebook / Memcache: writes must go to the primary site's MySQL, so non-primary sites cannot write on their own either. The upside: blindingly fast reads — 1,000,000 per second per memcache server.

Can we have a system that allows writes from any datacenter — a write that proceeds without talking to or waiting for any other datacenter? That would help fault tolerance, performance, and robustness against a slow WAN. Local reads and writes are the real goal; the consistency model is a secondary consideration — we may as well make one up that matches whatever the local read/write design has to do.

## Straw Man One: Asynchronous Replication and Eventual Consistency

Straw man one: three datacenters, a set of shards in each; client reads and writes just contact the local shard; each shard pushes writes to the other datacenters asynchronously, shard-to-shard. Lots of parallelism. This design favors reads — one could instead make writes purely local and have reads check the other datacenters, or use overlapping quorums as in Dynamo/Cassandra.

This design is "eventually consistent": (1) clients may see updates in different orders; (2) if there are no writes for long enough, all clients see the same data. A pretty loose spec, many ways to implement, easy to get good performance; deployed systems such as Dynamo and Cassandra use it. But it can be tricky for application programmers.

Here is an example of application code — a photo manager. C1 uploads a photo, then adds a reference to a public list:

```
C1: put(photo) put(list)
C2:                       get(list) get(photo)
C3: get(list) put(list2)
C4:                       get(list2) get(photo)
```

What can C2 see? What can C4 see? Without stronger guarantees, application code can run into non-intuitive behavior — "anomalies". Not incorrect, since no better was ever promised; and such a system is not impossible to program — perhaps embed versions &c in values, perhaps wait for expected data (the photo) to appear — but we could hope for more intuitive, easy-to-program behavior.

## Version Numbers: Wall Clocks Almost Work, Lamport Clocks Are Safe

An important aside: when several writes to the same key arrive from different remote datacenters, how do we decide which write is most recent? Eventual consistency requires everyone to converge on the same final value.

The most direct idea is to stamp each put() with the current wall-clock time as its version number: the local shard server assigns v# = time when it receives a client put(); a remote datacenter receiving put(k, -, v#) replaces the stored value if v# is larger than the stored version, and otherwise ignores the new value. Wall-clock time almost works! What if two put(k) happen at exactly the same time at different datacenters? Break the tie with a unique ID in the low bits of v#. But what if one datacenter's (or server's) clock is fast by an hour? For that hour, all of its values win — worse: no other update can take effect for a whole hour!

COPS uses Lamport clocks ("logical clocks") to assign v#:

$$T = \max(T_{max} + 1,\ \text{wall-clock time})$$

Each server keeps Tmax, the highest v# it has seen (from itself and from others); the v# for a new put() is the current T. So if some server has a fast clock, everyone who sees a version from that server will advance their Lamport clock, and subsequent writes from any site will surpass the inflated numbers. (The notes remark that "version" is not quite the right word; "timestamp" would be better.)

## Conflicting Writes: A Problem That Won't Go Away

For concurrent writes, is it OK to simply discard all but one — the paper's "last-writer-wins"? Sometimes that's fine: e.g. there's only a single possible writer, so the problem can't arise — probably I'm the only person who can write my photo list or profile. Sometimes last-writer-wins is awkward: what if the put()s are trying to increment a counter? Or to add an item to a shopping cart? That is the problem of "conflicting writes". We would often like a cleverer plan to detect and merge: real transactions; mini-transactions — an atomic increment operation, not just get()/put(); custom conflict resolution for a shopping cart (set union?).

Resolution of conflicting writes is a problem for eventual and causal consistency alike: there is no single "serialization point" at which to implement atomic operations or transactions. The COPS paper mostly ignores write-conflict resolution, but for real systems it is a problem that won't go away.

## Straw Man Two: The sync Barrier

Back to straw man one: can the storage system provide more intuitive results, and still keep local reads and writes from any datacenter? Straw man two provides a sync(k, v#) operation: sync() does not return until every datacenter has at least v# for k. put(k) yields the new v#, so the client can pass it to sync(). You could call this "eventual plus barriers". Note that sync() is slow: it requires talking to and waiting for all datacenters.

Straw-man-two clients call sync() to force the order in which data appears to readers:

```
C1: v# = put(photo), sync(photo, v#), put(list)
C2:                                             get(list) get(photo)
```

C2 may not see the new list — but if it does, it will also see the photo. Applications must carefully order both their put()s and their get()s — typically the get()s go in the reverse order of the put()s. sync() guarantees "if you see the new list, you'll then see the new photo"; sync() also forces freshness: once sync() returns, reads will see the data we wrote.

Straw man two may not be so bad. It's a straightforward, efficient design; if you don't need transactions, the semantics are pretty good — it makes the photo-list example work, though it takes some thought to get the order and the sync()s right. Read performance is excellent. Write performance is OK if you don't write much, or don't mind waiting — after all, Facebook/Memcache sends all writes to the primary datacenter, and Spanner writes wait for a majority of replica sites.

## An In-Between Idea: One Log per Datacenter

Can we have the semantics of sync() without the cost? Can we tell the remote datacenters the right order, without sync-style waiting? One possibility: a single write log per datacenter — each datacenter has a single "log server"; put() appends to the local server's log but doesn't wait; no sync(); the log server sends the log, in order, to the other datacenters, and remote sites apply it in order, so put(photo), put(list) appear in that order everywhere. This is not a full solution, but it can be made to work. The problem: with many shards, the log server might be a bottleneck — so COPS does not follow this approach.

So the goals are clear: forward puts asynchronously (no sync() or waiting); let each shard forward independently (no central log server); and keep enough ordering to make the example application code work.

## COPS's Core Mechanism: Client Contexts and Dependencies

Each COPS client maintains a "context" that reflects the order of its operations: the client adds an item to the context after each get() and put(), and tells COPS to order each put() after everything in its context. An example session:

```
get(X)->v2
  context: Xv2
get(Y)->v4
  context: Xv2, Yv4
put(Z, -)->v3
  client sends Xv2, Yv4 to shard server along with new Z
  context: Xv2, Yv4, Zv3
  (COPS optimizes this to just Zv3)
```

COPS calls a relationship like "Zv3 comes after Yv4" a dependency, written Yv4 -> Zv3. What does a dependency tell COPS to do? If C2 sees Zv3, and then asks for Y, it should see at least Yv4. This notion is meant to match programmer intuition about what it means to get(Y) AND THEN put(Z) — or put(Z) AND THEN put(Q).

## How Shard Servers Propagate Writes

Each COPS shard server works like this. When it receives a put(Z, -, Yv4) from a client, it picks a new v# = 3 for Z, stores Z, -, v3, and sends Z/-/v3/Yv4 to the corresponding shard server in each datacenter — but does not wait for a reply. The remote shard server that receives Z/-/v3/Yv4 talks to its local shard server for Y, waits for Yv4 to arrive, and only then updates the DB to hold Z/-/v3.

The point: if a reader at a remote data center sees Zv3, and then reads Y, it will see a version no earlier than Yv4. This makes the photo-list example work: put(list) arrives with photo as a dependency, and remote servers wait for the photo to appear before installing the updated list.

## What Causal Consistency Is

These semantics are called "causal consistency"; the paper's Figure 2 gives the formal definition. A client establishes dependencies between versions in two ways: first, its own sequence of puts and gets (the "Execution Thread" in Section 3 of the paper); second, by reading data written by another client. Dependencies are transitive: if A -> B and B -> C, then A -> C. The system guarantees that if A -> B and a client reads B, that client must subsequently see A (or a later version).

Two nice properties. When updates are causally related, readers see them in the order in which the writer saw them. When updates are NOT causally related, COPS has no order obligations. For example:

```
C1: put(X)                  put(Z)
C2:            put(Y)
```

X must appear before Z (and this requires effort from COPS); Y does NOT have to appear before Z. This freedom is the basis of the paper's claim of scalability.

Two caveats. Readers may see newer data than the causal dependencies require — so we are not getting transactions or snapshots. And COPS sees only the causal relationships it can observe from client get()s and put()s — if there are other communication channels, it is only eventually consistent: I put(k), tell you by phone, you get(k) — maybe you won't see my data. COPS isn't externally consistent.

## Optimizations: Compacting Contexts and Garbage Collection

Two optimizations avoid ever-growing client contexts. First, a put(K) that returns vN sends the context along with the write, then clears the context and replaces it with just KvN: the next put(), e.g. put(L), depends only on KvN; remote sites will wait for KvN to arrive before writing L — and KvN itself was waiting for the (cleared) context, so L effectively also waits for it. Second, garbage collection: once every datacenter has a certain version, that version never needs to be remembered in a context — it is already visible to everyone.

## Read Transactions: COPS-GT and get_trans

Are there situations where ordered puts/gets aren't sufficient? The paper's example: a photo list with an ACL (Access Control List). get(ACL), then get(list)? What if someone deletes you from the ACL, then adds a photo, between the two get()s? get(list), then get(ACL)? What if someone deletes the photo, then adds you to the ACL? We need a multi-key get that returns mutually consistent versions.

COPS-GT's get_trans() approach: servers store the full set of dependencies for each value, plus a few old versions. For get_trans(k1, k2, ...), the client library does independent get()s, which return dependencies as well as value/v#; the client then checks them — for each get() result R, for each other get result S mentioned in R's dependencies, is S's version at least the version mentioned in R's dependency? If yes for all, the results can be used; if no for any, a second round of get()s fetches the versions named in the dependencies — possibly old ones, to avoid cascading dependencies.

In the ACL/photo-list example, the first round reads ACL v1 (no dependencies) and list v2 (with dependency ACL/v2); the check finds ACL too old, so the second round re-reads ACL and gets v2 — a causally consistent pair of results:

```
C1: get_trans(ACL, list)
C1: get(ACL) -> v1, no deps
    C2: put(ACL, v2)
    C2: put(list, v2, deps=ACL/v2)
C1: get(list) -> v2, deps: ACL/v2
    (C1 checks dependencies against value versions)
C1: get(ACL) -> v2
    (now C1 has a causally consistent pair of get() results)
```

Why are only two rounds needed? A new value won't be installed until all its dependencies are installed; so if a get() returns a dependency, that dependency must already be installed locally.

## Performance, Limitations, and Impact

Performance: around 50,000 operations per second — OK, like a conventional database. The paper includes no comparisons with other systems, neither for performance nor for ease of programming. Too bad, since the central thesis is that COPS has a better tradeoff between ease of programming and performance.

Limitations and drawbacks, for both COPS and causal consistency:

- Conflicting writes are a serious difficulty;
- It is awkward for clients to track causality — the user, the browser, multiple page views, and multiple servers all get involved;
- COPS doesn't see external causal dependencies — software and people really do communicate outside the COPS world;
- The notion of "transaction" is limited — reads only (later work generalized it a bit), and the definition is more subtle than serializable transactions;
- Significant overhead to track, communicate, and obey causal dependencies — remote servers must check and delay updates, and update delays may cascade.

Impact: causal consistency is a popular research idea, with good reason — it promises both performance and useful consistency; there has been much work before COPS, and after (Eiger, SNOW, Occult). In deployed storage systems, however, causal consistency is rarely used. What is actually used:

- No geographic replication at all, just local;
- Primary-site (PNUTS, Facebook/Memcache);
- Eventual consistency (Dynamo, Cassandra);
- Strongly consistent (Spanner).

## Connections to the Main-Track Lectures

This page pairs naturally with several main-track lectures. Lecture 8's consistency and linearizability set the strong "looks like a single server" standard — causal consistency is weaker: readers may see newer data, there are no transactions or snapshots, and external causality is invisible. Lecture 12's Spanner buys strong consistency with cross-datacenter Paxos majorities — writes must wait for remote sites, exactly the cost COPS wants to avoid. Lecture 16's Facebook/Memcache reaches millions of local reads per second via "write to the primary site + caching", but non-primary sites cannot write either. Put these three next to COPS, and the "local read/write vs. strength of consistency" tradeoff becomes plain.

The spring 2020 lecture was recorded (the optional-study entry links the video, with Chinese subtitles); watching it alongside this page is recommended.

## Key Points from the Paper

- The paper: Lloyd et al., "Don't Settle for Eventual: Scalable Causal Consistency for Wide-Area Storage with COPS" (SOSP 2011); COPS stands for Clusters of Order-Preserving Servers.
- Figure 2 of the paper, cited in the lecture notes, is the formal definition of causal consistency; the "Execution Thread" is the paper's Section 3 term.
- Architecture: each datacenter is a local cluster holding the full data set, and clients complete all reads and writes locally; writes replicate asynchronously to the other datacenters, and a remote shard installs a write only once its dependencies are present — hence fast locally, causally ordered remotely.
- Section 4.3's context optimization: after a put the client clears its context, keeping just KvN — that put is "nearer" than the cleared context, so later writes only need to depend on it.
- COPS-GT adds read-only transactions on top: servers keep full dependencies and a few old versions, and get_trans obtains a causally consistent set of versions for multiple keys within two rounds.
