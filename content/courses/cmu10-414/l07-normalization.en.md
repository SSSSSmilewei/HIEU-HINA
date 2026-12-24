> This page is an English translation of the Chinese study notes compiled by the HINA Association for CMU 10-414/714 Deep Learning Systems (dlsyscourse.org, by Zico Kolter and Tianqi Chen); the Chinese notes are based on the official slides, notes and the Needle assignment framework. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

In the previous lecture, we assembled the four-piece toolkit of the neural network library, and the training loop was reduced to just a dozen or so lines; but there is still a gap between “it runs” and “it trains stably, trains fast, and generalizes well.” Official Lecture 9, “Normalization and Regularization,” covers two groups of techniques (this lecture also spends a lot of space on the narrative of the “layer-by-layer evolution of features” in neural networks, to help build intuition about what deep networks are learning; this page takes the parts directly relevant to engineering): one group governs training stability and speed—Batch Normalization (BatchNorm) and Layer Normalization (LayerNorm); the other group governs generalization—L2 regularization, Dropout, and early stopping. These techniques should be viewed together with the optimizers and initialization from the previous lecture: the official notes repeatedly emphasize that optimization, initialization, normalization, and regularization are a set of interacting components, and none of them works in isolation.

This page first explains why normalization layers are needed: initialization can only guarantee the activation scale at the starting point, and during training the scale will drift. It then moves into the main body of the page—BatchNorm's full formula, a hand-calculated worked example with 4 samples by 2 features, the two modes of training and inference, and the update of the moving average; next it covers the LayerNorm formula and, on the same data, a comparative worked example, explaining the property differences caused by the two having different statistical dimensions, as well as why Transformer chooses LayerNorm. The regularization section covers the scaling details and intuition of Dropout, the relationship between L2 and weight decay (adding where AdamW fits), and the procedure for early stopping. All numerical examples remain small enough to verify by hand.

## Why normalization layers are needed

In the previous lecture, we used variance propagation to derive Xavier and He initialization: keeping the variance of each layer’s output stable at the outset. But as soon as training begins, the weights move, and the distribution of activations changes along with them. The official lecture notes showed a somewhat counterintuitive phenomenon: for a network trained on MNIST to a 5% error rate, the scale of activations in each layer still bears a clear imprint of initialization—the distribution differences at the initial moment do not automatically disappear just because training succeeds; worse, as the parameters of the preceding layers are updated, the input distribution seen by each layer drifts throughout the entire training process.

The classic account gave this phenomenon a name: Internal Covariate Shift (ICS)—the input distribution to layer $l$ depends on the parameters of layers $1$ through $l-1$; with each update step in the preceding layers, this layer’s “input data” changes, and the subsequent layers have to keep chasing after it and adapting. The original BatchNorm paper (Ioffe and Szegedy, 2015) made reducing ICS its selling point: since the input scale of each layer drifts, insert a layer to forcibly renormalize the activations to a fixed mean and variance.

To be honest, this story later came under a great deal of scrutiny. In Ali Rahimi’s “Test of Time” talk at NeurIPS 2017, there was a sarcastic passage quoted verbatim on the official slides, roughly to the effect of: “All we know about batch normalization is that it works, supposedly because it reduces internal covariate shift. Would you like to know why reducing internal covariate shift speeds up gradient descent? Would you like to see a theorem or an experiment? Would you like to know what internal covariate shift actually is, and whether it is even defined?” Later research (such as the 2018 work by Santurkar et al.) gave a more concrete explanation: BatchNorm makes the loss surface smoother and the gradients more predictable. The takeaway for users is: BatchNorm’s effectiveness has been repeatedly confirmed by a large number of experiments—it allows larger learning rates, converges faster, and is more robust to initialization—but why it works remains unsettled to this day; do not treat textbook causal stories as laws.

The debate around ICS does not affect the framework for engineering judgment: the initialization from the previous lecture is a "static" approach—it sets the scale right only once at the start, and it may fail as soon as the weights move during training; normalization layers are a "dynamic" approach—they reset the scale at every forward step. The two both substitute for and complement each other: a network with BatchNorm is much more tolerant of initialization, but completely arbitrary initialization still will not train; when initialization is done well, the burden on normalization layers is also smaller.

