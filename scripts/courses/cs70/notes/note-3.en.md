# Note 3: Proof by Contraposition and Contradiction

> This page follows the official UC Berkeley CS70 notes (© UC Berkeley Regents, eecs70.org), lightly edited for clarity. For internal study use only.

We now move to our second proof technique. Recall from our discussion on propositional logic that any implication $P \implies Q$ is equivalent to its contrapositive $\lnot Q \implies \lnot P$. Yet, sometimes $\lnot Q \implies \lnot P$ can be much simpler to prove than $P \implies Q$. Thus, a proof by contraposition proceeds by proving $\lnot Q \implies \lnot P$ instead of $P \implies Q$.

## Proof by Contraposition

- **Goal**: To prove $P \implies Q$.
- **Approach**: Assume $\lnot Q$ $\cdots$ therefore $\lnot P$.
- **Conclusion**: $\lnot Q \implies \lnot P$, which is equivalent to $P \implies Q$.

Consider now the following theorem:

**Theorem 3.1.** Let $n$ be a positive integer and let $d$ divide $n$. If $n$ is odd then $d$ is odd.

Proving this via the technique of direct proof seems difficult; we would assume $n$ is odd in Step 1, but then what? An approach via contraposition, on the other hand, turns out to be much easier.

> **Concept check!** What is the contrapositive of Theorem 3.1? (Answer: If $d$ is even, then $n$ is even.)

**Proof of Theorem 3.1.** We proceed by contraposition. Assume that $d$ is even. Then, by definition, $d = 2k$ for some $k \in \mathbb{Z}$. Because $d \mid n$, then $n = dl$ for some $l \in \mathbb{Z}$. Combining these two statements, we have $n = dl = (2k)l = 2(kl)$. We conclude that $n$ is even. ∎

Note that this time, the first line of our proof stated our proof technique — this is good practice for any proof, similar to how commenting code is good practice when programming. Stating your proof technique like this is an enormous aid to your reader in understanding where your proof will go next. (Let us not forget that a reader who understands your proof, such as a teaching assistant or instructor, is much more likely to give you a good grade for it!)

As another illustration of proof by contraposition, we will prove a famous theorem called the **Pigeonhole Principle**. Although the statement of the theorem may seem simple, it has surprising consequences.

**Theorem 3.2 (Pigeonhole Principle).** Let $n$ and $k$ be positive integers. Place $n$ objects into $k$ boxes. If $n > k$, then at least one box must contain multiple objects.

The name of the theorem comes from imagining that the $n$ objects are pigeons and we are trying to place them in pigeonholes.

**Proof of Theorem 3.2.** We proceed by contraposition. If all boxes contain at most one object, then the number of objects is at most the number of boxes, i.e., $n \le k$. ∎

The utility of the theorem stems from the fact that it holds regardless of the configuration of the objects in the boxes. In situations where the objects are placed in the boxes in a complicated way, the conclusions of the theorem can be non-trivial.

Here is an example. A quick search on the Internet reveals that the number of hairs on the human head is roughly, on average, 100,000. So, we may be reasonably confident that no human has more than 500,000 hairs on his or her head. On the other hand, the population of San Francisco (as of 2024) exceeds 800,000. If we think of the residents of San Francisco as "pigeons" and the number of hairs on a resident's head as the "box" into which he or she falls, then the Pigeonhole Principle allows us to conclude the intriguing fact that there are two people in San Francisco with exactly the same number of hairs on their heads! (Of course, this argument tells us nothing about what that number is.)

## Proof by Contradiction

Of all the proof techniques we discuss in this note, it's perhaps hardest to resist the appeal of this one; after all, who wouldn't want to use a technique known as reductio ad absurdum, i.e., reduction to an absurdity? The idea in a proof by contradiction is to assume that the claim you wish to prove is false (yes, this seems backwards, but bear with us). Then, you show that this leads to a conclusion which is utter nonsense: a contradiction. Hence, you conclude that your claim must in fact have been true.

> **Concept check!** A proof by contradiction relies crucially on the fact that if a proposition is not false, then it must be true. Which law from a previous lecture embodied this black or white interpretation of a statement? (Answer: the law of the excluded middle.)

