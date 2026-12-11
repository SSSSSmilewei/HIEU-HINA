# Parameter Learning and the EM Algorithm

> This page follows the official CMU 10-708 lecture notes (Spring 2019, Lecture 5, Parameter Estimation in Fully Observed Bayesian Networks, and Lecture 6, Learning Partially Observed GM and the EM Algorithm, © the CMU 10-708 course staff and SAILING Lab). The Chinese translation was machine-assisted and human-revised; technical terms, formulas and code correspond paragraph by paragraph, and the English original is authoritative. This unofficial translation is for internal, non-commercial study only.

## A taxonomy of learning problems

This lecture opens up "learning" properly: given a set of **i.i.d.** samples (assignments of random variables), find the most plausible Bayesian network — learning both the DAG and the CPDs. Learning the directed links (causal relations) between nodes is **structural learning**; learning the conditional probabilities under a given structure is **parameter learning**. The scenarios of interest split into **completely observed** GMs (directed and undirected) and **partially or unobserved** GMs (directed; the undirected case remains an open research topic). The estimation principles in common use: maximum likelihood estimation (MLE), Bayesian estimation, maximum conditional likelihood, maximum "margin", and maximum entropy. This page works through two of these threads in full: MLE and Bayesian estimation under complete observation, and EM under partial observation.

The relation between learning and inference deserves one more emphasis: the Bayesian seeks the posterior distribution of the model, $p(M \mid D)$ — which is itself an inference problem; when variables are missing, even a point estimate needs inference to impute them first. **Learning uses inference as a subroutine**, a thread that runs through all of EM. As background, the official notes also treat simpler learning scenarios as building blocks: a **single-node GM** is density estimation (Bernoulli, multinomial, Gaussian — see the exponential-family section below); a **two-node GM** is conditional density estimation (linear regression, logistic regression, and other generalized linear models, GLMs). On structure learning: tree structures admit the exact Chow-Liu algorithm (a maximum spanning tree weighted by mutual information), whereas structure learning on general graphs with at most $d$ parents per node ($d \ge 2$) is proven NP-hard, so practice relies on heuristics (greedy search over node orderings, structural EM, and the like).

## MLE for fully observed Bayesian networks

Assume the graph $G$ is known and fixed (designed by an expert, or an intermediate product of structure learning), the data are $N$ i.i.d. training samples $D = \{x_1, \dots, x_N\}$, each sample $\mathbf{x}_n = (x_{n,1}, \dots, x_{n,M})$ assigning a value to every node. "Fully observed" means no missing values and no latent variables. We estimate the CPD parameters $\theta_i$ of each node.

### The per-CPD decomposition of the likelihood

Under complete observation the likelihood comes fully apart. If the parameters of the CPDs satisfy **global parameter independence**, $p(\theta_m \mid G) = \prod_{i=1}^M p(\theta_i \mid G)$, and the parameters of each node satisfy **local parameter independence** across parent configurations, then the factorization of the BN yields the decomposition of the log-likelihood directly:

$$\ell(\theta, D) = \log p(D \mid \theta) = \sum_i \left( \sum_n \log p(x_{n,i} \mid \mathbf{x}_{n,\pi_i}, \theta_i) \right)$$

Each summand involves only one node's parameters $\theta_i$, so **the maximization can be completed node by node, independently**: learning one large BN is equivalent to learning many small "node + its parents" BNs (chain example: $p(\mathbf{x} \mid \theta) = p(x_1 \mid \theta_1)\, p(x_2 \mid x_1, \theta_2)\, p(x_3 \mid x_1, \theta_3)\, p(x_4 \mid x_2, x_3, \theta_4)$ is four independent small models), each using only its local data. That is the first big dividend of complete observation.

### A numeric example: counting is estimating

Take the two-node BN $X \to Y$ (both binary) and the joint counts $n(x, y)$ over 10 fully observed samples:

| $x$ | $y$ | count |
| --- | --- | --- |
| 1 | 1 | 4 |
| 1 | 0 | 2 |
| 0 | 1 | 1 |
| 0 | 0 | 3 |