Regardless of the debate over mechanisms, the engineering conclusion is clear: explicitly adding layers to the network that "pull activations back to a standard scale" makes training much easier to tune. Since a "layer" in deep learning can be any computation, normalization itself can of course also be made into a layer. Below we look at two of the most commonly used normalization layers; they normalize along different "directions": one along the batch dimension, and one along the feature dimension.

## BatchNorm

### Formulas

BatchNorm is inserted after the linear or convolutional layer and before the activation function. Suppose a batch has $B$ samples, the activation matrix is $X \in \mathbb{R}^{B \times d}$ ($d$ features), and normalization is performed separately for each feature $j$—both the mean and variance are computed along the batch dimension (dimension 0):

$$\mu_j = \frac{1}{B}\sum_{i=1}^{B} x_{ij}, \qquad \sigma_j^2 = \frac{1}{B}\sum_{i=1}^{B} \left(x_{ij} - \mu_j\right)^2$$

$$\hat{x}_{ij} = \frac{x_{ij} - \mu_j}{\sqrt{\sigma_j^2 + \epsilon}}, \qquad y_{ij} = \gamma_j \hat{x}_{ij} + \beta_j$$

Here $\epsilon$ (typically $10^{-5}$) prevents division by zero when the variance vanishes. $\gamma$ and $\beta$ are learnable per-feature scale and shift parameters, initialized to $\gamma = 1$ and $\beta = 0$. The final step is a crucial design choice: if we only normalized, every layer's output would be forced to mean 0 and variance 1, stripping the network of its ability to represent features at different scales; $\gamma$ and $\beta$ hand the power to restore representational capacity back to the network to learn on its own.

### Worked example: 4 samples, 2 features

Take a batch of 4 samples, each with 2 features:

$$X = \begin{pmatrix} 3 & 1 \\ 3 & 5 \\ 7 & 5 \\ 7 & 9 \end{pmatrix}$$

**Step 1: Compute the mean and variance for each feature.** Feature 1 (first column) has values $3, 3, 7, 7$: mean $\mu_1 = (3+3+7+7)/4 = 5$; variance $\sigma_1^2 = \frac{(3-5)^2 + (3-5)^2 + (7-5)^2 + (7-5)^2}{4} = \frac{4+4+4+4}{4} = 4$, standard deviation $\sigma_1 = 2$. Feature 2 (second column) has values $1, 5, 5, 9$: mean $\mu_2 = 5$; variance $\sigma_2^2 = \frac{16 + 0 + 0 + 16}{4} = 8$, standard deviation $\sigma_2 = 2\sqrt{2} \approx 2.828$. Note that the two columns have the same mean and their variances differ by a factor of two—this is exactly the difference that "per-feature normalization" is meant to handle.

**Step 2: Normalize.** $\hat{x}_{ij} = (x_{ij} - \mu_j)/\sigma_j$: feature 1 yields $(-1, -1, 1, 1)$; feature 2 yields $(-\sqrt{2}, 0, 0, \sqrt{2}) \approx (-1.414, 0, 0, 1.414)$—the identical values (the two 5s) both normalize to 0 because they are exactly equal to the mean.

$$\hat{X} = \begin{pmatrix} -1 & -\sqrt{2} \\ -1 & 0 \\ 1 & 0 \\ 1 & \sqrt{2} \end{pmatrix}$$

**Step 3: Scale and shift.** Take $\gamma = (2, 1)$, $\beta = (0.5, -1)$: $y_{ij} = \gamma_j \hat{x}_{ij} + \beta_j$. Feature 1: $2 \times (-1) + 0.5 = -1.5$, $2 \times 1 + 0.5 = 2.5$; feature 2: $1 \times (-\sqrt{2}) - 1 = -\sqrt{2} - 1 \approx -2.414$, $0 - 1 = -1$, $\sqrt{2} - 1 \approx 0.414$.

$$Y = \begin{pmatrix} -1.5 & -2.414 \\ -1.5 & -1.0 \\ 2.5 & -1.0 \\ 2.5 & 0.414 \end{pmatrix}$$

The entire page can be computed by hand; readers should verify it from start to finish.

### Training and inference: moving average