- **Goal**: To prove $P$.
- **Approach**: Assume $\lnot P$ $\cdots$ $R$ $\cdots$ $\lnot R$.
- **Conclusion**: $\lnot P \implies (\lnot R \land R)$, which is a contradiction. Thus, $P$.

If you are not convinced by the intuitive explanation thus far as to why proof by contradiction works, here is the formal reasoning: A proof by contradiction shows that $\lnot P \implies (\lnot R \land R) \equiv \mathrm{False}$. The contrapositive of this statement is $\mathrm{True} \implies P$, which means that $P$ must be true.

Let us now take this proof technique on a trial run. Note that in doing so, we are continuing a long-standing legacy — the proof of the theorem below dates back more than 2000 years to the ancient Greek mathematician, Euclid of Alexandria! (It is perhaps worth pausing here to appreciate the true scale of this statement — how many aspects of our human heritage remain relevant after multiple millennia? Music? Fashion? All of these are quickly outdated with time. But mathematics is, in a sense, timeless.)

**Theorem 3.3.** There are infinitely many prime numbers.

To appreciate the power of contradiction, let us pause for a moment to ponder how we might try to prove Theorem 3.3 via a different proof technique, such as, say, a direct proof. It seems very difficult, right? How would you construct infinitely many prime numbers? The remarkable thing about contradiction, however, is that if we assume the statement is false, i.e., there are only finitely many primes, bad things will happen.

To proceed, we now state a simple lemma which is handy in showing Theorem 3.3. Its proof will be deferred to a future lecture in which we learn about induction.

**Lemma 3.1.** Every natural number greater than one is either prime or has a prime divisor.

**Proof of Theorem 3.3.** We proceed by contradiction. Suppose that Theorem 3.3 is false, i.e., that there are only finitely many primes, say $k$ of them. Then, we can enumerate them: $p_1, p_2, p_3, \ldots, p_k$. Now, define the number $q := p_1 p_2 p_3 \cdots p_k + 1$, which is the product of all primes plus one. We claim that $q$ cannot be prime. Why? Because by definition, it is larger than all the primes $p_1$ through $p_k$! By Lemma 3.1, we therefore conclude that $q$ has a prime divisor, $p$. This will be our statement $R$. Next, because $p_1, p_2, p_3, \ldots, p_k$ are all the primes, $p$ must be equal to one of them; thus, $p$ divides $r := p_1 p_2 p_3 \cdots p_k$. Hence, $p \mid q$ and $p \mid r$, implying $p \mid (q - r)$. But $q - r = 1$, implying $p = 1$, and hence $p$ is not prime; this is the statement $\lnot R$. We thus have $R \land \lnot R$, which is a contradiction, as desired. ∎

Now that we're warmed up, let's tackle another classic proof involving contradictions. Recall that a rational number is a number that can be expressed as the ratio of two integers. For example, $2/3$, $5/3$, and $16/9$ are rational numbers. Numbers which cannot be expressed as fractions, on the other hand, are called irrational. Now, how about $\sqrt{2}$? Do you think it's rational or irrational? The answer is as follows.

**Theorem 3.4.** $\sqrt{2}$ is irrational.

Before giving the proof, let us ask a crucial question: Why should contradiction be a good candidate proof technique to try here? Well, consider this: Theorem 3.3 and Theorem 3.4 share something fundamental in common — in both cases, we wish to show that something doesn't exist. For example, for Theorem 3.3, we wished to show that a largest prime doesn't exist, and for Theorem 3.4, we wish to show that integers $a$ and $b$ satisfying $\sqrt{2} = a/b$ don't exist. In general, proving that something doesn't exist seems difficult. But this is actually one setting in which proof by contradiction shines.

To prove Theorem 3.4, we use the following simple lemma. (In Section 6, we ask you to prove Lemma 3.2.)

**Lemma 3.2.** If $a^2$ is even, then $a$ is even.

