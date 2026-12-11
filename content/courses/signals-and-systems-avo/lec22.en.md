# Lecture 22: The z-Transform

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

In Lecture 20 we developed the Laplace transform as a generalization of the continuous-time Fourier transform. In this lecture we introduce the corresponding generalization of the discrete-time Fourier transform. The resulting transform is referred to as the **z-transform**, and it is motivated in exactly the same way as was the Laplace transform. The discrete-time Fourier transform developed out of choosing complex exponentials as basic building blocks for signals because they are eigenfunctions of discrete-time LTI systems; a more general class of eigenfunctions consists of signals of the form $z^{n}$, where $z$ is a general complex number. A representation of discrete-time signals with these more general exponentials leads to the z-transform.

As with the Laplace transform and the continuous-time Fourier transform, a close relationship exists between the z-transform and the discrete-time Fourier transform: for $z = e^{j\omega}$, equivalently $|z| = 1$, the z-transform reduces to the Fourier transform; more generally, the z-transform can be viewed as the Fourier transform of an exponentially weighted sequence. Because of this exponential weighting, the z-transform may converge for a given sequence even if the Fourier transform does not, and consequently the z-transform offers the possibility of transform analysis for a broader class of signals and systems.

As with the Laplace transform, the z-transform of a signal has associated with it both an algebraic expression and a range of values of $z$, referred to as the region of convergence (ROC), for which this expression is valid. Two very different sequences can have z-transforms with identical algebraic expressions, differing only in the ROC. Consequently the ROC is an indispensable part of the specification of the z-transform.

## The z-Transform

Summing over all integers $n$, the defining expression is:

$$
X(z) = \sum_{n=-\infty}^{\infty} x[n]\,z^{-n}
$$

For an LTI system, $z^{n}$ is an eigenfunction: an input of $z^{n}$ produces the output $H(z)\,z^{n}$, where $H(z)$ is the complex gain of the eigenfunction as it passes through the system — the spectrum of eigenvalues for discrete-time LTI systems, just as $H(s)$ is for continuous time. Decomposing a signal as a linear combination of $z^{n}$ and applying the eigenfunction property to each term yields the expression above. Writing $z = r e^{j\omega}$, we recognize $X(z)$ as the Fourier transform of the sequence $r^{-n}x[n]$, which is where the phrase "Fourier transform of an exponentially weighted sequence" comes from.

## Poles, Zeros, and the z-Plane

Our principal interest in this and the following lectures is in signals whose z-transform is a ratio of polynomials in $z$ or in $z^{-1}$ (rational z-transforms). Transforms of this type are again conveniently described by the locations of the poles (roots of the denominator polynomial) and the zeros (roots of the numerator polynomial) in the complex plane. The complex plane associated with the z-transform is referred to as the **z-plane**; of particular significance in it is the circle of radius 1, concentric with the origin, referred to as the **unit circle**.

Since the unit circle corresponds to $|z| = 1$, it is the contour in the z-plane on which the z-transform reduces to the Fourier transform; in continuous time this role is played by the imaginary axis in the s-plane. The pole-zero pattern specifies the algebraic expression of the z-transform, but the ROC must be indicated separately — it cannot be read off from the pole-zero plot.

## Properties of the Region of Convergence

- The ROC contains no poles of the z-transform.
- The ROC consists of a ring in the z-plane centered about the origin.
- $x[n]$ is absolutely summable if and only if the ROC includes the unit circle — precisely the condition for the Fourier transform to exist.
- For a finite-duration sequence the ROC is the entire z-plane, with the possible exception of $z = 0$ or $z = \infty$.
- Right-sided sequences: if $|z| = r_{0}$ is in the ROC, then all values $|z| > r_{0}$ are in the ROC; for a rational X(z) the ROC lies outside the outermost pole.
- Left-sided sequences: if $|z| = r_{0}$ is in the ROC, then all values $0 < |z| < r_{0}$ are in the ROC; for a rational X(z) the ROC lies inside the innermost pole.
- Two-sided sequences: if $|z| = r_{1}$ is in the ROC, then the ROC is a ring that includes the circle $|z| = r_{1}$.

As an example, let $X(z) = \dfrac{z}{(z-\frac{1}{2})(z-2)}$, with poles at $z = \frac{1}{2}$ and $z = 2$. If $x[n]$ is right-sided, the ROC is $|z| > 2$; if it is left-sided, the ROC is $|z| < \frac{1}{2}$; if the ROC is $\frac{1}{2} < |z| < 2$, the sequence is two-sided, and since this ring contains the unit circle the Fourier transform exists. All three cases share the same algebraic expression — which is exactly why the ROC must be stated explicitly.

## Basic Transform Pairs and Partial Fractions

The most basic pair is the causal exponential sequence:

$$
a^{n}\,u[n] \ \longleftrightarrow\ \frac{1}{1-a z^{-1}}, \qquad |z| > |a|
$$

The left-sided sequence $-a^{n}u[-n-1]$ has exactly the same expression, with the ROC changed to $|z| < |a|$. The standard procedure for the inverse z-transform is to expand $X(z)$ in first-order partial fractions and then decide, term by term from the ROC, whether each contribution is right-sided or left-sided. A second-order underdamped system is characterized by a pair of complex-conjugate poles:

$$
H(z) = \frac{1}{1 - 2 r\cos\theta\, z^{-1} + r^{2} z^{-2}}
$$

Its two poles are located at $z = r e^{\pm j\theta}$. In the pole-zero plot, drawing vectors from the poles and zeros to the point $e^{j\omega}$ on the unit circle gives a geometric estimate of the magnitude of the frequency response: peaks occur where poles lie close to the unit circle, and dips occur near the zeros.

## Stability and the Unit Circle

For a system described by a linear constant-coefficient difference equation, applying the z-transform to both sides (using linearity, the time-shifting property, and the convolution property) turns the difference equation into an algebraic equation that can be solved for the system function $H(z)$. The correspondence between system properties and the ROC is:

- The system is stable if and only if the ROC of $H(z)$ includes the unit circle.
- Causality implies that $h[n]$ is right-sided, so the ROC lies outside the outermost pole.
- The system is both causal and stable if and only if all poles of $H(z)$ lie inside the unit circle.

## Summary

- The z-transform generalizes the discrete-time Fourier transform: $X(z)$ is the Fourier transform of $r^{-n}x[n]$, with $z = r e^{j\omega}$.
- A rational z-transform is characterized by its pole-zero plot together with its ROC; the same expression can correspond to different sequences.
- The ROCs of right-sided, left-sided, and two-sided sequences lie outside the outermost pole, inside the innermost pole, and in the ring between poles, respectively.
- An ROC that includes the unit circle is equivalent to the existence of the Fourier transform; for a causal system, stability is equivalent to all poles lying inside the unit circle.

Lecture 23 uses these tools to analyze systems described by difference equations and to discuss mapping continuous-time filters to discrete-time filters.
