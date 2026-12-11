> 本页讲义由海纳协会依据吴恩达《机器学习专项》第三门课第一周（Clustering）的官方课程内容编写：课程 © DeepLearning.AI & Stanford Online（Coursera），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P 见本条目链接。公式与代码和官方课程一致，如有出入以官方为准。

## K-Means：分配与更新两步循环

前两门课解决的都是「每个样本带着标签 $y$」的监督学习。第三门课从这一讲起转向无监督学习——手里只有特征 $x$，没有任何标签，而 K-Means 是其中最常用的聚类算法：给定簇数 $K$，把样本按几何距离自动分簇。本讲把它的全部部件走一遍：两步循环、优化目标、随机初始化与簇数选择，为后面的异常检测与推荐系统打底。

### 聚类：没有标签的学习

聚类问题只有输入没有输出：给定 $m$ 个样本 $x^{(1)},\dots,x^{(m)}$，要把它们分成若干组，组内相似、组间有别。典型用途有市场细分（按消费行为把客户分群、分别营销）、新闻按主题自动归类、DNA 测序分组、天文数据里找星系团。K-Means 的做法是先定 $K$ 个簇，为每簇设一个「质心」$\mu_1,\dots,\mu_K$（簇的中心点），然后交替执行两步：把每个样本划给最近的质心，再把质心挪到自己那簇的中心。

### 算法：分配与更新两步循环

每轮迭代做两件事。**分配**：把每个样本划给最近的质心，得到归属 $c^{(i)}$；**更新**：把每个质心挪到所属簇的均值点：

$$
c^{(i)} := \arg\min_k\,\bigl\lVert x^{(i)} - \mu_k\bigr\rVert^2, \qquad
\mu_k := \frac{1}{\lvert C_k\rvert}\sum_{i \in C_k} x^{(i)}
$$

```python
# k-means (Lloyd's algorithm), pseudocode form
centroids = random_init(points, K)
for _ in range(iters):
    assign = [nearest_centroid_index(p, centroids) for p in points]  # step 1: assign
    centroids = [cluster_mean(points, assign, k) for k in range(K)]  # step 2: update
```

两个实现细节按作业口径定死：比较「最近」用平方欧氏距离就够（开方不改变大小关系，还省一次开方）；到多个质心等距时取下标最小的那簇。单步写成纯 Python，函数签名与作业 5 第 1 题一致：

```python
# one Lloyd step (same interface as Assignment 5, Task 1)
def assign_clusters(points, centroids):
    out = []
    for p in points:
        best, best_d = 0, None
        for ci, c in enumerate(centroids):
            d = sum((pi - c[j]) ** 2 for j, pi in enumerate(p))  # squared distance
            if best_d is None or d < best_d:
                best, best_d = ci, d  # ties keep the smallest index
        out.append(best)
    return out


def update_centroids(points, assign, k):
    dim = len(points[0])
    sums = [[0.0] * dim for _ in range(k)]
    counts = [0] * k
    for p, a in zip(points, assign):
        counts[a] += 1
        for j in range(dim):
            sums[a][j] += p[j]
    return [[v / counts[ci] for v in sums[ci]] if counts[ci] else None for ci in range(k)]
```

`update_centroids` 对空簇返回 `None`，由调用方处理——作业口径是空簇质心保持原位不动。循环跑满 `iters` 轮后输出最终质心、每点簇下标与 inertia，整个流程就是官方 lab 的 `find_closest_centroids` / `compute_centroids`。

### 优化目标：inertia 每步单调下降

K-Means 实际是在最小化一个明确的目标函数（sklearn 称之为 inertia）：

$$
J = \sum_{i=1}^{m}\bigl\lVert x^{(i)} - \mu_{c^{(i)}}\bigr\rVert^2
$$

分配步在质心固定的前提下把每点划给最近质心，只会降 $J$；更新步在划分固定的前提下把质心挪到簇均值——均值恰是使平方距离和最小的位置，同样只会降 $J$。两步交替，$J$ 单调不增，算法必然收敛；但收敛点通常是**局部最优**，并不保证全局最。

### 初始化：多次随机重启取最优

初始质心一般从样本中随机抽取 $K$ 个点。运气不好会「咬错」：两个初始质心都落在同一侧时，一个真实簇可能被劈成两半，另一个簇被整体吞掉，收敛出的分簇很差。标准对策是多次随机初始化：各自收敛后比较 inertia，取最小的那次；官方 lab 跑了 50 组。这只是缓解、不是根治，但实践里性价比极高。

### 簇数 K 怎么选

$K$ 是超参数，不是学出来的。肘点法：从小到大试不同的 $K$，画出 inertia 随 $K$ 变化的曲线，取「由陡转缓」的拐点。但曲线常常没有明显的肘，这时回到下游用途定夺——官方的例子是 T 恤尺码：要「小中大三档够穿」就选 3，要「五档显得高档」就选 5。聚类本身没有唯一正确答案，服务于目的就好。

### 一个数值例子

一维样本 $0, 2, 10, 12$，取 $K=2$，初始质心 $0$ 与 $5$。第一轮分配：$0$ 与 $2$ 离质心 $0$ 近（$|0-0|^2=0$、$|2-0|^2=4$），$10$ 与 $12$ 离 $5$ 近，得划分 $\{0,2\}$ 与 $\{10,12\}$，此刻 inertia 为 $0+4+25+49=78$。更新后质心挪到簇均值 $1$ 与 $11$，inertia 降到 $1+1+1+1=4$；第二轮分配结果不变，已经收敛。坏初始化的例子：样本 $0, 2, 3, 5$ 取初始质心 $0$ 与 $5$ 能收敛到漂亮的 $\{0,2\}$ 与 $\{3,5\}$（inertia $=4$）；改取 $0$ 与 $3$ 则两步后就锁死在 $\{0\}$ 与 $\{2,3,5\}$（inertia $\approx 4.67$）——单点孤簇的差分法，多次重启要救的正是这种情形。

### 常见坑

- **特征不缩放**：收入以万计、年龄以十计，直接算欧氏距离时距离几乎全由收入决定。聚类前先标准化，让各维同量纲。
- **空簇除零崩溃**：某轮没有任何点分给某簇，求均值时除以零。按作业口径，空簇质心保持原位。
- **拿「准确率」挑 K**：聚类没有标签、没有准确率；K 靠肘点法加下游用途来定。
- **只跑一次初始化就交差**：局部最优可能很差，多次随机重启、取 inertia 最小的那次。
- **比较前先开方**：开方不改变大小关系，纯属白算还引入浮点误差，直接比平方和。
- **跨 K 比较 inertia**：inertia 随 $K$ 增大单调下降，制造「K 越大越好」的假象；inertia 只用来比同一 $K$ 下的不同初始化。

### 动手与自查

到作业台完成[作业 5「K-Means、高斯异常检测与协同过滤」](/workspace/ml/a5-unsupervised)的第 1 题（给定初始质心的 Lloyd 迭代）；再回到[本条目](/courses/ml/learn/kmeans)做 3 道练手题，检查你对两步循环与 inertia 的理解；之后进入[讲义 9：异常检测](/courses/ml/learn/anomaly-detection)。
