> 本页讲义由海纳协会依据吴恩达《机器学习专项》第一门课第三周（Classification）的官方课程内容编写：课程 © DeepLearning.AI & Stanford Online（Coursera），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P 见本条目链接。公式与代码和官方课程一致，如有出入以官方为准。

## 逻辑回归：sigmoid、交叉熵损失与正则化

线性回归预测连续数值，但现实中更常见的问题是「给个判断」：这封邮件是不是垃圾、这个肿瘤是良性还是恶性。逻辑回归（logistic regression）是官方给分类问题的第一个算法。名字里带「回归」，它其实是分类器——历史遗留：它由线性回归改造而来，把直线的输出压进 0 到 1 之间当概率用。改造只涉及两处：换输出函数（sigmoid）、换损失函数（交叉熵），训练用的梯度下降循环原封不动。

### sigmoid 与决策边界

分类分两步：先照线性回归算一个分数 $z=\mathbf{w}\cdot\mathbf{x}+b$，再用 sigmoid 把这个任意实数压成 (0,1) 区间内的概率。sigmoid 是单调递增的 S 形曲线：$\sigma(0)=0.5$，$z$ 趋于正无穷时趋于 1、趋于负无穷时趋于 0，两端平坦、中间陡峭。

$$
\sigma(z) = \frac{1}{1+e^{-z}}, \qquad f_{\mathbf{w},b}(\mathbf{x}) = \sigma(\mathbf{w}\cdot\mathbf{x}+b)
$$

模型输出 $f$ 读作「$y=1$ 的概率」，预测规则取阈值 0.5：$f\ge 0.5$ 判 1 类、否则判 0 类。两个关键数值（下块代码实跑验证）：$\sigma(0)=1/(1+e^0)=0.5$——线性得分为 0 的点正落在边界上、两类概率各半；$\sigma(2)\approx 0.88$、$\sigma(-2)\approx 0.12$——sigmoid 把离边界的远近变成概率的置信度。阈值一取 0.5，概率规则立刻变成几何陈述：

$$
f_{\mathbf{w},b}(\mathbf{x}) \ge 0.5 \;\Longleftrightarrow\; \sigma(z)\ge 0.5 \;\Longleftrightarrow\; z = \mathbf{w}\cdot\mathbf{x}+b \ge 0
$$

所以「决策边界」就是线性得分恰好为 0 的点的集合：二维特征时是一条直线（$\mathbf{w}\cdot\mathbf{x}+b=0$），高维时是超平面。边界由参数 $\mathbf{w}$、$b$ 决定——训练逻辑回归，本质就是在移动这条边界。练手题 lc-q1、lc-q2 与作业 2 第 1 题都落在这个等价式上。

### 交叉熵损失

评价概率输出好不好，不能再沿用平方误差。官方对每个样本定义损失 $L(f,y)$，再把 $m$ 个样本的损失平均成代价 $J$：

$$
L(f, y) = -y\,\log(f) - (1-y)\,\log(1-f), \qquad J = \frac{1}{m}\sum_{i=1}^{m} L\!\left(f^{(i)},\, y^{(i)}\right)
$$

分两种情况看它的形状：真实 $y=1$ 时 $L=-\log f$，预测 $f$ 越接近 1 损失越趋近 0、越接近 0 损失越爆炸式增大；真实 $y=0$ 时 $L=-\log(1-f)$，完全对称。交叉熵专门惩罚「自信的错误」：把 $y=1$ 的样本判成低概率，付出的代价是对数级的陡增，这正是训练需要的梯度形状。

数值算例（练手题 lc-q3）：真实 $y=1$、模型输出 $f=0.8$，损失 $L=-\ln 0.8=0.2231$（4 位小数，代码块实跑验证）；若 $f=0.9$ 则 $L=0.1054$，若 $f=0.3$ 则 $L=1.204$——同一个样本，预测越对损失越小，代价曲线的陡峭与不对称一目了然。

```python
# numeric checks for sigmoid and cross-entropy (run and verified)
import math
sigma = lambda z: 1 / (1 + math.exp(-z))
print(sigma(0))                  # 0.5: z = 0 sits exactly on the decision boundary
print(sigma(2), sigma(-2))       # 0.8807970779778823 0.11920292202211755: confidence grows with |z|
print(round(-math.log(0.8), 4))  # 0.2231: loss when y = 1 and f = 0.8 (practice item lc-q3)
print(round(-math.log(0.9), 4), round(-math.log(0.3), 4))  # 0.1054 1.204
```

### 为什么不用平方误差

沿用平方误差行不行？官方给两个理由。其一，非凸：sigmoid 套进平方误差后，代价曲面不再是一个碗，而是布满局部极小的崎岖地形，梯度下降失去收敛保障——线性回归的凸性正是它能放心用的前提（见讲义 2）。其二，学习极其缓慢：sigmoid 两端饱和（导数最大只有 0.25），平方误差的梯度还要再乘这个饱和因子，样本错得越远、sigmoid 越饱和、梯度反而越小——最该用力的样本恰恰推不动参数。交叉熵配 sigmoid 恰好把 $\sigma$ 的导数约掉，梯度里不再残留饱和因子，错得越远、推得越有力。

### 梯度：与线性回归同一个形状

有了损失，训练循环就是讲义 2 的梯度下降，公式惊人地眼熟：

