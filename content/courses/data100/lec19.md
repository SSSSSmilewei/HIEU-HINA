> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — 学习成果**
> * 通过引导抽样建立假设检验的置信区间
> * 了解我们做出的假设及其对回归推断的影响
> * 探索克服多重共线性问题的途径
> * 比较回归中的相关性与因果关系

上次，我们引入了随机变量的概念，以及它们如何影响我们构建的数据和模型。
我们还演示了从拟合模型分解模型风险，并深入探讨了偏差-方差权衡。

在本节课中，我们将通过假设检验探索回归推断，理解在适当假设下如何使用引导抽样，以及考虑在理论和实践中理解因果性的环境。

## 复习：自助重采样（Bootstrap Resampling）

### 示例：加州大学伯克利分校本科生的平均身高

为了确定估计量的抽样分布的性质（例如方差），我们需要获得总体。理想情况下，我们会考虑总体中的所有可能样本，为每个样本计算估计量，并研究这些估计量的分布。

![Illustration of a population, different samples taken from the population, and the variablility in the estimation procedure with a confidence interval shown.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/inference_causality/images/population_samples.png)

然而，这可能相当昂贵且耗时。更重要的是，我们无法获得总体——我们只从总体中获得一个随机样本**。**如果我们只有一个样本，如何考虑所有可能的样本？

自助法在这里非常方便！借助自助法，我们将我们的随机样本视为“总体”，并从其中**有放回地**进行重新抽样。直观地说，一个随机样本代表总体（如果足够大），因此**从我们的样本中抽样**近似于**从总体中抽样**。在抽样时，有几点需要注意：

* 我们需要以构造原始样本的相同方式进行抽样。通常，这涉及进行**有放回的**简单随机样本。
* 新样本**必须与原始样本大小相同**。我们需要准确地模拟我们估计量的变异性。

正如 Grossman 教授所指出的，我们通过对样本进行自助法 bootstrapping，本质上正在创建“平行宇宙”。

> **caution — 为什么必须*有放回*地重采样？**
> 给定一个大小为 $n$ 的原始样本，我们希望得到一个与原始样本大小 $n$ 相同的重采样样本。*无放回*抽样只会得到行顺序被打乱的原始样本。因此，当我们计算平均值等汇总统计量时，*无放回*样本的平均值总是与原始样本完全相同，这就失去了自助法（bootstrap）的意义。

![Illustration of a population, one chosen sample that is then sampled from with replacement to create different bootstrap samples that produce a graph showing the variability in the estimation procedure with a confidence interval shown.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/inference_causality/images/bootstrap.png)

自助法重采样是一种估计估计量抽样分布的技术。
以下是写出的自助法步骤：

0. 假设你大小为 $n$ 的随机样本代表真实总体。
1. 为了模拟从真实总体中大小为 $n$ 的随机抽取，从你的随机样本中随机重新抽取 $n$ 个观测值**有放回地**。将其称为“合成”随机样本。
2. 为了计算合成“最佳猜测”，使用你的合成随机样本计算样本统计量。例如，你可以计算样本平均值。
3. 重复步骤 1 和 2 许多次。常见的选择是 10,000 次。
4. 10,000 个合成“最佳猜测”的分布为你原始的“最佳猜测”提供了不确定性的感觉。

从这里开始，我们可以通过取自助法 theta 的 2.5% 和 (100 - 2.5)% 分位数来构建 95% 的置信区间。

引导抽样实际上在多大程度上代表了我们的总体？引导抽样的估计量抽样分布与该估计量的真实抽样分布并不完全相同，但通常很接近。同理，引导分布的方差通常也接近估计量的真实方差。下面的示例展示了使用样本量为 $n=50$ 从 *已知* 总体中进行不同引导抽样得到的结果。

