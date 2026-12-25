# 项目 4 指南：并发控制（Project 4: Concurrency Control）

> 本页指南由海纳协会依据 CMU 15-445 官方项目文档（BusTub Project 3/4，15445.courses.cs.cmu.edu，© CMU 数据库组）整理编写，中英文逐段对照；如有出入以官方文档为准。整理与中文译文 © 海纳协会。仅供本校师生内部非商业学习交流使用，不得对外转载。

项目 4 给 BusTub 装上事务：你将实现乐观多版本并发控制（Multi-Version Concurrency Control，MVOCC），让并发事务在互不加锁的情况下读写同一张表。这是四连击的收官之战，也是第一次真正面对多线程与隔离级别。本页是站内架构指南：先看官方任务全景，再讲 MVCC 在 BusTub 里的落点、核心数据结构与提交协议，然后给出本地构建评测步骤，最后对照第 10 讲把 2PL、时间戳排序、乐观并发控制与 MVCC 各自落到项目里的位置说清楚。命令均原样引自官方文档与官方仓库，未写明之处以官方 README 为准。

## 1. 官方任务总览（2024 秋）

本站采用 2024 秋官方项目：四个必做任务、两个可选附加任务、两个排行榜基准，独立完成。开工前先 `git pull public master` 拉最新代码并重跑 cmake；官方建议先通读全文一遍再动手——文档很长，但 Task 1 与 Task 2 的说明非常具体，漏读之后返工更亏。

| 任务 | 做什么 | 要点 |
| --- | --- | --- |
| Task #1 时间戳 | 1.1 时间戳分配；1.2 水位线（Watermark） | 事务在 `Begin` 时取得的读时间戳 = 最近已提交事务的提交时间戳；提交时间戳单调递增、决定串行次序；水位线是未结事务的最低读时间戳，要求以 O(log N) 算出 |
| Task #2.1 存储格式 | `ReconstructTuple` 元组重建、`UndoLog` 结构 | 版本链 = 表堆里的最新版本 + 各事务工作区里的撤销日志；按「新到旧」回放增量即可还原任意旧版本 |
| Task #2.2 顺序扫描 | `CollectUndoLogs` 与 MVCC 版 SeqScan | 三种情况：版本对读时间戳已是最新；被未提交或更新的事务改过、要走版本链；被本事务自己改过（看临时时间戳） |
| Task #3 MVCC 执行器 | 3.1 插入；3.2 提交与 `TxnMgrDbg`；3.3 生成撤销日志；3.4 更新 / 删除与写写冲突；3.5 停世界垃圾回收 | 每个事务对每个 RID 至多维护一条 UndoLog；检测到写写冲突把事务置为 TAINTED 并抛 `ExecutionException` |
| Task #4 主键索引 | 4.1 索引插入；4.2 索引扫描 / 删除 / 更新；4.3 主键更新 | 索引项一旦创建永远指向同一个 RID；往删过的槽位重新插入等于原地更新；改主键 = 删旧键 + 插新键 |
| 附加任务（可选） | 中止（Abort）；可串行化验证 | 附加一：真正回滚 TAINTED 事务的修改；附加二：提交时做乐观式后向验证，支持 SERIALIZABLE 隔离级别 |
| 排行榜 | T-NET 交易基准 | 快照隔离与可串行两档基准，分别按吞吐与空间占用排名 |

分数分布按官方口径：做到 Task 4.1 约得 80 分（文档正文另一处写 85，以 Gradescope 实际为准），完成 4.2 与 4.3 到 100 分，两个附加任务另有 20 分；并发测试全部公开，隐藏测试都是单线程。

前置依赖官方说得直白：本项目的正确性直接依赖项目 1、项目 2 的正确性。项目 3 反而允许不完整——因为你要按 MVCC 存储重写大部分访问方法执行器；但 Task 4.2 需要「SeqScan 改 IndexScan」那条优化规则，排行榜测试还需要项目 3 的聚合执行器。

## 2. MVCC 在 BusTub 里的位置

到项目 3 为止，BusTub 是单版本数据库：一条元组只有当前最新值。项目 4 在不动表堆结构的前提下加多版本：表堆永远存最新版本；每条元组再挂一串撤销日志（undo log），记录「从上一版到这一版改了什么」。表堆里的元组与其撤销日志连成一条单向链，称为版本链（version chain）——并非真存了每个版本的完整值，只存版本之间的增量。读旧版本时，把读时间戳之后的增量按新到旧的顺序逐个「撤销」回去。这套思路与讲义里的增量表（delta table）一脉相承，只是 BusTub 不落盘：撤销日志放在各事务的内存工作区里，事务管理器统一记录每条元组最新撤销日志的指针。官方提到，这一协议的高级形态已被 HyPer、DuckDB 等系统采用。

