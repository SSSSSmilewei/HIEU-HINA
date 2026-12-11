# Operations on Power Series

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Power Series Multiplication

Once you have one power series, there are ways to get new power series from it. One thing you can do is multiply — can we use power series to multiply $x$ by $\sin(x)$?

We have a power series for $\sin(x)$:

$$
\sin(x) = x - \frac{x^3}{3!} + \frac{x^5}{5!} - \frac{x^7}{7!} + \cdots
$$

Can we get one for $x$? Yes!

$$
x = 0 + x + 0x^2 + 0x^3 + 0x^4 + \cdots
$$

We can treat power series just like polynomials and multiply them together:

$$
x \cdot \sin(x) = x \cdot \left(x - \frac{x^3}{3!} + \frac{x^5}{5!} - \frac{x^7}{7!} + \cdots\right) = x^2 - \frac{x^4}{3!} + \frac{x^6}{5!} - \frac{x^8}{7!} + \cdots
$$

The radius of convergence will be the smaller of the two radii of convergence; in this case, $R = \infty$.

Power series multiplication is just like polynomial multiplication. It can get tedious if you're dealing with a lot of terms, but this example was pretty simple.

Notice that we just multiplied two odd functions, $\sin x$ and $x$, and so their product is even. That's reflected in the fact that all the terms in the power series expansion of $x\sin(x)$ have even degree. For an odd function, like $\sin(x)$, all the terms in the power series have odd degree. In general, the power series of an even function has only even degree terms, and the power series of an odd function consists entirely of odd degree terms.

**Question**: Why is the radius of convergence the smaller of the two radii?

**Answer**: If $|x|$ is larger than the smaller radius of convergence, then one of your functions isn't defined at $x$ (its series diverges), so you can't expect multiplication by that function to make sense.

## Clip 2: Derivative of a Power Series

We can differentiate power series. For example, $\cos(x) = \sin'(x)$, so we can find a power series for $\cos(x)$ by differentiating the power series for $\sin(x)$ term by term — the same way we differentiate polynomials:

$$
\sin(x) = x - \frac{x^3}{3!} + \frac{x^5}{5!} - \frac{x^7}{7!} + \cdots
$$

$$
\cos(x) = \sin'(x) = 1 - 3\frac{x^2}{3!} + 5\frac{x^4}{5!} - 7\frac{x^6}{7!} + \cdots = 1 - \frac{x^2}{2!} + \frac{x^4}{4!} - \frac{x^6}{6!} + \cdots
$$

Notice how $3\dfrac{x^2}{3!}$ became $\dfrac{x^2}{2!}$ when we canceled the 3's. This happens with each term of the power series.

The radius of convergence of the derivative of a power series is the same as the radius of convergence of the power series you started with. Here, $R = \infty$.

(*Translator's note: The original text says $R = 1$ here; the series for $\sin x$ has infinite radius of convergence, so the one for $\cos x$ does too. This has been corrected in the translation.*)

Of course, you could get this same formula using Taylor's formula and the derivatives of the cosine function.

## Clip 3: Integral of a Power Series

We can multiply, add, and differentiate power series. Can we integrate them? Yes; as you'd expect, integration of power series is very similar to integration of polynomials. We'll use integration to find a power series expansion for the function

$$
\ln(1 + x) = \int_0^x \frac{dt}{1 + t} \qquad (x > -1)
$$

given by this equation.

We know that:

$$
\frac{1}{1 + t} = 1 - t + t^2 - t^3 + \cdots
$$

So:

$$
\ln(1 + x) = \int_0^x (1 - t + t^2 - t^3 + \cdots)\,dt = \left[t - \frac{t^2}{2} + \frac{t^3}{3} - \frac{t^4}{4} + \cdots\right]_0^x = x - \frac{x^2}{2} + \frac{x^3}{3} - \frac{x^4}{4} + \cdots
$$

Because we began with a power series whose radius of convergence was 1, the radius of convergence of the result will also be 1. This reflects the fact that $\ln(1 + x)$ is undefined for $x \le -1$.

**Question**: If you only use positive values of $x$, is there still a radius of convergence?

**Answer**: Yes. If $x > 1$, the numerators $x, x^2, x^3, x^4, \ldots$ are increasing exponentially, while the denominators $1, 2, 3, 4, \ldots$ only grow linearly. So as $n$ goes to infinity, $\dfrac{x^n}{n}$ will also go to infinity. If the terms of a series go to infinity, then the series diverges.

Euler used this kind of power series expansion to calculate natural logarithms much more efficiently than was previously possible.

## Clip 4: Substitution of Power Series

We can find the power series of $e^{-t^2}$ by starting with the power series for $e^x$ and making the substitution $x = -t^2$:

$$
e^x = 1 + x + \frac{x^2}{2!} + \frac{x^3}{3!} + \cdots \qquad (R = \infty),
$$

$$
e^{-t^2} = 1 + (-t^2) + \frac{(-t^2)^2}{2!} + \frac{(-t^2)^3}{3!} + \cdots = 1 - t^2 + \frac{t^4}{2!} - \frac{t^6}{3!} + \cdots
$$

The signs of the terms alternate, the powers are all even, and the denominators are the factorials shown. The radius of convergence is infinity.

## Clip 5: Power Series Expansion of the Error Function

Several times in this course we've seen the **error function**:

$$
\operatorname{erf}(x) = \frac{2}{\sqrt\pi}\int_0^x e^{-t^2}\,dt.
$$

(The factor $\dfrac{2}{\sqrt\pi}$ guarantees that $\displaystyle\lim_{x \to \infty} \operatorname{erf}(x) = 1$.) This function is very important in probability theory, but we don't have a conventional algebraic description of it.

Because we can integrate power series and know that

$$
e^{-t^2} = 1 - t^2 + \frac{t^4}{2!} - \frac{t^6}{3!} + \cdots \qquad (R = \infty),
$$

we can now find a power series expansion for the error function:

$$
\operatorname{erf}(x) = \frac{2}{\sqrt\pi}\int_0^x e^{-t^2}\,dt = \frac{2}{\sqrt\pi}\int_0^x \left(1 - t^2 + \frac{t^4}{2!} - \frac{t^6}{3!} + \cdots\right)dt = \frac{2}{\sqrt\pi}\left[t - \frac{t^3}{3} + \frac{t^5}{5 \cdot 2!} - \frac{t^7}{7 \cdot 3!} + \cdots\right]_0^x = \frac{2}{\sqrt\pi}\left(x - \frac{x^3}{3} + \frac{x^5}{5 \cdot 2!} - \frac{x^7}{7 \cdot 3!} + \cdots\right).
$$

To get this to look exactly like a power series, we would distribute the factor $\dfrac{2}{\sqrt\pi}$ across the sum, multiplying it by each term of the series. However, that's not strictly necessary.

This turns out to be a very good way to compute the value of the error function; your calculator probably uses this method.