The root parameter and the CPD of $Y$ are estimated separately: $\hat P(X{=}1) = 6/10 = 0.6$; $\hat P(Y{=}1 \mid X{=}1) = 4/6 = 2/3 \approx 0.667$; $\hat P(Y{=}1 \mid X{=}0) = 1/4 = 0.25$ (verified in Python). That the multinomial CPD's MLE is the normalized count is no accident but the forced conclusion of constrained optimization: for counts $n_k$ with $N = \sum_k n_k$, the log-likelihood $\ell(\theta) = \sum_k n_k \log \theta_k$ under the constraint $\sum_k \theta_k = 1$ gives the Lagrangian

$$\ell^- = \sum_k n_k \log \theta_k + \lambda\left(1 - \sum_k \theta_k\right)$$

Setting the derivative in $\theta_k$ to zero yields $n_k / \theta_k = \lambda$, i.e. $\theta_k = n_k / \lambda$; substituting back into the constraint gives $\lambda = \sum_k n_k = N$, hence $\hat\theta_k = n_k / N$. **Decompose the likelihood to each CPD, then reduce each CPD to normalized counts — the fully observed BN's MLE needs no optimizer at all: counting the table suffices.**

### Supervised MLE for HMMs and the zero-probability problem

A fully observed HMM (the hidden-state sequence is visible too) has count-based parameters as well: $a_{ij}^{ML} = \#(i \to j) / \#(i \to \text{any state})$ and $b_{ik}^{ML} = \#(i \to k) / \#(i \to \text{any observation})$; continuous observations are handled as Gaussians with the corresponding learning rules. These parameters maximize the likelihood of the training data and should intuitively stay close to the truth at test time — MLE tends to work well in practice. **But the fatal weakness: patterns never seen in the training data receive zero probability.** The official casino example: no training sample ever shows a roll of 4 under the Fair die, so $b_{F,4} = 0$ — yet everyone knows that is false. A zero probability is an "infinitely wrong" prediction: should the test data hit that pattern, the model assigns it likelihood zero and the cross-entropy from the true distribution to the model is infinite. It is also overfitting in its most extreme form: the fit to the training set is so tight that generalization collapses. The standard remedy is pseudocounts, below.

## Exponential families and sufficient statistics

Why do "counts" carry all the information needed for estimation? Because the common distributions are all **exponential families**:

$$p_X(x \mid \eta) = h(x) \exp\{\eta^T T(x) - A(\eta)\} = \frac{1}{Z(\eta)} h(x) \exp\{\eta^T T(x)\}$$

where $T(x)$ is the **sufficient statistic** and $A(\eta) = \log Z(\eta)$ the log normalizer. Bernoulli, multinomial, Gaussian, Poisson, and Gamma all belong to the family. Two key properties:

**Moment generation**: $\partial A(\eta) / \partial \eta$ gives the mean and $\partial^2 A(\eta) / \partial \eta^2$ the variance (with partial derivatives when $T$ is a stacked vector). Since the second derivative equals the variance, $A$ is convex, and the moment parameter $\mu$ and the natural parameter $\eta$ are in one-to-one correspondence through $\partial A / \partial \eta = \mu$ and can be inverted ($\eta = \psi(\mu)$) — the same distribution can be parameterized either way. **MLE = moment matching**: for i.i.d. data,

$$\ell(\eta; D) = \sum_n \log h(x_n) + \eta^T \sum_n T(x_n) - N A(\eta)$$

and setting the derivative in $\eta$ to zero:

$$\frac{\partial A(\eta)}{\partial \eta} = \frac{1}{N} \sum_n T(x_n)$$

that is, **set the model's expected sufficient statistics equal to their sample means, then invert for the parameters**. The multinomial's $T(x)$ is the one-hot count vector, so the MLE is the frequency; the Gaussian's $T(x) = (x, xx^T)$, so the sample mean and scatter matrix are all that is needed. **Sufficiency** (the Neyman factorization theorem): $T(x)$ is sufficient for $\theta$ if and only if $p(x \mid \theta) = g(T(x), \theta)\, h(x)$ factorizes; then all information in the data about $\theta$ is compressed into $T(x)$ — the Bayesian view $p(\theta \mid T(x), x) = p(\theta \mid T(x))$, the frequentist view $p(x \mid T(x), \theta) = p(x \mid T(x))$. Once the required statistics are tallied the raw data can be discarded; this also explains why EM, below, only ever needs "expected sufficient statistics".

