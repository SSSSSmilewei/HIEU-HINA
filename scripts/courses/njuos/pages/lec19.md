> 本页讲义由海纳协会依据蒋炎岩老师 2026 春季学期第 19 讲的官方幻灯片（jyywiki.cn，CC BY-NC 4.0）与 B 站课堂录播整理编纂成文；幻灯片为提纲，本页补全了讲解与例子，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## 第 19 讲：异步编程模型

### 19.1 线程的代价：想要「随时随地」的并行

并行编程的核心工具是计算图：spawn 出若干执行流，join 等待它们汇合。上一讲我们用这套模型实现了并行的 malloc——小对象走线程本地的 slab，fast path 完全不进内核。本讲先回答一个一直被绕开的问题：这一切的代价是什么？

线程是需要占用资源的。首先是内存：每个线程都有自己的栈，内核还要为它维护各种数据结构——/proc/[pid]/ 目录下的那些文件，就是这些数据结构在文件系统里的投射；此外还有 pid 这样的「资源」，数量有限、用完就要循环回收。切换的代价更隐蔽：从一个线程切到另一个，要陷入内核，保存与恢复寄存器、切换栈和地址空间，缓存和 TLB 还会因此被污染。把这些开销加在一起，spawn 与 join 的代价远大于一次函数调用。

但我们想要的是「随时随地」的并行计算：把一个函数丢到后台去算，就应该像调用函数一样便宜。面对这个矛盾，业界交出了两份答卷：

```text
// Approach I: lightweight threads
t1 = spawn(f); t2 = spawn(g); t3 = spawn(h);
join(t1); join(t2); join(t3);
// Approach II: asynchronous programming
j1 = enqueue_job(f); j2 = enqueue_job(g); j3 = enqueue_job(h);
wait_job_complete(j1); wait_job_complete(j2); wait_job_complete(j3);
```

方案一让 spawn/join 本身变轻，把「线程」搬进用户空间；方案二改变编程模型，用异步的方式描述计算图。两条路线看似相异，最后会在同一个思想会师，本讲把它们各走一遍。

### 19.2 方案一：协程、yield 与 goroutine

协程的思路是放弃中断驱动的上下文切换：编程界面仍然是 spawn 和 join，但执行流只在主动 yield 时才切换到别的协程。切换发生在用户空间——不进内核、不动页表，代价接近一次函数调用。实现上既可以直接切换栈，也可以让编译器把函数的运行时状态封存起来（类似闭包）——Python generator 和 C++20 协程走的是后一条路，代价是嵌套 yield 的实现变得相当麻烦。

用 generator 模拟「线程」，整个程序就像一个小型操作系统模拟器：

```text
threads = [T_worker(i) for i in range(1000000)]
while True:
    random.choice(threads).send(None)
```

一百万个执行流在用户空间里被随机调度，只要每个执行流自己足够小，内存完全装得下。但这个设计有一个致命缺点：整个进程在操作系统眼里只有一个执行流，一旦某个协程发起需要长时间等待的系统调用——sleep、阻塞的 read——进程连同所有协程一起卡住。更糟的是 mutex_lock 加 yield 的组合会复现 AA 型死锁：等待锁的协程一遍遍把 CPU 让出去，持锁的协程却永远得不到运行机会。

解决方法是异步 I/O。open(2) 的 O_NONBLOCK 标志让系统调用不再与 I/O 的完成同步：read 可能返回收到的字节，也可能返回 -1 并置上 EAGAIN——「现在没有数据，别在这里等我」。这时协程就可以安心 yield，把 CPU 让给别的协程。配套接口还有一族：epoll 能同时监视成千上万个文件描述符；timerfd 把定时器做成 fd；eventfd 把「事件通知」做成 fd；io_uring 则更进一步把 I/O 请求本身变成队列。它们无一例外都设计成 fd，于是都能被同一个 epoll 统一监听：主循环 epoll 等事件，事件到来就唤醒对应的协程。站在操作系统设计者的视角，这套 API 的形状显得非常自然。

更聪明的做法是让编译器代劳。程序员脑子里最舒服的模型永远是「线程 + 阻塞 I/O」：sleep(1)、read(fd, buf, size)。如果允许编译器把阻塞调用改写成「登记唤醒条件，然后 yield」：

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

于是每个 CPU 上常驻一个操作系统级的 worker thread 充当调度器：协程要睡了，调度器立刻切换到下一个就绪的协程；epoll 报告某个 fd 就绪，调度器再唤醒等待它的协程。用起来像线程一样自然，跑起来像协程一样轻量——恭喜你，你发明了 goroutine。

