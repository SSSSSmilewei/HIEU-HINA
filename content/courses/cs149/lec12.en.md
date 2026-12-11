# Lecture 12: Locks, Fine-Grained Synchronization, and Lock-Free Programming

> This page is a bilingual study guide written by the HIANA association based on the official CS149 syllabus topics (Kayvon Fatahalian and Kunle Olukotun, Stanford) and the CMU 15-418 lecture slides. Course material © Stanford University and Carnegie Mellon University; this write-up is for non-commercial study within the association only and may not be redistributed.

The previous lecture fixed the "contract" of synchronization: acquiring a lock comes with acquire/release barriers. This lecture drops one level to look at locks themselves: from the simplest spin lock built on an atomic exchange, to the cache-friendly TTAS and the fair ticket lock; then at splitting locks finer — segmented hash tables, per-node linked lists — and finally at lock-free programming that drops locks altogether: the CAS loop, the lock-free stack, and the ABA trap. This page is an unofficial association write-up and no substitute for the lectures.

## Spin Locks: From TAS to TTAS

Mutual exclusion needs an atomic read-modify-write that reads the old value and writes the new one in one step. The simplest is test-and-set (xchg on x86): swap the lock word with 1 and return the old value; an old value of 0 means you won the lock.

```cpp
void lock(std::atomic<int>& l) {
  while (l.exchange(1, std::memory_order_acquire) == 1) { }
}
void unlock(std::atomic<int>& l) {
  l.store(0, std::memory_order_release);
}
```

TAS fails on traffic: exchange is a write, so every spin iteration must grab the lock's cache line into the exclusive state. With N cores waiting on one lock, the coherence network broadcasts N or more invalidations per second — the waiting cores themselves saturate the bus and slow down the lock holder. This is contention amplification.

TTAS (test-and-test-and-set) splits the spin into two phases: first spin on a plain load (every core keeps the line in shared state; reads hit the local cache and generate no coherence traffic), and only when the lock reads 0 issue the real exchange. Traffic collapses; the price is the "thundering herd" at the release instant — all waiters issue an exchange at once, one wins, the rest fail and fall back to load-spinning.

## Backoff and Ticket Locks: Fairness

The herd can be softened with backoff: after a failed exchange, wait a random interval before retrying, growing exponentially with each failure, which staggers the collision window. But waiting too long wastes throughput; the interval must adapt to the contention level — in practice you either tune it or queue as follows.

The ticket lock settles fairness outright: fetch-and-increment hands every contender a monotonically increasing ticket, the release bumps now_serving, and the holder is exactly the thread whose ticket equals now_serving. First-come-first-served, no starvation, no herd (each thread spins on its own ticket); the price is strict FIFO — if the ticket holder gets scheduled off the CPU, the whole queue stalls behind it (the convoy effect).

## Fine-Grained Locking: Splitting One Lock into Many

Big locks are slow because they serialize: all threads queue on the same line. The idea is to shrink the protected region so unrelated data no longer block each other; two canonical patterns:

Lock striping for hash tables: split the buckets into K segments, one lock per segment, and let the key's hash pick the segment. K trades parallelism against overhead: too small and serialization returns; too large and the locks themselves cost memory, while collisions within a segment persist.

Per-node locks for linked lists: insert and delete lock only the one or two adjacent nodes, and traversal advances with hand-over-hand lock coupling. Finer granularity means more parallel work, but every acquire/release is an atomic RMW plus a cache-line transfer, and more locks bring deadlock and maintenance costs. Granularity is a measurement question: measure the contention first, then decide which level to split to.

## Lock-Free Programming: the CAS Loop

You can synchronize without locks; the tool is compare-and-swap: if the current value at an address equals the expected e, replace it with v, otherwise fail and return the current value. One CAS does:

$$
\mathrm{CAS}(a,\,e,\,v) \;=\; \begin{cases} a \gets v & \text{if } *a = e \\ \text{fail} & \text{if } *a \ne e \end{cases}
$$

The standard shape of a lock-free structure is the CAS loop: read the old value, compute the new value locally, commit with CAS; failure means someone got there first — re-read and retry. The progress guarantee of lock-free code is system-wide — at every instant at least one thread makes progress, so the system never deadlocks — but any individual thread may keep failing: lock-free does not promise individual starvation-freedom.

The lock-free stack push is natural: point the new node at the current head, then CAS the head pointer, retrying on failure:

```cpp
struct Node { Node* next; int value; };
std::atomic<Node*> head{nullptr};

void push(int v) {
  Node* n = new Node{nullptr, v};
  Node* old = head.load(std::memory_order_relaxed);
  do {
    n->next = old;
  } while (!head.compare_exchange_strong(old, n,
             std::memory_order_release, std::memory_order_relaxed));
}
```

compare_exchange_strong writes the current head back into old on failure, so the loop naturally re-reads; the memory orders are a direct application of the previous lecture: the success path publishes the new node with release, the failure path needs only relaxed.

## The ABA Problem

Pop is harder than push: head->next must be read before the CAS. The classic accident: T1 reads head = A and A->next = B, then is preempted; meanwhile other threads pop A and B, free them, and push a new node that happens to reuse A's address; T1 wakes and CASes (head, A, B) — the value is unchanged, so it succeeds! But B is long gone, and head now dangles. CAS only compares "values"; the value traveled a circle back to A (A→B→A), and CAS cannot tell that this is not the same A: that is the ABA problem.

Common mitigations: the tagged pointer — pack a version counter with the pointer, bump it on every structural change, and let CAS compare pointer and version together; or hazard pointers — each thread publishes the pointers it is "holding", and the reclaimer waits until every hazard has moved on before actually freeing. Both upgrade "same value" to "untouched".

## Lock-Free Is Not Thought-Free

Lock-free removes lock overhead and some blocking, and charges you a heavier correctness burden: every interleaving must be reasoned about, memory orders weighed case by case, ABA and memory reclamation specially designed, bugs harder to reproduce. Rule of thumb: get it right with coarse locks first, refine granularity only where measured contention hurts, and consider a lock-free rewrite only when the lock itself is the measured bottleneck and the data structure suits it. Performance = correctness + efficiency, and correctness always comes first.

## Summary

- TAS fires a write request on every spin and floods the bus; TTAS spins on loads and exchanges only when the lock looks free — traffic collapses, but the release-instant herd remains.
- Backoff staggers the collision window; the ticket lock queues FIFO by ticket number — fair and starvation-free, but vulnerable to the holder being scheduled out.
- Fine-grained locking splits locks along the data structure (hash-table striping, per-node lists); granularity is a measured trade-off.
- Lock-free replaces locks with CAS loops; the stack push is easy, pop exposes ABA; tagged and hazard pointers are the antidotes.

The next lecture pushes "packaging a sequence of operations" to its extreme: let the hardware probe conflicts for you and commit a whole code region atomically — transactional memory.
