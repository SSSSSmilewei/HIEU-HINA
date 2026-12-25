> These lecture notes were prepared by the HINA Association based on the official CMU 15-213/18-213 Fall 2015 slides and Computer Systems: A Programmer's Perspective (3rd edition) for bilingual teaching on this site; concepts and worked examples are copyrighted by the original course staff and the textbook authors, and are used for non-commercial learning within our school only.

## Lecture 23: Concurrent Programming

The previous two lectures built concurrent servers out of processes and threads, but never answered the more fundamental questions: what exactly is a thread, and which things do threads share? This lecture lays the foundation of concurrent programming: why concurrency at all, the thread execution model and the Posix threads API, then an analysis of "which variables are shared," and finally a hands-on dissection of the first race condition example, badcnt — down to the assembly level, to see exactly how two threads can lose ten million increments.

### Why Concurrency

Concurrency means that multiple logical flows of a program overlap in time. The test is not "are there multiple CPUs" but "does one flow begin before another ends" — last lecture's event-driven server was a single process, yet it attended to many connections simultaneously, and is therefore concurrent.

Concurrency has at least three classic applications:

- Slow I/O: disks and networks are orders of magnitude slower than the CPU; while one flow waits on I/O, another can work, multiplying throughput.
- Interacting with humans: an interface must keep responding to clicks and input while the background keeps computing, downloading, playing — the feeling of "several things happening at once" is delivered by concurrency.
- Reducing latency by overlapping work: split a big task into parts that can advance simultaneously (say, sorting two halves of an array), and the total time shrinks.

The oldest vehicle for concurrency is the process: fork several processes and let each do its share. But Lecture 14 showed that process switches change page tables and full contexts, which is not cheap, and address spaces are isolated, so communication requires IPC (inter-process communication) machinery such as pipes, sockets, and shared memory — clumsy to write. Threads were invented to fix exactly these two points:

| Dimension | Processes | Threads |
| --- | --- | --- |
| Creation and switching | Heavy: page tables, full context | Light: same address space, only registers and stack |
| Sharing data | Hard, needs explicit IPC | The whole address space is shared naturally |
| Fault isolation | Strong: one crash spares the others | Weak: one thread corrupts data for everyone |

### Threads: Execution Flows Sharing an Address Space

A thread is defined as an execution flow that shares the virtual address space of a process with other threads. Every process has at least one thread — the main thread; additional peer threads can be created, and they stand entirely equal to the main thread: the main thread does not "govern" the others, and nothing drags them along when it exits (unless the process simply ends with no one joining them).

The thread execution model: each thread owns a private stack (and stack pointer), registers, and program counter, and therefore its own execution trajectory; but the process has exactly one address space — code, read-only data, the heap, global variables, and open files are shared by all threads. Thread switches do not change page tables or copy memory, so they are far cheaper than process switches; sharing data removes the need for IPC but brings the new obligation to synchronize.

| Ownership | Contents |
| --- | --- |
| Private to each thread | Stack, stack pointer, registers, program counter |
| Shared by all threads | Code, read-only data, heap, globals, open files |

Two practical details also belong to the execution model. First, errno looks like a global variable but must actually be kept as thread-local storage, one copy per thread — otherwise one thread's system-call error code would overwrite another's; a reminder that "shared" is the default, not a necessity, and the standard library already sets up private quarters for critical state. Second, more than data is shared: a file's offset is shared too, so one thread's read moves the position that all threads see. Also, thread stacks are small by default (usually 8 MB on Linux); threads with deep recursion or large local arrays can overflow them.

Scheduling is the kernel's business: a thread can be taken off the CPU between any two instructions, with no warning about when or with whom it will interleave. On a single processor, threads take turns in "pseudo-concurrency"; on multiple cores they truly run simultaneously; but the requirement for writing correct programs is the same either way: reason as if every interleaving can happen — imagine yourself as the kernel in its worst mood.

There is also an easily missed life-and-death rule: when the main thread returns from main (or calls exit()), the process ends and every thread dies instantly, mid-work or not; to let background threads finish, the main thread must join them. Conversely, a non-main thread returning or calling pthread_exit() ends only itself. Threads are peers: the main thread is the root of a tree, any thread can create new peers, and no one is anyone else's superior.

### The Posix Threads API

Posix threads (Pthreads) is the standard thread interface, and the textbook uses it. The core routine is pthread_create(), which creates a new thread in the current process starting from a designated function:

```c
void *hello(void *arg) {          /* the thread routine */
    printf("Hello from thread, got %d\n", *(int *)arg);
    return NULL;
}

int main(void) {
    pthread_t tid;
    int i = 42;
    pthread_create(&tid, NULL, hello, &i);
    pthread_join(tid, NULL);      /* wait for the thread to finish */
    return 0;
}
```

pthread_create() takes four arguments: the address of the thread id, an attributes pointer (NULL for defaults), the thread routine, and the single argument handed to that routine. The routine's prototype is fixed at void *(void *) — one pointer in, one pointer out. Passing arguments is a minefield for beginners: there is only one void * to use, multiple threads may be created in a loop, and you must never pass the address of the loop variable i to every thread — i keeps changing, and the threads will all read the same final value. The idioms: either store the value in a dedicated variable and pass its address as above, or cast the integer itself into the pointer and pass it by value: pthread_create(&tid, NULL, routine, (void *)(long)i), and recover it inside the routine with (long)vargp.