The formula above uses the statistics of the “current batch,” which only holds during training. At inference time, often only one sample arrives at a time; the mean and variance of a single sample are meaningless (the variance is 0); moreover, we want the prediction for the same input to be deterministic and not depend on which other samples it happens to be batched with. Therefore, BatchNorm has two modes: training mode uses batch statistics and at the same time accumulates the batch statistics into “moving averages” (running mean/var) in the form of an exponential moving average; inference mode directly uses the accumulated moving averages.

Let the momentum be $m$ (the framework default is $m = 0.1$); on each training forward pass:

$$\mu_{run} \leftarrow (1-m)\,\mu_{run} + m\,\mu_B, \qquad \sigma^2_{run} \leftarrow (1-m)\,\sigma^2_{run} + m\,\sigma^2_B$$

The initial values of the moving averages are $\mu_{run} = 0$ and $\sigma^2_{run} = 1$. Worked example: continuing with the statistics of the first batch above, $\mu_B = 5$ (the two features are the same) and $\sigma^2_B = (4, 8)$. After updating, $\mu_{run} = 0.9 \times 0 + 0.1 \times 5 = 0.5$, $\sigma^2_{run} = 0.1 \times 4 = 0.4$ and $0.1 \times 8 = 0.8$. Suppose the next batch statistics are $\mu_B = 7$ and $\sigma^2_B = 2$; update again: $\mu_{run} = 0.9 \times 0.5 + 0.1 \times 7 = 1.15$; for the first feature, $\sigma^2_{run} = 0.9 \times 0.4 + 0.1 \times 2 = 0.56$. After training for several thousand steps, the moving averages converge to the mean and variance of the “long-term average over the training set,” and at inference time they are used in place of the batch statistics.

This is exactly where the `training` field of the Module from the previous lecture comes into play: in `forward`, two paths are taken according to `self.training`. A simplified Needle-style implementation:

```python
class BatchNorm1d(Module):
    def __init__(self, dim, momentum=0.1, eps=1e-5):
        self.weight = Parameter(ndl.ones(dim))     # gamma：可学习的逐特征缩放
        self.bias = Parameter(ndl.zeros(dim))      # beta：可学习的逐特征平移
        self.running_mean = ndl.zeros(dim)         # 推理用，初值 0
        self.running_var = ndl.ones(dim)            # 推理用，初值 1
        self.momentum, self.eps = momentum, eps

    def forward(self, x):
        if self.training:                           # 训练：批统计 + 更新移动平均
            mean = x.mean(0)
            var = ((x - mean.broadcast_to(x.shape)) ** 2).mean(0)
            self.running_mean = (1 - self.momentum) * self.running_mean + self.momentum * mean
            self.running_var = (1 - self.momentum) * self.running_var + self.momentum * var
        else:                                       # 推理：直接用移动平均
            mean, var = self.running_mean, self.running_var
        x_hat = (x - mean) / ((var + self.eps) ** 0.5)
        return self.weight * x_hat + self.bias
```

### Coordination with initialization and architecture

BatchNorm has a property worth examining. For the formulas on this page, if the previous layer's output is globally scaled by a factor of $a$ and shifted by $b$, i.e. $x_{ij} \to a\,x_{ij} + b$, then $\mu_j \to a\mu_j + b$, $\sigma_j^2 \to a^2 \sigma_j^2$, and after substitution the normalized result $\hat{x}_{ij}$ remains unchanged. In other words, BatchNorm completely absorbs the degree of freedom "the scale of the previous layer's output"—this is the algebraic root of "allowing a larger learning rate and being more robust to initialization": if the scale is wrong, downstream cannot feel it. Two engineering corollaries: First, the convolution or linear layer before BN does not need a bias—the mean subtraction step eliminates the constant offset, and the shift responsibility is taken over by $\beta$, so common implementations directly omit bias in the layer before BN; second, the positional convention for BN is "after the convolution or linear layer, before the activation function"; conv-BN-ReLU is the standard order, and reversing it will discount the effect.

By the way, regarding backpropagation: BatchNorm's gradient is somewhat special—normalization uses the mean and variance of the entire batch, so each sample's output contributes to each sample's input, and the gradient is coupled across samples and cannot be computed independently per sample. This is exactly why the previous lecture said "a dedicated BN operator needs to be implemented": it cannot be completed efficiently by simply assembling several existing operators (assembly can also compute it correctly, but performance is poor). By contrast, LayerNorm's statistics do not cross samples, so backpropagation is naturally independent per sample, and implementation is much more straightforward.

