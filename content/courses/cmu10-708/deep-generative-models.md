# 深度生成模型与概率视角

> 本页整理翻译自 CMU 10-708 官方讲义笔记（Spring 2019 Lecture 17《Deep Generative Models (Part 1)》与 Lecture 18《Deep Generative Models (Part 2)》，© CMU 10-708 课程组与 SAILING Lab，仅限学习交流使用）。中文翻译由海纳协会机器辅助完成、经人工修订，技术名词、公式与代码和原文逐段对应，如有出入以英文原文为准。本翻译是非官方译文，仅供本校师生内部非商业学习交流使用。

## 深度学习与图模型的联系

GAN 和 VAE 常被看作过去十年深度学习里最激动人心的进展；官方笔记开宗明义：数学上它们并不复杂。更深一层的主张是：深度学习几乎每一块都与几十年前的统计机器学习方法有深层联系——把单层受限玻尔兹曼机（RBM）的计算图不断加深，就得到深度神经网络；把神经网络加宽到极限，极限对象是高斯过程。深度生成模型（deep generative model, DGM）定义一组变量上的概率分布，「深度」指多层隐变量——所以它首先就是一个图模型，本课程前半程的全部语言（隐变量、条件分布、配分函数、推断与学习）原样适用。能量视角是贯穿本讲的翻译词典：无向图模型把分布写成 $p(x) \propto \exp(-E(x))$（Ising、RBM 皆如此），RBM 正是深度信念网络的构件；后面每一种新模型，都可以读成「如何处理能量/似然、如何采样、如何绕开配分函数」的一种新回答。

官方笔记先盘点 DGM 的早期形态。层级贝叶斯模型一支：Sigmoid 信念网络（sigmoid belief network，Neal 1992）——上层经由 sigmoid 条件分布为下层供参，下层是参数由 sigmoid 给出的伯努利变量。神经网络模型一支：Helmholtz 机（Helmholtz machine，Dayan 1995）——其生成模型本身是多层有向图模型（如多层 sigmoid 信念网络），特别之处在学法：大图模型的推断通常两段式（EM 先近似隐变量再重估参数；变分推断先引入近似后验、插补隐变量、再做 M 步），Helmholtz 机则单独学一个推断模型 $q$、用 $q$ 插补隐变量——所以它是另一种推断/学习方法（与 MCMC 平行），而不是另一种模型。

同一支里还有可预测性最小化（predictability minimization，Schmidhuber 1996）：理想情况下隐变量应相互独立；量化「不独立」的办法是让一部分变量去预测另一部分，而被预测方朝着「不可预测」对抗——Schmidhuber 认为 GAN 的思想与此并无二致，都是「能否如实分辨真假来源」的博弈。官方笔记顺带立了块牌子：到这一步「模型」一词已不严谨——同一模型配上不同技术，做出来的东西完全不同。训练框架上，DGM 的学习被装进本课程的 EM 式框架（官方笔记列了三条路）：采样/数据增强——按块交替插补隐变量；变分推断——引入 $q_\phi(z \mid x)$ 交替最大化下界；Wake-Sleep——变分推断对真损失做一次松弛，Wake-Sleep 再做一次，两个损失各自最小化，最终收敛到哪并没有保证，是「程序」多于「算法」。

## 复兴谱系与术语对照

复兴期模型清单（官方笔记）：RBM 作为深度概率模型的构件；深度信念网络（DBN，Hinton 2006）——有向与无向混血的图模型，推断因 explaining away 而棘手；深度玻尔兹曼机（DBM）——全无向模型；再往后是变分自编码器（VAE）及其先行者 NVIL、生成对抗网络（GAN）、生成矩匹配网络（GMMN）与自回归神经网络。文献里同一概念帽子满天飞，官方笔记专门给了对照表，把新旧文献接起来：

| 概念 | 文献别名 | 参数化为神经网络时 |
| --- | --- | --- |
| 推断模型 $q_\phi(z \mid x)$：近似后验 | 变分近似、识别模型（recognition model） | 推断网络、（概率）编码器 |
| 生成模型 $p_\theta$：先验加条件（似然模型） | 数据似然模型 | 生成网络、生成器、（概率）解码器 |

