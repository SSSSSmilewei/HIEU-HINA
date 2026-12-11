> This page is an English translation of the Chinese study notes compiled by the HINA Association for CMU 10-414/714 Deep Learning Systems (dlsyscourse.org, by Zico Kolter and Tianqi Chen); the Chinese notes are based on the official slides, notes and the Needle assignment framework. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

By now, we can already build fully connected networks (Fully Connected Network) of arbitrary depth and use the automatic differentiation (Automatic Differentiation, AD) framework from the previous lecture to compute the gradient of each parameter. But "being able to compute gradients" is still three things away from "training well": how to update parameters after obtaining gradients is the job of the optimizer; where to place parameters before training starts is the job of initialization; how large each step is and how to adjust the step size during training is the job of the learning rate strategy. Official Lecture 6, "Fully Connected Networks, Optimization, and Initialization," discusses the three together because they affect one another: the scale of initialization determines how large a learning rate can be without diverging, and the choice of optimizer in turn determines how sensitive the network is to initialization. The original wording of the official notes is: there is no standard answer to such questions; in deep learning they ultimately are empirical questions that vary by task, and this lecture gives widely recognized, useful default schemes and the intuition behind them.

The specific route of this lecture is: first, clearly explain the mini-batch stochastic form of gradient descent, which is the form in which all subsequent optimizers actually run; then discuss the momentum family (SGD with momentum, Nesterov momentum), which makes the update direction smoother; next discuss the adaptive learning rate family (AdaGrad, RMSProp, Adam), among which Adam is currently the most commonly used default optimizer; this page gives its complete formulas, default hyperparameters, and a worked example that can be calculated by hand; then discuss initialization: why all-zero initialization cannot be used, how to determine the variance of Xavier and He initialization, and give Needle-style initialization code; finally, learning rate strategies and the troubleshooting order when training does not converge. All numerical examples on this page are small enough to be checked by hand; readers are encouraged to verify them again with a few lines of Python.

## Stochastic Gradient Descent and Mini-batches

To minimize the average loss over the training set

$$L(\theta) = \frac{1}{N}\sum_{i=1}^{N} \ell(\theta; x_i, y_i),$$

The most straightforward algorithm is gradient descent (Gradient Descent, GD):

$$\theta_{t+1} = \theta_t - \alpha \nabla L(\theta_t)$$

where $\alpha$ is the learning rate, and $\theta$ denotes all parameters. Depending on how much data is consumed per step to compute $\nabla L$, there are three forms. Full gradient descent scans the entire training set at each step: the direction is exact, but the per-step cost grows linearly with the number of samples $N$, so it becomes impractical once the dataset is slightly large; moreover, the loss surface in deep learning is non-convex and multimodal, and "exact direction" does not provide a decisive advantage. Stochastic Gradient Descent (SGD) takes the other extreme: each step uses only one sample to estimate the gradient, so the cost is minimal, but the variance of a single-sample gradient is large, and the directions of two adjacent steps may fluctuate violently, which is equivalent to injecting noise into the update.

The standard compromise in practice is mini-batch stochastic gradient descent: each step samples $B$ samples ($B$ is usually taken from tens to hundreds), and uses the average gradient within the batch to approximate the full gradient:

$$g_t = \frac{1}{B}\sum_{i=1}^{B} \nabla \ell(\theta_t; x_i, y_i), \qquad \theta_{t+1} = \theta_t - \alpha g_t$$

As long as the samples are independent and identically distributed, we have $\mathbb{E}[g_t] = \nabla L(\theta_t)$; the estimate is unbiased, and the variance decreases as $B$ increases. At the same time, a batch of samples naturally stacks into a matrix (dimension 0 is the sample dimension), so both forward and backward passes become matrix operations, which exactly matches the computational form that modern hardware excels at. The trade-offs among the three forms:

| Form | Per-step cost | Gradient variance | Hardware efficiency |
| --- | --- | --- | --- |
| Full batch ($B = N$) | Grows linearly with $N$ | Zero | Large datasets do not fit in memory |
| Single sample ($B = 1$) | Minimal | Maximal | Cannot exploit batch parallelism |
| Mini-batch | Moderate | Moderate, decreasing with $B$ | Batch matrix operations, highest efficiency |