Two practical reminders. First, the variance of the batch statistics is computed using the biased version "divide by $B$" (the worked example on this page does exactly this). Second, during training BatchNorm's output depends on which other samples are in the batch; the smaller the batch, the noisier the batch statistics. Take the data on this page and choose a small batch $\begin{pmatrix} 3 & 1 \\ 3 & 5 \end{pmatrix}$ with only two samples: both values of feature 1 are 3, the within-batch variance is 0, normalization yields $\hat{x} = (3-3)/\sqrt{0 + \epsilon} \approx 0$, and the discriminative information in this column is erased for the entire column; feature 2's variance of 4 is still normal. When the batch size is 1, the variance of all features is always 0, and normalization completely degenerates—so small-batch training scenarios should avoid BatchNorm, which is exactly where the next section's LayerNorm comes in.

## LayerNorm

### Formula: along the feature dimension, independently for each sample

LayerNorm rotates the normalization direction by 90 degrees: it does not look at other samples in the batch; each sample normalizes along the feature dimension by itself. Suppose a single sample has $d$ features:

$$\mu_i = \frac{1}{d}\sum_{j=1}^{d} x_{ij}, \qquad \sigma_i^2 = \frac{1}{d}\sum_{j=1}^{d} \left(x_{ij} - \mu_i\right)^2$$

$$\hat{x}_{ij} = \frac{x_{ij} - \mu_i}{\sqrt{\sigma_i^2 + \epsilon}}, \qquad y_{ij} = \gamma_j \hat{x}_{ij} + \beta_j$$

$\gamma$ and $\beta$ are still learnable per feature, same as BatchNorm; the difference lies entirely in where the statistics come from.

### A comparative worked example using the same data

Take the same batch of data from the BatchNorm worked example and normalize along rows instead. Compute row by row: row 1 $(3, 1)$: mean $2$, variance $\frac{1+1}{2} = 1$, standard deviation $1$, normalized to get $(1, -1)$; row 2 $(3, 5)$: mean $4$, variance $1$, get $(-1, 1)$; row 3 $(7, 5)$: mean $6$, variance $1$, get $(1, -1)$; row 4 $(7, 9)$: mean $8$, variance $1$, get $(-1, 1)$. All four rows happen to yield $\pm 1$:

$$\hat{X}_{LN} = \begin{pmatrix} 1 & -1 \\ -1 & 1 \\ 1 & -1 \\ -1 & 1 \end{pmatrix}$$

With the same data, BatchNorm normalizes column by column and produces columns of the form $(-1, -1, 1, 1)$ and $(-\sqrt{2}, 0, 0, \sqrt{2})$, while LayerNorm normalizes row by row and produces rows of $\pm 1$—the worlds seen by the two methods are completely different.

### Comparison and use cases

| Dimension | BatchNorm | LayerNorm |
| --- | --- | --- |
| Statistics dimension | Along the batch dimension, per feature | Along the feature dimension, per sample |
| Depends on other samples in the batch | Yes, the smaller the batch, the noisier | No, self-consistent for a single sample |
| Inference behavior | Uses moving averages; training and inference differ | Same set of formulas; training and inference are consistent |
| Typical scenarios | Vision networks, large batches | Sequence models, small batches, Transformer |

The reasons Transformer chooses LayerNorm can be read from the table: language model inputs are variable-length sequences, aligned within a batch by padding, and BatchNorm would count padding positions into the batch statistics; during autoregressive decoding, often only one time step is processed at a time, so batch statistics are not available at all; LayerNorm does not need moving averages, its training and inference formulas are strictly consistent, and there is no additional engineering pipeline for “statistics accumulation.” The official lecture notes also mention an empirical observation: for ordinary fully connected networks, the training loss obtained with LayerNorm is often harder to drive down than with BatchNorm (the relative scale between samples itself is useful discriminative information); it is a popular choice for sequence and attention scenarios. Two side notes: first, BatchNorm inference uses moving averages, and moving averages always deviate from the “true batch statistics of the current data,” with the deviation larger when the data distribution changes over time—when retraining (fine-tuning) after deployment, remember to let the moving averages catch up again; second, modern large language models commonly use RMSNorm, a simplified version of LayerNorm: remove mean centering and divide only by the root mean square $\sqrt{\frac{1}{d}\sum_j x_{ij}^2}$, saving one statistic and one subtraction, with comparable results.

