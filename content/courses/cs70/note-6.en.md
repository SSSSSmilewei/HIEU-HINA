# Note 6: Computing Inverses — Euclid, Fermat, and CRT

> This page follows the official UC Berkeley CS70 notes (© UC Berkeley Regents, eecs70.org), lightly edited for clarity. For internal study use only.

## 1. Computing Inverses: Euclid's Algorithm

Let us first discuss how computing the multiplicative inverse of $x$ modulo $m$ is related to finding $\gcd(x, m)$. For any pair of numbers $x$ and $y$, suppose we could not only compute $\gcd(x, y)$, but also find integers $a$ and $b$ such that

$$d = \gcd(x, y) = ax + by$$

(Note that this is not a modular equation, and the integers $a$ and $b$ could be zero or negative.) For example, we can write $1 = \gcd(35, 12) = (-1) \cdot 35 + 3 \cdot 12$, so here $a = -1$ and $b = 3$ are possible values of $a$ and $b$.

If we could do this, then we would be able to compute inverses, as follows. We first find integers $a$ and $b$ such that $1 = \gcd(m, x) = am + bx$. But this means that $bx \equiv 1 \pmod{m}$, so $b$ is a multiplicative inverse of $x$ modulo $m$; reducing $b$ modulo $m$ then gives us the unique inverse we are looking for. In the above example, we see that $3$ is the multiplicative inverse of $12$ modulo $35$. Thus we have reduced the problem of computing inverses to that of finding integers $a$ and $b$ satisfying the displayed equation. Remarkably, Euclid's algorithm for computing gcd's also allows us to find such integers $a$ and $b$: computing the multiplicative inverse of $x$ modulo $m$ is as simple as running Euclid's gcd algorithm on the input $x$ and $m$!

### Euclid's Algorithm

If we wish to compute the gcd of two numbers $x$ and $y$, how would we proceed? As a base case, if $x$ or $y$ is $0$, then computing the gcd is easy: it is simply the other number, since $0$ is divisible by everything (although of course it divides nothing). The algorithm for the other cases is ancient, and although associated with the name of Euclid, it is almost certainly a folklore algorithm invented by craftsmen — the engineers of their day — because of its intensely practical nature.

The algorithm for computing $\gcd(x, y)$ uses the following theorem to eventually reduce to the base case in which one of the numbers is $0$.

**Theorem 6.1.** Let $x \ge y > 0$. Then $\gcd(x, y) = \gcd(y, x \bmod y)$.

**Proof.** The theorem follows immediately from the fact that a number $d$ is a common divisor of $x$ and $y$ if and only if $d$ is a common divisor of $y$ and $x \bmod y$. To see this, write $x = qy + r$, where $q$ is an integer and $r = x \bmod y$. Then, if $d$ divides $x$ and $y$, it also divides $x$ and $qy$, and thus it also divides their difference $r = x - qy$ (as we proved in Note 1). Conversely, if $d$ divides $y$ and $r$, then it also divides $qy$ and $r$, and thus also their sum $x = qy + r$. $\blacksquare$

Given this theorem, let's see how to compute $\gcd(16, 10)$:

$$\gcd(16, 10) = \gcd(10, 6) = \gcd(6, 4) = \gcd(4, 2) = \gcd(2, 0) = 2$$

In each line, we replace the pair of arguments $(x, y)$ with $(y, x \bmod y)$, until the second argument becomes $0$; at this point the gcd is just the first argument. By the theorem, each of these substitutions preserves the gcd. The algorithm can be written recursively as follows; it assumes that the inputs are natural numbers $x, y$ satisfying $x \ge y \ge 0$ and $x > 0$:

```
algorithm gcd(x, y)
  if y = 0 then return (x)
  else return (gcd(y, x mod y))
```

**Theorem 6.2.** The algorithm above correctly computes the gcd of $x$ and $y$.

