# Sampling and Markov Chain Monte Carlo

> This page follows the official CMU 10-708 lecture notes (Spring 2019, Lecture 13, Approximate Inference: Monte Carlo and Sequential Monte Carlo Methods, and Lecture 14, Approximate Inference: Markov Chain Monte Carlo, © the CMU 10-708 course staff and SAILING Lab, for study only). The Chinese translation was machine-assisted and human-revised; technical terms, formulas, and code correspond to the original paragraph by paragraph, and the English original is authoritative. This unofficial translation is for internal, non-commercial study only.

## Why sample: integrals, expectations, and the normalization constant

Variational inference recasts inference as an optimization problem; this lecture changes gears to stochastic simulation. Many inference tasks care about quantities that in essence sum over the configurations of the true distribution: the marginal $P(x)$, the partition function $A(\theta)$, or the expectation of an arbitrary function

$$
\mathbb{E}_p[f(x)] = \int f(x)\,p(x)\,dx
$$

Such quantities often have no closed form, or the integral is intractable. If we can draw samples from $p(x)$, we can replace the distribution by $N$ samples and turn the integral into arithmetic:

$$
\mathbb{E}_p[f(x)] \approx \frac{1}{N}\sum_{n=1}^{N} f\!\left(x^{(n)}\right)
$$

This is the spirit of Monte Carlo methods: a sample-based representation of a complex distribution, used to compute the marginals and expectations we care about. Two pieces of good news: the approximations are asymptotically exact (they approach the true $\mathbb{E}[f(x)]$ as $N \to \infty$) and they are flexible for any distribution. It is especially friendly to graphical models: an undirected joint is known only up to the partition function $Z$ ($p(x) = \frac{1}{Z}\prod_c \psi_c(x_c)$), while most sampling methods need only the unnormalized density, so $Z$ can be dodged throughout. The official notes group the challenges into three:

- How exactly do we draw samples from complex distributions?
- Not all samples are equally useful — how do we characterize and exploit their "importance"?
- How do we know we have drawn enough samples?

## The Monte Carlo estimator and its variance

Let $x^{(1)}, \dots, x^{(N)}$ be i.i.d. draws from $p(x)$. The Monte Carlo estimator is the sample mean; it is unbiased ($\mathbb{E}[\hat{\mu}_N] = \mathbb{E}_p[f]$) and its variance decays in the sample size:

$$
\hat{\mu}_N = \frac{1}{N}\sum_{n=1}^{N} f\!\left(x^{(n)}\right), \qquad \mathrm{Var}\!\left(\hat{\mu}_N\right) = \frac{\mathrm{Var}_p[f(x)]}{N}
$$

By the central limit theorem the error shrinks like $\sigma/\sqrt{N}$, and the rate itself does not degrade with dimension (dimension enters only through $\mathrm{Var}_p[f]$). A worked example (every number on this page was computed in Python): estimate $\mathbb{E}[e^X]$ with $X \sim \mathcal{N}(0, 1)$; the true value is $e^{1/2} = 1.6487$, the variance is $\mathrm{Var}(e^X) = (e - 1)\,e \approx 4.6708$, standard deviation about $2.1612$. With $N = 10^6$ the standard error is about $2.1612/1000 = 0.00216$; one fixed-seed simulation gave 1.6504, inside the 95% interval $1.6487 \pm 0.0042$. Each extra digit of accuracy costs a hundredfold more samples — the price list motivating the variance reduction to come.

## Sampling from known distributions: topological order and the inverse CDF

If the joint is explicitly generative — a Bayesian network comes with a generative process — the naive approach is direct sampling: traverse the network in topological order, filling in each node from its CPD and the sampled values of its parents. Repeated many times, frequency counts answer any inference task (conditionals: keep only the samples that hit the conditioning event, then count within them).