## Dirichlet priors and Bayesian estimation

### The Dirichlet posterior and the posterior mean

The conjugate prior for multinomial parameters $\theta$ is the **Dirichlet** distribution:

$$P(\theta) = C(\alpha) \prod_k \theta_k^{\alpha_k - 1}$$

After observing counts $\mathbf{n}$, the posterior is again Dirichlet: $P(\theta \mid x_1, \dots, x_N) \propto \prod_k \theta_k^{\alpha_k + n_k - 1}$, the parameter updating from $\alpha$ to $\alpha + \mathbf{n}$ — **sequential Bayesian updating** is literally "add the new batch's counts into the exponent". The posterior mean is

$$\theta_k = \frac{n_k + \alpha_k}{N + |\alpha|}, \qquad |\alpha| = \sum_k \alpha_k$$

Numeric example: observing 12 samples with category counts $\mathbf{n} = (3, 2, 7)$ under a symmetric prior $\alpha = (1, 1, 1)$ gives posterior mean $\theta = (4, 3, 8) / 15 = (0.267, 0.2, 0.533)$ (verified in Python). Taking the posterior **mode** instead gives the MAP estimate $\theta_k \propto n_k + \alpha_k - 1$. The continuous case is analogous: with known $\sigma$, the conjugate prior for $\mu$ is normal, the posterior mean is a convex combination of the sample mean and the prior mean (weighted by the precisions $N/\sigma^2$ and $1/\tau^2$), and the posterior precision adds each sample's contribution $1/\sigma^2$ to the prior's; joint estimation of $(\mu, \sigma^2)$ uses the Normal-Inverse-Gamma conjugate prior (Normal-Inverse-Wishart in the multivariate case). In the conditional-Gaussian model (class labels plus class-conditional Gaussians), the Bayesian estimate of $\pi_k$ takes the same form, $\pi_{k, \text{Bayes}} = (n_k + a_k) / (N + |a|_1)$.

### Pseudocounts and smoothing

The standard fix for the zero-probability problem: add **pseudocounts** — "hallucinated" counts — to every outcome, so that patterns never seen still get a slice of probability and no test case hits zero. How many to add encodes how much "belief" to inject: if the training total is 100 and one outcome receives 10000 counts, that proclaims "I strongly believe this happens" and drives its probability very high; adding just 1 to every outcome slightly lowers the frequent outcomes' probabilities while **preserving their ranking** (the MLE denominators all shift by the same amount), and the spared probability mass goes exactly to the unseen cases. **Adding pseudocounts = Bayesian estimation with a Dirichlet prior of matching "strength"**, smoothing the MLE into the posterior mean. Numeric example (continuing the earlier data): $X \to Y$ with the same counts and Laplace pseudocount $\alpha = 1$: $\hat P(Y{=}1 \mid X{=}1) = (4+1)/(6+2) = 5/8 = 0.625$, $\hat P(Y{=}1 \mid X{=}0) = (1+1)/(4+2) = 1/3 \approx 0.333$, and $\hat P(X{=}1) = (6+1)/(10+2) = 7/12 \approx 0.583$ (verified in Python). A limitation of the Dirichlet prior: it can concentrate "preference" on all coordinates or on a single coordinate, but not simultaneously on some two (see the official notes' illustrations of various $\alpha$ shapes); a prior with covariance structure is the **logistic normal prior** — pro: covariance structure, con: no longer conjugate to the multinomial likelihood.

## The difficulty of partial observation

Many important models contain **latent / hidden / unobserved variables**. The official notes give three reasons for a variable to be latent: an **abstract or imaginary quantity** introduced to simplify the data-generation process, such as the phonemes of speech recognition or the component labels of a mixture model; a **real-world object that is difficult or impossible to measure**, such as a star's temperature, the causes of a disease, or evolutionary ancestors; and a **missed measurement**, a sample lost to a faulty sensor. Discrete latent variables serve to **cluster / partition** the data into subgroups; continuous latent variables (factors) serve for **dimensionality reduction** (factor analysis and the like). Typical partially observed models: HMMs for speech recognition (the noisy signal is observed, the phoneme sequence is not), Bayesian networks for biological evolution (ancestral species are unmeasurable), and Gaussian mixture models (component labels are hidden).

