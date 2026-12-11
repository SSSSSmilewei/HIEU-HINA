# Problem Set 4: Optimization, Related Rates and Newton's Method

> This page contains the problems assigned for this problem set of MIT OpenCourseWare 18.01SC, from the 18.01 Exercises by David Jerison and Arthur Mattuck, together with the official solutions; the Chinese translation below is ours. Problem numbers follow the original booklet so you can check against the PDFs linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Do a section on your own before unfolding the solutions.

This problem set covers Part B of Unit 2 (Sessions 29–33).

## 2C. Max-min Problems

**2C-1** From a 12 × 12 inch piece of cardboard, four equal squares are cut out, one from each corner, and the sides are folded up to form an open box. What size squares should be cut out to maximize the volume of the box?

<details>
<summary>Solution</summary>

Let $x$ be the side of the squares cut out. The base of the box then has side $12 - 2x$ and the height is $x$, so the volume is $V = x(12 - 2x)^2$.

The volume is 0 at the endpoints $x = 0$ and $x = 6$, so the maximum must be attained at a critical point in between.

$$
V' = (12 - 2x)^2 + x \cdot 2(12 - 2x)(-2) = (12 - 2x)(12 - 2x - 4x) = (12 - 2x)(12 - 6x).
$$

So $V' = 0$ at $x = 6$ or $x = 2$. Again, the volume is 0 at the endpoints $x = 0$ and $x = 6$, so the maximum is attained at $x = 2$: cut out 2 × 2 inch squares (the volume is 128 cubic inches).

</details>

**2C-2** You are to design a rectangular barnyard of area 20000 square feet, fenced on three sides, with the fourth side being the wall of a long barn. Find the shortest length of fence required.

<details>
<summary>Solution</summary>

We want to minimize the length of fence $L = 2x + y$, where the variables $x$ (the two sides perpendicular to the wall) and $y$ (the side parallel to the wall) satisfy $xy = A = 20000$.

Taking $x$ as the independent variable, we have $y = A/x$, so $L = 2x + A/x$. At the endpoints $x = 0$ and $x = \infty$ (the barn is long), $L = \infty$, so the minimum of $L$ must be attained at a critical point:

$$
L' = 2 - \frac{A}{x^2} = 0 \;\Longrightarrow\; x^2 = \frac A2 = 10000 \;\Longrightarrow\; x = 100 \text{ ft}.
$$

Then $y = 200$ feet, and the shortest fence has length $L = 2 \cdot 100 + 200 = 400$ feet.

</details>

**2C-4** The U.S. Post Office will accept packages whose "length plus girth" is at most 108 inches. What are the dimensions of the largest-volume package that is accepted? What is the volume, in cubic feet?

