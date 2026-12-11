# Note 23: Concentration Inequalities and the Laws of Large Numbers

> This page follows the official UC Berkeley CS70 notes (© UC Berkeley Regents, eecs70.org), lightly edited for clarity. For internal study use only.

## Introduction: Estimating the Bias of a Coin

Suppose we have a biased coin, but we don't know what the bias is. To estimate the bias, we toss the coin $n$ times and count how many Heads we observe. Then our estimate of the bias is $\hat{p} = \frac{1}{n}S_n$, where $S_n$ is the number of Heads in the $n$ tosses. Is this a good estimate? Let $p$ denote the true bias of the coin, which is unknown to us. Since $\mathbb{E}[S_n] = np$, we see that the estimator $\hat{p}$ always has the correct expected value: $\mathbb{E}[\hat{p}] = \frac{1}{n}\mathbb{E}[S_n] = p$. What is the role of $n$ here? Why do we take the average of many samples, rather than just one? As we shall see, as $n$ gets larger the estimate $\hat{p}$ gets closer to the desired value $p$. This is a manifestation of the **Law of Large Numbers**, which corresponds to our own empirical experience, and which we shall prove formally at the end of this note.

How large should $n$ be to guarantee that our estimate $\hat{p}$ is within an error $\varepsilon$ of the true bias $p$, i.e., $|\hat{p} - p| \le \varepsilon$? The answer is that we can never guarantee with absolute certainty that $|\hat{p} - p| \le \varepsilon$. This is because $S_n$ is a random variable that can take any integer value between 0 and $n$, and thus $\hat{p} = \frac{1}{n}S_n$ is also a random variable that can take any value between 0 and 1. So regardless of the value of the true bias $p \in (0, 1)$, it is possible that in our experiment of $n$ coin tosses we observe $n$ Heads (this happens with probability $p^n$), in which case $S_n = n$ and $\hat{p} = 1$. Similarly, it is also possible that all $n$ coin tosses come up Tails (this happens with probability $(1-p)^n$), in which case $S_n = 0$ and $\hat{p} = 0$.

So instead of requiring that $|\hat{p} - p| \le \varepsilon$ with absolute certainty, we relax our requirement and only demand that $|\hat{p} - p| \le \varepsilon$ hold with **confidence** $1-\delta$, namely, $\mathbb{P}[|\hat{p} - p| \le \varepsilon] \ge 1-\delta$. This means there is a small probability $\delta$ that we make an error of more than $\varepsilon$, but with high probability (at least $1-\delta$) our estimate is very close to $p$. Now we can state our result: to guarantee that $\mathbb{P}[|\hat{p} - p| \le \varepsilon] \ge 1-\delta$, it suffices to toss the coin $n$ times where

$$n \ge \frac{1}{4\varepsilon^2\delta}$$

To prove such a result, we use a mathematical tool called **Chebyshev's Inequality**, which provides a quantitative, probabilistic bound on how far away a random variable can be from its expected value.

## Markov's Inequality

Before discussing Chebyshev's inequality, we first prove the following simpler bound, which applies only to **nonnegative** random variables (i.e., r.v.'s which take only values $\ge 0$). Markov's inequality is intuitively similar to the notion that not everyone can score better than average. More precisely, at most half the people can score at least twice the average (assuming scores are non-negative).

