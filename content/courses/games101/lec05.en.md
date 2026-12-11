> This page is a site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 course "Introduction to Modern Computer Graphics" (the official full set of 22 lectures on Bilibili and the official slides). It is not an official note and strives to correspond one-to-one with the course explanations; the English version is a machine-assisted translation, and in case of discrepancy the Chinese version prevails. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; official videos and slides are available at the links in this entry. This page is for internal non-commercial study and exchange among teachers and students of our school only, and may not be reproduced externally.

## Rasterization: From Continuous Geometry to Discrete Pixels

After MVP, the triangles are already inside the canonical cube; next they need to be "drawn" onto the **screen**. The screen is a discrete grid made up of pixels, while triangles are continuous mathematical objects—**rasterization** is the process of breaking continuous graphics into pixels, and the term comes from the German word Raster (grid).

Convention: screen pixels are denoted by integer indices $(x, y)$, and the center of pixel $(x, y)$ is at $(x+0.5,\ y+0.5)$; the screen is $W$ pixels wide and $H$ pixels high. The buffer that stores color inside each pixel is called the **frame buffer**, and the one that stores the nearest depth for each pixel is called the **z-buffer** (Lecture 6).

## Why Triangles

The basic primitive for rasterization is the **triangle**, because triangles have many good properties:

- Three points determine a plane: any triangle is always in a plane and will not warp.
- Inside and outside are clearly defined: there are no "self-intersecting" triangles, and it is convenient to determine whether a point is inside (convex polygon).
- Vertex attribute interpolation is easy: the color, normal, and texture coordinates at any point can be interpolated from the three vertices using barycentric coordinates (Lecture 9).
- Any polygon can be decomposed into triangles.

## Sampling: The Essence of Rasterization

The most direct approach to drawing a triangle onto the screen is: **for each pixel center, ask “Are you inside the triangle?”**—this is **sampling** (sampling):

```text
for x in 0..W-1:
    for y in 0..H-1:
        if inside(x + 0.5, y + 0.5, triangle):
            pixel[x][y] = triangle_color
```

The **inside test** for a point uses the cross product from Lecture 2: let the triangle vertices be $P_0, P_1, P_2$, and the edge vectors be $\vec{e}_0 = P_1 - P_0$, $\vec{e}_1 = P_2 - P_1$, $\vec{e}_2 = P_0 - P_2$. Compute the cross products of the three edges in turn:

- If $\vec{e}_0 \times (P - P_0)$, $\vec{e}_1 \times (P - P_1)$, and $\vec{e}_2 \times (P - P_2)$ **all have the same sign** (all positive or all negative, including the boundary case where they equal 0), then point $P$ is inside the triangle.
- If one sign differs, it is outside. For a left-handed system/clockwise vertex order, the orientation convention for this test must be reversed; exams love to test “how the result changes with different vertex orders.”

Do points on the boundary (where the cross product is exactly 0) count as inside? Graphics has no unified rule; OpenGL itself is inconsistent; in practice, by convention, either **counting them as inside** or **handling them specially** is acceptable—follow the requirements given in the assignment.

Bounding box optimization: first compute the min/max of the three triangle vertex coordinates, then iterate only over the pixels inside the bounding box, avoiding a full-screen scan.

## Aliasing: The Sampling Theorem Appears

Drawing a triangle with "point sampling" immediately runs into the first big problem: the jaggies along the triangle's slanted edges and the shattering of tiny structures — **aliasing**. The root cause of the jaggies is not a coding mistake, but that **the sampling frequency cannot keep up with the signal frequency**: the pixel grid is a discrete sampling of the continuous image signal, and when the high-frequency components in the signal (steep edges) exceed the sampling capability, they "disguise" themselves as low-frequency artifacts.

The classic black-and-white checkerboard demo: a downscaled checkerboard twists into moiré patterns at low sampling rates; a rotating wheel reversing direction in a film are the same phenomenon. Lecture 6 addresses it specifically (anti-aliasing).

## Preview: z-buffer

When multiple triangles occlude one another, which ones does rasterization draw and which not? The naive approach draws from far to near using the “painter’s algorithm,” but when triangles cyclically occlude one another, no global order can be established. The **z-buffer** in Lecture 6 solves occlusion once and for all with “per-pixel depth comparison”—the sampling loop upgrades from “asking whether it is inside” to “whether it is inside **and** closer than previously recorded.”