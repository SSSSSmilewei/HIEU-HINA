> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 "Introduction to Modern Computer Graphics" course (the official full 22-lecture set on Bilibili and the official slides). It is not an official note and strives to correspond one-to-one with the course lectures; the English version is a machine-assisted translation, and in case of discrepancy the Chinese version prevails. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; official videos and slides are available at the link in this entry. This page is for internal non-commercial learning and exchange use by faculty and students of this school only and may not be reproduced externally.

## Bounding box: using cheap tests to cull impossible intersections

**Axis-aligned bounding box** (AABB, axis-aligned bounding box): a rectangular cuboid enclosed by three pairs of planes parallel to the coordinate axes. Intersecting a ray with a bounding box does not require solving complex equations; for each pair of planes ($x$ plane, $y$ plane, $z$ plane), compute the entry and exit times separately:

For the $x$ pair: $t_{\min} = \dfrac{x_{\min} - o_x}{d_x}$, $t_{\max} = \dfrac{x_{\max} - o_x}{d_x}$ (when the denominator is 0, discuss by cases according to whether the ray is inside/outside the plane).

- **Entry time** $t_{\text{enter}} = \max(t_{\min}^x,\ t_{\min}^y,\ t_{\min}^z)$ (the pair of planes entered latest).
- **Exit time** $t_{\text{exit}} = \min(t_{\max}^x,\ t_{\max}^y,\ t_{\max}^z)$ (the pair of planes exited earliest).
- **Intersection test**: $t_{\text{enter}} < t_{\text{exit}}$ and $t_{\text{exit}} \ge 0$ (the light ray is a ray, so a box behind it does not count). When the box is in front of the ray origin, $t_{\text{enter}} \ge 0$; when the origin is inside the box, $t_{\text{enter}} < 0 < t_{\text{exit}}$.

In one sentence: **if the ray spends some time inside the box, it intersects**. Each component is just one multiply-add, so AABB is the "low-cost baseline" for intersection testing.

## Spatial partitioning vs. object partitioning: the two major schools of acceleration structures

Use bounding boxes to group the scene, and rays skip empty boxes. There are two grouping philosophies:

**Spatial partition**: cut space itself apart, and assign triangles to cells.

- **Uniform grid**: the scene is cut into uniform cells, and a ray "traverses cells" and checks them cell by cell. Suitable for uniformly distributed scenes; empty areas are all wasted steps, and dense areas have too many triangles in one cell (the "storm in a teapot" problem).
- **KD tree / octree**: recursively split space in two/eight along axes, with leaf nodes storing a small number of triangles. Queries are fast, but **triangles spanning multiple cells must be stored repeatedly**, and construction and updates are troublesome (a disaster for dynamic scenes).

**Object partition**: group **triangles**, and each group computes its own bounding box—**BVH (bounding volume hierarchy)**, the de facto standard in modern industry (CPU and GPU path tracing, Unreal Engine Lumen):

1. Enclose a set of triangles in a box;
2. Recursively split it into two halves (each half computes its own bounding box), until each box has sufficiently few triangles;
3. A triangle belongs to only one node, so there is no need to store it repeatedly; when objects move, only the affected branches are rebuilt.

**BVH construction** (at each step, choose the longest axis and split in half, and divide triangles into left and right by the median coordinate along that axis):

```text
buildBVH(triangles):
    if count(triangles) <= threshold: return makeLeaf(triangles)
    axis = longest axis of bounding box
    sort triangles by centroid along axis
    split into left and right halves; recursively buildBVH on each
```

**BVH ray traversal**: if the ray does not intersect a node box → prune the entire subtree; if it intersects a leaf → perform exact Möller–Trumbore intersection triangle by triangle inside the box; take the nearest intersection. Complexity drops from $O(N)$ to $O(\log N)$.

Details and improvements: choose the longest edge per axis (avoid degenerate long thin boxes); "median split" is more stable than "midpoint split" (avoid all triangles crowding to one side); the advanced part of Assignment 5 is to replace per-triangle intersection with BVH, making rendering go from minutes to seconds instantly.

## Checking Your Understanding of This Lecture

Why are spatial partitioning structures expensive in dynamic scenes (objects move every frame)? (Triangles repeatedly cross cell boundaries, and the structure must be rebuilt; BVH only needs local updates.)