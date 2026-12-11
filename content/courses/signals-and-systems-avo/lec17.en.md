# Lecture 17: Interpolation

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

In developing the sampling theorem in Lecture 16, we based the reconstruction procedure for recovering the original signal from its samples on the use of a lowpass filter. This follows naturally from the frequency-domain interpretation of sampling: impulse-train sampling replicates the spectrum at integer multiples of the sampling frequency, and the lowpass filter keeps the baseband copy. Viewed in the time domain, reconstruction is the convolution of the impulse train of samples with the impulse response of the lowpass filter. Convolving an impulse response with an impulse train can be viewed as a superposition of weighted, delayed impulse responses, with amplitudes and positions corresponding to the impulses in the train — and this superposition is precisely an interpolation process between the samples.

## Bandlimited Interpolation

When the reconstruction filter is an ideal lowpass filter, the interpolating function is a sinc function. This case is often referred to as **bandlimited interpolation**, because it interpolates between sample points by explicitly assuming that the original signal is bandlimited to less than half the sampling frequency. Let the cutoff of the ideal lowpass satisfy $\omega_m < \omega_c < \omega_s/2$ (with $\omega_s = 2\pi/T$ the sampling frequency) and let the passband gain be $T\omega_c/\pi$. The impulse response is then

$$
h(t)=\frac{T\omega_c}{\pi}\,\mathrm{sinc}\!\left(\frac{\omega_c t}{\pi}\right),
\qquad \mathrm{sinc}(x)=\frac{\sin(\pi x)}{\pi x}
$$

Convolving the impulse train of samples $x_p(t)=\sum_{n}x(nT)\,\delta(t-nT)$ with $h(t)$ yields the reconstructed signal

$$
x_r(t)=\sum_{n=-\infty}^{\infty}x(nT)\,\frac{T\omega_c}{\pi}\,\mathrm{sinc}\!\left(\frac{\omega_c(t-nT)}{\pi}\right)
$$

With $\omega_c=\omega_s/2=\pi/T$ the gain factor becomes 1: each sample is multiplied by a shifted sinc, the curve passes smoothly between samples, and at each sampling instant the reconstruction takes exactly the sample value. This is the sampling theorem of Lecture 16 made concrete in the time domain.

## Zero-Order Hold and First-Order Hold

In addition to bandlimited interpolation, a variety of other interpolation procedures are commonly used. One, referred to as a **zero-order hold** (ZOH), interpolates between sample points by holding each sample value until the next sampling instant, which generates a staircase-like approximation to the original signal. **Linear interpolation**, also commonly referred to as a **first-order hold** (FOH), corresponds to connecting the sample points by straight-line segments.

Both the zero-order hold and the first-order hold can be viewed in much the same way as ideal bandlimited interpolation. Specifically, the zero-order hold corresponds to convolving the impulse train of samples with a rectangular pulse of duration exactly equal to the sampling period $T$; the first-order hold corresponds to a reconstruction filter whose impulse response is a triangle of duration equal to twice the sampling period $2T$. In the frequency domain, then, the zero-order hold corresponds to processing the samples with an approximation to a lowpass filter whose frequency response is the Fourier transform of a rectangular pulse, and with the first-order hold the approximate lowpass frequency response is the Fourier transform of a triangle. The impulse response and frequency response of the zero-order hold are

$$
h_0(t)=u(t)-u(t-T),\qquad
H_0(j\omega)=\frac{2\sin(\omega T/2)}{\omega}\,e^{-j\omega T/2}
$$

$|H_0(j\omega)|$ is largest at $\omega=0$ and vanishes at integer multiples of $2\pi/T$, so it is indeed a crude lowpass — but far from the ideal rectangle, which is exactly where the jaggies of the staircase come from. The lecture demonstrations show this with spatially sampled images: the zero-order hold leaves visible blocky contours, while the first-order hold (linear interpolation) looks distinctly smoother; with an optical lowpass (defocusing) applied before sampling, the reconstruction improves further.

## From Continuous to Discrete Time: C/D Conversion

One important application of sampling is converting a continuous-time signal into a discrete-time signal represented by a sequence of sample values, which provides one basis for storing, coding, or transmitting continuous-time signals. It also opens the possibility of discrete-time processing of continuous-time signals: digital technologies, inherently oriented toward discrete-time signals and systems, are extremely flexible and often lend themselves to implementing more sophisticated algorithms than a continuous-time system might. Exploiting the sampling theorem, a continuous-time signal to be processed can be converted to a discrete-time signal, processed by a discrete-time system, and then converted back to a continuous-time signal.

To build insight into this chain, it is important to understand — in both the time domain and the frequency domain — the process of converting a continuous-time signal to a sequence of samples. This continuous-to-discrete-time conversion (abbreviated C/D) is conveniently thought of in two stages. The first represents sampling of the continuous-time signal with a periodic impulse train, generating an impulse train of samples; the second converts the impulse train to a discrete-time sequence essentially by relabeling — each impulse is represented by its area. After the first stage the impulses occur at multiples of the sampling period; after the second stage the sequence representing the impulse values is indexed on sample number, and the sample spacing has been normalized to unity. If a continuous-time signal were to be sampled and stored in computer memory, for example, it would first be sampled in time, the sample values converted through an analog-to-digital converter into digital numbers, and these numbers placed in memory: the resulting discrete-time sequence is the numbers in successive memory locations, and the independent variable indexing the sequence can in fact be thought of as the memory location number.

## Frequency-Domain View

The two-step process has a relatively straightforward frequency-domain interpretation. Assuming the continuous-time signal is bandlimited and the conditions of the sampling theorem are met, sampling replicates the spectrum at integer multiples of the sampling frequency. Converting the impulse train to a sequence corresponds in the time domain to a normalization of the time axis — in effect normalizing out the sampling period — and correspondingly, in the frequency domain the frequency axis is normalized with the sampling frequency scaled to the discrete-time frequency $2\pi$. Thus, as we naturally expect, the Fourier transform of the discrete-time sequence is periodic with period $2\pi$: the periodicity is a consequence of the basic sampling process, and the normalization of the period to $2\pi$ is a consequence of the inherent time normalization in converting the impulse train of samples to a discrete-time sequence.

## Summary

- Reconstruction = convolution of the sample impulse train with the reconstruction filter's impulse response, i.e., a superposition of weighted, delayed impulse responses; the ideal lowpass gives sinc interpolation (bandlimited interpolation), exact when the gain is $T\omega_c/\pi$ and the cutoff is $\omega_c=\omega_s/2$.
- The zero-order hold = convolution with a rectangular pulse of width $T$; the first-order hold = convolution with a triangular pulse of width $2T$; in the frequency domain both are crude approximations to an ideal lowpass.
- C/D conversion is two stages: impulse-train sampling plus relabeling (time normalization), which normalizes the sample spacing to 1.
- In the frequency domain the spectrum is replicated at multiples of the sampling frequency, the sampling frequency maps to the discrete-time frequency $2\pi$, and hence the DTFT is periodic with period $2\pi$.

Lecture 18 builds on this framework to analyze the complete chain of processing continuous-time signals with discrete-time systems.
