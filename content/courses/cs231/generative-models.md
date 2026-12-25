> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自斯坦福 CS231n 官方课程讲义（cs231n.github.io，课程组维护；作者 Andrej Karpathy、Justin Johnson、李飞飞等），由抓取脚本自官方仓库原样获取、未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。网站与讲义 © 斯坦福 CS231n 课程组，MIT 许可；原文见 cs231n.github.io，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。

# 生成式建模

在生成式建模中，我们的目标是学习如何从给定训练数据的同一分布中生成新样本。具体而言，有两个主要目标： 

- 学习 $p_{\text{model}}(x)$，使其近似真实数据分布 $p_{\text{data}}(x)$
- 从 $p_{\text{model}}(x)$ 中采样新的 $x$

前者可以构建为学习给定样本从真实数据分布中抽取的可能性；后者意味着模型应能够生成与训练样本相似但不完全相同的新样本。判断模型是否已学习到训练数据分布的正确底层表示的一种方法，是看训练后的模型所生成新样本的质量。 

这些目标可以表述为密度估计问题。有两种不同的方法： 

- **显式密度估计**：显式定义并求解 $p_{\text{model}}(x)$
- **隐式密度估计**：学习一个能够从 $p_{\text{model}}(x)$ 中采样的模型，而无需显式定义它 

显式方法可能具有挑战性，因为通常很难从高维空间中找到图像似然函数的表达式。在唯一关注的是生成新样本的情况下，隐式方法可能更可取。在这种情况下，我们无需找到密度函数的具体表达式，而可以简单地训练模型直接从数据分布中采样，而无需经历显式建模的过程。 

<img src="https://cs231n.github.io/assets/generative-models/taxonomy.svg" width="946"></img>

生成模型被广泛用于各种计算机视觉任务。例如，它们被用于超分辨率应用，其中模型填充低分辨率输入的细节并生成更高分辨率的图像。它们也被用于着色，其中灰度图像被转换为彩色图像。 

## PixelRNN 和 PixelCNN

