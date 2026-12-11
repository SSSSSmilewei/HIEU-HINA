# Lecture 20: The Laplace Transform

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

Since we first introduced Fourier analysis in Lecture 7, we have relied heavily on its properties in the analysis and representation of signals and linear, time-invariant systems. The Fourier transform was developed from the concept of representing signals as a linear combination of basic signals chosen to be eigenfunctions of LTI systems. With the eigenfunctions chosen to be the complex exponentials $e^{j\omega t}$, this representation led to the Fourier transform synthesis equation, and a given LTI system could then be represented by the spectrum of eigenvalues as a function of $\omega$ — that is, the change in amplitude that the system applies to each of the basic inputs $e^{j\omega t}$.

In this and the next several lectures we introduce a generalization of the Fourier transform, referred to as the **Laplace transform**. In addition to leading to a number of new insights, the use of the Laplace transform removes some of the restrictions encountered with the Fourier transform: the Laplace transform converges for a broader class of signals than does the Fourier transform.

## From $e^{j\omega t}$ to $e^{st}$

The general class of eigenfunctions for LTI systems consists of the complex exponentials $e^{st}$, where $s$ is a complex number. Using this more general class in place of $e^{j\omega t}$ leads to the representation of signals and systems in terms of the Laplace transform. The response of an LTI system to a complex exponential of the form $e^{st}$ is $H(s)e^{st}$; the change in amplitude, $H(s)$, is referred to as the **system function**. As developed in the lecture, $H(s)$ is the Laplace transform of the system impulse response:

$$
X(s)=\int_{-\infty}^{\infty}x(t)\,e^{-st}\,dt,\qquad s=\sigma+j\omega
$$

The Laplace transform and the Fourier transform are closely related in a number of ways. When $s$ is purely imaginary, i.e., when $s=j\omega$, the Laplace transform reduces to the Fourier transform. More generally, the Laplace transform can be viewed as the Fourier transform of a signal after an exponential weighting $e^{-\sigma t}$ has been applied. Because of this exponential weighting, the Laplace transform can converge for signals for which the Fourier transform does not; for example:

$$
e^{-at}u(t)\;\longleftrightarrow\;\frac{1}{s+a},\qquad \mathrm{Re}\{s\}>-a
$$

## The Region of Convergence (ROC)

The Laplace transform is a function of a general complex variable $s$, and for any given signal the integral defining it converges only for a range of values of $s$. This range is referred to as the **region of convergence** (ROC), and it plays an important role in specifying the Laplace transform associated with a given signal: two different signals can have Laplace transforms with identical algebraic expressions, differing only in the ROC — the range of values of $s$ for which the expression is valid. For instance, the same $\frac{1}{s+a}$ can also arise from a left-sided signal:

$$
-e^{-at}u(-t)\;\longleftrightarrow\;\frac{1}{s+a},\qquad \mathrm{Re}\{s\}<-a
$$

For the most part, the signals we deal with in this and subsequent lectures have Laplace transforms whose algebraic expression is a ratio of polynomials in $s$. The roots of the numerator polynomial are the **zeros** of the transform, and the roots of the denominator polynomial are the **poles**. It is typically convenient to represent the Laplace transform graphically in the complex $s$-plane, marking the locations of the poles with $\times$ and the zeros with $\circ$. With the exception of an overall scale factor, this pole-zero diagram specifies the algebraic expression; but the pole-zero plot alone is not enough — the ROC must be indicated as well.

## Properties of the ROC

- The ROC contains no poles; for rational transforms the poles always sit on the boundary of the ROC.
- The ROC consists of strips parallel to the $j\omega$-axis; for a finite-duration signal the ROC is the entire $s$-plane.
- The Fourier transform of $x(t)$ converges if and only if the ROC includes the $j\omega$-axis.
- Right-sided signal with rational transform: the ROC is to the right of the rightmost pole; left-sided: to the left of the leftmost pole.
- For a two-sided signal the ROC is a strip between its two boundaries.

With these properties, a small amount of auxiliary information about the time-domain signal — whether it is right-sided, left-sided, or two-sided — often permits identifying the region of convergence from the pole-zero pattern alone.

## An Inverse-Transform Example: The ROC Decides Everything

The inverse Laplace transform is determined by the algebraic expression together with the ROC. For rational transforms the standard procedure is a **partial fraction expansion**: split $X(s)$ into a sum of first-order terms and invert each by inspection. Whether each first-order term inverts to a right-sided or a left-sided exponential is decided by the ROC. For example,

$$
X(s)=\frac{1}{(s+1)(s+2)}=\frac{1}{s+1}-\frac{1}{s+2}
$$

has poles at $s=-1$ and $s=-2$, and the three possible ROCs correspond to three different signals:

$$
x(t)=
\begin{cases}
(e^{-t}-e^{-2t})\,u(t), & \mathrm{Re}\{s\}>-1\\[2pt]
-e^{-t}u(-t)+e^{-2t}u(t), & -2<\mathrm{Re}\{s\}<-1\\[2pt]
(-e^{-t}+e^{-2t})\,u(-t), & \mathrm{Re}\{s\}<-2
\end{cases}
$$

One algebraic expression, three ROCs, three completely different time functions; and in every case the poles lie exactly on the boundary of the ROC — a direct illustration of the ROC properties.

## Summary

- The Laplace transform $X(s)=\int x(t)e^{-st}dt$ generalizes the Fourier transform: it reduces to the FT at $s=j\omega$, and equals the FT of the exponentially weighted signal, hence it converges more broadly.
- $H(s)$ is the eigenvalue the LTI system applies to the eigenfunction $e^{st}$ (the system function); it is the Laplace transform of the impulse response.
- A Laplace transform = algebraic expression + ROC; the same expression with different ROCs corresponds to different signals (e.g., $e^{-at}u(t)$ vs. $-e^{-at}u(-t)$).
- For rational transforms read the pole-zero plot; right/left/two-sided information pins down the ROC; poles lie on the ROC boundary; the FT converges iff the ROC contains the $j\omega$-axis.

Lecture 21 applies the Laplace transform to systems described by linear constant-coefficient differential equations, focusing on first- and second-order systems.
