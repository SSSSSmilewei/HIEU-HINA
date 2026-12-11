# Note 4: Mathematical Induction

> This page follows the official UC Berkeley CS70 notes (© UC Berkeley Regents, eecs70.org), lightly edited for clarity. For internal study use only.

## Mathematical Induction

In this note we introduce the proof technique of mathematical induction. Induction is a powerful tool which is used to establish that a statement holds for all natural numbers. Of course, there are infinitely many natural numbers — induction provides a way to reason about them by finite means.

Let us demonstrate the intuition behind induction with an example. Suppose we wish to prove the statement: for all natural numbers $n$, $0 + 1 + 2 + 3 + \cdots + n = \frac{n(n+1)}{2}$. More formally, using the universal quantifier from Note 2, we can write this as:

$$\forall n \in \mathbb{N},\quad \sum_{i=0}^{n} i = \frac{n(n+1)}{2}.$$

How would you prove this? You could begin by checking that it holds for $n = 0, 1, 2$, and so forth. But there are infinitely many values of $n$ to check! Moreover, checking just the first few values of $n$ does not suffice to conclude that the statement holds for all $n \in \mathbb{N}$, as the following example demonstrates:

> **Concept check!** Consider the statement: for all $n \in \mathbb{N}$, $n^2 - n + 41$ is a prime number. Check that it holds for the first few natural numbers. (In fact, you could check all the way up to $n = 40$ and not find a counterexample!) Now check the case $n = 41$.

Mathematical induction circumvents this problem with an interesting observation. Suppose the statement holds for some value $n = k$, i.e., $\sum_{i=0}^{k} i = \frac{k(k+1)}{2}$. (This is called the induction hypothesis.) Then

$$\sum_{i=0}^{k} i + (k+1) = \frac{k(k+1)}{2} + (k+1) = \frac{(k+1)(k+2)}{2},$$

i.e., the claim also holds for $n = k + 1$! In other words, if the statement holds for some $k$, then it must also hold for $k + 1$. We call the argument above the inductive step. The inductive step is a very powerful tool: if we can show the statement holds for $k$, then the inductive step allows us to conclude that it also holds for $k+1$; but now that it holds for $k+1$, the inductive step implies that it holds for $k+2$; and so on. In fact, we can repeat this argument indefinitely for all $n \ge k$. So is that it — have we proven the claim? Almost! To apply the inductive step, we must first establish that the claim holds for some initial value. Since our aim is to prove the statement for all natural numbers, the obvious choice is $k = 0$; we call this the base case. Then, if the base case holds, the axiom of mathematical induction says that the inductive step allows us to conclude that the claim indeed holds for all $n \in \mathbb{N}$.

### Writing the Proof Formally

**Theorem 4.1.** For all $n \in \mathbb{N}$, $\sum_{i=0}^{n} i = \frac{n(n+1)}{2}$.

**Proof.** We proceed by induction on the variable $n$.

Base case ($n = 0$): here, $\sum_{i=0}^{0} i = 0 = \frac{0(0+1)}{2}$. Thus, the base case is correct.

Induction Hypothesis: for arbitrary $n = k \ge 0$, assume that $\sum_{i=0}^{k} i = \frac{k(k+1)}{2}$. In words, the Induction Hypothesis says "let us assume we have proved the statement for an arbitrary value of $n = k \ge 0$".

Inductive Step: prove the statement for $n = k+1$, i.e., show that $\sum_{i=0}^{k+1} i = \frac{(k+1)(k+2)}{2}$:

$$\sum_{i=0}^{k+1} i = \sum_{i=0}^{k} i + (k+1) = \frac{k(k+1)}{2} + (k+1) = \frac{k(k+1)+2(k+1)}{2} = \frac{(k+1)(k+2)}{2},$$

where the second equality follows from the Induction Hypothesis. By the principle of mathematical induction, the claim follows. $\blacksquare$

> **Concept check!** How exactly did the Induction Hypothesis help us show the second equality above? (Hint: we used it to replace $\sum_{i=0}^{k} i$ with something useful.)

### Recap: Three Steps and Dominoes

What have we learned so far? Letting $P(n)$ denote the statement $\sum_{i=0}^{n} i = \frac{n(n+1)}{2}$, our goal was to prove that $\forall n \in \mathbb{N},\ P(n)$. The principle of induction asserts that this requires three simple steps:

