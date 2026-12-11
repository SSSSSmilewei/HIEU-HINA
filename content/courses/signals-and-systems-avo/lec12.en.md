# Lecture 12: Filtering

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

In developing the Fourier transform we established a number of important properties, among them the convolution property and the modulation property. The convolution property forms the basis for the concept of filtering, which we explore in this lecture. Our objective is to provide some feeling for what filtering means and, in very simple terms, how it might be implemented. Beginning with the next lecture, the modulation property will carry us into modulation and sampling; filtering, as its most direct application, comes first.

For a linear time-invariant (LTI) system, the convolution property states that the Fourier transform of the output equals the Fourier transform of the input multiplied by the frequency response — the Fourier transform of the impulse response. **The frequency content of the output is therefore the frequency content of the input shaped by the frequency response.** This is the entire starting point of filtering.

## Frequency-Selective and Frequency-Shaping Filters

Depending on the goal, filtering falls into two classes. **Frequency-selective filters** attempt to exactly pass some bands of frequencies and exactly reject others; **frequency-shaping filters** more generally reshape the signal spectrum by multiplying it with some specified shaping function. Ideal lowpass, highpass, and bandpass filters are the canonical abstractions of frequency-selective filtering: the ideal lowpass has the frequency response

$$
H(j\omega) = u(\omega+\omega_c) - u(\omega-\omega_c)
$$

equal to 1 throughout the passband $|\omega| < \omega_c$ and 0 outside. Taking the inverse Fourier transform gives the impulse response

$$
h(t) = \frac{\omega_c}{\pi}\,\mathrm{sinc}\!\left(\frac{\omega_c t}{\pi}\right)
$$

a sinc function extending to $t \to \pm\infty$: it is nonzero for $t < 0$, so the ideal lowpass is **not causal** and cannot be physically implemented. Even if it were implementable, it might not be desirable in practice: the spectra to be kept and to be rejected often overlap only slightly, so an abrupt transition band buys nothing and still costs.

In contrast to selection, the differentiator is a frequency-shaping filter: $H(j\omega) = j\omega$, a gain that rises linearly with frequency, so the output spectrum is the input spectrum multiplied by $j\omega$. Ideal highpass and bandpass filters behave analogously (see the original PDF for the figures) and are equally unrealizable.

## Nonideal Frequency-Selective Filters

Practical frequency-selective filters consist of three regions: a **passband** (gain close to 1), a **stopband** (gain close to 0), and a **transition band** between the two; and because they are realized only approximately, a certain tolerance in gain is permitted in the passband and the stopband. Accepting this "less than ideal" behavior is precisely appropriate when the spectra to be retained and to be rejected overlap only mildly.

## A Continuous-Time Example: The RC Circuit

A very common approximation is the series RC circuit: with the output taken across the capacitor, the circuit attenuates high frequencies and approximates a lowpass; with the output across the resistor, it approximates a highpass. From the differential equation $RC\,\dfrac{dv_c}{dt} + v_c = v_s$, the frequency response from the input to the capacitor voltage is

$$
H_1(j\omega) = \frac{1}{1 + j\omega RC}
$$

while the frequency response from the input to the resistor voltage is

$$
H_2(j\omega) = \frac{j\omega RC}{1 + j\omega RC}
$$

The two share the same denominator but differ in the numerator: $H_1$ has its maximum gain at $\omega = 0$ and rolls off at 20 dB per decade as frequency increases; $H_2$ behaves in exactly the opposite way. Both have their cutoff at $\omega = 1/RC$ (where the gain drops to $1/\sqrt2$ of its maximum, the −3 dB point), which is exactly where the two asymptotes cross on the Bode plot.

## Discrete-Time Examples: Moving Averages and Recursive Filters

In discrete time there are likewise many simple, commonly used approximations. The classic one is the class of **moving average filters**: the impulse response has finite length, and the operation moves through the data, averaging adjacent values together:

$$
y[n] = \frac{1}{2N+1}\sum_{k=-N}^{N} x[n-k]
$$

This is very commonly used with stock market averages: the high-frequency day-to-day fluctuations are smoothed away, retaining the low-frequency behavior that represents long-time trends; cyclical behavior in the averages might instead be emphasized by a discrete-time filter with a bandpass characteristic.

In addition to moving averages, **recursive filters** are very often used as frequency-selective filters. Just as a simple RC circuit is a convenient approximation to a continuous-time lowpass or highpass, a first-order difference equation is a simple and convenient approximation to a discrete-time lowpass or highpass, for example

$$
y[n] - a\,y[n-1] = x[n]
$$

and its frequency response follows directly from the properties of the Fourier transform:

$$
H(e^{j\Omega}) = \frac{1}{1 - a\,e^{-j\Omega}}
$$

For $0 < a < 1$ it approximates a lowpass (gain $\tfrac{1}{1-a}$ at $\Omega = 0$, gain $\tfrac{1}{1+a}$ at $\Omega = \pi$), while for $-1 < a < 0$ it approximates a highpass, mirroring the behavior of the RC circuit.

This lecture offers only a quick glimpse into the extremely rich topic of filtering, with many detailed issues of design, implementation, and applications far beyond our scope. But the concept will reappear naturally throughout the lectures that follow — modulation, sampling, and reconstruction are all full of it.

## Summary

- The convolution property — multiply by the frequency response, $Y(j\omega) = H(j\omega)X(j\omega)$ — is the starting point of filtering.
- Ideal frequency-selective filters (lowpass/highpass/bandpass) are mathematically useful but physically unrealizable abstractions with noncausal impulse responses.
- Nonideal filters are described by passband, transition band, stopband, and gain tolerances; a gentle transition is often the more appropriate choice when spectra overlap only slightly.
- The RC circuit, the moving average, and the first-order difference equation are the most common lowpass/highpass approximations in continuous and discrete time.
- Smoothing stock market data and extracting long-term trends are typical applications of moving average filters.

From Lecture 13 on we turn to the modulation property, and with it to the world of communications and sampling.
