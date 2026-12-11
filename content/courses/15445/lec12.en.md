# Lecture 12: Distributed Databases

> These notes were compiled by the HINA Association from the official CMU 15-445 lecture notes (by Andy Pavlo et al.); the English and Chinese versions are aligned paragraph by paragraph. Official notes © the CMU Database Group; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

## Why Distribute at All

A distributed DBMS splits a single logical database across multiple physical resources; the application is usually unaware that its data is spread over different machines. It reuses the techniques and algorithms of single-node DBMSs to support transaction processing and query execution, and adds the question of "how do multiple nodes cooperate" on top. One key design goal is fault tolerance — the failure of one node must not take down the whole system.

Splitting a database across machines is motivated by three things:

- High availability and fault tolerance: data lives on multiple replicas, so the system keeps serving when one machine dies;
- Scalability: a single machine's disk and compute eventually hit a ceiling; scaling out (adding machines) is cheaper and more flexible than scaling up (buying a bigger machine);
- Geographic distribution: placing data close to users cuts access latency and satisfies locality requirements such as data residency.

A close relative that is easy to confuse: the parallel database. The difference lies not in the number of nodes but in the distance between them and the network that connects them:

| | Parallel database | Distributed database |
|---|---|---|
| Node distance | Physically close, usually the same machine room | Potentially far apart, across datacenters and regions |
| Network | High-speed LAN, reliable, low latency | Possibly a public network, slow and unreliable |
| Design assumption | Communication cost is negligible; node crashes and packet loss need no special handling | Node crashes and packet loss must be built into protocol design |

## System Architectures: What Is Shared

A system architecture specifies which shared resources CPUs can access directly; it determines how CPUs coordinate and where they read and write database objects. By "what is shared" there are four:

- shared everything: the single-node DBMS, one machine owning its CPU, memory, and disk;
- shared memory: multiple CPUs access the same address space and the same disk over a fast interconnect;
- shared disk: each node has its own CPU and memory and reads/writes the same logical disk over a network;
- shared nothing: every node owns its own CPU, memory, and disk, communicating only over the network.

The shared-disk architecture is the most common among cloud databases: the execution layer and the storage layer are separated and scale independently — adding storage nodes leaves the execution layer untouched, and adding execution nodes leaves the data layout alone. Each node has its own buffer pool and is stateless: a node crash loses no data, because state lives on the shared disk. The price is that nodes must message each other to stay in sync — memory is private per node, so when one node modifies data, the stale copies cached in other nodes' memory must be invalidated.

Shared nothing used to be considered the "correct" way to build a distributed DBMS: nodes are fully independent, share no resources, and talk only via messages, which can achieve the best performance and efficiency. The downsides: scaling up or down physically moves data, and keeping transaction state consistent across nodes takes coordination. Shared memory rarely shows up in real DBMSs — it is more an operating-system-level capability, and processes sharing one address space tend to interfere with each other.

## Design Issues

Distributed DBMSs pursue data transparency: users should not need to know where data physically lives or how tables are partitioned and replicated; a SQL query that runs on a single node should run unchanged on the distributed system. To get there, the DBMS must answer four questions:

- How does the application find data?
- How are queries executed: push the query to where the data lives, or pool the data where the query runs?
- How is the database divided across resources?
- How does the DBMS ensure correctness?

## Partitioning

A distributed system must divide the database across multiple resources (disks, nodes, processors); NoSQL systems call this sharding. The goal of a partitioning scheme is to maximize single-partition transactions — transactions that touch data on one partition only and need no cross-node coordination; a distributed transaction touches data on multiple partitions and requires expensive, difficult coordination.

The naive scheme is partitioning by table: one table per node. Simple to implement, trivial to route queries to, but it does not scale: joins across tables cross nodes, and skewed access leaves some nodes swamped and others idle.

More common is horizontal partitioning: split a table's tuples into disjoint subsets, choose one or more columns as the partitioning key, and spread the data across nodes so that each holds a roughly equal share of data and load. By contrast, vertical partitioning splits a table's attributes into separate partitions, each of which must also store the information needed to reconstruct the original record.

How to divide by the partitioning key's value? Hash partitioning hashes the key and takes a modulus: the distribution is even, but range queries gain nothing. Range partitioning divides by key intervals: good for range scans, but prone to concentrating hot spots on a single node. Hash partitioning has another pain point: whenever the node count changes (so does the modulus), nearly all data must be reshuffled.

