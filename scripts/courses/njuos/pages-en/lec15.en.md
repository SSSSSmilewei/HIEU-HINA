> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 15 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 15: Concurrency Control: Synchronization (I)

### 15.1 From Mutual Exclusion to Synchronization

Last lecture's mutual exclusion achieved "not concurrent": either A → B or B → A will do; but it provides no deterministic mechanism — what we want is "only A → B". Direct evidence: we still cannot implement join() — main may continue only after every thread has finished. Threads are asynchronous by nature, each minding its own business: order the takeout and forget about it; the delivery notification will come. Synchronization is exactly the study of this: "two or more quantities varying over time keep a definite relative relation as they vary". Synchronous motors lock by magnetics, synchronous circuits by clock signals, classes by the wall clock reading 10:10; clock synchronization can rest on celestial cycles (good enough for humans) or on atomic vibrations (high precision); and by the way, the much-hated daylight saving time was once practiced in China too — wind the clock one hour and every "relative relation" wobbles.

Written as code, three everyday things share one shape:

```c
// a synchronous circuit: state moves on the clock edge
while (!posedge(clk)) ;            // await posedge(clk)
ff_out = ff_in;

// thread join: wait until every thread has finished
spawn(T_1); spawn(T_2); /* ... */
while (!all_threads_done()) ;     // await all_threads_done()

// "see you at the gate, 23:59:59, don't be late"
study_until(23, 50, 00); goto("gate");
while (!friend_arrived()) ;       // await friend_arrived()
```

What they share is the "handshake": wait until some condition happens, then continue and fork again; if the condition has not happened yet, some operation is guaranteed to make it happen. The moment of the handshake is a global synchronization point: the clock edge arrives, the last thread finishes, the late friend shows up — reaching the sync point establishes a happens-before relation and returns the world to a globally comprehensible state. Humans are acutely sensitive to "being out of sync": a skew of tens of milliseconds is perceivable, yet on a computer's timescale that is already hundreds of millions of instructions — synchronization must be an explicit mechanism, never "close enough by timing". Having every musician wait for the conductor's beat before playing one measure is the musical edition of this model — the course ships an "orchestra synchronization" demo for exactly that.

### 15.2 Condition Variables: What If We'd Rather Not Spin

The straightforward way to wait for a condition is spinning: take the lock, check, release, repeat. But spinning burns processors for nothing — every thread waiting for the condition is idling in a loop. So let the operating system provide the API: condition variables. cond_wait(&cv, &lk) does two things in one indivisible moment: release the lock and go to sleep; sleepers are woken by cond_signal(&cv) (wake one) or cond_broadcast(&cv) (wake all). Thus the universal template of this course:

```c
mutex_lock(&lk);
while (!check_condition()) {   // cond can be any computation
    cond_wait(&cv, &lk);       // release lk and sleep; reacquire on wake
}
assert(check_condition());     // now the condition holds and we hold lk
mutex_unlock(&lk);
```

Why while and not if: by the time you are woken, the condition may already be false again — another thread may have snatched the resource first; POSIX also explicitly permits spurious wakeups, waking you "for no reason". So the first thing after waking is to re-check the condition and go back to sleep if it fails: the while loop is the insurance of correctness. Choosing between signal and broadcast:

| Aspect | cond_signal | cond_broadcast |
| --- | --- | --- |
| Who wakes | one waiter | all waiters |
| Fits | a single kind of waiters | several kinds sharing one condition variable |

When several kinds of waiters share one condition variable, signal may wake the one that should not proceed while the one that should is still asleep — the while loop saves correctness, but the rightful waiter may never get its turn; the safe choice is broadcast.

### 15.3 Producer–Consumer

The classic producer–consumer problem: producers and consumers share a buffer — put if there is space, otherwise wait; take if there is data, otherwise wait; and producing one object must happen-before consuming it. The lecture's claim: 99% of practical concurrency problems can be modeled as producer–consumer (the scheduler–worker pattern is its incarnation). Start with the toy version: the producer prints "(", the consumer prints ")", and the sequence must stay well formed with nesting depth at most n (with n = 3, ((())()) is fine; (())) and (((()))) are not). Figure out the conditions — depth d < n permits producing, d > 0 permits consuming — then copy the template:

```c
void T_producer() {
    mutex_lock(&lk);
    while (!(depth < n)) {      // no space: wait
        cond_wait(&cv, &lk);
    }
    assert(depth < n);          // the condition holds and we hold lk
    depth++;
    printf("(");                // put the object into the buffer
    cond_broadcast(&cv);        // wake everyone who can now proceed
    mutex_unlock(&lk);
}
```

The consumer is symmetric: wait for depth > 0, print the closing parenthesis, decrement depth, broadcast. Note the producer deliberately ends with broadcast instead of signal: among the waiters sit both producers and consumers; if signal wakes another producer waiting for space, the consumer that should run is still asleep — the pitfall the lecture flags lands exactly here. Template plus a clearly stated condition, and this lab (like the vast majority of synchronization problems) is solved.

### 15.4 The Universal Synchronization Method: Lock + while + Condition Variable

Generalize the recipe and you get the "universal synchronization method": first, figure out what the condition is; second, cond_wait while it does not hold; third, after modifying shared state that may make it hold, broadcast. The synchronous circuit, thread join, the date at the gate, the orchestra conductor — all the same template:

```c
// Thread 1: the "producer" side -- make progress
mutex_lock(&lk);
// modify shared state that may make sync_cond() true
cond_broadcast(&cv);    // wake up the waiting threads
mutex_unlock(&lk);

// Thread 2: the "consumer" side -- wait for the condition
mutex_lock(&lk);
while (!sync_cond()) {  // not yet: sleep and re-check
    cond_wait(&cv, &lk);
}
// ... continue: the condition holds and we hold lk
mutex_unlock(&lk);
```

Even "strange" synchronization conditions yield to it: three kinds of threads spin forever printing <, >, and _ respectively; synchronize them so the screen always shows combinations of <><_ and ><>_. With condition variables you answer exactly one question — what are the conditions for printing <, >, and _; record "what has been printed so far" as state, the conditions become predicates over that state, and the template applies verbatim.

### 15.5 Computation Graphs: Generalizing the Condition

Any computation can be drawn as a directed acyclic computation graph G(V, E): nodes are tasks, and an edge (u, v) means v's computation uses the value u produces — every edge is a happens-before relation: when v starts, it must observe all of u's writes to shared memory. Backpropagation of neural networks (PyTorch autograd), GNU Make's dependency graph, parallel circuit simulation — all this model; the graph can even grow dynamically while computing. Two implementations. First, one thread and one condition variable per node, with u counting for v when it finishes:

```c
void T_u() {  // edge u -> v
    // ... computation of u
    mutex_lock(v->lock);
    v->n_done++;               // one more predecessor finished
    cond_signal(v->cv);        // signal is fine: a single kind of waiter
    mutex_unlock(v->lock);
}

void T_v() {
    mutex_lock(v->lock);
    while (!(v->n_done == v->n_predecessors)) {
        cond_wait(v->cv, v->lock);
    }
    mutex_unlock(v->lock);
    // ... computation of v
}
```

Second, an executor pool of one scheduler plus a group of workers: workers produce "done" and consume "jobs"; the scheduler consumes "done" and produces "jobs" — a standard producer–consumer once more: production happens-before consumption, the same template.

### 15.6 Takeaways

- Synchronization and mutual exclusion are the two basic problems of concurrency control: exclusion governs "not simultaneously", synchronization governs "in order";
- Lock + while + condition variable is the universal method: figure out the condition, copy the template;
- The wait must be a while loop: spurious wakeups and "snatched by another thread" can happen at any time;
- Producer–consumer models the vast majority of real concurrency problems; computation graphs reduce parallelism over any DAG to "production happens-before consumption".

### 15.7 Reading

- OSTEP Chapter 30 (Condition Variables);
- man pthread_cond_wait(3): the official wording on spurious wakeups — worth reading with your own eyes;
- Lecture 16 (Concurrency Control: Synchronization (II)) continues with semaphores and harder synchronization problems.
