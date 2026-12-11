# Worked Example: Integral of |x|

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Use the geometric definition of the definite integral to compute

$$
\int_{-1}^2 |x|\,dx.
$$

<details>
<summary>Solution</summary>

> Figure 1: the area under $|x|$: there is one triangle between $x = -1$ and 0, and another between 0 and 2.

Geometrically, the value of this integral is the area between the $x$-axis and the graph of $y = |x|$. As illustrated in Figure 1, this is the sum of the areas of a triangle with base 1 and height 1 and a triangle with base 2 and height 2. Therefore:

$$
\int_{-1}^2 |x|\,dx = \frac12 \cdot 1 \cdot 1 + \frac12 \cdot 2 \cdot 2 = \frac52.
$$

You might also reach this conclusion by counting the number of unit squares that fit in the shaded area.

</details>