How the single step "draw one sample from a CPD" is implemented is standard background from probability: the inverse CDF method (inverse transform sampling). Draw $u \sim \mathrm{Uniform}(0, 1)$; then $x = F^{-1}(u)$ follows the distribution whose CDF is $F$. Continuous example: the exponential $\mathrm{Exp}(\lambda)$ has CDF $F(x) = 1 - e^{-\lambda x}$, so $x = -\ln(1 - u)/\lambda$; with $\lambda = 1.5$ and $u = 0.4$, $x \approx 0.3406$. Discrete example: for the target $\Pr = (0.2, 0.5, 0.3)$, cut $[0, 1)$ by cumulative mass into three segments ($[0, 0.2]$, $(0.2, 0.7]$, $(0.7, 1]$); $u = 0.55$ falls in the second segment (state 2), $u = 0.85$ in the third (state 3). BN CPDs are mostly discrete tables or standard distributions, so per-node inverse CDF samples the whole net.

The pitfall of direct sampling (per the official notes): in large models, rare events demand an astronomical number of samples and the estimates are easily biased; in the worst case a rare event is never drawn, falsely looks impossible, and conditioning on it fails outright. Any conditional query forces us to store an exceedingly large number of samples — the burden the following sections try to dodge.

## Rejection sampling

When the target $p(x)$ is hard to sample directly, the first fix is to pick an easy proposal and throw bad draws away. The apparatus needs four ingredients (per the official notes):

- The target distribution $p(x)$: hard to sample from;
- The unnormalized density $\tilde{p}(x)$: equal to $p(x)$ up to the constant ($p(x) = \tilde{p}(x)/Z$) and easy to evaluate — evaluating $\tilde{p}$ alone does not make $p$ amenable to sampling;
- The proposal distribution $q(x)$: easy to sample from (uniform, normal, and so on);
- A constant $k$ such that $k\,q(x) \ge \tilde{p}(x)$ everywhere: the comparison function.

The procedure runs three steps:

1. Sample $x_0$ from $q(x)$;
2. Sample $u_0$ uniformly from $[0,\, k\,q(x_0)]$;
3. Reject the sample if $u_0 > \tilde{p}(x_0)$, and keep it otherwise.

Steps 2 and 3 together accept $x_0$ with probability $\frac{\tilde{p}(x_0)}{k\,q(x_0)}$; geometrically, sample points uniformly in the area under the $k\,q(x)$ curve and discard everything above $\tilde{p}$. Correctness: the procedure selects a particular $x$ with density proportional to $q(x)\cdot\frac{\tilde{p}(x)}{k\,q(x)}$, so after normalizing

$$
p_s(x) = \frac{q(x)\,\frac{\tilde{p}(x)}{k\,q(x)}}{\int q(x)\,\frac{\tilde{p}(x)}{k\,q(x)}\,dx} = \frac{\tilde{p}(x)}{\int \tilde{p}(x)\,dx} = p(x)
$$

The normalization constant $Z$ cancels between numerator and denominator — rejection sampling needs only the unnormalized density. The pitfall is the proposal: if $q$ differs greatly from $p$, even the optimal $k$ leaves a huge rejection region; the volume effect explodes in high dimensions. The official example: same-mean $d$-dimensional Gaussians $P \sim \mathcal{N}(\mu, \sigma_p^2 I)$ and $Q \sim \mathcal{N}(\mu, \sigma_q^2 I)$; the density ratio peaks at the origin, the optimal $k = (\sigma_q/\sigma_p)^d$, and the acceptance rate is $1/k = (\sigma_p/\sigma_q)^d$. With $d = 1000$ and $\sigma_q$ merely $1\%$ larger than $\sigma_p$: acceptance $= (1/1.01)^{1000} \approx 4.8\times 10^{-5} \approx 1/21000$ — the notes round it to about $1/20000$: in a thousand dimensions the probability mass of two "nearly identical" distributions barely intersects. The formula re-checks by simulation at $d = 5$, $\sigma_q/\sigma_p = 1.5$ (theory 0.1317, measured 0.1321). One remedy is adaptive rejection sampling: an envelope of piecewise functions instead of a single $q$, at a cost in complexity.

## Importance sampling

Change the idea: instead of discarding samples, weight them. Setup: $p(x)$ is hard to sample but easy to evaluate; $q(x)$ is easy to sample and dominates $p$ (wherever $p(x) > 0$ we have $q(x) > 0$); and we want $\langle f(x) \rangle = \mathbb{E}_p[f(x)]$.

