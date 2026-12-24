# 官方本地实验 Lab 2：键值服务器

> 本页整理自 MIT 6.5840 官方课程材料（© MIT），仅供协会内部非商业学习使用；非官方翻译。

## 实验目标与背景

这个官方实验要你在单机上构造一个键值服务器：网络可能丢消息，但每个 Put 操作必须 at-most-once（至多执行一次），所有操作构成线性一致的历史；你还要用这个键值服务器实现一把分布式锁——这正是 ZooKeeper、etcd 用条件写实现锁的那条思路。后面的实验会把这样的服务器复制成多副本，以容忍服务器宕机。

接口带版本号，这是本实验的关键设计：

```go
// From the official skeleton (src/kvsrv1/rpc/rpc.go; you don't modify it):
//   Put(key, value, version)
//       install/replace the key's value iff version equals the server's
//       current version for the key; on a match the server also increments
//       the key's version.
//       version == 0 creates a new key; the server then stores version 1.
//       version  > 0 on a missing key -> return rpc.ErrNoKey.
//       version mismatch             -> return rpc.ErrVersion.
//   Get(key)
//       return the current (value, version);
//       missing key -> return rpc.ErrNoKey.
```

键和值都是字符串，版本号记录这个 key 被写过多少次。官方实验说明指出，给每个 key 配版本号有两个用处：一是可以用条件 Put 实现锁；二是网络不可靠、客户端重传时，它保证 Put 的 at-most-once 语义——Put 只在版本匹配时执行，重发的副本再到达时版本号已经变了，服务器回 `rpc.ErrVersion`，不会执行第二次。

官方实验说明全文见 https://pdos.csail.mit.edu/6.824/labs/lab-kvsrv1.html ；本页已把要点讲全，链接仅作补充。

## 架构

官方骨架代码在 `src/kvsrv1`（锁的骨架在 `src/kvsrv1/lock`），三个角色：

- **Clerk（client.go）**：客户端使用的库，对外提供 `Put(key, value, version)` 和 `Get(key)`，内部向服务器发 RPC 并负责重试；你要改的就是重试逻辑。
- **服务器（server.go）**：实现 Put / Get 两个 RPC handler，维护一张内存 map：key → (value, version)。
- **rpc 包（rpc/rpc.go）**：请求、应答与错误值（`rpc.ErrVersion`、`rpc.ErrNoKey`、`rpc.ErrMaybe`）的定义；读一遍即可，不需要改。

一次调用的数据流：

```text
app -> Clerk.Put/Get --RPC request--> server handler
        ^                                 |
        |                                 v
        +-------- RPC reply ------------- map: key -> (value, version)
        (OK / rpc.ErrVersion / rpc.ErrNoKey; the Clerk may retry or
         return rpc.ErrMaybe to the application)
```

锁（`src/kvsrv1/lock/lock.go`）完全架在这套接口上：`MakeLock(name)` 创建多把互相独立的锁（名字不同即不同的锁）；`Acquire` 和 `Release` 只准通过 `lk.ck.Put()` 与 `lk.ck.Get()` 把锁状态存进键值服务器——锁客户端自己不保存锁的任何状态。

网络由官方 tester 模拟，可以对 RPC 请求或应答延迟、乱序、丢弃。Clerk 只能通过「有没有收到应答」感知世界：`clnt.Call()` 返回 `false` 表示等了一个超时周期也没等到应答，无法区分丢的是请求还是应答。

## 实现步骤

### 第一部分：可靠网络下的键值服务器

- **做什么**：在 `client.go` 的 Clerk Put/Get 里补上发送 RPC 的代码；在 `server.go` 里实现 Put 和 Get 两个 handler。
- **官方要求**：通过 Reliable 系列测试：`TestReliablePut`、`TestPutConcurrentReliable`、`TestMemPutManyClientsReliable`。
- **建议思路**：handler 就是把接口语义照直翻译——Get 查表；Put 比版本，相等才写入并把版本加一。错误路径别漏：版本不匹配回 `rpc.ErrVersion`；key 不存在时，Get 回 `rpc.ErrNoKey`，version 大于 0 的 Put 也回 `rpc.ErrNoKey`。
- **怎么自测**：`cd src && make RUN="-run Reliable" kvsrv1`。

### 第二部分：用键值服务器实现锁（可靠网络）

- **做什么**：在 `src/kvsrv1/lock/lock.go` 里实现 `Acquire` 和 `Release`。
- **官方要求**：同一把锁同一时刻只能有一个客户端成功 Acquire，其他客户端必须等持有者 Release；锁按名字区分、互相独立。官方提示：每个锁客户端需要一个唯一标识，用 `kvtest.RandValue(8)` 生成随机串。
- **建议思路**：把锁状态存进以锁名命名的 key。抢锁就是条件写：先 `Get` 读当前 (值, 版本)；若锁空闲（值是空标记、或 key 还不存在）就 `Put(key, my identifier, the version you read)`——版本条件保证并发抢锁只有一个赢，输家收到 `rpc.ErrVersion`，回头重试。Release 由持有者带着当前版本写回「空」标记。谁持有、是否空闲，全部编码在值里，不靠任何本地变量。
- **怎么自测**：`make RUN="-run Reliable" lock1`。官方提醒：没实现锁时前两个测试（单客户端）也会通过，真正检验互斥的是 `TestOneClientReliable` 与 `TestManyClientsReliable`。

