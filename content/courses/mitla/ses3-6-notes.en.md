# Linear Transformations and their Matrices

> This page is the original English lecture summary from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the figures.

In older linear algebra courses, linear transformations were introduced before matrices. This geometric approach to linear algebra initially avoids the need for coordinates. But eventually there must be coordinates and matrices when the need for computation arises.

## Without Coordinates (no matrix)

### Example 1: Projection

We can describe a projection as a linear transformation $T$ which takes every vector in $\mathbb{R}^2$ into another vector in $\mathbb{R}^2$. In other words,

$$
T: \mathbb{R}^2 \longrightarrow \mathbb{R}^2.
$$

The rule for this mapping is that every vector $v$ is projected onto a vector $T(v)$ on the line of the projection. Projection is a linear transformation.

### Definition of Linear

If for all vectors $v$ and $w$ and for all scalars $c$,

$$
T(v + w) = T(v) + T(w) \qquad \text{and} \qquad T(cv) = cT(v),
$$

then the transformation $T$ is **linear**. Equivalently, for all vectors $v$ and $w$ and scalars $c$ and $d$,

$$
T(cv + dw) = cT(v) + dT(w).
$$

It's worth noticing that $T(0) = 0$, because if not it couldn't be true that $T(c0) = cT(0)$.

### Non-example 1: Shift the Whole Plane

Consider the transformation $T(v) = v + v_0$ that shifts every vector in the plane by adding some fixed vector $v_0$ to it. This is not a linear transformation because $T(2v) = 2v + v_0 \ne 2T(v)$.

### Non-example 2: T(v) = ‖v‖

The transformation $T(v) = \|v\|$ that takes any vector to its length is not a linear transformation because $T(cv) \ne cT(v)$ if $c < 0$.

We're not going to study transformations that aren't linear. From here on, we'll only use $T$ to stand for linear transformations.

### Example 2: Rotation by 45°

This transformation $T: \mathbb{R}^2 \to \mathbb{R}^2$ takes an input vector $v$ and outputs the vector $T(v)$ that comes from rotating $v$ counterclockwise by 45° about the origin. Note that we can describe this and see that it's linear without using any coordinates.

### The Big Picture

One advantage of describing transformations geometrically is that it helps us see the big picture, as opposed to focusing on the transformation's effect on a single point. We can quickly see how rotation by 45° will transform a picture of a house in the plane. If the transformation was described in terms of a matrix rather than as a rotation, it would be harder to guess what the house would be mapped to.

Frequently, the best way to understand a linear transformation is to find the matrix that lies behind the transformation. To do this, we have to choose a basis and bring in coordinates.

## With Coordinates (matrix!)

All of the linear transformations we've discussed above can be described in terms of matrices. In a sense, linear transformations are an abstract description of multiplication by a matrix, as in the following example.

### Example 3: T(v) = Av

Given a matrix $A$, define $T(v) = Av$. This is a linear transformation:

$$
A(v + w) = A(v) + A(w) \qquad \text{and} \qquad A(cv) = cA(v).
$$

### Example 4

Suppose $A = \begin{bmatrix} 1 & 0 \\ 0 & -1 \end{bmatrix}$. How would we describe the transformation $T(v) = Av$ geometrically?

When we multiply $A$ by a vector $v$ in $\mathbb{R}^2$, the $x$ component of the vector is unchanged and the sign of the $y$ component of the vector is reversed. The transformation $v \mapsto Av$ **reflects the $xy$-plane across the $x$ axis**.

### Example 5

How could we find a linear transformation $T: \mathbb{R}^3 \to \mathbb{R}^2$ that takes three dimensional space to two dimensional space? Choose any 2 × 3 matrix $A$ and define $T(v) = Av$.

## Describing T(v)

How much information do we need about $T$ to determine $T(v)$ for all $v$? If we know how $T$ transforms a single vector $v_1$, we can use the fact that $T$ is a linear transformation to calculate $T(cv_1)$ for any scalar $c$. If we know $T(v_1)$ and $T(v_2)$ for two independent vectors $v_1$ and $v_2$, we can predict how $T$ will transform any vector $cv_1 + dv_2$ in the plane spanned by $v_1$ and $v_2$. If we wish to know $T(v)$ for all vectors $v$ in $\mathbb{R}^n$, **we just need to know $T(v_1), T(v_2), \ldots, T(v_n)$ for any basis $v_1, v_2, \ldots, v_n$ of the input space.** This is because any $v$ in the input space can be written as a linear combination of basis vectors, and we know that $T$ is linear:

$$
\begin{aligned}
v &= c_1v_1 + c_2v_2 + \cdots + c_nv_n \\
T(v) &= c_1T(v_1) + c_2T(v_2) + \cdots + c_nT(v_n).
\end{aligned}
$$