The unnormalized version:

1. Draw $M$ samples $x^{(m)}$ from $q(x)$;
2. Compute the weights (likelihood ratios) $w^{(m)} = \frac{p(x^{(m)})}{q(x^{(m)})}$;
3. Estimate $\langle f(x) \rangle = \frac{1}{M}\sum_m f(x^{(m)})\,w^{(m)}$.

The weights are likelihood ratios that need not sum to one — hence "unnormalized." Correctness (the third step turns the integral into an expectation under $q$, with samples indeed drawn from $q$):

$$
\langle f(x) \rangle = \int f(x)\,p(x)\,dx = \int f(x)\,\frac{p(x)}{q(x)}\,q(x)\,dx \approx \frac{1}{M}\sum_m f\!\left(x^{(m)}\right)\,\frac{p(x^{(m)})}{q(x^{(m)})} = \frac{1}{M}\sum_m f\!\left(x^{(m)}\right)\,w^{(m)}
$$

The estimator is unbiased; this is not the same as "having sampled from the target" — only the expectation comes out right. More often we only know $p$ up to a constant: $\tilde{p}(x) = \alpha\,p(x)$, the typical case being a conditional — we can evaluate the joint $P(x, e)$ but not the evidence $P(e)$. The normalized version:

1. Draw $M$ samples $x^{(m)}$ from $q(x)$;
2. Compute the ratios $r^{(m)} = \frac{\tilde{p}(x^{(m)})}{q(x^{(m)})}$;
3. Estimate $\langle f(x) \rangle = \frac{\sum_m f(x^{(m)})\,r^{(m)}}{\sum_m r^{(m)}}$.

Correctness starts from an expectation identity (the key step in the notes): $\langle r(x) \rangle_q = \int \frac{\tilde{p}(x)}{q(x)}\,q(x)\,dx = \int \tilde{p}(x)\,dx = \alpha$; then approximate numerator and denominator with the same batch of samples:

$$
\langle f(x) \rangle = \frac{1}{\alpha}\int f(x)\,\frac{\tilde{p}(x)}{q(x)}\,q(x)\,dx = \frac{\int f(x)\,r(x)\,q(x)\,dx}{\int r(x)\,q(x)\,dx} \approx \frac{\sum_m f(x^{(m)})\,r^{(m)}}{\sum_m r^{(m)}} = \sum_m f\!\left(x^{(m)}\right)\,w^{(m)}
$$

The normalized weights $w^{(m)} = r^{(m)} / \sum_m r^{(m)}$ sum to one. The takeaway: the target's normalization constant is never needed. Worked example (computed in Python): three states $\{1, 2, 3\}$ with $\tilde{p} = (1, 2, 3)$ and a uniform $q$. Then $r = (3, 6, 9)$, $\sum r = 18$, the weights are $w = (1/6,\, 1/3,\, 1/2)$, and the estimate is $\mathbb{E}_p[X] = 1\cdot\frac{1}{6} + 2\cdot\frac{1}{3} + 3\cdot\frac{1}{2} = \frac{7}{3} \approx 2.3333$, matching the truth $\frac{14}{6}$. The identity also checks out: $\langle r \rangle_q = \frac{3 + 6 + 9}{3} = 6 = \int \tilde{p} = \alpha$.

The trade-off (per the official notes): on finite samples the unnormalized version is an unbiased estimator of the true expectation while the normalized one is biased, but the normalized version usually has lower variance in practice (self-normalization also absorbs the error in $\alpha$). The pitfall is again the proposal: if the tails of $q$ are thinner than those of $p$, the high-probability region of $p$ may never be sampled at all and the weight structure is silently wrong; worse, the estimate can look converged — a mean computed entirely from low-importance samples can still look stable, and the stopping rule is fooled. Two fixes: heavy-tailed proposals (wasting many low-importance draws), or weighted re-sampling.

Weighted re-sampling cashes the importance weights directly into the next generation of samples:

