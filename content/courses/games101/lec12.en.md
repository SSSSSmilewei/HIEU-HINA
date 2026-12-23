> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 Introduction to Modern Computer Graphics course (the complete official 22-lecture series on Bilibili and the official slides). It is not an official note and strives to correspond one-to-one with the course lectures; the English version is a machine-assisted translation, and in case of discrepancy the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; official videos and slides are available at the link in this entry. This page is for internal non-commercial study and exchange use by teachers and students of this school only, and may not be reproduced externally.

## Mesh Operations I: Subdivision

Subdivision = “representing the same shape with more triangles, and more smoothly”: low-poly mesh → smooth surface (the classic Pixar tram demonstration). Two industry approaches:

**Loop subdivision** (only for triangle meshes):

1. Split at the midpoint of each edge: one triangle becomes four.
2. New point position (point on the edge): $E = \dfrac{3}{8}(A+B) + \dfrac{1}{8}(C+D)$ ($A,B$ are the two endpoints of the edge, and $C,D$ are the opposite vertices of the two triangles sharing this edge).
3. Old point position is weighted by “number of neighbors $n$”: $(1 - n\beta)\,\text{old position} + \beta \sum \text{neighbor position}$, where the weight $\beta$ is determined by looking up $n$ in a table (approximately on the order of $\dfrac{1}{n}$).

**Catmull-Clark subdivision** (works for both triangles and quadrilaterals; the film industry standard): distinguish **extraordinary points** (points on non-quad faces / points whose degree is not 4):

- Add one **face point** to each face (face point, taken as the average of the vertices on the face).
- Add one **edge point** to each edge (edge point, taken as the average of the two endpoints and the two adjacent face points).
- Update the original vertex to $\dfrac{f + 2r + (n-3)p}{n}$ ($f$ average of face points, $r$ average of edge points, $p$ original position, $n$ degree).

Properties: after one subdivision, **all faces become quadrilaterals**; the degrees of extraordinary points are fixed and no longer increase; the surface converges to a smooth limit surface.

## Mesh Operations II: Simplification

Displaying models on mobile phones requires dozens of times fewer triangles than on desktop. **Edge collapse**: collapse an edge into a single point, reducing the triangle count by two. The question: which edge to collapse, and where to place the resulting point for the best result?

**Quadric error metric**: place the new point after collapse at the position that minimizes the sum of squared distances to the original relevant faces—a least-squares problem. Use a **greedy** approach: compute the minimum error for each edge, use a priority queue to collapse the cheapest edge each time, and update the errors of neighboring edges after each collapse. This is the classic paper “Surface Simplification by Quadric Error Metrics” (Garland & Heckbert, 1997); the greedy approach does not guarantee a global optimum, but works extremely well in practice.

Simplification and subdivision both change topological detail. Another commonly used operation, “**regularization**,” does not change the number of vertices; it only makes triangles more uniform (avoiding poor interpolation and rasterization quality caused by long, thin triangles—subdivision midpoint displacement and Laplacian smoothing both belong to this category).

## Shadow Mapping: “Light Occlusion” in Rasterization

The standard approach to shadows in the graphics pipeline is **shadow mapping**, a two-pass rendering method that is an “image-space” algorithm (it relies only on screen information, not on scene structure, and does not truly understand occlusion geometry):

1. **From the light’s view**: place the camera at the light source position and render once, recording only depth (this depth map is the “shadow map”).
2. **From the eye’s view**: render normally; for each fragment, project its position back into the light’s view and compare its depth with the depth stored in the shadow map:
   - fragment depth > map record → it is occluded → in shadow (render ambient light only);
   - equal (within tolerance) → lit.

**Two inherent problems**:

- **Self-occlusion (shadow acne)**: The resolution of light sampling differs from that of the main rendering; during comparison, floating-point jitter causes the surface to "occlude itself". Mitigation: add bias (raise the comparison value slightly), or offset along the normal; bias in turn causes **Peter Panning** (shadows break at contact points, and objects appear to "float").
- **Aliasing and hard edges**: Shadow map resolution is limited, so shadow edges are jagged, and this algorithm **can only produce hard shadows** (each point is either black or lit).

Soft shadows (penumbra) require an area light source + multiple sampling, or switching to the ray tracing framework starting from Lecture 13. This lecture treats shadow mapping as the wrap-up of rasterization, and also as a lead-in to "its limitations give rise to ray tracing".