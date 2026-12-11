> This page is a lecture note compiled for this site by the Haina Association based on Professor Lingqi Yan's official GAMES101 Introduction to Modern Computer Graphics course (the complete official 22-lecture series on Bilibili and the official slides). It is not an official note and strives to correspond one-to-one with the course lectures; the English version is a machine-assisted translation, and in case of discrepancy the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; see the link in this entry for the official videos and slides. This page is for internal non-commercial study and exchange by teachers and students of this school only and may not be reproduced externally.

## Shading Frequency: Where to Compute on the Same Model

The Blinn-Phong formula from Lecture 7 computes the color of “a point,” but **at which points** is it computed? Three approaches have had a profound impact on the shader industry:

- **Flat shading**: each triangle uses only one normal, and the entire face has one color. It is fast, but the faceted look is obvious (low-poly-style games deliberately use it for that reason).
- **Gouraud shading**: the color is computed once per **vertex** (a vertex normal is usually taken as the average of the face normals of its adjacent triangles), and the color inside the triangle is interpolated from the three vertex colors. Specular highlights are smoothed out by triangle interpolation, producing obvious “highlight aliasing.”
- **Phong shading**: a normal is interpolated at every **pixel** and Blinn-Phong is computed again—highlights are smooth, at the highest cost. Note that “Phong shading” refers to **shading frequency**, while the “Blinn-Phong reflectance model” refers to the **lighting formula**; the two are independent and often confused.

Which one to choose depends on the scene: the finer the geometry (the smaller the triangles), the closer vertex shading is to per-pixel shading; conversely, on coarse models per-pixel shading is noticeably smoother.

## Where Do Vertex Normals Come From

Models generally do not provide vertex normals; a common way to derive vertex normals is a **weighted average of adjacent face normals** (weighting by area or angle is better): $N_v = \dfrac{\sum_i N_i}{|\sum_i N_i|}$ (don’t forget to normalize).

## Real-Time Rendering Graphics Pipeline

Tying together the previous lectures, the **real-time rendering pipeline** (graphics pipeline, the skeleton of OpenGL) has four steps (simplified version):

1. **Vertex processing**: model, view, and projection transformations are performed on vertices (GPU vertex shader), outputting screen-space coordinates.
2. **Triangle assembly**: vertices are assembled into triangles according to their connectivity.
3. **Rasterization**: break triangles into **fragments** (candidate pixels) and perform coverage tests.
4. **Fragment processing**: each fragment undergoes a z-buffer depth test + shading (GPU fragment shader / pixel shader), and the result is written to the framebuffer.

The programmable points are exactly two: the **vertex shader** (decides where vertices go) and the **fragment shader** (decides what color pixels are)—these are the two pieces later collectively called GPU shaders. The entire pipeline is highly parallel (millions of vertices and pixels computed simultaneously), which is the reason GPUs exist.

## Texture Mapping: Applying Textures to Surfaces

Real object surfaces have different colors everywhere (wood grain, brick walls, human skin), and assigning colors per vertex is unrealistic. The idea of **texture mapping**: store an additional 2D coordinate $(u, v) \in [0,1]^2$ for each vertex, pointing to a **texture map** (texture, an ordinary image); the coordinate of each fragment inside a triangle is obtained by interpolating the vertices, and $(u,v)$ is used to look up the color in the texture map.

- $(u,v)$ is called texture coordinates, usually independent of geometry (triangle vertices may also span far apart on the texture map, causing texture seam issues).
- Textures are not just "surface patterns": normal maps store normals, gloss maps store specular coefficients, environment maps store the surrounding environment... Lecture 9 expands on this.
- Seamless tiling (tileable) of the texture map's interior and boundaries is a matter of art assets; graphics is only responsible for "looking up values by coordinates".

In the assignment, you will interpolate depth, color, and texture coordinates simultaneously in the rasterizer—all vertex attributes go through the same **barycentric coordinate interpolation** channel (Lecture 9).