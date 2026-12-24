> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

重要提示：必须在发布此页面之前为图像添加替代文本。

> **note — 学习目标**
> - 剖析奇异值分解（SVD）并用其计算主成分
> - 更深入地理解如何解释主成分分析（PCA）
> - 了解 PCA 在一些现实场景中的应用

## 将 PCA 视为损失最小化

我们经常处理包含*许多*列/特征的高维度数据。考虑到所有这些维度，这个数据难以可视化和建模。然而，高维度空间中的并非所有数据都有用——可能存在重复的特征或异常值，使数据看起来比实际更复杂。高维度数据的**内在维度**是最简洁的表示。

本讲座的目标是使用**降维**来找到高维度数据集的内在维度。换句话说，我们希望*找到一组更小的新的特征/列*，它们能很好地近似原始数据，而不会丢失太多信息。这特别有用，因为这组较小的特征让我们能够更好地可视化数据，进行探索性数据分析（EDA），从而了解哪些建模技术适合该数据。我们将此视为*矩阵分解问题*，并回顾之前讲座中的内容。

为了找到高维度数据集的内在维度，我们将使用线性代数中的技术。假设我们有一个高维度数据集，$X$，它有$n$行和$d$列。我们希望将$X \in \mathbb{R}^{n \times d}$分解（拆分）成两个矩阵，$Z \in \mathbb{R}^{n \times k}$和$W \in \mathbb{R}^{k \times d}$：

$$X \approx ZW$$

我们可以将这个问题重构为**损失函数**，最小化$X$和$ZW$之间的差异：

$$L(Z, W) = \frac{1}{n}\sum_{i=1}^{n}||X_i - Z_i W||^2$$

分解此公式中的变量:

* $X_i$：来自原始数据矩阵 $X$ 的行向量，我们可以假设它被中心化为均值0。
* $Z_i$：来自低维矩阵 $Z$ 的行向量。$Z$ 的行也被称为**隐向量**，用于探索性数据分析（EDA）。
* $W$：$W$ 的行是**主成分**。我们将模型约束为 $W$ 是一个行正交矩阵（例如，$WW^T = I$）。

利用微积分和优化技术（对感兴趣的学生，建议选修 EECS 127！），我们发现该损失函数在以下情况下被最小化：

$$Z = XW^T$$

本证明超出了 Data 100 的范围，但对于感兴趣的读者，我们：

* 使用拉格朗日乘数来引入对 $W$ 的正交性约束。
* 对 $W$ 取导数（这需要向量微积分）并令其等于0。

请参阅前一课件中的完整证明。这为我们提供了一个非常酷的结果：

$$\Sigma w^T = \lambda w^T$$

$\Sigma$ 是 $X$ 的 **协方差矩阵**。上面方程暗示着：

1. $w$ 是协方差矩阵 $\Sigma$ 的 *单位特征向量*。换句话说，其范数等于 1：$||w||^2 = ww^T = 1$。
2. 当 $w$ 是具有*最大特征值* $\lambda$ 的特征向量时，误差被最小化。

> **Tip**
> ### [线性代数复习] 协方差矩阵
> **协方差矩阵**定义了数据的分散程度（方差）和方向（协方差）。
>
> 在几何上，我们可以用一个向量来表示协方差矩阵，它指向数据*分散程度*最大的方向，其长度等于该方向上的*分散程度*（方差）。
>
> ![cov_matrix.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/cov_matrix.png)
>
> - 对角线元素：数据沿每个维度的方差。
> - 非对角线元素：不同维度之间的协方差。

这告诉我们 **主成分**（$W$ 的行）是协方差矩阵 $\Sigma$ 的*最大特征值*对应的*特征向量*。因此，主成分代表数据中**最大方差的方向**。我们可以将中心化数据 $X$ 投影到主成分向量 $W^T$ 上，从而构造 *潜在因子*，即 $Z$ 矩阵。

![slide10.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/slide10.png)

但是我们如何计算 $\Sigma$ 的特征向量呢？让我们深入探索 SVD 来回答这个问题。

## 奇异值分解（SVD）

奇异值分解（SVD）是线性代数中的重要概念。由于本课程要求先修或并修线性代数课程（MATH 54、MATH 56 或 EECS 16A），我们假设你已经修过或正在修线性代数课程，因此我们不会完整解释 SVD。特别是，我们不会证明为什么 SVD 是矩形矩阵的有效分解。