Two terms that must be remembered: a complete pass over the training set is called an epoch; each parameter update is called a step. When the number of samples is $N$ and the batch size is $B$, one epoch is about $\lceil N/B \rceil$ steps. All optimizers later in this text (momentum, adaptive methods, etc.) do not change the premise of "obtaining a noisy gradient $g_t$ at each step"; what they improve is how to update the parameters after obtaining $g_t$.

Writing "mini-batch + gradient descent" as code gives the skeleton of the training loop shared by all subsequent frameworks (see the next lecture for the modular encapsulation approach):

```python
for epoch in range(num_epochs):
    for X_batch, y_batch in dataloader:          # 每次取一小批样本
        loss = loss_fn(model(X_batch), y_batch)  # 前向：批矩阵运算算出损失
        loss.backward()                          # 反向：自动微分算出全部梯度
        for w in params:                         # 更新：沿负梯度走一步
            w -= lr * w.grad
```

Batch size $B$ and learning rate $\alpha$ are a pair of coupled hyperparameters: the larger the batch, the more accurate the gradient and the larger the step size it can tolerate; empirically, when the batch size doubles, the learning rate can be scaled up accordingly; if the batch is too small, the gradient noise is large. Although this noise can occasionally help training escape bad points, the cost is that a smaller learning rate and more steps are required. During sampling, the data is usually reshuffled (shuffle) every epoch to avoid feeding the data in the same order each round.

## The Momentum Family

### Heavy-ball Momentum

An update rule that looks only at the current gradient has a weakness: in 'canyon' terrain (a loss surface with vastly different curvature in two directions), the gradient bounces back and forth between the narrow walls; lateral oscillation consumes a large number of steps, while progress in the true direction toward the valley bottom is slow. Momentum solves this problem using physical intuition: attach a 'velocity' to the parameters, accumulate the new gradient into the velocity at each step, and then move according to the velocity, like a heavy ball with inertia rolling down a hillside; short-term oscillations are canceled out by its own inertia.

$$v_t = \rho v_{t-1} + g_t$$

$$\theta_t = \theta_{t-1} - \alpha v_t$$

$\rho$ is the momentum coefficient, commonly set to 0.9, meaning that at each step 90% of the old velocity is retained and 10% of the new gradient is added. If the gradient direction remains stable, the velocity will keep accumulating: under a constant gradient $g$, expanding the recurrence gives $v_t = \frac{1-\rho^t}{1-\rho} g$, and the long-term step size approaches $\frac{\alpha}{1-\rho} g$, which is equivalent to scaling the learning rate up by a factor of ten; if the gradient alternates in sign, the positive and negative terms cancel each other out, and the lateral oscillation component is suppressed. This is the concrete meaning of the word 'smoothing'.

Worked example: take $f(x) = \frac{1}{2}x^2$ (so the gradient is $g = x$), starting point $x_0 = 5$, learning rate $\alpha = 0.1$, momentum coefficient $\rho = 0.9$, velocity starting from zero, and take three steps:

| Step $t$ | Gradient $g = x_{t-1}$ | Velocity $v_t = 0.9 v_{t-1} + g$ | Position $x_t = x_{t-1} - 0.1 v_t$ | Loss $\frac{1}{2}x_t^2$ |
| --- | --- | --- | --- | --- |
| 1 | 5.0 | 5.0 | 4.5 | 10.125 |
| 2 | 4.5 | 9.0 | 3.6 | 6.48 |
| 3 | 3.6 | 11.7 | 2.43 | 2.952 |

By contrast, ordinary gradient descent without momentum at the same learning rate has position $x_3 = 3.645$ after three steps, with loss $6.64$; the momentum method reaches $2.43$ in three steps, with loss $2.95$. The acceleration comes entirely from the accumulation of velocity: $v_3 = 11.7$ is already several times the single-step gradient. Every term in this example is listed in the table above, so readers can verify it by hand from scratch.

### Nesterov Momentum

