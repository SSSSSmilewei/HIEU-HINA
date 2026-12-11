> This page is a site-internal study guide written by the Haina Association for Stanford CS231n 'Deep Learning for Computer Vision'; it is not official notes. The English parallel text is machine-assisted translation; in case of discrepancy, the Chinese version prevails. Course © Stanford CS231n course team (website and lecture notes under MIT License); for official resources, see this entry and the course page links. This page is for internal non-commercial study and exchange by faculty and students of this school only, and may not be reproduced externally.

## What This Course Is

**Stanford CS231n: Deep Learning for Computer Vision (CS231n: Deep Learning for Computer Vision)** is one of Stanford University's most closely followed deep learning courses. It is led by Academician Fei-Fei Li (initiator of the ImageNet dataset and challenge), with Andrej Karpathy, Justin Johnson, and others having taught it successively. The course focuses on end-to-end visual recognition models: starting from image classification, it covers neural networks, convolutional networks, recurrent networks and Transformers, and generative models all the way through, with equal emphasis on theory and engineering. Official course website <http://cs231n.stanford.edu/>.

Basis for the organization of this site's course package:

- **Lecture note text**: the English original of the official course notes cs231n.github.io (GitHub repository cs231n/cs231n.github.io, MIT License) plus a Chinese parallel text machine-assisted translated by the Haina Association, aligned paragraph by paragraph.
- **Videos**: the complete Bilibili 2026 Spring set with Chinese-English subtitles (BV1K3Mx6gE2d, 18 lectures, corresponding one-to-one with the official 2026 schedule) as the primary source; the 2017 Spring Chinese-subtitled version (BV1nJ411z7fe, 33 segments) as an alternate source; the official 2025 Spring YouTube playlist as the English source.
- **Semester alignment**: the lecture notes are maintained by the official team over the long term and are shared across semesters; videos and slides are arranged according to the 2026 Spring schedule (the 2025 YouTube version is a nearby semester).

## Learning Sequence and Modules

The course content is closely interconnected; it is recommended to proceed in order:

1. **Preparation**: Python and NumPy tutorial (the official Module 0 tool review; those with Python basics can go through it quickly).
2. **Deep Learning Foundations** (corresponding to official Lectures 1–4): image classification and kNN, linear classification and Softmax, regularization and optimization, backpropagation, and the three lectures on neural networks. This is the foundation of the entire course; the formulas must be derived by hand.
3. **Convolution and Architectures** (Lectures 5–6): convolutional neural networks, CNN architectures and transfer learning.
4. **Sequences and Attention** (Lectures 7–8): recurrent neural networks, attention mechanisms and Transformers.
5. **Detection, Segmentation, and Visualization** (Lecture 9): object detection, image segmentation, and visual understanding of convolutional networks.
6. **Generation and Frontiers** (from Lecture 13 onward): generative models (VAE, GAN, autoregressive); adversarial attacks are optional.
7. **Final Assessment**: timed quiz (adapted from official past exam questions).

Estimated time commitment: 80–120 hours: about 18 hours of video, with the three official programming assignments (converted into on-site OJ problems) and the final project accounting for the bulk.

## How On-Site Assignments Are Submitted and Graded

There are 3 official programming Assignments (kNN/linear classifiers, convolutional networks, recurrent networks and generative models); their original form is Jupyter Notebook + the CIFAR-10 dataset. The on-site OJ assignments extract the **core algorithms** from them and turn them into auto-graded programming problems (Python, graded in a real-machine sandbox):

| On-site assignment | Corresponding official assignment | Content |
| --- | --- | --- |
| Assignment 1: Image classifier | Assignment 1 | L2 distance matrix for kNN, Softmax loss and analytical gradient, forward and backward pass of a two-layer neural network |
| Assignment 2: Convolutional layer | Assignment 2 | 2D convolution forward pass, max pooling forward pass, BatchNorm forward and backward pass |
| Assignment 3: Self-attention | Assignment 3 | forward computation of scaled dot-product self-attention |

- **Grading environment note (Important)**: The on-site sandbox is **pure Python 3.11 (no NumPy)**—unlike the NumPy vectorized implementations in the official notebooks, the data sizes in the on-site problems have been trimmed, requiring you to implement the same mathematics using **native lists and loops**. This is both for the sandbox environment and to force you to truly master the semantics of matrix operations (using NumPy in the official assignments is just calling a library). The problem statement provides the flattened input format for matrices.
- Floating-point results are graded with a tolerance; each problem has three levels of hints; if you get stuck, use the AI Q&A and discuss with Dingzi.
- **For the complete official assignments** (including CIFAR-10 hands-on work, notebook interaction, and the final project), please use cs231n.github.io together with the assignment page of the official 2026 schedule; the course page on this site links to the official assignment URLs.

## Prerequisites and Tools

- **Prerequisites**: Python programming (CS61A level), linear algebra (matrix multiplication, chain rule for differentiation), and basic probability. A machine learning foundation (e.g., CS188/CS229) is helpful but not required.
- **Tools**: The official assignments mainly use Jupyter/Colab + NumPy; the on-site OJ problems use pure Python. To run the complete official assignments, Colab (free GPU) is recommended.

## Study Advice

- **Deriving formulas**: Work through backpropagation, convolution shape calculations, and the attention scaling factor $\sqrt{d_k}$ on paper before writing code.
- **Chinese-English comparison**: The lecture notes can be switched among three language tiers; there are many Chinese community resources for CS231n, but the English original on the site is authoritative.
- **Pair with Stanford's official resources**: The notes at cs231n.github.io come with interactive examples (e.g., the neural network case study on 2D classification; the on-site optional-study entry includes that note).