Under complete observation, the log-likelihood splits into local terms, e.g. $\ell_c(\theta; x, z) = \log p(x, z \mid \theta) = \log p(z \mid \theta_z) + \log p(x \mid z, \theta_x)$. Once $z$ is unobserved, the likelihood must marginalize it out:

$$\ell(\theta; x) = \log p(x \mid \theta) = \log \sum_z p(x, z \mid \theta) = \log \sum_z p(z \mid \theta_z)\, p(x \mid z, \theta_x)$$

With the **logarithm wrapped around the sum**, three good properties vanish at once: the likelihood is no longer decomposable (all parameters are coupled through the marginalization), generally has no closed-form solution, and is no longer unimodal (multimodal — which peak the iteration reaches depends on initialization). Learning partially observed GMs is thereby *substantially* harder — which is precisely the motivation for EM.

## The EM algorithm: expectation and maximization

The **Expectation-Maximization (EM) algorithm** tackles latent-variable models by splitting the hard problem into two easy ones, alternated:

1. **E step (Expectation step)**: with the current parameters $\theta^{(t)}$ and observations $x$, run inference for the posterior $p(z \mid x, \theta^{(t)})$ of the latent variables and compute the expectations of their sufficient statistics — e.g. the expected counts of each mixture component, the "responsibilities" $\tau_n^{k(t)}$;
2. **M step (Maximization step)**: treat those expectations as "filled-in data" and, exactly as in the fully observed MLE, maximize the **expected complete log-likelihood** to update the parameters.

Three log-likelihoods to keep apart: the **complete log-likelihood** is $\ell_c(\theta; x, z) = \log p(x, z \mid \theta)$, what we could optimize if $x, z$ were both visible — decomposable, independently maximizable; the **incomplete log-likelihood** is the real target $\ell(\theta; x) = \log \sum_z p(x, z \mid \theta)$; and for any distribution $q(z \mid x)$ the **expected complete log-likelihood** is

$$\langle \ell_c(\theta; x, z) \rangle_q = \sum_z q(z \mid x, \theta)\, \log p(x, z \mid \theta) = \mathbb{E}_{q(z \mid x, \theta)}[\log p(x, z \mid \theta)]$$

EM simply iterates:

$$q^{(t+1)} = \arg\max_q F(q, \theta^{(t)}), \qquad \theta^{(t+1)} = \arg\max_\theta \langle \ell_c(\theta) \rangle_{q^{(t+1)}}$$

It is **isomorphic to the fully observed MLE**, the only difference being that hard counts are replaced by expected counts — in the general formulation, the missing variables are replaced by their **expected sufficient statistics**. The E step fills in, the M step re-estimates, alternating until convergence.

## The ELBO view: EM is coordinate ascent on the free energy

Why does alternating E and M climb the likelihood? Because EM actually performs **coordinate ascent** on a lower bound of the likelihood. For any $q(z \mid x)$, the importance-sampling rewrite plus Jensen's inequality ($\log \mathbb{E}[x] \ge \mathbb{E}[\log x]$) give:

$$\begin{aligned}
\ell(\theta; x) &= \log \sum_z \frac{q(z \mid x)}{q(z \mid x)}\, p(x, z \mid \theta) \\
&= \log \sum_z q(z \mid x)\, \frac{p(x, z \mid \theta)}{q(z \mid x)} \\
&\ge \sum_z q(z \mid x) \log \frac{p(x, z \mid \theta)}{q(z \mid x)} \\
&= \underbrace{\mathbb{E}_q[\log p(x, z \mid \theta)]}_{\langle \ell_c \rangle_q} + \underbrace{\mathbb{E}_q[-\log q(z \mid x)]}_{H_q}
\end{aligned}$$

