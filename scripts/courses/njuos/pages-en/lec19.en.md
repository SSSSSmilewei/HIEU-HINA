> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 19 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 19: Asynchronous Programming Models

### 19.1 The Cost of Threads: We Want Parallelism Anywhere, Anytime

The core tool of parallel programming is the computation graph: spawn several flows of execution, join to wait for them to converge. In the previous lecture we built a parallel malloc on this model — small objects served by thread-local slabs, the fast path never entering the kernel. This lecture first answers a question we kept stepping around: what does all of this cost?

Threads are not free. Memory comes first: every thread owns a stack, and the kernel maintains assorted data structures for it — the files under /proc/[pid]/ are projections of those structures onto the file system; on top of that come "resources" such as pids, limited in number and recycled when exhausted. The cost of switching is subtler: moving from one thread to another must enter the kernel, save and restore registers, switch stacks and address spaces, and pollute caches and the TLB along the way. Added up, spawn and join cost far more than a function call.

But what we want is parallel computing "anywhere, anytime": throwing a function into the background should be as cheap as calling one. Facing this contradiction, the industry produced two answers:

```text
// Approach I: lightweight threads
t1 = spawn(f); t2 = spawn(g); t3 = spawn(h);
join(t1); join(t2); join(t3);
// Approach II: asynchronous programming
j1 = enqueue_job(f); j2 = enqueue_job(g); j3 = enqueue_job(h);
wait_job_complete(j1); wait_job_complete(j2); wait_job_complete(j3);
```

Route I makes spawn/join themselves cheap by moving "threads" into user space; Route II changes the programming model and describes the computation graph asynchronously. The two roads look different, yet they meet in the same idea — this lecture walks both.

### 19.2 Route I: Coroutines, yield, and Goroutines

The coroutine idea gives up interrupt-driven context switching: the programming interface is still spawn and join, but an execution flow switches to another coroutine only when it voluntarily yields. Switching happens in user space — no kernel entry, no page-table games — so the cost approaches a function call. The implementation either switches stacks directly, or has the compiler freeze a function's runtime state into something like a closure — Python generators and C++20 coroutines take the second road, at the price of making nested yield rather painful.

Simulating "threads" with generators, the whole program becomes a miniature operating-system emulator:

```text
threads = [T_worker(i) for i in range(1000000)]
while True:
    random.choice(threads).send(None)
```

A million execution flows get scheduled at random in user space; as long as each flow stays small, memory is not a problem. But the design has a fatal flaw: the whole process is a single flow of execution in the eyes of the operating system. The moment some coroutine issues a system call that waits — sleep, a blocking read — the process and every coroutine inside it stall together. Worse, mutex_lock combined with yield reproduces the AA deadlock: the waiter yields the CPU again and again, while the lock holder never gets a chance to run.

The fix is asynchronous I/O. The O_NONBLOCK flag of open(2) makes system calls no longer synchronous with I/O completion: read may return the bytes received, or return -1 with EAGAIN set — "no data right now, do not wait for me here." Now the coroutine can safely yield and hand the CPU to others. A whole family of companions exists: epoll watches thousands of file descriptors at once; timerfd turns timers into fds; eventfd turns "event notification" into an fd; io_uring goes further and turns I/O requests themselves into a queue. Without exception they are all fds, so a single epoll can watch them all: the main loop waits on epoll, and when an event arrives, wakes the matching coroutine. From the operating-system designer's viewpoint, the shape of this API looks perfectly natural.

The smarter move is to let the compiler do it. The mental model programmers are most comfortable with remains "threads plus blocking I/O": sleep(1); read(fd, buf, size). If the compiler is allowed to rewrite blocking calls into "register a wake-up condition, then yield":

```c
// what the programmer writes:
sleep(1);               // wait_until(T >= cur + 1s)
read(fd, buf, size);    // wait_until(fd has data)
// what the compiler generates:
put_my_self_to_sleep(1); yield();
while (read_async(fd, buf, size) == -EAGAIN) {
    yield();
}
```

Now park one OS-level worker thread on every CPU as the scheduler: a coroutine wants to sleep, so the scheduler instantly switches to the next ready one; epoll reports an fd ready, and the scheduler wakes the coroutine waiting on it. It feels like a thread to the programmer and runs as light as a coroutine — congratulations, you have invented the goroutine.

