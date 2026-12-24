> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — Learning Outcomes**
> * 优化复杂模型
> * 识别直线微积分或几何论证无法帮助最小化损失函数的案例
> * 应用梯度下降进行数值优化

```python
import polars as pl
import seaborn as sns
import plotly.express as px
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LinearRegression
```

## 梯度下降

到目前为止，我们已经非常熟悉选择模型和相应的损失函数，并通过选择使损失函数最小化的 $\theta$ 的值来优化参数。到目前为止，我们已经通过 $\theta$ 进行了优化

1. 使用微积分对损失函数关于 $\theta$ 取导数，将其设为 0，并求解得到 $\theta$。
2. 使用正交性的几何论证推导出 OLS 解 $\hat{\theta} = (\mathbb{X}^T \mathbb{X})^{-1}\mathbb{X}^T \mathbb{Y}$。

然而，有一点需要注意的是，我们上面使用的技术仅在做出一些重大假设时才能应用。对于微积分方法，我们假设损失函数在所有点处都可微分，并且我们可以代数地求解导数的零点；对于几何方法，OLS *仅* 适用于使用 MSE 损失的线性模型。当我们面临更复杂的模型和不同的、更复杂的损失函数时会发生什么？到目前为止我们学过的技术将不起作用，因此我们需要一种新的优化技术：**梯度下降**。

> **BIG IDEA**: 使用迭代算法数值计算损失函数的最小值。

### 最小化任意一维函数

让我们考虑一个任意函数。我们的目标是找到 $x$ 的值，使这个函数最小化。

我们如何找到 $x$ 的值来最小化以下函数？

![The arbitrary function is plotted with the minimum annotated. The function appears to be convex, and has two dips.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/arbitrary.png)

“水滴”如何知道如何到达底部？

![The arbitrary function from earlier is plotted, with a dropper dropping in a single droplet of water at an arbitrary point.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/droplets_1.png)

它将遵循阻力最小路径：

![A droplet is positioned high on a slope, with an arrow labeled "path of least resistance" pointing down the slope, parallel to the slope.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/droplets_2.png)

![The same droplet is positioned lower on the slope, also with an arrow labeled "path of least resistance" pointing down the slope, parallel to the slope.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/droplets_3.png)

![The same droplet is positioned even lower on the slope, also with an arrow labeled "path of least resistance" pointing down the slope, parallel to the slope.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/droplets_4.png)

最终，如果液滴到达局部最小值，阻力最小的路径将是停留在原地。

![The same droplet is positioned lower at the bottom of a bowl-like dip in a function curve. There is a caption saying: "Path of least resistance is to stay put!"](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/droplets_5.png)

液滴的驱动指令如下：

1. **面对** 阻力最小的路径。
2. **朝那个方向** 稍微移动一点。
3. **迭代** 直到阻力最小的路径是原地不动。

#### 深入理解梯度下降

查看该域中的函数，很明显函数的最小值发生在约 $\theta = 5.3$ 附近。让我们假装我们*看不到* 损失函数的完整视图。我们将如何猜测能最小化该函数的 $\theta$ 的值？

事实证明，函数的一阶导数可以为我们提供线索。在下图中，函数及其导数都被绘制出来，其中一阶导数等于 0 的点以浅绿色标出。

<details>
<summary>点击查看代码</summary>

```python
import plotly.graph_objects as go

def derivative_arbitrary(x):
    return (4*x**3 - 45*x**2 + 160*x - 180)/10

fig = go.Figure()
roots = np.array([2.3927, 3.5309, 5.3263])

fig.add_trace(go.Scatter(x = xs, y = arbitrary(xs), 
                         mode = "lines", name = "f"))
fig.add_trace(go.Scatter(x = xs, y = derivative_arbitrary(xs), 
                         mode = "lines", name = "df", line = {"dash": "dash"}))
fig.add_trace(go.Scatter(x = np.array(roots), y = 0*roots, 
                         mode = "markers", name = "df = zero", marker_size = 12))
fig.update_layout(font_size = 20, yaxis_range=[-1, 3])
fig.update_layout(autosize=False, width=800, height=600)
fig.show()
```

</details>

```python
import plotly.graph_objects as go

def derivative_arbitrary(x):
    return (4*x**3 - 45*x**2 + 160*x - 180)/10

fig = go.Figure()
roots = np.array([2.3927, 3.5309, 5.3263])

fig.add_trace(go.Scatter(x = xs, y = arbitrary(xs), 
                         mode = "lines", name = "f"))
fig.add_trace(go.Scatter(x = xs, y = derivative_arbitrary(xs), 
                         mode = "lines", name = "df", line = {"dash": "dash"}))
fig.add_trace(go.Scatter(x = np.array(roots), y = 0*roots, 
                         mode = "markers", name = "df = zero", marker_size = 12))
fig.update_layout(font_size = 20, yaxis_range=[-1, 3])
fig.update_layout(autosize=False, width=800, height=600)
fig.show()
```