("Length" means the longest of the three dimensions; "girth" means the sum of the four edges of the face perpendicular to the length — the package's "waistline". Note that for this rectangular face perpendicular to the length, the best shape is certainly a square.)

<details>
<summary>Solution</summary>

Let the length be $y$ and the cross-section a square of side $x$; then $4x + y = 108$. The volume is $V = x^2y = 108x^2 - 4x^3$. Find the critical points:

$$
(108x^2 - 4x^3)' = 216x - 12x^2 = 0 \;\Longrightarrow\; x = 18 \text{ or } x = 0.
$$

The critical point $x = 18$ inches ($\frac32$ feet) corresponds to length $y = 36$ inches (3 feet), so the volume is $\left(\frac32\right)^2 \cdot 3 = \frac{27}{4} = 6.75$ cubic feet.

The endpoints are $x = 0$ (zero volume) and $x = y$ (the length cannot be less than the side of the cross-section), i.e., $x = \frac{108}{5}$ inches = $= \frac95$ feet, where the volume is $\left(\frac95\right)^3 \approx 5.83$ cubic feet, less than 6 cubic feet. So the critical point gives the largest volume: the package is 18 × 18 × 36 inches.

</details>

**2C-10** A swimmer is at the point $A$ on the beach. The closest point of the straight shoreline to $A$ is called $P$. A platform is in the water at $B$; the closest point of the shoreline to $B$ is called $Q$. Suppose the distance from $A$ to $P$ is 100 meters, the distance from $B$ to $Q$ is 100 meters, and the distance from $P$ to $Q$ is $a$ meters. Finally, suppose the swimmer runs on the beach at 5 meters per second and swims at 2 meters per second.

> Figure: Points $P$ and $Q$ on the shoreline; $A$ is on the beach, 100 meters from $P$; $B$ is in the water, 100 meters from $Q$. The swimmer runs from $A$ to the point on the shoreline at distance $x$ from $P$, then swims to $B$; the running path and the swimming path make angles $\alpha$ and $\beta$, respectively, with the normal to the shoreline.

Show that the route of least total travel time to the platform has the property that the ratio of the sines of the angles the path makes with (the normal to the shoreline) in the two regions is the reciprocal of the ratio of the speeds in the two regions:

$$
\frac{\sin\alpha}{\sin\beta} = \frac52.
$$

(In optics this is called **Snell's law**; it describes the path of a light ray passing through two successive media. Snell found experimentally that the ratio of the sines above is a constant, independent of the endpoints of the path. This problem shows that Snell's law follows from a minimum principle: the light ray takes the path of least total propagation time. The ratio of sines is constant because it depends only on the speeds of light in the two media.)

<details>
<summary>Solution</summary>

The total time is

$$
T = \frac{\sqrt{100^2 + x^2}}{5} + \frac{\sqrt{100^2 + (a - x)^2}}{2}.
$$

As $x \to \pm\infty$, $T \to \infty$, so the minimum is attained at a critical point.

$$
T' = \frac{x}{5\sqrt{100^2 + x^2}} - \frac{a - x}{2\sqrt{100^2 + (a - x)^2}} = \frac{\sin\alpha}{5} - \frac{\sin\beta}{2}.
$$

So if $T' = 0$, then

$$
\frac{\sin\alpha}{5} = \frac{\sin\beta}{2}, \qquad\text{i.e.}\qquad \frac{\sin\alpha}{\sin\beta} = \frac52.
$$

(*Translator's note: the problem as stated in the original speaks of the angle the path makes with the shoreline; by the solution's $\sin\alpha = x/\sqrt{100^2 + x^2}$, the angle $\alpha$ is the angle the path makes with the **perpendicular** to the shoreline, which is also the usual definition of the angle of incidence in optics.*)

</details>

**2C-13** a) An airline finds that at a fare of 200 dollars it can fill all 100 seats of its airplane. For each 5-dollar increase in fare, two passengers are lost; for each 5-dollar decrease, two passengers are gained. What fare maximizes the revenue?

b) A utility company has a small plant that can produce $x$ kilowatt-hours each day, at a cost of $10 - x/10^5$ cents per kilowatt-hour, with $0 \le x \le 8 \times 10^5$. When the price of electricity is $p$ cents per kilowatt-hour, the customers consume $10^5(10 - p/2)$ kilowatt-hours per day. What price should the company set to maximize its profit?

<details>
<summary>Solution</summary>

a) Let $p$ be the fare in dollars. Then the number of passengers is $100 + \frac25(200 - p)$. So the total revenue is

$$
R = p\left(100 + \frac25(200 - p)\right) = p\left(180 - \frac25p\right).
$$

At the two "endpoints", the revenue is zero when the fare is $p = 0$, and also when there are no passengers ($p = \frac52 \cdot 180 = 450$). So the maximum is attained at a critical point in between:

$$
R' = \left(180 - \frac25p\right) - \frac25p = 180 - \frac45p = 0 \;\Longrightarrow\; p = \frac54 \cdot 180 = 225 \text{ dollars}.
$$

b) The profit, in cents, is