Nesterov Accelerated Gradient (NAG) changes only one thing: first “look ahead one step” according to the old velocity, and compute the gradient at the looked-ahead position.

$$v_t = \rho v_{t-1} + \nabla f(\theta_{t-1} - \alpha \rho\, v_{t-1})$$

$$\theta_t = \theta_{t-1} - \alpha v_t$$

Intuition: since this step will most likely be carried by the velocity to near $\theta_{t-1} - \alpha\rho v_{t-1}$, it is better to look at the slope directly there and correct in advance the direction that is about to overshoot. Theoretically, NAG has a better convergence rate than ordinary momentum on convex problems. Using the same example for three steps: the first step is exactly the same as heavy-ball momentum (the initial velocity is zero, so the lookahead step has no effect), $v_1 = 5$, $x_1 = 4.5$; the second step takes the gradient at $4.5 - 0.1 \times 0.9 \times 5 = 4.05$, $v_2 = 0.9 \times 5 + 4.05 = 8.55$, $x_2 = 4.5 - 0.855 = 3.645$; the third step takes the gradient at $3.645 - 0.09 \times 8.55 = 2.8755$, $v_3 = 0.9 \times 8.55 + 2.8755 = 10.5705$, $x_3 = 3.645 - 1.05705 = 2.588$. Note that in this convex example with only three steps, Nesterov is actually slightly slower than heavy-ball momentum (2.588 vs. 2.43)—its advantage only emerges over longer training processes and more ill-conditioned landscapes. Both formulations are common in practice; deep learning libraries call the former momentum and the latter the Nesterov (or NAG) switch.

## The Adaptive Family

The momentum method is still sensitive to the learning rate, and all parameters share the same $\alpha$. Another line of improvement is to let each parameter have its own step size, with the step size automatically determined by 'how large the parameter's gradients have been historically'; methods of this kind are collectively called adaptive learning rate methods.

### AdaGrad

AdaGrad maintains for each parameter a cumulative sum of squares from the start of training:

$$G_t = G_{t-1} + g_t^2, \qquad \theta_t = \theta_{t-1} - \frac{\alpha}{\sqrt{G_t} + \epsilon}\, g_t$$

Intuition: if a parameter's gradient has been consistently large, it means the terrain here is steep, so take a smaller step; if the gradient is small, take a larger step. $\epsilon$ (often set to $10^{-8}$) prevents division by zero. The drawback is written directly in the formula: $G$ only increases and never decreases; the longer training goes on, the larger the denominator becomes, the effective learning rate decreases monotonically, and training will 'freeze' prematurely in the later stages.

Worked example (the following RMSProp and Adam use the same set of gradients for easy side-by-side comparison): suppose the gradients at two consecutive steps are $g_1 = 2$ and $g_2 = 1$, and the learning rate is $\alpha = 0.1$. At the first step, $G_1 = 4$, the step size is $0.1 \times 2 / \sqrt{4} = 0.1$; at the second step, $G_2 = 4 + 1 = 5$, the step size is $0.1 \times 1 / \sqrt{5} \approx 0.0447$. The gradient only changes from 2 to 1, yet the step size shrinks by more than half; the cumulative effect is evident.

### RMSProp

RMSProp replaces 'infinite accumulation' with an exponential moving average, remembering only the gradient scale over the most recent period:

$$v_t = \beta_2 v_{t-1} + g_t^2, \qquad \theta_t = \theta_{t-1} - \frac{\alpha}{\sqrt{v_t} + \epsilon}\, g_t$$

This lesson adopts the formulation without the $(1-\beta_2)$ factor (consistent with Adam below); $\beta_2$ is often set to 0.999, while in the teaching worked example it is set to 0.9 for easy hand calculation. Substituting the same set of gradients $g_1 = 2$, $g_2 = 1$ and taking $\beta_2 = 0.9$: in the first step $v_1 = 4$, the step size is $0.1 \times 2 / 2 = 0.1$; in the second step $v_2 = 0.9 \times 4 + 1 = 4.6$, the step size is $0.1 \times 1 / \sqrt{4.6} \approx 0.0466$. With the forgetting mechanism in the sum of squares, distant gradients no longer permanently suppress the step size, and after traversing a steep slope the learning rate can still “recover”.

