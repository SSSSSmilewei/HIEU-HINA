> This page is an English translation of the Chinese study notes compiled by the HINA Association for CMU 10-414/714 Deep Learning Systems (dlsyscourse.org, by Zico Kolter and Tianqi Chen); the Chinese notes are based on the official slides, notes and the Needle assignment framework. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

Applying the fully connected networks from the previous lectures directly to images is not cost-effective: a small $32 \times 32$ image flattens to 3072 dimensions, and the first fully connected layer alone requires tens of millions of parameters; moreover, the semantics of images are local—determining whether a pixel belongs to a cat ear only requires looking at a small surrounding region. Convolutional Neural Network (CNN) writes these two image priors directly into the architecture: local connectivity lets each output see only a small patch of the input, and weight sharing lets the same kernel slide across the entire image and be reused. The first half of this page corresponds to official Lecture 10, “Convolutional Networks”: how convolutional layers are defined, how output dimensions and parameter counts are calculated, and pooling and the lineage of classic architectures; the second half incorporates the implementation notebook from official Lecture 14: how convolution is turned into a single large matrix multiplication (im2col), why this is fastest, and the forward and backward passes of the `Conv` operator in Needle assignment HW4.

Consistent with the rhythm of the entire course, this lecture is also paired as an “algorithm lecture + implementation lecture”: the structural arithmetic (output dimensions, parameter count, multiply-add count) is the first part, using a $32 \times 32 \times 3$ input and six $5 \times 5 \times 3$ kernels to do a complete worked example; the implementation arithmetic is the second part, using a $4 \times 4$ input and a $2 \times 2$ kernel to list the im2col unfolded matrix column by column, then verify it with a Python program. Both sets of numbers are small enough to be checked by hand, and readers should be sure to work through them once—90% of engineering intuition for convolutional networks is built on this arithmetic of dimensions and costs. On a broader note: flattening a commonly used ImageNet $224 \times 224 \times 3$ input gives 150,528 dimensions, and a fully connected layer with a 4096-dimensional hidden layer would have more than 600 million parameters; convolutional architectures are the only feasible solution for image tasks in terms of parameter count. The three lectures starting from this page (convolution, recurrence, attention) respectively handle three kinds of structured inputs—images, sequences, and sets—and the approach is the same: encode the input’s priors into the structure, and hand the structure over to the implementation.

## Convolutional layer

### Cross-correlation and "convolution"

In mathematics, the convolution of two functions requires first flipping one of them and then sliding and summing; the operation actually performed in deep learning does not flip the kernel—it directly slides the kernel window over the image and computes a dot product at each position. Strictly speaking, this is called cross-correlation, but the entire field calls it “convolution,” and this page follows that convention. The only difference is that “what is learned is the flipped kernel,” which has no substantive impact for learnable kernels.

For a single-channel input of $H \times W$ and a kernel of $k \times k$, the value at output position $(i, j)$ is:

$$y_{ij} = \sum_{a=0}^{k-1} \sum_{b=0}^{k-1} w_{ab}\, x_{i+a,\; j+b}$$

Each time the window slides, it produces one output; the input region covered by the window is called the receptive field of this output. When stacking multiple convolution layers (with stride 1), the receptive field expands layer by layer: two $3 \times 3$ layers stacked together have an equivalent receptive field of $5 \times 5$ ($1 + 2 \times (3-1) = 5$); three layers give $7 \times 7$. Modern networks prefer small kernels stacked deeply: a $3 \times 3$ kernel has fewer parameters, and the receptive field is made up for by depth. The expansion rule across multiple layers can be written as a formula: the receptive field of the output of layer $l$ is $r_l = r_{l-1} + (k_l - 1)\prod_{i < l} s_i$, where $\prod s_i$ is the product of the strides of all preceding layers—layers with large strides make the receptive field grow in jumps. According to this formula, two $3 \times 3$ layers (stride 1) stacked give $1 + 2 + 2 = 5$, and then connecting a pooling layer with stride 2 and one $3 \times 3$ layer makes the receptive field jump to $5 + 2 \times 2 = 9$.

Use a minimal example to make the definition concrete: input $3 \times 3$

