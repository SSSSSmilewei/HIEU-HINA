# Exercises: Linear Transformations and their Matrices

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 30.1

Consider the transformation $T$ that doubles the distance between each point and the origin without changing the direction from the origin to the points. In polar coordinates this is described by

$$
T(r, \theta) = (2r, \theta).
$$

a) Yes or no: is $T$ a linear transformation?

b) Describe $T$ using Cartesian ($xy$) coordinates. Check your work by confirming that the transformation doubles the lengths of vectors.

c) If your answer to (a) was "yes", find the matrix of $T$. If your answer to (a) was "no", explain why $T$ isn't linear.

<details>
<summary>Solution</summary>

a) Yes. In terms of vectors, $T(v) = 2v$, so $T(v_1 + v_2) = 2v_1 + 2v_2 = T(v_1) + T(v_2)$, and $T(cv) = 2cv = cT(v)$.

b) $T(x, y) = (2x, 2y)$. We know $\left\|\begin{bmatrix} x \\ y \end{bmatrix}\right\| = \sqrt{x^2 + y^2}$ and can calculate

$$
\left\|T\begin{bmatrix} x \\ y \end{bmatrix}\right\| = \left\|\begin{bmatrix} 2x \\ 2y \end{bmatrix}\right\| = \sqrt{4(x^2 + y^2)} = 2\left\|\begin{bmatrix} x \\ y \end{bmatrix}\right\|.
$$

This confirms that $T$ doubles the lengths of vectors.

c) We can use our answer to (b) to find that the matrix of $T$ is $\begin{bmatrix} 2 & 0 \\ 0 & 2 \end{bmatrix}$.

</details>

## Problem 30.2

Describe a transformation which leaves the zero vector fixed but which is not a linear transformation.

<details>
<summary>Solution</summary>

If we limit ourselves to "simple" transformations, this is not an easy task!

One way to solve this is to find a transformation that acts differently on different parts of the plane. If $T\begin{bmatrix} x \\ y \end{bmatrix} = \begin{bmatrix} x \\ |y| \end{bmatrix}$, then

$$
T\left(\begin{bmatrix} 1 \\ 1 \end{bmatrix} + \begin{bmatrix} 1 \\ -1 \end{bmatrix}\right) = \begin{bmatrix} 2 \\ 0 \end{bmatrix}
$$

is not equal to

$$
T\begin{bmatrix} 1 \\ 1 \end{bmatrix} + T\begin{bmatrix} 1 \\ -1 \end{bmatrix} = \begin{bmatrix} 2 \\ 2 \end{bmatrix}.
$$

Another approach is to use a nonlinear function to define the transformation: if $T\begin{bmatrix} x \\ y \end{bmatrix} = \begin{bmatrix} x \\ y^2 \end{bmatrix}$, then $T\left(c\begin{bmatrix} x \\ y \end{bmatrix}\right) = \begin{bmatrix} cx \\ c^2y^2 \end{bmatrix}$ is not equal to $cT\begin{bmatrix} x \\ y \end{bmatrix} = \begin{bmatrix} cx \\ cy^2 \end{bmatrix}$.

</details>
