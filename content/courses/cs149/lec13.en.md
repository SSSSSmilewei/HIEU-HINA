# Lecture 13: Transactional Memory

> This page is a bilingual study guide written by the HIANA association based on the official CS149 syllabus topics (Kayvon Fatahalian and Kunle Olukotun, Stanford) and the CMU 15-418 lecture slides. Course material © Stanford University and Carnegie Mellon University; this write-up is for non-commercial study within the association only and may not be redistributed.

Locks have two old diseases: they deadlock when acquisition orders disagree, and they compose poorly — to call two individually thread-safe functions atomically in sequence, you must know which locks each takes internally. Transactional memory (TM) imports the database idea into shared memory: pack a sequence of loads and stores into a transaction that either commits as a whole or aborts and retries, while concurrent transactions appear to execute serially. This page is an unofficial association write-up and no substitute for the lectures.

## Transaction Semantics

Code marked atomic satisfies three properties: atomicity — it takes effect entirely or not at all, with no intermediate state visible; isolation — concurrent transactions never see each other's half-done work; retryability — after an abort it re-runs automatically, usually with exponential backoff. TM is optimistic concurrency: don't lock, just run, betting conflicts are rare, and validate everything at commit; if the bet fails, roll back and retry. Database BEGIN/COMMIT/ROLLBACK is the original form of the same idea. Two transactions conflict iff they touch the same address and at least one writes it:

$$
\text{conflict}(T_i, T_j) \iff \exists\, x:\; x \in \bigl(W_i \cap (R_j \cup W_j)\bigr) \cup \bigl(W_j \cap (R_i \cup W_i)\bigr)
$$

Here R and W are the sets of addresses a transaction has read and written. Note that conflict only looks at "which addresses, who writes", never at code structure — which is exactly why transactions compose automatically.

## Hardware TM (Intel TSX)

Hardware can track the read/write sets for you. Intel TSX's RTM instructions reuse the L1 data cache: a transactional load pulls the line in shared state and marks it into the read set, a store upgrades the line to exclusive and marks it into the write set; the xend commit validates on-chip — if no other core has touched those lines, the write set is published atomically; the moment another core interferes (a read-set line invalidated, a write-set line requested elsewhere), or the sets exceed L1 capacity, or a page fault, interrupt, or nesting limit hits, the transaction aborts: register state is restored from the hardware checkpoint, control returns just after xbegin, and the status code carries the abort reason.

```cpp
// requires -mrtm; sketch
int balance[2] = {100, 0};
std::mutex m;

void transfer(int from, int to, int amount) {
  unsigned status = _xbegin();          // begin transaction
  if (status == _XBEGIN_STARTED) {
    balance[from] -= amount;            // plain accesses, no locks
    balance[to]   += amount;
    _xend();                            // commit: atomic publish
  } else {
    std::lock_guard<std::mutex> g(m);   // fallback: real lock
    balance[from] -= amount;
    balance[to]   += amount;
  }
}
```

The key point: TSX is best-effort — aborts can happen at any time (capacity, conflicts, interrupts, even a debugger single-step), so the code must carry a non-transactional fallback path (a mutex above); the transaction is only a fast path.

## Software TM

Pure software works too: each shared object carries a version number or lock word. A transaction records "version + value" into its read set when reading, and buffers writes into a private log (the write set); commit proceeds in two steps — first validate that every version in the read set is unchanged, then publish the logged writes and bump the versions of written objects. Validation and publication coordinate through a global version clock or atomic instructions. The cost is bookkeeping on every access, so STM is slower than raw locks (often 2–10x), in exchange for unbounded capacity, nesting, and hardware independence. Clojure's and Haskell's concurrency primitives follow this recipe.

## Locks vs. Transactional Memory

TM's trump card is composition: two individually thread-safe modules written as transactions drop into the same atomic block and compose atomically, with no need to know each other's internals. Locks cannot do this — composing requires piercing the abstraction to learn the other side's lock discipline, or a deadlock or race ensues. TM also eliminates deadlock by construction (no cycle of held-and-waiting locks) and convoy effects (waiters abort and retry instead of blocking).

But TM is no panacea: a transaction cannot perform non-rollbackable side effects (I/O, system calls, network messages); under heavy contention repeated aborts waste energy or even livelock (backoff required); capacity and nesting are limited (especially in HTM). The sweet spot: low-to-moderate contention, irregular structure, critical sections hard to split by hand — graph algorithms, concurrent containers, in-memory databases. For heavy contention or work that must do I/O, short critical sections with locks remain the right answer.

## Summary

- A transaction = atomicity + isolation + retry; optimistic concurrency: run first, validate at commit, roll back only on conflict.
- Conflict is about addresses: a write set intersecting the other's read-or-write set — independent of code structure, hence automatic composition.
- HTM (TSX) tracks read/write sets in L1 cache state bits — fast, but capacity-limited and abortable at any time, so a lock fallback is mandatory; STM uses version numbers and write logs — slower but general.
- TM's aces are composition and deadlock-freedom; the price is no I/O, retry waste under contention, limited capacity.

The next lecture steps outside shared memory to the bigger picture: why chips grew into "CPU + GPU + fixed-function" shapes, and how domain-specific languages hand performance back to programmers.