$$
P = xp - x\left(10 - \frac{x}{10^5}\right), \qquad x = 10^5\left(10 - \frac p2\right).
$$

So

$$
P = 10^5\left(10 - \frac p2\right)\left(p - 10 + \left(10 - \frac p2\right)\right) = 10^5\left(10 - \frac p2\right)\frac p2 = \frac{10^5}{4}p(20 - p),
$$

$$
\frac{dP}{dp} = \frac{10^5}{2}(10 - p).
$$

The critical point is $p = 10$. Then $x = 10^5(10 - 5) = 5 \times 10^5$ kilowatt-hours, within the plant's capacity. The second derivative of $P$ is $-10^5/2$, so the graph is concave down and the critical point must be the maximum. (This is one of those cases where checking the second derivative is easier than checking the endpoints.)

One can also check the endpoint values:

- $x = 0 \Rightarrow 10 - p/2 = 0 \Rightarrow p = 20 \Rightarrow P = 0$.
- $x = 8 \times 10^5 \Rightarrow 10 - p/2 = 8 \Rightarrow p = 4 \Rightarrow P = \frac{10^5}{4} \cdot 4 \cdot (20 - 4) = 16 \times 10^5$ cents $= 16000$ dollars.

The profit at the critical point is $\frac{10^5}{4} \cdot 10 \cdot (20 - 10) = 2.5 \times 10^6$ cents $= 25000$ dollars. So the price should be 10 cents per kilowatt-hour.

(*Translator's note: the original converts $16 \times 10^5$ cents and $2.5 \times 10^6$ cents into 160000 dollars and 250000 dollars respectively, each with one zero too many; since 1 dollar = 100 cents, they should be 16000 dollars and 25000 dollars. The conclusion $p = 10$ is unaffected.*)

</details>

## 2E. Related Rates

**2E-2** A lighthouse is 4 miles offshore (measured perpendicular to the straight shoreline), and its light rotates at 3 revolutions per minute. How fast is the light spot on the shoreline moving when the beam makes an angle of 60° with the shoreline?

<details>
<summary>Solution</summary>

Let $\theta$ be the angle between the beam and the perpendicular from the lighthouse to the shore, and $x$ the distance from the light spot to the foot of that perpendicular. Then

$$
\tan\theta = \frac x4, \qquad \frac{d\theta}{dt} = 3(2\pi) = 6\pi,
$$

where $t$ is in minutes and $\theta$ in radians. When the beam makes a 60° angle with the shoreline, $\theta = 30° = \pi/6$. Differentiating with respect to $t$:

$$
\sec^2\theta\,\frac{d\theta}{dt} = \frac14\frac{dx}{dt}.
$$

Since $\sec^2(\pi/6) = 4/3$, we get $\dfrac{dx}{dt} = 4 \cdot \dfrac43 \cdot 6\pi = 32\pi$ miles per minute.

</details>

**2E-3** Two ships are sailing at 30 miles per hour each, the first one heading north and the second one heading east. The second ship crosses the first ship's path (through the same point) 10 minutes after the first ship passes that point. At what rate is the distance between them increasing when the second ship is 10 miles beyond the crossing point?

<details>
<summary>Solution</summary>

When the second ship passes the crossing point, the first ship has already gone 5 miles north of it; by the time the second ship has gone another 10 miles (20 minutes), the first ship is $5 + 10 = 15$ miles past the crossing point. So let the second ship's distance from the crossing point be $x = 10$, the first ship's distance be $y = 15$, with $x' = 30$ and $y' = 30$. Then

$$
\left((x^2 + y^2)^{1/2}\right)' = \frac12(2xx' + 2yy')(x^2 + y^2)^{-1/2} = \frac{10(30) + 15(30)}{\sqrt{10^2 + 15^2}} = \frac{150}{\sqrt{13}} \text{ mph}.
$$

(About 41.6 miles per hour.)

</details>

**2E-5** A man pulls a rope over a pulley, walking away from it. The rope is held at a height of 10 feet below the pulley. Suppose the weight at the other end of the rope rises at 4 feet per second. How fast is the man walking when he is 20 feet from the point directly below the pulley?

<details>
<summary>Solution</summary>

Let $x$ be the man's horizontal distance from the point directly below the pulley, and $z$ the length of the rope from the pulley to his hand. When the weight rises 4 feet, this piece of rope lengthens by 4 feet, so

$$
x^2 + 10^2 = z^2, \qquad z' = 4.
$$

We want $x'$ when $x = 20$ (all derivatives are with respect to time). Then

$$
2xx' = 2zz', \qquad z^2 = 20^2 + 10^2 = 500,
$$

so

$$
x' = \frac{zz'}{x} = \frac{4\sqrt{500}}{20} = 2\sqrt5 \text{ ft/s}.
$$