**Proof.** Correctness is proved by (strong) induction on $y$, the smaller of the two input numbers. For each $y \ge 0$, let $P(y)$ denote the proposition that the algorithm correctly computes $\gcd(x, y)$ for all values of $x$ such that $x \ge y$ (and $x > 0$). Certainly $P(0)$ holds, since $\gcd(x, 0) = x$ and the algorithm correctly computes this in the if-clause. For the inductive step, we may assume that $P(z)$ holds for all $z < y$ (the inductive hypothesis); our task is to prove $P(y)$. The key observation here is that $\gcd(x, y) = \gcd(y, x \bmod y)$ — that is, replacing $x$ by $x \bmod y$ does not change the gcd; this was proved in Theorem 6.1. Hence the else-clause of the algorithm will return the correct value, provided that the recursive call $\gcd(y, x \bmod y)$ correctly computes the value $\gcd(y, x \bmod y)$. But since $x \bmod y < y$, we know this is true by the inductive hypothesis! This completes our verification of $P(y)$, and hence the induction proof. $\blacksquare$

What is the running time of this algorithm? We shall see that, in terms of arithmetic operations on integers, it takes time $O(n)$, where $n$ is the total number of bits in the input $(x, y)$ — so it is again very efficient. The argument for this fact is similar to the one we used earlier for exponentiation, but slightly trickier: it is obvious that the arguments of the recursive calls become smaller and smaller (because $y \le x$ and $x \bmod y < y$). The question is: how fast?

The key point we will prove is that, in the computation of $\gcd(x, y)$, after two recursive calls the first (larger) argument is smaller than $x$ by at least a factor of two (assuming $x > 0$). (Note that we cannot argue much about what happens in just one call.) There are two cases:

1. If $y \le x/2$, then the first argument in the next recursive call, namely $y$, is already smaller than $x$ by a factor of $2$, and thus in the recursive call after that it will be even smaller.
2. If $x \ge y > x/2$, then in two recursive calls the first argument will be $x \bmod y$, which is smaller than $x/2$.

So in both cases, the first argument decreases by a factor of at least two every two recursive calls. Thus after at most $2n$ recursive calls, where $n$ is the number of bits in $x$, the recursion must stop. (Note that the first argument is always a natural number.)

The above argument only shows that the number of recursive calls in the computation is $O(n)$. We can make the same claim for the running time if we assume that each call only requires constant time. Since each call involves one integer comparison and one mod operation, it is reasonable to claim that its running time is constant. In a more realistic model of computation, however, we should really make the time for these operations depend on the size of the numbers involved; this will be discussed in CS170.

### Extended Euclid's Algorithm

Recall that, in order to compute the multiplicative inverse, we need an algorithm which also returns integers $a$ and $b$ such that $\gcd(x, y) = ax + by$. Then, in particular, when $\gcd(x, y) = 1$ we can deduce that $b$ is an inverse of $y$ modulo $x$ (reducing the equation $ax + by = 1$ modulo $y$ gives $ax \equiv 1 \pmod{y}$; the role of $a$ is analogous). Now since this problem is a generalization of the basic gcd, it is perhaps not too surprising that we can solve it with a fairly straightforward extension of Euclid's algorithm.

The following recursive algorithm extended-gcd follows the same recursive structure as Euclid's original algorithm, but keeps track of the required coefficients $a$ and $b$ as the recursion unwinds. Specifically, the algorithm takes as input a pair of natural numbers $x \ge y$ as in Euclid's algorithm, and returns a triple of integers $(d, a, b)$ such that $d = \gcd(x, y)$ and $d = ax + by$:

```
algorithm extended-gcd(x, y)
  if y = 0 then return (x, 1, 0)
  else
    (d, a, b) := extended-gcd(y, x mod y)
    return ((d, b, a - (x div y) * b))
```

In this algorithm, x div y denotes the usual truncated integer division, written mathematically as $\lfloor x/y \rfloor$. The table below shows, for the same input $(x, y) = (16, 10)$ as in our previous gcd example, the sequence of recursive calls (first row) together with the sequence of triples that they return (second row):

