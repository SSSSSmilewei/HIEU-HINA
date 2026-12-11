# Exercises: Independence, Basis and Dimension

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 9.1

(3.5 #2. Introduction to Linear Algebra: Strang) Find the largest possible number of independent vectors among:

$$
v_1 = \begin{bmatrix} 1 \\ -1 \\ 0 \\ 0 \end{bmatrix},\ v_2 = \begin{bmatrix} 1 \\ 0 \\ -1 \\ 0 \end{bmatrix},\ v_3 = \begin{bmatrix} 1 \\ 0 \\ 0 \\ -1 \end{bmatrix},\ v_4 = \begin{bmatrix} 0 \\ 1 \\ -1 \\ 0 \end{bmatrix},\ v_5 = \begin{bmatrix} 0 \\ 1 \\ 0 \\ -1 \end{bmatrix},\ v_6 = \begin{bmatrix} 0 \\ 0 \\ 1 \\ -1 \end{bmatrix}.
$$

<details>
<summary>Solution</summary>

Since $v_4 = v_2 - v_1$, $v_5 = v_3 - v_1$, and $v_6 = v_3 - v_2$, the vectors $v_4$, $v_5$, and $v_6$ are dependent on the vectors $v_1$, $v_2$ and $v_3$. To determine the relationship between the vectors $v_1$, $v_2$ and $v_3$ we apply row reduction to the matrix $[\,v_1\ v_2\ v_3\,]$:

$$
\begin{bmatrix} 1 & 1 & 1 \\ -1 & 0 & 0 \\ 0 & -1 & 0 \\ 0 & 0 & -1 \end{bmatrix} \to \begin{bmatrix} 1 & 1 & 1 \\ 0 & 1 & 1 \\ 0 & -1 & 0 \\ 0 & 0 & -1 \end{bmatrix} \to \begin{bmatrix} 1 & 1 & 1 \\ 0 & 1 & 1 \\ 0 & 0 & 1 \\ 0 & 0 & -1 \end{bmatrix} \to \begin{bmatrix} 1 & 1 & 1 \\ 0 & 1 & 1 \\ 0 & 0 & 1 \\ 0 & 0 & 0 \end{bmatrix}.
$$

As there are three pivots, the vectors $v_1$, $v_2$, and $v_3$ are independent. Therefore the largest number of independent vectors among the given six vectors is **three**. This will be the rank of the 4 by 6 matrix of $v$'s.

</details>

## Problem 9.2

(3.5 #20.) Find a basis for the plane $x - 2y + 3z = 0$ in $\mathbb{R}^3$. Then find a basis for the intersection of that plane with the $xy$ plane. Then find a basis for all vectors perpendicular to the plane.

<details>
<summary>Solution</summary>

This plane is the nullspace of the matrix $\begin{bmatrix} 1 & -2 & 3 \end{bmatrix}$ and also of

$$
A = \begin{bmatrix} 1 & -2 & 3 \\ 0 & 0 & 0 \\ 0 & 0 & 0 \end{bmatrix}
$$

The special solutions to $Ax = 0$ are

$$
v_1 = \begin{bmatrix} 2 \\ 1 \\ 0 \end{bmatrix}, \qquad v_2 = \begin{bmatrix} -3 \\ 0 \\ 1 \end{bmatrix}.
$$

These form a basis for the nullspace of $A$ and thus for the plane.

The intersection of this plane with the $xy$ plane contains $v_1$ and does not contain $v_2$; the intersection must be a line. Since $v_1$ lies on this line it also provides a basis for it.

Finally, we can use "inspection" or the cross product to find the vector

$$
v_3 = \begin{bmatrix} 1 \\ -2 \\ 3 \end{bmatrix},
$$

which is perpendicular to both $v_1$ and $v_2$. It is therefore perpendicular to the plane. Since the space of vectors perpendicular to a plane in $\mathbb{R}^3$ is one-dimensional, $v_3$ serves as a basis for that space.

</details>
