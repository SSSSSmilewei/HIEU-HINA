# Note 26: Finite Markov Chains

> This page follows the official UC Berkeley CS70 notes (© UC Berkeley Regents, eecs70.org), lightly edited for clarity. For internal study use only.

## Introduction

Markov chains are models of random motion in a finite or countable set. These models are powerful because they capture a vast array of systems that we encounter in applications. Yet the models are simple, in that many of their properties can often be determined using elementary matrix algebra. In this course, we limit the discussion to the case of finite Markov chains, i.e., motions in a finite set.

Imagine the following scenario. You flip a fair coin until you get two consecutive heads. How many times do you have to flip the coin, on average? You roll a balanced six-sided die until the sum of the last two rolls is 8. How many times do you have to roll the die, on average?

As another example, say that you play a game of heads-or-tails using a biased coin that yields heads with probability 0.48. You start with $10. At each step, if the flip yields heads, you earn $1; otherwise, you lose $1. What is the probability that you reach $100 before $0? How long does it take until you reach either $100 or $0?

You try to go up a ladder that has 20 rungs. At each time step, you succeed in going up one rung with probability 0.9. Otherwise, you fall back to the ground. How many time steps does it take you to reach the top of the ladder, on average?

You look at a web page, then select randomly one of the links on that page, with equal probabilities. You then repeat on the next page you visit, and so on. As you keep browsing the web in this way, what fraction of the time do you open a given page? How long does it take until you reach a particular page? How likely is it that you visit a given page before another given page?

All of these questions can be answered using the methods of Markov chains, as we explain in this note. The official course site also recommends an interactive visualization of Markov chains (setosa.io/ev/markov-chains/): playing with its transition probabilities is a great way to build intuition for this topic.

## A First Example

Figure 1 in the official note illustrates a simple Markov chain. It describes a random motion in the set $\{0, 1\}$. The position at time $n = 0, 1, 2, \ldots$ is $X_n \in \{0, 1\}$; we call $X_n$ the state of the Markov chain at step (or time) $n$. The set $\{0, 1\}$ is the state space, i.e., the set of possible values of the state. The motion, i.e., the time evolution, of $X_n$ follows the rules below. One is given a number $a \in [0, 1]$ and two nonnegative numbers $\pi_0(0)$ and $\pi_0(1)$ that add up to 1.

$$\mathbb{P}[X_0 = 0] = \pi_0(0), \qquad \mathbb{P}[X_0 = 1] = \pi_0(1)$$

That is, the initial state $X_0$ is equal to 0 with probability $\pi_0(0)$, and to 1 otherwise. Then, for $n \ge 0$, the transition rules are:

$$\begin{aligned}
\mathbb{P}[X_{n+1} = 0 \mid X_n = 0, X_{n-1}, \ldots, X_0] &= 1 - a,\\
\mathbb{P}[X_{n+1} = 1 \mid X_n = 0, X_{n-1}, \ldots, X_0] &= a,\\
\mathbb{P}[X_{n+1} = 0 \mid X_n = 1, X_{n-1}, \ldots, X_0] &= a,\\
\mathbb{P}[X_{n+1} = 1 \mid X_n = 1, X_{n-1}, \ldots, X_0] &= 1 - a.
\end{aligned}$$

These rules specify the transition probabilities of the Markov chain. The first two rules say that if the chain is in state 0 at step $n$, then at the next step it stays in 0 with probability $1 - a$ and moves to 1 with probability $a$, regardless of what happened in the previous steps; the last two rules are similar. A picture like Figure 1 is called the state transition diagram of the Markov chain: each state is drawn as a circle, and each labeled arrow represents a possible one-step transition, so the diagram captures the transition probabilities in graphical form.

The key property of a Markov chain is that it is amnesic: at step $n$, it forgets what it did before getting to the current state, and its future steps depend only on that current state. Here is one way to think of the rules of motion: when the Markov chain gets to state 0, it flips a coin with heads probability $a$ — if the outcome is H it goes to state 1; otherwise it stays in state 0 and flips the coin again. The situation is similar when the chain gets to state 1.

