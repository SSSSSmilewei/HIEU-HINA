> 本页讲义由海纳协会依据吴恩达《机器学习专项》第三门课第一周（Anomaly detection）的官方课程内容编写：课程 © DeepLearning.AI & Stanford Online（Coursera），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P 见本条目链接。公式与代码和官方课程一致，如有出入以官方为准。

## 异常检测：高斯分布、阈值与 F1

飞机引擎出厂前，要用几千台新引擎的特征（发热量、振动量）把关：在几乎没有坏引擎样本可学的情况下，怎么自动判别一台新引擎正不正常？异常检测把问题反过来学：不去学「异常长什么样」，只学「正常长什么样」——在正常样本上拟合概率密度，新样本落在概率很低的区域就报警。本讲讲清三件事：密度怎么估、阈值怎么选、什么时候该用异常检测而不是监督学习。

### 密度估计：拟合正常，低概率报警

核心是给样本建模概率密度 $p(x)$，判定规则只有一行：$p(x)$ 不小于阈值 $\epsilon$ 判正常，小于 $\epsilon$ 判异常。

$$
p(x) \ge \epsilon \ \Rightarrow\ \text{normal}, \qquad p(x) < \epsilon \ \Rightarrow\ \text{anomaly}
$$

分工要点：拟合 $p(x)$ 只用正常样本——它们大量、易得；异常样本稀少、昂贵、形态翻新，不参与建模，只留着挑阈值、做评估。

### 高斯分布与最大似然估计

官方对每一维特征独立假设高斯，联合密度取各维连乘：

$$
p(x) = \prod_{j=1}^{n}\mathcal{N}\bigl(x_j;\,\mu_j,\,\sigma_j^2\bigr), \qquad
\mathcal{N}\bigl(x;\,\mu,\,\sigma^2\bigr) = \frac{1}{\sqrt{2\pi}\,\sigma}\exp\!\left(-\frac{(x-\mu)^2}{2\sigma^2}\right)
$$

两个参数用最大似然估计：均值就是列均值，方差是均方偏差：

$$
\mu_j = \frac{1}{m}\sum_{i=1}^{m}x_j^{(i)}, \qquad
\sigma_j^2 = \frac{1}{m}\sum_{i=1}^{m}\bigl(x_j^{(i)}-\mu_j\bigr)^2
$$

（方差分母是 $m$ 不是 $m-1$：MLE 口径，作业判题也按 $m$。）感受一下尺度：标准正态 $\mathcal{N}(\mu=0,\sigma=1)$ 的峰值是 $\tfrac{1}{\sigma\sqrt{2\pi}}=\tfrac{1}{\sqrt{2\pi}}\approx 0.3989$——$\sigma$ 越大概率越「摊平」，尖峰越低。

```python
# peak density of N(mu=0, sigma=1), evaluated at the mean
import math
mu, sigma = 0.0, 1.0
peak = 1.0 / (sigma * math.sqrt(2 * math.pi)) * math.exp(-(0.0 - mu) ** 2 / (2 * sigma ** 2))
print(round(peak, 4))   # 0.3989
```

整个密度估计流水线的核心步骤可以概括为以下伪代码：

```text
# conceptual steps for independent Gaussian density estimation
estimate_params(X_normal):
    for each feature j = 1..n:
        mu[j]  <-  (1/m) * sum_i X_normal[i][j]
        var[j] <-  (1/m) * sum_i (X_normal[i][j] - mu[j])^2    # MLE denominator m
    return mu, var

evaluate_density(x, mu, var):
    p <- 1.0
    for each feature j = 1..n:
        p <- p * (1 / sqrt(2 * pi * var[j])) * exp(-(x[j] - mu[j])^2 / (2 * var[j]))
    return p
```

用 5 台正常引擎的热量数据 $[10.0, 10.2, 9.8, 10.1, 9.9]$ 拟合，得 $\mu=10$、$\sigma^2=0.02$；新引擎 $x=10$ 的密度约 $2.8$，而 $x=15$ 的密度只有约 $10^{-271}$——远低于任何合理阈值，直接报警。

### 阈值 ε 怎么选：在交叉验证集上按 F1

$\epsilon$ 是唯一的超参数。官方做法：在交叉验证集上扫一遍候选值（常直接拿各样本的 $p(x)$ 当候选），对每个 $\epsilon$ 算混淆矩阵，选 F1 最高的那个。其中精确率 $\mathrm{prec} = \dfrac{\mathrm{TP}}{\mathrm{TP}+\mathrm{FP}}$、召回率 $\mathrm{rec} = \dfrac{\mathrm{TP}}{\mathrm{TP}+\mathrm{FN}}$，F1 是两者的调和平均：

$$
F_1 = \frac{2\cdot\mathrm{prec}\cdot\mathrm{rec}}{\mathrm{prec}+\mathrm{rec}}
$$

为什么不用准确率：正常样本占 99% 时，全部预测「正常」也有 99% 的准确率，却一个异常都抓不到；F1 对漏报敏感。分工要清楚：训练集拟合高斯只用正常样本；带异常标签的样本只出现在交叉验证集与测试集里。

### 异常检测还是监督学习

选异常检测的情形：正常样本极多、异常样本极少（比如只有 0 到 20 个）而且形态千变万化——飞机引擎质检、金融欺诈、工厂设备监控、数据中心机器异常。未来出现的异常多半是训练集没见过的新形态，「学正常」比「学异常」更稳。选监督学习的情形：正负样本都足够多、异常形态相对固定可枚举——垃圾邮件过滤、天气预报、疾病分类。一句口诀：异常样本稀少且总在翻新，用异常检测；异常样本充足且形态稳定，用监督学习。

### 特征工程

拟合前先画直方图，看每维分布像不像钟形。不像就做变换：最常见的取 $x \leftarrow \log(x+c)$（例如数据中心机器流量等右偏特征，取对数后更接近高斯）；开方、幂变换等单调变换也可以试。还可以构造组合特征来捕捉变量间的关联：CPU 负载和网络流量各自都正常，但「负载低、流量大」很可疑，就构造比值 $x_1/x_2$ 或 $x_1^2/x_2$，让独立高斯模型也能识别这种异常组合。

### 常见坑

- **拿测试集挑 ε**：ε 只能在交叉验证集上选；测试集只在最后评估用一次。
- **偏态特征硬当高斯**：右拖长尾还拟合成钟形，中间区域的密度全错；先取对数再拟合。
- **异常样本混进训练集**：拟合高斯只用正常样本；带异常标签的样本只进交叉验证集与测试集。
- **拿准确率当指标**：倾斜数据下准确率会骗人，按 F1 选阈值。
- **方差分母随手用 m−1**：官方与作业都是 MLE 口径除 m；统计课的无偏估计 m−1 没错，但判题按 m，别混用。
- **强相关特征缺少组合特征**：两维单独看都正常、组合起来却异常时，独立连乘模型抓不住；按误差分析构造比值或乘积等组合特征（进阶场景也可改用多元联合高斯）。

### 动手与自查

到作业台完成[作业 5「K-Means、高斯异常检测与协同过滤」](/workspace/ml/a5-unsupervised)的第 2 题（高斯异常检测）；再回到[本条目](/courses/ml/learn/anomaly-detection)做练手题，检查高斯密度峰值、检测与监督的取舍、F1 选阈值；之后进入[讲义 10：推荐系统](/courses/ml/learn/recommender-systems)。
