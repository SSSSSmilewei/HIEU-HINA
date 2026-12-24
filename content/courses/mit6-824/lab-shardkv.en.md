# Official Local Lab 5: Sharded Key/Value Service

> This page follows the official MIT 6.5840 materials (© MIT), lightly edited. For internal study use only.

## Goals and Background

In this lab (numbered Lab 5 on the official lab page: Sharded Key/Value Service) you will build a key/value storage system that "shards," or partitions, its keys over a set of Raft-replicated key/value server groups (the officials call them shardgrps). A shard is a subset of the key/value pairs — for example, all the keys starting with "a" might be one shard, all the keys starting with "b" another. Sharding exists for performance: each shardgrp handles puts and gets for just a few of the shards, and the shardgrps operate in parallel, so total system throughput (puts and gets per unit time) increases in proportion to the number of shardgrps.

The division of labor among the components: the shardgrps store data; clients interact with the service through a clerk (the Put/Get client library); which shard a key belongs to and which group serves each shard — that "configuration" — is stored in the kvsrv you built in Lab 2; an administrator (in this lab, the tester) uses another client, the controller, to add and remove shardgrps and to adjust shard assignments.

The controller's main method is ChangeConfigTo: it takes a new configuration and moves the system from the current configuration to it — moving shards to groups that are joining and away from groups that are leaving. To do so it does two things: it makes RPCs (FreezeShard, InstallShard, and DeleteShard) to the shardgrps, and it updates the configuration stored in kvsrv. The controller is needed because a sharded storage system must be able to shift shards among groups: some groups may become more loaded than others, so shards need to move to balance the load; new groups may be added to increase capacity, and existing groups may be taken offline for repair or retirement.

The officials state the two main challenges of this lab plainly:

- Linearizability during moves: while a shard is moving, some clients might use the old group while others use the new one. You must ensure that at most one group is serving requests for each shard at any one time.
- A controller that dies mid-change: if ChangeConfigTo fails or is partitioned partway through, shards may be stuck "half moved." The tester starts a new controller, and your job is to make the new one finish the reconfiguration the previous controller started.

A few official boundary lines to draw first: "configuration" here means the assignment of shards to groups, not Raft cluster membership changes — the latter is not required; a shardgrp server is a member of only a single group, and the set of servers in a given group never changes; only RPC may be used for interaction among clients and servers — no shared Go variables or files. The lab has four parts: Part A moves shards with no failures; Part B handles a failed controller; Part C supports concurrent controllers; Part D is a free-form extension.

The design follows the same general shape as Flat Datacenter Storage, BigTable, Spanner, FAWN, Apache HBase, Rosebud, Spinnaker, and many others. It re-uses your Lab 2 kvsrv and your rsm and Raft from Labs 3/4 — the same implementations must be shared. The officials also note: late hours may be used for Part A, but not for Parts B–D.

## Architecture

The official skeleton lives in src/shardkv1; here are the components with their responsibilities and key interfaces:

- shardgrp (the shard-group server): each group is a set of servers running what is essentially a replicated rsm+Raft key/value service copied from your Lab 4 kvraft; it serves the shards assigned to it and responds to the three shard-moving RPCs.
- shardkv clerk (the overall client library, shardkv1/client.go): the clients' Put/Get entry point. It computes the shard number with Key2Shard(), queries the current configuration from the controller, finds the server list of the responsible group, and then uses that group's clerk to do the actual read/write.
- kvsrv (the configuration store): exactly your Lab 2 key/value server, used here to store the configuration; a configuration is serialized with ShardConfig's String() before a Put and parsed back with shardcfg.FromString().
- shardctrler (the controller, shardctrler/shardctrler.go): three main methods — InitConfig (store the first configuration), Query (fetch the current configuration), and ChangeConfigTo (migrate to a new configuration); the tester also calls InitController to start or recover a controller.
- shardcfg (the configuration package): a ShardConfig consists of three things — a unique configuration number Num, a mapping from shard number to group number, and a mapping from group number to the list of servers replicating that group.

The configuration number Num is the key to the whole lab: Num increases by one each time, so the bigger the number, the newer the configuration. There will usually be more shards than groups (each group serves more than one shard), so that load can be shifted at a fairly fine granularity.

