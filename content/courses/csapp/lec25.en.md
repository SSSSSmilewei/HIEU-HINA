> These lecture notes were prepared by the HINA Association based on the official CMU 15-213/18-213 Fall 2015 slides and Computer Systems: A Programmer's Perspective (3rd edition) for bilingual teaching on this site; concepts and worked examples are copyrighted by the original course staff and the textbook authors, and are used for non-commercial learning within our school only.

## Lecture 25: Synchronization: Advanced

The previous lecture used semaphores to solve mutual exclusion, producer-consumer, and readers-writer locks. This lecture switches to more modern tools and tackles three deeper problems: how mutexes (pthread_mutex) and condition variables (pthread_cond) express synchronization intent more clearly; how lock contention eats the gains of parallelism in the case study of parallel summation; and deadlock, thread safety, and testing — the realities every concurrent programmer eventually faces. After this lecture you should be able to read the trio most common in real multithreaded code: lock, wait, signal.

### Mutexes: Making the Intent Explicit

Semaphores are universal, but universality costs ambiguity: seeing P(&s), a reader cannot immediately tell whether this is "enter a critical section" (exclusion), "claim one ticket" (resource counting), or "wait for something to happen" (ordering) — the whole program must be simulated in one's head first. A mutex writes "protection" into the type name:

```c
pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;

pthread_mutex_lock(&lock);     /* acquire the lock */
/* ... critical section: shared data stays consistent ... */
pthread_mutex_unlock(&lock);   /* release it */
```

The discipline matches last lecture's P/V exactly: every thread that may touch the shared data takes the same lock, lock and unlock come in matched pairs, and the critical section is kept short. The difference is semantics: a mutex can express exactly one thing — "accesses to shared state in this region must be exclusive." It is not a counter; it guards, period. Conversely, a semaphore initialized to 1 is a mutex — the mutex is the special case. Prefer mutexes in practice: narrower intent, smaller misuse surface, friendlier to compilers and reviewers alike.

### Condition Variables: Waiting for a Condition

The mutex builds the door, but not the question of whether to wait inside it. Take last lecture's consumer: it holds the lock, peeks, and finds the buffer empty — now what? Sleep holding the lock, and the producer can never enter: deadlock. Release the lock and then sleep, and by the time it wakes and re-acquires, the buffer may be drained again — worse, if the "release" and the "sleep" steps can be separated by an interruption, the wake-up can land before the sleep, and the signal is lost forever. What is needed is one atomic step: release the lock and fall asleep, then wake up already holding it again. That is the condition variable:

```c
pthread_cond_t cond = PTHREAD_COND_INITIALIZER;

pthread_cond_wait(&cond, &mutex);   /* atomically: unlock, sleep, relock on wake */
pthread_cond_signal(&cond);         /* wake one waiter, if any */
pthread_cond_broadcast(&cond);      /* wake all waiters */
```

The two roles each have a fixed idiom. The waiting side: take the lock, check the condition in a while loop, and if it does not hold, call pthread_cond_wait — which atomically unlocks, sleeps, and re-locks before returning when woken; back at the top of the while, re-check before proceeding. The signaling side: take the lock, mutate the state so the condition becomes true, then signal (broadcast if several waiters care), and unlock:

```c
/* the waiting side */
pthread_mutex_lock(&mutex);
while (!condition_holds(&state))
    pthread_cond_wait(&cond, &mutex);
/* condition holds here */
...
pthread_mutex_unlock(&mutex);

/* the signaling side */
pthread_mutex_lock(&mutex);
make_condition_hold(&state);
pthread_cond_signal(&cond);
pthread_mutex_unlock(&mutex);
```

Why must the check be a while rather than an if? Two reasons. First, spurious wake-ups are permitted — implementations may wake a waiter for no reason at all, and operating systems do exactly that. Second, signal means "re-check, please," not "the condition is now true": after a producer signals but before a waiter re-acquires the lock, another consumer may already have taken the item. So the first thing after waking is to go back to the while and re-check, never to assume. This wake-and-recheck semantics is called the Mesa style, and it is what Posix uses.

A word on the two wake-up calls: signal wakes exactly one waiter, fitting "one condition becoming true frees exactly one party" (one item was placed); broadcast wakes every waiter to re-check and take what they need, fitting "one change can make several conditions true at once" (the buffer was flushed, so there are now both items and free slots). Broadcast is safer but costs CPU — everyone woken must fight for the lock once.

When to use a condition variable and when a semaphore? The test is "can the thing waited for be counted?" Waiting for countable tickets — n free slots, k connections — a counting semaphore is the least fuss. Waiting for a predicate — "queue is empty," "result is ready," "queue is full" — a condition variable writes the predicate into the while, making the intent plain. Producer-consumer is correct either way: the semaphore version treats slots and items as tickets; the condition-variable version treats them as predicates, and extends more naturally when new conditions appear (such as "queue is full").

Readers-writer locking also has a condition-variable implementation: while waiting for the writer gate, record "a writer is waiting" in the state, and readers wait on the condition for it to clear — writing last lecture's queueing policy as an explicit predicate, closer to the design and easier to modify.

### A Case Study: Parallel Summation

Summing n numbers is the smallest battlefield on which every parallel technique is tested. Let a be the array, sum a global for the result, and p threads each cover a slice [lo, hi). Version one — the most intuitive — takes the lock once per element:

```c
double sum = 0.0;                 /* shared result */
sem_t mutex;

void *sum_v1(void *arg) {         /* each thread adds its share, element by element */
    long i;
    for (i = lo; i < hi; i++) {
        P(&mutex);                /* lock per element! */
        sum += a[i];
        V(&mutex);
    }
    return NULL;
}
```

