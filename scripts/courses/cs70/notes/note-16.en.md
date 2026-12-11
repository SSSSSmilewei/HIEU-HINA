# Note 16: Introduction to Discrete Probability

> This page follows the official UC Berkeley CS70 notes (© UC Berkeley Regents, eecs70.org), lightly edited for clarity. For internal study use only.

## Introduction

Probability theory has its origins in gambling — analyzing card games, dice, roulette wheels. Today it is an essential tool in engineering and the sciences. No less so in EECS, where its use is widespread in algorithms, systems, control, signal processing, learning theory, and AI. Here are some typical statements that you might see concerning probability:

- The chance of getting a flush in a 5-card poker hand is about 2 in 1000.
- The chance that this randomized primality testing algorithm outputs "prime" when the input is not prime is at most one in a trillion.
- In this load-balancing scheme, the probability that any processor has to deal with more than 12 requests is negligible.
- The average time between system failures is about 3 days.
- There is a 30% chance of a magnitude 8.0 earthquake in Northern California before 2040.

Implicit in all such statements is the notion of an underlying probability space. This may be the result of a random experiment that we have ourselves constructed (as in statements 1, 2 and 3 above), or some model we build of the real world (as in statements 4 and 5 above). None of these statements makes sense unless we specify the probability space we are talking about; for this reason, statements like 5 (which are typically made without this context) are almost content-free.

In this note, we will try to understand all this more clearly. The first important notion here is that of a random experiment. We will start by introducing the space of all possible outcomes of the experiment, called a sample space. Each element of the sample space is assigned a probability, which tells us how likely the outcome is to occur when we actually perform the experiment.

## Random Experiments

Typically, a random experiment consists of drawing a sample of $k$ elements from a set $S$ of cardinality $n$. The possible outcomes of such an experiment are exactly the objects that we counted in Note 15. Recall from Note 15 that we considered four possible scenarios for counting, depending upon whether we sampled with or without replacement, and whether the order in which the $k$ elements are chosen does or does not matter. The same will be the case for our random experiments. The outcome of a random experiment is called a sample point, and the sample space (often denoted by $\Omega$) is the set of all possible outcomes of the experiment.

An example of such an experiment is tossing a coin 4 times. In this case, $S = \{H, T\}$ and we are drawing 4 elements with replacement. $HTHT$ is an example of a sample point, and the sample space $\Omega$ has 16 elements: HHHH, HHHT, HHTH, HHTT, HTHH, HTHT, HTTH, HTTT, THHH, THHT, THTH, THTT, TTHH, TTHT, TTTH, TTTT.

## Probability Spaces

A probability space is a sample space $\Omega$, together with a probability $\mathbb{P}[\omega]$ (often also denoted $\Pr[\omega]$) for each sample point $\omega$, such that:

- (Non-negativity) $0 \le \mathbb{P}[\omega] \le 1$ for all $\omega \in \Omega$.
- (Sum to 1) $\sum_{\omega \in \Omega} \mathbb{P}[\omega] = 1$, i.e., the sum of the probabilities over all outcomes is 1.

(Technically, $\mathbb{P}$ is a real-valued function on a certain collection of subsets of $\Omega$, and is called a probability measure.) The easiest way to assign probabilities to sample points is to do it uniformly: if $|\Omega| = N$, then $\mathbb{P}[\omega] = \frac{1}{N}$ for all $\omega \in \Omega$. For example, if we toss a fair coin 4 times, each of the 16 sample points is assigned probability $\frac{1}{16}$. We will see examples of non-uniform probability spaces soon.

After performing an experiment, we are often interested in knowing whether a certain event occurred. For example, we might be interested in the event that there were exactly 2 heads in four tosses of the coin. How do we formally define the concept of an event in terms of the sample space $\Omega$? The answer is to identify the event "exactly 2 heads" with the set of all those outcomes in which there are exactly two heads, namely $\{HHTT, HTHT, HTTH, THHT, THTH, TTHH\} \subset \Omega$. Hence, formally, an event $A$ is just a subset of the sample space $\Omega$, i.e., $A \subseteq \Omega$.

