# Lecture 2: RPC and Threads

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

## Today's Topic: Implementing Distributed Systems

Today's topic is implementing distributed systems — and the Go programming you will need for the labs. We will look at Go threads and the web crawler, then at Go RPC. The details are Go-specific, but the concepts are important and widely used far beyond Go.

Why Go? Go has good support for threads, and convenient RPC; it is type- and memory-safe, and garbage-collected, so there are no use-after-freeing problems — threads plus a garbage collector is a particularly attractive combination! Go is not too complex, and it is often used to build distributed systems. After you have worked through the tutorial, keep https://golang.org/doc/effective_go.html at hand.

## Threads

Threads are a useful structuring tool, but they can be tricky. Go calls them goroutines; everyone else calls them threads.

A thread is a "thread of execution": threads allow one program to do many things at once. Each thread executes serially, just like a non-threaded program; the threads share memory. Each thread carries some per-thread state: a program counter, registers, and a stack.

Why threads? Three common reasons:

- I/O concurrency: a client can send requests to many servers in parallel and wait for all the replies at once; a server can process many simultaneous client requests — each request may block, and while waiting for the disk to read data for client X, the server can go process a request from client Y.
- Multicore performance: threads let you execute code in parallel on several cores.
- Convenience: it is easy to write, say, a background loop that once per second checks whether each worker is still alive.

Is there an alternative to threads? Yes: write code that explicitly interleaves activities in a single thread — usually called "event-driven" code. You keep a table of state about each activity (for example, each client request), and run one "event" loop that checks for new input for each activity (such as the arrival of a reply from a server), does the next step for each activity, and updates the state. Event-driven code can get you I/O concurrency, and it eliminates thread costs (which can be substantial), but it doesn't get you multi-core speedup, and it is painful to program.

## Threading Challenges

