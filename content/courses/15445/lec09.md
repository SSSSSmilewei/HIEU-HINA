# 第 9 讲：查询优化

> 本页讲义由海纳协会依据 CMU 15-445 数据库系统导论官方课程讲义（Lecture Notes，Andy Pavlo 等著）整理编写，中英文逐段对照；如有出入以官方原文为准。官方讲义版权归 CMU 数据库组，整理与中文译文 © 海纳协会。本页是非官方讲义，仅供本校师生内部非商业学习交流使用，不得对外转载。

## 9.1 概览

SQL 是声明式（Declarative）语言：一条查询只告诉 DBMS「要算什么」，不告诉它「怎么算」。因此，DBMS 必须把每条 SQL 语句翻译成一个可以执行的查询计划（Query Plan）。同一个查询存在许多等价的计划：同一个算子有多种实现（例如连接算法可选哈希连接或排序归并连接），不同的连接顺序也会带来巨大的性能差距。优化器（Optimizer）的工作，就是为任意给定的查询挑出（近似）最优的那个计划。

第一个查询优化器是 IBM 在 20 世纪 70 年代为 System R 设计的。在那之前，多数人并不相信 DBMS 能构造出比人更好的查询计划。System R 优化器确立的许多概念与设计决策一直沿用至今。查询优化被认为是构建 DBMS 中最困难的部分；有人尝试用机器学习改进优化器的准确率与效率，但目前还没有主流 DBMS 在生产中部署基于机器学习的优化器。

### 查询处理的流水线

一条 SQL 从进入 DBMS 到变成可执行计划，大致经过四个环节（官方讲义的架构图，这里用文字重述）：

1. 解析器（Parser）把 SQL 字符串切成词法单元，构造出语法树；\n2. 绑定器（Binder）查询系统目录（System Catalog），把语法树中出现的命名对象（表、列等）解析成内部标识符，产出逻辑计划（Logical Plan）；\n3. 树改写器（Tree Rewriter）依据模式信息对逻辑计划做规范化改写；\n4. 优化器（Optimizer）在等价计划中选出执行代价最小的方案，产出物理计划（Physical Plan）。

### 逻辑计划与物理计划

优化器的产出可以看作一个映射：把逻辑代数表达式映射到「最优的」等价物理代数表达式。逻辑计划大致对应查询中的关系代数表达式；物理算子（Physical Operator）则为计划中的每个算子指定具体的执行策略与访问路径（Access Path），并且可能依赖被处理数据的物理形态（例如是否有序、如何压缩）。逻辑算子到物理算子并不总是一一对应的：同一个逻辑连接，物理层可以是哈希连接，也可以是排序归并连接。

## 9.2 两类优化手段

高层看，查询优化有两条互补的路线：

1. 基于静态规则，即启发式（Heuristics）：把查询的片段与已知模式匹配，据此组装计划。这类规则把查询改写成更高效的形式；过程中可能要查阅系统目录以了解数据结构，但从不需要查看数据本身；\n2. 基于代价的搜索（Cost-Based Search）：读取统计信息、估算各等价计划的执行代价，由代价模型选出代价最低的计划。

实际系统把两条路线叠加使用：先用规则改写消除明显低效的部分，再做基于代价的搜索。后面的章节按这个顺序展开。

## 9.3 逻辑查询优化

逻辑优化用模式匹配规则把一个逻辑计划改写成等价的逻辑计划，本身不涉及执行代价。官方讲义把这类改写归在选择、投影、表达式三个方向之下。

### 谓词下推

- 谓词下推（Predicate Pushdown）：尽早执行过滤，让更少的元组流进后面的算子；\n- 重排谓词：把最具选择性的谓词放在最前面先做；\n- 拆分合取谓词（Split Conjunctive Predicates）：把 AND 连接的复杂谓词拆开，各自下推。

以「查询成绩为 A 的学生姓名」为例：过滤条件 `grade = 'A'` 只涉及 `enrolled` 表，把它下推到扫描处、在连接之前先过滤，前后的计划树如下：

