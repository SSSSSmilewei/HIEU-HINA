> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **笔记 — 学习成果**
> * 理解为什么样本统计量是真实总体参数的估计量
> * 理解模型复杂度对偏差与方差权衡的影响
> * 推导偏差-方差分解，并区分模型风险、观测方差（噪声）、模型方差和模型偏差

上一次，我们介绍了随机变量的想法：样本的数值函数。我们上次讲座的大部分工作都是为了建立概率和统计方面的背景。现在我们已经确立了一些关键思想，我们正处于将所学应用于原始目标——理解样本随机性如何影响模型设计过程——的好位置。

在本讲座中，我们将更深入地探讨将模型拟合到样本的想法。我们将探索如何用随机变量重新表达我们的建模过程，并利用这种新理解来指导模型复杂度。

## Brief Recap

* 设 $X$ 是一个具有分布 $P(X=x)$ 的随机变量。
    * $\mathbb{E}[X] = \sum_{x} x P(X=x)$
    * $\text{Var}(X) = \mathbb{E}[(X-\mathbb{E}[X])^2] = \mathbb{E}[X^2] - (\mathbb{E}[X])^2$
* 设 $a$ 和 $b$ 是标量值。
    * $\mathbb{E}[aX+b] = a\mathbb{E}[X] + b$
    * $\text{Var}(aX+b) = a^2 \text{Var}(X)$
* 设 $Y$ 是另一个随机变量。
    * $\mathbb{E}[X+Y] = \mathbb{E}[X] + \mathbb{E}[Y]$
    * $\text{Var}(X + Y) = \text{Var}(X) + \text{Var}(Y) + 2\text{Cov}(X,Y)$

注意，如果 $X$ 和 $Y$ 是独立的，那么 $\text{Cov}(X,Y)$ 将等于 0。

还有一个我们应该注意的期望的更重要性质。设 $X$ 和 $Y$ 是**独立**随机变量：

$$ \mathbb{E}[XY] = \mathbb{E}[X]\mathbb{E}[Y] $$

> **tip — Proof**
> $$\begin{align}
>    \mathbb{E}[XY] &= \sum_x\sum_y xy\ P(X=x, Y=y) &\text{Definition} \\
>    &= \sum_x\sum_y xy\ P(X=x)P(Y=y) &\text{Independence}\\
>    &= \sum_x xP(X=x) \sum_y y P(Y=y) &\text{Algebra}\\
>    &= \left(\sum_x xP(X=x)\right) \left(\sum_y y P(Y=y)\right) &\text{Algebra}\\
>    &= \mathbb{E}[X]\mathbb{E}[Y] &\text{Definition}
> \end{align}$$

## Data-Generating Processes (DGP)

### Sample Statistics

今天，我们已经广泛讨论了总体；如果我们知道随机变量的分布，我们可以可靠地计算期望、方差、随机变量的函数等等。
请注意：

* 总体的分布描述了随机变量在所有感兴趣个体中如何表现。
* 样本的分布描述了随机变量在总体中的特定样本中如何表现。 

然而，在数据科学中，我们通常无法获得整个总体，因此不知道它的分布。因此，我们需要收集样本并使用其分布来估计或推断总体特性。在这种情况下，我们可以从总体中抽取多个大小为 $n$ 的样本（一种简单的方法是使用 `df.sample(n, replace=True)`），并计算每个样本的均值。在抽样时，我们做出（大）假设，即我们从总体中以均匀随机方式（替换）抽样；我们的样本中的每个观测值都是从总体分布中独立同分布抽取的随机变量。请记住，由于我们的样本均值取决于我们随机抽取的样本，所以它是随机变量！另一方面，我们的总体均值只是一个数字（固定值）。

### Sample Mean Properties

考虑从具有均值 $\mu$ 和标准差 $\sigma$ 的总体中独立同分布地抽取的样本 $X_1, X_2, ..., X_n$。
我们将**样本均值**定义为 $$\bar{X}_n = \frac{1}{n} \sum_{i=1}^n X_i$$

样本均值的期望由以下公式给出：

