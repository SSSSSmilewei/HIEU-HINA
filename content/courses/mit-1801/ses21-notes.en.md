# Review for Exam 1

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Differentiation Formulas

**General Differentiation Formulas**

$$
\begin{aligned}
(u + v)' &= u' + v' \\
(cu)' &= cu' \\
(uv)' &= u'v + uv' && (\text{product rule}) \\
\left(\frac uv\right)' &= \frac{u'v - uv'}{v^2} && (\text{quotient rule}) \\
\frac{d}{dx}f(u(x)) &= f'(u(x)) \cdot u'(x) && (\text{chain rule})
\end{aligned}
$$

**Implicit Differentiation**

Let's say you want to find $y'$ from an equation like

$$
y^3 + 3xy^2 = 8.
$$

Instead of solving for $y$ and then taking its derivative, just take $\dfrac{d}{dx}$ of the whole thing. In this example,

$$
3y^2y' + 3y^2 + 6xyy' = 0 \;\Longrightarrow\; (3y^2 + 6xy)y' = -3y^2 \;\Longrightarrow\; y' = \frac{-3y^2}{3y^2 + 6xy}.
$$

Note that this formula for $y'$ involves both $x$ and $y$.

As we see later in this lecture, implicit differentiation can be very useful for taking the derivatives of inverse functions and for logarithmic differentiation.

**Specific Differentiation Formulas**

You will be responsible for knowing formulas for the derivatives of these functions:

$$
x^n, \quad \sin^{-1}x, \quad \tan^{-1}x, \quad \sin x, \quad \cos x, \quad \tan x, \quad \sec x, \quad e^x, \quad \ln x.
$$

You may also be asked to derive formulas for the derivatives of these functions. For example, let's calculate $\dfrac{d}{dx}\sec x$:

$$
\frac{d}{dx}\sec x = \frac{d}{dx}\frac{1}{\cos x} = \frac{-(-\sin x)}{\cos^2 x} = \tan x\sec x.
$$

You may be asked to find $\dfrac{d}{dx}\sin x$ or $\dfrac{d}{dx}\cos x$ using the following information:

$$
\lim_{h \to 0} \frac{\sin h}{h} = 1, \qquad \lim_{h \to 0} \frac{\cos h - 1}{h} = 0.
$$

## Clip 2: Chain Rule, Revisited

**Why it's true**

We didn't fully explain why the chain rule is true. We'll look at an example that should explain that. Consider the function

$$
y = 10x + b.
$$

Here $y$ is changing ten times as fast as $x$, which is to say that $\dfrac{dy}{dx} = 10$.

Now, what if $x$ is also a function of some variable $t$? If

$$
x = 5t + a,
$$

then $\dfrac{dx}{dt} = 5$.

The chain rule says that if $y$ is going ten times as fast as $x$, and $x$ is going five times as fast as $t$, then $y$ is going fifty times as fast as $t$. Algebraically, I replace $x$ by $5t + a$ in the equation for $y$ to get:

$$
y = 10x + b = 10(5t + a) + b = 50t + 10a + b.
$$

The consequence is that $\dfrac{dy}{dt} = 50 = 10 \cdot 5 = \dfrac{dy}{dx}\dfrac{dx}{dt}$. This is, in a nutshell, why the chain rule works and why these rates multiply.

**Things it's good for**

The chain rule can also make some of the other rules a little easier to remember or possibly to avoid. The messiest rule is perhaps the quotient rule. Notice that $\left(\dfrac1v\right)' = (v^{-1})'$. Instead of using the quotient rule here we can use the chain rule with the power $-1$ and the power law:

$$
\left(\frac1v\right)' = (v^{-1})' = -v^{-2}v'.
$$

Similarly,

$$
\left(\frac uv\right)' = (uv^{-1})' = u'v^{-1} + u(-v^{-2})v'.
$$

This explains why the formula

