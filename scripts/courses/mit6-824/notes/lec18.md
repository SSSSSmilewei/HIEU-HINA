# 第 18 讲：分布式计算框架 Ray

> 本页整理自 MIT 6.5840 官方课程讲义（© MIT，Robert Morris / Frans Kaashoek），仅供协会内部非商业学习使用；请配合当讲指定的论文阅读。
> 本讲没有公开录像，请以讲义和论文为主。

本讲指定的论文是 Stephanie Wang 等人的 **Ownership: A Distributed Futures System for Fine-Grained Tasks**（NSDI 2021），它讲的是 Ray 的核心设计——一个构建分布式与并行应用的系统；Ray 系统本身更早由《Ray: A Distributed Framework for Emerging AI Applications》（OSDI 2018）引入。

## 为什么读这篇论文？

- 它是 MapReduce、Spark 等数据处理系统的一个现代版本。
- 它展示了如何用 future（期值）高效搬移大数据——这与我们实验里的 RPC 相当不同。
- 它展示了如何用**所有权（ownership）**高效管理分布式 future。
- Ray 是被广泛使用的开源项目（例如 OpenAI 在用）；它背后的公司是 Anyscale。

## 不断演进的并行应用

并行应用正同时向两个方向演进：把函数式计算与有状态计算结合起来，并且对延迟的要求越来越高。论文里有两个例子：

- **模型服务**（model serving，图 3a）：服务必须快速响应；要处理大数据（客户端传来的图片）；路由器和模型副本会在多次调用之间维持状态。
- **在线视频处理**（视频防抖，图 3b）：要计算某个物体的运动轨迹；在看到下一帧之前就开始处理当前帧；用一个 actor（有状态的执行器）保存解码后的帧。

MapReduce 和 Spark 并不擅长这类应用。

## 三个核心想法

整篇论文围绕三个想法展开：

- **future（期值）**——一次计算结果的句柄；
- **actor**——在多次调用之间保持状态；
- **按所有权对系统中关于 future 的状态做分片**。

## Futures API（表 1）

论文的表 1 概括了 future 的 API：

- 程序可以异步地调用一个函数，调用返回一个 future。
- 程序可以把一个 future 的引用作为参数传给其他函数。
- 程序可以强制求值一个 future。
- 好处：由系统来决定 future 在哪里运行、数据何时搬移。

## 借用：按引用传递 future

论文图 2 给了一个 future 风格的小程序：

```python
f1 = C() 
f2 = C()
f3 = Add(shared(f1), shared(f2))  # pass f1+f2 by reference
c = get(f3)
```

`shared()` 标记要求系统把 `f1`、`f2` **按引用**传给 `Add`——走分布式内存——而不是拷贝它们的值；只有 `get(f3)` 才会强制把结果算出来。图 6(a) 是本讲后面大部分内容的例子：

```python
def A():
    x = B()
    y = C(shared(x))  # pass x by reference
f1 = A()
```

这里 `A` 调用 `B` 得到 future `x`，接着调用 `C` 时传入 `shared(x)`，也就是把 `x` 按引用传给了 `C`。`C` 并不拥有 `x`：它是 `x` 的**借用者（borrower）**。

## Ray 代码：future 的远程执行

下面是 Ray 里用 future 做远程执行的样子（来自 Ray 文档）：

```python
# see https://docs.ray.io/en/latest/ray-core/tips-for-first-time.html
import ray
ray.init()

@ray.remote
def g(i):
    return i

f = g.remote(10)  # f is a future and ray invokes g asynchronously

# the 4 g invocations run in parallel
future_ids = [g.remote(i) for i in range(4)]
results = ray.get(future_ids)
```

## Ray 代码：actor 与对象引用

Ray 的 actor 在多次调用之间保存状态；对 actor 方法的每次调用都返回一个 future（一个「对象引用」）：

```python
@ray.remote
class Counter:
    def __init__(self):
        self.value = 0
    def increment(self):
        self.value += 1
        return self.value

counter = Counter.remote()            # Instantiate as a remote actor
f = counter.increment.remote()        # future corresponding to an object ref
print(ray.get(f))
```

