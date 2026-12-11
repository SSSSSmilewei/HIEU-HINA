> This page was written by the HINA Association based on the official CMU 15-213 lab handouts (csapp.cs.cmu.edu/3e/labs.html) for bilingual teaching on our platform; the labs belong to and are copyrighted by the original course staff, and are used only for non-commercial learning within our school.

## Lab Notes: Mutexes and Condition Variables

In every lab before this one, your program did one thing at a time. The Concurrency Lab opens the last door: multiple threads of execution running simultaneously in one address space, sharing the same variables. Sharing cuts both ways—communication is free, but 'two threads touching the same money at once' invites a race condition: answers flip between right and wrong, and the bug refuses to reproduce. This lab drills the two fundamental synchronization tools on two classic problems: the mutex protecting critical sections, and the condition variable coordinating 'wait until the condition holds'. It accompanies Lectures 23–25 (concurrency and synchronization).

Short as the specs are, this lab is the hardest-to-debug of the six judged ones—concurrency bugs leave no crime scene. On-site judging merges both synchronization primitives into a single problem (`bank-queue`, editing `bank.c`): a multithreaded bank—4 accounts (1000 initial balance each) and 8 worker threads running 10,000 deterministic fixed transfers each, with locking protecting the 'read both balances, then write' critical section so every final account balance comes out exact; and a bounded-buffer producer-consumer—capacity 8, 1 producer pushing 1..1000 and 3 consumers draining until `queue_close()` (one mutex plus two condition variables getting 'wait when full, wait when empty, broadcast on close' right), verified against `sum=500500` and `count=1000`. You edit and submit online; the driver `test_bank_hiana.c` spawns real pthread threads, runs the deterministic sequences, and byte-compares the final balances and queue totals. This page covers the specs of both parts, the correct synchronization patterns (as pseudocode), the judging criteria, and the pitfalls.

Why teach concurrency with threads rather than processes? Because threads put 'sharing' front and center: processes are isolated by nature, and even a bug must cross several layers to hurt another; threads share everything, and one interleaving is a real-money accounting error. The lab deliberately picks two problems whose invariants are visible at a glance—the account total and the message order—so your attention stays entirely on synchronization itself, not on business logic.

### 1. Threads and Locks: A Three-Minute Kit

Before typing, load the minimal pthread kit into your head. Threads are created by `pthread_create` (entry function, one argument) and reaped by `pthread_join` (wait for the end, take the return value); unlike processes, threads share all globals and the heap—only their stacks are private—which is the root of 'sharing'. Three calls run the mutex: initialize (with `pthread_mutex_init` or the static `PTHREAD_MUTEX_INITIALIZER`), `pthread_mutex_lock` to enter the critical section, `pthread_mutex_unlock` to leave. A lock guarantees 'at most one holder at a time'; blocked threads queue and sleep without burning CPU—precisely what sets it apart from busy waiting.

The condition variable is the second tool, built for the problem of 'waiting while holding a lock': `pthread_cond_wait(cv, mutex)` does three things in one breath—release the lock, sleep, and upon waking re-acquire the lock before returning; `pthread_cond_signal` wakes one waiter, `pthread_cond_broadcast` wakes all. There is exactly one rule, and it is the most broken one: a condition-variable wait must sit inside a `while` loop, never an `if`—Section 5 explains why. Mind the order as well: lock first, check the condition, then `wait`—`wait` must be entered while holding the lock.

### 2. Problem One: The Multithreaded Bank

Spec: implement `bank_init(n)`, `bank_transfer(from, to, amount)`, and `bank_balance(a)` in `bank.c`. The on-site judge creates 4 accounts (each initialized to 1000) and spawns 8 worker threads that each execute 10,000 deterministic fixed transfers (`from != to`). The correct semantics of a transfer: read both current balances, subtract from the payer, add to the payee, write back—these steps must be atomic with respect to other threads, or a 'read-then-write with an interloper' mints or burns money out of thin air. The hard acceptance criterion: after all threads finish, all four final account balances must match the sequential simulation exactly (preserving the total of 4000 without losing a single update; individual balances may go negative, and overdraft checks are not required).

What is the critical section? Exactly the span 'read both balances → decide → subtract → write'. Lock granularity has two designs: one global lock (simplest—every transfer mutually excludes every other; the total is guaranteed invariant, at the price of zero concurrency), or one lock per account (real concurrency, but a transfer must hold two locks at once—and they must be acquired in a fixed order, or thread A holding account 1 waits for 2 while thread B holds 2 waits for 1: the textbook deadlock). The judge accepts both; the recommended route is a global lock for correctness first, then per-account locks to taste real concurrency.

```c
/* per-account locks, fixed order by account index (lo < hi) */
a = min(from, to);
b = max(from, to);
pthread_mutex_lock(&acct_lock[a]);
pthread_mutex_lock(&acct_lock[b]);
/* critical section: read both balances, then subtract/add/write */
pthread_mutex_unlock(&acct_lock[b]);
pthread_mutex_unlock(&acct_lock[a]);
```

