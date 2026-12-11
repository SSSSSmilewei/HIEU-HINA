# Worked Example: Secants and Tangents

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

We defined the tangent line as a limit of secant lines. We also know that as $\Delta x$ approaches 0 the slope of the secant $\dfrac{\Delta f}{\Delta x}$ approaches the slope of the tangent line. How close to 0 does $\Delta x$ have to be for $\dfrac{\Delta f}{\Delta x}$ to be close to the slope of the tangent line?

We'll use the interactive demo **Secant Approximation** (see the "Interactive Demo" link at the bottom of the page) to look at a few examples. Use the dropdown menu in the lower left corner to select the function $f(x) = 0.5x^3 - x$. Use the red and yellow sliders to answer part (a) of each question, then check the Tangent checkbox to answer part (b). Be sure to uncheck Tangent before starting the next problem.

You may find it helps to work with a partner on this exercise.

1. Move the red slider to $x = -0.75$; we'll investigate the slopes of secant lines passing through the point $(-0.75, f(-0.75))$.
   - (a) Use the yellow slider to find the value of $\dfrac{\Delta y}{\Delta x}$ when $x = -0.75$ and $\Delta x$ has each of the following values: $-0.5, -0.25, 0.25, 0.5$.
   - (b) Use the Tangent checkbox to find the (approximate) slope of the tangent line to the graph of $f(x)$ at $x = -0.75$.
   - (c) Find a value of $\Delta x$ for which the value of $\dfrac{\Delta y}{\Delta x}$ is within 0.1 units of the slope of the tangent line.
2. Now use the red slider to set $x = 0$.
   - (a) Find $\dfrac{\Delta y}{\Delta x}$ when $x = 0$ and $\Delta x$ has the values: $-0.5, -0.25, 0.25, 0.5$.
   - (b) Find the slope of the tangent line to the graph of $f(x)$ at $x = 0$.
   - (c) Find a value of $\Delta x$ for which the value of $\dfrac{\Delta y}{\Delta x}$ is within 0.1 units of the slope of the tangent line.
3. Let $x = 0.75$.
   - (a) Find $\dfrac{\Delta y}{\Delta x}$ when $x = 0.75$ and $\Delta x$ has the values: $-0.5, -0.25, 0.25, 0.5$.
   - (b) Find the slope of the tangent line to the graph of $f(x)$ at $x = 0.75$.
   - (c) Find a value of $\Delta x$ for which the value of $\dfrac{\Delta y}{\Delta x}$ is within 0.1 units of the slope of the tangent line.
4. Compare your answers to the previous problems.
   - (a) Was your answer to part (c) the same for each problem?
   - (b) For some values of $x$, $\dfrac{\Delta y}{\Delta x}$ was close to the slope of the tangent line when $\Delta x = 0.5$. For other values of $x$ it was not. Can you make any conjectures about when you need a very small value of $\Delta x$ in order for $\dfrac{\Delta y}{\Delta x}$ to be close to the slope of the tangent line?

(If you can't open the interactive demo, you can compute directly with the formula $\dfrac{\Delta y}{\Delta x} = \dfrac{f(x + \Delta x) - f(x)}{\Delta x}$; the slope of the tangent line is $f'(x) = 1.5x^2 - 1$ — a differentiation formula you will learn later in this unit.)

<details>
<summary>Solution</summary>

**1.** (a)

| $\Delta x$ | $\Delta y / \Delta x$ |
|---|---|
| −0.50 | 0.53 |
| −0.25 | 0.16 |
| 0.25 | −0.41 |
| 0.50 | −0.59 |

(b) $m \approx -0.16$.

(c) Any non-zero value of $\Delta x$ with $-0.08 \le \Delta x \le 0.10$ is correct.

**2.** (a)

| $\Delta x$ | $\Delta y / \Delta x$ |
|---|---|
| −0.50 | −0.88 |
| −0.25 | −0.97 |
| 0.25 | −0.97 |
| 0.50 | −0.88 |

(b) $m \approx -1$.

(c) Any non-zero value of $\Delta x$ with $-0.46 \le \Delta x \le 0.46$ is correct.

**3.** (a)

| $\Delta x$ | $\Delta y / \Delta x$ |
|---|---|
| −0.50 | −0.59 |
| −0.25 | −0.41 |
| 0.25 | 0.16 |
| 0.50 | 0.53 |

(b) $m \approx -0.16$.

(c) Any non-zero value of $\Delta x$ with $-0.10 \le \Delta x \le 0.08$ is correct.

Note: Because $f(x) = 0.5x^3 - x$ is an odd function, the answers to problem 3 are closely related to the answers to problem 1, and the answers to problem 2 are very symmetric. Later we will learn more about derivatives of odd and even functions.

**4.** (a) There was a much wider range of correct answers in problem 2 than in problems 1 and 3. It's likely that your answers to 1(c) and 3(c) were closer to 0 than your answer to 2(c) was. Also notice that there was a wider range of positive correct answers to 1(c) and a wider range of negative correct answers to 3(c).

(b) If we check the Tangent box, then move the red slider without changing the (nonzero) value of $\Delta x$, we see that the angle between the tangent and secant lines is greatest where the graph is curved. If the graph of $y = f(x)$ is sharply curved, $\Delta x$ must be very close to 0 for the secant line to be close to the tangent line.

You may also have noticed that the difference between the slope of the secant and the slope of the tangent line was greater when the slope of the tangent line was large (and when $x$ was large).

Note: Mathematicians frequently ask the question "how small does $\Delta x$ have to be?" and have developed a suite of tools for answering this question in different contexts.

(*Translator's note: in the original, problem 4(b) says 0.5 in the problem statement but 0.25 in the solution; here we follow the problem statement and use 0.5 throughout.*)

</details>
