# Note 20: Random Variables II — Linearity of Expectation

> This page follows the official UC Berkeley CS70 notes (© UC Berkeley Regents, eecs70.org), lightly edited for clarity. For internal study use only.

## Poisson Distribution

Another distribution that emerges from consideration of coin flips is the **Poisson distribution**. Consider the number of clicks of a Geiger counter, which measures radioactive emissions: the counter registers one click each time it detects an emission. The average number of such clicks per unit time, $\lambda$, is a measure of radioactivity; but during any particular stretch of time, the actual number of clicks recorded will not be exactly $\lambda$ — instead it fluctuates around the average according to a certain distribution, and that distribution is the Poisson distribution. What is remarkable is that the single average value $\lambda$ completely determines the probability distribution of the number of clicks, the random variable $X$.

**Definition 20.1 (Poisson distribution).** A random variable $X$ for which

$$\mathbb{P}[X=i] = \frac{\lambda^i}{i!} e^{-\lambda}, \qquad \text{for } i = 0, 1, 2, \ldots$$

is said to have the Poisson distribution with parameter $\lambda$. This is abbreviated as $X \sim \mathrm{Poisson}(\lambda)$. To make sure this is a valid definition, let us check that it is in fact a distribution, i.e., that the probabilities sum to 1. We have

$$\sum_{i=0}^{\infty} \frac{\lambda^i}{i!} e^{-\lambda} = e^{-\lambda} \sum_{i=0}^{\infty} \frac{\lambda^i}{i!} = e^{-\lambda} \times e^{\lambda} = 1,$$

where in the second-to-last step we used the Taylor series expansion $e^x = 1 + x + x^2/2! + x^3/3! + \cdots$. The Poisson distribution is a very widely accepted mathematical model for so-called "rare events," with typical examples including: disconnected phone calls, radioactive emissions, crossovers in chromosomes, the number of cases of a disease, the number of births per hour, and so on. The model is appropriate whenever occurrences can be assumed to happen randomly, with some constant density $\lambda$, in a continuous region (of time or space), and such that occurrences in disjoint subregions are independent. Under these assumptions one can show that the number of occurrences in a region of unit size obeys the Poisson distribution with parameter $\lambda$.

**Example.** Suppose that when we write an article, we make an average of 1 typo per page. We can model this with a Poisson random variable $X$ with $\lambda = 1$. So the probability that a page has 5 typos is

$$\mathbb{P}[X=5] = \frac{1^5}{5!} e^{-1} = \frac{1}{120e} \approx \frac{1}{326}.$$

Now suppose the article has 200 pages. If we assume the numbers of typos on each page are independent, then the probability that there is at least one page with exactly 5 typos is

$$\mathbb{P}[\exists\ \text{a page with exactly 5 typos}] = 1 - \prod_{k=1}^{200} \mathbb{P}[\text{page } k \text{ has} \neq 5 \text{ typos}] = 1 - \prod_{k=1}^{200} \left(1 - \mathbb{P}[\text{page } k \text{ has exactly 5 typos}]\right) = 1 - \left(1 - \frac{1}{120e}\right)^{200} \approx 0.46,$$

where in the last step we have used our earlier calculation of $\mathbb{P}[X = 5]$.

### Expectation of a Poisson Random Variable

Let us now calculate the expectation of a Poisson random variable. **Theorem 20.1.** For a Poisson random variable $X \sim \mathrm{Poisson}(\lambda)$, we have $\mathbb{E}[X] = \lambda$.

**Proof.** We can calculate $\mathbb{E}[X]$ directly from the definition of expectation:

$$\mathbb{E}[X] = \sum_{i=0}^{\infty} i \times \mathbb{P}[X=i] = \sum_{i=1}^{\infty} i \times \frac{\lambda^i}{i!} e^{-\lambda} = \lambda e^{-\lambda} \sum_{i=1}^{\infty} \frac{\lambda^{i-1}}{(i-1)!} = \lambda e^{-\lambda} e^{\lambda} = \lambda.$$

(The second equality drops the $i = 0$ term, which is 0; the third equality pulls out a factor $\lambda$, using $\lambda^i/i! = \lambda \cdot \lambda^{i-1}/i!$ and then $i \cdot \lambda^{i-1}/i! = \lambda^{i-1}/(i-1)!$; the second-to-last step uses $e^{\lambda} = \sum_{j=0}^{\infty} \lambda^j/j!$ with the substitution $j = i - 1$.) □

A plot of the Poisson distribution reveals a curve that rises monotonically to a single peak and then decreases monotonically; the plots for $\lambda = 1, 2, 5, 20$ all show this shape. The peak is as close as possible to the expected value, i.e., at $i = \lfloor \lambda \rfloor$.

