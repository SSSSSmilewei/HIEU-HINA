# 第 9 讲：协调服务 ZooKeeper

> 本页整理自 MIT 6.5840 官方课程讲义（© MIT，Robert Morris / Frans Kaashoek），仅供协会内部非商业学习使用；请配合当讲指定的论文阅读。

## 概览

今天的阅读材料是《ZooKeeper: Wait-free Coordination for Internet-scale Systems》，作者 Patrick Hunt、Mahadev Konar、Flavio P. Junqueira、Benjamin Reed（2010 年 USENIX 年度技术会议）。

今天这一讲从两个角度来看 ZooKeeper：

- 为容错（fault tolerance）应用提供一个更简单的基础；
- Raft 式复制的一个应用实例。

ZooKeeper 在业界用得非常多，值得认真对待。另一个流行的协调服务 Etcd 的设计也受到了 ZooKeeper 的影响。

这篇论文的主要贡献是一个专门面向容错、高性能配置管理的存储系统的完整设计：watch、会话（session）、一致性的取舍、以及各操作的具体语义。它建立在 Chubby、Paxos 等已有工作之上；对我们来说更有意思的是它背后的思想——把关键状态放进容错存储、让计算跑在普通（不容错的）服务器上，同样能获得容错。

## 不复制计算本身的容错

如果我们想做一个容错的服务，比如 MapReduce 协调者（coordinator），可以直接用 Raft 复制它，那样也完全可行！但直接建立在 Raft 之上很难写：复制状态机（replicated state machine）写起来很别扭——一切都得包装成事件，先提交（commit），然后才能执行。有没有更简单的办法？

可以把状态机复制（Raft）看成复制的是计算本身，状态只是作为副作用被复制了。能不能不复制计算、但仍然有容错？可以！用一台普通的、不复制的服务器，让它把状态保存在一个容错的存储服务里。服务器崩溃时，启动一台新服务器，从存储里把状态读回来。

ZooKeeper 的定位就是这种所需的容错存储。这样 MapReduce 协调者就可以用普通的直线式代码来写：把状态更新写到 ZooKeeper 里，就像写文件一样简单。

MapReduce 协调者可能往 ZooKeeper 里存什么？

- 协调者的 IP 地址、作业集合、任务状态、worker 集合、任务分配情况；
- 每次变化都更新 ZooKeeper 里的数据（但大数据本身放在 GFS 里，不放 ZooKeeper）；
- worker 可以从 ZooKeeper 读到协调者的 IP 地址，甚至任务分配。

这就是 MapReduce 用 ZooKeeper 做「配置管理」（configuration management）：维护一组服务器的名单，帮助服务器互相找到对方。

如果 MapReduce 协调者挂了怎么办？我们并没有在一台备份协调者服务器上复制它——但根本不需要！随便挑一台计算机，在上面启动 MapReduce 协调者软件，让它从 ZooKeeper 读出状态即可。新协调者可以从出故障的那台停下的地方继续。在大型云环境里这非常合理：分配一台替代服务器是件容易的事。

## 要解决的难题

上面的思路引出几个难题：

- 故障检测（检测 MapReduce 协调者是不是挂了）；
- 选举（同一时刻只能有一个 MapReduce 协调者——不能脑裂（split brain）！）；
- 从 ZooKeeper 恢复和修复状态（旧的 MapReduce 协调者可能正好改到一半）；
- 处理「旧的 MapReduce 协调者其实还活着、还在工作」这种可能！
- 性能。

ZooKeeper 对这些难题都有帮助。

## ZooKeeper 的服务器结构

ZooKeeper 的服务器组织和 Raft 很像：有一个 ZK 领导者（leader）、若干 ZK 跟随者（follower），客户端与它们通信。ZK 领导者是 Raft 式的：Raft 式的日志、提交、复制执行与状态。（ZooKeeper 自身的复制协议是 ZAB——一个自带领导者选举的原子广播系统，和 Raft 很像。）

ZK 领导者为到来的写操作选定顺序，并给每个写分配一个 ZXID；所有跟随者按同样的顺序执行写操作。ZK 跟随者执行客户端的读操作（读请求不会发给 ZK 领导者）。目前先把 ZooKeeper 本身当成一个黑盒。

## 数据模型

ZooKeeper 的数据模型（论文图 1）是一棵类似文件系统的 znode（ZooKeeper 的树节点）树。每个 znode 有名字、内容、子节点和路径名；名字和层级帮助不同的应用互不干扰。每个 znode 还带一个版本号——下面的条件式 setData() 会用到它。