## Dropout

Normalization handles training stability, while regularization handles another matter: deep networks have more parameters than samples and are capable of memorizing the training set completely (overfitting), whereas we want the patterns they learn to also hold for new data. The first explicit regularization method is dropout (Dropout): during training, each activation is randomly set to zero with probability $p$, and surviving activations are scaled up by $\frac{1}{1-p}$ to compensate:

$$\hat{x}_i = \frac{m_i}{1-p}\, x_i, \qquad m_i \sim \mathrm{Bernoulli}(1-p)$$

At inference time, no random operation is performed, and no scaling is applied. This “scale during training, do nothing at inference” formulation is called inverted dropout, and its advantage is that the inference path is clean and the expectations during training and inference are aligned: the expected value of each activation remains $\mathbb{E}[\hat{x}_i] = \frac{1-p}{1-p} x_i = x_i$.

Worked example: take vectors $x = (2, 4, 6)$ and $p = 0.5$; if a certain training step draws mask $m = (1, 0, 1)$, then the output is $(2 \times 2, 0, 6 \times 2) = (4, 0, 12)$. Enumerating all 8 masks and averaging, the expectation of the output vector comes back exactly to $(2, 4, 6)$—the scaling factor $\frac{1}{1-p} = 2$ is chosen precisely to make this hold, and readers can compute all 8 cases themselves to verify it.

```python
class Dropout(Module):
    def __init__(self, p_dropout=0.5):
        self.p_dropout = p_dropout

    def forward(self, x):
        if self.training and self.p_dropout > 0:
            mask = init.randb(*x.shape, p=1 - self.p_dropout)  # 伯努利掩码：1 保留、0 丢弃
            return x * mask / (1 - self.p_dropout)             # 存活者放大 1/(1-p)
        return x                                               # 推理：原样输出
```

Why can random zeroing regularize? Two commonly used intuitions. Ensemble perspective: each mini-batch is equivalent to training a subnetwork with a random subset of units deleted, and the final model approximates an ensemble of exponentially many subnetworks, averaging away the overfitting of individual units. Co-adaptation perspective: if two features always appear together and the network relies on their combination, randomly dropping one of them forces each unit to be useful independently (not to “co-adapt” with its companions, co-adaptation). In practice, Dropout is mainly used between fully connected layers, with $p$ often set to 0.5 (smaller values for the input layer); in convolutional networks BatchNorm is often sufficient, while in Transformers Dropout is also added even on attention weights. Also note that the ordering and interference issues when Dropout and BatchNorm are used together have been much discussed in the literature; in engineering practice the two are usually placed in a staggered manner. From the perspective of automatic differentiation, Dropout is also simple: mask multiplication is an application of the “gradient interchange” of the multiplication gate from the previous lecture—dropped units receive no gradient at that step, and the gradients of surviving units are scaled by $\frac{1}{1-p}$. It is somewhat similar to ReLU (both set a portion of activations to zero); the difference is that ReLU is determined by the sign of the input, while Dropout is determined by random numbers: the former is deterministic feature selection, the latter is random ensembling during training.

## L2 and Early Stopping

### L2 Regularization and Weight Decay

The second explicit regularization method is L2 regularization: append a term to the loss that penalizes the sum of squares of large weights; $\frac{\lambda}{2}$ is to make the coefficient clean when differentiating:

$$\min_\theta \; L(\theta) + \frac{\lambda}{2}\|\theta\|^2$$

Taking the gradient with respect to the parameters yields an extra term $\lambda\theta$, so the SGD update becomes:

$$\theta \leftarrow \theta - \alpha (\nabla L(\theta) + \lambda \theta)$$

Intuitive reading: at each step, in addition to “moving along the gradient,” it also pulls the parameters a little toward zero; the larger the weight, the harder the pull; to ensure that this decay term does not dominate, one needs $\alpha\lambda < 1$, so when $\lambda$ becomes larger, the learning rate often needs to be reduced in tandem. Large weights usually correspond to sharp solutions that “memorize individual samples”; penalizing them forces the network to fit the data with a smoother function. For SGD, this formula has an equivalent form: first shrink the weights to $(1 - \alpha\lambda)\theta$, then subtract the gradient, so it is also called weight decay.

