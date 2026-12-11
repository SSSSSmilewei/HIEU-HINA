# Introduction to Differential Equations

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Ordinary Differential

MIT has an entire course on differential equations called 18.03. However, there is a technique using differentials that fits in well with what we've been doing with integration. We'll discuss that here.

The simplest type of differential equation looks like $\dfrac{dy}{dx} = f(x)$. The solution to this equation is the antiderivative (integral) $y = \displaystyle\int f(x)\,dx$. We're going to assume for now that we can always solve this problem.

At the moment we know only the method of substitution (which includes "advanced guessing") for solving integration problems.

**Example**: $\left(\dfrac{d}{dx} + x\right)y = 0$, or $\dfrac{dy}{dx} + xy = 0$.

This is our first interesting example of a differential equation. The operation $\left(\dfrac{d}{dx} + x\right)$ is known in quantum mechanics as the **annihilation operator**. This is also the equation that governs the ground state of the harmonic oscillator, and it is relatively simple to solve.

The first step in solving it is to rewrite the equation by isolating $\dfrac{dy}{dx}$:

$$
\left(\frac{d}{dx} + x\right)y = 0 \;\Longrightarrow\; \frac{dy}{dx} + xy = 0 \;\Longrightarrow\; \frac{dy}{dx} = -xy.
$$

The big difference between this example and the antiderivatives we've been studying is that here the rate of change depends upon both $x$ and $y$. We don't yet have any strategies for solving this sort of equation.

However, it turns out that we can use differentials and Leibniz' notation to solve this. The key step is to **separate variables**, so that all the terms involving $y$ are on one side of the equation and all terms involving $x$ are on the other:

$$
\frac{dy}{y} = -x\,dx.
$$

The problem is now set up in terms of differentials, as opposed to ratios of differentials (rates of change). Because of this, we can take advantage of Leibniz' notation and integrate both sides of the equation. Notice that on the left the differential variable is $y$ and on the right it is $x$:

$$
\begin{aligned}
\int \frac{dy}{y} &= -\int x\,dx \\
\ln y + c_1 &= -\frac{x^2}{2} + c_2 && (\text{assuming } y > 0) \\
\ln y &= -\frac{x^2}{2} + c && (\text{only a constant is needed} c = c_2 - c_1) \\
e^{\ln y} &= e^{c - x^2/2} \\
y &= e^ce^{-x^2/2} \\
y &= Ae^{-x^2/2} && (A = e^c).
\end{aligned}
$$

> Figure 1: Graph of $y = e^{-x^2/2}$: a bell-shaped curve reaching its maximum value 1 at $x = 0$ and decaying symmetrically to 0 on both sides.

It turns out that $y = ae^{-x^2/2}$ is a solution for any constant multiple $a$, despite the fact that $e^c \ne 0$. We can check this solution using differentiation:

$$
\frac{dy}{dx} = \frac{d}{dx}ae^{-x^2/2} = ae^{-x^2/2} \cdot \left(-\frac{2x}{2}\right) = ae^{-x^2/2} \cdot (-x) = -xy.
$$

This matches the equation for $\dfrac{dy}{dx}$ from our first step, so $y = ae^{-x^2/2}$ is a solution to our differential equation. We didn't make any assumptions about $a$ in this calculation, so this is a solution no matter what value $a$ has; $a = 0$ is possible along with all $a \ne 0$, depending on the initial conditions. For instance, if $y(0) = 1$, then $y = e^{-x^2/2}$. If $y(0) = a$, then $y = ae^{-x^2/2}$ (see Figure 1).

This function is known as the **normal distribution** (the shape of its density curve), which you may recognize from probability. In quantum mechanics it helps describe where a particle is.

The aim of differential equations is to solve them, just as with algebraic equations. Usually, differential equations are telling you something about the balance between an acceleration and a velocity; for example, if you're doing calculations involving air resistance. Sometimes in applied problems, formulating a differential equation to describe a situation is very important. In order to see that you chose the right formulation you must confirm that your solution fits what actually happens in the real world.

**Question**: How can $y = ae^{-x^2/2}$ be our final solution when we don't know what $a$ is?

**Answer**: We call $y = ae^{-x^2/2}$ the **general solution**; in other words, the whole family of solutions we get by choosing different values for $a$ is the answer to the question.

