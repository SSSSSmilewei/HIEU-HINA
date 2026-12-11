# Note 19: Random Variables: Distribution and Expectation

> This page follows the official UC Berkeley CS70 notes (© UC Berkeley Regents, eecs70.org), lightly edited for clarity. For internal study use only.

## Introduction

Recall our setup of a probabilistic experiment as a procedure of drawing a sample from a set of possible values, and assigning a probability to each possible outcome of the experiment. For example, if we toss a fair coin $n$ times, then there are $2^n$ possible outcomes, each of which is equally likely and has probability $1/2^n$. Now suppose we want to make a measurement in our experiment. For example, we can ask: what is the number of heads in $n$ coin tosses? Call this number $X$. Of course, $X$ is not a fixed number; it depends on the actual sequence of coin flips that we obtain. For example, if $n = 4$ and we observe the outcome $\omega = \mathrm{HTHH}$, then $X = 3$; whereas if we observe the outcome $\omega = \mathrm{HTHT}$, then $X = 2$. In this example of $n$ coin tosses, we only know that $X$ is an integer between $0$ and $n$, but we do not know its exact value until we observe which outcome of the $n$ coin flips is realized and count how many heads there are. Because every possible outcome is assigned a probability, the value $X$ also carries with it a probability for each possible value it can take. The table below lists all the possible values $X$ can take in the example of $n = 4$ coin tosses, along with their respective probabilities.

