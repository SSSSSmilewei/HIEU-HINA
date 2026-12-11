> This page is an English translation of the Chinese study notes compiled by the HINA Association for CMU 10-414/714 Deep Learning Systems (dlsyscourse.org, by Zico Kolter and Tianqi Chen); the Chinese notes are based on the official slides, notes and the Needle assignment framework. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## What is this course

**CMU 10-414/714: Deep Learning Systems (Algorithms and Implementation)** covers the "full-stack" internals of frameworks such as PyTorch and TensorFlow: from high-level modeling abstractions, to the mathematics and implementation of automatic differentiation, to efficient low-level CPU/GPU operators, and then to deployment and machine learning compilation. The practical throughline of the entire course is building a complete deep learning library, **Needle** (Necessary Elements of Deep Learning), from scratch—the five official assignments (HW0–HW4) incrementally build it up, enabling automatic differentiation and running CNN/RNN/Transformer. The two instructors, Zico Kolter and Tianqi Chen (Chen Tianqi, author of XGBoost/Apache TVM), open-sourced all recordings, slides, and assignment frameworks from the 2022 public course at dlsyscourse.org.

Basis for organizing the course packages on this site:

- **Lecture notes text**: Chinese study notes compiled by the Haina Association based on the official slides (dlsyscourse.org/slides, PDF) and lecture notes, with a machine-assisted English translation for reference.
- **Videos**: The full set of recordings of the 2022 public course reposted on Bilibili (24 lectures, reposted from the official YouTube channel; titles verified P by P on 2026-12-11); the official YouTube channel is the original English source.
- **Assignments**: The official HW0–HW4 (Needle framework, Python + C++/CUDA) adapted into five auto-gradable assignment packages on the site, see the table below.
- **Semester reference**: The videos are the 2022 public online course (content consistent with the 2024 fall schedule); the slides are the official long-term maintained version.

## Learning Order and Modules

The four modules proceed in the official order:

1. **Fundamentals and Automatic Differentiation** (Lectures 1–5 + HW0, HW1): Introduction, Softmax regression (loss/gradient/training loop), manual neural networks and backpropagation, automatic differentiation and forward/reverse mode, computational graph and topological sort. **The backpropagation worked example must be calculated by hand**.
2. **Neural Network Library** (Lectures 6–9 + HW2): optimizer family (SGD/momentum/Adam) and initialization, the four-component abstraction of Module/Parameter/Loss/Optimizer, BatchNorm/LayerNorm and Dropout.
3. **Convolution and Hardware Acceleration** (Lectures 10–14 + HW3, HW4): convolution arithmetic and im2col, memory hierarchy and tiled matrix multiplication, GPU architecture and parallel reduction, NDArray's strides/broadcasting internals.
4. **Large Models, Sequences, and Deployment** (Lectures 15–24): distributed training and mixed precision, generative adversarial networks, RNN/LSTM, Transformer and attention, operator fusion and machine learning compilation. Ends with the final course assessment.

Estimated time commitment: 90–100 hours: about 30 hours of video, with the official full assignments taking up the largest share (the adapted version on the site is about 25 hours).

## How to submit and how assignments are graded on the site

The official assignments involve filling in blanks in the Needle framework (mostly Python; HW3/HW4 include C++/CUDA kernels); on the site, their core algorithms are extracted into auto-gradable text questions:

| Course assignment | Official counterpart | Topics covered |
| --- | --- | --- |
| Assignment 0 | HW0 | Softmax regression training loop (GD updates to convergence), numerically stable Softmax/LogSumExp |
| Assignment 1 | HW1 | Topological sort of expression DAG + reverse-mode automatic differentiation, one forward/backward pass of an arbitrary-depth MLP |
| Assignment 2 | HW2 | LayerNorm forward and backward (including complete gradient formulas), step-by-step Adam optimizer updates |
| Assignment 3 | HW3 | Layout engine for strides/offset/transpose/broadcasting, view computation for broadcast addition |
| Assignment 4 | HW4 | C++ tiled matrix multiplication, im2col convolution (both C++/Python) |

- **Judging environment**: In-site sandbox Python 3.11 / g++ C++17. Floating-point problems are judged with a $10^{-4}$ tolerance; integer problems are judged byte by byte.
- **Language**: Homework 0–3 use Python; for Homework 4, Problem 1 offers only C++ (consistent with the official kernel style), and Problem 2 allows either C++ or Python.
- Each problem has three levels of hints; when stuck, use the AI Q&A and discuss with Dingzi.
- **Official complete assignments** (Needle framework, local unit tests, optional CUDA) are at github.com/dlsyscourse/hw0–hw4; the public repository can be cloned directly, and links are provided on the course page. The in-site problems practice the algorithms themselves, while the official assignments practice framework engineering; the two are complementary.

## Prerequisites and Tools

- **Prerequisites**: An introduction to systems (e.g., CMU 15-213) is very helpful for assignments 3 and 4; an introduction to deep learning (being able to understand forward pass/loss/gradient); you should be familiar with linear algebra and the chain rule for differentiation.
- **Tools**: Assignments on this site only require the ability to write Python/C++; the official assignments recommend a GPU (the free Colab tier is sufficient), and for the CUDA kernel part of HW3, if you do not have a GPU, you can do only the CPU backend.

## Study Suggestions

- **Work out every number by hand**: for the worked examples in the notes (two-layer network backward pass, BatchNorm, attention), compute them yourself first before checking the answers — nearly all the failure points in this course come down to "thinking you understand backpropagation."
- **Compare against PyTorch**: after finishing each module, write the same piece of code in PyTorch and compare the behavior (e.g., `torch.nn.LayerNorm`); your understanding will be more three-dimensional.
- **Review Lecture 11 before Homework 4**: the memory-access derivation for blocked matrix multiplication is the foundation of the kernel problems; fully digest the $\Theta(NMK/\\sqrt{S})$ in the notes before writing code.
- The problems on the site all use deterministic small data — get it right locally first, then submit to the judge; don't use the sandbox for trial and error.

## What should I do if external links won't open?

Access to dlsyscourse.org from mainland China is occasionally poor: slides can be accessed via the Web Archive (historical snapshots at web.archive.org); the homework repositories are on GitHub (mirrors such as ghproxy are available); videos are available in reposted collections on Bilibili (the course page already provides two collection links) and on the official YouTube channel. The course notes on the site are self-contained, so you can complete the main learning path and on-site assignments offline.