goroutine 之间的同步与通信，Go 给出了与教科书不同的答案。Effective Go 的名言：不要通过共享内存来通信，而要通过通信来共享内存。信号量、条件变量只实现了「同步」，没有实现「通信」——数据怎么从生产者走到消费者，全靠程序员手工搬运，一次没锁住就是数据竞争。而 UNIX 时代早就有过一个绝妙的机制：管道。(cat *.txt; cat *.cpp) | wc -l 这条命令里，数据何时流动、流何时结束，都被管道安排得明明白白——这正是生产者与消费者的同步加通信。Go 把它内建成 channel，由运行时负责同步与缓冲。想想 Go 的设计者正是 UNIX 传统的缔造者 Rob Pike、Ken Thompson 和 Russ Cox，说 Golang 真正继承了 UNIX Philosophy，并不夸张。

课程 demo「Mandelbrot-Go」把整套机制串了起来：多个 goroutine 按行分块并行计算 Mandelbrot 集，worker 通过 done channel 汇报进度；monitor goroutine 用 select 同时监听完成信号与定时器，在终端实现实时预览；最后由 finish channel 通知主线程退出。线程、协程、channel 与 select 配合得严丝合缝——这就是「轻量」该有的样子。

### 19.3 方案二：事件循环与 async/await

方案二要从另一条世界线说起。1995 年 Brendan Eich 加入 Netscape，受命为浏览器设计一门脚本语言；他本人偏爱函数式编程，最后用十天时间把 C、Java、Scheme 和 Self 糅合成 JavaScript，人类命运的齿轮开始转动。这门带着无数历史包袱的语言，却有一个决定性的设计：基于事件的并发。

JavaScript 完全不暴露线程，也禁止任何阻塞 I/O。所有「会发生的事」——鼠标点击、定时器到点、网络应答到达——都排进同一个队列；事件循环按顺序取出事件、调用对应的处理函数，每个处理函数一口气执行完才轮到下一个（run to completion）。这相当于禁止计算图里的任何节点并行执行，却因此把数据竞争从语言层面连根拔除：一门人人零门槛的语言，也就敢让所有人写并发了。

代价是「回调」。网络请求完成后，队列里插入一个事件，调用你预先留下的回调函数——等于动态地向计算图里添加节点。写出来是这样的：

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

A→B→C 的三步顺序逻辑，被硬生生拆成层层嵌套的匿名函数，错误处理散落在每一层的 error 回调里。这就是臭名昭著的「回调地狱」：代码能跑，但没人读得懂。

Promise 把「未来会完成的计算图节点」变成一等公民：.then 把后续节点接到当前节点之后；Promise.all 把一组 Promise 并发执行，并立刻返回一个代表「全部完成」的新 Promise。而最终的答案是语法糖：既然编程语言的设计权在我，为什么不让程序员用同步的写法表达异步流程，剩下的让编译器去头疼？

```text
async function fetchData(token) {
  const response = await fetch(`/api/submissions/?token=${token}`)
  return response.json()
}
await Promise.all([fetchData('1234'), fetchData('5678')])
```

编译器把 async 函数翻译成「返回 Promise 的函数」，把 await 翻译成「在 Promise 完成处切开，把余下的代码挂成后续节点」。这与 goroutine 的编译器 trick 殊途同归：同步的写法、异步的执行，中间隔着一个编译器加运行时。2015 年的 ECMAScript 6 结束了前端第三方库的「军阀混战」，此后 React、Node.js、Electron（VSCode 建立在它之上）、WebAssembly 次第登场——操作系统之上长出了又一个完整的应用生态，而它们的底下，是一个小小的事件循环。

### 19.4 Takeaways

- 线程占用栈与内核对象，切换要进内核：spawn/join 远比函数调用昂贵，这是两条异步路线共同的出发点；
- 协程把切换留在用户空间，但阻塞系统调用会卡死全部协程，mutex_lock 加 yield 会复现 AA 死锁；配上 O_NONBLOCK 与 epoll 才能真正并行；
- goroutine 等于「编译器改写阻塞调用，加每 CPU 一个调度器线程」；channel 用通信替代共享内存，继承的是管道的思想；
- 事件循环加 Promise 加 async/await 用同步写法描述异步计算图，本质同样是 yield：两条世界线在同一个思想上会师；
- 从 slab 分配到协程与事件循环，套路一脉相承：先理解真实的 workload，再用合适的抽象把代价摊薄。