编码器与解码器天然成对：编码对应「可见到隐」，解码对应「隐到可见」。

## 变分推断回顾：ELBO 重返

推断模型 $q_\phi(z \mid x)$ 近似的后验由优化定义：定义并最大化对数似然的下界（推导逐字保真于官方笔记）：

$$
\log p(x) = \mathrm{KL}\!\left(q_\phi(z \mid x)\,\|\,p_\theta(z \mid x)\right) + \int_z q_\phi(z \mid x)\,\log\frac{p_\theta(x, z)}{q_\phi(z \mid x)}\,dz \;\geq\; \int_z q_\phi(z \mid x)\,\log\frac{p_\theta(x, z)}{q_\phi(z \mid x)}\,dz \;:=\; \mathcal{L}(\theta, \phi; x)
$$

等价地，最小化自由能 $F(\theta, \phi; x) = -\log p(x) + \mathrm{KL}(q_\phi(z \mid x)\,\|\,p_\theta(z \mid x))$；近似等于真后验时 KL 项消失。用 EM 求解：E 步固定 $\theta$ 对 $\phi$ 最大化 $\mathcal{L}$（有闭式时 $q_\phi^*(z \mid x) \propto \exp[\log p_\theta(x, z)]$），M 步固定 $\phi$ 对 $\theta$ 最大化 $\mathcal{L}$。官方笔记的判词：复杂设定下变分推断在数值与代数上仍然困难，Wake-Sleep、VAE、GAN 都是它的松弛或代理。

二值玩具算例（全部数字 Python 实算）：$z \in \{0, 1\}$，先验 $p(z) = (0.3,\, 0.7)$，似然 $p(x \mid z) = (0.2,\, 0.6)$，近似后验取 $q(z) = (0.5,\, 0.5)$。则证据 $p(x) = 0.3 \times 0.2 + 0.7 \times 0.6 = 0.48$，$\log p(x) = -0.7340$，真后验 $p(z \mid x) = (0.06,\, 0.42)/0.48 = (0.125,\, 0.875)$。ELBO $= \sum_z q(z)\,\log\frac{p(x, z)}{q(z)} = 0.5\log\frac{0.06}{0.5} + 0.5\log\frac{0.42}{0.5} = -1.1473$；与对数证据的差 $= \mathrm{KL}(q\,\|\,p(z \mid x)) = 0.4133$，验证 $\mathcal{L} + \mathrm{KL} = \log p(x)$：$-1.1473 + 0.4133 = -0.7340$。把 $q$ 从 $(0.5, 0.5)$ 挪向真后验，ELBO 抬升、KL 收缩——E 步的全部工作写在这一行里。

## Wake-Sleep 算法

变分推断对真损失做一次松弛，Wake-Sleep 再做一次。醒相（wake phase）对应变分 M 步：固定 $\phi$，最小化自由能中对 $\theta$ 的部分，等价于最大化数据似然

$$
\max_{\theta}\;\mathbb{E}_{q_\phi(z \mid x)}\!\left[\log p_\theta(x \mid z)\right]
$$

做法：用 $q_\phi$ 自底向上推断出隐变量样本，把它们当目标去更新生成模型 $p_\theta$；叫「醒」是因为条件在真实观测 $x$ 上采样。睡相（sleep phase）对应变分 E 步：要更新的是 $\phi$，麻烦立刻出现——参数在期望号下面，而且 $\log p_\theta$ 尺度任意，模型在 $\theta$ 上犯的错经对数放大成大方差梯度，更新不稳。Wake-Sleep 的招数是反转 KL 方向：把自由能写成 $F(\theta, \phi; x) = -\log p(x) + \mathrm{KL}(p_\theta(z \mid x)\,\|\,q_\phi(z \mid x))$，于是改为最大化

$$
\max_{\phi}\;\mathbb{E}_{p_\theta(z, x)}\!\left[\log q_\phi(z \mid x)\right]
$$

