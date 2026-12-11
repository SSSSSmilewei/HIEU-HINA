> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 "Introduction to Modern Computer Graphics" course (the full official 22-lecture set on Bilibili and the official slides). It is not an official note and strives to correspond one-to-one with the course lectures; the English version is a machine-assisted translation, and the Chinese version shall prevail in case of discrepancy. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; see the link in this entry for the official videos and slides. This page is for internal, non-commercial study and exchange among teachers and students of this school only, and may not be reproduced externally.

## Advanced Light Transport and Measurement Methods

Path tracing has one last hurdle: how to be **faster** (lower variance) and more **efficient** (fewer samples). This lecture opens up the toolbox of industrial renderers.

**Unbiased estimate**: the **expectation** of the estimate is exactly equal to the true value. Biased: the expectation does not match—but if it **converges to the true value as the number of samples tends to infinity**, it is called **consistent**. "Biased" does not mean "wrong"; it is often the price paid for speed.

- **Direct light sampling (NEE)**: at a diffuse intersection point, sample directly toward the light source, avoiding "blind bounces" that fail to hit the light; combined with MIS (previous lecture) to eliminate the bias from double counting. Noise drops sharply; this is a representative unbiased improvement.
- **Importance sampling**: sample more in directions with large contributions (cosine weighting, BRDF weighting, GGX weighting), yielding much less noise for the same number of samples.

**Photon mapping**: a two-stage, **biased** method, especially good at **caustics** (the bright patterns on a pool floor):

1. **Photon stage**: emit photons (small packets carrying energy) from the light source, let them bounce through the scene according to the BRDF, and record which surface point each photon lands on (store in a spatial hash/kd tree).
2. **Rendering stage**: trace paths from the camera; near the intersection point, find the nearest $k$ photons and use their density to estimate the local incident illumination.

Because the radius for "taking the nearest $k$ neighbors" depends on photon density, the local estimate has systematic bias (blur), but it converges consistently as samples increase.

**Bidirectional methods**: **Bidirectional path tracing** (BDPT) casts paths from **both ends**—the camera and the light source—and then connects them; **VCM** (vertex connection and merging) merges BDPT with photon mapping—a common fixture in industrial offline renderers. **Instant radiosity** (IR): first freeze the intermediate results of the light source after "a few bounces" into a batch of virtual point lights (VPLs), then render quickly; an old method for real-time global illumination.

## Participating Media and Complex Appearance

Light passes through **participating media**—fog, smoke, clouds, milk, skin, jade: it is no longer "surface reflection" but **volumetric scattering**; at each step forward in the medium it attenuates according to the **extinction coefficient** and deflects according to the **scattering coefficient**. Rendering must solve the **radiative transfer equation**; for skin, use BSSRDF (subsurface scattering—the "translucent feel" of jade and candles).

**Hair**: each strand is an extremely fine anisotropic translucent cylinder; the Marschner model (three bounce paths R, TT, TRT) is the industry standard; animal fur (human hair is a cylinder, animal fur is an elliptical cylinder/spindle, with a different appearance) requires different scattering models (the double elliptical cylinder model of Yan et al. 2015—the work of this course's lecturer himself).

**Granular materials**: sand, candy—macroscopic BRDF plus noise-displaced microsurfaces.

## Assignment Progress Comparison

By now, all the theory for Assignment 5 (Whitted ray tracing + BVH) and Assignment 7 (path tracing) is in place: from today on, your renderer starts to be "physically correct."