# 第 5 讲：Go 语言模式（Russ Cox 客座讲座）

> 本页整理自 MIT 6.5840 官方课程讲义（© MIT，Robert Morris / Frans Kaashoek），仅供协会内部非商业学习使用；请配合当讲指定的论文阅读。

## 概述

本讲是 Russ Cox（Go 项目的负责人之一）的客座讲座，题为 "Patterns and Hints for Concurrency in Go"（Go 并发的模式与提示）。讲座并不逐一罗列语言特性，而是完整走通四个设计问题——发布/订阅服务器、任务调度器、复制服务的客户端、协议多路复用器——展示 goroutine、channel、select、互斥锁（mutex）和定时器（timer）如何组合起来解决每一个问题。沿途的每个设计决策都被提炼成一句简短的「提示」，全部提示在讲末汇总成一张清单。在四个模式之前，讲座先展开一个序章例子（解析带引号的字符串），说明 goroutine 本身就能保存程序状态，并演示如何调试「goroutine 永不退出」的程序。

## 并发不是并行

讲座开场就点出一个贯穿全篇的区分：

- 并发（concurrency）：独立执行的进程（process）的组合。
- 并行（parallelism）：多个（可能相互关联的）计算同时执行。

更形象地说：并发关心的是同时**应对**很多事情，并行关心的是同时**做**很多事情。并发程序由多个独立执行的部件组成，这些部件是否碰巧同时运行并不重要；并行则是多个部件真正同时执行时得到的效果，比如在多核处理器上。本讲的模式讲的是如何把程序组织成并发结构；而工作是否并行运行，是另一个层面的问题。

## 序章：用 goroutine 保存状态

本讲前半部分的贯穿示例是一个微型解析器：检查输入是否是一个合法的带引号字符串，也就是是否匹配正则表达式 `/"([^"\\]|\\.)*"/`——一个左双引号，然后是一串普通字符或反斜杠转义字符，最后是一个右双引号。假设有一个 `read()` 函数，每次返回输入中的一个字符（rune）。

最直白的写法是一台显式的状态机（state machine），用一个整型变量记录当前处在语法中的哪个状态：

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

接下来讲稿对这个程序做了一连串改造。第一步，把每个 `read()` 调用移进消费该字符的那个状态，让每个状态自成一体。然后把对数据变量的 `switch` 换成带标号状态之间的显式 `goto` 跳转——解析器在语法中的位置从此由程序计数器自己承担。到这一步，这些标号又能折叠回普通的结构化控制流，因为 `state1` 的含义是「刚消费了一个普通字符」，`state2` 的含义是「下一个应是转义字符」：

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

**提示：当把数据状态（data state）转成代码状态（code state）能让程序更清晰时，就这么做。**

同样的思路在接口形态变化时也能反过来用。假设输入改成了推送式——调用方对每个字符调用一次 `Write` 方法——而不是解析器主动调用 `read()` 的拉取式。没有「阻塞等下一个字符」的手段，上面那个清晰版本就写不出来了，显式的状态变量只能回来：`Write` 方法得对 `state` 字段做 `switch`，每收到一个字符就更新它，并返回一个 `Status`：`NeedMoreInput`、`Success` 或 `BadInput`。

要在推送式接口下保住清晰的代码状态版本，办法是增加一个 goroutine。`quoter` 启动一个 `parse` goroutine，用一对 channel 和它通信：`Write` 把字符发到 `char` 上，然后在 `status` 上等待下一个 `Status`；goroutine 内部，`read` 先交回 `NeedMoreInput`，再阻塞等待下一个字符：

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

现在，parse 这个 goroutine 的程序计数器本身就保存着解析状态：当它阻塞在 `read` 的 `<-q.char` 上时，恰好就是处在「等待更多输入」的状态。`Init` 方法里的 `<-q.status` 负责启动同步，保证第一次 `Write` 到来时 goroutine 已经就位在等待点上。

**提示：用额外的 goroutine 来保存额外的代码状态。**

## 调试卡死的 goroutine

永不退出的 goroutine 虽然廉价，但不是没有代价。讲座演示了一个故意把 goroutine 越积越多的程序：它启动 100 个 goroutine，每个最终都永远阻塞在一个无人接收的非缓冲 channel 的发送上：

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

每个 goroutine 都阻塞在 `h` 里的 `c <- 1` 上，永远无法前进；程序就这样停在那里，带着 100 个卡死的 goroutine（讲稿中的 goroutine 剖析报告显示总共 106 个，包括运行时自己的）。有两个工具可以找到它们。第一个工具：按下 Ctrl-\ 向程序发送 `SIGQUIT` 信号，程序在死去的同时转储每一个 goroutine 的栈，清楚地显示每个 goroutine 卡在哪里：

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

