# 实验 4（官方本地实验）：分片键值存储

> 本页整理自 MIT 6.5840 官方课程材料（© MIT），仅供协会内部非商业学习使用；非官方翻译。

## 实验目标与背景

本实验（官方实验说明页编号为 Lab 5：Sharded Key/Value Service）要做一个「分片」（shard）的键值存储系统：把键空间切成若干分片，分给一组组用 Raft 复制的键值服务器组（官方叫 shardgrp）。一个分片就是键值对的一个子集——比如所有 a 开头的键算一个分片、所有 b 开头的算另一个。分片是为了性能：每个 shardgrp 只负责其中几个分片，各组并行干活，整个系统的吞吐（单位时间的 Put/Get 数）随组数近似线性增长。

系统的组件分工是：shardgrp（分片组）存数据；客户端通过 clerk（Put/Get 的客户端库）访问服务；键属于哪个分片、分片归哪个组，这套「配置」存在你实验 2 写的 kvsrv 里；管理员（实验里就是测试器）则通过另一个客户端 controller（控制器）来增删 shardgrp、调整分片归属。

控制器的核心方法是 ChangeConfigTo：吃进一个新配置，把系统从当前配置迁过去——把分片搬给新加入的组、从要退出的组里搬走。为此它做两件事：向各 shardgrp 发 RPC（FreezeShard、InstallShard、DeleteShard），以及更新 kvsrv 里存的配置。之所以需要控制器，是因为分片系统必须能挪分片：有的组负载更重，得分片来均衡；新组加入要扩容，旧组要下线维修或退役。

本实验的两个主要难点官方说得直白：

- 迁移期间保住线性一致：搬分片时，有的客户端可能还按旧配置找旧组、有的已按新配置找新组。你必须保证任何时刻、每个分片至多只有一个组在服务。
- 控制器中途崩掉：ChangeConfigTo 进行到一半控制器挂了或被分区，分片可能卡在「搬了一半」。测试器会启动新控制器，你的任务是让新控制器把前任没干完的活接完。

几条官方边界先划清楚：这里的「配置」（configuration）指分片到组的分配，不是 Raft 集群成员变更，后者不要求实现；一台服务器只属于一个 shardgrp，且组内的服务器集合永远不变；实例之间只许用 RPC 交互，不许共享 Go 变量或文件。实验分四部分：Part A 在无故障环境里搬分片；Part B 处理控制器故障；Part C 支持多个控制器并发；Part D 自由扩展。

这套设计与 Flat Datacenter Storage、BigTable、Spanner、FAWN、Apache HBase、Rosebud、Spinnaker 等真实系统同路。它复用你实验 2 的 kvsrv、实验 3/4 的 rsm 与 Raft，而且两套代码必须是同一份实现。官方还规定：Part A 可以用晚交额度，Part B–D 不行。

## 架构

官方骨架在 src/shardkv1，一并列出各组件的职责与关键接口：

- shardgrp（分片组服务器）：每个组由一组服务器构成，内部就是一套 rsm+Raft 的复制键值服务，代码基本从实验 4 的 kvraft 抄来；它负责服务分给自己的分片，并响应搬运分片的三个 RPC。
- shardkv clerk（总客户端库，shardkv1/client.go）：客户端的 Put/Get 入口。先用 Key2Shard() 算出键的分片号，再向控制器 Query 当前配置，找到该分片所属组的服务器列表，然后借助该组的 clerk 去真正读写。
- kvsrv（配置存储）：就是你实验 2 的键值服务器，这里专门拿来存配置；配置用 ShardConfig 的 String() 序列化成字符串再 Put，用 shardcfg.FromString() 反序列化。
- shardctrler（控制器，shardctrler/shardctrler.go）：三个主要方法 InitConfig（存第一份配置）、Query（查当前配置）、ChangeConfigTo（迁移到新配置）；测试器还会调 InitController 来启动/恢复控制器。
- shardcfg（配置描述包）：ShardConfig 由三样东西组成——唯一配置号 Num、分片号到组号的映射、组号到服务器列表的映射。

配置号 Num 是全篇的钥匙：Num 逐次加一，号越大配置越新。分片数通常多于组数（一组管多个分片），这样搬负载的粒度才够细。