1. Base Case: prove that $P(0)$ is true.
2. Induction Hypothesis: for arbitrary $k \ge 0$, assume that $P(k)$ is true.
3. Inductive Step: with the assumption of the Induction Hypothesis in hand, show that $P(k+1)$ is true.

Let us visualize how these three steps fit together using dominoes. Let the statements $P(i)$ be represented by a sequence of dominoes, numbered $0, 1, 2, \ldots, n$, such that $P(0)$ corresponds to the 0th domino, $P(1)$ to the 1st, and so on. The dominoes are lined up so that if the $k$th domino is knocked over, it in turn knocks over the $(k+1)$st. Knocking over the $k$th domino corresponds to proving $P(k)$ is true, and the inductive step corresponds to the placement of the dominoes: it ensures that if the $k$th domino falls, it in turn knocks over the $(k+1)$st. The base case ($n = 0$) knocks over the 0th domino, setting off a chain reaction that knocks down all the dominoes!

Finally, a word about choosing an appropriate base case: in this example we chose $k = 0$, but in general the choice of base case will naturally depend on the claim you wish to prove.

## Another Induction Proof: Divisibility

Let us do another proof by induction. Recall from Note 1 that for integers $a$ and $b$, we say that $a$ divides $b$, denoted $a \mid b$, if and only if there exists an integer $q$ satisfying $b = aq$.

**Theorem 4.2.** For all $n \in \mathbb{N}$, $n^3 - n$ is divisible by 3.

**Proof.** We proceed by induction over $n$. Let $P(n)$ denote the statement that $n^3 - n$ is divisible by 3.

Base case ($n = 0$): $P(0)$ asserts that $3 \mid (0^3 - 0)$, i.e., $3 \mid 0$, which is true since any non-zero integer divides 0.

Induction Hypothesis: assume for $n = k \ge 0$ that $P(k)$ is true. That is, $3 \mid (k^3 - k)$, or equivalently $k^3 - k = 3q$ for some integer $q$.

Inductive Step: we show that $P(k+1)$ is true, i.e., that $3 \mid \big((k+1)^3 - (k+1)\big)$. We expand $(k+1)^3 - (k+1)$ as follows:

$$(k+1)^3 - (k+1) = k^3 + 3k^2 + 3k + 1 - (k+1) = (k^3-k) + 3k^2 + 3k = 3q + 3(k^2+k) = 3(q + k^2 + k),$$

where the third equality uses the Induction Hypothesis ($k^3 - k = 3q$). We conclude that $3 \mid \big((k+1)^3 - (k+1)\big)$. Thus, by the principle of induction, for all $n \in \mathbb{N}$, $3 \mid (n^3 - n)$. $\blacksquare$

> **Concept check!** At which step above did the Induction Hypothesis help us?

## The Two Color Theorem

We now consider a more advanced proof by induction, which establishes a simplified version of the famous four color theorem. The four color theorem states that any map can be colored with four colors such that any two adjacent countries have different colors. The four color theorem is very difficult to prove, and several bogus proofs were claimed since the problem was first posed in 1852. In fact, it was not until 1976 that a computer-assisted proof was finally given by Appel and Haken. (For an interesting history of the problem and a state-of-the-art proof — which is nonetheless still very challenging — see the dedicated webpage at Georgia Tech.)

In this note, we consider a simpler version of the theorem in which our "map" is a rectangle divided into regions by drawing straight lines, such that each line divides the rectangle into two regions. Can we color such a simplified map using no more than two colors (say, red and blue) such that no two bordering regions have the same color?

**Theorem 4.3.** Let $P(n)$ denote the statement "any map of the above form with $n$ lines is two-colorable". Then it holds that $\forall n \in \mathbb{N},\ P(n)$.

**Proof.** We proceed by induction on $n$.

Base case ($n = 0$): $P(0)$ clearly holds, since with $n = 0$ lines we can color the entire map using a single color.

Induction Hypothesis: for some arbitrary $n = k \ge 0$, assume $P(k)$.

Inductive Step: we prove $P(k+1)$. We are given a map with $k+1$ lines and wish to show that it can be two-colored. See what happens if we remove a line: with only $k$ lines on the map, the Induction Hypothesis says we can two-color the map. Observe that, given a valid coloring, if we swap red $\leftrightarrow$ blue, we still have a valid coloring. With this in mind, let us place back the line we removed, leaving the colors on one side of the line unchanged and swapping red $\leftrightarrow$ blue on the other side. We claim that this is a valid two-coloring of the map with $k+1$ lines.

