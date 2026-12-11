> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 "Introduction to Computer Graphics" course (the complete official 22-lecture series on Bilibili and the official slides). It is not an official note and strives to correspond one-to-one with the course lectures; the English version is a machine-assisted translation, and in case of discrepancy the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; see the links in this entry for the official videos and slides. This page is for internal non-commercial study and exchange by teachers and students of this school only and may not be reproduced externally.

## Vectors

Linear algebra is the language of graphics. This course uses the **column vector** convention by default: an $n$-dimensional vector $\vec{a} = (a_x, a_y, \dots)^T$ is written vertically, and a matrix multiplies a vector on the left, i.e., $M\vec{v}$.

**Length and unit vector**: The length of vector $\vec{a}$ is $|\vec{a}| = \sqrt{a_x^2 + a_y^2 + a_z^2}$. A vector of length 1 is called a **unit vector**; dividing any nonzero vector by its own length gives a unit vector: $\hat{a} = \vec{a}/|\vec{a}|$. Graphics makes extensive use of "directions"—light direction, view direction, surface normal—and they are all represented as unit vectors.

**Vector addition** satisfies the parallelogram law (triangle law): $\vec{a} + \vec{b}$ is the vector from the start point of $\vec{a}$ to the end point of $\vec{b}$ after translating $\vec{b}$ to the end point of $\vec{a}$. In coordinate representation, simply add component by component.

## Dot Product

The **dot product** (scalar product) of two vectors is defined as:

$$\vec{a} \cdot \vec{b} = a_x b_x + a_y b_y + a_z b_z = |\vec{a}||\vec{b}|\cos\theta$$

where $\theta$ is the angle between the two vectors. From this one immediately obtains the formula for computing the angle $\cos\theta = \dfrac{\vec{a} \cdot \vec{b}}{|\vec{a}||\vec{b}|}$.

Common uses of the dot product in graphics:

- **Determining direction**: $\vec{a} \cdot \vec{b} > 0$ same direction (acute angle), $= 0$ perpendicular, $< 0$ opposite direction (obtuse angle). For example, determining whether a point is in front of or behind the camera.
- **Projection**: the length of the projection of $\vec{b}$ onto the unit vector $\hat{a}$ is $\vec{b} \cdot \hat{a}$; the projection vector is $(\vec{b} \cdot \hat{a})\hat{a}$. This is used constantly when decomposing a vector into a certain direction (for example, decomposing the light direction into the normal direction).
- **Computing light intensity**: in Lambert's cosine law, the light received by a surface is proportional to $\cos\theta$; this cosine is the dot product of the normal and the light direction (this will be formally developed in Lecture 7).

## Cross product

The **cross product** (vector product) of two 3D vectors yields a new vector whose direction is perpendicular to the plane containing $\vec{a}$ and $\vec{b}$, and whose length equals the area of the parallelogram they span:

$$|\vec{a} \times \vec{b}| = |\vec{a}||\vec{b}|\sin\theta$$

For coordinate computation, it is most convenient to remember it using a determinant:

$$\vec{a} \times \vec{b} = \begin{pmatrix} a_y b_z - a_z b_y \\ a_z b_x - a_x b_z \\ a_x b_y - a_y b_x \end{pmatrix}$$

The direction is determined by the **right-hand rule**: curl the four fingers of your right hand from $\vec{a}$ toward $\vec{b}$, and the thumb points in the direction of the cross product. (This course uses a **right-handed coordinate system**: $\vec{x} \times \vec{y} = \vec{z}$. If a left-handed system were used instead, many conclusions would need their signs flipped.)

Classic uses of the cross product in graphics:

- **Determining left/right and inside/outside**. On the $xy$ plane, if the $z$ component of $\vec{a} \times \vec{b}$ is positive, then $\vec{b}$ is in the **counterclockwise (left)** direction of $\vec{a}$. Taking cross products with the three edges of a triangle in turn can determine whether a point is inside the triangle—this is the core test in the rasterization lecture (Lecture 5) (the first problem of the site's assignment “Triangle Rasterization” tests exactly this).
- **Finding the normal**: Given two (non-collinear) vectors on a plane, the cross product gives the plane normal: $\vec{n} = \vec{a} \times \vec{b}$.
- **Building a coordinate system**: Given one direction, you can construct three mutually perpendicular vectors that form an orthogonal basis (used later when building the camera matrix).

## Matrices

A **matrix** is the record sheet of a linear transformation. An $(m \times n)$ matrix $A$ maps an $n$-dimensional vector to an $m$-dimensional vector.

- **Multiplication**: $(AB)_{ij} = \sum_k A_{ik}B_{kj}$. Matrix multiplication **is not commutative**: $AB \neq BA$; this is crucial when composing transformations—rotating first and then translating gives a different result from translating first and then rotating.
- **Transpose**: $(AB)^T = B^T A^T$.
- **Identity matrix** $I$: 1s on the diagonal and 0s elsewhere, satisfying $AI = IA = A$.
- **Inverse matrix**: $A A^{-1} = I$. “Undoing” a transformation means multiplying by the inverse matrix; for an orthogonal matrix (pure rotation), the inverse equals the transpose, $R^{-1} = R^T$; this property will be used repeatedly in the camera transformation lecture.
- **Matrix form of vector products**: $\vec{a} \cdot \vec{b} = \vec{a}^T \vec{b}$; $\vec{a} \times \vec{b}$ is equivalent to multiplying by a skew-symmetric matrix $A^* = \begin{pmatrix} 0 & -a_z & a_y \\ a_z & 0 & -a_x \\ -a_y & a_x & 0 \end{pmatrix}$, i.e., $\vec{a} \times \vec{b} = A^*\vec{b}$. Writing dot products and cross products in matrix form is to embed them into transformation matrices for unified handling.