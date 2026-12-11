# Lecture 18: Ray

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.
> This lecture has no public recording; please rely on the notes and the paper.

The assigned paper is **Ownership: A Distributed Futures System for Fine-Grained Tasks** by Stephanie Wang et al. (NSDI 2021). It presents the core design of Ray, a system for building distributed and parallel applications; Ray itself was introduced earlier in "Ray: A Distributed Framework for Emerging AI Applications" (OSDI 2018).

## Why Are We Reading This Paper?

- It is a modern version of MapReduce, Spark, and similar data-processing systems.
- It shows how to move large data efficiently with futures — quite different from the RPCs in our labs.
- It shows how to manage distributed futures efficiently using **ownership**.
- Ray is a widely-used open-source project (used, for example, by OpenAI); the company behind it is Anyscale.

## Evolving Parallel Applications

Parallel applications are evolving in two directions at once: they combine functional and stateful computation, and they have low latency requirements. Two examples from the paper:

- **Model serving** (figure 3a): the service must respond quickly; it handles large data (client images); and the router and model replicas maintain state between invocations.
- **On-line video processing** (video stabilizing, figure 3b): the application computes the trajectory of an object; it starts processing a frame before seeing the next frame; and it uses an actor for storing the decoded frame.

MapReduce and Spark aren't good at these applications.

## Three Ideas

The paper is built around three ideas:

- **futures** — a handle for the result of a computation;
- **actors** — to hold state between invocations;
- **shard the system's state about futures based on ownership**.

## The Futures API (Table 1)

Table 1 in the paper summarizes the API for futures:

- A program can invoke a function asynchronously, and the invocation returns a future.
- A program can pass the reference to a future as an argument to other functions.
- A program can force a future to evaluate.
- The benefit: the system can decide where to run the future and when data is moved.

## Borrowing: Passing Futures by Reference

Figure 2 in the paper shows a small program in the futures style:

```python
f1 = C() 
f2 = C()
f3 = Add(shared(f1), shared(f2))  # pass f1+f2 by reference
c = get(f3)
```

The `shared()` marker asks the system to pass `f1` and `f2` to `Add` by reference — through distributed memory — rather than by copying their values; only `get(f3)` forces the result to be computed. Figure 6(a) is the running example for the rest of this lecture:

```python
def A():
    x = B()
    y = C(shared(x))  # pass x by reference
f1 = A()
```

Here `A` invokes `B` and receives the future `x`; it then invokes `C` with `shared(x)`, so `x` is passed to `C` by reference. `C` does not own `x`: it is a **borrower** of `x`.

## Futures in Ray Code

Here is what remote execution with futures looks like in Ray itself (from the Ray documentation):

```python
# see https://docs.ray.io/en/latest/ray-core/tips-for-first-time.html
import ray
ray.init()

@ray.remote
def g(i):
    return i

f = g.remote(10)  # f is a future and ray invokes g asynchronously

# the 4 g invocations run in parallel
future_ids = [g.remote(i) for i in range(4)]
results = ray.get(future_ids)
```

## Actors in Ray Code

Ray's actors hold state between invocations; each method call on an actor returns a future (an "object ref"):

```python
@ray.remote
class Counter:
    def __init__(self):
        self.value = 0
    def increment(self):
        self.value += 1
        return self.value

counter = Counter.remote()            # Instantiate as a remote actor
f = counter.increment.remote()        # future corresponding to an object ref
print(ray.get(f))
```

## Implementation Challenges

Two challenges stand out once you try to implement a futures system:

- Keep track of futures and objects — including garbage collection of futures and objects.
- Handle the case where the worker machine crashes while running a future. Ray's answer is transparent recovery of idempotent futures (figure 5).

## A Hypothetical Centralized Coordinator

To see why ownership exists, start with a simple — hypothetical — implementation with a centralized coordinator:

- The coordinator maintains a table with one row per future: (id, task, refs, worker, value); see the example below.
- Invoking a future task: the scheduler picks a worker, and adds the future to the table.
- Get() contacts the coordinator: if the value is present, return it; if not, block at the coordinator until the worker fills in the value.
- If the value is large, store it in an object store and make the table's value field the object id; the caller then fetches the object directly from the object store. Objects are immutable.
- A task can garbage-collect its futures and objects.
- If a worker crashes, the driver/task restarts the invoked tasks. This is called "lineage reconstruction": re-execute the tasks and their descendants, which recreate the futures, and further descendants. Use second copies of objects to avoid recomputation.

## The Table in Action: A, B, and C

For the program in figure 6(a), the coordinator's table looks like this when both `B` and `C` are running (figure 6(b)), where worker 1 is running `A`, worker 2 running `B`, and worker 3 running `C`:

| ID | Task | Refs | Locations |
| --- | --- | --- | --- |
| `x` | `B()` | W1,W3 | W2 |
| `y` | `C(x)` | W1 | W3 |

The Refs column supports reference counting:

- If `C` returns, remove worker 3 from the Refs for `x` — but `x` cannot be garbage-collected yet, since `A` is still using it.
- If `A` returns, there are no refs left to `x` and `y`: it is safe to delete both.

Recovery works through lineage reconstruction: for example, re-executing `A` re-executes `B` and `C` too.