第二个工具：上面程序里对 `net/http/pprof` 的空导入加上 `http.ListenAndServe`，会在 HTTP 上暴露一份实时剖析：对运行中的服务器请求 `/debug/pprof/goroutine`，不必杀死程序就能查看所有存活 goroutine 的栈。

**提示：弄清每个 goroutine 为什么会退出、何时会退出。用 Ctrl-\ 杀掉程序并转储它所有的 goroutine 栈。用 HTTP 服务器的 /debug/pprof/goroutine 查看存活 goroutine 的栈。**

## 模式 1：发布/订阅服务器

第一个完整模式是发布/订阅（publish/subscribe）服务器。接口如下：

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

注意接口已经承诺了两件事：所有订阅者按同一个顺序收到事件，且这个顺序尊重 `Publish` 调用的程序顺序；取消订阅是通过**关闭**（close）订阅者的 channel 来通知的，而不是发送一个特殊的「已取消」事件。

**提示：关闭一个 channel，用它表示「不会再有值发送过来」。**

最直接的实现是一张由互斥锁保护的「订阅者 channel → 布尔值」映射。`Publish` 遍历映射，把事件发给每个订阅者；`Subscribe` 和 `Cancel` 负责增删映射：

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

**提示：解锁互斥锁优先用 defer。**

这个版本的问题在于一个**慢**订阅者会拖垮所有人。`Publish` 持有互斥锁的同时逐个向订阅者发送，所以只要有一个订阅者停止接收，发布者就被卡住——连同发给其他所有订阅者的事件，以及所有 `Subscribe`、`Cancel` 调用。

**提示：考虑慢 goroutine 造成的影响。**

讲稿列出了应对慢 goroutine 的几种设计选项：

- 放慢事件生成（让发布者等慢的消费者）。
- 丢弃事件——订阅者没就绪就丢掉这次投递。标准库里就有这么做的例子，例如 `os/signal` 和 `runtime/pprof`。
- 为每个订阅者排队无限多的事件，让投递可以无限制地落后于生成。

**提示：引入无界排队之前要想清楚。**

下一个实现去掉了互斥锁：给服务器一个独占订阅状态的 goroutine。所有方法都只是把请求发到 channel 上然后等回复——`Publish` 把事件发到 `s.publish` 上；`Subscribe` 和 `Cancel` 发送一个 `subReq`，里面带着订阅者 channel 和一个 `ok` 回复 channel，如果回答是「否」就 panic。`loop` 这个 goroutine 用 `select` 一次处理一个发布、订阅或取消请求，因此不再需要锁来保护映射：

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

**提示：当把互斥锁转成 goroutine 能让程序更清晰时，就这么做。**

可是 `select` 版本仍然是在 `loop` goroutine 里向订阅者投递事件，慢订阅者依旧会卡住整个循环。最后的改进是给每个订阅者隔出一个专属的投递 goroutine：`loop` 的映射改为把每个订阅者指到一条私有 channel，喂给一个 `helper` goroutine，后者排队事件、按订阅者自己的节奏转发——于是向一个订阅者发布事件就只是一次到它 helper 的交接，而 `Cancel` 关闭的是 helper 的输入 channel。helper 本身就是讲稿里教科书式的无界队列：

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

两处细节保证了 helper 的正确性。队列为空时 `sendOut` 和 `next` 保持 nil，而向 nil channel 的发送永远不会就绪，于是 `select` 只是安静地等新输入，而不是在 `q[0]` 上越界崩溃；当 helper 的输入 channel 被关闭并排空后，`in` 被置为 nil，循环会继续把队列里剩余的事件送完，然后关闭订阅者的 channel，把取消通知传播下去。

**提示：用 goroutine 让互不相关的事情各自独立运转。**服务器主循环、每个 helper、每个订阅者现在各按各的节奏推进；只有有限的交接点在同步它们。

## 模式 2：任务调度器

第二个模式：把 `numTask` 个任务调度到一组服务器上，每个任务在某台服务器上以 `call(srv, task)` 运行，任一时刻一台服务器最多跑一个任务，全部任务完成后才返回——签名为 `func Schedule(servers []string, numTask int, call func(srv string, task int))`。