Beyond ordered locking, one more correctness detail: if `from` ever equals `to` in a per-account locking design, locking the same mutex twice will self-deadlock, so guard with `if (from == to) return;`. The full picture of the bank part: the driver initializes accounts and locks, spawns 8 workers running the deterministic transfer sequence, `join`s all of them, and prints the four final balances for byte-exact comparison—writing the invariant check as code is part of a concurrency programmer's hygiene.

Summarize the bank from another angle: think of it as 'maintaining an invariant'—at any instant, seen from any thread, the total of all accounts equals the initial total. Locking is not about 'protecting variables' but about protecting an invariant from being shredded by interleaved execution. With this habit formed, the first act of writing any concurrent program is to write down the invariant, then ask: which combinations of reads and writes could break it, temporarily or permanently? The lock boundaries draw themselves; the two invariants of this lab are 'the total is constant' and 'the taken sequence equals the put sequence'.

### 3. Anatomy of a Race: How Money Vanishes

With no locking, what happens when 'transfer 30 from A to B' interleaves with 'transfer 50 from A to C'? Lay the steps out (A starts with 100):

| Time | Thread 1 (pay B 30) | Thread 2 (pay C 50) | A's actual value |
| --- | --- | --- | --- |
| t1 | reads A's balance = 100 |  | 100 |
| t2 |  | reads A's balance = 100 | 100 |
| t3 | computes A = 100 - 30 |  | 100 |
| t4 |  | computes A = 100 - 50 | 100 |
| t5 | writes A = 70 |  | 70 |
| t6 |  | writes A = 50 | 50 |

The ending: A was debited twice but only lost money once—thread 1's write is overwritten at step t6, the classic lost update. The frightening part is that the interleaving is decided by the OS scheduler at random: run all of thread 1 first and everything is fine; so the unlocked version is 'sometimes right, sometimes wrong', and 'sometimes right' is precisely the most sinister camouflage of a concurrency bug. The mutex's remedy squeezes t1 through t6 into one indivisible chunk—the three steps inside the critical section expose only 'before' and 'after' states to the outside. Keep this table in your head: for any future 'the total is off' bug, replay the possible interleavings against it first—nine times out of ten you will spot the unlocked step immediately.

### 4. Problem Two: The Bounded-Buffer Producer-Consumer

Spec: a fixed ring buffer of $N$ slots connects producer threads to consumer threads; when the buffer is full the producer must wait, when empty the consumer must wait; the judge checks that the taken-out message sequence matches the put-in sequence plus both sides' counts. The correct arsenal is one mutex plus two condition variables: the lock guards the buffer's indices and data, `not_full` is where producers wait for a slot, `not_empty` is where consumers wait for goods. The producer's canonical posture:

```c
pthread_mutex_lock(&mutex);
while (count == N)                     /* buffer full: wait for a slot */
    pthread_cond_wait(&not_full, &mutex);
buffer[(in++) % N] = item;
count++;
pthread_cond_signal(&not_empty);        /* wake a consumer, if any */
pthread_mutex_unlock(&mutex);
```

The consumer mirrors it: lock, `while (count == 0)` wait on `not_empty`, take an item, decrement, `signal(&not_full)`, unlock—the code block follows. The symmetry makes the pattern easy to remember: wait for your own condition, fulfill the other side's.

```c
pthread_mutex_lock(&mutex);
while (count == 0)                     /* buffer empty: wait for goods */
    pthread_cond_wait(&not_empty, &mutex);
item = buffer[(out++) % N];
count--;
pthread_cond_signal(&not_full);         /* wake a producer, if any */
pthread_mutex_unlock(&mutex);
```

### 5. Why `while`, Not `if`

This is the most important question of the lab. First layer: spurious wakeups—`pthread_cond_wait` may wake with no `signal` at all, and POSIX explicitly permits it; it is a reality of the underlying machinery (signal interruptions, races among waiters) that defensive code must assume. Second layer: between 'woken' and 'the lock is back in your hands' lies a window—another thread waiting on the same condition may have snatched the goods or filled the slot first; the condition need not hold when you wake. So after waking you must re-check the condition and go back to sleep if it fails—a `while` is exactly the 'check before sleeping, re-check after waking' shape. An `if` version often survives low pressure and collapses the moment the judge's high-pressure script runs—that is precisely how insidious concurrency bugs are.

