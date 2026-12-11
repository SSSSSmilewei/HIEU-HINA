# Related Rates

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Related Rates

Next we'll look at the subject of **related rates**, which will give us another opportunity to practice working with several different variables and equations.

**Example**: Police are 30 feet from the side of the road. Their radar sees your car approaching at 80 feet per second when your car is 50 feet away from the radar gun. The speed limit is 65 miles per hour (which translates to 95 feet per second). Are you speeding?

How do you set up a problem like this? First, draw a diagram of the setup (as in Figure 1):

> Figure 1: Illustration of Example 1: a right triangle formed by the police, the car and the road. The distance from the police to the road is 30, the straight-line distance from the police to the car is $D = 50$, and the distance from the car along the road to the right-angled vertex is $x$.

We see that this is a question about a right triangle — the line from the police car to your car is the hypotenuse, the road is one leg of the triangle, and the other leg is a segment from the police car to the road. The Pythagorean Theorem tells us that you're 40 feet away from the right angled vertex of the triangle.

How do we name the variables needed to turn this into a calculus problem? The important thing to figure out is which variables are changing.

We'll choose the variable $t$ to stand for time in seconds. The distance along the road from your car to the police car is an important value which we will call $x$. (We know that $x = 40$ to begin with, but that value will change as the car moves.) Once we have those two variables, we can rewrite the question as “Is the magnitude of $\dfrac{dx}{dt}$ bigger than 95 feet per second?”

There's another value that is changing, which is the length of the hypotenuse, i.e. the distance between the police car and your car. We'll call this $D$. (Because we know something about speed limit enforcement, we can correctly assume that the police car is not moving, and so the length of the third side of the triangle is not variable.) The rate at which $D$ is changing is exactly what the police are measuring with their radar gun:

$$
\frac{dD}{dt} = D' = -80.
$$

The derivative must be negative because the value of $D$ is decreasing.

## Clip 2: Related Rates

We're continuing with the related rates problem from the previous clip.

We chose $t$ to stand for time in seconds, $x$ to represent the distance along the road from your car to the police car, and $D$ to represent the straight line distance between your car and the police car.

We know that $\dfrac{dD}{dt} = -80$ feet per second and want to find out whether $\dfrac{dx}{dt} < -95$ feet per second (about 65 miles per hour).

To answer this question we need to understand how $x$ is related to $D$. First, we know from the Pythagorean theorem that

$$
30^2 + x^2 = D^2.
$$

We'll differentiate this equation with respect to time using implicit differentiation; we could solve for $x$, but this would take longer.

While we do this, we must be careful not to replace a variable like $D$ by a constant like 50. The number 50 is a constant — its rate of change is 0. The rate of change of $D$ is $-80$ feet per second. **We must differentiate first before plugging in values.**

$$
\frac{d}{dt}\left(30^2 + x^2\right) = \frac{d}{dt}\left(D^2\right) \;\Longrightarrow\; 2xx' = 2DD' \;\Longrightarrow\; x' = \frac{2DD'}{2x}.
$$

Now we can plug in the instantaneous numerical values:

$$
x' = \frac{2 \cdot 50 \cdot (-80)}{2 \cdot 40} = -100 \text{ ft/s} \approx -68 \text{ mph}.
$$

This exceeds the speed limit of 95 feet per second. You are, in fact, speeding.

There is another, longer, way of solving this problem. Start with:

$$
D = \sqrt{30^2 + x^2} = (30^2 + x^2)^{1/2}
$$

then

$$
\frac{d}{dt}D = \frac12(30^2 + x^2)^{-1/2}\left(2x\frac{dx}{dt}\right).
$$

Plug in the values:

$$
-80 = \frac12(30^2 + 40^2)^{-1/2}(2)(40)\frac{dx}{dt},
$$

and solve to find:

$$
\frac{dx}{dt} = -100 \text{ ft/s}.
$$

