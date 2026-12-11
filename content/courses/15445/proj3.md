# 项目 3 指南：查询执行器与优化器（Project 3: Query Execution & Optimization）

> 本页指南由海纳协会依据 CMU 15-445 官方项目文档（BusTub Project 3/4，15445.courses.cs.cmu.edu，© CMU 数据库组）整理编写，中英文逐段对照；如有出入以官方文档为准。整理与中文译文 © 海纳协会。仅供本校师生内部非商业学习交流使用，不得对外转载。

项目 3 是 BusTub 四个项目中体量最大、战线最长的一个：它不再是实现一个孤立组件，而是把前两个项目的成果组装成一条真正执行 SQL 的流水线。本页是站内架构指南：先看官方任务全景，再讲执行器架构与数据流，最后给出本地构建评测的分步教程。文中命令均原样引自官方文档与官方仓库 README，未写明之处以官方 README 为准。

## 1. 为什么说项目 3 是全课程最大的工程

到项目 2 为止，你手里有一个能取页的缓冲池管理器（Buffer Pool Manager）和一棵能查数据的 B+ 树索引，但 BusTub 还只是「假装」执行 SQL：查询层用 MockScan 执行器按固定算法凭空生成元组，所以那些表不能增删改。项目 3 要把存储层与查询层真正接通：从缓冲池取页、从表堆扫元组、用你的 B+ 树做索引扫描，把一条 SQL 拆成一棵执行器树跑出结果。

说它最大，可以数出三个理由。第一，跨度大：要新写或改动 11 个执行器加 2 条优化规则，涉及表堆、系统目录、索引、缓冲池与优化器多个子系统。第二，它是前序项目的总装：官方明确说本项目依赖项目 2 的 B+ 树实现——所有索引操作都跑在你的 B+ 树上；外部归并排序还要把中间结果放进临时页，页的固定、驱逐、删除全靠项目 1 的页守护与缓冲池。第三，它有设计题：外部归并排序的中间页格式（`SortPage`）官方不提供，要自己设计页面布局与读写方法。项目要求独立完成，不允许组队。

## 2. 官方任务总览（2024 秋）

本站采用 2024 年秋季（Fall 2024）的官方项目。项目 3 由四个必做任务与一个可选的排行榜任务组成；开工前先在仓库里运行 `git pull public master` 拉取最新代码。

| 任务 | 执行器与规则 | 要点 |
| --- | --- | --- |
| Task #1 访问方法执行器 | SeqScan、Insert、Update、Delete、IndexScan 与 SeqScan→IndexScan 优化规则 | 直接读写真实表；增删改要同步维护表上的全部索引；优化规则需支持 `WHERE v1 = 1`、`WHERE 1 = v1`、`WHERE v1 = 1 OR v1 = 4` 三类点查形态，AND 连接的多条件不拆分、仍走顺序扫描 |
| Task #2 聚合与连接执行器 | Aggregation、NestedLoopJoin、NestedIndexJoin | 聚合用哈希表按分组键累计，`DISTINCT` 也由聚合算子承担；嵌套循环连接支持内连接与左连接；右表有索引的等值连接由优化器改写为索引嵌套连接 |
| Task #3 哈希连接与优化 | HashJoin 与 NestedLoopJoin→HashJoin 优化规则 | 连接谓词为若干「列 = 列」等值条件以 AND 相连时可改写；要把两侧连接键表达式从谓词树中拆出来，等值条件两边可能左右颠倒 |
| Task #4 外部归并排序与 Limit | ExternalMergeSort、Limit | 排序键与索引不符时 ORDER BY 走排序节点；数据放不进内存，中间结果存临时页，本学期两路归并即可；Limit 只截断输出条数，不支持 OFFSET |

排行榜任务（可选）给三条「烂 SQL」出优化：多表连接的谓词拆解下推、对「疯狂数据科学家」查询做列裁剪与公共表达式消除并把恒假过滤变成空扫描、给哈希连接构建侧加布隆过滤器。排行榜不影响满分，且排行榜测试里的段错误与超时不倒扣分；部分测试会用 `set force_optimizer_starter_rule=yes` 强制使用起步规则，保证优化不破坏正确性。

## 3. 算子的输入输出模型：P0–P2 的成果怎么被用上

BusTub 用迭代器模型（Iterator Model，火山模型）处理查询：每个执行器实现一个 `Next` 函数，被反复调用，每次返回一条元组或报告「没有更多了」；父执行器在自己的 `Next` 里循环调用子执行器的 `Next`，逐条处理。BusTub 的 `Next` 还会带回记录标识符（Record Identifier，RID）——元组在表中的唯一标识。执行器由 `src/execution/executor_factory.cpp` 按计划树创建。

每个计划节点都声明了自己的输出模式（schema）：执行器产出的元组必须严格按节点声明的列与类型拼装，否则官方单元测试直接判错。动手写每个执行器前，先回答三个问题：输入从哪来（子执行器、表堆还是索引）、输出长什么样（模式与列类型）、状态放哪里（`Init()` 里建好，`Next()` 里用）。

