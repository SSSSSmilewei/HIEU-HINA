# 实验 3（官方本地实验）：基于 Raft 的键值服务

> 本页整理自 MIT 6.5840 官方课程材料（© MIT），仅供协会内部非商业学习使用；非官方翻译。

## 实验目标与背景

本实验（官方实验说明页编号为 Lab 4：Fault-tolerant Key/Value Service）要用你在上一个实验里写好的 Raft 库，搭一个可容错的键值存储服务。对客户端来说，它和实验 2 的单机键值服务器很像：交互都通过 Clerk 进行，Clerk 提供 Put 和 Get 两个方法，语义与实验 2 相同——Put 是 at-most-once（至多执行一次），Put/Get 加在一起必须构成线性一致（linearizable）的历史。

区别在于服务不再是一台服务器，而是一组服务器，它们借助 Raft 维护完全相同的数据库副本。只要多数服务器活着且能互通，服务就得继续处理客户端请求，哪怕其余服务器崩溃或者被网络分区隔开。做完这个实验，Raft 交互图里的三样东西——Clerk（客户端库）、Service（键值服务）、Raft（共识库）——就全部由你亲手实现过了。

单机版提供线性一致性相对容易；服务一旦复制就难了：所有副本必须为并发的请求选定同一个执行顺序，不能用还没跟上进度的旧状态去应答客户端，还要在崩溃重启后保住所有已经向客户端确认过的更新。这三件事就是这个实验真正的考点。

实验分三部分：

- Part A：实现一个与具体服务无关的复制状态机包 rsm，底层用你的 Raft；
- Part B：用 rsm 实现复制键值服务，先不上快照；
- Part C：接上你在 Raft 实验 3D 写的快照，让 Raft 能丢掉旧日志。

官方建议复习 Raft 论文扩展版的第 7 节（第 8 节的只读优化不要求实现）。想开眼界可以看看 Chubby、Paxos Made Live、Spanner、ZooKeeper、Harp、Viewstamped Replication 和 Bolosky 等人的工作——真实世界的同类系统都是这个路数。官方的最后一句忠告：早点开工。

## 架构

官方把这套服务拆成了几层，理解每一层「住在哪、跟谁说话」是动手前最重要的一步：

- Clerk（客户端库）：客户端通过它调 Put/Get；它负责找到「哪台 kvserver 是当前的 Raft 领导者」，发错对象就换一台重试。
- kvserver（键值服务器）：每台服务器各带一个 rsm/Raft 对等体；Put/Get 的 RPC 处理函数把操作交给 rsm.Submit() 去复制。
- rsm（复制状态机层）：夹在服务和 Raft 之间的薄层。Submit() 调 raft.Start() 把操作放进 Raft 日志；一个「读协程」不停地读 applyCh，把已提交的操作交给服务去执行，再把执行结果送回还在等的 Submit()。
- Raft（上一个实验的作品）：负责把操作复制到多数派，并让所有副本按同样的顺序提交。

要用 rsm 复制自己，服务必须实现 rsm 定义的 StateMachine 接口，核心是 DoOp() 方法：吃进一个已提交的操作（参数和返回值类型都是 any），执行它，把结果交回去。rsm 对它复制的东西一无所知，Part A 的测试器甚至拿它复制「对一个整数加一」；到了 Part B，你的键值服务就是那个实现 StateMachine 的服务。

按官方的说法，一次客户端请求的完整旅程是：

1. 客户端把请求发给服务集群当前的领导者。
2. 领导者上的服务调 rsm.Submit() 提交这个请求。
3. Submit() 用请求调 raft.Start()，然后原地等待。
4. Raft 提交该请求，把它送上所有对等体的 applyCh。
5. 每台机器上 rsm 的读协程从 applyCh 读到请求，转交给服务的 DoOp()。
6. 在领导者上，读协程把 DoOp() 的返回值递给当初提交请求的 Submit() 协程。
7. Submit() 把执行结果作为自己的返回值交还客户端。

官方特别说明：你不需要给 Raft 的 ApplyMsg 或 AppendEntries 这类 RPC 加字段，但允许加。骨架代码在 src/kvraft1，其中 rsm 包在 src/kvraft1/rsm；要改的文件主要是 kvraft1/client.go 和 kvraft1/server.go。实验 2 的代码（比如 kvsrv1/client.go）可以整段抄过来复用，但不强制。

## 实现步骤

### Part A：复制状态机 rsm

- 做什么：在 src/kvraft1/rsm/rsm.go 里实现一个读 applyCh 的读协程，外加 rsm.Submit() 函数。
- 官方要求：Submit() 把每个客户端操作包进一个 Op 结构、带上唯一标识，再调 raft.Start()，然后一直等到这个操作被提交并执行完，返回 DoOp() 的执行结果；如果 raft.Start() 表明本机不是领导者，Submit() 返回 rpc.ErrWrongLeader。
- 建议思路：领导者上有两件事同时发生——若干服务器协程各自调完 Start() 在等结果，读协程又不断收到新提交的操作。用 Op 里的唯一标识把「applyCh 里冒出来的操作」和「还在等的 Submit()」配成对，结果经通道（channel）递回去。还要处理「Start() 成功之后、提交之前领导权丢了」的窗口期：盯住 Raft 的任期变化，或者发现 Start() 返回的那个槽位后来被别的操作占用了，就返回 ErrWrongLeader。被单独分区的前领导者可以无限期等下去——反正和它同区的客户端也够不着新领导者，等分区愈合就行。
- 怎么自测：先让干净的可靠网络下 4A 组测试全过，再看懂输出里 Passed 后面的统计数字。

```
$ cd src
$ make RUN="-run 4A" rsm1
```

### Part B：不带快照的键值服务