| Recursive call | egcd(16, 10) | egcd(10, 6) | egcd(6, 4) | egcd(4, 2) | egcd(2, 0) |
| --- | --- | --- | --- | --- | --- |
| Returned triple | (2, 2, -3) | (2, -1, 2) | (2, 1, -1) | (2, 0, 1) | (2, 1, 0) |

**Exercise.** Check the above execution sequence.

The final triple returned is $(d, a, b) = (2, 2, -3)$, meaning that the gcd of $(x, y) = (16, 10)$ is $d = 2$, and that it can be expressed as $d = ax + by = 2 \cdot 16 - 3 \cdot 10$, which we can easily see is correct. (In fact, the sequence of triples $(d, a, b)$ returned each expresses $d = 2$ as a linear combination of the corresponding inputs to that recursive call: we can check that $2 = 1 \cdot 2 + 0 \cdot 0 = 0 \cdot 4 + 1 \cdot 2 = 1 \cdot 6 - 1 \cdot 4 = (-1) \cdot 10 + 2 \cdot 6 = 2 \cdot 16 - 3 \cdot 10$.) Since $\gcd(16, 10) \ne 1$, $10$ doesn't have an inverse modulo $16$, so the coefficients $a$ and $b$ returned by the algorithm are not useful to us for computing inverses. However, the next exercise suggests an example in which they allow us to read off the inverse, as described earlier.

**Exercise.** Hand-turn the algorithm yourself on the input $(x, y) = (35, 12)$ and verify that it returns the triple $(1, -1, 3)$. Deduce that the inverse of $12$ modulo $35$ is $3$.

Let's now reverse-engineer the algorithm and understand why it works and why it was designed this way. In the base case ($y = 0$), the algorithm returns the gcd value $d = x$ as before, together with the coefficients $a = 1$ and $b = 0$; clearly these satisfy $ax + by = d$, as required.

When $y > 0$, the algorithm first recursively computes values $(d, a, b)$ such that $d = \gcd(y, x \bmod y)$ and

$$d = ay + b(x \bmod y)$$

It then returns the triple $(d, A, B)$, where $A = b$ and $B = a - \lfloor x/y \rfloor b$. Just as in our earlier analysis of the vanilla gcd algorithm, we know that the value $d$ computed recursively will be equal to $\gcd(x, y)$; so the first component of the triple returned by the algorithm is correct.

What about the other two components, $A$ and $B$? From the specification of the algorithm, they should be integers that satisfy

$$d = Ax + By$$

To figure out what $A$ and $B$ should be in terms of the previously returned values $a$ and $b$, we can rearrange the earlier equation as follows:

$$\begin{aligned} d &= ay + b(x \bmod y) \\ &= ay + b(x - \lfloor x/y \rfloor y) \\ &= bx + (a - \lfloor x/y \rfloor b)y \end{aligned}$$

(In the second line here, we have used the fact that $x \bmod y = x - \lfloor x/y \rfloor y$ — check this!) Now compare the last line with $d = Ax + By$: comparing coefficients of $x$ and $y$, we see that we need to take $A = b$ and $B = a - \lfloor x/y \rfloor b$. But this is exactly what the last line of the algorithm does, and this is why it works!

**Exercise.** Turn the above argument into a formal proof by induction that the algorithm extended-gcd is correct.

Since the extended gcd algorithm has exactly the same recursive structure as the vanilla version, its running time will be the same up to constant factors (reflecting the increased time per recursive call). So once again the running time on $n$-bit numbers will be $O(n)$ arithmetic operations. This means that we can find multiplicative inverses very efficiently.

### Division in Modular Arithmetic

Now that we know how to compute the inverse of $x$ modulo $m$ (assuming that $x$ and $m$ are coprime), how can we use it to do arithmetic? The simplest scenario is solving a modular equation such as the following:

$$8x \equiv 9 \pmod{15}$$

To solve the analogous equation $8x = 9$ over the rational numbers, we would multiply both sides by $8^{-1}$ to get $x = 9/8$. Let's do the same thing in arithmetic mod 15. In modular arithmetic, 'dividing by $x$' just means 'multiplying by the inverse of $x$'; the inverses computed in the previous section are precisely what allow us to divide in the modular world. Recall that the inverse of $8$ modulo $15$ is $2$ (since $2 \cdot 8 = 16 \equiv 1 \pmod{15}$). Hence we can multiply both sides of the equation by $8^{-1} \equiv 2$ to get

