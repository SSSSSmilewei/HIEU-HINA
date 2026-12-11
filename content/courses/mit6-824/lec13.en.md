# Lecture 13: Chain Replication

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

## Today's Topics

A couple of topics today:

- Replicated state machines.
- Revisit primary/backup replication.
- Chain replication as a better primary/backup.
- Compare primary/backup vs chain vs quorum.
- The structure of sharded systems.

## Two Approaches to a Replicated State Machine

There are two approaches to building a replicated-state machine:

1. Run all operations through Raft/Paxos, as in Lab 3.
2. Use a configuration server plus primary/backup replication. Examples: the GFS master plus chunk replication; VM-FT's test-and-set plus primary/backup replication; ZooKeeper plus primary/backup. The configuration server must itself be fault-tolerant.

Why approach 2? Separation of concerns:

- The configuration server stores configuration information: who is the primary, which server has what shard, who is the head of the chain. It must handle the split-brain syndrome, which is why it often uses Paxos or Raft, so that it can proceed with a majority.
- The data replication protocol — primary/backup, chain replication, or whatever — is often simpler than Raft (the paper's Figure 2); it doesn't need to handle split brain, and it can proceed if only one server is available (after reconfiguration).

## Primary/Backup

Primary/backup (the paper's Section 4) is old and widely used in various forms. GFS uses a (non-strict) primary/backup scheme for its chunks. The Chain Replication paper is, in effect, an improved primary/backup.

The basic primary/backup arrangement is a configuration service (CFG), clients, a primary, and two (or more) backups; each server's state is a key/value table:

- The primary numbers operations, to impose an order in case concurrent client operations arrive.
- The primary forwards each operation to the backups, in parallel.
- The primary waits for a response from ALL backups, then replies to the client.
- The primary can respond to reads without sending them to the backups.
- If the primary fails, one of the backups becomes the new primary. The system can proceed if even a single replica survives, so N replicas can survive N-1 failures — better than Raft.
- A separate configuration service (CFG) manages failover. The configuration is the identity of the current primary and backups. The CFG is usually built on Paxos or Raft or ZooKeeper, and pings all the servers to detect failures. The CFG must include at least one replica from the previous configuration in any new configuration.
- If a backup fails, the CFG must remove it from the configuration, because the primary has to wait for all backups.

This scheme is sometimes called ROWA (Read One Write All), as opposed to quorum. The "write all" is what allows us to tolerate N-1 failures, since every replica has all committed values, unlike quorums.

## Five Key Properties

A few key properties we need to check for any strong replication scheme:

1. Never reveal uncommitted data — that is, data that might not survive a tolerated failure.
2. After failure recovery, all replicas must agree! Even if one saw the last message from the primary, but the other did not.
3. No split brain if the network partitions: only one new primary, and the old primary must stop.
4. Be able to recover after a complete failure.
5. Handle retried client requests.

Let's check property 1 for primary/backup. Here is an example bad situation:

- put(x, 99) arrives at the primary.
- get(x) immediately follows it, before the primary gets the backups' responses to put(x, 99).
- We said the primary can serve reads without talking to the backups — but it's not safe to return 99!

The answer: either respond with the old value, or block the read until all backups respond to put(x, 99).

Property 2 for primary/backup: the new primary could merge all replicas' last few operations. Or elect as primary the backup that received the highest operation number. And the new primary must start by forcing the backups to agree with it.

Property 3 for primary/backup: how do we prevent a backup from taking over if it is partitioned from the primary, and the primary is still alive? Don't have backups make this decision! Only the CFG can declare a new primary and backups, based on the CFG's opinion of which servers it can reach. But what if the old primary is actually alive, and the CFG just can't talk to it? How do we prevent the old primary from serving requests?

- For updates: the old primary cannot respond to client requests until all replicas in its configuration reply. At least one replica must be part of the new configuration, so replicas must be careful not to reply to an old primary!
- For reads: the primary doesn't have to talk to the backups for reads, so the CFG must grant the primary a lease.

Property 5 for primary/backup: the server does duplicate detection. It keeps a reply table with sent responses; the client clerk stamps each request with a nonce (a unique ID); the server checks whether it has already responded to that nonce. Another solution is to add a version number to put, and store the version number with the key (Lab 2).

## Chain Replication: The Basic Idea

Chain Replication was published at a time when only a few people understood the detailed design of strongly consistent replication. It's been influential, and a fair number of real-world systems build on it.

What primary/backup problems does Chain Replication aim to fix?

1. The primary has to do a lot of work.
2. The primary has to send a lot of network data.
3. Re-synchronization after a primary failure is complex, since backups may differ.

The basic Chain Replication idea is a chain of servers — S1 is the head, S3 is the tail — with a CFG (the "master" in the paper) managing the configuration, and clients talking to the two ends of the chain. There can be more than three replicas:

```
clients --> S1 (head) --> S2 --> S3 (tail)      [CFG = master]
```

- Clients send update requests to the head. The head picks an order (it assigns sequence numbers), updates its local replica, and sends the update to S2. S2 updates its local replica and sends to S3. S3 updates its local replica, and sends the response to the client.
- Updates move along the chain in order: at each server, earlier updates are delivered before later ones.
- Clients send read requests to the tail. The tail reads its local replica and responds to the client.

The benefits:

- The head sends less network data than a primary.
- Client interaction work is split between the head and the tail.

The Question: suppose Chain Replication replied to update requests from the head, as soon as the next chain server said it received the forwarded update, instead of responding from the tail. Explain how that could cause Chain Replication to produce results that are not linearizable.

## Failure Handling

What if the head fails? The CFG (master) is in charge of recovering from failures:

- The CFG tells the 2nd chain server to be the new head, and tells the clients who the new head is.
- Will all the remaining servers still be exact replicas? They will soon! In-order delivery means each server is identical to the one before it, just missing the last few updates. So each server only needs to compare notes with its successor and send those last few updates.
- Some client update requests may be lost, if only the failed head knew about them. Clients won't receive responses, and will eventually re-send to the new head.

What if the tail fails?

- The CFG tells the next-to-last server to be the new tail, and tells the clients, for read requests.
- The next-to-last server is at least as up to date as the old tail was.
- For updates that the new tail received but the old tail didn't, the system won't send responses to clients. Clients will time out and re-send. Section 2 of the paper says clients are responsible for checking whether timed-out operations have actually already been executed (often harder than it sounds).

What if an intermediate server fails?

- The CFG tells the previous and next servers to talk to each other.
- The previous server may have to re-send some updates that it had already sent to the failed server.

Note that servers need to remember updates even after forwarding them, in case a failure requires them to re-send. When can they be freed?

- The tail sends ACKs back up the chain as it receives updates.
- When a server gets an ACK, it can free everything through that operation.

What's the argument that Chain Replication won't reveal an uncommitted update? That is: could a client read a value that then disappears due to a tolerated failure, or get a "yes" response to an update that is missing after a failure?

- Reads come from the tail. The tail only sees an update after every other server has seen it, so after a failure, every server still has that update.
- An update is responded to after it gets to the tail — at which point every server has it.

## Adding a Server and Network Partitions

How do you add a new server ("extend the chain")? You need to do this to restore the replication level after a failure. Again the CFG manages this, and the new server is added at the tail. A slow possibility:

- Tell the old tail to stop processing updates.
- Tell the old tail to send a complete copy of its data to the new tail.
- Tell the old tail to start acting as an intermediate server, forwarding to the new tail.
- Tell the new tail to start acting as the tail.
- Tell the clients about the new tail.

This is slow because we're pausing all updates for minutes or hours. Better is to transfer a snapshot of the state in advance, then freeze the system just long enough to send the last few updates to the new tail, then reconfigure and un-freeze. Perhaps use ZooKeeper's fuzzy snapshot idea.

The partition situation is much as in primary/backup:

- The CFG makes all decisions. It will pick a single new head, and so on, based on its view of server liveness — that is, of the servers in the CFG's own partition.
- The new head is the old 2nd server; it should ignore updates from the old head, to cope with "what if the old head is alive but the CFG thinks it has failed."
- The CFG needs to grant the tail a lease to serve client reads, and must not designate a new tail until the lease has expired.

## Primary/Backup versus Chain Replication

How do primary/backup and chain replication compare?

- Primary/backup may have lower latency (for small requests).
- The chain head has less network load than a primary — important if data items are big, as with GFS.
- The chain splits work between the head and the tail; the primary does it all, and may be more of a bottleneck.
- The chain has a simpler story for which server should take over if the head fails, and for how to ensure the servers get back in sync.

## Chain or Primary/Backup versus Quorum

How do chain (or primary/backup) and quorum systems such as Raft/Paxos/Zab compare?

- Primary/backup can tolerate N-1 of N failures; a quorum tolerates only about N/2.
- Primary/backup is simpler, and maybe faster than a quorum.
- Primary/backup requires a separate CFG; a quorum system is self-contained.
- Primary/backup must wait for reconfiguration after a failure; a quorum keeps going.
- Primary/backup is slow if even one server is slow; a quorum tolerates a temporarily slow minority.
- The primary/backup CFG's server failure detector is hard to tune: any failed server stalls the system, so you want to declare failures quickly! But an over-eager failure detector will waste time copying data to a new server. Quorum systems handle short or unclear failures more gracefully.

For a long time primary/backup (and chain) dominated data replication; Paxos was viewed as too complex and slow for high-performance databases. Recently quorum systems have been gaining ground, due to their good toleration of temporarily slow or flaky replicas.

## Sharding: Laying Out Chains over Servers

What if you have too much data to fit on a single replica group — for example, millions of objects? You need to "shard" the data across many "replica groups":

```
clients --> G1, G2, ..., Gn      [CFG = configuration service]
```

GFS looked like this. A modern system might use ZooKeeper for the CFG, and chain or primary/backup or Raft for the data. How should you lay out the chains on servers in a big sharding setup? That's the subject of the paper's Sections 5.2, 5.3, and 5.4.

Here's a not-so-great chain or primary/backup sharding arrangement: each set of three servers serves a single shard or chain — for example, shard A on S1, S2, S3, and shard B on S4, S5, S6. The problems:

- Some servers will be more loaded than others. The primary in each group will be slow while the others have idle capacity, and in a chain the head and tail will be more loaded than the middle — the under-loaded servers waste money!
- Replacing a failed replica takes a long time! The new server must fetch a whole disk of data over the network from one of the remaining replicas. A terabyte at a gigabit per second takes two hours! And there's a significant risk of the remaining replicas failing before the transfer completes.

A better plan is "rndpar" (Section 5.4 of the paper):

- Split the data into many more shards than servers, so each shard is much smaller than in the previous arrangement.
- Each server is a replica in many shard groups — for example, shard A on S1, S2, S3; shard B on S2, S3, S1; shard C on S3, S1, S2. (This is a regular arrangement, but in general it would be random.)
- For primary/backup, a server is primary in some groups and backup in others. For chain, a server is head in some chains, tail in others, and in the middle of the rest.
- Now the request processing work is likely to be more balanced.

How does rndpar do for repair speed? Suppose one server fails, and it participated in M replica groups, for M shards:

- Instead of designating a single replacement server, choose M replacement servers, a different one for each shard. These are existing servers, which we're giving a new responsibility.
- Now the repair of the M shards can go on in parallel. Instead of taking a few hours, it will take 1/M'th of that time.

How does rndpar do if three random servers fail? As the number of shards on each server increases, it gets more likely that *some* shard had its three replicas on exactly the three random servers that failed. This is not ideal. rndpar gives us fast repair, but it's somewhat undermined by the higher probability that a few failures wipe out all the replicas for some shard (Figure 7).

## The Evaluation Sections: Take-aways

The take-away from the paper's Section 5.1:

- Chain *throughput* is as high as primary/backup's, because it is limited by the head's (primary's) CPU.
- For 0% updates, a chain is limited by the tail alone, and primary/backup by the primary alone.
- For 100% updates, a chain is limited by the head alone, and primary/backup by the primary alone.
- Only in the middle is there a difference, because the chain splits work between the head and the tail.
- BUT this analysis assumes network communication is free; in real life primary/backup has a problem, because the primary must send to all backups.
- BUT write latency is a problem in the real world, since the client is often waiting for the "committed" reply.

The Section 5.2 take-away, assuming 1000s of chains and dozens of servers: split your data over many chains, and the chains over a modest number of servers, so that every server is in many chains — some as head, some as tail, some in the middle. This balances the load of being head and tail versus middle. Figure 5 doesn't seem to say much; maybe just that if you have only 25 clients, there's not much point in having more than about 25 servers.

The Section 5.3 take-away, also assuming 1000s of chains and dozens of servers: repair time is a big deal, since a single server can store so much data that it takes hours to transfer over a single network link. When a *single* server fails, you need to spread responsibility for the data it replicated over *multiple* other servers, to get fast parallel repair.

The Section 5.4 take-away, again assuming 1000s of chains and dozens of servers:

- Best for parallel recovery speed is to have no constraints and use random placement, so that both the sources and the destinations of recovery traffic are spread roughly evenly after a single failure.
- BUT if chains are randomly spread over servers, then *any* combination of three (if chain length is 3) random server failures has a good chance of destroying all the replicas of *some* chain.
- The ring topologies are a compromise: you can't spread recovery load very widely, but a few random server failures are less likely to destroy all of any one chain's replicas.
- For their setup, the speed of reconstruction seems to be more important than simultaneous failures wiping out a chain. However, they assume an MTBF of a single server of 24 hours, which does mean fast repair is crucial when repair can take hours — but 24 hours seems unrealistically short.

## Conclusion

To conclude:

- Chain Replication is one of the clearest descriptions of a ROWA scheme.
- It does a good job of balancing work.
- It has a simple approach to re-syncing replicas after a failure.
- It has been influential: used in EBS, Ceph, Parameter Server, COPS, and FAWN.
- It's one of a number of designs (primary/backup, quorums) with different properties.

## Paper Reading Guide

- Focus on the core protocol in Section 2: clients send updates to the head and reads to the tail; the head orders updates, and the tail responds only after every server has seen an update — that is what keeps reads from revealing uncommitted data.
- Pay attention to the role of the master (configuration server): it detects failures and reconfigures the chain (Section 2.4), and it is the only entity allowed to decide who is head and tail — the data protocol itself relies on this to avoid split brain.
- Read evaluation Sections 5.2–5.4 with the sharding take-aways in mind: many small chains spread over the servers balance head/tail load and let repairs run in parallel; note the trade-off between random placement (fast repair) and the risk that a few failures destroy some chain (Figure 7).
- The FAQ points out that real deployments often combine both approaches: a quorum system (Raft/Paxos/ZooKeeper) plays the configuration server, while chain or primary/backup replicates the data.
