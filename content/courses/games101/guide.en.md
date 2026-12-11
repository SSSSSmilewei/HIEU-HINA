> This page is an in-site study guide compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 Introduction to Modern Computer Graphics course (the complete official 22-lecture series on Bilibili and the official slides); it is not official notes. The English version is a machine-assisted translation; if there is any discrepancy, the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team. Official videos and slides are available at the links in this entry. This page is for internal non-commercial study and exchange among teachers and students of this school only and may not be reproduced externally.

## What This Course Is

**GAMES101 Introduction to Modern Computer Graphics** is an introductory modern computer graphics course taught in Chinese by Professor Lingqi Yan (professor at the University of California, Santa Barbara; the course is organized by the GAMES online education platform). The course systematically covers the four major components of modern computer graphics: **rasterization imaging, geometric representation, light transport theory, and animation and simulation**, building a complete top-down understanding of computer graphics—computer graphics is not equivalent to OpenGL, nor to ray tracing, but a set of methods for generating an entire virtual world.

- **Videos**: The complete official 22-lecture series on Bilibili (taught in Chinese, BV1X7411F744; parts 1–22 correspond one-to-one with the 22 lectures of this course).
- **Slides**: Each lecture has an accompanying official English PDF (archived on Professor Lingqi Yan's personal homepage), available in the link for each lecture.
- **Assignments**: The 9 official Projects (Assignments 0 through 8, including Assignment 8 mass-spring simulation), ranging from environment setup all the way to a path tracing renderer and physical simulation; this site has turned the core algorithms suitable for automatic judging into in-site OJ assignments.
- **Semester correspondence**: The course videos are the original Spring 2020 version; the entries on this site are organized according to the official 22-lecture order; the official assignment framework is subject to the course homepage (games-cn.org / Professor Lingqi Yan's homepage).

## Study Order and Pace

The course content is closely interconnected; it is recommended to proceed in the order of the entries:

1. **Lectures 1–4 (Foundations)**: Overview of computer graphics, linear algebra review, 2D and 3D transformations, MVP projection. Lectures 2–4 are the mathematical foundation of the entire course; derive the formulas by hand yourself.
2. **Lectures 5–9 (Rasterization)**: Triangle rasterization, anti-aliasing and z-buffer, Blinn-Phong shading, graphics pipeline and textures. Assignments 1–3 accompany this part.
3. **Lectures 10–12 (Geometry)**: Implicit/explicit representation, Bezier curves and surfaces, mesh subdivision and simplification, and shadow mapping. Assignment 4 accompanies this part.
4. **Lectures 13–16 (Ray Tracing)**: Whitted-style tracing, BVH acceleration, radiometry, rendering equation and path tracing. This is the most theory-heavy part of the entire course; Assignments 5–7 are all here.
5. **Lectures 17–20 (Materials, Imaging, and Color)**: Materials and BRDF, advanced light transport, camera lenses and light fields, color perception.
6. **Lectures 21–22 (Animation)**: Keyframes, physical simulation (corresponding to Assignment 8 mass-spring), Euler integration, fluids.
7. **Final assessment**: A timed quiz covering transformations, rasterization, shading, geometry, ray tracing, and animation.

Estimated time commitment: 60–90 hours (about 20 hours of video + assignments are the largest part).

## How assignments are submitted and graded

This site collects the core algorithms from the 9 official Projects that can be auto-graded and packages them into **4 on-site assignment packs** (C++, graded on real machines):

| On-site assignment | Corresponding official assignment | Content |
| --- | --- | --- |
| Rotation and projection | Assignments 0, 1 | 2D/3D rotation matrices, Rodrigues rotation, MVP projection |
| Rasterization and depth buffering | Assignments 2, 3 | Triangle inside/outside test, barycentric coordinate interpolation, z-buffer, Blinn-Phong |
| Bezier curves | Assignment 4 | de Casteljau recursion |
| Ray intersection | Assignments 5, 6 | Möller–Trumbore ray-triangle intersection, ray-AABB intersection |

- For each problem, write C++ in the browser assignment workbench, click 'Run' to execute the public test cases, and click 'Submit' to grade all test cases (floating-point values are compared with a tolerance).
- The remaining parts of the official Projects (window display, model loading, full renderer) require setting up an OpenGL environment locally; the instructions on this site's assignment pages provide the official code repository address. The on-site graded problems do not depend on any graphics library and use only standard C++.
- When stuck, use the three-level hints, then use AI Q&A and discuss with Dingzi.

## Where to learn the parts not covered

- **Full versions of the official assignments** (rendering output, interaction): the assignment section of the course homepage at games-cn.org has all code frameworks; the lecture note entries on this site include links.
- **Shadow mapping and the full shading pipeline** (Lecture 12 / official Assignment 3): official Assignment 3 covers the shading pipeline (normals, Blinn-Phong, textures, bump and displacement mapping), while shadow mapping is derived in full in Lecture 12; neither has an auto-graded version on this site.
- **Advanced courses**: GAMES 202 (High-Quality Real-Time Rendering), PBRT (Physically Based Rendering: From Theory to Implementation).

## Study advice

- **Derive by hand**: the MVP matrix, Möller–Trumbore, and the Bezier recurrence are all worth deriving on paper before writing code.
- **Doing assignments matters more than watching videos**: the essence of this course lies in the 9 Projects; only after writing a rasterizer and a path tracer can you be considered to have entered graphics.
- **Make good use of bilingual comparison**: the lecture notes can switch to 'Chinese-English side by side'; memorize terms by comparing both sides (e.g., rasterization, radiance, ...), so you can transition seamlessly when reading English papers.