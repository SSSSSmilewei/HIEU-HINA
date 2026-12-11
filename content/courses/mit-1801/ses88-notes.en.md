# Examples of L'Hospital's Rule

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Limit of sin(5x)/sin(2x)

This is similar to an example we saw earlier in the course. Here $f(x) = \sin 5x$, $g(x) = \sin 2x$, and $a = 0$. Since $f(a) = g(a) = \sin 0 = 0$, we can apply L'Hospital's rule and find this limit:

$$
\lim_{x \to 0} \frac{\sin 5x}{\sin 2x} = \lim_{x \to 0} \frac{5\cos 5x}{2\cos 2x} \;(\text{L'Hôpital}) = \frac{5\cos(5 \cdot 0)}{2\cos(2 \cdot 0)} = \frac52.
$$

## Clip 2: Repeating L&rsquo;Hospital&rsquo;s Rule

This example illustrates the superiority of Version 1 of L'Hospital's rule; it works even if $g'(a) = 0$.

In this case, $f(x) = \cos x - 1$, $g(x) = x^2$, and $a = 0$. We're trying to find:

$$
\lim_{x \to 0} \frac{\cos x - 1}{x^2}.
$$

We can easily verify that $f(a) = g(a) = 0$.

We apply L'Hospital's rule:

$$
\lim_{x \to 0} \frac{\cos x - 1}{x^2} = \lim_{x \to 0} \frac{-\sin x}{2x}.
$$

Notice that $\dfrac{-\sin x}{2x}$ is undefined when $x = 0$; it's of the type $\dfrac00$. That's OK; this version of L'Hospital's rule still works when $g'(a) = 0$; it works as long as $\displaystyle\lim_{x \to a} \frac{f'(x)}{g'(x)}$ exists.

We need to find $\displaystyle\lim_{x \to 0} \frac{-\sin x}{2x}$. We can do that by applying L'Hospital's rule again!

$$
\lim_{x \to 0} \frac{-\sin x}{2x} = \lim_{x \to 0} \frac{-\cos x}{2}.
$$

All together, the calculation looks like:

$$
\lim_{x \to 0} \frac{\cos x - 1}{x^2} = \lim_{x \to 0} \frac{-\sin x}{2x} \;(\text{L'Hôpital}) = \lim_{x \to 0} \frac{-\cos x}{2} \;(\text{L'Hôpital}) = \frac{-\cos 0}{2} = -\frac12.
$$

Notice that we only know that the hypotheses of L'Hospital's rule hold for our problem when we reach the end and get the limit. The theorem says that L'Hospital's rule only works if the limit exists, and we find out that the limit exists by using L'Hospital's rule to calculate it. This is logically somewhat subtle, but in practice the theorem works very well.

**Question**: Why does the limit have to exist? Isn't it just the derivative that has to exist?

**Answer**: No, we need the derivative of the numerator, the derivative of the denominator and the limit to exist.

Surprisingly enough, we don't need $f'(a)$ to exist; we're working with limits as $x$ approaches $a$, so what happens when $x = a$ doesn't necessarily matter to us. Once again we're using limits to get close to something that's not defined at the exact value $x = a$.

If any one of the three limits $\displaystyle\lim_{x \to a} f'(x)$, $\displaystyle\lim_{x \to a} g'(x)$, and $\displaystyle\lim_{x \to a} \frac{f'(x)}{g'(x)}$ does not exist, then we can't apply L'Hospital's rule. This is because the theorem we used to prove the rule works might not be true if these limits are undefined.

To get a little ahead of ourselves, notice that in:

$$
\lim_{x \to \infty} xe^{-x}
$$

the limit $\displaystyle\lim_{x \to \infty} x$ is undefined (it's infinite). Nevertheless, L'Hospital's rule will apply here (see the extension in Clip 4).

## Clip 3: Comparison With Approximation

We just used L'Hospital's rule to show that:

$$
\lim_{x \to 0} \frac{\cos x - 1}{x^2} = -\frac12.
$$

Let's compare that to what we get using the method of approximations, replacing the functions involved with their linear or quadratic approximations.

In the example of $\displaystyle\lim_{x \to 0} \frac{\sin 5x}{\sin 2x}$, we would use the linear approximation $\sin u \approx u$ for $u$ near 0 to get, for $x$ near 0,

$$
\frac{\sin 5x}{\sin 2x} \approx \frac{5x}{2x} = \frac52.
$$

Since the approximation $\sin u \approx u$ becomes exact as $u$ approaches 0, we could then conclude that:

$$
\lim_{x \to 0} \frac{\sin 5x}{\sin 2x} = \frac52.
$$

To use this method to find

$$
\lim_{x \to 0} \frac{\cos x - 1}{x^2},
$$

we would approximate $\dfrac{\cos x - 1}{x^2}$ by

$$
\frac{(1 - x^2/2) - 1}{x^2} = \frac{-x^2/2}{x^2} = -\frac12.
$$

Again the approximation becomes exact as $x$ approaches 0, so:

$$
\lim_{x \to 0} \frac{\cos x - 1}{x^2} = -\frac12.
$$

The method of approximation gives us the same result as L'Hospital's rule, as it should. Both methods are valid and they both involve about the same amount of work. The approximation we used for the cosine function is related to the second derivative of $\cos x$, and we had to find the second derivative of $\cos x$ when we applied L'Hospital's rule.

## Clip 4: Extensions of L&rsquo;Hospital&rsquo;s Rule

Our first version of L'Hospital's rule told us that:

$$
\lim_{x \to a} \frac{f(x)}{g(x)} = \lim_{x \to a} \frac{f'(x)}{g'(x)},
$$

provided that $f(a) = g(a) = 0$ and $\displaystyle\lim_{x \to a} \frac{f'(x)}{g'(x)}$ exists.

We've seen that we can get nearly equivalent results by replacing $f(x)$ and $g(x)$ by linear or quadratic approximations. L'Hospital's rule is superior to the method of approximation because it works better in some situations.

It turns out that L'Hospital's rule works even under the following conditions:

- $a = \pm\infty$;
- both $f(x)$ and $g(x)$ approach $\pm\infty$;
- $\displaystyle\lim_{x \to a} \frac{f'(x)}{g'(x)} = \pm\infty$.

In other words, L'Hospital's rule works not just in the $\dfrac00$ case but also when you're taking a limit of the form $\dfrac\infty\infty$. It will give us the right answer if $\dfrac{f'(x)}{g'(x)}$ approaches $-\infty$, $\infty$ or some finite number. It fails if $\dfrac{f'(x)}{g'(x)}$ oscillates wildly, but we don't encounter those conditions in this class; L'Hospital's rule handles everything we could expect it to handle, and it's easy to use.
