# Discussion 6: Probability and Bayes Nets

> This page is written by the HINA Association, adapting core exercises from the official Discussion 6 worksheet and pairing them with the key points of the official solutions; see the PDF links on this item for the original worksheet and the full solutions. For non-commercial study within our school only; all rights belong to the original course staff.

## What to do

This discussion drills two fundamentals of probability: reading marginal and conditional probabilities off a joint distribution table, and multiplying the conditional probability tables of a Bayes net back into the full joint distribution. Nothing beyond addition, multiplication, and Bayes’ rule is needed — work each exercise out yourself first, then expand the “key points of the official solution” to check.

## Core exercises

### Exercise 1: Computing probabilities from a joint table

The joint distribution of the binary variables $X_1$, $X_2$, $X_3$ is given below:

| X1 | X2 | X3 | P(X1, X2, X3) |
|---|---|---|---|
| 0 | 0 | 0 | 0.05 |
| 1 | 0 | 0 | 0.1 |
| 0 | 1 | 0 | 0.4 |
| 1 | 1 | 0 | 0.1 |
| 0 | 0 | 1 | 0.1 |
| 1 | 0 | 1 | 0.05 |
| 0 | 1 | 1 | 0.2 |
| 1 | 1 | 1 | 0.0 |

Compute the following:

1. $P(X_1 = 1, X_2 = 0)$
2. $P(X_3 = 0)$
3. $P(X_2 = 1 \mid X_3 = 1)$
4. $P(X_1 = 0 \mid X_2 = 1, X_3 = 1)$
5. $P(X_1 = 0, X_2 = 1 \mid X_3 = 1)$

<details>
<summary>Key points of the official solution</summary>

1. $P(X_1 = 1, X_2 = 0) = 0.1 + 0.05 = 0.15$
2. $P(X_3 = 0) = 0.05 + 0.1 + 0.4 + 0.1 = 0.65$
3. $P(X_2 = 1 \mid X_3 = 1) = \frac{P(X_2 = 1, X_3 = 1)}{P(X_3 = 1)} = \frac{0.2}{0.35} = \frac{4}{7}$
4. $P(X_1 = 0 \mid X_2 = 1, X_3 = 1) = 1$: since $P(X_1 = 1, X_2 = 1, X_3 = 1) = 0$, the only remaining assignment is $X_1 = 0$.
5. $P(X_1 = 0, X_2 = 1 \mid X_3 = 1) = \frac{P(X_1 = 0, X_2 = 1, X_3 = 1)}{P(X_3 = 1)} = \frac{0.2}{0.35} = \frac{4}{7}$

</details>

### Exercise 2: Multiplying the CPTs back into the joint

In a parallel universe the Green Party is running for president. Whether a Green Party president is elected (G) affects whether marijuana is legalized (M), which in turn influences whether the budget is balanced (B) and whether class attendance increases (C). The network has G pointing to M, and M pointing to B and C. The CPTs are as follows (the worksheet writes P(+m\|+g) as 0.667; the exact value is 2/3):

| G | P(G) |
|---|---|
| +g | 0.1 |
| -g | 0.9 |

| G | P(+m\|G) | P(-m\|G) |
|---|---|---|
| +g | 2/3 | 1/3 |
| -g | 0.25 | 0.75 |

| M | P(+b\|M) | P(-b\|M) |
|---|---|---|
| +m | 0.4 | 0.6 |
| -m | 0.2 | 0.8 |

| M | P(+c\|M) | P(-c\|M) |
|---|---|---|
| +m | 0.25 | 0.75 |
| -m | 0.5 | 0.5 |

Compute four entries of the joint distribution: $P(+g, +m, +b, +c)$, $P(+g, +m, -b, +c)$, $P(-g, +m, -b, -c)$, and $P(-g, -m, +b, -c)$, and state which numbers multiply into each entry.

<details>
<summary>Key points of the official solution</summary>

Every entry of the joint is the product of the prior and the matching CPT entries:

$$P(g, m, b, c) = P(g)\, P(m \mid g)\, P(b \mid m)\, P(c \mid m)$$

For example, $P(+g, +m, +b, +c) = 0.1 \times \frac{2}{3} \times 0.4 \times 0.25 = \frac{1}{150}$, and $P(-g, +m, -b, -c) = 0.9 \times 0.25 \times 0.6 \times 0.75 = \frac{81}{800}$. The full joint distribution (16 entries):

| G | M | B | C | P(G, M, B, C) |
|---|---|---|---|---|
| + | + | + | + | 1/150 |
| + | + | + | - | 1/50 |
| + | + | - | + | 1/100 |
| + | + | - | - | 3/100 |
| + | - | + | + | 1/300 |
| + | - | + | - | 1/300 |
| + | - | - | + | 1/75 |
| + | - | - | - | 1/75 |
| - | + | + | + | 9/400 |
| - | + | + | - | 27/400 |
| - | + | - | + | 27/800 |
| - | + | - | - | 81/800 |
| - | - | + | + | 27/400 |
| - | - | + | - | 27/400 |
| - | - | - | + | 27/100 |
| - | - | - | - | 27/100 |

</details>

### Exercise 3: Adding a node to the network

Now add a new node S reflecting the possibility that a new scientific study could influence whether marijuana is legalized; assume the study does not directly influence B or C. What is the structure of the new network? Which CPTs must be modified, and how large do they become?

<details>
<summary>Key points of the official solution</summary>

S becomes a second parent of M (S and G both point to M). Only the CPT of M changes: $P(M \mid G)$ becomes $P(M \mid G, S)$, growing from 4 entries to 8 (four combinations of the two binary parents, times two values of M). The other tables — the priors of G and S and the CPTs of B and C — stay unchanged.

</details>

## How to use it

For Exercises 1 and 2, write out which rows you are summing and which numbers you are multiplying before checking arithmetic, since one wrong row cascades into the later parts. Exercise 3 builds the intuition that changing the structure means changing the CPTs: every extra parent doubles the number of rows. The Bayes net figure in the official worksheet is restated here in words; see the PDF for the original.
