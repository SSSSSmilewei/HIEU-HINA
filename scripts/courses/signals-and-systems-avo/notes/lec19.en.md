# Lecture 19: Discrete-Time Sampling

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

In the previous lectures we discussed sampling of continuous-time signals. In this lecture we address the parallel topic of discrete-time sampling, which has a number of important applications. The basic concept is similar to continuous-time sampling: we multiply a discrete-time sequence by a periodic impulse train, retaining every $N$th sample and setting the remaining ones to zero (with $N$ the period of the sampling impulse train). The consequences in the frequency domain, and the constraints on the bandwidth of the original sequence such that it can be recovered from its samples, parallel those for continuous time. Under the constraints of the sampling theorem, exact interpolation can again be implemented with an ideal lowpass filter.

## Discrete-Time Sampling and Reconstruction

Let the impulse train be $p[n]=\sum_{k}\delta[n-kN]$, so that the sampled sequence is $x_p[n]=x[n]p[n]$. Exactly as in continuous time, the frequency-domain effect is periodic replication together with an amplitude rescaling:

$$
X_p(e^{j\omega})=\frac{1}{N}\sum_{k=0}^{N-1}X\big(e^{j(\omega-2\pi k/N)}\big)
$$

That is, the original spectrum is replicated at spacing $2\pi/N$ and scaled by $1/N$. Provided the original sequence is bandlimited, $X(e^{j\omega})=0$ for $|\omega|>\Omega_M$ with $\Omega_M<\pi/N$, the replicas do not overlap, and the following ideal lowpass recovers the sequence exactly:

$$
H(e^{j\omega})=
\begin{cases}
N, & |\omega|<\pi/N\\[2pt]
0, & \pi/N<|\omega|\le\pi
\end{cases}
$$

The gain $N$ exactly compensates the $1/N$ scaling; in the time domain this is bandlimited interpolation — each retained sample is multiplied by a shifted sinc that fills in the original values between samples.

## Decimation and Interpolation

Closely associated with, but not identical to, discrete-time sampling is **decimation** or **downsampling**. After sampling a sequence with an impulse train, the result is nonzero only at multiples of the sampling period, and since the zero values can always be reinserted, in practice there is often no reason to retain them. Decimation generates a new sequence by selecting every $N$th sample of the original — in effect a time compression. It can be thought of as a two-step process: periodic sampling followed by discarding the zero values between the samples. It is called downsampling because, if the original sequence resulted from time-sampling a continuous-time signal, the decimated sequence is exactly what would have been obtained had a lower sampling rate been used originally. A typical context: a continuous-time signal is sampled at or near the Nyquist rate, further bandlimited by a discrete-time system, and only then decimated.

The spectrum of a sequence decimated by a factor $M$ (that is, $x_d[n]=x[nM]$) is

$$
X_d(e^{j\omega})=\frac{1}{M}\sum_{k=0}^{M-1}X\big(e^{j(\omega-2\pi k)/M}\big)
$$

with the replicas spread over the $2\pi$-periodic axis. If the original sequence is bandlimited to $\pi/M$ there is no aliasing; otherwise the sequence must **first be lowpass-filtered to $\pi/M$ and only then decimated** — the anti-aliasing lowpass in cascade with decimation is exactly the "C/D + discrete-time lowpass + rate reduction" scenario of the previous lecture.

The reverse of downsampling is **upsampling**: recovering the original sequence from the decimated one, again best thought of in two stages. The first converts the decimated sequence back to a sampled sequence by reinserting $(L-1)$ zero values between the sample points; the second is interpolation with a lowpass filter. The spectrum of the zero-inserted sequence $x_u[n]$ (where $x_u[n]=x_d[n/L]$ for $n$ a multiple of $L$) is a compressed repetition of the original:

$$
X_u(e^{j\omega})=X_d(e^{j\omega L})
$$

That is, copies of $X_d$ are squeezed into $[-\pi,\pi]$ at spacing $2\pi/L$. An ideal lowpass with gain $L$ and cutoff $\pi/L$ then extracts the baseband copy and restores the scaling, completing the exact interpolation. Downsampling and upsampling together provide sampling-rate conversion: reducing the data rate after additional bandlimiting on the one hand, and converting a sequence from one sampling rate to another to make otherwise incompatible systems compatible on the other — for example, converting between digital audio systems that use different sampling rates.

## Sampling in the Frequency Domain

This lecture also briefly discusses **frequency-domain sampling**, which typically arises when we would like to measure or explicitly evaluate the Fourier transform numerically. The Fourier transform is a function of a continuous frequency variable for both continuous and discrete time, yet the measurement or calculation can only be made at a set of sample frequencies. Because of the duality between the time and frequency domains for continuous time, the issues, analysis, and concepts related to frequency-domain sampling are exactly dual to those of time-domain sampling: for example, the Fourier transform can be exactly recovered from equally spaced samples in the frequency domain provided the time-domain signal is **timelimited** (the dual of bandlimited). If $x(t)$ is nonzero only on $[-T,T]$ and $X(j\omega)$ is sampled at spacing $\omega_s$, the recovery condition is

$$
\omega_s\le\frac{\pi}{T}
$$

Basically the same result holds in discrete time: the Fourier transform of a timelimited sequence can be exactly represented by, and recovered from, equally spaced samples provided the frequency sample spacing is sufficiently small in relation to the time duration of the signal. This is the seed of numerical spectrum computation and of the discrete Fourier transform (DFT) introduced later in the course.

## Summary

- Discrete-time sampling = multiplying the sequence by a periodic impulse train; the spectrum is replicated at spacing $2\pi/N$ and scaled by $1/N$; when $\Omega_M<\pi/N$, an ideal lowpass with gain $N$ and cutoff $\pi/N$ reconstructs exactly.
- Decimation = keeping every $M$th sample; the spectrum is $X_d(e^{j\omega})=\frac{1}{M}\sum_k X(e^{j(\omega-2\pi k)/M})$; lowpass to $\pi/M$ before decimating to avoid aliasing.
- Upsampling = zero insertion (the spectrum compresses to $X_d(e^{j\omega L})$) followed by an ideal lowpass with gain $L$ and cutoff $\pi/L$.
- Frequency-domain sampling is dual to time-domain sampling: a timelimited $x(t)$ supported on $[-T,T]$ requires $\omega_s\le\pi/T$.

Lecture 20 leaves the sampling theme and introduces the central tool of continuous-time transform-domain analysis: the Laplace transform.