**Theorem 23.1 (Markov's Inequality).** For a nonnegative random variable $X$ (i.e., $X(\omega) \ge 0$ for all $\omega \in \Omega$) with finite mean, for any positive constant $c$,

$$\mathbb{P}[X \ge c] \le \frac{\mathbb{E}[X]}{c}$$

**Proof 1 (summing over values).** Let $\mathcal{A}$ denote the range of $X$. Starting from the definition of expectation and dropping terms:

$$\mathbb{E}[X] = \sum_{a \in \mathcal{A}} a \cdot \mathbb{P}[X = a] \;\ge\; \sum_{a \ge c} a \cdot \mathbb{P}[X = a] \;\ge\; \sum_{a \ge c} c \cdot \mathbb{P}[X = a] = c\,\mathbb{P}[X \ge c]$$

where the first line is just the definition of expectation; the second inequality follows from the fact that $X$ is a nonnegative random variable (i.e., $a \ge 0$ for all $a \in \mathcal{A}$, so dropping the nonnegative terms with $a < c$ cannot increase the sum); and the third inequality replaces each $a \ge c$ by the smaller value $c$. Rearranging the last inequality gives us the desired result.

Setting $c = 2\mathbb{E}[X]$ in Markov's inequality, the statement is that at most half the people can score at least twice the average. The proof itself is analogous to this observation.

A slicker proof can be provided using the **indicator function** $I_{\{\cdot\}}$, defined for any event $\mathcal{E}$ as

$$I_{\{\mathcal{E}\}} = \begin{cases} 1, & \text{if } \mathcal{E} \text{ is true}, \\ 0, & \text{if } \mathcal{E} \text{ is false} \end{cases}$$

**Proof 2 (indicator variable).** Since $X$ is a nonnegative random variable and $c > 0$, we have

$$X \ge c\,I_{\{X \ge c\}}$$

since the right hand side is 0 if $X < c$ and is $c$ if $X \ge c$. Taking the expectation of both sides gives

$$\mathbb{E}[X] \ge c\,\mathbb{E}[I_{\{X \ge c\}}] = c\,\mathbb{P}[X \ge c]$$

where the first inequality follows from the pointwise comparison above, and the last equality from the fact that $I_{\{X \ge c\}}$ is an indicator random variable (whose expectation is exactly the probability of the event). Rearranging yields Markov's inequality.

### The Seesaw Picture

There is an intuitive way to understand Markov's inequality through the analogy of balancing a seesaw (see Figure 1 in the official notes). Imagine that the probability distribution of a nonnegative random variable $X$ is resting on a fulcrum at $\mu = \mathbb{E}[X]$. We are trying to find an upper bound on the percentage of the distribution which lies beyond $k\mu$, i.e., $\mathbb{P}[X \ge k\mu]$. In other words, we seek to add as much mass $m_2$ as possible on the seesaw at (or beyond) $k\mu$ while keeping it balanced; this mass will represent the upper bound we are searching for. To minimize the mass's effect, we must imagine that the mass of the distribution which lies beyond $k\mu$ is concentrated at exactly $k\mu$. However, to keep things balanced, we must add another mass $m_1$ as far to the left of the fulcrum as we can so that $m_2$ is as large as it can be. The farthest we can go to the left is 0, since $X$ is assumed to be nonnegative.

Moreover, the two masses $m_1$ and $m_2$ must add up to 1, since they represent the total mass of the probability distribution. Since the distances to the fulcrum are in the ratio $k-1$ to 1, a unit mass at $k\mu$ balances $k-1$ units of mass at 0. So the masses should be $\frac{k-1}{k}$ at 0 and $\frac{1}{k}$ at $k\mu$. This tells us that the maximum value of the mass $m_2$ is $\frac{1}{k}$, which is exactly Markov's bound with $c = k\mu$.

### Example: Coin Tosses

Consider tossing a fair coin $n$ times and let $X$ denote the number of heads observed. What is the probability of observing **more than** $\frac{3}{4}n$ heads? Let's apply Markov's inequality to obtain an upper bound on $\mathbb{P}[X \ge \frac{3}{4}n]$. Since $X \sim \mathrm{Binomial}(n, \frac{1}{2})$, we have $\mathbb{E}[X] = \frac{n}{2}$, so

$$\mathbb{P}\!\left[X \ge \tfrac{3}{4}n\right] \le \frac{\mathbb{E}[X]}{\tfrac{3}{4}n} = \frac{n/2}{3n/4} = \frac{2}{3}$$

which does not depend on $n$. Is this a good upper bound? The exact answer for $\mathbb{P}[X \ge \frac{3}{4}n]$ is given by

$$\mathbb{P}\!\left[X \ge \tfrac{3}{4}n\right] = \sum_{k=\lceil 3n/4 \rceil}^{n} \binom{n}{k}\frac{1}{2^n}$$

which is $\approx 5.5 \times 10^{-2}$ for $n = 10$ and $\approx 2.8 \times 10^{-7}$ for $n = 100$. As these numerical values show, $\mathbb{P}[X \ge \frac{3}{4}n]$ is a decreasing function of $n$, and so Markov's inequality does not provide a very good upper bound for this example. In the next section, we will see how to obtain an improved bound.

## Chebyshev's Inequality

We have seen that, intuitively, the variance (or, more correctly, the standard deviation) is a measure of "spread," or deviation from the mean. We can now make this intuition quantitatively precise:

**Theorem 23.2 (Chebyshev's Inequality).** For a random variable $X$ with finite expectation $\mathbb{E}[X] = \mu$, and for any positive constant $c$,

$$\mathbb{P}[|X-\mu| \ge c] \le \frac{\mathrm{Var}(X)}{c^2}$$

**Proof.** Define $Y = (X-\mu)^2$ and note that $\mathbb{E}[Y] = \mathbb{E}[(X-\mu)^2] = \mathrm{Var}(X)$. Also, notice that the event we are interested in, $|X-\mu| \ge c$, is exactly the same as the event $Y = (X-\mu)^2 \ge c^2$. Therefore, $\mathbb{P}[|X-\mu| \ge c] = \mathbb{P}[Y \ge c^2]$. Moreover, $Y$ is obviously nonnegative, so we can apply Markov's inequality from Theorem 23.1 to get

$$\mathbb{P}[|X-\mu| \ge c] = \mathbb{P}[Y \ge c^2] \le \frac{\mathbb{E}[Y]}{c^2} = \frac{\mathrm{Var}(X)}{c^2}$$

This completes the proof.

Let's pause to consider what Chebyshev's inequality says. It tells us that the probability of any given deviation $c$ from the mean, either above it or below it (note the absolute value sign), is at most $\frac{\mathrm{Var}(X)}{c^2}$. As expected, this deviation probability will be small if the variance is small. An immediate corollary of Chebyshev's inequality is the following:

**Corollary 23.1.** For any random variable $X$ with finite expectation $\mathbb{E}[X] = \mu$ and finite standard deviation $\sigma = \sqrt{\mathrm{Var}(X)}$, for any constant $k > 0$,

$$\mathbb{P}[|X-\mu| \ge k\sigma] \le \frac{1}{k^2}$$

**Proof.** Plug $c = k\sigma$ into Chebyshev's inequality.

So, for example, we see that the probability of deviating from the mean by more than (say) two standard deviations on either side is at most $\frac{1}{4}$. In this sense, the standard deviation is a good working definition of the "width" or "spread" of a distribution.

In some special cases, it is possible to get tighter bounds on the probability of deviations from the mean. However, for general random variables that only have means and variances, Chebyshev's inequality is essentially the only tool. Its power derives from the fact that it can be applied to any random variable with a mean and a variance.

### Example: Coin Tosses Revisited

Let's revisit the coin toss example considered above and apply Chebyshev's inequality to obtain an upper bound on $\mathbb{P}[X \ge \frac{3}{4}n]$. Recalling $\mathbb{E}[X] = \frac{n}{2}$, we obtain

$$\mathbb{P}\!\left[X \ge \tfrac{3}{4}n\right] = \mathbb{P}\!\left[X - \tfrac{n}{2} \ge \tfrac{n}{4}\right] \le \mathbb{P}\!\left[\left|X - \tfrac{n}{2}\right| \ge \tfrac{n}{4}\right] \le \frac{\mathrm{Var}(X)}{(n/4)^2}$$

Since $X \sim \mathrm{Binomial}(n, \frac{1}{2})$, we have $\mathrm{Var}(X) = n \cdot \frac{1}{2}\left(1 - \frac{1}{2}\right) = \frac{n}{4}$, so we obtain

$$\mathbb{P}\!\left[X \ge \tfrac{3}{4}n\right] \le \frac{n/4}{(n/4)^2} = \frac{4}{n}$$

which is much better than the constant bound of $\frac{2}{3}$ given by Markov's inequality.

## Applications

In this section, we discuss applications of Chebyshev's inequality to estimation problems.

### Estimating the Bias of a Coin

Let us go back to our motivating example of estimating the bias of a coin. Recall that we have a coin of unknown bias $p$, and our estimate of $p$ is $\hat{p} = \frac{1}{n}S_n$, where $S_n$ is the number of Heads in $n$ coin tosses. As usual, we will find it helpful to write $S_n = X_1 + \cdots + X_n$, where $X_i = 1$ if the $i$-th coin toss comes up Heads and $X_i = 0$ otherwise, and the random variables $X_1, \ldots, X_n$ are independent and identically distributed. Then $\mathbb{E}[X_i] = \mathbb{P}[X_i = 1] = p$, so by linearity of expectation,

$$\mathbb{E}[\hat{p}] = \mathbb{E}\!\left[\tfrac{1}{n}S_n\right] = \frac{1}{n}\sum_{i=1}^{n}\mathbb{E}[X_i] = p$$

What about the variance of $\hat{p}$? Note that since the $X_i$'s are independent, the variance of $S_n = \sum_{i=1}^{n}X_i$ is equal to the sum of the variances:

$$\mathrm{Var}(\hat{p}) = \mathrm{Var}\!\left(\tfrac{1}{n}S_n\right) = \frac{1}{n^2}\sum_{i=1}^{n}\mathrm{Var}(X_i) = \frac{\sigma^2}{n}$$

where we have written $\sigma^2$ for the variance of each of the $X_i$. So we see that the variance of $\hat{p}$ is inversely proportional to $n$. This fact ensures that, as we take larger and larger sample sizes $n$, the probability that we deviate much from the expectation $p$ gets smaller and smaller. Let's now use Chebyshev's inequality to figure out how large $n$ has to be to ensure a specified accuracy in our estimate of the true bias $p$. As we discussed at the beginning of this note, a natural way to measure this is for us to specify two parameters, $\varepsilon$ and $\delta$, both in the range $(0, 1)$. The parameter $\varepsilon$ controls the error we are prepared to tolerate in our estimate, and $\delta$ controls the confidence we want to have in our estimate. Applying Chebyshev's inequality, we have

$$\mathbb{P}[|\hat{p}-p| \ge \varepsilon] \le \frac{\mathrm{Var}(\hat{p})}{\varepsilon^2} = \frac{\sigma^2}{n\varepsilon^2}$$

To make the right hand side less than the desired value $\delta$, we need to set

$$n \ge \frac{\sigma^2}{\varepsilon^2\delta}$$

Now recall that $\sigma^2 = \mathrm{Var}(X_i)$ is the variance of a single sample $X_i$. So, since $X_i$ is an indicator random variable with $\mathbb{P}[X_i = 1] = p$, we have $\sigma^2 = p(1-p)$, and the inequality above becomes $n \ge \frac{p(1-p)}{\varepsilon^2\delta}$. Since $p(1-p)$ is maximized when $p = \frac{1}{2}$ (use calculus to prove this; footnote 1 in the official notes), we can conclude that it is sufficient to choose $n$ such that

$$n \ge \max_{p}\frac{p(1-p)}{\varepsilon^2\delta} = \frac{1}{4\varepsilon^2\delta}$$

as we claimed earlier.

For example, plugging in $\varepsilon = 0.1$ and $\delta = 0.05$, we see that a sample size of $n = 500$ is sufficient to get an estimate $\hat{p}$ that is accurate to within an error of 0.1 with probability at least 95%.

As a concrete example, consider the problem of estimating the proportion $p$ of Democrats in the US population, by taking a small random sample. We can model this as the problem of estimating the bias of a coin above, where each coin toss corresponds to a person that we select randomly from the entire population, and the coin tosses are independent (footnote 2 in the official notes: we are assuming that the sampling is done "with replacement", i.e., we select each person in the sample from the entire population, including those we have already picked, so there is a small chance that we will pick the same person twice). Our calculation above shows that to get an estimate $\hat{p}$ that is accurate to within an error of 0.01 with probability at least 95%, it suffices to sample $n = 50000$ people (footnote 3 in the official notes: actually the sample size needed is quite a bit smaller than this, as you will see in later classes such as CS174 using more sophisticated concentration bounds, but this is certainly a valid upper bound). In particular, notice that the size of the sample is **independent** of the total size of the population! This is how polls can accurately estimate quantities of interest for a population of several hundred million while sampling only a fairly small number of people.

### Estimating a General Expectation

What if we wanted to estimate something a little more complex than the bias of a coin? For example, suppose we want to estimate the average wealth of people in the US. We can model this as the problem of estimating the expected value of an unknown probability distribution. Then we can use exactly the same scheme as before, except that now we sample the random variables $X_1, X_2, \ldots, X_n$ independently from our unknown distribution. Clearly $\mathbb{E}[X_i] = \mu$, the expected value that we are trying to estimate. Our estimate of $\mu$ will be

$$\hat{\mu} = \frac{1}{n}\sum_{i=1}^{n}X_i$$

for a suitably chosen sample size $n$. Following the same calculation as before, we have $\mathbb{E}[\hat{\mu}] = \mu$ and $\mathrm{Var}(\hat{\mu}) = \frac{\sigma^2}{n}$, where $\sigma^2 = \mathrm{Var}(X_i)$ is the variance of the $X_i$. (Recall that the only facts we used about the $X_i$ was that they were independent and had the same distribution — actually the same expectation and variance would be enough: why?) This time, however, since we do not have any a priori bound on the mean $\mu$, it makes more sense to let $\varepsilon$ be the **relative error**, i.e., we wish to find an estimate $\hat{\mu}$ such that

$$\mathbb{P}[|\hat{\mu}-\mu| \ge \varepsilon\mu] \le \delta$$

Using the earlier result, but substituting $\varepsilon\mu$ in place of $\varepsilon$, it is enough for the sample size $n$ to satisfy

$$n \ge \frac{\sigma^2}{\mu^2}\times\frac{1}{\varepsilon^2\delta}$$

Here $\varepsilon$ and $1-\delta$ are the desired relative error and confidence level respectively. Now of course we don't know the other two quantities, $\mu$ and $\sigma^2$, appearing in this expression. In practice, we would use a lower bound on $\mu$ and an upper bound on $\sigma^2$ (just as we used an upper bound on $p(1-p)$ in the coin tossing problem). Plugging these bounds in will ensure that our sample size is large enough.

For example, in the average wealth problem we could probably safely take $\mu$ to be at least (say) twenty thousand dollars (probably more). However, the existence of very wealthy people such as Bill Gates means that we would need to take a very high value for the variance $\sigma^2$. Indeed, if there is at least one individual with wealth of 50 billion dollars in a population of size 325 million, then assuming a relatively small value of $\mu$ means that the variance must be at least about $\frac{(50 \times 10^9)^2}{325 \times 10^6} \approx 7.7 \times 10^{12}$. There is really no way around this problem with simple uniform sampling: the uneven distribution of wealth means that the variance is inherently very large, and we will need a huge number of samples before we are likely to find anybody who is immensely wealthy. But if we don't include such people in our sample, then our estimate will be way too low.

## The Law of Large Numbers

The estimation method we used in the previous sections is based on a principle that we accept as part of everyday life: namely, the **Law of Large Numbers** (LLN). This asserts that, if we observe some random variable many times, and take the average of the observations, then this average will converge to a single value, which is of course the expectation of the random variable. In other words, averaging tends to smooth out any large fluctuations, and the more averaging we do the better the smoothing.

**Theorem 23.3 (Law of Large Numbers).** Let $X_1, X_2, \ldots$ be a sequence of i.i.d. (independent and identically distributed) random variables with common finite expectation $\mathbb{E}[X_i] = \mu$ for all $i$. Then their partial sums $S_n = X_1 + X_2 + \cdots + X_n$ satisfy, for every (however small) $\varepsilon > 0$,

$$\mathbb{P}\!\left[\left|\tfrac{1}{n}S_n - \mu\right| \ge \varepsilon\right] \to 0 \quad \text{as } n \to \infty$$

**Proof.** Let $\mathrm{Var}(X_i) = \sigma^2$ be the common variance of the r.v.'s; we assume that $\sigma^2$ is finite (footnote 4 in the official notes: if $\sigma^2$ is not finite, the LLN still holds but the proof requires more advanced mathematical tools). With this (relatively mild) assumption, the LLN is an immediate consequence of Theorem 23.2. Since $X_1, X_2, \ldots$ are i.i.d. random variables with $\mathbb{E}[X_i] = \mu$ and $\mathrm{Var}(X_i) = \sigma^2$, we have $\mathbb{E}[\frac{1}{n}S_n] = \mu$ and $\mathrm{Var}(\frac{1}{n}S_n) = \frac{\sigma^2}{n}$, so by Chebyshev's inequality we have

$$\mathbb{P}\!\left[\left|\tfrac{1}{n}S_n-\mu\right| \ge \varepsilon\right] \le \frac{\mathrm{Var}\!\left(\tfrac{1}{n}S_n\right)}{\varepsilon^2} = \frac{\sigma^2}{n\varepsilon^2} \to 0 \quad \text{as } n \to \infty$$

Notice that the LLN says that the probability of any deviation $\varepsilon$ from the mean, however small, tends to zero as the number of observations $n$ in our average tends to infinity. Thus, by taking $n$ large enough, we can make the probability of any given deviation as small as we like.
