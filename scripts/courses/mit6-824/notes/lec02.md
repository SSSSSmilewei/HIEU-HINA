# 第 2 讲：RPC 与线程

> 本页整理自 MIT 6.5840 官方课程讲义（© MIT，Robert Morris / Frans Kaashoek），仅供协会内部非商业学习使用；请配合当讲指定的论文阅读。

## 本讲主题：实现分布式系统

今天的主题是实现分布式系统，以及做实验所需的 Go 编程。我们会讲 Go 的线程和网络爬虫（web crawler），然后是 Go 的 RPC。细节虽然是 Go 特有的，但概念非常重要，也远不止用于 Go。

为什么用 Go？Go 对线程有很好的支持，RPC 也很方便；它类型安全、内存安全，还有垃圾回收（garbage collection），不存在「释放后使用（use-after-free）」的问题——线程加上垃圾回收，这个组合尤其诱人！Go 不算复杂，而且常被用来构建分布式系统。过完官方教程后，把 https://golang.org/doc/effective_go.html 放在手边。

## 线程

线程是一种有用的组织工具，但也容易出岔子。Go 把它叫 goroutine；其他语言都叫线程（thread）。

线程是「执行的线程（thread of execution）」：线程让一个程序能同时做多件事。每个线程都像一段普通的非线程程序那样串行执行；线程之间共享内存。每个线程自有一份状态：程序计数器（program counter）、寄存器和栈（stack）。

为什么需要线程？三个常见理由：

- I/O 并发：客户端可以同时向多台服务器发出请求，一起等回复；服务器可以同时处理多个客户端请求——每个请求都可能阻塞，而在等磁盘为客户端 X 读数据的工夫，正好可以转去处理客户端 Y 的请求。
- 多核性能：线程让代码可以在多个核上真正并行执行。
- 方便：随手就能写个后台循环，比如每秒检查一次每个 worker 是否还活着。

线程有替代品吗？有：在单个线程里显式地交替推进各项活动——通常称为「事件驱动（event-driven）」代码。你要为每个活动（例如每个客户端请求）维护一张状态表，然后跑一个「事件」循环：检查每个活动有没有新输入（比如服务器的回复到了）、为每个活动做下一步、更新状态。事件驱动能带来 I/O 并发，还省掉了线程的开销（这开销可以很大），但它拿不到多核加速，而且写起来很痛苦。

## 线程的挑战

第一个挑战是安全地共享数据。如果两个线程同时执行 n = n + 1，或者一个线程在读、另一个在自增，会怎样？这就是「竞态（race）」：两个线程同时使用同一块内存，其中一个（或两个）在写。竞态往往就是 bug。解法：加锁（Go 的 sync.Mutex），或者干脆避免共享可变数据。

第二个挑战是线程间的协调。一个线程在生产数据、另一个在消费数据时：消费者如何等待（并释放 CPU）？生产者如何唤醒消费者？工具：Go 的通道（channel）、sync.Cond，或 sync.WaitGroup。

第三个挑战是死锁（deadlock）：一组线程互相等待，形成一个环——可能经由锁、通道或 RPC。

## 线程案例研究：网络爬虫

我们以教程里的网络爬虫作为线程的例子。什么是网络爬虫？目标是抓取所有网页——比如喂给索引器做索引。你给它一个起始网页，它递归地沿着所有链接爬下去；但同一个页面不能抓两次，也不能绕进环里出不来。

爬虫要面对三个挑战：

- 利用 I/O 并发：网络延迟比网络容量更卡脖子——互联网延迟可能在 0.1 秒这个量级（受光速等物理限制），而吞吐量却可达 MB/s 甚至 GB/s。要提高每秒抓取的 URL 数，就必须并行抓取许多页面——所以我们要用线程来并发。
- 每个 URL 只抓*一次*：重复抓取浪费网络带宽、会陷入链接环，对远程服务器也不友好。所以爬虫必须记住哪些 URL 已经访问过。
- 知道什么时候算抓完了。

我们会看三种解法（crawler.go 在课程日程页上）：串行爬虫；靠共享数据协调的并发爬虫；以及靠通道协调的并发爬虫。

三种爬虫都通过 Fetcher 接口抓取页面（日程页上的完整文件还带一个返回预设结果的 fake fetcher，以及把三种爬虫各跑一遍的 main()）：

```go
//
// Fetcher
//

type Fetcher interface {
	// Fetch returns a slice of URLs found on the page.
	Fetch(url string) (urls []string, err error)
}
```

## 串行爬虫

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

串行爬虫通过 Serial 的递归调用做深度优先遍历。「fetched」这个 map 负责避免重复、打断循环；它是按引用传递的单个 map，调用者能看到被调用者的更新。当所有递归出来的链接都探索完，爬虫就算结束——在这里这一点很容易判断。

问题在于：它一次只抓一个页面——太慢。能不能直接在 Serial() 调用前加一个「go」？会发生什么？动手试试……结果如何？两件事会出岔子：没有任何人等这些新起的 goroutine，程序可能在抓取还没做完时就退出，大多数页面根本没被抓到；而且共享的 fetched map 现在被多个 goroutine 未经任何同步地读写——这是竞态。