做法倒过来：从生成模型自顶向下「做梦」造样本，当目标去更新推断模型。代价写在合同里：反转 KL 没有理论保证，Wake-Sleep 是启发式算法，不保证收敛。对照记忆：变分推断 = 一次松弛 + 单一目标交替优化；Wake-Sleep = 两次松弛 + 两个不同目标。

## 变分自编码器：重参数化技巧

VAE 和 Wake-Sleep 解的是同一个 ELBO，差别在处理推断模型的方式：Wake-Sleep 换损失（KL 反转），VAE 换采样——重参数化技巧（reparameterization trick）把随机性从参数的路径里挪走，从源头压低梯度方差。官方笔记把它定位成「不是新模型，而是一种推断算法」：约束推断模型使问题易解，仍在解同一个似然下界。其他降方差路线是控制变元（control variates），如 NVIL 与 Paisley 等的随机搜索式变分推断。

重参数化：假设隐变量是「输入的确定性变换再加噪声」——

$$
z = g_\phi(x, \epsilon), \qquad \epsilon \sim p(\epsilon)
$$

$\epsilon$ 与参数无关（高斯场合即 $z = \mu_\phi(x) + \sigma_\phi(x) \odot \epsilon$）。于是 $\mathbb{E}_{q_\phi(z \mid x)}[h(z)] = \mathbb{E}_{p(\epsilon)}[h(g_\phi(x, \epsilon))]$：期望里的随机源换成外生噪声，对 $\phi$ 的梯度穿过 $g_\phi$ 正常反传，蒙特卡洛估计与反向传播第一次真正兼容。

ELBO 相应写成可微的「重构 + 正则」形式，对 $\phi, \theta$ 交替优化：

$$
\mathcal{L}^{\mathrm{VAE}} = \mathbb{E}_{q_\phi(z \mid x)}\!\left[\log p_\theta(x \mid z)\right] - \mathrm{KL}\!\left(q_\phi(z \mid x)\,\|\,p(z)\right)
$$

重构项用重参数化的蒙特卡洛估计；KL 项在「高斯 $q$ + 标准正态先验」的常用配置下有闭式：$q = \mathcal{N}(\mu, \sigma^2)$、$p(z) = \mathcal{N}(0, 1)$ 时

$$
\mathrm{KL} = \tfrac{1}{2}\left(\sigma^2 + \mu^2 - 1 - \log \sigma^2\right)
$$

取 $\mu = 1$、$\sigma^2 = 0.25$：KL $= \frac{0.25 + 1 - 1 + 1.3863}{2} = 0.8181$（Python 实算，闭式与数值积分一致）。生成行为上（官方笔记的对比结论）：VAE 生成的图像总是偏模糊——这是模式覆盖（mode-covering）的代价，名人脸生成是典型；但在 NLP 里模糊反而受青睐：语言天然容许歧义，插值出的「模糊句子」可能有趣，而图像容不得含糊。

## 生成对抗网络：博弈目标与训练不稳

GAN 由两个模型组成。生成器：先从先验 $p(z)$ 抽噪声 $z$，再经确定性映射生成数据 $\mathbf{x} = G_\theta(\mathbf{z})$——它定义一个隐式分布 $p_{g_\theta}(x)$，似然无法评估。判别器 $D_\phi(x)$ 输出「$x$ 来自训练数据」的概率，负责把真数据与生成数据分开。学习目标是极小极大博弈：

$$
\min_{G}\;\max_{D}\;V(D, G) = \mathbb{E}_{\mathbf{x} \sim p_{\text{data}}}[\log D(\mathbf{x})] + \mathbb{E}_{\mathbf{z} \sim p(\mathbf{z})}\!\left[\log\!\left(1 - D(G(\mathbf{z}))\right)\right]
$$

判别器学正确分真伪（交叉熵式目标），生成器学骗过判别器：$\min_G\,\mathbb{E}_{\mathbf{z}}[\log(1 - D(G(\mathbf{z})))]$——但训练早期 $G$ 很烂时这项饱和、梯度消失，实用上换成等价的非饱和形式