$$x \equiv 18 \equiv 3 \pmod{15}$$

i.e., the solution to the modular equation is $x = 3$, and this solution is unique modulo $15$. In general, whenever the coefficient is coprime to the modulus, such a modular linear equation can be solved by 'dividing through' in this way.

## 2. Fundamental Theorem of Arithmetic

You may recall that any positive integer greater than $1$ can be expressed uniquely as a product of primes, up to a reordering of the factors. This is known as the Fundamental Theorem of Arithmetic. For example, $12 = 2 \cdot 2 \cdot 3$. How do we know that this is true? It turns out that Extended Euclid's Algorithm is the key to proving this!

We'll start by proving an important fact about divisibility.

**Claim.** Let $x$, $y$, and $z$ be positive integers such that $\gcd(x, y) = 1$. If $x \mid yz$, then $x \mid z$.

**Proof.** By Extended Euclid's algorithm, since $\gcd(x, y) = 1$, there exist integers $a$ and $b$ such that $1 = \gcd(x, y) = ax + by$. Multiplying both sides by $z$ gives $z = axz + byz$. We know that $x \mid axz$, and $x \mid byz$ because $x \mid yz$. Thus $x$ divides their sum, or in other words, $x \mid axz + byz$. Since $axz + byz = z$, we conclude that $x \mid z$. $\blacksquare$

Recall that a prime number $p$ is a number whose only positive factors are $1$ and $p$.

**Fundamental Theorem of Arithmetic.** Every positive integer $n > 1$ can be expressed uniquely in the form $p_1 p_2 \cdots p_k$, where each $p_i$ is a (not necessarily unique) prime number, up to reordering of the prime factors. For example, we can write $12 = 2 \cdot 2 \cdot 3$; any other prime factorization of $12$ is some reordering of $2$, $2$, and $3$.

**Proof.** We showed by induction in Note 4 that every positive integer $n$ can be expressed in the form $p_1 p_2 \cdots p_k$, where each $p_i$ is a (not necessarily different) prime number. Thus, it suffices to show that such a form is unique up to reordering the factors. In other words, suppose we can express $n$ with two prime factorizations

$$n = p_1 p_2 \cdots p_k = q_1 q_2 \cdots q_l$$

where the $p_i$ and $q_j$ are prime numbers. We need to show that $k = l$, and that the $p_i$'s are some reordering of the $q_j$'s.

Without loss of generality, assume that $k \le l$ (if $k \ge l$, we can simply swap the factorizations). Our goal is to show that each $p_i$ is one of the $q_j$'s.

First, consider $p_1$. Since $p_1 \mid n$, we must have $p_1 \mid q_1 q_2 \cdots q_l$. If $p_1$ is one of $q_1, q_2, \ldots, q_{l-1}$, then we are done. Otherwise, if $p_1 \ne q_j$ for $1 \le j \le l-1$, then $\gcd(p_1, q_j) = 1$ for $1 \le j \le l-1$, as the only factor they share in common is $1$. Applying the previous claim, we conclude that $p_1 \mid q_l$. Since $1$ is not prime, $p_1$ is not $1$, so $p_1 = q_l$.

Thus, we conclude that $p_1 = q_j$ for some $j$. We can thus divide both sides by $p_1$, reducing the number of primes on both sides by $1$.

We now repeat the process for $p_2, p_3$, all the way to $p_k$. In the end, the left-hand side will be $1$, and the right-hand side will be a product of $l - k$ primes. Every prime number is at least $2$, so for the two sides to be equal, we must have $l - k = 0$, i.e., $k = l$. Moreover, in this process we have matched each $p_i$ with a unique $q_j$. Thus, the $p_i$'s are some reordering of the $q_j$'s, as desired. $\blacksquare$

