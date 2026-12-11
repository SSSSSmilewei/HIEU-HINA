# Discussion 11: Deep Learning

> This page is written by the HINA Association, adapted from the official Discussion 11 worksheet: core problems with key points from the official solutions attached. For the original worksheet and the full solutions, see the PDF links on this item; for non-commercial study within our school only, all rights belong to the original course staff.

## What to do

This discussion matches Lecture 23 (deep learning) and has two halves: for perceptrons, first decide whether the movie-review data is linearly separable, then run one pass of the perceptron update by hand and see what it actually learned; for neural networks, fill in the forward pass over a computation graph, then take one step of backpropagation with the chain rule on a small network. The numbers are tiny — what matters is getting the update rule and the derivation chain right.

## Core exercises

### Exercise 1: Is this batch of movie data linearly separable?

We want to predict whether a movie is profitable from its screenplay. Two critics A and B each rate a script from 1 to 4, giving 5 data points:

| # | Movie | A score | B score | Profitable? |
| --- | --- | --- | --- | --- |
| 1 | Pellet Power | 1 | 1 | No |
| 2 | Ghosts! | 3 | 2 | Yes |
| 3 | Pac is Bac | 2 | 4 | Yes |
| 4 | Not a Pizza | 3 | 4 | Yes |
| 5 | Endless Maze | 2 | 3 | No |

Treat the A and B scores as coordinates in the plane: is this data linearly separable?

<details>
<summary>Key points from the official solutions</summary>

- Yes. For example the discriminant 2A + B − 7.5: the profitable movies 2, 3, 4 score 0.5, 0.5, 2.5, all above 0; the unprofitable 1 and 5 score −4.5 and −0.5, both below 0.
- In perceptron notation, classify as profitable when w·f = w0×1 + w1×A + w2×B ≥ 0, e.g. with w = [−7.5, 2, 1].

</details>

### Exercise 2: Run one pass of the perceptron

Use features f0 = 1 (bias), f1 = A score, f2 = B score, initial weights w = [−1, 0, 0], and go through the data once in order 1→5; predict "profitable" when w·f ≥ 0, otherwise "not profitable". Update on mistakes: if a positive example is predicted negative, w ← w + f; if a negative example is predicted positive, w ← w − f. Write down the weights used, the score, and whether each step was correct; give the final weights. Do the final weights separate the data?

<details>
<summary>Key points from the official solutions</summary>

| Step | Data point | Weights | Score | Correct? |
| --- | --- | --- | --- | --- |
| 1 | #1 (1,1) | [−1, 0, 0] | −1 | Yes |
| 2 | #2 (3,2) | [−1, 0, 0] | −1 | No; update to [0, 3, 2] |
| 3 | #3 (2,4) | [0, 3, 2] | 14 | Yes |
| 4 | #4 (3,4) | [0, 3, 2] | 17 | Yes |
| 5 | #5 (2,3) | [0, 3, 2] | 12 | No; update to [−1, 1, −1] |

- The final weights are [−1, 1, −1]. One pass does not separate the data: w·f ≥ 0 means A − B ≥ 1, so #3 scores −3 and #4 scores −2, both misclassified as unprofitable although both are profitable.
- #2 scores exactly 0, which is classified as profitable by w·f ≥ 0 and happens to be correct.

</details>

### Exercise 3: Which of these rules can a perceptron learn?

Ignore the training data and consider only the features f0 = 1, f1 = A score, f2 = B score. Which of these "profitability rules" can a perceptron represent perfectly? (a) The movie is profitable if and only if the total of the two scores is more than 8; (b) profitable if and only if each reviewer gives exactly a 2 or a 3; (c) profitable if and only if both reviewers give the same score.

<details>
<summary>Key points from the official solutions</summary>

- (a) Yes. The total A+B is a linear function of the features, so a threshold suffices; the official solutions suggest weights [−8, 1, 1].
- (b) No. The profitable region is the 2×2 square in the middle of the (A,B) plane, surrounded by negative examples: along the diagonal A=B the discriminant is negative at 1 and 4 but positive at 2 and 3, and a linear function changes sign at most once along a line — here it changes twice.
- (c) No. The profitable points are the four on the diagonal A=B: fixing A=2, the signs for B = 1…4 are negative, positive, negative, negative — again two sign changes.
- A perceptron can only represent linearly separable rules; the data induced by rules like (b) and (c) is not linearly separable, so no amount of training will learn it.

</details>

### Exercise 4: Forward propagation over a computation graph

Feed x = 1 into the following computation graph and compute each node's output in order: (i) = 2x; (ii) = 3x; (iii) = 4x; (iv) = (i) + (ii); (v) = max((ii), (iii)); (vi) = min((ii), (iii)); (vii) = max((iv), (vi)). Give the values of (i) through (vii).

<details>
<summary>Key points from the official solutions</summary>

- (i) = 2, (ii) = 3, (iii) = 4.
- (iv) = 2 + 3 = 5; (v) = max(3, 4) = 4; (vi) = min(3, 4) = 3; (vii) = max(5, 3) = 5.

</details>

### Exercise 5: One step of backpropagation

A two-layer network: the first layer computes r1 = max(c×x1 + e×x2, 0) and r2 = max(d×x1 + f×x2, 0); the second layer computes s1 = g(a×r1) and s2 = g(b×r2) with activation function g(z) = 1/(1+e^(−z)); the output is y = s1 + s2. The inputs are x1 = 1, x2 = −1; the weights are a = b = 1, c = 4, d = 1, e = f = 2. Forward propagation gives r1 = 2, r2 = 0, s1 ≈ 0.9, s2 = 0.5, y ≈ 1.4 (some values rounded). Use the chain rule to compute the numerical partial derivatives ∂y/∂a, ∂y/∂b, ∂y/∂c, ∂y/∂d, ∂y/∂e, ∂y/∂f. Hint: g′(z) = g(z)×(1−g(z)).

<details>
<summary>Key points from the official solutions</summary>

- ∂y/∂a = ∂y/∂s1 × ∂s1/∂a = 1 × r1×s1×(1−s1) = 2×0.9×0.1 = 0.18; similarly ∂y/∂b = r2×s2×(1−s2) = 0.
- ∂y/∂c = a×s1×(1−s1)×x1 = 0.09, and ∂y/∂e = a×s1×(1−s1)×x2 = −0.09.
- ∂y/∂d = ∂y/∂f = 0: the input of r2, d×x1 + f×x2, equals −1 < 0, so the activation max(·, 0) is constant 0 here and the local derivatives with respect to d and f are 0.
- Answers (with s1 ≈ 0.9): 0.18, 0, 0.09, 0, −0.09, 0. With the exact s1 = 0.881, the first, third, and fifth numbers become 0.21, 0.105, −0.105 — same conclusions.

</details>

## How to use it

Exercises 1 and 2 share the same data: sketch the five points on scratch paper before simulating the updates, to see what "one pass without convergence" looks like; for Exercise 3 the sign-change argument beats trying weights one by one; for Exercise 5, write out each chain y→s→r→weights before comparing numbers. The official worksheet's "plot the points in the plane" step is given here as a table; the original computation-graph and network figures are in the official PDF.