在下图中，彩色切线显示了曲线在当前 $\theta$ 值处的局部斜率。  
红色切线表示斜率为负，绿色切线表示斜率为正。

为了降低代价，我们希望沿着下坡的方向移动。

![Graphs showing overshooting and undershooting.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/step.png)

图像展示了核心直觉：

- 当斜率为**负**时，曲线**向右下方下降**
- 当斜率为**正**时，曲线**向左下方下降**

因此：

- 负斜率 $\rightarrow$ 向右是下坡
- 正斜率 $\rightarrow$ 向左是下坡

![Graphs showing an undershot guess and then an updated guess](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/neg_step.png)

在这个例子中，斜率为负，因此增大 $\theta$ 会使我们向下坡移动。

![Graphs showing an overshot guess and then an updated guess](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/pos_step.png)

在这个例子中，斜率为正，因此减小 $\theta$ 会使我们向下坡移动。

因此，导数告诉了我们每次更新的方向：

- 负导数 $\rightarrow$ 向右移动
- 正导数 $\rightarrow$ 向左移动

#### 算法尝试 1

掌握了这一知识后，让我们试着看看能否用导数来优化该函数。

我们先对使函数最小的 $x$ 值做一个初步猜测。然后，查看函数在该 $x$ 值处的导数，并沿*相反*方向向下坡迈出一步。我们可以将这个新规则表示为递推关系：

$$x^{(t+1)} = x^{(t)} - \frac{d}{dx} f(x^{(t)})$$

把这条式子翻译成自然语言：我们通过取**上一步的猜测值**（$x^{(t)}$）并减去**函数在该点处的导数**（$\frac{d}{dx} f(x^{(t)})$），来得到在时间步 $t+1$ 对最小值点 $x$ 的**下一个猜测值**（$x^{(t+1)}$）。

下面展示了其中几步，其中旧的一步显示为半透明的点，而迈出的下一步则是绿色实心圆点。

![""](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/grad_descent_1.png)

看起来很不错！不过我们确实遇到了一个问题——一旦接近函数的最小值，我们的猜测值就会跨过最小值来回“震荡”，而始终无法到达它。

![""](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/grad_descent_2.png)

换句话说，我们在更新猜测值时每一步都迈得太大了。我们可以通过减小每一步的步幅来解决这个问题。

#### 算法尝试 2

让我们改进算法，引入**学习率（learning rate）**（有时也称为步长 step size），用来控制每次更新时移动的距离。我们用 $\alpha$ 表示学习率。

$$x^{(t+1)} = x^{(t)} - \alpha \frac{d}{dx} f(x^{(t)})$$

较小的 $\alpha$ 意味着我们将迈出较小的步子；较大的 $\alpha$ 意味着我们将迈出较大的步子。我们什么时候停止更新呢？我们在经过固定次数的更新后，或者当后续更新不再带来明显变化时停止更新。

> **note**
> 在 Data 100 中，学习率是恒定的。不过更一般地，$\alpha$ 也可以随时间推移而减小，即发生衰减（decay）。

将我们的函数更新为使用 $\alpha=0.3$ 后，我们的算法成功**收敛（converges）**（稳定在一个解上，不再发生明显变化或完全停止更新）到了最小值。

![Graphs showing the last two steps towards convergence](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/grad_descent_3.png)

### 凸性

在上面的分析中，我们重点关注了损失函数的全局最小值。你可能会好奇：那就在左边的局部最小值怎么办呢？

如果我们为 $\theta$ 选择了不同的初始猜测值，或者为学习率 $\alpha$ 选择了不同的值，我们的算法就可能会被“卡住”，收敛到局部最小值，而不是损失的真正最优值。

![A starting guess near a local minimum is annotated along with how the final guess fails to find the true global minimum](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/local.png)

如果损失函数是**凸函数（convex）**，那么梯度下降就能保证收敛并找到目标函数的全局最小值。从数学形式上讲，函数 $f$ 是凸函数当且仅当：

$$tf(a) + (1-t)f(b) \geq f(ta + (1-t)b)$$

对 $f$ 定义域中的所有 $a, b$ 以及 $t \in [0, 1]$ 都成立。

用文字来解释就是：如果你在曲线上的任意两点之间连一条直线，那么这两点之间曲线上的所有函数值都必须*位于该直线上或下方*。重要的是，凸函数的任何局部最小值同时也是它的全局最小值，因此我们可以避免算法收敛到某个并非函数最小值的驻点。