```text
Before: filter above the join        After: filter pushed to the scan

     π name                             π name
       |                                  |
     σ grade='A'                       ⋈ sid=eid
       |                             /          \
     ⋈ sid=eid                  σ grade='A'     Scan student
    /         \                     |
Scan enrolled  Scan student      Scan enrolled
```

改写后，进入连接的 `enrolled` 元组只剩成绩为 A 的那一小部分。过滤越早做，昂贵算子要处理的行数越少——这是收益最稳的一类改写。

### 投影裁剪

- 尽早投影（Projection Pushdown），尽早生成更小的元组、压缩中间结果的体积；\n- 裁掉查询结果不需要、后续算子也用不到的所有属性；\n- 投影下推的收益取决于表的列数。

如果查询只取 `name` 和 `sid` 两列，DBMS 可以在扫描或连接之前把其余列全部裁掉：宽元组变成窄元组，能装进缓冲池和 CPU 缓存的元组数成倍增加。表的列越多、查询实际取的列越少，收益越大。

### 表达式重写

优化器还会把 WHERE/ON 子句中的表达式改写成一个更小的等价集合：先查找与模式匹配的表达式，找到就重写，反复执行直到没有规则能再匹配。两种典型改写：

```sql
-- Impossible predicate: the two equality checks can never both hold,
-- so the DBMS can determine the empty result at optimization time.
SELECT * FROM enrolled WHERE sid = 1 AND sid = 2;

-- Merging predicates: overlapping range constraints collapse into one.
SELECT * FROM student
WHERE age >= 1 AND age <= 150 AND age >= 1 AND age <= 100;
-- is rewritten as
SELECT * FROM student WHERE age BETWEEN 1 AND 100;
```

前者的谓词恒为假，优化期就能确定结果为空，整个计划可以退化成「直接返回空」；后者把冗余的范围约束合并成一个区间，运行期逐行求值的谓词数量随之减少。

## 9.4 子查询去关联

DBMS 把 WHERE 子句里的嵌套子查询当作「接收参数、返回单个值或一组值的函数」来处理。优化路径有两条：

- 改写查询：对嵌套子查询做去关联（De-correlation）与扁平化（Flattening），例如把子查询改写成 JOIN，消掉一层嵌套；\n- 分解查询：把嵌套查询拆出来单独执行，把结果存入临时表，再用临时表实现原查询的逻辑。

去关联的收益：相关子查询本来要对外层结果的每一行都重新求值一次；改写成连接后只需一次统一的执行，还能交给代价搜索统一调度。下面的例子把「选过成绩为 C 的课程的学生姓名」从相关子查询改写成连接：

```sql
-- Correlated: the subquery reads s.sid from the outer query,
-- so it is re-evaluated for every outer tuple.
SELECT s.name FROM student AS s
WHERE 'C' IN (SELECT e.grade FROM enrolled AS e WHERE e.sid = s.sid);

-- De-correlated and flattened into a single join. The DBMS implements
-- it as a semi-join (or adds DISTINCT) to preserve duplicate semantics.
SELECT DISTINCT s.name FROM student AS s, enrolled AS e
WHERE s.sid = e.sid AND e.grade = 'C';
```

对无法去关联的复杂嵌套（例如嵌套聚合），优化器走第二条路：先执行子查询、把结果落到临时表，再基于临时表完成原查询——相当于把一个大优化问题拆成几个小块，逐块分别优化。

## 9.5 单表查询与多表查询

单表查询（Single-Relation Query Plan）最大的难点是选访问方法（Access Method）：顺序扫描、二分查找、索引扫描等。多数新系统干脆只用启发式来选访问方法，不建复杂的代价模型。OLTP 查询尤其简单，因为它们是 sargable（Search Argument Able）的：存在一个明确最优的索引可用，简单启发式就能选中。