The right-hand side is defined as the **free energy** $F(q, \theta) = \langle \ell_c(\theta; x, z) \rangle_q + H_q \le \ell(\theta; x)$ — a lower bound on the likelihood (the **ELBO**, evidence lower bound). EM is an MM-style two-step coordinate ascent on $F$:

- **E step**: fix $\theta$ and take $q^{(t+1)} = \arg\max_q F(q, \theta^{(t)})$. The optimum is exactly the posterior $q(z \mid x) = p(z \mid x, \theta^{(t)})$ — substituting it back and applying Bayes' rule, $p(x, z \mid \theta^{(t)}) = p(x \mid \theta^{(t)})\, p(z \mid x, \theta^{(t)})$,

$$F(p(z \mid x, \theta^{(t)}), \theta^{(t)}) = \sum_z p(z \mid x, \theta^{(t)}) \log \frac{p(x \mid \theta^{(t)})\, p(z \mid x, \theta^{(t)})}{p(z \mid x, \theta^{(t)})} = \sum_z p(z \mid x, \theta^{(t)}) \log p(x \mid \theta^{(t)}) = \ell(\theta^{(t)}; x)$$

so at that point **the bound is attained — pulled tight against the likelihood**.

- **M step**: fix $q$ and take $\theta^{(t+1)} = \arg\max_\theta F(q^{(t+1)}, \theta) = \arg\max_\theta \langle \ell_c(\theta) \rangle_{q^{(t+1)}}$ — the entropy term $H_q$ contains no $\theta$, so only the first term matters.

Hence at the end of each round $\ell(\theta^{(t+1)}; x) \ge F(q^{(t+1)}, \theta^{(t+1)}) \ge F(q^{(t+1)}, \theta^{(t)}) = \ell(\theta^{(t)}; x)$: **every EM iteration is guaranteed not to decrease the likelihood** (monotone convergence — that is the whole proof). The E step tightens the bound, the M step climbs along it; that is all "EM is coordinate ascent on the ELBO" means. When the exact posterior is intractable, one swaps in an easy-to-optimize family of $q$ and keeps climbing the ELBO — the entry point to the variational inference of Lecture 7.

## The full EM derivation for Gaussian mixture models

### The model and the fully observed solution

**Gaussian mixture model (GMM)**: data $x_n \in \mathbb{R}^D$ ($n = 1, \dots, N$) generated by $K$ Gaussian components; introduce the latent indicator $z_n \in \{1, \dots, K\}$ (one-hot vector $z_n^k$):

$$p(z_n) = \prod_k \pi_k^{z_n^k}, \qquad p(x_n \mid z_n^k = 1) = \mathcal{N}(x_n \mid \mu_k, \Sigma_k), \qquad p(x_n) = \sum_{k=1}^K \pi_k\, \mathcal{N}(x_n \mid \mu_k, \Sigma_k)$$

with mixture proportions $0 \le \pi_k \le 1$ and $\sum_k \pi_k = 1$. If the component labels were **fully visible** (a fully observed GMM), the complete log-likelihood would split over samples and components and every parameter would solve independently: $\hat\pi_k = \frac{1}{N} \sum_n z_n^k = n_k / N$ (the fraction of class-$k$ samples); $\hat\mu_k = \frac{\sum_n z_n^k x_n}{\sum_n z_n^k}$ (the class-$k$ sample mean); the covariance analogously. Exactly the conditional-Gaussian MLE of Section 2.

### The E step: responsibilities γ

With $z$ hidden, the E step computes, under the current $(\pi^{(t)}, \mu^{(t)}, \Sigma^{(t)})$, the posterior of sample $n$ belonging to component $k$, called the **responsibility**:

$$\tau_n^{k(t)} = \langle z_n^k \rangle = p(z_n^k = 1 \mid x_n, \theta^{(t)}) = \frac{\pi_k^{(t)}\, \mathcal{N}(x_n \mid \mu_k^{(t)}, \Sigma_k^{(t)})}{\sum_{i=1}^K \pi_i^{(t)}\, \mathcal{N}(x_n \mid \mu_i^{(t)}, \Sigma_i^{(t)})}$$

