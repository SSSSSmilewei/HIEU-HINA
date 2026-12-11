# Lecture 1: Introduction

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

This first lecture broadly introduces the scope and direction of the course. We are concerned with signals and with systems that process signals. Signals can be categorized as either **continuous-time signals**, for which the independent variable is a continuous variable, or **discrete-time signals**, for which the independent variable is an integer. Examples of continuous-time signals include the sound pressure at a microphone as a function of time — a one-dimensional signal — and image brightness as a function of two spatial variables — a two-dimensional signal. Common examples of discrete-time signals are economic time series, such as the daily or weekly stock market index, and antenna arrays. While these examples include both one- and two-dimensional signals, our detailed discussions in this course focus only on one-dimensional signals; many of the general concepts and results, however, will be illustrated with two-dimensional signals, specifically images.

There are some very strong similarities and also some very important differences between discrete-time and continuous-time signals and systems. Discussing both classes together provides an opportunity to share intuition and to use both the similarities and the differences as a further emphasis of important concepts. Furthermore, as we will see as the course proceeds, current technology provides an important mechanism — through the concept of sampling — for converting between continuous-time and discrete-time signals. It is often very advantageous to process continuous-time signals by first converting them to discrete time.

For the most part, our discussion of systems is restricted to a specific class, namely **linear, time-invariant (LTI) systems**. Extremely powerful tools and techniques exist for both analysis and design of this class. In particular, we develop signal and system representations in both the **time domain** and the **frequency domain**; the two representations are tied together through the **Fourier transform**, which we discuss and exploit in considerable detail.

As emphasized in this lecture, it is extremely important to use both the course text and the video course manual in conjunction with watching the lectures. The material presented is very closely tied to the text, and the recommended and optional problems in the manual have been carefully chosen to emphasize and amplify important issues raised in the associated lecture. Do the suggested reading and recommended problems before proceeding to the next lecture.

## Signals and Systems: What This Course Studies

A **signal** is a quantity that varies with an independent variable and carries information; the variable is usually time but can also be spatial coordinates. A **system** is anything that responds to an input signal by producing an output signal — a physical device such as a circuit or a filter, or an algorithm such as a digital filtering program. Abstracted as a block diagram, it is a transformation from one signal in to one signal out:

$$
x(t) \;\longrightarrow\; \mathcal{S} \;\longrightarrow\; y(t)
$$

The independent variable of a continuous-time signal ranges over the reals and the signal is written $x(t)$; a discrete-time signal is indexed by integers and written $x[n]$. The square brackets are not just typography — they remind you that $n$ takes only integer values, and $x[1.5]$ is meaningless.

$$
x(t),\ t \in \mathbb{R} \qquad\qquad x[n],\ n \in \mathbb{Z}
$$

The same signal-and-system language covers a huge range of applications — circuits, communications, control, speech, imaging, biomedical engineering. This course treats only one-dimensional signals in detail, but the methods carry over to higher dimensions directly.

## Two Classes of Signals, One Storyline

The course is organized as a parallel development: nearly every concept is first built for continuous time and then repeated for discrete time, or the other way around. The similarities let us share intuition — what holds on one side usually carries to the other; the differences warn us not to blur the two classes. As we will see in Lecture 2, for example, discrete-time sinusoids are not always periodic — completely unlike the continuous-time case.

Sampling is the bridge between the two classes: reading a continuous-time signal at integer times yields a discrete-time signal. Under certain conditions the discrete-time signal represents the original **completely** — this is the sampling theorem, developed in the second half of the course, and the theoretical foundation for processing analog signals with digital hardware.

## Time Domain, Frequency Domain, and the Fourier Transform

For LTI systems the course develops two representations: the **time domain** (signals as waveforms, systems characterized by convolution) and the **frequency domain** (signals decomposed into sinusoidal components, systems described by the gain and phase shift applied to each frequency). The Fourier transform converts between the two, and each has its own advantages:

$$
\text{time domain} \;\; \overset{\text{Fourier transform}}{\longleftrightarrow} \;\; \text{frequency domain}
$$

Why restrict attention to linear, time-invariant systems? First, a great many engineering systems are LTI, or well approximated as such within a given operating range. More importantly, the two properties of linearity and time invariance alone are enough to develop an entire toolbox: convolution, Fourier analysis, filtering, sampling, feedback. For nonlinear or time-varying systems there is no comparable toolbox of universal power.

## How to Get the Most Out of This Course

Every component of this course — the videos, these notes, the text, the manual problems — is part of the content design; skipping any piece is a loss:

- Read the notes around each video, and keep the notation in sight: $x(t)$, $x[n]$, $u(t)$, $\delta(t)$, $\omega_0$ recur throughout the course.
- After each lecture do the **recommended problems** in the video course manual; the optional problems, chosen to amplify the same points, are for when you have time.
- For conceptual questions, sketch waveforms and tables by hand first; verify numerical work with Python.
- Read the Chinese and English pages side by side, and keep the English terms as the reference vocabulary.

## Summary

- A signal is an information-carrying quantity varying over an independent variable; a system is a rule or device transforming an input signal into an output signal.
- Continuous time ($x(t)$, real $t$) and discrete time ($x[n]$, integer $n$) develop in parallel: share intuition where they agree, be careful where they differ.
- Sampling bridges the two classes and is the theoretical foundation of digital processing of analog signals.
- The storyline: LTI systems, represented in both the time and frequency domains, tied together by the Fourier transform.
- The learning loop is video → notes → text → recommended problems; don't skip a link.

Lecture 2 starts the technical development with the two most important families of basic signals: sinusoids and exponentials.
