# Lecture 10: Discrete-Time Fourier Series

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

In this lecture and the next we parallel for discrete time the discussion of the preceding lectures for continuous time: we consider the representation of discrete-time signals through a decomposition as a linear combination of complex exponentials. For periodic signals this representation becomes the discrete-time Fourier series, and for aperiodic signals it becomes the discrete-time Fourier transform.

The motivation for representing discrete-time signals as a linear combination of complex exponentials is identical in continuous time and discrete time: complex exponentials are eigenfunctions of LTI systems, and consequently the effect of an LTI system on each of these basic signals is simply a (complex) amplitude change. With signals decomposed in this way, an LTI system is completely characterized by a spectrum of scale factors applied at each frequency.

## Only N Distinct Harmonic Complex Exponentials

As in continuous time, representing a discrete-time periodic signal through the Fourier series uses harmonically related complex exponentials whose fundamental frequencies are integer multiples of the fundamental frequency of the periodic sequence to be represented. However, as discussed in Lecture 2, an important distinction between continuous-time and discrete-time complex exponentials is that in discrete time they are unique only as the frequency variable spans a range of $2\pi$; beyond that we simply see the same complex exponentials repeated over and over. Consequently, when representing a periodic sequence with period $N$ as a linear combination of complex exponentials of the form $e^{jk\Omega_0 n}$ with $\Omega_0 = 2\pi/N$, there are only $N$ distinct complex exponentials available: $e^{jk\Omega_0 n}$ is periodic in $k$ with period $N$ (it is of course also periodic in $n$ with period $N$). This simplifies the analysis in many ways: the representation involves only $N$ Fourier series coefficients, so determining the coefficients corresponds to solving $N$ equations in $N$ unknowns; moreover, the resulting analysis equation is a summation very similar in form to the synthesis equation, suggesting a strong duality between the analysis and synthesis equations.

## The Synthesis and Analysis Equations

For a sequence $x[n]$ with period $N$, the synthesis and analysis equations are:

$$
x[n] = \sum_{k=\langle N \rangle} a_k\,e^{jk(2\pi/N)n}
$$

$$
a_k = \frac{1}{N}\sum_{n=\langle N \rangle} x[n]\,e^{-jk(2\pi/N)n}
$$

where $\langle N \rangle$ denotes any set of $N$ consecutive integers. Because the basic complex exponentials repeat periodically in frequency, two equivalent interpretations arise: there are only $N$ coefficients, or the coefficient sequence runs on indefinitely but repeats periodically. Partly to retain a duality between a periodic sequence and the sequence of its coefficients, it is typically preferable to think of the coefficients as a periodic sequence with the same period $N$ as $x[n]$. The analysis equation is verified exactly as in continuous time: multiply the synthesis equation by $e^{-jl(2\pi/N)n}$ and sum over one period; orthogonality leaves only the $k = l$ term.

## Example: The Envelope of the Coefficients

Consider a periodic sequence with period $N$ that equals $1$ for $|n| \le N_1$ within one period and $0$ elsewhere ($N_1 < |n| \le N/2$, with $N$ even). Substituting into the analysis equation:

$$
a_k = \frac{1}{N}\sum_{n=-N_1}^{N_1} e^{-jk(2\pi/N)n} = \frac{1}{N}\,\frac{\sin\!\big[(2N_1+1)\,\Omega_k/2\big]}{\sin(\Omega_k/2)}, \qquad \Omega_k = \frac{2\pi k}{N}
$$

that is, $N a_k$ is the envelope $\sin[(2N_1+1)\Omega/2]/\sin(\Omega/2)$ sampled at $\Omega = 2\pi k/N$. The envelope is determined by the sequence over one period and is independent of the value of $N$; as the period increases (with the nonzero content in the period fixed), the coefficients are samples of the same envelope with spacing $2\pi/N$, increasingly dense. The lecture illustrates this densification for $N=10$, $N=20$ and $N=40$, exactly parallel to the continuous-time picture of Lecture 8.

## Toward the Discrete-Time Fourier Transform

Following the continuous-time route for aperiodic sequences: construct a periodic sequence $\tilde{x}[n]$ that equals the aperiodic sequence $x[n]$ over one period (zero elsewhere within the period); as $N \to \infty$, $\tilde{x}[n] \to x[n]$. In the limit the synthesis summation passes to an integral while the analysis equation remains a summation, giving the discrete-time Fourier transform pair:

$$
x[n] = \frac{1}{2\pi}\int_{2\pi} X(e^{j\omega})\,e^{j\omega n}\,d\omega
$$

$$
X(e^{j\omega}) = \sum_{n=-\infty}^{\infty} x[n]\,e^{-j\omega n}
$$

Two differences from continuous time are important. First, the strong duality between analysis and synthesis — both summations in the DTFS — is lost here: the synthesis equation is an integral while the analysis equation is a summation. Second, $X(e^{j\omega})$ is always a periodic function of frequency (with period $2\pi$), so it is completely defined by its behavior over any $2\pi$ range, in contrast to the continuous-time Fourier transform, which extends over an infinite frequency range. If $x[n]$ is real-valued, then $X(e^{j\omega})$ is conjugate symmetric and specification over $0 \le \omega \le \pi$ suffices. Two basic pairs: a finite-length rectangular pulse $\leftrightarrow$ a periodically repeated sinc-type function; and $a^n u[n]$ with $0 < a < 1$ $\leftrightarrow \frac{1}{1 - ae^{-j\omega}}$.

## The Fourier Transform of Periodic Sequences

Parallel to continuous time, there are two conversion relations. First, the series coefficients of a periodic sequence equal the samples of the Fourier transform of one period, scaled by $1/N$. Second, the Fourier transform of a periodic sequence is defined as an impulse train in frequency: impulses at integer multiples of $\Omega_0 = 2\pi/N$ with areas $2\pi\,a_k$:

$$
X(e^{j\omega}) = 2\pi\sum_{k=-\infty}^{\infty} a_k\,\delta(\omega - k\Omega_0), \qquad \Omega_0 = \frac{2\pi}{N}
$$

With this, the discrete-time Fourier series and transform unify periodic and aperiodic sequences in a single framework; the next lecture develops the properties.

## Summary

- A period-$N$ sequence is represented using only $N$ distinct harmonic complex exponentials; the coefficient sequence is itself periodic with period $N$.
- DTFS: $x[n] = \sum_{k=\langle N\rangle} a_k e^{jk(2\pi/N)n}$, $a_k = \frac{1}{N}\sum_{n=\langle N\rangle} x[n] e^{-jk(2\pi/N)n}$; analysis and synthesis are both summations and dual to each other.
- The coefficients (times $N$) are samples of an envelope; increasing the period densifies the samples while the envelope is unchanged.
- DTFT: $X(e^{j\omega}) = \sum x[n]e^{-j\omega n}$ with synthesis $x[n] = \frac{1}{2\pi}\int_{2\pi}X e^{j\omega n}d\omega$; the transform is always $2\pi$-periodic.
- The DTFT of a periodic sequence is the impulse train $2\pi\sum_k a_k\delta(\omega - k\cdot 2\pi/N)$; coefficients equal one-period DTFT samples divided by $N$.

Lecture 11 discusses the properties of the discrete-time Fourier transform.