$$\begin{align} 
    \mathbb{E}[\bar{X}_n] &= \frac{1}{n} \sum_{i=1}^n \mathbb{E}[X_i] \\
    &= \frac{1}{n} (n \mu) \\
    &= \mu 
\end{align}$$

方差由以下公式给出：

$$\begin{align} 
    \text{Var}(\bar{X}_n) &= \frac{1}{n^2} \text{Var}( \sum_{i=1}^n X_i) \\
    &=  \frac{1}{n^2} \left( \sum_{i=1}^n \text{Var}(X_i) \right) \\
    &=  \frac{1}{n^2} (n \sigma^2) = \frac{\sigma^2}{n}
\end{align}$$

标准差为：

$$ \text{SD}(\bar{X}_n) = \frac{\sigma}{\sqrt{n}} $$

$\bar{X}_n$ 在极限下服从**正态分布**，由**中心极限定理**（CLT）给出。

### Central Limit Theorem

在 [Data 8](https://inferentialthinking.com/chapters/14/4/Central_Limit_Theorem.html?) 和上一次讲座中，你遇到了 **中心极限定理（CLT）**。
这是一个强大的定理，用于从一组较小的样本估计总体均值$\mu$和标准差$\sigma$的分布。CLT告诉我们，如果一个i.i.d.样本大小为$n$较大，则**样本均值**的概率分布大致为正态分布，其均值为$\mu$且标准差为$\frac{\sigma}{\sqrt{n}}$。更一般地，任何提供统计量粗略分布且**不需要总体分布**的定理对数据科学家来说都是有价值的！这是因为我们很少知道很多关于总体的信息。

> **image — images/clt.png**
> :alt: Illustration of the central limit theorem
> :width: 400

重要的是，CLT假设我们在样本中的每个观测值都是从总体的分布中i.i.d.抽取的。此外，CLT仅在$n$为“较大”时准确，但什么是“较大”的样本量取决于具体分布。如果总体高度对称且单峰，我们可能只需$n=20$个样本；如果总体非常偏斜，我们需要更大的$n$个样本。如果有疑问，你可以对样本均值进行自助法抽样，看看自助分布是否呈钟形。像Data 140这样的课程会非常详细地研究这个想法。

对于更深入的演示，请查看[onlinestatbook](https://onlinestatbook.com/stat_sim/sampling_dist/)。

## Estimation

在课程的这个时候，我们已经花了大量时间处理模型。当几周前我们首次引入建模的想法时，我们是在**预测**的背景下进行的：使用模型对未见数据进行*准确预测*。我们可能还构建模型的另一个原因是更好地理解我们周围复杂现象的**推断**。推断是使用模型推断特征和响应变量之间真实底层关系的任务。例如，如果我们正在处理一套住房数据，*预测*可能会问：给定房屋的属性，它值多少钱？*推断*可能会问：拥有本地公园对房屋价值的影响有多大？

推断的一个主要目标是仅根据随机样本得出关于数据全总体的结论。为此，我们的目标是估计**参数**的值，参数是总体的数值函数（例如总体均值$\mu$）。我们使用收集的样本构建**统计量**，统计量是随机样本的数值函数（例如样本均值$\bar{X}_n$）。思考“p”代表“参数”和“population”，“s”代表“sample”和“statistic”会很有帮助。

由于样本代表总体的*随机*子集，我们生成的任何统计量都可能偏离真实的总体参数，它*本来可能不同*。我们说样本统计量是真实总体参数的**估计量**。符号上，总体参数通常称为$\theta$，而其估计量表示为$\hat{\theta}$。

为了解决我们的推断问题，我们的目标是构建能准确估计总体参数值的估计量。我们通过回答三个问题来评估估计量的“好”程度：

* 我们的答案与参数有多接近？ **(风险 / MSE)**
  $$ MSE(\hat{\theta}) = E[(\hat{\theta} - \theta)^2]$$
* 平均而言，我们是否为参数得到了正确的答案？ **(偏差)** 
  $$\text{Bias}(\hat{\theta}) = E[\hat{\theta} - \theta] = E[\hat{\theta}] - \theta$$
* 答案的变异性如何？ **(方差)**
  $$Var(\hat{\theta}) = E[(\hat{\theta} - E[\hat{\theta}])^2] $$

如果一个估计量的 $\hat{\theta}$ 偏差为 **零**，则它被称为 **无偏估计量**。例如，样本均值对于总体均值是无偏的。

偏差和方差之间的这种关系可以用射箭的类比来展示。想象靶心的中心是 $\theta$，每支箭对应一个单独的参数估计 $\hat{\theta}$。

> **image — images/bias_v_variance.png**
> :width: 600
> :alt: Graphic showing four different targets with high/low bias and high/low variance.

理想情况下，我们希望估计量具有低偏差和低方差，但如何用数学方法量化这一点？有关更多细节，请参阅 [偏差-方差权衡](#sec-bias-variance-tradeoff)。

### Prediction as a Data-Generating Process

现在我们已经确立了估计量的概念，让我们看看如何将这一学习应用于建模过程。为此，我们需要用随机变量的语言来正式化我们的数据收集和模型。

假设我们正在处理一个输入变量 $x$，和一个响应变量 $Y$。我们假设 $Y$ 和 $x$ 通过某种关系 $f$ 相链接；换句话说， $Y = f(x)$ 其中 $f$ 代表某种“普遍真理”或“自然法则”，它定义了 $x$ 和 $Y$ 之间的**真实底层关系**。在下图中， $f$ 用红色线条表示。

然而，作为数据科学家，我们没有直接“看到”底层关系 $f$ 的方法。我们所能做的就是收集现实世界中的观测数据来尝试理解这种关系。不幸的是，数据收集过程总是会有一些固有的误差（想想你在科学实验中进行测量时可能遇到的随机性）。我们说每个观测都带有一些**随机误差或噪声**项 $\epsilon$（读作“epsilon”）。这个误差被假定为具有期望 $\mathbb{E}(\epsilon)=0$、方差 $\text{Var}(\epsilon) = \sigma^2$ 的随机变量，并且在观测中独立同分布（i.i.d.）。这个随机噪声的存在意味着我们的观测 $Y(x)$ 是*随机变量*，其中 $Y = f(x) + \epsilon$ 是数据生成过程。这在我们的图上可以看出，因为点并不完全与真实底层关系对齐，残差是噪声 $\epsilon$。

> **image — images/data.png**
> :alt: Two graphs are shown. On the left is the underlying data generation process with g shown in addition to the datapoints. On the right is what we see with only the datapoints shown.
> :width: 700

我们只能观察到我们的**独立同分布随机样本数据**，由上面的蓝色点表示。从这个样本中，我们想要估计真实关系 $f$。我们通过在数据上**训练**一个模型来获得我们的最优 $\hat{\theta}$，

$$ {\hat{\theta}} = \text{arg}\underset{\theta}{\text{min}}\  \left(\frac{1}{n} \sum_{i=1}^n \textbf{Loss}(Y_i, f_{\theta}(X_i))\right) + \lambda\ \textbf{Regularizer}(\theta)$$

并在给定的 $x$ 位置 **预测** $Y$ 的值，

$$ \hat{Y}(x) = \hat{f}(x)$$

其中模型 $\hat{Y}(x)$ 可以用来估计 $f$。我们的预测误差是：

$$ (Y-\hat{Y}(x))^2$$

这里，$X_i$、$Y_i$、$\hat{\theta}$ 和 $\hat{Y}(x)$ 是随机变量。下面的例子预测模型 $\hat{Y}(x)$ 显示如下。

$$\text{True relationship: } f(x)$$

$$\text{Observed relationship: }Y = f(x) + \epsilon$$

$$\text{Prediction: }\hat{Y}(x) = \hat{f}(x)$$

> **image — images/y_hat.png**
> :alt: Two graphs are shown. On the left is a graph of the datapoints titled 'What we see.' On the right is 'A model we may fit, y hat' where the datapoints are shown in addition to a curve labeled y hat. 
> :width: 600

在构建模型时，还需要注意我们选择的特征也会显著影响我们的估计。在下面的图中，您可以看到不同模型（绿色和紫色）如何导致不同的估计。

> **image — images/y_hat2.png**
> :alt: Two different y hat curves are shown in addition to the datapoints
> :width: 400

总体而言，我们基于（x，y）对的**样本**拟合（训练）一个模型，我们的模型**估计**真实关系$Y=f(x)+\epsilon$，在每个$x$处，我们对$Y$的**预测**是$\hat{Y}(x) = \hat{f}(x)$。

<!-- #### Estimating a Linear Relationship
If we assume that the true relationship $f$ is linear, we can express the response as $Y = f_{\theta}(x)$, where our true relationship is modeled by 

$$Y = f(x) + \epsilon$$

$$ f_{\theta}(x) = Y = \theta_0 + \sum_{j=1}^p \theta_j x_j + \epsilon$$

> **warning — Which expressions are random?**
> In our two equations above, the true relationship $f(x) = \theta_0 + \sum_{j=1}^p \theta_j x_j$ is not random, but $\epsilon$ is random. Hence, $Y = f_{\theta}(x)$ is also random. 

This true relationship has true, unobservable parameters $\theta$, and it has random noise $\epsilon$, so we can never observe the true relationship. Instead, the next best thing we can do is obtain a sample $\Bbb{X}$, $\Bbb{Y}$ of $n$ observed relationships, $(x, Y)$ and use it to train a model and obtain an estimate of $\hat{\theta}$

$$\hat{Y}(x) = \hat{f}(x) = \hat{\theta_0} + \sum_{j=1}^p \hat{\theta_j} x_j$$

> **warning — Which expressions are random?**
> In our estimating equation above, our sample $\Bbb{X}$, $\Bbb{Y}$ are random (often due to human error). Hence, the estimates we calculate from our samples $\hat{\theta}$ are also random, so our predictor $\hat{Y}(x)$ is also random. 

Now taking a look at our original equations, we can see that they both have differing sources of randomness. For our observed relationship, $Y = f(x) + \epsilon$, $\epsilon$ represents errors which occur during or after the observation or measurement process. For the estimation model, the data we have is a random sample collected from the population, which was constructed from decisions made before the measurement process. -->

### Model Complexity

模型的偏差和方差（在下一节中详细介绍）主要由其*复杂性*决定。

* 如果一个模型具有**低复杂性**，则很可能具有*高偏差*和*低方差*。

> **image — images/model_simple.gif**
> :alt: Two low complexity models are shown in this gif.
> :width: 600
> :height: 400

* 如果一个模型具有**高复杂性**，则很可能具有*低偏差*和*高方差*。

> **image — images/model_complex.gif**
> :alt: Two high complexity models are shown in this gif. The exact curves differ at various points.
> :width: 600
> :height: 400

## Bias-Variance Tradeoff

回想我们在上一节中从该模型生成的数据和模型:

$$\text{True relationship: } f(x)$$

$$\text{Observed relationship: }Y = f(x) + \epsilon$$

$$\text{Prediction: }\hat{Y}(x) = \hat{f}(x)$$

就像估计量一样，我们可以通过考虑在不同训练数据集（即平行采样宇宙）上的表现来评估**模型质量**:

* **模型偏差**：我们的拟合模型与$f$的接近程度如何，平均而言？

\begin{align*}
\text{Bias}(\hat{f}(x)) = \mathbb{E}[\hat{f}(x)] - f(x)
\end{align*}

* **模型方差**：我们的拟合模型在随机样本中变化的程度如何？

\begin{align*}
\text{Var}(\hat{f}(x)) = \mathbb{E}[(\hat{f}(x)- \mathbb{E}[\hat{f}(x)])^2]
\end{align*}

* **模型风险（均方误差）**：我们的模型预测与实际结果之间的典型平方误差是多少？

\begin{align*}
\mathbb{E}[(Y - \hat{Y})^2]
\end{align*}

### Decomposition of the Model Risk

**目标：计算 $\mathbb{E}[(Y - \hat{Y})^2]$**

\begin{align*}
\text{Var}(Y - \hat{Y}) & = \mathbb{E}[ (Y - \hat{Y})^2 ] - \left( \mathbb{E}[ Y - \hat{Y} ] \right)^2 \\
 \mathbb{E}[ (Y - \hat{Y})^2 ] & = \text{Var}(Y - \hat{Y}) + \left( \mathbb{E}[ Y - \hat{Y} ] \right) ^2\\
 \end{align*}

> **note — )$**
>
> \begin{align*}
> \text{Var}(Y - \hat{Y}) & = \text{Var} \left( f(\vec{X}) + \epsilon - \hat{f}(\vec{X}) \right) \\
> & = \text{Var} \left(\epsilon - \hat{f}(\vec{X}) \right) \\
> & = \text{Var} (\epsilon) + \text{Var} \left(\hat{f}(\vec{X}) \right) \\
> & = \sigma^2 + \text{Var} \left(\hat{f}(\vec{X}) \right)
> \end{align*}

> **note — ])^2$**
>
> \begin{align*}
> (\mathbb{E}[Y - \hat{Y}])^2 &= (\mathbb{E}[Y] - \mathbb{E}[\hat{Y}])^2\\
> &= (\mathbb{E}[f(\vec{X}) + \epsilon] - \mathbb{E}[\hat{f}(\vec{X})])^2\\
> &= (\mathbb{E}[f(\vec{X})] + \mathbb{E}[\epsilon] - \mathbb{E}[\hat{f}(\vec{X})])^2\\
> &= (f(X) + 0 - \mathbb{E}[\hat{f}(\vec{X})])^2\\
> &= \text{Bias}(\hat{f}(\vec{X}))^2
> \end{align*}