![Two graphs showing the difference between a convex and a non-convex function.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/convex.png)

总之，非凸损失函数可能会给优化带来困难。这意味着损失函数的选择是我们建模过程中的一个关键因素。事实证明，MSE *是*凸函数，这也是它成为如此受欢迎的损失函数的重要原因。只有在凸函数上，梯度下降（在给定足够迭代次数和合适步长的情况下）才能保证收敛。

### 一维梯度下降

> **术语澄清**：在之前的课程中，我们用“损失（loss）”来指代*单个*数据点上产生的误差。在实际应用中，我们通常更关心*所有*数据点上的平均误差。从现在开始，我们将“模型的损失”视为模型在整个数据集上的平均误差。这有时也被称为经验风险（empirical risk，记作 R）、代价函数（cost function）或目标函数（objective function）。$L(\theta) = R(\theta) = \frac{1}{n} \sum_{i=1}^{n} L(y_{i}, \hat{y}_{i})$

在上面的讨论中，我们针对的是某个任意函数 $f$。作为数据科学家，我们几乎总是在优化*模型*的语境下使用梯度下降——具体来说，我们希望应用梯度下降来找到*损失函数*的最小值。在建模语境下，我们的目标是通过选择使损失最小化的模型*参数*来最小化损失函数。

回顾前几节课中提到的建模工作流：

1. 定义带有某些参数 $\theta_i$ 的模型
2. 选择一个损失函数
3. 选出使数据上损失函数最小化的 $\theta_i$ 值

梯度下降是完成这最后一步任务的强大技术。通过应用梯度下降算法，我们可以为参数 $\theta_i$ 选出使模型在训练数据上损失最小的值。

在建模语境下使用梯度下降时，我们需要：

1. 对使损失最小的 $\theta_i$ 做出猜测
2. 计算损失函数 $L$ 的导数

我们可以通过将 $x$ 替换为 $\theta$、将 $f$ 替换为 $L$，把之前的梯度下降规则“翻译”过来：

$$\theta^{(t+1)} = \theta^{(t)} - \alpha \frac{d}{d\theta} L(\theta^{(t)})$$

#### 在 `tips` 数据集上应用梯度下降

为了看看实际效果，让我们考虑一个没有偏置项（截距项）的线性模型。我们希望根据餐费价格（x）预测小费（y）。为此，我们

* 选择模型：$\hat{y} = \theta_1 x$，
* 选择损失函数：$L(\theta) = MSE(\theta) = \frac{1}{n} \sum_{i=1}^n (y_i - \theta_1x_i)^2$。

让我们应用之前的 `gradient_descent` 函数，在 `tips` 数据集上优化模型。我们将尝试选出最佳参数 $\theta_i$，以根据 `total_bill` $x$ 来预测 `tip` $y$。

```python
df = sns.load_dataset("tips")
df.head()
```

```
   total_bill   tip     sex smoker  day    time  size
0       16.99  1.01  Female     No  Sun  Dinner     2
1       10.34  1.66    Male     No  Sun  Dinner     3
2       21.01  3.50    Male     No  Sun  Dinner     3
3       23.68  3.31    Male     No  Sun  Dinner     2
4       24.59  3.61  Female     No  Sun  Dinner     4
```

我们可以可视化数据集上针对不同 $\theta_1$ 取值的 MSE 大小。为了优化模型，我们希望选出能带来最低 MSE 的 $\theta_1$ 值。

要应用梯度下降，我们需要计算损失函数关于参数 $\theta_1$ 的导数。

* 给定损失函数 $L(\theta) = MSE(\theta) = \frac{1}{n} \sum_{i=1}^n (y_i - \theta_1x_i)^2$
* 对 $\theta_1$ 求导得 $\frac{\partial}{\partial \theta_{1}} L(\theta_1^{(t)}) = \frac{-2}{n} \sum_{i=1}^n (y_i - \theta_1^{(t)} x_i) x_i$
* 从而得到梯度下降更新规则
$$\theta_1^{(t+1)} = \theta_1^{(t)} - \alpha \frac{d}{d\theta_1}L(\theta_1^{(t)})$$

其中 $\alpha$ 为某一学习率。

通过代码实现这一点，我们可以可视化 `tips` 数据上的 MSE 损失。**MSE 是凸函数**，因此存在唯一的全局最小值。

<details>
<summary>点击查看代码</summary>

