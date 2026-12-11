# Lecture 15: Discrete-Time Modulation

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

The modulation property is basically the same for discrete-time as for continuous-time signals. The principal difference is that for discrete-time signals the Fourier transform is a periodic function of frequency (period $2\pi$), so the convolution of the spectra resulting from multiplying the sequences is a **periodic convolution** rather than a linear convolution. A small step mathematically — but a noticeably different landscape of applications.

In continuous-time communication systems, modulation serves mainly to move signals into channels, and that application is inherently continuous-time. In many modern communication systems, however, signals pass through various stages and types of modulation as they move from one channel to another, and this conversion from one modulation system to another (transmodulation) is often best implemented digitally. In digital form the signals are discrete-time signals, and such systems rest on the modulation properties of discrete-time signals.

## The Discrete-Time Modulation Property

Let the modulated sequence be

$$
y[n] = x[n]\,c[n]
$$

Then by the modulation property,

$$
Y(e^{j\Omega}) = \frac{1}{2\pi}\int_{2\pi} C(e^{j\theta})\,X\bigl(e^{j(\Omega-\theta)}\bigr)\,d\theta
$$

where the integral is over any interval of length $2\pi$ — precisely a periodic convolution. With the complex exponential carrier $c[n] = e^{j\Omega_c n}$,

$$
y[n] = x[n]\,e^{j\Omega_c n}
\quad\longleftrightarrow\quad
Y(e^{j\Omega}) = X\bigl(e^{j(\Omega-\Omega_c)}\bigr)
$$

and with the sinusoidal carrier $c[n] = \cos\Omega_c n$,

$$
y[n] = x[n]\cos\Omega_c n
\quad\longleftrightarrow\quad
Y(e^{j\Omega}) = \frac{1}{2}\bigl[X\bigl(e^{j(\Omega-\Omega_c)}\bigr) + X\bigl(e^{j(\Omega+\Omega_c)}\bigr)\bigr]
$$

Formally identical to continuous time — but $X(e^{j\Omega})$ is $2\pi$-periodic: the copies centered at $\pm\Omega_c$ also wrap back around the edges of the period. If $x[n]$ is bandlimited to $\Omega_M$, avoiding aliasing within one period requires $\Omega_c > \Omega_M$ and $\pi - \Omega_c > \Omega_M$ — the carrier frequency can be neither too close to 0 nor too close to $\pi$. Synchronous demodulation, asynchronous demodulation, and single sideband all have discrete-time counterparts parallel to the continuous-time structures.

## Modulation for Variable-Center-Frequency Filtering

Discrete-time modulation is equally useful in the context of filtering, particularly when the goal is a filter with a **variable center frequency**: rather than tuning the filter, fix a lowpass filter and shift the signal spectrum by modulation. The most extreme and elegant example is multiplication by $(-1)^n$:

$$
x[n]\,(-1)^n
\quad\longleftrightarrow\quad
X\bigl(e^{j(\Omega-\pi)}\bigr)
$$

Multiplying by $(-1)^n$ shifts the spectrum by $\pi$: **high and low frequencies are interchanged**. So "multiply by $(-1)^n$ → lowpass filter → multiply by $(-1)^n$ again" implements a highpass filter. Together with general complex exponential modulation, one fixed lowpass filtering arrangement implements bandpass processing at any center frequency.

## Pulse Carriers and Time-Division Multiplexing

Another important class of carriers is **periodic pulse trains**: constant for some fraction of each period and zero for the remainder. Modulating with such a carrier extracts **time slices** of the modulating signal — only the values during the "on" part of the carrier survive. This immediately suggests a multiplexing scheme: the "off" intervals of the carrier can carry time slices from signals in other channels — this is **time-division multiplexing (TDM)**.

Somewhat amazingly, the original modulating signal can be recovered exactly after pulse-amplitude modulation (PAM), provided only that the fundamental frequency of the carrier pulse train is greater than twice the highest frequency in the modulating signal: an ideal lowpass filter applied to the PAM signal recovers it exactly. Furthermore, this reconstructability is independent of the duty cycle of the carrier — it holds no matter how narrow the "on" time of the pulse train is made.

If the "on" time of the continuous-time pulse train is made arbitrarily small with the amplitude increasing proportionately, the limit is an impulse train; in discrete time the counterpart is a periodic train of unit samples. Modulation with an impulse-train carrier is exactly **sampling**. This leads to one of the most important results of the course — the **sampling theorem**: a bandlimited signal can be exactly reconstructed from equally spaced samples, provided the fundamental frequency of the sampler (the impulse-train carrier) is greater than twice the highest frequency in the signal. Lecture 16 develops this grand bridge between continuous and discrete time.

## Summary

- The discrete-time modulation property parallels continuous time; the difference is that spectra convolve periodically with period $2\pi$, and shifted copies wrap around the edges of the period.
- $x[n]\cos\Omega_c n \leftrightarrow \tfrac{1}{2}[X(e^{j(\Omega-\Omega_c)}) + X(e^{j(\Omega+\Omega_c)})]$; no aliasing requires $\Omega_M < \min(\Omega_c,\ \pi-\Omega_c)$.
- Multiplying by $(-1)^n$ shifts the spectrum by $\pi$ and interchanges high and low frequencies; a fixed lowpass filter plus modulation realizes filtering at any center frequency.
- Pulse-train modulation takes time slices; TDM interleaves slices from different channels onto one channel.
- Reconstructability is independent of duty cycle; the impulse-train limit is sampling, the subject of Lecture 16.