A third strategy is to differentiate $x = \sqrt{D^2 - 30^2}$. It is easiest to differentiate the equation in its simplest algebraic form $30^2 + x^2 = D^2$, which was our first approach.

The general strategy for these types of problems is:

1. Draw a picture. Set up variables and equations.
2. Take derivatives.
3. Plug in the given values. Don't plug the values in until **after taking the derivatives**.

## Clip 3: Rates: A Conical Tank

**Example**: Consider a conical tank (point down) whose radius at the top is 4 feet and whose depth is 10 feet. It's being filled with water at the rate of 2 cubic feet per minute. How fast is the water level rising when the water is at depth 5 feet?

As always, our first step is to set up a diagram and variables.

> Figure 1: Illustration of Example 2: an inverted conical water tank, with the radius of the water surface $r$ and the depth of the water $h$.

This diagram just helps us to start thinking about the problem. For instance, we see that because the cone is narrower at the bottom the rate of change of the depth will vary; we need to depict the water level. We also realize that it's difficult to draw useful and accurate diagrams of three dimensional figures — a simple schematic may be more helpful.

The key here is to draw a two-dimensional cross-section. In the figure we're looking at one half of a vertical slice of the tank. The height of the slice equals 10 feet, which is the height of the tank. The widest part of the slice is 4 feet, which is the distance from the center to the edge of the top of the tank.

We'll use the variable $r$ to represent the distance from the center to the edge of the top of the water, and $h$ to represent the height of the top of the water (which is also the depth of the water). We can find the relationship between $r$ and $h$ from Figure 2 using similar triangles:

$$
\frac rh = \frac{4}{10}.
$$

> Figure 2: Relating $r$ and $h$: the two legs of the large right triangle are 10 and 4, and the two legs of the small right triangle for the water are $h$ and $r$.

Our goal is to find out how fast the water is rising when the tank is half full (meaning the water is at half depth). What we know is that the volume of water in the tank is changing at a rate of 2 cubic feet per minute. We need equations relating the volume of water in the tank to its depth $h$.

The volume of a cone is $\dfrac13 \cdot \text{base area} \cdot \text{height}$. From Figure 1, the volume of the water is

$$
V = \frac13 \cdot \underbrace{\pi r^2}_{\text{base area}} \cdot \underbrace{h}_{\text{height}}.
$$

This relates the volume to the height and radius, and we know the relation between the height and the radius. We have one more piece of information that we can use: $\dfrac{dV}{dt} = 2$.

The question is: “What is $\dfrac{dh}{dt}$ when $h = 5$?”

We've now translated all of the words in the original problem into formulas. Our word problem is now simply a calculus problem.

We could do this by implicit differentiation, but it's easy enough to solve for $r$ in terms of $h$ that there's no need to:

$$
r = \frac25h.
$$

We plug this expression for $r$ back into $V$ to get:

$$
V = \frac13\pi\left(\frac25h\right)^2h = \frac{4}{3 \cdot 25}\pi h^3.
$$

At this point we could solve for $h$, but that turns out to be a bad idea. It is much easier to differentiate directly using the chain rule:

$$
\frac{dV}{dt} = \frac{dV}{dh}\frac{dh}{dt} = \frac\pi3\left(\frac25\right)^2 3h^2\frac{dh}{dt} = \frac{4}{25}\pi h^2h'.
$$

Now that we've calculated the rates of change we can plug in the numbers $\dfrac{dV}{dt} = 2$ and $h = 5$:

$$
2 = \frac{4}{25}\pi(5)^2h' = 4\pi h' \;\Longrightarrow\; h' = \frac{1}{2\pi} \text{ ft/min}.
$$

We were given the rate at which the volume of water in the tank was changing, and we used that to compute the rate at which the water level in the tank was rising. At the heart of this calculation was the chain rule:

$$
\frac{dV}{dt} = \frac{dV}{dh}\frac{dh}{dt}.
$$

Related rates problems are all about applying the chain rule to solve word problems.