## Poisson as Limit of Binomial

Similar to our Binomial and Geometric random variables, the Poisson distribution also arises from a series of coin flips. Suppose we want to model the number of cell phone users initiating calls in a network during a time period of duration (say) 1 minute. There are many customers in the network, and all of them could potentially make a call during this time period; however, only a very small fraction of them actually will. Under this scenario, it seems reasonable to make two assumptions:

- The probability of having more than 1 customer initiating a call in any small time interval is negligible.
- The initiations of calls in disjoint time intervals are independent events.

Then, if we divide the one-minute time period into $n$ disjoint intervals, the number of calls $X$ in that time period can be modeled as a $\mathrm{Binomial}(n, p)$ random variable, where $p$ is the probability of having a call initiated in a time interval of length $1/n$. But what should $p$ be in terms of the relevant parameters of the problem? If calls are initiated at an average rate of $\lambda$ calls per minute, then $\mathbb{E}[X] = \lambda$, and so $np = \lambda$, i.e., $p = \lambda/n$. So $X \sim \mathrm{Binomial}(n, \lambda/n)$. As we shall see below, as we let $n$ tend to infinity, this distribution tends to the Poisson distribution with parameter $\lambda$. This explains why the Poisson distribution is a model for "rare events": it counts the number of heads in a very long sequence ($n \to \infty$) of coin flips, where the expected number of heads is a small finite number.

**Theorem 20.2.** Let $X \sim \mathrm{Binomial}(n, \lambda/n)$, where $\lambda > 0$ is a fixed constant. Then for every $i = 0, 1, 2, \ldots$,

$$\mathbb{P}[X=i] \longrightarrow \frac{\lambda^i}{i!} e^{-\lambda}.$$

That is, the probability distribution of $X$ converges to the Poisson distribution with parameter $\lambda$.

**Proof.** Fix $i \in \{0, 1, 2, \ldots\}$, and assume $n \ge i$ (because we will let $n \to \infty$). Then, because $X$ has binomial distribution with parameter $n$ and $p = \lambda/n$,

$$\mathbb{P}[X=i] = \binom{n}{i} p^i (1-p)^{n-i} = \frac{n!}{i!(n-i)!} \left(\frac{\lambda}{n}\right)^i \left(1-\frac{\lambda}{n}\right)^{n-i}.$$

Let us collect the factors into

$$\mathbb{P}[X=i] = \frac{\lambda^i}{i!} \cdot \left(\frac{n!}{(n-i)!} \cdot \frac{1}{n^i}\right) \cdot \left(1-\frac{\lambda}{n}\right)^n \cdot \left(1-\frac{\lambda}{n}\right)^{-i}.$$

For any fixed $i$, the first parenthesis above becomes, as $n \to \infty$,

$$\frac{n!}{(n-i)!} \cdot \frac{1}{n^i} = \frac{n(n-1)\cdots(n-i+1)}{n^i} = \frac{n}{n} \cdot \frac{n-1}{n} \cdots \frac{n-i+1}{n} \to 1.$$

Since $\lambda$ is a fixed constant, the second parenthesis in the expression above becomes, as $n \to \infty$,

$$\left(1-\frac{\lambda}{n}\right)^n \to e^{-\lambda}.$$

And since $i$ is fixed, the third parenthesis becomes, as $n \to \infty$,

$$\left(1-\frac{\lambda}{n}\right)^{-i} \to (1-0)^{-i} = 1.$$

Substituting these three limits back into the expression gives us

$$\mathbb{P}[X=i] \to \frac{\lambda^i}{i!} \cdot 1 \cdot e^{-\lambda} \cdot 1 = \frac{\lambda^i}{i!} e^{-\lambda},$$

as desired. □

## Multiple Random Variables and Independence

Often one is interested in multiple random variables on the same sample space. Consider, for example, the sample space of flipping three coins. One could define many random variables: for example, a random variable $X$ indicating the number of heads, a random variable $Y$ indicating the number of tails, or a binary random variable $Z$ indicating whether the first toss is $H$. Note that for each sample point, any random variable has a specific value: e.g., for $\omega = \mathrm{HTT}$, we have $X(\omega) = 1$, $Y(\omega) = 2$, and $Z(\omega) = 1$. This reminds us once again that a random variable is really just a function defined on the sample space, so on a single sample space we can naturally define many random variables at once.

