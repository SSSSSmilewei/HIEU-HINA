> This page is an English translation of the Chinese study notes compiled by the HINA Association for CMU 10-414/714 Deep Learning Systems (dlsyscourse.org, by Zico Kolter and Tianqi Chen); the Chinese notes are based on the official slides, notes and the Needle assignment framework. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

This page corresponds to Lecture 1 (two class hours) of CMU 10-414/714 "Deep Learning Systems". This course takes the opposite direction from common "deep learning applications" courses: it does not teach you to call ready-made interfaces in PyTorch, TensorFlow, or MXNet to build models and tune parameters, but instead treats these modern frameworks (Framework) as research objects, dissecting them completely from top to bottom and answering three questions: What components make up a deep learning framework? What problem does each component solve? If starting from scratch, can we build one ourselves?

The course gives a clear answer to the third question: yes. The project thread running through the entire course is to build from scratch a small deep learning framework called Needle (Necessary Elements of Deep Learning, the necessary elements of deep learning). Following the sequence of "machine learning fundamentals and softmax regression, automatic differentiation (AD), neural network library abstractions, efficient operators and hardware implementations, and model architectures," we will reproduce, one by one, the most core mechanisms in commercial frameworks. By the end of the course, you will have a small framework you wrote yourself that can train models on real datasets, and you will clearly understand why each of its components exists.

This lecture is the map for the entire course and does three things: first, it presents a layered view of deep learning systems, explaining the responsibilities of each layer and the interfaces between layers; second, it explains why it is worth spending an entire semester learning low-level implementations rather than being content to be a "library caller"; third, it provides a roadmap for Needle's five assignments (HW0 to HW4), explaining the relationship between the on-site online judge (Online Judge, OJ) and the official assignments. Each subsequent lecture corresponds to a piece of this map, and you can return to this page at any point during the course to confirm where you are.

Prerequisites and how to read the lecture notes on this site. Only three prerequisites are needed: linear algebra (matrix multiplication, transpose), calculus (chain rule and gradients), and the ability to write Python and numpy proficiently; no prior machine learning course is required, and softmax regression will be reviewed from scratch on page 2. The official course has 24 lectures (some merged), and this site organizes them into 14 lecture note pages, numbered l01 to l14; each page includes a "small-number worked example" (all numbers manually calculated correctly and verified with programs) and "key code snippets". When reading, it is strongly recommended to follow the worked examples with pen and paper—all the difficult points in this course can stand up to hand-calculation verification. A note on the course numbers: the two numbers 10-414 (undergraduate) and 10-714 (graduate) share the same lecture notes and homework system, and pages on this site uniformly use 10-414/714.

