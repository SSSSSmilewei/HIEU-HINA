> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自斯坦福 CS231n 官方课程讲义（cs231n.github.io，课程组维护；作者 Andrej Karpathy、Justin Johnson、李飞飞等），由抓取脚本自官方仓库原样获取、未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。网站与讲义 © 斯坦福 CS231n 课程组，MIT 许可；原文见 cs231n.github.io，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。

- [引言](#intro)
- [简单表达式，解释梯度](#grad)
- [复合表达式，链式法则，反向传播](#backprop)
- [反向传播的直观理解](#intuitive)
- [模块化：Sigmoid 示例](#sigmoid)
- [实践中的反向传播：分阶段计算](#staged)
- [反向流动中的模式](#patterns)
- [向量化操作的梯度](#mat)
- [总结](#summary)

<a name='intro'></a>

### 引言

**动机**。在本节中，我们将培养对**反向传播**的直观理解的专业能力，反向传播是一种通过递归应用**链式法则**来计算表达式梯度的方法。理解这一过程及其细微之处，对于你理解、有效开发、设计和调试神经网络至关重要。

**问题陈述**。本节研究的核心问题如下：给定某个函数 \\(f(x)\\)，其中 \\(x\\) 是输入向量，我们关心计算 \\(f\\) 在 \\(x\\) 处的梯度（即 \\(\nabla f(x)\\) ）。

**动机**。回想一下，我们之所以关注这个问题，主要原因是在神经网络这一特定情形中，\\(f\\) 将对应于损失函数（ \\(L\\) ），而输入 \\(x\\) 将由训练数据和神经网络权重组成。例如，损失可以是 SVM 损失函数，输入既是训练数据 \\((x_i,y_i), i=1 \ldots N\\)，也是权重和偏置 \\(W,b\\)。注意（正如机器学习中通常的情况），我们将训练数据视为给定且固定的，而将权重视为我们可以控制的变量。因此，尽管我们可以轻松地使用反向传播来计算输入样本 \\(x_i\\) 上的梯度，但在实践中我们通常只计算参数（例如 \\(W,b\\)）的梯度，以便用它执行参数更新。然而，正如我们将在课程后面看到的，\\(x_i\\) 上的梯度有时仍然有用，例如用于可视化和解释神经网络可能在做什么。

如果你正在学习本课程，并且已经能够熟练地用链式法则推导梯度，我们仍然鼓励你至少浏览一下本节，因为它呈现了一种很少被展开阐述的视角：将反向传播视为实值电路中的反向流动，而你获得的任何洞见都可能在整个课程中帮助你。

<a name='grad'></a>

### 简单表达式与梯度的解释

让我们从简单的例子开始，以便为更复杂的表达式建立记号与约定。考虑两个数 \\(f(x,y) = x y\\) 的简单乘法函数。对任一输入求偏导数只是简单的微积分问题：

$$
f(x,y) = x y \hspace{0.5in} \rightarrow \hspace{0.5in} \frac{\partial f}{\partial x} = y \hspace{0.5in} \frac{\partial f}{\partial y} = x 
$$

**解释**。请记住导数告诉你的信息：它们表示函数在某个特定点附近无穷小区域内关于该变量的变化率：

$$
\frac{df(x)}{dx} = \lim_{h\ \to 0} \frac{f(x + h) - f(x)}{h}
$$

一个技术性说明是：左侧的除号与右侧的除号不同，并不是除法。相反，这种记号表示算子 \\(  \frac{d}{dx} \\) 作用于函数 \\(f\\)，并返回另一个函数（导数）。理解上述表达式的一个好方法是：当 \\(h\\) 非常小时，函数可以被一条直线很好地近似，而导数就是该直线的斜率。换句话说，对每个变量的导数告诉你整个表达式对其值的敏感度。例如，如果 \\(x = 4, y = -3\\)，那么 \\(f(x,y) = -12\\)，且关于 \\(x\\) 的导数为 \\(\frac{\partial f}{\partial x} = -3\\)。这告诉我们，如果我们把这个变量的值增加一个很小的量，对整个表达式的影响将是使其减小（由于负号），并且减小量是该量的三倍。这可以通过重新排列上述方程（ \\( f(x + h) = f(x) + h \frac{df(x)}{dx} \\) ）看出。类似地，由于 \\(\frac{\partial f}{\partial y} = 4\\)，我们预期将 \\(y\\) 的值增加某个非常小的量 \\(h\\) 也会增加函数的输出（由于正号），并且增加量为 \\(4h\\)。

> 对每个变量的导数告诉你整个表达式对其值的敏感度。

如前所述，梯度 \\(\nabla f\\) 是偏导数组成的向量，因此我们有 \\(\nabla f = [\frac{\partial f}{\partial x}, \frac{\partial f}{\partial y}] = [y, x]\\)。尽管梯度在技术上是向量，但为简单起见，我们经常会使用诸如 *“x 上的梯度”* 这样的说法，而不是技术上正确的短语 *“x 上的偏导数”*。

我们也可以推导加法运算的导数：

$$
f(x,y) = x + y \hspace{0.5in} \rightarrow \hspace{0.5in} \frac{\partial f}{\partial x} = 1 \hspace{0.5in} \frac{\partial f}{\partial y} = 1
$$

也就是说，对 \\(x,y\\) 的导数都是 1，无论 \\(x,y\\) 的值是什么。这是合理的，因为增大 \\(x,y\\) 中的任意一个都会增大 \\(f\\) 的输出，而该增大的速率与 \\(x,y\\) 的实际取值无关（不同于上面的乘法情形）。我们在课程中会经常使用的最后一个函数是 *max* 运算：

$$
f(x,y) = \max(x, y) \hspace{0.5in} \rightarrow \hspace{0.5in} \frac{\partial f}{\partial x} = \mathbb{1}(x >= y) \hspace{0.5in} \frac{\partial f}{\partial y} = \mathbb{1}(y >= x)
$$

也就是说，（次）梯度在较大的那个输入上为 1，在另一个输入上为 0。直观地说，如果输入是 \\(x = 4,y = 2\\)，那么 max 为 4，并且函数对 \\(y\\) 的取值不敏感。也就是说，如果我们把它增大一个极小量 \\(h\\)，函数仍会输出 4，因此梯度为零：没有影响。当然，如果我们把 \\(y\\) 改变一个很大的量（例如大于 2），那么 \\(f\\) 的值会改变，但导数并不能告诉我们这种大幅改变对函数输入的影响；它们只对输入上微小、无穷小的变化提供信息，正如其定义中的 \\(\lim_{h \rightarrow 0}\\) 所表明的那样。

<a name='backprop'></a>

### 使用链式法则的复合表达式

现在让我们开始考虑涉及多个复合函数的更复杂表达式，例如 \\(f(x,y,z) = (x + y) z\\)。这个表达式仍然足够简单，可以直接求导，但我们将对它采用一种特定的方法，这有助于理解反向传播背后的直觉。特别地，注意这个表达式可以分解为两个表达式：\\(q = x + y\\) 和 \\(f = q z\\)。此外，如上一节所示，我们知道如何分别计算这两个表达式的导数。\\(f\\) 只是 \\(q\\) 与 \\(z\\) 的乘法，因此 \\(\frac{\partial f}{\partial q} = z, \frac{\partial f}{\partial z} = q\\)；而 \\(q\\) 是 \\(x\\) 与 \\(y\\) 的加法，因此 \\( \frac{\partial q}{\partial x} = 1, \frac{\partial q}{\partial y} = 1 \\)。然而，我们不一定关心中间值 \\(q\\) 上的梯度——\\(\frac{\partial f}{\partial q}\\) 的值并没有用。相反，我们最终感兴趣的是 \\(f\\) 关于其输入 \\(x,y,z\\) 的梯度。**链式法则**告诉我们，将这些梯度表达式“链接”在一起的正确方式是通过乘法。例如，\\(\frac{\partial f}{\partial x} = \frac{\partial f}{\partial q} \frac{\partial q}{\partial x} \\)。在实践中，这不过是把保存这两个梯度的两个数相乘。让我们通过一个例子来看看：

```python
# set some inputs
x = -2; y = 5; z = -4

# perform the forward pass
q = x + y # q becomes 3
f = q * z # f becomes -12

# perform the backward pass (backpropagation) in reverse order:
# first backprop through f = q * z
dfdz = q # df/dz = q, so gradient on z becomes 3
dfdq = z # df/dq = z, so gradient on q becomes -4
dqdx = 1.0
dqdy = 1.0
# now backprop through q = x + y
dfdx = dfdq * dqdx  # The multiplication here is the chain rule!
dfdy = dfdq * dqdy  
```

我们得到了关于变量 `[dfdx,dfdy,dfdz]` 的梯度，它告诉我们变量 `x,y,z` 对 `f` 的敏感度！这是反向传播最简单的例子。接下来，我们将使用一种更简洁的记号，省略 `df` 前缀。例如，我们将直接写 `dq` 而不是 `dfdq`，并始终假设梯度是在最终输出上计算的。

这个计算也可以用电路图很好地可视化：

<div class="fig figleft fighighlight">
<svg style="max-width: 420px" viewbox="0 0 420 220"><defs><marker id="arrowhead" refX="6" refY="2" markerWidth="6" markerHeight="4" orient="auto"><path d="M 0,0 V 4 L6,2 Z"></path></marker></defs><line x1="40" y1="30" x2="110" y2="30" stroke="black" stroke-width="1"></line><text x="45" y="24" font-size="16" fill="green">-2</text><text x="45" y="47" font-size="16" fill="red">-4</text><text x="35" y="24" font-size="16" text-anchor="end" fill="black">x</text><line x1="40" y1="100" x2="110" y2="100" stroke="black" stroke-width="1"></line><text x="45" y="94" font-size="16" fill="green">5</text><text x="45" y="117" font-size="16" fill="red">-4</text><text x="35" y="94" font-size="16" text-anchor="end" fill="black">y</text><line x1="40" y1="170" x2="110" y2="170" stroke="black" stroke-width="1"></line><text x="45" y="164" font-size="16" fill="green">-4</text><text x="45" y="187" font-size="16" fill="red">3</text><text x="35" y="164" font-size="16" text-anchor="end" fill="black">z</text><line x1="210" y1="65" x2="280" y2="65" stroke="black" stroke-width="1"></line><text x="215" y="59" font-size="16" fill="green">3</text><text x="215" y="82" font-size="16" fill="red">-4</text><text x="205" y="59" font-size="16" text-anchor="end" fill="black">q</text><circle cx="170" cy="65" fill="white" stroke="black" stroke-width="1" r="20"></circle><text x="170" y="70" font-size="20" fill="black" text-anchor="middle">+</text><line x1="110" y1="30" x2="150" y2="65" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="110" y1="100" x2="150" y2="65" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="190" y1="65" x2="210" y2="65" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="380" y1="117" x2="450" y2="117" stroke="black" stroke-width="1"></line><text x="385" y="111" font-size="16" fill="green">-12</text><text x="385" y="134" font-size="16" fill="red">1</text><text x="375" y="111" font-size="16" text-anchor="end" fill="black">f</text><circle cx="340" cy="117" fill="white" stroke="black" stroke-width="1" r="20"></circle><text x="340" y="127" font-size="20" fill="black" text-anchor="middle">*</text><line x1="280" y1="65" x2="320" y2="117" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="110" y1="170" x2="320" y2="117" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="360" y1="117" x2="380" y2="117" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line></svg>

<div class="figcaption">
  左侧的实值 <i>"电路"</i> 展示了该计算的可视化表示。<b>前向传播</b> 从输入到输出计算值（以绿色显示）。<b>反向传递</b> 随后执行反向传播，它从末端开始，递归地应用链式法则来计算梯度（以红色显示），一直计算到电路的输入。可以认为梯度是沿着电路反向流动的。
</div>
<div style="clear:both;"></div>
</div>

<a name='intuitive'></a>

### 反向传播的直观理解

请注意，反向传播是一个优美的局部过程。电路图中的每个门都会接收一些输入，并能立即计算两件事：1. 它的输出值，以及 2. 它的输出相对于其输入的*局部*梯度。请注意，这些门可以完全独立地做到这一点，而无需了解它们所嵌入的完整电路的任何细节。然而，一旦前向传播结束，在反向传播过程中，门最终会得知其输出值对整个电路最终输出的梯度。链式法则表明，门应该取该梯度，并将其乘入它通常为其所有输入计算的每个梯度中。

> 由于链式法则，这个额外的乘法（对每个输入而言）可以把一个单独且相对无用的门变成复杂电路（例如整个神经网络）中的一个齿轮。

让我们再次参考这个例子，来直观理解它是如何工作的。加法门接收到输入 [-2, 5] 并计算出输出 3。由于该门执行的是加法运算，它对其两个输入的局部梯度都是 +1。电路的其余部分计算出了最终值 -12。在反向传播过程中，链式法则会沿着电路递归地向后应用，加法门（它是乘法门的一个输入）得知其输出的梯度为 -4。如果我们把电路拟人化为希望输出更高的值（这有助于直观理解），那么我们可以认为电路“希望”加法门的输出更低（因为负号），并以 4 的*力*。为了继续递归并链接梯度，加法门取该梯度并将其乘到其所有输入的局部梯度上（使 **x** 和 **y** 上的梯度都变为 1 * -4 = -4）。注意这产生了预期的效果：如果 **x,y** 减小（响应它们的负梯度），那么加法门的输出就会减小，这反过来又使乘法门的输出增大。

因此，反向传播可以看作门之间通过梯度信号相互通信，告诉彼此它们希望自己的输出增大还是减小（以及有多强烈），从而使最终输出值更高。

<a name='sigmoid'></a>

### 模块化：Sigmoid 示例

我们上面介绍的门相对来说是任意的。任何类型的可微函数都可以充当门，并且我们可以将多个门组合成一个门，或者在方便时将一个函数分解成多个门。让我们看另一个能说明这一点的表达式：

$$
f(w,x) = \frac{1}{1+e^{-(w_0x_0 + w_1x_1 + w_2)}}
$$

正如我们将在课程后面看到的，这个表达式描述了一个使用 *sigmoid 激活*函数的二维神经元（输入为 **x**，权重为 **w**）。但现在，让我们非常简单地把它看作一个从输入 *w,x* 到单个数字的函数。该函数由多个门组成。除了上面已经描述过的门（add、mul、max）之外，还有四个：

$$
f(x) = \frac{1}{x} 
\hspace{1in} \rightarrow \hspace{1in} 
\frac{df}{dx} = -1/x^2 
\\\\
f_c(x) = c + x
\hspace{1in} \rightarrow \hspace{1in} 
\frac{df}{dx} = 1 
\\\\
f(x) = e^x
\hspace{1in} \rightarrow \hspace{1in} 
\frac{df}{dx} = e^x
\\\\
f_a(x) = ax
\hspace{1in} \rightarrow \hspace{1in} 
\frac{df}{dx} = a
$$

其中函数 \\(f_c, f_a\\) 分别将输入平移常数 \\(c\\) 并将输入缩放常数 \\(a\\)。严格来说，这些是加法和乘法的特例，但这里我们将它们作为（新的）一元门引入，因为不需要常数 \\(c,a\\) 的梯度。完整电路如下所示：

<div class="fig figleft fighighlight">
<svg style="max-width: 799px" viewbox="0 0 799 306"><g transform="scale(0.8)"><defs><marker id="arrowhead" refX="6" refY="2" markerWidth="6" markerHeight="4" orient="auto"><path d="M 0,0 V 4 L6,2 Z"></path></marker></defs><line x1="50" y1="30" x2="90" y2="30" stroke="black" stroke-width="1"></line><text x="55" y="24" font-size="16" fill="green">2.00</text><text x="55" y="47" font-size="16" fill="red">-0.20</text><text x="45" y="24" font-size="16" text-anchor="end" fill="black">w0</text><line x1="50" y1="100" x2="90" y2="100" stroke="black" stroke-width="1"></line><text x="55" y="94" font-size="16" fill="green">-1.00</text><text x="55" y="117" font-size="16" fill="red">0.39</text><text x="45" y="94" font-size="16" text-anchor="end" fill="black">x0</text><line x1="50" y1="170" x2="90" y2="170" stroke="black" stroke-width="1"></line><text x="55" y="164" font-size="16" fill="green">-3.00</text><text x="55" y="187" font-size="16" fill="red">-0.39</text><text x="45" y="164" font-size="16" text-anchor="end" fill="black">w1</text><line x1="50" y1="240" x2="90" y2="240" stroke="black" stroke-width="1"></line><text x="55" y="234" font-size="16" fill="green">-2.00</text><text x="55" y="257" font-size="16" fill="red">-0.59</text><text x="45" y="234" font-size="16" text-anchor="end" fill="black">x1</text><line x1="50" y1="310" x2="90" y2="310" stroke="black" stroke-width="1"></line><text x="55" y="304" font-size="16" fill="green">-3.00</text><text x="55" y="327" font-size="16" fill="red">0.20</text><text x="45" y="304" font-size="16" text-anchor="end" fill="black">w2</text><line x1="170" y1="65" x2="210" y2="65" stroke="black" stroke-width="1"></line><text x="175" y="59" font-size="16" fill="green">-2.00</text><text x="175" y="82" font-size="16" fill="red">0.20</text><circle cx="130" cy="65" fill="white" stroke="black" stroke-width="1" r="20"></circle><text x="130" y="75" font-size="20" fill="black" text-anchor="middle">*</text><line x1="90" y1="30" x2="110" y2="65" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="90" y1="100" x2="110" y2="65" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="150" y1="65" x2="170" y2="65" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="170" y1="205" x2="210" y2="205" stroke="black" stroke-width="1"></line><text x="175" y="199" font-size="16" fill="green">6.00</text><text x="175" y="222" font-size="16" fill="red">0.20</text><circle cx="130" cy="205" fill="white" stroke="black" stroke-width="1" r="20"></circle><text x="130" y="215" font-size="20" fill="black" text-anchor="middle">*</text><line x1="90" y1="170" x2="110" y2="205" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="90" y1="240" x2="110" y2="205" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="150" y1="205" x2="170" y2="205" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="290" y1="135" x2="330" y2="135" stroke="black" stroke-width="1"></line><text x="295" y="129" font-size="16" fill="green">4.00</text><text x="295" y="152" font-size="16" fill="red">0.20</text><circle cx="250" cy="135" fill="white" stroke="black" stroke-width="1" r="20"></circle><text x="250" y="140" font-size="20" fill="black" text-anchor="middle">+</text><line x1="210" y1="65" x2="230" y2="135" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="210" y1="205" x2="230" y2="135" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="270" y1="135" x2="290" y2="135" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="410" y1="222" x2="450" y2="222" stroke="black" stroke-width="1"></line><text x="415" y="216" font-size="16" fill="green">1.00</text><text x="415" y="239" font-size="16" fill="red">0.20</text><circle cx="370" cy="222" fill="white" stroke="black" stroke-width="1" r="20"></circle><text x="370" y="227" font-size="20" fill="black" text-anchor="middle">+</text><line x1="330" y1="135" x2="350" y2="222" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="90" y1="310" x2="350" y2="222" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="390" y1="222" x2="410" y2="222" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="530" y1="222" x2="570" y2="222" stroke="black" stroke-width="1"></line><text x="535" y="216" font-size="16" fill="green">-1.00</text><text x="535" y="239" font-size="16" fill="red">-0.20</text><circle cx="490" cy="222" fill="white" stroke="black" stroke-width="1" r="20"></circle><text x="490" y="227" font-size="20" fill="black" text-anchor="middle">*-1</text><line x1="450" y1="222" x2="470" y2="222" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="510" y1="222" x2="530" y2="222" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="650" y1="222" x2="690" y2="222" stroke="black" stroke-width="1"></line><text x="655" y="216" font-size="16" fill="green">0.37</text><text x="655" y="239" font-size="16" fill="red">-0.53</text><circle cx="610" cy="222" fill="white" stroke="black" stroke-width="1" r="20"></circle><text x="610" y="227" font-size="20" fill="black" text-anchor="middle">exp</text><line x1="570" y1="222" x2="590" y2="222" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="630" y1="222" x2="650" y2="222" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="770" y1="222" x2="810" y2="222" stroke="black" stroke-width="1"></line><text x="775" y="216" font-size="16" fill="green">1.37</text><text x="775" y="239" font-size="16" fill="red">-0.53</text><circle cx="730" cy="222" fill="white" stroke="black" stroke-width="1" r="20"></circle><text x="730" y="227" font-size="20" fill="black" text-anchor="middle">+1</text><line x1="690" y1="222" x2="710" y2="222" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="750" y1="222" x2="770" y2="222" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="890" y1="222" x2="930" y2="222" stroke="black" stroke-width="1"></line><text x="895" y="216" font-size="16" fill="green">0.73</text><text x="895" y="239" font-size="16" fill="red">1.00</text><circle cx="850" cy="222" fill="white" stroke="black" stroke-width="1" r="20"></circle><text x="850" y="227" font-size="20" fill="black" text-anchor="middle">1/x</text><line x1="810" y1="222" x2="830" y2="222" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="870" y1="222" x2="890" y2="222" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line></g></svg>
<div class="figcaption">
  带有 sigmoid 激活函数的二维神经元的示例电路。输入为 [x0,x1]，该神经元的（可学习）权重为 [w0,w1,w2]。正如我们稍后将看到的，该神经元计算与输入的点积，然后其激活值被 sigmoid 函数柔和地压缩到 0 到 1 的范围内。
</div>
<div style="clear:both;"></div>
</div>

在上面的例子中，我们看到一长串函数应用，它们作用于 **w,x** 之间点积的结果。这些操作所实现的函数称为 *sigmoid 函数* \(\sigma(x)\\)。事实证明，如果进行推导（在分子中加 1 再减 1 这个有趣而棘手的步骤之后），sigmoid 函数对其输入的导数会简化：

$$
\sigma(x) = \frac{1}{1+e^{-x}} \\\\
\rightarrow \hspace{0.3in} \frac{d\sigma(x)}{dx} = \frac{e^{-x}}{(1+e^{-x})^2} = \left( \frac{1 + e^{-x} - 1}{1 + e^{-x}} \right) \left( \frac{1}{1+e^{-x}} \right) 
= \left( 1 - \sigma(x) \right) \sigma(x)
$$

如我们所见，梯度会简化，并变得出奇地简单。例如，sigmoid 表达式在前向传播中接收输入 1.0 并计算出输出 0.73。上面的推导表明，*局部*梯度就简单地是 (1 - 0.73) * 0.73 ~= 0.2，正如之前电路所计算的那样（见上图），只不过这种方式会用单个简单而高效的表达式完成（并且数值问题更少）。因此，在任何实际应用中，将这些操作组合成单个门都会非常有用。让我们看看这个神经元在代码中的反向传播：

```python
w = [2,-3,-3] # assume some random weights and data
x = [-1, -2]

# forward pass
dot = w[0]*x[0] + w[1]*x[1] + w[2]
f = 1.0 / (1 + math.exp(-dot)) # sigmoid function

# backward pass through the neuron (backpropagation)
ddot = (1 - f) * f # gradient on dot variable, using the sigmoid gradient derivation
dx = [w[0] * ddot, w[1] * ddot] # backprop into x
dw = [x[0] * ddot, x[1] * ddot, 1.0 * ddot] # backprop into w
# we're done! we have the gradients on the inputs to the circuit
```

**实现小技巧：分阶段反向传播**。如上面的代码所示，在实践中，将前向传播分解为易于反向传播的阶段总是有帮助的。例如，这里我们创建了一个中间变量 `dot`，它保存 `w` 与 `x` 之间点积的输出。在反向传播期间，我们随后（按相反顺序）依次计算相应的变量（例如 `ddot`，最终是 `dw, dx`），这些变量保存那些变量的梯度。

本节的重点在于，反向传播如何执行的细节，以及我们把前向函数的哪些部分视为门，都只是便利性问题。了解表达式中哪些部分具有容易计算的局部梯度是有帮助的，这样就能以最少的代码和工作量将它们链接起来。

<a name='staged'></a>

### 实践中的反向传播：分阶段计算

让我们用另一个例子来看看。假设我们有一个如下形式的函数：

$$
f(x,y) = \frac{x + \sigma(y)}{\sigma(x) + (x+y)^2}
$$

需要说明的是，这个函数完全没有用，也不清楚你为什么会想要计算它的梯度，除了它是在实践中展示反向传播的一个很好的例子之外。必须强调，如果你着手对 \\(x\\) 或 \\(y\\) 求导，最终会得到非常庞大且复杂的表达式。然而，事实证明这样做完全没有必要，因为我们不需要写出一个显式函数来计算梯度。我们只需要知道如何计算它。下面是我们会如何组织这种表达式的前向传播：

```python
x = 3 # example values
y = -4

# forward pass
sigy = 1.0 / (1 + math.exp(-y)) # sigmoid in numerator   #(1)
num = x + sigy # numerator                               #(2)
sigx = 1.0 / (1 + math.exp(-x)) # sigmoid in denominator #(3)
xpy = x + y                                              #(4)
xpysqr = xpy**2                                          #(5)
den = sigx + xpysqr # denominator                        #(6)
invden = 1.0 / den                                       #(7)
f = num * invden # done!                                 #(8)
```

呼，到表达式结束时，我们已经计算完了前向传播。注意，我们组织代码的方式使其包含多个中间变量，其中每个变量都只是我们已经知道局部梯度的简单表达式。因此，计算反向传播很容易：我们会反向进行，对于前向传播沿途的每个变量（`sigy, num, sigx, xpy, xpysqr, den, invden`），我们都会有同一个变量，但该变量以 `d` 开头，它将保存电路输出相对于该变量的梯度。此外，请注意，我们反向传播中的每一部分都会涉及计算该表达式的局部梯度，并将其与该表达式上的梯度通过乘法链接起来。对于每一行，我们还会突出显示它指的是前向传播的哪一部分：

```python
# backprop f = num * invden
dnum = invden # gradient on numerator                             #(8)
dinvden = num                                                     #(8)
# backprop invden = 1.0 / den 
dden = (-1.0 / (den**2)) * dinvden                                #(7)
# backprop den = sigx + xpysqr
dsigx = (1) * dden                                                #(6)
dxpysqr = (1) * dden                                              #(6)
# backprop xpysqr = xpy**2
dxpy = (2 * xpy) * dxpysqr                                        #(5)
# backprop xpy = x + y
dx = (1) * dxpy                                                   #(4)
dy = (1) * dxpy                                                   #(4)
# backprop sigx = 1.0 / (1 + math.exp(-x))
dx += ((1 - sigx) * sigx) * dsigx # Notice += !! See notes below  #(3)
# backprop num = x + sigy
dx += (1) * dnum                                                  #(2)
dsigy = (1) * dnum                                                #(2)
# backprop sigy = 1.0 / (1 + math.exp(-y))
dy += ((1 - sigy) * sigy) * dsigy                                 #(1)
# done! phew
```

注意以下几点：

**缓存前向传播变量**。为了计算反向传播，拥有一些在前向传播中使用过的变量非常有帮助。在实践中，你希望组织代码以缓存这些变量，并使它们在反向传播期间可用。如果这太困难，也可以（但很浪费地）重新计算它们。

**梯度在分叉处相加**。前向表达式多次涉及变量 **x,y**，因此当我们执行反向传播时，必须小心使用 `+=` 而不是 `=` 来累积这些变量上的梯度（否则我们会将其覆盖）。这遵循微积分中的*多变量链式法则*，该法则指出，如果一个变量分支到电路的不同部分，那么流回它的梯度将会相加。

<a name='patterns'></a>

### 反向流中的模式

有趣的是，在许多情况下，反向流动的梯度可以在直观层面上进行解释。例如，神经网络中最常用的三种门（*add,mul,max*）在反向传播期间的行为都有非常简单的解释。考虑这个示例电路：

<div class="fig figleft fighighlight">
<svg style="max-width: 460px" viewbox="0 0 460 290"><g transform="scale(1)"><defs><marker id="arrowhead" refX="6" refY="2" markerWidth="6" markerHeight="4" orient="auto"><path d="M 0,0 V 4 L6,2 Z"></path></marker></defs><line x1="50" y1="30" x2="90" y2="30" stroke="black" stroke-width="1"></line><text x="55" y="24" font-size="16" fill="green">3.00</text><text x="55" y="47" font-size="16" fill="red">-8.00</text><text x="45" y="24" font-size="16" text-anchor="end" fill="black">x</text><line x1="50" y1="100" x2="90" y2="100" stroke="black" stroke-width="1"></line><text x="55" y="94" font-size="16" fill="green">-4.00</text><text x="55" y="117" font-size="16" fill="red">6.00</text><text x="45" y="94" font-size="16" text-anchor="end" fill="black">y</text><line x1="50" y1="170" x2="90" y2="170" stroke="black" stroke-width="1"></line><text x="55" y="164" font-size="16" fill="green">2.00</text><text x="55" y="187" font-size="16" fill="red">2.00</text><text x="45" y="164" font-size="16" text-anchor="end" fill="black">z</text><line x1="50" y1="240" x2="90" y2="240" stroke="black" stroke-width="1"></line><text x="55" y="234" font-size="16" fill="green">-1.00</text><text x="55" y="257" font-size="16" fill="red">0.00</text><text x="45" y="234" font-size="16" text-anchor="end" fill="black">w</text><line x1="170" y1="65" x2="210" y2="65" stroke="black" stroke-width="1"></line><text x="175" y="59" font-size="16" fill="green">-12.00</text><text x="175" y="82" font-size="16" fill="red">2.00</text><circle cx="130" cy="65" fill="white" stroke="black" stroke-width="1" r="20"></circle><text x="130" y="75" font-size="20" fill="black" text-anchor="middle">*</text><line x1="90" y1="30" x2="110" y2="65" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="90" y1="100" x2="110" y2="65" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="150" y1="65" x2="170" y2="65" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="170" y1="205" x2="210" y2="205" stroke="black" stroke-width="1"></line><text x="175" y="199" font-size="16" fill="green">2.00</text><text x="175" y="222" font-size="16" fill="red">2.00</text><circle cx="130" cy="205" fill="white" stroke="black" stroke-width="1" r="20"></circle><text x="130" y="210" font-size="20" fill="black" text-anchor="middle">max</text><line x1="90" y1="170" x2="110" y2="205" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="90" y1="240" x2="110" y2="205" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="150" y1="205" x2="170" y2="205" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="290" y1="135" x2="330" y2="135" stroke="black" stroke-width="1"></line><text x="295" y="129" font-size="16" fill="green">-10.00</text><text x="295" y="152" font-size="16" fill="red">2.00</text><circle cx="250" cy="135" fill="white" stroke="black" stroke-width="1" r="20"></circle><text x="250" y="140" font-size="20" fill="black" text-anchor="middle">+</text><line x1="210" y1="65" x2="230" y2="135" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="210" y1="205" x2="230" y2="135" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="270" y1="135" x2="290" y2="135" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="410" y1="135" x2="450" y2="135" stroke="black" stroke-width="1"></line><text x="415" y="129" font-size="16" fill="green">-20.00</text><text x="415" y="152" font-size="16" fill="red">1.00</text><circle cx="370" cy="135" fill="white" stroke="black" stroke-width="1" r="20"></circle><text x="370" y="140" font-size="20" fill="black" text-anchor="middle">*2</text><line x1="330" y1="135" x2="350" y2="135" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line><line x1="390" y1="135" x2="410" y2="135" stroke="black" stroke-width="1" marker-end="url(#arrowhead)"></line></g></svg>
<div class="figcaption">
  一个示例电路，展示了反向传播在反向传递期间为计算输入梯度所执行操作背后的直觉。求和操作将梯度等量分配给其所有输入。Max 操作将梯度路由到较大的输入。乘法门接收输入激活值，将它们交换并乘以其梯度。
</div>
<div style="clear:both;"></div>
</div>

以上图为例，我们可以看到：

**加法门**总是取输出上的梯度，并将其等量地分发给所有输入，而不管这些输入在前向传播时的值是多少。这是因为加法运算的局部梯度就是 +1.0，所以所有输入上的梯度都会与输出上的梯度完全相等，因为它会乘以 1.0（并保持不变）。在上面的示例电路中，注意 + 门将梯度 2.00 等量且不变地传递给了它的两个输入。

**最大值门**会路由梯度。与加法门将梯度不变地分发给所有输入不同，最大值门只将梯度（不变地）分发给它的一个输入（即前向传播中取值最大的那个输入）。这是因为最大值门的局部梯度对于最大值是 1.0，对于所有其他值都是 0.0。在上面的示例电路中，最大值操作将梯度 2.00 路由到 **z** 变量，它的值高于 **w**，而 **w** 上的梯度保持为零。

**乘法门**理解起来稍难一些。它的局部梯度是输入值（只是交换了位置），在链式法则中会乘以它输出上的梯度。在上面的例子中，**x** 上的梯度是 -8.00，即 -4.00 × 2.00。

*不直观的影响及其后果*。注意，如果乘法门的一个输入非常小，而另一个输入非常大，那么乘法门会做出稍微不直观的事情：它会将相对巨大的梯度分配给较小的输入，而将极小的梯度分配给较大的输入。注意，在权重与输入进行点积 \\(w^Tx_i\\)（相乘）的线性分类器中，这意味着数据的尺度会影响权重梯度的大小。例如，如果你在预处理期间将所有输入数据样本 \\(x_i\\) 乘以 1000，那么权重上的梯度将大 1000 倍，你就必须将学习率降低相应倍数来补偿。这就是为什么预处理非常重要，有时其影响还很微妙！而对梯度如何流动有直观理解，可以帮助你调试其中一些情况。

<a name='mat'></a>

### 向量化操作的梯度

以上各节讨论的是单个变量，但所有概念都可以直接推广到矩阵和向量运算。不过，必须更加注意维度和转置操作。

**矩阵-矩阵相乘的梯度**。可能最棘手的操作是矩阵-矩阵乘法（它推广了所有矩阵-向量和向量-向量乘法）运算：

```python
# forward pass
W = np.random.randn(5, 10)
X = np.random.randn(10, 3)
D = W.dot(X)

# now suppose we had the gradient on D from above in the circuit
dD = np.random.randn(*D.shape) # same shape as D
dW = dD.dot(X.T) #.T gives the transpose of the matrix
dX = W.T.dot(dD)
```

*提示：使用维度分析！* 注意，你不需要记住 `dW` 和 `dX` 的表达式，因为它们很容易根据维度重新推导。例如，我们知道权重 `dW` 的梯度在计算后必须与 `W` 的大小相同，并且它必须依赖于 `X` 和 `dD` 的矩阵乘法（就像两个 `X,W` 都是单个数字而不是矩阵时的情况一样）。总是恰好有一种方法可以实现这一点，使维度匹配。例如，`X` 的大小为 [10 x 3]，`dD` 的大小为 [5 x 3]，因此如果我们希望 `dW` 且 `W` 的形状为 [5 x 10]，那么实现这一点的唯一方法就是使用 `dD.dot(X.T)`，如上所示。

**使用小型、明确的例子**。有些人一开始可能会觉得为某些向量化表达式推导梯度更新很困难。我们的建议是显式写出一个最小的向量化例子，在纸上推导梯度，然后将该模式推广到其高效的向量化形式。

Erik Learned-Miller 还撰写了一份更长的相关文档，介绍矩阵/向量求导，你可能会觉得有帮助。[在这里查看](http://cs231n.stanford.edu/vecDerivs.pdf)。

<a name='summary'></a>

### 总结

- 我们建立了关于梯度含义的直觉：它们在电路中如何反向流动，以及它们如何传达电路的哪一部分应该增大或减小、以多大的力度变化，从而使最终输出更高。
- 我们讨论了**分阶段计算**对于反向传播实际实现的重要性。你总是希望将函数拆分成可以轻松推导局部梯度的模块，然后用链式法则将它们串联起来。关键的是，你几乎永远不想在纸上写出这些表达式并对它们进行完整的符号求导，因为你永远不需要输入变量梯度的显式数学方程。因此，将表达式分解为多个阶段，以便你可以独立地对每个阶段求导（这些阶段将是矩阵向量乘法、max 操作、sum 操作等），然后一次一个变量地进行反向传播。

在下一节中，我们将开始定义神经网络，而反向传播将使我们能够高效地计算损失函数关于其参数的梯度。换句话说，我们现在已经准备好训练神经网络了，这门课程中概念上最困难的部分已经过去了！ConvNets 届时将只是小小的一步。

### 参考文献

- [机器学习中的自动微分：综述](http://arxiv.org/abs/1502.05767)