多表查询（Multi-Relation Query Plan）则随连接数量的增加而计划数爆炸，必须限制搜索空间，才能在可接受的时间里找到（近似）最优计划。枚举方法分两派：

- 生成式 / 自底向上（Generative / Bottom-up）：从零开始，逐步把计划搭到目标。代表：IBM System R、DB2、MySQL、PostgreSQL 等多数开源数据库；\n- 变换式 / 自顶向下（Transformation / Top-down）：从想要的结果出发，沿计划树向下搜索达成目标的最优计划。代表：SQL Server、Greenplum、CockroachDB、Volcano。

### 自底向上：System R 风格

- 把查询拆成块（Block），为每个块生成逻辑算子；\n- 为每个逻辑算子生成一组可以实现它的物理算子；\n- 迭代地构造使估计执行工作量最小的「左深树」（Left-Deep Tree）。

System R 先用静态规则做初步优化，再用动态规划（Dynamic Programming，DP）按分治的思路确定最佳连接顺序；多数开源数据库沿用这套流程，细节见下一节。

### 自顶向下：Volcano 风格

- 从「查询想要什么」的逻辑计划出发，用分支定界（Branch-and-Bound）搜索遍历计划树，把逻辑算子变换成物理算子；调用规则生成新节点，在树上搜索；\n- 搜索过程中持续跟踪全局最优计划；\n- 把数据的物理性质（排序等）当作规划时的一等公民对待。

### 左深树与连接顺序枚举

计划树的形状决定搜索空间的大小。仅连接顺序一项，讲义给出的量级就是 $4^n$：n 张表的连接约有 $4^n$ 种排列（连接满足交换律与结合律，等价排列太多），n 稍大就无法穷举——优化器必须限制搜索空间。左深树是最常用的限制：每个连接节点的内侧（右输入）都是基表，中间结果只出现在树的一条链上，方便流水线执行；完全任意的「茂密树」（Bushy Tree）形状太多，枚举代价高昂。

在左深树上做动态规划，子问题就是「表的子集」：对每个子集记录把它连接起来的最优左深计划的代价；1 表计划是各表的扫描，k 表最优计划由「某个 (k−1) 表子集的最优计划 + 一张新表」扩展而来。每个子问题只求解一次、答案直接复用，避免同一子序列被反复枚举。

一个最小的算例。设三张表 A、B、C 两两可连；扫描代价按页计分别为 100、50、200；两表连接的代价用「输入代价之和 + 输出页数」估计。DP 一层层填表：

| 步骤 | 子集 | 最优计划 | 代价 |\n| --- | --- | --- | --- |\n| 1 | {A} | Scan(A) | 100 |\n| 1 | {B} | Scan(B) | 50 |\n| 1 | {C} | Scan(C) | 200 |\n| 2 | {A,B} | Scan(A) ⋈ Scan(B)（输出 1000 页） | 1150 |\n| 2 | {A,C} | Scan(A) ⋈ Scan(C)（输出 1500 页） | 1800 |\n| 2 | {B,C} | Scan(B) ⋈ Scan(C)（输出 600 页） | 850 |\n| 3 | {A,B,C} | (Scan(B) ⋈ Scan(C)) ⋈ Scan(A)（输出 500 页） | 1350 |

到三表这一步，三条扩展路径分别是：{A,B} 再连 C 得 1150 + 500 = 1650；{A,C} 再连 B 得 1800 + 500 = 2100；{B,C} 再连 A 得 850 + 500 = 1350。最小是 1350，最优左深计划为 (B ⋈ C) ⋈ A。注意 DP 的关键在复用：{B,C} 的答案 850 直接取自上一层的表，不必重算；表越多，省下的重复枚举越可观。真实优化器还要在此基础上为每个连接节点挑选物理实现（哈希连接、归并连接等），也可能把扫描换成更便宜的索引扫描。

## 9.6 代价估算

规则改写之后，DBMS 枚举等价计划、逐一估计执行代价，在枚举完或超时前选出最好的那个。代价模型关注的指标分为物理与逻辑两类：

