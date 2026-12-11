# Lecture 7: Continuous-Time Fourier Series

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

In representing and analyzing linear, time-invariant systems, our basic approach has been to decompose the system inputs into a linear combination of basic signals and exploit the fact that the response of a linear system to a linear combination of inputs is the same linear combination of the individual responses. The convolution sum and convolution integral grew out of a particular choice for the basic signals in terms of which we carried out the decomposition, specifically delayed unit impulses. This choice has the advantage that for systems which are time-invariant in addition to being linear, once the response to an impulse at one time position is known, the response is known at all time positions.

In this lecture we begin the discussion of the representation of signals in terms of a different set of basic signals, complex exponentials with unity magnitude. For periodic signals, a decomposition in this form is referred to as the Fourier series, and for aperiodic signals it becomes the Fourier transform. In Lectures 20-22 this representation will be generalized to the Laplace transform for continuous time and the z-transform for discrete time.

## Complex Exponentials: Eigenfunctions of LTI Systems

Using complex exponentials as the basic building blocks for representing the inputs and outputs of LTI systems has a considerably different motivation than the use of impulses: complex exponentials are eigenfunctions of LTI systems; that is, the response of an LTI system to any complex exponential signal is simply that signal scaled by a complex factor. Consequently, if the input to an LTI system is represented as a linear combination of complex exponentials, the effect of the system can be described simply in terms of a weighting applied to each coefficient in that representation. This very important and elegant relationship leads to some extremely powerful concepts and results. The proof takes one step of the convolution integral: with input $x(t) = e^{j\omega t}$ and impulse response $h(t)$,

$$
y(t) = \int_{-\infty}^{\infty} h(\tau)\,e^{j\omega(t-\tau)}\,d\tau = e^{j\omega t}\int_{-\infty}^{\infty} h(\tau)\,e^{-j\omega\tau}\,d\tau = H(j\omega)\,e^{j\omega t}
$$

where the scale factor

$$
H(j\omega) = \int_{-\infty}^{\infty} h(\tau)\,e^{-j\omega\tau}\,d\tau
$$

is called the frequency response of the system: $e^{j\omega t}$ is the eigenfunction and $H(j\omega)$ the corresponding eigenvalue.

## The Synthesis and Analysis Equations

The continuous-time Fourier series expresses a periodic signal as a linear combination of harmonically related complex exponentials; alternatively, it can be expressed as a linear combination of sines and cosines or of sinusoids of different phase angles, but in these lectures we will use almost exclusively the complex exponential form. The equation describing the representation of a time function as a linear combination of complex exponentials is commonly referred to as the Fourier synthesis equation, and the equation specifying how the coefficients are determined from the time function is referred to as the Fourier series analysis equation:

$$
x(t) = \sum_{k=-\infty}^{\infty} a_k\,e^{jk\omega_0 t}, \qquad \omega_0 = \frac{2\pi}{T}
$$

$$
a_k = \frac{1}{T}\int_{0}^{T} x(t)\,e^{-jk\omega_0 t}\,dt
$$

To derive the analysis equation, multiply both sides of the synthesis equation by $e^{-jl\omega_0 t}$ and integrate over one period; by the orthogonality of harmonically related complex exponentials — the integrals of all terms with different $k$ vanish — only the $k = l$ term survives on the right-hand side, and solving yields $a_k$.

## Two Basic Examples

The simplest case is a single sinusoid. For $x(t) = A\cos(\omega_0 t)$, expand with Euler's relation:

$$
x(t) = \frac{A}{2}\,e^{j\omega_0 t} + \frac{A}{2}\,e^{-j\omega_0 t} \;\;\Rightarrow\;\; a_{1} = a_{-1} = \frac{A}{2}
$$

that is, $a_{\pm 1} = A/2$ with all other coefficients zero; for $x(t) = A\sin(\omega_0 t)$ instead, $a_{\pm 1} = \pm\frac{A}{2j}$.

The principal example of this lecture is the periodic square wave. Let $x(t)$ be even and take the values $\pm 1$: $+1$ for $|t| < T/4$ and $-1$ for $T/4 < |t| < T/2$. Substituting into the analysis equation yields

$$
a_0 = 0, \qquad a_k = \frac{2\sin(k\pi/2)}{k\pi} \quad (k \neq 0)
$$

Only odd harmonics appear (the numerator vanishes for even $k$), with magnitudes decaying as $1/k$ and alternating signs. The coefficients of an even signal are real, and the series can be rewritten in cosine-only form:

$$
x(t) = a_0 + \sum_{k=1}^{\infty} 2\,a_k\,\cos(k\omega_0 t)
$$

If instead the square wave is odd ($x(-t) = -x(t)$, e.g. $+1$ on $0 < t < T/2$ and $-1$ on $-T/2 < t < 0$), the coefficients are purely imaginary and the series is a sine series $x(t) = a_0 + \sum_{k=1}^{\infty} 2j\,a_k\,\sin(k\omega_0 t)$.

## Convergence

The fact that a square wave which is discontinuous can be "built" as a linear combination of sinusoids at harmonically related frequencies is somewhat astonishing. As we add terms in the Fourier series representation, we achieve an increasingly better approximation to the square wave; as the number of terms becomes infinite, the Fourier series converges to the square wave at every value of $t$ except at the discontinuities. For this example and more generally for periodic signals that are square-integrable, the error $e_N(t) = x(t) - x_N(t)$ (where $x_N(t)$ is the partial sum with $2N+1$ terms) has zero energy in the limit:

$$
\int_{T} |x(t)|^2\,dt < \infty \;\;\Rightarrow\;\; \lim_{N \to \infty} \int_{T} |e_N(t)|^2\,dt = 0
$$

The stronger Dirichlet conditions require the signal to be absolutely integrable over one period and "well behaved"; then $e_N(t) \to 0$ as $N \to \infty$, except at the discontinuities. In the lecture these convergence issues are touched on with the objective of developing insight into the behavior of the Fourier series rather than a formal mathematical treatment.

## Toward Aperiodic Signals

The Fourier series for periodic signals also provides the key to representing aperiodic signals through a linear combination of complex exponentials. The idea is very clever: view the aperiodic signal $x(t)$ as one period of a periodic signal $\tilde{x}(t)$, and then let the period $T_0$ increase. As $T_0 \to \infty$, $\tilde{x}(t) \to x(t)$, and the Fourier series becomes in the limit the Fourier integral, or Fourier transform — the subject of the next lecture.

## Summary

- Complex exponentials are eigenfunctions of LTI systems: $e^{j\omega t}$ in, $H(j\omega)e^{j\omega t}$ out, where $H(j\omega)$ is the Fourier transform of the impulse response.
- A periodic signal can be expanded as a sum of harmonically related complex exponentials; the coefficients are given by the analysis integral over one period.
- A cosine has coefficients $a_{\pm 1} = A/2$; an even square wave has only odd harmonics with $a_k = 2\sin(k\pi/2)/(k\pi)$ and alternating signs.
- Square integrability guarantees that the error energy of the partial sums vanishes; under the Dirichlet conditions the convergence is pointwise except at discontinuities.
- Letting the period go to infinity passes the Fourier series into the Fourier transform.

Lecture 8 extends this representation to aperiodic signals and obtains the continuous-time Fourier transform.
