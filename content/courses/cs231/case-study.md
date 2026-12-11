> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自斯坦福 CS231n 官方课程讲义（cs231n.github.io，课程组维护；作者 Andrej Karpathy、Justin Johnson、李飞飞等），由抓取脚本自官方仓库原样获取、未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。网站与讲义 © 斯坦福 CS231n 课程组，MIT 许可；原文见 cs231n.github.io，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。

- [生成一些数据](#data)
- [训练 Softmax 线性分类器](#linear)
  - [初始化参数](#init)
  - [计算类别得分](#scores)
  - [计算损失](#loss)
  - [使用反向传播计算解析梯度](#grad)
  - [执行参数更新](#update)
  - [整合所有内容：训练 Softmax 分类器](#together)
- [训练神经网络](#net)
- [总结](#summary)

在本节中，我们将完整实现一个二维的玩具神经网络。我们首先实现一个简单的线性分类器，然后将代码扩展为 2 层神经网络。正如我们将看到的，这种扩展出奇地简单，只需要很少的改动。

<a name='data'></a>

## 生成一些数据

让我们生成一个不容易线性可分的分类数据集。我们最喜欢的例子是螺旋数据集，它可以按如下方式生成：

```python
N = 100 # number of points per class
D = 2 # dimensionality
K = 3 # number of classes
X = np.zeros((N*K,D)) # data matrix (each row = single example)
y = np.zeros(N*K, dtype='uint8') # class labels
for j in range(K):
  ix = range(N*j,N*(j+1))
  r = np.linspace(0.0,1,N) # radius
  t = np.linspace(j*4,(j+1)*4,N) + np.random.randn(N)*0.2 # theta
  X[ix] = np.c_[r*np.sin(t), r*np.cos(t)]
  y[ix] = j
# lets visualize the data:
plt.scatter(X[:, 0], X[:, 1], c=y, s=40, cmap=plt.cm.Spectral)
plt.show()
```

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/eg/spiral_raw.png">
  <div class="figcaption">
    这个玩具螺旋数据由三个类别（蓝色、红色、黄色）组成，它们不是线性可分的。
  </div>
</div>

通常我们会希望预处理数据集，使每个特征的均值为零、标准差为单位值，但在本例中，特征已经处于 -1 到 1 的良好范围内，因此我们跳过这一步。

<a name='linear'></a>

## 训练 Softmax 线性分类器

<a name='init'></a>

### 初始化参数

我们首先在这个分类数据集上训练一个 Softmax 分类器。正如前几节所见，Softmax 分类器具有线性评分函数，并使用交叉熵损失。线性分类器的参数由每个类别的权重矩阵 `W` 和偏置向量 `b` 组成。我们先将这些参数初始化为随机数：

```python
# initialize parameters randomly
W = 0.01 * np.random.randn(D,K)
b = np.zeros((1,K))
```

回顾一下，`D = 2` 是维度，`K = 3` 是类别数。

<a name='scores'></a>

### 计算类别得分

由于这是一个线性分类器，我们可以通过一次矩阵乘法非常简单地并行计算所有类别得分：

```python
# compute class scores for a linear classifier
scores = np.dot(X, W) + b
```

在这个例子中，我们有 300 个二维点，因此经过这次乘法后，数组 `scores` 的大小将为 [300 x 3]，其中每一行给出对应于 3 个类别（蓝色、红色、黄色）的类别得分。

<a name='loss'></a>

### 计算损失

第二个关键要素是损失函数，它是一个可微的目标函数，用于量化我们对计算出的类别得分的不满程度。直观地说，我们希望正确类别的得分高于其他类别。在这种情况下，损失应该较低，否则损失应该较高。有很多方法可以量化这种直觉，但在本例中，让我们使用与 Softmax 分类器相关的交叉熵损失。回想一下，如果 \\(f\\) 是单个样本的类别得分数组（例如这里由 3 个数字组成的数组），那么 Softmax 分类器会按如下方式计算该样本的损失：

$$
L_i = -\log\left(\frac{e^{f_{y_i}}}{ \sum_j e^{f_j} }\right)
$$

我们可以看到，Softmax 分类器将 \\(f\\) 的每个元素解释为包含三个类别的（未归一化）对数概率。我们对这些值取指数以得到（未归一化的）概率，然后对它们归一化以得到概率。因此，log 内部的表达式是正确类别的归一化概率。注意这个表达式如何起作用：这个量始终在 0 和 1 之间。当正确类别的概率非常小（接近 0）时，损失会趋向（正）无穷大。相反，当正确类别概率趋向 1 时，损失会趋向零，因为 \\(log(1) = 0\\)。因此，当正确类别概率高时，\\(L_i\\) 的表达式很低；而当它低时，该表达式非常高。

还要回想一下，完整的 Softmax 分类器损失随后定义为训练样本上的平均交叉熵损失与正则化项之和：

$$
L =  \underbrace{ \frac{1}{N} \sum_i L_i }_\text{data loss} + \underbrace{ \frac{1}{2} \lambda \sum_k\sum_l W_{k,l}^2 }_\text{regularization loss} \\\\
$$

给定我们上面计算得到的 `scores` 数组，我们可以计算损失。首先，获得概率的方法很直接：

```python
num_examples = X.shape[0]
# get unnormalized probabilities
exp_scores = np.exp(scores)
# normalize them for each example
probs = exp_scores / np.sum(exp_scores, axis=1, keepdims=True)
```

我们现在有一个大小为 [300 x 3] 的数组 `probs`，其中每一行现在包含类别概率。特别地，由于我们已经对它们进行了归一化，每一行现在求和都为 1。我们现在可以查询每个样本中分配给正确类别的对数概率：

```python
correct_logprobs = -np.log(probs[range(num_examples),y])
```

数组 `correct_logprobs` 是一个一维数组，仅包含每个样本中分配给正确类别的概率。完整损失则是这些对数概率的平均值与正则化损失之和：

```python
# compute the loss: average cross-entropy loss and regularization
data_loss = np.sum(correct_logprobs)/num_examples
reg_loss = 0.5*reg*np.sum(W*W)
loss = data_loss + reg_loss
```

在这段代码中，正则化强度 \\(\lambda\\) 存储在 `reg` 中。用 `0.5` 乘以正则化项这一便利因子稍后就会变得清楚。在开始时（使用随机参数）计算它可能会得到 `loss = 1.1`，即 `-np.log(1.0/3)`，因为初始随机权重很小时，分配给所有类别的概率都约为三分之一。现在我们希望使损失尽可能低，并以 `loss = 0` 作为绝对下界。但损失越低，所有样本分配给正确类别的概率就越高。

<a name='grad'></a>

### 使用反向传播计算解析梯度

我们已经有了评估损失的方法，现在必须将其最小化。我们将使用梯度下降来完成。也就是说，我们从随机参数开始（如上所示），并计算损失函数关于参数的梯度，从而知道应如何改变参数以降低损失。让我们引入中间变量 \\(p\\)，它是一个（归一化后的）概率向量。单个样本的损失为：

$$
p_k = \frac{e^{f_k}}{ \sum_j e^{f_j} } \hspace{1in} L_i =-\log\left(p_{y_i}\right)
$$

我们现在希望理解 \\(f\\) 内部计算出的分数应如何变化，以降低该样本对完整目标函数贡献的损失 \\(L_i\\)。换句话说，我们想推导梯度 \\( \partial L_i / \partial f_k \\)。损失 \\(L_i\\) 由 \\(p\\) 计算得到，而 \\(p\\) 又依赖于 \\(f\\)。对读者来说，使用链式法则推导梯度是一个有趣的练习，但最终在大量项相互抵消之后，结果会变得极其简单且易于解释：

$$
\frac{\partial L_i }{ \partial f_k } = p_k - \mathbb{1}(y_i = k)
$$

注意这个表达式多么优雅而简单。假设我们计算出的概率为 `p = [0.2, 0.3, 0.5]`，并且正确类别是中间那个（概率为 0.3）。根据这个推导，分数上的梯度将是 `df = [0.2, -0.7, 0.5]`。回想梯度的解释，我们会发现这个结果非常直观：增大分数向量 `f` 的第一个或最后一个元素（错误类别的分数）会导致损失*增加*（因为正号 +0.2 和 +0.5）——而增加损失是不好的，正如预期。然而，增大正确类别的分数会对损失产生*负面*影响。梯度 -0.7 告诉我们，增大正确类别的分数会导致损失减少 \\(L_i\\)，这是合理的。

所有这些都归结为以下代码。回想一下，`probs` 存储了每个样本所有类别的概率（作为行）。为了得到分数上的梯度（我们称之为 `dscores`），我们按如下方式进行：

```python
dscores = probs
dscores[range(num_examples),y] -= 1
dscores /= num_examples
```

最后，我们有 `scores = np.dot(X, W) + b`，因此借助关于 `scores` 的梯度（存储在 `dscores` 中），我们现在可以反向传播到 `W` 和 `b`：

```python
dW = np.dot(X.T, dscores)
db = np.sum(dscores, axis=0, keepdims=True)
dW += reg*W # don't forget the regularization gradient
```

在这里我们看到，我们已经通过矩阵乘法操作进行了反向传播，并且还加上了正则化的贡献。注意，正则化梯度具有非常简单的形式 `reg*W`，因为我们使用常数 `0.5` 作为其损失贡献（即 \\(\frac{d}{dw} ( \frac{1}{2} \lambda w^2) = \lambda w\\)。这是一个常见的便利技巧，可以简化梯度表达式。

<a name='update'></a>

### 执行参数更新

现在我们已经计算了梯度，知道了每个参数如何影响损失函数。接下来我们将沿梯度的*负*方向执行参数更新，以*降低*损失：

```python
# perform a parameter update
W += -step_size * dW
b += -step_size * db
```

<a name='together'></a>

### 综合起来：训练 Softmax 分类器

将所有这些综合起来，下面是使用梯度下降训练 Softmax 分类器的完整代码：

```python
#Train a Linear Classifier

# initialize parameters randomly
W = 0.01 * np.random.randn(D,K)
b = np.zeros((1,K))

# some hyperparameters
step_size = 1e-0
reg = 1e-3 # regularization strength

# gradient descent loop
num_examples = X.shape[0]
for i in range(200):

  # evaluate class scores, [N x K]
  scores = np.dot(X, W) + b

  # compute the class probabilities
  exp_scores = np.exp(scores)
  probs = exp_scores / np.sum(exp_scores, axis=1, keepdims=True) # [N x K]

  # compute the loss: average cross-entropy loss and regularization
  correct_logprobs = -np.log(probs[range(num_examples),y])
  data_loss = np.sum(correct_logprobs)/num_examples
  reg_loss = 0.5*reg*np.sum(W*W)
  loss = data_loss + reg_loss
  if i % 10 == 0:
    print "iteration %d: loss %f" % (i, loss)

  # compute the gradient on scores
  dscores = probs
  dscores[range(num_examples),y] -= 1
  dscores /= num_examples

  # backpropate the gradient to the parameters (W,b)
  dW = np.dot(X.T, dscores)
  db = np.sum(dscores, axis=0, keepdims=True)

  dW += reg*W # regularization gradient

  # perform a parameter update
  W += -step_size * dW
  b += -step_size * db
```

运行这段代码会打印输出：

```
iteration 0: loss 1.096956
iteration 10: loss 0.917265
iteration 20: loss 0.851503
iteration 30: loss 0.822336
iteration 40: loss 0.807586
iteration 50: loss 0.799448
iteration 60: loss 0.794681
iteration 70: loss 0.791764
iteration 80: loss 0.789920
iteration 90: loss 0.788726
iteration 100: loss 0.787938
iteration 110: loss 0.787409
iteration 120: loss 0.787049
iteration 130: loss 0.786803
iteration 140: loss 0.786633
iteration 150: loss 0.786514
iteration 160: loss 0.786431
iteration 170: loss 0.786373
iteration 180: loss 0.786331
iteration 190: loss 0.786302
```

我们看到在大约 190 次迭代后已经收敛到某个结果。我们可以评估训练集准确率：

```python
# evaluate training set accuracy
scores = np.dot(X, W) + b
predicted_class = np.argmax(scores, axis=1)
print 'training accuracy: %.2f' % (np.mean(predicted_class == y))
```

这会输出 **49%**。这完全不算好，但考虑到该数据集被构造成线性不可分的，这也并不令人意外。我们还可以绘制学到的决策边界：

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/eg/spiral_linear.png">
  <div class="figcaption">
    线性分类器无法学习这个玩具螺旋数据集。
  </div>
</div>

<a name='net'></a>

## 训练神经网络

显然，线性分类器不足以处理这个数据集，我们希望使用神经网络。对于这个玩具数据，额外增加一个隐藏层就足够了。我们现在需要两组权重和偏置（分别用于第一层和第二层）：

```python
# initialize parameters randomly
h = 100 # size of hidden layer
W = 0.01 * np.random.randn(D,h)
b = np.zeros((1,h))
W2 = 0.01 * np.random.randn(h,K)
b2 = np.zeros((1,K))
```

现在计算分数的前向传播形式发生了变化：

```python
# evaluate class scores with a 2-layer Neural Network
hidden_layer = np.maximum(0, np.dot(X, W) + b) # note, ReLU activation
scores = np.dot(hidden_layer, W2) + b2
```

注意，与之前相比唯一的变化是多了一行代码，我们先计算隐藏层表示，然后基于这个隐藏层计算分数。关键的是，我们还加入了一个非线性，在这里就是简单的 ReLU，它将隐藏层上的激活值在零处进行阈值处理。

其他一切保持不变。我们完全像之前一样基于分数计算损失，并完全像之前一样得到分数的梯度 `dscores`。然而，当然，我们将该梯度反向传播到模型参数的方式现在形式发生了变化。首先让我们反向传播神经网络的第二层。这看起来与我们用于 Softmax 分类器的代码完全相同，只是我们将 `X`（原始数据）替换为变量 `hidden_layer`）：

```python
# backpropate the gradient to the parameters
# first backprop into parameters W2 and b2
dW2 = np.dot(hidden_layer.T, dscores)
db2 = np.sum(dscores, axis=0, keepdims=True)
```

然而，与之前不同，我们还没有完成，因为 `hidden_layer` 本身就是其他参数和数据的函数！我们需要继续通过这个变量进行反向传播。它的梯度可以计算为：

```python
dhidden = np.dot(dscores, W2.T)
```

现在我们已经得到隐藏层输出上的梯度。接下来，我们必须反向传播 ReLU 非线性。事实证明这很容易，因为 ReLU 在反向传播期间实际上就是一个开关。由于 \\(r = max(0, x)\\)，我们有 \\(\frac{dr}{dx} = 1(x > 0) \\)。结合链式法则，我们看到：如果 ReLU 单元的输入在前向传播期间大于 0，它就让梯度原样通过；但如果其输入小于零，它就会*将其杀死*。因此，我们可以简单地用以下方式原地反向传播 ReLU：

```python
# backprop the ReLU non-linearity
dhidden[hidden_layer <= 0] = 0
```

现在，我们终于继续到第一层的权重和偏置：

```python
# finally into W,b
dW = np.dot(X.T, dhidden)
db = np.sum(dhidden, axis=0, keepdims=True)
```

完成了！我们得到了梯度 `dW,db,dW2,db2`，可以执行参数更新。其余一切保持不变。完整代码看起来非常相似：

```python
# initialize parameters randomly
h = 100 # size of hidden layer
W = 0.01 * np.random.randn(D,h)
b = np.zeros((1,h))
W2 = 0.01 * np.random.randn(h,K)
b2 = np.zeros((1,K))

# some hyperparameters
step_size = 1e-0
reg = 1e-3 # regularization strength

# gradient descent loop
num_examples = X.shape[0]
for i in range(10000):

  # evaluate class scores, [N x K]
  hidden_layer = np.maximum(0, np.dot(X, W) + b) # note, ReLU activation
  scores = np.dot(hidden_layer, W2) + b2

  # compute the class probabilities
  exp_scores = np.exp(scores)
  probs = exp_scores / np.sum(exp_scores, axis=1, keepdims=True) # [N x K]

  # compute the loss: average cross-entropy loss and regularization
  correct_logprobs = -np.log(probs[range(num_examples),y])
  data_loss = np.sum(correct_logprobs)/num_examples
  reg_loss = 0.5*reg*np.sum(W*W) + 0.5*reg*np.sum(W2*W2)
  loss = data_loss + reg_loss
  if i % 1000 == 0:
    print "iteration %d: loss %f" % (i, loss)

  # compute the gradient on scores
  dscores = probs
  dscores[range(num_examples),y] -= 1
  dscores /= num_examples

  # backpropate the gradient to the parameters
  # first backprop into parameters W2 and b2
  dW2 = np.dot(hidden_layer.T, dscores)
  db2 = np.sum(dscores, axis=0, keepdims=True)
  # next backprop into hidden layer
  dhidden = np.dot(dscores, W2.T)
  # backprop the ReLU non-linearity
  dhidden[hidden_layer <= 0] = 0
  # finally into W,b
  dW = np.dot(X.T, dhidden)
  db = np.sum(dhidden, axis=0, keepdims=True)

  # add regularization gradient contribution
  dW2 += reg * W2
  dW += reg * W

  # perform a parameter update
  W += -step_size * dW
  b += -step_size * db
  W2 += -step_size * dW2
  b2 += -step_size * db2
```

这会打印：

```
iteration 0: loss 1.098744
iteration 1000: loss 0.294946
iteration 2000: loss 0.259301
iteration 3000: loss 0.248310
iteration 4000: loss 0.246170
iteration 5000: loss 0.245649
iteration 6000: loss 0.245491
iteration 7000: loss 0.245400
iteration 8000: loss 0.245335
iteration 9000: loss 0.245292
```

现在的训练准确率是：

```python
# evaluate training set accuracy
hidden_layer = np.maximum(0, np.dot(X, W) + b)
scores = np.dot(hidden_layer, W2) + b2
predicted_class = np.argmax(scores, axis=1)
print 'training accuracy: %.2f' % (np.mean(predicted_class == y))
```

它会打印出 **98%**！我们还可以可视化决策边界：

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/eg/spiral_net.png">
  <div class="figcaption">
    神经网络分类器轻松碾压螺旋数据集。
  </div>
</div>

## 总结

我们使用了一个玩具二维数据集，并训练了线性网络和 2 层神经网络。我们看到，从线性分类器变为神经网络只涉及代码中非常少的改动。评分函数改变了形式（相差 1 行代码），反向传播也改变了形式（我们必须再执行一轮反向传播，从隐藏层传到网络的第一层）。

- 你可能想查看这段 IPython Notebook 代码 [以 HTML 呈现](http://cs.stanford.edu/people/karpathy/cs231nfiles/minimal_net.html)。
- 或者下载 [ipynb 文件](http://cs.stanford.edu/people/karpathy/cs231nfiles/minimal_net.ipynb)