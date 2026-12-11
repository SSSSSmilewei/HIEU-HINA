# The Fundamental Theorem of Calculus

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Interpretation of the Fundamental Theorem

We'll talk about a proof of the fundamental theorem later; for now let's get a more intuitive interpretation of the theorem. We'll use the example of time and distance, rather than using area again.

Let $t$ be a time and $x(t)$ a position at time $t$. The rate of change of position with respect to time is $\dfrac{dx}{dt} = x'(t)$, and is also known as the speed $v(t)$. We have a function $x(t)$ and its derivative $v(t)$, so the fundamental theorem tells us that

$$
\int_a^b v(t)\,dt = x(b) - x(a).
$$

On the right hand side we have information about distance traveled from time $t = a$ to time $t = b$; this is what you would read on your odometer. The left hand side is what you would read on your speedometer during the trip. The fundamental theorem of calculus is telling us that **if we know how fast we're going at every stage of a trip, we can figure out how far we traveled.**

Let's go one step further with this interpretation to make a connection to Riemann sums. First imagine that you are extremely obsessive and while you're driving from time $a$ to time $b$ you check your speedometer every second. When you've read your speedometer in the $i$th second, you see that you're going at speed $v(t_i)$.

How far do you go in that second? You go this speed times the time interval $\Delta t$; in this case $\Delta t = 1$ second. The distance traveled in the $i$th second is

$$
v(t_i)\Delta t.
$$

Over the entire trip, you travel the sum of all these distances:

$$
\sum_{i=1}^n v(t_i)\Delta t,
$$

where $n$ is some ridiculous number of seconds. The value of that sum is very close to the distance traveled recorded on your odometer because your speed doesn't change much over the course of a second. In other words,

$$
\sum_{i=1}^n v(t_i)\Delta t \approx \int_a^b v(t)\,dt.
$$

The Riemann sum, on the left, is approximately how far you traveled. The integral, on the right, is exactly how far you traveled.

## Clip 2: The Fundamental Theorem and Negative Integrands

We said that the fundamental theorem would tell us the distance traveled if we knew the speed we were traveling at every instant. But if we make a round trip, the difference $x(b) - x(a)$ is 0. We'd like the fundamental theorem to notice whether our velocity was in the positive or negative direction and cancel the change in position when appropriate.

**Goal**: Extend integration to the case $f(x) < 0$.

Although we assumed that the graph of the function was above the $x$ axis when we originally described definite integrals, it turns out that we don't have to change our notation to accommodate functions with negative outputs.

**Example**: $\displaystyle\int_0^{2\pi} \sin x\,dx$

Let's try evaluating the “area under” two humps of the graph of the sine function.

> Figure 1: The graph of $\sin x$ for $0 < x < 2\pi$: the first half of the period lies above the $x$ axis, and the second half below.

$$
\int_0^{2\pi} \sin x\,dx = (-\cos x)\Big|_0^{2\pi} = -\cos(2\pi) - (-\cos 0) = -1 - (-1) = 0.
$$

If we're going to insist that the fundamental theorem of calculus must be true even when $f(x) < 0$, then the definite integral is not exactly the area between the curve and the $x$-axis. The definite integral does equal the area under the curve when the graph is above the $x$-axis, but when the graph is below the $x$-axis the value we get from the fundamental theorem is negative.

The true geometric interpretation of the definite integral is that it adds up the area above the $x$-axis (and below the graph of the function) and subtracts the area below the $x$-axis (above the graph of the function).

**Question**: Wouldn't you use the absolute value of the velocity?

**Answer**: You would use the absolute value of the velocity to compute the **total** distance traveled. Without the absolute value, the definite integral measures the **net** distance traveled (the displacement).

## Clip 3: Properties of Integrals

The symbol $\displaystyle\int$ originated as a stylized letter S; in French, they call integrals sums (sommes). We know from our discussion of Riemann sums that definite integrals are just limits of sums. Because of this, it's not surprising that:

1. The integral of a sum is the sum of the integrals:
   $$
   \int_a^b \bigl(f(x) + g(x)\bigr)\,dx = \int_a^b f(x)\,dx + \int_a^b g(x)\,dx.
   $$
2. We can factor out a constant multiple:
   $$
   \int_a^b cf(x)\,dx = c\int_a^b f(x)\,dx \qquad (c \text{ is constant})
   $$
   (don't try to factor out a non-constant function!)
3. We can combine definite integrals. If $a < b < c$ then:
   $$
   \int_a^b f(x)\,dx + \int_b^c f(x)\,dx = \int_a^c f(x)\,dx.
   $$
   > Figure 1: Combining the two areas under the curve (from $a$ to $b$ and from $b$ to $c$) into one (from $a$ to $c$).
4. $\displaystyle\int_a^a f(x)\,dx = 0$.
5. This statement gives us some freedom in choosing limits of integration and allows us to remove the condition that $a < b < c$ from property (3):
   $$
   \int_a^b f(x)\,dx = -\int_b^a f(x)\,dx.
   $$
   This makes sense; $F(b) - F(a) = -(F(a) - F(b))$.
6. (Estimation) If $f(x) \le g(x)$ and $a < b$, then:
   $$
   \int_a^b f(x)\,dx \le \int_a^b g(x)\,dx.
   $$
   In other words, if I'm going more slowly than you then you go further than I do.**Caution**: this only works if $a < b$.
7. (Change of variables, or “substitution”) In indefinite integrals, if $u = u(x)$ then $du = u'(x)\,dx$ and $\displaystyle\int g(u)\,du = \int g(u(x))u'(x)\,dx$。To adapt this to definite integrals we need to know what happens to our limits of integration; it turns out that the answer is very simple:
   $$
   \int_{u_1}^{u_2} g(u)\,du = \int_{x_1}^{x_2} g(u(x))u'(x)\,dx,
   $$
   where $u_1 = u(x_1)$ and $u_2 = u(x_2)$. This is true if $u$ is always increasing or always decreasing on $x_1 < x < x_2$; in other words, if $u'$ does not change sign. (If $u'$ does change sign you must break the integral into pieces; we'll see an example of this later.)
