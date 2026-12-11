# Note 22: Standardized Random Variables and Covariance

> This page follows the official UC Berkeley CS70 notes (© UC Berkeley Regents, eecs70.org), lightly edited for clarity. For internal study use only.

## Standardized Random Variables

If $X$ is a random variable with expectation $\mathbb{E}[X] = \mu$ and standard deviation $\sigma > 0$, then the standardized version of this random variable is given by

$$\tilde{X} = \frac{X - \mu}{\sigma}$$

To get a feel for how to read this, consider an exam whose scores have mean $60$ and standard deviation $15$. A score of $75$ standardizes to $\frac{75 - 60}{15} = 1$, which reads as "one standard deviation above the mean"; a score of $45$ corresponds to $-1$. After standardization, "how far from the mean" is no longer measured in raw points, but in units of standard deviations, regardless of the grading scale used.

The requirement $\sigma > 0$ is necessary: if $\sigma = 0$, then $X$ equals the constant $\mu$ with probability $1$, and dividing by $\sigma$ is meaningless — this is also why the correlation defined later only makes sense when both standard deviations are positive. The standardized r.v. $\tilde{X}$ is a shifted and rescaled version of $X$, such that

$$\mathbb{E}[\tilde{X}] = \mathbb{E}\Big[\frac{X - \mu}{\sigma}\Big] = \frac{\mathbb{E}[X] - \mu}{\sigma} = 0$$

$$\operatorname{Var}(\tilde{X}) = \operatorname{Var}\Big(\frac{X - \mu}{\sigma}\Big) = \frac{\operatorname{Var}(X)}{\sigma^2} = 1$$

Both identities are direct applications of the variance properties from the previous note: linearity of expectation gives $\mathbb{E}[\tilde{X}]$; and since shifting does not change the variance while scaling by $c$ multiplies it by $c^2$ ($\operatorname{Var}(cX) = c^2 \operatorname{Var}(X)$), we get $\operatorname{Var}(\tilde{X}) = \frac{1}{\sigma^2}\operatorname{Var}(X) = 1$. In other words, standardization does not change the behavior of the random variable at all; it merely switches to a new ruler whose unit is "so many standard deviations from the mean".

Note that the distribution of a standardized random variable has the same probabilities as the original random variable, but the values in the range are rescaled. That is, whereas the distribution of $X$ is $\{(a, \mathbb{P}[X = a]) : a \in \mathcal{A}\}$, the distribution of $\tilde{X}$ is $\{(\frac{a - \mu}{\sigma}, \mathbb{P}[X = a]) : a \in \mathcal{A}\}$: which outcomes occur with which probabilities is unchanged, only the numerical labels attached to them are rescaled.

If we think of a collection of data as samples from a distribution, standardizing that data is conceptually equivalent to standardizing the equivalent underlying random variable model. Standardization gives us a way to reason about our data in a scale-free manner. For example, suppose we want to compare grade distributions on exams between two different schools with completely different grading scales: standardizing allows us to make easier apples-to-apples comparisons. Standardization is also often used when training machine learning models; by keeping properties of our data on the same scale, we get better behavior out of the numerical methods used to train ML models. As we will see below in these notes, standardization also allows us to convert an important quantity called the "covariance" of two random variables into its scale-free equivalent called the "correlation".

## Covariance and Correlation

In the previous notes, we showed that for random variables $X, Y$, we have the identity below. It says that the variance of a sum is not simply the sum of the variances: the extra cross term exactly reflects how $X$ and $Y$ move together.

$$\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y) + 2\big(\mathbb{E}[XY] - \mathbb{E}[X]\mathbb{E}[Y]\big)$$

The expression $\mathbb{E}[XY] - \mathbb{E}[X]\mathbb{E}[Y]$ is a measure of association between $X$ and $Y$, and is called the covariance. (When we proved that variances add for independent random variables in the previous note, it was independence that made this term vanish.)

**Definition 22.1 (Covariance).** The covariance of random variables $X$ and $Y$, denoted $\operatorname{cov}(X, Y)$, is defined as