### 第三部分：丢消息网络下的键值服务器

- **做什么**：改 Clerk——`Call()` 超时返回 false 就重发同一个 RPC，直到收到应答；官方建议重发前 `time.Sleep(100 * time.Millisecond)`。这一部分不需要改服务器。
- **官方要求**：Get 重发天然安全，因为它不改服务器状态；Put 能安全重发，靠的是服务器按版本号条件执行——若第一次 Put 已执行，重发的副本只会换回 `rpc.ErrVersion`，不会执行第二次。
- **关键坑（官方原文讲得最细的一段）**：Clerk **重发后**收到 `rpc.ErrVersion` 时，它无法判断第一次 Put 到底执行了没有——可能执行了、成功应答被网络丢弃，服务器只对重发副本回了 `ErrVersion`；也可能在第一次请求到达前，别的 Clerk 先更新了这个 key，两次都没执行、两次都回 `ErrVersion`。因此 `Clerk.Put` 必须向应用返回 `rpc.ErrMaybe`，由应用自己处理；只有**首发**（未重发）就收到 `ErrVersion`，才说明这次 Put 肯定没执行，可以向应用原样返回 `rpc.ErrVersion`。
- **怎么自测**：`make kvsrv1` 后 `cd kvsrv1 && go test -v -race`，要过 `TestUnreliableNet`。

### 第四部分：不可靠网络下的锁

- **做什么**：把锁改成在「Clerk 会重试、Put 可能返回 `rpc.ErrMaybe`」的世界里仍然正确。
- **官方要求**：通过全部 lock1 测试，包括 `TestOneClientUnreliable` 与 `TestManyClientsUnreliable`。
- **建议思路**：抢锁循环里处理好「不确定」：条件 Put 得到 `rpc.ErrMaybe` 时，用一次 `Get` 看锁现在归谁——是自己就当抢到了，是别人就继续等。持有者崩溃导致锁永远不释放的问题本实验不用管（官方明确：本实验客户端不崩溃；真实系统用租约 lease 超时替客户端释放）。
- **怎么自测**：`make lock1` 后 `cd kvsrv1/lock && go test -v -race`。

## 本地评测

测试的起法（在 `src` 目录下；官方要求先 `git pull` 拿最新骨架）：

```bash
$ make kvsrv1                      # build and run all kvsrv1 tests
$ make RUN="-run Reliable" kvsrv1  # run only the Reliable tests
$ cd kvsrv1 && go test -v -race
$ make lock1                       # build and run all lock1 tests
$ cd kvsrv1/lock && go test -v -race
```

每个测试通过时打印一行 `... Passed -- time 0.12s #peers 1 #RPCs 5 #Ops 5`，依次是：真实耗时（秒）、节点数（本实验恒为 1）、发出的 RPC 总数（含客户端 RPC）、执行的键值操作数（Clerk Get/Put 调用数）。量级参考（官方示例输出）：kvsrv1 全量约 60 秒，lock1 全量约 12 秒。

常见失败的读法：

- 刚拉下骨架就跑，`TestReliablePut` 报 `Put err ErrNoKey`——正常：handler 还没实现，骨架必挂。
- `-race` 报 data race：官方建议从第一行代码就加锁，因为「避免死锁的需要有时会影响整体代码结构」；tester 默认开着竞态检测器。
- `TestUnreliableNet` 挂：先检查 Clerk 是否把「重发后收到 ErrVersion」映射成了 `rpc.ErrMaybe`（见第三部分），再检查重发前有没有等 100 毫秒。
- lock 的 `TestManyClientsUnreliable` 挂：多半是把「抢锁失败」误判成「抢到了」，检查条件写的版本比较、以及 `rpc.ErrMaybe` 之后有没有用 `Get` 复核。

## 常见坑

- Put 的版本比较是「相等才执行」：version 等于服务器当前版本才写入并把版本加一；大了小了都是 `rpc.ErrVersion`，别顺手写成大于等于。
- 新建 key 只能用 version 0，成功后服务器记的版本是 1；对不存在的 key 用大于 0 的版本是 `rpc.ErrNoKey`，服务器不会把它当 0 处理。
- 「重发后收到 ErrVersion」不等于「没执行过」——首发就收到 ErrVersion 才能断定没执行；重发场景必须上报 `rpc.ErrMaybe`。这是官方文本说理最细的一段，也是本实验最容易错的一条。
- 重试前睡 100 毫秒（官方建议），别做风暴式的立即重发。
- 锁客户端的唯一标识用 `kvtest.RandValue(8)` 生成；两个客户端撞了同一个标识，互斥就悄悄失效。
- 持有锁的客户端崩溃会永远不释放锁：官方明确本实验可以忽略；真实系统（ZooKeeper、etcd 一类）靠租约超时替崩溃的客户端释放。
- 「恰好一次」的 Put（不产生 ErrMaybe）在这个设计里做不到：官方明确说那需要服务器为每个 Clerk 维护状态——这正是后续基于 Raft 的键值服务实验里去重表的思路。
