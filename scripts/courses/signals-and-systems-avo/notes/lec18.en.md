# Lecture 18: Discrete-Time Processing of Continuous-Time Signals

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

One very important application of the concept of sampling is its role in processing continuous-time signals using discrete-time systems. Specifically, the continuous-time signal — which either is assumed to be bandlimited or is forced to be bandlimited by first processing with an anti-aliasing filter — is sampled, and the samples are converted to a discrete-time representation. The discrete-time signal may, for example, represent values in successive locations in a digital memory. After being processed with a discrete-time system, the sequence is "desampled": a continuous-time signal is reconstructed, ideally through bandlimited interpolation, by converting the sequence to an impulse (or pulse) train followed by lowpass filtering. In our discussions of discrete-time signals and systems, we have made a point of indexing them on an integer variable without reference to a "sampling period," since discrete-time signals arise in a wide variety of ways besides periodic time sampling.

## Time Normalization and Frequency Normalization

In converting the impulse train of samples to a sequence of samples, we are in effect normalizing the time axis. In the previous lecture we discussed the effect of this in the Fourier domain, concluding that the discrete-time Fourier transform of the sequence of samples is basically the same as the continuous-time Fourier transform of the impulse train resulting after the sampler, with the exception that the frequency axis is normalized. The discrete-time sequence is processed by a discrete-time LTI system whose frequency response is likewise represented on a normalized frequency axis. Converting the filtered output sequence back to a continuous-time signal can be interpreted as "unnormalizing" the frequency axis, with the eventual conclusion that the overall system is equivalent to a continuous-time filter whose frequency response is basically the same as that of the discrete-time filter with a linear scaling of the frequency axis. With sampling period $T$, the spectrum of the sequence is

$$
X_d(e^{j\omega})=\frac{1}{T}\sum_{k=-\infty}^{\infty}X_c\!\left(j\Big(\frac{\omega}{T}-k\,\frac{2\pi}{T}\Big)\right)
$$

and, as long as the continuous-time input is bandlimited to $|\omega|\le\omega_s/2$ (with $\omega_s=2\pi/T$), the equivalent continuous-time filter is related to the discrete-time filter by

$$
H_{\mathrm{eff}}(j\omega)=H_d(e^{j\omega T}),\qquad |\omega|\le\frac{\omega_s}{2}
$$

Thus, for example, if the cutoff frequency of the discrete-time filter is one-tenth of $2\pi$, then the equivalent continuous-time filter will have a cutoff frequency that is one-tenth of the sampling frequency. Because of this dependence on the sampling frequency, with a fixed cutoff frequency for the discrete-time filter, the cutoff frequency of the equivalent continuous-time filter can be varied simply by varying the sampling frequency.

## In-Class Demonstration: Aliasing and Cutoff Frequency

A number of the points above are illustrated in this lecture through a demonstration. The system demonstrated samples a continuous-time signal, filters the resulting sequence with a lowpass filter with an approximate cutoff frequency that is one-tenth of $2\pi$, and then uses the output sequence to reconstruct a continuous-time signal using (approximately) bandlimited interpolation. The first part of the demonstration shows the impulse response of the system: the discrete-time filter is a finite impulse response (FIR) linear-phase filter, and the equivalent continuous-time impulse response is the envelope obtained by interpolating the discrete impulse response.

The second part illustrates the frequency response of the equivalent continuous-time filter by putting a sinusoidal signal at the input and observing the response both as a function of time and as a function of input frequency. It is important to note that the demonstrated system has no anti-aliasing filter. Consequently, as the input sinusoidal frequency increases past half the sampling frequency, aliasing results, and the input sequence to the discrete-time filter begins to decrease in frequency even though the frequency of the continuous-time signal is increasing. As the input sinusoid sweeps from zero to half the sampling frequency, the output moves through the passband into the stopband; as the input frequency increases further, the output is associated not with the input frequency but with the aliased frequency, so the output behaves as though the passband were repeating. There are two consistent interpretations of this periodicity in the frequency response: (1) it is a consequence of aliasing at the input, and (2) it is a consequence of the periodicity of the discrete-time filter. With either interpretation, had an anti-aliasing filter been present at the input, all frequencies above half the sampling frequency would have been rejected before the sampler, and this periodic repetition of the passband would not occur.

The third part illustrates the way in which the cutoff frequency of the overall continuous-time filter depends on the sampling frequency: since the equivalent cutoff frequency is one-tenth of the sampling frequency, as the sampling frequency increases or decreases, the equivalent cutoff frequency of the continuous-time filter scales accordingly.

## Summary

- The full chain = anti-aliasing + sampling + conversion to a sequence + discrete-time filtering + conversion to an impulse train + lowpass reconstruction; when the conditions hold, the whole is equivalent to a continuous-time filter.
- The frequency axis is linearly scaled by $\omega=\omega_d/T$: $H_{\mathrm{eff}}(j\omega)=H_d(e^{j\omega T})$ for $|\omega|\le\omega_s/2$.
- With the discrete-time cutoff fixed, changing the sampling frequency retunes the equivalent continuous-time cutoff — the principle behind the "software-tunable filter."
- Without an anti-aliasing filter, input components above $\omega_s/2$ fold back, and the equivalent frequency response repeats periodically; with one, they do not.

Lecture 19 moves the sampling idea inside discrete time, treating sampling, decimation, and interpolation of discrete-time signals.