The first challenge is sharing data safely. What if two threads do n = n + 1 at the same time, or one thread reads a variable while another increments it? That is a "race": two threads using the same memory at the same time, with one (or both) writing. Races are often bugs. The cures: locks (Go's sync.Mutex), or avoiding shared mutable data altogether.

The second challenge is coordination between threads. If one thread is producing data and another is consuming it, how can the consumer wait (and release the CPU)? How can the producer wake the consumer up? The tools: Go channels, or sync.Cond, or sync.WaitGroup.

The third challenge is deadlock: a cycle of threads waiting for each other — via locks, or channels, or RPC.

## A Threading Case Study: The Web Crawler

Let's look at the tutorial's web crawler as a threading example. What is a web crawler? The goal is to fetch all web pages — for example, to feed them to an indexer. You give it a starting web page, and it recursively follows all the links it finds; but it must not fetch any given page more than once, and it must not get stuck in cycles.

The crawler faces three challenges:

- Exploit I/O concurrency: network latency is more limiting than network capacity — internet latency might be 0.1 seconds (due to the speed of light and so on), while throughput might be MB/s or even GB/s. To increase the number of URLs fetched per second, the crawler must fetch many pages in parallel — so we will use threads for concurrency.
- Fetch each URL only *once*: re-fetching wastes network bandwidth, walks into link cycles, and is unkind to remote servers. So the crawler needs to remember which URLs it has visited.
- Know when it is finished.

We'll look at three solutions (crawler.go is on the schedule page): a serial crawler; a concurrent crawler that coordinates via shared data; and a concurrent crawler that coordinates via channels.

All three crawlers fetch pages through the Fetcher interface (the full file on the schedule page also has a fake fetcher with canned results, and the main() that runs all three):

```go
//
// Fetcher
//

type Fetcher interface {
	// Fetch returns a slice of URLs found on the page.
	Fetch(url string) (urls []string, err error)
}
```

## The Serial Crawler

```go
//
// Several solutions to the crawler exercise from the Go tutorial
// https://tour.golang.org/concurrency/10
//

//
// Serial crawler
//

func Serial(url string, fetcher Fetcher, fetched map[string]bool) {
	if fetched[url] {
		return
	}
	fetched[url] = true
	urls, err := fetcher.Fetch(url)
	if err != nil {
		return
	}
	for _, u := range urls {
		Serial(u, fetcher, fetched)
	}
}
```

The serial crawler performs a depth-first exploration via the recursive Serial calls. The "fetched" map avoids repeats and breaks cycles; it is a single map passed by reference, so the caller sees the callee's updates. This crawler is finished when all the recursive links have been explored — that is easy to see here.

The problem: it fetches only one page at a time — slow. Can we just put a "go" in front of the Serial() call? What will happen? Let's try it… What happened? Two things go wrong: nothing waits for the spawned goroutines, so the program can exit while the crawl is still in flight and most pages never get fetched; and the shared fetched map is now touched by multiple goroutines without any synchronization — that is a race.

## The Concurrent Crawler with a Mutex

```go
//
// Concurrent crawler with shared state and Mutex
//

type fetchState struct {
	mu      sync.Mutex
	fetched map[string]bool
}

func (fs *fetchState) testAndSet(url string) bool {
	fs.mu.Lock()
	defer fs.mu.Unlock()
	r := fs.fetched[url]
	fs.fetched[url] = true
	return r
}

func ConcurrentMutex(url string, fetcher Fetcher, fs *fetchState) {
	if fs.testAndSet(url) {
		return
	}
	urls, err := fetcher.Fetch(url)
	if err != nil {
		return
	}
	var done sync.WaitGroup
	for _, u := range urls {
		done.Add(1)
		go func(u string) {
			ConcurrentMutex(u, fetcher, fs)
			done.Done()
		}(u)
	}
	done.Wait()
}

func makeState() *fetchState {
	return &fetchState{fetched: make(map[string]bool)}
}
```

This version creates a thread for each page fetch, giving many concurrent fetches and a higher fetch rate. The "go func" creates a goroutine and starts it running; "func…" is an anonymous function.

The threads share the fs.fetched map, so only one thread will fetch any given page. Why the Mutex (the Lock() and Unlock()) in testAndSet()? One reason: two threads may make simultaneous calls to ConcurrentMutex() with the same URL — because two different pages contain a link to the same URL. Without the lock, T1 reads fetched[url] and T2 reads fetched[url]; both see that the URL hasn't been fetched (fetched[url] = false); both fetch — which is wrong. The mutex causes one to wait while the other does both the check and the set, so only one thread sees fetched[url] == false. We say "the lock protects fs.fetched" — but note that Go does not enforce any relationship between locks and data! The code between the lock and the unlock is often called a "critical section".

Another reason: internally, a map is a complex data structure (a tree? an expandable hash table?). Concurrent update/update may wreck its internal invariants, and concurrent update/read may crash the read.

What if we comment out the Lock() and Unlock()? Run `go run crawler.go`: does it always work? Always fail? Why? Neither — races are non-deterministic, so the program may appear to work and still be broken. Run `go run -race crawler.go` instead: the race detector detects races even when the output is correct! And what if we forget the Unlock()? Deadlock.

How does the ConcurrentMutex crawler decide it is done? It uses sync.WaitGroup — basically a counter. Wait() waits for all the Add() calls to be balanced by Done() calls, that is, it waits for all child threads to finish. If you draw the tree of goroutines overlaid on the (cyclic) URL graph, there is one WaitGroup per node in the tree. How many concurrent threads might there be, in the worst case?

## The Concurrent Crawler with Channels

First, the basics of a Go channel. A channel is an object: `ch := make(chan int)`. A channel lets one thread send an object to another thread: `ch <- x` — the sender waits until some goroutine receives. And `y := <- ch` — a receiver waits until some goroutine sends. There is also `for y := range ch`. Channels both communicate and synchronize; several threads can send and receive on the same channel, and a send plus a receive takes less than a microsecond — fairly cheap. Remember: the sender blocks until the receiver receives — channels are "synchronous" — so watch out for deadlock.

```go
//
// Concurrent crawler with channels
//

func worker(url string, ch chan []string, fetcher Fetcher) {
	urls, err := fetcher.Fetch(url)
	if err != nil {
		ch <- []string{}
	} else {
		ch <- urls
	}
}

func coordinator(ch chan []string, fetcher Fetcher) {
	n := 1
	fetched := make(map[string]bool)
	for urls := range ch {
		for _, u := range urls {
			if fetched[u] == false {
				fetched[u] = true
				n += 1
				go worker(u, ch, fetcher)
			}
		}
		n -= 1
		if n == 0 {
			break
		}
	}
}

func ConcurrentChannel(url string, fetcher Fetcher) {
	ch := make(chan []string)
	go func() {
		ch <- []string{url}
	}()
	coordinator(ch, fetcher)
}
```

The coordinator() creates a worker goroutine to fetch each page. Each worker() sends the slice of the page's URLs on the single channel; multiple workers send on that one channel, and coordinator() reads URL slices from it. At what line does the coordinator wait? Does the coordinator use CPU time while it waits? No — receiving on a channel blocks the goroutine without burning CPU.

Note that there is no recursion here: coordinator() creates all the workers. Note also that there is no need to lock the fetched map, because it isn't shared! How does the coordinator know it is done? It keeps a count of workers in n; each worker sends exactly one item on the channel. The channel does two things: communication of values, and notification of events (for example, thread termination).

Why is it safe for multiple threads to use the same channel? Because the channel's implementation is internally synchronized — the Go runtime does the locking for you — so concurrent senders and receivers are safe.

Is this a race: the worker thread modifies (creates) the URL slice, and the coordinator uses it? The worker only writes the slice *before* sending it, and the coordinator only reads it *after* receiving it. So the two cannot use the slice at the same time — there is no race.

Why does ConcurrentChannel() create a goroutine just for "ch <- …"? What if we got rid of the goroutine and sent the starting URL directly? The channel is unbuffered, so that send would block until the coordinator's loop received it — but the coordinator's loop hasn't even started. Deadlock: the seed send has to happen concurrently with the coordinator.

## Locks or Channels?

When should you use sharing and locks, versus channels? Most (all?) problems can be solved in either style. What makes the most sense depends on how the programmer thinks: if the program is fundamentally about shared *state*, sharing and locks fit; if it is about *communication*, channels fit. For the 6.824 labs, I recommend sync.Mutex and sync.Cond for shared state.

## Remote Procedure Call (RPC)

RPC is a key piece of distributed system machinery; all the labs use RPC. The goal is easy-to-program client/server communication: RPC hides the details of network protocols, converts data (strings, arrays, maps, and so on) to a "wire format", and buys portability and interoperability.

An RPC exchange looks like this:

```
  Client             Server
    request--->
       <---response
```

And here is the software structure on the two sides:

```
  client app        handler fns
   stub fns         dispatcher
   RPC lib           RPC lib
     net  ------------ net
```

## A Go RPC Example: kv.go

The schedule page has kv.go: a toy key/value storage server — Put(key, value) and Get(key) → value — using Go's RPC library. The common pattern is to declare an Args struct and a Reply struct for each server handler:

```go
//
// Common RPC request/reply definitions
//

type PutArgs struct {
	Key   string
	Value string
}

type PutReply struct {
}

type GetArgs struct {
	Key string
}

type GetReply struct {
	Value string
}
```

On the client side, connect()'s Dial() creates a TCP connection to the server. get() and put() are client "stubs". Call() asks the RPC library to perform the call: you specify the connection, the function name, the arguments, and the place to put the reply. The library marshals the arguments, sends the request, waits, and unmarshals the reply. The return value from Call() indicates whether it got a reply; you usually also have a reply.Err to indicate service-level failure.

```go
//
// Client
//

func connect() *rpc.Client {
	client, err := rpc.Dial("tcp", ":1234")
	if err != nil {
		log.Fatal("dialing:", err)
	}
	return client
}

func get(key string) string {
	client := connect()
	args := GetArgs{ key }
	reply := GetReply{}
	err := client.Call("KV.Get", &args, &reply)
	if err != nil {
		log.Fatal("error:", err)
	}
	client.Close()
	return reply.Value
}

func put(key string, val string) {
	client := connect()
	args := PutArgs{ key, val }
	reply := PutReply{}
	err := client.Call("KV.Put", &args, &reply)
	if err != nil {
		log.Fatal("error:", err)
	}
	client.Close()
}
```

On the server side, Go requires the server to declare an object with methods as RPC handlers. The server registers that object with the RPC library, then accepts TCP connections and gives them to the RPC library. For each request, the RPC library reads the request, creates a new goroutine for it, unmarshals the request, looks up the named object (in the table created by Register()), calls the object's named method (the dispatch), marshals the reply, and writes the reply on the TCP connection.

The server's Get() and Put() handlers must lock, since the RPC library creates a new goroutine for each request; they read the arguments and modify the reply.

```go
//
// Server
//

type KV struct {
	mu   sync.Mutex
	data map[string]string
}

func server() {
	kv := &KV{data: map[string]string{}}
	rpcs := rpc.NewServer()
	rpcs.Register(kv)
	l, e := net.Listen("tcp", ":1234")
	if e != nil {
		log.Fatal("listen error:", e)
	}
	go func() {
		for {
			conn, err := l.Accept()
			if err == nil {
				go rpcs.ServeConn(conn)
			} else {
				break
			}
		}
		l.Close()
	}()
}

func (kv *KV) Get(args *GetArgs, reply *GetReply) error {
	kv.mu.Lock()
	defer kv.mu.Unlock()

	reply.Value = kv.data[args.Key]

	return nil
}

func (kv *KV) Put(args *PutArgs, reply *PutReply) error {
	kv.mu.Lock()
	defer kv.mu.Unlock()

	kv.data[args.Key] = args.Value

	return nil
}
```

```go
//
// main
//

func main() {
	server()

	put("subject", "6.5840")
	fmt.Printf("Put(subject, 6.5840) done\n")
	fmt.Printf("get(subject) -> %s\n", get("subject"))
}
```

## A Few Details

Binding: how does the client know what server computer to talk to? For Go's RPC, the server name/port is an argument to Dial. Big systems have some kind of name or configuration server.

Marshalling: formatting data into packets. Go's RPC library can pass strings, arrays, objects, maps, and so on. Go passes pointers by copying the pointed-to data. You cannot pass channels or functions. And the library marshals only exported fields — fields whose names begin with a capital letter.

## RPC Failures

RPC has to cope with failures: a lost packet, a broken network, a slow server, a crashed server. What does a failure look like to the client RPC library? The client never sees a response from the server. And crucially, the client does *not* know whether the server saw the request! Maybe the server never saw the request; maybe the server executed it and crashed just before sending the reply; maybe the server executed it, but the network died just before the reply was delivered. A remote procedure call doesn't behave the same as a procedure call on a single machine! This is a recurring challenge in implementing distributed systems.

The simplest failure-handling scheme is "best-effort RPC": Call() waits for a response for a while; if none arrives, it re-sends the request; it does this a few times; then it gives up and returns an error. Question: is "best effort" easy for applications to cope with?

A particularly bad situation: the client executes Put("k", 10); Put("k", 20); and both calls succeed. What will Get("k") yield? Suppose the first Put's request is delayed; the client times out and re-sends it; and the duplicate of the first Put arrives after the second Put was applied. A later Get("k") can then yield 10 — the re-sent old write has overwritten the newer one, even though both Puts "succeeded".

Is best effort ever OK? Yes: for read-only operations, and for operations that it is harmless to repeat — for example, a database insert that checks whether the record has already been inserted.

Other common semantics are "at-most-once". For example, Go's RPC is a simple form of at-most-once: the client opens a TCP connection, writes the request to it, and Go RPC never re-sends a request — so the server won't see duplicate requests. Go RPC code returns an error if it doesn't get a reply, perhaps after a timeout (from TCP): perhaps the server didn't see the request, or perhaps the server processed the request but the server or network failed before the reply came back. The labs explore other ways of implementing at-most-once — no retry at all is too restrictive for replicated servers, since you would like to be able to retry at another replica if the first replica fails.

## Paper Reading Guide

This lecture has no assigned paper: the assigned reading is the online Go tutorial, whose assigned "question" is the crawler exercise; you should also take a look at the documentation of Go's RPC package, which you will use in Lab 1. Suggested focus:

- Work through the concurrency half of A Tour of Go (goroutines, channels, sync.Mutex, sync.WaitGroup), then do the crawler exercise yourself in both styles — shared state with a mutex, and channels.
- Read the Go memory model (https://golang.org/ref/mem/) with "happens-before" in mind: it is the precise rule that tells you why the unsynchronized flag-checking code in this lecture's practice problems is broken, and why channel send/receive or mutex Lock/Unlock create the ordering you need.
- In the documentation of Go's net/rpc package, trace how the kv.go example maps onto Dial / Call / Register / ServeConn — that is exactly the API you will call in Lab 1.
- Skim Effective Go (https://golang.org/doc/effective_go.html) for the idioms: it is the reference the course recommends after the tutorial.