What were the keys to the above proof? To prove that a prime factorization existed (something we showed in Note 4), we used strong induction. To prove that such a factorization is unique, we used a corollary of the Euclidean algorithm. The key to the Euclidean algorithm is the existence and uniqueness of division with remainder; in other words, for integers $x$ and $m \ne 0$, there exist unique integers $q$ and $r$ such that $x = mq + r$ with $0 \le r \le m - 1$. If we have other arithmetic systems that emulate this type of division algorithm, we can follow the same type of proof to get a form of unique prime factorization. This is an important generalization in number theory (if you are interested in more details, see the Wikipedia article on Euclidean domains).

## 3. Chinese Remainder Theorem

We now present an interesting aspect of modular arithmetic which is embodied in the Chinese Remainder Theorem, so named because its earliest known statement was by the Chinese mathematician Sunzi in the 3rd century AD. Intuitively, it asserts that specifying the remainders of $x$ upon division by each of a set of pairwise coprime moduli is equivalent to specifying a single remainder of $x$ modulo their product.

The simplest case of the theorem is as follows.

**Claim.** For $n_1, n_2$ with $\gcd(n_1, n_2) = 1$, there is exactly one $x \pmod{n_1 n_2}$ that satisfies the equations

$$x \equiv a_1 \pmod{n_1} \qquad x \equiv a_2 \pmod{n_2}$$

**Proof.** Since $\gcd(n_1, n_2) = 1$, we know by Extended Euclid that there exist integers $c_1, c_2$ such that

$$c_1 n_1 + c_2 n_2 = 1$$

Now we claim that the integer $x = a_1 c_2 n_2 + a_2 c_1 n_1$ satisfies the equations. To check this, we can write

$$x = a_1 c_2 n_2 + a_2 c_1 n_1 = a_1 (1 - c_1 n_1) + a_2 c_1 n_1 = a_1 + (a_2 - a_1) c_1 n_1$$

Hence we see that $x \equiv a_1 \pmod{n_1}$, as required. By exactly the same argument, switching the subscripts $1$ and $2$, we see also that $x \equiv a_2 \pmod{n_2}$. Hence $x$ does indeed satisfy both equations.

To complete the proof, we need to verify that $x$ is unique modulo $n_1 n_2$. To see this, suppose that the integers $x$ and $y$ both satisfy the equations. Thus in particular $x \equiv y \pmod{n_1}$ and $x \equiv y \pmod{n_2}$. This implies that $(x - y)$ is divisible by $n_1$ and also by $n_2$. But since $\gcd(n_1, n_2) = 1$, this means that $(x - y)$ must be divisible by $n_1 n_2$, and hence $x \equiv y \pmod{n_1 n_2}$, as required. $\blacksquare$

Looking back at the above proof, note that the integers $c_1, c_2$ that show up in the definition of $x$ actually have a specific meaning as inverses. Specifically, recall from our discussion of Extended Euclid that in the equation above, $c_1$ is the inverse of $n_1$ modulo $n_2$; and similarly, $c_2$ is the inverse of $n_2$ modulo $n_1$. (Both of these inverses exist because $\gcd(n_1, n_2) = 1$.) Thus the solution $x$ that we constructed in the proof has the form

$$x = a_1 b_1 + a_2 b_2$$

where $b_1 = n_2 (n_2^{-1} \bmod n_1)$ and $b_2 = n_1 (n_1^{-1} \bmod n_2)$. Note that this implies

$$b_1 \equiv \begin{cases} 1 \pmod{n_1} \\ 0 \pmod{n_2} \end{cases} \qquad b_2 \equiv \begin{cases} 0 \pmod{n_1} \\ 1 \pmod{n_2} \end{cases}$$

Hence we can view $b_1$ and $b_2$ as "basis vectors", in the sense that $b_1$ has coordinate $1$ in the "direction" $n_1$ and coordinate $0$ in the "direction" $n_2$, and vice versa for $b_2$. Thus, in order to satisfy the two congruences, our solution $x$ should be a linear combination of $b_1$ and $b_2$, with coefficients $a_1$ and $a_2$ respectively.