How should we define the probability of an event $A$? Naturally, we should just add up the probabilities of the sample points in $A$. For any event $A \subseteq \Omega$, we define the probability of $A$ to be

$$\mathbb{P}[A] = \sum_{\omega \in A} \mathbb{P}[\omega]$$

Note that $0 \le \mathbb{P}[A] \le 1$ for all $A \subseteq \Omega$, and $\mathbb{P}[\Omega] = 1$. The probability of getting exactly two heads in four coin tosses can be calculated using this definition as follows. The event $A$ consists of all sequences that have exactly two heads, and so $|A| = \binom{4}{2} = 6$. For this example, there are $2^4 = 16$ possible outcomes for flipping four coins. Thus, each sample point $\omega \in A$ has probability $\frac{1}{16}$; and since there are six sample points in $A$, we obtain $\mathbb{P}[A] = 6 \cdot \frac{1}{16} = \frac{3}{8}$.

## Examples

We will now look at examples of random experiments and their corresponding sample spaces, along with possible probability spaces and events.

### Coin Tosses

Suppose we have a coin with $\mathbb{P}[H] = p$ and $\mathbb{P}[T] = 1 - p$, and our experiment consists of flipping the coin 4 times. The sample space $\Omega$ consists of the sixteen possible sequences of $H$'s and $T$'s listed above.

The probability space depends on $p$. If $p = \frac{1}{2}$, the probabilities are assigned uniformly: the probability of each sample point is $\frac{1}{16}$. What if $p = \frac{2}{3}$? Then the probabilities are different. For example, $\mathbb{P}[HHHH] = \frac{2}{3} \times \frac{2}{3} \times \frac{2}{3} \times \frac{2}{3} = \frac{16}{81}$, while $\mathbb{P}[TTHH] = \frac{1}{3} \times \frac{1}{3} \times \frac{2}{3} \times \frac{2}{3} = \frac{4}{81}$. (Note: we have simply multiplied probabilities here; we will explain later why this is the correct thing to do for this example. It is NOT always OK to multiply probabilities like this.)

What type of events can we consider in this setting? Let $A$ be the event that all four coin tosses are the same. Then $A = \{HHHH, TTTT\}$: $HHHH$ has probability $\left(\frac{2}{3}\right)^4$ and $TTTT$ has probability $\left(\frac{1}{3}\right)^4$. Thus,

$$\mathbb{P}[A] = \left(\frac{2}{3}\right)^4 + \left(\frac{1}{3}\right)^4 = \frac{17}{81}$$

Next, consider the event $B$ that there are exactly two heads. The probability of any particular outcome with two heads (such as $HTHT$) is $\left(\frac{2}{3}\right)^2\left(\frac{1}{3}\right)^2$. How many such outcomes are there? There are $\binom{4}{2} = 6$ ways of choosing the positions of the heads, and these choices completely specify the sequence. So,

$$\mathbb{P}[B] = 6\left(\frac{2}{3}\right)^2\left(\frac{1}{3}\right)^2 = \frac{24}{81} = \frac{8}{27}$$

More generally, if we flip the coin $n$ times, we get a sample space $\Omega$ of cardinality $2^n$. The sample points are all possible length-$n$ sequences of $H$'s and $T$'s. If the coin has $\mathbb{P}[H] = p$, then any sequence of $n$ coin flips with exactly $r$ heads has probability $p^r(1-p)^{n-r}$.

Now consider the event $C$ that we get exactly $r$ heads when we flip the coin $n$ times. This event consists of exactly $\binom{n}{r}$ sample points, and each has probability $p^r(1-p)^{n-r}$. So,

$$\mathbb{P}[C] = \binom{n}{r} p^r (1-p)^{n-r}$$

Biased coin tossing sequences show up in many contexts: for example, they might model the behavior of $n$ independent trials of a faulty system, which fails each time with probability $p$.