### Adam

Adam (Adaptive Moment Estimation) combines momentum and RMSProp: the first moment $m$ records the moving average of gradients and is responsible for direction; the second moment $v$ records the moving average of squared gradients and is responsible for scale; then bias correction is applied to both. The complete formula is as follows:

$$m_t = \beta_1 m_{t-1} + g_t$$

$$v_t = \beta_2 v_{t-1} + g_t^2$$

$$\hat{m}_t = \frac{m_t}{1-\beta_1^t}, \qquad \hat{v}_t = \frac{v_t}{1-\beta_2^t}$$

$$\theta_t = \theta_{t-1} - \alpha\, \frac{\hat{m}_t}{\sqrt{\hat{v}_t} + \epsilon}$$

where $m_0 = v_0 = 0$ and $t$ are counted starting from 1. The rationale for bias correction: the moments start from zero, so in the first few steps $m_t$ and $v_t$ are systematically too small (under a constant gradient $g$, $m_t$ takes many steps to climb to the long-term steady-state value $\frac{g}{1-\beta_1}$, and $v_t$ likewise); after dividing by $(1-\beta_1^t)$ and $(1-\beta_2^t)$, the first step already scales the moments up to the long-term steady-state scale, avoiding the early-training step size being forced too large or too small.

The default hyperparameters are $\alpha = 10^{-3}$, $\beta_1 = 0.9$, $\beta_2 = 0.999$, $\epsilon = 10^{-8}$. Why $\beta_1 = 0.9$? The first moment averages the gradients over roughly the most recent $\frac{1}{1-\beta_1} = 10$ steps, consistent with the memory length of ordinary momentum; why $\beta_2 = 0.999$? The squared gradient fluctuates much more sharply than the gradient itself, so the second moment needs a longer window (about $\frac{1}{1-\beta_2} = 1000$ steps) to obtain a stable scale estimate.

Worked example: continuing to use $g_1 = 2$ and $g_2 = 1$, take $\alpha = 0.1$, $\beta_1 = 0.9$, $\beta_2 = 0.999$, and $\epsilon = 10^{-8}$ ($\epsilon$ is negligible at this magnitude, so ignore it for now).

Step 1: $m_1 = 2$, $v_1 = 4$; correction coefficients $1-\beta_1^1 = 0.1$, $1-\beta_2^1 = 0.001$, so $\hat{m}_1 = 2/0.1 = 20$, $\hat{v}_1 = 4/0.001 = 4000$, $\sqrt{\hat{v}_1} \approx 63.246$, step size $0.1 \times 20 / 63.246 \approx 0.0316$.

Step 2: $m_2 = 0.9 \times 2 + 1 = 2.8$, $v_2 = 0.999 \times 4 + 1 = 4.996$; the correction factors are $1-\beta_1^2 = 0.19$ and $1-\beta_2^2 = 0.001999$, so $\hat{m}_2 = 2.8/0.19 \approx 14.737$, $\hat{v}_2 = 4.996/0.001999 \approx 2499.25$, $\sqrt{\hat{v}_2} \approx 49.992$, and the step size is $0.1 \times 14.737 / 49.992 \approx 0.0295$.

It is worth pausing to look at this result: the gradient drops from 2 to 1 (halved), yet the step size barely changes (0.0316 vs. 0.0295). The reason is that the first moment and the second moment scale synchronously; for gradients with a consistent sign, the cancellation removes the magnitude of the gradient itself—this is exactly the intended meaning of "adaptive": regardless of whether the terrain where a parameter lies is steep or flat, Adam makes it advance with a similar absolute step size. Expanding the constant-gradient case verifies this: the step size is always $\alpha \cdot \frac{\sqrt{1-\beta_2}}{1-\beta_1} \approx 0.316\,\alpha$ (substituting the default hyperparameters), independent of the gradient magnitude.

