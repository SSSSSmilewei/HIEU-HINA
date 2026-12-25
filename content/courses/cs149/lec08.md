# 第 8 讲：数据并行思维

> 本页是海纳协会依据 Stanford CS149（Kayvon Fatahalian、Kunle Olukotun）官方课表主题与 CMU 15-418 官方幻灯片自编的中英双语讲义整理稿。课程内容 © Stanford University 与 Carnegie Mellon University；整理稿仅供本校师生内部非商业学习交流使用，不得对外转载。

写过几周 CUDA 就会发现，花样百出的 kernel 其实反复在用几个模式：对每个元素做同一件事、按表取数、按表写数、折半合并、前缀累计。本讲把这套「数据并行思维」正式化：**map、gather、scatter、reduce、scan**，以及它们拼出的 compact、分段操作与并行排序。这些原语不只是 GPU 习语——Spark SQL 的关系算子、数据库的向量化执行、机器学习里的稀疏结构，底层都是同一批积木。站内作业 3 就围绕它们展开。

## map、gather、scatter

三个最基本的「形状」：**map** 是一一映射，输出 $i$ 只依赖输入 $i$；**gather** 以「输入地址表」为下标：输出 $i$ 读 $in[\text{src}[i]]$，只读不冲突；**scatter** 以「输出地址表」为下标：把 $in[i]$ 写到 $dst[i]$，多个元素可能写同一地址，必须定义冲突规则（谁赢？累加？还是干脆声明为未定义行为）。

```cpp
// map: element-wise, embarrassingly parallel
for (int i = 0; i < n; i++)
  out[i] = f(in[i]);
// gather: indexed reads (no conflicts possible)
for (int i = 0; i < n; i++)
  out[i] = in[src[i]];
// scatter: indexed writes (conflicts must be resolved)
for (int i = 0; i < n; i++)
  dst[d[i]] = in[i];
```

map 是最「白给的」并行：元素间零依赖，开多少线程都行。gather 天然并行且无写冲突，但 `src` 乱跳时访问毫无局部性。scatter 是三者中唯一要操心正确性的：CUDA 的原子加、按 key 分桶、直方图统计都藏在它背后；很多框架干脆把 scatter 改写成 gather + compact 来回避冲突。

## reduce：分治归约

$sum = x_0 + x_1 + \dots + x_{N-1}$ 看上去最串行（累加器依赖上一步），但加法满足**结合律**，可以两两合并、逐层折半，长出一棵归约树：

$$
\text{steps} = \log_2 N, \qquad \text{work} = N - 1
$$

```cpp
// pairwise tree reduce (in place): result ends up in a[0]
for (int stride = 1; stride < n; stride *= 2)
  for (int i = 0; i + stride < n; i += 2 * stride)
    a[i] = a[i] + a[i + stride];
```

第 0 层有 $N/2$ 个加法同时可做，并行度逐层折半，最后一层天然串行——「树根是串行的」是归约的固有形状，不必强求完美。两个提醒：浮点加法不严格结合，树形求和与串行累加的舍入结果可能略有不同（常常还更准）；reduce 可换成任何满足结合律的算子——min/max、矩阵乘、集合并——**找到结合律，就找到并行化的钥匙**。

## scan：前缀和

前缀和 $out[i] = x_0 + \dots + x_i$（inclusive）或 $out[i] = x_0 + \dots + x_{i-1}$（exclusive）更是串行得彻底：每个输出依赖它前面的所有输入。并行 scan 的存在是本讲最反直觉也最有用的结果——算地址、分桶、流压缩全靠它。两种经典算法各有取舍。**Hillis–Steele**（inclusive）：每一轮让 $x_i$ 加上它左侧相距 stride 处（下标 $i - \text{stride}$）的元素，stride 每轮翻倍：

$$
\text{Hillis--Steele: } \text{steps} = \log_2 N, \qquad \text{work} = N \log_2 N
$$

拿 $[1, 2, 3, 4]$ 走一遍：stride=1 得 $[1, 3, 5, 7]$，stride=2 得 $[1, 3, 6, 10]$。步数极优（$\log N$ 轮），但每轮全数组做加法，总工作量是串行的 $\log N$ 倍——**用工作量换步数**的典型。**Blelloch**（exclusive）：up-sweep 就是上面的树形归约，把部分和收进数组后半部；down-sweep 从恒等元 0 出发、自右向左把部分和分发回每个位置：

$$
\text{Blelloch: } \text{work} = 2(N-1) = O(N), \qquad \text{steps} = 2\log_2 N
$$

同一输入 $[1, 2, 3, 4]$ 的 exclusive scan 结果是 $[0, 1, 3, 6]$。工作量 $2(N-1)$ 与串行同阶，步数仍是 $O(\log N)$——规模大、scan 在热点路径上时用 Blelloch；图省事或规模小时 Hillis–Steele 够用。

## compact 与 segmented scan

**compact**（流压缩）：把满足条件的元素紧排到前部并保持相对顺序，比如「留下所有正数」。三步走：

- `map` 出 0/1 标志数组（谁留下）；
- 对标志做 **exclusive scan**，得到每个留下元素的目标下标（它前面有几个留下的）；
- 一次 `scatter` 把元素搬到目标位置。

去零、稀疏化、过滤器、直方图分桶整理，全是 compact 的马甲。**segmented scan** 处理变长结构：把一串变长列表铺平成一维数组，给每个元素配一个「是否段首」的标志，让 scan 在段边界处清零重来，等价于对每段独立做 scan/reduce。数据库按行组聚合、图算法对每个点的邻接表做操作，都编译成 segmented 原语。

## 并行归并排序思想

归并排序天然分治：两半**递归排序完全并行**，难点在 merge。两条常见思路：一是并行归并——每个元素在对方半段里二分查找「比自己小的元素个数」，两边的排名相加就是最终下标，一次 scatter 直达终点（用 rank + scatter 重写了归并）；二是比较网络（如 bitonic sort），用 $O(\log^2 N)$ 步的固定交换模式，硬件感强。重点不在选哪种，而在体会：**看似串行的「合并」也能翻译成原语组合**。

## 为什么这些原语是底座

回头看各行各业：Spark SQL 的 filter 是 compact、join 是 gather（或哈希 scatter）、group-by 聚合是 segmented reduce；GPU 库（Thrust、CUB）把 sort/reduce/scan 封装成 API；数据库向量化执行器、稀疏矩阵乘、图算法都在这几块积木上搭。学会用「map/reduce/scan 能不能表达」的眼光审视串行程序，是并行程序员最重要的一次思维升级——站内作业 3 的每个任务都是一次这样的翻译练习。

## 本讲小结

- map/gather/scatter 是三块基本积木；只有 scatter 需要处理写冲突。
- reduce 靠结合律造成树：$\log_2 N$ 步、$N-1$ 个操作。
- scan：Hillis–Steele $\log_2 N$ 步但 $N\log_2 N$ 工作量；Blelloch $2(N-1)$ 工作量、$2\log_2 N$ 步。
- compact = 标志 + 排他 scan + scatter；segmented scan 把变长结构拉回原语世界。
- 归并排序的合并可用 rank + scatter 或比较网络重写。
- 这些原语是 Spark SQL、GPU 库、数据库引擎的公共底座。

第 9 讲把这批原语搬到集群上：数据不再共享内存，编程模型换成不可变数据集与血缘——Spark 登场。
