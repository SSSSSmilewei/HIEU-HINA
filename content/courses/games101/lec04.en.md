> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's GAMES101 Introduction to Modern Computer Graphics official course (the complete official 22 lectures on Bilibili and official slides). It is not an official note and strives to correspond one-to-one with the course explanations; the English version is a machine-assisted translation, and in case of discrepancy the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; official videos and slides are available at the link in this entry. This page is for internal non-commercial study and exchange among teachers and students of this school only, and may not be reproduced externally.

## From Model to Screen: MVP

To draw a 3D scene onto the screen, the standard pipeline has three steps, whose initials together form **MVP**:

1. **Model transformation** (Model): place each object from its own local coordinate system to its proper position in the world coordinate system (the various transformations in Lecture 3).
2. **View transformation** (View): “move” the entire world into a camera-centered coordinate system.
3. **Projection transformation** (Projection): compress the 3D scene within the camera's view frustum into the **canonical (standard) cube** $[-1,1]^3$ (canonical cube), preparing it for entering the screen.

Then there is a final step: the **viewport transformation** (viewport) stretches the planar coordinates of $[-1,1]^2$ onto the actual screen pixel grid.

## View Transformation (Camera Transformation)

A 3D scene itself has no “viewpoint”; the image depends on where the camera is and where it is looking. Defining a camera requires four quantities:

- **Position** $\vec{e}$: the camera's position in world coordinates.
- **Viewing direction** $\hat{g}$ (gaze): where the camera is looking (unit vector).
- **Up direction** $\hat{t}$ (up): where the top of the camera points (used to determine “which side is up”).
- (There are also view plane distance, field of view, etc., left to the projection stage.)

**Key idea**: If the camera and the entire scene undergo the same rigid-body motion together, the image remains completely unchanged. Then simply **move the camera back to the origin, looking toward $-z$, with its up direction toward $+y$—"shooting" always uses the same standard camera setup**, and this standard camera setup is called the **view transform** (called look-at in the camera industry).

The idea for constructing the view matrix $M_{\text{view}}$ is to write its inverse: the combined transformation that **moves** the standard camera setup back to $\vec{e}$, looks toward $\hat{g}$, and has its up direction toward $\hat{t}$, then invert the whole thing. Define the right vector as $\hat{r} = \hat{g} \times \hat{t}$, then

$$M_{\text{view}} = \begin{pmatrix} r_x & r_y & r_z & -\vec{r}\cdot\vec{e} \\ t_x & t_y & t_z & -\vec{t}\cdot\vec{e} \\ -g_x & -g_y & -g_z & \vec{g}\cdot\vec{e} \\ 0 & 0 & 0 & 1 \end{pmatrix}$$

(The rotation part is an orthogonal matrix, so the rotation block of the inverse is just its transpose; the translation part takes a negative sign.) Note the convention: the camera **looks toward $-z$**, so that "the farther from the camera, the smaller $z$" matches the intuitive depth comparison habit.

## Projection: Orthographic and Perspective

**Orthographic projection**: the camera views the world using parallel light from infinity—objects near and far have the same size. The approach is simple and direct: take the cuboid view volume $[l,r] \times [b,t] \times [f,n]$ (left/right, bottom/top, near/far), first translate its center to the origin, then scale it to $[-1,1]^3$. In practice, first **flip $z$** (the camera looks toward $-z$, and distant points should correspond to smaller $z$ values, matching the "near/far convention"), the matrix is:

$$M_{\text{ortho}} = \begin{pmatrix} \dfrac{2}{r-l} & 0 & 0 & -\dfrac{r+l}{r-l} \\ 0 & \dfrac{2}{t-b} & 0 & -\dfrac{t+b}{t-b} \\ 0 & 0 & \dfrac{2}{n-f} & -\dfrac{n+f}{n-f} \\ 0 & 0 & 0 & 1 \end{pmatrix}$$

**Perspective projection**: the imaging method of the human eye and real cameras—near objects appear large and far objects appear small, and parallel lines intersect at vanishing points. This is the most commonly used and also the cleverest step in graphics.

The derivation has two steps:

1. **Squash the view frustum into a cuboid** (frustum → cuboid). The perspective view frustum is a truncated pyramid: the near plane $z=n$ (width and height unchanged), the far plane $z=f$ narrows. Find a matrix that "squeezes" the truncated pyramid into a cuboid, with the convention that **points on the near plane must not move**. Use similar triangles to compute the transformation of $y$: $y' = \dfrac{n}{z}y$, $x' = \dfrac{n}{z}x$. In homogeneous coordinates, "dividing by $z$" can be written as making the 4th row $(0, 0, 1, 0)$—that is, after the transformation the $w$ component is exactly $z$. From this solve the matrix (using the two conditions that points on the near plane do not move and the center point of the far plane $z$ remains unchanged to determine the third row):

$$M_{\text{persp}\to\text{ortho}} = \begin{pmatrix} n & 0 & 0 & 0 \\ 0 & n & 0 & 0 \\ 0 & 0 & n+f & -nf \\ 0 & 0 & 1 & 0 \end{pmatrix}$$

2. **Then perform an orthographic projection**. After squashing, it becomes the cuboid $[l,r]\times[b,t]\times[f,n]$; use $M_{\text{ortho}}$ to fit it into the canonical cube.

Putting it together: $M_{\text{persp}} = M_{\text{ortho}}\,M_{\text{persp}\to\text{ortho}}$.

**Check the intuition**: after the perspective matrix is applied, a point's $w = z$ (camera-space depth), and only then does "dividing by $w$" yield the actual projected point—this division is called **perspective divide**, and the "homogeneous" in homogeneous coordinates exists precisely for this.

## Viewport Transformation

The $x, y \in [-1,1]$ in the canonical cube must finally fill the screen of width $W$ and height $H$: $M_{\text{viewport}} = \begin{pmatrix} W/2 & 0 & 0 & W/2 \\ 0 & H/2 & 0 & H/2 \\ 0 & 0 & 1 & 0 \\ 0 & 0 & 0 & 1 \end{pmatrix}$ ($z$ is retained for depth testing).

The assignment on this site, "Rotation and Projection," walks you through implementing the entire pipeline above (including Rodrigues' rotation and MVP) by hand in C++; the next lecture on rasterization then continues from this output.