我们不会深入探讨 SVD 的理论和细节。相反，我们将只介绍数据科学解释所需的内容。如果你想了解更多信息，请查看 [EECS 16B Note 14](https://inst.eecs.berkeley.edu/~ee16b/sp23/notes/sp23/note14.pdf) 和 [EECS 16B Note 15](https://inst.eecs.berkeley.edu/~ee16b/sp23/notes/sp23/note15.pdf)。

> **Tip**
> ### [线性代数复习] 标准正交性
>
> 标准正交（Orthonormal）由两个词组合而成：正交（orthogonal）和单位化（normal）。
>
> 当我们说一个矩阵的列是标准正交的，我们知道：
>
> 1. 各列之间两两正交（任意两列之间的点积为零）
> 2. 所有列都是单位向量（每个列向量的长度为 1）
>
> ![orthonormal.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/orthonormal.png)
>
> 标准正交矩阵具有以下几个重要性质：
>
> - **正交逆性质**：如果一个 $m \times n$ 矩阵 $Q$ 具有标准正交列，则 $QQ^T= Iₘ$ 且 $Q^TQ=Iₙ$。
> - **坐标旋转**：由标准正交矩阵表示的线性变换通常是一种旋转（较少情况下是反射）。我们可以把矩阵的各列想象为原空间中的单位向量在变换后落到的位置。

> **Tip**
> ### [线性代数复习] 对角矩阵
>
> **对角矩阵**是指主对角线上为非零值、其余位置全为零的方阵。
>
> 右乘对角矩阵会将每一列按常数因子进行放大或缩小。在几何上，这种变换可以被视为对坐标系进行缩放。
>
> ![diag_matrix.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/diag_matrix.png)

奇异值分解（SVD）描述了矩阵 $X$ 分解为三个矩阵：

$$ X = U S V^T $$

让我们逐一分解这些术语。

### $U$

- $U$ 是一个 $n \times d$ 矩阵： $U \in \mathbb{R}^{n \times d}$。
- 它的列是 **正交归一化** 的。
  - $\vec{u_i}^T\vec{u_j} = 0$ 对所有 $i, j$ 都成立。
  - $\vec{u_i}$ 中的所有向量都是单位向量，其中 $|| \vec{u_i} || = 1$ 。
- $U$ 的列被称为 **左奇异向量**，并且是 $XX^T$ 的 **特征向量**。
- $UU^T = I_n$ 和 $U^TU = I_d$。
- 我们可以将 $U$ 视为一个旋转。

![u.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/u.png)

- 这里是证明 $U$ 是 $XX^T$ 的特征向量的证明：

$$
\begin{aligned}
XX^T &= USV^T (USV^T)^T \\
&= USV^T V S^T U^T \\
&= USS^T U^T
\end{aligned}
$$

- 现在右乘以 $U$：

$$
\begin{aligned}
XX^T U &= US S^T U^T U \\
&= US S^T
\end{aligned}
$$

### $S$

- $S$ 是一个 $d \times d$ 矩阵： $S \in \mathbb{R}^{d \times d}$。
- 矩阵的大部分是零。
- 它有 $r$ 个 **非零** **奇异值**，且 $r$ 是 $X$ 的秩。注意秩 $r \leq d$。
- 对角线值（**奇异值** $s_1, s_2, ... s_r$）是非负的，按从大到小顺序排列： $s_1 \ge s_2 \ge ... \ge s_r > 0$。
- 我们可以将 $S$ 视为缩放操作。

![s.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/s.png)

### $V^T$

- $V^T$ 是一个 $d \times d$ 矩阵： $V \in \mathbb{R}^{d \times d}$。
- $V$ 的列是正交归一化的，因此 $V^T$ 的行也是正交归一化的。
- $V$ 的列被称为 **右奇异向量**，并且与 $U$ 类似，是 $X^TX$ 的 **特征向量**。
- $VV^T = V^TV = I_d$
- 我们可以将 $V$ 视为旋转。

![v.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/v.png)

- 正如之前一样，这里有一个证明 $V$ 由 $X^TX$ 的特征向量组成的：

$$
\begin{aligned}
X^TX &= (USV^T)^T USV^T \\
&= V S^T U^T USV^T \\
&= VS^TS V^T
\end{aligned}
$$

- 现在右乘 $V$：

$$
\begin{aligned}
X^TX V &= VS^T S V^T V \\
&= VS^T S
\end{aligned}
$$

> **tip — SVD：几何视角**
> ![svd.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/svd.png)
>
> 我们已经看到 $U$ 和 $V$ 表示旋转，而 $S$ 表示缩放。因此，SVD 说明任何矩阵都可以分解为一次旋转、接着一次缩放、再接一次旋转。
>
> ![svd_geo.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/svd_geo.png)

### `NumPy` 中的 SVD

对于这个演示，我们将使用包含 $n=100$ 行和 $d=4$ 列的矩形数据集。

<details>
<summary>点击查看代码</summary>

```
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np

np.random.seed(23)  # kallisti

plt.rcParams["figure.figsize"] = (4, 4)
plt.rcParams["figure.dpi"] = 150
sns.set()

rectangle = pd.read_csv("data/rectangle_data.csv")
rectangle.head(5)
```

</details>

```python
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np

np.random.seed(23)  # kallisti

plt.rcParams["figure.figsize"] = (4, 4)
plt.rcParams["figure.dpi"] = 150
sns.set()

rectangle = pd.read_csv("data/rectangle_data.csv")
rectangle.head(5)
```

```
   width  height  area  perimeter
0      8       6    48         28
1      2       4     8         12
2      1       3     3          8
3      9       3    27         24
4      9       8    72         34
```

在 `NumPy` 中，SVD 分解函数可以通过 `np.linalg.svd` 调用（[文档](https://numpy.org/doc/stable/reference/generated/numpy.linalg.svd.html)）。SVD 有多种版本；要获取我们将遵循的版本，我们需要将 `full_matrices` 参数设置为 `False`。

```python
U, S, Vt = np.linalg.svd(rectangle, full_matrices=False)
```

首先，让我们查看 `U`。正如我们所见，它具有 $n \times d$ 维度。

```python
U.shape
```

```
(100, 4)
```

下面显示了 `U` 的前 5 行。

```python
pd.DataFrame(U).head(5)
```

```
          0         1         2         3
0 -0.155151  0.064830 -0.029935  0.967868
1 -0.038370 -0.089155  0.062019 -0.151231
2 -0.020357 -0.081138  0.058997  0.003355
3 -0.101519 -0.076203 -0.148160  0.006977
4 -0.218973  0.206423  0.007274 -0.042254
```

在 `NumPy` 中，$S$ 有一些不同之处。由于对角矩阵 $S$ 中唯一有用的值是对角线上的奇异值，所以只返回这些值，并将它们存储在一个数组中。

我们的 `rectangle_data` 的秩为 $3$，所以我们应该有 3 个非零奇异值，**从大到小排序**。

```python
S
```

```
array([3.62932568e+02, 6.29904732e+01, 2.56544651e+01, 1.75309971e-14])
```

看起来我们有4个非零值而不是3个，但注意到最后一个值非常小（$10^{-15}$），实际上是0。因此，我们可以将值四舍五入以得到3个奇异值。

```python
np.round(S)
```

```
array([363.,  63.,  26.,   0.])
```

为了以矩阵格式获取 `S`，我们使用 `np.diag`。

```python
Sm = np.diag(S)
Sm
```

```
array([[3.62932568e+02, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
       [0.00000000e+00, 6.29904732e+01, 0.00000000e+00, 0.00000000e+00],
       [0.00000000e+00, 0.00000000e+00, 2.56544651e+01, 0.00000000e+00],
       [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 1.75309971e-14]])
```

最后，我们可以看到 `Vt` 确实是一个 $d \times d$ 矩阵。

```python
Vt.shape
```

```
(4, 4)
```

```python
pd.DataFrame(Vt)
```

```
          0         1             2         3
0 -0.146436 -0.129942 -8.100201e-01 -0.552756
1 -0.192736 -0.189128  5.863482e-01 -0.763727
2 -0.704957  0.709155  7.951614e-03  0.008396
3 -0.666667 -0.666667 -8.701245e-17  0.333333
```

要检查这个SVD是否是一个有效的分解，我们可以反过来做并查看它是否与我们的原始表匹配（是的，太棒了！）

```python
pd.DataFrame(U @ Sm @ Vt).head(5)
```

```
     0    1     2     3
0  8.0  6.0  48.0  28.0
1  2.0  4.0   8.0  12.0
2  1.0  3.0   3.0   8.0
3  9.0  3.0  27.0  24.0
4  9.0  8.0  72.0  34.0
```

## 使用 SVD 实现 PCA

主成分分析（PCA）和奇异值分解（SVD）很容易混淆，特别是当你需要跟踪这么多缩略词时。这是一个快速总结：

- SVD：一个将矩阵分解为3个部分的分量线性代数算法。
- PCA：一种用于降维的数据科学程序，它将SVD作为步骤之一使用。

首先让我们总结通过SVD获得主成分的步骤：

1. **对数据矩阵进行中心化** $X$，通过减去每个属性列的均值。
    a. Scikit-Learn PCA代码会自动执行此操作
        - `X = X - np.mean(X, axis = 0)`
    b. 您还应考虑**对数据进行标准化**（确保每个维度上的单位方差）
	    - `X = (X - np.mean(X, axis = 0)) / np.std(X, axis = 0)`
        - Scikit-Learn PCA代码**不会执行此操作**，但如果特征的**范围差异很大**，您应该对数据进行标准化。
        - 如果单位相同且**不同维度上的变异性差异**是**有意义的**（例如，所有单位相同），您不应标准化数据
2. 要找到 $k$ **主成分**：
    a. 计算数据矩阵的SVD（$X = U{S}V^{T}$）。
    b. $V$的前 $k$ 列包含 $X$ 的 $k$ **主成分**。$V$ 的 $k$-th 列也称为 $k$-th 主成分，它对应于 $X$ 的 $k$-th 最大奇异值。

### 从 SVD 推导主成分

在将原始数据矩阵 $X$ 中心化，使得每列均值为0后，我们找到其SVD：

$$ X = U S V^T $$

因为 $X$ 已中心化，所以 $X$ 的协方差矩阵 $\Sigma$ 等于 $\frac{1}{n}X^T X$。重新排列此方程，我们得到

$$
\begin{aligned}
\Sigma &= \frac{1}{n}X^T X \\
 &= \frac{1}{n}(U S V^T)^T U S V^T \\
 &= \frac{1}{n}V S^T U^T U S V^T & \text{U is orthonormal, so $U^T U = I$} \\
 &= \frac{1}{n}V S^2 V^T
\end{aligned}
$$

将等式两边同时乘以 $V$，我们得到

$$
\begin{aligned}
\Sigma V &= \frac{1}{n}VS^2 V^T V \\
&= \frac{1}{n}V S^2
\end{aligned}
$$

这表明 $V$ 的列是协方差矩阵 $\Sigma$ 的 **特征向量**，因此，它们就是主成分。此外，$S^2$ 的 **平方奇异值**（除以 $n$）是 $\Sigma$ 的 **特征值**。

<!-- <center><img src="https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/slide15.png" alt='slide15' width='500'></center> -->

我们现在已经证明 $V$ 的 **前 $k$** 列（等价于 $V^{T}$ 的前 $k$ 行）是 $X$ 的 **前 k 个主成分**。我们可以使用它们来构造 $X$ 的 **潜在向量表示** $Z$，通过将 $X$ 投影到主成分上。

<!-- TODO if we have time: add lin alg review for projection  -->

![Z.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/Z.png)

我们还有另一种计算 $Z$ 的方法如下：

$$
\begin{aligned}
Z &= X V \\
 &= USV^T V \\
 &= U S
\end{aligned}
$$

$$Z = XV = US$$

换句话说，我们可以通过以下方式构建 $X$ 的潜在向量表示 $Z$：

1. 将 $X$ 投影到 $V$, $V[:, :k]$ 的前 $k$ 列上，
2. 乘以上 $k$ 列的 U 和下 $k$ 行 的 S

使用 $Z$，我们可以通过将 $Z$ 乘以 $V^T$ 来近似恢复中心化 $X$ 矩阵：

$$ Z V^T = XV V^T = USV^T = X$$

如果我们 **选择一个小于** X 秩的 **k**，那么 **我们将只能近似恢复 X**。请注意，要恢复原始（未中心化）的 $X$ 矩阵，我们还需要加上均值。

> **tip — 术语说明**
> **注意**：本学期 PCA 所用的符号与前几学期略有不同。请仔细留意本笔记中介绍的术语。
>
> 总结目前为止我们涵盖的术语和概念：
>
> 1. **主成分（Principal Component）**：$V$ 的各列。这些向量指定了主坐标系，并代表捕获数据中最大方差的方向。
> 2. $X$ 的**潜向量表示（Latent Vector Representation）**：数据矩阵 $X$ 在主成分上的投影 $Z = XV = US$（如课堂中所记）。Z 的各列被称为潜因子（latent factors）或主成分得分（component scores）。在前几学期中，术语有所不同，这曾被称为 $X$ 的主成分。在其他课程中，也会使用主坐标（principal coordinate）一词。
> 3. **$S$**（在 SVD 中）：包含 $X$ 所有奇异值的对角矩阵。
> 4. **$\Sigma$**：$X$ 的协方差矩阵。假设 $X$ 已中心化，则 $\Sigma = \frac{1}{n}X^T X$。在前几学期中，$X$ 的奇异值分解写作 $X = U{\Sigma}V^T$，但我们现在使用 $X = USV^T$。请注意该语境下的 $\Sigma$ 与本学期所指含义的区别。

### PCA 可视化

![rotate_center_plot.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/rotate_center_plot.png)

正如我们上面所讨论的，进行 PCA 时，我们首先 **对数据矩阵 $X$ 进行中心化**，然后旋转它，使得具有最大变化的方向（即最分散的方向）与 x 轴对齐。

特别是，每个主成分或 $V$ 的列（$V^{T}$ 的行）的元素旋转原始特征向量，将 $X$ 投影到主成分上。$V$ 的第一列表明每个特征如何对第一个潜在因子做出贡献（例如正的、负的等）；它本质上给每个特征分配“权重”。

结合在一起，这种解释还允许我们理解以下内容：

- 主成分彼此都是 **正交** 的，因为 $V$ 的列是标准正交的。
- 主成分是 **轴对齐** 的。也就是说，如果你在二维平面上绘制两个 PC，其中一个将位于 x 轴上，另一个将位于 y 轴上。
- **潜在因子** 是通过 **将 X 投影** 到主成分上获得的。

### 代码演示

让我们现在通过一个使用 SVD 计算 PCA 的例子来 walkthrough。在从 $n \times d$ 矩阵 $X$ 中获取第一个 $k$ 主成分时，我们：

1. 中心化$X$，即从每列中减去均值。请注意，我们指定了`axis=0`，这样均值是按列计算的。

```python
centered_df = rectangle - np.mean(rectangle, axis=0)
centered_df.head(5)
```

```
   width  height   area  perimeter
0   2.97    1.35  24.78       8.64
1  -3.03   -0.65 -15.22      -7.36
2  -4.03   -1.65 -20.22     -11.36
3   3.97   -1.65   3.78       4.64
4   3.97    3.35  48.78      14.64
```

2. 对中心化后的$X$进行奇异值分解：得到$U$、$S$和$V^T$。

```python
U, S, Vt = np.linalg.svd(centered_df, full_matrices=False)
Sm = pd.DataFrame(np.diag(np.round(S, 1)))
```

3. 取$V$的前$k$列。这些就是$X$的前$k$个主成分。

```python
two_PCs = Vt.T[:, :2]
pd.DataFrame(two_PCs).head()
```

```
          0         1
0 -0.098631  0.668460
1 -0.072956 -0.374186
2 -0.931226 -0.258375
3 -0.343173  0.588548
```

## 中心化数据与计算方差

我们将数据矩阵的**总方差**定义为各属性的方差之和。主成分是低维表示，它尽可能捕捉原始数据的总方差。形式上，$i$-th 奇异值告诉我们**组件得分**，或数据方差中由$i$-th 主成分捕捉的部分。假设数据点数量为$n$：

$$\text{i-th component score} = \frac{(\text{i-th singular value}^2)}{n}$$

累加组件得分相当于在**中心化数据**的情况下计算总方差。

如果你想深入了解 PCA，[Steve Brunton's SVD Video Series](https://www.youtube.com/playlist?list=PLMrJAkhIeNNSVjnsviglFoY2nXildDCcv) 是一个很好的资源。

## 解释 PCA

### PCA 图

我们经常使用散点图绘制**前两个主成分**，其中PC1位于$x$轴上，PC2位于$y$轴上。这通常被称为**PCA图**。

如果前两个奇异值较大且所有其他奇异值较小，则*二维就足以描述一个观测与另一个观测之间的大多数差异*。如果不是这样，PCA图就会省略大量信息。

PCA图帮助我们评估数据点之间的相似性以及数据集中的任何聚类。这里有一个例子：

![pca_plot.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/pca_plot.png)

### 碎石图（Scree Plots）

碎石图显示每个主成分捕获的**方差比率**，其中最大方差比率第一位。回想一下，我们可以使用每个奇异值来确定成分得分：

$$\text{i-th component score} = \frac{(\text{i-th singular value}^2)}{n} = \frac{{s_i}^2}{N}$$

因此，总方差是所有成分得分之和：

$$\text{Total Variance} = \sum_{i=1}^{k} \frac{{s_i}^2}{N}$$

然后方差比率，或总方差中单个主成分所表示的分数比例为以下内容：

$$\text{Variance Ratio of Principal Component j} = \frac{\frac{{s_j}^2}{N}}{\sum_{i=1}^{k} \frac{{s_i}^2}{N}} = \frac{{s_j}^2}{\sum_{i=1}^{k} {s_i}^2}$$

换句话说，方差比率是主成分的奇异值的平方除以所有奇异值的平方之和。碎石图可以帮助我们直观地确定描述数据所需维度数量。图中在大幅度下降后落入该区域的奇异值对应于**不需要**的主成分，因为它们仅解释数据总方差的相对低比例。这个添加更多主成分会导致收益递减的点称为“拐点”，即该线平坦前的点。使用这个“拐点法”，我们可以看到拐点位于第二个主成分，因此**两个维度就足以**描述区分一个观察值与另一个观察值的大多数内容。如果情况并非如此，则PCA散点图会遗漏大量信息。

![scree_plot.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/scree_plot.png)

在解释这个图时，第一个主成分解释了数据总方差的80%。

### 双标图（Biplots）

双标图将**方向**叠加到PC1与PC2的图上，其中向量 $j$ 对应于特征 $j$ 的方向（例如， $v_{1j}, v_{2j}$）。双标图向量有几种缩放方式——在本课程中，我们绘制方向本身。对于其他缩放方式（可导致更可解释的方向/载荷），请参见 [SAS 双标图](https://blogs.sas.com/content/iml/2019/11/06/what-are-biplots.html)。

通过双标图，我们可以解释特征如何与显示的每个主成分相关：正相关、负相关或几乎不相关。

![slide17_2.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/slide17_2.png)

箭头的方向是（$v_1$，$v_2$），其中 $v_1$ 和 $v_2$ 分别是该特定特征列对 PC1 和 PC2 的贡献方式。 $v_1$ 和 $v_2$ 分别是 $V$ 第一列和第二列的元素（即 $V^T$ 的前两行）。

假设我们考虑特征 3，这里紫色箭头标记为“520”（指向右下方）。

- $v_1$ 和 $v_2$ 是 $V$ 相应列中的第三个元素。它们是将特征 3 的列向量在到 PC1 和 PC2 的线性变换中的缩放。
- 在这里，我们可以推断 $v_1$（在 $x$/PC1 方向）是正的，这意味着特征 3 的线性增加将对应于 PC1 的线性增加，即特征 3 和 PC1 正相关。
- $v_2$（在 $y$/PC2 方向）是负的，这意味着特征 3 的线性增加将对应于 PC2 的线性减少，即特征 3 和 PC2 负相关。

## 示例：美国众议院投票

让我们检查第 116 届国会第 1 会期在 2019 年 9 月的众议院投票记录。

具体来说，我们将查看点名投票的记录。从美国参议院（[link](https://www.senate.gov/reference/Index/Votes.htm)）：点名投票发生在代表或参议员投票“赞成”或“反对”时，以便记录每个投票一方的成员姓名。一张声音票是一张投票，其中支持或反对一项措施的人分别说“是”或“否”，而不会记录每个投票一方的成员姓名或票数。

<details>
<summary>点击查看代码</summary>

```python
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
import yaml
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

votes = pd.read_csv("data/votes.csv")
votes = votes.astype({"roll call": str})
votes.head()
```

</details>

```python
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
import yaml
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

votes = pd.read_csv("data/votes.csv")
votes = votes.astype({"roll call": str})
votes.head()
```

```
  chamber  session roll call   member        vote
0   House        1       555  A000374  Not Voting
1   House        1       555  A000370         Yes
2   House        1       555  A000055          No
3   House        1       555  A000371         Yes
4   House        1       555  A000372          No
```

假设我们将此表格透视，以按每个立法者及其在本月每张（点名表决）投票的投票模式分组。我们如果立法者投票赞成（“yea”），则标记为1，否则标记为0（“No”、“nay”、未投票、演讲等）。

<details>
<summary>点击查看代码</summary>

```python
def was_yes(s):
    return 1 if s.iloc[0] == "Yes" else 0

vote_pivot = votes.pivot_table(
    index="member", columns="roll call", values="vote", aggfunc=was_yes, fill_value=0
)
print(vote_pivot.shape)
vote_pivot.head()
```

</details>

```python
def was_yes(s):
    return 1 if s.iloc[0] == "Yes" else 0

vote_pivot = votes.pivot_table(
    index="member", columns="roll call", values="vote", aggfunc=was_yes, fill_value=0
)
print(vote_pivot.shape)
vote_pivot.head()
```

```
(441, 41)

roll call  515  516  517  518  519  520  521  522  523  524  ...  546  547  \
member                                                       ...             
A000055      1    0    0    0    1    1    0    1    1    1  ...    0    0   
A000367      0    0    0    0    0    0    0    0    0    0  ...    0    1   
A000369      1    1    0    0    1    1    0    1    1    1  ...    0    0   
A000370      1    1    1    1    1    0    1    0    0    0  ...    1    1   
A000371      1    1    1    1    1    0    1    0    0    0  ...    1    1   

roll call  548  549  550  551  552  553  554  555  
member                                             
A000055      1    0    0    1    0    0    1    0  
A000367      1    1    1    0    1    1    0    1  
A000369      1    0    0    1    0    0    1    0  
A000370      1    1    1    0    1    1    1    1  
A000371      1    1    1    0    1    1    1    1  

[5 rows x 41 columns]
```

**议员的点名投票是否与其政党存在关系？**

### 使用 SVD 进行 PCA

虽然我们可以考虑加载有关议员的信息，例如其政党，并查看这与他们的投票模式如何相关，但事实证明我们可以用主成分分析（PCA）通过议员投票方式将他们聚类。我们来使用奇异值分解（SVD）方法计算主成分。

```python
vote_pivot_centered = vote_pivot - np.mean(vote_pivot, axis=0)
u, s, vt = np.linalg.svd(vote_pivot_centered, full_matrices=False) # SVD
```

我们可以使用 `s` 中的奇异值来构建一个 scree plot：

```python
fig = px.line(y=s**2 / sum(s**2), title='Variance Explained', width=700, height=600, markers=True)
fig.update_xaxes(title_text='Principal Component i')
fig.update_yaxes(title_text='Proportion of Variance Explained')
```

看起来这个图表在第三个主成分之后就平稳下来了，所以我们的“拐点”在 PC3 处，并且前三个主成分就捕获了大部分方差。我们可以使用这些 PC 来可视化 $X$ 的潜在向量表示！

```python
# Calculate the latent vector representation (US or XV)
# using the first 3 principal components
vote_2d = pd.DataFrame(index=vote_pivot_centered.index)
vote_2d[["z1", "z2", "z3"]] = (u * s)[:, :3]

# Plot the latent vector representation
fig = px.scatter_3d(vote_2d, x='z1', y='z2', z='z3', title='Vote Data', width=800, height=600)
fig.update_traces(marker=dict(size=5))
```

根据上面的图表，看起来有两簇数据点。你认为这对应什么？

通过整合成员信息（[source](https://github.com/unitedstates/congress-legislators)），我们可以将我们的图表增加成员的党派和性别等传记数据。

<details>
<summary>点击查看代码</summary>

```python
legislators_data = yaml.safe_load(open("data/legislators-2019.yaml"))

def to_date(s):
    return datetime.strptime(s, "%Y-%m-%d")

legs = pd.DataFrame(
    columns=[
        "leg_id",
        "first",
        "last",
        "gender",
        "state",
        "chamber",
        "party",
        "birthday",
    ],
    data=[
        [
            x["id"]["bioguide"],
            x["name"]["first"],
            x["name"]["last"],
            x["bio"]["gender"],
            x["terms"][-1]["state"],
            x["terms"][-1]["type"],
            x["terms"][-1]["party"],
            to_date(x["bio"]["birthday"]),
        ]
        for x in legislators_data
    ],
)
legs["age"] = 2024 - legs["birthday"].dt.year
legs.set_index("leg_id")
legs.sort_index()

vote_2d = vote_2d.join(legs.set_index("leg_id")).dropna()

np.random.seed(42)
vote_2d["z1_jittered"] = vote_2d["z1"] + np.random.normal(0, 0.1, len(vote_2d))
vote_2d["z2_jittered"] = vote_2d["z2"] + np.random.normal(0, 0.1, len(vote_2d))
vote_2d["z3_jittered"] = vote_2d["z3"] + np.random.normal(0, 0.1, len(vote_2d))

px.scatter_3d(vote_2d, x='z1_jittered', y='z2_jittered', z='z3_jittered', color='party', symbol="gender", size='age',
           title='Vote Data', width=800, height=600, size_max=10,
           opacity = 0.7,
           color_discrete_map={'Democrat':'blue', 'Republican':'red', "Independent": "green"},
           hover_data=['first', 'last', 'state', 'party', 'gender', 'age'])
```

</details>

```python
legislators_data = yaml.safe_load(open("data/legislators-2019.yaml"))

def to_date(s):
    return datetime.strptime(s, "%Y-%m-%d")

legs = pd.DataFrame(
    columns=[
        "leg_id",
        "first",
        "last",
        "gender",
        "state",
        "chamber",
        "party",
        "birthday",
    ],
    data=[
        [
            x["id"]["bioguide"],
            x["name"]["first"],
            x["name"]["last"],
            x["bio"]["gender"],
            x["terms"][-1]["state"],
            x["terms"][-1]["type"],
            x["terms"][-1]["party"],
            to_date(x["bio"]["birthday"]),
        ]
        for x in legislators_data
    ],
)
legs["age"] = 2024 - legs["birthday"].dt.year
legs.set_index("leg_id")
legs.sort_index()

vote_2d = vote_2d.join(legs.set_index("leg_id")).dropna()

np.random.seed(42)
vote_2d["z1_jittered"] = vote_2d["z1"] + np.random.normal(0, 0.1, len(vote_2d))
vote_2d["z2_jittered"] = vote_2d["z2"] + np.random.normal(0, 0.1, len(vote_2d))
vote_2d["z3_jittered"] = vote_2d["z3"] + np.random.normal(0, 0.1, len(vote_2d))

px.scatter_3d(vote_2d, x='z1_jittered', y='z2_jittered', z='z3_jittered', color='party', symbol="gender", size='age',
           title='Vote Data', width=800, height=600, size_max=10,
           opacity = 0.7,
           color_discrete_map={'Democrat':'blue', 'Republican':'red', "Independent": "green"},
           hover_data=['first', 'last', 'state', 'party', 'gender', 'age'])
```

使用SVD和PCA，我们可以清楚地看到红色点（共和党）和蓝色点（民主党）之间存在分离。

<!-- ### Analysis: Regular Voters

并非人人都会一直投票。让我们来检查投票频率。
首先，让我们重新计算仅考虑赞成/反对投票的透视表，并忽略“未投票”或其他条目的记录。

vote_2d["num votes"] = votes[votes["vote"].isin(["Yes", "No"])].groupby("member").size()
vote_2d.dropna(inplace=True)
vote_2d.head()

``` -->

### Exploring the Principal Components
We can also look at $V^T$ directly to try to gain insight into why each component is as it is.

````{dropdown} Click to see the code
:open: false
```python
fig_eig = px.bar(x=vote_pivot_centered.columns, y=vt[0, :])
# extract the trace from the figure
fig_eig.show()
```

````

```python
fig_eig = px.bar(x=vote_pivot_centered.columns, y=vt[0, :])
# extract the trace from the figure
fig_eig.show()
```

We have the party affiliation labels so we can see if this eigenvector aligns with one of the parties.

````{dropdown} Click to see the code
:open: false
```python
party_line_votes = (
    vote_pivot_centered.join(legs.set_index("leg_id")["party"])
    .groupby("party")
    .mean()
    .T.reset_index()
    .rename(columns={"index": "call"})
    .melt("call")
)
fig = px.bar(
    party_line_votes,
    x="call", y="value", facet_row = "party", color="party",
    color_discrete_map={'Democrat':'blue', 'Republican':'red', "Independent": "green"})
fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
```

````

```python
party_line_votes = (
    vote_pivot_centered.join(legs.set_index("leg_id")["party"])
    .groupby("party")
    .mean()
    .T.reset_index()
    .rename(columns={"index": "call"})
    .melt("call")
)
fig = px.bar(
    party_line_votes,
    x="call", y="value", facet_row = "party", color="party",
    color_discrete_map={'Democrat':'blue', 'Republican':'red', "Independent": "green"})
fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
```

### 双标图

<details>
<summary>点击查看代码</summary>

```python
loadings = pd.DataFrame(
    {"pc1": np.sqrt(s[0]) * vt[0, :], "pc2": np.sqrt(s[1]) * vt[1, :]},
    index=vote_pivot_centered.columns,
)

vote_2d["num votes"] = votes[votes["vote"].isin(["Yes", "No"])].groupby("member").size()
vote_2d.dropna(inplace=True)

fig = px.scatter(
    vote_2d, 
    x='z1_jittered', 
    y='z2_jittered', 
    color='party', 
    symbol="gender", 
    size='num votes',
    title='Biplot', 
    width=800, 
    height=600, 
    size_max=10,
    opacity = 0.7,
    color_discrete_map={'Democrat':'blue', 'Republican':'red', "Independent": "green"},
    hover_data=['first', 'last', 'state', 'party', 'gender', 'age'])

for (call, pc1, pc2) in loadings.head(20).itertuples():
    fig.add_scatter(x=[0,pc1], y=[0,pc2], name=call, 
                    mode='lines+markers', textposition='top right',
                    marker= dict(size=10,symbol= "arrow-bar-up", angleref="previous"))
fig
```

</details>

```python
loadings = pd.DataFrame(
    {"pc1": np.sqrt(s[0]) * vt[0, :], "pc2": np.sqrt(s[1]) * vt[1, :]},
    index=vote_pivot_centered.columns,
)

vote_2d["num votes"] = votes[votes["vote"].isin(["Yes", "No"])].groupby("member").size()
vote_2d.dropna(inplace=True)

fig = px.scatter(
    vote_2d, 
    x='z1_jittered', 
    y='z2_jittered', 
    color='party', 
    symbol="gender", 
    size='num votes',
    title='Biplot', 
    width=800, 
    height=600, 
    size_max=10,
    opacity = 0.7,
    color_discrete_map={'Democrat':'blue', 'Republican':'red', "Independent": "green"},
    hover_data=['first', 'last', 'state', 'party', 'gender', 'age'])

for (call, pc1, pc2) in loadings.head(20).itertuples():
    fig.add_scatter(x=[0,pc1], y=[0,pc2], name=call, 
                    mode='lines+markers', textposition='top right',
                    marker= dict(size=10,symbol= "arrow-bar-up", angleref="previous"))
fig
```

116 届国会第 1 届会议的每次点名记录：https://clerk.house.gov/evs/2019/ROLL_500.asp

- 555: 提出众议院特权问题（[H.Res.590](https://www.congress.gov/bill/116th-congress/house-resolution/590)）
- 553: [https://www.congress.gov/bill/116th-congress/senate-joint-resolution/54/actions]
- 527: 赞成修正案 [H.R.1146 - 北极文化与沿海平原保护法](https://www.congress.gov/bill/116th-congress/house-bill/1146)

正如演示所示，PCA的主要目标是通过线性变换将观测值从高维数据降到低维。
<!-- 
PCA相关的目标可以追溯到这样一个想法：数据的低维表示应捕获原始数据的变异性。例如，如果前两个奇异值较大而其他奇异值相对较小，那么二维可能足以描述区分一个观测值与另一个观测值的大部分差异。然而，如果情况并非如此，那么PCA散点图很可能省略了大量信息。-->

我们可以使用以下公式来量化每个主成分对总方差的贡献量：

$$ \text{component score} = \frac{s_i^{2}}{N}$$

$$ \text{total variance} = \text{sum of all the component scores} = \sum_{i=1} \frac{s_i^{2}}{N} $$

$$ \text{variance ratio of principal component j} = \frac{\text{component score j}}{\text{total variance}} = \frac{s_j^{2} / N}{\sum_{i=1}^k s_i^{2} / N}$$

在 Python 中，假设您有一个由 `np.linalg.svd` 返回的 1D `NumPy` 数组奇异值 `s`，您可以使用 `s**2 / sum(s**2)` 计算方差比列表。

## 示例：图像分类

在机器学习中，PCA 通常用作训练监督模型之前的预处理步骤。

让我们探索 PCA 如何用于基于 Fashion-MNIST 数据集构建图像分类模型，该数据集包含服装图片；这些图片为灰度图像，尺寸为 28×28 像素。Fashion-MNIST 的版权由 [Zalando SE](https://github.com/zalandoresearch/fashion-mnist) 持有。Fashion-MNIST 根据 [MIT 许可](https://github.com/zalandoresearch/fashion-mnist/blob/master/LICENSE) 获得许可。

![mnist.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/mnist.png)

首先，我们加载数据。

<details>
<summary>点击查看代码</summary>

```python
import requests
from pathlib import Path
import time
import gzip
import os
import numpy as np
import plotly.express as px

def fetch_and_cache(data_url, file, data_dir="data", force=False):
    """
    Download and cache a url and return the file object.

    data_url: the web address to download
    file: the file in which to save the results.
    data_dir: (default="data") the location to save the data
    force: if true the file is always re-downloaded

    return: The pathlib.Path object representing the file.
    """

    data_dir = Path(data_dir)
    data_dir.mkdir(exist_ok=True)
    file_path = data_dir / Path(file)
    # If the file already exists and we want to force a download then
    # delete the file first so that the creation date is correct.
    if force and file_path.exists():
        file_path.unlink()
    if force or not file_path.exists():
        print("Downloading...", end=" ")
        resp = requests.get(data_url)
        with file_path.open("wb") as f:
            f.write(resp.content)
        print("Done!")
        last_modified_time = time.ctime(file_path.stat().st_mtime)
    else:
        last_modified_time = time.ctime(file_path.stat().st_mtime)
        print("Using cached version that was downloaded (UTC):", last_modified_time)
    return file_path

def head(filename, lines=5):
    """
    Returns the first few lines of a file.

    filename: the name of the file to open
    lines: the number of lines to include

    return: A list of the first few lines from the file.
    """
    from itertools import islice

    with open(filename, "r") as f:
        return list(islice(f, lines))

def load_data():
    """
    Loads the Fashion-MNIST dataset.

    This is a dataset of 60,000 28x28 grayscale images of 10 fashion categories,
    along with a test set of 10,000 images. This dataset can be used as
    a drop-in replacement for MNIST.

    The classes are:

    | Label | Description |
    |:-----:|-------------|
    |   0   | T-shirt/top |
    |   1   | Trouser     |
    |   2   | Pullover    |
    |   3   | Dress       |
    |   4   | Coat        |
    |   5   | Sandal      |
    |   6   | Shirt       |
    |   7   | Sneaker     |
    |   8   | Bag         |
    |   9   | Ankle boot  |

    Returns:
      Tuple of NumPy arrays: `(x_train, y_train), (x_test, y_test)`.

    **x_train**: uint8 NumPy array of grayscale image data with shapes
      `(60000, 28, 28)`, containing the training data.

    **y_train**: uint8 NumPy array of labels (integers in range 0-9)
      with shape `(60000,)` for the training data.

    **x_test**: uint8 NumPy array of grayscale image data with shapes
      (10000, 28, 28), containing the test data.

    **y_test**: uint8 NumPy array of labels (integers in range 0-9)
      with shape `(10000,)` for the test data.

    Example:

    (x_train, y_train), (x_test, y_test) = fashion_mnist.load_data()
    assert x_train.shape == (60000, 28, 28)
    assert x_test.shape == (10000, 28, 28)
    assert y_train.shape == (60000,)
    assert y_test.shape == (10000,)

    License:
      The copyright for Fashion-MNIST is held by Zalando SE.
      Fashion-MNIST is licensed under the [MIT license](
      https://github.com/zalandoresearch/fashion-mnist/blob/master/LICENSE).

    """
    dirname = os.path.join("datasets", "fashion-mnist")
    base = "https://storage.googleapis.com/tensorflow/tf-keras-datasets/"
    files = [
        "train-labels-idx1-ubyte.gz",
        "train-images-idx3-ubyte.gz",
        "t10k-labels-idx1-ubyte.gz",
        "t10k-images-idx3-ubyte.gz",
    ]

    paths = []
    for fname in files:
        paths.append(fetch_and_cache(base + fname, fname))
        # paths.append(get_file(fname, origin=base + fname, cache_subdir=dirname))

    with gzip.open(paths[0], "rb") as lbpath:
        y_train = np.frombuffer(lbpath.read(), np.uint8, offset=8)

    with gzip.open(paths[1], "rb") as imgpath:
        x_train = np.frombuffer(imgpath.read(), np.uint8, offset=16).reshape(
            len(y_train), 28, 28
        )

    with gzip.open(paths[2], "rb") as lbpath:
        y_test = np.frombuffer(lbpath.read(), np.uint8, offset=8)

    with gzip.open(paths[3], "rb") as imgpath:
        x_test = np.frombuffer(imgpath.read(), np.uint8, offset=16).reshape(
            len(y_test), 28, 28
        )

    return (x_train, y_train), (x_test, y_test)
```

</details>

```python
import requests
from pathlib import Path
import time
import gzip
import os
import numpy as np
import plotly.express as px

def fetch_and_cache(data_url, file, data_dir="data", force=False):
    """
    Download and cache a url and return the file object.

    data_url: the web address to download
    file: the file in which to save the results.
    data_dir: (default="data") the location to save the data
    force: if true the file is always re-downloaded

    return: The pathlib.Path object representing the file.
    """

    data_dir = Path(data_dir)
    data_dir.mkdir(exist_ok=True)
    file_path = data_dir / Path(file)
    # If the file already exists and we want to force a download then
    # delete the file first so that the creation date is correct.
    if force and file_path.exists():
        file_path.unlink()
    if force or not file_path.exists():
        print("Downloading...", end=" ")
        resp = requests.get(data_url)
        with file_path.open("wb") as f:
            f.write(resp.content)
        print("Done!")
        last_modified_time = time.ctime(file_path.stat().st_mtime)
    else:
        last_modified_time = time.ctime(file_path.stat().st_mtime)
        print("Using cached version that was downloaded (UTC):", last_modified_time)
    return file_path

def head(filename, lines=5):
    """
    Returns the first few lines of a file.

    filename: the name of the file to open
    lines: the number of lines to include

    return: A list of the first few lines from the file.
    """
    from itertools import islice

    with open(filename, "r") as f:
        return list(islice(f, lines))

def load_data():
    """
    Loads the Fashion-MNIST dataset.

    This is a dataset of 60,000 28x28 grayscale images of 10 fashion categories,
    along with a test set of 10,000 images. This dataset can be used as
    a drop-in replacement for MNIST.

    The classes are:

    | Label | Description |
    |:-----:|-------------|
    |   0   | T-shirt/top |
    |   1   | Trouser     |
    |   2   | Pullover    |
    |   3   | Dress       |
    |   4   | Coat        |
    |   5   | Sandal      |
    |   6   | Shirt       |
    |   7   | Sneaker     |
    |   8   | Bag         |
    |   9   | Ankle boot  |

    Returns:
      Tuple of NumPy arrays: `(x_train, y_train), (x_test, y_test)`.

    **x_train**: uint8 NumPy array of grayscale image data with shapes
      `(60000, 28, 28)`, containing the training data.

    **y_train**: uint8 NumPy array of labels (integers in range 0-9)
      with shape `(60000,)` for the training data.

    **x_test**: uint8 NumPy array of grayscale image data with shapes
      (10000, 28, 28), containing the test data.

    **y_test**: uint8 NumPy array of labels (integers in range 0-9)
      with shape `(10000,)` for the test data.

    Example:

    (x_train, y_train), (x_test, y_test) = fashion_mnist.load_data()
    assert x_train.shape == (60000, 28, 28)
    assert x_test.shape == (10000, 28, 28)
    assert y_train.shape == (60000,)
    assert y_test.shape == (10000,)

    License:
      The copyright for Fashion-MNIST is held by Zalando SE.
      Fashion-MNIST is licensed under the [MIT license](
      https://github.com/zalandoresearch/fashion-mnist/blob/master/LICENSE).

    """
    dirname = os.path.join("datasets", "fashion-mnist")
    base = "https://storage.googleapis.com/tensorflow/tf-keras-datasets/"
    files = [
        "train-labels-idx1-ubyte.gz",
        "train-images-idx3-ubyte.gz",
        "t10k-labels-idx1-ubyte.gz",
        "t10k-images-idx3-ubyte.gz",
    ]

    paths = []
    for fname in files:
        paths.append(fetch_and_cache(base + fname, fname))
        # paths.append(get_file(fname, origin=base + fname, cache_subdir=dirname))

    with gzip.open(paths[0], "rb") as lbpath:
        y_train = np.frombuffer(lbpath.read(), np.uint8, offset=8)

    with gzip.open(paths[1], "rb") as imgpath:
        x_train = np.frombuffer(imgpath.read(), np.uint8, offset=16).reshape(
            len(y_train), 28, 28
        )

    with gzip.open(paths[2], "rb") as lbpath:
        y_test = np.frombuffer(lbpath.read(), np.uint8, offset=8)

    with gzip.open(paths[3], "rb") as imgpath:
        x_test = np.frombuffer(imgpath.read(), np.uint8, offset=16).reshape(
            len(y_test), 28, 28
        )

    return (x_train, y_train), (x_test, y_test)
```

<details>
<summary>点击查看代码</summary>

```python
class_names = [
    "T-shirt/top",
    "Trouser",
    "Pullover",
    "Dress",
    "Coat",
    "Sandal",
    "Shirt",
    "Sneaker",
    "Bag",
    "Ankle boot",
]
class_dict = {i: class_name for i, class_name in enumerate(class_names)}

(train_images, train_labels), (test_images, test_labels) = load_data()
print("Training images", train_images.shape)
print("Test images", test_images.shape)

rng = np.random.default_rng(42)
n = 5000
sample_idx = rng.choice(np.arange(len(train_images)), size=n, replace=False)

# Invert and normalize the images so they look better
img_mat = -1 * train_images[sample_idx].astype(np.int16)
img_mat = (img_mat - img_mat.min()) / (img_mat.max() - img_mat.min())

images = pd.DataFrame(
    {
        "images": img_mat.tolist(),
        "labels": train_labels[sample_idx],
        "class": [class_dict[x] for x in train_labels[sample_idx]],
    }
)```
````

```python
class_names = [
    "T-shirt/top",
    "Trouser",
    "Pullover",
    "Dress",
    "Coat",
    "Sandal",
    "Shirt",
    "Sneaker",
    "Bag",
    "Ankle boot",
]
class_dict = {i: class_name for i, class_name in enumerate(class_names)}

(train_images, train_labels), (test_images, test_labels) = load_data()
print("Training images", train_images.shape)
print("Test images", test_images.shape)

rng = np.random.default_rng(42)
n = 5000
sample_idx = rng.choice(np.arange(len(train_images)), size=n, replace=False)

# Invert and normalize the images so they look better
img_mat = -1 * train_images[sample_idx].astype(np.int16)
img_mat = (img_mat - img_mat.min()) / (img_mat.max() - img_mat.min())

images = pd.DataFrame(
    {
        "images": img_mat.tolist(),
        "labels": train_labels[sample_idx],
        "class": [class_dict[x] for x in train_labels[sample_idx]],
    }
)
```

```
Using cached version that was downloaded (UTC): Wed Jan  7 21:18:58 2026
Using cached version that was downloaded (UTC): Wed Jan  7 21:18:58 2026
Using cached version that was downloaded (UTC): Wed Jan  7 21:18:58 2026
Using cached version that was downloaded (UTC): Wed Jan  7 21:18:58 2026
Training images (60000, 28, 28)
Test images (10000, 28, 28)
```

让我们看看这个数据集中包含的部分图像是什么样的。

<details>
<summary>点击查看代码</summary>

```python
def show_images(images, ncols=5, max_images=30):
    # conver the subset of images into a n,28,28 matrix for facet visualization
    img_mat = np.array(images.head(max_images)["images"].to_list())
    fig = px.imshow(
        img_mat,
        color_continuous_scale="gray",
        facet_col=0,
        facet_col_wrap=ncols,
        height=220 * int(np.ceil(len(images) / ncols)),
    )
    fig.update_layout(coloraxis_showscale=False)
    # Extract the facet number and convert it back to the class label.
    fig.for_each_annotation(
        lambda a: a.update(text=images.iloc[int(a.text.split("=")[-1])]["class"])
    )
    return fig

fig = show_images(images.groupby("class", as_index=False).sample(2), ncols=6)
fig.show()
```

</details>

```python
def show_images(images, ncols=5, max_images=30):
    # conver the subset of images into a n,28,28 matrix for facet visualization
    img_mat = np.array(images.head(max_images)["images"].to_list())
    fig = px.imshow(
        img_mat,
        color_continuous_scale="gray",
        facet_col=0,
        facet_col_wrap=ncols,
        height=220 * int(np.ceil(len(images) / ncols)),
    )
    fig.update_layout(coloraxis_showscale=False)
    # Extract the facet number and convert it back to the class label.
    fig.for_each_annotation(
        lambda a: a.update(text=images.iloc[int(a.text.split("=")[-1])]["class"])
    )
    return fig

fig = show_images(images.groupby("class", as_index=False).sample(2), ncols=6)
fig.show()
```

让我们进一步分解一下，并按类别或服装种类来看待：

```python
print(class_dict)
show_images(images.groupby('class',as_index=False).sample(2), ncols=6)
```

```
{0: 'T-shirt/top', 1: 'Trouser', 2: 'Pullover', 3: 'Dress', 4: 'Coat', 5: 'Sandal', 6: 'Shirt', 7: 'Sneaker', 8: 'Bag', 9: 'Ankle boot'}
```

### 原始数据

如我们所见，每个 28x28 像素的图像都由其所属的服装类别进行标记。人类可以非常轻松地查看这些图像并识别显示的服装类型，即使图像有点模糊。然而，这项任务对机器学习模型来说不够直观。为了说明这一点，让我们从小样本中提取训练数据，看看上面图像在原始格式中的表示方式：

```python
images.head()
```

```
                                              images  labels        class
0  [[1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0,...       3        Dress
1  [[1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0,...       4         Coat
2  [[1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0,...       0  T-shirt/top
3  [[1.0, 1.0, 1.0, 1.0, 1.0, 0.996078431372549, ...       2     Pullover
4  [[1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0,...       1      Trouser
```

每一行代表一张图像。每张图像都属于某个服装 `\"class\"`（类别），并用枚举的 `\"label\"`（标签）标注。原始数据里保存的不是常规显示的图片，而是一个 28×28 的*二维像素值数组*；每个像素值是 0 到 1 之间的浮点数。如果只看图像本身，我们得到的是一个三维矩阵——可以把它理解为一个装着许多二维图像的矩阵。

```python
X = np.array(images["images"].to_list())
X.shape
```

```
(5000, 28, 28)
```

然而，我们不习惯使用 3D 矩阵作为训练数据 `X`。典型的训练数据期望为每个数据点提供特征向量，而不是每个数据点的矩阵。我们可以通过“展开”28x28 像素来重新调整我们的 3D 矩阵，使其适应典型的训练数据，得到一个包含 28*28 = 784 维的单行向量。

```python
X = X.reshape(X.shape[0], -1)
X.shape
```

```
(5000, 784)
```

我们现在有 5000 个数据点，每个数据点有 784 个特征。这有很多特征！不仅用这个数据训练模型会花费非常长的时间，也非常可能我们的矩阵是线性无关的。在有很多特征的情况下，PCA 是一个非常好的策略，可以去除冗余信息。

### 使用 `sklearn` 进行 PCA

要执行 PCA，让我们从中心化数据开始。

```python
X = X - X.mean(axis=0)
```

我们可以使用 `sklearn` 的 `PCA` 包来运行 PCA。

```python
from sklearn.decomposition import PCA

n_comps = 50
pca = PCA(n_components=n_comps)
pca.fit(X)
```

```
PCA(n_components=50)
```

#### 检视 PCA 结果

现在 `sklearn` 帮助我们找到了主成分，让我们可视化一个碎石图。

```python
# Make a line plot and show markers
fig = px.line(y=pca.explained_variance_ratio_ * 100, markers=True)
fig.show()
```

我们可以看到这条线在2或3左右开始变平，这表明大部分数据仅由前两个或三个维度解释。为了说明这一点，让我们绘制前三个主成分以及数据点对应的类别。你能识别出任何模式吗？

```python
images[['z1', 'z2', 'z3']] = pca.transform(X)[:, :3]
fig = px.scatter_3d(images, x='z1', y='z2', z='z3', color='class', hover_data=['labels'], 
              width=1000, height=800)
# set marker size to 5
fig.update_traces(marker=dict(size=5))
```

## 为什么要执行 PCA

正如我们在演示中看到的，我们经常在数据科学生命周期的探索性数据分析（EDA）阶段执行PCA（如果我们已经知道要建模什么，我们可能不需要PCA！）。它帮助我们进行：

- 在高维度中直观地识别相似观测值的聚类。
- 如果我们怀疑数据集本质上是低秩的，去除不相关的维度。例如，如果列是共线的：有很多属性，但只有少数几个主要通过线性关联来决定其余的。
- 为表示复杂事物的变化找到一个小的基础，例如图像、基因。
- 减少维度数量以使某些计算更便宜。

### 为什么先做 PCA，再建模？

1. 降低维度，从而加快训练速度并减少特征数量等。
2. 避免新创建的特征中的多重共线性（即主成分）

![slide21.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/slide21.png)

## [拓展] PCA 在生物学中的应用

PCA 在生物医学领域常见，因为那里有很多命名变量！它可以用于：

1. 对数据进行聚类（[Paper 1](https://bmcbioinformatics.biomedcentral.com/articles/10.1186/s12859-019-2680-1)，[Paper 2](https://www.science.org/doi/10.1126/scirobotics.abk2378)）。
2. 识别相关变量（[interpret](https://docs.google.com/presentation/d/1-aDu0ILCkPx3iCcJGB3YXci-L4g90Q6AarXU6wffLB8/edit#slide=id.g62cb86badb_0_1128) 行作为 $V^{T}$ 的线性系数）（[Paper 3](https://www.nature.com/articles/s41598-017-05714-1)）。使用 [biplots](<https://www.google.com/url?q=https://www.geo.fu-berlin.de/en/v/soga/Geodata-analysis/Principal-Component-Analysis/principal-components-basics/Interpretation-and-visualization/index.html%23:~:text%3DThe%2520biplot%2520is%2520a%2520very,in%2520a%2520single%2520biplot%2520display.%26text%3DThe%2520plot%2520shows%2520the%2520observations,principal%2520components%2520(synthetic%2520variables).&sa=D&source=editors&ust=1682131633152964&usg=AOvVaw2H9SOeMP5kUS890Fkhfthx>)。

## [拓展] PCA 与回归的对比

### 回归：最小化水平/垂直误差

假设我们知道某个国家的儿童死亡率。线性回归试图根据死亡率预测生育率；例如，如果死亡率是6，我们可能会猜测生育率接近4。回归线通过最小化均方根误差告诉我们给定所有可能死亡率值时生育率的最佳预测。参见垂直的红色线（仅显示部分）。

![lin_reg.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/lin_reg.png)

我们还可以进行反向回归。也就是说，给定生育率，我们尝试预测死亡率。在这种情况下，我们得到了一个不同的回归线，它最小化了水平线的均方根长度的误差。

![lin_reg_reverse.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/lin_reg_reverse.png)

### SVD：最小化垂直（正交）误差

秩-1近似值接近但不等于死亡率回归线。它不是最小化水平误差或垂直误差，而是最小化我们正在投影到的子空间垂直于该子空间的误差。也就是说，SVD找到了那条线，如果我们将数据投影到该线上，投影与原始数据的误差被最小化。秩-1近似值与生育率的相似性只是巧合。查看我们的身体测量数据集中的肥胖度和二头肌大小，我们看到我们正在投影到的1D子空间位于两条回归线之间。

![rank1.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_2/images/rank1.png)

### 超越 1D 和 2D

即使在更高维度中，主成分背后的思想也是一样的！假设我们有30维的数据，并决定使用前5个主成分。我们的过程最小化了原始30维数据与该30维数据投影到“最佳”5维子空间之间的误差。有关更多详细信息，请参见[CS 189 Note 10](https://eecs189.org/docs/notes/n10.pdf)。

## [拓展] 自动分解

需要记住的一个关键事实是，这种分解并不是任意的。矩阵的 _秩_ 限制了我们如果想完美重构矩阵，内部维度可以多小。证明不在本课程讨论范围之内。

即使我们知道必须使用内部维度$R$来分解矩阵，这仍然留下很大的解空间可供遍历。如果我们有一个自动将秩为$R$的矩阵分解为$R$维表示的程序，并带有某个变换矩阵呢？

- 低维表示避免了冗余特征。
- 想象一个1000维的数据集：如果秩只有5，对这个神秘过程之后进行探索性数据分析要容易得多。

如果我们想要一个2D表示呢？将所有相关数据压缩到尽可能少的维度以高效绘制是很有价值的。一些2D矩阵会产生比其他更好的近似。我们的做得有多好？

## [拓展] 主成分得分的证明

本课程不讨论定义组件得分的证明，但为了方便以下给出。

**Setup**：考虑设计矩阵 $X \in \mathbb{R}^{n \times d}$，其中第 $j$ 列（对应第 $j$ 个特征）为 $x_j \in \mathbb{R}^n$，而第 $i$ 行第 $j$ 列的元素为 $x_{ij}$。此外，定义 $\tilde{X}$ 为**中心化**设计矩阵。第 $j$ 列为 $\tilde{x}_j \in \mathbb{R}^n$，而第 $i$ 行第 $j$ 列的元素为 $\tilde{x}_{ij} = x_{ij} - \bar{x_j}$，其中 $\bar{x_j}$ 是原始 $X$ 的第 $x_j$ 列向量的均值。

**Variance**：构建**协方差矩阵**： $\frac{1}{n} \tilde{X}^T \tilde{X} \in \mathbb{R}^{d \times d}$。第 $j$ 个元素沿对角线是原始设计矩阵 $X$ 的第 $j$ 列的**方差**：

$$\left( \frac{1}{n} \tilde{X}^T \tilde{X} \right)_{jj} = \frac{1}{n} \tilde{x}_j ^T \tilde{x}_j = \frac{1}{n} \sum_{i=i}^n (\tilde{x}_{ij} )^2 = \frac{1}{n} \sum_{i=i}^n (x_{ij} - \bar{x_j})^2$$

**SVD**：假设中心化设计矩阵 $\tilde{X}$ 的奇异值分解产生 $\tilde{X} = U S V^T$，其中 $U \in \mathbb{R}^{n \times d}$ 和 $V \in \mathbb{R}^{d \times d}$ 是具有正交列的矩阵，而 $S \in \mathbb{R}^{d \times d}$ 是一个对角矩阵，其奇异值来自 $\tilde{X}$。

$$
\begin{aligned}
\tilde{X}^T \tilde{X} &= (U S V^T )^T (U S V^T) \\
&= V S U^T U S V^T  & (S^T = S) \\
&= V S^2 V^T & (U^T U = I) \\
\frac{1}{n} \tilde{X}^T \tilde{X} &= \frac{1}{n} V S V^T =V \left( \frac{1}{n} S \right) V^T \\
\frac{1}{n} \tilde{X}^T \tilde{X} V &= V \left( \frac{1}{n} S \right) V^T V = V \left( \frac{1}{n} S \right) & \text{(right multiply by }V \rightarrow V^T V = I \text{)} \\
V^T \frac{1}{n} \tilde{X}^T \tilde{X} V &= V^T V \left( \frac{1}{n} S \right) = \frac{1}{n} S & \text{(left multiply by }V^T \rightarrow V^T V = I \text{)} \\
\left( \frac{1}{n} \tilde{X}^T \tilde{X} \right)_{jj} &= \frac{1}{n}S_j^2  & \text{(Define }S_j\text{ as the} j\text{-th singular value)} \\
\frac{1}{n} S_j^2 &= \frac{1}{n} \sum_{i=i}^n (x_{ij} - \bar{x_j})^2
\end{aligned}
$$

最后一行定义了第 $j$ 个分量分数。

</details>