A thread has three possible fates: pthread_join(tid, &ret) makes the calling thread block until it finishes and hands back its return value (the second argument is a `void **` that receives the pointer the routine returned); inside the routine, returning or calling pthread_exit(ret) ends the thread itself; pthread_detach(tid) puts the thread into the detached state — its resources are reclaimed automatically at exit, and joining it is neither needed nor possible. In last lecture's threaded server, each thread called pthread_detach(pthread_self()), using exactly this semantics. A thread that is neither joined nor detached becomes a "zombie thread" when it ends, holding its resources forever.

The return value comes with a classic companion pitfall: the address a thread routine returns must point to memory that still lives — never return the address of a local variable on the thread's stack, since the stack dies with the thread and the main thread would receive a dangling pointer. To pass a value, cast it into the pointer; to pass a structure, put it in the heap or in the global area and return its address.

### Which Variables Are Shared

The only criterion for sharing is memory location: one piece of memory is shared; separate stacks are not. Three rules follow. First, global variables (including those declared extern) exist exactly once and are shared by all threads. Second, stack variables are private by default — each thread has its own stack, and same-named variables live in different stacks. Third, "private" is relative: pass the address of a stack variable to another thread, and from then on both threads touch the same memory — private becomes shared (badcnt contains no such trick, but the argument received by last lecture's thread routine was exactly this).

The easiest trap: a static local variable may be written inside a function body, but it lives in the data segment, one copy per process, shared by all threads — do not be fooled by the word "local."

Map the rules back onto badcnt: cnt is global, and both threads read and write the same memory — that is precisely the definition of a shared variable; the loop counter i and arg inside the routine are automatic locals, each on its own stack, unrelated. When judging sharing, always watch the memory itself, not the name: two same-named local variables are two pieces of memory, while one global declared extern in several files is still one piece.

| Kind of variable | Where it lives | Relationship between threads |
| --- | --- | --- |
| Global variables | Data segment | Shared |
| static local variables | Data segment | Shared |
| Automatic locals | Each thread's own stack | Private until an address escapes |
| malloc'd objects | Heap | Shared (pass the pointer) |

### The First Race: badcnt

Now the course's most celebrated counterexample. Two threads each increment a global counter cnt ten million times; intuition says the result is 20 million; the actual result is consistently less, and different on every run:

```c
unsigned int cnt = 0;       /* shared global counter */

void *count(void *arg) {
    int i;
    for (i = 0; i < 10000000; i++)
        cnt++;
    return NULL;
}

int main(void) {
    pthread_t tid1, tid2;
    pthread_create(&tid1, NULL, count, NULL);
    pthread_create(&tid2, NULL, count, NULL);
    pthread_join(tid1, NULL);
    pthread_join(tid2, NULL);
    printf("cnt = %u\n", cnt);   /* consistently < 20000000 */
    return 0;
}
```

Why? Because C statements are not atomic. On x86-64, cnt++ compiles to three instructions: load cnt from memory into a register, add one in the register, store the result back to memory. The scheduler may step in between any of these three:

```asm
    movq  cnt(%rip), %rax   # load cnt from memory
    addq  $1, %rax          # increment it in %rax
    movq  %rax, cnt(%rip)   # store %rax back to cnt
```

Draw both threads' three steps on the same timeline, and the lost update appears in plain sight:

```text
initial: cnt = 4

Thread 1: load cnt   -> 4
Thread 2: load cnt   -> 4       (before thread 1 stores)
Thread 2: add  + 1   -> 5
Thread 2: store cnt  -> 5
Thread 1: add  + 1   -> 5
Thread 1: store cnt  -> 5      two increments, one lost
```

Thread 1 loads 4 into a register and is interrupted; thread 2 runs all three steps and stores 5; thread 1 resumes, adds one to the 4 still in its own register to get 5, and stores 5 — both threads incremented once, yet cnt rose only once. Judging whether a program has a race is wildly asymmetric: to prove there is a bug, one bad interleaving (the one above) suffices; to prove the program correct, all 20 interleavings (six instructions, three per thread) must be checked. Counting interleavings one by one is hopeless — which is exactly the motivation for the next lecture's critical sections and invariants: enclose the whole code region and prove it once, instead of enumerating interleavings.

Some will think of volatile: it tells the compiler to access memory honestly on every read and write and not cache cnt in a register. But the problem is not visibility at all — both threads are already reading and writing the same memory — the problem is that the three steps are not atomic, and any interruption can lose an update. volatile changes neither the number of instructions nor the race. Atomic means no observable "half-done" state, all-or-nothing; that is precisely where the next lecture begins: a lock bundles the three instructions into an indivisible whole. The one-sentence conclusion: when multiple threads write the same shared variable and the operation is not a single instruction, a race is inevitable — sharing requires synchronization.

### Summary

- The three application scenarios: slow I/O, human interaction, and latency reduction by overlapping; process-based concurrency is costly and IPC-clumsy, and threads sharing an address space fix both.
- Each thread privately owns a stack, registers, and PC; code, data, heap, and open files are shared; the kernel can switch between any two instructions, so correctness must hold under every interleaving.
- pthread_create/join/exit/detach are the big four; there is a single void * argument, and passing a loop variable's stack address is the classic error.
- Globals and static locals are shared; automatic locals are private until their address escapes; the criterion for sharing is always the memory location.
- cnt++ is load/add/store — three instructions; interleaving two threads loses updates; of the 20 interleavings only some are correct, so results vary run to run.
- volatile addresses visibility, not atomicity, and cannot cure a race; sharing requires synchronization — semaphores and locks come next lecture.