Why does this work? Consider any two regions separated by a shared border. One of two cases must hold. Case 1: the shared border is the line that was removed and replaced, i.e., line $k+1$. By construction, we flipped the colors on one side of this line, so any two regions separated by it have distinct colors. Case 2: the shared border is one of the first $k$ lines; here, the Induction Hypothesis guarantees that the two regions separated by this border have different colors. In both cases, the regions separated by the shared border have distinct colors, as required. $\blacksquare$

## Strengthening the Induction Hypothesis

When using induction, it can be very important to choose the correct statement to prove. For example, suppose we wish to prove the statement: for all $n \ge 1$, the sum of the first $n$ odd numbers is a perfect square. Here is a first proof attempt via induction.

**Proof attempt.** We proceed by induction on $n$. Base case ($n = 1$): the first odd number is 1, which is a perfect square. Induction Hypothesis: assume that the sum of the first $k$ odd numbers is a perfect square, say $m^2$. Inductive Step: the $(k+1)$st odd number is $2k+1$. Thus, by the Induction Hypothesis, the sum of the first $k+1$ odd numbers is $m^2 + 2k + 1$. But now we are stuck: why should $m^2 + 2k + 1$ be a perfect square?

It seems our Induction Hypothesis is too "weak": it does not give us enough structure to say anything meaningful about the $(k+1)$ case. Let us step back for a moment and do a preliminary check to ensure our claim isn't obviously false; perhaps in the process we can uncover some hidden structure we have not yet identified:

- $n = 1$: $1 = 1^2$ is a perfect square.
- $n = 2$: $1 + 3 = 4 = 2^2$ is a perfect square.
- $n = 3$: $1 + 3 + 5 = 9 = 3^2$ is a perfect square.
- $n = 4$: $1 + 3 + 5 + 7 = 16 = 4^2$ is a perfect square.

Good news: we have not yet found a counterexample to our claim. Even better news: a surprising pattern is emerging — the sum of the first $n$ odd numbers is not just a perfect square, but is equal precisely to $n^2$! Motivated by this discovery, let us try something counterintuitive: prove the following stronger claim.

**Theorem 4.4.** For all $n \ge 1$, the sum of the first $n$ odd numbers is $n^2$.

**Proof.** We proceed by induction on $n$. Base case ($n = 1$): the first odd number is 1, which equals $1^2$. Induction Hypothesis: assume that the sum of the first $k$ odd numbers is $k^2$. Inductive Step: the $(k+1)$st odd number is $2k+1$. Applying the Induction Hypothesis, the sum of the first $k+1$ odd numbers is $k^2 + (2k+1) = (k+1)^2$. Thus, by the principle of induction, the theorem holds. $\blacksquare$

So let us get this straight — we couldn't prove our original statement, so instead we hypothesized a stronger one and managed to prove that. Why on earth did this work? The reason is that our original claim did not capture the true structure of the underlying fact we were trying to prove — it was too vague. As a result, our Induction Hypothesis wasn't strong enough to prove our desired result. In contrast, although our second claim is a priori stronger, it also has more structure to it; this, in turn, makes our Induction Hypothesis stronger: we can use the fact that not only is the sum of the first $k$ odd numbers a perfect square, but that it in fact equals $k^2$. This additional structure is exactly what we needed to complete the proof. In summary, we have demonstrated an example in which, although a claim was true, the precise formulation of the Induction Hypothesis made the difference between a failing and a successful proof.

Let us now try a second example — this time, you do some of the work! Suppose we wish to prove the claim: for all $n \ge 1$, $\sum_{i=1}^{n} \frac{1}{i^2} \le 2$.

> **Concept check!** The "obvious" choice of Induction Hypothesis says the following: assume that for $n = k$, $\sum_{i=1}^{k} \frac{1}{i^2} \le 2$. Why does this not suffice to prove the claim for $n = k+1$, i.e., to show that $\sum_{i=1}^{k} \frac{1}{i^2} + \frac{1}{(k+1)^2} \le 2$? (Hint: is it possible that $\sum_{i=1}^{k} \frac{1}{i^2}$ actually equals 2?)

Now let us again do something counterintuitive — strengthen our induction hypothesis and prove the following stronger statement:

**Theorem 4.5.** For all $n \ge 1$, $\sum_{i=1}^{n} \frac{1}{i^2} \le 2 - \frac{1}{n}$.

**Proof.** We proceed by induction on $n$. Base case ($n = 1$): $\sum_{i=1}^{1} \frac{1}{i^2} = 1 \le 2 - \frac{1}{1}$, as required. Induction Hypothesis: assume that the claim holds for $n = k$. Inductive Step: by the Induction Hypothesis,

$$\sum_{i=1}^{k+1} \frac{1}{i^2} = \sum_{i=1}^{k} \frac{1}{i^2} + \frac{1}{(k+1)^2} \le 2 - \frac{1}{k} + \frac{1}{(k+1)^2}.$$

Thus, to prove our claim, it suffices to show that

$$2 - \frac{1}{k} + \frac{1}{(k+1)^2} \le 2 - \frac{1}{k+1},$$

which reduces to $k(k+1) \le (k+1)^2$ and is easily seen to hold for all $k \ge 1$. (The original note claims this for all $k \ge 0$, a typo — $\frac{1}{k}$ is undefined at $k = 0$.) By the principle of mathematical induction, the claim holds. $\blacksquare$

## Simple Induction vs. Strong Induction

Thus far, we have been using a notion of induction known as simple or weak induction. There is another notion of induction called strong induction. The latter is similar to simple induction, except that the induction hypothesis is slightly different: instead of just assuming $P(k)$ is true (as with simple induction), we assume the stronger statement that $P(0), P(1), \ldots, P(k)$ are all true (i.e., that $\bigwedge_{i=0}^{k} P(i)$ is true).

Is there a difference between the power of strong and weak induction — can strong induction prove statements which weak induction cannot? No! Intuitively, this can be seen by returning to our domino analogy from the first section: weak induction says that if the $k$th domino falls, so does the $(k+1)$st, whereas strong induction says that if dominoes 1 through $k$ fall, then so does the $(k+1)$st. But these scenarios are equivalent: if the first domino falls, then applying weak induction repeatedly we conclude that the first domino in turn topples dominoes 2 through $k$, setting up the case of $k+1$, just as with strong induction. With that said, strong induction does have an appealing advantage — it can make proofs easier, since we get to assume a stronger hypothesis. How should we understand this? Consider the analogy of a screwdriver and a power screwdriver: they both accomplish the same task, but the latter is much easier to use!

Let us try a first example of strong induction — as a bonus, this is our first induction proof requiring multiple base cases.

**Theorem 4.6.** For every natural number $n \ge 12$, it holds that $n = 4x + 5y$ for some $x, y \in \mathbb{N}$.

**Proof.** We proceed by induction on $n$.

Base cases ($n = 12, 13, 14, 15$): we have $12 = 4 \cdot 3 + 5 \cdot 0$; $13 = 4 \cdot 2 + 5 \cdot 1$; $14 = 4 \cdot 1 + 5 \cdot 2$; $15 = 4 \cdot 0 + 5 \cdot 3$.

Induction Hypothesis: fix any $k \ge 15$ and assume that the claim holds for all $12 \le n \le k$.

Inductive Step: we prove the claim for $n = k+1$. Note first that $k+1 \ge 16$, and hence $(k+1) - 4 \ge 12$; thus, the Induction Hypothesis implies that $(k+1) - 4 = 4x' + 5y'$ for some $x', y' \in \mathbb{N}$. Setting $x = x' + 1$ and $y = y'$ completes the proof. $\blacksquare$

This problem also goes under the name of the Postage Stamp Problem, which states that every amount of postage of 12 cents or more can be paid using only 4- and 5-cent stamps.

> **Concept check!** Why would the proof above fail if we used weak induction instead of strong induction?

Let us try a second, more advanced example. Recall that a number $n \ge 2$ is prime if its only divisors are 1 and $n$.

**Theorem 4.7.** Every natural number $n > 1$ can be written as a product of one or more primes.

**Proof.** We proceed by strong induction on $n$. Let $P(n)$ be the proposition that $n$ can be written as a product of primes. We will prove that $P(n)$ is true for all $n \ge 2$.

Base case ($n = 2$): clearly $P(2)$ holds, since 2 is a prime number.

Induction Hypothesis: assume $P(n)$ is true for all $2 \le n \le k$.

