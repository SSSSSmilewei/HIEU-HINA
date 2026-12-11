> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自斯坦福 CS231n 官方课程讲义（cs231n.github.io，课程组维护；作者 Andrej Karpathy、Justin Johnson、李飞飞等），由抓取脚本自官方仓库原样获取、未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。网站与讲义 © 斯坦福 CS231n 课程组，MIT 许可；原文见 cs231n.github.io，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。

- [简介](#intro)
- [可视化损失函数](#vis)
- [优化](#optimization)
  - [策略 #1：随机搜索](#opt1)
  - [策略 #2：随机局部搜索](#opt2)
  - [策略 #3：沿梯度方向](#opt3)
- [计算梯度](#gradcompute)
  - [使用有限差分进行数值计算](#numerical)
  - [使用微积分进行解析计算](#analytic)
- [梯度下降](#gd)
- [总结](#summary)

<a name='intro'></a>

### 简介

在上一节中，我们在图像分类任务的背景下介绍了两个关键组成部分：

1. 一个（参数化的）**评分函数**，将原始图像像素映射到类别分数（例如线性函数）
2. 一个**损失函数**，它根据产生的分数与训练数据中的真实标签的一致程度，衡量特定参数集的质量。我们看到，这有许多方式和版本（例如 Softmax/SVM）。

具体来说，回想一下线性函数的形式为 \\( f(x_i, W) =  W x_i \\)，而我们开发的 SVM 被表述为：

$$
L = \frac{1}{N} \sum_i \sum_{j\neq y_i} \left[ \max(0, f(x_i; W)_j - f(x_i; W)_{y_i} + 1) \right] + \alpha R(W)
$$

我们看到，参数 \\(W\\) 的一种设置如果能为样本 \\(x_i\\) 产生与其真实标签 \\(y_i\\) 一致的预测，那么也会有非常低的损失 \\(L\\)。现在我们将介绍第三个也是最后一个关键组成部分：**优化**。优化是寻找使损失函数最小化的参数集 \\(W\\) 的过程。

**伏笔：** 一旦我们理解了这三个核心组件如何相互作用，我们将重新审视第一个组件（参数化函数映射），并将其扩展到比线性映射复杂得多的函数：首先是完整的神经网络，然后是卷积神经网络。损失函数和优化过程将保持相对不变。

<a name='vis'></a>

### 可视化损失函数

本课程中我们将讨论的损失函数通常定义在非常高维的空间中（例如在 CIFAR-10 中，线性分类器的权重矩阵大小为 [10 x 3073]，总共有 30,730 个参数），这使得它们难以可视化。然而，我们仍然可以通过沿射线（1 维）或沿平面（2 维）切过高维空间来获得一些直觉。例如，我们可以生成一个随机权重矩阵 \\(W\\)（它对应于空间中的一个点），然后沿一条射线前进，并记录沿途的损失函数值。也就是说，我们可以生成一个随机方向 \\(W_1\\)，并通过针对不同的 \\(a\\) 值计算 \\(L(W + a W_1)\\) 来计算沿该方向的损失。这个过程会生成一个简单的图，其中 \\(a\\) 的值为 x 轴，损失函数的值为 y 轴。我们也可以通过改变 \\(a, b\\) 时计算损失 \\( L(W + a W_1 + b W_2) \\) 来在二维中执行相同的过程。在图中，\\(a, b\\) 可以对应于 x 轴和 y 轴，损失函数的值可以用颜色可视化：

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/svm1d.png">
  <img src="https://cs231n.github.io/assets/svm_one.jpg">
  <img src="https://cs231n.github.io/assets/svm_all.jpg">
  <div class="figcaption">
    在 CIFAR-10 中，单个样本（左、中）和一百个样本（右）的多类 SVM（不带正则化）的损失函数景观。左：仅改变 <b>a</b> 的一维损失。中、右：二维损失切片，蓝色 = 低损失，红色 = 高损失。注意损失函数的分段线性结构。多个样本的损失通过平均组合，因此右侧的碗状形状是许多分段线性碗状形状（例如中间那个）的平均。
  </div>
</div>

我们可以通过检查数学表达式来解释损失函数的分段线性结构。对于单个样本，我们有：

$$
L_i = \sum_{j\neq y_i} \left[ \max(0, w_j^Tx_i - w_{y_i}^Tx_i + 1) \right]
$$

从该方程可以清楚地看出，每个样本的数据损失是 \(W\\) 的线性函数之和（由于 \(\max(0,-)\\) 函数而进行零阈值处理）。此外，\(W\\) 的每一行（即 \(w_j\\)）有时前面带正号（当它对应于某个样本的错误类别时），有时带负号（当它对应于该样本的正确类别时）。为了更明确地说明这一点，考虑一个包含三个一维点和三个类别的简单数据集。完整的 SVM 损失（不带正则化）变为：

$$
\begin{align}
L_0 = & \max(0, w_1^Tx_0 - w_0^Tx_0 + 1) + \max(0, w_2^Tx_0 - w_0^Tx_0 + 1) \\\\
L_1 = & \max(0, w_0^Tx_1 - w_1^Tx_1 + 1) + \max(0, w_2^Tx_1 - w_1^Tx_1 + 1) \\\\
L_2 = & \max(0, w_0^Tx_2 - w_2^Tx_2 + 1) + \max(0, w_1^Tx_2 - w_2^Tx_2 + 1) \\\\
L = & (L_0 + L_1 + L_2)/3
\end{align}
$$

由于这些示例是一维的，数据 \\(x_i\\) 和权重 \\(w_j\\) 都是数字。例如，观察 \\(w_0\\)，上面的一些项是 \\(w_0\\) 的线性函数，并且每一项都在零处被截断。我们可以将其可视化如下：

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/svmbowl.png">
  <div class="figcaption">
    数据损失的一维图示。x 轴是单个权重，y 轴是损失。数据损失是多个项之和，其中每一项要么与某个特定权重无关，要么是该权重的线性函数并在零处被阈值截断。完整的 SVM 数据损失是这个形状的 30,730 维版本。
  </div>
</div>

顺便说一句，你可能已经从它的碗状外观猜到，SVM 代价函数是[凸函数](http://en.wikipedia.org/wiki/Convex_function)的一个例子。有大量文献致力于高效地最小化这类函数，你也可以选修斯坦福关于该主题的课程（[凸优化](http://stanford.edu/~boyd/cvxbook/)）。一旦我们将评分函数 \\(f\\) 扩展到神经网络，我们的目标函数就会变为非凸的，上面的可视化将不再是碗状，而是复杂、崎岖的地形。

*不可微损失函数*。作为技术说明，你还可以看到，损失函数中的*折点*（由于 max 操作）从技术上讲使损失函数不可微，因为在这些折点处梯度未定义。然而，[次梯度](http://en.wikipedia.org/wiki/Subderivative) 仍然存在，并且通常改用次梯度。在本课程中，我们将交替使用 *次梯度* 和 *梯度* 这两个术语。

<a name='optimization'></a>

### 优化

重申一下，损失函数让我们能够量化任意特定权重集合 **W** 的质量。优化的目标是找到使损失函数最小化的 **W**。现在我们将引出并逐步发展一种优化损失函数的方法。对于带着先前经验来上这门课的同学，本节可能显得有些奇怪，因为我们将使用的示例（SVM 损失）是一个凸问题，但请记住，我们的最终目标是优化神经网络，而在那里我们无法轻易使用凸优化文献中开发的任何工具。

<a name='opt1'></a>

#### 策略 #1：第一个非常糟糕的想法解决方案：随机搜索

由于检查给定参数集 **W** 有多好如此简单，首先（非常糟糕）可能想到的想法就是简单地尝试许多不同的随机权重，并记录哪种效果最好。这个过程可能如下所示：

```python
# assume X_train is the data where each column is an example (e.g. 3073 x 50,000)
# assume Y_train are the labels (e.g. 1D array of 50,000)
# assume the function L evaluates the loss function

bestloss = float("inf") # Python assigns the highest possible float value
for num in range(1000):
  W = np.random.randn(10, 3073) * 0.0001 # generate random parameters
  loss = L(X_train, Y_train, W) # get the loss over the entire training set
  if loss < bestloss: # keep track of the best solution
    bestloss = loss
    bestW = W
  print 'in attempt %d the loss was %f, best %f' % (num, loss, bestloss)

# prints:
# in attempt 0 the loss was 9.401632, best 9.401632
# in attempt 1 the loss was 8.959668, best 8.959668
# in attempt 2 the loss was 9.044034, best 8.959668
# in attempt 3 the loss was 9.278948, best 8.959668
# in attempt 4 the loss was 8.857370, best 8.857370
# in attempt 5 the loss was 8.943151, best 8.857370
# in attempt 6 the loss was 8.605604, best 8.605604
# ... (trunctated: continues for 1000 lines)
```

在上面的代码中，我们看到尝试了几个随机权重向量 **W**，其中一些比其他效果更好。我们可以采用这次搜索找到的最佳权重 **W**，并在测试集上试用：

```python
# Assume X_test is [3073 x 10000], Y_test [10000 x 1]
scores = Wbest.dot(Xte_cols) # 10 x 10000, the class scores for all test examples
# find the index with max score in each column (the predicted class)
Yte_predict = np.argmax(scores, axis = 0)
# and calculate accuracy (fraction of predictions that are correct)
np.mean(Yte_predict == Yte)
# returns 0.1555
```

使用最佳 **W**，这能给出约 **15.5%** 的准确率。考虑到完全随机猜测类别只能达到 10%，对于这样一个无脑的随机搜索解决方案来说，这结果还不算太糟！

**核心思想：迭代改进**。当然，事实证明我们可以做得更好。核心思想是，找到最佳权重集 **W** 是一个非常困难甚至不可能的问题（尤其是当 **W** 包含整个复杂神经网络的权重时），但将特定权重集 **W** 改进得稍好一些的问题则要容易得多。换句话说，我们的方法将从随机 **W** 开始，然后迭代地改进它，每次让它稍微好一点。

> 我们的策略是：从随机权重开始，并随着时间迭代地改进它们，以获得更低的损失

**蒙眼徒步者类比。** 一个你之后可能会觉得有用的类比是，把自己想象成蒙着眼睛在多山地形上徒步，并试图到达谷底。在 CIFAR-10 的例子中，这些山丘是 30,730 维的，因为 **W** 的维度是 10 x 3073。在山上的每一点，我们都会得到一个特定的损失（地形的高度）。

<a name='opt2'></a>

#### 策略 #2：随机局部搜索

你可能想到的第一种策略是，尝试朝随机方向伸出一只脚，然后只有当它通向山下时才迈出一步。具体来说，我们将从一个随机的 \\(W\\) 开始，对它生成随机扰动 \\( \delta W \\)，如果扰动后的 \\(W + \delta W\\) 处的损失更低，我们就执行一次更新。该过程的代码如下：

```python
W = np.random.randn(10, 3073) * 0.001 # generate random starting W
bestloss = float("inf")
for i in range(1000):
  step_size = 0.0001
  Wtry = W + np.random.randn(10, 3073) * step_size
  loss = L(Xtr_cols, Ytr, Wtry)
  if loss < bestloss:
    W = Wtry
    bestloss = loss
  print 'iter %d loss is %f' % (i, bestloss)
```

使用与之前相同数量的损失函数评估（1000 次），这种方法在测试集上达到了 **21.4%** 的分类准确率。这更好，但仍然浪费且计算代价高昂。

<a name='opt3'></a>

#### 策略 #3：沿着梯度方向

在上一节中，我们试图在权重空间中找到一个能够改进权重向量（并带来更低损失）的方向。事实证明，没有必要随机搜索一个好的方向：我们可以计算出应该沿着哪个*最佳*方向来改变权重向量，这个方向在数学上保证是最速下降方向（至少在步长趋于零的极限下）。这个方向将与损失函数的**梯度**有关。在我们的徒步类比中，这种方法大致相当于感受脚下山坡的坡度，并朝感觉最陡的方向向下走。

在一维函数中，斜率是函数在你可能关心的任意点处的瞬时变化率。梯度是斜率对不接收单个数值而接收数值向量的函数的推广。此外，梯度只是输入空间中每个维度上的斜率（更常称为**导数**）组成的向量。一维函数关于其输入的导数的数学表达式为：

$$
\frac{df(x)}{dx} = \lim_{h\ \to 0} \frac{f(x + h) - f(x)}{h}
$$

当我们关注的函数接收数值向量而不是单个数值时，我们称这些导数为**偏导数**，而梯度就是每个维度上的偏导数组成的向量。

<a name='gradcompute'></a>

### 计算梯度

计算梯度有两种方法：一种缓慢、近似但简单的方法（**数值梯度**），以及一种快速、精确但更容易出错且需要微积分的方法（**解析梯度**）。我们现在将介绍这两种方法。

<a name='numerical'></a>

#### 用有限差分数值计算梯度

上面给出的公式使我们能够数值计算梯度。下面是一个通用函数，它接收一个函数 `f`、一个用于计算梯度的向量 `x`，并返回 `f` 在 `x` 处的梯度：

```python
def eval_numerical_gradient(f, x):
  """
  a naive implementation of numerical gradient of f at x
  - f should be a function that takes a single argument
  - x is the point (numpy array) to evaluate the gradient at
  """

  fx = f(x) # evaluate function value at original point
  grad = np.zeros(x.shape)
  h = 0.00001

  # iterate over all indexes in x
  it = np.nditer(x, flags=['multi_index'], op_flags=['readwrite'])
  while not it.finished:

    # evaluate function at x+h
    ix = it.multi_index
    old_value = x[ix]
    x[ix] = old_value + h # increment by h
    fxh = f(x) # evalute f(x + h)
    x[ix] = old_value # restore to previous value (very important!)

    # compute the partial derivative
    grad[ix] = (fxh - fx) / h # the slope
    it.iternext() # step to next dimension

  return grad
```

按照上面给出的梯度公式，上面的代码逐个遍历所有维度，沿该维度做一个小改动 `h`，并通过观察函数变化了多少来计算损失函数沿该维度的偏导数。变量 `grad` 最终保存完整的梯度。

**实际考虑**。注意，在数学表述中，梯度定义为 **h** 趋近于零时的极限，但在实践中，通常使用一个非常小的值（例如示例中看到的 1e-5）就足够了。理想情况下，你希望使用不会导致数值问题的最小步长。此外，在实践中，使用**中心差分公式**计算数值梯度通常效果更好：\\( [f(x+h) - f(x-h)] / 2 h \\)。详情见 [wiki](http://en.wikipedia.org/wiki/Numerical_differentiation)。

我们可以使用上面给出的函数来计算任意点、任意函数的梯度。让我们计算 CIFAR-10 损失函数在权重空间中某个随机点处的梯度：

```python

# to use the generic code above we want a function that takes a single argument
# (the weights in our case) so we close over X_train and Y_train
def CIFAR10_loss_fun(W):
  return L(X_train, Y_train, W)

W = np.random.rand(10, 3073) * 0.001 # random weight vector
df = eval_numerical_gradient(CIFAR10_loss_fun, W) # get the gradient
```

梯度告诉我们损失函数沿每个维度的斜率，我们可以利用它来进行更新：

```python
loss_original = CIFAR10_loss_fun(W) # the original loss
print 'original loss: %f' % (loss_original, )

# lets see the effect of multiple step sizes
for step_size_log in [-10, -9, -8, -7, -6, -5,-4,-3,-2,-1]:
  step_size = 10 ** step_size_log
  W_new = W - step_size * df # new position in the weight space
  loss_new = CIFAR10_loss_fun(W_new)
  print 'for step size %f new loss: %f' % (step_size, loss_new)

# prints:
# original loss: 2.200718
# for step size 1.000000e-10 new loss: 2.200652
# for step size 1.000000e-09 new loss: 2.200057
# for step size 1.000000e-08 new loss: 2.194116
# for step size 1.000000e-07 new loss: 2.135493
# for step size 1.000000e-06 new loss: 1.647802
# for step size 1.000000e-05 new loss: 2.844355
# for step size 1.000000e-04 new loss: 25.558142
# for step size 1.000000e-03 new loss: 254.086573
# for step size 1.000000e-02 new loss: 2539.370888
# for step size 1.000000e-01 new loss: 25392.214036
```

**沿负梯度方向更新**。在上面的代码中，请注意，为了计算 `W_new`，我们正沿梯度 `df` 的负方向进行更新，因为我们希望损失函数下降，而不是上升。

**步长的影响**。梯度告诉我们函数增长最快的方向，但它并没有告诉我们应该沿这个方向走多远。正如我们将在课程后面看到的，选择步长（也称为*学习率*）将成为训练神经网络时最重要（也最令人头疼）的超参数设置之一。在我们蒙着眼睛下山坡的类比中，我们感觉到脚下的山坡朝某个方向倾斜，但应该迈出的步长是不确定的。如果我们小心翼翼地挪动脚步，可以期望取得持续但非常小的进展（这对应于较小的步长）。相反，我们也可以选择自信地迈出一大步，试图更快地下降，但这可能并不划算。正如你在上面的代码示例中所看到的，到了某个时刻，迈出更大的步反而会带来更高的损失，因为我们“迈过头了”。

<div class="fig figleft fighighlight">
  <img src="https://cs231n.github.io/assets/stepsize.jpg">
  <div class="figcaption">
    可视化步长的影响。我们从某个特定位置 W 出发，计算梯度（或者更确切地说，是它的负值——白色箭头），它告诉我们损失函数下降最陡的方向。小步长很可能带来持续但缓慢的进展。大步长可以带来更好的进展，但风险也更大。请注意，最终对于较大的步长，我们会迈过头，使损失变得更差。步长（或者我们稍后称之为——<b>学习率</b>）将成为我们必须仔细调节的最重要超参数之一。
  </div>
  <div style="clear:both;"></div>
</div>

**效率问题**。你可能已经注意到，计算数值梯度的复杂度与参数数量成线性关系。在我们的例子中，总共有 30730 个参数，因此为了计算梯度并仅执行一次参数更新，我们必须对损失函数进行 30,731 次评估。这个问题只会变得更糟，因为现代神经网络很容易拥有数千万个参数。显然，这种策略不可扩展，我们需要更好的方法。

<a name='analytic'></a>

#### 使用微积分解析计算梯度

数值梯度使用有限差分近似非常容易计算，但缺点是它是近似的（因为我们必须选取一个很小的 *h* 值，而真实梯度定义为 *h* 趋近于零时的极限），并且计算成本非常高。计算梯度的第二种方式是使用微积分进行解析计算，这使我们能够推导出梯度的直接公式（没有近似），而且计算也非常快。然而，与数值梯度不同，它在实现时更容易出错，这就是为什么在实践中非常常见的是计算解析梯度并将其与数值梯度进行比较，以检查实现的正确性。这被称为**梯度检查**。

让我们以单个数据点的 SVM 损失函数为例：

$$
L_i = \sum_{j\neq y_i} \left[ \max(0, w_j^Tx_i - w_{y_i}^Tx_i + \Delta) \right]
$$

我们可以对函数关于权重求导。例如，对 \\(w_{y_i}\\) 求梯度，可得：

$$
\nabla_{w_{y_i}} L_i = - \left( \sum_{j\neq y_i} \mathbb{1}(w_j^Tx_i - w_{y_i}^Tx_i + \Delta > 0) \right) x_i
$$

其中 \\(\mathbb{1}\\) 是指示函数，当内部条件为真时取 1，否则取 0。虽然写出来时这个表达式可能看起来很吓人，但在代码中实现时，你只需统计未达到期望间隔（因而对损失函数有贡献）的类别数量，然后数据向量 \\(x_i\\) 乘以这个数量就是梯度。注意，这只是关于 \\(W\\) 中与正确类别对应的那一行的梯度。对于满足 \\(j \neq y_i \\) 的其他行，梯度为：

$$
\nabla_{w_j} L_i = \mathbb{1}(w_j^Tx_i - w_{y_i}^Tx_i + \Delta > 0) x_i
$$

一旦推导出梯度的表达式，实现这些表达式并用它们执行梯度更新就很简单了。

<a name='gd'></a>

### 梯度下降

现在我们可以计算损失函数的梯度，重复计算梯度然后执行参数更新的过程称为*梯度下降*。其**原始**版本如下所示：

```python
# Vanilla Gradient Descent

while True:
  weights_grad = evaluate_gradient(loss_fun, data, weights)
  weights += - step_size * weights_grad # perform parameter update
```

这个简单的循环是所有神经网络库的核心。还有其他执行优化的方法（例如 LBFGS），但梯度下降目前是优化神经网络损失函数最常见且最成熟的方法。在本课程中，我们会在这个循环的细节上添加一些额外修饰（例如更新方程的确切细节），但沿着梯度前进直到我们对结果满意这一核心思想将保持不变。

**小批量梯度下降。** 在大规模应用中（例如 ILSVRC 挑战赛），训练数据的样本数量可达数百万量级。因此，为了只执行一次参数更新而在整个训练集上计算完整损失函数似乎很浪费。应对这一挑战的一种非常常见的方法是在训练数据的**批**上计算梯度。例如，在当前最先进的 ConvNet 中，一个典型批包含来自整个 120 万训练集的 256 个样本。然后使用这个批来执行参数更新：

```python
# Vanilla Minibatch Gradient Descent

while True:
  data_batch = sample_training_data(data, 256) # sample 256 examples
  weights_grad = evaluate_gradient(loss_fun, data_batch, weights)
  weights += - step_size * weights_grad # perform parameter update
```

这种方法效果很好的原因在于训练数据中的样本是相关的。为了说明这一点，考虑一个极端情况：ILSVRC 中全部 120 万张图像实际上仅由 1000 张唯一图像（每个类别一张，换句话说，每张图像有 1200 个完全相同的副本）的精确副本组成。那么很明显，我们为全部 1200 个相同副本计算出的梯度都会相同，而当我们对全部 120 万张图像的数据损失取平均时，得到的损失将与只在 1000 张图像的小子集上评估完全相同。当然，在实践中数据集不会包含重复图像，来自小批量的梯度是全目标梯度的良好近似。因此，在实践中通过评估小批量梯度来执行更频繁的参数更新，可以实现快得多的收敛。

这种情况的极端情形是小批量中只包含一个样本。这个过程称为**随机梯度下降（SGD）**（有时也称为**在线**梯度下降）。这种情况相对较少见，因为在实践中，由于向量化代码优化，计算 100 个样本的梯度可能比计算 1 个样本的梯度 100 次在计算上高效得多。尽管从技术上讲，SGD 指的是每次使用一个样本来计算梯度，但你会听到人们在指小批量梯度下降时也使用 SGD 这一术语（也就是说，很少看到有人提到 MGD 表示“Minibatch Gradient Descent”，或 BGD 表示“Batch gradient descent”），此时通常假定使用的是小批量。小批量的大小是一个超参数，但对其进行交叉验证并不常见。它通常基于内存限制（如果有的话），或设置为某个值，例如 32、64 或 128。在实践中我们使用 2 的幂，因为许多向量化操作的实现在其输入大小为 2 的幂时运行得更快。

<a name='summary'></a>

### 总结

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/dataflow.jpeg">
  <div class="figcaption">
    信息流总结。由 <b>(x,y)</b> 对组成的数据集是给定且固定的。权重初始为随机数，并且可以改变。在前向传播过程中，评分函数计算类别分数，并将其存储在向量 <b>f</b> 中。损失函数包含两个组成部分：数据损失计算分数 <b>f</b> 与标签 <b>y</b> 之间的兼容性。正则化损失仅是权重的函数。在梯度下降过程中，我们计算关于权重的梯度（如果愿意，也可以选择计算关于数据的梯度），并用它们在梯度下降过程中执行参数更新。
  </div>
</div>

在本节中，

- 我们建立了将损失函数视为**高维优化景观**的直觉，在其中我们试图到达底部。我们建立的实用类比是一个希望到达底部的蒙着眼睛的徒步者。特别地，我们看到 SVM 代价函数是分段线性的，并且呈碗状。
- 我们引出了用**迭代细化**来优化损失函数的想法，即从一组随机权重开始，逐步细化它们，直到损失最小化。
- 我们看到函数的**梯度**给出了最陡上升方向，并讨论了一种简单但低效的数值计算方法，即使用有限差分近似（有限差分即计算数值梯度时使用的 *h* 的值）。
- 我们看到参数更新需要谨慎设置**步长**（或**学习率**），必须设置得恰到好处：如果太低，进展稳定但缓慢。如果太高，进展可能更快，但风险更大。我们将在后续章节中更详细地探讨这种权衡。
- 我们讨论了计算**数值**梯度和**解析**梯度之间的权衡。数值梯度简单，但它是近似的且计算代价高。解析梯度精确、计算快，但更容易出错，因为它需要用数学推导梯度。因此，在实践中我们总是使用解析梯度，然后执行**梯度检查**，将其实现与数值梯度进行比较。
- 我们介绍了**梯度下降**算法，它迭代地计算梯度并在循环中执行参数更新。

**接下来：** 本节的核心要点是，计算损失函数关于其权重的梯度（并对其有一些直观理解）的能力，是设计、训练和理解神经网络所需的最重要技能。在下一节中，我们将熟练使用链式法则解析地计算梯度，这也称为**反向传播**。这将使我们能够高效地优化相对任意的损失函数，这些损失函数可以表达各种神经网络，包括卷积神经网络。