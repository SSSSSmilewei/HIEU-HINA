> These notes were written by the HINA Association from the official materials of Course 3, Week 1 (Clustering) of Andrew Ng's Machine Learning Specialization. Course © DeepLearning.AI & Stanford Online (Coursera); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Formulas and code follow the official course; on any discrepancy, the official version prevails.

## K-Means: The Assign-Update Loop

The first two courses dealt with supervised learning, where every sample carries a label $y$. This course turns to unsupervised learning — only features $x$, no labels at all — and K-Means is the workhorse clustering algorithm: given a number of clusters $K$, it groups samples automatically by geometric distance. This lecture walks through all of its parts: the two-step loop, the optimization objective, random initialization, and choosing K, laying the groundwork for anomaly detection and recommender systems.

### Clustering: learning without labels

A clustering problem has inputs but no outputs: given $m$ samples $x^{(1)},\dots,x^{(m)}$, split them into groups that are similar within and distinct between. Typical uses include market segmentation (group customers by purchasing behavior and market to each group), automatic news topic grouping, DNA sequence grouping, and finding galaxy clusters in astronomical data. K-Means proceeds by fixing $K$ clusters, giving each a centroid $\mu_1,\dots,\mu_K$ (the cluster's center), and then alternating two steps: assign every sample to its nearest centroid, then move each centroid to the center of its own cluster.

### The algorithm: a two-step loop

Each iteration does two things. **Assign**: give each sample to its nearest centroid, obtaining the membership $c^{(i)}$; **update**: move each centroid to the mean of its cluster:

$$
c^{(i)} := \arg\min_k\,\bigl\lVert x^{(i)} - \mu_k\bigr\rVert^2, \qquad
\mu_k := \frac{1}{\lvert C_k\rvert}\sum_{i \in C_k} x^{(i)}
$$

```python
# k-means (Lloyd's algorithm), pseudocode form
centroids = random_init(points, K)
for _ in range(iters):
    assign = [nearest_centroid_index(p, centroids) for p in points]  # step 1: assign
    centroids = [cluster_mean(points, assign, k) for k in range(K)]  # step 2: update
```

Two implementation details are pinned down by the assignment: comparing "nearest" only needs squared Euclidean distances (the square root never changes the ordering and costs an extra sqrt), and on ties the smallest centroid index wins. Here is one step in pure Python, with the same function signatures as Assignment 5, Task 1:

```python
# one Lloyd step (same interface as Assignment 5, Task 1)
def assign_clusters(points, centroids):
    out = []
    for p in points:
        best, best_d = 0, None
        for ci, c in enumerate(centroids):
            d = sum((pi - c[j]) ** 2 for j, pi in enumerate(p))  # squared distance
            if best_d is None or d < best_d:
                best, best_d = ci, d  # ties keep the smallest index
        out.append(best)
    return out


def update_centroids(points, assign, k):
    dim = len(points[0])
    sums = [[0.0] * dim for _ in range(k)]
    counts = [0] * k
    for p, a in zip(points, assign):
        counts[a] += 1
        for j in range(dim):
            sums[a][j] += p[j]
    return [[v / counts[ci] for v in sums[ci]] if counts[ci] else None for ci in range(k)]
```

`update_centroids` returns `None` for an empty cluster and leaves the handling to the caller — the assignment's convention is that an empty cluster keeps its old centroid. After `iters` rounds the driver prints the final centroids, each point's cluster index, and the inertia — exactly the `find_closest_centroids` / `compute_centroids` lab.

### The optimization objective: inertia decreases monotonically

K-Means is in fact minimizing a well-defined objective (called inertia in sklearn):

$$
J = \sum_{i=1}^{m}\bigl\lVert x^{(i)} - \mu_{c^{(i)}}\bigr\rVert^2
$$

With the centroids fixed, the assign step gives every point its nearest centroid, which can only lower $J$; with the assignment fixed, the update step moves each centroid to its cluster mean — and the mean is precisely the position minimizing the sum of squared distances, so it too can only lower $J$. Alternating the two steps, $J$ never increases and the algorithm must converge; but the point it converges to is usually a **local** optimum, not the global one.

### Initialization: multiple random restarts, keep the best

Initial centroids are usually $K$ points drawn at random from the samples. With bad luck the algorithm "bites wrong": if both initial centroids land on the same side, one natural cluster gets split in half while the other is swallowed whole, and the converged clustering is poor. The standard remedy is multiple random initializations: run each to convergence, compare inertia, and keep the lowest; the official lab runs 50. This mitigates rather than cures, but it is extremely cost-effective in practice.

### Choosing K, the number of clusters

$K$ is a hyperparameter, not something to be learned. The elbow method: try increasing $K$, plot inertia against $K$, and pick the "elbow" where the curve turns from steep to flat. But the curve often shows no clear elbow, and the decision then falls to the downstream purpose — the course's example is T-shirt sizing: pick 3 sizes if "small, medium, large fits everyone" is the goal, or 5 if extra tiers are worth the prestige. Clustering has no single right answer; it only has to serve the purpose.

### A numeric example

Take 1-D samples $0, 2, 10, 12$ with $K=2$ and initial centroids $0$ and $5$. The first assignment: $0$ and $2$ are closer to centroid $0$ ($|0-0|^2=0$, $|2-0|^2=4$), $10$ and $12$ are closer to $5$, giving clusters $\{0,2\}$ and $\{10,12\}$; at this moment inertia is $0+4+25+49=78$. After the update the centroids move to the cluster means $1$ and $11$, and inertia drops to $1+1+1+1=4$; the second round assigns everything identically, so the run has converged. As for bad initializations: on samples $0, 2, 3, 5$, initial centroids $0$ and $5$ converge to the clean split $\{0,2\}$ and $\{3,5\}$ (inertia $=4$); switching them to $0$ and $3$ locks the run, within two steps, into $\{0\}$ and $\{2,3,5\}$ (inertia $\approx 4.67$) — a lone single-point cluster, precisely the situation multiple restarts are meant to rescue.

### Common pitfalls

- **Unscaled features**: income runs in the tens of thousands while age is two digits, so raw Euclidean distance is dominated by income. Standardize first so every dimension carries comparable weight.
- **Dividing by zero on an empty cluster**: some round leaves a cluster with no points, and taking its mean crashes. By the assignment's convention, an empty cluster keeps its old centroid.
- **Picking K by "accuracy"**: clustering has neither labels nor accuracy; choose K by the elbow method plus downstream purpose.
- **Running a single initialization**: local optima can be genuinely bad — restart randomly several times and keep the run with the lowest inertia.
- **Taking square roots before comparing**: the root never changes the ordering, adds float noise, and wastes time — compare squared distances.
- **Comparing inertia across different K**: inertia decreases monotonically as $K$ grows, creating the illusion that "bigger K is always better"; inertia is only for comparing initializations at the same K.

### Practice and self-check

Complete Task 1 of [Assignment 5 "K-Means, Anomaly Detection, and Collaborative Filtering"](/workspace/ml/a5-unsupervised) in the workspace (Lloyd iterations from given initial centroids); then return to [this item](/courses/ml/learn/kmeans) for the 3 comprehension questions on the two-step loop and inertia; afterwards move on to [Lecture 9: Anomaly Detection](/courses/ml/learn/anomaly-detection).