1. Draw $N$ samples $X_1, \dots, X_N$ from $q$;
2. Form weights $w^{(m)} = \frac{r^{(m)}}{\sum_m r^{(m)}}$;
3. Sub-sample $N'$ draws from $\{X_1, \dots, X_N\}$ with probabilities $\{w_1, \dots, w_N\}$ (usually $N' \gg N$).

The effect: high-importance samples are amplified and low-importance ones diluted — this is precisely the engine inside the particle filter of the next section.

## Sequential Monte Carlo and particle filters

In a state-space model (SSM) we want online samples from the posterior $p(X_t \mid Y_{1:t})$. The Kalman filter is demanding in high dimensions or with non-Gaussian transitions, so we instead represent the posterior by chained weighted samples — sequential Monte Carlo (SMC), whose flagship algorithm is the particle filter. The recursion starts from one Bayesian step:

$$
p(X_t \mid Y_{1:t}) = \frac{p(X_t \mid Y_{1:t-1})\,p(Y_t \mid X_t)}{\int p(X_t \mid Y_{1:t-1})\,p(Y_t \mid X_t)\,dX_t}
$$

Treat the previous weighted samples as the proposal: they approximate $p(X_t \mid Y_{1:t-1})$, so the new weights only need refreshing by the observation likelihood, then normalizing:

$$
w_t^{(m)} = \frac{p(Y_t \mid X_t^{(m)})}{\sum_{m=1}^M p(Y_t \mid X_t^{(m)})}
$$

The posterior $p(X_t \mid Y_{1:t})$ is thereby represented as "$M$ samples plus weights $w_t^{(m)}$ summing to one." Advancing one step splits into two halves. Time update: decompose the prediction into the transition times the old posterior, then substitute the sample representation:

$$
p(X_{t+1} \mid Y_{1:t}) = \int p(X_{t+1} \mid X_t)\,p(X_t \mid Y_{1:t})\,dX_t \approx \sum_m w_t^{(m)}\,p(X_{t+1} \mid X_t^{(m)})
$$

The right-hand side is a mixture: pick a component $m$ with probability $w^{(m)}$, then draw one sample from $p(X_{t+1} \mid X_t^{(m)})$ — a weighted re-sampling in disguise. Measurement update: with the new observation $Y_{t+1}$, repeat the Bayesian step and refresh the weights by the observation likelihood. Alternating the two updates marches down the chain, letting particle filters sample from complicated distributions such as SSMs.

The notes close with a variance-reduction trick, Rao-Blackwellised sampling: if $X_p$ must be sampled while the conditional expectation of $X_d$ given $X_p$ is analytically computable, sample only $X_p$ and integrate out $X_d$ exactly:

$$
\mathbb{E}_{p(X \mid e)}[f(X)] = \int p(x_p \mid e)\,\mathbb{E}_{p(X_d \mid x_p, e)}[f(x_p, x_d)]\,dx_p \approx \frac{1}{M}\sum_m \mathbb{E}_{p(X_d \mid x_p^{(m)}, e)}\!\left[f\!\left(x_p^{(m)}, x_d\right)\right]
$$

where $x_p^{(m)} \sim p(x_p \mid e)$. By the total-variance decomposition (the second term non-negative), the conditional-expectation estimator has no more variance than the raw one — what is integrated out analytically no longer contributes sampling noise.

## Markov chains and detailed balance

