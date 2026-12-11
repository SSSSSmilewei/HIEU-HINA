> These notes were written by the HINA Association from the official materials of Course 3, Week 3 (Recommender systems) of Andrew Ng's Machine Learning Specialization. Course © DeepLearning.AI & Stanford Online (Coursera); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Formulas and code follow the official course; on any discrepancy, the official version prevails.

## Recommender Systems: Collaborative and Content-Based Filtering

"Guess you'll like this" on a shopping site, "recommended for you" on a movie platform — behind both lies the same mathematical problem: an extremely sparse rating matrix. A user has seen only a sliver of the movie catalog, yet the system must predict scores for everything unseen. This lecture covers the two mainstream approaches: collaborative filtering (learn latent vectors for users and items straight from the ratings) and content-based filtering (encode user and item attributes into one shared preference space).

### Problem setup

$n_m$ movies and $n_u$ users. The rating matrix $Y$ has $n_m$ rows and $n_u$ columns (**items × users** — the assignment grades by this orientation), with most cells empty; the indicator matrix $R$ marks which cells were actually rated ($r(i,j)=1$). The task is to fill in the blanks: predict the rating $y^{(i,j)}$ user $j$ would give movie $i$, and rank the recommendations accordingly.

### Collaborative filtering: learning the item vectors too

Start from the version where only user vectors must be learned: suppose every movie already comes with content features (romance 0.9, action 0.1, …); for user $j$ learn a preference vector $w_j$ and a bias $b_j$, and the predicted rating is the dot product plus bias, $w_j\cdot x_i+b_j$. Collaborative filtering goes one step further: the features are not given — $x_i$ becomes a parameter too, and structures like "people who liked these two movies tend to like that one" are left for gradient descent to dig out of the data. The cost sums squared error over rated cells, plus L2 regularization:

$$
J = \frac{1}{2}\sum_{(i,j):\,r(i,j)=1}\bigl(w_j\cdot x_i + b_j - y^{(i,j)}\bigr)^2
+ \frac{\lambda}{2}\Bigl(\sum_{i}\lVert x_i\rVert^2 + \sum_{j}\lVert w_j\rVert^2\Bigr)
$$

Gradients come from rated cells only: unrated cells contribute to neither cost nor gradient, and $b_j$ is not regularized. For $x_i$, for instance ($w_j$ and $b_j$ update analogously, with $\lambda$ multiplying $w_j$ in $w_j$'s update):

$$
x_i \leftarrow x_i - \alpha\Bigl(\sum_{j:\,r(i,j)=1}\bigl(w_j\cdot x_i+b_j-y^{(i,j)}\bigr)w_j + \lambda\,x_i\Bigr)
$$

Note that all three parameter groups are updated **simultaneously**: every gradient is computed from the old values before anything is assigned — the same convention as Assignment 5, Task 3:

```python
# one simultaneous gradient step over X, W, b (Assignment 5, Task 3 interface)
def cofilter_step(Y, R, X, W, b, alpha, lam):
    nm, nu, f = len(Y), len(Y[0]), len(X[0])
    gX = [[0.0] * f for _ in range(nm)]
    gW = [[0.0] * f for _ in range(nu)]
    gb = [0.0] * nu
    for i in range(nm):
        for j in range(nu):
            if R[i][j] == 1:                       # gradients from rated cells only
                err = sum(X[i][k] * W[j][k] for k in range(f)) + b[j] - Y[i][j]
                for k in range(f):
                    gX[i][k] += err * W[j][k]
                    gW[j][k] += err * X[i][k]
                gb[j] += err
    for i in range(nm):
        for k in range(f):
            X[i][k] -= alpha * (gX[i][k] + lam * X[i][k])
    for j in range(nu):
        for k in range(f):
            W[j][k] -= alpha * (gW[j][k] + lam * W[j][k])
        b[j] -= alpha * gb[j]                       # b is never regularized
```

### A numeric example

With a single rated cell: $y=5$, $x=2$, $w=1$, $b=0$ ($\lambda=0$). The prediction is $1\times 2+0=2$ and the cost is $J=\tfrac{(2-5)^2}{2}=4.5$. Taking $\alpha=0.1$: the error is $-3$, so the gradient is $-3\times x=-6$ for $w$, $-3\times w=-3$ for $x$, and $-3$ for $b$; the update gives $w=1.6$, $x=2.3$, $b=0.3$, the new prediction is $1.6\times 2.3+0.3=3.98$, and the cost falls to $\tfrac{(3.98-5)^2}{2}\approx 0.52$. Every pass spreads each rated cell's error into its own $x$, $w$, and $b$, always in the direction of "rated cells look more like the truth".

### Mean normalization: rescuing users who never rated

A user $j$ who has never rated anything contributes nothing to the cost, so the optimum has $w_j=0$ — every prediction collapses to $0$, and no ranking is possible. Mean normalization: subtract each movie's average rating $\mu_i$ from $Y$, fit the model on the residuals, and add $\mu_i$ back at prediction time. A rating-less user then receives exactly each movie's average for every movie — impersonal, but far more sensible than all zeros, and a cold start no longer produces an all-zero slate.

### From ratings to clicks: binary feedback

Modern systems rarely see 1–5 stars; the signals are clicks, likes, and watch-through — 0/1 feedback. The one-sentence variant: replace "how high is the rating" with "what is the probability of a positive interaction", swapping squared error for a logistic objective while the skeleton stays the same.

### Content-based filtering: two towers into one preference space

Collaborative filtering's weakness is cold start: a brand-new movie has no ratings, so its latent vector cannot be learned. Content-based filtering instead uses the item's own attributes (genre, year, cast, …) and the user's attributes (watch history, demographics, …), each encoded into a vector by its own neural network — the "two-tower" structure of the official lab. The two towers share the same last-layer dimension, so both outputs land in one preference space, and a user vector scores an item vector by their dot product (or a similarity). The towers can deepen independently, and cross-feature interactions emerge naturally in the vector space; at serving time item vectors are precomputed offline, so a user visit costs a single dot product — far cheaper than modeling pairs one by one.

### Common pitfalls

- **Getting the λ scale wrong**: the gradient's regularization term is $\lambda\,x_i$ (and $\lambda\,w_j$ for users), and $b$ is never regularized; dividing the $\lambda/2$ from the cost by two again breaks agreement with the cost.
- **Transposing Y**: $Y$ is items × users ($n_m$ rows, $n_u$ columns), and the assignment grades by this orientation; a transposed matrix silently corrupts every gradient.
- **Forgetting the simultaneous update**: updating $w$ first and then computing $x$'s gradient with the new $w$ is wrong — all gradients come from the old values.
- **Pushing collaborative filtering through a cold start**: a new user or item has zero ratings, so its latent vector has nothing to learn from; switch to content features, or at least fall back to mean normalization.
- **Accumulating cost on unrated cells**: cells with $r(i,j)=0$ contribute to neither cost nor gradient; skip them in the loops.

### Practice and self-check

Complete Task 3 of [Assignment 5 "K-Means, Anomaly Detection, and Collaborative Filtering"](/workspace/ml/a5-unsupervised) in the workspace (collaborative filtering with simultaneous updates of $X$, $W$, $b$); then return to [this item](/courses/ml/learn/recommender-systems) for the comprehension questions on what collaborative filtering learns from, what mean normalization rescues, and what content-based filtering encodes into the preference space; the final lecture is [Lecture 11: Reinforcement Learning](/courses/ml/learn/reinforcement-learning) (optional).
