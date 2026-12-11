# Lecture 25: Feedback

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

The tools we have developed throughout this set of lectures provide the basis for a thorough understanding and analysis of linear feedback systems. Feedback is a process that arises naturally in many practical situations, and it is important to understand how to analyze and control it. A familiar example is the public address system: the output from the audio speakers feeds back to the microphone, and if the feedback is too strong the system becomes unstable, producing the distortion everyone has heard. In many practical systems, linear feedback is purposely introduced to enhance or control some aspect of the system performance: it is often used in amplifier design, for example, to compensate for a variety of uncertainties in element characteristics such as frequency response; it is also commonly used to stabilize unstable systems, or in control systems in which certain disturbances and parameters cannot be accurately specified.

Consider controlling the flight of a rocket or positioning a telescope platform. In theory, if all of the system parameters and dynamics are completely understood, the positioning can be accomplished without feedback. The use of feedback, however, allows the positioning to be accomplished by adjusting to zero an error signal corresponding to the difference between the desired and the actual position, and the resulting control is significantly less sensitive to specific system parameters and disturbances than an open-loop system would be.

In many modern control systems it is common practice to use digital, and therefore discrete-time, control in the feedback loop — one very important application for discrete-time feedback systems. There are many other natural settings in which linear discrete-time feedback arises, such as population growth, in which certain factors tend to retard growth as the population size increases.

The basic tools for analyzing linear feedback systems are the Laplace transform in continuous time and the z-transform in discrete time. In both cases, the basic feedback equation describing the overall system function of a feedback system in terms of the system functions in the forward and feedback paths is the same. The conclusions drawn from this basic equation relating to stability, however, are different: stability of the overall continuous-time system requires the system poles to be in the left half of the s-plane, while stability of the overall discrete-time system requires that the poles be inside the unit circle.

As one illustration of the stability analysis of continuous-time linear feedback systems, we consider in this lecture the example of feedback in an audio system. One conclusion that we can readily draw from the feedback equation for this system is that for stability, the combined gain of the forward and feedback paths must be less than unity. In the next lecture, as a further illustration, we consider, analyze, and demonstrate in some detail the inverted pendulum.

## The Basic Feedback Equation

The canonical negative-feedback structure consists of a forward path $G(s)$ and a feedback path $F(s)$, with the feedback signal subtracted from the input. The overall system function follows easily:

$$
H(s) = \frac{G(s)}{1 + G(s)F(s)}
$$

The discrete-time structure is identical, with $s$ replaced by $z$:

$$
H(z) = \frac{G(z)}{1 + G(z)F(z)}
$$

The closed-loop poles are determined by the characteristic equation

$$
1 + G(s)F(s) = 0
$$

Simple as it is, virtually all feedback analysis starts here: stability, root loci, and gain margins all reduce to the question of where the closed-loop poles lie in the s-plane (or the z-plane).

## Typical Benefits of Negative Feedback

Properly designed negative feedback brings at least the following benefits:

- Desensitization to gain variations in the forward path: when the loop gain is much larger than 1, the closed-loop gain is approximately $1/F(s)$, depending only on the feedback path (often realized with precise components).
- Broadened bandwidth and improved frequency response: for a one-pole amplifier, feedback widens the bandwidth by a factor of about $1+GF$, at the price of the same reduction in dc gain.
- Suppression of nonlinear distortion and noise arising inside the forward path: the loop compresses them as well.
- Stabilization of an otherwise unstable system — the inverted pendulum of the next lecture is the canonical example.

## Stability Criteria

Reading stability from the basic feedback equation:

- Continuous time: the closed-loop system is stable only if all roots of $1 + G(s)F(s) = 0$ lie in the left half-plane.
- Discrete time: the closed-loop system is stable only if all roots of $1 + G(z)F(z) = 0$ lie inside the unit circle.

Note that open-loop stability and closed-loop stability are different questions: feedback can stabilize an unstable plant, and it can equally well destabilize a stable one — both the gain and the pole locations must be watched.

## Example: Audio Feedback in a Public Address System

The loop of a public address system runs microphone, amplifier and loudspeaker, acoustic path, and back to the microphone. Writing $G$ for the amplifier gain and $F(j\omega)$ for the acoustic feedback path, the loop is exactly the basic feedback structure above. The stability condition reads off immediately: the combined gain of the forward and feedback paths — the loop gain — must be less than unity. Once the loop gain reaches 1 at some frequency with the right phase, the system oscillates at that frequency, heard as the familiar howl. Moving a microphone too close to the loudspeaker starts the howl; turning the volume down stops it — a direct illustration of this criterion.

## Digital Control Loops and Natural Discrete Feedback

Modern control often places a digital controller in the loop: the error signal is sampled into a discrete-time sequence, the controller computes the control signal according to a difference equation, and a zero-order hold drives the continuous-time plant. The whole loop is then equivalent to a discrete-time feedback loop, analyzed with the z-transform and the same basic feedback equation. Population growth is another natural example of discrete feedback: the mechanism by which growth is retarded as the stock increases acts as negative feedback from the output back to the input.

## Summary

- The closed-loop system function of negative feedback is $H = G/(1+GF)$, and the closed-loop poles are the roots of $1 + GF = 0$.
- Stability is judged in the left half-plane for continuous time and inside the unit circle for discrete time — that is the whole difference between the two cases.
- Negative feedback buys desensitization to gain, wider bandwidth, and suppression of distortion and noise, and it can stabilize an unstable plant.
- The boundary condition for the howling of a public address system is a loop gain of 1.

Lecture 26 applies feedback to an unstable plant — the inverted pendulum — walking through modeling, feedback design, and root-locus stability analysis.
