# Lecture 14: Demonstration of Amplitude Modulation

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

This lecture is a demonstration session: using a signal generator, an oscilloscope (for the time domain), and a spectrum analyzer (for the frequency domain), we act out the concepts and properties developed in the preceding lectures. The equipment sits in two halves: on the left, the signal generator and the oscilloscope showing time waveforms; on the right, the modulator and the Rockland Systems spectrum analyzer. The method at the heart of the demonstration is to watch the same signal in both domains at once and build the correspondence between them by eye.

## How the Spectrum Analyzer Works

This spectrum analyzer computes the spectrum digitally: the input first passes through an anti-aliasing lowpass filter, is then converted at interval $T$ into the sequence $x[n] = x_c(nT)$, a segment of $N$ samples is captured into digital memory, and a microprocessor computes the discrete-time Fourier transform of that segment:

$$
X[k] = \sum_{n=0}^{N-1} x[n]\,e^{-j2\pi kn/N}
$$

As the signal evolves in time, the instrument captures and processes successive segments, so the display shows **the Fourier transform of successive segments of the signal**. Whenever the signal's characteristics change, the spectrum responds at once: a sinusoidal input appears as a single narrow line at the sinusoid's frequency, and slowly changing that frequency slides the line across the display.

## What to Watch I: The Time Domain — the AM Envelope

The modulator used in the demonstration has an external input for the modulating signal and a choice of three carrier waveforms: sinusoidal, triangular, and square. Feeding a low-frequency sinusoid $x(t)$ into the modulator produces

$$
y(t) = [A + x(t)]\cos\omega_c t
$$

On the oscilloscope, $y(t)$ is a rapid oscillation whose **envelope** $A + x(t)$ follows the modulating signal — the most intuitive picture of amplitude modulation in the time domain. The percent modulation (modulation index) is defined as $K/A$, where $K$ is the maximum amplitude of $x(t)$; changing the amount of injected carrier is changing $A$:

- With large $A$ (undermodulation, $K/A < 1$): the envelope stays positive and its shape is exactly $A + x(t)$, with clean peaks and valleys;
- With $A = K$ (100% modulation): the envelope just touches zero;
- With $A < K$ (overmodulation, $K/A > 1$): the carrier reverses phase wherever the envelope crosses zero, and $A + x(t)$ is no longer the envelope — envelope detection would be distorted, which is exactly why practical systems avoid overmodulation.

## What to Watch II: The Frequency Domain — Spectrum Shifting

The same signal looks quite different on the spectrum analyzer. The spectrum of $[A + x(t)]\cos\omega_c t$ consists of a line at the carrier frequency $\omega_c$ (amplitude proportional to $A$) plus two sidebands centered at $\pm\omega_c$. With the single-tone modulating signal $x(t) = \cos\omega_m t$, exactly three lines appear on screen: $\omega_c - \omega_m$, $\omega_c$, and $\omega_c + \omega_m$, with amplitudes $K/2$, $A$, and $K/2$. **Injecting more carrier grows the carrier line while the sideband lines stay put**; raising the modulating frequency spreads the sideband pair apart. "Modulation = shifting the spectrum" turns from a formula into a visible fact.

Swapping in the square-wave or triangular carrier is immediately legible in the frequency domain: a square wave has only odd harmonics, so sideband structures appear near each odd multiple of $\omega_c$ with amplitudes decaying as $1/k$; a triangular wave's harmonics decay faster, as $1/k^2$. In the time domain, multiplying by a square wave slices the signal. Watching both displays together, every step in the waveform can be matched to a step in the spectrum.

## Time-Frequency Scaling, Again with the Glockenspiel

The demonstration also returns to the time- and frequency-scaling property: a recorded glockenspiel note played back at half speed sounds an octave lower. With the spectrum analyzer we can now see this directly: stretching the time axis by a factor of two compresses the spectral lines to half their frequencies. The scaling property is verified on-screen in both domains at once.

## Practical Notes

- Watch the oscilloscope and the spectrum analyzer together: before each adjustment (percent modulation, carrier frequency, carrier waveform, modulating-frequency sweep), predict what each domain should show, then check the two against each other.
- Start with simple waveforms from the signal generator (a single sinusoid) as the modulating signal — the spectrum is cleanest and easiest to explain; leave complicated signals for the end.
- The closing demonstration is an AM radio receiver: observe its modulated and demodulated waveforms and connect everything in this lecture to a real broadcast system.
- Sweep slowly: moving and spreading spectral lines need time to settle on the display.

## Summary

- The spectrum analyzer = segment → sample → DFT → display; it shows the spectra of successive segments of the signal.
- Time domain: an AM signal is a carrier oscillation with envelope $A + x(t)$; overmodulation distorts the envelope and breaks envelope detection.
- Frequency domain: a carrier line plus two sidebands; percent modulation changes only the relative heights of the carrier and sideband lines.
- The harmonic structure of square/triangular carriers (odd harmonics, $1/k$ or $1/k^2$ decay) is written directly on the spectrum.
- The methodology of this lecture is dual-domain viewing: time-domain and frequency-domain properties should confirm each other.
