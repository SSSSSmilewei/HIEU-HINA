> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 course “Introduction to Computer Graphics” (the full official 22-lecture set on Bilibili and the official slides). It is not an official note and strives to correspond one-to-one with the course lectures; the English version is a machine-assisted translation, and in case of discrepancy the Chinese version prevails. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; official videos and slides are available at the links in this entry. This page is for internal non-commercial study and exchange among teachers and students of this school only, and may not be reproduced externally.

## Bezier Curves: Intuitive Construction

To define a smooth curve using control points, the standard answer in industry (fonts, car bodies, Photoshop pen tool) is the **Bezier curve** (Bézier curve).

**de Casteljau algorithm**: given $n+1$ control points $b_0, \dots, b_n$, parameter $t \in [0,1]$:

1. Perform linear interpolation between each pair of adjacent control points by $t$: $b_i^{(1)}(t) = (1-t)\,b_i + t\,b_{i+1}$, obtaining $n$ new points.
2. Repeat on the new points to obtain $n-1$ points... each round has one fewer point.
3. The last round leaves one point, which is the point $b^n(t)$ on the curve at parameter $t$.

Drawing with three points is most intuitive: three connecting lines (scaffolding); as $t$ goes from 0 to 1, the interpolation points on each scaffold always form a shrinking scaffold, and finally converge to a single point—the trajectory traced by the three points is the quadratic Bezier curve. It has a beautiful geometric property: **the lines connecting the interpolation points at each level (scaffold edges) are all the tangent directions of the curve at that point**.

The required problem in this site's assignment “Bezier Curve” is to implement the de Casteljau recursion.

## Algebraic Form: Bernstein Polynomials

After recursive expansion, the degree-$n$ Bezier curve has an explicit formula:

$$b^n(t) = \sum_{i=0}^{n} b_i\,B_i^n(t), \qquad B_i^n(t) = \binom{n}{i}(1-t)^{n-i}\,t^i$$

$B_i^n(t)$ are called **Bernstein polynomials**, which are exactly the binomial distribution probability of “$n$ independent repeated trials with $i$ successes,” so $\sum_i B_i^n(t) = 1$ (the coefficients sum to 1, the curve is a weighted average of the control points, and naturally lies within the convex hull of the control points).

**Important properties**:

- **Endpoint interpolation**: $b^n(0) = b_0$, $b^n(1) = b_n$ (the curve passes through the first and last control points, but not the intermediate points).
- **Endpoint tangents**: at $t=0$ the tangent direction is $b_1 - b_0$, and at $t=1$ it is $b_n - b_{n-1}$.
- **Affine invariance**: applying an affine transformation to the control points and then drawing the curve = drawing the curve and then applying the transformation (projection and rotation can be used freely); however, it **does not hold for perspective transformations**, which is the reason perspective correction is needed.
- **Convex hull property**: the entire curve is enclosed by the convex hull of the control points—it cannot hit anything outside the convex hull, and this can be used for fast culling.

## Piecewise Bezier and Continuity

High-order curves (with 10 control points) are difficult to control, so the industry convention is **piecewise**: each segment uses 4 control points (cubic Bezier), and the segments are joined together. There are two levels of “smoothness” at the joins:

- **$C^0$ continuity** (positional): the two segments are connected end to end (the points are the same).
- **$C^1$ continuity** (tangential): the tangent directions (magnitudes) on both sides of the connection point are consistent: $a_n = b_0$ and $a_n - a_{n-1} = b_1 - b_0$.

Terminology warning: **geometric continuity $G^1$ (same direction) differs from parametric continuity $C^1$ (equal tangent vectors)**, often conflated in art software, but must be distinguished mathematically.

More general than Bezier curves are **B-splines**: the basis functions have local support, and moving one control point affects only a nearby segment; they are the foundation of industrial NURBS modeling and are not covered in this course.

## Bezier Surfaces

Lift the curve by one dimension: a $4 \times 4$ control point grid $b_{ij}$; first compute 4 cubic Bezier curves along one direction for each row (parameter $u$), then treat corresponding points on the 4 curves as new control points and draw curves along the other direction (parameter $v$)—a bicubic Bezier surface patch that “interpolates along $u$, then interpolates along $v$”:

$$p(u, v) = \sum_{i=0}^{3}\sum_{j=0}^{3} b_{ij}\,B_i^3(u)\,B_j^3(v), \qquad (u, v) \in [0,1]^2$$

The stitching continuity of surface patches likewise has $C^0$ / $C^1$ levels (matching tangent planes in 3D is more complex). The advanced part of Assignment 4 is to assemble the Utah teapot from bicubic patches.