$$
\frac{\partial J}{\partial w_j} = \frac{1}{m}\sum_{i=1}^{m}\left(f^{(i)}-y^{(i)}\right)x_j^{(i)}, \qquad \frac{\partial J}{\partial b} = \frac{1}{m}\sum_{i=1}^{m}\left(f^{(i)}-y^{(i)}\right)
$$

逐字对照讲义 2：梯度还是「误差 × 特征」的平均——线性回归是 $(f-y)x$，逻辑回归也是 $(f-y)x$，唯一区别是 $f$ 的定义从直线 $wx+b$ 换成了 $\sigma(wx+b)$。所以官方把两个算法放进同一门课：你学的不是两套机器，而是同一台梯度下降引擎配两种激活。作业 2 第 2 题就是把这套循环写完整：交叉熵代价 $J$、梯度、迭代更新。

### L2 正则化：给权重套上缰绳

逻辑回归同样会过拟合：特征一多（多项式特征、高维词表），决策边界会扭曲成专门伺候训练集的怪线。官方的处方与线性回归一致——在代价后面加一个惩罚项，让权重整体保持小：

$$
J_{\text{reg}} = -\frac{1}{m}\sum_{i=1}^{m}\left[y^{(i)}\log f^{(i)} + \left(1-y^{(i)}\right)\log\left(1-f^{(i)}\right)\right] + \frac{\lambda}{2m}\sum_{j=1}^{n} w_j^2
$$

三个要点。一，惩罚对象是权重平方和，不含偏置 $b$：$b$ 只做整体平移、不会放大某个特征，惩罚它纯属误伤。二，$\lambda$ 是超参数：$\lambda=0$ 退回普通逻辑回归（可能过拟合）；$\lambda$ 巨大时惩罚项主导、所有权被压向 0，决策边界退化成近乎常数——欠拟合（高偏差）。三，正则化只改代价函数，梯度下降循环不变，只是每个 $w_j$ 的梯度多出一项 $\lambda w_j / m$，$b$ 的梯度照旧。调 $\lambda$ 在交叉验证集上扫几个数量级（…1、0.3、0.1、0.03…），与调学习率同一思路（练手题 lc-q4）。

```python
# L2-regularized logistic regression in pure python (assignment 2, task 3)
import math

def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-z))

def compute_cost_reg(X, y, w, b, lam):
    m = len(X)
    ce = 0.0
    for xi, yi in zip(X, y):
        f = sigmoid(sum(wj * xij for wj, xij in zip(w, xi)) + b)
        ce += yi * math.log(f) + (1 - yi) * math.log(1 - f)
    reg = lam / (2 * m) * sum(wj * wj for wj in w)   # penalty on the weights only
    return -ce / m + reg                              # the bias is never regularized

def compute_gradients_reg(X, y, w, b, lam):
    m = len(X)
    gw = [0.0] * len(w)
    gb = 0.0
    for xi, yi in zip(X, y):
        err = sigmoid(sum(wj * xij for wj, xij in zip(w, xi)) + b) - yi
        for j, xij in enumerate(xi):
            gw[j] += err * xij
        gb += err
    return [gw[j] / m + lam * w[j] / m for j in range(len(w))], gb / m

for _ in range(iters):                                # the same descent loop as before
    gw, gb = compute_gradients_reg(X, y, w, b, lam)
    w = [wj - alpha * gj for wj, gj in zip(w, gw)]
    b = b - alpha * gb
```

### 常见坑

- **名字坑**：「逻辑回归」是分类算法。历史名字只说明它由线性回归改造而来——它学的是概率与决策边界，不是回归线。
- **阈值边界没吃透**：等价关系 $\sigma(z)\ge 0.5 \Leftrightarrow z\ge 0$ 是全部几何直觉的来源；把决策边界记成「$y=0.5$ 的水平线」是练手题 lc-q2 里的经典误选。
- **正则化把 $b$ 也惩罚了**：$b$ 不进惩罚项——它只平移、不放大特征；把 $b$ 也压向 0 只会平白削弱模型。
- **$\lambda$ 两端记反**：$\lambda=0$ 才是「放开手脚」的过拟合端；$\lambda$ 巨大是「什么都判不出」的欠拟合端（高偏差），调参前先想清楚自己站在哪端。
- **$\log(0)$ 的数值悬崖**：理论上 $f\in(0,1)$ 永不触边，但浮点数下 sigmoid 输出可以饱和成 1.0 或 0.0，此时 $\log(1-f)$ 或 $\log f$ 直接爆炸。站内判题数据保证不触边界；自己跑真实数据时给 $f$ 留一点裁剪余量是工程常识。

### 动手与自查

到作业台完成[作业 2「逻辑回归与正则化逻辑回归」](/workspace/ml/a2-classification)的 3 道题：sigmoid 与决策边界、交叉熵与梯度下降、正则化逻辑回归——第 3 题的函数签名与本页代码块一致。条目页练手题 lc-q1 至 lc-q4 自测 sigmoid、边界、交叉熵与 $\lambda$ 四个概念。做完读[讲义 4：神经网络与前向传播](/courses/ml/learn/neural-networks)：把 sigmoid 单元叠成层，逻辑回归就长成了神经网络。本讲条目（视频分 P 与练手题）见[逻辑回归](/courses/ml/learn/logistic-regression)。