隔离级别上，本项目要求实现快照隔离（Snapshot Isolation）：事务按自己的读时间戳看数据库的一致快照，写者不阻塞读者。可串行化（Serializable）验证是可选的附加任务。整个协议是「乐观」的：全程不加锁，冲突推迟到写入与提交时才暴露。

## 3. 架构讲解：事务上下文、版本链与提交协议

事务数据存在三处：表堆（最新元组）、事务管理器（每页一份 `PageVersionInfo`，记录每个 RID 最新撤销日志的指针）、事务工作区（本事务写下的全部撤销日志）。三者的连接件是 `UndoLink`，官方定义如下：

```cpp
/** Represents a link to a previous version of this tuple */
struct UndoLink {
  /* Previous version can be found in which txn */
  txn_id_t prev_txn_{INVALID_TXN_ID};
  /* The log index of the previous version in `prev_txn_` */
  int prev_log_idx_{0};
};
```

`UndoLink { prev_txn_, prev_log_idx_ }` 指向某个事务撤销日志缓冲里的第几条。`UndoLog` 只存被改过的列：`modified_fields_` 是与表模式等长的布尔向量，标记哪几列被更新；`tuple_` 存部分元组，取值时按它构造部分模式（partial schema）；`ts_` 是这条增量对应的提交时间戳；`is_delete` 标记整个元组被删。`ReconstructTuple` 拿到基础元组与一串「从新到旧」的撤销日志后，不看任何时间戳、纯按传入内容回放出旧版本——所以调用方别把多余的日志塞给它。

事务上下文（`Transaction`）记录运行状态：读时间戳与提交时间戳、写集（`AppendWriteSet` 登记改过的 RID）、撤销日志缓冲（`AppendUndoLog` / `ModifyUndoLog`）。时间戳的高位另有用途：提交时间戳的取值范围是 0 到 `TXN_START_ID - 1`（`TXN_START_ID = 1 << 62`）；事务改写元组时先打「临时时间戳」`TXN_START_ID + txn id`，提交后再换成真正的提交时间戳。用第 62 位而不是第 63 位，是为了让临时时间戳仍能直接用 `<`、`>` 比较；事务号与提交时间戳是两套独立递增的数字，不要混为一谈。顺序扫描看到自己的临时时间戳就是「自己改的」，直接读；看到别人的临时时间戳，就得沿版本链回放。

提交协议官方给了伪代码，同一时刻只允许一个事务进 `Commit`（用 `commit_mutex_` 串行化）：

- 拿提交互斥锁；
- 取提交时间戳——官方提醒这里用 `.load() + 1` 而不是 `.fetch_add(1)`，对照 `Begin` 如何分配读时间戳就能想通；
- 遍历写集，把表堆里每个被改元组的时间戳换成提交时间戳；
- 把事务状态置为 COMMITTED，更新该事务的提交时间戳；
- 更新 `last_committed_ts_`（这一步可以 `.fetch_add(1)`）。

写路径上还有两个关键件。一是原子更新助手：`UpdateTupleInPlace` / `UpdateUndoLink` 模拟比较并交换（CAS），可以传入检查函数；并发场景必须用 `GetTupleAndUndoLink` / `UpdateTupleAndUndoLink` 把元组与撤销指针一起原子读写，否则「先查再改」的间隙会被别的事务插一脚。二是写写冲突检测：元组正被未提交事务改着，或已被提交时间戳晚于我读时间戳的事务改过，再写就构成冲突——把事务置为 TAINTED 并抛 `ExecutionException`；自己改自己不算冲突。垃圾回收（Task 3.5）是「停世界」式的：只在所有事务暂停时手动触发，沿表堆与版本链判断哪些撤销日志对最低读时间戳的事务已不可见；不再持有可见撤销日志的已结事务，才能从事务表整体移除。官方允许留下指向已回收日志的悬空指针，前提是正确的扫描永远不会解引用它们——建议加断言自保。

官方反复强调一个调试工具：`TxnMgrDbg`，把表堆内容与每条元组的版本链打印出来，官方测试会在关键操作之后调用它。官方原话的意思是：不写完这个函数就去找助教，会被要求先回去写完——务必尽早实现。

## 4. 本地构建与评测教程

构建、依赖与风格检查的流程与项目 3 完全相同（Ubuntu 24.04 / macOS，Debug 配置默认开 ASAN，`make format` / `make check-lint` / `make check-clang-tidy-p4`），命令见项目 3 指南，以官方 README 为准。项目 4 另有两件交互工具值得单独说。

先编译 shell，练一遍多事务会话（`\txn` 切换事务，`\dbgmvcc` 打印版本链）。官方示例：