The concept of a distribution can then be extended to probabilities for the combination of values of multiple random variables. **Definition 20.2 (Joint Distribution).** The joint distribution of two discrete random variables $X$ and $Y$ is the collection of values $\{((a, b), \mathbb{P}[X = a, Y = b]) : a \in \mathcal{A}, b \in \mathcal{B}\}$, where $\mathcal{A}$ is the set of all possible values taken by $X$ and $\mathcal{B}$ is the set of all possible values taken by $Y$.

Given the joint distribution of $X$ and $Y$, the distribution $\mathbb{P}[X = a]$ of $X$ by itself is called the **marginal distribution** of $X$. The marginal distribution can be recovered from the joint distribution: for a fixed $a$, just add up all the probabilities $\mathbb{P}[X = a, Y = b]$ over the possible values $b$ of $Y$. That is,

$$\mathbb{P}[X=a] = \sum_{b\in\mathcal{B}} \mathbb{P}[X=a, Y=b].$$

The marginal distribution of $Y$ is defined analogously. A joint distribution over any set of random variables $X_1, \ldots, X_n$ (for example, $X_i$ could be the value of the $i$th roll of a sequence of $n$ die rolls) is $\mathbb{P}[X_1 = a_1, \ldots, X_n = a_n]$, where $a_i \in \mathcal{A}_i$ and $\mathcal{A}_i$ is the set of possible values for $X_i$. The marginal distribution of $X_i$ can be obtained by summing over all the possible values of the other variables.

Independence for random variables is defined in an analogous fashion to independence for events. **Definition 20.3 (Independence).** Random variables $X$ and $Y$ on the same probability space are said to be independent if the events $X = a$ and $Y = b$ are independent for all values $a, b$. Equivalently, the joint distribution of independent r.v.'s decomposes as

$$\mathbb{P}[X=a, Y=b] = \mathbb{P}[X=a]\,\mathbb{P}[Y=b], \qquad \forall a, b.$$

From a joint distribution, we can compute the conditional probability of $X = x$ given that $Y = y$ from the definition of conditional probability as follows:

$$\mathbb{P}[X=x \mid Y=y] = \frac{\mathbb{P}[X=x, Y=y]}{\mathbb{P}[Y=y]}.$$

Mutual independence of more than two r.v.'s is defined similarly. A very important example of independent random variables is the indicator random variables for independent events. If $I_i$ denotes the indicator r.v. for the $i$th toss of a coin being $H$, then $I_1, \ldots, I_n$ are mutually independent random variables. This example motivates the commonly used phrase "independent and identically distributed (i.i.d.) set of random variables": $\{I_1, \ldots, I_n\}$ is a set of i.i.d. indicator random variables.

## Sum of Independent Poisson Random Variables

The $\mathrm{Poisson}(\lambda)$ distribution becomes more symmetric and resembles a "bell curve" as $\lambda$ increases. As we will learn later, this phenomenon is closely related to the following useful fact regarding a sum of independent Poisson random variables. **Theorem 20.3.** Let $X \sim \mathrm{Poisson}(\lambda)$ and $Y \sim \mathrm{Poisson}(\mu)$ be independent Poisson random variables. Then $X + Y \sim \mathrm{Poisson}(\lambda + \mu)$.

**Proof.** For all $k = 0, 1, 2, \ldots$, we have

$$\mathbb{P}[X+Y=k] = \sum_{j=0}^{k} \mathbb{P}[X=j, Y=k-j] = \sum_{j=0}^{k} \mathbb{P}[X=j]\,\mathbb{P}[Y=k-j] = \sum_{j=0}^{k} \frac{\lambda^j e^{-\lambda}}{j!} \cdot \frac{\mu^{k-j} e^{-\mu}}{(k-j)!} = e^{-(\lambda+\mu)} \cdot \frac{1}{k!} \sum_{j=0}^{k} \binom{k}{j} \lambda^j \mu^{k-j} = e^{-(\lambda+\mu)} \frac{(\lambda+\mu)^k}{k!},$$

where the second equality follows from independence, and the last equality from the binomial theorem. □

By induction, we conclude that if $X_1, X_2, \ldots, X_n$ are independent Poisson random variables with parameters $\lambda_1, \lambda_2, \ldots, \lambda_n$, respectively, then

$$X_1 + X_2 + \cdots + X_n \sim \mathrm{Poisson}(\lambda_1 + \lambda_2 + \cdots + \lambda_n).$$

## Linearity of Expectation

So far, we have computed expectations by brute force: i.e., we have written down the whole distribution and then added up the contributions for all possible values of the r.v. The real power of expectations is that in many real-life examples they can be computed much more easily using a simple shortcut. The shortcut is the following.

