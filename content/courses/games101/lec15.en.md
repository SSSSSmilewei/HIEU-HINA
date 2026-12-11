> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 “Introduction to Modern Computer Graphics” course (the complete official 22-lecture series on Bilibili and the official slides). It is not an official note and strives to correspond one-to-one with the course lectures; the English parallel text is a machine-assisted translation, and if there are discrepancies, the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; official videos and slides are available at the link in this entry. This page is for internal non-commercial study and exchange by teachers and students of this school only and may not be reproduced externally.

## Radiometry: Defining Units for “Light”

The “light intensity $I$” in Blinn-Phong is a vague number with no units. To do **physically correct rendering** (photo-realistic, energy-conserving path tracing), one must first rigorously define the physical quantities of light—**radiometry** is exactly this system of units. All lighting calculations are performed in terms of “per unit area / per unit solid angle.”

**Radiant energy** $Q$ (joule, J) and **radiant flux** ($\Phi$): energy per unit time $\Phi = \dfrac{dQ}{dt}$ (watt, W = J/s), also called power. What a renderer computes is “how much flux flows through a surface.”

**Solid angle** ($\omega$): the “three-dimensional angle” subtended at the center of a sphere by an area on the sphere: $\omega = \dfrac{A}{r^2}$ (steradian, sr), and the entire sphere corresponds to $4\pi$. A unit solid angle is the area of $\dfrac{A}{r^2} = 1$—the differential form is $d\omega = \dfrac{dA \cos\theta}{r^2}$ ($\theta$ is the angle between the normal of $dA$ and the connecting line).

**Radiant intensity** ($I$): **flux per unit solid angle**, $I = \dfrac{d\Phi}{d\omega}$ (W/sr). It describes “how much energy a point light source emits per solid angle in a given direction.”

**Irradiance** ($E$): **flux incident on unit area**, $E = \dfrac{d\Phi}{dA}$ (W/m²; note the **projected area perpendicular to the light direction**: under oblique illumination $E \propto \cos\theta$—the physical origin of Lambert's cosine law!). When the same point light source illuminates a sphere of radius $r$, $E \propto 1/r^2$, which also explains the “inverse-square distance attenuation” in Lecture 7.

**Radiance** ($L$): the most important quantity in rendering—**flux per unit area, per unit solid angle**:

$$L = \frac{d^2\Phi}{dA\,\cos\theta\,d\omega}$$

(W/(m²·sr).) It unifies “light propagating in a certain direction” and “light hitting a certain surface” into a single quantity:

- It remains **unchanged** as it propagates along a ray (in a vacuum it neither spreads out nor attenuates—this is the foundation for the recursive nature of the rendering equation);
- What a sensor (camera pixel, human eye) receives is exactly radiance;
- The irradiance received at a point on a surface is the integral of incident radiance over all directions.

Spherical-coordinate expansion of the **differential solid angle** (needed later for deriving the rendering equation): $d\omega = \sin\theta\,d\theta\,d\varphi$.

Check your understanding for this lecture: why does the “brightness illuminated by a point light source” fall off as $1/r^2$? (The same flux is spread over a sphere of radius $r$, with area $4\pi r^2$; irradiance = flux/area.)