This is how we get from a (coordinate-free) linear transformation to a (coordinate based) matrix; the $c_i$ are our coordinates. Once we've chosen a basis, every vector $v$ in the space can be written as a combination of basis vectors in **exactly one way**. The coefficients of those vectors are the **coordinates** of $v$ in that basis.

Coordinates come from a basis; changing the basis changes the coordinates of vectors in the space. We may not use the standard basis all the time – we sometimes want to use a basis of eigenvectors or some other basis.

## The Matrix of a Linear Transformation

Given a linear transformation $T$, how do we construct a matrix $A$ that represents it?

First, we have to choose two bases, say $v_1, v_2, \ldots, v_n$ of $\mathbb{R}^n$ to give coordinates to the input vectors and $w_1, w_2, \ldots, w_m$ of $\mathbb{R}^m$ to give coordinates to the output vectors. We want to find a matrix $A$ so that $T(v) = Av$, where $v$ and $Av$ get their coordinates from these bases.

The first column of $A$ consists of the coefficients $a_{11}, a_{21}, \ldots, a_{m1}$ of $T(v_1) = a_{11}w_1 + a_{21}w_2 + \cdots + a_{m1}w_m$. The entries of column $i$ of the matrix $A$ are determined by $T(v_i) = a_{1i}w_1 + a_{2i}w_2 + \cdots + a_{mi}w_m$. Because we've guaranteed that $T(v_i) = Av_i$ for each basis vector $v_i$ and because $T$ is linear, we know that $T(v) = Av$ for all vectors $v$ in the input space.

[Translator's note: The original text gives the subscripts here as $a_{1m}$ and $a_{1i}$; in keeping with the meaning of column $i$ of the matrix these should be $a_{m1}$ and $a_{mi}$, and the text above has been corrected.]

In the example of the projection matrix, $n = m = 2$. The transformation $T$ projects every vector in the plane onto a line. In this example, it makes sense to use the same basis for the input and the output. To make our calculations as simple as possible, we'll choose $v_1$ to be a unit vector on the line of projection and $v_2$ to be a unit vector perpendicular to $v_1$. Then

$$
T(c_1v_1 + c_2v_2) = c_1v_1 + 0,
$$

and the matrix of the projection transformation is just $A = \begin{bmatrix} 1 & 0 \\ 0 & 0 \end{bmatrix}$:

$$
Av = \begin{bmatrix} 1 & 0 \\ 0 & 0 \end{bmatrix} \begin{bmatrix} c_1 \\ c_2 \end{bmatrix} = \begin{bmatrix} c_1 \\ 0 \end{bmatrix}.
$$

This is a nice matrix! **If our chosen basis consists of eigenvectors then the matrix of the transformation will be the diagonal matrix $\Lambda$ with eigenvalues on the diagonal.**

To see how important the choice of basis is, let's use the standard basis for the linear transformation that projects the plane onto a line at a 45° angle. If we choose $v_1 = w_1 = \begin{bmatrix} 1 \\ 0 \end{bmatrix}$ and $v_2 = w_2 = \begin{bmatrix} 0 \\ 1 \end{bmatrix}$, we get the projection matrix $P = \dfrac{aa^T}{a^Ta} = \begin{bmatrix} 1/2 & 1/2 \\ 1/2 & 1/2 \end{bmatrix}$. We can check by graphing that this is the correct matrix, but calculating $P$ directly is more difficult for this basis than it was with a basis of eigenvectors.

## Example 6: T = d/dx

Let $T$ be a transformation that takes the derivative:

$$
T(c_1 + c_2x + c_3x^2) = c_2 + 2c_3x. \tag{1}
$$

The input space is the three dimensional space of quadratic polynomials $c_1 + c_2x + c_3x^2$ with basis $v_1 = 1$, $v_2 = x$ and $v_3 = x^2$. The output space is a two dimensional subspace of the input space with basis $w_1 = v_1 = 1$ and $w_2 = v_2 = x$.

This is a linear transformation! So we can find $A = \begin{bmatrix} 0 & 1 & 0 \\ 0 & 0 & 2 \end{bmatrix}$ and write the transformation (1) as a matrix multiplication (2):

$$
T\left(\begin{bmatrix} c_1 \\ c_2 \\ c_3 \end{bmatrix}\right) = A\begin{bmatrix} c_1 \\ c_2 \\ c_3 \end{bmatrix} = \begin{bmatrix} c_2 \\ 2c_3 \end{bmatrix}. \tag{2}
$$

## Conclusion

For any linear transformation $T$ we can find a matrix $A$ so that $T(v) = Av$. If the transformation is invertible, the inverse transformation has the matrix $A^{-1}$. The product of two transformations $T_1: v \mapsto A_1v$ and $T_2: w \mapsto A_2w$ corresponds to the product $A_2A_1$ of their matrices. **This is where matrix multiplication came from!**