## 用互斥锁的并发爬虫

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

这个版本为每次页面抓取创建一个线程，带来大量并发抓取和更高的抓取速率。「go func」会创建一个 goroutine 并让它跑起来；这里的「func…」是个匿名函数。

各线程共享 fs.fetched 这个 map，因此任何给定页面都只有一个线程会去抓。那 testAndSet() 里的互斥锁（Lock() 和 Unlock()）是干什么的？一个原因：两个线程可能同时对同一个 URL 调用 ConcurrentMutex()——因为两个不同页面都链接到了同一个 URL。没有锁的话，T1 读 fetched[url]，T2 也读 fetched[url]；两者都看到该 URL 还没抓过（fetched[url] = false）；于是抓了两遍——错了。互斥锁让其中一个等待，另一个把「检查 + 设置」一起做完，于是只有一个线程会看到 fetched[url] == false。我们说「这把锁保护了 fs.fetched」——但注意，Go 并不会强制锁和数据之间有任何对应关系！加锁和解锁之间的代码，常被称作「临界区（critical section）」。

另一个原因：map 在内部是个复杂的数据结构（树？可扩容的哈希表？）。并发的写写可能破坏它的内部不变量，并发的读写则可能让读直接崩溃。

要是把 Lock() 和 Unlock() 注释掉会怎样？跑 `go run crawler.go`：它总是正常吗？总是出错吗？为什么？都不一定——竞态是不确定的，程序可能看起来正常、实际已经坏了。改跑 `go run -race crawler.go`：竞态检测器（race detector）即使在输出正确时也能检测出竞态！那要是忘了 Unlock() 呢？死锁。

ConcurrentMutex 爬虫怎么知道自己结束了？靠 sync.WaitGroup——它本质上是个计数器。Wait() 等待所有 Add() 都被相应的 Done() 抵消，也就是等所有子线程结束。如果把 goroutine 的树状结构画在（带环的）URL 图上，树里每个节点各有一个 WaitGroup。那么在最坏情况下，同时可能存在多少个线程？

## 用通道的并发爬虫

先讲 Go 通道的基本概念。通道是一个对象：`ch := make(chan int)`。通道让一个线程可以把一个对象发给另一个线程：`ch <- x`——发送方会一直等到某个 goroutine 来接收。还有 `y := <- ch`——接收方会一直等到某个 goroutine 来发送。也可以写 `for y := range ch`。通道既传数据、又做同步；多个线程可以在同一个通道上收发；一次发送加一次接收耗时不到一微秒——相当便宜。记住：发送方会阻塞，直到接收方收到——通道是「同步（synchronous）」的——所以小心死锁。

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

coordinator() 为每个页面抓取创建一个 worker goroutine。每个 worker() 把该页面的 URL 切片发到唯一的通道上；多个 worker 往同一个通道发送，coordinator() 从通道里读 URL 切片。coordinator 在哪一行等待？它等待时占 CPU 吗？不占——在通道上接收会让 goroutine 阻塞，并不空转烧 CPU。

注意这里没有递归：所有 worker 都由 coordinator() 创建。再注意：不需要给 fetched map 加锁，因为它没有被共享！coordinator 怎么知道结束了？它用 n 记录 worker 的数量；每个 worker 恰好在通道上发送一项。这个通道干了两件事：传递值（通信），以及通报事件（比如线程结束）。

为什么多个线程用同一个通道是安全的？因为通道的实现内部自带同步——Go 运行时替你加好了锁——所以并发的发送方和接收方都安全。

这算不算竞态：worker 线程修改（创建）了 URL 切片，coordinator 再去用它？worker 只在发送*之前*写这个切片，coordinator 只在接收*之后*读它。所以两者不可能同时使用这个切片——没有竞态。

为什么 ConcurrentChannel() 要专门为 "ch <- …" 起一个 goroutine？如果去掉这个 goroutine、直接发送起始 URL 会怎样？这个通道不带缓冲，发送会阻塞，直到 coordinator 的循环来接收它——可 coordinator 的循环根本还没开始跑。死锁：种子发送必须与 coordinator 并发进行。

## 用锁还是用通道？

什么时候用共享加锁，什么时候用通道？大多数（所有？）问题用两种风格都能解。哪种最顺手，取决于程序员怎么想：如果程序的核心是共享的*状态*，共享加锁合适；如果核心是*通信*，通道合适。对 6.824 的实验，我推荐用 sync.Mutex 和 sync.Cond 来管理共享状态。

## 远程过程调用（RPC）

RPC 是分布式系统机器里的关键部件；所有实验都要用 RPC。目标是让客户端/服务器之间的通信好写：RPC 藏起网络协议的细节，把数据（字符串、数组、map 等等）转换成「线上格式（wire format）」，并换来可移植性与互操作性。

一次 RPC 交换长这样：

