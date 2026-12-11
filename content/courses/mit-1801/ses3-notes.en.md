# Derivatives as Rates of Change

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Rates of Change

Last class, we defined the derivative as the slope of a tangent line. Today we'll see how to interpret the derivative as a **rate of change**, clarify the idea of a limit, and use this notion of limit to describe **continuity**—a property functions need to have in order for us to work with them.

## Clip 2: Rates of Change

Last class we talked about the derivative as the slope of the tangent line to a graph. This class we'll continue our discussion of derivatives by explaining how a derivative can be a rate of change. This is some of the most important information presented in this class.

Remember that when we talked about the slope of a graph $y = f(x)$ we started by talking about the change in $y$ and the change in $x$. If changing $x$ at a certain rate causes $y$ to change, we're interested in the relative rate of change $\dfrac{\Delta y}{\Delta x}$.

> Figure 1: Graph of a generic function $y = f(x)$, with $\Delta x$ and $\Delta y$ marked on the graph.

Another way to think about $\dfrac{\Delta y}{\Delta x}$ is as the **average** change in $y$ over an interval of size $\Delta x$. This comes up frequently in physics, in which $x$ is measuring time and $\dfrac{\Delta y}{\Delta x}$ is the average change in position over an interval of time—in other words, it's the rate at which something is moving. In this case, the limit

$$
\frac{dy}{dx} = \lim_{\Delta x \to 0} \frac{\Delta y}{\Delta x}
$$

measures the **instantaneous rate of change**, or the speed.

## Clip 3: Physical Interpretation of Derivatives

You can think of the derivative as representing a rate of change (speed is one example of this). This makes it very useful for solving physics problems.

Here's one example from physics: If $q$ is an amount of electric charge, the derivative $\dfrac{dq}{dt}$ is the change in that charge over time, or the electric current.

A second, more tangible example is to let $s$ stand for distance; then the rate of change $\dfrac{ds}{dt}$ is what we call speed. Let's investigate this second example in more detail to get a visceral sense of what instantaneous speed means.

On Halloween, MIT students have a tradition of dropping pumpkins from the roof of the building this lecture was given in. Let's say that the building is about 300 feet tall. We'll use a slightly smaller value of 80 meters for the height because it makes the problem easier to solve.

The equation of motion for objects near the earth's surface (which we will just accept for now) says that the height above the ground $h$ of the pumpkin $t$ seconds after it's dropped from the building is roughly:

$$
h = 80 - 5t^2 \text{ m}.
$$

Let's think about this. The instant the pumpkin is dropped, $t = 0$ and $h = 80$ meters. When $t = 4$ seconds, $h = 80 - 5(4^2) = 0$, and the pumpkin has reached the ground.

The average speed of the pumpkin over the time it's falling is

$$
\frac{\Delta h}{\Delta t} = \frac{\text{distance traveled}}{\text{time elapsed}} = \frac{0 - 80 \text{ m}}{4 - 0 \text{ s}} = -20 \text{ m/s}.
$$

(The numerator is $0 - 80$ and not $80 - 0$ because we must subtract the initial position from the final position, not the other way around.)

The people watching the pumpkin drop probably don't care about the average speed. They want to know how fast the pumpkin is going when it slams into the ground. That's known as the **instantaneous speed**, and is the derivative $h'(t) = \dfrac{d}{dt}h$. To find the instantaneous velocity at a given moment, we evaluate $\dfrac{d}{dt}h$:

$$
\frac{d}{dt}h = 0 - 10t = -10t.
$$

If you've had calculus before, you're probably able to find the derivative of the polynomial $80 - 5t^2$ on your own. If not, you'll have to take a few things on faith here. First, the derivative of $80 - 5t^2$ is just the derivative of 80 minus the derivative of $5t^2$. Second, the derivative of 80 is the slope of the graph of $y = 80$—that graph is a horizontal line! Finally, since we know from last class that the derivative of $t^2$ is $2t^{2-1} = 2t$, it should not surprise you that the derivative of $5t^2$ is $10t$.

We know that the pumpkin hits the pavement 4 seconds after it's dropped, at time $t = 4$, so the pumpkin's speed is:

$$
h'(4) = (-10)(4) = -40 \text{ m/s}\quad(\text{about 90 mph, i.e. 145 km/h}).
$$

The value of $\dfrac{d}{dt}h$ is negative because the pumpkin's height is decreasing; it is moving downward.

(*Translator's note: The original text here says “find the instantaneous velocity at $t = 5$,” but the pumpkin has already hit the ground at $t = 4$, and the calculation that follows actually uses $t = 4$; the translation has been corrected accordingly.*)

In actuality, the building is a little taller than 80 meters and there is air resistance. You may do a much more thorough study on your own if you wish.

## Clip 4: Physical Interpretation of Derivatives, Continued

Calculus is a good tool for studying how things change over time; we can also use it to investigate change with respect to variables other than time. Let's look at a couple of examples that don't involve time as a variable.

If we let $T$ denote temperature and $x$ measure a distance or position, then $\dfrac{dT}{dx}$ is the rate the temperature changes as position changes. This quantity is called the **temperature gradient**. Temperature gradients are important in weather forecasting because it's that temperature difference that causes air flows and weather changes.

$$
T = \text{temperature}, \qquad \frac{dT}{dx} = \text{temperature gradient}.
$$

Another application of calculus is to “sensitivity of measurements”. In Problem Set 1 there's a question about GPS and a satellite which explores sensitivity of measurements.

In the problem set, you assume that the earth is flat and that you have a satellite above a known location. A traveler's GPS device measures the distance $h$ between the traveler and the satellite and uses that information to compute the horizontal distance $L$ between the traveler and the point directly under the satellite.

> Figures 1 and 2: The Global Positioning System (GPS) problem. The satellite is at height $s$; the distance from the traveler (“you”) to the satellite is $h$, and the horizontal distance from the traveler to the point directly under the satellite is $L$. Problem Set 1 uses this simplified “flat earth” model.

In other words, the GPS computes $L$ as a function of $h$. But there is usually some error $\Delta h$ in your measurement of $h$; given that, how accurately can we measure $L$? The error $\Delta L$ is estimated by looking at $\dfrac{\Delta L}{\Delta h} \approx \dfrac{dL}{dh}$.

Why is this important? For one thing, it's used all the time to land airplanes.

This concludes our introduction to differentiation, although there will be plenty of opportunities throughout the course for you to improve your understanding.