The other property to internalize: 'release the lock, then sleep' inside `pthread_cond_wait` is atomic—if it were not, a `signal` slipping by between the two steps would be missed and you would sleep forever; that is why waiting must take the lock first and then enter `wait`, letting the library fuse release and suspend internally. The contrapositive matters equally: never 'wait for a condition' while holding the lock via `sleep` or busy-spinning—called sleeping with the lock held: nobody else can get in, the condition can never become true, and you wait forever. As an aside: the bounded buffer can also be built with semaphores—two counting semaphores (`slots`, `items`) plus two binary ones for mutual exclusion is the textbook's other equivalent route; its signature pitfalls are exactly sleeping-on-a-semaphore and misordering. The judge accepts both routes, but condition variables are this page's main line and Lecture 25's protagonist.

### 6. On-Site Judging

The driver `test_bank_hiana.c` verifies both the bank and the bounded queue together in the single `bank-queue` problem (1 public test case, exact stdout comparison):

- Bank part: 8 threads run 10,000 deterministic fixed transfers each across 4 accounts; the final four balances are printed (summing to 4000), and any lost update causes a mismatch.
- Producer-consumer part: 1 producer pushes 1..1000 into a capacity-8 queue and calls `queue_close()`, while 3 consumers drain items until `-1` is returned; the driver verifies `sum=500500` and `count=1000`, so dropped items, duplicates, or hanging consumers fail.
- Time limits: busy waiting cannot save you—spinning, deadlocks, or forgetting to broadcast on `queue_close()` will trigger the 8-second timeout and fail.

The output immediately points to the failure class: a wrong `bank ...` line means the critical section did not wrap the full read-modify-write sequence; a wrong `queue sum=... count=...` line means a synchronization bug (`if` instead of `while`, unlocked index update); a timeout usually points to deadlock, sleeping while holding a lock, or forgetting `pthread_cond_broadcast` in `queue_close()`. Attribute the failure class first, then come back to this page to cross-check.

### 7. Common Pitfalls

- The critical section covers only the writes and forgets the reads: two threads read the same stale balance, transfer independently, and the total drifts into thin air.
- Returning early after `pthread_mutex_lock` (say, an insufficient-balance branch) without `unlock`—one hit and it is deadlock forever after.
- Two locks with no fixed order: A locks from then to, B locks to then from—occasional deadlock that almost never reproduces.
- Writing the wait as 'unlock first, then `pthread_cond_wait`' as two steps—missing the signal in between, sleeping forever; `wait` releases the lock itself, never do it by hand.
- Waiting with `if` instead of `while`: both spurious wakeups and 'woke too late for the condition' go untreated.
- Signaling and waiting on one shared condition variable: intending 'not full' and 'not empty' separately but waking each other—spinning or sleeping; two conditions need two variables.
- Not excluding `from == to` in the bank: transferring to yourself interleaves subtract-then-add on one account and corrupts the books.
- The main thread exiting right after `pthread_create`s: the process dies and takes every thread with it mid-script; you must `join`.
- Signaling too early outside the lock: signal before the item is in the buffer and the woken party takes air—keep the order 'mutate state, signal, unlock' (signaling under the lock is safe; for simplicity, do exactly that).
- In the bank, checking legality outside the critical section: the check read stale balances while the write used fresh arithmetic—check and write must sit under the same lock acquisition.
- Forgetting the modulo on ring-buffer indices (or using the wrong variable for it): writes cross the boundary and stomp foreign memory, a slow and sneaky failure.
- Locking an uninitialized mutex: the all-zero default happens to work on most Linux implementations, letting the bug survive until the day you switch machines—initialize properly.

### 8. Self-Check Checklist

- Bank problem: the global-lock version passes first with the total exact to the cent; then the per-account version with ordered locking stays stable across rounds.
- Producer-consumer: passes all three pressures—fast producer slow consumer, fast consumer slow producer, and evenly matched—with message order and counts that survive reconciliation.
- Every `cond_wait` sits in a `while`; every early-exit path releases the lock; every double acquisition follows a fixed order.
- You can draw the bounded buffer's full state machine without notes: in each state—full, empty, partial—who may proceed, who waits, who wakes whom.
- Twenty local runs agree; then one more pass under the judge's scripts.
- For every pitfall listed above, you can point to the corresponding line in your own code.
- In the bank, check and write happen under one lock acquisition; in the buffer, the order 'insert data, then signal' is fixed.
- The main thread's `join` precedes all output and assertions; on assertion failure you print enough intermediate state to locate the bug.

The official course distills this lab's spirit into one sentence: shared mutable state must be guarded by invariants, and every primitive guarding it has its own protocol—the mutex's protocol is 'always in pairs', the condition variable's protocol is 'while plus the same lock'. Weld the two protocols into muscle memory, and the rest of Lectures 23–25 (read-write locks, semaphores, parallel summation, deadlock theory) is just variations on these two primitives. Extensions worth trying later: upgrade the bank's per-account locks to a sharded lock table by hash, or swap the bounded buffer for a lock-free queue—both will make you feel the weight of these two basic tools all over again. The official writeup and the Lecture 23-25 slides are in this lab item's resources.
