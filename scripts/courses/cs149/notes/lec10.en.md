# Lecture 10: Cache Coherence

> This page is a bilingual study guide written by the HIANA association based on the official CS149 syllabus topics (Kayvon Fatahalian and Kunle Olukotun, Stanford) and the CMU 15-418 lecture slides. Course material © Stanford University and Carnegie Mellon University; this write-up is for non-commercial study within the association only and may not be redistributed.

In a multicore processor every core has its own private cache, so one address may hold several **copies** across caches: the moment core A modifies its copy, core B's turns stale. A **cache coherence protocol** is the mechanism by which all caches agree on "who holds the latest value of each address." This lecture first separates coherence from consistency, then works through classic MSI with bus snooping, MESI's small addition, the directory's motivation at scale, and finally false sharing — the discussion topic of Assignment 4.

## Coherence vs. Consistency: Two Different Things

**Coherence** is per-address discipline: writes must propagate (a later read by another core must see the latest value) and writes must serialize (all cores agree on the order of writes to the same address) — the "one line, one truth" rule, guaranteed by hardware protocol. **Consistency** (memory consistency) is about visibility ordering across addresses: core 0 writes `data` then `flag`; after core 1 sees `flag` change and reads `data`, is the new `data` guaranteed? That depends on the memory model's permitted reorderings — the protagonist of Lecture 11. What does the absence of coherence look like?

```cpp
// core 0
data = 42;              // plain store
flag = 1;               // signalling store
// core 1
while (flag == 0) {}    // spin: a stale flag copy may never update...
use(data);              // ...and data may be read before flag is seen
```

Two failure modes: **writes don't propagate** — the `flag` copy in core 1's cache never updates and the loop spins forever; and **out-of-order visibility** — `flag` arrives but `data` has not yet. The first belongs to coherence, and protocols exist to eliminate it; the second belongs to consistency and needs barriers and memory models — next lecture's story.

## MSI: Three States and Bus Snooping

MSI gives each cache line one of three states: **M (Modified)** — this cache has modified the line, the copy in memory is stale, and this is the machine's **only** valid copy; **S (Shared)** — the line matches memory; other cores may hold copies too; **I (Invalid)** — this cache holds no valid data. The rule in one sentence: **reads may share; writes must be exclusive**.

| State | Meaning | Can write directly? |
| --- | --- | --- |
| M | Modified, exclusive; the copy in memory is stale | Yes |
| S | Clean; possibly shared by other cores | No: invalidate the others first |
| I | No valid copy in this cache | No: fetch the line first |

How does a core know another core touched the line? The classic implementation is **bus snooping**: cache controllers sit on a shared bus and watch every transaction. A read miss places a **BusRd** on the bus, and whoever has the freshest copy supplies it; a write when not already in M places a **BusRdX** (a **BusUpgr** when upgrading from S), and the bus broadcasts the invalidation to every cache — holders drop their copies. The bus is a broadcast medium by construction, so invalidations reach every cache "for free."

## A Two-Core Walk-Through

Let `x` start only in memory, with both P0 and P1 holding invalid (I) copies. Five steps:

| Step | Operation | P0 | P1 | Bus message and result |
| --- | --- | --- | --- | --- |
| 1 | P0 reads x | S | I | BusRd; memory supplies |
| 2 | P1 reads x | S | S | BusRd; memory supplies |
| 3 | P0 writes x | M | I | BusUpgr; P1 invalidated |
| 4 | P1 writes x | I | M | BusRdX; P0 writes back, invalidates |
| 5 | P0 reads x | S | S | BusRd; P1 supplies, downgrades |

Two moments matter. Step 3: P0 is in S and must **upgrade** before writing — invalidating P1, or two S copies would each "improve" themselves into two different latest values. Step 4: P1's write miss forces P0's M copy to surrender the data and invalidate (memory also receives the fresh value via the writeback). Every write is either exclusive or preceded by invalidation — that is how **write propagation + write serialization** are implemented.

## MESI: Adding Exclusive

MSI's pain point: reading a line nobody caches lands in S; writing it afterwards costs a second bus transaction to upgrade to M — the common "read it, then soon modify it" pattern (initialization, tile writes) pays twice. **MESI** adds a fourth state, **E (Exclusive)**: exclusive and clean. On a read miss with no other holders, the line enters E directly; a write in E upgrades **silently** E→M, no bus message at all. What it saves is bus bandwidth — the real currency here.

## From Bus to Directory

Bus snooping's weak spot is **scalability**: every cache transaction is broadcast to all caches. Eight cores manage; at hundreds of cores the snoop traffic drowns every controller, and the shared bus dies first. The **directory** approach goes point-to-point: a central or distributed directory records "which caches hold each line," and invalidations are **sent only to** the holders. The price is directory storage and lookup — coherence messages are no longer free broadcasts — and the reward is a path that scales with core count.

## False Sharing: A War Between Two Innocent Variables

The granularity of coherence is the **cache line** (64 bytes), not the variable. Two cores each increment their own int; if the two ints happen to share one line, every write invalidates the other core's line — the line ping-pongs between the cores and ownership changes hands back and forth. Zero sharing in the logic, a firefight in the hardware: hence **false sharing**.

```cpp
struct alignas(64) PaddedCounter {
  int count;
  char pad[60];        // pad to a full 64-byte line
};
PaddedCounter a;        // core 0 increments a.count
PaddedCounter b;        // core 1 increments b.count: separate lines now
```

Run the numbers: two 4-byte counters share one line; two cores each increment $2^{20}$ times; if ownership flips on every increment, the line migrates about $2 \times 2^{20} = 2^{21}$ times, hauling:

$$
2^{21} \times 64\ \text{B} = 128\ \text{MiB}
$$

while the counters' own data amounts to 8 bytes. The fix is the **alignment + padding** above: give each core's hot variable a line of its own (`alignas(64)` in C++; for arrays, pad to line boundaries or give each thread a full-line slot). Multi-threaded counters and per-thread statistics buckets deserve this reflex — Assignment 4 has you measure this bill by hand.

## Summary

- Coherence governs per-address copies; consistency governs cross-address visibility. Separate them before arguing.
- MSI: reads share, writes go exclusive; snooping broadcasts invalidations to every cache.
- MESI adds E: a read-in exclusive line upgrades silently, saving a bus transaction.
- At hundreds of cores the broadcast bus does not scale; a directory delivers invalidations point-to-point.
- False sharing: different variables on one line ping-pong; alignment and padding are the antidote.

Lecture 11 continues into memory consistency models: coherence gives every address a single truth, but the ordering across addresses still needs rules of its own.