An equivalent, more compact way of describing a Markov chain is its transition probability matrix $P$, which for the above chain is given by

$$P(0, 0) = 1 - a; \quad P(0, 1) = a; \quad P(1, 0) = a; \quad P(1, 1) = 1 - a,$$

that is,

$$P = \begin{bmatrix} 1-a & a \\ a & 1-a \end{bmatrix}.$$

Hence,

$$\mathbb{P}[X_{n+1} = j \mid X_n = i, X_{n-1}, \ldots, X_0] = P(i,j), \quad n \ge 0, \ i, j \in \{0, 1\}.$$

Figure 2 in the official note shows some simulations of this Markov chain with different values of $a$. When $a = 0.1$, it is unlikely that the state of the chain changes in one step: as the figure shows, the chain spends many steps in one state before switching. For larger values of $a$, the state changes more frequently. Note that, by symmetry, over the long term the chain spends half of the time in each state. (More about this phenomenon later.)

## A Second Example

Figure 3 in the official note shows the state transition diagram of a small web browsing experiment. Each state represents a web page. The arrows out of a state correspond to the links on that page that point to other pages. The transition probabilities are not indicated on the figure; the model is that each outgoing link from a particular page is equally likely. Concretely, page A links to B and D, page B links to C, page C links to A, page D links to A, B and E, and page E links to B and C. With rows/columns indexed by states A, B, C, D, E respectively, the figure corresponds to the following transition probability matrix:

$$P = \begin{bmatrix} 0 & \frac{1}{2} & 0 & \frac{1}{2} & 0 \\ 0 & 0 & 1 & 0 & 0 \\ 1 & 0 & 0 & 0 & 0 \\ \frac{1}{3} & \frac{1}{3} & 0 & 0 & \frac{1}{3} \\ 0 & \frac{1}{2} & \frac{1}{2} & 0 & 0 \end{bmatrix}$$

Figure 4 in the official note shows a simulation of this five-state chain. Later in this note we use it to compute two quantities: the long-run fraction of time spent on each page, and the average number of steps needed to reach page E for the first time starting from page A.

## Finite Markov Chains

We define a general finite Markov chain as follows. The state space is $\mathcal{X} = \{1, 2, \ldots, K\}$ for some finite $K$. The transition probability matrix $P$ is a $K \times K$ matrix such that

$$P(i,j) \ \ge\ 0, \ \forall i, j \in \mathcal{X}; \qquad \sum_{j=1}^{K} P(i,j) = 1, \ \forall i \in \mathcal{X}.$$

The initial distribution is a vector $\pi_0 = \{\pi_0(i) \mid i \in \mathcal{X}\}$, where $\pi_0(i) \ge 0$ for all $i \in \mathcal{X}$ and the components of $\pi_0$ add up to 1. (In many applications, $\pi_0$ is concentrated on a single state, i.e., $\pi_0(i) = 1$ for some $i$, which corresponds to starting deterministically in state $i$.) One then defines the random sequence $\{X_n \mid n = 0, 1, 2, \ldots\}$ by

$$\mathbb{P}[X_0 = i] = \pi_0(i), \ \forall i \in \mathcal{X}; \qquad \mathbb{P}[X_{n+1} = j \mid X_n = i, X_{n-1}, \ldots, X_0] = P(i,j), \ \forall n \ge 0, \ \forall i, j \in \mathcal{X}.$$

Note that, applying the chain rule of conditional probabilities and then the definition above,

$$\mathbb{P}[X_0 = i_0, X_1 = i_1, \ldots, X_n = i_n] = \pi_0(i_0)\, P(i_0, i_1) \cdots P(i_{n-1}, i_n).$$

Consequently, summing over $i_0, \ldots, i_{n-1}$,

$$\mathbb{P}[X_n = i_n] = \sum_{i_0, \ldots, i_{n-1}} \pi_0(i_0)\, P(i_0, i_1) \cdots P(i_{n-1}, i_n) = [\pi_0 P^n](i_n),$$

