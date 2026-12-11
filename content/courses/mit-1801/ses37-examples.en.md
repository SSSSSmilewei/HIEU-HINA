# Worked Example: Exploiting Derivative Rules

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Every differentiation rule $F'(x) = f(x)$ corresponds to a rule for finding the anti-derivative $F(x)$ of some function $f$.

a) Find an anti-derivative rule that is the inverse of the sum rule $(f + g)'(x) = f'(x) + g'(x)$.

b) Find an anti-derivative rule that is the inverse of the product rule $(f \cdot g)'(x) = f(x)g'(x) + f'(x)g(x)$.

<details>
<summary>Solution</summary>

**a)** If $F$ and $G$ are the anti-derivatives of $f$ and $g$, respectively, then:

$$
f(x) + g(x) \text{ has antiderivative } F(x) + G(x).
$$

We can check this result by differentiating.

**b)** If $F$ and $G$ are the anti-derivatives of $f$ and $g$, respectively, then:

$$
F(x)g(x) + f(x)G(x) \text{ has antiderivative } F(x) \cdot G(x).
$$

Later we will study a technique called "integration by parts", which is closely related to this anti-differentiation formula. It relies upon the fact that the anti-derivative of $F(x)g(x)$ is equal to $F(x)G(x)$ minus the anti-derivative of $G(x)f(x)$.

</details>
