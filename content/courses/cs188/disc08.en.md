# Discussion 8: HMMs, Dynamic Bayes Nets, and Particle Filtering

> This page is written by the HINA Association, adapting core exercises from the official Discussion 8 worksheet and pairing them with the key points of the official solutions; see the PDF links on this item for the original worksheet and the full solutions. For non-commercial study within our school only; all rights belong to the original course staff.

## What to do

Both problems of this discussion concern probability models that evolve over time: first run the forward algorithm on a two-timestep hidden Markov model to compute a posterior, then write down the two-step joint distribution of a dynamic Bayes net for a “sensor with a decaying battery” and discuss how an observation changes the independence between variables. This worksheet has no particle filtering problem; hands-on particle filtering practice lives in Project 4 (ghost catching).

## Core exercises

### Exercise 1: The forward algorithm, step by step

Consider the following hidden Markov model (W is the chain of hidden states and O provides the evidence; the evidence nodes O1 and O2 are shaded in the original figure):

```
W1 --> W2
 |      |
 O1     O2
```

| W1 | P(W1) |
|---|---|
| 0 | 0.3 |
| 1 | 0.7 |

| Wt | Wt+1 | P(Wt+1 \| Wt) |
|---|---|---|
| 0 | 0 | 0.4 |
| 0 | 1 | 0.6 |
| 1 | 0 | 0.8 |
| 1 | 1 | 0.2 |

| Wt | Ot | P(Ot \| Wt) |
|---|---|---|
| 0 | a | 0.9 |
| 0 | b | 0.1 |
| 1 | a | 0.5 |
| 1 | b | 0.5 |

Suppose we observe $O_1 = a$ and $O_2 = b$. Compute $P(W_2 \mid O_1 = a, O_2 = b)$ with the forward algorithm, one step at a time:

(1) Compute $P(W_1, O_1 = a)$.

(2) Using the previous calculation, compute $P(W_2, O_1 = a)$.

(3) Using the previous calculation, compute $P(W_2, O_1 = a, O_2 = b)$.

(4) Finally, normalize to obtain $P(W_2 \mid O_1 = a, O_2 = b)$.

<details>
<summary>Key points of the official solution</summary>

(1) $P(W_1, O_1 = a) = P(W_1)\, P(O_1 = a \mid W_1)$: $P(W_1 = 0, O_1 = a) = 0.3 \times 0.9 = 0.27$ and $P(W_1 = 1, O_1 = a) = 0.7 \times 0.5 = 0.35$.

(2) $P(W_2, O_1 = a) = \sum_{w_1} P(w_1, O_1 = a)\, P(W_2 \mid w_1)$: $P(W_2 = 0, O_1 = a) = 0.27 \times 0.4 + 0.35 \times 0.8 = 0.388$ and $P(W_2 = 1, O_1 = a) = 0.27 \times 0.6 + 0.35 \times 0.2 = 0.232$.

(3) Multiply in this timestep’s evidence: $P(W_2 = 0, O_1 = a, O_2 = b) = 0.388 \times 0.1 = 0.0388$ and $P(W_2 = 1, O_1 = a, O_2 = b) = 0.232 \times 0.5 = 0.116$.

(4) Normalize: $P(W_2 = 0 \mid \cdot) = \frac{0.0388}{0.0388 + 0.116} \approx 0.25$ and $P(W_2 = 1 \mid \cdot) = \frac{0.116}{0.0388 + 0.116} \approx 0.75$.

</details>

### Exercise 2: The two-step joint of the decaying sensor

A dynamic Bayes net tracks a robot moving through a 1D grid: $L_t$ is the robot’s true location at time t, a distance sensor gives a reading $S_t$, but the sensor runs on a separate battery $B_t$, and as the battery drains the readings become less reliable. The model assumes: $L_t$ depends only on $L_{t-1}$; $B_t$ depends only on $B_{t-1}$; and $S_t$ depends on both $L_t$ and $B_t$. Write down the factorization of the full joint $P(L_1, B_1, S_1, L_2, B_2, S_2)$ for the first two timesteps.

<details>
<summary>Key points of the official solution</summary>

Expand by the chain rule, keeping in mind that the parents of $S_t$ are $L_t$ and $B_t$ and that the two chains each follow their own transition model:

$$P(L_1, B_1, S_1, L_2, B_2, S_2) = P(L_1)\, P(B_1)\, P(S_1 \mid L_1, B_1)\, P(L_2 \mid L_1)\, P(B_2 \mid B_1)\, P(S_2 \mid L_2, B_2)$$

</details>

### Exercise 3: Are L2 and B2 independent with no observations?

In the model above, with no observations at all, are $L_2$ and $B_2$ guaranteed to be independent? Prove it algebraically by marginalizing the joint distribution.

<details>
<summary>Key points of the official solution</summary>

Yes, always. Marginalize out $L_1$ and $B_1$ (as well as $S_1$ and $S_2$, whose sums evaluate to 1); the two summations do not interact:

$$P(L_2, B_2) = \Big(\sum_{L_1} P(L_2 \mid L_1)\, P(L_1)\Big) \times \Big(\sum_{B_1} P(B_2 \mid B_1)\, P(B_1)\Big) = P(L_2)\, P(B_2)$$

The joint factors exactly into the product of the marginals, so without any observation $L_2$ and $B_2$ are unconditionally independent.

</details>

### Exercise 4: What about after observing S2?

If we observe the sensor reading $S_2$, are $L_2$ and $B_2$ still independent? Explain briefly using the concept of a common effect.

<details>
<summary>Key points of the official solution</summary>

No. $S_2$ is a common effect of $L_2$ and $B_2$: observing a common effect couples its two causes, which is known as “explaining away.” For example, after observing a strangely erratic reading, discovering that the battery is nearly dead “explains away” the bad reading and changes our belief about where the robot actually is ($L_2$), unlike the conclusion we would draw without knowing the battery state.

</details>

## How to use it

For the forward algorithm exercise, write one line per step: multiply in the emission probability, advance one step along the transition table, multiply in the new evidence, then normalize — four independently checkable steps. The two dynamic Bayes net exercises form a matched pair: with no observation the two chains evolve separately, but as soon as the shared child is observed the independence breaks. The HMM and DBN figures of the official worksheet are reproduced here as ASCII drawings; see the official PDF for the originals.
