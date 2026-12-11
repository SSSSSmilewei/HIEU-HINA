# Exercises: Graphs, Networks, Incidence Matrices

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 12.1

(8.2 #1. Introduction to Linear Algebra: Strang) Write down the four by four incidence matrix $A$ for the square graph (see the figure in the original PDF). (Hint: the first row has $-1$ in column 1 and $+1$ in column 2.) What vectors $(x_1, x_2, x_3, x_4)$ are in the nullspace of $A$? How do you know that $(1,0,0,0)$ is not in the row space of $A$?

<details>
<summary>Solution</summary>

The incidence matrix $A$ is written as:

$$
A = \begin{bmatrix} -1 & 1 & 0 & 0 \\ 0 & -1 & 1 & 0 \\ 0 & 0 & 1 & -1 \\ -1 & 0 & 0 & 1 \end{bmatrix}.
$$

To find the vectors in the nullspace, we solve $Ax = 0$:

$$
\begin{bmatrix} -1 & 1 & 0 & 0 \\ 0 & -1 & 1 & 0 \\ 0 & 0 & 1 & -1 \\ -1 & 0 & 0 & 1 \end{bmatrix} \begin{bmatrix} x_1 \\ x_2 \\ x_3 \\ x_4 \end{bmatrix} = \begin{bmatrix} x_2 - x_1 \\ x_3 - x_2 \\ x_3 - x_4 \\ x_4 - x_1 \end{bmatrix} = \begin{bmatrix} 0 \\ 0 \\ 0 \\ 0 \end{bmatrix},
$$

so $x_1 = x_2 = x_3 = x_4$. Therefore, the nullspace consists of vectors of the form $(a, a, a, a)$.

Finally, $(1,0,0,0)$ is not in the row space of $A$ because it is not orthogonal to the nullspace.

</details>

## Problem 12.2

(8.2 #7.) Continuing with the network from problem one, suppose the conductance matrix is

$$
C = \begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 2 & 0 & 0 \\ 0 & 0 & 2 & 0 \\ 0 & 0 & 0 & 1 \end{bmatrix}.
$$

Multiply matrices to find $A^TCA$. For $f = (1, 0, -1, 0)$, find a solution to $A^TCAx = f$. Write the potentials $x$ and currents $y = -CAx$ on the square graph (see the figure in the original PDF) for this current source $f$ going into node 1 and out from node 3.

<details>
<summary>Solution</summary>

From the previous question, we know that the incidence matrix is:

$$
A = \begin{bmatrix} -1 & 1 & 0 & 0 \\ 0 & -1 & 1 & 0 \\ 0 & 0 & 1 & -1 \\ -1 & 0 & 0 & 1 \end{bmatrix}.
$$

Multiply to obtain $A^TCA$:

$$
\begin{bmatrix} -1 & 0 & 0 & -1 \\ 1 & -1 & 0 & 0 \\ 0 & 1 & 1 & 0 \\ 0 & 0 & -1 & 1 \end{bmatrix} \begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 2 & 0 & 0 \\ 0 & 0 & 2 & 0 \\ 0 & 0 & 0 & 1 \end{bmatrix} \begin{bmatrix} -1 & 1 & 0 & 0 \\ 0 & -1 & 1 & 0 \\ 0 & 0 & 1 & -1 \\ -1 & 0 & 0 & 1 \end{bmatrix} = \begin{bmatrix} 2 & -1 & 0 & -1 \\ -1 & 3 & -2 & 0 \\ 0 & -2 & 4 & -2 \\ -1 & 0 & -2 & 3 \end{bmatrix}.
$$

Solving the equation $A^TCAx = f$ by performing row reduction on the augmented matrix $[\,A^TCA \mid f\,]$ and choosing $x_3 = 0$ to represent a grounded node gives:

$$
x = \begin{bmatrix} x_1 \\ x_2 \\ x_3 \\ x_4 \end{bmatrix} = \begin{bmatrix} 3/4 \\ 1/4 \\ 0 \\ 1/4 \end{bmatrix}.
$$

We know $y = -CAx$, so

$$
y = \begin{bmatrix} 1 & -1 & 0 & 0 \\ 0 & 2 & -2 & 0 \\ 0 & 0 & -2 & 2 \\ 1 & 0 & 0 & -1 \end{bmatrix} \begin{bmatrix} 3/4 \\ 1/4 \\ 0 \\ 1/4 \end{bmatrix} = \begin{bmatrix} 1/2 \\ 1/2 \\ 1/2 \\ 1/2 \end{bmatrix}.
$$

We draw these values on the square graph (see the figure in the original PDF).

[Translator's note: the augmented matrix listed in the original is $[\,A^T \mid f\,]$, which is inconsistent with the equation being solved; this translation uses $[\,A^TCA \mid f\,]$ instead. The solution $x$ can be verified by direct substitution.]

</details>
