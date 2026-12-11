> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 16 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 16: Concurrency Control: Synchronization (Part 2)

### 16.1 Review: Synchronization and Condition Variables

Last lecture built the intuitive definition of "synchronization": the moment a program reaches a globally determined state (a synchronization point). Between the moment the condition is met and the waiting threads resume, the point creates a happens-before pair — writes "before the condition" become visible to reads "after". Busy waiting is the most primitive form of synchronization: waiting for all threads to finish, or for all signals to arrive, is one line of spinning:

```text
while (!all_threads_done()) ;
```

Condition variables standardize "wait until the condition holds" into a three-line template:

```c
mutex_lock(&lk);
while (!cond) {
    cond_wait(&cv, &lk);
}
mutex_unlock(&lk);
```

The other side calls `cond_broadcast` when the condition may have become true. This idiom is universal, yet it always feels as if something dirty is hiding in the code; this lecture brings a more elegant primitive — and exposes its limits.

### 16.2 From Mutexes to Semaphores

Take any directed acyclic computation graph: an edge u → v means u's computation happens-before v's, so v merely waits for all its predecessors. A marvelous idea: implement synchronization with mutexes. Give each edge e: u → v its own lock; the main thread first confiscates every key (locks each lock once); T_u unlocks e after finishing its work, putting the key back on the table; T_v locks e before starting — it cannot proceed without the key. Release-Acquire semantics implement happens-before for free. Mind you, the program runs fine, but "locking an already-locked lock" is not allowed by the pthread mutex specification — an undefined-behavior hack.

The idea generalizes further: Release is "put a key on the table", Acquire is "take a key from the table" — the key is an entry ticket in everyday life. Then why not allow several keys on the same table? Let the integer counter c be the number of keys on the table: Acquire becomes `while (!(c > 0)); c--;`, and Release becomes `c++;`. Reality is full of such systems: a car enters the parking lot if a spot is free, otherwise it queues; the swimming pool hands out a wristband if one is available, otherwise you wait; diners are seated at an empty table or take a number.

Congratulations — you have just reinvented the semaphore.

### 16.3 The Semaphore API

A semaphore is "a mutex with a counter", the counter set at initialization. It has two operations whose traditional names come from Dutch:

- Acquire, traditionally P (Prolaag, try/decrease/down/wait): `while (!(count > 0)) ; count--;` — take a key, consume a parking spot;
- Release, traditionally V (Verhoog, increase/up/post/signal): `count++;` — put a key back, conjure up a spot.

A mutex plus a condition variable implements both trivially:

```c
void P(sem_t *sem) {  // Acquire
    mutex_lock(&sem->lk);
    while (!(sem->count > 0)) {
        cond_wait(&sem->cv, &sem->lk);
    }
    sem->count--;  // consume one token (signal)
    mutex_unlock(&sem->lk);
}

void V(sem_t *sem) {  // Release
    mutex_lock(&sem->lk);
    sem->count++;  // create one token (signal)
    cond_broadcast(&sem->cv);
    mutex_unlock(&sem->lk);
}
```

The initial count amounts to performing Release count times in advance — the keys laid out on the table, the spots painted in the parking lot. Every P can find a V paired with it (happens-before); whenever a P returns, the existence of a key or a spot was guaranteed.

### 16.4 Typical Uses of Semaphores

The first use implements a mutex: a semaphore initialized to 1 is "a parking lot with a single spot" — a mutex is a special case of a semaphore, and a semaphore generalizes a mutex.

```c
sem_t sem = SEM_INIT(1);

void lock()   { P(&sem); }  // acquire: take the key
void unlock() { V(&sem); }  // release: put the key back
```

The second use implements a one-shot happens-before A → B: initialize s to 0, A does V(s) after finishing, B does P(s) before starting — the normalized version of Section 16.2's mutex trick. It generalizes into the third use: bounding concurrency by n — at most n swimmers in the pool, n spots in the lot, n empty tables in the restaurant. Counting is the expressive power unique to semaphores.

This yields two ways to implement thread join: count per edge — each worker does V(done_t), and the main thread does P(done_1) through P(done_n); or count per node — each worker does V(done), and the main thread performs P(done) n times, collecting all wristbands before closing the pool. Both extend to arbitrary computation graphs: one key per edge, or "in-degree" many keys per node.

### 16.5 The Elegant Producer-Consumer