znode 有三种类型：

- regular（常规）
- ephemeral（临时）
- sequential（顺序）：名字加上一个序号

## 操作接口

操作（论文 2.2 节）：

```
s = openSession()
create(s, path, data, flags)
    exclusive -- fails if path already exists
exists(s, path, watch)
    watch=true asks for notification if path is later created/deleted
getData(s, path, watch) -> data, version
setData(s, path, data, version)
    if znode.version = version, then update
    (same version scheme as Lab 2)
getChildren(s, path, watch)
```

如果 ZK 服务器告知会话已被终止，操作会抛出异常，让应用没法在不知情的情况下继续跑下去。

ZooKeeper 的接口是为同步与并发访问设计的：

- 排他的 znode 创建：多个并发的 create() 中恰好只有一个成功；
- getData()/setData(x, version) 支持小型事务（mini-transaction）；
- 会话（session）与临时 znode 帮助应对客户端故障；
- 顺序 znode 在多个客户端之间制造出顺序；
- 监视（watch）避免了昂贵的轮询。

## 示例：协调者选举

下面是论文 2.4 节的「简单锁」（Simple Lock），用做 MapReduce 协调者选举：

```
s = openSession()
while true:
    if create(s, "/mr/c", ephemeral=true):
        // we won this election and are now coordinator
        setData(s, "/mr/ip", ...)
        setData(s, "/mr/...", ...)
        ...
        break
    else if exists(s, "/mr/c", watch=true):
        // we lost this election
        wait for watch event
```

接口的三个特性让这个方案能工作：

- 排他 create：多个客户端并发创建同一路径时，只有一个会成功；
- 临时 znode：协调者一旦出故障，新协调者自动可以当选；
- watch：潜在的替代协调者不用轮询、等 watch 事件即可。

如果我们这一方输了选举，就给 /mr/c 设一个 watch 然后等待。当协调者的临时 znode 消失时——因为 ZooKeeper 把它的会话判定过期——watch 触发，while 循环再次尝试 create。

当选的协调者出故障时，我们希望发生什么？

- 选出一个替代者；
- 应对「在 ZooKeeper 里更新状态改到一半时崩溃」；
- 应对「协调者其实没有挂！」这种可能。

尽管 /mr/c 看起来像一把锁，但协调者可能出故障这一点，使它和比如 Go 的 sync.Mutex 情况不同。

## 客户端故障与会话

客户端（例如 MapReduce 协调者）挂掉时，ZooKeeper 怎么处理？客户端一挂，它就不再向 ZooKeeper 发送保活（keep-alive）消息。收不到保活消息，ZK 领导者就超时并终止这个会话。

会话终止时，ZK 领导者删除该会话的临时 znode，**并且**忽略该会话接下来的请求（临时 znode 的删除是 A 线性一致性（A-linearizability）的 ZK 操作）。这样，新的 MapReduce 协调者就可以选举自己了。会话与临时 znode 合起来相当于一份租约（lease）；客户端给每个请求都打上会话 ID，ZooKeeper 靠它知道该过期哪个会话、删哪些 znode。

## 崩溃恢复：「ready」znode

如果 MapReduce 协调者在更新 ZooKeeper 里的状态途中崩溃了怎么办？这属于崩溃恢复，与数据库日志相关，需要小心处理。最简单的办法：MapReduce 协调者把全部信息存在一个单独的 ZooKeeper znode 里——每个 setData() 调用都是原子的（对故障而言要么全成、要么全无）。

如果 MapReduce 协调者把状态存在多个 znode 里呢？用论文 2.3 节的「ready」znode 方案：删除 ready；更新各 znode；再创建 ready。这样，新当选的 MapReduce 协调者就能判断之前的更新是不是只改了一半。worker 只在 ready 存在时才使用数据，因此永远不会看到改了一半的 znode 集合。方案形如：

| 领导者（leader） | 工作进程（worker） |
|---|---|
| `delete(s, "ready")` | |
| `setData(s, z1)` | |
| `setData(s, z2)` | `if exists("ready", watch=ready):` |
| `create(s, "ready")` | `read z1`，然后 `read z2` |

更好的方案：写一套全新的 znode，然后更新那个指明「当前是哪一套」的 znode。这三种方案最后都归结为「一次单独的提交性写入」（single committing write）。

## 围栏：当旧协调者还活着

