> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 course “Introduction to Modern Computer Graphics” (the complete official 22-lecture series on Bilibili and the official slides). It is not an official note and strives to correspond one-to-one with the course lectures; the English version is a machine-assisted translation, and in case of discrepancy, the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; official videos and slides are available at the link in this entry. This page is for internal, non-commercial study and exchange among teachers and students of this school only and may not be reproduced externally.

## Shading: Giving Objects “Color”

Rasterization solved “where to draw, who occludes whom,” but it has not yet answered “what color to draw.” **Shading** is computing what color each point (each fragment) on an object's surface should be based on material and lighting. In this course, “shading” specifically refers to **local** lighting computation: it only considers this point's own normal, view direction, and light direction, **regardless of shadows and regardless of light bouncing back and forth in the scene** (that must wait for ray tracing). This is the classic **Phong / Blinn-Phong reflection model** proposed by Bui Tuong Phong in 1997.

Three input directions, all taken as unit vectors:

- $\vec{l}$: light direction (from the surface point toward the light source).
- $\vec{n}$: surface normal.
- $\vec{v}$: view direction (from the surface point toward the camera).

## Diffuse Term

**Rough surfaces** (walls, wood) scatter light uniformly in all directions, independent of the view direction—this is **diffuse reflection** (diffuse). Two things determine how bright it is:

1. **How much light is received**: Lambert's cosine law—the surface is brightest when facing the light directly; when tilted, it is scaled by $\vec{n}\cdot\vec{l} = \cos\theta$.
2. **Light source attenuation with distance**: the energy flux of a point light passes through a sphere, and energy per unit area attenuates with the square of distance; graphics often simplifies it to $\dfrac{1}{r^2}$ or $\dfrac{1}{r}$ (to keep the image from going black too quickly, many implementations directly use a constant).

Formula:

$$L_d = k_d\,(I/r^2)\,\max(0,\ \vec{n}\cdot\vec{l})$$

- $k_d$ is the **diffuse coefficient** (albedo), including color and material reflectivity.
- $\max(0,\cdot)$ clamps "negative lighting" (no contribution when the light is behind the surface).
- $L_d$ is independent of $\vec{v}$—the brightness of a diffuse surface is the same from any viewing angle.

## Specular Term

**Smooth surfaces** (metals, plastics) form a bright spot (specular highlight) in the **mirror direction** of the light source direction with respect to the normal. The Phong model measures "how close the mirror direction $\vec{R}$ is to the view direction $\vec{v}$"; Blinn's improvement does not compute the mirror vector, but instead computes the **half-way vector**:

$$\vec{h} = \mathrm{bisector}(\vec{l}, \vec{v}) = \frac{\vec{l} + \vec{v}}{|\vec{l} + \vec{v}|}$$

Specular term:

$$L_s = k_s\,(I/r^2)\,\max(0,\ \vec{n}\cdot\vec{h})^p$$

- $k_s$ is the specular coefficient (usually whitish).
- The exponent $p$ controls the size of the highlight: the falloff of $\cos$ is too slow; the larger $p$ is, the “tighter” the highlight. Usually the highlight is very concentrated, and $p$ ranges from tens to hundreds.
- Using the half-vector saves one reflection-vector computation, and at large viewing angles the effect differs slightly from Phong; empirically, it is closer to reality.

## Ambient Term

In real scenes, light bounces everywhere, and even occluded surfaces have faint light. Computing this point by point is too expensive, so the Phong model fakes it with a **constant ambient light** (ambient):

$$L_a = k_a\,I_a$$

It ensures that any surface “will never be completely black,” and is independent of $\vec{n}$, $\vec{v}$, and $\vec{l}$.

## Blinn-Phong Shading Model Summary

$$L = L_a + L_d + L_s = k_a I_a + k_d\frac{I}{r^2}\max(0, \vec{n}\cdot\vec{l}) + k_s\frac{I}{r^2}\max(0, \vec{n}\cdot\vec{h})^p$$

Characteristics and limitations:

- **Bounded energy, cheap computation**: three dot products plus two exponentiations, usable for real-time rendering.
- Observe that the diffuse term is independent of the viewing angle, while the specular term depends on the viewing angle—so the same wall has a bright spot when viewed head-on, and the bright spot moves as you turn to the side.
- It is an **empirical model**: it does not satisfy energy conservation, nor can it produce realistic Fresnel edge brightening or complex materials; industrial-grade quality must wait for the BRDF and physically based rendering in Lectures 16–17.

The assignment “Blinn-Phong Shading” on this site will have you enter the entire formula into the rasterizer with the three vectors.