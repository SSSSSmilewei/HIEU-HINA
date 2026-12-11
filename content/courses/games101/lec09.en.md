> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 "Introduction to Modern Computer Graphics" course (the complete official 22-lecture series on Bilibili and the official slides). It is not an official note and strives to correspond one-to-one with the course lectures; the English version is a machine-assisted translation, and in case of discrepancy, the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; official videos and slides are available at the link in this entry. This page is for internal non-commercial study and exchange by teachers and students of this school only and may not be reproduced externally.

## Barycentric Coordinates: The General Interpolator Inside a Triangle

A point $P$ inside a triangle is expressed as a weighted combination of its three vertices:

$$P = \alpha A + \beta B + \gamma C, \qquad \alpha + \beta + \gamma = 1$$

$(\alpha, \beta, \gamma)$ are the **barycentric coordinates** of $P$. For a point inside the triangle, all three components are nonnegative. Geometric meaning: $\alpha$ = the ratio of the area of the subtriangle $PBC$ to the area of the whole triangle ($\beta$ and $\gamma$ correspond to $PCA$ and $PAB$). At the vertices, they degenerate to $(1,0,0)$, $(0,1,0)$, and $(0,0,1)$.

From the area ratios, the cross-product formula can be derived directly (the second problem of the assignment "Rasterization and Depth Buffering" uses it for interpolation):

$$\alpha = \frac{-(x_P - x_B)(y_C - y_B) + (y_P - y_B)(x_C - x_B)}{-(x_A - x_B)(y_C - y_B) + (y_A - y_B)(x_C - x_B)}, \quad \beta,\gamma\ \text{by cyclic permutation}$$

(Mnemonic: cyclically substitute $(A,B,C,P)$ into the same formula.)

**Purpose**: Any attribute defined at vertices (color, depth $z$, normal, texture coordinates, position, ...) can be interpolated to any point inside the triangle using the same set of $(\alpha,\beta,\gamma)$:

$$V_P = \alpha V_A + \beta V_B + \gamma V_C$$

Note two pitfalls: ① Under perspective projection, directly interpolating $z$ and color in screen space is not strictly correct (the correct approach is perspective-correct interpolation: interpolate $1/z$); for this course's assignments, interpolate in screen space as agreed; ② normals interpolated in screen space must be renormalized.

## Texture Magnification and Minification: Sampling Problems Revisited

After mapping $(u,v)$ to texels, color lookup is again a “sampling” problem; the mismatches in the two directions must be handled separately:

**Texture too small (magnification)**: Multiple screen pixels fall on the same texel. Nearest-neighbor sampling (nearest) has strong jaggies; **bilinear interpolation** (bilinear) takes the four adjacent texels and performs two linear interpolations, horizontally and vertically, giving smooth transitions. **bicubic** takes 16 neighboring pixels, smoother and more expensive.

**Texture too large (minification)**: One screen pixel corresponds to a large patch of texels—high-frequency textures in the distance alias. Per-pixel **supersampling** is too expensive; the standard solution is **mipmap**: pre-generate a series of textures with side length halved and area averaged at each level (level 0 is the original image, level $n$ has size $1/2^n$, and it takes only about $1/3$ extra storage).

During lookup, first estimate the footprint size of this pixel in texture space (using the $(u,v)$ differences of neighboring pixels), determine the corresponding mipmap level $D$ ($\log_2$ size), and take the bilinear value at that level. Then interpolate once more between levels (**trilinear interpolation**, trilinear) to avoid level jumps.

mipmap can only query a **square** footprint; at oblique viewing angles, an elongated footprint becomes overly blurred—**anisotropic filtering** (costs several times more but gives better quality) takes multiple mipmap samples according to the footprint's aspect ratio and then averages them.

## Applications of Textures

A texture is essentially a “**per-fragment lookup table**,” and what it can do goes far beyond applying patterns:

- **Environment map**: store the lighting of the surrounding environment as a texture, so the teapot surface reflects the surrounding scenery; further, store the environment using the six faces of a cube (cube map), supporting arbitrary directions.
- **Bump mapping**: does not change geometry; it only uses a texture to perturb the normal at each point: the height change rate gives $\dfrac{dp}{du}, \dfrac{dp}{dv}$, and the perturbed normal is $n' = n - \dfrac{dp}{du} \times$ (tangential correction). Fakes bumps cheaply.
- **Normal mapping**: stores normals directly, more direct than bump mapping. Store $(x,y)$ in the “tangent space that defines the normal,” and derive $z$ in the forward direction.
- **Displacement mapping**: actually moves vertices (requires sufficiently fine triangles), giving a real profile, at high cost—complementary to bump mapping, which “fakes bumps without moving the silhouette.”
- **3D textures** and **precomputed shading**: directly define texture values in 3D space; shadow maps (Lecture 12) are essentially “depth textures.”
- **Ambient occlusion (AO) map**: precomputes the darkness of “mutual light blocking in corners” and maps it back to enhance the sense of depth.