- CPU：代价小，但难估计；\n- 磁盘 I/O：块传输的次数；\n- 内存：占用的 DRAM 数量；\n- 网络：发送的消息数。

为了估算代价，DBMS 在内部目录中维护关于表、属性、索引的统计信息。不同系统的维护方式不同；多数系统用一张内部统计表避免临时计算，并在后台定期更新它。

对每个关系 R，DBMS 至少维护两个数字：元组数 $N_R$，以及属性 A 的不同取值个数 $V(A,R)$。据此可以推导出选择基数（Selection Cardinality）——属性 A 上平均每个取值对应多少条记录：

$$SC(A,R) = \frac{N_R}{V(A,R)}$$

注意这个推导假设数据是均匀分布的（Uniform Data）。这个假设经常不符合实际，但它把优化过程简化了很多。

### 选择率

谓词 P 的选择率（Selectivity）是满足 P 的元组所占的比例。关键观察：谓词的选择率等价于该谓词为真的概率，因此概率论规则可以直接用于选择率的组合——处理复杂谓词时尤其有用。基本谓词的选择率公式（均匀假设下）：

| 谓词 | 选择率 |\n| --- | --- |\n| $A = c$ | $SC(A,R) \\,/\\, N_R = 1 / V(A,R)$ |\n| $A \\neq c$ | $1 - 1 / V(A,R)$ |\n| $A > c$ | $(max(A) - c) \\,/\\, (max(A) - min(A))$ |\n| $c_1 < A < c_2$ | $(c_2 - c_1) \\,/\\, (max(A) - min(A))$ |

$$sel(P_1 \land P_2) = sel(P_1) \times sel(P_2)$$

$$sel(P_1 \lor P_2) = sel(P_1) + sel(P_2) - sel(P_1) \times sel(P_2)$$

$$sel(\neg P) = 1 - sel(P)$$

合取（AND）时，若假设各谓词独立，总选择率等于各选择率的乘积；析取（OR）用容斥原理；否定（NOT）用 1 减去原选择率。官方讲义的取反查询示例正是这么算的：先算正向查询的选择率，再被 1 减，得到的估计与实际精确吻合。

做个小计算。设 `student` 表有 $N_R = 10000$ 行；属性 `status` 有 20 种取值且均匀分布；属性 `age` 均匀分布在 15 到 35 之间。查询条件是 `status = 'A'` 且 `age > 25`：$sel(\\text{status} = \\text{A}) = 1/20 = 0.05$，$sel(\\text{age} > 25) = (35 - 25)/(35 - 15) = 0.5$；按独立假设取合取，总选择率 $0.05 \\times 0.5 = 0.025$，估计命中 $10000 \\times 0.025 = 250$ 行。取反（NOT）时选择率就是 $1 - 0.025 = 0.975$。

### 连接的基数估计

连接输出的规模也能从同样的统计量推导。对等值连接 $R \bowtie_A S$：

$$|R \bowtie_A S| = \frac{|R| \times |S|}{\max\bigl(V(A,R),\; V(A,S)\bigr)}$$

直觉：外表的每条元组平均匹配内表中 $|S|/V(A,S)$ 条（假设内表的每个键也出现在外表中）；对称地，反过来也有 $|R|/V(A,R)$。两个估计里取分母更大的那个，即更保守的一个。

## 9.7 直方图与采样

真实数据往往是偏斜的，均匀假设容易失真；而把每个值的出现次数都存进统计表又太贵。直方图（Histogram）是折中：把相邻的取值归进桶里，只存每个桶的计数。

等宽直方图（Equi-Width Histogram）把取值范围切成宽度相同的桶；等深直方图（Equi-Depth Histogram）调整桶的边界，让每个桶内的元组数大致相等。用一组玩具计数看两种分桶的差别：

| 取值 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n| 计数 | 45 | 5 | 5 | 40 | 3 | 1 | 1 | 0 |

