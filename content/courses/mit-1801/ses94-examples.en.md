# Worked Example: Finding the Sum of a Geometric Series

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

In lecture we saw a geometric argument that $1 + \dfrac12 + \dfrac14 + \dfrac18 + \cdots = 2$. Answer the following questions to complete an algebraic proof of this result.

First we prove by mathematical induction that

$$
S_N = \sum_{n=0}^N \frac{1}{2^n} = \frac{2^{N+1} - 1}{2^N}.
$$

Finally, show that $\displaystyle\lim_{N \to \infty} S_N = 2$.

a) (Base case) Show that $S_0 = \dfrac{2 - 1}{2^0} = 1$.

b) (Induction hypothesis and induction step) Suppose that

$$
S_{N-1} = \frac{2^{(N-1)+1} - 1}{2^{N-1}} = \frac{2^N - 1}{2^{N-1}}.
$$

Add $\dfrac{1}{2^N}$ to both sides and show that

$$
S_N = \frac{2^{N+1} - 1}{2^N}.
$$

This completes the induction proof.

c) Show that if $S_N = \dfrac{2^{N+1} - 1}{2^N}$, then $\displaystyle\lim_{N \to \infty} S_N = 2$.

<details>
<summary>Solution</summary>

Students often find mathematical induction intimidating or confusing. Once you have mastered the technique, however, you will find that the hardest part of the proof may be the high-school-level algebraic manipulations.

**a)** The hardest part of this step is understanding and using summation notation.

$$
S_0 = \sum_{n=0}^0 \frac{1}{2^n} = \frac{1}{2^0} = 1.
$$

**b)** This step requires careful handling of fractions, but is otherwise straightforward. Starting from

$$
S_{N-1} = \frac{2^N - 1}{2^{N-1}}
$$

, apply the definition of $S_N$ to the left-hand side to get

$$
\sum_{n=0}^{N-1} \frac{1}{2^n} = \frac{2^N - 1}{2^{N-1}}.
$$

Then add $\dfrac{1}{2^N}$ to both sides:

$$
\sum_{n=0}^{N-1} \frac{1}{2^n} + \frac{1}{2^N} = \frac{2^N - 1}{2^{N-1}} + \frac{1}{2^N}.
$$

Expanding the sums and adding completes the proof:

$$
\begin{aligned}
\frac{1}{2^0} + \frac{1}{2} + \cdots + \frac{1}{2^{N-1}} + \frac{1}{2^N} &= \frac{2(2^N - 1)}{2 \cdot 2^{N-1}} + \frac{1}{2^N}, \\
S_N &= \frac{2^{N+1} - 2}{2^N} + \frac{1}{2^N} \qquad (S_N \text{ definition of}) \\
S_N &= \frac{2^{N+1} - 1}{2^N}.
\end{aligned}
$$

**c)** This is a direct limit computation:

$$
\lim_{N \to \infty} S_N = \lim_{N \to \infty} \frac{2^{N+1} - 1}{2^N} = \lim_{N \to \infty} \left(\frac{2^{N+1}}{2^N} - \frac{1}{2^N}\right) = \lim_{N \to \infty} \left(2 - \frac{1}{2^N}\right) = 2 - \lim_{N \to \infty} \frac{1}{2^N} = 2.
$$

To summarize, we first showed that $\dfrac{1}{2^0} + \dfrac12 + \cdots + \dfrac{1}{2^{N-1}} + \dfrac{1}{2^N} = \dfrac{2^{N+1} - 1}{2^N}$, and then showed that as the number of terms in this sum tends to infinity, the value of the sum tends to 2.

</details>
