> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 "Introduction to Modern Computer Graphics" course (the complete official 22-lecture series on Bilibili and the official slides). It is not an official note and strives to correspond one-to-one with the course explanations; the English version is a machine-assisted translation, and in case of discrepancy, the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; official videos and slides are available at the link in this entry. This page is for internal, non-commercial study and exchange use by teachers and students of this school only, and may not be reproduced externally.

## Anti-Aliasing: Sampling from a Frequency-Domain Perspective

In the previous lecture, we saw that sampling causes aliasing. To understand and solve it, Professor Yan brings in a signal-processing perspective:

- **Fourier transform**: Any signal can be decomposed into a sum of sine waves of different frequencies. Images are also signals, with high-frequency components (rapidly changing edges, details, noise) and low-frequency components (slowly changing large regions).
- **The mathematical essence of sampling**: Sampling = the original signal × an impulse train (spaced at the sampling interval), which in the frequency domain corresponds to **periodic replication of the spectrum**. The larger the sampling interval (the lower the sampling rate), the **closer together** the replicated spectra are packed; once they overlap, high frequencies "mix" into low frequencies—the literal meaning of the word **aliasing**.
- Therefore, there are two approaches to anti-aliasing: **increase the sampling rate** (more expensive screens, more sampling points), or **first filter out the high frequencies in the signal and then sample** (prefilter, pre-filtering).

## Filtering: “Cropping” the Spectrum

Convolution theorem: convolution in the spatial domain = multiplication in the frequency domain. Processing an image with a low-pass filter (keeping only low frequencies) is equivalent to blurring the edges—**blurring is removing high frequencies**. Conversely, high-pass filtering leaves only edges (the source of sharpening); band-pass filtering leaves only the middle frequency band.

Perform low-pass filtering before sampling so that the replicated spectra no longer overlap, and aliasing naturally disappears. This is the principle of anti-aliasing: **blur first, then sample**.

## Practical Solution: MSAA

Strictly low-pass filtering the entire image is really too expensive. A practical approximation is **MSAA** (Multi-Sample Anti-Aliasing): instead of sampling only a single point at the center of each pixel, place $N$ subsample points (e.g., 4×4 = 16), perform an inside/outside test for each subsample point, and the pixel color = coverage rate (number of covered subsample points / $N$) × triangle color. This is equivalent to smoothing the "pixel coverage" signal before sampling.

Cost: $N$ times the computation for inside/outside tests. Subsequent industry improvements: FXAA (find edges in the final image and then patch them; fast, somewhat blurry), TAA (accumulate sampling points over time, reusing previous frames); the kind generally enabled by default in modern graphics drivers is this type.

## z-buffer: Per-Pixel Occlusion Culling

Occlusion problem when rasterizing multiple triangles: the **painter's algorithm** (painter's algorithm, covering from far to near in order) requires triangles to be pairwise sortable, but when three triangles cyclically block each other there is no solution. Moreover, sorting by triangle is a global operation over $O(n\log n)$, too expensive for dynamic scenes.

**z-buffer algorithm**: Rather than sorting triangles, keep the nearest depth for each **pixel**.

```text
init depth[x][y] = +∞
for each triangle t (order independent):
    for each pixel (x, y) covered by t:
        compute depth z of t at (x, y)
        if z < depth[x][y]:
            depth[x][y] = z
            framebuffer[x][y] = color of t at (x, y)
```

- Depth is obtained by **interpolation**: the depth of each pixel on the triangle on screen is interpolated from the depths of the three vertices using barycentric coordinates (Lecture 9).
- Complexity is $O(n)$ triangles, and it is order-independent (for the same pixel, whichever is closer wins).
- An additional depth buffer (z-buffer / depth buffer) is required, with one depth value per pixel, the same size as the framebuffer.
- **Why the depth comparison is "<"**: In this course, the convention is that the camera looks toward $-z$, and farther points have smaller $z$ (more negative numerically), so a larger depth value means closer (the convention for directly comparing z values is consistent with the specified projection direction; implement it according to the convention in the assignment).

The z-buffer and MSAA each handle one thing: MSAA handles edge quality, and the z-buffer handles occlusion correctness; they do not conflict and can be combined. At this point, the rasterization pipeline for “drawing triangles correctly onto the screen” is complete. The assignment for this site, “Rasterization and Depth Buffering,” requires writing the inside/outside test, barycentric coordinate interpolation, and z-buffer all by hand.