Looking back at the failures: direct sampling misses rare events in high dimensions, and MRFs cannot be sampled without $Z$; rejection and importance sampling break when $q$ differs from $p$, yet building a $q$ similar to $p$ requires knowing the analytic shape of $p$ — and if we knew that, we would hardly need to sample. The notes' intuition: replace the fixed proposal $Q(x')$ by an adaptive one $Q(x' \mid x)$ — the starting point of Markov chain Monte Carlo (MCMC).

A Markov chain is a sequence of random variables $x^{(1)}, x^{(2)}, \dots$ satisfying the Markov property: the next state depends only on the previous one —

$$
\Pr\!\left(x^{(n)} = x \,\Big|\, x^{(1)}, \dots, x^{(n-1)}\right) = \Pr\!\left(x^{(n)} = x \,\Big|\, x^{(n-1)}\right)
$$

$\Pr(x^{(n)} = x \mid x^{(n-1)})$ is the transition kernel. We study homogeneous chains, where the kernel $T(x' \mid x)$ is fixed over time. Note that $x^{(i)}$ may be a vector: in a graphical model it is the joint value of all variables at step $t$. Analyzing chains requires new glasses: the system is not "in a state" but "has a distribution over states" $\pi^{(t)}(x)$, and the kernel transports whole distributions:

$$
\pi^{(t+1)}(x') = \sum_x \pi^{(t)}(x)\,T(x' \mid x)
$$

A stationary distribution $\pi(x)$ is one that the kernel leaves unchanged: $\pi(x') = \sum_x \pi(x)\,T(x' \mid x)$ for all $x'$ — started at $\pi$, it stays there forever. Two properties guarantee convergence to a unique stationary distribution from any start:

- Irreducible: any state can reach any other state with positive probability in finitely many steps — no unreachable islands;
- Aperiodic: any state can be returned to at any time — no cyclic structures demanding an even number of steps to get home.

Together these give ergodicity: an irreducible and aperiodic chain converges to the same stationary distribution $\pi_{st}$ from any initial distribution. Every good MCMC algorithm must be ergodic — otherwise some initialization never converges. A stronger tool is reversibility: if some distribution $\pi(x)$ makes the probability flows balance pointwise

$$
\pi(x')\,T(x \mid x') = \pi(x)\,T(x' \mid x)
$$

the chain is called reversible, and the condition is known as detailed balance: the flow $x' \to x$ equals the flow $x \to x'$ everywhere. A reversible chain always has a stationary distribution; the proof just sums both sides over $x$ (as in the notes):

$$
\begin{aligned}
\pi(x')\,T(x \mid x') &= \pi(x)\,T(x' \mid x)\\
\sum_x \pi(x')\,T(x \mid x') &= \sum_x \pi(x)\,T(x' \mid x)\\
\pi(x')\,\sum_x T(x \mid x') &= \sum_x \pi(x)\,T(x' \mid x)\\
\pi(x') &= \sum_x \pi(x)\,T(x' \mid x)
\end{aligned}
$$

The last line is exactly the definition of a stationary distribution. This fixes the recipe for designing MCMC: pick a convenient proposal, then add an accept/reject mechanism so that the resulting kernel satisfies detailed balance with the target $P(x)$ stationary — the Metropolis-Hastings algorithm of the next section is the classic instantiation.

## The Metropolis-Hastings algorithm

Each round of MH takes two steps:

1. Draw a candidate $x'$ from the proposal $Q(x' \mid x)$, where $x$ is the previous sample;
2. Accept $x'$ (it becomes the new sample) with probability $A(x' \mid x)$, otherwise stay at $x$.

The acceptance probability is

$$
A(x' \mid x) = \min\!\left(1,\;\frac{P(x')\,Q(x \mid x')}{P(x)\,Q(x' \mid x)}\right)
$$

$A$ reads as a ratio of importance weights: the candidate weight $P(x')/Q(x' \mid x)$ divided by the current-state weight $P(x)/Q(x \mid x')$. The formula needs only the density ratio $P(x')/P(x)$, so the normalization constant can stay unknown — the fundamental reason MCMC is friendly to MRFs. The guarantee (per the notes): after sufficiently many draws, the samples come from the true $P(x)$.

Why it works: the candidate is drawn by $Q$ and accepted with probability $A$, so the actual probability of moving to $x'$ is $T(x' \mid x) = Q(x' \mid x)\,A(x' \mid x)$ (rejection leaves the chain in place). For detailed balance, first observe: if $A(x' \mid x) < 1$ then $\frac{P(x')\,Q(x \mid x')}{P(x)\,Q(x' \mid x)} < 1$, so its reciprocal $\frac{P(x)\,Q(x' \mid x)}{P(x')\,Q(x \mid x')} > 1$ and the reverse acceptance rate must be $A(x \mid x') = 1$; assume this case and expand the definition:

$$
P(x)\,Q(x' \mid x)\,A(x' \mid x) = P(x')\,Q(x \mid x') = P(x')\,Q(x \mid x')\,A(x \mid x')
$$

The first equality rearranges the definition of $A(x' \mid x)$; the second inserts $A(x \mid x') = 1$. With $\pi = P$ this is exactly detailed balance $\pi(x)\,T(x' \mid x) = \pi(x')\,T(x \mid x')$ — the stationary distribution of MH is the target, so the chain converges to the truth.

A two-state worked example (numbers computed in Python). Target $P(0) = 0.3$ and $P(1) = 0.7$, with the "flip to the other state" proposal: $Q(x' \mid x) = 1$ for $x' \neq x$. The two acceptance rates are

$$
A(1 \mid 0) = \min\!\left(1,\;\frac{0.7}{0.3}\right) = 1, \qquad A(0 \mid 1) = \min\!\left(1,\;\frac{0.3}{0.7}\right) = \frac{3}{7} \approx 0.4286
$$

So the kernel is $T(1 \mid 0) = 1$, $T(0 \mid 1) = 3/7$, $T(1 \mid 1) = 4/7$. Stationarity check: $\pi(0) = 0.7 \times \frac{3}{7} = 0.3$ and $\pi(1) = 0.3 + 0.7 \times \frac{4}{7} = 0.7$; detailed balance $\pi(0)\,T(1 \mid 0) = \pi(1)\,T(0 \mid 1) = 0.3$. A 200000-step simulation gave state frequencies $(0.3004,\, 0.6996)$ and an overall acceptance rate of 0.6008, matching the theoretical $0.3 + 0.3 = 0.6$. "Always accept uphill moves, run a lottery downhill" is the whole intuition of MH.

The caveat (per the notes): MH is guaranteed to converge eventually, with no guarantee of when; the head of the chain is a burn-in period whose samples are discarded, and knowing when to halt burn-in is an art (the next section gives diagnostics). The shape of $Q$ also sets the pace — too narrow barely moves, too wide gets rejected all the time.

## Gibbs sampling

Gibbs sampling is the special case of MCMC that updates one variable at a time, cycling through an order. It assumes the joint $P(\mathbf{x})$ is too complex while every full conditional $P(x_i \mid x_{-i})$ is tractable ($x_{-i}$ being everything except $x_i$). The algorithm:

1. Take the model variables $x_1, \dots, x_n$ and initialize them;
2. Pick an ordering of the variables (fixed, or random each round);
3. For each $x_i$ in the order: sample $x_i^{(t)} \sim P(x_i \mid x_{-i})$ and immediately replace the old value (subsequent conditionals see the new value);
4. Repeat until convergence.

Full conditionals do not require the whole graph — recall the Markov blanket: $P(x_i \mid x_{-i}) = P(x_i \mid \mathrm{MB}(x_i))$. In a Bayesian network the blanket of $x_i$ is its parents, its children, and its children's other parents; in a Markov random field, the direct neighbors. Conditionals look only inside the blanket — why Gibbs is efficient on graphical models.

The two-variable version (the 2-D illustration in the official notes): start from $\mathbf{x}^{(t)}$, fix $x_2^{(t)}$ and draw $x_1^{(t+1)} \sim P(x_1 \mid x_2^{(t)})$, then fix $x_1^{(t+1)}$ and draw $x_2^{(t+1)} \sim P(x_2 \mid x_1^{(t+1)})$. Numerical demo (computed in Python): take the bivariate Gaussian with standard normals and correlation $\rho = 0.8$, whose full conditional is $x_1 \mid x_2 \sim \mathcal{N}(0.8\,x_2,\; 0.36)$ (conditional variance $1 - \rho^2$). After 200000 iterations the sample variances were 1.0034 and 1.0049 with correlation 0.8005 — the stationary distribution is exactly the target.

Why Gibbs works: view it as MH whose proposal moves only the $i$-th variable, drawing its new value from the full conditional: $Q(x_i', \mathbf{x}_{-i} \mid x_i, \mathbf{x}_{-i}) = P(x_i' \mid \mathbf{x}_{-i})$. Substituting into the MH acceptance rate and factoring the joint as $P(\mathbf{x}_{-i})\,P(x_i \mid \mathbf{x}_{-i})$, the terms cancel:

$$
\begin{aligned}
A\!\left(x_i', \mathbf{x}_{-i} \mid x_i, \mathbf{x}_{-i}\right) &= \min\!\left(1,\;\frac{P(x_i', \mathbf{x}_{-i})\,P(x_i \mid \mathbf{x}_{-i})}{P(x_i, \mathbf{x}_{-i})\,P(x_i' \mid \mathbf{x}_{-i})}\right)\\
&= \min\!\left(1,\;\frac{P(x_i' \mid \mathbf{x}_{-i})\,P(\mathbf{x}_{-i})\,P(x_i \mid \mathbf{x}_{-i})}{P(x_i \mid \mathbf{x}_{-i})\,P(\mathbf{x}_{-i})\,P(x_i' \mid \mathbf{x}_{-i})}\right)\\
&= \min(1,\, 1) = 1
\end{aligned}
$$

The proposal is the full conditional itself, the acceptance rate is identically 1, and no sample is ever wasted; the cost is that high acceptance usually entails slow exploration — the official notes warn exactly that.

Collapsed Gibbs sampling first marginalizes over some variables instead of sampling them: with variables $A, B, C$, plain Gibbs draws $P(A \mid B, C)$, $P(B \mid A, C)$, and $P(C \mid A, B)$, while a collapsed sampler integrates out $B$ and draws only $P(A \mid C)$ and $P(C \mid A)$. The flagship application is topic models (LDA): marginalize the topics $\mathbf{B}$ and the topic vectors $\boldsymbol{\pi}$ first, then sample each word's topic assignment from the product of two Dirichlet-multinomial count ratios (topic-word and document-topic), running ordinary Gibbs over the positions.

## Mixing and convergence diagnostics

Choosing the proposal trades narrow against wide: narrow (low-variance) proposals are accepted but move little, so exploring $P(x)$ takes ages; wide proposals explore quickly but reject often. A good proposal keeps distant candidates accepted often enough. Rules of thumb (cited in the official notes):

| Setting | Suggested acceptance rate |
| --- | --- |
| Generic proposals (Müller 1991) | ~0.5 |
| Gaussian target + Gaussian proposal, $D = 1$ | ~0.45 |
| Gaussian target + Gaussian proposal, $D \to \infty$ | ~0.23 |

Next, watch autocorrelation: consecutive samples are inherently correlated (the next proposal grows out of the previous state), and the autocorrelation function $R_x(k) = \frac{\sum_{t=1}^{n-k}(x_t - \bar{x})(x_{t+k} - \bar{x})}{\sum_{t=1}^{n-k}(x_t - \bar{x})^2}$ at lag one yields the sample size inflation factor (SSIF) $s_x = \frac{1 + R_x(1)}{1 - R_x(1)}$ with effective sample size about $n/s_x$. Example (computed in Python): $R_x(1) = 0.6$ gives $s_x = 4$, so 10000 samples carry an effective size of only 2500 — we want proposals with low autocorrelation.

When to stop burn-in: in practice one runs multiple chains and plots sample values against time. Well-mixed chains that thread through each other have probably converged; tangled ones need more burn-in. In high dimensions, plot the complete log-likelihood against time instead: it climbs, then plateaus. In the notes' own words, knowing when to halt burn-in is an art.

## Hamiltonian Monte Carlo and Langevin dynamics: an overview

The shared disease of vanilla MCMC is the random walk: proposals carry no direction. The most elegant way to pack the target's gradient into the proposal is Hamiltonian dynamics from physics: equip the position $x$ (the variable being sampled) with a momentum $p$ and define the total energy

$$
H(p, x) = U(x) + K(p)
$$

where $U(x)$ is the potential energy (in the Bayesian setting $U(x) = -\log[\pi(x)\,L(x \mid D)]$, the negative log of prior times likelihood) and $K(p) = \sum_i \frac{p_i^2}{2 m_i}$ is the kinetic energy. Hamilton's equations

$$
\frac{d x_i}{d t} = \frac{\partial H}{\partial p_i}, \qquad \frac{d p_i}{d t} = -\frac{\partial H}{\partial x_i}
$$

make $(x, p)$ glide along level surfaces of $H$. Take the joint distribution

$$
P_H(x, p) = \frac{\exp\!\left(-U(x) - K(p)\right)}{Z_H}
$$

and the $x$-marginal is exactly the target $p(x) \propto \exp(-U(x))$ — sampling $x$ becomes sampling in the enlarged phase space $(x, p)$, the momentum being purely auxiliary. The naive integrator is Euler's method, stepping straight along the gradient: $p_i(t + \epsilon) = p_i(t) - \epsilon\,\frac{\partial U}{\partial x_i}(x(t))$ and $x_i(t + \epsilon) = x_i(t) + \epsilon\,\frac{p_i(t)}{m_i}$. The preferred scheme is the leapfrog method, alternating half-steps of $p$ and $x$ to avoid Euler's overshoot and undershoot:

$$
p_i\!\left(t + \tfrac{\epsilon}{2}\right) = p_i(t) - \tfrac{\epsilon}{2}\,\frac{\partial U}{\partial x_i}(x(t)), \qquad x_i(t + \epsilon) = x_i(t) + \epsilon\,\frac{p_i(t + \epsilon/2)}{m_i}, \qquad p_i(t + \epsilon) = p_i\!\left(t + \tfrac{\epsilon}{2}\right) - \tfrac{\epsilon}{2}\,\frac{\partial U}{\partial x_i}(x(t + \epsilon))
$$

After integrating several steps, one accept/reject step based on the change of the total Hamiltonian $\Delta H$ — "an accept/reject criterion built on the change of the Hamiltonian" in the notes' words — catches discretization error inside the Metropolis layer and keeps the stationary distribution intact. Langevin dynamics is the one-step cousin of HMC (with second-order correction terms):

$$
x_i^{*} = x_i - \frac{\epsilon^2}{2}\,\frac{\partial U}{\partial x_i}(x) + \epsilon\,p_i, \qquad p_i^{*} = p_i - \frac{\epsilon}{2}\,\frac{\partial U}{\partial x_i}(x) - \frac{\epsilon}{2}\,\frac{\partial U}{\partial x_i}(x^{*})
$$

Four closing points (from the notes): Hamiltonians link the gradient of the loss to the change of state; HMC trades directional proposals for higher acceptance and better mixing; stochastic variants improve large-dataset performance; and HMC cannot be applied to discrete variables — there is no gradient to follow.

## Summary

The takeaways:

- Sampling turns integrals and expectations into sample means: asymptotically exact, valid for any distribution, and mostly requiring only unnormalized densities — $Z$ never has to be computed.
- The price list: $\mathrm{Var}(\hat{\mu}_N) = \mathrm{Var}_p[f]/N$; each extra digit of accuracy costs a hundredfold more samples.
- Three static-proposal tools: inverse CDF/direct sampling (an explicit generative process samples the whole net); rejection sampling (the high-dimensional disaster: $(1/1.01)^{1000} \approx 1/20000$); importance sampling (weights $r = \tilde{p}/q$, self-normalization dodges $Z$), serialized by particle filters.
- MCMC uses adaptive proposals $Q(x' \mid x)$; detailed balance $\pi(x')\,T(x \mid x') = \pi(x)\,T(x' \mid x)$ guarantees $\pi$ is stationary; the MH acceptance rate $\min(1, \frac{P(x')\,Q(x \mid x')}{P(x)\,Q(x' \mid x)})$ needs only density ratios.
- Gibbs is MH with full-conditional proposals: acceptance is identically 1, conditionals see only the Markov blanket; the cost is that high acceptance usually entails slow exploration.
- Practice: discard burn-in; aim for acceptance around 0.5 (about 0.23 for high-dimensional Gaussians); watch autocorrelation (SSIF) and multi-chain traces; HMC/Langevin explore directionally, but do not apply to discrete variables.

## Further reading

- Neal: [MCMC using Hamiltonian dynamics](https://arxiv.org/pdf/1206.1901.pdf).
- MacKay: [Information Theory, Inference, and Learning Algorithms](http://www.inference.phy.cam.ac.uk/itprnn/book.pdf), Ch. 29 (assigned reading).
