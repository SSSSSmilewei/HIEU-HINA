# Lecture 5: Go Patterns (Guest Lecture by Russ Cox)

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

## Overview

This lecture is a guest lecture by Russ Cox, one of the leads on the Go project, titled "Patterns and Hints for Concurrency in Go". Instead of touring language features, the lecture works through four complete design problems — a publish/subscribe server, a work scheduler, a replicated service client, and a protocol multiplexer — and shows how goroutines, channels, selects, mutexes, and timers combine to solve each one. Every design decision along the way is distilled into a short "hint"; the full list is collected at the end of the lecture. Before the four patterns, the lecture develops a prologue example (parsing quoted strings) showing how goroutines themselves can hold program state, and demonstrates how to debug programs whose goroutines never exit.

## Concurrency Is Not Parallelism

The lecture opens by drawing a distinction that runs through everything that follows:

- Concurrency: composition of independently executing processes.
- Parallelism: simultaneous execution of (possibly related) computations.

Put more memorably: concurrency is about *dealing with* lots of things at once, while parallelism is about *doing* lots of things at once. A concurrent program is built from independently executing pieces that may or may not happen to run at the same time; parallelism is what you get when multiple pieces actually execute simultaneously, for example on multiple cores. The patterns in this lecture are about structuring programs as concurrent compositions; whether the work runs in parallel is a separate question.

## Prologue: Goroutines for State

The running example for the first half of the lecture is a tiny parser: check whether the input is a validly quoted string, that is, whether it matches the regular expression `/"([^"\\]|\\.)*"/` — an opening double quote, then a sequence of either ordinary characters or backslash-escaped characters, then a closing double quote. Assume a function `read()` that returns the input one rune at a time.

The most literal way to write the parser is an explicit state machine, with an integer variable recording where we are in the grammar:

```go
state := 0
for {
    c := read()
    switch state {
    case 0:
        if c != '"' {
            return false
        }
        state = 1
    case 1:
        if c == '"' {
            return true
        }
        if c == '\\' {
            state = 2
        } else {
            state = 1
        }
    case 2:
        state = 1
    }
}
```

The deck then refines this program in a series of steps. First, move each `read()` call into the state that consumes the character, so each state is self-contained. Then replace the `switch` on the data variable with explicit `goto` jumps between labeled states — the parser's position in the grammar becomes the program counter itself. At that point the labels can be collapsed back into ordinary structured control flow, since `state1` means "an ordinary character was just consumed" and `state2` means "an escaped character is expected next":

```go
if read() != '"' {
    return false
}

var c rune
for c != '"' {
    c = read()
    if c == '\\' {
        read()
    }
}
return true
```

**Hint: Convert data state into code state when it makes programs clearer.**

The same idea runs in reverse when the interface changes shape. Suppose input arrives push-style — the caller invokes a `Write` method for each character — rather than pull-style, where the parser calls `read()`. Without a way to block for the next character, the clear version above cannot be written, and the explicit state variable has to come back: the `Write` method would `switch` on a `state` field, updating it per character and returning a `Status` of `NeedMoreInput`, `Success`, or `BadInput`.

The way to keep the clear code-state version with a push-style interface is to add a goroutine. The `quoter` starts a `parse` goroutine and talks to it over a pair of channels: `Write` sends the character on `char` and waits for the next `Status` on `status`; inside the goroutine, `read` hands back `NeedMoreInput` and then blocks waiting for the next character:

```go
type quoter struct {
    char   chan rune
    status chan Status
}

func (q *quoter) Init() {
    q.char = make(chan rune)
    q.status = make(chan Status)
    go q.parse()
    <-q.status // always NeedMoreInput
}

func (q *quoter) Write(c rune) Status {
    q.char <- c
    return <-q.status
}

func (q *quoter) parse() {
    if q.read() != '"' {
        q.status <- SyntaxError
        return
    }
    var c rune
    for c != '"' {
        c = q.read()
        if c == '\\' {
            q.read()
        }
    }
    q.status <- Done
}

func (q *quoter) read() rune {
    q.status <- NeedMoreInput
    return <-q.char
}
```

The parse goroutine's program counter now holds the parsing state: when it is blocked inside `read` on `<-q.char`, it is exactly in the "need more input" state. The `Init` method's `<-q.status` synchronizes startup, so the first `Write` finds the goroutine already parked and waiting.

**Hint: Use additional goroutines to hold additional code state.**

## Debugging Stuck Goroutines

Goroutines that never exit are cheap but not free, and the lecture demonstrates a program that piles them up on purpose. It starts 100 goroutines that each end up blocked forever on a send to an unbuffered channel that nobody receives from:

```go
package main

import (
    "net/http"
    _ "net/http/pprof"
)

var c = make(chan int)

func main() {
    for i := range 100 {
        go f(0x10 * i)
    }
    http.ListenAndServe("localhost:8080", nil)
}

func f(x int) {
    g(x + 1)
}

func g(x int) {
    h(x + 1)
}

func h(x int) {
    c <- 1
    f(x + 1)
}
```

Every goroutine blocks on the `c <- 1` in `h` and never proceeds; the program sits there with 100 stuck goroutines (the goroutine profile in the deck reports 106 in total, including the runtime's own). Two tools find them. First, typing Ctrl-\ sends `SIGQUIT` to the program, which kills it and dumps the stack of every goroutine as it dies, showing exactly where each one is stuck:

```
$ go run x.go
^\

SIGQUIT: quit
PC=0x105a17b m=0 sigcode=0
...
goroutine 18 [chan send]:
main.h(0x12)
    /tmp/x.go:26 +0x45
main.g(0x11)
    /tmp/x.go:22 +0x20
main.f(0x10)
    /tmp/x.go:18 +0x20
created by main.main
    /tmp/x.go:12 +0x42
...
```

Second, the blank import of `net/http/pprof` plus the `http.ListenAndServe` in the program above exposes a live profile over HTTP: request `/debug/pprof/goroutine` from a running server to inspect all live goroutine stacks without killing it.

**Hints: Know why and when each goroutine will exit. Type Ctrl-\ to kill a program and dump all its goroutine stacks. Use the HTTP server's /debug/pprof/goroutine to inspect live goroutine stacks.**

## Pattern 1: Publish/Subscribe Server

The first full pattern is a publish/subscribe server. The interface:

```go
type PubSub interface {
    // Publish publishes the event e to
    // all current subscriptions.
    Publish(e Event)

    // Subscribe registers c to receive future events.
    // All subscribers receive events in the same order,
    // and that order respects program order:
    // if Publish(e1) happens before Publish(e2),
    // subscribers receive e1 before e2.
    Subscribe(c chan<- Event)

    // Cancel cancels the prior subscription of channel c.
    // After any pending already-published events
    // have been sent on c, the server will signal that the
    // subscription is cancelled by closing c.
    Cancel(c chan<- Event)
}
```

Note two things the interface already commits to: all subscribers see events in the same order, one that respects program order of `Publish` calls; and cancellation is signaled by *closing* the subscriber's channel, not by sending a special "cancelled" event.

**Hint: Close a channel to signal that no more values will be sent.**

The most direct implementation is a mutex-guarded map from subscriber channels to booleans. `Publish` walks the map and sends the event to every subscriber; `Subscribe` and `Cancel` edit the map:

```go
type Server struct {
    mu  sync.Mutex
    sub map[chan<- Event]bool
}

func (s *Server) Init() {
    s.sub = make(map[chan<- Event]bool)
}

func (s *Server) Publish(e Event) {
    s.mu.Lock()
    defer s.mu.Unlock()
    for c := range s.sub {
        c <- e
    }
}

func (s *Server) Subscribe(c chan<- Event) {
    s.mu.Lock()
    defer s.mu.Unlock()
    if s.sub[c] {
        panic("pubsub: already subscribed")
    }
    s.sub[c] = true
}

func (s *Server) Cancel(c chan<- Event) {
    s.mu.Lock()
    defer s.mu.Unlock()
    if !s.sub[c] {
        panic("pubsub: not subscribed")
    }
    close(c)
    delete(s.sub, c)
}
```

**Hint: Prefer defer for unlocking mutexes.**

The trouble with this version is what a *slow* subscriber does to everyone else. `Publish` sends to each subscriber in turn while holding the mutex, so a single subscriber that stops receiving blocks the publisher — and with it, delivery to every other subscriber, plus every `Subscribe` and `Cancel` call.

**Hint: Consider the effect of slow goroutines.**

The deck lists the design options for coping with slow goroutines:

- Slow down event generation (make the publisher wait for the slow consumer).
- Drop events — discard a delivery when the subscriber is not ready. The standard library does this in places, for example `os/signal` and `runtime/pprof`.
- Queue an arbitrary number of events per subscriber, so delivery can lag behind generation without limit.

**Hint: Think carefully before introducing unbounded queuing.**

The next implementation removes the mutex by giving the server a single goroutine that owns the subscription state. Every method just sends a request over a channel and waits for the reply — `Publish` sends the event on `s.publish`; `Subscribe` and `Cancel` send a `subReq` carrying the subscriber channel and an `ok` reply channel, then panic if the answer comes back false. The `loop` goroutine handles publish, subscribe, and cancel requests one at a time with a `select`, so no lock is needed to protect the map:

```go
type Server struct {
    publish  chan Event
    subscribe chan subReq
    cancel    chan subReq
}

type subReq struct {
    c  chan<- Event
    ok chan bool
}

func (s *Server) Init() {
    s.publish = make(chan Event)
    s.subscribe = make(chan subReq)
    s.cancel = make(chan subReq)
    go s.loop()
}

func (s *Server) loop() {
    sub := make(map[chan<- Event]bool)
    for {
        select {
        case e := <-s.publish:
            for c := range sub {
                c <- e
            }

        case r := <-s.subscribe:
            if sub[r.c] {
                r.ok <- false
                break
            }
            sub[r.c] = true
            r.ok <- true

        case r := <-s.cancel:
            if !sub[r.c] {
                r.ok <- false
                break
            }
            close(r.c)
            delete(sub, r.c)
            r.ok <- true
        }
    }
}
```

**Hint: Convert mutexes into goroutines when it makes programs clearer.**

The `select` version still delivers events to subscribers inside the `loop` goroutine, so a slow subscriber still stalls the loop. The final refinement is to isolate each subscriber behind its own delivery goroutine: the loop's map now points each subscriber to a private channel feeding a `helper` goroutine, which queues events and forwards them at whatever speed the subscriber can take — publishing to a subscriber becomes one hand-off to its helper, and `Cancel` closes the helper's input channel. The helper itself is the deck's canonical unbounded queue:

```go
func helper(in <-chan Event,
            out chan<- Event) {
    var q []Event
    for in != nil || len(q) > 0 {
        // Decide whether and what to send.
        var sendOut chan<- Event
        var next Event
        if len(q) > 0 {
            sendOut = out
            next = q[0]
        }

        select {
        case e, ok := <-in:
            if !ok {
                in = nil // stop receiving from in
                break
            }
            q = append(q, e)
        case sendOut <- next:
            q = q[1:]
        }
    }
    close(out)
}
```

Two details make the helper correct. `sendOut` and `next` stay nil while the queue is empty, and a send on a nil channel can never proceed, so the `select` waits for new input instead of panicking on `q[0]`. And when the helper's input channel is closed and drained, `in` is set to nil, the loop keeps running until the queue is empty, and then closes the subscriber's channel to propagate the cancellation.

**Hint: Use goroutines to let independent concerns run independently.** The server loop, each helper, and each subscriber now proceed at their own pace; only the bounded hand-offs synchronize them.

## Pattern 2: Work Scheduler

The second pattern: schedule `numTask` tasks over a list of servers, running each task as `call(srv, task)` on some server, with no server running more than one task at a time, and return only when every task has finished — `func Schedule(servers []string, numTask int, call func(srv string, task int))`.

The first solution uses a buffered channel as a pool of idle servers. Fill `idle` with all the servers; each task grabs a server from the channel, runs on it, and returns the server to the channel. Because the channel is buffered to exactly the number of servers, sends and receives never block when there is capacity — the channel is acting as a concurrent blocking queue:

```go
func Schedule(servers []string, numTask int,
              call func(srv string, task int)) {

    idle := make(chan string, len(servers))
    for _, srv := range servers {
        idle <- srv
    }

    for task := range numTask {
        srv := <-idle
        go func() {
            call(srv, task)
            idle <- srv
        }()
    }

    for range servers {
        <-idle
    }
}
```

**Hint: Use a buffered channel as a concurrent blocking queue.**

The final loop is what makes `Schedule` wait: it blocks until every server is back in the pool, which happens exactly when the last task finishes. Without it, `Schedule` would return while tasks were still running.

**Hints: Use goroutines to let independent concerns run independently. Know why and when each goroutine will exit.**

The deck then restructures the scheduler as a fixed pool of worker goroutines sharing a `work` channel, with a plain integer counting finished workers — and this version has a data race. The workers write `done++` while the main goroutine spins reading `done` in its poll loop, and the workers also race with each other, since `done++` is a read-modify-write, not an atomic step:

```go
func Schedule(servers []string, numTask int,
              call func(srv string, task int)) {

    work := make(chan int)
    done := 0

    runTasks := func(srv string) {
        for task := range work {
            call(srv, task)
        }
        done++
    }

    for _, srv := range servers {
        go runTasks(srv)
    }

    for task := range numTask {
        work <- task
    }
    close(work)

    for done < len(servers) {
        runtime.Gosched()
    }
}
```

`close(work)` tells the workers there are no more tasks, so their `range` loops end and they exit — that part is fine.

**Hint: Close a channel to signal that no more values will be sent.**

The race detector flags the counter immediately:

```
$ go run -race /tmp/x.go
==================
WARNING: DATA RACE
Write at 0x00c0000121d8 by goroutine 6:
  main.Schedule.func1()
    /tmp/x.go:19 +0x80
Previous read at 0x00c0000121d8 by main goroutine:
  main.Schedule()
    /tmp/x.go:31 +0x27c
==================
```

**Hint: Use the race detector, for development and even production.**

The fix is to stop sharing the counter and report completion over a channel instead — a value sent on a channel is both communication and synchronization, so there is nothing left to race on:

```go
work := make(chan int)
done := make(chan bool)

runTasks := func(srv string) {
    for task := range work {
        call(srv, task)
    }
    done <- true
}

for _, srv := range servers {
    go runTasks(srv)
}

for task := range numTask {
    work <- task
}
close(work)

for range servers {
    <-done
}
```

**Hint: Don't communicate by sharing memory. Share memory by communicating.**

The deck then varies this design to show how easily channel programs deadlock when you do not know, for each communication, exactly why it will proceed. In one version the workers send `done <- true` after *every* task and the main goroutine counts `numTask` receipts — but the main goroutine is also still busy sending `work <- task`. If the workers all block sending `done` (no receiver yet) while main blocks sending `work` (no worker receiving), every goroutine is asleep and the program dies: `fatal error: all goroutines are asleep - deadlock!`. The deck's fix moves the producer into its own goroutine — `go func() { for task := range numTask { work <- task }; close(work) }()` — so the main goroutine is free to receive the `done` reports while tasks are still being fed in. Alternatively the `work` channel can be buffered to hold all the tasks (`make(chan int, numTask)`), so feeding the tasks never blocks — but that is unbounded-style queuing again, so think carefully before introducing it.

**Hint: Know why and when each communication will proceed.**

The last version makes `call` report success or failure, so a task that fails can be retried on another server: workers that fail a task put it back on the `work` channel; workers that success report `done`. With the `work` channel buffered to `numTask`, no participant ever blocks on queuing, and `close(work)` happens only after all `numTask` successes, so re-queued tasks are still delivered before the workers shut down:

```go
runTasks := func(srv string) {
    for task := range work {
        if call(srv, task) {
            done <- true
        } else {
            work <- task
        }
    }
}
```

The deck closes the pattern with one more variation: servers arriving on a channel of their own, with an `exit` channel added so the goroutine watching that channel has a defined way to stop.

**Hint: Make sure you know why and when each goroutine will exit.**

## Pattern 3: Replicated Service Client

The third pattern is a client for a replicated service: make a request on any available server, and since any single server may be down, the client must be able to try others. The interface — `Init(servers []string, callOne func(string, Args) Reply)` and `Call(args Args) Reply` — allows multiple goroutines to call `Call` concurrently. The client keeps the server list and `callOne`, plus a mutex-guarded `prefer` index remembering the server that answered last time.

**Hint: Use a mutex if that is the clearest way to write the code.**

`Call` runs the request in its own goroutine and waits with a timeout. The `done` channel is buffered with capacity 1, so the goroutine can complete its send and exit even if `Call` has already given up on it — the send does not require a receiver. The full version tries every server in turn, starting from the preferred one, launches a goroutine per server, and returns the first reply; `done` is buffered to `len(c.servers)` so every launched goroutine can send its result and exit even after `Call` has returned with an earlier reply. Whichever server answered is remembered as the new `prefer` — the goto jumps past the remaining attempts straight to the bookkeeping:

```go
    c.mu.Lock()
    prefer := c.prefer
    c.mu.Unlock()

    done := make(chan result, len(c.servers))

    const timeout = 1 * time.Second
    t := time.NewTimer(timeout)
    defer t.Stop()

    var r result
    for off := range c.servers {
        id := (prefer + off) % len(c.servers)
        go func() {
            done <- result{id, c.callOne(c.servers[id], args)}
        }()

        select {
        case r = <-done:
            goto Done
        case <-t.C:
            // timeout
            t.Reset(timeout)
        }
    }

    r = <-done
Done:
    c.mu.Lock()
    c.prefer = r.serverID
    c.mu.Unlock()
    return r.reply
```

After each timeout the timer is reset, so the next server gets a fresh second.

**Hints: Use goroutines to let independent concerns run independently. Stop timers you don't need. (Before Go 1.23, an unstopped timer was never garbage-collected; Go 1.23 made unreferenced timers collectable, fixing this particular leak.) Know why and when each goroutine will exit, and why and when each communication will proceed. Use a goto if that is the clearest way to write the code.**

## Pattern 4: Protocol Multiplexer

The last pattern multiplexes concurrent calls over a service that only handles one request in flight at a time. A `Service` can `Send` a request and `Recv` a reply; `Send` and `Recv` must each not be called concurrently with themselves; and `ReadTag` extracts the muxing identifier that matches a reply to its request — `Init(Service)` plus `Call(Msg) Msg`, callable from many goroutines at once.

The mux combines all three tools. A `sendLoop` goroutine drains a `send` channel and calls `Send` one request at a time, satisfying "Send must not be called concurrently with itself". A `recvLoop` goroutine is the sole caller of `Recv`; when a reply arrives it reads the tag, looks the waiting caller up in a `pending` map, and hands the reply over. `Call` registers its `done` channel in `pending` under the mutex, queues the request, and blocks on `done`:

```go
type Mux struct {
    srv Service
    send chan Msg

    mu sync.Mutex
    pending map[int64]chan Msg
}

func (m *Mux) Init(srv Service) {
    m.srv = srv
    m.pending = make(map[int64]chan Msg)
    go m.sendLoop()
    go m.recvLoop()
}

func (m *Mux) sendLoop() {
    for args := range m.send {
        m.srv.Send(args)
    }
}

func (m *Mux) recvLoop() {
    for {
        reply := m.srv.Recv()
        tag := m.srv.ReadTag(reply)

        m.mu.Lock()
        done := m.pending[tag]
        delete(m.pending, tag)
        m.mu.Unlock()

        if done == nil {
            panic("unexpected reply")
        }
        done <- reply
    }
}

func (m *Mux) Call(args Msg) (reply Msg) {
    tag := m.srv.ReadTag(args)
    done := make(chan Msg, 1)
    m.mu.Lock()
    if m.pending[tag] != nil {
        m.mu.Unlock()
        panic("mux: duplicate call tag")
    }
    m.pending[tag] = done
    m.mu.Unlock()

    m.send <- args
    return <-done
}
```

Each piece is doing exactly one job: goroutines serialize the unsynchronized `Send` and `Recv` operations; channels carry the requests and replies; a mutex plus a map match replies to the right caller. The `done` channels are buffered so that `recvLoop` can deliver a reply even to a `Call` that has already been abandoned.

**Hint: Use goroutines, channels, and mutexes together if that is the clearest way to write the code.**

## The Hints, Collected

The lecture ends by collecting every hint in one list:

- Use the race detector, for development and even production.
- Don't communicate by sharing memory. Share memory by communicating.
- Convert data state into code state when it makes programs clearer.
- Convert mutexes into goroutines when it makes programs clearer.
- Use additional goroutines to hold additional code state.
- Use goroutines to let independent concerns run independently.
- Consider the effect of slow goroutines.
- Know why and when each communication will proceed.
- Know why and when each goroutine will exit.
- Type Ctrl-\ to kill a program and dump all its goroutine stacks.
- Use the HTTP server's /debug/pprof/goroutine to inspect live goroutine stacks.
- Use a buffered channel as a concurrent blocking queue.
- Think carefully before introducing unbounded queuing.
- Close a channel to signal that no more values will be sent.
- Use a mutex if that is the clearest way to write the code.
- Prefer defer for unlocking mutexes.
- Use a goto if that is the clearest way to write the code.
- Use goroutines, channels, and mutexes together if that is the clearest way to write the code.

## Paper Reading Guide

- The assigned reading for this lecture is the article "The Go Programming Language and Environment" (CACM, May 2022), by Russ Cox, Robert Griesemer, Rob Pike, Ian Lance Taylor, and Ken Thompson. Its thesis is that Go succeeded not through technical novelty but by focusing on the overall environment for engineering software: dependencies, scalable development and production, secure-by-default programs, tooling, and long-term compatibility. The "Origins" section explains the scale problems that motivated the language at Google in 2007 — huge shared codebases with quadratic build costs, and multicore machines that existing thread support could not exploit.
- The "Concurrency" section is the direct companion to this lecture: goroutines with small growable stacks multiplexed onto OS threads, channels as typed pipes with implicit back pressure, the multi-way `select` (ideas adapted from Hoare's CSP and the earlier Newsqueak, Alef, and Limbo experiments), the mantra "Do not communicate by sharing memory; instead, share memory by communicating", and the race detector, which is integrated with TSAN for testing and limited production use.
- The "Conclusion" explains why generics were left out of Go for a decade and how Go 1.18 (March 2022) finally added parametric polymorphism — useful background for the reflection question in this lecture's practice about what you would change in the language.
