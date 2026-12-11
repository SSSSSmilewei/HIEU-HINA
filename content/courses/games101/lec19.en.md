> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 "Introduction to Modern Computer Graphics" course (the official full 22-lecture set on Bilibili and the official slides); it is not an official note and strives to correspond one-to-one with the course lectures; the English parallel text is a machine-assisted translation, and in case of discrepancy the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; see the link in this entry for the official videos and slides. This page is for internal non-commercial study and exchange use by teachers and students of this school only, and must not be reproduced externally.

## Imaging: Pinhole or Lens for a Camera

**Pinhole camera**: Pierce a small hole in a box; light travels in straight lines and forms an image on the bottom—you can take photos without a "lens", and perspective projection (Lecture 4) is exactly its mathematical model. Drawbacks: a small hole makes it too dark (little light enters), while a large hole makes it blurry (each point is imaged as a spot). You cannot have both "sharp" and "bright".

**Lens camera**: A convex lens **focuses** light emitted from the same point to a point on the image plane, so even a large aperture does not blur (objects on the focal plane). This course covers only the **thin lens** (thickness ignored) approximation.

**Focal length and field of view** (FOV):

$$\text{FOV} = 2\arctan\frac{h}{2f}$$

($h$ is the image plane height, $f$ is the focal length.) The longer the focal length, the narrower the field of view (telephoto "zooms in"); the shorter the focal length, the larger the field of view (wide-angle). The "equivalent 26 mm focal length" advertised for phones is just a way of stating it converted to the full-frame film format.

## Thin Lens Equation and Defocus Blur

Thin-lens imaging satisfies the **lens equation**:

$$\frac{1}{S'} = \frac{1}{S} + \frac{1}{f}, \qquad \frac{1}{b} = \frac{1}{z'} - \frac{1}{z}$$

(The relationship among object distance, image distance, and focal length.) If the image plane is not placed exactly at the “perfect focus” position, a **point** spreads into a **circle** on the film/sensor—the **circle of confusion** (CoC).

**Depth of field** (DoF): the range of object distances over which the CoC is small enough that the human eye cannot perceive it (below some tolerance), so everything appears “sharp.” Areas outside the focus are blurred. Camera parameters (aperture, focal length, focus distance) together determine the boundaries of the DoF.

**Aperture value F/N**: the aperture ratio $N = f/D$ of focal length $f$ divided by aperture diameter $D$ (f/2.0, f/2.8, f/4 … each stop by a factor of $\sqrt{2}$). **Large aperture (small N)**: more light enters, shallower depth of field (background blur); **small aperture**: less light enters, deeper depth of field.

**Shutter**: exposure time. **ISO sensitivity**: the sensitivity of the film/sensor (in digital, it is amplification gain, which also amplifies noise). Together, the three form the **exposure triangle**:

- Aperture ×2 (one stop larger) → light ×2;
- Shutter time ×2 → light ×2 (more motion blur);
-ISO ×2 → brightness ×2 (noise ×2).

High-speed photography (birds in flight, bullets) requires an extremely short shutter + large aperture + high ISO; “motion blur” is the result of object motion accumulating while the shutter is open, and renderers simulate it using time integration.

## Light Field: Another Dimension for Seeing the World

**Light field** (light field / lumigraph): the totality of light (radiance) at any point in space and along any direction—records the four-dimensional family of rays of “position + direction.” The **plenoptic function** is its limiting form (seven dimensions: position 3 + direction 2 + time 1 + wavelength 1; under steady-state monochromatic conditions it simplifies to 4 dimensions).

**Light field camera** (Lytro camera): a microlens array in front of the sensor also records “the directions of rays arriving at each pixel”—**shoot first, focus later**: after capture, choose any focal plane and then integrate. Cost: the pixel count is split among directional samples, resulting in low resolution.

**Light field sampling perspective**: the family of rays seen by a camera can be parameterized by “two parallel planes” $L(u, v, s, t)$—$(u,v)$ on the first plane, $(s,t)$ on the second plane. Changing the sampling method allows synthesizing a “virtual camera”: stereoscopic glasses, shoot first and focus later, and parallax synthesis are all tricks of light field sampling.