一次客户端 Put/Get 的数据流：clerk 算分片号 → Query 拿配置 → GidServers() 找到负责的组 → 造一个该组的 clerk → RPC 到组的领导者 → 经 rsm/Raft 提交 → DoOp() 落库返回。

一次配置变更的数据流（官方建议的搬运顺序）：控制器先向源组发 FreezeShard（冻结该分片、拒掉它的 Put）→ InstallShard 把分片数据装到目标组 → DeleteShard 删掉源组上的冻结副本 → 最后把新配置发布到 kvsrv。这个顺序的好处：任何时刻至多一个组在服务一个分片（线性一致保住了）；组与组之间不需要直接对话；不受迁移影响的分片全程照常服务。

## 实现步骤

### Part A：搬分片

- 做什么：在无丢包、无宕机的干净网络里，把 InitConfig、Query、ChangeConfigTo 三件事和 shardgrp、两级 clerk 全部跑通，实现分片在组间的搬运。
- 官方要求：InitConfig 和 Query 用 ShardCtrler.IKVClerk 的 Get/Put 与 kvsrv 对话，配置序列化用 ShardConfig 的 String()，反序列化用 shardcfg.FromString()。shardgrp 的服务器与 clerk 直接从实验 4 的 kvraft 抄；shardkv clerk 要处理 Put 返回的 ErrMaybe（响应可能丢了）。第一个组（shardcfg.Gid1）启动时初始化为拥有全部分片。FreezeShard、InstallShard、DeleteShard 三个 RPC 都要带配置号 Num，shardgrp 得为每个分片记住见过的最大 Num，才能把迟到、乱序的旧 RPC 拒掉；这三个操作也必须和 Put/Get 一样经 rsm 提交。组收到「不归自己管的分片」的请求时返回 ErrWrongGroup，clerk 要重读配置再重试。
- 建议思路：官方提示整个 map 可以直接作为 RPC 请求/回复里的状态传输，代码会简单不少；但回复里若直接放服务端状态那张 map，RPC 系统读它时没拿锁、服务端可能同时在改——务必放拷贝。先过 TestInitQuery5A 和 TestStaticOneShardGroup5A（此时尚无需搬分片），再实现 freeze/install/delete 过 JoinBasic、DeleteBasic，接着补「组退出」的场景过 TestJoinLeaveBasic5A。
- 怎么自测：5A 全组测试——含多组加入/退出、快照重启、部分分片离线时继续服务、以及边改配置边多客户端读写还保持线性一致的压测。

```
$ cd ~/6.5840/src
$ make RUN="-run 5A" shardkv
```

### Part B：处理控制器的故障

- 做什么：控制器是个「短命」命令：搬完分片就退出，但它可能搬到一半就崩掉或被分区。你要让测试器新起的那任控制器能把没干完的配置变更接着干完。
- 官方要求：官方推荐的做法是在 kvsrv 里同时存两份配置——current（当前）和 next（下一个）。控制器开始一次变更时先把 next 写进去；变更完成后把 next 转正为 current。测试器启动控制器时会调 InitController，你在这个方法里先检查「是否存在比当前配置号更大的 next」，有就把它完成。
- 建议思路：接班的控制器会重发前任发过的 FreezeShard、InstallShard、DeleteShard，没关系——Part A 里按 Num 拒旧 RPC 的机制天然把重复请求挡掉了，这正是不变量设计的回报：不要给「恰好一次」打补丁，靠 Num 围栏就够了。
- 怎么自测：过 5B 组测试（含「某组宕机时加入/退出」和「恢复控制器」两类场景）。

```
$ cd ~/6.5840/src
$ make RUN="-run 5B" shardkv
```

### Part C：并发改配置

- 做什么：允许多个控制器并发存在。旧控制器崩了或被分区，测试器立刻起一个新的；新旧可能同时向 shardgrp 和 kvsrv 发 RPC，谁也不能踩谁。
- 官方要求：多数情况已被 Num 围栏解决——几个控制器捡起同一摊活并发重发 RPC，shardgrp 会忽略重复的。剩下的难点是「next 配置只能被一个控制器写入」：测试器会并发起多个控制器，各读当前配置算出新配置、用同一个 Num 调 ChangeConfigTo；你得保证只有一个赢。官方点题：用 kvsrv 键的版本号和版本化 Put，让只有第一个写 next 的控制器成功，其余一无所为地返回。
- 建议思路：Part B 的恢复逻辑搬过来用：新控制器先做 Part B 的恢复，再处理自己的变更。官方明说，如果你的全部更新都已被 Part B 的 Num 检查正确围栏，被分区的旧控制器不会干扰新控制器，Partition 组测试不需要额外代码。
- 怎么自测：过并发控制器测试和 Partition 组测试（含「领导者租约」场景的压测），然后重跑 5A/5B 确认没写坏。

