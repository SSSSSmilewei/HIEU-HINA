> These notes were written by the HINA Association from the official materials of Course 1, Week 2 (Regression with multiple input variables) of Andrew Ng's Machine Learning Specialization. Course © DeepLearning.AI & Stanford Online (Coursera); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Formulas and code follow the official course; on any discrepancy, the official version prevails.

## Linear Regression: Cost Function, Gradient Descent, and Feature Scaling

This lecture completes machine learning's most fundamental loop: define a model → define a cost (how wrong the model is) → improve it iteratively with gradient descent. The linear-regression model is just a straight line, but every part of its training machinery — cost function, gradients, learning rate, convergence checks, feature scaling — reappears unchanged in the neural networks later, which is why the course places it in Week 2 as the opening move.

### Model and cost function

The univariate linear-regression model is $f_{w,b}(x) = wx + b$: fit the data with a line. How good the parameters $w$ (weight) and $b$ (bias) are is quantified by the cost function. The course uses squared error (halved) averaged over $m$ samples:

$$
J(w, b) = \frac{1}{2m}\sum_{i=1}^{m}\left(f_{w,b}(x^{(i)}) - y^{(i)}\right)^2
$$

Why the factor $\tfrac{1}{2}$? Purely so that differentiation cancels the 2 from the square and the gradient comes out clean. This cost is a bowl-shaped convex function of the parameters with a single minimum — exactly the property that makes gradient descent safe to use.

### Gradient descent: walk downhill

Each gradient-descent step nudges the parameters toward the steepest downhill direction:

$$
w \leftarrow w - \alpha\,\frac{\partial J}{\partial w}, \qquad b \leftarrow b - \alpha\,\frac{\partial J}{\partial b}
$$

$$
\frac{\partial J}{\partial w} = \frac{1}{m}\sum_{i=1}^{m}\left(f_{w,b}(x^{(i)}) - y^{(i)}\right)x^{(i)}, \qquad \frac{\partial J}{\partial b} = \frac{1}{m}\sum_{i=1}^{m}\left(f_{w,b}(x^{(i)}) - y^{(i)}\right)
$$

Two implementation points: **simultaneous updates** — compute all new parameters before assigning any of them, never update $w$ first and then use the new $w$ to compute $b$'s gradient; and the **learning rate $\alpha$** — too large overshoots the valley (the loss oscillates or diverges), too small crawls. The official advice is to step down through orders of magnitude (…0.1, 0.03, 0.01…) and watch the loss curve descend steadily.

```python
# batch gradient descent for linear regression (official lab, pure-python form)
w, b = 0.0, 0.0
for _ in range(iters):
    err = [w * x[i] + b - y[i] for i in range(m)]     # per-sample errors
    dw = sum(e * x[i] for i, e in enumerate(err)) / m # dJ/dw
    db = sum(err) / m                                  # dJ/db
    w, b = w - alpha * dw, b - alpha * db              # update simultaneously
```

### Multiple features, feature scaling, and polynomials

Real data has more than one feature (house price: size, bedrooms, age…), so the model generalizes to $f_{\mathbf{w},b}(\mathbf{x}) = \mathbf{w}\cdot\mathbf{x} + b$ — the gradient formulas keep their shape, with $w$ becoming a vector. Multiple features raise two new issues:

- **Mismatched scales**: size runs in the hundreds while bedroom counts are single digits, squashing the loss contours into a long, narrow ellipse that forces gradient descent into zig-zag paths. The fix is feature scaling: standardize each column with $x_j \leftarrow \dfrac{x_j - \mu_j}{\sigma_j}$, which rounds the contours and speeds convergence by orders of magnitude.
- **Straight lines are too straight**: to fit curves, engineer new features — expand $x$ into $(x,\, x^2)$ for polynomial regression. The engineered $x^2$ has an even wilder scale, so scale before anything else.

### A numeric example

With a single sample $x=2$, $y=4$ and $w=1$, $b=1$: the prediction is $f(2)=3$, the cost is $J=\tfrac{(3-4)^2}{2}=0.5$, and the gradient is $\tfrac{\partial J}{\partial w} = (3-4)\times 2 = -2$. One update with $\alpha=0.1$: $w \leftarrow 1-0.1\times(-2) = 1.2$ — the cost went down, because the negative gradient pushed $w$ in the error-reducing direction. Assignment 1, Task 1 asks you to code exactly this loop and print the cost at every step.

### Common pitfalls

- **Dropping $\tfrac{1}{2}$ or $\tfrac{1}{m}$**: neither moves the location of the optimum, but both destroy the "feel" of the learning rate — copy the official formulas, don't improvise coefficients.
- **Asynchronous updates**: updating $w$ first and then using the new $w$ for $db$ is the most common beginner bug.
- **Loss not falling? Crank $\alpha$**: check the gradient formulas first; only if the formulas are right and the loss rises is $\alpha$ genuinely too large.
- **Tuning hyperparameters on the test set**: $\alpha$, polynomial degree, and scaling statistics are tuned on training/validation data only — the test set is touched once, at the very end.
- **Re-computing scaling statistics on validation/test data**: the mean and std come from the training set and are merely applied elsewhere; recomputing them leaks information.

### Practice and self-check

Complete the 3 problems of [Assignment 1 "Linear and Polynomial Regression"](/workspace/ml/a1-regression) in the workspace: univariate gradient descent, multivariate regression (with z-score scaling), and polynomial feature regression. The comprehension questions on this item test your grasp of cost, gradients, and the learning rate; afterwards, read [Lecture 6: Model Evaluation](/courses/ml/learn/model-evaluation) to see the full train/validation/test loop.