**Theorem 20.4.** For any two random variables $X$ and $Y$ on the same probability space, we have

$$\mathbb{E}[X+Y] = \mathbb{E}[X] + \mathbb{E}[Y].$$

Also, for any constant $c$, we have

$$\mathbb{E}[cX] = c\,\mathbb{E}[X].$$

**Proof.** We first rewrite the definition of expectation in a more convenient form. Recall that $\mathbb{E}[X] = \sum_{a\in\mathcal{A}} a \times \mathbb{P}[X = a]$. Consider a particular term $a \times \mathbb{P}[X = a]$ in the above sum. Notice that $\mathbb{P}[X = a]$, by definition, is the sum of $\mathbb{P}[\omega]$ over those sample points $\omega$ for which $X(\omega) = a$. Furthermore, we know that every sample point $\omega \in \Omega$ is in exactly one of the events $X = a$. This means we can write out the above definition in a more long-winded form as

$$\mathbb{E}[X] = \sum_{\omega\in\Omega} X(\omega) \times \mathbb{P}[\omega].$$

This equivalent definition of expectation will make the present proof much easier (though it is usually less convenient for actual calculations). Applying it to $\mathbb{E}[X+Y]$ gives:

$$\mathbb{E}[X+Y] = \sum_{\omega\in\Omega} (X+Y)(\omega) \times \mathbb{P}[\omega] = \sum_{\omega\in\Omega} \left(X(\omega) + Y(\omega)\right) \times \mathbb{P}[\omega] = \sum_{\omega\in\Omega} X(\omega) \times \mathbb{P}[\omega] + \sum_{\omega\in\Omega} Y(\omega) \times \mathbb{P}[\omega] = \mathbb{E}[X] + \mathbb{E}[Y],$$

In the last step, we used the equivalent definition twice. This completes the proof of the first equality. The proof of the second equality ($\mathbb{E}[cX] = c\,\mathbb{E}[X]$) is much simpler and is left as an exercise. □

Theorem 20.4 is very powerful: it says that the expectation of a sum of r.v.'s is the sum of their expectations, **with no assumptions about the r.v.'s**. We can use Theorem 20.4 to conclude things like $\mathbb{E}[3X - 5Y] = 3\mathbb{E}[X] - 5\mathbb{E}[Y]$, regardless of whether or not $X$ and $Y$ are independent. This important property is known as **linearity of expectation**.

**Important caveat.** Theorem 20.4 does not say that $\mathbb{E}[XY] = \mathbb{E}[X]\mathbb{E}[Y]$, or that $\mathbb{E}[1/X] = 1/\mathbb{E}[X]$, etc. These claims are not true in general. It is only sums and differences and constant multiples of random variables that behave so nicely.

### Applications of Linearity of Expectation

Now let us see some examples of Theorem 20.4 in action.

**1. Two dice again.** Here is a much less painful way of computing $\mathbb{E}[X]$, where $X$ is the sum of the scores of the two dice. Note that $X = Y_1 + Y_2$, where $Y_i$ is the score on die $i$. We know that $\mathbb{E}[Y_1] = \mathbb{E}[Y_2] = 7/2$. So, by Theorem 20.4, we have $\mathbb{E}[X] = \mathbb{E}[Y_1] + \mathbb{E}[Y_2] = 7$.

**2. More roulette.** Suppose we play the roulette game $n \ge 1$ times. Let $X_n$ be our net winnings. Then $X_n = Y_1 + Y_2 + \cdots + Y_n$, where $Y_i$ is our net winnings in the $i$th play. We know from earlier that $\mathbb{E}[Y_i] = -1/19$ for each $i$. Therefore, by Theorem 20.4, $\mathbb{E}[X_n] = n \times (-1/19) = -n/19$. For $n = 1000$, $\mathbb{E}[X_n] = -1000/19 \approx -53$, so if you play 1000 games, you expect to lose about 53 dollars.

**3. Fixed points of permutations.** Let us return to the homework permutation example with an arbitrary number $n$ of students. Let $X_n$ denote the number of students who receive their own homework after shuffling (or equivalently, the number of fixed points). To take advantage of Theorem 20.4, we need to write $X_n$ as a sum of simpler r.v.'s. Since $X_n$ counts the number of times something happens, we can write it as a sum using the following useful trick:

$$X_n = I_1 + I_2 + \cdots + I_n, \qquad I_i = \begin{cases} 1, & \text{if student } i \text{ gets their own homework}, \\ 0, & \text{otherwise.} \end{cases}$$