第一种解法把缓冲 channel 当作空闲服务器池使用。把所有服务器填进 `idle`；每个任务从 channel 里取一台服务器，在它上面运行，再把服务器还回 channel。channel 的缓冲恰好等于服务器数量，有容量时发送和接收都不会阻塞——这个 channel 就是在充当一个并发的阻塞队列：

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

**提示：把缓冲 channel 当作并发的阻塞队列来用。**

最后的循环正是让 `Schedule` 等到收工的关键：它一直阻塞到每台服务器都回到池子里，而这恰好发生在最后一个任务完成之时。少了它，`Schedule` 会在任务还在跑的时候就返回。

**提示：用 goroutine 让互不相关的事情各自独立运转；弄清每个 goroutine 为什么会退出、何时会退出。**

讲稿随后把调度器重构成一组固定数量的 worker goroutine 共享一条 `work` channel，并用一个普通整型变量数着结束的 worker——而这一版有数据竞争。worker 们在执行 `done++`，主 goroutine 在轮询循环里反复读取 `done`；worker 彼此之间也在竞争，因为 `done++` 是「读—改—写」，不是原子步骤：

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

`close(work)` 告诉 worker 们不会再有任务了，于是它们的 `range` 循环结束、goroutine 退出——这一步没有问题。

**提示：关闭一个 channel，用它表示「不会再有值发送过来」。**

竞态检测器（race detector）立刻揪出了这个计数器：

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

**提示：使用竞态检测器，开发阶段用，甚至生产环境也用。**

修法是别再共享计数器，改用 channel 汇报完成——channel 上传递的一个值既是通信也是同步，自然就没有可竞争的共享变量了：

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

**提示：不要靠共享内存来通信，而要靠通信来共享内存。**

讲稿接着变换这个设计，展示一旦不知道每次通信「为什么能进行下去」，channel 程序多么容易死锁。其中一版让 worker 在**每个**任务完成后都发 `done <- true`，主 goroutine 数满 `numTask` 次才算完——可主 goroutine 同时还在忙着 `work <- task`。如果所有 worker 都阻塞在发送 `done` 上（还没人接收），而主 goroutine 阻塞在发送 `work` 上（没有 worker 在收），所有 goroutine 都睡了，程序直接死掉：`fatal error: all goroutines are asleep - deadlock!`。讲稿的修法是把生产者挪进它自己的 goroutine——`go func() { for task := range numTask { work <- task }; close(work) }()`——主 goroutine 便可以一边继续喂任务、一边收取 `done` 汇报。另一个办法是给 `work` channel 加上能装下全部任务的缓冲（`make(chan int, numTask)`），喂任务就永远不会阻塞——但这又回到了无界式排队的路子上，所以要想清楚再引入。

**提示：弄清每次通信为什么能进行、何时能进行。**

最后一版让 `call` 返回成功或失败，于是失败的任务可以换一台服务器重试：worker 失败时把任务放回 `work` channel，成功时汇报 `done`。把 `work` 的缓冲设为 `numTask`，就没有任何一方会阻塞在排队上；而 `close(work)` 推迟到全部 `numTask` 个任务都成功之后，重新入队的任务仍能在 worker 收工前被送达：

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

讲稿在模式收尾时又给了一个变体：服务器本身也从一条 channel 到达，并增加一条 `exit` channel，让监听服务器 channel 的那个 goroutine 有了确定的停止方式。

**提示：务必弄清每个 goroutine 为什么会退出、何时会退出。**

## 模式 3：复制服务的客户端

第三个模式是一个复制服务的客户端：向任意一台可用的服务器发起请求，而任何一台服务器都可能宕机，所以客户端必须能换一台再试。接口——`Init(servers []string, callOne func(string, Args) Reply)` 与 `Call(args Args) Reply`——允许多个 goroutine 并发调用 `Call`。客户端保存服务器列表和 `callOne`，外加一个由互斥锁保护的 `prefer` 索引，记住上次应答的那台服务器。

**提示：如果互斥锁是最清晰的写法，就用互斥锁。**

`Call` 把请求放进一个独立的 goroutine 运行，自己带超时地等待。`done` channel 的缓冲是 1，所以即使 `Call` 已经超时放弃，goroutine 依然能把结果发进去然后退出——发送不需要有人接收。完整版从首选服务器开始逐台尝试，每台服务器启动一个 goroutine，谁先应答就用谁的；`done` 的缓冲是 `len(c.servers)`，于是每个启动的 goroutine 即便在 `Call` 已经带着更早的应答返回之后，也都能把结果发进去然后退出。应答的那台服务器被记为新的 `prefer`——goto 直接跳过剩余的尝试，落到收尾的簿记代码：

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

