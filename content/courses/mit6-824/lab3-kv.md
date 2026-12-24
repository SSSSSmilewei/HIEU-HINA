# 站内判题 3（OJ-3）：线性一致键值服务

> 本页整理自 MIT 6.5840 官方课程材料（© MIT），仅供协会内部非商业学习使用；非官方翻译。

## 这个实验做什么

官方的键值服务实验（2026 课表里的 Lab 4，kvraft）在 Raft 之上搭一个容错的键值存储：2025/2026 新版 `kvraft` 改为与 Lab 2 一致的带版本号 `Put(key, value, version) / Get(key)`（不再包含 `Append`），而 2020–2023 经典版则采用 `Put / Append / Get` 配 `(clerkId, seqId)` 去重表。无论哪个版本，请求都经 Raft 复制到每个副本，只要多数服务器活着服务就持续可用，且都有两条硬性要求：写操作必须做到 at-most-once（同一个请求至多执行一次），全部操作的历史必须线性一致（linearizable）。站内 `kv-dedup` 选用经典的 `Put / Append / Get` 去重模型，因为 `Append` 一旦重复执行就会在结果里直接暴露。

这两条不是工程杂务，而是这个实验里真正难写对的部分：

- at-most-once：客户端等应答超时会**重发**请求；丢的可能是请求，也可能是应答。服务端必须靠去重表保证同一个请求只执行一次——漏了这层，一次 Append 会把值拼两次，从历史里一眼就能看出来。
- 线性一致性：官方测试（随机客户端、分区、重启，再跑 linearizability 检查器）考的就是这条：操作可以并发，结果却必须「看起来像」按某个顺序一次执行一个，且不违反实时先后。

站内版把这两块协议核心各抽成一道**确定性的「输入 → 输出」题**：没有网络、没有协程、没有 Raft，纯模拟。把规则在零并发的环境里写对，官方实验里就只剩并发和 Raft 本身要调试了。

## 站内题目

### 题目 1：kv-dedup（at-most-once 幂等去重）

这是官方键值服务里最难写对的部分：客户端等应答超时会重发同一个请求，服务端必须保证同一个 `(clerkId, seqId)` 的请求**至多执行一次**。你要实现这张去重表。

去重表为每个 clerk 记录最近一次执行的 `(seq, reply)`。收到请求 `(clerk, seq)`：

- 表里有这个 clerk 且 seq 不大于记录的 seq——这是重发或过期请求：**不执行**，把记录里的应答**原样**返回；
- 否则真正执行，把应答记进表里。

seq 由每个 clerk 单调递增地编号，所以「相等」必然是超时重发、「更小」必然是过期请求，两种都不该再执行。

操作与应答的约定如下，采用经典版 `kvraft` 的 `Put / Append / Get`（与 2026 新版带版本号的 `Put/Get` 区分，原理同样是保障 at-most-once）；键和值都是小写字母与数字、不含空格的串：

```text
P clerk seq key value   Put(key, value): reply = key's value before this op
A clerk seq key value   Append(key, value): concatenate value to key; reply as above
G clerk seq key         Get(key): reply = key's current value
```

key 不存在时旧值 / 当前值为空，**空应答输出为 `-`**。

**输入**：第一行一个整数 $Q$（$1 \le Q \le 500$），接下来 $Q$ 行、每行一条请求。**输出**：$Q$ 行，每行是对应请求的应答。

样例输入（第一个公开用例）：

```text
7
P 1 1 k1 hello
A 1 2 k1 world
G 2 1 k1
P 1 1 k1 again
A 1 3 k1 !
G 2 2 k1
G 3 1 k2
```

样例输出：

```text
-
hello
helloworld
hello
helloworld
helloworld!
-
```

注意第 4 条：clerk 1 重发了 seq=1 的 Put，服务端不执行，原样回上次的应答。题面里还有第二个公开样例（clerk 7 重发 Append 的情形），提交前建议两个都过一遍。

核心数据结构（作业包骨架 `kv-dedup.go` 里已给出框架）：

```go
type entry struct {
    seq   int
    reply string
}

kv    := map[string]string{} // key -> value
dedup := map[int]*entry{}    // clerkId -> latest executed (seq, reply)
```

### 题目 2：kv-linearize（线性化顺序判定）

官方实验用 linearizability 检查器验证键值服务：它拿一段并发历史（每个操作有起止时刻），搜索是否存在合法的线性化顺序。这道题把检查器拆开——历史和**候选**顺序都给你，你来判定它合不合法。

合法 = 同时满足两组条件：

1. **顺序语义**：按候选顺序模拟。每个 key 的初始值是 `0`；写（W）更新 key 的值；每个读（R）声明的返回值，必须等于顺序里它**前面最后一次写**写下的值（没写过就是 `0`）。
2. **实时约束**：顺序里每个操作要能安排在它自己的 $[start, end]$ 区间内的某个时刻，且这些时刻沿顺序**单调不减**。贪心判定：