where the last expression denotes the $i_n$ component of the product of the row vector $\pi_0$ times the $n$th power of the matrix $P$. If we designate by $\pi_n$ the distribution of $X_n$, so that $\mathbb{P}[X_n = i] = \pi_n(i)$, then the last derivation proves the following result.

**Theorem 26.1.** For all $n \ge 0$, one has

$$\pi_n = \pi_0 P^n.$$

In particular, if $\pi_0(i) = 1$ for some $i$, then $\pi_n(j) = P^n(i,j) = \mathbb{P}[X_n = j \mid X_0 = i]$. For the two-state Markov chain of Figure 1, one can verify that (see the Appendix for the calculations):

$$P^n = \begin{bmatrix} \frac{1}{2} + \frac{1}{2}(1-2a)^n & \frac{1}{2} - \frac{1}{2}(1-2a)^n \\ \frac{1}{2} - \frac{1}{2}(1-2a)^n & \frac{1}{2} + \frac{1}{2}(1-2a)^n \end{bmatrix}$$

Note that if $0 < a < 1$, then $(1-2a)^n \to 0$, so

$$P^n \to \begin{bmatrix} \frac{1}{2} & \frac{1}{2} \\ \frac{1}{2} & \frac{1}{2} \end{bmatrix}.$$

Consequently, for $0 < a < 1$, one has $\pi_n = \pi_0 P^n \to \left[\frac{1}{2}\ \frac{1}{2}\right]$ as $n \to \infty$: after a long time, the chain is equally likely to be in either of the two states.

## Invariant Distribution

The following definition introduces the important notion of invariant distribution.

**Definition 26.1.** A distribution $\pi$ is invariant for the transition probability matrix $P$ if it satisfies the following balance equations:

$$\pi = \pi P.$$

The relevance of this definition is stated in the next result. **Theorem 26.2.** One has $\pi_n = \pi_0$ for all $n \ge 0$ if and only if $\pi_0$ is invariant.

**Proof.** If $\pi_n = \pi_0$ for all $n \ge 0$, then $\pi_0 = \pi_1 = \pi_0 P$, so $\pi_0$ satisfies the balance equations and is thus invariant. Conversely, if $\pi_0 P = \pi_0$, then $\pi_1 = \pi_0 P = \pi_0$; and similarly, by induction, $\pi_n = \pi_{n-1} P = \pi_0 P = \pi_0$. $\blacksquare$

For instance, in the case of the two-state Markov chain, the balance equations are

$$\begin{aligned}
\pi(0) &= \pi(0)(1-a) + \pi(1)\,a,\\
\pi(1) &= \pi(0)\,a + \pi(1)(1-a).
\end{aligned}$$

Each of these two equations is equivalent to $\pi(0) = \pi(1)$, so the two equations are redundant. Adding the condition that the components of $\pi$ add up to one, we find that the only solution is $[\pi(0)\ \pi(1)] = \left[\frac{1}{2}\ \frac{1}{2}\right]$, which is not surprising in view of symmetry.

For the five-state Markov chain, the balance equations are

$$[\pi(A)\ \pi(B)\ \pi(C)\ \pi(D)\ \pi(E)] = [\pi(A)\ \pi(B)\ \pi(C)\ \pi(D)\ \pi(E)]\, \begin{bmatrix} 0 & \frac{1}{2} & 0 & \frac{1}{2} & 0 \\ 0 & 0 & 1 & 0 & 0 \\ 1 & 0 & 0 & 0 & 0 \\ \frac{1}{3} & \frac{1}{3} & 0 & 0 & \frac{1}{3} \\ 0 & \frac{1}{2} & \frac{1}{2} & 0 & 0 \end{bmatrix}$$

Once again, these five equations in the five unknowns are redundant: they do not determine $\pi$ uniquely. However, adding the condition that the components of $\pi$ add up to one, the solution is unique and given by (see the Appendix for the calculations):

$$[\pi(A)\ \pi(B)\ \pi(C)\ \pi(D)\ \pi(E)] = \frac{1}{39}\left[12\ 9\ 10\ 6\ 2\right].$$

