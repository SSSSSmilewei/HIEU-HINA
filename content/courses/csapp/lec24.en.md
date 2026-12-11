> These lecture notes were prepared by the HINA Association based on the official CMU 15-213/18-213 Fall 2015 slides and Computer Systems: A Programmer's Perspective (3rd edition) for bilingual teaching on this site; concepts and worked examples are copyrighted by the original course staff and the textbook authors, and are used for non-commercial learning within our school only.

## Lecture 24: Synchronization: Basics

The lesson of badcnt is that multi-step operations on shared variables can be interrupted anywhere. The cure is to put a door around a whole operation so that at most one thread is inside at any time — and synchronization is the study of how to build such doors. The protagonist of this lecture is the semaphore: first its atomic P/V operations and its use as a mutex, then three classic problems it solves — the bounded buffer (producer-consumer), readers-writer locks, and the sbuf package that wraps the whole idea into a concurrent server. We close with the ordering rules for using semaphores.

### Semaphores: P and V

A semaphore s is a nonnegative integer equipped with two atomic operations, introduced by Dijkstra in 1965. P (from the Dutch proberen, "to test"): if s is greater than 0, decrement it and return; if s is 0, suspend the calling thread in a queue until someone V's it. V (verhogen, "to increment"): add 1 to s; if threads are waiting on it, wake one. Both P and V are atomic — the kernel guarantees that the increment/decrement and the "test, sleep, wake" bookkeeping never interleave; when several threads P the same semaphore at once they are serialized, the kernel picks who goes first, but no operation is torn.

Why must P and V be atomic? Imagine two threads P-ing a semaphore whose value is 1: if the two steps "test greater than 0, decrement" could be interrupted, both threads would see 1, both would decrement, and both would squeeze through the door — badcnt recurring inside the semaphore itself, the synchronization tool becoming the race scene. The kernel uses masked interrupts, spinlocks, and similar means to make this very short code indivisible; the correctness of the synchronization tool itself is the foundation of all concurrent reasoning.

The Posix interface, with initialization and destruction, looks like this (a semaphore is a kernel object; threads share one sem_t):

```c
sem_t s;
sem_init(&s, 0, 1);   /* 0: shared between threads, 1: initial value */
sem_wait(&s);         /* P(s): decrement or sleep */
sem_post(&s);         /* V(s): increment and wake one waiter */
sem_destroy(&s);      /* free resources */
```

Initialize the semaphore to 1 and it is a mutex: P enters the door, V leaves it, and the code between is the critical section — at most one thread inside at any time. Two lines stop the bleeding in badcnt:

```c
void *count(void *arg) {
    int i;
    for (i = 0; i < 10000000; i++) {
        P(&mutex);            /* enter the critical section */
        cnt++;
        V(&mutex);            /* leave the critical section */
    }
    return NULL;
}
```

Why does this fix the lost update? After P(&mutex), the incrementing thread holds the only seat inside the door, and the three instructions load/add/store execute as a whole with respect to the other threads — everyone else is stuck at P until the insider V's and steps out. Two loops of ten million now reliably end at exactly twenty million. One caveat: every thread that touches cnt must pass through the same door; miss a single P and the door is worthless.

### Producer-Consumer: The Bounded Buffer

The most-visited scenario in concurrent programming: producer threads put items into a buffer of capacity n, consumer threads take items out. malloc's free-block lists and kernel request queues, last lecture's "main thread accepts, workers process," Unix pipes and file-system caches — they are all, in essence, this problem.

The solution uses three semaphores: mutex, initialized to 1, keeps "at most one side operating the buffer at a time"; slots, initialized to n, counts empty slots; items, initialized to 0, counts entries present. slots and items are mirror images — their values sum to a constant n.

| Semaphore | Initial value | Meaning |
| --- | --- | --- |
| mutex | 1 | At most one thread manipulates the buffer |
| slots | n | How many more items fit (empty slots) |
| items | 0 | How many items are in (occupied slots) |

```c
sem_t mutex, slots, items;

sem_init(&mutex, 0, 1);
sem_init(&slots, 0, n);        /* buffer capacity n */
sem_init(&items, 0, 0);

void insert_item(int item) {
    P(&slots);                 /* wait for a free slot */
    P(&mutex);                 /* lock the buffer */
    add_item(item);
    V(&mutex);
    V(&items);                 /* announce an item */
}

int remove_item(void) {
    int item;
    P(&items);                 /* wait for an item */
    P(&mutex);                 /* lock the buffer */
    item = take_item();
    V(&mutex);
    V(&slots);                 /* announce a free slot */
    return item;
}
```

Correctness rests on three invariants. First, items.value is exactly the number of items in the buffer and slots.value the number of empty slots, and their sum is always n — so the buffer can never overflow, and a producer facing a full one simply sleeps on P(&slots). Second, the region between P(&mutex) and V(&mutex) is a critical section: at most one thread touches the buffer proper (the array and the read/write cursors) at a time; concurrent access is serialized. Third, the waiting semantics are right: a consumer facing an empty buffer sleeps on P(&items), and every insert V's items to wake one; and symmetrically for producers.

The ordering of the P calls matters here: in insert, P(&slots) comes before P(&mutex) — "reserve the slot first, then enter the room." If the order were reversed, a producer facing a full buffer would sleep on P(&slots) while holding the mutex; consumers could never enter remove, no one would ever free a slot or V the mutex — every thread waits on every other, nobody moves, and that is deadlock. One sentence: never do anything that might sleep while holding a lock.

