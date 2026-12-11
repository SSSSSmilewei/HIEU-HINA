> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 "Introduction to Modern Computer Graphics" course (the complete official 22-lecture series on Bilibili and the official slides). It is not an official note and strives to correspond one-to-one with the course lectures; the English version is a machine-assisted translation, and in case of discrepancy the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; see the link in this entry for the official videos and slides. This page is for internal, non-commercial study and exchange among teachers and students of this school only, and may not be reproduced externally.

## What Is Computer Graphics

Computer Graphics studies the entire set of methods for "turning data into images": given a virtual 3D scene—mountains, buildings, characters, light and shadow—how to turn it into a picture on the screen in a computer. It and Computer Vision are exactly two inverse directions: graphics is "from model to image" (rendering), vision is "from image to model" (understanding). Professor Lingqi Yan summarizes the goal of this course in one sentence: **After finishing it, you will know how the special effects in movies and the images in games are calculated step by step, and you will be able to write them yourself.**

Graphics is not equivalent to a specific software or API (such as OpenGL). OpenGL is only a utility library that sends triangles to the screen; graphics is a complete set of methods for generating the entire virtual world, from mathematical principles to engineering implementation.

## Why Computer Graphics Is Worth Learning

- **Extremely broad range of applications**: video games and real-time rendering (Unreal, Unity engines), film special effects (Industrial Light & Magic, Pixar), computer-aided design and manufacturing, digital twins and simulation, medical image visualization, virtual reality and augmented reality, information visualization, digital animation... any field that needs to "draw something on the screen" can use it.
- **Complete knowledge system**: graphics naturally connects mathematics (linear algebra, calculus, probability and statistics), physics (optics, mechanics), and engineering (parallel computing, GPU, numerical methods) together, making it excellent comprehensive training.
- **The joy of what you see is what you get**: with every algorithm you learn, you can immediately see the effect on the screen, with direct feedback.

## Course Content: The Four Major Components of Computer Graphics

This course divides modern graphics into four parts, which is also the order in which the subsequent lectures on this site are expanded:

| Part | Problem addressed | Corresponding lectures in this course |
| --- | --- | --- |
| Rasterization imaging (Rasterization) | Quickly project geometric primitives (triangles) onto the screen and shade them; the foundation of real-time rendering | Lectures 5–9 |
| Geometry representation (Geometry) | How to represent, generate, and process curves, surfaces, and meshes in a computer | Lectures 10–12 |
| Light transport theory (Ray Tracing / Light Transport) | Simulate light propagation according to physical laws to obtain photorealistic images | Lectures 13–18 |
| Animation and simulation (Animation / Simulation) | Make the virtual world move over time: keyframes, physical simulation | Lectures 21–22 |

Before these four parts, two foundations must first be established: **linear algebra** (Lecture 2) and **transformations** (Lectures 3–4), which run throughout the entire course; in between, cameras, lenses, and light fields (Lecture 19) and color and perception (Lecture 20) are also inserted.

## Learning Methods and This Site's Companion Resources

- Each lecture has accompanying official slides (in English) and lecture notes on this site; the notes are organized in the order of the video explanations, and the formulas and algorithms are consistent with the course.
- The course projects are the most important part of this learning path: the eight official assignments range from environment setup all the way to path tracing. This site has turned the core algorithms suitable for automatic judging (rotation and projection, rasterization, Bezier curves, ray intersection, etc.) into on-site OJ assignments; once you finish writing the code, you can submit it for judging in the browser; for the rest, see the instructions for each assignment.
- This course does not require an art background, but it does require that you be willing to write code by hand (the assignments use C++) and willing to work through the math (mainly linear algebra and a little calculus and probability).

## A Quick Overview of Computer Graphics History

- 1960s: Ivan Sutherland's Sketchpad pioneered interactive computer graphics.
- 1980s: Raster displays became widespread; Whitted proposed recursive ray tracing (1980), and computer graphics entered the era of photorealism.
- 1990s: Hardware-accelerated triangle rasterization became mainstream, and APIs such as OpenGL and DirectX matured; the game industry took off.
- 2000s: Programmable shaders and general-purpose computing on GPUs emerged.
- 2010s to present: Physically based rendering (PBR) has become an industry standard, path tracing has entered the real-time domain, and real-time ray tracing has appeared on consumer-grade graphics cards—the instructor of this course is one of the direct drivers of this technology.