## 实现上的挑战

真要实现一套 future 系统，有两个突出的挑战：

- 追踪所有的 future 和对象——包括对 future 和对象的垃圾回收（garbage collection）。
- 处理正在运行某个 future 的 worker 机器崩溃的情况。Ray 的答案是幂等 future 的透明恢复（transparent recovery of idempotent futures，图 5）。

## 一个假想的集中式协调者

要理解所有权为什么出现，不妨从一个简单的（假想的）集中式实现出发：

- 协调者（coordinator）维护一张表，每个 future 一行：(id, task, refs, worker, value)；见下面的例子。
- 调用一个 future 任务：调度器挑一个 worker，把这个 future 加进表里。
- Get() 联系协调者：值已经在就返回；还没有，就在协调者那里阻塞，直到 worker 把值填上。
- 如果值很大，就把它存进对象存储（object store），表里的「值」字段存对象 id；调用方随后直接从对象存储取对象。对象是不可变的（immutable）。
- 任务可以对自己的 future 和对象做垃圾回收。
- 如果某个 worker 崩溃，driver/任务把被调用的任务重新启动。这叫「血统重建（lineage reconstruction）」：重新执行这些任务及其后代任务，它们会重新创建这些 future，以及更后面的后代；用对象的第二份副本避免重复计算。

## 表动起来：A、B、C 三个任务

对图 6(a) 的程序，当 `B` 和 `C` 都在运行时（图 6(b)），协调者的表如下；其中 worker 1 在运行 `A`，worker 2 在运行 `B`，worker 3 在运行 `C`：

| 标识 | 任务 | 引用者 | 位置 |
| --- | --- | --- | --- |
| `x` | `B()` | W1,W3 | W2 |
| `y` | `C(x)` | W1 | W3 |

Refs 一列用于引用计数（reference counting）：

- 如果 `C` 返回，就从 `x` 的 Refs 里去掉 worker 3——但此时还不能回收 `x`，因为 `A` 还在用。
- 如果 `A` 返回，`x` 和 `y` 就没有任何引用了：可以安全删除两者。

恢复靠血统重建：比如重新执行 `A` 会连带重新执行 `B` 和 `C`。

## 集中式方案的问题

- 每次调用、每次 get 都要和协调者往返一趟。
- future 可能数量巨大，其中一些只跑很短的时间（几毫秒）；协调者于是成为可扩展性的瓶颈。

## 按对象 ID 分片元数据表

一个显而易见的改进是把表分片（比如按对象 id）：

- 每次调用仍要和某个协调者分片往返一趟。
- 垃圾回收可能要牵扯多个分片。

## Ray 的方案：按所有权分片

Ray 改为按所有权对 future 的状态分片：

- 在例子里，`A` 拥有 `x`；`C`「借用」`x`：它可以继续把 `x` 传下去，并做自己的引用计数。
- **一个函数的调用方拥有被调用函数返回的 future**。但对象的值存在运行该任务的 worker 上：对 `x` 来说，`A` 是所有者，`x` 的值存在运行 `B` 的 worker（worker 2）那里。
- 好处：`A` 调用 `C` 时完全不需要和 `B` 通信。

## 用所有者表重看同一个例子

按所有权分片后，原来协调者的一张表拆成了每个 worker 一张。worker 1（`x` 和 `y` 的所有者）的所有者表：

| 标识 | 任务 | 所有者 | 引用 | 位置 | 值 |
| --- | --- | --- | --- | --- | --- |
| `x` | `B()` | W1 | W1,W3 | W2 | |
| `y` | `C(x)` | W1 | W1 | W3 | |

worker 2（`x` 的借用者）的所有者表：

| 标识 | 所有者 | 引用 | 位置 | 值 |
| --- | --- | --- | --- | --- |
| `x` | W1 | | W2 | |

worker 3（运行 `C`，`x` 的借用者）的所有者表：