$$\operatorname{cov}(X, Y) = \mathbb{E}\big[(X - \mu_X)(Y - \mu_Y)\big] = \mathbb{E}[XY] - \mathbb{E}[X]\mathbb{E}[Y]$$

where $\mu_X = \mathbb{E}[X]$ and $\mu_Y = \mathbb{E}[Y]$. **Exercise:** Check that the above two expressions for $\operatorname{cov}(X, Y)$ are indeed equal (expand the product and use linearity of expectation). The two forms serve different purposes: the first (expected product of deviations) explains what covariance measures — how $X$ and $Y$ deviate from their means together — while the second (expectation of the product minus product of the expectations) is usually easier to compute, mirroring the two forms $\operatorname{Var}(X) = \mathbb{E}[X^2] - \mu^2$ from the previous note.

We note some important facts about variance and covariance:

1. $\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y) + 2\operatorname{cov}(X, Y)$: the variance of a sum picks up an extra cross term beyond the sum of the variances.
2. If $X, Y$ are independent, then $\operatorname{cov}(X, Y) = 0$. However, the converse is not true: zero covariance only rules out a linear association, not independence.
3. $\operatorname{cov}(X, X) = \operatorname{Var}(X)$: variance is the special case of covariance when both variables are the same.
4. $\operatorname{cov}(aX + b, cX + d) = ac\operatorname{cov}(X, X) = ac\operatorname{Var}(X)$: shifts do not change covariance, and scaling factors multiply.
5. Covariance is bilinear; i.e., for any collection of random variables $\{X_1, \ldots, X_n\}$, $\{Y_1, \ldots, Y_m\}$ and fixed constants $\{a_1, \ldots, a_n\}$, $\{b_1, \ldots, b_m\}$, we have $\operatorname{cov}\big(\sum_{i=1}^{n} a_i X_i, \sum_{j=1}^{m} b_j Y_j\big) = \sum_{i=1}^{n} \sum_{j=1}^{m} a_i b_j \operatorname{cov}(X_i, Y_j)$. This fact is extremely useful when expanding the variance of a sum or a difference.

It is worth making the failure of the converse to Fact 2 concrete. Suppose $X$ takes the values $-1, 0, 1$ with equal probability and let $Y = X^2$. Then $\mathbb{E}[X] = 0$ and $\mathbb{E}[XY] = \mathbb{E}[X^3] = 0$, so $\operatorname{cov}(X, Y) = 0$; yet $Y$ is completely determined by $X$ (knowing $X$ tells you $Y$), so the two are far from independent. Zero covariance is simply blind to non-linear association — covariance and correlation measure linear association, not dependence in general.

While the sign of $\operatorname{cov}(X, Y)$ (positive or negative) is informative of how $X$ and $Y$ are associated, its magnitude is difficult to interpret: covariance rescales when the units of $X$ and $Y$ rescale, so the raw number says little about how strong the association is. A statistic that is easier to interpret is the correlation.

**Definition 22.2 (Correlation).** Suppose $X$ and $Y$ are random variables with $\sigma(X) > 0$ and $\sigma(Y) > 0$. Then, the correlation of $X$ and $Y$ is defined as

$$\operatorname{Corr}(X, Y) = \frac{\operatorname{cov}(X, Y)}{\sigma(X)\sigma(Y)}$$

Roughly speaking, this is "standardize each of $X$ and $Y$ first, then take the covariance", so it inherits the sign of the covariance while shedding the units. Correlation is more useful than covariance because the former always ranges between $-1$ and $+1$, as the following theorem shows; this puts correlations computed in different problems on a common, comparable scale.

**Theorem 22.1.** For any pair of random variables $X$ and $Y$ with $\sigma(X) > 0$ and $\sigma(Y) > 0$,

$$-1 \le \operatorname{Corr}(X, Y) \le +1$$

The idea of the proof: replace $X$ and $Y$ by their standardized versions, which reduces the problem to studying $\tilde{X}\tilde{Y}$ — a quantity with mean $0$ and absolute value at most $1$.