```
$ cd ~/6.5840/src
$ make RUN="-run TestConcurrentReliable5C" shardkv
$ make RUN="-run Partition" shardkv
```

### Part D：自由扩展

- 做什么：任选方向扩展你的系统，自己写测试，把一段说明写进 extension.md 提交。
- 官方给的方向：把配置存储从 kvsrv 换成你的 kvraft（测试器照改），并验证关掉一台 kvraft 对等体后控制器照样能查询/更新配置；给 kvsrv/kvraft 加上真正的 exactly-once 语义（可参考上一年实验的丢消息部分）；给 kvsrv 加 Range(low, high)——懒做法遍历整张 map，好做法用支持范围查找的结构（如 B 树），并写一个「懒实现过不了、好实现能过」的测试。
- 更有挑战的方向：让 kvraft 的领导者不经 rsm 直接服务 Get——即实现 Raft 论文第 8 节末尾的只读优化（含租约），并加测试证明优化后 RPC 数下降、任期切换因等租约过期而变慢；给 kvraft 加事务（参考 etcd 的事务接口，多个 Put/Get 原子完成，事务能整个取代版本化 Put）；给 shardkv 加跨分片事务——这就得上两阶段提交加两阶段锁了。
- 官方建议：想做开放式难题的同学可以组队。这不是必做项，量力而行。

## 本地评测

shardkv 的测试命令同样由 make 目标包好，内部是 go test -timeout 15m -v -race 加 -run 过滤器；因为 5 组测试动辄跑几分钟，官方把超时参数放大到了 15 分钟，自己直接跑 go test 时别忘了带上，否则默认 10 分钟一到就被掐死。

- 判读输出：与实验 4 相同，Passed 后面依次是真实耗时、#peers（配置里的组数）、#RPCs、#Ops。
- 提交前自查：官方要求把三个 make 目标全部重跑一遍——实验 3（Raft）、实验 4（kvraft）、实验 5（shardkv）一起过才算数。
- 成绩系统会连带重跑实验 3A–D 和实验 4A–C 的测试，再跑 5C：改坏前面的实验一样挂科。
- 并发与分区类测试要多跑几遍：官方对「可靠通过」的要求贯穿所有部分。

```
$ make raft1
$ make kvraft1
$ make shardkv
```

## 常见坑

- 旧 RPC 乱序到达：网络会延迟、乱序，不围栏就会把搬好的分片搬回去。FreezeShard、InstallShard、DeleteShard 必须带 Num，shardgrp 为每个分片记住见过的最大 Num，小的全拒。
- ErrWrongGroup 处理不完整：配置刚换过，clerk 还拿着旧配置找旧组。组要返回 ErrWrongGroup，clerk 必须重读配置、换组重试，不能把错误直接抛给用户。
- 回包里直接塞 map：RPC 系统发回复时读这张 map 不持锁，服务端同时还在改它——竞态。解法是回包放 map 的拷贝。
- 搬运操作不走 rsm：FreezeShard/InstallShard/DeleteShard 看着像「管理命令」，官方明说它们和 Put/Get 一样必须经 rsm 提交复制，否则副本状态就分叉了。
- 迁移期间停服务：正确实现必须继续服务不受本次配置变更影响的分片；一变配置就全组拒绝读写，测试器马上教你做人。
- 并发控制器互踩：两个控制器都往 next 里写各自算出的配置，同一个 Num 出现两种 next。用 kvsrv 键版本号 + 版本化 Put 选出唯一赢家，输家安静退出。
- 忘了接前任的活：InitController 里不做恢复检查，前任控制器写到一半的变更就永远烂在那里，系统卡死不前进。
- 想给 Raft 动刀：这个实验不动 Raft 代码也能全部做完；真要动，每改一次就把实验 3、4 的测试全量回归——官方的成绩系统也会替你回归。