The setup left from the previous lecture pays off here: for SGD, L2 regularization and weight decay are completely equivalent; but for Adam they are not equivalent—after $\lambda\theta$ is added to the gradient, it is averaged by the first moment and then scaled by $\sqrt{\hat{v}}$, so the actual amount of decay each parameter receives is different. AdamW (Loshchilov and Hutter) fixes this by decoupling: the decay does not enter the gradient and is subtracted directly from the update:

$$\theta \leftarrow \theta - \alpha\left(\frac{\hat{m}}{\sqrt{\hat{v}} + \epsilon} + \lambda\theta\right)$$

This way each parameter receives decay of the same proportion, and AdamW is also the default choice paired with Adam today.

### Early stopping

The third method is the cheapest: early stopping. The approach is to reuse the validation loop from the previous lecture—at the end of each epoch, compute the loss once on the validation set; if for several consecutive epochs (this number of tolerated epochs is called patience, often 5 to 10) the validation loss no longer decreases, then decide that 'continuing training will only lead to overfitting,' stop training, and roll back to the parameter checkpoint from the time when validation loss was lowest. It does not touch the model or the optimizer, only uses an extra copy of validation data and a counter, yet it is often the most cost-effective regularization method: the training curve itself is the best monitoring signal. A side-by-side comparison of the three explicit regularization methods:

| Method | What it constrains | Extra overhead | Key hyperparameter |
| --- | --- | --- | --- |
| L2 / AdamW | Magnitude of the weight norm | One elementwise multiply-add per step | $\lambda$ (often $10^{-4}$ to $10^{-2}$) |
| Dropout | Co-adaptation among units | Generate a random mask during training | Dropout rate $p$ |
| Early stopping | Effective number of training epochs | Validation loop and checkpointing | patience (number of tolerated epochs) |

They do not conflict with each other and are often used in combination in practice: constraining weight magnitude, unit co-adaptation, and the number of training epochs, respectively. If $\lambda$ is too large, the constraint is too strong and leads to underfitting; if too small, it is equivalent to adding nothing. When tuning, first fix a moderate value and observe the direction using the validation set loss.

## Summary and Self-Check

Key points recap:

- Normalization layers force activations back to a fixed mean and variance, allowing larger learning rates, faster convergence, and greater robustness to initialization; the mechanism of 'why it works' is not settled, and internal covariate shift is only the classic narrative.
- BatchNorm computes statistics per feature along the batch dimension; during training it uses batch statistics and updates the moving average with momentum $m$, while inference uses the moving average; too small a batch will distort the batch statistics.
- LayerNorm computes statistics per sample along the feature dimension, using the same formula in training and inference; choose it for sequences, small batches, and Transformer scenarios.
- Dropout zeroes out with $p$ during training and scales up the survivors by $\frac{1}{1-p}$, and does nothing during inference; the expectation remains unchanged, and it can be viewed as an ensemble of a large number of random subnetworks.
- L2 regularization adds $\lambda\theta$ to the gradient; in SGD it is equivalent to weight decay, while in Adam one needs AdamW to decouple it; early stopping is triggered by validation set loss and rolls back to the best checkpoint.

Self-check questions:

1. Hand-calculate the $4 \times 2$ batch on this page from scratch: first BatchNorm (including the scale and shift of $\gamma = (2,1)$ and $\beta = (0.5,-1)$), then LayerNorm; write out both result matrices and verify them with NumPy.
2. Why does BatchNorm's moving average need to be updated during training? If, after training ends, you directly use the last batch's statistics for inference, where would problems arise? Suppose that after two rounds of moving averaging, $\mu_{run} = 1.15$, and feature 1's $\sigma^2_{run} = 0.56$; use inference mode to compute the output for feature value 3 ($\gamma = 2$, $\beta = 0.5$), compare it with the output in training mode (batch statistics $\mu = 5$, $\sigma^2 = 4$), and explain where the difference comes from.
3. For $x = (2, 4, 6)$ and $p = 0.5$, compute all outputs of the 8 masks, verify that the expectation equals $(2, 4, 6)$; then explain why AdamW takes $\lambda\theta$ out of the gradient.