Frequently we will be given more information than just $\left(\dfrac{d}{dx} + x\right)y = 0$. For example, we might know that when $x = 0$, $y = 3$. Given that extra piece of information, we can nail down exactly which function is the solution:

$$
y = ae^{-x^2/2} \;\Longrightarrow\; 3 = ae^{-0^2/2} = ae^0 = a.
$$

And so the final solution is $y = 3e^{-x^2/2}$.

If we don't have the information we need to restrict our answer to a single function then the solution is not one function, it's a family of functions described by the different possible values of some parameter like $a$.

**Question**: Could you solve for $x$ instead?

**Answer**: Sure! You would get the inverse function of the function that we're officially looking for, but yes, it's legal. Sometimes we'll have to make do with just an implicit formula, and sometimes we're stuck with $x$ as a function of $y$. The way in which the solution is specified can be complicated; as you'll soon see, it's not necessarily the best thing to think of $y$ as a function of $x$.

## Clip 2: Separation of Variables

We'll now look at the technique we used to solve the previous problem and discuss what other sorts of problems that method is useful for.

In general, the **method of separation of variables** applies to differential equations of the form

$$
\frac{dy}{dx} = f(x)g(y)
$$

In our previous example, $f(x) = -x$ and $g(y) = y$.

The key step in the method is the separation of variables. It is possible because Leibniz designed his notation to make this work nicely, allowing us to treat differential calculations as if they were ordinary arithmetic:

$$
\frac{dy}{dx} = f(x)g(y) \;\Longrightarrow\; \frac{dy}{g(y)} = f(x)\,dx \;\Longrightarrow\; h(y)\,dy = f(x)\,dx, \qquad h(y) = \frac{1}{g(y)}.
$$

Next we antidifferentiate both sides of the equation:

$$
H(y) = \int h(y)\,dy; \qquad F(x) = \int f(x)\,dx.
$$

In our example, $H(y) = \ln|y|$ and $F(x) = -\dfrac{x^2}{2}$.

These antiderivatives are equal, so we get:

$$
H(y) = F(x) + c \qquad (\text{likewise, only a constant is needed} c).
$$

This is what we call an **implicit equation**; in our example we had $\ln y = -x^2/2 + c$. It doesn't tell us exactly what $y$ is but it does describe $y$ implicitly. In order to solve for $y$ explicitly we need the inverse function $H^{-1}$; in our example this inverse was the exponential function and the explicit equation was $y = Ae^{-x^2/2}$.

In practice, it's often easy to find the implicit equation and quite messy to perform the inverse operation. In that case we might leave the solution in implicit form.

**Remark 1**: In the example, we could have written $\ln|y| = -x^2/2 + c$ for $y \ne 0$. Then we would have gotten $|y| = Ae^{-x^2/2}$, or $y = \pm Ae^{-x^2/2}$, which is almost exactly the answer we did get, if $a = \pm A$ and $A > 0$.

Professor Jerison didn't bother with this because it makes the calculation more complicated. Once he had solved the problem for $y > 0$, he knew from previous experience what the answer would be and he could skip directly to that and check his work. (The exponential function comes up all the time, so you too will want to be completely comfortable dealing with it.)

This still leaves out the case $y = 0$. This is an extremely boring solution, but it is still a solution to this problem. You can verify that $y = 0$ (i.e. $a = 0$) is a solution to this problem by plugging $y = 0$ into the equation $\left(\dfrac{d}{dx} + x\right)y = 0$ or $\dfrac{dy}{dx} = -xy$.

It's not so surprising that we missed that solution, because in the process of separating variables we divided by $y$. If you divide by something you may have problems when that thing equals zero, or miss that solution. To avoid these problems, take note of when you divide by something that might be zero and double check that case after you've finished your calculations.

**Remark 2**: We had:

$$
\int h(y)\,dy = \int f(x)\,dx,
$$

which evaluated to:

$$
H(y) = F(x) + c.
$$

We could have written $H(y) + c_1 = F(x) + c_2$, but this is equivalent to $H(y) = F(x) + c_2 - c_1 = F(x) + c$. To save time and writing, we write down only one arbitrary constant when integrating both sides of an equation.

**Remark 3**: In our example, the additive constant $c$ turned into a multiplicative constant $A$ when we calculated $e^{-x^2/2 + c}$. In general there will always be a free constant in the solution to a differential equation, but that constant will not always be additive.