It enters through the expected complete log-likelihood (replace the $z$ in the complete log-likelihood by its posterior expectation):

$$\langle \ell_c(\theta) \rangle = \sum_n \sum_k \tau_n^{k(t)} \log \pi_k - \frac{1}{2} \sum_n \sum_k \tau_n^{k(t)} \left( (x_n - \mu_k)^T \Sigma_k^{-1} (x_n - \mu_k) + \log |\Sigma_k| + C \right)$$

### The M step: update formulas for π, μ, Σ

Setting the derivatives of $\langle \ell_c \rangle$ to zero (with the Lagrange multiplier on the constraint $\sum_k \pi_k = 1$ — the derivation is verbatim the one in Section 2) yields the three updates:

$$\pi_k^{(t+1)} = \frac{1}{N} \sum_n \tau_n^{k(t)} = \frac{\langle n_k \rangle}{N}, \qquad \mu_k^{(t+1)} = \frac{\sum_n \tau_n^{k(t)} x_n}{\sum_n \tau_n^{k(t)}}, \qquad \Sigma_k^{(t+1)} = \frac{\sum_n \tau_n^{k(t)} (x_n - \mu_k^{(t+1)})(x_n - \mu_k^{(t+1)})^T}{\sum_n \tau_n^{k(t)}}$$

Writing $N_k = \sum_n \tau_n^{k(t)}$ (the expected number of samples of component $k$): $\pi_k$ is the mean responsibility; $\mu_k$ is the responsibility-weighted sample mean (from $\sum_n \tau_n^k \Sigma_k^{-1}(x_n - \mu_k) = 0$); $\Sigma_k$ is the responsibility-weighted scatter around the new mean. **The three updates are verbatim isomorphic to the fully observed MLE, with the hard counts $z_n^k$ replaced by soft counts $\tau_n^{k}$ — that is concretely what "EM is isomorphic to MLE" means.**

### A numeric example: one full EM iteration

A 1-D two-component GMM on the data $x = \{0, 1, 5, 6\}$ ($N = 4$), initialized at $\pi = (0.5, 0.5)$, $\mu = (0, 4)$, $\sigma^2 = (1, 1)$ (every number in this section was computed in Python).

E step: with equal priors and equal variances, the common factors of the two Gaussian densities cancel and the responsibility takes a sigmoid form:

$$\tau_n^1 = \frac{1}{1 + \exp\left(-\frac{(x_n - \mu_1)^2 - (x_n - \mu_2)^2}{2 \sigma^2}\right)}$$

Sample by sample:

| $x_n$ | $\tau_n^1$ | $\tau_n^2$ |
| --- | --- | --- |
| 0 | 0.999665 | 0.000335 |
| 1 | 0.982014 | 0.017986 |
| 5 | 0.000006 | 0.999994 |
| 6 | 0.000000 | 1.000000 |

(For $x_n = 6$, $\tau^1$ is about $1.1 \times 10^{-7}$, recorded as 0.000000 at six decimals.)

M step: the expected counts are $N_1 = 1.981685$ and $N_2 = 2.018315$, and the updates give

$$\pi^{(1)} = (0.495421, \ 0.504579), \qquad \mu^{(1)} = (0.495561, \ 5.458986), \qquad \sigma^{2(1)} = (0.250044, \ 0.431532)$$

The data log-likelihood rises from $\ell^{(0)} = -9.429851$ to $\ell^{(1)} = -5.805111$ — the per-round monotonicity, verified numerically. Continuing the iterations, the parameters converge to $\pi = (0.5, 0.5)$, $\mu = (0.5, 5.5)$, $\sigma^2 = (0.25, 0.25)$: $\{0, 1\}$ and $\{5, 6\}$ each form a cluster with within-cluster variance $0.25$, as intuition suggests.

### The relation to K-Means