**Proof of Theorem 3.4.** We proceed by contradiction. Assume that $\sqrt{2}$ is rational. By the definition of rational numbers, there are integers $a$ and $b \ne 0$ with no common factor other than 1, such that $\sqrt{2} = a/b$. Let our assertion $R$ state that $a$ and $b$ share no common factors. Now, for any numbers $x$ and $y$, we know that $x = y \implies x^2 = y^2$. Hence $2 = a^2/b^2$. Multiplying both sides by $b^2$, we have $a^2 = 2b^2$. Since $b$ is an integer, it follows that $b^2$ is an integer, and thus $a^2$ is even (by the definition of evenness). Plugging in Lemma 3.2, we hence have that $a$ is even. In other words, there exists an integer $c$ such that $a = 2c$. Combining all our facts thus far, we have that $2b^2 = 4c^2$, or $b^2 = 2c^2$. Since $c$ is an integer, $c^2$ is an integer, and hence $b^2$ is even. Thus, again applying Lemma 3.2, we conclude that $b$ is even. But we have just shown that both $a$ and $b$ are even. In particular, this means they share the common factor 2. This implies $\lnot R$. We conclude that $R \land \lnot R$ holds; thus, we have a contradiction, as desired. ∎

## Proof by Cases

Here is a fun proof; it relies on another proof technique known as proof by cases, which we will touch on informally in this section. Specifically, the idea behind a proof by cases is as follows: Sometimes when we wish to prove a claim, we don't know which of a set of possible cases is true, but we know that at least one of the cases is true. What we can do then is to prove the result in all cases; then, clearly the general statement must hold.

**Theorem 3.5.** There exist irrational numbers $x$ and $y$ such that $x^y$ is rational.

**Proof.** We proceed by cases. Note that the statement of the theorem is quantified by an existential quantifier: thus, to prove our claim, it suffices to demonstrate a single $x$ and $y$ such that $x^y$ is rational. To do so, let $x = \sqrt{2}$ and $y = \sqrt{2}$. Let us divide our proof into two cases, exactly one of which must be true:

- Case (a): $\left(\sqrt{2}\right)^{\sqrt{2}}$ is rational, or
- Case (b): $\left(\sqrt{2}\right)^{\sqrt{2}}$ is irrational.

Case (a): Assume first that $\left(\sqrt{2}\right)^{\sqrt{2}}$ is rational. But this immediately yields our claim, since $x$ and $y$ are irrational numbers such that $x^y$ is rational.

Case (b): Assume now that $\left(\sqrt{2}\right)^{\sqrt{2}}$ is irrational. Our first guess for $x$ and $y$ was not quite right, but now we have a new irrational number to play with, $\left(\sqrt{2}\right)^{\sqrt{2}}$. So, let's try setting $x = \left(\sqrt{2}\right)^{\sqrt{2}}$ and $y = \sqrt{2}$. Then,

$$x^y = \left(\left(\sqrt{2}\right)^{\sqrt{2}}\right)^{\sqrt{2}} = \left(\sqrt{2}\right)^{\sqrt{2}\cdot\sqrt{2}} = \left(\sqrt{2}\right)^{2} = 2$$

where the second equality follows from the axiom $(x^y)^z = x^{yz}$. But now we again started with two irrational numbers $x$ and $y$ and obtained a rational $x^y$.

Since one of case (a) or case (b) must hold, we thus conclude that the statement of Theorem 3.5 is true. ∎

Before closing, let us point out a peculiarity of the proof above. What were the actual numbers $x$ and $y$ satisfying the claim of Theorem 3.5? Were they $x = \sqrt{2}$ and $y = \sqrt{2}$? Or $x = \left(\sqrt{2}\right)^{\sqrt{2}}$ and $y = \sqrt{2}$? Well, since we did a case analysis, it's not clear which of the two choices is actually the correct one. In other words, we have just demonstrated something rather remarkable known as a non-constructive proof: We've proven that some object $X$ exists, but without explicitly revealing what $X$ itself is!

## Common Errors When Writing Proofs

The ability to write clean and concise proofs is a remarkable thing, and is arguably among the highest forms of intellectual enlightenment one can achieve. It requires your mind to critically reflect on its own inner workings (i.e., your thought processes), and reorganize them into a coherent and logical sequence of thoughts. In other words, your mind is improving itself at a very fundamental level, transcending the boundaries of computer science or any particular area of study. As with any such fundamental achievement, developing the ability to write rigorous proofs is likely among the most difficult learning challenges you will face in university, so do not despair if it gives you trouble; you are not alone. There is simply no substitute here for lots and lots of practice: read lots of proofs and try to emulate their style and form as you develop your own approaches.

To help get you started on your way, we now raise some red flags regarding common pitfalls in composing proofs. Let us begin with a simple, but common error.

**Claim 3.1.** $-2 = 2$.

