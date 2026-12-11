> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 "Introduction to Modern Computer Graphics" course (the complete official 22-lecture series on Bilibili and the official slides); it is not an official note, and strives to correspond one-to-one with the course lectures; the English version is a machine-assisted translation, and in case of discrepancy the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; official videos and slides are available at the links in this entry. This page is for internal, non-commercial study and exchange use by the faculty and students of this institution only, and must not be reproduced externally.

## Geometry Representation: Two Major Schools

How are 3D shapes represented in computers? They fall into two major categories, and the criterion for distinguishing them is: "**Given a point, can you directly determine whether it lies on the surface?**":

- **Implicit representation** (implicit): described by a functional relationship, $f(x, y, z) = 0$. The surface is the set of points satisfying the equation. To determine whether a point is inside or outside, simply substitute it and check the sign ($f<0$ inside, $f>0$ outside), **but the points on the surface cannot be enumerated directly**.
- **Explicit representation** (explicit): the surface points are given directly (parametric mapping $(u,v) \mapsto (x,y,z)$, or triangle meshes, point clouds). **It can be traversed directly**, but determining whether a point lies on the surface/inside is very cumbersome.

There is no outright winner: sampling (drawing) is convenient with explicit representations, while queries (inside/outside, collision) are convenient with implicit representations.

## Forms of Implicit Representation

- **Algebraic surface**: $x^2 + y^2 + z^2 = 1$ is the unit sphere. The analytic expression is elegant, but complex shapes cannot be written.
- **Constructive Solid Geometry** (CSG, Constructive Solid Geometry): use union, intersection, and difference to combine simple shapes (spheres, cylinders); commonly used in CAD.
- **Signed Distance Function** (SDF, Signed Distance Function): $f(p)$ gives the **signed distance** from $p$ to the surface, and is the most powerful modern form of implicit representation. Its killer feature is **blending**: taking a weighted average of the distance functions of two objects makes the boundary automatically transition smoothly (water-droplet merging effect); SDF text and SDF shadows in real-time rendering all rely on it.
- **Level set**: store the distance function in a 3D grid and look it up (medical CT data, terrain); use numerical solutions when analytic expressions are difficult to write.
- **Fractal**: self-similar, with infinite detail, mostly used for plants and terrain, and difficult to model in a regular way.

## Several Forms of Explicit Representation

- **Point cloud**: a list of 3D points, the raw output of a scanner. If dense enough, it "looks like a surface"; it is often used as an intermediate format, and ultimately a mesh must be reconstructed.
- **Polygon mesh**: the industry-standard format (obj, glTF): vertices + faces (almost always triangles or quadrilaterals). Dedicated data structures manage shared vertices and adjacency relationships (edge, half-edge).
- **Parametric surface**: a mapping-based representation of $(u,v)\mapsto(x,y,z)$; the Bezier surface is a representative example (Lecture 11).

## Curves and Surfaces Preview

The most mathematical part of explicit representations is **curves** (Bezier curves in Lecture 11) and **surfaces**: first define a curve using control points, then sweep out a surface. Sources of geometry needed for rendering: manually created in modeling software (the artist's job), scan reconstruction (digitization of real-world objects), procedural generation (terrain, plants).

## Mesh Processing Preview

Lecture 12 covers three basic mesh operations: **subdivision** (smoother, Loop, Catmull-Clark), **simplification** (reduce polygons while preserving the silhouette, edge collapse + quadric error metrics), **regularization** (make triangles well-shaped, avoiding poor interpolation quality from skinny triangles).

**Understanding check for this lecture**: To determine "whether a bullet hits a sphere", which representation should be used? To "draw a spherical surface"? (The answers are implicit substitution into the equation and explicit traversal, respectively.)