```python
def gradient_descent(df, initial_guess, alpha, n):
    """Performs n steps of gradient descent on df using learning rate alpha starting
       from initial_guess. Returns a numpy array of all guesses over time."""
    guesses = [initial_guess]
    current_guess = initial_guess
    while len(guesses) < n:
        current_guess = current_guess - alpha * df(current_guess)
        guesses.append(current_guess)
        
    return np.array(guesses)

def mse_single_arg(theta_1):
    """Returns the MSE on our data for the given theta1"""
    x = df["total_bill"]
    y_obs = df["tip"]
    y_hat = theta_1 * x
    return np.mean((y_hat - y_obs) ** 2)

def mse_loss_derivative_single_arg(theta_1):
    """Returns the derivative of the MSE on our data for the given theta1"""
    x = df["total_bill"]
    y_obs = df["tip"]
    y_hat = theta_1 * x
    
    return np.mean(2 * (y_hat - y_obs) * x)

loss_df = pl.DataFrame({"theta_1":np.linspace(-1.5, 1), "MSE":[mse_single_arg(theta_1) for theta_1 in np.linspace(-1.5, 1)]})

trajectory = gradient_descent(mse_loss_derivative_single_arg, -0.5, 0.0001, 100)

plt.plot(loss_df["theta_1"], loss_df["MSE"])
plt.scatter(trajectory, [mse_single_arg(guess) for guess in trajectory], c="white", edgecolor="firebrick")
plt.scatter(trajectory[-1], mse_single_arg(trajectory[-1]), c="firebrick")
plt.xlabel(r"$\theta_1$")
plt.ylabel(r"$L(\theta_1)$");

print(f"Final guess for theta_1: {trajectory[-1]}")
```

</details>

```python
def gradient_descent(df, initial_guess, alpha, n):
    """Performs n steps of gradient descent on df using learning rate alpha starting
       from initial_guess. Returns a numpy array of all guesses over time."""
    guesses = [initial_guess]
    current_guess = initial_guess
    while len(guesses) < n:
        current_guess = current_guess - alpha * df(current_guess)
        guesses.append(current_guess)
        
    return np.array(guesses)

def mse_single_arg(theta_1):
    """Returns the MSE on our data for the given theta1"""
    x = df["total_bill"]
    y_obs = df["tip"]
    y_hat = theta_1 * x
    return np.mean((y_hat - y_obs) ** 2)

def mse_loss_derivative_single_arg(theta_1):
    """Returns the derivative of the MSE on our data for the given theta1"""
    x = df["total_bill"]
    y_obs = df["tip"]
    y_hat = theta_1 * x
    
    return np.mean(2 * (y_hat - y_obs) * x)

loss_df = pl.DataFrame({"theta_1":np.linspace(-1.5, 1), "MSE":[mse_single_arg(theta_1) for theta_1 in np.linspace(-1.5, 1)]})

trajectory = gradient_descent(mse_loss_derivative_single_arg, -0.5, 0.0001, 100)

plt.plot(loss_df["theta_1"], loss_df["MSE"])
plt.scatter(trajectory, [mse_single_arg(guess) for guess in trajectory], c="white", edgecolor="firebrick")
plt.scatter(trajectory[-1], mse_single_arg(trajectory[-1]), c="firebrick")
plt.xlabel(r"$\theta_1$")
plt.ylabel(r"$L(\theta_1)$");

print(f"Final guess for theta_1: {trajectory[-1]}")
```

```
Final guess for theta_1: 0.14369554654231262
```

### 多维模型上的梯度下降

![A photo of a hilly ridge, with multiple peaks and dips, and cartoon water droplets placed at various points.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/droplets_6.png)

我们上面使用的函数是一维的——我们只是在对单个参数$\theta$最小化函数。然而，模型通常具有具有多个参数的损失函数，需要进行优化。例如，简单线性回归有2个参数：

$$
\hat{y} = \theta_0 + \theta_1x
$$

并且多元线性回归有 $p+1$ 个参数：

$$
\mathbb{\hat{Y}} = \theta_0 + \theta_1 \Bbb{X}_{:,1} + \theta_2 \Bbb{X}_{:,2} + \cdots + \theta_p \Bbb{X}_{:,p}
$$

我们需要扩展梯度下降，以便我们一次更新所有模型参数的猜测。

对于多个要优化的参数，我们考虑一个**损失曲面**，或者模型对于特定*参数值组合*的损失。

<details>
<summary>点击查看代码</summary>

```python
import seaborn as sns
import numpy as np
import polars as pl
df = pl.from_pandas(sns.load_dataset("tips"))
```

</details>

```python
import seaborn as sns
import numpy as np
import polars as pl
df = pl.from_pandas(sns.load_dataset("tips"))
```

<details>
<summary>点击查看代码</summary>