每次超时后定时器都重置，让下一台服务器也有整整一秒的机会。

**提示：用 goroutine 让互不相关的事情各自独立运转；不需要的定时器要停掉（在 Go 1.23 之前，没有停掉的 timer 永远不会被垃圾回收；Go 1.23 起不再被引用的 timer 可以被回收，修掉了这个泄漏）；弄清每个 goroutine 为什么会退出、何时会退出，以及每次通信为什么能进行、何时能进行；如果 goto 是最清晰的写法，就用 goto。**

## 模式 4：协议多路复用器

最后一个模式：在一个同一时刻只处理一个在途请求的服务之上，多路复用并发调用。`Service` 能 `Send` 一个请求、`Recv` 一个应答，这两个方法各自都不得并发调用，而 `ReadTag` 取出把应答与请求配对的多路标识——多路复用器对外提供 `Init(Service)` 和 `Call(Msg) Msg`，可被任意多个 goroutine 同时调用。

mux 把三件工具合在一起用。`sendLoop` 这个 goroutine 排干 `send` channel，一次一个地调用 `Send`，满足「Send 不得并发调用」的约束。`recvLoop` 这个 goroutine 是 `Recv` 的唯一调用者；应答到达时它读出 tag，在 `pending` 映射里找到正在等待的调用者，把应答交过去。`Call` 在互斥锁保护下把自己的 `done` channel 登记进 `pending`，把请求排队，然后阻塞在 `done` 上：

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

每个部件只干一件事：goroutine 负责把不可并发的 `Send`、`Recv` 串行化；channel 负责搬运请求和应答；互斥锁加映射负责把应答送到正确的调用者手里。`done` channel 带缓冲，即便某个 `Call` 已经被放弃，`recvLoop` 也能把应答投进去。

**提示：如果 goroutine、channel、互斥锁合在一起用是最清晰的写法，那就一起用。**

## 提示一览

讲座最后把所有提示汇总成一张清单：

- 使用竞态检测器，开发阶段用，甚至生产环境也用。
- 不要靠共享内存来通信，而要靠通信来共享内存。
- 当把数据状态转成代码状态能让程序更清晰时，就这么做。
- 当把互斥锁转成 goroutine 能让程序更清晰时，就这么做。
- 用额外的 goroutine 来保存额外的代码状态。
- 用 goroutine 让互不相关的事情各自独立运转。
- 考虑慢 goroutine 造成的影响。
- 弄清每次通信为什么能进行、何时能进行。
- 弄清每个 goroutine 为什么会退出、何时会退出。
- 用 Ctrl-\ 杀掉程序并转储它所有的 goroutine 栈。
- 用 HTTP 服务器的 /debug/pprof/goroutine 查看存活 goroutine 的栈。
- 把缓冲 channel 当作并发的阻塞队列来用。
- 引入无界排队之前要想清楚。
- 关闭一个 channel，用它表示「不会再有值发送过来」。
- 如果互斥锁是最清晰的写法，就用互斥锁。
- 解锁互斥锁优先用 defer。
- 如果 goto 是最清晰的写法，就用 goto。
- 如果 goroutine、channel、互斥锁合在一起用是最清晰的写法，那就一起用。

## 论文阅读指南

- 本讲指定的阅读材料是文章 "The Go Programming Language and Environment"（《Go 编程语言与环境》，CACM 2022 年 5 月号），作者是 Russ Cox、Robert Griesemer、Rob Pike、Ian Lance Taylor 和 Ken Thompson。文章的核心论点是：Go 的成功不靠技术上的新奇，而靠专注改善软件工程的整体环境——依赖管理、可扩展的开发与部署、默认安全的程序、工具链和长期兼容性。"Origins" 一节解释了 2007 年 Google 内部催生这门语言的规模难题：编译开销随代码库平方级增长的巨型共享代码库，以及现有线程机制吃不下的多核机器。
- "Concurrency" 一节是本讲的直接延伸阅读：goroutine 以几 KB 的可增长栈复用到操作系统线程上；channel 是自带隐式背压（back pressure）的有类型管道；多路 `select`（思想源自 Hoare 的 CSP 以及更早的 Newsqueak、Alef、Limbo 实验）；那句口号「不要靠共享内存来通信，而要靠通信来共享内存」；以及与 TSAN 集成、可用于测试和有限生产用途的竞态检测器。
- "Conclusion" 一节解释了泛型为何被搁置十年，以及 Go 1.18（2022 年 3 月）最终如何加入参数化多态——这正是回答本讲练习里「你想改变 Go 的什么」时的好素材。
