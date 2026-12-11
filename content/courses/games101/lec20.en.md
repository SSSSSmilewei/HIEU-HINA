> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 'Introduction to Modern Computer Graphics' course (the complete official 22-lecture series on Bilibili and the official slides). It is not an official note and strives to correspond one-to-one with the course lectures; the English version is a machine-assisted translation, and in case of discrepancy the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; official videos and slides are available at the link in this entry. This page is for internal non-commercial study and exchange among teachers and students of this school only and may not be reproduced externally.

## The Physics of Color: Spectrum

**Spectral power distribution** (SPD): the intensity distribution of light at **each wavelength**—this is the complete physical picture of 'light'; it is a **one-dimensional continuous function**, not 'a string of RGB'. SPD is a **linear system**: when two beams of light are superimposed, their SPDs add wavelength by wavelength (this is the root of all phenomena in which 'light can be mixed').

The human eye cannot distinguish the complete shape of an SPD—**metamerism**: different spectra can appear as the same color to the human eye. This gives engineering enormous convenience: there is no need to reproduce the spectrum, only to **fool the eye**.

## The Human Eye and the Three Primary Colors

Three types of **cone cells** in the retina are sensitive to three different wavelength bands. Color perception = a combination of three response values. Since all color sensation reduces to three numbers, any color can be produced by **mixing three suitable lights** (negative components must be allowed):

**CIE RGB color matching experiment**: match monochromatic light with adjustable red, green, and blue lights to obtain **color matching functions** $r(\lambda), g(\lambda), b(\lambda)$—how much RGB is needed for monochromatic light of each wavelength (some wavelengths require subtracting light, resulting in negative values). The RGB of any SPD = the wavelength-by-wavelength weighted integral of the matching functions.

## CIE XYZ and the Chromaticity Diagram

Apply a (fixed) linear transformation to the matching functions to obtain the all-positive **CIE XYZ** space: $X = \int s(\lambda)\,x(\lambda)\,d\lambda$, etc. Then normalize: $x = \dfrac{X}{X+Y+Z}$, $y = \dfrac{Y}{X+Y+Z}$ ($Y$ is retained as luminance)—on the $(x, y)$ **chromaticity diagram**:

- The horseshoe-shaped boundary is the **locus of monochromatic light** (the colors of highest purity); the interior is mixed colors; the center is the white point.
- **Mixing two colors**: the line segment between two points on the diagram; any mixture of the two colors in any proportion lies on this line; three colors span a triangle—the **gamut**: the XYZ triangle can cover the entire visible-light gamut (because the matching functions are all positive), while an RGB display cannot (the triangle enclosed by the three color vertices is always smaller than the horseshoe).

Color is **perceptual** rather than purely physical: the same SPD looks different under different environments and adaptation states (color constancy: white paper still “feels” white under warm light). In color science, even “white” must be defined (white point, D65).

## Display and Gamma Correction

A **display** (sRGB) is yet another gamut-limited RGB space (about 35% gamut coverage).

**Gamma correction**: the human eye is more sensitive to dark regions (Weber–Fechner, perceived intensity is approximately logarithmic), and the voltage–luminance of early CRTs also happened to be a power law. Engineering convention:

1. Perform lighting calculations and blending in a physically linear space;
2. Apply **gamma encoding** $V_{\text{out}} = V_{\text{linear}}^{1/2.2}$ before storage and transmission (record dark regions with more precision, matching the human eye);
3. Apply the inverse transformation at the display end.

**Consequences of failing to do gamma correction when it should be done**: light attenuation compounds nonlinearly, and blending two halves comes out too dark—the classic error of “$0.5 + 0.5 \ne 0.75$”. **Color grading**, **HDR display** (wider gamut, higher brightness dynamic range), and **tone mapping** (compressing high dynamic range back into the range a display can represent; Reinhard, ACES curves) are the industrial epilogue of this lecture: only with physically correct rendering + perceptually correct display is the image pipeline complete.