```python
import plotly.graph_objects as go

def mse_loss(theta, X, y_obs):
    y_hat = X @ theta
    return np.mean((y_hat - y_obs) ** 2)    

tips_with_bias = df.with_columns(pl.lit(1).alias("bias")).select(["bias", "total_bill"])

uvalues = np.linspace(0, 2, 10)
vvalues = np.linspace(-0.1, 0.35, 10)
(u,v) = np.meshgrid(uvalues, vvalues)
thetas = np.vstack((u.flatten(),v.flatten()))

def mse_loss_single_arg(theta):
    return mse_loss(theta, tips_with_bias, df["tip"])

MSE = np.array([mse_loss_single_arg(t) for t in thetas.T])

loss_surface = go.Surface(x=u, y=v, z=np.reshape(MSE, u.shape))

ind = np.argmin(MSE)
optimal_point = go.Scatter3d(name = "Optimal Point",
    x = [thetas.T[ind,0]], y = [thetas.T[ind,1]], 
    z = [MSE[ind]],
    marker=dict(size=10, color="red"))

fig = go.Figure(data=[loss_surface, optimal_point])
fig.update_layout(scene = dict(
    xaxis_title = "theta0",
    yaxis_title = "theta1",
    zaxis_title = "MSE"), autosize=False, width=800, height=600)

fig.show()
```

</details>

```python
import plotly.graph_objects as go

def mse_loss(theta, X, y_obs):
    y_hat = X @ theta
    return ((y_hat - y_obs) ** 2).mean()

tips_with_bias = df.with_columns(pl.lit(1).alias("bias")).select(["bias", "total_bill"])

uvalues = np.linspace(0, 2, 10)
vvalues = np.linspace(-0.1, 0.35, 10)
(u,v) = np.meshgrid(uvalues, vvalues)
thetas = np.vstack((u.flatten(),v.flatten()))

def mse_loss_single_arg(theta):
    return mse_loss(theta, tips_with_bias, df["tip"])

MSE = np.array([mse_loss_single_arg(t) for t in thetas.T])

loss_surface = go.Surface(x=u, y=v, z=np.reshape(MSE, u.shape))

ind = np.argmin(MSE)
optimal_point = go.Scatter3d(name = "Optimal Point",
    x = [thetas.T[ind,0]], y = [thetas.T[ind,1]], 
    z = [MSE[ind]],
    marker=dict(size=10, color="red"))

fig = go.Figure(data=[loss_surface, optimal_point])
fig.update_layout(scene = dict(
    xaxis_title = "theta0",
    yaxis_title = "theta1",
    zaxis_title = "MSE"), autosize=False, width=800, height=600)

fig.show()
```

我们还可以从上方使用等高线图可视化损失曲面的鸟瞰图：

<details>
<summary>点击查看代码</summary>

```python
contour = go.Contour(x=u[0], y=v[:, 0], z=np.reshape(MSE, u.shape))
fig = go.Figure(contour)
fig.update_layout(
    xaxis_title = "theta0",
    yaxis_title = "theta1", autosize=False, width=800, height=600)

fig.show()
```

</details>

```python
contour = go.Contour(x=u[0], y=v[:, 0], z=np.reshape(MSE, u.shape))
fig = go.Figure(contour)
fig.update_layout(
    xaxis_title = "theta0",
    yaxis_title = "theta1", autosize=False, width=800, height=600)

fig.show()
```

#### 梯度向量

与之前一样，损失函数的导数告诉我们通往最小值的最佳方向。

在二维（或更高维）曲面上，最佳的下降方向（梯度方向）是由一个*向量*来描述的。

![3D loss surface](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/loss_surface.png)

> **tip — 数学旁注：偏导数**
> - 对于包含多个变量的方程，我们通过每次只对其中一个变量求导来求**偏导数（partial derivative）**。偏导数用符号 $\partial$ 表示。直观地说，我们想观察在保持其他变量不变的情况下，仅改变一个变量时函数如何变化。
> - 以 $f(x, y) = 3x^2 + y$ 为例，
>    - 将 $y$ 视为常数并对 $x$ 求偏导，得到 $\frac{\partial f}{\partial x} = 6x$
>    - 将 $x$ 视为常数并对 $y$ 求偏导，得到 $\frac{\partial f}{\partial y} = 1$

对于参数值*向量* $\vec{\theta} = \begin{bmatrix}
           \theta_{0} \\
           \theta_{1} \\
         \end{bmatrix}$，我们求损失函数关于每个参数的*偏导数*：$\frac{\partial L}{\partial \theta_0}$ 和 $\frac{\partial L}{\partial \theta_1}$。