因此，我们得到：

\begin{align*}
\mathbb{E}[(Y - \hat{Y})^2] &= \sigma ^ 2 + \text{Var}(\hat{f}(\vec{X})) + \text{Bias}(\hat{f}(\vec{X}))^2
\end{align*}

### The Bias-Variance Decomposition

在前一节中，我们推导出了以下内容：

\begin{align*}
\mathbb{E}[(Y - \hat{Y})^2] &= \sigma ^ 2 + \text{Var}(\hat{f}(\vec{X})) + \text{Bias}(\hat{f}(\vec{X}))^2
\end{align*}

上述方程可以解释为：

\begin{align*}
\text{Model Risk} = \text{Irreducible error} + \text{Model Variance} + (\text{Model Bias})^2
\end{align*}

* **不可约误差 / 观测方差 / 噪声** 无法通过建模来解决。
* **偏差-方差权衡**：
  * 要降低模型偏差，我们需要 *提高模型复杂度*。结果是，模型将具有 *更高的模型方差*。
  * 要降低模型方差，我们需要 *降低模型复杂度*。模型可能对样本数据 **欠拟合**，并且可能具有 *更高的模型偏差*。

> **image — images/bvt_old.png**
> :width: 600
> :alt: Plot showing a conceptual understanding of the bias variance tradeoff. Model complexity (e.g. number of features) is on the x-axis and Error/Variance is on the y axis. As you increase model complexity,  variance increases and training error decreases. Above the curves that represent Variance and (model bias)^2, third and fourth curves labeled Validation Error and Test Error exist in U-shapes. The chosen complexity level is represented by a dashed vertical line that intersections with the variance and training error curves a little to the left of where they intersect with each other. Overfitting is to the right of the chosen complexity level and underfitting is to the left of the chosen complexity level

> **image — images/bvt.png**
> :width: 600
> :alt: Plot showing a conceptual understanding of the bias variance tradeoff. Model complexity (e.g. number of features) is on the x-axis and Model Risk is on the y axis. As you increase model complexity, model variance increases and (model bias)^2 decreases. Above the curves that represent Variance and (model bias)^2, a third curve labeled Test Error exists in a U-shape. The optimal value is represented by a dashed vertical line that intersections with the variance and (model bias)^2 curves where they intersect with each other. Observation variance is the difference between the test error and the variance.

**高方差**对应**过拟合**。

* 你的模型可能过于复杂
* 你可以减少参数的数量，或者正则化

**高偏差**对应**欠拟合**

* 你的模型可能过于简单，无法捕捉数据中的复杂性
* 你可能已经过度正则化 $\rightarrow$ 正则化使我们倾向于恒定模型，以换取降低方差！

**不可约误差**

* 对于固定的数据集，你无能为力。这就是为什么它被称为不可约！