把镜头拉近到数据流，就能看见前几个项目的成果在哪里兑现：

- **SeqScan**：用 `TableHeap` 的 `TableIterator` 逐页扫过表堆，页都经由项目 1 的 `BufferPoolManager` 取放；注意 `TableIterator` 前自增与后自增的区别，跳过 `TupleMeta` 里 `is_deleted_` 为真的元组；输出是元组与其原始 RID 的副本。
- **Insert / Update / Delete**：经 `TableHeap` 修改数据，并用 `Catalog::GetTableIndexes()` 找出该表的全部索引逐一维护——索引底层就是项目 2 的 B+ 树；官方提示更新可以「先删后插」。
- **IndexScan**：把索引对象安全转型为 `BPlusTreeIndexForTwoIntegerColumn`，点查用 `ScanKey`，有序扫描用索引迭代器，且只需处理升序；本学期只考单列、唯一、整数索引，测试不插入重复键。
- **ExternalMergeSort**：官方假设数据放不进内存，中间排序结果存进临时页，页面布局自己设计；本学期只排定长元组，单页内可用 `std::sort`，但不许对全部元组排序；页的取放交给项目 1 的页守护（自动固定与解除固定），每轮归并后不再使用的页必须删除，否则缓冲池里会堆满「僵尸页」。
- **Aggregation / HashJoin**：聚合有官方提供的 `SimpleAggregationHashTable`，哈希连接也允许假设哈希表整表装进内存；但两者的构建阶段都是流水线断点（pipeline breaker），要想清楚放在 `Init()` 还是第一次 `Next()` 里。

IndexScan 的转型写法，官方文档直接给出：

```cpp
tree_ = dynamic_cast<BPlusTreeIndexForTwoIntegerColumn *>(index_info_->index_.get())
```

## 4. 架构讲解：从 SQL 到执行器树

一条 SQL 在 BusTub 里走四步：解析器与绑定器（binder）把它变成抽象语法树（`*` 在这一步展开成具体列）；规划器（planner）生成查询计划树；优化器（optimizer）按规则改写计划；最后 `ExecutorFactory` 依计划树实例化执行器。`EXPLAIN` 打印整个流程的产物，是本项目最重要的自查工具——官方要求你先用它给自己构造测试查询：

```sql
bustub> EXPLAIN SELECT * FROM __mock_table_1;
=== BINDER ===
BoundSelect {
 table=BoundBaseTableRef { table=__mock_table_1, oid=0 },
 columns=[__mock_table_1.colA, __mock_table_1.colB],
 groupBy=[],
 having=,
 where=,
 limit=,
 offset=,
 order_by=[],
 is_distinct=false,
}
=== PLANNER ===
Projection { exprs=[#0.0, #0.1] } | (__mock_table_1.colA:INTEGER, __mock_table_1.colB:INTEGER)
MockScan { table=__mock_table_1 } | (__mock_table_1.colA:INTEGER, __mock_table_1.colB:INTEGER)
=== OPTIMIZER ===
MockScan { table=__mock_table_1 } | (__mock_table_1.colA:INTEGER, __mock_table_1.colB:INTEGER)
```

这个例子里，绑定器把 `SELECT *` 展开成 `colA`、`colB` 两列，规划器生成「投影 + MockScan」的两节点计划，优化器删掉了冗余的投影。计划树由三类零件组成：

- **计划节点（PlanNode）**：`include/execution/plans/` 下每个算子一个类（`SeqScanPlanNode`、`HashJoinPlanNode` 等），携带算子参数与输出模式；记号 `#0.0` 表示「第 0 个孩子的第 0 列」，连接计划里常见的 `#0.0 = #1.0` 即由此而来。
- **表达式（Expression）**：定义在 `include/execution/expressions/` 下，常用三种：直接取孩子输出某列的 `ColumnValueExpression`、表示常量的 `ConstantExpression`、按树组合运算的 `ArithmeticExpression`（`1 + 2` 就是一个算术节点挂两棵常量子树）。
- **执行上下文（ExecutorContext）**：执行器运行的全局环境，持有当前事务、系统目录、缓冲池管理器、事务管理器与锁管理器的指针，执行器通过 `GetExecutorContext()` 取用。

优化器是规则式（rule-based）的：每条规则自底向上递归地先作用于孩子节点，再判断当前节点能否改写成目标结构。官方仓库自带一批起步规则供参考（合并恒等投影、把 Filter 合并进嵌套循环连接、消除恒真过滤、按索引改写 ORDER BY 等），你要实现的是其中两条：

