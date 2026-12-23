> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自斯坦福 CS231n 官方课程讲义（cs231n.github.io，课程组维护；作者 Andrej Karpathy、Justin Johnson、李飞飞等），由抓取脚本自官方仓库原样获取、未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。网站与讲义 © 斯坦福 CS231n 课程组，MIT 许可；原文见 cs231n.github.io，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。

- [图像分类](#image-classification)
  - [最近邻分类器](#nearest-neighbor-classifier)
  - [k - 最近邻分类器](#k---nearest-neighbor-classifier)
  - [用于超参数调优的验证集](#validation-sets-for-hyperparameter-tuning)
  - [总结](#summary)
  - [总结：在实践中应用 kNN](#summary-applying-knn-in-practice)
    - [进一步阅读](#further-reading)

<a name='intro'></a>

## 图像分类

**动机**。在本节中，我们将介绍图像分类问题，该任务是从一组固定类别中为输入图像分配一个标签。这是计算机视觉中的核心问题之一，尽管它很简单，却有着大量实际应用。此外，正如我们将在课程后面看到的，许多其他看似不同的计算机视觉任务（例如目标检测、分割）都可以归约为图像分类。

**示例**。例如，在下图中，图像分类模型接收单张图像，并为 4 个标签 *{猫、狗、帽子、杯子}* 分配概率。如图所示，请记住，对计算机而言，图像被表示为一个大型三维数字数组。在这个例子中，猫图像宽 248 像素、高 400 像素，并具有红、绿、蓝三个颜色通道（简称 RGB）。因此，该图像由 248 x 400 x 3 个数字组成，总计 297,600 个数字。每个数字都是取值范围从 0（黑色）到 255（白色）的整数。我们的任务是把这二十五万个数字转换为单个标签，例如 *"猫"*。

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/classify.png">
  <div class="figcaption">图像分类的任务是为给定图像预测单个标签（或如此处所示预测标签上的分布，以表示我们的置信度）。图像是取值为 0 到 255 的整数的三维数组，大小为 Width x Height x 3。其中的 3 表示红、绿、蓝三个颜色通道。</div>
</div>

**挑战**。由于识别一个视觉概念（例如猫）这项任务对人类来说相对简单，因此值得从计算机视觉算法的角度考虑其中涉及的挑战。下面我们给出（一份并不详尽的）挑战列表时，请记住图像的原始表示是亮度值的三维数组：

- **视角变化**。同一个物体实例相对于相机可以有许多朝向。
- **尺度变化**。视觉类别通常会在大小上表现出变化（现实世界中的大小，而不仅是它们在图像中的范围）。
- **形变**。许多感兴趣的物体不是刚体，可能会以极端方式发生形变。
- **遮挡**。感兴趣的物体可能被遮挡。有时物体只有一小部分（少至几个像素）可见。
- **光照条件**。光照的影响在像素层面上非常剧烈。
- **背景杂乱**。感兴趣的物体可能会*融入*其环境，从而难以识别。
- **类内变化**。感兴趣的类别通常可能相当宽泛，例如*椅子*。这些物体有许多不同类型，每种都有自己的外观。

一个好的图像分类模型必须对所有这类变化的组合保持不变，同时对类间变化保持敏感。

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/challenges.jpeg">
  <div class="figcaption"></div>
</div>

**数据驱动方法**。我们该如何编写一个能够将图像分类到不同类别的算法呢？与为例如对一组数字排序编写算法不同，如何编写一个用于识别图像中猫的算法并不显而易见。因此，与其试图直接在代码中指定每个感兴趣的类别是什么样子，我们将采用的方法与你对待孩子的方式并无不同：我们会向计算机提供每个类别的许多示例，然后开发学习算法，让这些算法查看这些示例并学习每个类别的视觉外观。这种方法被称为*数据驱动方法*，因为它依赖于首先积累一个由带标签图像组成的*训练数据集*。下面是这样一个数据集可能是什么样子的示例：

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/trainset.jpg">
  <div class="figcaption">一个包含四个视觉类别的示例训练集。在实践中，我们可能有数千个类别，并且每个类别有数十万张图像。</div>
</div>

**图像分类流程**。我们已经看到，图像分类的任务是接收一个表示单张图像的像素数组，并为其分配一个标签。我们的完整流程可以形式化如下：

- **输入：** 我们的输入由一组 *N* 张图像组成，每张图像都标有 *K* 个不同类别之一。我们将这些数据称为*训练集*。
- **学习：** 我们的任务是使用训练集来学习每个类别是什么样子。我们将这一步称为*训练分类器*，或*学习模型*。
- **评估：** 最后，我们通过让分类器为一组它从未见过的新图像预测标签来评估分类器的质量。然后，我们将这些图像的真实标签与分类器预测的标签进行比较。直观地说，我们希望许多预测与真实答案（我们称之为*真实标签*）一致。

<a name='nn'></a>

### 最近邻分类器

作为我们的第一种方法，我们将开发所谓的**最近邻分类器**。这个分类器与卷积神经网络毫无关系，在实践中很少使用，但它能让我们了解图像分类问题的基本思路。

**示例图像分类数据集：CIFAR-10。** 一个流行的玩具图像分类数据集是 <a href="https://www.cs.toronto.edu/~kriz/cifar.html">CIFAR-10 数据集</a>。该数据集由 60,000 张高和宽均为 32 像素的小图像组成。每张图像都被标注为 10 个类别之一（例如 *“飞机、汽车、鸟等”*）。这 60,000 张图像被划分为包含 50,000 张图像的训练集和包含 10,000 张图像的测试集。在下面的图像中，你可以看到来自 10 个类别中每一类的 10 张随机示例图像：

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/nn.jpg">
  <div class="figcaption">左：来自 <a href="https://www.cs.toronto.edu/~kriz/cifar.html">CIFAR-10 数据集</a> 的示例图像。右：第一列展示了几张测试图像，旁边我们展示了根据逐像素差异在训练集中找到的前 10 个最近邻。</div>
</div>

假设现在给定 CIFAR-10 的 50,000 张图像训练集（每个标签 5,000 张图像），我们希望为剩余的 10,000 张图像打标签。最近邻分类器会取一张测试图像，将其与每一张训练图像进行比较，并预测最接近的训练图像的标签。在上图右侧，你可以看到对 10 张示例测试图像执行此过程的示例结果。注意，在 10 个示例中只有大约 3 个检索到了同一类别的图像，而其他 7 个示例则并非如此。例如，在第 8 行中，与马头最接近的训练图像是一辆红色汽车，大概是由于强烈的黑色背景。因此，这张马的图像在这种情况下会被错误地标记为汽车。

你可能已经注意到，我们没有具体说明究竟如何比较两张图像，而在这里它们只是两个 32 x 32 x 3 的块。最简单的可能方法之一是逐像素比较图像并将所有差异相加。换句话说，给定两张图像并将它们表示为向量 $I_1, I_2$ ，比较它们的一个合理选择可能是 **L1 距离**：

$$
d_1 (I_1, I_2) = \sum_{p} \left| I^p_1 - I^p_2 \right|
$$

其中求和遍历所有像素。下面是该过程的可视化：

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/nneg.jpeg">
  <div class="figcaption">使用逐像素差异以 L1 距离比较两张图像的示例（本示例中为一个颜色通道）。两张图像逐元素相减，然后将所有差异相加得到一个数。如果两张图像完全相同，结果将为零。但如果图像差异很大，结果将会很大。</div>
</div>

我们再来看看如何在代码中实现这个分类器。首先，将 CIFAR-10 数据加载到内存中，保存为 4 个数组：训练数据/标签和测试数据/标签。在下面的代码中，`Xtr`（大小为 50,000 x 32 x 32 x 3）保存训练集中的所有图像，而对应的 1 维数组 `Ytr`（长度为 50,000）保存训练标签（从 0 到 9）：

```python
Xtr, Ytr, Xte, Yte = load_CIFAR10('data/cifar10/') # a magic function we provide
# flatten out all images to be one-dimensional
Xtr_rows = Xtr.reshape(Xtr.shape[0], 32 * 32 * 3) # Xtr_rows becomes 50000 x 3072
Xte_rows = Xte.reshape(Xte.shape[0], 32 * 32 * 3) # Xte_rows becomes 10000 x 3072
```

现在我们已经将所有图像展平成行，下面是我们训练和评估分类器的方法：

```python
nn = NearestNeighbor() # create a Nearest Neighbor classifier class
nn.train(Xtr_rows, Ytr) # train the classifier on the training images and labels
Yte_predict = nn.predict(Xte_rows) # predict labels on the test images
# and now print the classification accuracy, which is the average number
# of examples that are correctly predicted (i.e. label matches)
print 'accuracy: %f' % ( np.mean(Yte_predict == Yte) )
```

请注意，作为评估标准，通常使用**准确率**，它衡量预测正确的比例。请注意，我们将构建的所有分类器都满足同一个通用 API：它们都有一个 `train(X,y)` 函数，接收数据和标签进行学习。在内部，该类应构建某种关于标签以及如何从数据预测标签的模型。然后还有一个 `predict(X)` 函数，接收新数据并预测标签。当然，我们省略了核心内容——实际分类器本身。下面是一个满足此模板的简单最近邻分类器实现，使用 L1 距离：

```python
import numpy as np

class NearestNeighbor(object):
  def __init__(self):
    pass

  def train(self, X, y):
    """ X is N x D where each row is an example. Y is 1-dimension of size N """
    # the nearest neighbor classifier simply remembers all the training data
    self.Xtr = X
    self.ytr = y

  def predict(self, X):
    """ X is N x D where each row is an example we wish to predict label for """
    num_test = X.shape[0]
    # lets make sure that the output type matches the input type
    Ypred = np.zeros(num_test, dtype = self.ytr.dtype)

    # loop over all test rows
    for i in range(num_test):
      # find the nearest training image to the i'th test image
      # using the L1 distance (sum of absolute value differences)
      distances = np.sum(np.abs(self.Xtr - X[i,:]), axis = 1)
      min_index = np.argmin(distances) # get the index with smallest distance
      Ypred[i] = self.ytr[min_index] # predict the label of the nearest example

    return Ypred
```

如果你运行这段代码，你会看到这个分类器在 CIFAR-10 上仅达到 **38.6%**。这比随机猜测更令人印象深刻（由于有 10 个类别，随机猜测会给出 10% 的准确率），但远不及人类表现（[估计约为 94%](https://karpathy.github.io/2011/04/27/manually-classifying-cifar10/)），也远不及达到约 95%、与人类准确率相当的最先进卷积神经网络（参见最近一场 CIFAR-10 Kaggle 竞赛的[排行榜](https://www.kaggle.com/c/cifar-10/leaderboard)）。

**距离的选择。**
还有许多其他计算向量之间距离的方法。另一种常见选择是改用 **L2 距离**，它的几何解释是计算两个向量之间的欧几里得距离。该距离的形式为：

$$
d_2 (I_1, I_2) = \sqrt{\sum_{p} \left( I^p_1 - I^p_2 \right)^2}
$$

换句话说，我们会像之前一样计算逐像素差值，但这次会将它们全部平方、相加，最后取平方根。在 NumPy 中，使用上面的代码，我们只需要替换一行代码。即计算距离的那一行：

```python
distances = np.sqrt(np.sum(np.square(self.Xtr - X[i,:]), axis = 1))
```

注意，我在上面包含了 `np.sqrt` 调用，但在实际的最近邻应用中，我们可以省略平方根运算，因为平方根是一个*单调函数*。也就是说，它会缩放距离的绝对大小，但保持顺序不变，因此无论是否使用它，最近邻都相同。如果你在 CIFAR-10 上使用这种距离运行最近邻分类器，你会得到 **35.4%** 的准确率（略低于我们的 L1 距离结果）。

**L1 与 L2。** 考虑这两种度量之间的差异很有意思。特别是，当涉及两个向量之间的差异时，L2 距离比 L1 距离要严苛得多。也就是说，L2 距离更偏好许多中等程度的不一致，而不是一个大的不一致。L1 和 L2 距离（或等价地，一对图像之间差值的 L1/L2 范数）是 [p 范数](https://planetmath.org/vectorpnorm) 最常用的特例。

<a name='knn'></a>

### k - 最近邻分类器

你可能已经注意到，当我们希望做出预测时，只使用最近图像的标签是很奇怪的。事实上，几乎总是可以通过使用所谓的 **k 最近邻分类器** 做得更好。这个想法非常简单：我们不再在训练集中寻找单张最接近的图像，而是找到前 **k** 张最接近的图像，让它们对测试图像的标签进行投票。特别地，当 *k = 1* 时，我们就恢复为最近邻分类器。直观地说，**k** 值越大，平滑效果越强，使分类器更能抵抗异常值：

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/knn.jpeg">
  <div class="figcaption">最近邻分类器与 5-最近邻分类器之间差异的一个示例，使用二维点和 3 个类别（红色、蓝色、绿色）。彩色区域显示了分类器在 L2 距离下诱导出的 <b>决策边界</b>。白色区域显示被模糊分类的点（即至少两个类别的类别投票打平）。注意，在 NN 分类器的情况下，离群数据点（例如蓝色点云中间的一个绿色点）会形成可能预测错误的小岛，而 5-NN 分类器会平滑这些不规则之处，从而可能在测试数据（未显示）上带来更好的 <b>泛化</b>。还要注意，5-NN 图像中的灰色区域是由最近邻之间投票打平造成的（例如 2 个邻居是红色，接下来两个邻居是蓝色，最后一个邻居是绿色）。</div>
</div>

在实践中，你几乎总是会想使用 k-最近邻。但你应该使用什么 *k* 值？我们接下来讨论这个问题。

<a name='val'></a>

### 用于超参数调优的验证集

k-最近邻分类器需要对 *k* 进行设置。但什么数字效果最好？此外，我们看到有许多不同的距离函数本可以使用：L1 范数、L2 范数，还有许多我们甚至没有考虑的其他选择（例如点积）。这些选择被称为 **超参数**，它们在许多从数据中学习的机器学习算法的设计中经常出现。人们应该选择什么值/设置往往并不明显。

你可能会忍不住建议我们应该尝试许多不同的值，看看哪个效果最好。这是个好主意，而且我们确实会这样做，但必须非常小心地进行。特别是，**我们不能将测试集用于调整超参数**。每当你设计机器学习算法时，都应该把测试集视为一种非常宝贵的资源，理想情况下，直到最后才应触碰它一次。否则，一个非常真实的风险是：你可能会调整超参数使其在测试集上表现良好，但如果你要部署模型，就可能会看到性能显著下降。在实践中，我们会说你对测试集**过拟合**了。另一种看待方式是：如果你在测试集上调整超参数，你实际上是在把测试集当作训练集使用，因此你在它上面达到的性能相对于部署模型时可能实际观察到的性能来说会过于乐观。但如果你只在最后使用一次测试集，它仍然是衡量分类器**泛化**能力的一个良好代理（我们将在课程后面看到更多关于泛化的讨论）。

> 只在最后对测试集评估一次。

幸运的是，有一种调整超参数的正确方法，而且它完全不触碰测试集。其思路是将训练集分成两部分：一个稍小的训练集，以及我们所说的**验证集**。以 CIFAR-10 为例，我们可以例如使用 49,000 张训练图像进行训练，并留出 1,000 张用于验证。这个验证集本质上被用作一个模拟测试集来调整超参数。

在 CIFAR-10 的情况下，这可能看起来是这样的：

```python
# assume we have Xtr_rows, Ytr, Xte_rows, Yte as before
# recall Xtr_rows is 50,000 x 3072 matrix
Xval_rows = Xtr_rows[:1000, :] # take first 1000 for validation
Yval = Ytr[:1000]
Xtr_rows = Xtr_rows[1000:, :] # keep last 49,000 for train
Ytr = Ytr[1000:]

# find hyperparameters that work best on the validation set
validation_accuracies = []
for k in [1, 3, 5, 10, 20, 50, 100]:

  # use a particular value of k and evaluation on validation data
  nn = NearestNeighbor()
  nn.train(Xtr_rows, Ytr)
  # here we assume a modified NearestNeighbor class that can take a k as input
  Yval_predict = nn.predict(Xval_rows, k = k)
  acc = np.mean(Yval_predict == Yval)
  print 'accuracy: %f' % (acc,)

  # keep track of what works on the validation set
  validation_accuracies.append((k, acc))
```

在此过程结束时，我们可以绘制一张图，显示哪些 *k* 值效果最好。然后我们会沿用这个值，并在实际测试集上评估一次。

> 将你的训练集划分为训练集和验证集。使用验证集来调优所有超参数。最后在测试集上运行一次并报告性能。

**交叉验证**。
在训练数据（因而也包括验证数据）规模可能很小的情况下，人们有时会使用一种更复杂的超参数调优技术，称为**交叉验证**。沿用之前的例子，其思想是：与其任意选取前 1000 个数据点作为验证集、其余作为训练集，你可以通过遍历不同的验证集并对这些验证集上的性能取平均，获得对某个 *k* 值效果如何更好且噪声更小的估计。例如，在 5 折交叉验证中，我们会将训练数据分成 5 个相等的折，用其中 4 个进行训练，用 1 个进行验证。然后我们会遍历哪个折是验证折，评估性能，最后对不同折的性能取平均。

<div class="fig figleft fighighlight">
  <img src="https://cs231n.github.io/assets/cvplot.png">
  <div class="figcaption">参数 <b>k</b> 的 5 折交叉验证运行示例。对于每个 <b>k</b> 值，我们在 4 个折上训练，并在第 5 折上评估。因此，对于每个 <b>k</b>，我们会得到验证折上的 5 个准确率（准确率是 y 轴，每个结果是一个点）。趋势线穿过每个 <b>k⟧ 结果的平均值，误差条表示标准差。注意，在这个特定情况下，交叉验证表明大约 <b>k</b> = 7 的值在这个特定数据集上效果最好（对应于图中的峰值）。如果我们使用超过 5 折，可能会期望看到一条更平滑（即噪声更小）的曲线。</div>
  <div style="clear:both"></div>
</div>

**在实践中**。在实践中，人们更倾向于避免交叉验证，而采用单一验证集划分，因为交叉验证的计算成本可能很高。人们倾向使用的划分是：将 50%-90% 的训练数据用于训练，其余用于验证。然而，这取决于多个因素：例如，如果超参数数量很大，你可能更倾向于使用更大的验证集划分。如果验证集中的样本数量很少（也许只有几百个左右），使用交叉验证会更安全。在实践中你能看到的典型折数会是 3 折、5 折或 10 折交叉验证。

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/crossval.jpeg">
  <div class="figcaption">常见的数据划分。给定训练集和测试集。训练集被分成若干折（例如这里为 5 折）。第 1-4 折成为训练集。其中一折（例如这里黄色的第 5 折）被指定为验证折，用于调优超参数。交叉验证更进一步，会遍历选择哪一折作为验证折，分别从 1-5 中选取。这被称为 5 折交叉验证。最后，一旦模型训练完成且所有最佳超参数都已确定，模型会在测试数据（红色）上评估一次。</div>
</div>

<a name='procon'></a>

**最近邻分类器的优缺点。**

值得考虑最近邻分类器的一些优点和缺点。显然，一个优点是它非常容易实现和理解。此外，分类器训练不需要花费时间，因为只需要存储训练数据，并可能对其建立索引。然而，我们在测试时付出这种计算代价，因为对一个测试样本进行分类需要与每一个训练样本进行比较。这是本末倒置的，因为在实践中，我们通常更关心测试时的效率，而不是训练时的效率。事实上，我们将在本课程后面开发的深度神经网络将这种权衡推向另一个极端：它们的训练代价非常高，但一旦训练完成，对新的测试样本进行分类就非常便宜。这种运行模式在实践中要理想得多。

顺便提一下，最近邻分类器的计算复杂度是一个活跃的研究领域，并且存在若干 **近似最近邻**（ANN）算法和库，可以加速数据集中的最近邻查找（例如 [FLANN](https://github.com/mariusmuja/flann)）。这些算法允许人们在最近邻检索的正确性与检索过程中的空间/时间复杂度之间进行权衡，并且通常依赖于一个预处理/索引阶段，该阶段涉及构建 kdtree 或运行 k-means 算法。

最近邻分类器在某些场景下有时可能是一个不错的选择（尤其是当数据是低维的时候），但它很少适合用于实际的图像分类场景。一个问题是图像是高维对象（即它们通常包含许多像素），而高维空间中的距离可能非常反直觉。下图说明了这一点：我们上面推导的基于像素的 L2 相似性与感知相似性非常不同：

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/samenorm.png">
  <div class="figcaption">高维数据（尤其是图像）上基于像素的距离可能非常不直观。原始图像（左）以及紧挨着它的另外三幅图像，根据 L2 像素距离，它们与原始图像的距离都相同。显然，逐像素距离与感知或语义相似性完全不对应。</div>
</div>

这里还有一个可视化，用来让你相信使用像素差异来比较图像是不充分的。我们可以使用一种称为 <a href="https://lvdmaaten.github.io/tsne/">t-SNE</a> 的可视化技术，将 CIFAR-10 图像嵌入到二维空间中，以便最好地保留它们（局部）的成对距离。在这个可视化中，根据我们上面推导的 L2 逐像素距离，显示在附近的图像被认为非常接近：

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/pixels_embed_cifar10.jpg">
  <div class="figcaption">使用 t-SNE 嵌入到二维空间中的 CIFAR-10 图像。在这张图上彼此靠近的图像，根据 L2 像素距离被认为很接近。请注意背景的强烈影响，而不是语义类别差异。点击<a href="https://cs231n.github.io/assets/pixels_embed_cifar10_big.jpg">这里</a>查看此可视化的更大版本。</div>
</div>

特别地，请注意，彼此靠近的图像更多取决于图像的整体颜色分布或背景类型，而不是它们的语义身份。例如，一只狗可能出现在离青蛙很近的位置，因为两者恰好都在白色背景上。理想情况下，我们希望所有 10 个类别的图像各自形成簇，这样同一类别的图像无论无关特征和变化（例如背景）如何，都彼此靠近。然而，要获得这一性质，我们必须超越原始像素。

<a name='summary'></a>

### 总结

总结如下：

- 我们介绍了 **图像分类** 问题，其中给定一组图像，它们都被标注为单一类别。然后要求我们为一组新的测试图像预测这些类别，并衡量预测的准确率。
- 我们介绍了一种简单的分类器，称为 **最近邻分类器**。我们看到，该分类器关联着多个超参数（例如 k 的值，或用于比较样本的距离类型），并且没有明显的方法来选择它们。
-  我们看到，设置这些超参数的正确方法是将训练数据分成两部分：训练集和一个伪测试集，我们称之为 **验证集**。我们尝试不同的超参数值，并保留在验证集上带来最佳性能的值。
- 如果担心训练数据不足，我们讨论了一种称为 **交叉验证** 的过程，它有助于减少在估计哪些超参数效果最好时的噪声。
- 一旦找到最佳超参数，我们就固定它们，并在实际测试集上执行一次 **评估**。
- 我们看到，最近邻在 CIFAR-10 上可以达到约 40% 的准确率。它实现简单，但需要我们存储整个训练集，并且对测试图像进行评估的代价很高。
- 最后，我们看到，在原始像素值上使用 L1 或 L2 距离并不足够，因为这些距离与图像背景和颜色分布的相关性强于与其语义内容的相关性。

在接下来的课程中，我们将着手解决这些挑战，并最终得到这样的解决方案：达到 90% 的准确率，允许我们在学习完成后完全丢弃训练集，并且使我们能够在不到一毫秒内评估一张测试图像。

<a name='summaryapply'></a>

### 总结：在实践中应用 kNN

如果你希望在实践中应用 kNN（希望不是用在图像上，或者也许只作为基线），请按以下步骤进行：

1. 对数据中的特征（例如图像中的一个像素）进行归一化，使其均值为零、方差为单位方差。我们将在后续章节中更详细地讨论这一点，本节选择不讨论数据归一化，因为图像中的像素通常是同质的，不会表现出差异很大的分布，从而减轻了数据归一化的需要。
2. 如果你的数据维度非常高，可以考虑使用降维技术，例如 PCA（[wiki 参考](https://en.wikipedia.org/wiki/Principal_component_analysis)、[CS229 参考](http://cs229.stanford.edu/notes/cs229-notes10.pdf)、[博客参考](https://web.archive.org/web/20150503165118/http://www.bigdataexaminer.com:80/understanding-dimensionality-reduction-principal-component-analysis-and-singular-value-decomposition/)）、NCA（[wiki 参考](https://en.wikipedia.org/wiki/Neighbourhood_components_analysis)、[博客参考](https://kevinzakka.github.io/2020/02/10/nca/)），甚至 [随机投影](https://scikit-learn.org/stable/modules/random_projection.html)。
3. 将训练数据随机划分为训练/验证集划分。根据经验法则，通常 70-90% 的数据会进入训练集划分。这一设置取决于你有多少超参数，以及你预期它们会产生多大影响。如果要估计的超参数很多，你应当宁可选择更大的验证集，以便有效地估计它们。如果你担心验证数据的大小，最好将训练数据划分为若干折并进行交叉验证。如果计算预算允许，采用交叉验证总是更稳妥（折数越多越好，但代价也更高）。
4. 针对许多 **k** 的取值（例如越多越好）以及不同的距离类型（L1 和 L2 是不错的候选），在验证数据上训练并评估 kNN 分类器（如果进行交叉验证，则对所有折都这样做）
5. 如果你的 kNN 分类器运行时间过长，可以考虑使用近似最近邻库（例如 [FLANN](https://github.com/mariusmuja/flann)）来加速检索（代价是损失一些准确率）。
6. 记录下取得最佳结果的超参数。有一个问题是，你是否应当使用完整训练集配合最佳超参数，因为如果你将验证数据并入训练集（数据规模会变大），最优超参数可能会发生变化。在实践中，更规范的做法是不在最终分类器中使用验证数据，并认为它已在超参数估计中被 *消耗掉*。在测试集上评估最佳模型。报告测试集准确率，并宣布该结果即为 kNN 分类器在你的数据上的性能。

<a name='reading'></a>

#### 进一步阅读

以下是一些（可选的）链接，你可能会觉得对进一步阅读有帮助：

- [A Few Useful Things to Know about Machine Learning](https://homes.cs.washington.edu/~pedrod/papers/cacm12.pdf)，其中尤其第 6 节相关，但整篇论文都非常值得推荐阅读。

- [Recognizing and Learning Object Categories](https://people.csail.mit.edu/torralba/shortCourseRLOC/index.html)，ICCV 2005 上关于物体分类的短期课程。