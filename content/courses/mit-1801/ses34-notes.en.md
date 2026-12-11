# Introduction to the Mean Value Theorem

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Description of the Mean Value Theorem

The **mean value theorem** is a little theoretical, and will allow us to introduce the idea of integration in a few lectures. Integration is the subject of the second half of this course. We'll use the abbreviation "MVT" when discussing it.

Colloquially, the MVT theorem tells you that if you fly 3,000 kilometers in 6 hours, at some time during the flight you will be traveling at a speed of 500 kilometers per hour. (Because your average speed is 500 km/hr.)

The reason it's called the "mean value theorem" is because the word "mean" is the same as the word "average".

In math symbols, it says:

$$
\frac{f(b) - f(a)}{b - a} = f'(c) \qquad (\text{for some } c，a < c < b),
$$

Provided that $f$ is differentiable on $a < x < b$, and continuous on $a \le x \le b$.

**Geometric proof of the MVT:** Consider the graph of $f(x)$. Here, $\dfrac{f(b) - f(a)}{b - a}$ is the slope of a secant line joining the points $(a, f(a))$ and $(b, f(b))$, and $f'(c)$ is the slope of a tangent line. We need to show that somewhere between $a$ and $b$ there's a point on the graph $(c, f(c))$ whose tangent line has the same slope as that secant line.

> Figure 1: Illustration of the Mean Value Theorem: the secant line of the graph from $a$ to $b$, and a tangent line at some point $c$ between $a$ and $b$ parallel to the secant (with slope $f'(c)$).

Take (dotted) lines parallel to the secant line, as in Fig. 1, and shift them up from below the graph until one of them first touches the portion of the graph that lies between $a$ and $b$. If it does not touch, start with a dotted line above the graph and move it down until it touches.

When reading a proof, you should always be thinking about why the hypotheses are necessary. Would the proof still work if the function were discontinuous or if it were not differentiable?

We need the hypothesis that $f$ is continuous, because if you could sit still for six hours and then instantly teleport 3,000 km there would never be a time at which you were traveling 500 km/hour. The mean value theorem can't make any guarantees about discontinuous functions.

What if the function isn't differentiable? Suppose $f(x) = |x|$. Then the dotted line always touches the graph first at $x = 0$, no matter what its slope is (see Fig. 2). Even though $f$ is differentiable everywhere except $x = 0$, the mean value theorem still doesn't work here; we need $f'(x)$ to exist at all $x$ between $a$ and $b$.

> Figure 2: The graph of $y = |x|$ with a secant line. (One bad point ruins the proof.)

**Question:** What if the line parallel to the secant line touches the graph in more than one point?

**Answer:** The more the merrier! The graph could wiggle a lot of times and the line could touch in ten places, or $f$ could be constant and the line could touch every point on the graph at once. In mathematics, when we claim something is true for one point we don't necessarily mean that it isn't true for others.

The fact that this point exists is a touchy point; we can see why it ought to exist but we didn't really prove that it does. The formal proof has to do with the existence of tangent lines and uses more analysis than we can do in this class.

## Clip 2: Consequences of the Mean Value Theorem

The first thing we apply the MVT to is graphing, but we'll see later that this is significant in all the rest of calculus.

- If $f' > 0$ then $f$ is increasing.
- If $f' < 0$ then $f$ is decreasing.
- If $f' = 0$ then $f$ is constant.

We told you that the first two of these are true, but we didn't prove them. We can now prove them using the MVT.

**Proof:** The mean value theorem tells us that, for some $c$ between $a$ and $b$,

$$
\frac{f(b) - f(a)}{b - a} = f'(c).
$$

For the purposes of this proof we'll assume that $b > a$. We write the equation for the MVT "backwards" because we want to use information about $f'$ to get information about $f$.

We manipulate the equation to get

$$
f(b) - f(a) = f'(c)(b - a) \;\Longrightarrow\; f(b) = f(a) + f'(c)(b - a).
$$

This new form of the MVT will let us check these three facts.

Since $a < b$, $b - a > 0$, and the sign of $f'(c)(b - a)$ is completely determined by the sign of $f'(c)$.

- If $f'(c) > 0$ then $f(b) > f(a)$.
- If $f'(c) < 0$ then $f(b) < f(a)$.
- If $f'(c) = 0$ then $f(b) = f(a)$.

These facts may seem obvious, but they are not. The definition of the derivative is written in terms of infinitesimals. It's not a sure thing that these infinitesimals have anything to do with the large scale behavior of the function. Before, we were saying that the difference quotient was **approximately** equal to the derivative. Now we're saying that it's **exactly** equal to a derivative. (Although we don't know at what point that derivative should be taken.)
