> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 "Introduction to Modern Computer Graphics" course (the full set of 22 official lectures on Bilibili and the official slides). It is not an official note, and it strives to correspond one-to-one with the course lectures; the English version is a machine-assisted translation, and in case of discrepancy, the Chinese version prevails. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; see the links in this entry for the official videos and slides. This page is for internal non-commercial study and exchange among teachers and students of this school only, and may not be reproduced externally.

## Material = BRDF

**BRDF** (bidirectional reflectance distribution function) $f_r(\omega_i, \omega_o)$ defines a material: given an incident direction $\omega_i$ and an outgoing direction $\omega_o$, it gives the proportional density (unit sr⁻¹) of light that is bounced away. It must satisfy:

- **Non-negativity**: $f_r \ge 0$.
- **Linearity**: the reflections of superimposed light also superimpose.
- **Energy conservation**: outgoing energy does not exceed incident energy ($\int f_r \cos\theta_i\,d\omega_i \le 1$).
- **Reciprocity** (Helmholtz reciprocity): $f_r(\omega_i, \omega_o) = f_r(\omega_o, \omega_i)$—if the light path is reversed, the material remains unchanged.

## Ideal Diffuse Reflection: Lambertian

An **ideal diffuse reflection** (Lambertian) material scatters incident light uniformly in all directions: $f_r = \dfrac{\rho}{\pi}$ ($\rho$ is albedo, and the normalization of $\pi$ ensures energy conservation). When using it for path tracing, there is an important fact: **uniform hemisphere sampling is not optimal**—**cosine-weighted sampling** according to $\cos\theta_i/\pi$ can make the variance smaller (the idea of importance sampling: sample more where the contribution is larger).

## Ideal Specular Reflection and Refraction

- **Specular reflection**: all incident light is redirected to a **unique** direction (the specular reflection angle), and the BRDF degenerates into a Dirac $\delta$ function. The direction is given by the reflection formula: $\omega_o = 2(\vec{n}\cdot\omega_i)\vec{n} - \omega_i$.
- **Snell's law** of refraction: $\eta_i \sin\theta_i = \eta_t \sin\theta_t$ ($\eta$ is the refractive index); the **Fresnel term** determines "how much is reflected vs. how much is refracted" in the energy (next section); the refraction direction is then multiplied by absorption (exponential attenuation of light by the medium—this is where the color of water comes from).

## Fresnel Term

**Fresnel term**: the larger the angle of incidence, the more mirror-like the surface (looking straight down at water you can see the bottom; looking at a grazing angle you see only reflections).

- **Dielectrics** (water, glass): reflectance changes dramatically with angle: the **Schlick approximation** $R(\theta) = R_0 + (1 - R_0)(1 - \cos\theta)^5$, where $R_0 = \left(\dfrac{\eta_1 - \eta_2}{\eta_1 + \eta_2}\right)^2$; a single-line formula essentially replaces the exact equation.
- **Conductors** (metals): high reflectance and color selectivity (gold appears yellowish); the Schlick form still works with slight modification.

## Microfacet Model

**Microfacet theory** (microfacet, Cook–Torrance 1982): from a distance it looks like a rough surface; up close it is a large array of tiny **mirrors**. Macroscopic appearance at different roughness levels:

$$f_r(\omega_i, \omega_o) = \frac{F(\omega_i, \omega_o)\,G(\omega_i, \omega_o)\,D(h)}{4\,(n\cdot\omega_i)(n\cdot\omega_o)}$$

- $D(h)$: **normal distribution function** (for a microfacet to reflect $\omega_i$ exactly into $\omega_o$, the “half vector $h$ must be exactly the microfacet normal”; Beckmann / GGX distributions describe how surface normals cluster around the macroscopic normal—the lower the roughness, the more concentrated they are);
- $G$: **geometry term** (microfacets occlude and shadow one another);
- $F$: Fresnel term.

This is the standard form of PBR materials in today's games and film (the “metallic–roughness” workflow).

## Isotropic vs Anisotropic

- **Isotropic**: material properties are independent of the rotation angle around the normal; the BRDF depends only on “the three angles among $\omega_i$, $\omega_o$, and the normal”.
- **Anisotropic**: brushed metal, hair, velvet—they reflect differently along different texture directions, and the BRDF also includes the azimuthal angle. A quick way to tell: if the cylindrical highlight is stretched into a “ring band,” it is anisotropic.