The data flow of one client Put/Get: the clerk computes the shard number → queries the configuration → GidServers() finds the responsible group → makes a clerk for that group → sends the RPC to the group's leader → the operation commits through rsm/Raft → DoOp() applies it and the result returns.

The data flow of one configuration change (the officials' suggested order): the controller first sends FreezeShard to the source group (freezing the shard and rejecting its Puts) → InstallShard installs the shard's data at the destination group → DeleteShard deletes the frozen copy at the source → finally the new configuration is posted to kvsrv. The benefits of this order: at most one group serves any shard at any moment (linearizability survives); groups never talk to each other directly; shards unaffected by the migration keep serving throughout.

## Implementation Steps

### Part A: Moving shards

- What to do: on a clean network with no dropped messages and no failed servers, make InitConfig, Query, and ChangeConfigTo work end to end, together with the shardgrp and the two levels of clerks — shards actually move between groups.
- What the officials require: InitConfig and Query talk to kvsrv through the Get/Put methods of ShardCtrler.IKVClerk; serialize a configuration with ShardConfig's String() and parse it back with shardcfg.FromString(). The shardgrp server and clerk are copied from your Lab 4 kvraft; the shardkv clerk must handle the ErrMaybe a Put may return (the reply was maybe lost). The first group (shardcfg.Gid1) should initialize itself to own all shards. The FreezeShard, InstallShard, and DeleteShard RPCs must all carry the configuration number Num, and each shardgrp must remember the largest Num it has seen for each shard so that late, reordered, old RPCs are rejected; these three operations must also go through rsm, just like Put and Get. A group should answer a request for a shard it isn't responsible for with ErrWrongGroup, and the clerk must reread the configuration and retry.
- Suggested approach: the officials note you can send an entire map as your state in an RPC request or reply, which keeps the transfer code simple; but if a reply carries a map that is part of the server's state, the RPC system reads it without holding a lock while your server may be modifying it — always send a copy. First pass TestInitQuery5A and TestStaticOneShardGroup5A (no shard movement needed yet), then implement freeze/install/delete to pass JoinBasic and DeleteBasic, then handle groups leaving to pass TestJoinLeaveBasic5A.
- How to check yourself: the whole 5A suite — many groups joining and leaving, restarts from snapshots, serving Gets while some shards are offline, and linearizability while many clients interact with the service as the tester concurrently invokes ChangeConfigTo to rebalance shards.

```
$ cd ~/6.5840/src
$ make RUN="-run 5A" shardkv
```

### Part B: Handling a failed controller

- What to do: the controller is a short-lived command: it moves shards and exits — but it may crash or lose network connectivity partway through. You must make the new controller the tester starts finish the configuration change its predecessor left incomplete.
- What the officials require: the recommended approach keeps two configurations in kvsrv — a current one and a next one. A controller starting a reconfiguration first stores the next configuration; once it completes the reconfiguration, it makes the next one the current one. The tester calls InitController when starting a controller; in that method, first check whether there is a stored next configuration with a higher configuration number than the current one, and if so, complete the shard moves to reconfigure to it.
- Suggested approach: the successor controller will repeat the previous one's FreezeShard, InstallShard, and DeleteShard RPCs — that is fine: the Num-based rejection from Part A naturally discards the duplicates. That is the payoff of invariant design: don't patch "exactly once," let the Num fence do the work.
- How to check yourself: pass the 5B tests (join/leave while a shardgrp is down, and controller recovery).

```
$ cd ~/6.5840/src
$ make RUN="-run 5B" shardkv
```

### Part C: Concurrent configuration changes

- What to do: allow several controllers to exist concurrently. An old one may crash or be partitioned, and the tester immediately starts a new one; old and new may send RPCs to the shardgrps and kvsrv at the same time, and none may step on another.
- What the officials require: most of this is already solved by the Num fence — if several controllers pick up the same work and repeat RPCs, the shardgrps ignore the duplicates. The remaining hard case is that only one controller may update the next configuration: the tester runs several controllers concurrently, each reads the current configuration, computes a new one, and calls ChangeConfigTo with the same Num; you must ensure only one wins. The officials' hint: use the version number of a key and versioned Puts so that only the first controller to write the next configuration succeeds and the other invocations return without doing anything.
- Suggested approach: carry over the Part B recovery: a new controller first performs the Part B recovery, then handles its own change. The officials state explicitly that if all your updates are properly fenced with the Num checks from Part B, a partitioned old controller cannot interfere with the new one, and the Partition tests need no extra code.
- How to check yourself: pass the concurrent-controller tests and the Partition suite (including the leased-leadership stress runs), then re-run 5A/5B to make sure nothing broke.

```
$ cd ~/6.5840/src
$ make RUN="-run TestConcurrentReliable5C" shardkv
$ make RUN="-run Partition" shardkv
```

### Part D: Extend your solution

- What to do: extend your solution in any way you like, write your own tests for whatever extension you choose, and describe the extension in a paragraph in a file extension.md to upload.
- Easier directions the officials suggest: store the configuration in your kvraft instead of kvsrv (change the tester accordingly) and check that the controller can query and update the configuration while one kvraft peer is down; implement exactly-once semantics for Put/Get in kvsrv/kvraft (see the dropped-messages part of last year's lab); add a Range function to kvsrv returning all keys between low and high — the lazy way iterates the whole map, the better way uses a range-search structure (e.g., a B-tree), with a test the lazy solution fails but the better one passes.
- Harder, open-ended directions: let the kvraft leader serve Gets without going through rsm — the read-only optimization at the end of Raft paper Section 8, including leases — with tests showing the optimization uses fewer RPCs and that term switches become slower because a new leader must wait for the lease to expire; add transactions to kvraft so several Puts and Gets happen atomically (see etcd's transaction interface; transactions subsume versioned Puts); add transactions to shardkv across shards — that means two-phase commit and two-phase locking.
- The officials' suggestion: for the harder, open-ended extensions, feel free to partner up with another student. Part D is not mandatory — attempt it as you see fit.

## Local Testing

The shardkv test commands are likewise wrapped in make targets, which internally run go test -timeout 15m -v -race with a -run filter; since the 5 tests can run for minutes at a time, the officials raised the timeout to 15 minutes — if you run go test yourself, bring that flag along, or the default 10 minutes will cut you off.

- Reading the output: as in Lab 4, after Passed come the real time, #peers (the groups in the configuration), #RPCs, and #Ops.
- Pre-submission check: the officials ask you to re-run all three make targets — Lab 3 (Raft), Lab 4 (kvraft), and Lab 5 (shardkv) must pass together.
- The grading system re-runs the Lab 3A–D and Lab 4A–C tests in addition to the 5C tests: breaking an earlier lab fails the submission too.
- Run the concurrency and partition tests repeatedly: the officials' "reliably pass" requirement runs through every part.

```
$ make raft1
$ make kvraft1
$ make shardkv
```

## Common Pitfalls

- Old RPCs arriving late and out of order: the network delays and reorders; without fencing, a moved shard can be "moved back." FreezeShard, InstallShard, and DeleteShard must carry Num, each shardgrp remembers the largest Num it has seen per shard, and anything smaller is rejected.
- Incomplete ErrWrongGroup handling: the configuration just changed, and the clerk still holds the old one while asking the old group. The group returns ErrWrongGroup; the clerk must reread the configuration and retry with the new group — never surface the error straight to the user.
- Stuffing the live map into a reply: the RPC system reads the map to send the reply without holding a lock, while the server may be modifying it at the same time — a race. The fix is to put a copy of the map in the reply.
- Bypassing rsm for management ops: FreezeShard/InstallShard/DeleteShard look like "admin commands," but the officials say they must be submitted through rsm and replicated like Put and Get, or the replicas' states fork.
- Stopping service during a migration: a correct implementation must keep serving the shards unaffected by the ongoing configuration change; rejecting all reads and writes at every config change fails the tests immediately.
- Concurrent controllers stepping on each other: two controllers each write their own computed "next" for the same Num. Use kvsrv's key version numbers and versioned Puts to elect a single winner, with the losers returning quietly.
- Forgetting the predecessor's work: if InitController doesn't check for an interrupted reconfiguration, the half-finished change rots there forever and the system stops making progress.
- Tempted to modify Raft: this lab can be completed without touching Raft code; if you really must, re-run the full Lab 3 and Lab 4 suites after every change — the grading system will do the same.