PixelRNN 和 PixelCNN [[van den Oord et al., 2016]](https://arxiv.org/abs/1601.06759) 是**完全可见信念网络（FVBN）**的例子，其中数据似然函数 $p(x)$ 在给定图像输入 $x$ 时被显式建模： 

\( p(x) = p(x_1, x_2, \cdots, x_n) \)

其中 $x_1, x_2, \cdots$ 是图像中的每个像素。换句话说，一幅图像的似然（LHS）是图像中每个像素的联合似然（RHS）。然后我们使用链式法则将联合似然分解为一维分布的乘积： 

\( \displaystyle p(x) = \prod_{i=1}^{n} p(x_i \mid x_1, \cdots, x_{i-1}) \)

其中乘积中的每个分布给出在给定所有先前像素时 $i$<sup>th</sup> 像素值的概率。像素排序的选择（因此也决定了“先前”的含义）可能会影响训练和推理中的计算效率。下面是一个排序示例，其中每个像素 $x_i$（红色）都以 $x_i$（蓝色）左侧和上方的所有先前生成的像素为条件： 

<img src="https://cs231n.github.io/assets/generative-models/ordering.svg" width="200"></img>

为了训练模型，我们可以尝试最大化所定义的训练数据似然。

## PixelRNN

上述朴素方法的问题在于，条件分布可能极其复杂。为缓解这一困难，PixelRNN 改为将每个像素的条件分布表示为序列建模问题。它使用 RNN（更具体地说是 LSTM）来建模联合似然函数 $p(x_i \mid x_1, \cdots, x_{i-1})$。其主要思想是，通过 RNN 的隐藏状态来建模一个像素对所有先前像素的依赖关系。然后，将先前预测的像素反馈给网络以获得下一个像素的过程，使我们能够顺序生成图像的所有像素。

<img src="https://cs231n.github.io/assets/generative-models/pixelrnn.svg" width="622.02"></img>

PixelRNN 模型另一个略有不同的做法是，它以对角线方式定义像素顺序。这允许一定程度的并行化，从而使训练和生成稍微快一些。采用这种顺序时，生成过程从左上角开始，然后向下和向右推进，直到生成整幅图像。

<img src="https://cs231n.github.io/assets/generative-models/diagonal.gif" width="200"></img>

## PixelCNN

因为即使采用这种对角线顺序，生成过程在很大程度上仍然是顺序的，所以训练这样的模型代价很高。为了实现进一步的并行化，我们可以不考虑所有先前像素，而只建模对上下文区域内像素的依赖关系。这就产生了 PixelCNN 模型，其中上下文区域由掩码卷积定义。掩码卷积的感受野是围绕中心像素的不完整正方形（深蓝色方块）。这确保每个像素只依赖于该区域内已经生成的像素。论文表明，在具有足够多的掩码卷积层时，有效感受野与直接建模对所有先前像素（所有蓝色方块）依赖关系的像素生成过程相同，就像 PixelRNN 模型那样。

<img src="https://cs231n.github.io/assets/generative-models/pixelcnn.svg" width="508"></img>

由于上下文区域的值可以从训练图像中得知，得益于卷积的并行化，PixelCNN 在训练时更快。然而，生成仍然很慢，因为该过程本质上是顺序的。例如，对于一张 $32 \times 32$ 的图像，模型需要执行 $1024$ 次前向传播才能生成一张图像。

<img src="https://cs231n.github.io/assets/generative-models/pixelcnn_samples.png" width="700"></img>

从 [``CIFAR-10``](https://www.cs.toronto.edu/~kriz/cifar.html)（左）和 [``ImageNet``](https://www.image-net.org/)（右）的生成样本中，我们看到这些模型能够在一定程度上捕捉训练数据的分布，但生成的样本看起来并不像自然图像。后来的模型，如基于流的深度生成模型，能够在训练效率和生成效率之间取得更好的平衡，并生成质量更好的图像。

总之，PixelRNN 和 PixelCNN 模型显式地计算似然，因此相对容易优化。这些模型的主要缺点是顺序生成过程耗时。后续已有一些改进 PixelCNN 性能的工作，从架构改动到训练技巧不等。

## 变分自编码器

我们引入一个新的隐变量 $z$，它允许我们将数据似然分解为条件数据似然关于该隐变量 $z$ 的边缘分布：

\( \displaystyle p_{\theta}(x) = \int p_{\theta}(z) \cdot p_{\theta}(x \mid z) ~dz \)

换句话说，给定隐变量 $z$，图像的所有像素彼此独立。这使得同时生成所有像素成为可能。然而，我们无法直接优化这个似然表达式。相反，我们优化该表达式的一个下界，以近似我们想要执行的优化。 

## 自编码器

从高层次来看，自编码器的目标是从无标签训练数据中学习低维特征表示。自编码器的“编码器”组件旨在将输入数据压缩为低维特征向量 $z$。然后，“解码器”组件对该特征向量进行解码，并将其转换回原始维度空间中的数据。 

<img src="https://cs231n.github.io/assets/generative-models/autoencoder.svg" width="302"></img>

降维步骤的思想是，我们希望特征向量 $z$ 的每一维都能捕捉数据中有意义的变异因素。我们将该特征向量输入解码器网络，并让它学习如何利用某种预定义的逐像素重建损失（L2 是最常见的选择之一）来重建原始输入数据。通过训练自编码器模型，我们希望特征向量 $z$ 最终能够编码关于数据可能变量的最关键信息。 

现在，自编码器提供了一种有效表示数据分布底层结构的方法，而这是生成建模的目标之一。然而，由于我们不知道 $z$ 所在的整个隐空间（并非隐空间中的每个隐特征都能被解码为有意义的图像），我们无法从自编码器中任意生成新图像。 

## 变分自编码器

为了能够从隐空间中进行采样，我们对自编码器模型采用概率方法。假设训练数据 $\big\{x^{(i)}\big\}_{i=1}^{N}$ 由未观测到的隐表示 $z$ 的分布生成。因此，$x$ 服从给定 $z$ 的条件分布；也就是说，$p_{\theta^{\ast}}(x \mid z^{(i)})$。而 $z^{(i)}$ 服从先验分布 $p_{\theta^{\ast}}(z)$。换句话说，我们假设每张图像 $x$ 的生成方式是：首先采样一个新的 $z$，它具有略微不同的变异因素，然后以该选定变量 $z$ 为条件采样图像。 

<img src="https://cs231n.github.io/assets/generative-models/vae_assumptions.svg" width="536"></img>

对于变分自编码器 [[Kingma and Welling, 2014]](https://arxiv.org/abs/1312.6114)，我们希望估计训练数据的先验分布和条件分布的真实参数 $\theta^{\ast}$。我们选择先验 $p_{\theta}(z)$ 为一个简单分布（例如对角/各向同性高斯分布），并使用一个神经网络（称为 **解码器** 网络）将从先验 $pp_{\theta}(z)$ 中采样的隐样本解码为图像的条件分布 $p_{\theta}(x \mid z)$。我们有数据似然：

\(\displaystyle p_{\theta}(x) = \int p_{\theta}(z) \cdot p_{\theta}(x \mid z) ~dz \)

我们注意到，为了训练模型，我们需要计算积分，而这涉及对每一个可能的 $z$ 计算 $p(x \mid z)$。因此，直接优化似然表达式是难以处理的。我们可以使用蒙特卡洛估计技术，但由于密度函数的高维特性，这会产生高方差。如果我们使用贝叶斯法则来看后验分布：

\( p_{\theta}(z \mid x) = \dfrac{p_{\theta}(x \mid z) \cdot p_{\theta}(z)}{p_{\theta}(x)} \)

我们会发现它仍然难以计算，因为 $p_{\theta}(x)$ 出现在分母中。

为了使其易于处理，我们改为学习另一个分布 $q_{\phi}(z \mid x)$，用它近似真实后验分布 $p_{\theta}(z \mid x)$。我们将这个近似分布称为概率 **编码器**，因为给定输入图像时，它会生成一个关于隐特征向量 $z$ 可能取值的分布，而图像可能就是从该分布中采样得到的。这个近似后验分布 $q_{\phi}(z \mid x)$ 使我们能够推导出数据似然的下界。于是我们可以改为优化这个易于处理的下界。变分推断的目标是仅从观测数据中近似未知的后验分布 $p_{\theta}(z \mid x)$。

### 可处理的下界

为了推导可处理的下界，我们从观测样本的对数似然开始：

$$
\begin{aligned}
  \log p_{\theta}(x^{(i)}) &= \mathbb{E}_{z \sim q_{\phi}(z \mid x^{(i)})} \Big[\log p_{\theta}(x^{(i)})\Big] \quad \cdots \small\mathsf{(1)} \\
  &= \mathbb{E}_{z} \bigg[\log \frac{p_{\theta}(x^{(i)} \mid z) \cdot p_{\theta}(z)}{p_{\theta}(z \mid x^{(i)})}\bigg] \quad \cdots \small\mathsf{(2)} \\
  &= \mathbb{E}_{z} \bigg[\log \bigg(\frac{p_{\theta}(x^{(i)} \mid z) \cdot p_{\theta}(z)}{p_{\theta}(z \mid x^{(i)})} \cdot \frac{q_{\phi}(z \mid x^{(i)})}{q_{\phi}(z \mid x^{(i)})}\bigg)\bigg] \quad \cdots \small\mathsf{(3)} \\
  &= \mathbb{E}_{z} \Big[\log p_{\theta}(x^{(i)} \mid z) \Big] - \mathbb{E}_{z} \bigg[\log \frac{q_{\phi}(z \mid x^{(i)})}{p_{\theta}(z)}\bigg] + \mathbb{E}_{z} \bigg[\log \frac{q_{\phi}(z \mid x^{(i)})}{p_{\theta}(z \mid x^{(i)})}\bigg] \quad \cdots \small\mathsf{(4)} \\
  &= \mathbb{E}_{z} \Big[\log p_{\theta}(x^{(i)} \mid z) \Big] - D_{\mathrm{KL}} \Big(q_{\phi}(z \mid x^{(i)}) \parallel p_{\theta}(z)\Big) + D_{\mathrm{KL}} \Big(q_{\phi}(z \mid x^{(i)}) \parallel p_{\theta}(z \mid x^{(i)})\Big) \quad \cdots \small\mathsf{(5)}
\end{aligned}
$$

- 步骤 $\mathrm{(1)}$：真实数据分布独立于估计的后验 $q_{\phi}(z \mid x^{(i)})$；此外，由于 $q_{\phi}(z \mid x^{(i)})$ 由神经网络表示，我们能够从分布 $q_{\phi}$ 中采样。 

- 步骤 $\mathrm{(2)}$：根据贝叶斯法则：

$$
\begin{aligned}
  & p_{\theta}(z \mid x) = \dfrac{p_{\theta}(x \mid z) \cdot p_{\theta}(z)}{p_{\theta}(x)} \\
  \Longrightarrow \quad & p_{\theta}(x) = \dfrac{p_{\theta}(x \mid z) \cdot p_{\theta}(z)}{p_{\theta}(z \mid x)}
\end{aligned}
$$

- 步骤 $\mathrm{(3)}$：将表达式乘以 $1 = \dfrac{q_{\phi}(z \mid x^{(i)})}{q_{\phi}(z \mid x^{(i)})}$

- 步骤 $\mathrm{(4)}$：根据对数性质以及期望的线性性：

$$
\begin{aligned}
  &~ \mathbb{E}_{z} \bigg[\log \bigg(\frac{p_{\theta}(x^{(i)} \mid z) \cdot p_{\theta}(z)}{p_{\theta}(z \mid x^{(i)})} \cdot \frac{q_{\phi}(z \mid x^{(i)})}{q_{\phi}(z \mid x^{(i)})}\bigg)\bigg] \\
  =&~ \mathbb{E}_{z} \bigg[\log \bigg(p_{\theta}(x^{(i)} \mid z) \cdot \frac{p_{\theta}(z)}{q_{\phi}(z \mid x^{(i)})} \cdot \frac{q_{\phi}(z \mid x^{(i)})}{p_{\theta}(z \mid x^{(i)})}\bigg)\bigg] \\
  =&~ \mathbb{E}_{z} \bigg[\log p_{\theta}(x^{(i)} \mid z) + \log \frac{p_{\theta}(z)}{q_{\phi}(z \mid x^{(i)})} + \log \frac{q_{\phi}(z \mid x^{(i)})}{p_{\theta}(z \mid x^{(i)})}\bigg] \\
  =&~ \mathbb{E}_{z} \bigg[\log p_{\theta}(x^{(i)} \mid z) - \log \frac{q_{\phi}(z \mid x^{(i)})}{p_{\theta}(z)} + \log \frac{q_{\phi}(z \mid x^{(i)})}{p_{\theta}(z \mid x^{(i)})}\bigg] \\
  =&~ \mathbb{E}_{z} \bigg[\log p_{\theta}(x^{(i)} \mid z)\bigg] - \mathbb{E}_{z}\bigg[\log \frac{q_{\phi}(z \mid x^{(i)})}{p_{\theta}(z)}\bigg] + \mathbb{E}_{z}\bigg[\log \frac{q_{\phi}(z \mid x^{(i)})}{p_{\theta}(z \mid x^{(i)})}\bigg] \\
\end{aligned}
$$

- 步骤 $\mathrm{(5)}$：根据 [Kullback–Leibler 散度](https://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence) 的定义。KL 散度给出了两个分布之间“距离”的一种度量。 

我们看到第一项 $\mathbb{E}_{z} \Big[\log p_{\theta}(x^{(i)} \mid z) \Big]$ 涉及由解码器网络给出的 $p_{\theta}(x^{(i)} \mid z)$。通过一些技巧，这一项可以通过采样来估计。 

第二项是近似后验与先验（高斯分布）之间的 KL 散度。假设近似后验后验呈具有对角协方差矩阵的高斯形式，则 KL 散度具有解析闭式解。

第三项是近似后验与真实后验之间的 KL 散度。尽管它难以计算，但根据 KL 散度的非负性，我们知道该项非负。

因此，我们得到数据对数似然的一个可处理下界：

\( \log p_{\theta}(x^{(i)}) = \underbrace{\mathbb{E}_{z} \Big[\log p_{\theta}(x^{(i)} \mid z) \Big] - D_{\mathrm{KL}} \Big(q_{\phi}(z \mid x^{(i)}) \parallel p_{\theta}(z)\Big)}_{\mathcal{L}(x^{(i)}; \theta, \phi)} + \underbrace{D_{\mathrm{KL}} \Big(q_{\phi}(z \mid x^{(i)}) \parallel p_{\theta}(z \mid x^{(i)})\Big)}_{\geqslant 0} \)

我们注意到，$\mathcal{L}(x^{(i)}; \theta, \phi)$，也称为**证据下界（ELBO）**，是可微的，因此我们可以应用梯度下降方法来优化该下界。

该下界也可以解释为编码器组件 $D_{\mathrm{KL}} \Big(q_{\phi}(z \mid x^{(i)}) \parallel p_{\theta}(z)\Big)$，其试图使近似后验分布接近先验；以及解码器组件 $\mathbb{E}_{z} \Big[\log p_{\theta}(x^{(i)} \mid z) \Big]$，其关注重建原始输入数据。

### 训练

<img src="https://cs231n.github.io/assets/generative-models/vae_training.svg" width="702"></img>

对于给定输入，我们首先使用编码器网络生成近似后验高斯分布的均值 $\mu_{z \mid x}$ 和方差 $\Sigma_{z \mid x}$。注意这里 $\Sigma_{z \mid x}$ 用向量而不是矩阵表示，因为假设近似后验具有对角协方差矩阵。然后我们可以计算 KL 散度项 $D_{\mathrm{KL}} \Big(q_{\phi}(z \mid x^{(i)}) \parallel p_{\theta}(z)\Big)$ 的梯度，因为它有解析解。

接下来我们计算期望项 $\mathbb{E}_{z} \Big[\log p_{\theta}(x^{(i)} \mid z) \Big]$ 的梯度。由于 $p_{\theta}(x^{(i)} \mid z)$ 由解码器网络表示，我们需要从近似后验 $\mathcal{N}(\mu_{z \mid x}, \Sigma_{z \mid x})$ 中采样 $z$。然而，由于 $z$ 不属于计算图的一部分，我们将无法求出包含采样过程的表达式的梯度。为了解决这个问题，我们执行**重参数化**。具体来说，我们利用高斯分布假设，采样 $\varepsilon \sim \mathcal{N}(0, I)$。然后我们将 $z$ 表示为 $z = \mu_{z \mid x} + \varepsilon \Sigma_{z \mid x}$。这样 $z$ 具有与之前相同的高斯分布；此外，由于 $\varepsilon$ 被视为计算图的输入，并且 $\mu_{z \mid x}$ 和 $\Sigma_{z \mid x}$ 都属于计算图的一部分，采样过程现在变得可微。

最后，我们使用解码器网络生成逐像素条件分布 $p_{\theta}(x \mid z)$。我们现在能够对原始输入执行最大似然。在实践中，通常使用预测图像与实际输入图像之间的 L2 距离。

对于每个输入数据的小批量，我们计算前向传播，然后执行反向传播。

### 推断

<img src="https://cs231n.github.io/assets/generative-models/vae_inference.svg" width="647"></img>

我们从先验分布 $p_{\theta}(z)$（例如高斯分布）中抽取一个样本 $z$，然后将该样本输入训练好的解码器网络以获得条件分布 $p_{\theta}(x \mid z)$。最后，我们从条件分布中采样一张新图像。

### 生成样本

由于我们假设了 $z$ 的对角先验，隐变量的各分量彼此独立。这意味着 $z$ 的不同维度编码了可解释的变化因素。

<img src="https://cs231n.github.io/assets/generative-models/vae_interpretations_mnist.png" height="320"></img>

在使用 $2$ 维隐变量 $z$ 在 [``MNIST``](https://yann.lecun.com/exdb/mnist/) 上训练模型后，我们发现改变 $z$ 的样本会在图像空间中引起可解释的变化。例如，一种可能的解释是 $z_1$ 通过 ``7`` 将数字 ``6`` 变形为 ``9``，而 $z_2$ 与数字的方向有关。

<img src="https://cs231n.github.io/assets/generative-models/vae_interpretations_face.png" height="320"></img>

类似地，我们还发现，在头部姿态数据集上训练模型后，隐变量 $z$ 的维度可以是可解释的。例如，似乎 $z_1$ 编码了微笑程度，而 $z_2$ 编码了头部姿态方向。

<img src="https://cs231n.github.io/assets/generative-models/vae_samples.png" width="750"></img>

从上述在 [``CIFAR-10``](https://www.cs.toronto.edu/~kriz/cifar.html) 上的生成样本（左）和带标签的人脸图像（右）中，我们看到新生成的图像与原始图像相似。然而，这些生成的图像仍然模糊，生成高质量图像仍是一个活跃的研究领域。

## 生成对抗网络（GANs）

我们希望训练一个模型，在不建模任何显式密度函数 $p(x)$ 的情况下直接生成高质量样本。借助 GAN [[Goodfellow et al., 2014]](https://arxiv.org/abs/1406.2661)，我们的目标是训练一个**生成器网络**，学习从易于采样的简单分布（例如随机噪声）到数据所服从的高维训练分布的变换。挑战在于，由于我们不建模任何数据分布，因此没有随机样本 $z$ 到训练图像 $x$ 之间的映射。这意味着我们无法直接用有监督重建损失来训练模型。

为了克服这一挑战，我们认识到一个总体目标：从 $z$ 的隐空间生成的所有图像都应表现出“真实感”。换句话说，所有生成图像都应看起来属于原始训练数据。为了将这个总体目标形式化为学习目标，我们引入另一个**判别器网络**，它学习识别一张图像是否来自训练数据分布。具体来说，判别器网络执行二分类任务：输入图像送入网络，并输出一个标签，指示该输入图像是来自训练数据分布，还是由生成网络产生。

然后，我们可以利用判别器网络的输出计算梯度，并向生成器网络执行反向传播，以逐步改进图像生成过程。随着时间推移，来自判别器的学习信号会告诉生成器如何产生更“逼真”的样本。类似地，随着生成器生成的图像越来越接近真实训练数据，判别器会调整其决策边界，以更好地拟合训练数据分布。判别器实际上学会了在不显式定义数据分布的情况下对其建模。

<img src="https://cs231n.github.io/assets/generative-models/gan.svg" width="553"></img>

总结：

- **判别器网络**：尝试区分真实图像和伪造图像
- **生成器网络**：通过生成看起来真实的图像来欺骗判别器

## 训练 GAN

训练 GAN 可以表述为两人对抗博弈的极小极大优化。假设判别器输出真实图像在 $(0,1)$ 中的似然，目标函数如下：

\( \displaystyle \min_{\theta_g} \max_{\theta_d} \Big\{\mathbb{E}_{x \sim p_{\mathrm{data}}}\big[\log \underbrace{D_{\theta_d}(x)}_{\mathsf{(1)}}\big] + \mathbb{E}_{z \sim p(z)}\big[\log\big(1 - \underbrace{D_{\theta_d}(G_{\theta_g}(z))\big)}_{\mathsf{(2)}}\big]\Big\} \)

- $\mathsf{(1)}$：$D_{\theta_d}(x)$ 是真实数据 $x$ 的判别器输出（分数）
- $\mathsf{(2)}$：$D_{\theta_d}(G_{\theta_g}(z))\big)$ 是生成的假数据 $G(z)$ 的判别器输出（分数）

内层最大化是判别器目标。判别器旨在找到最大化器 $\theta_g$，使得真实数据 $D(x)$ 接近 $1$（真实），而生成的假数据 $D(G(z))$ 接近 $0$（虚假）。

外层最小化是生成器目标。生成器旨在找到最小化器 $\theta_g$，使得生成的假数据 $D(G(z))$ 接近 $1$（真实）。这意味着生成器试图欺骗判别器，使其认为生成的假数据 $D(G(z))$ 是真实的。

朴素地，我们可以通过在**判别器上执行梯度上升**来在最大化和最小化之间交替：

\( \displaystyle \max_{\theta_d} \Big\{\mathbb{E}_{x \sim p_{\mathrm{data}}}\big[\log D_{\theta_d}(x)\big] + \mathbb{E}_{z \sim p(z)}\big[\log \big(1 - D_{\theta_d}(G_{\theta_g}(z))\big)\big]\Big\} \)

以及**在生成器上执行梯度下降**：

\( \displaystyle \min_{\theta_g} \Big\{\mathbb{E}_{z \sim p(z)}\big[\log \big(1 - D_{\theta_d}(G_{\theta_g}(z))\big)\big]\Big\} \)

然而，我们注意到，当一个样本很可能是假的——因此 $D(G(z))$ 很小，生成器目标函数中的表达式 $\log \big(1 - D_{\theta_d}(G_{\theta_g}(z))\big)$ 关于 $D(G(z))$ 的导数很小。这意味着在训练初期，生成器目标函数的梯度很小；也就是说，对参数 $\theta_g$ 的更新很小。相反，当样本已经足够逼真时（$D(G(z))$ 很大），更新会很大（梯度信号很强）。这造成了一种不利局面，因为理想情况下，我们希望当判别器胜过生成器时，生成器能够快速学习。 

<img src="https://cs231n.github.io/assets/generative-models/gan_training.svg" width="498"></img>

为了解决这个问题，我们现在最大化判别器出错的似然，而不是最小化其正确的似然：

\( \displaystyle \max_{\theta_g} \Big\{\mathbb{E}_{z \sim p(z)}\big[\log D_{\theta_d}\big(G_{\theta_g}(z)\big)\big]\Big\} \)

目标函数保持不变，但对于不真实的样本（在判别器看来），生成器会获得更高的梯度信号，从而提升训练性能。 

> **for** 训练迭代次数 **do**：  
> &nbsp;&nbsp; **for** $k$ 步 **do**：  
> &nbsp;&nbsp;&nbsp;&nbsp; - 采样由 $m$ 个噪声样本 $\{z^{(1)}, \cdots, z^{(m)}\}$ 组成的小批量，其来自噪声先验 $p(z)$  
> &nbsp;&nbsp;&nbsp;&nbsp; - 采样由 $m$ 个样本 $\{x^{(1)}, \cdots, x^{(m)}\}$ 组成的小批量，其来自数据生成分布 $p_{\mathrm{data}}(x)$  
> &nbsp;&nbsp;&nbsp;&nbsp; - 通过上升其随机梯度来更新判别器：

> \( \displaystyle \nabla_{\theta_d} \frac{1}{m} \sum_{i=1}^{m} \Big[\log D_{\theta_d}(x^{(i)}) + \log \big(1 - D_{\theta_d}(G_{\theta_g}(z^{(i)}))\big)\Big] \)  
> &nbsp;&nbsp; **end for**  
> &nbsp;&nbsp; - 采样由 $m$ 个样本 $\{x^{(1)}, \cdots, x^{(m)}\}$ 组成的小批量，其来自数据生成分布 $p_{\mathrm{data}}(x)$  
> &nbsp;&nbsp; - 通过沿改进目标函数的随机梯度上升来更新生成器：

> \( \displaystyle \nabla_{\theta_g} \frac{1}{m} \sum_{i=1}^{m} \log D_{\theta_d}(G_{\theta_g}(z^{(i)})) \)   
> **end for**  

这里 $k \geqslant 1$ 是超参数，关于 $k$ 的取值并没有最佳规则。一般来说，GAN 很难训练，后续工作如 Wasserstein GAN [[Arjovsky et al., 2017]](https://arxiv.org/abs/1701.07875) 和 BEGAN [[Berthelot et al., 2017]](https://arxiv.org/abs/1703.10717) 旨在实现更好的训练稳定性。

## 推理

训练完成后，我们使用生成器网络来生成图像。具体来说，我们首先从噪声先验 $p(z)$ 中抽取一个样本 $z$；然后将采样得到的 $z$ 输入生成器网络。网络的输出会给我们一张与训练图像相似的图像。

## 生成样本

<img src="https://cs231n.github.io/assets/generative-models/gan_samples.png" width="900"></img>

从生成的样本中，我们看到 GAN 能够生成高质量的样本，这表明模型并不只是记住了训练数据中的精确图像。从左到右的训练集：[``MNIST``](https://yann.lecun.com/exdb/mnist/)、``Toronto Face Dataset (TFD)``、[``CIFAR-10``](https://www.cs.toronto.edu/~kriz/cifar.html)。高亮列展示了相邻生成样本的最近训练样本。

已有大量后续研究致力于改进 GAN 的样本质量、训练稳定性及其他方面。ICLR 2016 论文 [[Radford et al., 2015]](https://arxiv.org/abs/1511.06434) 提出了深度卷积网络及其他架构特性（深度卷积生成对抗网络，即 DCGAN），以实现更好的图像质量和训练稳定性：

- 将任何池化层替换为带步长的卷积（判别器）和分数步长卷积（生成器）。
- 在生成器和判别器中都使用 batchnorm。
- 移除全连接隐藏层以构建更深的架构。
- 在生成器中除输出层外所有层使用 ReLU 激活，输出层使用 Tanh。
- 在判别器中所有层使用 LeakyReLU 激活。

<img src="https://cs231n.github.io/assets/generative-models/dcgan_examples.png" width="621"></img>

在 [``LSUN``](https://www.yf.io/p/lsun) 卧室数据集上训练的 DCGAN 生成的样本显示出有前景的改进，因为该模型能够生成高分辨率和高质量的图像，而不会记忆（过拟合）训练样本。 

与 VAE 类似，我们也能够在隐空间中找到结构，并在隐空间中对随机点进行有意义的插值。这意味着我们观察到沿流形的任意方向，图像生成都发生平滑的语义变化，这表明模型学到了相关的表示（而不是记忆）。 

<img src="https://cs231n.github.io/assets/generative-models/dcgan_transitions.png" width="621"></img>

上图展示了隐空间中一系列 $9$ 个随机点之间的平滑过渡。插值中的每张图像都相当像一间卧室。例如，第 $6$<sup>th</sup> 行中的生成样本展示了从没有窗户的房间到有大窗户的房间的过渡；在第 $10$<sup>th</sup> 中，一个类似电视的物体变形为窗户。 

此外，我们还可以在隐空间中对 $z$ 向量执行算术运算。通过对三个不同视觉概念的示例生成样本的 $z$ 向量取平均，我们看到一致且稳定的生成结果，其在语义上遵循该算术运算。 

<img src="https://cs231n.github.io/assets/generative-models/dcgan_interpretations_latent_1.png" width="649"></img>

<img src="https://cs231n.github.io/assets/generative-models/dcgan_interpretations_latent_2.png" width="649"></img>

对均值向量执行算术运算，得到的向量输入生成器，以生成右侧的中心样本。中心周围的其余样本是通过向该向量添加 $[-0.25, 0.25]$ 中的均匀噪声生成的。 

<img src="https://cs231n.github.io/assets/generative-models/dcgan_interpretations_image_1.png" width="399"></img>

<img src="https://cs231n.github.io/assets/generative-models/dcgan_interpretations_image_2.png" width="399"></img>

我们注意到，在图像空间中逐像素执行相同的算术运算并不会表现出类似的行为，因为由于未对齐，它只会产生噪声重叠。因此，模型学到的潜在表示以及相关的向量算术有潜力紧凑地建模复杂图像分布的条件生成过程。

## 其他变体

- 新的损失函数（LSGAN）：[Mao et al., Least Squares Generative Adversarial Networks, 2016](https://arxiv.org/abs/1611.04076)
- 新的训练方法：
    - Wasserstein GAN：[Arjovsky et al., Wasserstein GAN, 2017](https://arxiv.org/abs/1701.07875)
    - Improved Wasserstein GAN：[Gulrajani et al., Improved Training of Wasserstein GANs, 2017](https://arxiv.org/abs/1704.00028)
    - Progressive GAN：[Karras et al., Progressive Growing of GANs for Improved Quality, Stability, and Variation, 2017](https://arxiv.org/abs/1710.10196)
- 源域到目标域迁移（CycleGAN）：[Zhu et al., Unpaired Image-to-Image Translation using Cycle-Consistent Adversarial Networks, 2017](https://arxiv.org/abs/1703.10593)
- 文本到图像合成：[Reed et al., Generative Adversarial Text to Image Synthesis, 2016](https://arxiv.org/abs/1605.05396)
- 图像到图像翻译（Pix2pix）：[Isola et al., Image-to-Image Translation with Conditional Adversarial Networks, 2016](https://arxiv.org/abs/1611.07004)
- 高分辨率与高质量生成（BigGAN）：[Brock et al., Large Scale GAN Training for High Fidelity Natural Image Synthesis, 2018](https://arxiv.org/abs/1809.11096)
- 场景图到 GANs：[Johnson et al., Image Generation from Scene Graphs, 2018](https://arxiv.org/abs/1804.01622)
- 生成模型基准：[Zhou, Gordon, Krishna et al., HYPE: Human eYe Perceptual Evaluations, 2019](https://arxiv.org/abs/1904.01121)
- 还有更多：["the GAN zoo"](https://github.com/hindupuravinash/the-gan-zoo)