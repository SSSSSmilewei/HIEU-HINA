# Lecture 11: Discrete-Time Fourier Transform

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

The discrete-time Fourier transform has essentially the same properties as the continuous-time Fourier transform, and these properties play parallel roles in continuous time and discrete time. As with the continuous-time Fourier transform, the discrete-time Fourier transform is a complex-valued function whether or not the sequence is real-valued; furthermore, as stressed in Lecture 10, it is always a periodic function of $\omega$. If $x[n]$ is real, the transform is conjugate symmetric, so its real part and magnitude are even functions and its imaginary part and phase are odd functions; for real-valued sequences the transform need only be specified for positive frequencies. Whether or not the sequence is real, specification of the transform over a frequency range of $2\pi$ specifies it entirely.

## The Transform Pair and Basic Properties

The discrete-time Fourier transform pair and its basic properties are summarized below. Periodicity and symmetry for real sequences:

$$
X(e^{j\omega}) = X\big(e^{j(\omega + 2\pi)}\big), \qquad x[n]\ \text{real} \;\Rightarrow\; X(e^{-j\omega}) = X^{*}(e^{j\omega})
$$

Time shifting and linearity:

$$
x[n - n_0] \leftrightarrow e^{-j\omega n_0}\,X(e^{j\omega}), \qquad a\,x_1[n] + b\,x_2[n] \leftrightarrow a\,X_1(e^{j\omega}) + b\,X_2(e^{j\omega})
$$

The frequency-shifting property is $e^{j\omega_0 n}\,x[n] \leftrightarrow X(e^{j(\omega - \omega_0)})$. Parseval's relation is:

$$
\sum_{n=-\infty}^{\infty} |x[n]|^2 = \frac{1}{2\pi}\int_{2\pi} \big|X(e^{j\omega})\big|^2\,d\omega
$$

The time-shifting property together with the linearity property plays a key role in using the Fourier transform to determine the response of systems characterized by linear constant-coefficient difference equations.

## The Convolution Property and Filtering

The convolution property states that the Fourier transform of the convolution of two sequences is the product of their Fourier transforms. An LTI system is thus represented in the frequency domain by its frequency response, corresponding to the scale factors applied to the input transform at each frequency.

$$
y[n] = h[n] * x[n] \;\Rightarrow\; Y(e^{j\omega}) = H(e^{j\omega})\,X(e^{j\omega})
$$

The frequency response is the spectrum of eigenvalues: the Fourier transform decomposes a signal into a linear combination of complex exponentials, each an eigenfunction of an LTI system, and the system's action is to multiply each frequency component by $H(e^{j\omega})$. The concept of filtering for discrete-time signals is a direct consequence of the convolution property. The ideal lowpass filter has a constant frequency response in its passband and zero elsewhere; the first-order system $h_1[n] = (1/2)^n u[n]$ with $H_1(e^{j\omega}) = \frac{1}{1 - \frac{1}{2}e^{-j\omega}}$ is largest at $\omega = 0$ ($H_1(e^{j0}) = 2$) and decays toward high frequencies, a simple approximation to a lowpass filter.

## The Modulation Property: Lowpass Becomes Highpass

The modulation property in discrete time is very similar to that in continuous time; the principal analytical difference is that in discrete time the Fourier transform of a product of sequences is the periodic convolution of the individual transforms rather than the aperiodic convolution — the integral runs only over one $2\pi$ period:

$$
x_1[n]\,x_2[n] \leftrightarrow \frac{1}{2\pi}\int_{2\pi} X_1(e^{j\theta})\,X_2\big(e^{j(\omega - \theta)}\big)\,d\theta
$$

The modulation property is also very useful in communications: an increasing number of communication systems rely on discrete-time modulation techniques, and digital transmission often requires converting from one type of modulation to another (trans-modulation), whose efficient implementation relies on this property. Another elegant application is converting a lowpass filter into a highpass one: multiply the impulse response of the lowpass system by $(-1)^n = e^{j\pi n}$; by the frequency-shifting property the frequency response shifts by $\pi$ — the passband moves from around $\omega = 0$ to around $\omega = \pi$, turning lowpass into highpass. Thus, modulating the input by $(-1)^n$, filtering with the lowpass, and remodulating the output implements highpass filtering with a lowpass filter.

## Difference Equations and Frequency Response

Analyzing systems characterized by linear constant-coefficient difference equations with the Fourier transform is often more concise than time-domain recursion. Take the first-order system:

$$
y[n] - \frac{1}{2}\,y[n-1] = x[n]
$$

Taking the Fourier transform of both sides and using the time-shift property gives the frequency response, and inverse transforming gives the impulse response:

$$
H(e^{j\omega}) = \frac{1}{1 - \frac{1}{2}e^{-j\omega}}, \qquad h[n] = \left(\frac{1}{2}\right)^{n} u[n]
$$

## Four Representations and Duality

This lecture concludes the basic mathematics of Fourier series and Fourier transforms; the next several lectures turn to the concepts of filtering, modulation, and sampling. We conclude with a summary of the four Fourier representations developed over the past five lectures and their dualities. The continuous-time Fourier series represents a continuous periodic function by an aperiodic discrete sequence of coefficients — an inherent asymmetry and lack of duality between the two domains. The continuous-time Fourier transform has a strong duality between time and frequency: the transform of the transform returns the original signal, time-reversed. Discrete time is the opposite: the Fourier series represents a periodic sequence by a periodic sequence of coefficients, with strong duality; the discrete-time Fourier transform represents an aperiodic sequence by a continuous periodic function, and the duality is lost. In addition, a strong duality exists between the continuous-time Fourier series and the discrete-time Fourier transform — swapping the time and frequency variables of one yields the other.

## Summary

- The DTFT is always $2\pi$-periodic; for real sequences it is conjugate symmetric, so specification over $[0, \pi]$ determines it completely.
- Convolution ↔ multiplication gives the frequency response $Y = HX$; filtering is a direct consequence, with the ideal lowpass as the basic example.
- Modulation ↔ periodic convolution (over a $2\pi$ interval); multiplying by $(-1)^n$ shifts the frequency response by $\pi$, turning lowpass into highpass.
- Time shift plus linearity handles difference equations: $y[n] - \frac{1}{2}y[n-1] = x[n]$ yields $H(e^{j\omega}) = \frac{1}{1 - \frac{1}{2}e^{-j\omega}}$.
- Among the four representations: the DTFS has both domains periodic and discrete (strong duality); the DTFT has one domain discrete aperiodic and the other continuous periodic (no duality); the CTFS and the DTFT are duals of each other.

The next lectures turn to the concepts of filtering, modulation, and sampling.
