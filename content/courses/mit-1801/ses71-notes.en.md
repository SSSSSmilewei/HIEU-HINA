# Integrals Involving Secant, Cosecant and Cotangent

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Review of Trigonometric Identities

We've talked about trig integrals involving the sine and cosine functions. Now we'll look at trig functions like secant and tangent. Here's a quick review of their definitions:

$$
\sec x = \frac{1}{\cos x}, \qquad \tan x = \frac{\sin x}{\cos x}, \qquad \csc x = \frac{1}{\sin x}, \qquad \cot x = \frac{\cos x}{\sin x}.
$$

When you put a "co" in front of the name of the function, that exchanges the roles of sine and cosine in that function.

We have the following identities:

$$
\sec^2x = 1 + \tan^2x, \qquad \frac{d}{dx}\tan x = \sec^2x, \qquad \frac{d}{dx}\sec x = \sec x\tan x.
$$

We can verify these using familiar trig identities involving $\sin x$ and $\cos x$:

$$
\sec^2x = \frac{1}{\cos^2x} = \frac{\cos^2x + \sin^2x}{\cos^2x} = 1 + \tan^2x.
$$

This is the main trig identity behind what we'll do today.

$$
\frac{d}{dx}\tan x = \frac{d}{dx}\left(\frac{\sin x}{\cos x}\right) = \frac{(\cos x)(\cos x) - (\sin x)(-\sin x)}{\cos^2x} \;(\text{quotient rule}) = \frac{\cos^2x + \sin^2x}{\cos^2x} = \frac{1}{\cos^2x} = \sec^2x.
$$

From this we get our first integral of the day:

$$
\int \sec^2x\,dx = \tan x + c.
$$

$$
\frac{d}{dx}\sec x = \frac{d}{dx}\frac{1}{\cos x} = \frac{0 - (-\sin x)}{\cos^2x} = \frac{\sin x}{\cos^2x} = \tan x\sec x.
$$

Should we ever need an antiderivative of $\tan x\sec x$ we now have one.

(*Translator's note: the original labels the step where the derivative of $\tan x$ is computed as "chain rule"; what is actually used is the quotient rule, and the translation corrects this.*)

## Clip 2: Integral of Tangent

How do we integrate one of these trig functions if we can't work backward from a derivative we already know?

$$
\int \tan x\,dx = \int \frac{\sin x}{\cos x}\,dx.
$$

If you're working an integral like this and you see a trig function, it's good to look around and see if you can also find the derivative of that trig function. We make the substitution:

$$
u = \cos x, \qquad du = -\sin x\,dx,
$$

and rewrite our integral as:

$$
\int \tan x\,dx = \int \frac{\sin x\,dx}{\cos x} = \int \frac{-du}{u} = -\ln|u| + c,
$$

That is:

$$
\int \tan x\,dx = -\ln|\cos x| + c.
$$

You'll find tables of formulas like this in the back of most textbooks. In addition, there is a certain amount of memorization that goes on in calculus; this is the kind of thing that you probably want to memorize.

## Clip 3: Integral of Secant

$$
\int \sec x\,dx = ?
$$

This calculation is not as straightforward as the one for the tangent function. What we need to do is add together the formulas for the derivatives of the secant and tangent functions:

$$
\frac{d}{dx}(\sec x + \tan x) = \sec^2x + \sec x\tan x = (\sec x)(\sec x + \tan x).
$$

Notice that $\sec x + \tan x$ appears on both sides of the equation here. If we let $u = \sec x + \tan x$ and substitute, our equation becomes:

$$
u' = u \cdot \sec x.
$$

Which tells us that:

$$
\sec x = \frac{u'}{u}.
$$

We've seen this before; this is called the **logarithmic derivative**:

$$
\frac{u'}{u} = \frac{d}{dx}\ln(u).
$$

Putting this all together in order, we get:

$$
\sec x = \frac{u'}{u} \;(u = \sec x + \tan x) = \frac{d}{dx}\ln u \;\Longrightarrow\; \sec x = \frac{d}{dx}\ln(\sec x + \tan x).
$$

Integrating both sides, we get:

$$
\int \sec x\,dx = \ln(\sec x + \tan x) + c.
$$

(It is generally written $\ln|\sec x + \tan x| + c$, so that it also holds on intervals where $\sec x + \tan x < 0$.)

By taking the derivative of exactly the right function and looking at the results in the right way we got the formula we needed. You won't be expected to do this yourself in this class.

## Clip 4: Summary of Trig Integration

We now know the following facts about trig functions and calculus:

$$
\begin{array}{lll}
\sec x = \dfrac{1}{\cos x} & \tan x = \dfrac{\sin x}{\cos x} & \sin^2x + \cos^2x = 1 \\[2ex]
\csc x = \dfrac{1}{\sin x} & \cot x = \dfrac{\cos x}{\sin x} & \sec^2x = 1 + \tan^2x \\[2ex]
\dfrac{d}{dx}\tan x = \sec^2x & \dfrac{d}{dx}\sec x = \sec x\tan x & \displaystyle\int \tan x\,dx = -\ln|\cos x| + c \\[2ex]
\dfrac{d}{dx}\sin x = \cos x & \dfrac{d}{dx}\cos x = -\sin x & \displaystyle\int \sec x\,dx = \ln(\sec x + \tan x) + c
\end{array}
$$

We've also seen several useful integration techniques, including methods for integrating any function of the form $\sin^nx\cos^mx$. At this point we have the tools needed to integrate most trigonometric polynomials.

**Example**: $\displaystyle\int \sec^4x\,dx$.

We can get rid of some factors of $\sec x$ using the identity $\sec^2x = 1 + \tan^2x$. This is a particularly good idea because $\sec^2x$ is the derivative of $\tan x$:

$$
\int \sec^4x\,dx = \int (1 + \tan^2x)\sec^2x\,dx.
$$

Using the substitution $u = \tan x$, $du = \sec^2x\,dx$, we get:

$$
\int \sec^4x\,dx = \int (1 + u^2)\,du = u + \frac{u^3}{3} + c = \tan x + \frac{\tan^3x}{3} + c.
$$