等宽切成两个桶 [1,4] 与 [5,8]，计数是 95 与 5——几乎所有信息都挤在第一个桶里，第二个桶形同虚设；改成等深，边界落在 3 与 4 之间，两个桶各约 55 与 45，无论谓词落在哪一段都有可用的计数。对偏斜数据，等深直方图的估计通常更稳。除了直方图，一些系统还用略图（Sketch）这类近似统计结构生成数据集的概要。

另一条路是采样（Sampling）：从表里抽取一份分布相近的小样本，把谓词直接作用在样本上量出选择率，再按比例放大回全表。当底层表的改动超过某个阈值（例如 10% 的元组）时，DBMS 更新样本。

## 9.8 选择率估算的坑

上面所有公式都建立在三个假设之上：

- 数据均匀（Uniform Data）：除了少数「重击者」（Heavy Hitters，出现次数极多的取值）以外，值的分布是相同的；\n- 谓词独立（Independent Predicates）：不同属性上的谓词互不相关；\n- 包含原则（Inclusion Principle）：连接键的定义域重叠，内表的每个键也存在于外表中。

真实数据经常打破这些假设，最伤的是相关性。看一个例子：属性 `make`（品牌）与 `model`（车型）各有 100 个不同取值。按独立假设，

$$sel(\text{make} = \text{Toyota} \land \text{model} = \text{Corolla}) = \frac{1}{100} \times \frac{1}{100} = \frac{1}{10000}$$

可 Corolla 本来就只产自 Toyota——两个谓词强相关：满足 `model = 'Corolla'` 的行全部满足 `make = 'Toyota'`，真实选择率约为 $1/100$，独立假设把它低估了约 100 倍；估计的中间结果规模随之错 100 倍，优化器很容易据此挑错连接顺序。

实践中的缓解手段：把强相关的属性放进同一个（多属性）直方图统计；或用「查询反馈」——记录最近在同一批表上真实执行过的查询的实际基数——校准统计信息。这些手段能收窄误差，但没法根除：基数估计注定是近似的，这正是下一节「自适应」存在的原因。

## 9.9 自适应查询执行

估算终归会错，而错得离谱时，再精心的计划也会跑得很慢。自适应查询执行（Adaptive Query Execution）的思路：与其在执行前把计划一次定死，不如在执行过程中根据实际观察到的中间结果规模，调整尚未执行的部分。常见形态有两类：

- 执行中重优化（Mid-Query Re-Optimization）：在计划里预设检查点，运行到检查点时核对实际基数与估计值，偏差过大就对剩余计划重新优化；\n- 算法切换：算子根据上游实际到达的行数，在几种实现之间切换——例如哈希连接发现构建侧只有寥寥几行，就换回嵌套循环连接更划算。

代价是要在计划里保留检查点、统计实际行数，并为「换计划」付出额外的调度成本；换来的是把「估错」的损失从整条查询降到局部算子。这也是工业界数据库持续投入的方向之一。

## 9.10 一个简单优化器的流程

把这一讲串起来，一个教学规模的优化器大致长这样（Python 伪代码）：

```python
def optimize(sql):
    # 1) Parse: SQL string -> syntax tree
    ast = parse(sql)

    # 2) Bind: resolve names via the catalog -> logical plan
    logical = bind(ast, catalog)

    # 3) Rewrite: heuristic rules (pushdown, pruning, decorrelation)
    logical = rewrite(logical, rules)

    # 4) Search: enumerate left-deep join orders with dynamic
    #    programming over subsets of tables, guided by statistics
    best = join_order_search(logical, stats)

    # 5) Physicalize: pick an implementation and access path
    #    for every logical operator
    plan = physicalize(best, stats)

    return plan
```

真实优化器远比这个骨架复杂——规则的触发顺序、代价模型的校准、统计信息的更新策略，都是工程上反复打磨的部分——但任何工业级优化器都可以看作「改写 → 枚举 → 估代价 → 选择」这条流水线的展开。