$$
\left(\frac uv\right)' = \frac{u'v - uv'}{v^2}
$$

has a minus sign in it.

## Clip 3: d/dx (sec x)

For example, let's use our formula for taking the derivative of $1/v$ to take the derivative of the secant function.

$$
\frac{d}{dx}\sec x = \frac{d}{dx}\frac{1}{\cos x} = \frac{d}{dx}(\cos x)^{-1} = -(\cos x)^{-2}(-\sin x).
$$

This is usually written in a different fashion; there are often many different ways of writing combinations of trigonometric functions. The standard way of writing this is:

$$
\frac{d}{dx}\sec x = -(\cos x)^{-2}(-\sin x) = \frac{\sin x}{\cos^2 x} = \frac{1}{\cos x} \cdot \frac{\sin x}{\cos x} = \sec x\tan x.
$$

This is the preferred form which uses the secant and tangent functions to avoid fractions and negative exponents. As you practice calculus with trigonometric functions you'll need to be aware of equivalent ways of describing the same result.

## Clip 4: d/dx (ln(sec x))

Now let's use the chain rule to take the derivative of $\ln(\sec x)$:

$$
\frac{d}{dx}\bigl(\ln(\sec x)\bigr) = \frac{(\sec x)'}{\sec x} = \frac{\sec x\tan x}{\sec x} = \tan x.
$$

Oddly enough, this strange looking function is not only interesting as a review of the chain rule. The natural log was invented before the exponential function by a man named Napier, exactly in order to evaluate functions like this.

People cared about these functions a lot because they were used in navigation. In order to quickly and accurately multiply sines and cosines together for navigation, Napier used a logarithm. Logarithms were invented long before people knew about exponents, and it was a surprise when it was discovered that they were connected to exponents. The natural log was invented before the log base ten and everything else, exactly for this kind of purpose.

## Clip 5: d/dx (x10 + 8x)6

How do you take the derivative of $(x^{10} + 8x)^6$?

One thing you **don't** do is expand the expression by multiplying $(x^{10} + 8x)$ by itself repeatedly. Instead, we use the chain rule:

$$
\frac{d}{dx}(x^{10} + 8x)^6 = 6(x^{10} + 8x)^5(10x^9 + 8).
$$

**Question**: What form should we leave our answers in?

**Answer**: That's a very important question. If a computer answers a question with 500 million pages of printout, that answer is useless. If for some reason you need your answer in polynomial form you may have to expand $(x^{10} + 8x)^6$ after all. For the exam you may leave your answer in any form as long as it's correct. In particular, it's best not to try to simplify your answer unless you're specifically instructed to.

## Clip 6: The Derivative of Everything?

In the first lecture I promised you that you'd learn to differentiate anything — even something as complicated as

$$
\frac{d}{dx}e^{x\tan^{-1}x}
$$

So let's do it!

$$
\frac{d}{dx}e^{uv} = e^{uv}\frac{d}{dx}(uv) = e^{uv}(u'v + uv').
$$

Substituting $u = x$ and $v = \tan^{-1}x$:

$$
\frac{d}{dx}e^{x\tan^{-1}x} = e^{x\tan^{-1}x}\left(\tan^{-1}x + x\left(\frac{1}{1 + x^2}\right)\right).
$$

## Clip 7: Key Concepts in Differentiation

**The Definition of the Derivative**

The main thing we talked about in the first part of the course was the definition of the derivative; one of our goals has been to understand its meaning. The formula for the derivative is:

$$
\frac{d}{dx}f(x) = f'(x) = \lim_{\Delta x \to 0} \frac{f(x + \Delta x) - f(x)}{\Delta x}.
$$

This is a central focus of this course and you want to be able to recognize this formula in a number of forms.

How might you be asked to use this on a test? Our chief use of this formula occurred while finding specific formulas for derivatives. In fact, we used it to find many of the formulas you might be tested on:

$$
x^n, \quad \sin^{-1}x, \quad \tan^{-1}x, \quad \sin x, \quad \cos x, \quad \tan x, \quad \sec x, \quad e^x, \quad \ln x.
$$

Let's briefly review which functions we used this on, and what other facts we needed in finding our formulas. We used the definition of the derivative to compute formulas for the derivatives of

$$
1/x, \quad x^n, \quad \sin x, \quad \cos x, \quad a^x, \quad u \cdot v, \quad u/v
$$

To complete these calculations we needed to know the derivatives of $\sin x$, $\cos x$ and $a^x$ at $x = 0$. To derive the product and quotient rules we needed to know the slopes of the individual functions $u$ and $v$. It wasn't the definition of the derivative alone that got us these formulas, but in each case it got us to something simpler that we could use to get our formulas. That "getting to something simpler" is the sort of thing you should be able to do on a test.

But don't sit down and memorize the derivations of all those formulas to prepare for the test. What you need to learn is how to use the definition of the derivative to derive a formula for **any** function — the test could ask about $e^x$, or about some other function.

**Limits**

There are also some fundamental limits you should know about for the test.

Recall that any equation can be read in two directions. In the case of the definition of the derivative, reading the equation backward tells us that if we know the slope of the graph of a function, we can find the value of a limit:

$$
\lim_{\Delta x \to 0} \frac{f(x + \Delta x) - f(x)}{\Delta x} = f'(x).
$$

For example, suppose you are asked to find

$$
\lim_{u \to 0} \frac{e^u - 1}{u}.
$$

If you recognize that

$$
\lim_{u \to 0} \frac{e^u - 1}{u} = \left.\frac{d}{du}e^u\right|_{u = 0},
$$

then it's easy to see that the answer is 1. The key is recognizing that $\displaystyle\lim_{u \to 0} \frac{e^u - 1}{u}$ matches the formula $\displaystyle\lim_{\Delta x \to 0} \frac{f(x + \Delta x) - f(x)}{\Delta x}$ when $f(x) = e^x$, $\Delta x = u$, and $x = 0$.

**Implicit Differentiation (continued)**

For the test, you also should be able to use implicit differentiation to derive formulas for derivatives of functions like $\sin^{-1}x$ and $\ln x$. The power of implicit differentiation is that it lets you take a formula and simplify it as much as possible; you're not restricted to writing $y$ as a function of $x$.

For instance, $\sin y = x$ is a much simpler equation than $y = \sin^{-1}x$. The former equation is easy to differentiate implicitly:

$$
(\cos y)y' = 1,
$$

so

$$
y' = \frac{1}{\cos y} = \frac{1}{\sqrt{1 - x^2}}.
$$

(If you're not sure why $\cos(\sin^{-1}x) = \sqrt{1 - x^2}$, draw a right triangle whose "opposite" edge has length $x$ and whose hypotenuse has length 1.)

**Tangent Lines**

Geometrically, a derivative is the slope of a tangent line to a graph. On the test you may be asked to compute the equation of a tangent line, to graph the function $y'$, or to tell whether a function is differentiable by looking at its graph.

The first two types of questions are fairly straightforward, and we really only have one way to answer the third type of question. If a function is differentiable, it must be possible to draw a tangent line at every point on its graph. This means that the limit of the secant lines must be well defined at every point on the graph. And this, in turn, means that the secant lines must have the same limit as they approach the tangent line from the left and from the right.

One way to practice for the test is to graph a function like $y = \ln x$ and then try to draw the graph of $y'$. To do this, first draw a few tangent lines to the graph. Observe what you can about them — are their slopes all positive? All increasing? All the same? Do any tangent lines have slope zero? How steep is the steepest tangent line, or is there no steepest line? Then use that information to graph a curve whose height above the $x$-axis (approximately) equals the slopes of the tangents to the original graph.

Do not expect the graph of the derivative to look like the graph of the function. If possible, check your work by taking the derivative of the function whose graph you looked at.
