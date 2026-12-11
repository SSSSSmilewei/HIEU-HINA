> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 "Introduction to Modern Computer Graphics" course (the complete official 22-lecture series on Bilibili and the official slides). It is not an official note and strives to correspond one-to-one with the course lectures; the English version is a machine-assisted translation, and in case of discrepancy the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; see the links in this entry for the official videos and slides. This page is for internal, non-commercial study and exchange use by teachers and students of this school only, and may not be reproduced externally.

## Why do we need ray tracing

Rasterization's three fundamental flaws: **hard shadows**, **glossy reflection** (glossy reflection, a rough-surfaced mirror), and **indirect illumination** (light bouncing several times: light leaking through a gap in the curtains and illuminating the room). Rasterization essentially handles only “what is directly illuminated by the light source and directly seen by the eye”; everything else is faked entirely with textures.

**Ray tracing** adopts a different worldview: rather than computing “how the scene scatters light into the eye,” it **traces the light path in reverse**—shooting rays backward from the eye and letting them bounce around the scene according to physical laws to see where they come from.

**Definition of a ray**: a ray is a ray with origin $\vec{o}$ plus direction $\vec{d}$: $\vec{r}(t) = \vec{o} + t\,\vec{d},\ t \ge 0$.

## Basic Ray Tracing Algorithm (Whitted-style)

Whitted recursive ray tracing (Turner Whitted, 1980) shoots a **primary ray** (primary ray / eye ray) from **each pixel**:

1. The **primary ray** is shot from the eye through the pixel into the scene, and the **nearest** intersection point (visible surface) is found.
2. At the intersection point, a **shadow ray** is sent to each light source: if it is blocked, the point is in shadow; otherwise, local illumination is computed using Blinn-Phong.
3. If the intersection point is on a **smooth surface** (mirror, water), a **secondary ray** is traced **recursively** along the specular reflection direction; if it is on a **transparent surface**, a ray is also traced along the refraction direction (the refractive index uses Snell's law $\eta_i \sin\theta_i = \eta_t \sin\theta_t$).
4. The color is obtained by adding the local light, reflection contribution, and refraction contribution according to attenuation coefficients, until the recursion depth is exhausted.

It naturally supports “multiple light bounces”—shadows, specular reflections, transparency, and indirect specular highlights are all correct at once. **Cost**: recursively casting many rays per pixel, each requiring intersection tests against the entire scene—slow, historically only feasible for offline rendering (films), which is exactly what the next two lectures (acceleration structures, radiometry) will gradually solve.

## Intersection: Rays and Geometry

**Ray–Plane**: A plane is defined by a point $\vec{p}'$ and a normal $\vec{n}$; the intersection point satisfies $(\vec{p} - \vec{p}') \cdot \vec{n} = 0$. Substitute into the ray equation to solve for $t$ (denominator $\vec{d}\cdot\vec{n} \ne 0$, valid when $t \ge 0$).

**Ray–Sphere**: Sphere center $\vec{c}$, radius $R$: $|\vec{r}(t) - \vec{c}|^2 = R^2$. Substitute and expand into a quadratic equation in $t$; if the discriminant is greater than zero, take the nearest positive root. Geometric method: project the sphere center onto the ray, and compare the distance from the projection point to the sphere center with $R$.

**Ray–Triangle: Möller–Trumbore Algorithm**. Triangles are the final primitives of the scene, and efficient intersection is the heart of ray tracing. Suppose the triangle is defined by $E_1 = P_1 - P_0$, $E_2 = P_2 - P_0$; solve $\vec{o} + t\vec{d} = P_0 + uE_1 + vE_2$, and solve it in one step using the determinant:

$$\begin{aligned} \vec{p} &= \vec{d} \times E_2 \\ \vec{q} &= (\vec{o} - P_0) \times E_1 \\ t &= \frac{q \cdot E_2}{p \cdot E_1} \end{aligned}$$

Conditions: $p \cdot E_1 \ne 0$ (the ray is not parallel to the triangle), $t \ge 0$, $u = \dfrac{p \cdot (\vec{o}-P_0)}{p \cdot E_1} \in [0,1]$, $v = \dfrac{q \cdot \vec{d}}{p \cdot E_1} \in [0,1]$, and $u + v \le 1$. A single cross-product combination solves three unknowns, with no multiplication wasted. The required problem in this site's assignment “Ray Intersection” is to implement it.

Testing intersection triangle by triangle is too slow (a million patches × a million rays). The bounding boxes and hierarchy (BVH) from Lecture 14 reduce the complexity from linear to logarithmic—first cheaply determine whether “this large block might be hit”, then go inside for detailed computation.