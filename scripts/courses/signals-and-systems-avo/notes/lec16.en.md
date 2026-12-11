# Lecture 16: Sampling

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

The sampling theorem, a rather direct consequence of the modulation theorem, is elegant in its simplicity: **a bandlimited time function can be exactly reconstructed from equally spaced samples, provided that the sampling rate is greater than twice the highest frequency present in the signal**. A similar result holds in discrete time. One of its most important consequences is a mechanism for representing a bandlimited continuous-time signal **exactly** by a sequence of samples — a discrete-time signal. The reconstruction procedure is to pass the impulse train of samples through an ideal lowpass filter.

## Impulse-Train Sampling

Sampling $x(t)$ with period $T$ means multiplying it by a periodic impulse train:

$$
p(t) = \sum_{n=-\infty}^{\infty}\delta(t - nT)
$$

The impulse train of samples is

$$
x_p(t) = x(t)\,p(t) = x(t)\sum_{n=-\infty}^{\infty}\delta(t-nT)
$$

By the modulation property (multiplying by an impulse train corresponds to convolving with the impulse train's spectrum), and using $P(j\omega) = \tfrac{2\pi}{T}\sum_k \delta(\omega - k\omega_s)$ with $\omega_s = \tfrac{2\pi}{T}$, we obtain

$$
X_p(j\omega) = \frac{1}{T}\sum_{k=-\infty}^{\infty} X\bigl(j(\omega - k\omega_s)\bigr)
$$

That is, **the spectrum of the sampled signal is the original spectrum replicated at every multiple of $\omega_s$, scaled by $1/T$**.

## The Sampling Theorem and Reconstruction

Let $x(t)$ be bandlimited: $X(j\omega) = 0$ for $|\omega| > \omega_M$. If

$$
\omega_s > 2\omega_M
$$

then adjacent replicas do not overlap. An ideal lowpass filter with gain $T$ and cutoff $\omega_M < \omega_c < \omega_s - \omega_M$ applied to $x_p(t)$ passes only the baseband replica, and $x(t)$ is reconstructed exactly. This is the **Nyquist criterion**: the sampling rate must exceed twice the highest frequency in the signal.

A key insight is that **the reconstruction filter always does its job**. Whether the condition above was violated on purpose or by accident in the sampling process, the lowpass filter always generates an output that is bandlimited to less than $\omega_s/2$ and that matches the given set of samples. If the original signal met the condition, the reconstruction equals the original; if not, we get **aliasing**.

## Aliasing

When $\omega_s \le 2\omega_M$, adjacent replicas overlap, and frequencies in the original signal above half the sampling frequency are reflected down to frequencies below half the sampling frequency — higher frequencies take on the alias of lower ones, which is where the name comes from. The loss is irrecoverable: once replicas add together, the contributions of different frequencies are glued into one another.

Aliasing is perhaps best understood with sinusoids. Given samples of a sinusoidal signal, many continuous-time sinusoids can be threaded through them: if all the samples are of equal height, they could correspond to a zero-frequency (DC) sinusoid — or to a sinusoid at any integer multiple of the sampling frequency. From the samples alone there is no way to tell. The reconstruction filter assumes the samples came from a frequency below $\omega_s/2$, so it outputs a constant — a sinusoid at the sampling frequency is aliased down to DC.

The demonstration in this lecture acts this out: sample the output of a sinusoidal oscillator and reconstruct with a lowpass filter; as the oscillator frequency increases from zero, the output frequency rises accordingly, until the oscillator reaches $\omega_s/2$; past that point, further increases in oscillator frequency make the output frequency fall. Also remember: under aliasing the reconstructed output is not equal to the original input, but **the samples of the reconstructed output always match the samples of the original signal** — all the loss hides between samples.

## Stroboscopy: Aliasing Put to Use

Aliasing is not necessarily undesirable. The segments filmed at MIT's Strobe Laboratory (Harold Edgerton) for this lecture are the classic example: the strobe's pulses of light act as the sampler, the human visual system performs the lowpass filtering, and motion too fast for the eye to follow is aliased down to slow motion — water drops appear to hover, fans seem to run backward. Stroboscopy is engineering that deliberately exploits aliasing. The same principle warns us in reverse: sampling a signal that contains components above $\omega_s/2$ (for instance, digitizing without an anti-aliasing filter) bakes the distortion in permanently — it cannot be removed afterwards.

## Summary

- Impulse-train sampling: $x_p(t) = x(t)\sum\delta(t-nT)$, with spectrum $\tfrac{1}{T}\sum_k X\bigl(j(\omega-k\omega_s)\bigr)$.
- Sampling theorem: with $\omega_s > 2\omega_M$, a bandlimited signal is reconstructed exactly from equally spaced samples (ideal lowpass filter, gain $T$).
- Violating the Nyquist rate → overlapping replicas → aliasing: high frequencies appear under low-frequency aliases, and the loss is irreversible.
- The reconstruction filter always outputs a signal bandlimited to $\omega_s/2$ that matches the samples; under aliasing the output differs from the original, yet the samples agree.
- Stroboscopy is the classic exploitation of aliasing; anti-aliasing filtering must happen before sampling.

Lecture 17 turns to interpolation as implemented in engineering practice (zero-order hold and friends) and to discrete-time processing of continuous-time signals.