| Outcome $\omega$ | Value of $X$ (# heads) | Probability of occurring |
| --- | --- | --- |
| TTTT | $0$ | $1/16$ |
| HTTT, THTT, TTHT, TTTH | $1$ | $4/16$ |
| HHTT, HTHT, HTTH, THHT, THTH, TTHH | $2$ | $6/16$ |
| HHHT, HHTH, HTHH, THHH | $3$ | $4/16$ |
| HHHH | $4$ | $1/16$ |

Such a value $X$ that depends on the outcome of the probabilistic experiment is called a **random variable** (abbreviated r.v.). As we saw in the example above, a random variable $X$ typically does not have a definitive value, but instead only has a probability distribution over the set of possible values $X$ can take — which is why it is called random. So the question "What is the number of heads in $n$ coin tosses?" does not exactly make sense, because the answer $X$ is a random variable. But the question "What is the typical number of heads in $n$ coin tosses?" does make sense — it is asking for the average value of $X$ (the number of heads) if we repeat the experiment of tossing $n$ coins multiple times. This average value is called the **expectation** of $X$, and it is one of the most useful summaries (also called statistics) of an experiment.

## Random Variables

Before we formalize the notions above, let us consider another example to reinforce our conceptual understanding of a random variable.

**Example: Fixed Points of Permutations.** Question: Suppose we collect the homeworks of $n$ students, randomly shuffle them, and return them to the students. How many students receive their own homework?

Here the probability space consists of all $n!$ permutations of the homeworks, each with equal probability $1/n!$. If we label the homeworks as $1, 2, \ldots, n$, then each sample point is a permutation $\pi = (\pi_1, \ldots, \pi_n)$, where $\pi_i$ is the homework that is returned to the $i$th student. We call $i$ a **fixed point** of $\pi$ if $\pi_i = i$, i.e., if student $i$ receives their own homework.

As in the coin flipping case above, our question does not have a simple numerical answer (such as 4), because the answer depends on the particular permutation we choose (i.e., on the sample point). Let us call the number of fixed points $X_n$, which is a random variable taking values in the set $\{0, 1, 2, \ldots, n\}$. (Actually the value $X_n = n-1$ is not possible: why? Hint: if $n-1$ students all receive their own homeworks, then the one remaining homework must also be returned to its owner.)

**Definition 19.1 (Random Variable).** A random variable $X$ on a sample space $\Omega$ is a function $X\colon \Omega \to \mathbb{R}$ that assigns to each sample point $\omega \in \Omega$ a real number $X(\omega)$.

Until further notice, we will restrict our attention to random variables that are **discrete**, i.e., they take values in a range that is finite or countably infinite. This means that even though we define $X$ to map $\Omega$ to $\mathbb{R}$, the actual set of values $\{X(\omega) : \omega \in \Omega\}$ that $X$ takes is a discrete subset of $\mathbb{R}$.

The term "random variable" is really something of a misnomer: it is a function, so there is nothing random about it, and it is definitely not a variable! What is random is which sample point of the experiment is realized, and hence the value that the random variable maps the sample point to. A random variable can be visualized as a map from the sample space $\Omega$ to the real line $\mathbb{R}$. For example, when the sample space consists of all 6 permutations of $\{1, 2, 3\}$, the random variable "$X_3$ = number of fixed points" maps $\pi = 123$ to 3, maps each of $\pi = 132$, $213$, $321$ to 1, and maps $\pi = 231$, $312$ to 0.

**Exercise.** By completing the table below, show that the only possible values for the r.v. $X_3$ are $0$, $1$ and $3$, and that their probabilities are $1/3$, $1/2$ and $1/6$, respectively.

| Permutation $\pi$ | Number of fixed points $X_3$ |
| --- | --- |
| 123 | $3$ |
| 132 | $1$ |
| 213 | $1$ |
| 231 | $0$ |
| 312 | $0$ |
| 321 | $1$ |

Counting: there are 2 permutations with $X_3 = 0$ ($231$, $312$), 3 permutations with $X_3 = 1$ ($132$, $213$, $321$), and 1 permutation with $X_3 = 3$ ($123$). Hence $\mathbb{P}[X_3 = 0] = 2/6 = 1/3$, $\mathbb{P}[X_3 = 1] = 3/6 = 1/2$, and $\mathbb{P}[X_3 = 3] = 1/6$; all other values have probability 0.

## Probability Distribution

When we introduced the basic probability space in an earlier note, we defined two things:

1. The sample space $\Omega$, consisting of all the possible outcomes (sample points) of the experiment.
2. The probability of each of the sample points.

Analogously, there are two important things about any random variable:

1. The set of values that it can take.
2. The probabilities with which it takes on these values.

Since a random variable is defined on a probability space, we can calculate these probabilities given the probabilities of the sample points. Let $a$ be any number in the range of a random variable $X$. Then the set

$$\{\omega \in \Omega : X(\omega) = a\}$$

is an event in the sample space (because it is a subset of $\Omega$). We usually abbreviate this event to simply "$X = a$". Since $X = a$ is an event, we can talk about its probability, $\mathbb{P}[X = a]$. The collection of these probabilities, for all possible values of $a$, is known as the distribution of the random variable $X$.

**Definition 19.2 (Distribution).** The distribution of a discrete random variable $X$ is the collection of values $\{(a, \mathbb{P}[X = a]) : a \in \mathcal{A}\}$, where $\mathcal{A}$ is the set of all possible values taken by $X$.

Thus, the distribution of the random variable $X$ in our permutation example above is:

$$\mathbb{P}[X=0]=\frac{1}{3},\qquad \mathbb{P}[X=1]=\frac{1}{2},\qquad \mathbb{P}[X=3]=\frac{1}{6}.$$

If needed, we may also write $\mathbb{P}[X = a] = 0$ for all other values of $a$. The distribution of a random variable can be visualized as a bar diagram: the horizontal axis represents the values that the random variable can assume, and the height of the bar at a value $a$ is the probability $\mathbb{P}[X = a]$. Each of these probabilities can be computed from the probability of the corresponding event in the sample space.

Note that the collection of events $X = a$, for $a \in \mathcal{A}$, satisfies two important properties:

- Any two events $X = a_1$ and $X = a_2$ with $a_1 \neq a_2$ are disjoint.
- The union of all these events is equal to the entire sample space $\Omega$.

The collection of events thus forms a partition of the sample space. Both properties follow directly from the fact that $X$ is a function defined on $\Omega$, i.e., $X$ assigns a unique value to each and every possible sample point in $\Omega$. So when we sum up the probabilities of the events $X = a$, we are really summing up the probabilities of all the sample points, giving us a total of exactly 1.

## Expectation

The distribution of a r.v. contains all the information about the r.v. In most applications, however, the complete distribution of a r.v. is very hard to calculate. For example, consider the homework permutation example with $n = 20$: in principle, we would have to enumerate $20! \approx 2.4 \times 10^{18}$ sample points, compute the value of $X$ at each one, and count the number of points at which $X$ takes on each of its possible values (though in practice we could streamline this calculation a bit)! Moreover, even when we can compute the complete distribution of a r.v., it is often not very informative.

For these reasons, we seek to summarize the distribution into a more compact, convenient form that is also easier to compute. The most widely used such form is the **expectation** (or mean or average) of the r.v.

**Definition 19.3 (Expectation).** The expectation of a discrete random variable $X$ is defined as

$$\mathbb{E}[X] = \sum_{a\in\mathcal{A}} a \times \mathbb{P}[X=a],$$

where the sum is over all possible values taken by the r.v.

**Technical Note.** Expectation is well defined provided that the sum on the right hand side is absolutely convergent, i.e., $\sum_{a\in\mathcal{A}} |a| \times \mathbb{P}[X=a] < \infty$. There are discrete random variables for which expectations do not exist, such as the r.v. $X$ with distribution $\mathbb{P}[X = i] = 6/(\pi^2 i^2)$ for all positive integers $i$. (The factor $6/\pi^2$ is there to make the probabilities sum to 1, since $\sum_{i=1}^{\infty} 1/i^2 = \pi^2/6$.)

For our simpler permutation example with only 3 students, the expectation is

$$\mathbb{E}[X] = \left(0\times\frac{1}{3}\right) + \left(1\times\frac{1}{2}\right) + \left(3\times\frac{1}{6}\right) = \frac{1}{2} + \frac{1}{2} = 1,$$

That is, the expected number of fixed points in a permutation of three items is exactly 1.

The expectation can be seen in some sense as a "typical" value of the r.v. (though note that $\mathbb{E}[X]$ may not actually be a value that $X$ can take). The question of how typical the expectation is for a given r.v. is a very important one that we shall return to in a later lecture.

Here is a physical interpretation of the expectation of a random variable: imagine carving out a wooden cutout figure of the probability distribution. Then the expected value of the distribution is the balance point of this object (directly below its center of gravity).

### Examples of Expectation

**1. A single die.** Throw a fair die once and let $X$ be the number that comes up. Then $X$ takes on values $1, 2, \ldots, 6$, each with probability $1/6$, so

$$\mathbb{E}[X] = \frac{1}{6}(1+2+3+4+5+6) = \frac{21}{6} = \frac{7}{2}.$$

Note that $X$ never actually takes on its expected value $7/2$.

**2. Two dice.** Throw two fair dice and let $X$ be the sum of their scores. The distribution of $X$ is

| $a$ | $2$ | $3$ | $4$ | $5$ | $6$ | $7$ | $8$ | $9$ | $10$ | $11$ | $12$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $\mathbb{P}[X=a]$ | $1/36$ | $2/36$ | $3/36$ | $4/36$ | $5/36$ | $6/36$ | $5/36$ | $4/36$ | $3/36$ | $2/36$ | $1/36$ |

The expectation is therefore

$$\mathbb{E}[X] = \left(2\times\frac{1}{36}\right) + \left(3\times\frac{2}{36}\right) + \left(4\times\frac{3}{36}\right) + \cdots + \left(12\times\frac{1}{36}\right) = 7.$$

**3. Roulette.** A roulette wheel is spun (recall that a roulette wheel has 38 slots: the numbers $1, 2, \ldots, 36$, half of which are red and half black, plus 0 and 00, which are green). You bet one dollar on Black: if a black number comes up, you receive your stake plus one dollar; otherwise you lose your stake. Let $X$ be your net winnings in one game. Then $X$ can take on the values $+1$ and $-1$, with $\mathbb{P}[X = 1] = 18/38$ and $\mathbb{P}[X = -1] = 20/38$. Thus,

$$\mathbb{E}[X] = \left(1\times\frac{18}{38}\right) + \left(-1\times\frac{20}{38}\right) = -\frac{1}{19},$$

i.e., you expect to lose about a nickel per game. Notice how the zeros tip the balance in favor of the casino!

## Bernoulli Distribution

A simple yet very useful probability distribution is the **Bernoulli distribution** of a random variable which takes values in $\{0, 1\}$:

$$\mathbb{P}[X=i] = \begin{cases} p, & \text{if } i = 1, \\ 1-p, & \text{if } i = 0, \end{cases}$$

where $0 \le p \le 1$. We say that $X$ is distributed as a Bernoulli random variable with parameter $p$, and write

$$X \sim \mathrm{Bernoulli}(p) \qquad \text{or} \qquad X \sim \mathrm{Ber}(p).$$

## Binomial Distribution

Let us return to our coin tossing example above, where we defined our random variable $X$ to be the number of heads. More formally, consider the random experiment consisting of $n$ independent tosses of a biased coin that shows $H$ with probability $p$. Each sample point $\omega$ is a sequence of tosses, and $X(\omega)$ is defined to be the number of heads in $\omega$. For example, when $n = 3$, $X(\mathrm{THH}) = 2$.

To compute the distribution of $X$, we first enumerate the possible values that $X$ can take: they are simply $0, 1, \ldots, n$. Then we compute the probability of each event $X = i$ for $i = 0, 1, \ldots, n$. The probability of the event $X = i$ is the sum of the probabilities of all the sample points with exactly $i$ heads (for example, if $n = 3$ and $i = 2$, there would be three such sample points: $\mathrm{HHT}$, $\mathrm{HTH}$, $\mathrm{THH}$). Any such sample point has probability $p^i (1-p)^{n-i}$, since the coin flips are independent, and there are exactly $\binom{n}{i}$ of these sample points. Hence,

$$\mathbb{P}[X=i] = \binom{n}{i} p^i (1-p)^{n-i}, \qquad \text{for } i = 0, 1, \ldots, n.$$

This distribution, called the **binomial distribution**, is one of the most important distributions in probability. A random variable with this distribution is called a binomial random variable, and we write

$$X \sim \mathrm{Bin}(n, p),$$

where $n$ denotes the number of trials and $p$ the probability of success (observing a head in the example). The plot of a binomial distribution is unimodal: for example, when $n = 9$ and $p = 1/2$ it is roughly symmetric, while for very large $n$ and very small $p$ it has a long right tail.

Due to the properties of $X$ mentioned above, it must be the case that $\sum_{i=0}^{n} \mathbb{P}[X = i] = 1$, which implies that

$$\sum_{i=0}^{n} \binom{n}{i} p^i (1-p)^{n-i} = 1.$$

This provides a probabilistic proof of the Binomial Theorem, which we saw combinatorially in an earlier note, for $a = p$ and $b = 1-p$.

Although we define the binomial distribution in terms of an experiment involving tossing coins, this distribution is useful for modeling many real-world problems. Consider, for example, the error correction problem studied earlier. Recall that we wanted to encode $n$ packets into $n + k$ packets such that the recipient can reconstruct the original $n$ packets from any $n$ packets received. But in practice, the number of packet losses is random, so how do we choose $k$, the amount of redundancy? If we model each packet getting lost with probability $p$ and the losses as independent, then if we transmit $n + k$ packets, the number of packets received is a random variable $X$ with binomial distribution: $X \sim \mathrm{Bin}(n+k,\ 1-p)$ (we are tossing a coin $n + k$ times, and each coin turns out to be a head — a packet received — with probability $1 - p$). So the probability of successfully decoding the original data is

$$\mathbb{P}[X \ge n] = \sum_{i=n}^{n+k} \mathbb{P}[X=i] = \sum_{i=n}^{n+k} \binom{n+k}{i} (1-p)^i p^{n+k-i}.$$

Given fixed $n$ and $p$, we can choose $k$ such that this probability is no less than, say, 0.99.

## Uniform Distribution

Suppose $X$ is a uniform random variable on the set $\{1, \ldots, n\}$, written $X \sim \mathrm{Uniform}\{1, \ldots, n\}$, so $X$ takes on values $1, \ldots, n$ with equal probability $1/n$. The mean of $X$ is given by

$$\mathbb{E}[X] = \frac{n+1}{2}.$$

## Geometric Distribution

Consider repeatedly tossing a biased coin with Heads probability $p$. Let $X$ denote the number of tosses until the first Head appears. Then $X$ is a random variable that takes values in $\mathbb{Z}^+$, the set of positive integers. The event that $X = i$ is equal to the event of observing Tails for the first $i - 1$ tosses and getting a Head on the $i$th toss, which occurs with probability $(1-p)^{i-1} p$. Such a random variable is called a **geometric random variable**. Note that $X$ is unbounded: for any positive integer $i$ (no matter how large), there is some positive probability that $X = i$.

The geometric distribution frequently occurs in applications because we are often interested in how long we have to wait before a certain event happens: how many runs before the system fails, how many shots before one is on target, how many poll samples before we find a Democrat, how many retransmissions of a packet before it successfully reaches its destination, etc.

**Definition 19.4 (Geometric Distribution).** A random variable $X$ for which

$$\mathbb{P}[X=i] = (1-p)^{i-1} p, \qquad \text{for } i = 1, 2, 3, \ldots$$

is said to have the **geometric distribution** with parameter $p$. This is abbreviated as $X \sim \mathrm{Geometric}(p)$ or $X \sim \mathrm{Geom}(p)$.

As a quick check, we can verify that the total probability of $X$ is equal to 1:

$$\sum_{i=1}^{\infty} \mathbb{P}[X=i] = \sum_{i=1}^{\infty} (1-p)^{i-1} p = p \sum_{i=1}^{\infty} (1-p)^{i-1} = p \times \frac{1}{1-(1-p)} = 1,$$

where in the second-to-last step we have used the formula for the sum of a geometric series. If we plot the distribution of $X$ (i.e., the values $\mathbb{P}[X = i]$ against $i$), we get a curve that decreases monotonically by a factor of $1 - p$ at each step.

### Memoryless Property

The geometric distribution has a special property called **memorylessness**. (This property is shared by the exponential distribution, the continuous analog of the geometric distribution, which we will cover in a future note; indeed, these are the only two distributions that are memoryless.) To get some intuition for this property, suppose we revisit our motivational example of repeatedly tossing a biased coin with Heads probability $p$, and let $X$ denote the number of tosses until the first Head appears. Thus $X \sim \mathrm{Geometric}(p)$. As we have seen, more than $n$ tosses are needed before the first Head exactly when the first $n$ tosses are all Tails, so $\mathbb{P}[X > n] = (1-p)^n$. What if we have already tossed the coin $m$ times without getting a Head? What is the probability that we need more than $n$ additional tosses before getting our first Head? We can calculate this probability using conditional probability:

$$\mathbb{P}[X > n+m \mid X > m] = \frac{\mathbb{P}[X > n+m]}{\mathbb{P}[X > m]} = \frac{(1-p)^{n+m}}{(1-p)^m} = (1-p)^n = \mathbb{P}[X > n].$$

This gives us the formal statement of the memoryless property of geometric distributions:

$$\mathbb{P}[X > n+m \mid X > m] = \mathbb{P}[X > n].$$

The geometric distribution is memoryless in the sense that the length of time we have already been waiting does not affect the additional time we have to wait until we get our first Head. (This, of course, defies the "common wisdom" that if we have tossed a coin ten times and it has come up Tails every time, then surely it is more likely to come up Heads on the 11th toss!)

## Expectation of a Geometric Random Variable

Let us now compute $\mathbb{E}[X]$. Applying the definition of expectation directly gives us:

$$\mathbb{E}[X] = \sum_{i=1}^{\infty} i \times \mathbb{P}[X=i] = p \sum_{i=1}^{\infty} i(1-p)^{i-1}.$$

However, the final summation is a little tricky to evaluate (though it can be done). Instead, we will use the following alternative formula for expectation that simplifies the calculation and is useful in its own right.

**Theorem 19.1 (Tail Sum Formula).** Let $X$ be a random variable that takes values in $\{0, 1, 2, \ldots\}$. Then

$$\mathbb{E}[X] = \sum_{i=1}^{\infty} \mathbb{P}[X \ge i].$$

**Proof.** For notational convenience, let us write $p_i = \mathbb{P}[X = i]$, for $i = 0, 1, 2, \ldots$. From the definition of expectation, we have

$$\mathbb{E}[X] = (0\times p_0) + (1\times p_1) + (2\times p_2) + (3\times p_3) + (4\times p_4) + \cdots$$

Expanding each term $j \times p_j$ into $j$ copies of $p_j$ and regrouping the terms into convenient infinite sums:

$$\mathbb{E}[X] = (p_1+p_2+p_3+p_4+\cdots) + (p_2+p_3+p_4+\cdots) + (p_3+p_4+\cdots) + (p_4+\cdots) + \cdots$$

Each infinite sum in the regrouped expression is exactly the probability that $X \ge i$, so the next line reads $\mathbb{P}[X \ge 1] + \mathbb{P}[X \ge 2] + \mathbb{P}[X \ge 3] + \mathbb{P}[X \ge 4] + \cdots$ (you should check that you understand how this line follows from the previous one). Let us repeat the proof more formally, this time using more compact mathematical notation:

$$\mathbb{E}[X] = \sum_{j=1}^{\infty} j\times\mathbb{P}[X=j] = \sum_{j=1}^{\infty}\sum_{i=1}^{j}\mathbb{P}[X=j] = \sum_{i=1}^{\infty}\sum_{j=i}^{\infty}\mathbb{P}[X=j] = \sum_{i=1}^{\infty}\mathbb{P}[X \ge i],$$

where the third equality follows from interchanging the order of summations. □

We can now use Theorem 19.1 to compute $\mathbb{E}[X]$ more easily.

**Theorem 19.2.** For $X \sim \mathrm{Geometric}(p)$, we have $\mathbb{E}[X] = 1/p$.

**Proof.** The key observation is that for a geometric random variable $X$,

$$\mathbb{P}[X \ge i] = (1-p)^{i-1}, \qquad \text{for } i = 1, 2, \ldots$$

We can obtain this simply by summing $\mathbb{P}[X = j]$ for $j \ge i$. Another way of seeing this is to note that the event "$X \ge i$" means at least $i$ tosses are required, which is equivalent to saying that the first $i - 1$ tosses are all Tails — and the probability of this event is precisely $(1-p)^{i-1}$. Plugging this tail probability into the Tail Sum Formula, we get

$$\mathbb{E}[X] = \sum_{i=1}^{\infty} \mathbb{P}[X \ge i] = \sum_{i=1}^{\infty} (1-p)^{i-1} = \frac{1}{1-(1-p)} = \frac{1}{p},$$

where we have used the formula for geometric series. □

(Note: the original note says "plugging (3) into Theorem 19.1" at this point; the equation number (3) is a typo there, and it refers to the tail probability $\mathbb{P}[X \ge i] = (1-p)^{i-1}$ above.)

So, the expected number of tosses of a biased coin until the first Head appears is $1/p$. Thus for a fair coin, the expected number of tosses until the first Head is 2 (but of course the actual number of tosses can be any positive integer).