### Readers-Writers Locks

A mutex makes one blunt rule: one person per door. But much access is read-only: reads don't conflict with reads; only read-write and write-write do. Readers-writer locks refine the rule: readers share, writers are exclusive. For databases and caches — mostly queries, occasionally updates — this multiplies the useful parallelism.

Implementing with semaphores: the writer gate w is a binary semaphore; the readers need to coordinate among themselves — protect a counter readers with a mutex, where the first reader through the door locks out writers on everyone's behalf, and the last reader out returns the gate:

```c
int readers = 0;                  /* readers currently inside */
sem_t mutex, w;                   /* mutex protects readers, w gates writers */

void reader(void) {
    P(&mutex);
    readers++;
    if (readers == 1)              /* first reader locks out writers */
        P(&w);
    V(&mutex);

    /* ... reading happens here ... */

    P(&mutex);
    readers--;
    if (readers == 0)              /* last reader lets writers in */
        V(&w);
    V(&mutex);
}

void writer(void) {
    P(&w);
    /* ... writing happens here ... */
    V(&w);
}
```

This basic version is first-come-first-served, but both extremes misbehave. Give writers priority — once a writer arrives, later readers queue behind it — and a dense enough stream of readers starves. Ignore ordering entirely — with readers arriving endlessly, each new reader renews the gate before the writer can take it — and the writer starves. The engineering compromise is to queue by arrival: when a writer is already waiting, new readers may not cut in front of it (approximating first-come-first-served), so both roles eventually get their turn. The lesson: any lock policy must state explicitly "who might wait how long," otherwise starvation is only a matter of time.

### A Semaphore-Based Concurrent Server: The sbuf Package

Wrap the producer-consumer solution around a network server: the main thread accepts a connection and "produces" the connected descriptor into a buffer; a pre-created pool of worker threads "consumes" descriptors from the buffer and serves them. The textbook packages this buffer as sbuf (slot buffer) — a circular array plus three semaphores, corresponding one-to-one with the previous section:

```c
typedef struct {
    int *buf;          /* buffer array */
    int n;             /* maximum number of slots */
    int front;         /* buf[(front+1)%n] is the first item */
    int rear;          /* buf[rear%n] is the last item */
    sem_t mutex;       /* protects accesses to buf */
    sem_t slots;       /* counts available slots */
    sem_t items;       /* counts items in buf */
} sbuf_t;

void sbuf_insert(sbuf_t *sp, int item) {
    P(&sp->slots);
    P(&sp->mutex);
    sp->buf[(++sp->rear) % (sp->n)] = item;
    V(&sp->mutex);
    V(&sp->items);
}

int sbuf_remove(sbuf_t *sp) {
    int item;
    P(&sp->items);
    P(&sp->mutex);
    item = sp->buf[(++sp->front) % (sp->n)];
    V(&sp->mutex);
    V(&sp->slots);
    return item;
}
```

The division of labor between the server main loop and the workers is plain to see: the main thread only accepts and sbuf_inserts; worker threads detach themselves and loop over sbuf_remove, echo, close. With accept decoupled from service, a slow client occupies at most one worker while the main thread keeps answering new connections — the ready-made template for upgrading the Proxy Lab's serial proxy to a concurrent one:

```c
while (1) {
    connfd = accept(listenfd, ...);    /* main thread: the producer */
    sbuf_insert(&sbuf, connfd);
}

void *worker(void *vargp) {            /* worker threads: consumers */
    pthread_detach(pthread_self());
    while (1) {
        int connfd = sbuf_remove(&sbuf);
        echo(connfd);
        close(connfd);
    }
}
```

### Rules for Using Semaphores

- Within one critical section, P strictly precedes V, in matched pairs; every thread that may touch the shared data must pass through the same door — miss one and all is lost.
- The P on a counting semaphore (a resource ticket like slots or items) goes before the P on the mutex — reserve the ticket first, then enter the room; the order of the V calls is relatively free.
- Never do anything that might sleep while holding a lock: inside a critical section, perform only memory operations; do not call read/write/P or anything that can block, or deadlock beckons; keep the lock as briefly as possible.
- There is no "retry" for P: it either passes or sleeps; do not write "check first, then P" probes — the window between the check and the P is itself the race.
- The general way to hunt deadlock: number the locks, draw each thread's "holding" and "waiting" edges, and look for a cycle (expanded next lecture).

### Summary

- A semaphore is a nonnegative integer plus atomic P (decrement/sleep) and V (increment/wake); initialized to 1 it is a mutex, and P-in/V-out defines a critical section.
- Producer-consumer uses three semaphores: mutex (1) for exclusion, slots (n) counting empty slots, items (0) counting items; the invariants "items + slots = n" and "at most one side touches the buffer" give boundedness and safety.
- Ordering rule for P: reserve the ticket before entering the room; never sleep while holding a lock — sleeping on a full buffer while holding the mutex is the textbook deadlock.
- Readers-writer locks let readers share and writers exclude; both writer priority and pure first-come-first-served risk starvation; queueing by arrival (readers don't cut in front of a waiting writer) is the compromise.
- The sbuf package wraps producer-consumer into a ring buffer; the main thread produces accepted descriptors, workers consume them — the universal skeleton for concurrent servers and the Proxy Lab.