如果旧的协调者还活着、并自认为仍是协调者——但 ZooKeeper 已经判定它死了、删掉了它的临时 /mr/c znode，而且新的协调者已经当选了呢？会不会两台计算机都认为自己是协调者？这有可能发生。

旧协调者还能改 ZooKeeper 里的状态吗？不可能！ZooKeeper 超时终止一个客户端的会话时，两件事是原子地发生的：ZooKeeper 删除该客户端的临时节点；ZooKeeper 不再监听该会话——之后的所有操作都会被拒绝。所以旧协调者再也无法读或写 ZooKeeper 里的数据。它要是去尝试，它的 ZooKeeper 客户端库会抛出异常，迫使它意识到自己已经不是协调者了。

只要应用把全部状态都存在 ZooKeeper 里，被废黜的旧协调者就无法干扰新当选的那个。

「围栏」（fencing）指的就是无视被判定死亡的客户端发来的请求——哪怕它其实还活着。

## 故障检测器模式

这体现了分布式系统里一个重要模式：由单个实体（这里是 ZooKeeper）来裁定哪些计算机是活着还是死了——一个「故障检测器」（failure detector）。它的裁定可能不对，比如网络丢包时；但所有人都服从它的裁定。为了避免脑裂，达成一致比裁定正确更重要。

但「可能裁错」意味着需要围栏——这正是 ZooKeeper 会话终止机制的作用。

## 为性能而设计

ZooKeeper 主要为读/监视性能优化，写性能是次要的。设计上有三个要点：

1. 很多台 ZK 跟随者服务器；客户端分散到各台服务器上获得并行性。客户端把所有操作都发给它所属的 ZK 跟随者。ZK 跟随者本地执行读操作，读自己那份 ZK 数据副本，避免 ZK 领导者过载；只有写请求才转发给 ZK 领导者。
2. 用 watch 而不是轮询：watch 信息由 ZK 跟随者（而不是 ZK 领导者）维护。
3. ZooKeeper 的客户端可以发起异步操作：发出请求；完成通知另行送达代码（这一点不像 RPC）。客户端可以不等待就连续发起很多操作，ZooKeeper 把异步操作高效地成批处理——报文更少、磁盘写更少。

客户端库给异步操作编号，ZooKeeper 按编号顺序执行——例如先更新一批 znode，再创建 ready znode。

## A 线性一致性与无等待

一个 ZooKeeper 客户端可以同时挂着很多未完成的异步请求。按普通线性一致性的规则，这些互相重叠的请求是并发的，可以按任意顺序执行；而 ZooKeeper 保证按每个客户端发送的顺序执行它的请求。论文称之为 A 线性一致性（A-linearizability）——异步的线性一致性。正是它让「一批更新后再 create ready」的模式安全：谁都不可能在客户端流里 ready 之前的那些写生效之前看到 ready。

论文标题里的 wait-free（无等待）指：一个并发对象的无等待实现保证任何进程都能在有限步之内完成任何操作，不管其他进程跑得多慢。ZooKeeper 的接口里没有任何一个调用需要等待另一个客户端；watch 被拆出来做成单独的通知机制，客户端用「原子测试并更新 + watch」就能组装出更复杂的阻塞式抽象（论文 2.4 节的锁和栅栏）。

## ZooKeeper 的读可能看不到什么

ZooKeeper 的读可能看不到最近完成的写，因为客户端所连的跟随者可能落后（不在写操作的多数派里）。一个已提交的写只需要多数派：不在多数派里的跟随者可能还没收到这个写——不过领导者会尽力让跟随者保持最新，所以跟随者通常只落后几个写。什么情况下「读不到最新写」是可以接受的？

- 只是给人看的数据；
- 只读的数据；
- 事后可以校验的数据，比如 GFS 的 chunk-server。

什么情况下不可接受？

- 读-改-写，比如给计数器加一；
- 一组数据必须保持一致的情况。

ZooKeeper 对读也提供了一些保证：

- 每个客户端看到的写出现顺序相同（按 ZXID）；
- 客户端的读能看到它自己之前的全部写（所以跟随者有时得把读延迟一下）；
- 客户端的读在时间上只会前进（按 ZXID），哪怕客户端换了 ZK 跟随者。

这叫「客户端 FIFO 顺序」（client FIFO order），对上面那些场景已经够用了。

为什么返回「稍微旧一点」的数据可以接受？就算 ZooKeeper 保证读到的是执行读取那一刻的最新值，等回复送到客户端手里时也早就可能过时了——可能 ZooKeeper 刚一回复，就有别的客户端发来一个写。对典型用法——MapReduce worker 注册自己、盯着一个装任务分配的目录等 watch 通知——晚一点听到新任务并不碍事。

