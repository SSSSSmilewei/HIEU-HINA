# Hidden Markov Models: Forward, Backward, and Viterbi

> This page follows the official CMU 10-708 lecture notes (Spring 2019, Lecture 10, Sequential Models, and the course-designated reading, Jordan's textbook, Ch. 14-15, © the CMU 10-708 course staff and SAILING Lab). The Chinese translation was machine-assisted and human-revised; technical terms, formulas, and code correspond block by block, and the English original is authoritative. This unofficial translation is for internal, non-commercial study only.
## From mixture models to sequence models

The mixture model is the skeleton that recurred through the previous lectures: an observation $X$ — discrete like word counts, or continuous like temperature — comes with a hidden variable $Y$ indicating which component produced it; when both $X$ and $Y$ are continuous, the construction is called factor analysis. The official notes stress its role as a building block: replicate the mixture unit along time and stitch the copies together, and a small graph becomes the hidden Markov model (HMM). The accompanying intuition is the dishonest casino: a dealer occasionally swaps a fair die for a loaded one; the player sees only the stream of face values, never the swaps — which die is in play forms the hidden state chain, and the face values are the observations. The story family keeps growing: several crooked dealers at once corresponds to the factorial HMM; the radar signal versus the aircraft's true position — a continuous "signal versus truth" relation — corresponds to the state space model; and several aircraft taking turns corresponds to the switching SSM.

The inference tasks around an HMM form a spectrum: the belief over the hidden state at a single time, the marginals of the entire hidden sequence, and the single most likely hidden sequence — solved respectively by the forward-backward algorithm and the Viterbi algorithm, with Baum-Welch learning the parameters from data when they are unknown. The official notes point out that each of these algorithms has a counterpart in the continuous state space models: the mathematical machinery differs, but the spirit is identical — decompose the global problem into locally computable subproblems, then assemble them along time into the full solution. This is dynamic programming in its natural habitat on a chain-structured graph, and the shared skeleton of the four algorithms on this page; in-site Assignment 3 has you implement forward-backward and Viterbi in code.
## Definition: two independence assumptions and the triple $(A, B, \pi)$

Let the hidden states $y_1, \dots, y_T$ take values among $N$ states and the observations $x_1, \dots, x_T$ among $K$ symbols. An HMM is defined by two independence assumptions:
- the Markov assumption (limited horizon): $P(y_t \mid y_{1:t-1}) = P(y_t \mid y_{t-1})$ — given the previous hidden state, the current one is conditionally independent of all earlier history;
- the output independence assumption: $P(x_t \mid y_{1:T}, x_{1:t-1}) = P(x_t \mid y_t)$ — each observation depends only on the hidden state at the same time, conditionally independent of all other hidden states and observations.

The two assumptions compress the joint distribution into a product of "initial × transition × emission":
$$P(x_{1:T}, y_{1:T}) = \pi(y_1)\, b_{y_1}(x_1) \prod_{t=2}^{T} a_{y_{t-1}\, y_t}\, b_{y_t}(x_t)$$

The full parameter set of an HMM is thus the triple $\theta = (A, B, \pi)$: the transition matrix $A$ with $a_{ij} = P(y_t = j \mid y_{t-1} = i)$, each row a distribution; the emission matrix $B$ with $b_j(k) = P(x_t = k \mid y_t = j)$; and the initial distribution $\pi_i = P(y_1 = i)$. Under the normalization constraints the number of free parameters is only $N(N-1) + N(K-1) + (N-1)$, independent of the sequence length $T$ — parameters are shared along time, which is what lets an HMM model sequences of any length.
## The graphical-model view: template, chain, and trellis

Drawing an HMM as a graph: each time slice holds two nodes $y_t \to x_t$, and slices are chained by $y_{t-1} \to y_t$. Fixing the length $T$ yields a chain-structured Bayesian network, and the d-separation criterion from Lecture 2 immediately reads off all conditional independencies — "$x_t$ is independent of $x_{t+1}$ given $y_t$ or $y_{t+1}$", "$y_{t-1}$ is independent of $y_{t+1}$ given $y_t$", and so on — yet another landing of the independence-equivalence theorem of the earlier lectures.

A second view draws it as a transition network (trellis): the nodes are all (time, state) pairs $(t, i)$, and the edge from $(t, i)$ to $(t+1, j)$ carries weight $a_{ij}\, b_j(x_{t+1})$. Every left-to-right path through the grid corresponds to one hidden state sequence, and its weight is exactly $P(x_{1:T}, y_{1:T})$. The inference problems then all become path statistics on this grid: summing the weights of all paths is evaluation; finding the maximum-weight path is decoding. The forward and Viterbi algorithms are twin dynamic programs on this grid — one sums over the previous step, the other takes a maximum.
## Three fundamental problems

Given parameters $\theta = (A, B, \pi)$ and an observation sequence $x_{1:T}$, the course organizes HMM tasks into three questions:
- Evaluation: what is $P(x_{1:T} \mid \theta)$, the probability that the model generates this sequence? — the forward algorithm;
- Decoding: which hidden sequence $\arg\max_{y_{1:T}} P(y_{1:T} \mid x_{1:T})$ is most likely? — the Viterbi algorithm;
- Learning: given observation data, how do we estimate $\theta$? — Baum-Welch, i.e., EM applied to the HMM.

The three questions share the same "recurse along time" skeleton, differing only in whether each step sums, maximizes, or feeds the inference results into a parameter update; writing the three answers as $O(TN^2)$ code is the body of Assignment 3.
## The forward algorithm: recursion and a worked example

Computing $P(x_{1:T})$ directly sums over $N^T$ hidden sequences, which explodes as sequences grow. Define the forward variable $\alpha_t(j) = P(y_t = j,\ x_{1:t})$: the joint probability of the first $t$ observations and of "being in state $j$ now". Grouping by where the last transition came from gives the recursion:
$$\begin{aligned}
\alpha_1(j) &= \pi(j)\, b_j(x_1) \\
\alpha_t(j) &= \Big[ \sum_{i=1}^{N} \alpha_{t-1}(i)\, a_{ij} \Big] b_j(x_t), \qquad t = 2, \dots, T
\end{aligned}$$

At the end, $P(x_{1:T}) = \sum_{j=1}^{N} \alpha_T(j)$. Each step costs $N$ multiply-adds per state, so the total complexity is $O(TN^2)$; against the $O(N^T)$ of brute-force enumeration, long sequences go from intractable to milliseconds.

Worked example (2 states, 3 steps; every number below computed in Python): hidden states are "Rain / No-rain", observations "Umbrella / No-umbrella"; $\pi = (0.6, 0.4)$; rain is followed by rain with probability $0.7$, no-rain by no-rain with probability $0.7$; the umbrella probability is $0.9$ under rain and $0.2$ under no-rain; the observation sequence is (Umbrella, Umbrella, No-umbrella). The forward recursion runs as follows:
| $t$ | Obs | $\alpha_t(\text{Rain})$ | $\alpha_t(\text{No-rain})$ |
| --- | --- | --- | --- |
| 1 | Umbrella | 0.54 | 0.08 |
| 2 | Umbrella | 0.3618 | 0.0436 |
| 3 | No-umbrella | 0.026634 | 0.111248 |

Take the Rain cell at $t = 2$ and expand one step: $\alpha_2(\text{Rain}) = 0.9 \times (0.54 \times 0.7 + 0.08 \times 0.3) = 0.9 \times 0.402 = 0.3618$ — the parenthesis is exactly the two routes "from yesterday's Rain" and "from yesterday's No-rain" summed, times the emission probability. Finally $P(x_{1:3}) = 0.026634 + 0.111248 = 0.137882$: the likelihood of the sequence "umbrella, umbrella, no umbrella" under this model is under 14%.
## The backward algorithm

The forward pass pushes information left to right; symmetrically define the backward variable $\beta_t(i) = P(x_{t+1:T} \mid y_t = i)$: the probability of generating all remaining observations after time $t$. Grouping by where the state at $t+1$ goes gives the right-to-left recursion:
$$\begin{aligned}
\beta_T(i) &= 1 \\
\beta_t(i) &= \sum_{j=1}^{N} a_{ij}\, b_j(x_{t+1})\, \beta_{t+1}(j), \qquad t = T-1, \dots, 1
\end{aligned}$$

The complexity is again $O(TN^2)$. The backward pass meets the prior and emission at time 1, giving a second way to compute the likelihood: $P(x_{1:T}) = \sum_i \pi(i)\, b_i(x_1)\, \beta_1(i)$. In the worked example $\beta_3 = (1, 1)$, $\beta_2 = (0.31, 0.59)$, $\beta_1 = (0.2307, 0.1663)$, and substituting gives $0.6 \times 0.9 \times 0.2307 + 0.4 \times 0.2 \times 0.1663 = 0.137882$, matching the forward result digit for digit — both directions compute the same quantity, which is the most convenient unit test when implementing.
## State posteriors: $\gamma$ and $\xi$

Multiplying the two directional recursions at time $t$ — $P(x_{1:t})$ joined with $P(x_{t+1:T} \mid y_t)$ — yields the posterior of the hidden state at any time:
$$\gamma_t(j) = P(y_t = j \mid x_{1:T}) = \frac{\alpha_t(j)\, \beta_t(j)}{P(x_{1:T})}$$

Likewise the joint posterior of adjacent times $\xi_t(i, j) = P(y_t = i,\, y_{t+1} = j \mid x_{1:T}) = \alpha_t(i)\, a_{ij}\, b_j(x_{t+1})\, \beta_{t+1}(j) / P(x_{1:T})$; for every $t$, $\sum_j \gamma_t(j) = 1$ and $\sum_j \xi_t(i, j) = \gamma_t(i)$, useful implementation checks. The $\gamma$ values of the worked example (four decimal places):
| $t$ | Obs | $\gamma_t(\text{Rain})$ | $\gamma_t(\text{No-rain})$ |
| --- | --- | --- | --- |
| 1 | Umbrella | 0.9035 | 0.0965 |
| 2 | Umbrella | 0.8134 | 0.1866 |
| 3 | No-umbrella | 0.1932 | 0.8068 |

Reading the numbers: the posterior of "it is raining" at the first two steps is 0.9035 and 0.8134, and the third observation "no umbrella" flips the belief to 0.8068 in favor of no-rain — one contrary observation is enough to pull the whole posterior around, because no-umbrella is far more likely under no-rain (0.8) than under rain (0.1). The $\gamma$ and $\xi$ are all the sufficient statistics the learning problem needs to extract from the data; the next section uses them immediately.
## The Viterbi algorithm: recursion, backtracking, and the example

Decoding asks for $\arg\max_{y_{1:T}} P(y_{1:T}, x_{1:T})$ — in the trellis view, the maximum-weight path through the grid. Define $\delta_t(j)$ as the largest probability of any path ending at $(t, j)$; the recursion differs from the forward one in a single place — the sum becomes a maximum — while the best predecessor is recorded in $\psi$:
$$\begin{aligned}
\delta_1(j) &= \pi(j)\, b_j(x_1) \\
\delta_t(j) &= \Big[ \max_{i} \delta_{t-1}(i)\, a_{ij} \Big] b_j(x_t) \\
\psi_t(j) &= \arg\max_{i} \delta_{t-1}(i)\, a_{ij}
\end{aligned}$$

At the end pick $y_T^* = \arg\max_j \delta_T(j)$, then backtrack along the pointers: $y_{t-1}^* = \psi_t(y_t^*)$, all the way back to $t = 1$. The complexity is still $O(TN^2)$ — only "sum" has been replaced by "max plus bookkeeping". The recursion quantities of the example:
| $t$ | Obs | $\delta_t(\text{Rain})$ | $\psi_t(\text{Rain})$ | $\delta_t(\text{No-rain})$ | $\psi_t(\text{No-rain})$ |
| --- | --- | --- | --- | --- | --- |
| 1 | Umbrella | 0.54 | — | 0.08 | — |
| 2 | Umbrella | 0.3402 | Rain | 0.0324 | Rain |
| 3 | No-umbrella | 0.023814 | Rain | 0.081648 | Rain |

The maximum at step 3 sits at No-rain ($0.081648$); backtracking the pointers $\psi_3(\text{No-rain}) = \text{Rain}$ and $\psi_2(\text{Rain}) = \text{Rain}$ gives the optimal path (Rain, Rain, No-rain) with joint probability $0.081648$. Two comparisons are worth making. First, the total over all paths is $0.137882$, of which the best path is only a part — "the most likely explanation" is not "all explanations". Second, the per-step argmax of $\gamma$ gives the marginally optimal sequence (Rain, Rain, No-rain), coinciding here with Viterbi's jointly optimal one, but in general the two can differ: the marginal optimum may stitch together steps that do not connect, even through $a_{ij} = 0$ jumps, whereas Viterbi guarantees a legal, coherent path.
## Baum-Welch: EM for HMMs

The learning problem maximizes the log-likelihood over observed data. The one-sentence answer: Baum-Welch is exactly the EM algorithm applied to the HMM — the E step runs forward-backward to obtain $\gamma$ and $\xi$ (posterior expectations of the hidden variables), and the M step re-estimates the parameters from them in closed form:
$$\bar{\pi}_j = \gamma_1(j), \qquad \bar{a}_{ij} = \frac{\sum_{t=1}^{T-1} \xi_t(i, j)}{\sum_{t=1}^{T-1} \gamma_t(i)}, \qquad \bar{b}_j(k) = \frac{\sum_{t:\, x_t = k} \gamma_t(j)}{\sum_{t=1}^{T} \gamma_t(j)}$$

Each formula reads as a "count": $\bar{a}_{ij}$ is the expected number of $i \to j$ transitions divided by the expected number of departures from $i$; $\bar{b}_j(k)$ is the expected number of times state $j$ emitted symbol $k$, as a share. Each EM round never decreases the likelihood and converges to a local optimum; the result depends on initialization, so in practice one runs multiple random restarts and keeps the highest-likelihood solution. This "inference feeds parameters" loop is precisely Lecture 5's EM theory instantiated on sequence models.
## Generative versus discriminative: HMMs and CRFs

The HMM is a generative model: it models the joint $P(x_{1:T}, y_{1:T})$ and must therefore also account for how the observations themselves are "spoken" — the emission matrix $B$ carries the modeling responsibility for $P(x_{1:T})$. When the task is only to infer labels from observations, that responsibility is a burden: model capacity is spent fitting the observation distribution, and the two strong independence assumptions (output independence, first-order Markov) limit its ability to express long-range dependencies among observations.

The discriminative line models the conditional $P(y_{1:T} \mid x_{1:T})$ directly. The linear-chain conditional random field (CRF) builds, given the whole observation sequence $x$, a Markov random field over the label chain $y$:
$$P(y_{1:T} \mid x_{1:T}) = \frac{1}{Z(x)} \prod_{t=1}^{T} \exp\Big( \sum_{k} \lambda_k\, f_k(y_{t-1}, y_t, x_{1:T}, t) \Big)$$

Feature functions $f_k$ may depend arbitrarily on the whole observation sequence and position — an HMM sees only the current symbol, a CRF can see the whole sentence — and the normalization $Z(x)$ is computed once over the entire sequence, which cures the label bias disease of locally normalized models like the MEMM: locally normalized models favor paths through few labels. The two models are close relatives: rewriting the HMM's transitions and emissions as features ($f_{ij} = \mathbb{1}[y_{t-1}=i][y_t=j]$, $f_{jk} = \mathbb{1}[y_t=j][x_t=k]$) turns the HMM into a special linear-chain CRF, while the converse fails. For training, the CRF's conditional log-likelihood is log-concave (an exponential-family property) with a global optimum, whereas the HMM's EM only guarantees a local one. Rule of thumb: rich observation features, overlapping features, and labeling as the only goal — discriminative; generating data, missing observations, or semi-supervised settings — generative.
## A glance at the continuous case: state space models and Kalman filtering

Replacing the HMM's discrete hidden state by a continuous vector and its emission by a linear Gaussian gives the state space model (SSM), also called a linear dynamical system (LDS) — the official notes position it both as "an HMM with continuous states" and as "factor analysis unrolled along time":
$$x_{t+1} = A x_t + G w_t, \qquad y_t = C x_t + v_t, \qquad w_t \sim \mathcal{N}(0, Q),\ v_t \sim \mathcal{N}(0, R)$$

The three problems have their counterparts: filtering estimates $P(X_t \mid y_{1:t})$ online — the continuous forward algorithm, done by Kalman filtering; smoothing estimates $P(X_t \mid y_{1:T})$ offline — the continuous forward-backward, done by the Rauch-Tung-Striebel (RTS) algorithm; learning uses EM, whose E step draws first and second moments from Kalman filtering and RTS. Each Kalman step is "predict + update":
$$\begin{aligned}
\hat{X}_{t+1|t} &= A \hat{X}_{t|t}, \qquad P_{t+1|t} = A P_{t|t} A^{\top} + G Q G^{\top} \\
K_{t+1} &= P_{t+1|t} C^{\top} (C P_{t+1|t} C^{\top} + R)^{-1} \\
\hat{X}_{t+1|t+1} &= \hat{X}_{t+1|t} + K_{t+1} (y_{t+1} - C \hat{X}_{t+1|t}), \qquad P_{t+1|t+1} = P_{t+1|t} - K_{t+1} C P_{t+1|t}
\end{aligned}$$

$K$ is the Kalman gain: the larger the observation noise $R$, the smaller $K$ and the more we trust the prediction; the larger the process noise $Q$, the larger $K$ and the more we trust the observation — the update is a convex combination of the prior prediction and the fresh observation. A numerical mini-example (1-D random walk, $A = C = 1$, process and observation variances both 1, prior $\mathcal{N}(0, 1)$; computed in Python): before receiving $y_1 = 2.5$, the predicted variance is $P_{1|0} = 2$ and the gain $K = 2/3 \approx 0.6667$; after the observation, $\hat{X}_{1|1} = 5/3 \approx 1.667$ and $P_{1|1} = 2/3 \approx 0.667$ — the mean is pulled right by 2.5 while the variance narrows. Receiving $y_2 = 2.0$: $P_{2|1} = 5/3$, $K = 5/8 = 0.625$, $\hat{X}_{2|2} = 15/8 = 1.875$, $P_{2|2} = 5/8 = 0.625$. The gain does not depend on the observed values and can be precomputed offline; one step costs about $\max(O(N_x^2), O(N_y^3))$. Nonlinear systems are linearized by a Taylor expansion around the current operating point — the extended Kalman filter (EKF); recent work also approximates the dynamics with neural networks trained by stochastic gradient. RTS smoothing and EM learning go beyond this page, and the same "two-step recursion" returns in the next lecture, inside variational inference.
## Summary

The takeaways of this lecture:
- The HMM is defined by two independence assumptions (first-order Markov, output independence) and the triple $(A, B, \pi)$; the joint distribution is initial × transition × emission, with parameters shared along time.
- Trellis view: every hidden sequence is a path through the grid; evaluation = summing all paths (forward), decoding = the maximum-weight path (Viterbi).
- Forward: $\alpha_t(j) = b_j(x_t) \sum_i \alpha_{t-1}(i) a_{ij}$, $O(TN^2)$; the worked example (umbrella, umbrella, no umbrella) has likelihood $0.137882$.
- Backward: $\beta_t(i) = \sum_j a_{ij} b_j(x_{t+1}) \beta_{t+1}(j)$; multiplied with the forward pass at any time it gives $\gamma_t(j) = \alpha_t \beta_t / P(x)$, the per-time state posterior.
- Viterbi replaces the sum by a maximum and records pointers $\psi$; backtracking from the final state yields the optimal path; the marginal optimum (per-step argmax of $\gamma$) and the joint optimum can differ.
- Baum-Welch = EM on the HMM: the E step runs forward-backward for $\gamma, \xi$; the M step re-estimates in closed form; the likelihood climbs monotonically to a local optimum.
- The HMM is generative (joint distribution; emissions model the observations); the CRF is discriminative (conditional distribution; features see the whole sequence; global normalization cures label bias); the HMM is a special linear-chain CRF.
- In the continuous SSM: filtering = Kalman (predict + update + gain), smoothing = RTS, learning = EM; nonlinearities are linearized in the EKF.
## Further reading

- Rabiner: [A Tutorial on Hidden Markov Models and Selected Applications in Speech Recognition](https://www.cs.cmu.edu/~cga/behavior/rabiner1.pdf) (the classic survey of the three problems and the algorithms).
- Jordan's textbook, Ch. 14-15 ([course-designated reading](https://people.eecs.berkeley.edu/~jordan/prelims/chapter14.pdf), full derivations for HMMs and SSMs).
- Wallach: [Conditional Random Fields — An Introduction](https://people.cs.umass.edu/~wallach/technical_reports/wallach04conditional.pdf) (course-designated; generative versus discriminative sequence models).
- Official scribe notes: [Lecture 10: Sequential Models](https://sailinglab.github.io/pgm-spring-2019/notes/lecture-10/) (Kalman-filter derivation and SSM learning, in English).