$$x = \begin{pmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \\ 7 & 8 & 9 \end{pmatrix}, \qquad w = \begin{pmatrix} 1 & 0 \\ 0 & 1 \end{pmatrix}$$

stride 1, no padding, output $2 \times 2$. This kernel only adds the two elements on the diagonal of the window: $y_{11} = 1 + 5 = 6$, $y_{12} = 2 + 6 = 8$, $y_{21} = 4 + 8 = 12$, $y_{22} = 5 + 9 = 14$, yielding $\begin{pmatrix} 6 & 8 \\ 12 & 14 \end{pmatrix}$. If replaced with a randomly initialized kernel, each output is the sum of four pairwise products. The window sliding and sharing the same set of weights across positions—both are fully reflected in the formula.

Why are these two priors worth writing into the architecture? A fully connected network has to learn a separate “cat ear detector” for each input position, and relearn it when the cat moves one cell; a convolutional network puts “locality” and “translation invariance” into the architecture as inductive bias, so the network only needs to learn one ear template and slide it over the whole image, which is much more data-efficient. The cost is limited expressiveness (it is not naturally invariant to rotation or scaling), so “priors” are always a trade-off: if the architecture is given correctly, the data requirement is lower; if given incorrectly, the model’s capability is also boxed in.

### Multi-channel Input and Output

Real images have multiple channels (a color image has 3 channels), and feature maps also accumulate more and more. Convention: for an input with $C_{in}$ channels, use $C_{out}$ kernels of size $k \times k \times C_{in}$—each kernel weights and sums the local windows across all input channels into a scalar:

$$y_{ijn} = \sum_{c=1}^{C_{in}} \sum_{a=0}^{k-1} \sum_{b=0}^{k-1} w_{abcn}\, x_{i+a,\; j+b,\; c} + b_n$$

Each output channel $n$ has its own kernel and bias, and the output is a stack of $C_{out}$ feature-map channels. The official notes offer an even more unified perspective: viewing the cross-channel slice of the kernel at each offset $(a, b)$ as a small matrix $w_{ab} \in \mathbb{R}^{C_{in} \times C_{out}}$, multi-channel convolution upgrades scalar multiplication into matrix-vector multiplication—at each spatial offset inside the window, we apply a channel-by-channel linear map and sum the results. This explains why $1 \times 1$ convolutions are useful: they perform pure linear mixing across channels without aggregating spatial information, making them ideal for changing feature-map dimensionality (exactly how ResNet bottleneck blocks go $1 \times 1 \to 3 \times 3 \to 1 \times 1$).

### Parameter accounting: why convolution saves money

Take the example of “mapping a $32 \times 32 \times 3$ image to $32 \times 32 \times 6$ features” to compare three connection schemes. Fully connected: each output is connected to all inputs; there are $3072 \times 6144 = 18{,}874{,}368$ weights, and including biases there are $18{,}880{,}512$ parameters in total; one forward pass requires $18{,}874{,}368$ multiply-adds. Local connection without sharing: each output connects only to the $5 \times 5 \times 3 = 75$ inputs in its own window; weights drop to $6144 \times 75 = 460{,}800$, with the same number of multiply-adds. Convolution (local + shared): all $6144$ positions share 6 kernels; there are only $6 \times 75 + 6 = 456$ parameters, and multiply-adds still require $460{,}800$. After these three steps, parameters are reduced from nearly twenty million to a few hundred, but the amount of computation is only reduced to $1/41$ of that of the fully connected case—what convolution mainly saves is parameters and memory; the computation has to be handled by efficient implementations later. Summarize with symbols: fully connecting $H \times W \times C_{in}$ to $H \times W \times C_{out}$ requires $(HWC_{in}) \times (HWC_{out})$ weights, and the spatial size enters this count squared; a convolution layer needs only $O(k^2 C_{in}C_{out})$ weights, independent of spatial size. The larger the spatial size, the more lopsided this accounting becomes. The next section turns this accounting into a general formula.

## Convolution arithmetic

### Output size

Let the input height be $H$, the kernel be $k$, padding be $p$, and stride be $s$; the output size is:

$$O = \left\lfloor \frac{H + 2p - k}{s} \right\rfloor + 1$$

Padding is adding $p$ layers around the input (usually zeros), and stride is the number of cells the window moves each step. The same applies in the width direction. Just remember two common combinations: for an odd kernel, take $p = (k-1)/2$, $s = 1$, and the output size stays unchanged; $k = 2$, $s = 2$ (or an odd kernel $s=2$ with appropriate padding), and the output is halved.

### Worked example: 32×32×3 input, six 5×5×3 kernels, stride 1, padding 2

This is the signature configuration from the official lecture notes; let's compute each number item by item.

**Output size.** Height direction: $\frac{32 + 2 \times 2 - 5}{1} + 1 = 31 + 1 = 32$; similarly for width, the output is $32 \times 32$.

**Output channels.** There are 6 kernels, each kernel produces one channel, and the output is $32 \times 32 \times 6$—the size is the same as the input, while the number of channels changes from 3 to 6.

**Parameter count.** Each kernel has $5 \times 5 \times 3 = 75$ weights, and the 6 kernels have $6 \times 75 = 450$ in total, plus 6 biases (one per output channel):

$$6 \times (5 \times 5 \times 3) + 6 = 450 + 6 = 456$$

**Number of multiply-adds.** Each output element requires 75 multiply-adds, and the output has $32 \times 32 \times 6 = 6144$ elements in total:

$$32 \times 32 \times 6 \times 5 \times 5 \times 3 = 6144 \times 75 = 460{,}800$$

If multiplication and addition are counted separately, the floating-point operation count is about $9.2 \times 10^5$ FLOPs (each multiply-add counts as 2). For the same layer, if padding is removed, the output becomes $\frac{32 - 5}{1} + 1 = 28$, i.e. $28 \times 28 \times 6$, the parameter count is unchanged (456), and the multiply-add count drops to $28 \times 28 \times 6 \times 75 = 352{,}800$; if stride 2 and padding 2 are further used, the output is $\lfloor 31/2 \rfloor + 1 = 16$, i.e. $16 \times 16 \times 6$, and the multiply-add count is only $16 \times 16 \times 6 \times 75 = 115{,}200$. Putting several configurations of this layer together makes it more intuitive:

| Configuration | Output size | Parameter count | Multiply-add count |
| --- | --- | --- | --- |
| $k=5$, $p=2$, $s=1$ | $32 \times 32 \times 6$ | 456 | 460,800 |
| $k=5$, $p=0$, $s=1$ | $28 \times 28 \times 6$ | 456 | 352,800 |
| $k=5$, $p=2$, $s=2$ | $16 \times 16 \times 6$ | 456 | 115,200 |

The parameter count is determined only by the kernel and the number of channels; the size configuration only affects the computation count and the input size of the next layer. There is also a commonly used design rule hidden in these formulas: the deeper the network, the smaller the spatial size and the larger the number of channels (VGG and ResNet both double the channels at each downsampling, $64 \to 128 \to 256 \to 512$). The reason can be read directly from the multiply-add formula: for each layer's multiply-add $\propto HWC_{in}C_{out}$, halving $H \times W$ and doubling $C$ leaves the total computation unchanged, while the representational power of features is shifted to the channel dimension. The design of convolutional networks is basically doing this arithmetic among the three: parameter count, multiply-add count, and feature map size.

## Pooling and Classic Architectures

### Pooling

A pooling layer performs local aggregation on the feature map: max pooling takes the maximum value within the window, and average pooling takes the average. It has no parameters to learn, and its size formula has the same form as convolution (usually without padding):

$$O = \left\lfloor \frac{H - k}{s} \right\rfloor + 1$$

Use a $4 \times 4$ input (the matrix formed by arranging 1 to 16 in the im2col worked example) to demonstrate once: $2 \times 2$ max pooling with stride 2 takes the maximum value of each non-overlapping window; the four windows $(1,2,5,6)$, $(3,4,7,8)$, $(9,10,13,14)$, $(11,12,15,16)$ respectively retain $6, 8, 14, 16$, and the output is $\begin{pmatrix} 6 & 8 \\ 14 & 16 \end{pmatrix}$. Pooling does not change the number of channels and basically does not use padding. The most commonly used is this $2 \times 2$, stride 2 max pooling: a $32 \times 32$ feature map becomes $16 \times 16$, retaining one strongest response every four positions, saving computation for later layers and bringing a small degree of translation invariance. Two extremes are worth knowing: strided convolution can complete downsampling in the convolution step itself, and modern architectures often use it to replace pooling; global average pooling compresses the entire $H \times W$ feature map into one number, turning $H \times W \times C$ into a $C$-dimensional vector, and ResNet uses it to replace the fully connected layer at the end of the network, with the parameter count almost reduced to zero.

### Lineage: From LeNet to ResNet

One sentence for each of the four milestones. LeNet-5 (LeCun et al., 1998): the ancestor of convolution + pooling + fully connected layers, used for handwritten digit recognition; it is exactly the kind of network in the worked example on this page—its first layer is precisely a $32 \times 32 \times 1$ input, 6 $5 \times 5$ kernels, no padding: output $28 \times 28 \times 6$, with $6 \times 25 + 6 = 156$ parameters, differing from the worked example on this page only in padding and number of input channels. AlexNet (Krizhevsky et al., 2012): won the ImageNet competition by a large margin; the combination of ReLU, Dropout, and GPU training brought deep learning back to center stage; its eight-layer architecture and roughly 60 million parameters do not look large today, but at the time it had to be split across two GPUs for training. The default trio of the modern convolution block was thus established: convolution, batch normalization (which was discussed separately in the normalization lecture), and ReLU, packaged together and stacked repeatedly. VGG (Simonyan and Zisserman, 2014): used only $3 \times 3$ small kernels, stacked depth to 16 and 19 layers, and with the plainest repetition proved that “depth itself” is the main source of performance. ResNet (He et al., 2015): introduced the residual connection, pushing depth beyond 152 layers:

$$y = F(x) + x$$

Here, $F(x)$ is the “residual” formed by two or three convolutional layers, and $+x$ is the cross-layer identity shortcut. The motivation is an empirical predicament: when a plain network is made deeper, the training error does not decrease but instead increases—this is not overfitting (it also gets worse on the training set), but purely that optimization becomes harder, which the literature calls degradation. The identity shortcut gives optimization a fallback: the extra layers can at worst learn to become $F(x) = 0$, and the whole block degenerates into an identity mapping, so depth is no longer “the deeper, the harder to train”; during backpropagation, gradients can also travel along the shortcut directly to shallow layers, which is the same design idea as the previously discussed LSTM cell state. The residual structure has since become a default component of almost all deep networks—every Transformer block also has it.

## im2col and implementation

The multiply-add count of convolution is not small, and computing it element by element with seven nested for loops would be unacceptably slow. The approach in the official Lecture 14 notebook is to transform convolution into a single matrix multiplication (GEMM, GEneral Matrix Multiply), so that all computation falls onto the most optimization-favored matrix multiplication. The method is called im2col (image to column): take the local input of each sliding window and arrange it into a column of a matrix.

### Worked example: 4×4 input, 2×2 kernel

Take the input and the kernel:

$$x = \begin{pmatrix} 1 & 2 & 3 & 4 \\ 5 & 6 & 7 & 8 \\ 9 & 10 & 11 & 12 \\ 13 & 14 & 15 & 16 \end{pmatrix}, \qquad w = \begin{pmatrix} 1 & 2 \\ 3 & 4 \end{pmatrix}$$

Stride 1, no padding, output $3 \times 3$, for a total of 9 windows. Define the $(i,j)$-th column of the unfolded matrix as the row-major flattening of the elements within window $(i,j)$: $(x_{i,j},\; x_{i,j+1},\; x_{i+1,j},\; x_{i+1,j+1})^{\top}$. Arrange the 9 columns in order (the column order corresponds one-to-one with the output positions: first the first row (1,1), (1,2), (1,3), then the second row, and finally (3,3)):

$$X_{col} = \begin{pmatrix} 1 & 2 & 3 & 5 & 6 & 7 & 9 & 10 & 11 \\ 2 & 3 & 4 & 6 & 7 & 8 & 10 & 11 & 12 \\ 5 & 6 & 7 & 9 & 10 & 11 & 13 & 14 & 15 \\ 6 & 7 & 8 & 10 & 11 & 12 & 14 & 15 & 16 \end{pmatrix}$$

Check column by column: the 1st column (window (1,1)): the window covers $1, 2, 5, 6$, and row-major flattening is exactly $(1, 2, 5, 6)^{\top}$; the 5th column (window (2,2)) covers $6, 7, 10, 11$, i.e. $(6, 7, 10, 11)^{\top}$; the 9th column (window (3,3)) covers $11, 12, 15, 16$. The kernel is also flattened into a row vector $w_{row} = (1, 2, 3, 4)$, so the entire convolution is one matrix multiplication:

$$w_{row}\, X_{col} = (44,\; 54,\; 64,\; 84,\; 94,\; 104,\; 124,\; 134,\; 144)$$

reshape back to $3 \times 3$ to obtain the convolution output:

$$y = \begin{pmatrix} 44 & 54 & 64 \\ 84 & 94 & 104 \\ 124 & 134 & 144 \end{pmatrix}$$

The 1st output $y_{11} = 1 \times 1 + 2 \times 2 + 3 \times 5 + 4 \times 6 = 44$ is exactly consistent with computing directly according to the sliding-window definition; the 9 numbers can be checked all together with a few lines of NumPy. The multi-channel case is completely isomorphic: $X_{col}$ becomes $(k \cdot k \cdot C_{in}) \times (\text{positions})$, and the flattened kernels are stacked into a matrix $W_{2d}$ of $C_{out} \times (k \cdot k \cdot C_{in})$, and one multiplication yields the output $C_{out} \times \text{positions}$.

### Code snippet

Write the above two steps as a general function (single-channel version; multi-channel is just a generalization over dimensions):

```python
def im2col(x, k, stride=1):
    # x: (H, W) 单通道输入；返回 (k*k, out_h*out_w)，每列是一个窗口的展平
    H, W = x.shape
    out_h, out_w = (H - k) // stride + 1, (W - k) // stride + 1
    cols = []
    for i in range(out_h):
        for j in range(out_w):
            patch = x[i * stride:i * stride + k, j * stride:j * stride + k]  # 取出 k x k 的局部窗口
            cols.append(patch.reshape(-1))     # 按行展平，作为一列
    return np.stack(cols, axis=1)

def conv_by_gemm(x, w):
    k = w.shape[0]
    out = w.reshape(1, -1) @ im2col(x, k)     # 一次矩阵乘完成整个卷积
    return out.reshape(x.shape[0] - k + 1, x.shape[1] - k + 1)
```

The evolution path of the official implementation notebook is worth recounting; it is a standard demonstration of “gradually approaching the fastest implementation.” At the first level, naive multiple loops: seven nested for loops (batch, channel, position, …) compute multiply-add element by element; it is correct but more than two thousand times slower than the framework. At the second level, split by kernel offset: notice that the output can be written in the shape $\sum_{a,b}$ (summing over window offsets $(a,b)$), and for each offset perform a “sliced matrix multiplication” and then accumulate—the loops drop from seven levels to two, and the speed becomes close to usable. At the third level, im2col: hand the summation over to matrix multiplication as well, leaving only one GEMM, and the speed is on the same order as the framework version. The improvement at each level is not mysterious; it is “moving the computation into matrix multiplication.”

### Memory Cost and Why It Is Worth It

There is no free lunch: im2col costs memory. Returning to the $32 \times 32 \times 3$ worked example: the input has $32 \times 32 \times 3 = 3072$ elements, but the unfolded matrix has $(5 \times 5 \times 3) \times (32 \times 32) = 75 \times 1024 = 76{,}800$ elements—each input element is copied into $k^2 = 25$ windows, for a 25× memory blowup. The official notebook also demonstrates an implementation detail: using NumPy's stride trick (`as_strided`), one can make "taking windows" a zero-copy view, but matrix multiplication requires memory-contiguous matrices, so a copy ultimately still has to be materialized—the blowup cannot be avoided, only delayed.

Why it is still worth it: matrix multiplication is the most heavily optimized operator in the entire numerical computing world (tiling, cache, SIMD; this will be expanded in the hardware acceleration lecture). In actual measurements, im2col plus a single GEMM can achieve speed on the same order of magnitude as framework built-in convolution, while naive nested loops are thousands of times slower. Industrial-grade libraries (such as cuDNN) often use finer-grained scheduling such as "implicit GEMM" in real deployments, without actually materializing the entire unfolded matrix, but im2col remains the clearest entry point for understanding convolution implementation—first get this accounting straight, then go read optimization code. This is "trading structural waste for gains in computational form": convolution layers account for the vast majority of multiply-adds in the network, and making them fall into the GEMM fast lane is more important than anything.

## Convolution operators in Needle

Official homework HW4 requires implementing the `Conv` operator in Needle. The storage order follows the official implementation notebook's NHWC: input $Z$ has shape $(N, H, W, C_{in})$, weight shape $(K, K, C_{in}, C_{out})$, bias $(C_{out},)$. Note that compared to the classic textbook "one window per column" layout above, Needle and on-site Homework 4 store the transpose — **one receptive field per row** with shape $(N \cdot o_h o_w,\, K^2 C_{in})$ (e.g. $9 \times 4$ for a $4\times 4$ input with a $2\times 2$ kernel) — so that batch and spatial axes stay on the leading row axis for right-multiplying by $W_{2d}$:

```python
def conv_forward(X, W, stride=1, pad=0):
    # X: (N, H, W, C_in)；W: (K, K, C_in, C_out)
    N, H, Wd, C_in = X.shape
    K = W.shape[0]
    out_h = (H + 2 * pad - K) // stride + 1
    out_w = (Wd + 2 * pad - K) // stride + 1
    X_col = ops.im2col(X, K, stride, pad)     # (N*out_h*out_w, K*K*C_in)
    W_2d = W.reshape(K * K * C_in, C_out)     # 核展平成矩阵
    out = ops.matmul(X_col, W_2d)             # 一次 GEMM 完成全部乘加
    return out.reshape(N, out_h, out_w, C_out)
```

`im2col` and its inverse operation `col2im` are implemented as NDArray operators in C++ and CUDA in HW3/HW4; the Python layer only handles shapes and scheduling. Writing the forward pass as a formula gives:

$$Y_{2d} = A\, W_{2d}, \qquad A \in \mathbb{R}^{(N\, o_h o_w) \times (k^2 C_{in})}, \; W_{2d} \in \mathbb{R}^{(k^2 C_{in}) \times C_{out}}$$

One more note on storage order: this course and the official notebook use NHWC (channels in the last dimension), while PyTorch defaults to NCHW; the two are just layout conventions, and on GPUs NHWC is often more memory-access friendly. When writing operators, hard-coding the dimension order in the documentation is much cheaper than debugging shape errors after the fact.

How is backpropagation computed? It is still the chain rule for matrix multiplication, just with an extra step of “putting it back.” Let $Y = A\, W_{2d}$, where $A$ is the unfolded matrix (one window per row) and $W_{2d}$ is the flattened kernel. The official lecture notes explain it by comparing it with the gradient of a fully connected layer (convolution is inherently a local fully connected layer with shared weights):

$$dW_{2d} = A^{\top}\, dY, \qquad dA = dY\, W_{2d}^{\top}$$

After obtaining $dW_{2d}$, reshaping it back to $(K, K, C_{in}, C_{out})$ gives the kernel gradient. $dA$ is the “gradient of the unfolded matrix,” which finally needs to be scattered back to the input shape via `col2im`: the same input element is shared by $k^2$ windows, and its gradient is the sum of the gradients of all windows covering it, added back one by one (scatter-add), which is exactly the inverse operation of im2col's element duplication. The equivalent statement in convolution form: $dW$ equals the correlation of the input with the error map, and $dX$ equals the full convolution of the error map with the 180-degree-flipped kernel (padding $K-1$); the official slides also point out that transposed convolution (deconvolution) is just implementing the adjoint operator of convolution, which is completely consistent with the im2col perspective.

The corresponding exercise on the site is `im2col-conv`: write out the unfolded matrix column by column on a small image, then compute the convolution result—the worked example on this page with a $4 \times 4$ input and a $2 \times 2$ kernel is its complete solution template.

## Summary and Self-Check

Key points review:

- Deep learning's "convolution" is cross-correlation without flipping the kernel; weight sharing + local connectivity compress the "$32 \times 32 \times 3$ to $32 \times 32 \times 6$" mapping from $18{,}880{,}512$ parameters to 456.
- Output size $O = \lfloor (H + 2p - k)/s \rfloor + 1$; parameter count $C_{out}\,(k^2 C_{in}) + C_{out}$; multiply-adds = number of output elements times $k^2 C_{in}$. Signature worked example: six $5 \times 5 \times 3$ kernels, stride 1, padding 2, output $32 \times 32 \times 6$, 456 parameters, $460{,}800$ multiply-adds.
- Pooling downsamples without parameters ($2 \times 2$, stride 2 halves the side length), and global average pooling handles the final stage; lineage in one sentence: LeNet the originator, AlexNet the revival, VGG stacks small kernels to prove depth, ResNet uses residual $y = F(x) + x$ to solve degradation and pushes depth past one hundred layers.
- im2col turns convolution into a single matrix multiplication: windows flattened into columns, kernels flattened into rows, reshape after

Self-check questions:

1. For a $28 \times 28 \times 1$ input with 16 $3 \times 3$ kernels, stride 1, and padding 1, calculate the output size, parameter count, and multiply-add count; then calculate the three numbers when the stride is 2.
2. For the $4 \times 4$ input and $2 \times 2$ kernel on this page, write out the nine columns of $X_{col}$ column by column, manually compute the nine numbers of $w_{row} X_{col}$, and verify with NumPy; then explain why im2col's memory expansion is exactly a factor of $k^2$, and why `col2im` must accumulate rather than overwrite.
3. Two stacked $3 \times 3$ convolution layers (stride 1) and one $5 \times 5$ convolution layer have the same receptive field: calculate the parameter counts (single-channel input to single-channel output) and multiply-add counts (for a $32 \times 32$ input) for the two schemes respectively, and explain why modern networks choose small kernels.