```
  Client             Server
    request--->
       <---response
```

两边的软件结构是这样的：

```
  client app        handler fns
   stub fns         dispatcher
   RPC lib           RPC lib
     net  ------------ net
```

## Go RPC 示例：kv.go

日程页上有 kv.go：一个玩具键值存储服务器——Put(key, value) 与 Get(key) → value——用的是 Go 的 RPC 库。通用套路：为每个服务端处理函数声明一个 Args 结构体和一个 Reply 结构体：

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

客户端这边，connect() 里的 Dial() 建立到服务器的 TCP 连接。get() 和 put() 是客户端的「桩（stub）」。Call() 请求 RPC 库代为发起调用：你给出连接、函数名、参数，以及放回复的地方。库会把参数编组（marshal）成报文、发出请求、等待，再把回复反编组（unmarshal）回来。Call() 的返回值表示它是否收到了回复；通常你还会另设一个 reply.Err，表示服务层面的失败。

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

服务器这边，Go 要求服务器声明一个对象、把它的方法作为 RPC 处理函数；服务器把该对象注册到 RPC 库，然后接受 TCP 连接并交给 RPC 库处理。对每个请求，RPC 库读取请求、为它创建一个新 goroutine、把请求反编组、按名字查到注册的对象（在 Register() 建立的表里）、调用对象上的同名方法（分发 dispatch）、把回复编组、写回 TCP 连接。

服务器的 Get() 和 Put() 处理函数必须加锁，因为 RPC 库为每个请求创建一个新 goroutine；它们读取参数、修改回复。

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

## 几个细节

绑定（binding）：客户端怎么知道该跟哪台服务器通信？对 Go 的 RPC 来说，服务器的名字/端口是 Dial 的参数。大型系统里则有某种名字服务或配置服务器。

编组（marshalling）：把数据格式化成报文。Go 的 RPC 库可以传字符串、数组、对象、map 等等。传指针时，Go 拷贝的是指针所指的数据。通道和函数没法传。而且库只编组导出字段——即首字母大写的字段。

## RPC 的故障处理

RPC 必须应对故障：丢包、断网、服务器太慢、服务器崩溃。在客户端的 RPC 库看来，故障是什么样子？客户端收不到服务器的任何回应。而关键在于：客户端*并不*知道服务器到底见没见到这个请求！也许服务器根本没收到请求；也许服务器执行了，但在发回复前一刻崩溃了；也许服务器执行了，但网络在回复送达前一刻断了。远程过程调用和单机上的过程调用行为不一样！这是实现分布式系统时反复出现的难题。

最简单的故障处理方案是「尽力而为（best-effort）RPC」：Call() 等一段时间；没等到回复，就重发请求；如此重试几次；然后放弃并返回错误。问题来了：「尽力而为」好应付吗？

一个特别糟的场景：客户端执行 Put("k", 10); Put("k", 20); 两次调用都「成功」了。这时 Get("k") 会返回什么？假设第一个 Put 的请求在路上耽搁了；客户端超时并重发了它；而这个重复的第一条 Put 在第二个 Put 生效*之后*才送达。于是在那之后 Get("k") 可能返回 10——重发的旧写把新写覆盖掉了，尽管两个 Put 都「成功」。

那「尽力而为」什么时候可以接受？只读操作，以及重复执行无害的操作——例如数据库插入时先检查记录是否已经插过——都可以。

另一类常见语义是「至多一次（at-most-once）」。例如，Go 的 RPC 就是一种简单的至多一次：客户端打开 TCP 连接、把请求写进去，而 Go RPC 从不重发请求——所以服务器不会看到重复的请求。Go RPC 收不到回复时返回错误，可能在（TCP 给出的）超时之后：也许服务器没看到请求，也许服务器处理了请求、但在回复传回之前服务器或网络坏掉了。实验会探索实现至多一次的其他方式——完全不重试对复制的服务器来说太苛刻了，你总希望在第一个副本失效时能换一个副本重试。

## 论文阅读指南

本讲没有指定论文：官方指定的阅读是 Go 在线教程，配套的「思考题」就是教程里的爬虫练习；另外要看一看 Go 的 RPC 包文档，实验 1 就要用它。建议关注：

- 过一遍 A Tour of Go 的并发部分（goroutine、channel、sync.Mutex、sync.WaitGroup），然后用两种风格亲手做一遍爬虫练习——共享状态加互斥锁的版本，和用通道的版本。
- 带着「happens-before」读 Go 内存模型（https://golang.org/ref/mem/ ）：正是这条精确的规则告诉你，为什么本讲练手题里那段不加同步的标志位轮询代码是错的，以及为什么通道的收发、锁的加解锁能建立起你需要的顺序关系。
- 在 Go 的 net/rpc 包文档里，对照 kv.go 示例把 Dial / Call / Register / ServeConn 的流程走一遍——实验 1 里你要调用的正是这一套 API。
- 翻一翻 Effective Go（https://golang.org/doc/effective_go.html ）里的惯用法：这是课程在教程之外推荐的参考。