```console
make -j$(nproc) shell && ./bin/bustub-shell
bustub> CREATE TABLE t1(v1 int, v2 int);
bustub> INSERT INTO t1 VALUES (1, 1), (2, 2), (3, 3);
bustub> \dbgmvcc t1 -- call your `TxnMgrDbg` function to dump the version chain
bustub> BEGIN;
txn?> INSERT INTO t1 VALUES (4, 4);
txn?> \txn -1
bustub> SELECT * FROM t1; -- the newly-inserted row should not be visible to other txns
bustub> \txn ? -- use the id you see before
txn?> COMMIT;
```

想真刀真枪并发，用 netcat shell：起服务后另开终端连上去，每个连接一个事务上下文（需要系统装有 nc）：

```console
make -j$(nproc) nc-shell && ./bin/bustub-nc-shell
# in another terminal
nc 127.0.0.1 23333
```

单元测试：构建系统把 `test/` 下每份 `*_test.cpp` 生成为同名的 make 目标，编译产物在 `./test/` 目录下（见官方 `test/CMakeLists.txt`，目标名以官方构建文件为准）。以 Task 1 的 `TxnTimestampTest` 为例：

```console
make -j$(nproc) txn_timestamp_test
./test/txn_timestamp_test
```

同理有 `txn_scan_test`（Task 2.2 后应全过）、`txn_executor_test`（Task 3 后应全过，含垃圾回收用例）、`txn_index_test` 与 `txn_index_concurrent_test`（Task 4，后者是本项目第一个并发用例）、`txn_abort_serializable_test`（附加任务）；`make check-tests` 一次跑全部。

测可串行化隔离级别时，shell 里执行 `set global_isolation_level=serializable;`，或给 netcat shell 传 `--serializable` 参数。提交在 build 目录 `make submit-p4` 生成 `project4-submission.zip`；调试受 ASAN 干扰时同样可用 `cmake -DCMAKE_BUILD_TYPE=Debug -DBUSTUB_SANITIZER= ..` 关掉全部 sanitizer。

## 5. 与讲义第 10 讲的衔接：2PL、TSO、OCC、MVCC 各落到哪里

第 10 讲把并发控制分了四大门派，对着项目 4 逐一验收：

- **MVCC（本项目的主体）**：版本链 + 快照隔离，是讲义里「为每个逻辑对象维护多个物理版本」的直接落地——写不覆盖旧版本，读按时间戳取快照，写者不阻塞读者。
- **TSO（时间戳排序）**：项目用两套时间戳给事务定序——读时间戳圈定可见版本，提交时间戳给出全局串行次序。时间戳就是这套乐观协议的「裁判」。
- **OCC（乐观并发控制）**：基调是乐观的——全程不拿锁，冲突在写入时（写写冲突即中止）与提交时（附加任务二的后向验证：与本事务开始后才提交的事务比对读写集交集）才暴露。讲义里 OCC 的三阶段在项目里对应：私有工作区 = 事务的写集与撤销日志缓冲；验证 = 提交时检查；安装 = 提交时统一打时间戳。
- **2PL（两阶段锁）**：本项目不实现它。较早学期（2022 秋及更早）的项目 4 是另一套题：实现悲观锁管理器（LockManager），支持多种锁模式与隔离级别，后台线程周期性构建等待图（waits-for graph）找死锁环、挑牺牲者中止。旧博客说的「项目 4 做锁管理器」即那一版；2024 秋的代码里仍保留着锁管理器的挂钩（执行上下文持有其指针），但题目已整体转向 MVCC。

水位线与垃圾回收则是讲义里 MVCC 特有的「版本空间管理」：只要还有低读时间戳的事务活着，它可能要读的旧版本（撤销日志）就不能回收——这也是官方只在事务全停时才触发停世界回收的原因。隔离级别的取舍同样呼应讲义：快照隔离挡住脏读与不可重复读，但挡不住写偏斜；附加任务二在提交时用后向验证补上最后一块，代价是提交必须串行化、且可能中止。死锁在乐观协议下不复存在——没有锁，就没有等待环。

## 6. 给站内学员的提示

依赖与顺序：项目 4 的正确性压在项目 1、项目 2 上（官方原话），站内判题版 Proj1、Proj2 先通过再开工。项目 3 未全部完成也能在项目 4 拿满分，前提是接受按 MVCC 重写那批执行器。学习节奏上先学完第 10 讲（事务与并发控制），再把官方文档完整读一遍——官方明说，这比边写边读省时间。

实操建议：尽早写 `TxnMgrDbg`；按官方里程碑逐个点亮测试套件（TxnTimestampTest → TxnScanTest → TxnExecutorTest → 索引与并发 → 附加任务）。官方也提醒：从 80 分到 100 分所花的时间可能与此前所有任务相当，先把生活里更要紧的事照顾好是合理选择。最后照例重申学术诚信：实现与调试细节都不要公开。
