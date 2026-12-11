# Optional Lecture: Primary/Backup Replication and VMware FT

> This page follows the official MIT 6.5840 materials (© MIT), lightly edited. For internal study use only.

## Background and Motivation

Fault tolerance is the theme running through this whole course: use replication to provide availability despite server and network failures. This lecture covers the classic primary/backup replication scheme, then uses VMware FT — primary/backup replication pushed to its extreme — as the case study that ties everything together.

The failures replication can deal with are "fail-stop" failures:

- a fan stops working, or a CPU overheats and shuts itself down;
- someone trips over the replica's power cord or network cable;
- software notices it is out of disk space and stops.

Hardware defects, software bugs, and human configuration errors are usually not fail-stop: they may be correlated — the same bug may crash all the replicas at once — so replication does not save you, though some of them can be detected (e.g. checksums). As for an earthquake or a city-wide power failure, only physically separated replicas have a chance of surviving.

Replication at least doubles the cost (N replicas means N times the machines and traffic). Whether that is worth it depends on the business.

## Two Replication Approaches

There are two mainstream approaches to building replication:

- State transfer: the primary replica executes the service, and sends the new state to the backups. Simple to build, but the state may be large and slow to transfer over the network.
- Replicated state machine: clients send operations to the primary, which sequences them and forwards them to the backups; all replicas execute all operations. If the start state is the same, the operations are the same, in the same order, and execution is deterministic, then the end state is necessarily the same. Operations are often much smaller than the state, so network traffic is usually less — but this is harder to get right.

VM-FT takes the replicated-state-machine approach, as do our Labs 2/3/4.

Any primary/backup scheme has to answer these big questions:

- What state should be replicated?
- Does the primary have to wait for the backup before proceeding?
- When to cut over to the backup?
- Are anomalies visible at cut-over (e.g. an update the client already got a response for disappears)?
- How do we bring a newly added backup up to speed?

## At What Level to Replicate

To keep two replicas identical, first decide at which level they must agree:

- Application state, e.g. a database's tables. GFS works this way: the primary only sends high-level operations to the backup, which can be efficient; the price is that the application code (the server software) must understand fault tolerance and be willing to forward the operation stream.
- Machine level, i.e. the contents of registers and RAM. The lure here is strong: we can give any existing operating system and server software fault tolerance without modifying it; the cost is that machine-level events (interrupts, DMA, etc.) must be forwarded, and the hypervisor must support sending and receiving that event stream.

VMware FT replicates machine-level state, and is therefore fully transparent: it can run any existing operating system and server software inside the VM, and clients always see just a single server.

## The VMware FT Architecture

First, the vocabulary: hypervisor == monitor == VMM (virtual machine monitor); the "O/S + application" running inside the virtual machine is the guest. The overall system is two physical machines, each running a VM — the primary and the backup — plus a shared disk server and the clients:

```
            clients (network)
                   |
        +----------------+    logging channel     +----------------+
        | primary VM     | ----------------------> | backup VM      |
        | app + O/S      |      (log entries)     | app + O/S      |
        | VM-FT (VMM)    |                        | VM-FT (VMM)    |
        +----------------+                        +----------------+
                   |                                         |
                   +----------> shared disk server <--------+
```

Key points:

- The primary sends all external events (client packets, etc.) to the backup over the "logging channel"; each log entry carries both the event data and its position in the instruction stream.
- Ordinarily the backup's output is suppressed by FT: any output (replies, disk writes) is emitted only by the primary.
- If either side finds it can no longer talk to the other over the logging channel, it "goes live" and serves clients alone; once the primary goes live, it stops sending log entries to the backup.
- Disk: the VMM emulates a local disk interface, but the actual storage lives on a network disk server, which primary and backup treat much like another client. Usually only the primary talks to the disk server (the backup's FT discards the backup's disk writes); once the backup goes live, it takes over disk communication. The shared external disk also makes creating a new backup fast — no need to copy the primary's entire disk.

## The Logging Channel: Deterministic Replay

When must the primary send information to the backup? Any time something happens that is not a deterministic consequence of executing instructions, the two sides can diverge. The sources of divergence FT must handle:

