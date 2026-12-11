# Discussion 7: Bayes Nets: Inference and Sampling

> This page is written by the HINA Association, adapting core exercises from the official Discussion 7 worksheet and pairing them with the key points of the official solutions; see the PDF links on this item for the original worksheet and the full solutions. For non-commercial study within our school only; all rights belong to the original course staff.

## What to do

This discussion practices two families of inference methods for Bayes nets: variable elimination, where you follow a given elimination ordering and track the factors generated to find the largest one, and the four sampling methods — prior sampling, rejection sampling, likelihood weighting, and Gibbs sampling. The Bayes net figures of the official worksheet are redrawn here in words and ASCII, and every numerical computation can be done with pen and paper.

## Core exercises

### Exercise 1: The factor evolution of variable elimination

Consider the Bayes net below (all variables are binary; Z is the evidence variable, observed as +z); we want to compute $P(Y \mid +z)$. After inserting the evidence, the initial factors are $P(T)$, $P(U \mid T)$, $P(V \mid T)$, $P(W \mid T)$, $P(X \mid T)$, $P(Y \mid V, W)$, and $P(+z \mid X)$, and the elimination ordering is X, T, U, V, W:

```
        T
      / | \ \
     U  V  W  X
        \ /   \
         Y     Z
```

The step of eliminating X is given as a worked example:

$$f_1(+z \mid T) = \sum_x P(x \mid T)\, P(+z \mid x)$$

The remaining factors are then $P(T)$, $P(U \mid T)$, $P(V \mid T)$, $P(W \mid T)$, $P(Y \mid V, W)$, and $f_1(+z \mid T)$. Following this pattern, write down the new factor generated and the remaining factors at each subsequent step (eliminating T, U, V, W in turn), and state how to finally obtain $P(Y \mid +z)$.

<details>
<summary>Key points of the official solution</summary>

Eliminate T; the new factor is:

$$f_2(U, V, W, +z) = \sum_t P(t)\, P(U \mid t)\, P(V \mid t)\, P(W \mid t)\, f_1(+z \mid t)$$

Remaining factors: $P(Y \mid V, W)$ and $f_2(U, V, W, +z)$.

Eliminate U; the new factor is:

$$f_3(V, W, +z) = \sum_u f_2(u, V, W, +z)$$

Remaining factors: $P(Y \mid V, W)$ and $f_3(V, W, +z)$. Note that U is a leaf node and could simply have been deleted, since $\sum_u P(u \mid t) = 1$.

Eliminate V; the new factor is:

$$f_4(W, Y, +z) = \sum_v f_3(v, W, +z)\, P(Y \mid v, W)$$

Remaining factors: $f_4(W, Y, +z)$.

Eliminate W; the new factor is:

$$f_5(Y, +z) = \sum_w f_4(w, Y, +z)$$

Remaining factors: $f_5(Y, +z)$.

Finally renormalize $f_5$: $P(y \mid +z) = \frac{f_5(y, +z)}{\sum_{y'} f_5(y', +z)}$.

</details>

### Exercise 2: The largest factor and a better ordering

(1) In the previous exercise, which generated factor is the largest, and how many entries does its table have?

(2) Does a better elimination ordering exist, one that makes the largest generated factor smaller? If so, give one.

<details>
<summary>Key points of the official solution</summary>

(1) The largest is $f_2(U, V, W, +z)$: it carries 3 non-evidence variables, each binary, so its table has $2^3 = 8$ entries.

(2) Yes. For example the ordering X, U, T, V, W: first eliminate the leaf U (since $\sum_u P(u \mid t) = 1$, this amounts to deleting it), and the factor generated when eliminating T then holds only the two non-evidence variables V and W. With this ordering every generated factor has at most 2 non-evidence variables, so every table has at most $2^2 = 4$ entries.

</details>

### Exercise 3: Prior and rejection sampling

Consider the chain Bayes net A → B → C → D with the CPTs below (a lowercase letter without a plus sign denotes the negative value, e.g. a means -a):

| A | P(A) |
|---|---|
| a | 3/4 |
| +a | 1/4 |

| A | P(b\|A) | P(+b\|A) |
|---|---|---|
| a | 2/3 | 1/3 |
| +a | 4/5 | 1/5 |

| B | P(c\|B) | P(+c\|B) |
|---|---|---|
| b | 1/4 | 3/4 |
| +b | 1/2 | 1/2 |

| C | P(d\|C) | P(+d\|C) |
|---|---|---|
| c | 1/8 | 7/8 |
| +c | 5/6 | 1/6 |

You are given 8 samples:

| # | A | B | C | D |
|---|---|---|---|---|
| 1 | +a | +b | -c | -d |
| 2 | +a | -b | +c | -d |
| 3 | -a | +b | +c | -d |
| 4 | -a | -b | +c | -d |
| 5 | +a | -b | -c | +d |
| 6 | +a | +b | +c | -d |
| 7 | -a | +b | -c | +d |
| 8 | -a | -b | +c | -d |

(1) Treat them as the output of prior sampling and estimate $P(+c)$.

(2) Estimate $P(+c \mid +a, -d)$ by rejection sampling: which samples get thrown away, and what is the estimate?

<details>
<summary>Key points of the official solution</summary>

(1) $+c$ appears in 5 of the 8 samples, so the estimate is $P(+c) = 5/8$.

(2) Every sample inconsistent with the evidence is discarded: numbers 3, 4, 7, 8 start with $-a$, and number 5 ends with $+d$; samples 1, 2, and 6 remain. Two of them have $+c$, so the estimate is $P(+c \mid +a, -d) = 2/3$.

</details>

### Exercise 4: Likelihood weighting

On the same net, switch to likelihood weighting to estimate $P(-a \mid +b, -d)$: the evidence $B = +b$ and $D = -d$ is fixed while A and C are sampled as usual, and each sample is weighted by the product of the two evidence probabilities. The four samples are as follows (B and D are fixed to +b and -d and omitted from the table):

| # | A | C |
|---|---|---|
| 1 | -a | +c |
| 2 | +a | +c |
| 3 | +a | -c |
| 4 | -a | -c |

(1) Write down the weight of each sample and use the four weights to estimate $P(-a \mid +b, -d)$.

(2) Which query is better suited to likelihood weighting, $P(D \mid A)$ or $P(A \mid D)$? Justify your answer in one sentence.

<details>
<summary>Key points of the official solution</summary>

(1) The weight is $P(+b \mid A) \times P(-d \mid C)$; sample by sample:

1. $P(+b \mid -a)\, P(-d \mid +c) = \frac{1}{3} \times \frac{5}{6} = \frac{5}{18}$
2. $P(+b \mid +a)\, P(-d \mid +c) = \frac{1}{5} \times \frac{5}{6} = \frac{1}{6}$
3. $P(+b \mid +a)\, P(-d \mid -c) = \frac{1}{5} \times \frac{1}{8} = \frac{1}{40}$
4. $P(+b \mid -a)\, P(-d \mid -c) = \frac{1}{3} \times \frac{1}{8} = \frac{1}{24}$

The estimate is $P(-a \mid +b, -d) \approx \frac{5/18 + 1/24}{5/18 + 1/6 + 1/40 + 1/24} = \frac{5}{8} = 0.625$.

(2) $P(D \mid A)$ is better suited: likelihood weighting only weights upstream evidence (whose parents have all been sampled); A is the root, so all evidence in $P(D \mid A)$ is upstream, whereas the evidence D in $P(A \mid D)$ lies downstream and its influence on ancestors never enters the weights.

</details>

### Exercise 5: Legal Gibbs sampling trajectories

Each step of Gibbs sampling picks a single non-evidence variable and resamples it from the conditional distribution given its Markov blanket; evidence variables never change. Suppose the only evidence is $A = +a$. Which of the four sequences below (each row is a complete sample) could have been generated by Gibbs sampling?

| sequence | sample 1 | sample 2 | sample 3 |
|---|---|---|---|
| 1 | +a -b -c +d | +a -b -c +d | +a -b +c +d |
| 2 | +a -b -c +d | +a -b -c -d | -a -b -c +d |
| 3 | +a -b -c +d | +a -b -c -d | +a +b -c -d |
| 4 | +a -b -c +d | +a -b -c -d | +a +b -c +d |

<details>
<summary>Key points of the official solution</summary>

Sequences 1 and 3 are possible. Comparing adjacent samples row by row: in sequence 1 only C changes once; in sequence 3 first only D changes, then only B — both obey “at most one non-evidence variable changes per step.” Sequence 2 changes the evidence A, so it is impossible; sequence 4 changes both B and D between the second and third samples, so it is impossible too.

</details>

## How to use it

For the variable elimination exercise, keep a running ledger: at each elimination write down the factors joined, the variable summed out, and the remaining factors; counting the entries of each factor at the end makes the answer to Exercise 2 fall out naturally. For the sampling exercises the key is to keep straight what each method fixes, discards, and multiplies in. The Bayes net figures of the official worksheet correspond one-to-one with the ASCII drawings on this page; see the official PDF for the originals.