$$
\max_{G}\;\mathbb{E}_{\mathbf{z} \sim p(\mathbf{z})}[\log D(G(\mathbf{z}))]
$$

博弈的全局最优在 $p_{g_\theta}(x) = p_{\text{data}}(x)$，此时最优判别器处处

$$
D^{*}(x) = \frac{p_{\text{data}}(x)}{p_{\text{data}}(x) + p_{g_\theta}(x)} = \frac{1}{2}
$$

真假不可分，生成器赢得博弈。数值例（Python 实算）：训练中某点 $p_{\text{data}}(x) = 0.8$、$p_{g_\theta}(x) = 0.2$，则 $D^{*}(x) = \frac{0.8}{0.8 + 0.2} = 0.8$——训练的全部张力就是把 0.8 往 0.5 压。训练不稳是 GAN 的招牌：交替的极小极大没有联合凸性，判别器过强梯度消失、过弱信号失真，梯度饱和常见——下一节的变体与后文的统一视角都从这些病根出发。

## GAN 变体：WGAN、Progressive GAN 与 BigGAN

原版 GAN 的一个病根：数据流形与模型流形在实践里几乎没有交集时，KL 类散度的损失不连续、梯度病态——$P_g(x) = 0$ 而 $P_d(x) > 0$ 处 KL 直接无穷大。WGAN 把「距离」整个换掉：目标改成 Wasserstein 距离（earth mover，推土机距离——把一堆土搬运成另一堆形状的最小运价）：

$$
W(p_d, p_g) = \frac{1}{K}\,\sup_{\|D\|_L \leq K}\;\mathbb{E}_{x \sim p_d}[D(x)] - \mathbb{E}_{x \sim p_g}[D(x)]
$$

难点是保证判别器（现改称 critic）满足 $K$-Lipschitz；原论文用权重裁剪（weight clipping）——作者自认是个糟糕的实现，但简单、有效、仍比原版 GAN 稳（后续 WGAN-GP 改用梯度惩罚替代）。官方笔记的对照：学分开两个高斯时，传统判别器饱和、梯度消失，WGAN 的 critic 在全空间给出干净梯度。

Progressive GAN 治「大图训不稳」：直接生成高分辨率图像不现实，于是从低分辨率训起、逐层加块往上长——模型先抓大结构、再抠细节，出图质量随之提升。BigGAN 走规模化路线（官方数字照录）：参数量约 2–4 倍、batch 放大 8 倍，GAN 从 scaling 获益巨大；为防模式塌缩，训练前段用强判别器、后期再放宽。

## 流模型：可逆变换与换变量公式

生成对抗网络给出了隐式的密度（只能采样、读不出 $p(x)$）；流模型（normalizing flow）走向另一个极端：显式密度 + 高效采样两头都要。做法是把简单分布 $p_Z(z)$（如标准高斯）经一串**可逆变换** $f$ 映到数据空间：$x = f(z)$、$z = f^{-1}(x)$。因为变换可逆，两个分布被换变量公式精确地联系在一起：

$$p_X(x) = p_Z\!\left(f^{-1}(x)\right)\left|\det\; \frac{\partial f^{-1}}{\partial x}\right|$$

行列式项是「体积缩放」的修正：变换把概率质量挤密或摊薄，密度随之反比变化。训练目标就是最大化数据的对数似然（把上式取对数、沿变换链相加）。工程难点是要么把 $f$ 设计成行列式好算的结构（耦合层、自回归流），要么用矩阵恒等式降低行列式的算量。看一个一维热身：$z \sim \mathcal{N}(0,1)$、$x = 2z$，则 $p_X(2) = p_Z(1) \cdot \left|\tfrac{1}{2}\right| \approx 0.242 \times 0.5 = 0.121$——拉伸把密度摊薄一半。

## 统一视角：生成模型谱系

把本讲四类模型放在一张表里，「显式还是隐式、目标函数、代价」三条线就看清了：