The above result can readily be extended to the full Chinese Remainder Theorem, which is stated as follows.

**Chinese Remainder Theorem.** Let $n_1, n_2, \ldots, n_k$ be positive integers that are coprime to each other, and let $N = \prod_{i=1}^{k} n_i$. Then for any sequence of integers $a_1, a_2, \ldots, a_k$, there is a unique integer $x \pmod N$ that satisfies all the congruences

$$x \equiv a_i \pmod{n_i}, \quad i = 1, 2, \ldots, k$$

We won't prove the full theorem in detail here, but we will sketch two approaches.

The first approach is to iterate the result of the $k = 2$ version of the theorem that we proved above. Namely, we first use that version to find an $x$ that satisfies the first two congruences (for moduli $n_1$ and $n_2$). This $x$ has a certain (unique) value modulo $n_1 n_2$, which we will call $a_{12}$. Now we can replace the first two congruences by the single congruence $x \equiv a_{12} \pmod{n_1 n_2}$. Note that $n_1 n_2$ is also coprime with all the other $n_i$. We now have a smaller problem with $k - 1$ rather than $k$ congruences, and we can continue to iterate until we are finished.

The second approach is to extend the "coordinate" view of our earlier proof for $k = 2$: we construct basis vectors $b_i$ for each $i$ using inverses as before, and then derive the solution $x = \sum_i a_i b_i$ as a linear combination of these basis vectors. Following our earlier construction, the correct definition for each $b_i$ should be $b_i = \frac{N}{n_i} \left( \left( \frac{N}{n_i} \right)^{-1} \bmod n_i \right)$. Note that each $b_i$ is $1$ modulo $n_i$ and $0$ modulo every other $n_j$. If you are interested, you may like to check that this solution works as before.

## 4. Fermat's Little Theorem

To conclude this note, we'll prove a theorem that'll be useful in future lectures, called Fermat's Little Theorem. This is a standard fact from number theory which tells us that exponentiation is periodic when done modulo a prime, and that period is one less than the prime in question. This theorem will be the key tool when we prove the correctness of RSA in the next note. The proof goes as follows.

**Theorem 6.3 (Fermat's Little Theorem).** For any prime $p$ and any $a \in \{1, 2, \ldots, p-1\}$, we have $a^{p-1} \equiv 1 \pmod p$.

**Proof.** Let $S$ denote the set of non-zero integers mod $p$, i.e., $S = \{1, 2, \ldots, p-1\}$. Consider the sequence of numbers $a, 2a, 3a, \ldots, (p-1)a$ mod $p$. We already saw in the previous note that, whenever $\gcd(p, a) = 1$ (i.e., $p$ and $a$ are coprime — which certainly holds here, since $p$ is prime and $1 \le a \le p-1$), these numbers are all distinct. Therefore, since none of them is zero, and there are $p - 1$ of them, they must include each element of $S$ exactly once. Therefore, the set of numbers

$$S' = \{a \bmod p, \; 2a \bmod p, \; \ldots, \; (p-1)a \bmod p\}$$

is exactly the same as $S$ (just in a different order)!

Now suppose we take the product of all numbers in $S$, mod $p$. Clearly, this product is

$$1 \times 2 \times \cdots \times (p-1) \equiv (p-1)! \pmod p$$

On the other hand, what if we take the product of all the numbers in $S'$? Clearly this is

$$a \times 2a \times \cdots \times (p-1)a \equiv a^{p-1} (p-1)! \pmod p$$

But from our observation in the previous paragraph that the sets of numbers in $S$ and in $S'$ are exactly the same mod $p$, the two products must in fact be equal mod $p$. Hence we have

$$(p-1)! \equiv a^{p-1} (p-1)! \pmod p$$

Finally, since $p$ is prime, we know that every non-zero integer has an inverse mod $p$, and therefore $(p-1)!$ has an inverse mod $p$. Hence we can multiply both sides of the last congruence by the inverse of $(p-1)!$ to get $a^{p-1} \equiv 1 \pmod p$, as required. $\blacksquare$