**Proof.** Let $\mathbb{E}[X] = \mu_X$ and $\mathbb{E}[Y] = \mu_Y$, and define $\tilde{X} = \frac{X - \mu_X}{\sigma(X)}$ and $\tilde{Y} = \frac{Y - \mu_Y}{\sigma(Y)}$ as in Section 1. By the computations there, $\mathbb{E}[\tilde{X}^2] = \mathbb{E}[\tilde{Y}^2] = 1$. Since perfect squares are non-negative, we get, for $\tilde{X} - \tilde{Y}$ and $\tilde{X} + \tilde{Y}$ respectively,

$$0 \le \mathbb{E}\big[(\tilde{X} - \tilde{Y})^2\big] = \mathbb{E}[\tilde{X}^2] + \mathbb{E}[\tilde{Y}^2] - 2\,\mathbb{E}[\tilde{X}\tilde{Y}] = 2 - 2\,\mathbb{E}[\tilde{X}\tilde{Y}]$$

$$0 \le \mathbb{E}\big[(\tilde{X} + \tilde{Y})^2\big] = \mathbb{E}[\tilde{X}^2] + \mathbb{E}[\tilde{Y}^2] + 2\,\mathbb{E}[\tilde{X}\tilde{Y}] = 2 + 2\,\mathbb{E}[\tilde{X}\tilde{Y}]$$

The first inequality gives $\mathbb{E}[\tilde{X}\tilde{Y}] \le 1$ and the second gives $\mathbb{E}[\tilde{X}\tilde{Y}] \ge -1$, so together $-1 \le \mathbb{E}[\tilde{X}\tilde{Y}] \le +1$. Finally, note that

$$\operatorname{Corr}(X, Y) = \frac{\operatorname{cov}(X, Y)}{\sigma(X)\sigma(Y)} = \frac{\mathbb{E}\big[(X - \mu_X)(Y - \mu_Y)\big]}{\sigma(X)\sigma(Y)} = \mathbb{E}[\tilde{X}\tilde{Y}]$$

Combining the two displays, we can deduce that $-1 \le \operatorname{Corr}(X, Y) \le +1$.

Note that the above proof also shows what it means for correlation to hit the boundary values. We have $\operatorname{Corr}(X, Y) = +1$ if and only if $\mathbb{E}[(\tilde{X} - \tilde{Y})^2] = 0$; since a non-negative random variable with zero expectation is itself zero with probability 1, this implies $\tilde{X} = \tilde{Y}$ with probability 1. Similarly, $\operatorname{Corr}(X, Y) = -1$ if and only if $\mathbb{E}[(\tilde{X} + \tilde{Y})^2] = 0$, which implies $\tilde{X} = -\tilde{Y}$ with probability 1. In terms of the original random variables $X, Y$, this means the following: if $\operatorname{Corr}(X, Y) = \pm 1$, then there exist constants $a$ and $b$ such that, with probability 1,

$$Y = aX + b$$

where $a > 0$ if $\operatorname{Corr}(X, Y) = +1$ and $a < 0$ if $\operatorname{Corr}(X, Y) = -1$. (The values of $a, b$ depend on $\mu_X, \mu_Y, \sigma(X), \sigma(Y)$; in particular, $a = \pm\frac{\sigma(Y)}{\sigma(X)}$ according to whether $\operatorname{Corr}(X, Y) = \pm 1$.) Thus $X$ and $Y$ differ just by a scaling factor and a shift — this is exactly what "perfect linear correlation" means. It also explains why correlation is unaffected by changes of units: rescaling $X$ to $X' = cX$ (with $c > 0$) multiplies both the covariance and the standard deviation by $c$, leaving the ratio untouched.

Conversely, unless $X$ and $Y$ are related by such an exact linear relation, the correlation lies strictly inside $(-1, 1)$; the closer its absolute value is to 1, the closer $X$ and $Y$ are to satisfying some linear relation. Combined with Section 1: the correlation is precisely the covariance of the standardized random variables $\tilde{X}$ and $\tilde{Y}$ (equivalently, the expectation of their product), and it is standardization that puts the strength of the association on a common $[-1, 1]$ scale for all random variables.
