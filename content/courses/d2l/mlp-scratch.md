# 多层感知机的从零开始实现

> 来源：《动手学深度学习》第二版中文版，作者 阿斯顿·张（Aston Zhang）、扎卡里·立顿（Zachary C. Lipton）、李沐、亚历山大·斯莫拉（Alexander J. Smola）及社区贡献者，[原书仓库](https://github.com/d2l-ai/d2l-zh)按 Apache-2.0 发布（其配置文件另注明正文 CC BY-SA 4.0、代码 MIT-0）。海纳协会做了改动：只保留 PyTorch 版代码与说明，转换排版与交叉引用，图片转存站内。

我们已经在[「多层感知机」一节](/courses/d2l/learn/mlp)中描述了多层感知机（MLP），现在让我们尝试自己实现一个多层感知机。为了与之前softmax回归（[「softmax 回归的从零开始实现」一节](/courses/d2l/learn/softmax-regression-scratch)）获得的结果进行比较，我们将继续使用Fashion-MNIST图像分类数据集（[「图像分类数据集」一节](/courses/d2l/learn/image-classification-dataset)）。

```python
from d2l import torch as d2l
import torch
from torch import nn
```

```python
batch_size = 256
train_iter, test_iter = d2l.load_data_fashion_mnist(batch_size)
```

## 初始化模型参数

回想一下，Fashion-MNIST中的每个图像由
$28 \times 28 = 784$个灰度像素值组成。所有图像共分为10个类别。忽略像素之间的空间结构，我们可以将每个图像视为具有784个输入特征和10个类的简单分类数据集。首先，我们将实现一个具有单隐藏层的多层感知机，它包含256个隐藏单元。注意，我们可以将这两个变量都视为超参数。通常，我们选择2的若干次幂作为层的宽度。因为内存在硬件中的分配和寻址方式，这么做往往可以在计算上更高效。

我们用几个张量来表示我们的参数。注意，对于每一层我们都要记录一个权重矩阵和一个偏置向量。跟以前一样，我们要为损失关于这些参数的梯度分配内存。

```python
num_inputs, num_outputs, num_hiddens = 784, 10, 256

W1 = nn.Parameter(torch.randn(
    num_inputs, num_hiddens, requires_grad=True) * 0.01)
b1 = nn.Parameter(torch.zeros(num_hiddens, requires_grad=True))
W2 = nn.Parameter(torch.randn(
    num_hiddens, num_outputs, requires_grad=True) * 0.01)
b2 = nn.Parameter(torch.zeros(num_outputs, requires_grad=True))

params = [W1, b1, W2, b2]
```

## 激活函数

为了确保我们对模型的细节了如指掌，我们将实现ReLU激活函数，而不是直接调用内置的`relu`函数。

```python
def relu(X):
    a = torch.zeros_like(X)
    return torch.max(X, a)
```

## 模型

因为我们忽略了空间结构，所以我们使用`reshape`将每个二维图像转换为一个长度为`num_inputs`的向量。只需几行代码就可以实现我们的模型。

```python
def net(X):
    X = d2l.reshape(X, (-1, num_inputs))
    H = relu(X@W1 + b1)  # 这里“@”代表矩阵乘法
    return (H@W2 + b2)
```

## 损失函数

由于我们已经从零实现过softmax函数（[「softmax 回归的从零开始实现」一节](/courses/d2l/learn/softmax-regression-scratch)），因此在这里我们直接使用高级API中的内置函数来计算softmax和交叉熵损失。回想一下我们之前在[「重新审视 Softmax 的实现」一节](/courses/d2l/learn/softmax-regression-concise)中对这些复杂问题的讨论。我们鼓励感兴趣的读者查看损失函数的源代码，以加深对实现细节的了解。

```python
loss = nn.CrossEntropyLoss(reduction='none')
```

## 训练

幸运的是，多层感知机的训练过程与softmax回归的训练过程完全相同。可以直接调用`d2l`包的`train_ch3`函数（参见[「softmax 回归的从零开始实现」一节](/courses/d2l/learn/softmax-regression-scratch)），将迭代周期数设置为10，并将学习率设置为0.1.

```python
num_epochs, lr = 10, 0.1
updater = torch.optim.SGD(params, lr=lr)
d2l.train_ch3(net, train_iter, test_iter, loss, num_epochs, updater)
```

为了对学习到的模型进行评估，我们将在一些测试数据上应用这个模型。

```python
d2l.predict_ch3(net, test_iter)
```

## 小结

* 手动实现一个简单的多层感知机是很容易的。然而如果有大量的层，从零开始实现多层感知机会变得很麻烦（例如，要命名和记录模型的参数）。

## 练习

1. 在所有其他参数保持不变的情况下，更改超参数`num_hiddens`的值，并查看此超参数的变化对结果有何影响。确定此超参数的最佳值。
1. 尝试添加更多的隐藏层，并查看它对结果有何影响。
1. 改变学习速率会如何影响结果？保持模型架构和其他超参数（包括轮数）不变，学习率设置为多少会带来最好的结果？
1. 通过对所有超参数（学习率、轮数、隐藏层数、每层的隐藏单元数）进行联合优化，可以得到的最佳结果是什么？
1. 描述为什么涉及多个超参数更具挑战性。
1. 如果想要构建多个超参数的搜索方法，请想出一个聪明的策略。