![The population and the sampling distribution for the mean is shown first. Then 5 different samples are shown. One sample's bootstrap distribution doesn't contain the population mean at all. The other four samples' bootstrap distributions do contain the population mean with one centered on it, two clearly containing it, and one containing it in one of its tails.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/inference_causality/images/bootstrapped_samples.png)

在现实世界中，我们不知道总体分布。引导抽样分布的中心是应用于我们原始样本的估计量，因此我们无法了解估计量的真实期望值；引导抽样**的中心和分布范围是** *近似值***。引导抽样**并不能提高我们的估计值**。引导抽样分布的质量也取决于原始样本的质量。如果我们的原始样本不是总体的一个代表性样本（如上图中的样本 5），那么引导抽样就几乎毫无用处。

> **注意——引导抽样局限性**
> 总体而言，引导抽样在 *大样本* 时效果更好，此时总体分布 *不严重倾斜*（无异常值），且估计量为 *“低方差”*（对极端值不敏感）。

### 示例：对回归系数进行自助法估计

为了更好地了解引导抽样在实践中的工作原理，让我们通过一个简单的引导抽样示例来演示如何估计车辆英里每加仑与车辆重量的关系。我们观察到以下简单线性回归模型：

$$
\widehat{\text{mpg}} = \hat{\theta}_0 + \hat{\theta}_1 * \text{weight}
$$

假设我们从一个总体中收集了 100 辆车的样本。为演示目的，我们将假定 `seaborn` 的 `mpg` 数据集代表了整个总体。以下是我们的样本的可视化。

<details>
<summary>点击查看代码</summary>

```python
import numpy as np
import polars as pl
import plotly.express as px
import sklearn.linear_model as lm
import seaborn as sns

pl.set_random_seed(42)
sample_size = 100
mpg = pl.from_pandas(sns.load_dataset('mpg'))
print("Full Data Size:", len(mpg))
mpg_sample = mpg.sample(sample_size)
print("Sample Size:", len(mpg_sample))
px.scatter(mpg_sample, x='weight', y='mpg', trendline='ols', width=800)
```

</details>

```python
import numpy as np
import polars as pl
import plotly.express as px
import sklearn.linear_model as lm
import seaborn as sns

pl.set_random_seed(42)
sample_size = 100
mpg = pl.from_pandas(sns.load_dataset('mpg'))
print("Full Data Size:", len(mpg))
mpg_sample = mpg.sample(sample_size)
print("Sample Size:", len(mpg_sample))
px.scatter(mpg_sample, x='weight', y='mpg', trendline='ols', width=800)
```

```
Full Data Size: 398
Sample Size: 100
```

拟合一个线性模型，我们得到斜率估计值 $\hat{\theta}_1$：

```python
model = lm.LinearRegression().fit(mpg_sample[['weight']], mpg_sample['mpg'])
model.coef_[0]
```

```
-0.007305965155512159
```

#### 自助法实现

我们可以使用自助法（bootstrapping）来估计该系数的分布。这里我们构建一个自助法函数，它接收一个估计量函数，并使用该函数生成斜率的许多自助法估计值。

```python
def estimator(sample):
    """
    Fits an SLR to `sample` regressing mpg on weight, 
    and returns the slope of the fitted line
    """
    model = lm.LinearRegression().fit(sample[['weight']], sample['mpg'])
    return model.coef_[0]
```

下面的代码使用 `df.sample` [（文档）](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.sample.html) 来生成与原始样本大小相同的自助法样本。

```python
def bootstrap(sample, statistic, num_repetitions):
    """
    Returns the statistic computed on num_repetitions  
    bootstrap samples from sample.
    """
    stats = []
    for i in np.arange(num_repetitions):
        # Step 1: Resample with replacement from our original sample to generate
        # a synthetic sample of the same size
        bootstrap_sample = sample.sample(fraction=1, with_replacement=True)
        
        # Step 2: Calculate a synthetic estimate using the synthetic sample
        bootstrap_stat = statistic(bootstrap_sample)
        
        # Append the synthetic estimate to the list of estimates
        stats.append(bootstrap_stat)
    return stats
```

在生成大量斜率的自助法估计值（本例中为 10,000 个）后，我们可以对这些估计值的分布进行可视化。

<details>
<summary>点击查看代码</summary>

```python
#Construct 10,000 bootstrap slope estimates
bs_thetas = bootstrap(mpg_sample, estimator, 10000)

#Visualize the distribution of these estimates
px.histogram(bs_thetas, title='Bootstrap Distribution of the Slope', 
             width=800)
```

</details>

```python
#Construct 10,000 bootstrap slope estimates
bs_thetas = bootstrap(mpg_sample, estimator, 10000)

#Visualize the distribution of these estimates
px.histogram(bs_thetas, title='Bootstrap Distribution of the Slope', 
             width=800)
```

#### 计算自助法置信区间（CI）

我们现在可以使用经验分布的百分位数来计算斜率的置信区间。这里，我们要寻找 95% 的置信区间，所以我们希望引导样本的 2.5 和 97.5 百分位数成为区间范围。为了找到区间，我们可以使用下面定义的函数。

<details>
<summary>点击查看代码</summary>

```python
def bootstrap_ci(bootstrap_samples, confidence_level=95):
    """
    Returns the confidence interval for the bootstrap samples.
    """
    lower_percentile = (100 - confidence_level) / 2
    upper_percentile = 100 - lower_percentile
    return np.percentile(bootstrap_samples, [lower_percentile, upper_percentile])
print(bootstrap_ci(bs_thetas))
```

</details>

```python
def bootstrap_ci(bootstrap_samples, confidence_level=95):
    """
    Returns the confidence interval for the bootstrap samples.
    """
    lower_percentile = (100 - confidence_level) / 2
    upper_percentile = 100 - lower_percentile
    return np.percentile(bootstrap_samples, [lower_percentile, upper_percentile])
print(bootstrap_ci(bs_thetas))
```

```
[-0.00814752 -0.00653232]
```

#### 与总体置信区间比较

在实际应用中，你无法获取总体数据。在本例中，我们从可视为总体的更大数据集里抽取了一个样本。让我们将结果与从该更大数据集直接重采样得到的结果进行比较。以下是从整个数据集中抽样 10,000 次得到的斜率 95% 置信区间：

<details>
<summary>点击查看代码</summary>

```python
mpg_pop = pl.from_pandas(sns.load_dataset('mpg'))
theta_est = [estimator(mpg_pop.sample(100)) for i in range(10000)]
print(bootstrap_ci(theta_est))
```

</details>

```python
mpg_pop = pl.from_pandas(sns.load_dataset('mpg'))
theta_est = [estimator(mpg_pop.sample(100)) for i in range(10000)]
print(bootstrap_ci(theta_est))
```

```
[-0.01019291 -0.00573015]
```

可视化两个分布：

<details>
<summary>点击查看代码</summary>

```python
thetas = pl.DataFrame({"bs_thetas": bs_thetas, "thetas": theta_est})
px.histogram(thetas.unpivot(), x='value', facet_row='variable', 
             title='Distribution of the Slope', width=800)
```

</details>

```python
thetas = pl.DataFrame({"bs_thetas": bs_thetas, "thetas": theta_est})
px.histogram(thetas.unpivot(), x='value', facet_row='variable', 
             title='Distribution of the Slope', width=800)
```

尽管我们的自助法样本分布与总体的抽样分布并不完全一致，但可以看出二者相当接近。这展示了自助法的优势——在不知道实际总体分布的情况下，我们仅凭一个包含 100 辆汽车的随机样本，仍然可以大致近似出模型的真实斜率。

<!-- #### PurpleAir（因内容过于复杂且教学收益有限，跳过本节）
为了展示这一假设检验过程的示例，我们将使用空气质量测量数据。常见的空气质量信息来源有 2 种：空气质量系统（Air Quality System，AQS）和 [PurpleAir 传感器](https://www2.purpleair.com/)。AQS 因高质量、校准完善且公开可用而被视为黄金标准。然而，它非常昂贵，且传感器分布稀疏；此外，由于需要大量校准，数据报告也存在延迟。

另一方面，PurpleAir（PA）传感器便宜得多，更易于安装，并且覆盖密度更高（每 2 分钟测量一次）。遗憾的是，它的测量精度远不如 AQS。

在这个演示中，我们的目标是利用 AQS 传感器的测量结果来改进 PurpleAir 的测量结果，具体做法是训练一个模型，根据 AQS 测量值来校准 PA 测量值

$$PA \approx \theta_0 + \theta_1 AQS$$

利用这一近似关系，我们将对该模型求逆，以根据 PA 测量值来预测真实的空气质量

$$ \text{True Air Quality } \approx -\frac{\theta_0}{\theta_1} + \frac{1}{\theta_1} PA$$

> **Tip**
> ### 逆模型推导
> 直观地说，AQS 测量非常准确，因此我们可以将 AQS 视为真实空气质量：
> $AQS = \text{True Air Quality}$
>
> $$
> \begin{aligned}
> PA &\approx \theta_0 + \theta_1 AQS \\
> &\approx \theta_0 + \theta_1 \text{True Air Quality} \\
> PA - \theta_0 &\approx + \theta_1 \text{True Air Quality} \\
> \frac{PA - \theta_0}{\theta_1} &\approx \text{True Air Quality} \\
> \text{True Air Quality } &\approx -\frac{\theta_0}{\theta_1} + \frac{1}{\theta_1} PA 
> \end{aligned}
> $$

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
import sklearn.linear_model as lm
from sklearn.linear_model import LinearRegression

# 大字体辅助函数

def adjust_fontsize(size=None):
    SMALL_SIZE = 8
    MEDIUM_SIZE = 10
    BIGGER_SIZE = 12
    if size != None:
        SMALL_SIZE = MEDIUM_SIZE = BIGGER_SIZE = size

plt.rc('font', size=SMALL_SIZE)          # controls default text sizes
    plt.rc('axes', titlesize=SMALL_SIZE)     # fontsize of the axes title
    plt.rc('axes', labelsize=MEDIUM_SIZE)    # fontsize of the x and y labels
    plt.rc('xtick', labelsize=SMALL_SIZE)    # fontsize of the tick labels
    plt.rc('ytick', labelsize=SMALL_SIZE)    # fontsize of the tick labels
    plt.rc('legend', fontsize=SMALL_SIZE)    # legend fontsize
    plt.rc('figure', titlesize=BIGGER_SIZE)  # fontsize of the figure title

plt.style.use('fivethirtyeight')
sns.set_context("talk")
sns.set_theme()
#plt.style.use('default') # revert style to default mpl
adjust_fontsize(size=20)
%matplotlib inline
csv_file = 'data/Full24hrdataset.csv'
usecols = ['Date', 'ID', 'region', 'PM25FM', 'PM25cf1', 'TempC', 'RH', 'Dewpoint']
full_df = (pd.read_csv(csv_file, usecols=usecols, parse_dates=['Date'])
        .dropna())
full_df.columns = ['date', 'id', 'region', 'pm25aqs', 'pm25pa', 'temp', 'rh', 'dew']
full_df = full_df.loc[(full_df['pm25aqs'] < 50)]

bad_dates = ['2019-08-21', '2019-08-22', '2019-09-24']
GA = full_df.loc[(full_df['id'] == 'GA1') & (~full_df['date'].isin(bad_dates)) , :]
AQS, PA = GA[['pm25aqs']], GA['pm25pa']
AQS.head()
pd.DataFrame(PA).head()
-->

## 预测与推断

<!-- ### 相关性与因果性
让我们在任意一个回归问题中考虑几个问题。

在我们的回归中，$\theta_{j}$ 意味着什么？

* 在保持其他变量不变的情况下，我们的预测值会随 $X_{j}$ 变化多少？

对于简单线性回归，这归结为相关系数

* 拥有更大的 $x$ 是否能预测出更大的 $y$（以及大多少）？ -->

预测（prediction）与推断（inference）之间的区别可以通过示例来最好地说明。

1. **预测（Prediction）**：使用模型对未见过的数据进行**准确预测**。目标：使 $\hat{Y}$ 接近 $Y$。
    - 明天股市会上涨多少？
    - 这笔信用卡交易是否存在欺诈？
    - 我的手机能否准确识别我的人脸？

2. **推断（Inference）**：使用模型**研究特征与响应变量之间的潜在关系**。目标：探究 $X$ 如何以及为何与 $Y$ 相关？
    - 获得大学学位对人生结果有什么*影响*？
    - 某种药物的*疗效*是什么？
    - 提高最低工资标准如何*影响*失业率？

预测问题和推断问题之间也可能存在重叠。
例如，信用卡机构建立模型以准确**预测**信用评分；而客户可能想知道**为什么**他们的信用评分低于预期。

推断与相关性（correlation）和因果性（causality）都密切相关。

- **相关推断（Correlational inference）**
    - 带花岗岩台面的房屋是否更值钱？
    - 拥有大学学位的人终身收入是否更高？
    - 吸烟的人是否更容易患癌症？
- **因果推断（Causal inference）**（更难！）
    - 花岗岩台面能让房屋价值*提高*多少？
    - 获得大学学位是否会*增加*终身收入？
    - 吸烟是否会*导致*癌症？

关于**因果性**的问题关注的是**干预（interventions）**的**效应（effects）**（而不仅仅是被动观察）。

不过请注意，回归系数有时也被称为“效应（effects）”，这可能会产生误导！

> **tip**
> 仅使用数据时，**预测性问题**（例如，母乳喂养的婴儿是否更健康？）是可以回答的，但**因果性问题**（例如，母乳喂养是否能改善婴儿的健康？）却无法回答。原因在于，预测性问题可能存在多种潜在成因。例如，关于为什么母乳喂养的婴儿平均更健康，可能的解释包括：
>
> * **因果效应：**母乳喂养使婴儿更健康
> * **反向因果：**更健康的婴儿更有可能成功进行母乳喂养
> * **共同原因：**更健康/更富裕的父母拥有更健康的婴儿，且更有可能选择母乳喂养
>
> 仅通过观察 ($x$,$y$) 数据对，我们无法判断哪种解释为真（或各自占多大程度）。此外，因果问题隐含地涉及**反事实（counterfactuals）**，即并未实际发生的情况。

## 回归推断

### 相关推断

让我们把相关推断问题作为回归任务来求解。
假设我们有一个包含终身收入和大学学位情况的数据集。

收入与学位之间的相关关系可以写成如下回归模型：

$$
\widehat{\text{Earnings}} = \hat{\theta}_0 + \hat{\theta}_1 (\text{Has college degree})
$$

- $\hat{\theta}_0$：**没有**大学学位的人的预测终身收入是多少？
- $\hat{\theta}_1$：*相对于*没有学位的人，**拥有**学位的人的预测收入高出多少？

结果发现 $\hat{\theta}_1 >> 0$。现在我们就有强有力的证据表明获得大学学位会增加终身收入了吗？**没有。**

拥有大学学位的人可能只是更有可能具备其他能够提高终身收入的特质，例如家庭财富。

- 还可能存在其他**可观测**的混杂因素（confounders），例如健康状况、人口统计学特征和地理位置。
- 也可能存在**不可观测**的混杂因素，例如内在动力和价值观。我们无法确定是否已经孤立出了真正的因果效应！

> **note — 混杂因素（Confounding factor）**
> 令 T 表示一项处理/暴露（例如饮酒），令 Y 表示一个结果（例如肺癌）。
>
> ![示意图展示了除了暴露因素（饮酒）之外，结果（肺癌）如何还会受到混杂因素（吸烟）的影响。暴露因素与混杂因素之间有一条双向箭头，同时也有箭头分别从暴露因素指向结果以及从混杂因素指向结果。](https://raw.githubusercontent.com/DS-100/course-notes/main/content/inference_causality/images/confounder.png)
>
> **混杂因素（confounder）**是指同时影响 T 和 Y 的变量，从而扭曲它们之间的相关性。在上面的例子中，富裕的父母可能是母乳喂养与婴儿健康之间的一个混杂因素。混杂因素既可以是已测量的协变量（特征），也可以是我们未知的未测量变量，它们通常会带来麻烦，因为 T 和 Y 之间的关系会受到我们看不见的数据的影响。我们通常*假设所有混杂因素都已被观测到并加以调整*（这也被称为**可忽略性，ignorability**）。

### 因果推断

然而，相关不蕴含因果这一事实并不意味着普通最小二乘法（OLS）在探索因果关系时毫无用处。

Anthropic 进行了一项随机实验，研究使用或不使用 AI 的计算机科学（CS）学生测验得分是更高还是更低。[Anthropic 研究的链接可以在此处找到。](https://www.anthropic.com/research/AI-assistance-coding-skills)

虽然 Anthropic 研究人员实际进行的回归分析比这更复杂，但我们可以思考一个简化模型：

$$
\widehat{\text{Quiz score}} = \hat{\theta}_0 + \hat{\theta}_1 (\text{Used AI})
$$

- $\hat{\theta}_0$：学生未使用 AI 时的平均测验得分。
- $\hat{\theta}_1$：学生使用 AI 时测验得分的预测变化量。

这项研究的关键区别在于，研究人员进行了一项随机对照试验（RCT），其中每位参与者都被随机分配到使用 AI 或不使用 AI 的组别。

由于处理方式（是否使用 AI）是随机分配的，因此它**独立于**影响测验得分的其他因素。因此，OLS 估计值 $\hat{\theta}_1$ 可以被解释为使用 AI 对测验得分的因果效应。

如果假设检验拒绝了 $\hat{\theta}_1 = 0$ 的原假设，这便为使用 AI 对测验得分产生了因果效应提供了证据。

## 共线性（Collinearity）

向正则化模型中添加新项通常会提高*预测*性能。

既然如此，不如顺便在我们的终身收入回归中再加入一个变量：

$$
\widehat{\text{Earnings}} = \hat{\theta}_0 + \hat{\theta}_1 (\text{Has college degree}) + \hat{\theta}_2 (\text{Family wealth in dollars}) +  \hat{\theta}_3 (\text{Has lived in a college town})
$$

如果我们想对 $\hat{\theta}_1$ 进行*推断*，加入这一项合适吗？**很可能不合适。**

- 拥有大学学位和居住在大学城是**高度相关**的特征。对回归模型而言，这两个特征看起来非常相似！

- 回归模型并不知道大学学位比居住在大学城更有可能改变收入。这属于因果领域知识。

- OLS 的拟合过程旨在最小化 RMSE（即最大化预测性能）。

- 由于学位状况和居住在大学城往往具有相同的取值，我们可以将 $\hat{\theta}_1$ 增加 $\text{\char36}X$ 并同时将 $\hat{\theta}_3$ 减少 $\text{\char36}X$，而不会使 RMSE 发生太大变化。

- 因此，$\hat{\theta}_1$ 和 $\hat{\theta}_3$ 系数会对训练数据非常敏感（即具有高方差）。

- 这种高方差不会损害*预测*性能，但会损害 $\hat{\theta}_1$ 作为衡量大学学位与终身收入之间关联程度的*有效性*。

一般来说，如果你想对某个参数进行推断，不要包含与该参数对应特征高度相关的其他特征。

## [补充内容]

### 如何进行因果推断？

在**随机实验**中，参与者被随机分配到两个组：处理组（treatment）和对照组（control）。处理*仅*施加于处理组。我们假设满足可忽略性（ignorability），并尽可能多地收集测量数据，以便在对照组和处理组之间进行比较，从而判断该处理是具有真实效应，还是仅仅源于混杂因素。

![In an experiment, there are no arrows pointing to T (the treatment).](https://raw.githubusercontent.com/DS-100/course-notes/main/content/inference_causality/images/experiment.png)

然而，随机分配处理在很多时候是不切实际或不道德的。例如，为了测试吸烟对肺部的影响而随机分配受试者吸烟，不仅不切实际，而且有违伦理。

绕过这一问题的一种替代方案是采用**观察性研究（observational studies）**。这可以通过根据某个已识别的处理变量将参与者分为两组来实现。然而，与随机实验不同，我们在这里不能假设可忽略性：参与者可能是基于其他协变量被分入这两组的！此外，还可能存在未测量的混杂因素。

![In an obersvational study, there could be arrows pointing to T (treatment) and unmeasured cofounders.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/inference_causality/images/observational.png)

<!-- ## 参数推断：解释回归系数

回想我们在上一讲建立的框架。数据点之间的关系由 $Y = g(x) + \epsilon$ 给出，其中 $g(x)$ 是*真实的潜在关系*，$\epsilon$ 代表随机性。如果我们假设 $g(x)$ 是线性的，就可以用未知的真实模型参数 $\theta$ 来表示这种关系。

$$f_{\theta}(x) = g(x) + \epsilon = \theta_0 + \theta_1 x_1 + \ldots + \theta_p x_p + \epsilon$$

我们的模型试图利用从设计矩阵 $\Bbb{X}$ 和响应向量 $\Bbb{Y}$ 计算出的样本估计值 $\hat{\theta}_i$，来估计每一个**真实**且**不可观测的总体参数** $\theta_i$。

$$f_{\hat{\theta}}(x) = \hat{\theta}_0 + \hat{\theta}_1 x_1 + \ldots + \hat{\theta}_p x_p$$

让我们停下来想一想。到目前为止，我们已经非常习惯于使用模型参数这一概念。但每一个系数 $\theta_i$ 究竟*意味着*什么呢？我们可以把每个 $\theta_i$ 看作线性模型的一个*斜率*。在保持所有其他变量不变的情况下，$x_i$ 每变化一个单位，就会导致 $f_{\theta}(x)$ 变化 $\theta_i$。广义而言，较大的 $\theta_i$ 意味着特征 $x_i$ 对响应变量有较大影响；相反，较小的 $\theta_i$ 意味着 $x_i$ 对响应变量影响很小。在极端情况下，如果真实参数 $\theta_i$ 为 0，则特征 $x_i$ 对 $Y(x)$ **没有影响**。

如果某个特定特征的真实参数 $\theta_i$ 为 0，这会告诉我们一个关于世界的重要结论：$x_i$ 与 $Y(x)$ 之间没有潜在关系！但我们如何检验一个参数是否真的为 0 呢？作为基准，我们会按照常规流程抽取样本、用数据拟合模型并计算估计值 $\hat{\theta}_i$。然而，我们还需要考虑到，如果随机样本的结果不同，我们可能会得到不同的 $\hat{\theta}_i$。为了推断**真实参数** $\theta_i$ 是否为 0，我们需要根据在所有其他可能抽取的随机样本中本可能得到的 $\hat{\theta}_i$ 估计值的分布来得出结论。这正是[假设检验](https://inferentialthinking.com/chapters/11/Testing_Hypotheses.html)大显身手的地方！

为了检验真实参数 $\theta_i$ 是否为 0，我们构建一个**假设检验**，其中**原假设**认为真实参数 $\theta_i$ 为 0，而**备择假设**认为真实参数 $\theta_i$ *不为* 0。现在我们可以使用**置信区间来检验该假设**：

* 计算一个近似的 95% 置信区间。
* 如果该区间不包含 0，则在 5% 的显著性水平下拒绝原假设。
* 否则，数据与原假设一致（真实参数*可能*为 0）。

![confidence_interval](https://raw.githubusercontent.com/DS-100/course-notes/main/content/inference_causality/images/confidence_interval.png)

例如，上面显示的 95% 置信区间包含 0，因此我们无法拒绝原假设。由此可知，总体参数 $\theta$ 的真实值可能为 0。 -->

### 通过自助法进行假设检验

我们前面看过一个自助法（bootstrapping）的简单例子，现在让我们用自助法来执行假设检验。回想一下，我们使用自助法为每个 $\theta_i$ 计算近似 95% 的置信区间。如果区间不包含 0，我们就在 5% 的显著性水平下拒绝原假设；否则，数据与原假设一致，因为真实参数*有可能*为 0。

为了演示这一假设检验过程，本节我们将一直使用 [Snowy Plover（雪鸻）](https://www.audubon.org/field-guide/bird/snowy-plover) 数据集。这些数据记录了雪鸻的蛋和新孵化雏鸟的相关信息，由一位前[伯克利学生](https://openlibrary.org/books/OL2038693M/BLSS_the_Berkeley_interactive_statistical_system)在雷耶斯角国家海岸（Point Reyes National Seashore）采集。这里有一张[亲鸟和鸟蛋的照片](http://cescos.fau.edu/jay/eps/articles/snowyplover.html)。

![A bird sitting on some eggs](https://raw.githubusercontent.com/DS-100/course-notes/main/content/inference_causality/images/plover_eggs.jpg)

注意，`Egg Length`（蛋长）和 `Egg Breadth`（蛋宽，即最大直径）以毫米为单位，而 `Egg Weight`（蛋重）和 `Bird Weight`（雏鸟体重）以克为单位。作为参考，一个标准回形针大约重 1 克。

```python
import polars as pl
eggs = pl.read_csv("data/snowy_plover.csv")
eggs.head(5)
```

```
   egg_weight  egg_length  egg_breadth  bird_weight
0         7.4       28.80        21.84          5.2
1         7.7       29.04        22.45          5.4
2         7.9       29.36        22.48          5.6
3         7.5       30.10        21.71          5.3
4         8.3       30.17        22.75          5.9
```

我们的目标是预测一只新生雪鸻雏鸟的体重，我们假设其遵循如下所示的真实关系 $Y = f_{\theta}(x)$。

$$\text{bird\_weight} = \theta_0 + \theta_1 \text{egg\_weight} + \theta_2 \text{egg\_length} + \theta_3 \text{egg\_breadth} + \epsilon$$

注意，对于每个 $i$，参数 $\theta_i$ 是一个固定但不可观测的数值，我们只能对其进行估计。随机误差 $\epsilon$ 同样不可观测，但假定其期望为 0，且在各个鸟蛋之间独立同分布。

假设我们想确定 `egg_weight` 是否会影响雏鸟的 `bird_weight`——也就是说，我们想推断 $\theta_1$ 是否等于 0。

首先，我们定义假设：

* **原假设**：真实参数 $\theta_1$ 为 0；任何变动都源于随机偶然性。
* **备择假设**：真实参数 $\theta_1$ 不为 0。

接下来，我们使用数据拟合一个模型 $\hat{Y} = f_{\hat{\theta}}(x)$ 来近似上述关系。这就从数据中得到了 $\hat{\theta}_1$ 的**观测值**。

```python
from sklearn.linear_model import LinearRegression
import numpy as np

X = eggs[["egg_weight", "egg_length", "egg_breadth"]]
Y = eggs["bird_weight"]

model = LinearRegression()
model.fit(X, Y)

# This gives an array containing the fitted model parameter estimates
thetas = model.coef_

# Put the parameter estimates in a nice table for viewing
display(pl.DataFrame({
  "parameter": ['intercept', 'egg_weight', 'egg_length', 'egg_breadth'],
  "theta_hat": [model.intercept_] + list(model.coef_),
}))

print("MSE", ((Y - model.predict(X)) ** 2).mean())
```

```
             theta_hat
intercept    -4.605670
egg_weight    0.431229
egg_length    0.066570
egg_breadth   0.215914
RMSE 0.04547085380275775
```

我们的单个数据样本给出了 $\hat{\theta}_1=0.431$。为了解如果我们抽取不同的随机样本，这一估计值会如何变化，我们将使用[自助法（bootstrapping）](https://inferentialthinking.com/chapters/13/2/Bootstrap.html?)。复习一下，要构造一个自助样本（bootstrap sample），我们会从已收集的数据中进行满足以下条件的重抽样：

* 与已收集的数据具有相同的样本量
* 采用有放回抽样（这能确保我们不会每次都抽到完全相同的样本！）

我们抽取一个自助样本，用该样本拟合模型，并记录在这个自助样本上得到的 $\hat{\theta}_1$ 结果。然后我们多次重复这一过程，生成 $\hat{\theta}_1$ 的**自助经验分布（bootstrapped empirical distribution）**。这为我们提供了 $\hat{\theta}_1$ 在所有可能样本中的真实分布的大致估计。

```python
# Set a random seed so you generate the same random sample as staff
# In the "real world", we wouldn't do this
import numpy as np
np.random.seed(1337)

# Set the sample size of each bootstrap sample
n = len(eggs)

# Create a list to store all the bootstrapped estimates
estimates = []

# Generate a bootstrap resample from `eggs` and find an estimate for theta_1 using this sample. 
# Repeat 10000 times.
for i in range(10000):
    # draw a bootstrap sample
    bootstrap_resample = eggs.sample(n, with_replacement=True)
    X_bootstrap = bootstrap_resample[["egg_weight", "egg_length", "egg_breadth"]]
    Y_bootstrap = bootstrap_resample["bird_weight"]
    
    # use bootstrapped sample to fit a model
    bootstrap_model = LinearRegression()
    bootstrap_model.fit(X_bootstrap, Y_bootstrap)
    bootstrap_thetas = bootstrap_model.coef_
    
    # record the result for theta_1
    estimates.append(bootstrap_thetas[0])
    
# calculate the 95% confidence interval 
lower = np.percentile(estimates, 2.5, axis=0)
upper = np.percentile(estimates, 97.5, axis=0)
conf_interval = (lower, upper)
conf_interval
```

```
(-0.25864811956848743, 1.1034243854204049)
```

我们通过自助法得到的 $\theta_1$ 的 95% 置信区间为 $[-0.259, 1.103]$。我们立刻就能看到 0 *确实*包含在这个区间内——这意味着我们*不能*得出 $\theta_1$ 非零的结论！更正式地说，在 5% 的阈值下，我们无法拒绝原假设（即 $\theta_1$ 为 0）。

我们可以重复这一过程，为模型的其他参数构建 95% 置信区间。

```python
pl.set_random_seed(1337)

theta_0_estimates = []
theta_1_estimates = []
theta_2_estimates = []
theta_3_estimates = []

for i in range(10000):
    bootstrap_resample = eggs.sample(n, with_replacement=True)
    X_bootstrap = bootstrap_resample[["egg_weight", "egg_length", "egg_breadth"]]
    Y_bootstrap = bootstrap_resample["bird_weight"]
    
    bootstrap_model = LinearRegression()
    bootstrap_model.fit(X_bootstrap, Y_bootstrap)
    bootstrap_theta_0 = bootstrap_model.intercept_
    bootstrap_theta_1, bootstrap_theta_2, bootstrap_theta_3 = bootstrap_model.coef_
    
    theta_0_estimates.append(bootstrap_theta_0)
    theta_1_estimates.append(bootstrap_theta_1)
    theta_2_estimates.append(bootstrap_theta_2)
    theta_3_estimates.append(bootstrap_theta_3)
    
theta_0_lower, theta_0_upper = np.percentile(theta_0_estimates, 2.5), np.percentile(theta_0_estimates, 97.5)
theta_1_lower, theta_1_upper = np.percentile(theta_1_estimates, 2.5), np.percentile(theta_1_estimates, 97.5)
theta_2_lower, theta_2_upper = np.percentile(theta_2_estimates, 2.5), np.percentile(theta_2_estimates, 97.5)
theta_3_lower, theta_3_upper = np.percentile(theta_3_estimates, 2.5), np.percentile(theta_3_estimates, 97.5)

# Make a nice table to view results
pl.DataFrame({"parameter":["theta_0", "theta_1", "theta_2", "theta_3"],
              "lower":[theta_0_lower, theta_1_lower, theta_2_lower, theta_3_lower],
              "upper":[theta_0_upper, theta_1_upper, theta_2_upper, theta_3_upper]})
```

```
             lower     upper
theta_0 -15.278542  5.161473
theta_1  -0.258648  1.103424
theta_2  -0.099138  0.208557
theta_3  -0.257141  0.758155
```

这里有点不对劲。注意，模型中*每一个*参数的 95% 置信区间都包含了 0。按照我们上面概述的解释方式，这意味着我们无法确定*任何*输入变量会对响应变量产生影响！这看起来好像我们的模型无法做出任何预测——然而，我们在上面的自助法实验中拟合出的每一个模型，实际上都能很好地预测 $Y$。

我们该如何解释这一结果呢？回想一下我们最初是如何解释线性模型参数的。我们将每个 $\theta_i$ 视为斜率，即**在保持所有其他变量不变的情况下**，$x_i$ 每增加一个单位，会导致 $Y$ 增加 $\theta_i$。事实证明，最后这个前提假设非常关键。如果模型中的变量彼此之间存在某种关联，那么就可能无法在保持其他变量不变的同时只改变其中某一个变量。这意味着我们的解释框架不再有效！在上面拟合的模型中，我们纳入了 `egg_length`、`egg_breadth` 和 `egg_weight` 作为输入变量。这些变量彼此之间很可能有很强的相关性——`egg_length` 和 `egg_breadth` 较大的蛋，其 `egg_weight` 往往也更重。这意味着这些模型参数无法再被有意义地解释为斜率。

为了支持这一结论，我们可以可视化各特征变量之间的关系。注意特征之间存在很强的正相关关系。

```python
import seaborn as sns
sns.pairplot(eggs[["egg_length", "egg_breadth", "egg_weight", 'bird_weight']].to_pandas());
```

这个问题被称为**共线性（collinearity）**，有时也称**多重共线性（multicollinearity）**。当一个特征可以通过其他特征的线性组合相当准确地预测出来时，就会出现共线性；这种情况通常发生在某个特征与其他特征高度相关时。

为什么共线性会成为问题？它的影响涉及建模过程的多个方面：

* **推断**：在推断任务中，斜率无法被合理解释。
* **模型方差**：如果特征之间相互影响很强，即使采样数据发生微小变化，也可能导致估计出的斜率发生剧烈变化。
* **唯一解**：如果某个特征是其他特征的线性组合，设计矩阵将不是满秩的，从而 $\mathbb{X}^{\top}\mathbb{X}$ 不可逆。这意味着最小二乘法没有唯一解。更多细节请参见课程笔记 12 的[这一部分](https://ds100.org/course-notes/ols/ols.html#uniqueness-of-the-ols-solution)。

核心要点是：我们在为建模选择特征时需要格外谨慎。如果两个特征很可能编码了相似的信息，通常最好只选择其中一个作为输入变量。

#### 更简单的模型

现在让我们考虑一个更具可解释性的模型：我们改为仅使用蛋重来假设真实关系：

$$f_\theta(x) = \theta_0 + \theta_1 \text{egg\_weight} + \epsilon$$

```python
from sklearn.linear_model import LinearRegression
X_int = eggs[["egg_weight"]]
Y_int = eggs["bird_weight"]

model_int = LinearRegression()

model_int.fit(X_int, Y_int)

# This gives an array containing the fitted model parameter estimates
thetas_int = model_int.coef_

# Put the parameter estimates in a nice table for viewing
pl.DataFrame({"parameter":["theta_0", "theta_1"],
              "theta_hat":[model_int.intercept_, thetas_int[0]]})
```

```
         theta_hat
theta_0  -0.058272
theta_1   0.718515
```

```python
import matplotlib.pyplot as plt

# Set a random seed so you generate the same random sample as staff
# In the "real world", we wouldn't do this
pl.set_random_seed(1337)

# Set the sample size of each bootstrap sample
n = len(eggs)

# Create a list to store all the bootstrapped estimates
estimates_int = []

# Generate a bootstrap resample from `eggs` and find an estimate for theta_1 using this sample. 
# Repeat 10000 times.
for i in range(10000):
    bootstrap_resample_int = eggs.sample(n, with_replacement=True)
    X_bootstrap_int = bootstrap_resample_int[["egg_weight"]]
    Y_bootstrap_int = bootstrap_resample_int["bird_weight"]
    
    bootstrap_model_int = LinearRegression()
    bootstrap_model_int.fit(X_bootstrap_int, Y_bootstrap_int)
    bootstrap_thetas_int = bootstrap_model_int.coef_
    
    estimates_int.append(bootstrap_thetas_int[0])

plt.figure(dpi=120)
sns.histplot(estimates_int, stat="density")
plt.xlabel(r"$\hat{\theta}_1$")
plt.title(r"Bootstrapped estimates $\hat{\theta}_1$ Under the Interpretable Model");
```

注意这个可解释模型的表现几乎与我们之前的模型一样好：

```python
import numpy as np
from sklearn.metrics import mean_squared_error

rmse = np.sqrt(mean_squared_error(Y, model.predict(X)))
rmse_int = np.sqrt(mean_squared_error(Y_int, model_int.predict(X_int)))
print(f'RMSE of Original Model: {rmse}')
print(f'RMSE of Interpretable Model: {rmse_int}')
```

```
RMSE of Original Model: 0.04547085380275775
RMSE of Interpretable Model: 0.046493941375556846
```

然而，真实参数 $\theta_{1}$ 的置信区间不再包含 0。

```python
lower_int = np.percentile(estimates_int, 2.5)
upper_int = np.percentile(estimates_int, 97.5)

conf_interval_int = (lower_int, upper_int)
conf_interval_int
```

```
(0.6029335250209633, 0.8208401738546206)
```

事后来看，蛋的重量最能预测新孵化雏鸟的体重，这并不令人意外。

包含高度相关变量的模型会阻碍我们解释这些变量与预测结果之间的关系。

<!-- #### 提醒：假设很重要

请牢记以下几点：
所有推断都假设回归模型成立。

* 如果模型不成立，推断可能无效。
* 如果[自助法的假设](https://inferentialthinking.com/chapters/13/3/Confidence_Intervals.html?highlight=p%20value%20confidence%20interval#care-in-using-the-bootstrap-percentile-method)不成立……
    * 样本量 n 足够大
    * 样本能够代表总体分布（独立同分布抽取、无偏）
    
    ……那么自助法的结果可能无效。
 -->