Thus, in this web-browsing example, in the long term page A is visited most often, then page C, then page B. A Google search would return the pages in order of most frequent visits, i.e., in the order A, C, B, D, E. This ranking of the pages is called PageRank and can be determined by solving the balance equations. (In fact, the actual ranking by Google combines the estimate of $\pi$ with other factors.)

How many invariant distributions does a Markov chain have? For the two examples above, the answer was one; however, that is not always the case. For instance, consider the two-state Markov chain with $a = 0$ instead of $0 < a < 1$ as we assumed previously: this chain never changes state, and its transition probability matrix is $P = I$, where $I$ denotes the identity matrix. Since $\pi I = \pi$ for any vector $\pi$, every distribution is invariant for this chain. However, as we will see in the next course note (Note 27), two simple conditions guarantee the uniqueness of the invariant distribution. (Translator's note: the original text says "in the next section", but the remaining sections of this note do not discuss uniqueness; the two guaranteeing conditions appear in Note 27.)

## Hitting Time

Consider the Markov chain of Figure 3. Assume it starts in state A. What is the average number of steps until it reaches state E for the first time? To calculate this average time, define $\beta(i)$, for $i \in \{A, B, C, D, E\}$, to be the average time until the chain reaches state E given that it starts from state $i$.

Thus $\beta(E) = 0$, since it takes 0 steps to reach E when starting in E. We want to calculate $\beta(A)$; however, it turns out that to calculate $\beta(A)$ one also has to calculate $\beta(B), \ldots, \beta(D)$. We do this by finding equations that these quantities satisfy, and then solving the equations.

We claim that

$$\beta(A) = 1 + \frac{1}{2}\beta(B) + \frac{1}{2}\beta(D).$$

To see this, note that when the chain starts in A, it spends one step there; then with probability $\frac{1}{2}$ it moves to B, in which case the average further time to reach E is $\beta(B)$; with probability $\frac{1}{2}$ it moves to D, after which it takes $\beta(D)$ steps on average. The displayed equation captures this decomposition of the time to reach E starting from A.

An identity similar to the claim can be written for every starting state. Together, we find

$$\begin{aligned}
\beta(A) &= 1 + \frac{1}{2}\beta(B) + \frac{1}{2}\beta(D),\\
\beta(B) &= 1 + \beta(C),\\
\beta(C) &= 1 + \beta(A),\\
\beta(D) &= 1 + \frac{1}{3}\beta(A) + \frac{1}{3}\beta(B) + \frac{1}{3}\beta(E),\\
\beta(E) &= 0.
\end{aligned}$$

These equations are called the first step equations. Solving them (see the Appendix for the calculations) gives

$$\beta(A) = 17, \quad \beta(B) = 19, \quad \beta(C) = 18, \quad \beta(D) = 13, \quad \beta(E) = 0.$$

Let us now consider a general finite Markov chain with transition probability matrix $P$ on the state space $\mathcal{X}$. Let $A \subset \mathcal{X}$ be a set of states, and for each $i \in \mathcal{X}$ let $\beta(i)$ be the average number of steps until the chain first enters one of the states in $A$, given that it starts in state $i$. Then the first step equations are

$$\begin{cases}
\beta(i) = 0, & i \in A,\\
\beta(i) = 1 + \sum_{j \in \mathcal{X}} P(i,j)\,\beta(j), & i \notin A.
\end{cases}$$

As another example, consider the Markov chain of Figure 1. Let $\beta(i)$ be the average number of steps until the chain enters state 1, starting in state $i$. The first step equations are

$$\beta(0) = 1 + (1-a)\,\beta(0) + a\,\beta(1), \qquad \beta(1) = 0.$$

Solving, we find $\beta(0) = \frac{1}{a}$. Note that the time to enter state 1 starting from state 0 is the number of times one has to flip a biased coin with $\mathbb{P}[H] = a$ until the first heads. This number of steps has a geometric distribution with parameter $a$; thus we have rediscovered the fact that the mean value of a Geometric($a$) random variable is $\frac{1}{a}$.

Now suppose you flip a fair coin repeatedly until you get two heads in a row. How many times do you have to flip the coin, on average? Figure 5 in the official note shows a state transition diagram for this situation. The chain starts in state S. The state is H or T if the last coin flip was H or T, respectively, except that the state is E if the last two flips were heads. The state E is absorbing, i.e., $P(E, E) = 1$: the chain never leaves it. For $i \in \{S, T, H, E\}$, let $\beta(i)$ be the average number of steps until the chain enters E. The first step equations are

$$\begin{aligned}
\beta(S) &= 1 + \frac{1}{2}\beta(T) + \frac{1}{2}\beta(H),\\
\beta(T) &= 1 + \frac{1}{2}\beta(T) + \frac{1}{2}\beta(H),\\
\beta(H) &= 1 + \frac{1}{2}\beta(T) + \frac{1}{2}\beta(E),\\
\beta(E) &= 0.
\end{aligned}$$

Solving, we find (see the Appendix for the calculations)

$$\beta(S) = 6.$$

That is, on average you need 6 flips of the coin to see two heads in a row.

Consider now the 20-rung ladder. A man starts on the ground. At each step, he moves up one rung with probability $p$ and falls back to the ground otherwise. Let $\beta(i)$ be the average number of steps needed to reach the top rung, starting from rung $i \in \{0, 1, \ldots, 20\}$, where rung 0 refers to the ground. The first step equations are

$$\beta(i) = 1 + (1-p)\,\beta(0) + p\,\beta(i+1), \quad i = 0, \ldots, 19; \qquad \beta(20) = 0.$$

Solving, we find (see the Appendix for the calculations)

$$\beta(0) = \frac{p^{-20} - 1}{1 - p}.$$

For instance, if $p = 0.9$, then $\beta(0) \approx 72$; if $p = 0.8$, then $\beta(0) \approx 429$. The moral of the story is that you should be careful on a ladder!

## Probability of A before B

Let $X_n$ be a finite Markov chain with state space $\mathcal{X}$ and transition probability matrix $P$, and let $A$ and $B$ be two disjoint subsets of $\mathcal{X}$. We want to determine the probability $\alpha(i)$ that, starting in state $i$, the chain enters one of the states in $A$ before one of the states in $B$.

The first step equations for $\alpha(i)$ are

$$\begin{cases}
\alpha(i) = \sum_{j \in \mathcal{X}} P(i,j)\,\alpha(j), & \forall i \notin A \cup B,\\
\alpha(i) = 1, & \forall i \in A,\\
\alpha(i) = 0, & \forall i \in B.
\end{cases}$$

To see why the first set of equations holds, observe that the event that the chain enters A before B starting from $i$ is partitioned into the events that it does so by first moving to state $j$, over all possible values of $j$. Since the chain is amnesic, the probability that it enters A before B starting from $i$ after moving first to $j$ equals the probability that it enters A before B starting from $j$. The second and third sets of equations are obvious.

As an illustration, suppose we play a game of heads-or-tails with a coin such that $\mathbb{P}[H] = p$: for every heads your fortune increases by 1, and for every tails it decreases by 1. Your initial fortune is $n$. You stop playing when either you go bankrupt (your fortune reaches zero) or your fortune reaches some target value $M > n$. We want to calculate the probability that your fortune reaches $M$ before you go bankrupt; call this probability $\alpha(n)$. As usual, we set up a system of equations to compute $\alpha(n)$ for all $n$. The first step equations are

$$\alpha(n) = (1-p)\,\alpha(n-1) + p\,\alpha(n+1), \quad 0 < n < M; \qquad \alpha(M) = 1, \quad \alpha(0) = 0.$$

Solving these equations, we find (see the Appendix for the calculations)

$$\alpha(n) = \frac{1 - \rho^n}{1 - \rho^M}, \qquad \rho := \frac{1-p}{p}.$$

Note that $\rho > 1$ under the reasonable assumption that $p < 0.5$ (so that the casino has an advantage). For instance, with $p = 0.48$ and $M = 100$, we find that $\alpha(10) \approx 4 \times 10^{-4}$, which is sobering when contemplating a trip to Las Vegas.

For each gambler who plays this game, the Casino makes $10.00 with probability 0.9996 and loses $90.00 with probability 0.0004, so that the expected gain of the Casino per gambler is approximately 0.9996 × $10.00 − 0.0004 × $90.00 ≈ $9.96.

Observe that the probability of winning in one step is 48%, so that if the gambler did bet everything on a single game and stopped after one step, the Casino would only make 0.52 × $10.00 − 0.48 × $10.00 = $0.40 on average per gambler, instead of $9.96.

(Of course, if $p > 0.5$ then $\rho < 1$ and you as the gambler have the advantage; similar conclusions then hold with the roles of you and the casino reversed.)

## Appendix: Calculations

This section presents the details of the calculations in this note. The calculations themselves are not very important; they are included here for completeness.

**The $n$-step transition matrix of the two-state chain.** By symmetry, we can write $P^n$ in the form below, for some $\alpha_n$ that we determine next; note that $\alpha_1 = a$. Since $P^{n+1} = P\,P^n$, looking at component $(0, 1)$ of the product gives the recursion

$$P^n = \begin{bmatrix} 1 - \alpha_n & \alpha_n \\ \alpha_n & 1 - \alpha_n \end{bmatrix}$$

$$\alpha_{n+1} = (1-a)\,\alpha_n + a\,(1-\alpha_n) = a + (1-2a)\,\alpha_n.$$

Let us try a solution of the form $\alpha_n = b + c\lambda^n$. Substituting into the recursion and matching the terms, we see that the identity holds if $b = a + (1-2a)b$ and $\lambda = 1 - 2a$. The first equation gives $b = \frac{1}{2}$, so $\alpha_n = \frac{1}{2} + c(1-2a)^n$. To find $c$, use $\alpha_1 = a$: $\frac{1}{2} + c(1-2a) = a$, which yields $c = -\frac{1}{2}$. Hence,

$$\alpha_n = \frac{1}{2} - \frac{1}{2}(1-2a)^n.$$

**The invariant distribution of the five-state chain.** The balance equations are $\pi = \pi P$, and we know that they do not determine $\pi$ uniquely. Let us choose $\pi(A) = 1$ arbitrarily, solve for the other components of $\pi$, and renormalize later. Of the five equations we may discard any one; let us discard the first. The remaining system can be rearranged as

$$[\pi(B)\ \pi(C)\ \pi(D)\ \pi(E)] = \left[\frac{1}{2}\ 0\ \frac{1}{2}\ 0\right] + [\pi(B)\ \pi(C)\ \pi(D)\ \pi(E)] \begin{bmatrix} 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 0 \\ \frac{1}{3} & 0 & 0 & \frac{1}{3} \\ \frac{1}{2} & \frac{1}{2} & 0 & 0 \end{bmatrix}$$

By inspection, $\pi(D) = \frac{1}{2}$; then $\pi(E) = \frac{1}{3}\pi(D) = \frac{1}{6}$; then

$$\pi(B) = \frac{1}{2} + \frac{1}{3}\pi(D) + \frac{1}{2}\pi(E) = \frac{1}{2} + \frac{1}{6} + \frac{1}{12} = \frac{3}{4},$$

and finally

$$\pi(C) = \pi(B) + \frac{1}{2}\pi(E) = \frac{3}{4} + \frac{1}{12} = \frac{5}{6}.$$

The components $\pi(A) + \cdots + \pi(E)$ add up to $1 + \frac{3}{4} + \frac{5}{6} + \frac{1}{2} + \frac{1}{6} = \frac{39}{12}$. To normalize, we multiply each component by $\frac{12}{39}$ and get

$$\pi = \frac{12}{39}\left[1\ \frac{3}{4}\ \frac{5}{6}\ \frac{1}{2}\ \frac{1}{6}\right] = \frac{1}{39}\left[12\ 9\ 10\ 6\ 2\right].$$

We could have proceeded differently: moving terms to the left, the system becomes $[\pi(B)\ \pi(C)\ \pi(D)\ \pi(E)]\,(I - \hat{M}) = \left[\frac{1}{2}\ 0\ \frac{1}{2}\ 0\right]$, where $\hat{M}$ is the $4 \times 4$ matrix displayed above; solving it amounts to inverting $I - \hat{M}$. This is a systematic way to solve the balance equations by computer.

**Hitting time in the five-state chain.** Using the third equation in the second, we find $\beta(B) = 2 + \beta(A)$. The fourth equation then gives

$$\beta(D) = 1 + \frac{1}{3}\beta(A) + \frac{1}{3}\bigl(2 + \beta(A)\bigr) = \frac{5}{3} + \frac{2}{3}\beta(A).$$

The first equation then gives

$$\beta(A) = 1 + \frac{1}{2}\bigl(2 + \beta(A)\bigr) + \frac{1}{2}\left(\frac{5}{3} + \frac{2}{3}\beta(A)\right) = \frac{17}{6} + \frac{5}{6}\beta(A).$$

Hence $\frac{1}{6}\beta(A) = \frac{17}{6}$, so that $\beta(A) = 17$. Consequently, $\beta(B) = 19$, $\beta(D) = \frac{5}{3} + \frac{2}{3} \times 17 = 13$, and $\beta(C) = 18$.

**Two heads in a row.** The last two equations give $\beta(H) = 1 + \frac{1}{2}\beta(T)$. If we substitute this expression into the second equation, we get

$$\beta(T) = 1 + \frac{1}{2}\beta(T) + \frac{1}{2}\left(1 + \frac{1}{2}\beta(T)\right) = \frac{3}{2} + \frac{3}{4}\beta(T).$$

Hence $\beta(T) = 6$. Consequently, $\beta(H) = 1 + \frac{1}{2} \times 6 = 4$, and $\beta(S) = 1 + \frac{1}{2} \times 6 + \frac{1}{2} \times 4 = 6$.

**The ladder.** Let us look for a solution of the form $\beta(i) = a + b\lambda^i$. Substituting into the first step equations:

$$a + b\lambda^i = 1 + (1-p)(a + b) + p\left[a + b\lambda^{i+1}\right],$$

Matching the two sides, we see that the identity holds if $a = 1 + (1-p)(a + b) + pa$ and $\lambda = \frac{1}{p}$, i.e., $b = -(1-p)^{-1}$. Then

$$\beta(i) = a - (1-p)^{-1}\,p^{-i}.$$

Since $\beta(20) = 0$, we need

$$0 = a - (1-p)^{-1}p^{-20},$$

so that $a = (1-p)^{-1}p^{-20}$, and therefore

$$\beta(i) = (1-p)^{-1}\left(p^{-20} - p^{-i}\right) = \frac{p^{-20} - p^{-i}}{1-p}.$$

**The gambler.** We again look for a solution of the form $\alpha(n) = a\lambda^n + b$, for suitable constants $a, b, \lambda$. Plugging this into the first step equations and simplifying gives

$$\lambda^n = (1-p)\,\lambda^{n-1} + p\,\lambda^{n+1},$$

Canceling a factor of $\lambda^{n-1}$ and rearranging gives the quadratic equation $p\lambda^2 - \lambda + (1-p) = 0$, whose solutions are

$$\lambda = \frac{1 \pm \sqrt{1 - 4p(1-p)}}{2p} = \frac{1 \pm (1-2p)}{2p}.$$

One solution is $\lambda = 1$, which is not interesting, so we take $\lambda = \frac{1-p}{p} =: \rho$. To compute $a$ and $b$, use the boundary conditions $\alpha(M) = 1$ and $\alpha(0) = 0$, which become

$$a\,\rho^M + b = 1, \qquad a + b = 0.$$

Solving gives $a = -\frac{1}{1-\rho^M}$ and $b = \frac{1}{1-\rho^M}$. Substituting back into $\alpha(n) = a\lambda^n + b$ yields the final answer

$$\alpha(n) = \frac{1 - \rho^n}{1 - \rho^M}.$$