Two notes. First, the original Adam paper and the PyTorch implementation write the factors $(1-\beta_1)$ and $(1-\beta_2)$ into the moment updates (i.e., $m_t = \beta_1 m_{t-1} + (1-\beta_1) g_t$ etc.), which differs from the notation on this page only by a constant factor: the two moments each differ by a fixed factor, and the bias-corrected step size differs by a factor of $\frac{\sqrt{1-\beta_2}}{1-\beta_1} \approx 0.316$; this difference can be absorbed into the learning rate, and the course slides adopt the notation on this page. Second, whether Adam is a “better optimizer” is hotly debated in the deep learning community; the official lecture notes take an honest stance: it may not be optimal everywhere, but it has been extensively tuned and is hard to beat across the board, so in practice one usually starts by trying Adam.

AdamW one-sentence version: decouple weight decay from the gradient and subtract $\lambda\theta$ directly in the update formula (rather than adding $\lambda\theta$ to the gradient and then having it scaled by $\sqrt{\hat{v}}$), i.e., $\theta_t = \theta_{t-1} - \alpha\left(\frac{\hat{m}_t}{\sqrt{\hat{v}_t}+\epsilon} + \lambda\theta_{t-1}\right)$; this is the standard practice paired with Adam in current training large models, and see the L2 section of the normalization and regularization lecture for details.

Put the optimizers covered in this lecture side by side:

| Optimizer | Key update point | Learning rate sensitivity | Typical scenario |
| --- | --- | --- | --- |
| SGD | Take a step along the negative gradient | High | Baseline experiments, late-stage fine-tuning |
| SGD + momentum / Nesterov | Velocity accumulation, smoothed direction | Medium | Vision networks, large batches |
| AdaGrad | Step size decays with the cumulative sum of squares | Medium | Sparse features (historical approach) |
| RMSProp | Sum of squares replaced by a moving average | Medium | Early recurrent networks |
| Adam / AdamW | First and second moments + bias correction | Low | Default first choice, large models |

Compare the updates of the three adaptive methods with a few lines of pseudocode (using a single parameter and one gradient per step $g$ as an example):

```python
G += g * g                      # AdaGrad：平方和只增不减
x -= alpha * g / (G ** 0.5 + eps)

v = 0.999 * v + g * g           # RMSProp：平方和换成滑动平均
x -= alpha * g / (v ** 0.5 + eps)

m = 0.9 * m + g                 # Adam：动量 + 尺度 + 偏差修正
v = 0.999 * v + g * g
m_hat = m / (1 - 0.9 ** t)      # t 从 1 开始计
v_hat = v / (1 - 0.999 ** t)
x -= alpha * m_hat / (v_hat ** 0.5 + eps)
```

## Initialization

### Why not all zeros or all identical

First, rule out the two intuitively “cleanest” schemes. All-zero initialization: all neurons are exactly the same, the forward pass computes the same output, the backward pass receives exactly the same gradients, and after the update they are still the same—the entire network is equivalent to a single neuron, and this symmetry can never be broken. Initializing to the same nonzero constant does not work either: neurons within the same layer are still equivalent to one another. Conclusion: the purpose of random initialization is not just to “provide a starting point,” but to break the symmetry between neurons (symmetry breaking), giving different units a chance to learn different features.

Randomness cannot be too arbitrary either. The scale (variance) of initialization determines the scale of activations in the forward pass and the scale of gradients in the backward pass; what happens to these two scales with depth can be analyzed quantitatively.

### Variance propagation perspective

Consider a layer of linear transformation $y_i = \sum_{j=1}^{n_{in}} w_{ij} x_j$, assume each $w_{ij}$ is independent and identically distributed, with mean zero and variance $\mathrm{Var}(w)$, and is independent of $x$. When the mean is zero, the variance is the second moment; expand the variance of the sum (the covariance terms vanish due to independence):

$$\mathrm{Var}(y_i) = n_{in} \cdot \mathrm{Var}(x) \cdot \mathrm{Var}(w)$$

We want the output variance of this layer to be the same as the input variance (this is required for every layer, so that the activation scale of a deep network can remain stable layer by layer), then we obtain:

$$\mathrm{Var}(w) = \frac{1}{n_{in}}$$