Quick overview of the fourteen pages of lecture notes on this site (numbering and topics; once you finish this page you'll have the overall picture in mind):

| Page | Topic |
| --- | --- |
| l01 | Introduction to deep learning systems (this page) |
| l02 | Machine learning review and softmax regression |
| l03 | Manual neural networks and backpropagation |
| l04 | Automatic differentiation and its implementation |
| l05 | Fully connected networks, optimization, and initialization |
| l06 | Neural network library abstraction and implementation |
| l07 | Normalization and regularization |
| l08 | Convolutional networks and convolution implementation |
| l09 | Hardware acceleration, GPU, and implementation |
| l10 | Training large models |
| l11 | Generative adversarial networks and their implementation |
| l12 | Sequence modeling and recurrent network implementation |
| l13 | Transformer and attention and their implementation |
| l14 | Model deployment and machine learning compilation |

## A Layered View of Deep Learning Systems

A deep learning system can be divided into three layers from user code down to the chip: the application and model layer, the framework layer, and the hardware layer. The same line of code has three completely different identities across these three layers; understanding this layered diagram is a prerequisite for understanding everything that follows.

### Application and Model Layer

The code written by the user is in this layer: defining the network structure and writing the training loop. The pseudocode looks roughly like this:

```python
model = MyNetwork()                       # 定义结构
opt = SGD(model.parameters(), lr=0.1)
for x, y in dataloader:
    loss = cross_entropy(model(x), y)     # 前向：算损失
    opt.zero_grad()
    loss.backward()                       # 反向：算梯度
    opt.step()                            # 更新参数
```

This layer is concerned with “what to do”: what architecture to choose, how many layers, what loss function to use, and how many epochs to train. Note that the user never writes “how to compute gradients”—that is the responsibility of the next layer. Each verb in the five lines of pseudocode above (forward, backward, update) corresponds to a call to a specific mechanism in the framework.

### Framework Layer

The framework layer performs four things for the user, which also constitute the four major components of a framework. First, the tensor abstraction: a multidimensional array with shape, data type, and device (CPU or GPU) information, along with an operator library around it (addition, subtraction, matrix multiplication, convolution, reduction, etc.). Second, the automatic differentiation engine: during forward execution, it records “what operations the user wrote” as a computational graph, and during backward it automatically computes gradients along the graph. Third, the module system: it packages “a set of parameters plus a piece of forward logic” into layers (Linear, ReLU, etc.) and models, supporting nesting and parameter collection. Fourth, the optimizer: after receiving gradients, it updates parameters according to a rule (stochastic gradient descent, Adam, etc.).

Together, these four components imply an important interface contract: the user writes only the forward pass, and the framework handles the backward pass. As long as your forward pass is built entirely from framework operators, gradients are automatic, free, and correct. The main body of this entire course is to build out the mechanisms behind this contract step by step.

### Hardware layer

Further down, all operators ultimately become instructions that actually execute on hardware. CPUs improve throughput through single instruction multiple data (SIMD) instructions and multi-level caches; GPUs hide memory access latency through the parallelism of thousands of threads; specialized accelerators further turn multiply-add into circuits. For the same matrix multiplication, good and bad implementations can differ by several orders of magnitude on hardware. This is the topic of Lectures 11 to 13 (corresponding to the l09 page on this site). For now, remember the conclusion: the quality of operator implementation directly determines training speed. Here is another numerical intuition: a modern CPU takes only on the order of nanoseconds to do one floating-point multiply-add, while fetching data from main memory takes hundreds of nanoseconds—memory access is much more expensive than computation. This is why operator implementations must focus on caches (tiling, data layout), and it is also the question that the entire l09 page answers.

The call path between the three layers can be drawn as:

```text
model(x) → loss.backward() → opt.step()       应用层：用户代码
      │  调用 Tensor / Module / Optimizer 接口
张量分发、计算图记录、自动微分               框架层：Python 前端
      │  逐算子调用后端内核
C++ / CUDA 内核（BLAS、cuDNN 等）            算子层：后端实现
      │  变成指令流、访存与并行
CPU / GPU 执行                             硬件层：真实计算
```

### A single backpropagation call passes through three layers

Using loss.backward() in the training loop as a thread, walk through how the three layers cooperate; this lets you see the overall structure of the course in advance. When the user calls backward, the framework layer first performs a topological sort on the loss node (explained in detail on the l04 page), obtaining a valid evaluation order for all intermediate quantities; then it processes nodes one by one in reverse order: it takes out the operator corresponding to that node (matrix multiplication, addition, ReLU, ...), and hands the gradient passed back from upstream to that operator's reverse implementation—for example, the reverse of matrix multiplication is transpose then multiply; the operator layer translates this reverse operation into calls to the backend (BLAS on CPU, cuDNN-like kernels on GPU); finally, the hardware executes the actual multiply-add and memory access. A single backpropagation is essentially a pipeline in which the framework layer directs, the operator layer runs errands, and the hardware layer does the work. The remaining thirteen pages of lecture notes in this course follow this pipeline station by station. Take a concrete sequence: for a two-layer network of matrix multiplication, adding bias, ReLU, and softmax plus cross-entropy, backpropagation triggers a chain of operator reverses: softmax gradient, matrix multiplication transpose, ReLU mask, then matrix multiplication transpose—the l03 page will explain the local formula for each gate clearly, and the l04 page will automate them.

### Shapes: the everyday contract of the framework layer

The interface between tensor operators is first and foremost shapes. Matrix multiplication X @ W requires the number of columns of the left matrix to equal the number of rows of the right matrix; elementwise operations require the two operands to have the same shape or be broadcastable (automatically copied when a dimension is 1); adding bias to each sample row means adding a (D,) vector to an (N, D) matrix. Take an example that will be used immediately on the next page: the score matrix S has N rows and C columns, the bias b has only C numbers, and S + b means b is copied to each row and then added. More than half of beginner bugs in the framework layer are shape bugs—hard-coding the parameter shape conventions and checking shapes after every step is the most time-saving habit taught in this course; every worked example on subsequent pages of this site will start from 'listing shapes'.

### Three identities of the same line of code: a small worked example

Use a minimal matrix multiplication to get a feel for the layering. The application layer sees only one line:

```python
X = [[1, 2], [3, 4]]
W = [[5, 6], [7, 8]]
S = X @ W
```

The framework layer registers X @ W as a “matrix multiplication” node in the computational graph, checks the shapes (2×2 times 2×2 is valid), and then hands the actual computation to the operator layer. What the hardware layer sees is 8 multiplications plus 4 additions, expanded term by term:

$$S = \begin{bmatrix} 1\times5+2\times7 & 1\times6+2\times8 \\ 3\times5+4\times7 & 3\times6+4\times8 \end{bmatrix} = \begin{bmatrix} 19 & 22 \\ 43 & 50 \end{bmatrix}$$

The four elements are: $S_{11} = 1\times5+2\times7 = 19$, $S_{12} = 1\times6+2\times8 = 22$, $S_{21} = 3\times5+4\times7 = 43$, $S_{22} = 3\times6+4\times8 = 50$. You can verify with one line of code:

```python
import numpy as np
S = np.array([[1, 2], [3, 4]]) @ np.array([[5, 6], [7, 8]])
print(S)   # [[19 22] [43 50]]
```

The value of the three-layer perspective is that, when studying this course, for every piece of content covered you can immediately answer “which layer it belongs to and what interfaces it exposes upward and downward.” The pace of the course itself is also organized according to this layering: “algorithm lectures” and “implementation lectures” advance in pairs—after the mathematics of automatic differentiation is covered, the assignment is to implement an automatic differentiation engine; after the principles of hardware and operators are covered, the assignment is to write a high-performance matrix multiplication kernel.

## Why it is worth learning the low-level internals

If the goal is merely to “get a model trained,” calling libraries directly is indeed enough. But staying only at the API-calling level will run into three unavoidable problems, all of which require you to understand the framework internals; plus one longer-term benefit, for four reasons in total.

### Scenario 1: Troubleshooting training divergence

Loss turning into NaN (Not a Number, an undefined value in floating-point arithmetic) halfway through training is the most common accident in deep learning. There is a string of possible causes: softmax without numerically stable handling, exponential overflow; learning rate too large, so a parameter update overshoots in one step; division by zero or taking the logarithm of zero somewhere. People who do not understand the principles can only “try another set of hyperparameters,” turning troubleshooting into drawing lots; people who understand the principles locate “the first operator where NaN appears” along the computational graph and pinpoint the problem in a few minutes.

Take a minimal example: computing $e^{1000}$ directly in softmax. Double-precision floating point overflows at around $e^{709}$, so $e^{1000}$ is inf (single-precision float32 is more fragile and overflows at $e^{89}$, while deep learning training uses float32 extensively by default); inf divided by inf gives nan—the loss and gradients are all contaminated from this layer onward, and training is ruined. The fix (subtract the maximum first) is expanded on the next page (l02); here just remember the phenomenon: one line of stabilization code can turn “random divergence” into “stable convergence.”

A typical troubleshooting scene: at some step the loss suddenly changes from 0.5 to nan. The approach to localization is to “find the first intermediate quantity that has gone bad”: first check whether the scores before softmax have already become astronomical numbers (most likely due to an excessively large learning rate or exploding gradients); if the scores are normal but the probabilities are nan, it is the overflow described above; if the loss is normal but the parameters become nan after the update, then check the optimizer and division by zero. This kind of ability to “read the intermediate quantities” is entirely built on understanding what the framework is computing.

### Scenario 2: Deployment acceleration

When a trained model is about to go live, throughput and latency determine cost. The biggest deployment optimization technique in the framework era is operator fusion (Operator Fusion): combining adjacent operators (such as convolution, BatchNorm, ReLU) into one kernel for execution, so intermediate results are no longer written back to GPU memory. It can reduce inference latency severalfold, but the prerequisite is that you know what kind of computational graph the model is inside the framework and how the input/output shapes of each operator flow—this is exactly the entry point to Lectures 23–24 (corresponding to page l14 on this site), “Model Deployment and Machine Learning Compilation.”

### Scenario 3: New Operator Development

In research and engineering, you will always encounter operators that the framework does not have: a new loss function, a special kind of sampling, an attention variant. At this point you need to write the forward pass yourself, and write the corresponding backward pass. If you cannot derive the backward gradient, you won't dare touch the forward pass either—the premise of "automatic differentiation" is that each operator tells the framework how to differentiate it. After completing HW1 through HW3 in this course, writing a custom operator and integrating it with automatic differentiation is a basic skill.

### A Measured Example: The Same Algorithm Differs by Hundreds of Times

There is an even more straightforward reason why "it is worth learning the low-level details": the execution method itself is worth hundreds of times the performance. The following experiment computes the same 200×200 matrix multiplication in two ways on the same machine; the algorithm is exactly the same, both are the textbook triple loop:

```python
import numpy as np, time

N = 200
A = np.random.default_rng(0).random((N, N))
B = np.random.default_rng(1).random((N, N))
Al, Bl = A.tolist(), B.tolist()

t0 = time.perf_counter()
C = [[sum(Al[i][k] * Bl[k][j] for k in range(N))
      for j in range(N)] for i in range(N)]      # 纯 Python 三重循环
t1 = time.perf_counter()
C2 = A @ B                                      # numpy 调底层内核
t2 = time.perf_counter()
print(t1 - t0, t2 - t1)
```

Measured results: pure Python about 0.33 seconds, numpy about 0.00056 seconds, a difference of about 580 times; the floating-point operation counts of the two are exactly the same, both are $2N^3 = 1.6\times10^7$ multiply-adds, and the maximum error of the results is on the order of $10^{-14}$ (numerically equivalent). Reading these two numbers from another angle: pure Python throughput is about $5\times10^7$ floating-point operations per second, numpy about $2.9\times10^{10}$—on the same chip and with the same mathematics, the 580-fold difference comes entirely from the execution method: the interpreter dispatching bytecode one instruction at a time, object boxing, and list indexing, versus low-level contiguous memory, vectorized instructions, and cache-friendly kernels. Switch to a GPU and larger matrices, and a good kernel implementation can differ by another one to two orders of magnitude, corresponding to the content on page l09. The meaning of the framework layer's existence is that when users write X @ W, what they enjoy is automatically the faster side.

### Longer-Term Benefit: Being Able to Understand Real Systems

PyTorch's gradient accumulation, mixed precision, and distributed data parallelism are essentially all manipulations at the computational graph and operator level; in open-source implementations of papers, custom CUDA operators, memory optimization, and compilation-based deployment (such as TVM, torch.compile, and the like) are also all scaled-up versions of this course's content. After finishing this course, when you read the documentation and source code of real frameworks, the feeling will change from "black-box incantations" to "a reference table"—this is also an entry credential for developing in the systems direction and the inference optimization direction.

## Needle: The Course Project

The practical throughline of the course is Needle, a small deep learning framework for teaching. It is not a toy demo: the Needle in the assignments can train multilayer networks, convolutional networks, and attention models on real datasets; its structure is isomorphic to PyTorch, only deliberately scaled down. The five assignments form a progressive path:

| Assignment | Topic | Key Output |
| --- | --- | --- |
| HW0 | Background review and softmax regression | numpy basics, softmax loss and gradient, complete gradient descent training loop |
| HW1 | Automatic differentiation framework | scalar operators, computational graph, backpropagation, nn module prototype |
| HW2 | Neural network library | NDArray, parameter initialization, optimizer, DataLoader, training multilayer networks on real datasets |
| HW3 | Efficient operators | CPU and CUDA backends for NDArray, matrix multiplication kernels, reduction operators |
| HW4 | Model architectures | convolution, recurrent networks, attention mechanism, residual networks |

Look at this table row by row. HW0 works through the content of the l02 page of this site (softmax regression from formula to training) completely, while also building up the fundamentals of numpy and vectorized programming. HW1 implements the computational graph and backpropagation (corresponding to the l04 page of this site), and the framework comes alive for the first time: any expression you write can be automatically differentiated. HW2 organizes scattered operators into a library: tensor backend, module system, initialization and optimizers, data loading, and finally runs a complete training loop end to end (corresponding to the l05 and l06 pages of this site). HW3 turns to efficiency: hand-write matrix multiplication and reductions in the C++ and CUDA backends, and experience that 'the algorithm is the same, but performance differs vastly' (corresponding to the l09 page of this site). HW4 returns to modeling: convolution, recurrent networks, attention, and residuals; in the framework built over the first four assignments, each of these structures is just a set of new operators (corresponding to the l08, l12, and l13 pages of this site).

Structurally, Needle's technology stack layers correspond one-to-one with commercial frameworks:

```text
needle.nn        模块层：Linear、ReLU、Sequential、Loss、Optimizer
needle.autodiff  自动微分：计算图、拓扑排序、反向传播
needle.Tensor    张量与算子接口：前向 compute / 反向 gradient
NDArray          多维数组运行时：形状、广播、内存管理
后端             numpy（Python）→ C++（CPU）→ CUDA（GPU）
```

In PyTorch, the corresponding parts are torch.nn, torch.autograd, the operator library, and the various hardware backends. Needle is a miniature map: every line of code you write in this course has a scaled-up counterpart in real frameworks.

'The same operator, three backends' is the key to understanding this table. Take matrix multiplication as an example: in the HW1 stage it calls the numpy backend (directly forwarded from Python); by HW3, behind the same X @ W interface it is replaced with a C++ kernel using hand-written tiled loops, and later a CUDA backend can also be attached. The interface remains unchanged while performance varies across the three backends—this is the meaning of 'the framework layer shields hardware differences,' and it is an engineering pattern that recurs throughout this course: first ensure the interface is correct, then replace the implementation layer by layer.

The five assignments have a strict dependency relationship, not five isolated exercises: the automatic differentiation engine from HW1 is directly reused by the entire neural network library in HW2; HW3 does not change any upper-layer logic and only replaces the backend of the tensor operators in HW2 with C++ and CUDA; HW4, on the foundation of the first three, only “adds new operators”. This structure is itself a lesson: once a library’s abstraction is designed correctly, extension does not require touching the foundation.

### Assignment Format and Learning Pace

The official structure of each assignment is similar: a specification document, a set of skeleton code with test stubs, and several functionality points that need to be completed. After finishing, you can package and submit with mugrade and have it automatically graded on the course server. At the end of the course there is also a final project: choose your own topic and use the Needle you built yourself to complete a small system, tying together the capabilities from the five assignments. In terms of learning pace, the official course advances roughly one to two lectures per week, paired with one programming assignment; self-learners on this site can proceed at a pace of “read one page of lecture notes, do the corresponding on-site problem, and if you have energy, then open the official repository.” One point must be emphasized: the assignments in this course are “implementation assignments,” not “hyperparameter-tuning assignments”—the correct answer to every problem is unique and verifiable (whether the gradient is right can be known immediately by checking the numbers), which is completely different from the experience of application courses.

## Connection Between On-Site Assignments and Official Assignments

This site has transformed the core algorithms of the five assignments into programming problems that can be automatically graded online, matched lecture by lecture. The format of on-site problems: each problem specifies clear input/output conventions, mainly in Python (the corresponding part of HW4 includes C++ kernel problems), is graded upon submission, and the test cases cover correctness and boundary conditions. The grader examines numerical stability and boundary cases more strictly than the classroom examples—for example, the logsumexp-softmax problem directly feeds in scores on the order of thousands, and a naive implementation outputs nan on the spot and is marked wrong. The input scale of on-site problems is deliberately kept small—small enough that you can take the lecture notes and work through a worked example to check every number one by one; after passing the grader, you can then go read the large-scale implementation in the official assignment, and the path will be much smoother.

Current mapping between the lecture notes and on-site problems (subsequent pages will be filled in gradually):

| On-site Page | Topic | On-site Problem |
| --- | --- | --- |
| l02 | softmax regression | softmax-regression, logsumexp-softmax |
| l04 | automatic differentiation | autodiff-engine, mlp-backprop |
| l08 | convolution and im2col | im2col-conv |
| l09 | CPU/GPU operators | blocked-matmul (C++) |

The complete official assignments are under the dlsyscourse organization on GitHub (five repositories in total, hw0 through hw4), containing all scaffold code, tests, and instructions; after cloning locally, you can run the included unit tests and experiment notebooks; the submission channel with muggrade is intended for formally enrolled students, and on-site self-study does not depend on it.

The recommended approach is a three-level progression: first read the lecture notes on this site to understand the principles, and manually redo each worked example on the page; then do the problems on the site, polishing each core algorithm on the judge until all pass; if you have extra capacity, clone the official repository and build the complete library from the first line to the last line. The greatest gain actually comes from this last step—because you will personally encounter all the pitfalls that real frameworks have encountered.

## Summary and Self-Check

Key points review:

- Deep learning systems are divided into three layers: the application and model layer (structure and training loop), the framework layer (tensors, automatic differentiation, modules, optimizers), and the hardware layer (CPU, GPU, accelerators). The layers connect through clear interfaces, and the core contract is: users only write the forward pass, and the framework handles the backward pass.
- Reasons it is worth learning the lower layers: troubleshooting training divergence requires understanding principles (e.g., softmax numerical stability), deployment optimization (operator fusion) presupposes a computational graph, developing new operators requires knowing how to write the backward pass, and reading real systems requires a comparison table; plus a plain one: the same algorithm with different execution methods measured a difference of about 580×.
- Needle is the mini framework built from scratch in this course. The five assignments progress through 'softmax regression, automatic differentiation, neural network library, efficient operators, model structures,' and its structure corresponds to PyTorch's module layer, automatic differentiation, operator layer, and backend.
- Make 'list the shapes first, then write the implementation' a muscle memory: the first step of every worked example on each page of this site is to list the shapes; this is also the first reflex for troubleshooting framework-layer bugs.
- The site's OJ turns the core algorithms from the assignments into automatically judged problems, complementing the official GitHub assignments: the site problems practice the core algorithms, while the official assignments build the complete framework.

Self-check questions:

- In the training loop, at which layer of the layered view do loss.backward() and opt.step() each occur? What mechanisms do they each trigger?
- Pure Python and NumPy implementations of the same matrix multiplication differ by about 580×. Where does the gap come from? If you then switch to a GPU, how do you expect the gap to change, and why?
- What is the precondition for the contract 'the framework handles the backward pass' to hold? If an operator unknown to the framework is used in a model, what will happen?