EM for GMMs is the "soft" version of K-Means. K-Means minimizes $J = \sum_n \sum_k r_{nk} \| x_n - \mu_k \|^2$ with hard assignments $r_{nk} \in \{0, 1\}$; the objective is likewise non-convex and likewise optimized by alternation: the "E step" fixes $\mu_k$ and assigns $r_{nk} = \mathbb{1}[k = \arg\min_j \| x_n - \mu_j \|^2]$; the "M step" fixes $r$ and solves $\partial J / \partial \mu_k = 2 \sum_n r_{nk} (x_n - \mu_k) = 0$, giving $\mu_k = \frac{\sum_n r_{nk} x_n}{\sum_n r_{nk}}$. Each round decreases $J$, so the algorithm converges (not necessarily to a global optimum). EM for GMMs replaces the 0/1 hard responsibilities by posterior soft responsibilities in $[0, 1]$ — "soft assignment".

## Properties and variants of EM

**Pros** (from the official notes): no learning rate or step size; the E and M steps usually have closed-form solutions; parameter constraints are enforced automatically (e.g. $\sum_k \pi_k = 1$; discrete and continuous subproblems separate); very fast in low dimensions; and each iteration is guaranteed not to decrease the likelihood.

**Cons**: it can get stuck in local optima — even when both subproblems are convex, alternation need not reach a global optimum; near convergence it can be slower than conjugate gradient (each round solves both subproblems from scratch rather than refining the previous solution); the E step's inference can itself be expensive; and it remains an ML / MAP method at heart. **Variants**: **partially hidden variables** — some samples carry labels, some do not; the E step fills only the missing ones and the M step optimizes complete data plus expected data; **sparse EM** — samples whose responsibilities are approximately zero stop being recomputed, with an "active set" refreshed occasionally; **generalized (incomplete) EM** — when the exact M step is intractable, take an inexact M step that merely improves (e.g. a gradient step); monotonicity still holds. EM for HMMs is the Baum-Welch algorithm (the E step runs forward-backward), covered on the next page; mixture-of-experts applies the same recipe to a conditional model $p(y \mid x)$.

## Summary

- Learning splits along two orthogonal axes: **structure / parameters** and **fully / partially observed**; estimation principles include MLE, Bayesian, maximum conditional likelihood, maximum margin, maximum entropy; learning uses inference as a subroutine.
- Fully observed BN + global / local parameter independence $\Rightarrow$ the log-likelihood decomposes per CPD $\Rightarrow$ each CPD maximizes independently; the multinomial CPD's MLE is the normalized count (Lagrangian derivation); supervised MLE for HMMs is the same — but unseen patterns get zero probability, an "infinitely wrong" answer that calls for smoothing.
- Exponential family: $p = h \exp\{\eta^T T(x) - A(\eta)\}$; MLE = moment matching of sufficient statistics; the Neyman factorization gives sufficiency — data beyond the statistics can be discarded, and EM needs only expected sufficient statistics.
- Dirichlet conjugate prior: posterior $\mathrm{Dir}(\alpha + \mathbf{n})$, posterior mean $(n_k + \alpha_k)/(N + |\alpha|)$; pseudocounts = smoothing = Bayesian estimation with a prior of matching strength.
- Partial observation: $\log \sum_z$ couples all the parameters — no decomposition, no closed form, multimodal; learning becomes substantially harder.
- EM: the E step computes the latent posterior / expected sufficient statistics, the M step updates as the fully observed MLE would; the free energy $F(q, \theta) = \langle \ell_c \rangle_q + H_q$ lower-bounds the likelihood, the E step pulls it tight, the M step climbs it — coordinate ascent, monotone non-decreasing likelihood per round.
- GMM: E-step responsibilities $\tau$, M-step weighted updates $\pi_k = N_k/N$, $\mu_k$, $\Sigma_k$; isomorphic to the fully observed MLE (hard counts replaced by soft ones); K-Means is its hard-assignment limit.

## Further reading

- Jordan, An Introduction to Probabilistic Graphical Models, Chapter 11: latent-variable learning and EM (assigned by the official notes).
- Koller & Friedman, Probabilistic Graphical Models, Sections 19.1–19.4: learning with partial observation and EM.
- Borman, The EM Algorithm (a short tutorial); Neal & Hinton, A View of the EM Algorithm: EM variants and the $F$-function perspective.
- In-site Assignment 3, "HMM forward-backward, Viterbi, and EM for Gaussian mixtures": turn this page's EM into runnable code.
