> This page is an in-site handout compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 course (the official full 22-lecture series on Bilibili and the official slides). It is not official notes and strives to correspond one-to-one with the course lectures; the English parallel text is machine-assisted translation, and in case of discrepancy, the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; official videos and slides are available at the link in this entry. This page is for internal non-commercial study and exchange among faculty and students of this institution only and may not be reproduced externally.

## Reflection Equation and Rendering Equation

**BRDF** (bidirectional reflectance distribution function) $f_r(\omega_i, \omega_o)$: what fraction of the light arriving from incident direction $\omega_i$ is redirected toward $\omega_o$—it is the mathematical embodiment of “material” (Lecture 17 elaborates on specific models). It converts irradiance into outgoing radiance:

**Reflection equation**: the light emitted from a point in direction $\omega_o$ = its own emitted light (if any) + the integral over all incident directions of light bounced by the material toward $\omega_o$:

$$L_r(p, \omega_o) = L_e(p, \omega_o) + \int_{\Omega^+} L_i(p, \omega_i)\,f_r(p, \omega_i, \omega_o)\,\cos\theta_i\, d\omega_i$$

The $\cos\theta_i$ in the integral is the Lambert projection term. The difficulty: $L_i$ itself is again **the $L_r$ of another point**—light bounces infinitely in the scene, and equations nest within equations. Writing it in a unified form yields Kajiya’s 1986 **rendering equation**:

$$L(u\to v) = L_e(u\to v) + \int_{\Omega} L(w \to u)\,f_r(w,u,v)\,C\,d\omega$$

It is the **sole physical basis** for all modern rendering methods: ray tracing, path tracing, photon mapping… are merely different ways of solving the same equation.

## Solving the Rendering Equation: Monte Carlo Integration

The integral is hard to solve (the integrand is recursive), so numerical methods come into play. **Monte Carlo integration**: sample $N$ points randomly over the integration domain according to probability density $p(x)$, and average:

$$\int f(x)\,dx \approx \frac{1}{N}\sum_{i=1}^{N}\frac{f(X_i)}{p(X_i)}$$

It converges regardless of dimensionality; the more samples, the more accurate—**unbiased** (correct in expectation), but **has variance** (noise).

## Path Tracing: Making Whitted Physically Correct

Whitted tracing recurses only for “perfect mirror + transparency”; it stops at glossy reflection and diffuse surfaces—in the real world, light also keeps bouncing on diffuse surfaces (“color bleeding,” a red wall tinting a white floor). **Path tracing** (Kajiya 1986): **at each intersection, sample a random direction according to the BRDF and continue tracing**, bouncing all the way to a light source or until the depth is exhausted, and estimate the contribution of each bounce via Monte Carlo; this then fully conforms to the rendering equation.

$$L_o = L_e + \frac{f_r \cdot L_i \cdot \cos\theta}{p(\omega_i)}$$

One path per pixel has too much variance (the image is very noisy); averaging multiple paths converges. Three engineering problems and their classic solutions:

1. **Recursive exponential explosion**: each point bounces in two directions; at depth 10 that is $2^{10}$ paths—change to **randomly choosing only one direction per point** (a true "path"), and compensate with multiple samples per pixel.
2. **Missing the light source wastes the path**: sample directly on the light source (**light sampling / NEE, next event estimation**), explicitly compute the expectation of "hitting an emitter", and noise drops sharply; but using BRDF sampling and light sampling at the same time double-counts—**multiple importance sampling** (MIS) combines them with weights.
3. **Unlimited number of bounces**: **Russian roulette** decides whether to continue tracing with probability $P$; when continuing, multiply the cost by $\dfrac{1}{P}$ to compensate—expectation unchanged, computation finite.

Adding the improvement of "sampling the light source after hitting a diffuse surface" yields the basic form of industrial path tracing (Assignment 7 implements it). **Noise** is the fate of path tracing: low-discrepancy sequences (Halton, Sobol), importance sampling, and denoisers (in the AI era) all suppress it; unbiased but noisy vs. biased (after filtering) but clean is the eternal trade-off of renderers—continued in the next lecture.