Inductive Step: prove that $n = k+1$ can be written as a product of primes. We have two cases: either $k+1$ is a prime number, or it is not. In the first case, if $k+1$ is a prime number, then we are done since $k+1$ is trivially the product of one prime (itself). In the second case, if $k+1$ is not a prime number, then by definition $k+1 = xy$ for some $x, y \in \mathbb{Z}^+$ satisfying $1 < x, y < k+1$. By the Induction Hypothesis, $x$ and $y$ can each be written as a product of primes (since both $x$ and $y$ are $\le k$). But this implies that $k+1$ can also be written as a product of primes. $\blacksquare$

> **Concept check!** Why does this proof fail if we instead use simple induction? (Hint: suppose $k+1 = 42$. Since $42 = 6 \times 7$, in the Inductive Step we wish to use the facts that $P(6)$ and $P(7)$ are true. But weak induction does not give us this — which value of $P$ does weak induction allow us to assume is true in this case?)

Finally, for those who wish for a more formal understanding of why weak and strong induction are equivalent, consider the following. Let $Q(n) = P(0) \wedge P(1) \wedge \cdots \wedge P(n)$. Then, strong induction on $P$ is equivalent to weak induction on $Q$. Try to convince yourself of this claim.

## Recursion, Programming, and Induction

There is an intimate connection between induction and recursion, which we explore here via two examples.

### Example 1: Fibonacci's Rabbits

In the 13th century there lived a famous Italian mathematician known as Fibonacci (also known as Leonardo of Pisa), who in 1202 considered the following puzzle: starting with a pair of rabbits, how many rabbits are there after a year, if each month each pair begets a new pair which from the second month on becomes productive? This model of population growth can be modeled by recursively defining a function; the resulting sequence of numbers is nowadays referred to as the Fibonacci numbers.

To recursively model our rabbit population, let $F(n)$ denote the number of pairs of rabbits in month $n$. By the rules above, our initial conditions are as follows: clearly $F(0) = 0$. In month 1, a single pair of rabbits is introduced, implying $F(1) = 1$. Finally, since it takes a month for new rabbits to become productive, we also have $F(2) = 1$.

In month 3, the fun begins: $F(3) = 2$, since the original pair breeds to produce a new pair. But how about $F(n)$ for a general value of $n$? It seems difficult to give an explicit formula for $F(n)$. However, we can define $F(n)$ recursively as follows. In month $n-1$, by definition, we have $F(n-1)$ pairs. How many of these pairs are productive? Only those that were already alive in the previous month, i.e., $F(n-2)$ of them. Thus, in the $n$th month we have $F(n-2)$ new pairs, in addition to our existing $F(n-1)$ pairs. Hence $F(n) = F(n-1) + F(n-2)$. To summarize:

- $F(0) = 0$;
- $F(1) = 1$;
- for $n \ge 2$, $F(n) = F(n-1) + F(n-2)$.

Pretty neat — except you might wonder why we care about rabbit reproduction in the first place! It turns out that this simplified model of population growth illustrates a fundamental principle: left unchecked, populations grow exponentially over time. (The true rate of growth is rather larger, around $1.6^n$.) The following exercise gives a lower bound on this exponential rate of growth.

> **Exercise.** Use induction to show that the Fibonacci numbers satisfy $F(n) \ge 2^{(n-1)/2}$ for all $n \ge 3$. Note that you will need two base cases: $n = 3$ and $n = 4$. (Why?)

In fact, understanding the significance of this unchecked exponential population growth was a key step that led Darwin to formulate his theory of evolution. To quote Darwin: "There is no exception to the rule that every organic being increases at so high a rate, that if not destroyed, the earth would soon be covered by the progeny of a single pair."

Now, we promised you programming in the title of this section, so here it is — a trivial recursive program to evaluate $F(n)$:

```text
function F(n)
    if n = 0 then return 0
    if n = 1 then return 1
    else return F(n-1) + F(n-2)
```

> **Exercise.** How long does this program take to compute $F(n)$, i.e., how many calls to $F$ are needed? You should be able to show by induction that the number of calls is at least $F(n)$ itself!

The exercise above should convince you that this is a very inefficient way to compute the $n$th Fibonacci number. Here is a much faster iterative algorithm to accomplish the same task (this should be a familiar example of turning a tail-recursion into an iterative algorithm):

