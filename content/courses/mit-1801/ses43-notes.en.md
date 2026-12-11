# Definite Integrals

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Definite Integrals

As usual, we'll introduce this topic from a geometric point of view. Geometrically, definite integrals are used to find the **area under a curve**. Alternately, you can think of them as a "cumulative sum" — we'll see this viewpoint later.

> Figure 1: The area under a curve: from $x = a$ to $x = b$, with the graph of $f(x)$ above and the $x$-axis below.

Figure 1 illustrates what we mean by "area under a curve". The area starts at the left endpoint $x = a$ and ends at the right endpoint $x = b$. The "top" is the graph of $f(x)$ and the "bottom" is the $x$-axis. The notation we use to describe this in calculus is the **definite integral**

$$
\int_a^b f(x)\,dx.
$$

The difference between a definite integral and an indefinite integral (or antiderivative) is that a definite integral has specified start and end points.

## Clip 2: Definition of Definite Integrals

The definite integral $\displaystyle\int_a^b f(x)\,dx$ describes the area "under" the graph of $f(x)$ on the interval $a < x < b$.

> Figure 1: The area under a curve (same as above).

Abstractly, the way we compute this area is to divide it up into rectangles, then take a limit. The three steps in this process are:

1. Divide the region into "rectangles".
2. Add up the areas of the rectangles.
3. Take the limit as the rectangles become infinitesimally thin.

Figure 2 shows the area under a curve divided into rectangles. Notice that since the rectangles aren't curved they do not exactly overlap the area. Adding up the areas of the rectangles doesn't give you exactly the area under the curve, but the two areas are pretty close together.

The key idea is that as the rectangles get thinner, the difference between the area covered by the rectangles and the area under the curve will get smaller. In the limit, the area covered by the rectangles will exactly equal the area under the curve.

> Figure 2: The area under a curve divided into rectangles: several rectangles standing side by side between $a$ and $b$, with their top edges touching the curve.