Semaphores give the producer-consumer problem an exquisitely neat solution:

```c
sem_t empty = SEM_INIT(depth);
sem_t fill  = SEM_INIT(0);

void T_produce() { P(&empty); printf("("); V(&fill); }
void T_consume() { P(&fill);  printf(")"); V(&empty); }
```

The producer takes a ball from the empty pocket, prints, then puts the ball into the fill pocket; the consumer does the opposite. The global invariant is "empty + fill + threads mid-operation = depth": through V → P pairing, taking and putting come in matched pairs, so the buffer neither overflows nor runs dry. Two caveats: produce and consume run in parallel, `printf` is thread-safe, but your own buffer structure still needs mutual exclusion; and the beauty of this code is that the synchronization conditions are expressed exactly by key counts — two conditions, two counters.

### 16.6 The Dining Philosophers Problem

The classic dining philosophers problem was posed by E. W. Dijkstra in 1960: five philosophers (threads) sit around a table, sometimes thinking, sometimes eating; eating requires holding both the left and the right forks.

With condition variables it is not hard: the synchronization condition is "the left fork is available and the right fork is available" — apply the three-line template. This is a "recite the template and you pass" exercise; the official classroom quip is "it will be on the final exam with one hundred percent certainty — this is the passcode". With semaphores it looks equally straightforward: first `P(&sem[lhs])`, then `P(&sem[rhs])`, using semaphores as mutexes. But a trap hides here: if all five philosophers pick up their left forks simultaneously, everyone blocks on the P for the right side and nobody can proceed — a deadlock. Two remedies:

- **Cap the diners**: add one more semaphore initialized to 4; a philosopher must take a key from the table before dining, so at most four sit down. Among any four, at least one can grab both forks, finish, and leave — the circular wait is broken;
- **Lock ordering**: number the forks and always grab the smaller number first — whoever holds the largest-numbered fork can always proceed (the next lecture develops this method).

The first remedy works, but its correctness is not obvious: every concurrency protocol must be argued with great care. That is this lecture's lesson: semaphores are not always elegant — systems need absolutely correct designs, and numeric resources (counts of keys) cannot always express the synchronization condition.

### 16.7 Harder Synchronization Conditions

Consider the enhanced producer-consumer: besides put(x) and get(), there are close() and open() — after closing, put/get must fail or block; open() restores the queue. Condition variables handle it easily: however complex the condition, it is always "a computation over global state"; broadcast, then decide per waiter whether a close is pending. With semaphores it gets messy: in last lecture's exercise of three classes of threads printing character combinations, "after an underscore is printed, either angle bracket may be printed" — an "or" condition a single counter cannot express. It is not impossible — flip a coin after printing to decide whom to wake — but that is no longer elegant.

Implementing condition variables out of semaphores is itself surprisingly tricky — a 2003 report is devoted to exactly this. The natural approach gives the condition variable a "sleep semaphore": wait registers itself, releases the mutex, then P's to sleep; broadcast wakes every registered thread with V. But a subtle problem arises: wakeups can be lost — a thread that registered but has not yet reached P steals a wakeup meant for someone else. Fundamentally, "register and release the lock" and "fall asleep" must be one indivisible atomic operation, which cannot be assembled out of two separate primitives; when the primitive layer cannot solve it, ask the operating system — real implementations rest on futex.

### 16.8 The Cost of Synchronization Primitives

The fix is to introduce a "scheduler thread" — like hiring a waiter to hand out forks in the philosophers problem: a philosopher messages the waiter when it wants to eat, then waits on its own semaphore; the waiter decides, from global state, who may proceed. It looks like an extra layer of forwarding, but "scheduling" itself takes nearly constant time; decompose the tasks well and this layer's performance cost is negligible.

That is the lecture's second thread: synchronization primitives are never free — condition variables are universal but verbose, semaphores are elegant but limited, and subtle implementation traps lie between them. Understanding the synchronization condition itself matters more than memorizing any primitive.

### 16.9 Takeaways

A semaphore generalizes a mutex: swimming-pool wristbands, parking spots, restaurant tables — all synchronize by counting; where the abstraction fits, semaphores yield elegant code. But they are not universal — what truly matters is understanding the synchronization condition itself.

### 16.10 Reading

- Operating Systems: Three Easy Pieces (OSTEP), Chapter 31 (Semaphores);
- The official slides and the recorded lecture are linked from the course item.