Taking an activation such as tanh, which saturates at both ends and is approximately linear in the middle, as an example, the above equation is the core of Xavier initialization (also called Glorot initialization); the original paper by Glorot and Bengio considered both forward and backward directions simultaneously and gave the symmetric version $\mathrm{Var}(w) = \frac{2}{n_{in}+n_{out}}$; the two are almost identical when the layer widths are close. Many libraries (including Needle) implement it with a uniform distribution: the variance of a uniform distribution on the interval $(-b, b)$ is $b^2/3$, so $\mathrm{Var}(w) = \frac{1}{n_{in}}$ corresponds to $b = \sqrt{3/n_{in}}$; the symmetric version corresponds to $b = \sqrt{6/(n_{in}+n_{out})}$. Some libraries also provide a gain parameter, which multiplies the variance by a coefficient according to the strength of the nonlinearity of the activation function.

The ReLU era requires a correction: ReLU sets about half of the inputs to zero, $\mathbb{E}[x^2]$ is approximately halved, and to maintain the output variance, the weight variance must be doubled:

$$\mathrm{Var}(w) = \frac{2}{n_{in}}$$

This is He initialization (also called Kaiming initialization); in the official lecture notebook, the conclusions for a “linear layer + ReLU” network are exactly $\mathcal{N}(0, \sigma^2)$ and $\sigma = \sqrt{2/n_{in}}$. If this is not done, the activation variance shrinks by about half with each layer, and after dozens of layers the activations tend toward zero, and the gradients during backpropagation vanish along with them—this is one of the most direct sources of the vanishing gradient phenomenon; conversely, if the variance is too large, the activations keep expanding into the saturation region, and the gradients likewise run into problems.

The above only derived the forward direction. Deriving again along the direction of backpropagation yields a symmetric conclusion: to keep the variance stable when gradients are propagated back, one needs $\mathrm{Var}(w) = 1/n_{out}$; the original Glorot paper takes $\frac{2}{n_{in}+n_{out}}$, which is exactly a compromise between the forward $1/n_{in}$ and the backward $1/n_{out}$. Two other engineering details: biases do not need to break symmetry, so initializing them to zero is sufficient; the Batch Normalization covered in the later normalization lecture will forcibly pull each layer’s activations back to a standard scale, and after it is added, the network’s tolerance for the initialization scale will increase significantly—optimization, initialization, and normalization have always been a complementary combination.

Needle’s `init.uniform(fan_in, fan_out, low, high)` returns a weight matrix uniformly distributed within the bounds, and `fan_in` and `fan_out` are the input and output widths of the layer; the two initializations are written in Needle as:

```python
def xavier_uniform(fan_in, fan_out, gain=1.0, **kwargs):
    bound = gain * math.sqrt(6.0 / (fan_in + fan_out))  # Glorot：Var = 2/(n_in+n_out)
    return init.uniform(fan_in, fan_out, -bound, bound, **kwargs)

def kaiming_uniform(fan_in, fan_out, nonlinearity="relu", **kwargs):
    gain = math.sqrt(2.0) if nonlinearity == "relu" else 1.0  # ReLU 置零一半输入，方差翻倍
    bound = gain * math.sqrt(3.0 / fan_in)   # 均匀分布 Var = b^2/3，故为 2/n_in
    return init.uniform(fan_in, fan_out, -bound, bound, **kwargs)
```

To get a numerical sense of the scale: for a layer with $n_{in} = 784$ (e.g., 28×28 pixels flattened) and $n_{out} = 100$, the bound for Glorot uniform initialization is about $\sqrt{6/884} \approx 0.082$; the standard deviation corresponding to He initialization is about $\sqrt{2/784} \approx 0.050$—the weights are all very small numbers, which explains why the printed initial weights all look “close to zero.”

## Learning rate strategies

The learning rate is the most sensitive hyperparameter in training. A constant learning rate is the simplest, but the demand to “take large steps quickly in the early stage and converge with small steps in the later stage” has driven a series of schedule schemes. Step decay: every fixed number of training epochs, multiply the learning rate by a coefficient less than 1 (often 0.1 or 0.5); cosine annealing makes the learning rate smoothly decrease to the bottom along a cosine curve:

$$\alpha_t = \alpha_{min} + \frac{1}{2}(\alpha_{max} - \alpha_{min})\left(1 + \cos\frac{t\pi}{T}\right)$$

where $T$ is the total number of steps. Warmup is often combined with the above two: during the first few hundred to few thousand steps of training, linearly increase the learning rate from zero to the target value, to avoid being thrown off by a large step size when the parameters are still random and the gradients are large at the beginning. A list of common schedules:

| Strategy | Form | Suitable for |
| --- | --- | --- |
| Constant | Unchanged throughout | Short training, controlled experiments |
| Step decay | Multiply by 0.1 every k epochs | Classic vision networks |
| Cosine annealing | Cosine curve decays to $\alpha_{min}$ | Training with a clear total number of steps |
| Warmup | Linear increase over the first few hundred to few thousand steps | Adam, Transformer-type models |

These schedules are just a function call in deep learning libraries, but they have a huge impact on training stability; in addition, the previously mentioned AdaGrad and Adam themselves perform "per-parameter adaptive" step-size adjustment, but they do not replace global scheduling, and the two are often used together.

When training does not converge (the loss does not decrease, explodes, or oscillates back and forth), the official lecture notes recommend troubleshooting in a fixed order, checking the most common causes first:

1. Learning rate: too large often manifests as the loss becoming NaN or severe oscillation, while too small means the loss barely moves. First try halving or increasing the magnitude by ten times; this is faster than any theoretical analysis.
2. Initialization: if the initial loss is abnormally high, or it diverges in the first round, check whether the wrong initialization was used (for example, using Xavier's tanh version variance for a ReLU network).
3. Exploding and vanishing gradients: print the norm of the gradients at each layer to see whether they expand or vanish layer by layer; for explosion, you can first apply gradient clipping to hold it back, then go back and find the cause.
4. Data and implementation: misaligned labels, unnormalized inputs, and incorrectly written loss functions can all masquerade as "the optimizer is bad."

The philosophy behind this order is: first tune the layer with the greatest impact and the easiest to try, then dig deeper. In subsequent lecture pages on this site, the normalization lecture will provide more structural means to make training stable.

## Summary and Self-Check

Key points review:

- In practice, all training uses mini-batch stochastic gradient descent; a batch of $B$ samples is stacked into a matrix to compute gradients; an epoch is the unit of going through the data once, and a step is the unit of updating the parameters once.
- The momentum method adds inertia to the update: $v_t = \rho v_{t-1} + g_t$, $\theta_t = \theta_{t-1} - \alpha v_t$; it accumulates along the consistent direction and cancels in the transverse direction; Nesterov first probes one step using the old velocity and then takes the gradient.
- AdaGrad's accumulated sum of squares makes the learning rate decay too quickly; RMSProp replaces it with an exponential moving average; Adam = first moment + second moment + bias correction, with defaults $\alpha=10^{-3}$, $\beta_1=0.9$, $\beta_2=0.999$, $\epsilon=10^{-8}$; when the gradient sign is stable, the step size is independent of the gradient magnitude.
- Initialization must break symmetry and control variance: linear layer output variance $\mathrm{Var}(y) = n_{in}\,\mathrm{Var}(x)\,\mathrm{Var}(w)$, tanh with Xavier ($\mathrm{Var}(w) = 1/n_{in}$), ReLU with He ($2/n_{in}$).
- Learning rate strategy and troubleshooting order: if it does not converge, check the learning rate first, then initialization, then gradient explosion/vanishing, and finally the data and implementation.

Self-check questions:

1. Use $f(x) = \frac{1}{2}x^2$, $x_0 = 5$, $\alpha = 0.1$ to manually compute the first three steps of the momentum method ($\rho = 0.9$), and verify every number in the table above; then switch to Nesterov and recompute, comparing the positions of the two at the third step.
2. In the Adam worked example, if bias correction is removed (directly using $m_t$, $v_t$), what is the step size at the first step? Explain why bias correction is important in early training.
3. For a 784→256→10 ReLU network initialized with $\mathrm{Var}(w) = 1/n_{in}$, estimate how the activation variance changes at each layer, and explain why switching to $2/n_{in}$ can correct it.