### Rolling Dice

Consider rolling two fair dice. In this experiment, $\Omega = \{(i, j) : 1 \le i, j \le 6\}$. The probability space is uniform, i.e., all sample points have the same probability $\frac{1}{|\Omega|} = \frac{1}{36}$. Hence, the probability of any event $A$ is

$$\mathbb{P}[A] = \frac{|A|}{|\Omega|}$$

So, for uniform spaces, computing probabilities reduces to counting sample points! Now consider two events: the event $A$ that the sum of the dice is at least 10, and the event $B$ that there is at least one 6. By enumerating the sample points contained in each event, it can be easily shown that $|A| = 6$ and $|B| = 11$. Then, by the observation above, it follows that $\mathbb{P}[A] = \frac{6}{36} = \frac{1}{6}$ and $\mathbb{P}[B] = \frac{11}{36}$.

### Card Shuffling

Consider the random experiment of shuffling a deck of standard playing cards. Here, $\Omega$ is equal to the set of all $52!$ permutations of the deck. We assume that the probability space is uniform. (Note that we are really talking about an idealized mathematical model of shuffling here; in real life, there will always be a bit of bias in our shuffling. However, the mathematical model is close enough to be useful.) We can generalize this experiment to randomly "shuffling" $n$ items, for arbitrary $n$ (for card shuffling, $n = 52$).

For example, suppose we collect the homeworks of $n$ students in a class, then redistribute them randomly, one per student. The result is a random permutation of the homeworks, with each outcome having probability $\frac{1}{n!}$.

### Poker Hands

Here's another experiment: shuffling a deck of cards and dealing a poker hand. In this case, $S$ is the set of 52 cards, and our sample space $\Omega$ = {all possible poker hands}, which corresponds to choosing $k = 5$ objects without replacement from a set of size $n = 52$ where order does not matter. Hence, as we saw in Note 15,

$$|\Omega| = \binom{52}{5} = \frac{52 \times 51 \times 50 \times 49 \times 48}{5 \times 4 \times 3 \times 2 \times 1} = 2{,}598{,}960$$

Assuming that the deck is well shuffled, the probability of each outcome is equally likely, and we are therefore dealing with a uniform probability space. Let $A$ be the event that the poker hand is a flush. (For those who are not familiar with poker, a flush is a hand in which all cards have the same suit, say Hearts.) Since the probability space is uniform, computing $\mathbb{P}[A]$ reduces to simply computing $|A|$, the number of poker hands that are flushes. There are 13 cards in each suit, so the number of flushes in each suit is $\binom{13}{5}$, and the total number of flushes is therefore $4\binom{13}{5}$. Then we have

$$\mathbb{P}[\text{hand is a flush}] = \frac{4\binom{13}{5}}{\binom{52}{5}} = 4 \times \frac{13 \cdot 12 \cdot 11 \cdot 10 \cdot 9}{52 \cdot 51 \cdot 50 \cdot 49 \cdot 48} \approx 0.002$$

This is the "about 2 in 1000" figure quoted in the introduction.

### Balls and Bins

In this experiment, we will throw 20 (labeled) balls into 10 (labeled) bins. Assume that each ball is equally likely to land in any bin, regardless of what happens to the other balls. If you wish to understand this situation in terms of sampling a sequence of $k$ elements from a set $S$ of cardinality $n$: the set $S$ consists of the 10 bins, and we are sampling with replacement $k = 20$ times. The order of sampling matters, since the balls are labeled.

The sample space $\Omega$ is equal to $\{(b_1, b_2, \ldots, b_{20}) : 1 \le b_i \le 10 \text{ for each } i = 1, \ldots, 20\}$, where the component $b_i$ denotes the bin in which ball $i$ lands. The cardinality $|\Omega|$ of the sample space is equal to $10^{20}$, since each element $b_i$ in the sequence has 10 possible choices and there are 20 elements in the sequence. More generally, if we throw $m$ balls into $n$ bins, we have a sample space of size $n^m$. The probability space is uniform; as we said earlier, each ball is equally likely to land in any bin.