> 例如，考虑二维函数：$f(\theta_0, \theta_1) = 8 \theta_0^2 + 3\theta_0\theta_1$
> 对于二元函数 $f(\theta_0, \theta_1)$，我们定义梯度

$$
\begin{aligned}
\frac{\partial f}{\partial \theta_{0}} &= 16\theta_0 + 3\theta_1 \\
\frac{\partial f}{\partial \theta_{1}} &= 3\theta_0 \\
\nabla_{\vec{\theta}} f(\vec{\theta}) &=  \begin{bmatrix} 16\theta_0 + 3\theta_1 \\ 3\theta_0 \\ \end{bmatrix}
\end{aligned}
$$

因此，一个包含 $p+1$ 个变量的一般函数的**梯度向量**为

$$\nabla_{\vec{\theta}} L =  \begin{bmatrix} \frac{\partial L}{\partial \theta_0} \\ \frac{\partial L}{\partial \theta_1} \\ \vdots \\ \frac{\partial L}{\partial \theta_p} \end{bmatrix}$$

回顾一维情况，例如，如果 $\frac{dy}{dx} = -5$，那么增大 $x$ 会使 $y$ 减小，而减小 $x$ 会使 $y$ 增大。

一维情况下的梯度可以写作：

$$
\nabla y = \frac{dy}{dx} = -5
$$

写成向量形式，梯度可以表示为：

$$
[-5]
$$

该向量指向 $y$ 最速上升的方向。对应的单位上升方向为：

$$
[-1]
$$

最速下降方向由负梯度给出：

$$
-\nabla y = 5
$$

它指向 $x$ 的正方向。

设 $L(\theta_1, \theta_2, \dots, \theta_n)$ 为一个损失函数。其梯度为：

$$
\nabla L =
\left(
\frac{\partial L}{\partial \theta_1},
\frac{\partial L}{\partial \theta_2},
\dots,
\frac{\partial L}{\partial \theta_n}
\right)
$$

如果 $\frac{\partial L}{\partial \theta_i} > 0$，那么增大 $\theta_i$ 会使 $L$ 增大，因此为了减小 $L$，我们应当减小 $\theta_i$。我们可以通过减去正值 $\frac{\partial L}{\partial  \theta_i}$ 来实现这一点。

如果 $\frac{\partial L}{\partial \theta_i} < 0$，那么增大 $\theta_i$ 会使 $L$ 减小，因此为了减小 $L$，我们应当增大 $\theta_i$。我们可以通过减去负值 $\frac{\partial L}{\partial  \theta_i}$ 来实现这一点。

直观来看，梯度在三维损失曲面上的表示如下图所示：

![3D loss surface showing parameters theta-0 and theta-1, with a gradient vector pointing in the direction of steepest descent (downhill).](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/3D_Loss.png)

![Contour plot (top-down view) of the loss surface showing gradient components along theta-0 and theta-1 directions.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/2D_loss.png)

对于足够小的学习率 $\eta > 0$，沿着梯度方向移动会增大损失。因此，为了最小化损失，我们沿着梯度的反方向移动：

至此我们可以看到，无论是在一维还是多维情形下，利用梯度来指导下一步移动的核心思想都是相同的。因此，我们可以自然地将一维情形中的更新规则推广到多维。

* 回顾我们的一维更新规则：$\theta^{(t+1)} = \theta^{(t)} - \alpha \frac{d}{d\theta}L(\theta^{(t)})$
* 对于具有多个参数的模型，我们使用向量来进行表示与运算：

$$
\begin{bmatrix}
           \theta_{0}^{(t+1)} \\
           \theta_{1}^{(t+1)} \\
           \vdots
         \end{bmatrix} = \begin{bmatrix}
           \theta_{0}^{(t)} \\
           \theta_{1}^{(t)} \\
           \vdots
         \end{bmatrix} - \alpha \begin{bmatrix}
           \frac{\partial L}{\partial \theta_{0}} \\
           \frac{\partial L}{\partial \theta_{1}} \\
           \vdots \\
         \end{bmatrix}
$$

* 写成更紧凑的形式：$\vec{\theta}^{(t+1)} = \vec{\theta}^{(t)} - \alpha \nabla_{\vec{\theta}} L(\theta^{(t)})$

  * $\theta$ 是包含模型权重的向量
  * $L$ 是损失函数
  * $\alpha$ 是学习率（这里我们采用常数，但其他技术会使用随时间递减的 $\alpha$）
  * $\vec{\theta}^{(t)}$ 是 $\theta$ 的当前值
  * $\vec{\theta}^{(t+1)}$ 是 $\theta$ 的下一个值
  * $\nabla_{\vec{\theta}} L(\vec{\theta}^{(t)})$ 是在当前 $\theta$ 处计算的损失函数梯度：$\frac{1}{n}\sum_{i=1}^{n}\nabla_{\vec{\theta}} l(y_i, f_{\vec{\theta}^{(t)}}(X_i))$