```text
function F2(n)
    if n = 0 then return 0
    if n = 1 then return 1
    a = 1
    b = 0
    for k = 2 to n do
        temp = a
        a = a + b
        b = temp
    return a
```

> **Exercise.** How long does this iterative algorithm take to compute $F2(n)$, i.e., how many iterations of its loop are needed? Can you show by induction that this new function satisfies $F2(n) = F(n)$?

### Example 2: Binary Search

We next use induction to analyze a recursive algorithm which even your grandmother is likely familiar with — binary search! Let us discuss binary search in the context of finding a word in the dictionary: to find word $W$, we open the dictionary to its middle page. If the first word of that page comes after $W$, we recurse on the first half of the dictionary; otherwise, we recurse on the second half. (When the dictionary has an even number $2m$ of pages, we define the middle page to be the $(m+1)$st page.) Once we've narrowed the dictionary down to a single page, we resort to a brute-force search to find $W$ on that page. In pseudocode, we have:

```text
// precondition: W is a word and D is a subset of the
//     dictionary with at least 1 page.
// postcondition: Either the definition of W is returned,
//     or "W not found" is returned.
findWord(W, D) {
    // Base case
    if (D has precisely one page)
        Look for W in D by brute force.
        If found, return its definition; else, return "W not found".

    // Recursive case
    Let W' be the first word on the middle page of D.
    if (W comes before W')
        return findWord(first half of D)
    else
        return findWord(second half of D)
}
```

Let us prove using induction that findWord() is correct, i.e., it returns the definition of $W$ if $W$ is in the dictionary $D$. As a bonus, the proof requires us to use strong induction instead of simple induction!

**Proof of correctness of findWord()** (by strong induction on the number of pages $n$ in $D$): base case ($n = 1$): if $D$ has one page, the program searches via brute force for $W$. Thus, if $W$ is present, it is found and returned; otherwise, we return "W not found", as desired.

Induction Hypothesis: assume that findWord() is correct for all dictionaries with $1 \le n \le k$ pages.

Inductive Step: we prove findWord() is correct for $n = k+1$. From the first word $W'$ on the middle page, we can determine whether $W$ must be in the first or the second half of $D$. In the first case, we recurse on the first half of $D$, and in the second case, on the second half. By the Induction Hypothesis, the recursive call correctly finds $W$ in the first or second half, or returns "W not found", since both of these two halves contain at most $k$ pages. Since we return the recursive call's answer, we conclude that findWord() correctly finds $W$ in a dictionary $D$ of size $k+1$. By induction, findWord() is therefore correct. $\blacksquare$

> **Concept check!** Why did we require strong induction in the proof above?

## Practice Problems

The official note closes with five practice problems for the reader (attempt them yourself before consulting the official hints):

1. Prove for any natural number $n$ that $1^2 + 2^2 + 3^2 + \cdots + n^2 = \frac{n(n+1)(2n+1)}{6}$.
2. In real analysis, Bernoulli's Inequality approximates the exponentiations of $1 + x$. Prove this inequality, which states that $(1+x)^n \ge 1 + nx$ if $n$ is a natural number and $1 + x > 0$.
3. A common recursively defined function is the factorial, defined for a nonnegative number $n$ as $n! = n(n-1)(n-2)\cdots 1$, with base case $0! = 1$. Let us reinforce the connection between recursion and induction: **Theorem 4.8**: for all $n \in \mathbb{N}$, $n > 1 \Longrightarrow n! < n^n$. Prove this theorem using induction. (Hint: in the Inductive Step, write $(n+1)! = (n+1) \cdot n!$, and use the Induction Hypothesis.)
4. A celebrity at a party is someone whom everyone knows, yet who knows no one. Suppose that you are at a party with $n$ people; for any pair of people $A$ and $B$ at the party, you can ask $A$ if they know $B$ and receive an honest answer. Give a recursive algorithm to determine whether there is a celebrity at the party, and if so who, by asking at most $3n-4$ questions. (Note: for the purpose of this question you are just visiting the party to ask questions; what you are trying to determine is whether the $n$ people actually attending the party include a celebrity.) Prove by induction that your algorithm always correctly identifies a celebrity if there is one, and that the number of questions is at most $3n-4$.
5. Use the proof of Theorem 4.6 to design an algorithm that, given any amount of postage of at least 12 cents, outputs the numbers of 4- and 5-cent stamps that make up this postage. What is the largest number of 5-cent stamps your algorithm will ever use?