Let $A$ be the event that bin 1 is empty. Since the probability space is uniform, we simply need to count how many outcomes have this property. This is exactly the number of ways all 20 balls can fall into the remaining nine bins, which is $9^{20}$. Hence,

$$\mathbb{P}[\text{bin 1 is empty}] = \frac{9^{20}}{10^{20}} = \left(\frac{9}{10}\right)^{20} \approx 0.12$$

Let $B$ be the event that bin 1 contains at least one ball. This event is the complement $\overline{A}$ of $A$, i.e., it consists of precisely those sample points which are not in $A$. So $\mathbb{P}[B] = 1 - \mathbb{P}[A] \approx 0.88$. More generally, if we throw $m$ balls into $n$ bins, we have:

$$\mathbb{P}[\text{bin 1 is empty}] = \left(\frac{n-1}{n}\right)^{m} = \left(1 - \frac{1}{n}\right)^{m}$$

As we shall see, balls and bins is another probability space that shows up very often in Computer Science: for example, we can think of it as modeling a load-balancing scheme, in which each job is sent to a random processor.

It is also a more general model for problems we have previously considered. For example, flipping a fair coin 4 times is the special case in which the number of balls ($m$) is 4 and the number of bins ($n$) is 2; rolling two dice is the special case in which $m = 2$ and $n = 6$.

### Birthday Paradox

The "birthday paradox" is a remarkable phenomenon that examines the chances that two people in a group have the same birthday. It is a "paradox" not because of a logical contradiction, but because it goes against intuition. For ease of calculation, we take the number of days in a year to be 365. Then $S = \{1, \ldots, 365\}$, and the random experiment consists of drawing a sample of $n$ elements from $S$ with replacement, where the elements are the birth dates of $n$ people in a group. Then $|\Omega| = 365^n$. This is because each sample point is a sequence of possible birthdays for $n$ people; there are $n$ points in the sequence and each point has 365 possible values.

Let $A$ be the event that at least one pair of people have the same birthday. If we want to determine $\mathbb{P}[A]$, it might be simpler to instead compute the probability of the complement $\overline{A}$ of $A$, where $\overline{A}$ is the event that no two people have the same birthday. Since $\mathbb{P}[A] = 1 - \mathbb{P}[\overline{A}]$, we can then easily compute $\mathbb{P}[A]$. We are again working in a uniform probability space, so we just need to determine $|\overline{A}|$: the number of ways for no two people to have the same birthday. There are 365 choices for the first person, 364 for the second, ..., $365 - n + 1$ choices for the $n$-th person, for a total of $365 \times 364 \times \cdots \times (365 - n + 1)$. This is simply an application of the First Rule of Counting from Note 15: we are sampling without replacement (since we need to avoid collisions) and the order matters. In summary, we have

$$\mathbb{P}[\overline{A}] = \frac{365 \times 364 \times \cdots \times (365-n+1)}{365^n}$$

$$\mathbb{P}[A] = 1 - \frac{365 \times 364 \times \cdots \times (365-n+1)}{365^n}$$

Of course, as $n$ increases, $\mathbb{P}[A]$ increases. In fact, with $n = 23$ people, you should be willing to bet that at least one pair of people have the same birthday, since then $\mathbb{P}[A]$ is larger than 50%. For $n = 60$ people, $\mathbb{P}[A]$ is over 99%.

## Summary

The Birthday Paradox example well illustrates the importance of doing probability calculations systematically, rather than "intuitively." Recall the key steps in all our calculations:

- What is the sample space (i.e., the experiment and its set of possible outcomes)?
- What is the probability of each outcome (sample point)?
- What is the event we are interested in (i.e., which subset of the sample space)?
- Finally, compute the probability of the event by adding up the probabilities of the sample points contained in it.

Whenever you meet a probability problem, you should always go back to these basics to avoid potential pitfalls. We'll see more such counterintuitive problems later.