For synchronization and communication between goroutines, Go gives an answer that differs from the textbooks. The Effective Go motto: do not communicate by sharing memory; instead, share memory by communicating. Semaphores and condition variables provide "synchronization" but not "communication" — how data travels from the producer to the consumer is left entirely to hand-rolled code, and one missed lock is a data race. Yet the UNIX era already had a beautiful mechanism: the pipe. In (cat *.txt; cat *.cpp) | wc -l, when data flows and when the stream ends are both arranged by the pipe — producer-consumer synchronization plus communication in one stroke. Go builds it into the language as channels, with the runtime managing synchronization and buffering. Considering that Go's designers are precisely the UNIX tradition's founding fathers Rob Pike, Ken Thompson, and Russ Cox, it is no exaggeration to say Golang truly inherits the UNIX Philosophy.

The course demo "Mandelbrot-Go" strings the whole machinery together: many goroutines compute the Mandelbrot set in row blocks in parallel, workers reporting progress through the done channel; a monitor goroutine uses select to listen to both the completion signal and a timer, rendering a live preview in the terminal; finally a finish channel tells the main thread to exit. Threads, coroutines, channels, and select fit together seamlessly — this is what "lightweight" should look like.

### 19.3 Route II: Event Loops and async/await

Route II begins on another worldline. In 1995 Brendan Eich joined Netscape and was tasked with designing a scripting language for the browser; a functional-programming enthusiast at heart, he spent ten days blending C, Java, Scheme, and Self into JavaScript — and the gears of human destiny began to turn. This language, with all its historical warts, carries one decisive design: event-based concurrency.

JavaScript exposes no threads and forbids any blocking I/O. Everything that "will happen" — mouse clicks, timers firing, network replies arriving — queues up in one place; the event loop takes events out in order and invokes the matching handler, and each handler runs to completion before the next one starts. This amounts to forbidding any parallel execution between nodes of the computation graph — and thereby uproots data races at the language level: a language with zero entry barrier can then let everyone write concurrent code.

The price is "callbacks." When a network request completes, an event is enqueued that calls the function you left behind — dynamically adding nodes to the computation graph. It looks like this:

```text
$.ajax({ url: '/api/user',
    success: function(user) {
        $.ajax({ url: `/api/user/${user.id}/friends`,
            success: function(friends) {
                $.ajax({ url: `/api/friend/${friends[0].id}`, ... });
            },
            error: function(err) { ... }
        });
    }, ...
});
```

A three-step A→B→C sequential flow is torn into layers of nested anonymous functions, with error handling scattered across every level's error callback. This is the notorious "callback hell": the code runs, but nobody can read it.

Promises turn "a computation-graph node that will complete in the future" into a first-class citizen: .then attaches the next node after the current one; Promise.all runs a group of Promises concurrently and immediately returns a new Promise standing for "all done." The final answer is syntactic sugar: if the design of the programming language is in my hands, why not let programmers express asynchronous flows in synchronous notation and leave the headache to the compiler?

```text
async function fetchData(token) {
  const response = await fetch(`/api/submissions/?token=${token}`)
  return response.json()
}
await Promise.all([fetchData('1234'), fetchData('5678')])
```

The compiler translates an async function into "a function returning a Promise," and await into "cut at the Promise's completion point, hang the rest of the code as the next node." This converges with the goroutine compiler trick: synchronous surface, asynchronous execution, with a compiler plus runtime in between. ECMAScript 2015 (ES6) ended the warlord era of frontend libraries; since then React, Node.js, Electron (the foundation of VSCode), and WebAssembly have taken the stage one after another — a whole new application ecosystem has grown on top of the operating system, and beneath it all sits a small event loop.

### 19.4 Takeaways

- Threads cost stacks and kernel objects, and switching enters the kernel: spawn/join is far more expensive than a function call — the shared starting point of both asynchronous routes;
- Coroutines keep switching in user space, but a blocking system call stalls every coroutine, and mutex_lock plus yield reproduces the AA deadlock; only with O_NONBLOCK and epoll do they truly run in parallel;
- A goroutine equals "the compiler rewrites blocking calls, plus one scheduler thread per CPU"; channels replace shared memory with communication, inheriting the idea of the pipe;
- Event loop plus Promise plus async/await describes an asynchronous computation graph in synchronous notation — in essence the same yield: the two worldlines meet in one idea;
- From slab allocation to coroutines and event loops, the playbook is consistent: understand the real workload first, then pick the right abstraction to amortize the cost.