Consistent hashing exists precisely for this problem: place every node somewhere on a logical ring, map each key's hash onto the ring as well, and let the first node found clockwise be responsible for the key. Adding or removing a node affects only its neighbors on the ring, and on average only 1/n of the data moves (with n the number of nodes). A replication factor k means each key is replicated on the k nearest nodes clockwise.

One more pair of notions: physical partitioning — a node is responsible for a set of keys and physically stores them, common in shared-nothing architectures; logical partitioning — a node is responsible for a set of keys while the data actually sits on a shared disk, common in shared-disk architectures.

## Replication

Replication stores the same data on multiple redundant nodes to improve availability. The yardstick of fault tolerance is K-safety: K is the number of replicas per data object that must always be available; once the available replicas drop below K, the DBMS halts and takes itself offline — better to stop than to risk losing data.

Designing replication means answering four questions in order: replica configuration, propagation scheme, propagation timing, and update method.

**Primary-Replica**: each data object designates one primary; all updates go to the primary, which coordinates and propagates changes to the other replicas without needing an atomic commit protocol. Read-only transactions that can tolerate staleness may read replicas directly. When the primary dies, an election picks a new one.

**Multi-Primary**: any replica can accept updates, and replicas must synchronize with each other using an atomic commit protocol. Flexible, but coordination is expensive.

**Chained Replication**: line the replicas up in a chain; updates enter at the head, propagate toward the tail, and count as done only when the tail confirms. Each node is the primary for the data earlier in the chain and a replica for the data later in it, spreading the duties.

