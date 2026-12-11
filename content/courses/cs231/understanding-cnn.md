> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自斯坦福 CS231n 官方课程讲义（cs231n.github.io，课程组维护；作者 Andrej Karpathy、Justin Johnson、李飞飞等），由抓取脚本自官方仓库原样获取、未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。网站与讲义 © 斯坦福 CS231n 课程组，MIT 许可；原文见 cs231n.github.io，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。

（本页目前为草稿形式）

## 可视化 ConvNets 学到了什么

文献中已经提出了多种理解和可视化卷积网络的方法，部分原因是为了回应一种常见的批评：神经网络中学到的特征不可解释。本节将简要综述其中一些方法及相关工作。

### 可视化激活值和第一层权重

**层激活值**。最直接的可视化技术是展示前向传播过程中网络的激活值。对于 ReLU 网络，激活值通常一开始看起来相对成团且稠密，但随着训练推进，激活值通常会变得更加稀疏和局部化。通过这种可视化很容易注意到一个危险的陷阱：某些激活图对于许多不同输入可能全为零，这可能表明存在*死亡*滤波器，也可能是学习率过高的征兆。

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/cnnvis/act1.jpeg" width="49%">
  <img src="https://cs231n.github.io/assets/cnnvis/act2.jpeg" width="49%">
  <div class="figcaption">
    训练好的 AlexNet 在查看一张猫的图片时，第一个 CONV 层（左）和第 5 个 CONV 层（右）上典型外观的激活值。每个框都显示对应于某个滤波器的激活图。注意激活值是稀疏的（大多数值为零，在此可视化中以黑色显示），并且大多是局部的。
  </div>
</div>

**Conv/FC 滤波器。** 第二种常见策略是可视化权重。这些权重通常在第一个 CONV 层上最具可解释性，因为该层直接查看原始像素数据，但也可以展示网络中更深层的滤波器权重。权重之所以值得可视化，是因为训练良好的网络通常会显示出漂亮且平滑的滤波器，而没有任何噪声模式。噪声模式可能表明网络训练时间不够长，或者可能是正则化强度非常低，从而导致了过拟合。

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/cnnvis/filt1.jpeg" width="49%">
  <img src="https://cs231n.github.io/assets/cnnvis/filt2.jpeg" width="49%">
  <div class="figcaption">
    训练好的 AlexNet 在第一个 CONV 层（左）和第 2 个 CONV 层（右）上典型外观的滤波器。注意第一层权重非常漂亮且平滑，表明网络收敛良好。颜色/灰度特征出现聚集，是因为 AlexNet 包含两个独立的处理流，而这种架构的一个明显结果是，一个流发展出高频灰度特征，另一个流发展出低频颜色特征。第 2 个 CONV 层的权重不那么具有可解释性，但很明显它们仍然平滑、形态良好，并且没有噪声模式。
  </div>
</div>

### 检索能最大程度激活某个神经元的图像