```text
last = -inf
for each op o in the candidate order:
    at = max(last, o.start)
    if at > o.end: illegal; otherwise last = at
```

实时约束对应线性一致性的定义：一个操作在另一个操作**开始之前就结束**，线性化顺序里就必须排在它前面。两个最小例子：「W x=5 在 [1,3]」加「R x=5 在 [2,6]」，顺序 [W, R] 合法（写放 1、读放 2，值也对）；若读声明的值是 7，顺序语义过不去，就非法。

**输入**：第一行一个整数 $T$（案例数）。每个案例先是一个整数 $n$（$1 \le n \le 200$），然后 $n$ 行、每行 `id typ key val start end`（id 是 1..n 的编号、顺序打乱；typ 是 R 或 W；R 的 val 是声明的返回值、W 的 val 是写入的值；$0 \le start < end \le 10^9$），最后一行是 $n$ 个 id 的排列，即候选线性化顺序。**输出**：每个案例一行 `VALID` 或 `INVALID`。

样例输入（第一个公开用例，三个案例）：

```text
3
3
2 W x 5 1 3
1 R x 5 2 6
3 W x 7 5 8
2 1 3
3
2 W x 5 1 3
1 R x 7 2 6
3 W x 7 5 8
1 2 3
2
1 W x 3 1 2
2 R x 3 4 5
1 2
```

样例输出：

```text
VALID
INVALID
VALID
```

三个案例的读法：案例 1 的顺序是 W(x,5)、R、W(x,7)——R 声明 5 与它前面的写吻合，三个时刻分别放 1、2、5 也都在区间内，`VALID`。案例 2 只把读声明的值改成 7、并把 R 排到最前——读前面没有任何写，声明 7 直接违反顺序语义，`INVALID`。案例 3 写在 [1,2]、读在 [4,5]，完全不重叠，顺序 [W, R] 值对、时刻也放得下，`VALID`。

核心数据结构（作业包骨架 `kv-linearize.go` 里已给出框架）：

```go
type op struct {
    typ        string // "R" or "W"
    key, val   string
    start, end int
}
```

## 怎么提交与判题

- 提交入口：课程页「站内判题 3（OJ-3）」条目进入站内作业，在线编辑 `kv-dedup.go` 和 `kv-linearize.go`（只开放这两个文件），提交后自动判题。
- 判题方式：Go 语言，`io` 型题目——从标准输入读入、向标准输出写出，与期望输出逐行比对。每题当前包含 2 组公开测试用例（在题面可见）。
- 建议先本地自测：把样例输入存成 `in.txt`，用 `go run kv-dedup.go < in.txt` 比对输出，再提交，省提交次数。

## 与官方本地实验的关系

- 官方实验（Lab 4，`kvraft`）＝Raft 库（官方 Lab 3）＋复制状态机层（rsm）＋键值状态机＋会重试的 Clerk：全程 RPC、多协程，`go test -race` 里还要过分区、重启、随机客户端与线性一致性检查。站内版把并发面整个砍掉，只留协议规则本身。
- 两道站内题分别是官方考点的确定性版本：kv-dedup 对应「Clerk 超时重试＋服务端去重表」（经典 `Put/Append/Get` 模型；2026 新版则改用 `Put(key, value, version)` 条件版本实现同等语义）；kv-linearize 对应官方测试里 linearizability 检查器的判定子程序。
- 想挑战完整版：跟着本站「官方本地实验 Lab 4：基于 Raft 的键值服务」页做官方 Lab 4（https://pdos.csail.mit.edu/6.824/labs/lab-kvraft1.html ）。

## 常见坑

- 去重判定是「seq 不大于记录值」，不是严格小于：相等（超时重发）和更小（过期）都不执行；写成严格小于，重复请求会再执行一遍，Append 就拼了两次。
- 应答要**先取旧值再改状态**：先 `reply = kv[key]`，再改 `kv[key]`；顺序反了，Put 会把新值当应答。
- 重发请求要回**记录里的旧应答**，不是当前值：第一次执行时记了什么，重发就原样回什么；否则同一个请求两次得到不同应答。
- 空应答统一输出 `-`：key 不存在、从未写过的 key 都输出 `-`，最后统一 `if reply == "" { reply = "-" }`。
- kv-linearize 的两组检查独立做，任何一组失败就是 `INVALID`；不要对区间排序——候选顺序是给定的，照着走。
- 读声明的值可以是 `0`（与初值相同也合法）；两个操作区间完全相同也能排出一前一后——时刻取 max 之后单调不减就行。
- 官方视角的提醒：重传请求至多执行一次，是线性一致性的必要条件——重复执行的写会让更晚的读「看到过去」，第 8 讲例 6 讲过，这正是官方检查器要抓的历史。
