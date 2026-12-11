# Advanced Examples of L'Hôpital's Rule

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: The Indeterminate Form 00

We next consider the limit:

$$
\lim_{x \to 0^+} x^x.
$$

Can we compute this?

There are many different indeterminate forms; $x^x$ is one of the simpler examples. In this case, because $x$ is a moving exponent, we can use a trick to evaluate the limit.

Since we have a moving exponent, we will use base $e$. We rewrite our original expression as follows:

$$
x^x = e^{x\ln x}.
$$

Now we can focus our attention on the exponent:

$$
\lim_{x \to 0^+} x\ln x = \lim_{x \to 0^+} \frac{\ln x}{1/x} = \lim_{x \to 0^+} \frac{1/x}{-1/x^2} \;(\text{L'Hôpital}) = \lim_{x \to 0^+} (-x) = 0.
$$

Therefore,

$$
\lim_{x \to 0^+} x^x = \lim_{x \to 0^+} e^{x\ln x} = e^0 = 1.
$$

This was relatively easy to calculate because we have so many powerful tools to work with.

## Clip 2: Limit of sin(x)/(x2)

If we apply L'Hôpital's rule to this problem we get:

$$
\lim_{x \to 0} \frac{\sin x}{x^2} = \lim_{x \to 0} \frac{\cos x}{2x} \;(\text{L'Hôpital}) = \lim_{x \to 0} \frac{-\sin x}{2} \;(\text{L'Hôpital}) = 0.
$$

If we instead apply the linear approximation method and plug in $\sin x \approx x$, we get:

$$
\frac{\sin x}{x^2} \approx \frac{x}{x^2} = \frac1x.
$$

We then conclude that:

$$
\lim_{x \to 0^+} \frac{\sin x}{x^2} = \infty, \qquad \lim_{x \to 0^-} \frac{\sin x}{x^2} = -\infty.
$$

There's something fishy going on here. What's wrong?

**Student:** L'Hôpital's rule wasn't applied correctly the second time.

That's correct; $\displaystyle\lim_{x \to 0} \frac{\cos x}{2x}$ is of the form $\dfrac10$, not $\dfrac00$ or some other indeterminate form.

This is where you have to be careful when using L'Hôpital's rule. You have to verify that you have an indeterminate form like $\dfrac00$ or $\dfrac\infty\infty$ before applying the rule. The moral of the story is: look before you L'Hôp.

Also, don't use L'Hôpital's rule as a crutch. If we want to evaluate

$$
\lim_{x \to \infty} \frac{x^5 - 2x^4 + 1}{x^4 + 2},
$$

we can apply L'Hôpital's rule four times, or we could divide the numerator and denominator by $x^5$ to conclude:

$$
\lim_{x \to \infty} \frac{x^5 - 2x^4 + 1}{x^4 + 2} = \lim_{x \to \infty} \frac{1 - 2/x + 1/x^5}{1/x + 2/x^5} = \frac{1}{0^+} = \infty.
$$

After enough practice with rates of growth, we can calculate this limit almost instantly:

$$
\lim_{x \to \infty} \frac{x^5 - 2x^4 + 1}{x^4 + 2} \sim \lim_{x \to \infty} \frac{x^5}{x^4} = \infty.
$$

## Clip 3: L&rsquo;Hospital&rsquo;s Rule, Continued

In keeping with the spirit of "dealing with infinity", we look at an application of L'Hôpital's rule to a limit of the form $\dfrac\infty\infty$. In other words, as $x$ approaches $a$ we have:

- $f(x) \to \infty$;
- $g(x) \to \infty$;
- $\dfrac{f'(x)}{g'(x)} \to L$,

and so we can conclude that:

$$
\lim_{x \to a} \frac{f(x)}{g(x)} = L.
$$

(Recall that $a$ and $L$ may be infinite.)

**Rates of Growth**

We apply this to "rates of growth"—the study of how rapidly functions increase. We know that the functions $\ln x$ and $x^2$ both go to infinity as $x$ goes to infinity, and that $x^2$ increases much more rapidly than $\ln x$. We can formalize this idea as follows:

If $f(x) > 0$ and $g(x) > 0$ as $x$ approaches infinity, then

$$
f(x) \ll g(x) \quad (x \to \infty) \qquad \text{means} \qquad \lim_{x \to \infty} \frac{f(x)}{g(x)} = 0.
$$

(Read $f(x) \ll g(x)$ as "$f(x)$ is a lot less than $g(x)$".) In our example, $f(x) = \ln x$ and $g(x) = x^2$. If we use L'Hôpital's rule to evaluate $\displaystyle\lim_{x \to \infty} \frac{f(x)}{g(x)} = \lim_{x \to \infty} \frac{\ln x}{x^2}$, we get:

$$
\lim_{x \to \infty} \frac{\ln x}{x^2} = \lim_{x \to \infty} \frac{1/x}{2x} = \lim_{x \to \infty} \frac{1}{2x^2} = 0.
$$

We conclude that $\ln x \ll x^2$ as $x \to \infty$.

If $p > 0$, then

$$
\ln x \ll x^p \ll e^x \ll e^{x^2} \qquad (x \to \infty).
$$

**Rates of Decay**

"Rates of decay" are the rates at which functions tend to 0 as $x$ goes to infinity. Again our new notation comes in handy; if $p > 0$, then:

$$
\frac{1}{\ln x} \gg \frac{1}{x^p} \gg e^{-x} \gg e^{-x^2} \qquad (x \to \infty).
$$