另一种可视化技术是取一个大型图像数据集，将它们输入网络，并记录哪些图像能最大程度地激活某个神经元。然后我们可以将这些图像可视化，以理解该神经元在其感受野中寻找什么。Ross Girshick 等人在 [Rich feature hierarchies for accurate object detection and semantic segmentation](http://arxiv.org/abs/1311.2524) 中展示了这样的一种可视化（以及其他可视化）：

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/cnnvis/pool5max.jpeg" width="100%">
  <div class="figcaption">
    某个 AlexNet 的 POOL5（第 5 个池化层）神经元的最大激活图像。该特定神经元的激活值和感受野以白色显示。（特别要注意，POOL5 神经元是输入图像中相当大一部分区域的函数！）可以看出，有些神经元对上半身、文字或镜面高光有响应。
  </div>
</div>

这种方法的一个问题是，ReLU 神经元本身不一定具有任何语义含义。更恰当的做法是把多个 ReLU 神经元看作某个空间的基向量，该空间表示图像块。换句话说，可视化展示的是表示云边缘处的图像块，沿着对应于滤波器权重的（任意）轴。这也可以从以下事实看出：ConvNet 中的神经元在输入空间上线性运算，因此对该空间进行任意旋转都是无效操作。Szegedy 等人在 [Intriguing properties of neural networks](http://arxiv.org/abs/1312.6199) 中进一步论证了这一点，他们沿表示空间中的任意方向进行了类似的可视化。

### 使用 t-SNE 嵌入编码 

ConvNet 可以被解释为逐步将图像变换为一种表示，在该表示中各类别可由线性分类器分开。我们可以通过将图像嵌入到二维空间来粗略了解该空间的拓扑结构，使其低维表示中的距离与高维表示中的距离大致相等。人们基于在低维空间中嵌入高维向量同时保留点对距离的直觉，开发了许多嵌入方法。其中，[t-SNE](http://lvdmaaten.github.io/tsne/) 是最著名的方法之一，它能持续产生视觉上令人满意的结果。

为了生成嵌入，我们可以取一组图像，并使用 ConvNet 提取 CNN 编码（例如，在 AlexNet 中就是分类器之前的 4096 维向量，并且关键的是，要包含 ReLU 非线性）。然后我们可以将这些编码输入 t-SNE，为每张图像得到一个二维向量。随后可以将对应的图像在网格中可视化：

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/cnnvis/tsne.jpeg" width="100%">
  <div class="figcaption">
    基于 CNN 编码的一组图像的 t-SNE 嵌入。彼此邻近的图像在 CNN 表示空间中也彼此接近，这意味着 CNN“看到”它们非常相似。请注意，这些相似性更多是基于类别和语义的，而不是基于像素和颜色的。有关此可视化如何生成、相关代码以及不同尺度下更多相关可视化的更多细节，请参阅 <a href="http://cs.stanford.edu/people/karpathy/cnnembed/">CNN 编码的 t-SNE 可视化</a>。
  </div>
</div>

### 遮挡图像的部分区域

假设一个 ConvNet 将一张图像分类为狗。我们如何能确定它确实是在关注图像中的狗，而不是背景中的某些上下文线索或其他杂项物体？研究某个分类预测来自图像哪一部分的一种方法是，将感兴趣类别（例如狗类别）的概率绘制为遮挡物位置的函数。也就是说，我们遍历图像的区域，将图像的一个图像块置为全零，然后查看该类别的概率。我们可以将该概率可视化为二维热图。这种方法已在 Matthew Zeiler 的[可视化和理解卷积网络](http://arxiv.org/abs/1311.2901)中被使用：

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/cnnvis/occlude.jpeg" width="100%">
  <div class="figcaption">
    三张输入图像（顶部）。注意遮挡区域以灰色显示。当我们在图像上滑动遮挡物时，记录正确类别的概率，然后将其可视化为热图（显示在每张图像下方）。例如，在最左侧的图像中，我们看到当遮挡物覆盖狗的脸部时，博美犬的概率骤降，这使我们有一定信心认为狗的脸部是导致高分类分数的主要原因。相反，将图像其他部分置零的影响相对可以忽略不计。
  </div>
</div>

### 可视化数据梯度及相关方法

**数据梯度**。

[深入卷积网络：可视化图像分类模型与显著性图](http://arxiv.org/abs/1312.6034)

**DeconvNet**。

[可视化和理解卷积网络](http://arxiv.org/abs/1311.2901)

**引导反向传播**。

[追求简洁：全卷积网络](http://arxiv.org/abs/1412.6806)

### 基于 CNN 编码重建原始图像

[通过反演理解深度图像表示](http://arxiv.org/abs/1412.0035)

### 保留了多少空间信息？

[ConvNet 会学习对应关系吗？](http://papers.nips.cc/paper/5420-do-convnets-learn-correspondence.pdf)（简而言之：会）

### 将性能绘制为图像属性的函数

[ImageNet 大规模视觉识别挑战赛](http://arxiv.org/abs/1409.0575)

## 欺骗 ConvNet

[解释和利用对抗样本](http://arxiv.org/abs/1412.6572)

## 比较 ConvNet 与人类标注者

[我在 ImageNet 上与 ConvNet 竞争中学到了什么](http://karpathy.github.io/2014/09/02/what-i-learned-from-competing-against-a-convnet-on-imagenet/)