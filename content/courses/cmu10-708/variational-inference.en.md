# Variational Inference: The ELBO and Mean Field

> This page follows the official CMU 10-708 lecture notes (Spring 2019, Lecture 11, Kalman Filtering and Topic Models, and Lecture 12, Theory of Variational Inference: Marginal Polytope, Inner and Outer Approximation, © the CMU 10-708 course staff and SAILING Lab). The Chinese translation was machine-assisted and human-revised; technical terms, formulas, and code correspond block by block, and the English original is authoritative. This unofficial translation is for internal, non-commercial study only.
## Why approximate inference

The exact inference algorithms of the previous lectures — variable elimination and belief propagation on trees — scale exponentially in the size of the largest elimination clique; finding the optimal elimination order is itself NP-hard, so exact inference is in general NP-hard. Reality is worse: the official notes give a vivid bad case — converting a $100 \times 100$ 2-D Ising grid into a junction tree has treewidth $100$ and produces a clique table with $2^{100}$ entries (in general, an $N \times N$ grid scales as $2^N$). The treewidth is the watershed between solvable and unsolvable.

Even friendly graph structure collapses once latent variables multiply. The official notes use the topic model as motivation: to compress a million documents into a low-dimensional vector of topic strengths, represent each document as a bag of words, and assume the following generative story — "first draw each topic's word distribution $\beta$ and each document's topic proportions $\theta$ from Dirichlet priors, then for every word draw a topic indicator $z$ and the word $w$ from that topic". Writing the joint is easy (factorize along the graph):
$$p(\beta, \theta, z, w) = \prod_{k=1}^{K} p(\beta_k \mid \eta) \prod_{d=1}^{D} p(\theta_d \mid \alpha) \prod_{n=1}^{N} p(z_{d_n} \mid \theta_d)\, p(w_{d_n} \mid z_{d_n}, \beta)$$

But answering the posterior query $p(\beta, \theta, z \mid w)$ requires summing out all possible topic indicators — each word has $K$ choices, a document has $N$ words, the corpus has $D$ documents, and the number of configurations grows super-exponentially; exact inference is hopeless. The notes also set down a methodological rule: fix the task and the data representation first, then the model, the inference scheme, and the learning procedure — do not pick a favorite model and go hunting for a task.

There are two main lines of escape: variational inference turns "computing the posterior" into "optimizing a lower bound over a tractable family"; Markov chain Monte Carlo (MCMC) turns "computing expectations" into "sampling". This page covers the former; sampling and MCMC come in the next lecture.
## Inference as optimization: the variational worldview

"Variational" is the umbrella term for writing the quantity of interest as the solution of an optimization problem. The official notes offer two familiar faces: the Courant-Fischer theorem writes the largest eigenvalue as $\lambda_{\max}(A) = \max_{\|x\|_2 = 1} x^{\top} A x$; solving the linear system $Ax = b$ is equivalent to minimizing the quadratic $\frac{1}{2} x^{\top} A x - b^{\top} x$ (for large systems, solve this optimization with conjugate gradients instead of inverting $A$ explicitly).

On graphical models the slogan becomes: rather than "compute" the partition function, marginals, and posteriors, rewrite inference as "maximize a functional over a family of distributions". The object being optimized shifts from parameters to the distribution itself — this is the stage of the present page: approximate inference = finding, inside a tractable family, the $q$ closest to the true posterior. Unlike exact recursions limited to low-treewidth discrete graphs or conjugate families (such as linear-Gaussian chains), this page handles general graphical models and approximate answers.
## Jensen's inequality

For a concave function $f$ and a random variable $X$: $f(\mathbb{E}[X]) \ge \mathbb{E}[f(X)]$; taking $f = \log$ gives the form this page needs:
$$\log \mathbb{E}[X] \;\ge\; \mathbb{E}[\log X]$$