On propagation timing, synchronous: the primary waits for all replicas to acknowledge that they have applied the change before acknowledging the client — strong consistency, no data loss, but high commit latency; the traditional DBMS choice. Asynchronous: the primary acknowledges immediately without waiting for replicas — stale reads can occur, an acceptable optimization when some data loss is tolerable, as many NoSQL systems do. There is also the choice between continuous propagation (ship log records as they are generated; what most systems do) and on-commit propagation (send a transaction's log to replicas only once it commits, wasting nothing on aborted transactions, but assuming the log fits in memory).

On update method, active-passive: the transaction executes at one place and the resulting changes (physical bytes or logical SQL) are propagated to replicas — what most systems do; active-active: the transaction executes independently at every replica and the results are reconciled at the end, which requires globally synchronized transaction ordering and is rare.

## Consistency: CAP and PACELC

Synchronous propagation yields strong consistency: once a write completes, every subsequent read returns that write's value or a later one. Asynchronous propagation yields eventual consistency: replicas may temporarily disagree, but as long as no new writes arrive, they converge to the same state.

The CAP theorem (proposed by Eric Brewer and proved at MIT in 2002) says that Consistency, Availability, and Partition Tolerance cannot all be had at once — at most two of the three:

- Consistency: synonymous with linearizability — once a write completes, all future reads must return that write's value or a later write's value;
- Availability: every node that is up can serve requests;
- Partition tolerance: messages between nodes may be lost, and the system must still operate correctly.

In reality partitions will eventually happen, so partition tolerance is essentially mandatory; the real trade-off happens the moment a partition occurs: to keep consistency, refuse updates until a majority of nodes reconnect (the common choice of traditional and NewSQL systems); to keep availability, keep serving and accept temporary inconsistency (the common NoSQL choice).

The PACELC theorem is its modern extension: if there is a partition (P), choose between availability (A) and consistency (C); else (E) — even when the system runs normally without partitions — choose between latency (L) and consistency (C). Intuitively: strong consistency means waiting for replicas synchronously, and waiting is latency; to be fast, you must relax consistency.

## Distributed OLTP: Two-Phase Commit

First separate the two workloads: on-line transaction processing (OLTP) means short read/write transactions with a small footprint and repetitive operations; on-line analytical processing (OLAP) means long-running read-only queries with complex joins and exploratory analysis.

The basic setup of a distributed transaction: an application server faces multiple partitions, one of which is elected the primary node; commit requests go to the primary, which coordinates all participating partitions to decide whether the transaction may commit. Inside each node, single-node machinery — two-phase locking, MVCC, optimistic concurrency control — still guarantees local correctness. This discussion assumes all nodes are well-behaved and under the same administrative domain; if nodes may be malicious, a byzantine fault tolerant protocol (for example, a blockchain) is needed instead.

The core problem when a multi-node transaction finishes is atomic commit: either all participating nodes commit or all abort. There is more than one protocol:

- Two-Phase Commit (2PC): the 1970s;
- Three-Phase Commit: 1983;
- Viewstamped Replication: 1988;
- Paxos: 1989;
- ZAB (ZooKeeper Atomic Broadcast): around 2008;
- Raft: 2013.

They share the same goals: stability (a transaction's decided fate cannot change), consistency (all participants end in the same state, even through failures), and liveness (as long as enough nodes are alive and connected, the protocol can always progress). The classic one is two-phase commit:

Phase one (prepare): the client hands a commit request to the coordinator; the coordinator sends a PREPARE message to every participant, asking "may this transaction commit?" Each participant checks whether the transaction is valid on its side: it answers OK if so, ABORT otherwise.

Phase two (commit): if the coordinator receives OK from everyone, it sends COMMIT to all participants; they commit, answer OK, and the coordinator confirms the commit to the client. If even one participant voted ABORT, the coordinator broadcasts ABORT instead. Everyone commits or no one does — exactly what "atomic" means. The coordinator itself may simultaneously be a participant.

Crash handling: every node records the outcome of each phase in a non-volatile log, and blocks until it can figure out its next move. If the coordinator crashes after PREPARE, participants are stuck in limbo — the safe option is to abort (if a node has not yet voted), or to ask each other whether anyone knows the outcome; if a participant crashes before acknowledging, the coordinator treats it as having voted ABORT.

2PC has two message-saving optimizations: early prepare voting — if the coordinator knows that a query is the last one to be executed at a node, that node returns its prepare vote along with the query result; early acknowledgement after prepare — once every node has voted to commit, the coordinator may tell the client the transaction succeeded before the commit phase finishes. 2PC's soft spot is the coordinator: if it crashes after PREPARE, the whole protocol blocks until it recovers — which is exactly what distributed consensus was invented for.

## Distributed Consensus and a Glimpse of Raft

The consensus problem: get a group of nodes to agree on a decision and record it safely, even if some of the nodes crash. Paxos uses 2F+1 coordinators and makes progress as long as F+1 of them work (2PC is the degenerate case with F=0) — as long as a majority lives, service continues, with no blocking on any particular node's recovery:

$$N = 2F+1, \quad \text{quorum} = F+1$$

The skeleton of Paxos: a proposer proposes an outcome (say, commit or abort), and the acceptors vote on it; an acceptor that has not already voted for a higher logical timestamp answers Agree, otherwise Reject; once a majority of Agrees arrives, the proposer issues Commit; only after a majority of Accepts does the proposer give the client its final answer. Conflicting proposals are retried with exponential backoff. Multi-Paxos elects a single leader who monopolizes proposing for a term, skipping the propose phase; when the leader is lost, the system falls back to full Paxos.

Raft belongs to the same family as Multi-Paxos but was designed for understandability; two intuitions carry most of it:

- leader election: time is divided into terms; a candidate solicits votes from all nodes, and a majority elects it leader for that term; the leader stays in charge through heartbeats, and a missed heartbeat triggers a new election;
- log replication: the leader appends each change to its own log as an entry and ships it to the other nodes in parallel; once an entry has been replicated to a majority, the leader considers it committed and replies to the client. As long as a majority survives, committed entries are never lost.

Intuitively, consensus makes the "commit or abort" decision itself fault-tolerant: the decision is held jointly by a majority, no longer dangling on a single-point coordinator. That is why Paxos and Raft are more common than 2PC in modern systems.

## Distributed OLAP

Back to analytical workloads. Decision support systems (DSS) serve an organization's management, operations, and planning by analyzing historical data in a data warehouse. The typical setup is bifurcated: front-end OLTP databases ingest the outside world, and an ETL (Extract, Transform, Load) step merges them into a universal schema before loading the back-end warehouse. The more modern variant is ELT — load raw data into the OLAP database first, and do the transformation inside it.

Analytical databases are usually modeled with a star schema: at the center sits the fact table, recording the "events" that happen in the application, storing only the minimal unique information per event; the remaining attributes are foreign keys pointing to the surrounding dimension tables, which hold redundant information reused across events. A star schema allows only one level of dimensions, so queries need fewer joins and run faster, but the data is more redundant. A snowflake schema lets dimensions fan out into more levels: less redundancy and less storage, but more joins per query.

Execution models come in two opposite flavors. Push the query to the data: send the query or a fragment of it to the node holding the data, filter and aggregate as much as possible in place, and ship back only the results — minimizing network traffic, as shared-nothing systems prefer. Pull the data to the query: haul the data a query needs over to the node executing it — what shared-disk systems usually do; a filter can also be pushed down to the storage layer so only the needed data travels.

The standard execution style of distributed OLAP is massively parallel processing (MPP): split one query into fragments, let every node run the same plan over its own data shard in parallel, and coalesce the results at the end. Query planning can generate a single global plan and then slice it into per-partition fragments (what most systems do), or rewrite the original query into partition-specific subqueries optimized locally (the SingleStore and Vitess approach).

An OLAP query may run for hours or even days, hence query fault tolerance: many systems simply assume that nodes do not fail mid-execution — one node failure restarts the entire query from scratch; the safer alternative of snapshotting intermediate results is rarely worth the slow disk writes.

How to join in a distributed system depends on how the two tables are partitioned; four scenarios recur:

- one table is replicated at every node while the other is partitioned: every node joins locally and ships results to a coordinating node;
- both tables are partitioned on the join attribute: every node joins locally and the results are coalesced;
- the tables are partitioned on different keys: broadcast the smaller table to all nodes (a broadcast join), reducing to the first scenario;
- neither table is partitioned on the join key: the worst case — reshuffle both tables by the join key (a shuffle join), join locally, and coalesce; if disk space runs out, the query fails.

Semi-joins shrink the transfer further: the result keeps only the left table's columns, the right table is used only for filtering, and network traffic is minimized.

The cloud pushed OLAP another layer forward. A managed DBMS is not significantly modified for the cloud; the vendor simply takes over backup and operations. A cloud-native DBMS is built for the cloud, usually on a shared-disk architecture — Snowflake, BigQuery, Redshift, and SQL Azure are examples. Serverless databases go further: when a tenant goes idle, the DBMS snapshots the buffer pool state to the shared disk and stops computing, so an idle user pays only for storage.

Beyond that lie data lakes: repositories that hold structured, semi-structured, and unstructured data in its raw form, with no predefined schema and no conversion into proprietary formats — fast to ingest, at the price of writing your own transformation pipelines. The lakehouse bridges the two: data stays in the lake's open columnar files (Parquet, ORC, Iceberg), with a layer of table metadata, catalogs, transactional semantics, and query optimization on top — the openness and cheapness of the lake plus the tidiness of the warehouse.

Columnar storage is the foundation of it all. Analytical queries usually touch only a few of a table's columns; columnar storage lets a scan read only the columns it needs, and similar values within a column compress well. Parquet and ORC are the standard compressed columnar file formats, Apache Arrow is the in-memory columnar format, and standalone engines such as Velox and DataFusion run vectorized execution directly over columnar data.

The final trend is the open-source commoditization of OLAP components: system catalogs (HCatalog, AWS Glue), query optimizers (Greenplum Orca, Apache Calcite), file formats (Parquet, ORC, Iceberg), and execution engines (Velox, DataFusion) all exist as independent open-source components — building an analytical engine no longer means reinventing every wheel; assembling the ecosystem is a path too.

## Summary

- Distribution is motivated by fault tolerance and availability, horizontal scalability, and geography; the difference from parallel databases lies in network reliability and node distance;
- four system architectures: shared everything, shared memory, shared disk, shared nothing; cloud databases favor shared disk;
- partition by hash or by range; consistent hashing cuts the migration cost of rescaling to 1/n;
- replication and propagation style determine consistency strength: synchronous for strong consistency, asynchronous for eventual; CAP and PACELC spell out the trade-offs;
- 2PC achieves atomic commit with two rounds of voting, but the coordinator is a single point of weakness; Paxos and Raft use majority consensus to make the decision itself fault-tolerant;
- distributed OLAP: push the query to the data, execute in MPP parallel, build on columnar storage and open file formats, and converge on the lakehouse.