| 标识 | 所有者 | 引用 | 位置 | 值 |
| --- | --- | --- | --- | --- |
| `x` | W1 | | W2 | |
| `y` | W1 | | W3 | |

## 应用结构引导分片

应用的结构会引导分片：如果某个任务调用了很多 future，就把它拆成几个子任务，每个子任务负责其中一部分 future。

## 所有权元数据与 ID

所有权只需要很少的元数据，而且可以直接算出来、不用查表：

- owner = (IP, port, workerid)
- taskId = parentTaskId + task_index
- objectId = taskId + obj_index

## 分布式调度器（图 8）

调度也是分布式的。下面是每个调度器的算法草图：

```
schedule(t)
  id = local worker
  while true:
    ok, id = reserve @id using resource request
    if ok:
      l = lease(id)
      break
  table[t].Loc = l
```

调度器反复尝试在本地 worker 上预留资源；预留成功后就租下这个 worker，把租约记为任务的位置。一个优化点：复用租下的 worker。

## 内存管理（图 9）

对象存储的 API 有四个操作：Create、Get、Pin、Release。

- Get 会阻塞，直到对象被创建。
- 最初始的 Create 会把对象钉住（pin）。
- 所有者的表里记着 tab[oid].Location = 对象存储里的位置；可能有第二副本：比如 `x` 很大时，`C` 所在的 worker 从 `B` 所在的 worker 那里取用 `x` 之后会留下一份副本。

## 故障恢复：命运共享

恢复时要检查表里记录的位置。分两种情况：

- 丢失了自己拥有的对象：沿血统重新执行任务；用第二副本避免重复计算。
- 丢失了所有者：有悬空引用（dangling reference）的风险。对策是**命运共享（fate sharing）**。例如 worker 2 崩溃时，worker 3 手里可能握着一个指向 `x` 的悬空引用；按命运共享，worker 1 失效时 worker 3 也一起失效。

## 一个具体的故障例子

回到图 6 的例子：

- 如果 worker 3 失效（在开始运行 `C` 之后、完成之前），worker 1（运行 `A`）会得知这件事：worker 1 是 `y` 的所有者（手里有 `y` 的 Task 信息），它要求 Ray 重新执行 `C(x)`。
- 如果 worker 1 和 2 都失效，worker 3 就握着一个永远无法解析成值的 `x` 悬空引用。worker 3 与 `x` 的所有者「共享命运」：它自己终止自己，装作崩溃。`A` 的调用方会重新提交 `A`。

## 作业：谁来重新执行 D()？

设图 6(a) 里的 `C()` 是这样：

```python
def C(x):
    z = D(X)
    return get(z)   # return value of future z
```

译注：`D(X)` 里的 `X` 指的就是参数 `x` 所代表的那个 future，官方讲义与思考题原文如此。

假设运行 `D` 的 worker 在完成之前失效。哪个 worker 会发起对 `D()` 的重新执行？

- 谁拥有 `z`？`D` 的调用方：运行 `C` 的那个 worker。
- 那么谁来重新提交 `D`？运行 `C` 的那个 worker。

## 论文阅读重点

- 第 3.2 节解释了集中式 master 对细粒度任务为什么不可取：每次任务调用至少要为远端元数据多付一个往返，任务本身只有几毫秒时这点开销难以承受；把 master 按对象 id 分片同样去不掉这个往返。
- 论文的核心是所有权设计（第 4 节）：任务的调用方拥有返回的 future，并把它的元数据——引用计数、位置、任务描述——放在本地；借用者做自己的引用计数。请顺着 A/B/C 的例子（图 6）过一遍 API、所有者表和引用计数规则。
- 第 4.3 节讲故障恢复：血统重建靠重新执行祖先任务来重建丢失的对象；命运共享让持有某个 future 引用的任务随其所有者一起消亡。请确保自己能解释：为什么引用持有者通常是所有者的后代，而这为什么让命运共享是安全的。
- 评估部分（第 5 节）展示了去中心化设计买到的东西：横向扩展、每任务约 1 毫秒的时延、快速的故障处理。