A one-line proof: the graph of a concave function lies above every chord and below every tangent line ($f(x) \le f(x_0) + f'(x_0)(x - x_0)$; setting $x_0 = \mathbb{E}[X]$ and taking expectations gives $\mathbb{E}[f(X)] \le f(\mathbb{E}[X])$), with equality if and only if $X$ is almost surely constant. On this page the expectation is taken over the ratio $p(x, z)/q(z)$ with weights $q(z)$ — Jensen immediately yields a lower bound on the log-likelihood, which is where the ELBO comes from; and the equality condition "$X$ constant" corresponds exactly to the moment when "$q$ equals the true posterior", tying the tightness of the bound to the quality of posterior approximation.
## The ELBO: a lower bound and the KL decomposition

Suppose the posterior of the latent variables $z$ is intractable and the observation is $x$. Pick any tractable distribution $q(z)$ with the same support, and rewrite $\log p(x)$ with $q$ inserted into the integral:
$$\log p(x) = \log \int q(z)\, \frac{p(x, z)}{q(z)}\, dz \;\ge\; \int q(z) \log \frac{p(x, z)}{q(z)}\, dz \;=:\; \mathcal{L}(\theta, \phi;\, x)$$

The right-hand side is defined as the evidence lower bound (ELBO) — the "evidence" is the observed $x$. One more algebraic step makes the gap explicit, giving the most important decomposition of this page: $\log p(x)$ equals the ELBO plus a KL divergence:
$$\log p(x) = \mathcal{L}(\theta, \phi;\, x) + \mathrm{KL}\big(q(z)\,\big\|\,p(z \mid x)\big)$$

Full derivation: split the ELBO into two terms, then use $\log p(x, z) = \log p(z \mid x) + \log p(x)$:
$$\mathcal{L} = \mathbb{E}_q[\log p(x, z)] - \mathbb{E}_q[\log q(z)] = \log p(x) - \mathrm{KL}\big(q(z)\,\big\|\,p(z \mid x)\big)$$

Rearranging gives the identity above. Three readings: first, the ELBO is a lower bound on $\log p(x)$, and the KL term is the gap, always non-negative; second, with $\theta$ fixed, maximizing the ELBO over $q$ is equivalent to minimizing $\mathrm{KL}(q \,\|\, p(z \mid x))$ — when $q$ is exactly the true posterior the KL vanishes and the bound is tight; third, in another notation, the negative ELBO is also called the free energy $F(\theta, \phi) = -\log p(x) + \mathrm{KL}(q \,\|\, p(z \mid x))$, so maximizing $\mathcal{L}$ and minimizing $F$ are the same thing — the official notes' relation $\mathcal{L} = -F$ says precisely this.
## The mean-field family: full factorization

The optimization must be confined to a tractable family. The workhorse is the mean-field family — fully factorized:
$$q(z) = \prod_{i=1}^{M} q_i(z_i)$$

The official notes write it in the topic-model setting as $Q(\beta, \theta, z) = \prod_k Q(\beta_k) \prod_d Q(\theta_d) \prod_n Q(z_{d_n})$: every latent variable gets its own factor. The gain: any marginal query reads off a single factor directly — sums pass through the product, the other factors integrate to 1 automatically, and marginalization no longer requires integration; the notes stress that this is even handier than the Bayesian-network style factorization into conditionals. The price: the true posterior is almost never in the family, and $q$ can never reproduce correlations among variables — the approximation error is irreducible; tractability is bought with accuracy.
## Coordinate ascent: the optimal update and the full procedure

The standard way to maximize the ELBO inside the mean-field family is coordinate ascent: update one factor at a time with the rest frozen. Isolating the terms of the ELBO that involve $q_i$ — the terms of $\log p(x, z)$ touching $z_i$, averaged under $q_{-i}$, plus the entropy of $q_i$ — everything else is constant:
$$\mathcal{L} = \mathbb{E}_{q_i}\Big[\, \mathbb{E}_{q_{-i}}\big[\log p(x, z)\big] \,\Big] + H(q_i) + \text{const}$$

Taking the functional derivative with respect to $q_i$ (with a normalization Lagrange multiplier) and setting it to zero gives the optimal coordinate update:
$$q_i^{*}(z_i) \;\propto\; \exp\Big( \mathbb{E}_{q_{-i}}\big[\log p(x, z)\big] \Big)$$

Reading: average every factor of $\log p$ that touches $z_i$ under "the current beliefs about the other variables", then exponentiate and normalize. When $p$ is in an exponential family, the updated $q_i$ stays in the same family — that is exactly what conjugacy buys. The full coordinate-ascent mean-field VI procedure:
- initialize all factors (e.g., uniform, or with random perturbations to avoid symmetric saddles);
- loop: in a fixed or random order, update each $q_i$ by the formula above, holding the other factors fixed;
- evaluate the ELBO each round to monitor progress; stop when the change falls below tolerance, and return $q$ and the ELBO.

One warning to remember: the mean-field constraint crushes the feasible set into a non-convex subset of the marginal polytope, and the objective is non-convex — coordinate ascent converges only to a local optimum and is sensitive to initialization (the official lecture's conclusion: for finite state spaces, mean-field optimization is always non-convex). The notes give the geometry on a 2-node Ising model: the mean-field feasible set $\mathcal{M}_F(G) = \{\tau : \tau_{12} = \tau_1 \tau_2\}$ cut along the diagonal is a paraboloid, strictly contained in the marginal polytope and non-convex.

Worked example (2-node Ising; every number below computed in Python): $p(z_1, z_2) \propto \exp(0.2 z_1 + 0.5 z_2 + 0.8 z_1 z_2)$, $z_i \in \{0, 1\}$. The mean-field $q = q_1 q_2$ has only two degrees of freedom $m_i = q_i(z_i = 1)$, and the coordinate updates are $m_1 \leftarrow \sigma(0.2 + 0.8 m_2)$ and $m_2 \leftarrow \sigma(0.5 + 0.8 m_1)$ ($\sigma$ is the logistic function), starting from $m_1 = m_2 = 0.5$ (here the ELBO lower-bounds $\log Z$):
| Iteration | $m_1$ | $m_2$ | ELBO |
| --- | --- | --- | --- |
| 0 | 0.5000 | 0.5000 | 1.9363 |
| 1 | 0.6457 | 0.7343 | 2.1046 |
| 2 | 0.6873 | 0.7407 | 2.1086 |
| 3 | 0.6884 | 0.7409 | 2.1086 |
| 4 | 0.6884 | 0.7409 | 2.1086 |

Against the exact values: $Z = 8.3518$, $\log Z = 2.1225$, exact marginals $P(z_1 = 1) = 0.6829$ and $P(z_2 = 1) = 0.7340$. Mean field converges within four rounds to $m_1 = 0.6884$, $m_2 = 0.7409$, with KL gap $= \log Z - \mathcal{L} = 0.0138 > 0$ — the bound never quite reaches the log partition function. Two details deserve a closer look: mean field pushes both marginals slightly past the truth ($0.6884 > 0.6829$ and $0.7409 > 0.7340$), while the joint $q(1, 1) = m_1 m_2 = 0.5101$ falls below the exact $P(1, 1) = 0.5366$ — $q$ cannot express the positive correlation between $z_1$ and $z_2$ and compensates by pushing the marginals to the extremes, which is precisely the concrete shape of the "irreducible error".
## The EM connection: the E step is variational inference on the latents

The EM of Lecture 5 is exactly one application of Jensen to the complete-data log-likelihood: $\log p(x \mid \theta) \ge \mathbb{E}_q[\log p(x, z \mid \theta)] - \mathbb{E}_q[\log q(z)] = \mathcal{L}$. The E step sets $q(z) = p(z \mid x, \theta)$: this step is in essence variational inference "over the family of all distributions", at which point the KL term is zero and the bound is tight; the M step holds $q$ fixed and maximizes the ELBO over $\theta$. EM can thus be read as alternating "(exact) inference over $q$" with "optimization over $\theta$".

When the E step is intractable, replacing the exact posterior by a mean-field approximation yields variational EM: the E step runs coordinate-ascent VI, the KL is no longer zero but is minimized within the family; the M step proceeds as usual with expected sufficient statistics. HMM Baum-Welch is the lucky case of "an exact E step" (forward-backward gives exact $\gamma$); the variational EM of LDA is the textbook case of "E step must be approximated". The monotonicity of EM — the likelihood never decreases per round — is a direct corollary of VI monotonicity: every step raises the same lower bound.
## Loopy belief propagation and the Bethe approximation

Belief propagation is exact on trees, with exactly two messages per edge. Running the same update rule directly on a graph with cycles gives loopy belief propagation: there is no longer a "collect-then-send" schedule, and messages iterate until they settle:
$$M_{i \to j}(x_j) \;\propto\; \sum_{x_i} \psi_{ij}(x_i, x_j)\, \psi_i(x_i) \prod_{k \in N(i) \setminus j} M_{k \to i}(x_i)$$

The empirical facts recorded in the official notes: most of the time it converges, with approximate marginals close to the brute-force truth; sometimes it oscillates among several answers and fails to converge. Why does this "use beyond spec" mostly work? The Bethe approximation gives the theoretical answer. The variational principle writes the log partition function exactly as "energy minus the entropy dual":
$$A(\theta) = \sup_{\mu \in \mathcal{M}} \big\{ \theta^{\top} \mu - A^{*}(\mu) \big\}$$

Two parts of it are hard: the feasible set — the marginal polytope $\mathcal{M}$ — is hard to characterize, and the $-A^{*}(\mu)$ in the objective (negative entropy) has no explicit form. The Bethe approximation substitutes for each: the feasible set is replaced by the locally consistent pseudo-marginals $\mathbb{L}(G)$ (the two coincide on trees; in general $\mathcal{M} \subset \mathbb{L}(G)$); the entropy is replaced by its tree-shaped explicit form — the sum of node entropies minus the sum of edge mutual informations:
$$H_{\text{Bethe}}(\tau) = \sum_{s \in V} H_s(\tau_s) - \sum_{(s,t) \in E} I_{st}(\tau_{st})$$

The Lagrange stationarity conditions of minimizing the Bethe free energy, after the change of variables $\lambda = \log(\text{messages})$, turn out to be exactly the BP equations — the fixed points of loopy BP are precisely the stationary points of the Bethe variational problem. The costs are threefold: the entropy is only tree-shaped, the feasible set is a non-convex outer bound, so BP is not guaranteed to converge, convergence need not be globally optimal, and $A_{\text{Bethe}}$ is not guaranteed to lower-bound $A$. Empirically it is often fast and accurate.

The official lecture's global picture: mean field = non-convex inner bound + exact entropy form; belief propagation/Bethe = polyhedral outer bound + non-convex Bethe entropy approximation; Kikuchi and its variants = tighter outer bounds and better entropy approximations. Inner and outer are the two approximation directions of the same variational principle.
## Stochastic variational inference

The ELBO is additive over data points: $\mathcal{L} = \sum_{n=1}^{N} \mathcal{L}_n$. Full-data coordinate ascent must scan all $N$ points every round — unbearable at scale. Stochastic variational inference (SVI) replaces the full-data expectation with an unbiased sampled estimate: each round draws a mini-batch (or even a single data point), forms an unbiased estimate of the ELBO gradient from the subsample (for exponential-family conjugate models this can be written as a natural gradient on natural parameters), and climbs the noisy direction with Robbins-Monro decreasing steps $\rho_t$ ($\sum_t \rho_t = \infty$, $\sum_t \rho_t^2 < \infty$) — the conditions guarantee convergence to a (local) optimum, at the price of noisy trajectories.

Positioning and outlook: variational inference supplies the "inference as optimization, via a lower bound" lens, and SVI scales this optimization to massive and streaming data (the course-designated Wainwright & Jordan survey is its theoretical base); one step further, replacing $q(z;\, \phi(x))$ by a network that takes $x$ as input — amortizing the inference — yields the VAE of Lecture 9. The mean-field ELBO derivation in in-site Assignment 4 is the paper rehearsal of this pipeline.
## Summary

The takeaways of this lecture:
- Exact inference is capped by treewidth and latent-variable counts (the topic-model configuration space is super-exponential); approximate inference is the practical route: variational methods optimize, MCMC samples.
- Variational = writing the quantity of interest as the solution of an optimization problem; inference is recast as "maximize a functional over a family of distributions".
- Jensen's inequality ($\log \mathbb{E}[X] \ge \mathbb{E}[\log X]$, equality iff $X$ is constant) yields a lower bound on $\log p(x)$.
- ELBO decomposition: $\log p(x) = \mathcal{L} + \mathrm{KL}(q \,\|\, p(z \mid x))$; optimizing $q$ shrinks the KL; the bound is tight when $q$ is the true posterior; $\mathcal{L} = -F$ (free energy).
- Mean field $q = \prod_i q_i$: marginal queries need no integration, at the cost of severed correlations and irreducible error.
- Coordinate update $q_i \propto \exp(\mathbb{E}_{q_{-i}}[\log p])$, iterating factor by factor with monotonically rising ELBO; non-convex, local optimum only. Worked example: the 2-node Ising model converges to $m = (0.6884, 0.7409)$ with gap $0.0138$.
- The E step of EM is (exact) variational inference on the latents; an intractable E step with mean field gives variational EM; EM monotonicity is a corollary of VI monotonicity.
- Loopy BP = minimizing the Bethe free energy over the non-convex outer bound $\mathbb{L}(G)$, with fixed points equal to stationary points; mean field is the inner-bound direction, BP the outer-bound direction.
- SVI scales VI to massive data with mini-batch unbiased gradients and Robbins-Monro steps, and is the direct forerunner of amortized inference in VAEs.
## Further reading

- Wainwright & Jordan: [Graphical Models, Exponential Families, and Variational Inference](https://people.eecs.berkeley.edu/~wainwrig/Papers/WaiJor08_FTML.pdf) (the course-designated survey; Secs. 3-4 are the origin of this page's variational principle and the two approximations).
- Blei, Ng & Jordan: [Latent Dirichlet Allocation](https://www.cs.columbia.edu/~blei/papers/bleiNG2003.pdf) (the original paper on topic models and variational EM, cited throughout the official notes).
- Yedidia, Freeman & Weiss: [Understanding Belief Propagation and Its Generalizations](https://www.merl.com/publications/docs/TR2001-22.pdf) (Bethe approximation and Kikuchi clustering, designated in the official notes).
- Hoffman, Blei, Wang & Paisley: [Stochastic Variational Inference](https://www.cs.columbia.edu/~blei/papers/HoffmanBleiWangPaisley2013-JMLR.pdf) (the original SVI paper, JMLR 2013).
- Official scribe notes: [Lecture 11](https://sailinglab.github.io/pgm-spring-2019/notes/lecture-11/) and [Lecture 12](https://sailinglab.github.io/pgm-spring-2019/notes/lecture-12/) (in English).
