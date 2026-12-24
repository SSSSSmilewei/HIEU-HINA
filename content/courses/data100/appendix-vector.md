> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

# 向量空间复习

## 向量的定义

向量由长度和方向定义。

![vectors.png](https://raw.githubusercontent.com/DS-100/textbook/master/content/ch/a02/vectors.png)

注意 $\vec{x}$ 和 $\vec{y}$ 具有相同的长度和方向。它们是等向量。

## 向量的数乘与加法

缩放向量是指改变它的长度。

![scaling.png](https://raw.githubusercontent.com/DS-100/textbook/master/content/ch/a02/scaling.png)

请注意 $\vec{2x}$ 和 $\vec{y}$ 虽然方向相同但长度不同。它们不相等。

要添加两个向量 $\vec{y} + \vec{z}$，根据 $\vec{y}$ 的长度走一步，然后立即根据 $\vec{z}$ 的长度再走一步（或反之亦然）。这也称为三角形法，即将一个向量的初始点放在另一个向量的终点上。

![adding.png](https://raw.githubusercontent.com/DS-100/textbook/master/content/ch/a02/adding.png)

## 向量记法

向量通常用笛卡尔坐标表示。

![notation.png](https://raw.githubusercontent.com/DS-100/textbook/master/content/ch/a02/notation.png)

$$
\vec{x} = \begin{bmatrix} 1 \\ 4  \end{bmatrix} , \quad
   \vec{y} = \begin{bmatrix} 3 \\ 2  \end{bmatrix} , \quad 
   \vec{z} = \begin{bmatrix} 4 \\ 0  \end{bmatrix}
$$

在此记法中，我们之前看到的算术运算变得非常简单。

$$
\vec{2x} = \begin{bmatrix} 2 \\ 8  \end{bmatrix} , \quad
   \vec{-0.5z} = \begin{bmatrix} -2 \\ 0  \end{bmatrix} , \quad
   \vec{2x + -0.5z} = \begin{bmatrix} 0 \\ 8  \end{bmatrix}
$$

![notation_arithmetic.png](https://raw.githubusercontent.com/DS-100/textbook/master/content/ch/a02/notation_arithmetic.png)

向量可以按元素逐一相加和缩放：

$$
a \vec{x} + b \vec{y} = \begin{bmatrix} a \ x_1 & + & b \  y_1 \\
                                            & \vdots & \\
                                          a \  x_n & + & b \  y_n
                          \end{bmatrix}
$$

## $\vec{1}$ 向量

在任意 $d$ 维空间中，$\vec{1}$ 是元素全为 $1$ 的向量：
$\begin{bmatrix} 1 \\ \vdots \\ 1  \end{bmatrix}$

## 向量组的张成空间

一组向量 $\{\vec{v_1}, \vec{v_2}, \dots, \vec{v_p}\}$ 的张成是所有可能线性组合的集合。对于这些 $p$ 个向量：

$$ \{ c_1 \ \vec{v_1} + c_2 \ \vec{v_2} + \dots + c_p \ \vec{v_p} \ : \ \forall c_i \in F\}$$

where $F$ 是向量空间的域（超出范围）。

## 向量空间

向量空间 $V$ 是向量集 $\{\vec{v_1}, \vec{v_2}, \dots, \vec{v_p}\}$ 的跨度，其中每个 $\vec{v_i}$ 都是 $n \times 1$ 维列向量。

## 向量子空间

向量空间 $V$ 的子空间 $U$ 是向量集 $\{\vec{u_1}, \dots, \vec{u_q}\}$ 的跨度，其中每个 $\vec{u_i} \in V$。 这意味着 $U$ 中的每个向量也在 $V$ 中。

## 向量之间的夹角

当你将任意两个向量的端点对齐而不改变它们的方向时，你可以测量它们之间的角度。

![angle.png](https://raw.githubusercontent.com/DS-100/textbook/master/content/ch/a02/angle.png)

## 向量的长度

直觉在 $\mathbb{R}^2$ 中：

回想一下两个向量相加的三角形方法。如果我们将两个垂直的向量 $\vec{a} + \vec{b}$ 在 $\mathbb{R}^2$ 中相加，那么我们就知道结果向量将是斜边。在这种情况下，我们也知道 $\vec{a} + \vec{b}$ 的长度将遵循勾股定理： $\sqrt{a^2 + b^2}$。

![length.png](https://raw.githubusercontent.com/DS-100/textbook/master/content/ch/a02/length.png)

向量 $\vec{v} \in \mathbb{R}^n$ 长度的通用公式：

$$
\begin{aligned} || \vec{v} || \quad
&=  \quad \sqrt{v_1^2 + v_2^2 + \dots + v_n^2}  \\
&= \quad \sqrt{\vec{v} \cdot \vec{v}}
\end{aligned}
$$

其中最终运算符是点积。

$$
\begin{aligned}
\vec{x} \cdot \vec{y} \quad 
&= \quad x_1 \ y_1 + x_2 \ y_2 + \dots + x_n \ y_n \\
&= \quad||x|| \ ||y|| \ \cos{\theta}
\end{aligned}
$$

第一个表达式被称为点积的代数定义，第二个是几何定义。请注意，点积是对于$\mathbb{R}^n$中向量定义的内积。

## 两个向量之间的距离

$$dist(\vec{x},\vec{y}) \quad = \quad || \vec{x} - \vec{y} ||$$

![distance.png](https://raw.githubusercontent.com/DS-100/textbook/master/content/ch/a02/distance.png)

## 正交向量

对于两个非零向量要正交，它们必须满足$\vec{x} \cdot \vec{y} = 0$的性质。由于它们具有非零长度，两个向量要正交的唯一方式是$\cos{\theta} = 0$。满足$\theta$的一个例子是90度，我们熟悉的直角。

## 向量的投影

要将一个向量 $\vec{x}$ 投影到另一个向量 $\vec{y}$，我们需要找到 $k \ \vec{y}$，它最接近 $\vec{x}$。

![projection.png](https://raw.githubusercontent.com/DS-100/textbook/master/content/ch/a02/projection.png)

根据勾股定理，我们知道$k$必须是这样一个标量，使得$\vec{x} - k \ \vec{y}$与$\vec{y}$垂直，因此$k \ \vec{y}$是$\vec{x}$在$\vec{y}$上的（正交）投影。

同样，要将一个向量$\vec{x}$投影到由某些向量$\{\vec{v_1}, \vec{v_2}, \dots, \vec{v_p}\}$组成的任意向量空间上，我们仍需找到最接近$\vec{x}$的线性组合$k_1 \ \vec{v_1} + k_2 \ \vec{v_2} + \dots + k_p \ \vec{v_p}\}$。

![proj2d.png](https://raw.githubusercontent.com/DS-100/textbook/master/content/ch/a02/proj2d.png)