注意，$-\nabla_{\vec{\theta}} L$ 指向了我们应当移动 $\vec{\theta}$ 以使损失下降最快的方向。

现在让我们通过一个例子来演示如何计算和更新梯度向量。假设我们的模型和损失函数分别为：

$$
\begin{aligned}
f_{\vec{\theta}}(\vec{x}) &= \vec{x}^T\vec{\theta} = \theta_0x_0 + \theta_1x_1
\\l(y, \hat{y}) &= (y - \hat{y})^2
\end{aligned}
$$

将 $f_{\vec{\theta}}(\vec{x})$ 代入 $\hat{y}$，我们的损失函数变为 $l(\vec{\theta}, \vec{x}, y_i) = (y_i - \theta_0x_0 - \theta_1x_1)^2$。

为了计算梯度向量，我们可以先求损失函数关于 $\theta_0$ 的偏导数：$\frac{\partial}{\partial \theta_{0}} l(\vec{\theta}, \vec{x}, y_i) = 2(y_i - \theta_0x_0 - \theta_1x_1)(-x_0)$

现在我们对 $\theta_1$ 做同样的求导：$\frac{\partial}{\partial \theta_{1}} l(\vec{\theta}, \vec{x}, y_i) = 2(y_i - \theta_0x_0 - \theta_1x_1)(-x_1)$

把它们合起来，我们的梯度向量为：

$$\nabla_{\theta} l(\vec{\theta}, \vec{x}, y_i) =  \begin{bmatrix} -2(y_i - \theta_0x_0 - \theta_1x_1)(x_0) \\ -2(y_i - \theta_0x_0 - \theta_1x_1)(x_1) \end{bmatrix}$$

记住，我们需要不断更新 $\theta$，直到算法**收敛（converge）**到一个解并停止大幅更新（甚至完全不再更新）。在更新 $\theta$ 时，我们会设定固定的更新次数，后续的更新幅度将会非常小（我们不会对 $\theta$ 做出很大改变）。

### 随机（小批量）梯度下降

严格来说，我们上面推导出的算法称为**批量梯度下降（batch gradient descent）**。在算法的每一次迭代中，损失函数的导数都会在包含全部 $n$ 个数据点的*整个*批次上进行计算。虽然这一更新规则在理论上表现良好，但在大多数情况下并不实用。对于大型数据集（可能包含数十亿个数据点），在全部数据上求取梯度的计算开销极其庞大；由于单次更新十分缓慢，梯度下降的收敛速度也会变慢。

**随机（小批量）梯度下降（Stochastic (mini-batch) gradient descent）** 试图解决这一问题。在随机梯度下降中，每次更新只使用完整数据集的一个*样本*。我们仅利用该数据样本来估计损失曲面的真实梯度。**批大小（batch size）**是指每次抽样中所使用的数据点数量。抽样策略通常采用不放回抽样（先将数据打乱，然后逐批选取指定批大小的样本）。

完整遍历一次全部数据称为一个**训练轮次（training epoch）**。将数据打乱后，在随机梯度下降的单个**训练轮次**中，我们：

* 在前 x% 的数据上计算梯度，并更新参数估计值。
* 在接下来的 x% 数据上计算梯度，并更新参数估计值。
* $\dots$
* 在最后 x% 的数据上计算梯度，并更新参数估计值。

在单个训练轮次中，每个数据点都会出现一次。随后我们会执行多个训练轮次，直到结果令人满意为止。

批量梯度下降是一种确定性技术——由于每次更新迭代都使用整个数据集，算法总是朝着损失曲面的最小值前进。相比之下，随机梯度下降包含了一定的随机性。由于每次迭代只使用完整数据的一个子集来更新 $\vec{\theta}$ 的估计值，算法在单次更新时有可能并不朝向真实的损失最小值移动。但从长远来看，这些随机方法仍然应该会收敛到最优解。

下图展示了损失曲面的俯视“鸟瞰图”。可以看到，批量梯度下降沿着一条直接的路径朝向最优的 $\hat{\theta}$ 移动。相比之下，随机梯度下降在通往损失曲面最小值的路径上会“四处跳跃”。这正反映了每个更新步骤中抽样过程的随机性。

![Comparison of batch gradient descent and stochastic gradient descent. Batch gradient descent moves smoothly whereas stochastic gradient descent bounces back and forth.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/stochastic.png)

