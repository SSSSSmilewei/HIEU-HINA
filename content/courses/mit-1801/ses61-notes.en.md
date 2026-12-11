# Integration and Weighted Averages

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Weighted Averages

A **weighted average** is calculated by dividing the weighted total value by the total of the weighting function:

$$
\frac{\int_a^b f(x)w(x)\,dx}{\int_a^b w(x)\,dx}.
$$

Multiplying by $w(x)$ makes some values of $f(x)$ contribute more to the total than other values, depending on the value of $x$ and $w(x)$. Dividing by the integral of $w(x)$ is analogous to dividing by the length or by the number of values.

First we check that this makes sense by confirming that the weighted average of a constant is that same constant:

$$
\frac{\int_a^b cw(x)\,dx}{\int_a^b w(x)\,dx} = \frac{c\int_a^b w(x)\,dx}{\int_a^b w(x)\,dx} = c.
$$

We see that we were correct to put $\displaystyle\int_a^b w(x)\,dx$ in the denominator.

Now pretend you have a stock which you bought for 10 dollars one year. Six months later you bought some more for 20 dollars, and then you bought some more for 30 dollars. What's the average price of your stock?

It depends on how many shares you bought. If you bought $w_1$ shares the first time, $w_2$ shares the second time and $w_3$ shares the third time, the total amount that you spent is

$$
10w_1 + 20w_2 + 30w_3.
$$

The average price per share is the total price divided by the total number of shares:

$$
\frac{10w_1 + 20w_2 + 30w_3}{w_1 + w_2 + w_3}.
$$

This is the discrete analog of the continuous average

$$
\frac{\int_a^b f(x)w(x)\,dx}{\int_a^b w(x)\,dx}
$$

The function $f$ is the function describing the price of a share and the weights are the amounts (relative importance) of the different purchases.

**Question**: You can't factor out the $f(x)$, can you?

**Answer**: When we found the weighted average of a constant, we factored out $c$. In

$$
\frac{\int_a^b f(x)w(x)\,dx}{\int_a^b w(x)\,dx}
$$

we cannot factor out $f(x)$. If the weighted average is interesting you have to do two different integrals to calculate it. It's only when $f(x)$ is constant that you can factor it out (in which case, the calculation is not very interesting at all).

## Clip 2: Boiling Cauldron: Introduction

Now let's fill the cauldron from our example with water and light a fire under it to get the water to boil (at 100 °C). Let's say it's a cold day: the temperature of the air outside the cauldron is 0 °C. How much energy does it take to boil this water, i.e. to raise the water's temperature from 0 °C to 100 °C?

> Figure 1: The boiling cauldron: 100 °C at the bottom of the cauldron, 70 °C at the surface of the water.

The temperature of the water is not the same at each level in the kettle. At the bottom of the kettle, where you're heating it up, it's at its highest temperature—100 degrees Celsius. At the top, it's going to be, say, 70 degrees Celsius. The temperature is varying in height; if it varies linearly the temperature at height $y$ will be $100 - \dfrac{30}{a}y$ degrees Celsius.

The total amount of heat you need to add is going to be temperature times volume, and some places will get more heat than others. The base of the cauldron will be hottest, but it also has the least volume. The cauldron is widest at the top, so we have more water to heat at that level.

At each horizontal level, the temperature is constant, so we'll use horizontal rectangles in this calculation. We'll revolve these short horizontal rectangles about the $y$-axis to get disks, calculate the amount of heat needed for each disk, then integrate that value with respect to $dy$.

## Clip 3: Boiling Cauldron, Continued

Last time we asked how much energy it would take to boil water in a cauldron whose shape is found by rotating a parabola with height 1 meter and width 2 meters about the $y$-axis. The approximately 1600 liters of water would start at a uniform $T = 0$ degrees Celsius. We assumed that the final temperature would be given by the formula

$$
T = 100 - 30y \text{°C}
$$

.

> Figure 1: The boiling cauldron (same as above).

It's important to realize $T$ is constant on each horizontal level and so the method of disks is the best way to add up the energy needed. If we set up the integral with shells, $T$ would vary from top to bottom of the shell and we'd have to solve a second calculus problem to figure out how much heat was needed for that shell.

The equation of the parabola is $y = x^2$, so each disk will have radius $x = \sqrt y$ and height $dy$. To calculate the amount of energy needed we'll have to add up

$$
\text{energy} = \text{degrees} \cdot \text{volume}
$$

So our answer will be:

$$
\int_0^1 \underbrace{(100 - 30y)}_{\text{temperature}}\underbrace{\pi x^2\,dy}_{\text{volume of a disk}}.
$$

$$
\int_0^1 (100 - 30y)\pi y\,dy = \int_0^1 (100y - 30y^2)\pi\,dy = \left[50\pi y^2 - 10\pi y^3\right]_0^1 = 50\pi - 10\pi = 40\pi \text{ degrees} \cdot \text{cubic meters}.
$$

Our answer has units of degrees Celsius times cubic meters. Let's convert that into something more familiar:

$$
40\pi \text{ degrees} \cdot \text{m}^3\left(\frac{1 \text{ calorie}}{\text{degree} \cdot \text{cm}^3}\right)\left(\frac{100 \text{ cm}}{\text{m}}\right)^3 = 40\pi \cdot 10^6 \text{ calories} = 40\pi \cdot 1000 \text{ kilocalories} \approx 125000 \text{ kilocalories}.
$$

One candy bar has about 250 kilocalories, so it takes the energy of about 500 candy bars to heat the cauldron.

(*Translator's note: In the original text, the last step is written as “$\approx 125{,}000\pi$ kilocalories”, with an extra $\pi$; $40\pi \cdot 1000 \approx 125{,}600$, and the figure of “500 candy bars” below is also based on 125,000 kilocalories. The translation has been corrected.*)

**Question**: What does this integral give us?

**Answer**: We must heat each milliliter of water in the cauldron up to some temperature between 70 and 100 degrees Celsius. For each milliliter there's some amount of energy needed to do that—water lower down in the pot needs to be heated to a higher temperature, and so will require more energy. A calorie is the amount of energy needed to raise one cubic centimeter of water by one degree Celsius. This integral adds up the energy needed to heat every single drop of water in the cauldron to exactly the right temperature.

Before we go on, let's compute the average final temperature. (The average initial temperature is 0 because the temperature is initially constant.) The formula for a weighted average is

$$
\frac{\int_a^b f(x)w(x)\,dx}{\int_a^b w(x)\,dx}.
$$

In this example, our function $f$ is the temperature $T$, and our weight $w(y) = \pi y$ corresponds to the volume of water in a horizontal disk; the denominator is the total volume of water in the cauldron. The limits of integration are still 0 and 1:

$$
\frac{\int_0^1 T\pi y\,dy}{\int_0^1 \pi y\,dy} = \frac{40\pi}{\pi/2} = 80 \text{ degrees}.
$$

The value of the weight function $w(y)$ is different at different heights. This makes sense; there's more water at the top of the cauldron than at the bottom. If you tried to take the average the ordinary way you would get:

$$
\frac{T_{\max} + T_{\min}}{2} = \frac{100 + 70}{2} = 85 \text{ degrees}.
$$

This estimate is higher than the weighted average because it doesn't take into account that there is more water at the top of the cauldron (70 degrees) than at the bottom (100 degrees).