It is correct, and outrageously slow: sum += a[i] itself takes nanoseconds, while entering and leaving a lock takes hundreds; worse, p threads all pass serially through the same lock, so the lock becomes a serialization point — lock contention worsens as threads multiply, eight threads on eight cores can run slower than one thread, and the speedup drops below 1.

Version two — block-summing: each thread accumulates its slice into a private local partial (touching no shared memory, taking no lock at all), and when all is done takes the lock once to merge partial into the global sum:

```c
void *sum_v2(void *arg) {         /* each thread sums its slice into a private */
    long i;
    double partial = 0.0;
    for (i = lo; i < hi; i++)
        partial += a[i];          /* no lock: private variable */
    P(&mutex);                    /* lock once at the end */
    sum += partial;
    V(&mutex);
    return NULL;
}
```

Lock operations drop from n to p, contention nearly vanishes, and with one thread per core the speedup approaches linear. Two lessons to keep. First, lock granularity is a trade-off: too coarse (one global lock per element) and contention explodes; too fine (one lock per block of data) and management overhead and error surface rise; measure first, then tune. Second, "nearby variables" in shared memory hide another coupling: even when threads logically write only their own local results, two threads' writes can land on the same cache line and slow each other down — false sharing, which the next lecture takes apart.

### Deadlock

The scene: thread 1 holds lock A and waits for lock B while thread 2 holds lock B and waits for lock A; each is the other's precondition, and both wait forever. Deadlock requires four conditions, all at once:

- Mutual exclusion: a resource can be held by at most one thread.
- Hold-and-wait: a thread holds resources while waiting for new ones.
- No preemption: another thread's lock cannot be forcibly taken; only the holder can release it.
- Circular wait: the "waits-for" edges close into a cycle.

All four must hold, so breaking any one prevents deadlock. The most practical fix breaks circular wait: impose a global order on all locks and have every thread take them in that order (A before B, always A before B) — a cycle can never form; last lecture's "draw the holding and waiting edges and hunt for a cycle" is exactly this rule run in reverse. The classic example is transfers: two threads moving money across account pairs {x, y} agree to "lock accounts in increasing account number order," and the cycle can never close. Next best is avoiding nested locks: never take a second lock inside a critical section. When no static guarantee is possible, fall back to trylock-and-restart: if a trylock fails, release everything and start over from scratch after a pause — the ticket machine at the bank counter is the same idea.

### Thread Safety

A function is thread-safe if and only if it behaves correctly when called concurrently by multiple threads. The root causes of unsafety fall into four classes:

- Reading and writing shared variables without protection — badcnt was one.
- Keeping state across calls (static variables, hidden cursors), where one call influences the next — such functions are non-reentrant.
- Returning a pointer to static memory, giving several threads the same buffer at once.
- Calling any unsafe function of the above kinds.

| Symptom | Example | Way out |
| --- | --- | --- |
| Unprotected shared variable | directly poking globals | lock it, or go thread-local |
| State kept across calls | rand()'s hidden cursor | pass the state explicitly: rand_r(&seed) |
| Static-buffer return value | gethostbyname() | switch to dynamically allocated: getaddrinfo() |
| Calls an unsafe function | your own wrapper | lock around the call, or switch to the safe version |

Reentrancy is stronger than thread safety: a reentrant function references no shared state at all — every value lives on the caller's stack or is passed in explicitly — so it is still correct if interrupted by a signal handler and re-entered. Reentrant implies thread-safe, not vice versa (the locked version is thread-safe, but the lock itself is shared state, so reentrancy is off the table). The practical recipe: when rewriting a library function, turning hidden state into an explicit parameter is the road to reentrancy. One more distinction: malloc and printf are mostly thread-safe in modern implementations (locks inside), but printf remains off-limits inside a signal handler from Lecture 15 — async-signal safety is a separate, stricter standard.

### Testing Concurrent Programs

Concurrency bugs are probabilistic: badcnt may run a thousand times cleanly on your machine and crash on the exam machine or a particular core count. The toolbox:

- Repeated runs: run the same test over and over, in batches; the odds of reproducing a race grow with the number of attempts.
- Stress: more threads, more cores, more task instances at once, forcing the scheduler to produce rare interleavings.
- Changing timing: insert delays, change machines, limit cores, and let "fast-machine-only" bugs surface in slow environments; printf itself changes timing — tracing is fine, but a bug that vanishes when you add a print is not thereby fixed.
- Tools: valgrind --tool=helgrind or the compiler family's ThreadSanitizer (gcc -fsanitize=thread) detect data races dynamically at run time — one command can save a day of log-staring.

### Summary

- A mutex writes "protecting an invariant" into the type name; it is the special case of a semaphore initialized to 1 — prefer it for expressing exclusion.
- pthread_cond_wait atomically "unlocks, sleeps, and re-locks on wake"; conditions must be re-checked in a while — spurious wake-ups and post-signal invalidation are both caught there.
- Semaphores count countable tickets; condition variables express predicates; wake-and-recheck is the Mesa style.
- Parallel summation: per-element locking turns the lock into a serialization point and drives speedup below 1; block-summing into privates plus a final merge is the standard cure; measure before tuning granularity; false sharing waits in the next lecture.
- Deadlock's four conditions: mutual exclusion, hold-and-wait, no preemption, circular wait; break any one — the global lock order is the most practical.
- Thread safety has four problem classes; reentrancy is stronger than thread safety; test by repeated runs, stress, timing changes, and the helgrind/TSan tools.