### 批量、小批量与随机梯度下降

单步梯度下降的时间复杂度仅为 $O(nd)$，其中 $n$ 是样本数（行数），$d$ 是特征数（列数）。

![Complexity of gradient descent is O(nd)](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/complexity_grad_descent.png)

假设我们运行 $T$ 次迭代，最终的时间复杂度就是 $O(Tnd)$。通常情况下，$n$ 远大于 $T$ 和 $d$。我们如何利用 Data 100 中学过的技术来降低该算法的开销呢？我们真的需要使用全部 $n$ 个数据点吗？不需要！相反，我们可以使用随机梯度下降。

我们知道真实梯度 $\nabla_{\vec{\theta}} L (\vec{\theta^{(t)}}) = \frac{1}{n}\sum_{i=1}^{n}\nabla_{\vec{\theta}} l(y_i, f_{\vec{\theta}^{(t)}}(X_i))$ 的时间复杂度为 $O(nd)$。与其使用全部 $n$ 个样本来计算损失曲面的真实梯度，不如让我们使用数据的**概率样本（probability sample）**来**近似梯度**！

假设我们从 $n$ 个数据点中抽取 $b$ 条记录（$s_1, \cdots, s_b$）。我们新的（随机）梯度下降函数将为：$\nabla_{\vec{\theta}} L (\vec{\theta}^{(t)}) \approx \frac{1}{\textcolor{red}{b}}\sum_{i=1}^{\textcolor{red}{b}}\nabla_{\vec{\theta}} l(y_{\textcolor{red}{s_i}}, f_{\vec{\theta}^{(t)}}(X_{\textcolor{red}{s_i}}))$，现在的时间复杂度降为 $O(bd)$，快得多！有关正规方程计算复杂度的更多内容，请参阅 [OLS](https://ds100.org/course-notes/ols/) 章节的拓展部分。

> **提示 — 我们如何决定小批量大小（$b$），即样本中的数据点数量？**
> 小批量大小通常**较小**。
>
> 原始的随机梯度下降算法使用 $b=1$，即每次*只使用一个样本*来近似梯度。
> 在选择 $b$ 时，有几个因素需要考虑：
>   - 更大的 $b$：更好的*梯度估计*、*并行性*以及其他*系统因素*，但随着复杂度的增加，收益也会迅速递减
>   - 更小的 $b$：速度更快，且*更新更频繁*
>
> 如何权衡批大小与时间复杂度取决于数据科学家的判断。
>
> 随机梯度下降帮助我们仅使用这一小部分数据样本来*估计*损失曲面的真实梯度，从而使我们能够更快地计算梯度。为了抽取数据，我们可以采用两种抽样策略：
>
> 1. **打乱数据**，并按批大小每次依次选取记录。
> 2. 为每次梯度计算抽取一个**简单随机样本**。

总结我们的两种梯度下降技术：

- **（批量）梯度下降**：GD 基于完整批次（整个数据集）计算**真实**的下降方向，并始终朝着损失的真实最小值下降。虽然准确，但计算代价往往很高。

![Example of batch gradient descent being calculated.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/gd.png)

- **（小批量）随机梯度下降**：SGD 基于小批量（数据集的一个子集）来**近似**真实的梯度下降。它在每次更新时不一定严格朝着真实最小值下降，但通常比批量梯度下降的计算开销更低。之所以称为小批量，是因为我们从完整批次中创建了一个更小的随机样本来运行 SGD。

![Example of stochastic gradient descent being calculated.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/sgd.png)

总结批大小的权衡：

|  | 较小的批大小 | 较大的批大小 |
| -- | -- | -- |
| **优点** | 梯度更新更频繁 | 利用硬件加速提升整体系统性能，且梯度更新质量更高 |
| **缺点** | 梯度估计的波动性更大 | 梯度更新频率较低 |

典型的做法是设置批大小以确保充分利用硬件资源。

## [拓展] `PyTorch` 中的随机梯度下降

虽然这部分内容超出了 Data 100 的考试范围，但如果你打算从事数据科学相关职业，它会非常有用！

在实践中，计算梯度和实现梯度下降时通常会使用 `PyTorch` 等软件包。你通常会遵循以下三个主要步骤：

1. 抽取一批数据。
2. 计算损失与梯度。
3. 不断更新梯度，直到达到对真实梯度的合适估计。

![Code for using pytorch to calculate stochastic gradient descent.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/gradient_descent/images/pytorchsgd.png)

如果你想了解更多，这篇 [Intro to PyTorch tutorial](https://pytorch.org/tutorials/beginner/deep_learning_60min_blitz.html) 是很好的入门资源！
