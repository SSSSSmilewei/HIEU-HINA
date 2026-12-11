# 第 12 讲：锁、细粒度同步与无锁编程

> 本页是海纳协会依据 Stanford CS149（Kayvon Fatahalian、Kunle Olukotun）官方课表主题与 CMU 15-418 官方幻灯片自编的中英双语讲义整理稿。课程内容 © Stanford University 与 Carnegie Mellon University；整理稿仅供本校师生内部非商业学习交流使用，不得对外转载。

上一讲确立了同步的「合同」：加锁自带 acquire/release 屏障。本讲往下走一层看锁本身：从原子交换指令搭出的最朴素自旋锁，到缓存友好的 TTAS、公平的票锁；再讲把锁开细——哈希表分段、链表逐节点；最后看干脆不拿锁的无锁编程：CAS 循环、无锁栈与 ABA 陷阱。本页是协会自编的非官方整理稿，不能代替正式讲座。

## 自旋锁：从 TAS 到 TTAS

互斥需要「读旧值、写新值」一气呵成的原子读-改-写指令。最简单的是 test-and-set（x86 的 xchg）：把锁字换成 1，返回旧值；旧值是 0 说明抢到了锁。

```cpp
void lock(std::atomic<int>& l) {
  while (l.exchange(1, std::memory_order_acquire) == 1) { }
}
void unlock(std::atomic<int>& l) {
  l.store(0, std::memory_order_release);
}
```

TAS 错在流量：exchange 是写操作，每次自旋迭代都要把锁所在的缓存行抓成独占态。N 个核等一把锁，一致性网络每秒要广播 N 次以上无效化——等锁的核自己把总线打满，持锁者反而被挤慢，这叫竞争放大。

TTAS（test-and-test-and-set）把自旋分成两段：先用普通 load 自旋（各核以共享态缓存这一行，读命中本地缓存，不产生一致性流量），看到锁变 0 才发起一次真正的 exchange。流量骤减；代价是释放瞬间的「惊群」——所有等待者同时发起 exchange，一个成功，其余失败回到 load 自旋。

## 退避与票锁：公平性

惊群可以用退避（backoff）缓解：exchange 失败后等一段随机时长再试，时长随失败次数指数增长，把冲突窗口错开。但等久了浪费吞吐，时长要随竞争强度自适应，实践中要么调参，要么按下面的办法排队。

票锁（ticket lock）彻底解决公平性：fetch-and-increment 给每个抢锁者发一张递增的票，释放时 now_serving 加一，持有者就是「票号等于 now_serving」的线程。先来先服务、无饿死、无惊群（每人盯着自己的票号自旋）；代价是严格 FIFO——持票者一旦被调度下 CPU，整条队列都被卡住（护航效应）。

## 细粒度锁：把一把锁拆成很多把

大锁慢在串行化：所有线程在同一行排队。思路是把保护范围拆小、让不相关的数据互不阻挡，两个典型做法：

哈希表分段（lock striping）：把桶分成 K 段、每段一把锁，key 的哈希决定落在哪段。K 是并行度与开销的折中：太小，串行化回来了；太大，锁本身占内存、同段仍有碰撞。

链表逐节点锁：插入删除只锁相邻一两个节点，遍历用「手递手」（hand-over-hand）锁接续前进。锁粒度越细能并行的工作越多，但每把锁的 acquire/release 都是一次原子 RMW 加缓存行搬运，锁多了还有死锁与维护代价。粒度是测量问题：先量竞争强度，再决定拆到哪层。

## 无锁编程：CAS 循环

不拿锁也能同步，工具是 compare-and-swap：某地址当前值等于预期 e 就换成 v，否则失败并返回当前值。一次 CAS 的语义是：

$$
\mathrm{CAS}(a,\,e,\,v) \;=\; \begin{cases} a \gets v & \text{if } *a = e \\ \text{fail} & \text{if } *a \ne e \end{cases}
$$

无锁结构的标准姿势是 CAS 循环：读旧值、本地算新值、CAS 提交；失败说明有人抢先，重读重来。无锁的进度保证是系统级的——任何时刻至少有一个线程在推进，不会全体卡死，但单个线程可能一直失败重试：无锁不保证个体不饿死。

无锁栈的 push 很自然：新节点指向当前 head，再 CAS 换掉 head，失败重读重来：

```cpp
struct Node { Node* next; int value; };
std::atomic<Node*> head{nullptr};

void push(int v) {
  Node* n = new Node{nullptr, v};
  Node* old = head.load(std::memory_order_relaxed);
  do {
    n->next = old;
  } while (!head.compare_exchange_strong(old, n,
             std::memory_order_release, std::memory_order_relaxed));
}
```

compare_exchange_strong 失败时会把当前 head 写回变量 old，循环自然重读；内存序是上一讲的直接应用：成功路径用 release 发布新节点，失败路径只要 relaxed。

## ABA 问题

pop 比 push 难：要先把 head->next 读出来才能 CAS。经典事故：T1 读到 head = A、A->next = B 后被抢占；期间别的线程弹出 A、B 并释放内存，又压入一个恰好复用 A 地址的新节点；T1 醒来 CAS(head, A, B)——值没变，成功！可 B 早已不在栈上，head 指向悬空指针。CAS 只比较「值」，值绕一圈回到 A（A→B→A），它分辨不出这已不是原来那个 A：这就是 ABA 问题。

常见缓解：带版本号的 tagged pointer——指针与计数打包，每次结构变动计数加一，CAS 同时比指针和版本；或 hazard pointer——每个线程公布自己「正拿着」的指针，回收方等所有 hazard 翻页后才真正释放。两者都是把「值相同」升级成「没被动过」。

## 无锁不等于免同步思考

无锁免掉的是拿锁放锁的开销和部分阻塞，加给你的是更重的正确性负担：每条交错路径都要想清楚、内存序逐处斟酌、ABA 与内存回收要专门设计、bug 更难复现。经验法则：先用粗锁做对，实测出竞争瓶颈再细化粒度；确认锁本身是瓶颈、且数据结构适合，才考虑无锁重写。性能 = 正确性 + 效率，正确性永远排第一。

## 本讲小结

- TAS 每次自旋都发写请求打爆总线；TTAS 用 load 自旋、看似空闲才 exchange，流量骤减但留有惊群。
- 退避错开冲突窗口；票锁按票号 FIFO 排队，公平无饿死，但怕持票者被调度出去。
- 细粒度锁按数据结构拆锁（哈希表分段、链表逐节点）；粒度是测量出来的折中。
- 无锁用 CAS 循环替代锁；无锁栈 push 直观、pop 引出 ABA；tagged pointer 与 hazard pointer 是解药。

下一讲把「打包一串操作」推到极致：让硬件替你试探冲突、原子提交整段代码——事务内存。