- The vast majority of instructions execute identically on the primary and backup, as long as memory and registers are identical — which holds by induction;
- Inputs from the external world (network packets, for us), which appear as DMA'd data plus an interrupt;
- The timing of interrupts, i.e. where in the instruction stream they land;
- A few non-deterministic instructions, such as reading the current time, the cycle counter, or the processor serial number — the result may differ even with identical state;
- Multi-core races would be trouble too, but VM-FT supports only uniprocessor VMs, so they do not arise here.

Why would divergence be a disaster? Consider the lecture's GFS lease thought experiment: suppose we are replicating the GFS master. A chunkserver must send a "please renew" message before the 60-second lease expires, and the master's notion of time is driven by the clock interrupt. Suppose the renewal request arrives right around the 60-second boundary: on the primary, the clock interrupt happens just after the request, and the primary copy of the master renews the lease with the same chunkserver; on the backup, the clock interrupt happens just before the request, and the backup copy lets the lease expire. Later, the primary fails and the backup takes over: the backup thinks there is no lease, and grants it to a different chunkserver — now two chunkservers hold a lease for the same chunk, and data is at risk.

The conclusion: the backup must see exactly the same events, in the same order, at the same points in the instruction stream. Hence each log entry contains (instruction number, type, data).

### Handling Timer Interrupts

The goal is for the primary and backup to see the interrupt at the same point in the instruction stream:

- Primary: FT fields the timer interrupt, reads the instruction number from the CPU, sends "timer interrupt at instruction X" on the logging channel, then delivers the interrupt to the primary VM and resumes it — this relies on CPU support to interrupt after the X'th instruction;
- Backup: ignores its own timer hardware entirely. FT arranges for the CPU to interrupt at instruction X, and FT then mimics a timer interrupt to the backup VM.

### Handling Network Packet Arrival

Input is the main source of divergence, so it gets the most careful treatment:

- Primary: FT tells the NIC to copy the packet into FT's private "bounce buffer"; once the DMA completes, the NIC interrupts; FT fields the interrupt, pauses the primary, copies the bounce buffer into the primary's memory, simulates a NIC interrupt, and sends the packet data along with the instruction number to the backup.
- Backup: FT gets the data and instruction number from the log stream, arranges for the CPU to interrupt at instruction X, copies the data into the backup's memory, and simulates the NIC interrupt.

Why the bounce buffer? So that the data appears in memory at exactly the same point in execution on both sides — otherwise their memories diverge from that moment on.

### The Backup Must Lag

The backup must lag by at least one log entry. Suppose the primary receives an input after instruction X, but the backup has already executed past X — it can no longer handle the input correctly. So the backup's FT cannot start executing at all until it sees the first log entry; thereafter it executes up to the instruction number in an entry, then waits for the next entry before resuming.

### Handling Non-deterministic Instructions

Some instructions produce different results even with identical state (reading the time, the cycle count, the serial number). On the primary, FT sets up the CPU to interrupt when such an instruction executes; FT executes the instruction itself, records the result, and sends the result along with the instruction number to the backup. On the backup, when replay reaches that entry, FT simply supplies the value the primary got. Even non-deterministic instructions thus stay in lockstep.

## The Output Rule

Both the primary and the backup execute the instructions for output (sending packets), but only the primary's FT actually emits the output; the backup's FT discards it.

The lecture's database example: clients send "increment" requests, and the server increments the stored value and replies with the new value. Starting from 10: both sides execute to 11 and both generate the "11" reply — the primary really sends it, the backup's copy is discarded — the client gets one "11", as expected.

But suppose nothing further constrains things: the primary crashes just after sending the "11" reply, and the log entry carrying that client's request is lost (the primary is dead, so it will not re-send). The backup goes live — with value "10" still in its memory! The next increment request arrives, and the client receives "11" again instead of "12" — the same increment to 11 has been acknowledged twice. Oops.

The fix is the Output Rule (Section 2.2 of the paper): before the primary sends any output, it must wait for the backup to acknowledge all previous log entries. Re-play the crash with the Output Rule in place:

- The crash happens before the primary receives the backup's acknowledgement: the primary cannot yet have replied; the backup may not have seen the request. The client gets no answer and simply re-tries;
- The crash happens after the acknowledgement: the client may already have seen the "11" reply, but the backup is guaranteed to have received the log entry with the request, so after take-over it will definitely increment to 11.