- **SeqScan→IndexScan**（`src/optimizer/seqscan_as_indexscan.cpp`）：先把过滤谓词下推进 SeqScan（合并 Filter 与扫描的 `merge_filter_scan` 已由官方提供），再检查过滤列上有没有索引；有就改写成索引扫描。三类点查形态都要支持：正向等值、把列写在右边的反向等值、同一索引上的多个等值点查（OR 相连）。
- **NestedLoopJoin→HashJoin**（`src/optimizer/nlj_as_hash_join.cpp`）：当连接谓词是若干「列 = 列」等值条件的 AND 组合时，把左右连接键表达式从谓词树里递归抽取出来，改写为哈希连接；`ColumnValueExpression::GetTupleIdx` 可以判断某列属于外侧还是内侧表。官方提醒规则的施加顺序有讲究：要先合并 Filter 与连接，再做 NLJ→HashJoin。

另外注意：`SELECT DISTINCT` 在 BusTub 里没有独立的去重执行器，规划器把它计划成「按全部输出列分组」的聚合；HAVING 也不在聚合执行器内部处理——规划器会在聚合节点之上再放一个 Filter 节点。

## 5. 本地构建与评测教程

以下步骤按官方 README 与项目文档整理，命令逐字引用；学期之间细节可能有调整，以官方 README 为准。BusTub 推荐在 Ubuntu 24.04 或 macOS 上开发，评测环境是 Ubuntu 24.04，不支持 WSL。

第一步，获取代码。官方流程要求 CMU 学生把公共仓库复制成私有仓库再开发，并强调不要公开项目代码；站内自修同学直接克隆公共仓库即可：

```console
$ git clone https://github.com/cmu-db/bustub.git
$ cd bustub
```

第二步，装依赖、配置并构建。Linux 先运行包安装脚本；Debug 构建默认开启 AddressSanitizer：

```console
$ sudo build_support/packages.sh
$ mkdir build
$ cd build
$ cmake -DCMAKE_BUILD_TYPE=Debug ..
$ make -j$(nproc)
```

第三步，编译并运行 BusTub shell，像用普通数据库一样把玩它。官方文档给出的命令：

```console
cd build && make -j$(nproc) shell
./bin/bustub-shell
```

shell 里用 `\dt` 列出所有表，默认预置三张有数据的 mock 表；语句必须以分号结尾（`\dt` 这类内部命令除外）；只支持 INT 和 VARCHAR(n)，字符串用单引号；不支持 DROP TABLE / DROP INDEX，重启 shell 即可重置；在 CLion 终端里跑 shell 要加 `--disable-tty` 参数。测每个执行器时，先用 `EXPLAIN` 确认查询确实落在了要测的执行器上。

第四步，跑官方测试。本项目全部测试都是 SQLLogicTest 格式（源自 SQLite），官方明确说明所有测试公开、没有隐藏测试，文件在 `test/sql/` 下：

```console
make -j$(nproc) sqllogictest
./bin/bustub-sqllogictest ../test/sql/p3.00-primer.slt --verbose
```

按官方里程碑：完成 Task #1 后应过 SQLLogicTests #1 到 #6，Task #2 后过 #7 到 #13，Task #3 后过 #14 到 #15。

第五步，风格检查。代码必须遵守 Google C++ 风格，否则项目计零分：

```console
$ make format
$ make check-lint
$ make check-clang-tidy-p3
```

调试时若 AddressSanitizer 干扰调试器，可以关掉全部 sanitizer 重新配置（macOS 只有地址消毒、没有泄漏消毒）：

```console
$ cmake -DCMAKE_BUILD_TYPE=Debug -DBUSTUB_SANITIZER= ..
```

提交：在 build 目录运行 `make submit-p3` 生成 `project3-submission.zip`，提交到 Gradescope；非 CMU 学生在截止日后可用官方公开的自动评分器，提交前按官方 README 先运行 `python3 gradescope_sign.py` 签署协议。

## 6. 给站内学员的提示

依赖关系先排对：项目 3 直接压在项目 1、项目 2 的成果上——IndexScan 与增删改的索引维护跑在 P2 的 B+ 树上，外部归并排序靠 P1 的页守护管理临时页。先把站内判题版 Proj1（LRU-K 与缓冲池）、Proj2（B+ 树）做通过，再上 P3；站内判题版是官方接口的独立裁剪版，两边代码可以互相复用。学习节奏上，先学完站内第 6–9 讲（排序与聚合、连接算法、查询执行、查询优化）再动手，边学边做正反馈最强。

实现顺序照官方任务序号推进即可：做完 Task #1 你就能自己建表、插数据去测后面的算子。写聚合与哈希连接前想清楚构建阶段放 `Init()` 还是首次 `Next()`；官方也允许先做更简单的 Limit 练手（但测试不会单独考不带排序的 Limit）。常见坑官方都写在文档里：`TableIterator` 的前自增 / 后自增别用反；被删的元组不要输出；空表聚合时 `CountStarAggregate` 返回 0、其余聚合返回整数 NULL；`make clean` 不能完全重置编译，必要时删掉 build 目录重新 cmake。最后是学术诚信：不要在任何公开仓库发布你的项目实现。