| 模型 | 密度 | 训练目标 | 强项 / 短板 |
| --- | --- | --- | --- |
| VAE | 显式（下界） | 最大化 ELBO | 训练稳、隐空间规整；似然只是下界 |
| GAN | 隐式 | 对抗 min-max | 样本锐利；训练不稳、模式塌缩 |
| 流模型 | 显式（精确） | 对数似然 | 精确似然可评估；结构受限、算量重 |
| 扩散模型 | 显式（近似） | 去噪 / 分数匹配 | 质量与多样性兼得；采样步数多 |

这四行正是「深度生成模型」这十年的主线：从 VAE 与 GAN 的二分（稳定下界 vs 锐利样本）出发，流模型补上精确似然，扩散模型再以迭代去噪把质量推到今天的高度。图模型的视角贯穿始终——它们都在回答同一件事：怎么在 $x$ 与 $z$ 之间架一座「既容易采样、又能算出似然」的桥。

## 与 Score-Based / Diffusion 的联系（站内延伸）

（本节是站内延伸：2019 版课程没有扩散模型内容，联系框架按社区共识整理，供衔接后续学习。）

扩散模型（DDPM 及其变体）可以把本讲的两大件——**采样**与**去噪**——连起来看。定义前向过程把数据逐步加噪：$x_t = \sqrt{\alpha_t}\, x_0 + \sqrt{1-\alpha_t}\,\epsilon$（$\epsilon$ 为高斯噪声）；训练时网络学着把噪声预测回去，简化目标是一次加权均方误差：

$$L_{\text{simple}} = \mathbb{E}_{t,\, x_0,\, \epsilon}\Big[\big\|\epsilon - \epsilon_\theta(x_t,\, t)\big\|^2\Big]$$

分数视角（score-based）把这解释为「学 $\nabla_x \log p_t(x)$」——分布对数密度的梯度场。学出分数场之后，采样用朗之万动力学（上一讲 MCMC 的近亲）：$x \leftarrow x + \tfrac{\eta}{2}\nabla_x \log p(x) + \sqrt{\eta}\, \xi$，顺着分数场往高密度区爬、再抖一点随机避免卡死。VE/VP-SDE 的工作进一步证明：DDPM 的离散去噪链与分数匹配的随机微分方程是同一件事的两种离散化。所以本课的路线其实是今天扩散模型的直接前置：变分推断给了下界的语言，采样给了朗之万的语言，二者在扩散模型里会师。

## 总结

本讲的要点：

- 深度学习与图模型在「能量视角」汇合：判别模型学条件、生成模型学联合，隐变量的推断（醒睡算法的 wake 与 sleep 两步）是两者的胶水。
- VAE 用重参数化技巧把「采样」变成「确定性变换 + 外部噪声」，让 ELBO 的梯度能反传；重参数化不改变优化目标。
- GAN 是生成器与判别器的 min-max 博弈：判别器学分辨真假、生成器学骗过它——样本锐利但训练不稳，模式塌缩是典型病。
- WGAN 把 JS 换成 Wasserstein 距离换来连续的几何意义；Progressive GAN 与 BigGAN 说明 GAN 也吃 scaling。
- 流模型靠可逆变换拿到**精确似然**：换变量公式把两侧密度用雅可比行列式锁在一起。
- 扩散模型（站内延伸）= 迭代去噪 + 分数匹配 + 朗之万采样，是变分与采样两讲语言在 2020 年的会师。

## 延伸阅读

- Kingma & Welling：[Auto-Encoding Variational Bayes](https://arxiv.org/abs/1312.6114)（VAE 原始论文）。
- Goodfellow et al.：[Generative Adversarial Nets](https://arxiv.org/abs/1406.2661)（GAN 原始论文）。
- Arjovsky et al.：[Wasserstein GAN](https://arxiv.org/abs/1701.07875)。
- Song & Ermon：[Generative Modeling by Estimating Gradients of the Data Distribution](https://arxiv.org/abs/1907.05600)（分数视角）；Ho et al.：[Denoising Diffusion Probabilistic Models](https://arxiv.org/abs/2006.11239)（DDPM）。
