> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 course “Introduction to Modern Computer Graphics” (the full 22-lecture official Bilibili series and official slides). It is not an official note and strives to correspond one-to-one with the course lectures; the English version is a machine-assisted translation, and the Chinese version shall prevail in case of discrepancy. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; see the links in this entry for the official videos and slides. This page is for internal, non-commercial study and exchange among teachers and students of this school only and must not be reproduced externally.

## Why use matrices to represent transformations

Translation, rotation, scaling, projection... all spatial operations in graphics are expected to be written as “a matrix multiplied by coordinates.” In this way, complex transformations can be composed through successive matrix multiplication, and the GPU only needs to do the same thing: a large number of “matrix × vector” operations.

## 2D transformations

Let point $p = (x, y)^T$ be transformed to $p' = M p$.

**Scaling** (scale): scale the shape by factors $s_x$ and $s_y$ along the $x$ and $y$ directions, respectively:

$$M_{\text{scale}} = \begin{pmatrix} s_x & 0 \\ 0 & s_y \end{pmatrix}$$

**Shear** (shear): skew the shape, for example, tilt vertical lines to the right:

$$M_{\text{shear}} = \begin{pmatrix} 1 & a \\ 0 & 1 \end{pmatrix}$$

**Rotation** (rotate): rotate counterclockwise around the **origin** by $\theta$:

$$M_{\text{rotate}} = \begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix}$$

Verification: substituting $(1,0)^T$ in yields $(\cos\theta, \sin\theta)^T$, which is exactly the position on the unit circle after rotating through angle $\theta$. Note that $M_{\text{rotate}}$ is an **orthogonal matrix** (each column is a unit vector and any two are perpendicular), so its inverse (the reverse rotation) is its transpose.

**Translation** (translate): $p' = p + t = (x + t_x,\ y + t_y)^T$. Bad news: this is addition, and **it cannot be written as a 2×2 matrix multiplication**—translation is the only exception among linear transformations (affine transformation = linear transformation + translation).

## Homogeneous Coordinates: Making Translation a Multiplication Too

To unify translation into "multiplying by a matrix" as well, introduce **homogeneous coordinates**: a 2D point is written as $(x, y, 1)^T$, and a 2D **vector** is written as $(x, y, 0)^T$ (a vector has no notion of position, and translation should not change a vector—the trailing 1 or 0 ensures exactly this).



- Point $+$ point $=$ twice the point $(x+x', y+y', 2)^T$; dividing through by 2 homogeneously gives $(x+x')/2$ — **the midpoint of the two points**. This is a bonus of homogeneous coordinates.
- Point $+$ vector $=$ point (the point moves along the vector); vector $+$ vector $=$ vector.

In homogeneous coordinates, translation becomes matrix multiplication:

$$T(t_x, t_y) = \begin{pmatrix} 1 & 0 & t_x \\ 0 & 1 & t_y \\ 0 & 0 & 1 \end{pmatrix}, \qquad \begin{pmatrix} x + t_x \\ y + t_y \\ 1 \end{pmatrix} = T \begin{pmatrix} x \\ y \\ 1 \end{pmatrix}$$

Scaling and rotation are also lifted to 3×3 (with the original 2×2 matrix placed in the upper-left corner), collectively called **affine transformations** $M_{3\times3} = \begin{pmatrix} A & t \\ 0 & 1 \end{pmatrix}$, where $A$ is the 2×2 linear part.

## Order of transformations: which one to multiply first?

Translating a point by $T$ first and then rotating it by $R$, written as matrices, is $p' = R\,(T\,p)$—**matrices act from right to left**. Therefore the combined matrix is $M = R\,T$ (the rotation matrix left-multiplies the translation matrix). Swapping the order gives a completely different result; this is the pitfall beginners most often fall into.

Under the convention of linear first and translation last, the affine composition $M = T \cdot R \cdot S$ represents 'scale first, then rotate, and finally translate'.

A common technique for **decomposing complex transformations**: want to rotate about an arbitrary point $c$? First translate $c$ to the origin, rotate, and then translate back: $M = T(c)\,R(\theta)\,T(-c)$. The same applies in 3D; any complex motion can be decomposed into a product of basic transformations.

## 3D transformations

Homogeneous coordinates are lifted to four dimensions: points $(x,y,z,1)^T$, vectors $(x,y,z,0)^T$. Affine transformation matrices are 4×4. 3D rotations are about the three coordinate axes respectively:

$$R_x(\alpha) = \begin{pmatrix} 1 & 0 & 0 & 0 \\ 0 & \cos\alpha & -\sin\alpha & 0 \\ 0 & \sin\alpha & \cos\alpha & 0 \\ 0 & 0 & 0 & 1 \end{pmatrix}, \quad R_y(\alpha) = \begin{pmatrix} \cos\alpha & 0 & \sin\alpha & 0 \\ 0 & 1 & 0 & 0 \\ -\sin\alpha & 0 & \cos\alpha & 0 \\ 0 & 0 & 0 & 1 \end{pmatrix}, \quad R_z(\alpha) = \begin{pmatrix} \cos\alpha & -\sin\alpha & 0 & 0 \\ \sin\alpha & \cos\alpha & 0 & 0 \\ 0 & 0 & 1 & 0 \\ 0 & 0 & 0 & 1 \end{pmatrix}$$

Observe $R_y$: its $\sin$ position is **different** from the other two (opposite sign). The reason is $\vec{x} \times \vec{y} = \vec{z}$, $\vec{y} \times \vec{z} = \vec{x}$, but $\vec{z} \times \vec{x} = \vec{y}$ rather than $\vec{x} \times \vec{z}$—the cyclic nature of the right-handed system breaks on the $y$ axis; this detail is often tested in exams.

**Rotation about an arbitrary axis: Rodrigues' rotation formula** (Rodrigues' rotation formula). To rotate a vector $\vec{v}$ by an angle $\alpha$ about an axis through the origin with unit direction vector $\vec{n}$, decompose the vector $\vec{v}$ into a component parallel to the axis and a component perpendicular to the axis; the parallel component remains unchanged, while the perpendicular component rotates in the perpendicular plane:

$$R(\vec{n}, \alpha)\,\vec{v} = \vec{v}\cos\alpha + (\vec{n} \times \vec{v})\sin\alpha + \vec{n}\,(\vec{n} \cdot \vec{v})(1 - \cos\alpha)$$

The corresponding matrix can be written out directly by looking it up (the optional advanced part of this site's assignment “Rotation and Projection” implements it). For rotation about an axis that does not pass through the origin, use the three-step combination “translate to the origin → rotate → translate back” to solve it.