## The Problem with the Centralized Plan

- Every invocation and every get costs one round-trip to the coordinator.
- There may be many futures, and some run for a short time (a few ms); the coordinator is then a scalability bottleneck.

## Sharding the Table by Object ID

An obvious fix is to shard the table (e.g., by object id):

- Each invocation still costs one round-trip with a coordinator shard.
- Garbage collection may involve multiple shards.

## Ray's Solution: Shard by Ownership

Ray instead shards the state about futures by ownership:

- In the example, `A` owns `x`. `C` "borrows" `x`: it may pass it further, and it does its own reference counting.
- The caller of a function is the owner of the returned future. But the value of the object is stored at the worker that runs the task: for `x`, `A` is the owner, and the value of `x` is stored at the worker that runs `B` (worker 2).
- The advantage: `A` can invoke `C` without any communication with `B`.

## The Same Example with Owner Tables

Under ownership, the single coordinator table splits into one table per worker. The owner table at worker 1 (the owner of both `x` and `y`):

| ID | Task | Owner | Ref | Loc | Val |
| --- | --- | --- | --- | --- | --- |
| `x` | `B()` | W1 | W1,W3 | W2 | |
| `y` | `C(x)` | W1 | W1 | W3 | |

The owner table at worker 2 (a borrower of `x`):

| ID | Owner | Ref | Loc | Val |
| --- | --- | --- | --- | --- |
| `x` | W1 | | W2 | |

The owner table at worker 3 (running `C`, a borrower of `x`):

| ID | Owner | Ref | Loc | Val |
| --- | --- | --- | --- | --- |
| `x` | W1 | | W2 | |
| `y` | W1 | | W3 | |

## Application Structure Guides the Sharding

The structure of the application guides the sharding: if one task invokes many futures, split the task up into several, with each subtask in charge of some of the futures.

## Ownership Metadata and IDs

Ownership needs only a little metadata, and it can be computed rather than looked up:

- owner = (IP, port, workerid)
- taskId = parentTaskId + task_index
- objectId = taskId + obj_index

## The Distributed Scheduler (Figure 8)

Scheduling is distributed too. Here is the sketch of each scheduler's algorithm:

```
schedule(t)
  id = local worker
  while true:
    ok, id = reserve @id using resource request
    if ok:
      l = lease(id)
      break
  table[t].Loc = l
```

The scheduler repeatedly tries to reserve resources on the local worker; once the reservation succeeds, it leases the worker and records the lease as the task's location. One optimization: reuse a leased worker.

## Memory Management (Figure 9)

The object store API has four operations: Create, Get, Pin, Release.

- Get blocks until the object is created.
- The initial Create pins the object.
- The owner's table records tab[oid].Location = the locations in the object store; there may be secondary copies: for example, `C`'s worker has a copy of `x` after fetching it from `B`'s worker, if `x` is large.

## Failure Recovery: Fate Sharing

To recover from failures, check the locations in the table. Two cases:

- Loss of an owned object: re-execute tasks following the lineage, and use secondary copies to avoid recomputing.
- Loss of an owner: this risks a dangling reference. The answer is **fate sharing**. For example, if worker 2 crashes, worker 3 may hold a dangling reference to `x`; under fate sharing, when worker 1 fails, worker 3 fails too.

## A Worked Example of Failures

Back to the figure 6 example:

- If worker 3 fails (after starting `C` but before finishing), worker 1 (running `A`) will learn about it: worker 1 is the owner of `y` (and has the Task info) and asks Ray to re-execute `C(x)`.
- If worker 1 and 2 both fail, worker 3 has a dangling reference to `x` that will never be resolved to a value. Worker 3 "shares fate" with the owner of `x`: it terminates itself, pretending a crash. The caller of `A` will re-submit `A`.

## Homework: Who Re-executes D()?

Suppose `C()` in figure 6(a) is as follows:

```python
def C(x):
    z = D(X)
    return get(z)   # return value of future z
```

Translator's note: the `X` in `D(X)` refers to the same future as the parameter `x`; the official notes and question write it this way.

Suppose the worker that runs `D` fails before finishing. Which worker would initiate the re-execution of `D()`?

- Who owns `z`? The caller of `D`: the worker running `C`.
- So who resubmits `D`? The worker running `C`.

## Paper Reading Guide

- Section 3.2 explains why a centralized master is unattractive for fine-grained tasks: every task invocation pays at least one round-trip to remote metadata, which is hard to afford when tasks run for only milliseconds; sharding the master by object id does not remove that round-trip either.
- The heart of the paper is the ownership design (Section 4): the caller of a task owns the returned future and keeps its metadata — reference count, location, and task spec — locally, while borrowers do their own reference counting. Follow the A/B/C example (figure 6) through the API, the owner tables, and the reference counting rules.
- Section 4.3 covers failure recovery: lineage reconstruction re-executes ancestor tasks to recreate lost objects, and fate sharing lets the holders of a future's references die with its owner. Make sure you can explain why reference holders are usually descendants of the owner, and why that makes fate sharing safe.
- The evaluation (Section 5) shows what the decentralized design buys: horizontal scaling, about 1 ms latency per task, and fast failure handling.
