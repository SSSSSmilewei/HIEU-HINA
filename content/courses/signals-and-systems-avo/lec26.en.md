# Lecture 26: Feedback Example: The Inverted Pendulum

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

In this lecture we analyze and demonstrate the use of feedback in a specific system, the inverted pendulum. The system consists of a cart that can be pulled forward or backward on a track, with an inverted pendulum mounted on it — a pendulum pivoted at its base with the weight at the top. With the cart stationary the pendulum is therefore unstable: even if balanced in unstable equilibrium, any external disturbance will cause the pendulum to fall.

To balance the pendulum, the cart can be moved forward or backward under the weighted rod, so the forces acting on the system are the cart acceleration and any external disturbances. In principle, if all the external disturbances are exactly specified (an unreasonable assumption) and the system dynamics are precisely understood, the cart acceleration can be specified so as to maintain the rod in a vertical position. A more reasonable approach, however, is to constantly measure the angle of the rod and choose the cart acceleration based on this measurement. This corresponds to a feedback system in which the measured angle is fed back through an appropriate choice of feedback dynamics to control the cart acceleration.

We carry out an analysis of the open-loop system and explore several possible choices for the feedback dynamics. Under the assumption that the angular displacement of the rod from perpendicular is kept small, the behavior of the inverted pendulum can be described by a second-order linear constant-coefficient differential equation, or equivalently by a system function with two real-axis poles, one in the left half of the s-plane and the other in the right half — the latter being the source of the system instability.

A first, more or less obvious choice for the feedback dynamics is to make the cart acceleration simply proportional to the measured angle (proportional feedback). The resulting system function again has two poles, whose positions depend on the feedback gain. Examination of the locus of these poles as a function of the gain (the root locus) shows that for negative gain the right half-plane pole moves even further into the right half-plane, so the instability becomes more severe. If the gain is positive and increases, the two poles move toward each other, meet at the origin, and then travel along the imaginary axis. A pole in the right half plane means that even a very small input (such as a small displacement of the rod) makes the rod angle grow exponentially; with the poles on the imaginary axis, any displacement results in an undamped oscillation. Consequently the system remains unstable for every value of the proportional feedback gain.

A second type of feedback corresponds to making the cart acceleration proportional to the derivative of the angular displacement, motivated by the possibility that the pendulum can perhaps be stabilized by accelerating the cart faster when the angular displacement increases faster. The root locus with derivative feedback demonstrates that for negative gain the system becomes increasingly unstable, while for positive gain the system becomes more stable but is never completely stabilized.

Finally, we consider a combination of proportional plus derivative feedback, and in this case, by appropriate choice of the two gain factors, the system can be stabilized. The demonstration accompanying this lecture shows, in addition to the stabilization itself, that feedback is able to compensate for external disturbances and for changes in the system dynamics.

## The System and Its Linearized Model

Let $L$ denote the rod length (a massless rod with the mass concentrated at the top), $\theta(t)$ the angular deflection from the vertical, $a(t)$ the cart acceleration, and $x(t)$ the angular acceleration due to external disturbances such as gusts of wind. The dynamics are

$$
L\,\frac{d^{2}\theta(t)}{dt^{2}} = g\sin\theta(t) - a(t)\cos\theta(t) + L\,x(t)
$$

For small angles, $\sin\theta \approx \theta$ and $\cos\theta \approx 1$, giving the linearized equation

$$
L\,\frac{d^{2}\theta(t)}{dt^{2}} - g\,\theta(t) = L\,x(t) - a(t)
$$

With the cart stationary ($a(t) = 0$) the open-loop system function is

$$
H(s) = \frac{1}{L\,s^{2} - g}
$$

Its two poles $s = \pm\sqrt{g/L}$ lie symmetrically on the real axis, one in each half-plane; the right half-plane pole says that any small disturbance grows exponentially. Free vertical equilibrium of the pendulum is unstable — exactly what the name "inverted pendulum" implies.

## Closing the Loop and the Root Locus

The feedback structure: $\theta(t)$ is measured and passed through feedback dynamics $G(s)$ to generate $a(t)$. The closed-loop characteristic equation is

$$
1 + G(s)\,H(s) = 0
$$

As the gain parameter varies continuously, the closed-loop poles trace out trajectories in the s-plane called the **root locus**, which answers at a glance the question of at which gains the system is stable.

## Proportional Feedback

Taking $a(t) = K_{1}\,\theta(t)$ (so $G(s) = K_{1}$), the closed-loop transfer function is

$$
\frac{\theta(s)}{X(s)} = \frac{1}{s^{2} - (g - K_{1})/L}
$$

with poles at $s = \pm\sqrt{(g-K_{1})/L}$. For $K_{1} < 0$ the right half-plane pole moves even farther right; for $0 < K_{1} < g$ the poles remain on the real axis and the right half-plane one persists; at $K_{1} = g$ the two poles merge at the origin; for $K_{1} > g$ the poles become purely imaginary, $\pm j\sqrt{(K_{1}-g)/L}$, and the impulse response is an undamped oscillation. The poles never enter the left half-plane: proportional feedback cannot stabilize the inverted pendulum for any $K_{1}$.

## Derivative Feedback

Taking $a(t) = K_{2}\,d\theta(t)/dt$ (so $G(s) = K_{2}s$) gives

$$
\frac{\theta(s)}{X(s)} = \frac{1}{s^{2} + s\,(K_{2}/L) - g/L}
$$

The product of the two poles equals $-g/L < 0$, so they are always a real pair on opposite sides of the imaginary axis: for $K_{2} > 0$ the right half-plane pole moves toward the origin — "more stable" — but never into the left half-plane, and $K_{2} < 0$ makes things worse. Derivative feedback alone is equally futile.

## Proportional Plus Derivative Feedback

Taking $a(t) = K_{1}\,\theta(t) + K_{2}\,\dot{\theta}(t)$ (so $G(s) = K_{1} + K_{2}s$) gives the closed-loop system

$$
\frac{\theta(s)}{X(s)} = \frac{1}{s^{2} + s\,(K_{2}/L) + (K_{1}-g)/L}
$$

Matching the denominator against the standard form $s^{2} + 2\zeta\omega_{n}s + \omega_{n}^{2}$ identifies the natural frequency and damping ratio: $\omega_{n}^{2} = (K_{1}-g)/L$ and $2\zeta\omega_{n} = K_{2}/L$. Whenever $K_{1} > g$ and $K_{2} > 0$, both poles lie in the left half-plane — the inverted pendulum is stabilized.

As a numerical example, take $g = 9.8\ \mathrm{m/s^{2}}$ and $L = 0.5\ \mathrm{m}$, and require a closed-loop damping ratio $\zeta = 1$ (critically damped) with natural frequency $\omega_{n} = 3\ \mathrm{rad/s}$:

$$
K_{1} = \omega_{n}^{2}L + g = 14.3\ \mathrm{m/s^{2}}, \qquad K_{2} = 2\zeta\omega_{n}L = 3\ \mathrm{m/s}
$$

## Summary

- The open-loop inverted pendulum has transfer function $1/(Ls^{2}-g)$ with real poles $\pm\sqrt{g/L}$; the right half-plane pole makes free equilibrium unstable.
- Closed-loop poles are the roots of $1 + G(s)H(s) = 0$; the root locus traced as the gain varies tells us when the loop is stable.
- Neither pure proportional nor pure derivative feedback can bring both poles into the left half-plane; proportional plus derivative feedback can.
- Matching the damping ratio and natural frequency fixes $K_{1} = \omega_{n}^{2}L + g$ and $K_{2} = 2\zeta\omega_{n}L$, settling the numerical design.