真正会出麻烦的场景是不同客户端互相对答案：客户端 C1 先读、看到了新值；之后客户端 C2 再读、看到的却是个旧值。在线性一致的系统里这不可能发生，但 ZooKeeper 里可能。

## 实现细节

一些与性能相关的实现细节：

- 数据必须放得进内存，这样读才快（不用读磁盘）。所以 ZooKeeper 里存不了海量数据。
- ZooKeeper 把写操作记日志到磁盘，这样已提交的更新不会因崩溃或断电丢失。这损害性能；批处理可以提升吞吐。
- ZooKeeper 定期把完整快照写到磁盘，这样磁盘上的日志可以截断。「模糊」（fuzzy）技术允许快照与写操作并发进行。

关于「模糊」快照：服务器一边继续接受写、一边从内存数据库生成快照，所以快照并不对应日志里的某个精确时间点。重启后，ZooKeeper 从快照开始的那一点起重放日志条目，重放把快照修补成一致的状态。这之所以安全，是因为领导者把每个客户端操作都记录成一个幂等（idempotent）事务——比如顺序 create() 被记录成一条已经带上了所分配序号的事务。如果对已经包含 znode「x7」的快照原样重放 create，就会多出一个「x8」；幂等性正是为了防住这一点。

## 性能

论文图 5 给出了吞吐量。总体上，ZooKeeper 能到每秒几万次操作。这算多吗？够用吗？读图时值得问这些问题：

- 为什么曲线向右走会升高？
- 为什么读占 0% 时的性能会随服务器数量增加而下降？
- 为什么「3 台服务器」那条线在 100% 读时反而垫底？
- 0% 读的那一点是什么把性能限制在大约 20000？（每次操作可是 1000 字节的写……）

那延迟呢？我们为什么在意延迟？多长算好？表 2 / 5.2 节暗示是 1.3 毫秒（1 / 776）——单个 worker（客户端）每写一次等一次。

这 1.3 毫秒花在哪了——磁盘写？通信？计算？（考虑到机械硬盘的旋转时间，怎么可能这么快？7200 转的盘半圈就要约 4 毫秒，比报告的延迟还长；阅读 FAQ 也承认这是个谜——更快的存储或带电池的写缓存才能解释。）又为什么只有约 2000 次/秒，而不是图 5 的 20000？

阅读 FAQ 给了个有用的参照：三台 ZooKeeper 服务器每秒能处理约 21000 次写；而典型的 6.5840 Raft（三台服务器）用机械硬盘每秒只能提交几十个操作——用 SSD 也就每秒几百。

从 ZK 服务器故障中恢复要多久？这个指标重要吗？图 8 显示：领导者故障会导致一段暂停，用于超时和选举——目测是几秒的量级；跟随者故障只引起总吞吐量的短暂下降。

为什么跟随者故障不用暂停很久？领导者恢复时间的权衡和障碍又可能是什么？

## ZooKeeper 的成绩与不足

ZooKeeper 非常成功：它是构建容错应用的好基础。用它的项目名单可以看 ZooKeeper 的 Wikipedia 页面。

可以改进的地方：

- 可惜读不是线性一致（linearizable）的；
- 会话这个粒度太粗；也许按 znode 发租约（lease）更好；
- 不容易分片（shard）：znode 树没有明显的切分点，会话又是全局的；
- 要是能有多 znode 事务就好了。

同一个设计空间里的其他选择，可以看 etcd 和 Consul。

## 论文阅读指南

- 重点读第 2 节：数据模型（znode、版本号、临时与顺序 znode）、操作语义（排他 create、带版本的 setData、watch），以及接口专门支持的应用配方（锁、「ready」znode、栅栏）。
- 仔细体会 2.3 节的一致性保证：写是线性一致的，读只保证「客户端 FIFO 顺序」（A 线性一致性）。想一想这个取舍如何换来读/监视性能：跟随者本地服务读，领导者按 ZXID 为写排序。
- 会话与临时 znode 相当于租约：会话过期时，ZooKeeper 原子地删除该会话的临时 znode，并忽略该会话此后的全部请求——围栏机制正赖于此。
- 带着上面的问题去读实验评估（第 5 节：图 5、表 2、图 8）：吞吐和延迟从哪来？ZooKeeper 服务器故障时会发生什么？