Two common follow-ups. Q: what if the primary crashes just after getting the ACK from the backup, but before emitting the output — does that output never get generated? A: no. The backup keeps executing the log entries it already has, with output still discarded, and only then goes live; the last log entry is the arrival of the client's request, so once live, the backup emits the reply itself. Q: what if the primary crashed after emitting the output — will the backup emit it a second time? A: yes. That is fine for TCP, since receivers ignore duplicate sequence numbers, and fine for disk writes, since the backup writes the same data to the same block number. Duplicate output at cut-over is common in replication systems: clients need to keep enough state to ignore duplicates, or be designed so duplicates are harmless.

The Output Rule is a big deal: it occurs in some form in all replication systems; it is a serious constraint on performance, and an area for application-specific cleverness (e.g. maybe the primary need not wait before replying to a read-only operation). FT has no application-level knowledge, so it must be uniformly conservative.

## Fail-over and Split Brain

Q: does FT cope with network partitions — could it suffer from split brain, i.e. the primary and the backup each think the other is dead, both go live, and the system ends up with two primaries?

A: the disk server breaks the tie. The disk server supports an atomic test-and-set: if the primary or the backup thinks the other is dead, it attempts a test-and-set. If only one is alive, it wins and goes live; if both try, exactly one wins and the loser halts.

Note that the disk server may itself become a single point of failure: if it is down, the service is down. The paper presumably has a replicated disk server in mind.

## Performance and When FT Is Attractive

The paper's Table 1 is impressive: the FT/non-FT ratio shows little slow-down; for logging bandwidth, the MySQL scenario logs about 18 Mbit/s, directly reflecting the disk read rate plus the network input rate. The lecture finds these numbers low, though: applications can read a disk at least 400 megabits per second, so their workloads were not very disk-intensive.

When might FT be attractive? Critical but low-intensity services (e.g. a name server), and services whose software is not convenient to modify. What about high-throughput services? People use application-level replicated state machines, e.g. for databases: the state is just the database itself, not all of memory plus disk; the events are database commands (put or get), not packets and interrupts — coarser-grained synchronization, and much less overhead. GFS and our Labs 2/3 use application-level replication.

## Connections to the Main Course

- Raft in Labs 2/3/4 is an application-level replicated state machine: Raft solves sequencing, persistence, and leader election inside the protocol; VM-FT pushes the determinism requirement down to the CPU instruction level and replaces Raft's log replication with its logging channel. Both arrive at the same shape — a log plus deterministic replay.
- The Output Rule's counterpart in Raft is "reply only after commit": a Raft leader tells the client the result only after the entry has been replicated on a majority — exactly the same logic as "wait for the backup before emitting output".
- Compare with chain replication (Lecture 13): VM-FT is an extreme form of ROWA (Read One Write All) — writes wait for the backup (the Output Rule), reads never involve the backup (the primary answers directly); chain replication concentrates reads at the tail.
- Put the three split-brain answers side by side: VM-FT uses an atomic test-and-set on shared disk, chain replication uses a configuration server (CFG) as the single decider, Raft uses majority voting. Three storage designs, one conclusion: some arbiter that cannot lie is required, and the quorum scheme internalizes the arbiter into the protocol.
- The classic primary/backup versus majority trade-off: primary/backup tolerates N-1 failures but must pause for reconfiguration after any failure; a majority tolerates only about N/2 failures but behaves far more smoothly during failures.

## Paper Reading Guide

- The heart of the paper's description of the FT protocol is the precise statement of the Output Rule: the primary may emit output only after receiving the backup's acknowledgement of the log (the lecture cites Section 2.2).
- Deterministic replay is a serious engineering project: the paper spends considerable space on how non-deterministic events (interrupts, inputs, non-deterministic instructions) are recorded and replayed. When reading the FT paper, the conclusions of that part are what matter.
- The split-brain answer lives in the test-and-set service on shared storage — note that it hands the availability problem to the disk server: when the disk server dies, everything stops.
- The performance section (Table 1) supports the "network is the bottleneck" reading: logging bandwidth is far below disk throughput, so FT's main cost is the latency of waiting, not bandwidth.
- The paper supports only uniprocessor VMs — deterministic replay for multi-core is much harder. Later vSphere 6 FT supports multi-CPU; the pointers at the end of the lecture notes suggest it may have switched to a different technology (though that is not settled).