**Proof?** Assume $-2 = 2$. Squaring both sides, we have $(-2)^2 = 2^2$, or $4 = 4$, which is true. We conclude that $-2 = 2$, as desired. ♠

The theorem is obviously false, so what did we do wrong? Our arithmetic is correct, and each step rigorously follows from the previous step. So, the error must lie in the very beginning of the proof, where we made a brazen assumption: that $-2 = 2$. But wait, wasn't this the very statement we were trying to prove? Exactly. In other words, to prove the statement $P \equiv$ "$-2 = 2$", we just proved that $P \implies \mathrm{True}$, which is not the same as proving $P$. Lesson #1: When writing proofs, do not assume the claim you aim to prove!

Lesson #2 is about the number zero: In particular, never forget to consider the case where your variables take on the value 0. Otherwise, this can happen:

**Claim 3.2.** $1 = 2$.

**Proof?** Assume that $x = y$ for integers $x, y \in \mathbb{Z}$. Then,

$$
\begin{aligned}
x^2 - xy &= x^2 - y^2 && \text{(since } x = y\text{)} \\
x(x - y) &= (x + y)(x - y) \\
x &= x + y && \text{(divide both sides by } x - y\text{)} \\
x &= 2x
\end{aligned}
$$

Setting $x = y = 1$ yields the claim. ♠ But, clearly $1 \ne 2$, unless your grade school teachers were lying to you. Where did we go wrong? In deriving the third equality, we divided by $(x - y)$. What is the value of $(x - y)$ in our setting? Zero. Dividing by zero is not well-defined; thus the third equality does not hold.

Lesson #3 says to be careful when mixing negative numbers and inequalities. For example:

**Claim 3.3.** $4 \le 1$.

**Proof?** We know that $-2 \le 1$; squaring both sides of this inequality yields $4 \le 1$. ♠

> **Concept check!** To see why this proof fails, ask yourself this: If $a \le b$, is it necessarily true that $|a| \le |b|$? Can you give a counterexample?

In addition, do not forget that multiplying an inequality by a negative number flips the direction of the inequality! For example, multiplying both sides of $-2 < 5$ by $-1$ yields $2 > -5$, as you would expect.

## Style and Substance in Proofs

We conclude with some general words of advice. First, get in the habit of thinking carefully before you write down the next sentence of your proof. If you cannot explain clearly why the step is justified, you are making a leap and you need to go back and think some more. In theory, each step in a proof must be justified by appealing to a definition or general axiom. In practice, the depth to which one must do this is a matter of taste. For example, we could break down the step "Since $a$ is an integer, $(2a^2 + 2a)$ is an integer" into several more steps. [Exercise: what are they?] A justification can be stated without proof only if you are absolutely confident that (1) it is correct and (2) the reader will automatically agree that it is correct.

Notice that in the proof that $\sqrt{2}$ is irrational, we used the result "For any integer $n$, if $n^2$ is even then $n$ is even" twice. This suggests that it may be a useful fact in many proofs. A subsidiary result that is useful in a more complex proof is called a lemma. It is often a good idea to break down a long proof into several lemmas. This is similar to the way in which large programming tasks should be divided up into smaller subroutines. Furthermore, make each lemma (like each subroutine) as general as possible so it can be reused elsewhere.

The dividing line between lemmas and theorems is not clear-cut. Usually, when writing a paper, the theorems are those propositions that you want to "export" from the paper to the rest of the world, whereas the lemmas are propositions used locally in the proofs of your theorems. There are, however, some lemmas (for example, the Pumping Lemma and the Lifting Lemma) that are perhaps more famous and important than the theorems they were used to prove.

Finally, you should remember that the point of this lecture was not the specific statements we proved, but the different proof strategies, and their logical structure. Make sure you understand them clearly; you will be using them when you write your own proofs in homework and exams, and of course well beyond CS70.

## Exercises

1. Generalize the proof of the sum-of-digits theorem from Note 1 so that it works for any positive integer $n$. (Hint: Suppose $n$ has $k$ digits, and write $a_i$ for the digits of $n$, so that $n = \sum_{i=0}^{k-1} \left(a_i \cdot 10^i\right)$.)
2. Prove Lemma 3.2. (Hint: First try a direct proof. Then, try contraposition. Which proof approach is better suited to proving this lemma?)