You should think about this equation for a moment. Remember that all the $I_i$'s are random variables — so what does an equation involving random variables mean? What we mean is that, at every sample point $\omega$, we have $X_n(\omega) = I_1(\omega) + I_2(\omega) + \cdots + I_n(\omega)$. Why is this true? A Bernoulli random variable such as $I_i$ is called an **indicator random variable** of the corresponding event (in this case, the event that student $i$ gets their own homework). For indicator r.v.'s, the expectation is particularly easy to calculate. Specifically,

$$\mathbb{E}[I_i] = (0\times\mathbb{P}[I_i=0]) + (1\times\mathbb{P}[I_i=1]) = \mathbb{P}[I_i=1].$$

In our case, $\mathbb{P}[I_i = 1]$ is the probability that student $i$ gets their own homework, which is $1/n$. We can now apply Theorem 20.4 to the sum, yielding

$$\mathbb{E}[X_n] = \mathbb{E}[I_1] + \mathbb{E}[I_2] + \cdots + \mathbb{E}[I_n] = n \times \frac{1}{n} = 1.$$

So we see that the expected number of students who get their own homeworks in a class of size $n$ is 1. That is, the expected number of fixed points in a random permutation of $n$ items is always 1, regardless of $n$!

**4. Coin tosses.** Toss a fair coin $n \ge 1$ times. Let the r.v. $X_n$ be the number of heads observed. As in the previous example, to take advantage of Theorem 20.4 we write

$$X_n = I_1 + I_2 + \cdots + I_n,$$

where $I_i$ is the indicator r.v. of the event that the $i$th toss is $H$. Since the coin is fair, we have $\mathbb{E}[I_i] = \mathbb{P}[I_i = 1] = 1/2$. Using Theorem 20.4, we therefore get

$$\mathbb{E}[X_n] = \sum_{i=1}^{n} \frac{1}{2} = \frac{n}{2}.$$

More generally, in $n$ tosses of a biased coin that comes up $H$ with probability $p$, $\mathbb{E}[X_n] = np$ (check this!). So the expectation of a binomial r.v. $X \sim \mathrm{Bin}(n, p)$ is equal to $np$. Note that it would have been much messier (though possible) to reach the same conclusion by computing directly from the definition of expectation and the distribution of a binomial r.v.

**5. Balls and bins.** Throw $m$ balls into $n$ bins. Let the r.v. $X$ be the number of balls that land in the first bin. Then $X$ behaves exactly like the number of heads in $m$ tosses of a biased coin with $\mathbb{P}[H] = 1/n$ (why?). So, from the previous example, we get $\mathbb{E}[X] = m/n$. In the special case $m = n$, the expected number of balls in any bin is 1. If we wanted to compute this directly from the distribution of $X$, we would get into a messy calculation involving binomial coefficients.

Here is another example on the same sample space. Let the r.v. $Y_n$ be the number of empty bins. The distribution of $Y_n$ is horrible to contemplate: to get a feel for this, you might like to write it down for $m = n = 3$ (i.e., 3 balls, 3 bins). However, computing the expectation $\mathbb{E}[Y_n]$ is easy using Theorem 20.4. As in the previous two examples, we write

$$Y_n = I_1 + I_2 + \cdots + I_n,$$

where $I_i$ is the indicator r.v. of the event "bin $i$ is empty". The expectation of $I_i$ is easy to find: $\mathbb{E}[I_i] = \mathbb{P}[I_i = 1] = (1 - 1/n)^m$, which is exactly the probability that bin $i$ is empty, as discussed earlier. Applying Theorem 20.4 to the sum, we therefore obtain

$$\mathbb{E}[Y_n] = \sum_{i=1}^{n} \mathbb{E}[I_i] = n\left(1-\frac{1}{n}\right)^m,$$

a simple formula, quite easily derived. Let us see how it behaves in the special case $m = n$ (the same number of balls as bins). In this case we get $\mathbb{E}[Y_n] = n(1-1/n)^n$. Now the quantity $(1-1/n)^n$ can be approximated (for large enough values of $n$) by the number $1/e$. So we see that, for large $n$,

$$\mathbb{E}[Y_n] \approx \frac{n}{e} \approx 0.368\,n.$$

The bottom line is that, if we throw (say) 1000 balls into 1000 bins, the expected number of empty bins is about 368. (Remark: it is a standard fact that for any constant $c$, $(1+c/n)^n \to e^c$ as $n \to \infty$; we just used this fact in the special case $c = -1$. The approximation is actually very good even for quite small values of $n$ — try it yourself! E.g., for $n = 20$ we already get $(1-1/n)^n \approx 0.358$, which is very close to $1/e \approx 0.368$, and the approximation gets better and better for larger $n$.)
