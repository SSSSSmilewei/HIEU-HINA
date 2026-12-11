# Worked Example: The sinc Function

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

The (non-normalized) **sinc function** is defined as

$$
\operatorname{sinc}(x) = \frac{\sin x}{x}.
$$

This function is used in signal processing, a field that includes audio recording and radio transmission.

Using what you know about the graphs of $\sin x$ and $\dfrac1x$, together with what you have learned in this session, sketch $\operatorname{sinc}(x) = \sin x \cdot \dfrac1x$.

<details>
<summary>Solution</summary>

Since $\displaystyle\lim_{x \to 0} \frac{\sin x}{x} = 1$, we stipulate (filling in the removable discontinuity) that $\operatorname{sinc}(0) = 1$.

Since $\sin x$ oscillates between positive and negative values, $\operatorname{sinc}(x)$ oscillates as well. Apart from $x = 0$, the graph of $\operatorname{sinc}(x)$ has the same $x$-intercepts as $\sin x$.

We know that $-1 \le \sin x \le 1$, so (for $x > 0$) we certainly have

$$
-\frac1x \le \frac{\sin x}{x} \le \frac1x.
$$

The graph of $\operatorname{sinc}(x)$ oscillates back and forth between the graph of $\dfrac1x$ and the graph of $-\dfrac1x$.

> Figure 1: Graphs of $\sin x$ (green), $\dfrac1x$ (blue), and $-\dfrac1x$ (red).

To draw the graph of $\operatorname{sinc}(x)$, first superpose the graphs of $\sin x$, $\dfrac1x$, and $-\dfrac1x$ (see Figure 1).

Since $\sin(-x) = -\sin x$, we have $\dfrac{\sin(-x)}{-x} = \dfrac{\sin x}{x}$: $\operatorname{sinc}(x)$ is an even function. (For example, on $-\pi < x < 0$, both $\dfrac1x$ and $\sin x$ are negative, so their quotient is positive.) With this in mind, we can quickly guess the graph of $\operatorname{sinc}(x)$: it takes on its maximum value 1 at $x = 0$, oscillating to either side with amplitude decaying, as $|x|$ grows, like $\dfrac{1}{|x|}$, and crossing the $x = \pm\pi, \pm2\pi, \ldots$-axis at $x$ (Figure 2). (It is hard to tell what the graph looks like near $x = 0$. You can plot a few points with a calculator, or return to this problem once you have learned more calculus.)

(*Translator's note: the two-sided inequality $-\dfrac1x \le \dfrac{\sin x}{x} \le \dfrac1x$ must be reversed when $x < 0$; in the form $-\dfrac{1}{|x|} \le \operatorname{sinc}(x) \le \dfrac{1}{|x|}$ it holds for all $x \ne 0$.*)

> Figure 2: The graph of $\operatorname{sinc}(x)$.

</details>