- 做什么：在 kvraft1/client.go 和 kvraft1/server.go 里实现 Clerk 和 kvserver，每台 kvserver 关联一个 rsm/Raft 对等体，各副本维护完全相同的键值数据库。
- 官方要求：Clerk 把 Put/Get 发给是领导者的 kvserver，发错或联系不上就换一台重试；提交成功就把结果回复给 Clerk，提交失败（比如领导者被换掉了）就报错让 Clerk 换人。kvserver 的 Put()/Get() RPC 处理函数经 rsm.Submit() 提交操作；rsm 从 applyCh 读到命令时调用你实现的 DoOp() 把操作落到数据库上。Get 也必须走 Raft 日志——官方明说不要求实现论文第 8 节的只读优化，不在多数派里的服务器不许完成 Get，免得端出过时数据。Clerk.Put() 对同一版本号只许导致一次执行；重试后响应丢了要返回 ErrMaybe。官方还建议从第一行代码就考虑加锁，因为「避免死锁」有时会反过来影响整体设计；测试器默认开着竞态检测器。
- 建议思路：客户端代码可以直接从实验 2 的 kvsrv1/client.go 抄，再补「记住上次哪台是领导者、下次先发它」的逻辑——省去每次全网找领导者的时间，对过速度类测试很关键。服务端把每个 Put/Get 包成 Op 提交；先在无丢包、无宕机的网络下过 TestBasic4B，再逐步面对重试、分区、重启。
- 怎么自测：让 4B 组全部测试可靠地通过（reliably pass），一次过不算过。

```
$ cd src
$ make RUN="-run 4B" kvraft1
```

### Part C：带快照的键值服务

- 做什么：让 kvserver 和 rsm 与 Raft 合作省空间：持久化的日志太长时，把服务状态做成快照存进 persister，重启时不再重放整条日志。
- 官方要求：测试器把 maxraftstate 传给 StartKVServer()，再传给 rsm；它表示持久化 Raft 状态（含日志、不含快照）最多允许多少字节。rsm 要拿它对比 rf.PersistBytes()，发现逼近上限就调 Raft 的 Snapshot() 存快照，快照内容通过 StateMachine 接口的 Snapshot() 方法从 kvserver 拿。maxraftstate 为 -1 时不用快照。服务器重启时用 persister.ReadSnapshot() 读快照，长度非零就交给 StateMachine 的 Restore() 恢复状态。快照里存的结构体字段一律大写——GOB 编码只导出大写字段。你还要让 rsm 能处理 applyCh 里出现的快照消息。
- 建议思路：官方提醒你想清楚「什么时候该快照、快照里除了服务状态还该装什么」。这一部分很容易把潜伏在 Raft 和 rsm 里的 bug 翻出来；每改一次 Raft，回头把实验 3 的测试全量重跑一遍。
- 怎么自测：过 4C 组测试（TestSnapshotRPC4C、TestSnapshotSize4C、TestSnapshotRecover4C 等），并保证 4A、4B 和实验 3 的测试都还过。

```
$ cd src
$ make RUN="-run 4C" kvraft1
```

## 本地评测

评测命令被官方包成了 make 目标，内部就是 go test -v -race 加上 -run 过滤器；你也可以在 kvraft1 目录里直接用 go test -race 跑单个测试，把没调好的那一个反复打。

- 判读输出：每个测试的 Passed 后面依次是真实耗时（秒）、参与的服务器数（#peers）、发送的 RPC 总数（#RPCs，含客户端 RPC）、执行的键值操作数（#Ops）。
- 时间预算：官方认为整套实验 4 测试合理的耗时是 400 秒真实时间、700 秒 CPU 时间。如果你的明显超过，先怀疑自己在疯狂重试或锁粒度太大，别怪机器。
- 失败信号：signal: killed 通常意味着测试器超时放弃；linearizability check 报错说明历史不满足线性一致；race 检测器报警说明有没锁保护的共享变量，必须修。
- 不算失败的输出：偶尔会看到 linearizability check timed out, assuming history is ok——检查器自己超时了，它假定历史没问题，这不是测试失败。
- 多跑几遍：分区、重启类测试带随机性，官方要求「可靠地通过」，同一组测试建议连跑多次再下结论。

## 常见坑

- 领导权半路丢掉：Start() 成功不代表能提交。Submit() 必须能发现任期变了、或 Start() 返回的槽位被别的操作占了，返回 ErrWrongLeader 让 Clerk 换人重试，而不是傻等到天黑。
- Get 不走日志：直接拿本地 map 回答 Get 会端出旧值——前领导者、落后副本都可能是「旧状态」，线性一致性当场破功。官方明说把每个 Get 也 Submit() 进日志。
- 重复执行：网络重发可能让同一个 Put 被执行两次。at-most-once 要求每个版本号只执行一次；重试后响应丢了就返回 ErrMaybe，把「不确定」如实告诉客户端。
- 忘了加锁：官方建议从架构设计阶段就把锁想清楚，竞态检测器默认全开，报了 race 别拖。
- 快照字段小写：GOB 只序列化大写字段，快照结构体里混进小写字段，重启后就「神秘丢数据」。官方原话：快照里的结构体字段全部大写。
- 锁里等待：Submit() 拿着锁等结果、读协程又要拿同一把锁才能递结果——经典死锁配方。等结果用 channel，锁只盖住真正共享的那几个字段。
- 线性一致性的底线：前一个操作返回之后开始的操作，必须看到它的效果；只防「读旧值」还不够，重发的请求必须只执行一次，这两条是 4B 测试的判分核心。
- 改了 Raft 忘回归：Part C 常逼你回炉 Raft。每次改完，实验 3 的全部测试和 4A/4B 都要重跑，别修好这里、坏在那里。
