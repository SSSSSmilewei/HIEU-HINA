# Lecture 13: Continuous-Time Modulation

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

In this lecture we begin the discussion of modulation. It is a central concept in communication systems and, as we will see in Lecture 15, also provides the basis for converting between continuous-time and discrete-time signals. In its most general sense, modulation means **using one signal to vary a parameter of another signal**. If a channel is particularly suited to transmission in a certain frequency range, the information to be transmitted is embedded in a carrier matched to the channel: the information modulates some parameter of the carrier. In sinusoidal frequency modulation the information modulates the carrier frequency; in sinusoidal amplitude modulation the carrier is a sinusoid at a frequency the channel can accommodate, and the information modulates the carrier's amplitude. Furthermore, when many different signals must be transmitted over the same channel, **frequency division multiplexing** is often used: each signal modulates a carrier of a different frequency so that in the composite signal the separate messages occupy non-overlapping frequency bands.

## The Modulation Property and Amplitude Modulation

The modulation property of the Fourier transform captures amplitude modulation directly — it interprets, in the frequency domain, the result of multiplying a carrier by a modulating signal. The modulation property tells us that the spectrum of a product of two signals is $\tfrac{1}{2\pi}$ times the convolution of their spectra. For amplitude modulation,

$$
y(t) = x(t)\,m(t)
\quad\longleftrightarrow\quad
Y(j\omega) = \frac{1}{2\pi}X(j\omega)*M(j\omega)
$$

When the carrier is a complex exponential or a sinusoid, the carrier spectrum is one or a pair of impulses, and the effect of the convolution is to **shift** the spectrum of the modulating signal to a center frequency equal to the carrier frequency. The complex exponential carrier is the most direct case:

$$
y(t) = x(t)\,e^{j\omega_c t}
\quad\longleftrightarrow\quad
Y(j\omega) = X\bigl(j(\omega-\omega_c)\bigr)
$$

A sinusoidal carrier is the sum of two complex exponentials, and its spectrum is a pair of impulses, so

$$
y(t) = x(t)\cos\omega_c t
\quad\longleftrightarrow\quad
Y(j\omega) = \frac{1}{2}\bigl[X\bigl(j(\omega-\omega_c)\bigr) + X\bigl(j(\omega+\omega_c)\bigr)\bigr]
$$

If $x(t)$ is bandlimited to $\omega_M$ with $\omega_c > \omega_M$, then $Y(j\omega)$ consists of two copies of $X$, centered at $\pm\omega_c$, each with upper and lower sidebands of width $\omega_M$, and the copies do not overlap. This "spectrum relocation" is the entire substance of amplitude modulation: the spectrum of the information is moved into the frequency range the channel handles well.

The complex exponential carrier has another elegant application: **implementing bandpass filtering with a fixed lowpass filter**. Multiply the signal by $e^{j\omega_0 t}$ to shift its spectrum to the vicinity of $\omega_0$, filter with a fixed ideal lowpass filter, then multiply by $e^{-j\omega_0 t}$ to shift it back. The whole arrangement is equivalent to a bandpass filter whose center frequency can be chosen arbitrarily — shifting the signal spectrum is much easier than shifting the filter's center frequency.

## Synchronous Demodulation

After modulation there must be demodulation, i.e., recovery of the original modulating signal. The complex exponential case is simplest: multiply once more by the conjugate exponential $e^{-j\omega_c t}$ and the spectrum returns to its original position. The sinusoidal case requires one extra step, a lowpass filter: multiply the received signal again by a sinusoid of the same frequency,

$$
w(t) = y(t)\cos\omega_c t = \frac{1}{2}x(t) + \frac{1}{2}x(t)\cos 2\omega_c t
$$

The first term is the desired signal; the second is centered at $2\omega_c$ and bandlimited to $\omega_M$. As long as the cutoff of the lowpass filter satisfies $\omega_M < \omega < 2\omega_c - \omega_M$, the second term is removed and only $\tfrac{1}{2}x(t)$ remains. This form of demodulation is called **synchronous demodulation**, because the demodulator must generate a sinusoid synchronized in frequency and phase with the modulator's carrier.

Synchronization is a real burden. If the demodulator carrier differs in phase by $\Delta\phi$ from the modulator carrier, then

$$
w(t) = \frac{1}{2}x(t)\cos\Delta\phi + \frac{1}{2}x(t)\cos(2\omega_c t + \Delta\phi)
$$

and the lowpass-filtered output is attenuated to $\tfrac{1}{2}x(t)\cos\Delta\phi$: a phase difference of $\pi/2$ produces zero output. If instead the demodulator carrier differs in frequency by $\Delta\omega$, the lowpass output is proportional to $x(t)\cos\Delta\omega\, t$ — the desired signal multiplied by a slow oscillation, equally unusable. Both frequency and phase synchronization must be engineered in practice.

## Asynchronous Demodulation

The way around the synchronization burden is **asynchronous demodulation**: at the transmitter, add a sufficiently large constant $A$ to the modulating signal, which is equivalent to injecting some carrier into the modulated output,

$$
y(t) = [A + x(t)]\cos\omega_c t, \qquad A + x(t) > 0
$$

The envelope of $y(t)$ is then exactly $A + x(t)$, so the receiver can recover $x(t)$ with simple envelope detection (rectification followed by lowpass filtering), and the demodulator is far less expensive. The price is that the carrier component is transmitted along with the signal, wasting transmitter power — an inherent inefficiency of the asynchronous scheme.

## Single Sideband and Frequency-Division Multiplexing

For a real signal $x(t)$, the two sidebands of $Y(j\omega)$ carry identical information, so double-sideband transmission wastes half the bandwidth. **Single-sideband (SSB)** modulation retains only one sideband after modulation by highpass (or bandpass) filtering, halving the bandwidth; the cost is a more demanding filter, and demodulation still requires synchronization.

Frequency division multiplexing (FDM) runs amplitude modulation "in parallel": $x_a(t)$, $x_b(t)$, $x_c(t)$ modulate carriers at staggered frequencies $\omega_{ca} < \omega_{cb} < \omega_{cc}$, and as long as adjacent carriers are separated by more than the sum of the two channel bandwidths, the spectra in the composite signal do not overlap. At the receiver, a bandpass filter first separates one channel (demultiplexing), which is then synchronously demodulated. This is how many stations share the classical AM broadcast band over one medium.

## Summary

- Modulation = using one signal to vary a parameter of a carrier; amplitude modulation moves the information spectrum to the vicinity of the carrier frequency.
- Modulation property $x(t)m(t) \leftrightarrow \tfrac{1}{2\pi}X*M$: multiplication in time corresponds to convolution in frequency; a sinusoidal carrier halves the spectrum and moves it to $\pm\omega_c$.
- Synchronous demodulation = multiply again by the same-frequency carrier + lowpass filter; a phase error attenuates the output by $\cos\Delta\phi$, a frequency error multiplies it by $\cos\Delta\omega\, t$.
- Asynchronous demodulation injects the carrier, $[A+x(t)]\cos\omega_c t$, and recovers the signal by envelope detection, at the cost of wasted transmitter power.
- Single sideband halves the bandwidth; frequency division multiplexing lets many signals share one channel.

Lecture 14 will "act out" these spectral relationships for you with a signal generator, an oscilloscope, and a spectrum analyzer.
