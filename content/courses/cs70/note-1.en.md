# Note 1: Proofs

> This page follows the official UC Berkeley CS70 notes (© UC Berkeley Regents, eecs70.org), lightly edited for clarity. For internal study use only.

## Proofs

In science, evidence is accumulated through experiments to assert the validity of a statement. Mathematics, in contrast, aims for a more absolute level of certainty. A mathematical proof provides a means for guaranteeing that a statement is true. Proofs are very powerful and are in some ways like computer programs. Indeed, there is a deep historic link between these two concepts that we will touch upon later in this course — the invention of computers is intimately tied to the exploration of the idea of a mathematical proof about a century ago.

So what types of "computer science-related" statements might we want to prove? Here are two examples: does program $P$ halt on every input? Does program $P$ correctly compute the function $f(x)$, i.e., does it output $f(x)$ on input $x$, for every $x$? Note that each of these statements refers to the behavior of a program on infinitely many inputs. For such a statement, we can try to provide evidence that it is true by testing that it holds for many values of $x$. Unfortunately, this does not guarantee that the statement holds for the infinitely many values of $x$ that we did not test! To be certain that the statement is true, we must provide a rigorous proof.

So what is a proof? A proof is a finite sequence of steps, called logical deductions, which establishes the truth of a desired statement. In particular, the power of a proof lies in the fact that using finite means, we can guarantee the truth of a statement with infinitely many cases.

More specifically, a proof is typically structured as follows. Recall that there are certain statements, called axioms or postulates, that we accept without proof (we have to start somewhere). Starting from these axioms, a proof consists of a sequence of logical deductions: simple steps that apply the rules of logic. This results in a sequence of statements where each successive statement is necessarily true if the previous statements were true. This property is enforced by the rules of logic: each statement follows from the previous statements. These rules of logic are a formal distillation of laws that are traditionally thought to underlie human thinking. They play a central role in the design of computers, starting with digital logic design, the fundamental principles behind the design of digital circuits. At a more advanced level, these rules of logic play an indispensable role in artificial intelligence, one of whose ultimate goals is to emulate human thought on a computer.

Organization of this note: we begin in Section 2 by setting notation and stating basic mathematical facts used throughout this note. We then introduce our first proof technique, direct proof (Section 3).

## Notation and Basic Facts

In this note, we use the following notation and basic mathematical facts. Let $\mathbb{Z}$ denote the set of integers and $\mathbb{N}$ the set of natural numbers:

$$\mathbb{Z} = \{\ldots, -2, -1, 0, 1, 2, \ldots\}, \qquad \mathbb{N} = \{0, 1, 2, \ldots\}$$

Recall that the sum or product of two integers is an integer, i.e., the set of integers is closed under addition and multiplication. The set of natural numbers is also closed under addition and multiplication.

Given integers $a$ and $b$, we say that $a$ divides $b$ (denoted $a \mid b$) if there exists an integer $q$ such that $b = aq$. For example, $2 \mid 10$ because there exists an integer $q = 5$ such that $10 = 5 \cdot 2$. We say a natural number $p \geq 2$ is prime if it is divisible only by $1$ and itself.

Finally, we use the notation $:=$ to indicate a definition. For example, $q := 6$ defines the variable $q$ as having the value $6$.

## Direct Proof

Armed with the language of propositional logic (see Note 2), we will now discuss several common proof techniques that cover a large fraction of actual proofs in the real world. Our first technique is known as a direct proof. Throughout this section, keep in mind that our goal is to give clear and concise proofs. Let's begin with a very simple example.

**Theorem 1.1.** For any $a, b, c \in \mathbb{Z}$, if $a \mid b$ and $a \mid c$, then $a \mid (b + c)$.

> **Concept check!** Let $P(x, y)$ denote "$x \mid y$". Convince yourself that the statement above is equivalent to $(\forall a, b, c \in \mathbb{Z})\,\bigl(P(a, b) \wedge P(a, c) \implies P(a, b + c)\bigr)$.

At a high level, a direct proof proceeds as follows. For each $x$, the proposition we are trying to prove is of the form $P(x) \implies Q(x)$. A direct proof of this starts by assuming $P(x)$ for a generic value of $x$ and eventually concludes $Q(x)$ through a chain of implications:

> **Direct Proof**
> Goal: to prove $P \implies Q$.
> Approach: assume $P$.
> ... (a chain of logical deductions)
> Therefore $Q$.

**Proof of Theorem 1.1.** Assume that $a \mid b$ and $a \mid c$, i.e., there exist integers $q_1$ and $q_2$ such that $b = q_1 a$ and $c = q_2 a$. Then $b + c = q_1 a + q_2 a = (q_1 + q_2)\,a$. Since $\mathbb{Z}$ is closed under addition, we conclude that $q_1 + q_2 \in \mathbb{Z}$, and so $a \mid (b + c)$, as desired.

Easy enough, right? But wait — earlier we said Theorem 1.1 was equivalent to $(\forall a, b, c \in \mathbb{Z})\,\bigl(P(a, b) \wedge P(a, c) \implies P(a, b + c)\bigr)$; where in the proof above did we encounter the $\forall$ quantifier? The key insight is that the proof did not assume any specific values for $a$, $b$, and $c$; indeed, our proof holds for arbitrary $a, b, c \in \mathbb{Z}$. Thus, we have indeed proven the desired claim.

> **Concept check!** Give a direct proof of the following statement: for any $a, b, c \in \mathbb{Z}$, if $a \mid b$ and $a \mid c$, then $a \mid (b - c)$.

Let's try something a little more challenging.

**Theorem 1.2.** Let $0 < n < 1000$ be an integer. If the sum of the digits of $n$ is divisible by $9$, then $n$ is divisible by $9$.

Observe that this statement can also be written in quantifier form. Writing $S(n)$ for the sum of the digits of $n$, the statement says:

$$(\forall n \in \mathbb{Z}^{+})\,\bigl(n < 1000 \implies (9 \mid S(n) \implies 9 \mid n)\bigr)$$

where $\mathbb{Z}^{+}$ denotes the set of positive integers, $\{1, 2, \ldots\}$. Now the proof proceeds as before — we start by assuming, for a generic value of $n$, that the sum of $n$'s digits is divisible by $9$. Then we perform a sequence of implications to conclude that $n$ itself is divisible by $9$.

**Proof of Theorem 1.2.** Let $n$, written in decimal, be the three-digit number $\overline{abc}$, i.e., $n = 100a + 10b + c$. Assume that the sum of the digits of $n$ is divisible by $9$:

$$\exists k \in \mathbb{Z} \text{ such that } a + b + c = 9k$$

Adding $99a + 9b$ to both sides of the above equation, we have:

$$100a + 10b + c = n = 9k + 99a + 9b = 9(k + 11a + b)$$

We conclude that $n$ is divisible by $9$.

Is the converse of Theorem 1.2 also true? Recall that the converse of $P \implies Q$ is $Q \implies P$. The converse of Theorem 1.2 says that for any integer $0 < n < 1000$, if $n$ is divisible by $9$, then the sum of the digits of $n$ is divisible by $9$.

**Theorem 1.3 (Converse of Theorem 1.2).** Let $0 < n < 1000$ be an integer. If $n$ is divisible by $9$, then the sum of the digits of $n$ is divisible by $9$.

**Proof of Theorem 1.3.** Assume that $n$ is divisible by $9$. We use the same notation for the digits of $n$ as we used in Theorem 1.2's proof ($n = 100a + 10b + c$). We proceed as follows:

$$n = 9l \implies 100a + 10b + c = 9l \implies 99a + 9b + (a + b + c) = 9l \implies a + b + c = 9(l - 11a - b)$$

Setting $k = l - 11a - b \in \mathbb{Z}$, we obtain $a + b + c = 9k$. We conclude that the sum of the digits of $n$ is divisible by $9$.

We now come to the moral of this story. We have shown both Theorem 1.2 and its converse, Theorem 1.3. This means that the sum of the digits of $n$ is divisible by $9$ if and only if $n$ is divisible by $9$; in other words, these two statements are logically equivalent. So the key lesson is this: whenever you wish to prove an equivalence $P \iff Q$, always proceed by showing $P \implies Q$ and $Q \implies P$ separately (as we have done here).