(About 4.47 feet per second.)

</details>

**2E-7** Water is poured into a trough at a rate of 1 cubic meter per second. The cross-section of the trough is a trapezoid with bottom side half a meter long, the other two sides 1 meter each, flaring outward at 45° angles with the base. The trough is 4 meters long. When the water is $h$ of a meter deep, how fast is the water level rising?

<details>
<summary>Solution</summary>

When the water is $h$ deep, the surface width is $\frac12 + 2h$ and the cross-sectional area is $h \cdot \frac12 + h^2$. So $V = 4\left(h^2 + \frac h2\right)$ and $V' = 1$. We want $h'$ when $h = \frac12$:

$$
1 = V' = 8hh' + 2h' = 8 \cdot \frac12h' + 2h' = 6h'.
$$

So $h' = \frac16$ meters per second.

</details>

## 2F. Locating Zeros; Newton's Method

**2F-1** a) Sketch the graph of $y = \cos x - x$. Use $y'$ to show that the equation $\cos x = x$ has exactly one root, and give bounds for the root.

b) Use Newton's method to find this root to 3 decimal places.

c) Another method for finding the root of $\cos x = x$ is the **fixed point method**. Starting with $z_1 = 1$, press the cosine key on your calculator repeatedly until the answer stabilizes, that is, until $z_{n+1} = \cos z_n$. How many iterations does it take to stabilize the first nine digits? Which method takes fewer steps?

<details>
<summary>Solution</summary>

a) $y' = -\sin x - 1 \le 0$, and $y' < 0$ except at isolated points (where $\sin x = -1$). So $y$ is strictly decreasing, i.e., $x_1 < x_2 \Rightarrow y(x_1) > y(x_2)$. Therefore $y$ crosses zero exactly once.

Bounds for the zero $y(z) = 0$ of $z$: $y(0) = 1$ and $y(\pi/2) = -\pi/2$. So $0 < z < \pi/2$.

> Figure: the graph of $y = \cos x - x$, decreasing overall from upper left to lower right, with slope alternating between 0 and $-2$ at $x = \pm\frac\pi2, \pm\frac{3\pi}{2}, \ldots$.

b)

$$
x_{n+1} = x_n - \frac{\cos x_n - x_n}{-\sin x_n - 1} = x_n + \frac{\cos x_n - x_n}{\sin x_n + 1}.
$$

$$
x_1 = 1, \quad x_2 = 0.750363868, \quad x_3 = 0.739112891, \quad x_4 = 0.739085133.
$$

By $x_3$ (the second step) the answer is already accurate to three decimal places. The root is 0.739.

(*Translator's note: the original writes the iteration as $x_{n+1} = x_n - (\cos x_n - x_n)/(\sin x_n + 1)$, missing the minus sign in the denominator; by Newton's method $f'(x) = -\sin x - 1$, it should be as above, and the values listed are computed from the correct formula.*)

c) The fixed point method takes 53 steps to stabilize at 0.739085133. Newton's method reaches 9 correct digits in only three steps (see $x_4$).

</details>
