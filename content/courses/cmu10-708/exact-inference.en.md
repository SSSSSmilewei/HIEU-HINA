# Exact Inference: Variable Elimination and Belief Propagation

> This page follows the official CMU 10-708 lecture notes (Spring 2019, Lecture 4, Exact Inference, © the CMU 10-708 course staff and SAILING Lab). The Chinese translation was machine-assisted and human-revised; technical terms, formulas and code correspond paragraph by paragraph, and the English original is authoritative. This unofficial translation is for internal, non-commercial study only.

## What queries does inference answer

Previous lectures settled "representation": a graphical model $M$ (Bayesian network or Markov random field) defines a distribution $P_M$ that satisfies a given set of conditional independencies. This lecture turns to the second fundamental question — **inference**: answering probability queries about $P_M$, such as the conditional distribution $P_M(X \mid Y)$ of one set of variables given another. The third question, "learning", is deeply tied to inference: the Bayesian answer $p(M \mid D)$ is itself an inference problem, and when some variables are unobservable, even a point estimate first needs inference to impute the missing data — **learning algorithms usually use inference as a subroutine**.

### Evidence, likelihood, and conditional probability

**Evidence** $\mathbf{e}$ is an assignment of values to a set of variables $\mathbf{E}$. The simplest query is the probability of the evidence itself:

$$P(\mathbf{e}) = \sum_{x_1} \cdots \sum_{x_k} P(x_1, \dots, x_k, \mathbf{e})$$

This quantity is often called the **likelihood** of $\mathbf{e}$. More common is the conditional probability of target variables given evidence — the **a posteriori belief**. Usually we query only a subset $Y$ of all variables $X = \{Y, Z\}$, summing out the "don't care" variables $Z$:

$$P(Y \mid \mathbf{e}) = \frac{P(Y, \mathbf{e})}{P(\mathbf{e})} = \frac{P(Y, \mathbf{e})}{\sum_x P(X = x, \mathbf{e})} = \sum_{\mathbf{z}} P(Y, Z = \mathbf{z} \mid \mathbf{e})$$

Summing out $Z$ is **marginalization**, and the result $P(Y \mid \mathbf{e})$ is a **marginal** probability. A posteriori belief has three typical uses: **prediction** — the query node lies downstream of the evidence: in a chain, knowing $A, B$ we ask for the outcome probability $P(C \mid A, B)$, which the encoded independence $C \perp A \mid B$ simplifies to $P(C \mid B)$; **diagnosis** — the query node lies upstream of the evidence: knowing $B, C$ we ask for the fault or disease $P(A \mid B, C)$, simplified by conditional independence to $P(A \mid B)$; **learning** — learning from partial observations (such as the EM algorithm on the next page) uses a posteriori belief to fill in unobserved variables. Information flow is not restricted by edge direction: a Deep Belief Network (a generative stack of Restricted Boltzmann Machines) both infers hidden layers $H_1, H_2, H_3$ from data $V$ and generates data by sampling in reverse — inference can combine evidence from all parts of the network.

### Most probable assignment

Another query seeks the **most probable assignment (MPA)**: under evidence $\mathbf{e}$, taking the "don't care" variables $Z$ at their most likely values as well, maximize the joint probability:

$$\mathrm{MPA}(Y \mid \mathbf{e}) = \arg\max_{\mathbf{y} \in \mathcal{Y}} P(\mathbf{y} \mid \mathbf{e})$$

that is, the maximum a posteriori (MAP) configuration of $Y$. Typical uses are **classification** (the most likely label given evidence) and **explanation** (the most likely scenario given evidence).

**Important: the MPA depends on the "context" of the query — the set of variables queried jointly.** The official notes illustrate with the joint distribution in the table below: querying $y_1$ alone, we first marginalize, obtaining $p(y_1 = 0) = 0.4$ and $p(y_1 = 1) = 0.6$, so $\mathrm{MPA}(y_1) = 1$; querying $(y_1, y_2)$ jointly, $\arg\max_{y_1, y_2} p(y_1, y_2) = (0, 0)$ with probability 0.35. Same distribution, two queries, different answers — "individually optimal" is not "jointly optimal".

| $y_1$ | $y_2$ | $p(y_1, y_2)$ |
| --- | --- | --- |
| 0 | 0 | 0.35 |
| 0 | 1 | 0.05 |
| 1 | 0 | 0.3 |
| 1 | 1 | 0.3 |

### The hardness of inference and a taxonomy of methods

Inference is in general hard: a theorem shows that computing $P(X = \mathbf{x} \mid \mathbf{e})$ in a general graphical model is NP-hard. NP-hardness does not make inference hopeless — it only rules out a single procedure that is efficient for every GM; for particular families of graphs (trees, low-treewidth graphs), provably efficient algorithms may still exist. Methods fall into two classes: **exact inference algorithms** — the elimination algorithm, message-passing algorithms (sum-product / belief propagation), and junction tree algorithms, which return the precise answer and are the subject of this lecture; **approximate inference techniques** — stochastic simulation / sampling, Markov chain Monte Carlo (MCMC), and variational algorithms, which answer only approximately and are covered in Lectures 7–8.

## Factors: the atomic data structure of inference

Before distilling the examples into a general method, we define the object that all inference manipulates.

### Factors and scopes

A **factor** $\phi(X_1, \dots, X_k)$ is a nonnegative function over a set of variables (its **scope**), implemented as a table: one nonnegative entry per configuration of the scoped variables. Each conditional $P(x_i \mid \mathrm{pa}_i)$ of a Bayesian network is a factor; the clique potentials of a Markov random field are factors; the joint distribution is the product of all factors. All of inference reduces to two algebraic operations on factor tables.

### Factor product and marginalization

**Factor product**: the scope of $\phi_A \times \phi_B$ is the union of the two scopes, and entries multiply pointwise under restriction:

$$(\phi_A \times \phi_B)(\mathbf{x}) = \phi_A(\mathbf{x}_A)\, \phi_B(\mathbf{x}_B)$$

where $\mathbf{x}_A$ and $\mathbf{x}_B$ are the projections of the joint assignment $\mathbf{x}$ onto the two scopes; the product table grows exponentially with the union scope. **Summing out**: sum a factor over the values of one variable in its scope, producing a factor over the remaining scope — for example $\sum_x \phi(x, \mathbf{y})$ depends only on $\mathbf{y}$. The basic operation that recurs throughout inference is "multiply a set of factors, then sum out one variable" — the **sum-product** operation:

$$\sum_{z} \prod_{\phi \in F} \phi$$

### Evidence potentials

To make "conditioning on evidence" the same procedure as "marginalization", define the **evidence potential** $\delta(E_i, e_i)$: the 0/1 indicator factor that equals 1 when $E_i = e_i$ and 0 otherwise. The **total evidence potential** is the product over the observed variables, $\delta(\mathbf{E}, \mathbf{e}) = \prod_{i \in I_e} \delta(E_i, e_i)$. Evidence thereby becomes just another factor in the list, and conditional queries run through exactly the same elimination pipeline as marginal queries.

## Elimination on chains: from brute-force sums to variable elimination

Consider the chain $A \to B \to C \to D \to E$ and the query $P(e)$. Brute force sums the joint directly, at exponential cost. Exploiting the conditional independencies encoded by the Bayesian network, we factorize the joint, move irrelevant terms out of each sum and relevant ones in, pushing the summations inward:

$$P(e) = \sum_d \sum_c \sum_b \sum_a P(a) P(b \mid a) P(c \mid b) P(d \mid c) P(e \mid d) = \sum_d \sum_c \sum_b P(c \mid b) P(d \mid c) P(e \mid d) \sum_a P(a) P(b \mid a)$$

The innermost term $\sum_a P(a) P(b \mid a)$ is, after summing out $a$, a function of $b$ alone, written $\phi(b)$ — semantically $P(b)$. The variable $a$ no longer appears in any outer expression: $a$ has been **eliminated**. Repeating the process:

$$\begin{aligned}
P(e) &= \sum_d \sum_c P(d \mid c) P(e \mid d) \sum_b P(c \mid b) P(b) \\
&= \sum_d \sum_c P(d \mid c) P(e \mid d) P(c) \\
&= \sum_d P(e \mid d) \sum_c P(d \mid c) P(c) \\
&= \sum_d P(e \mid d) P(d)
\end{aligned}$$

Each elimination step costs about $O(|\mathrm{Val}(X_i)| \times |\mathrm{Val}(X_{i+1})|)$, so the whole chain costs $O(nk^2)$ ($n$ nodes, at most $k$ values each) — a huge improvement over the exponential brute-force sum.

### Elimination on hidden Markov models

A **hidden Markov model (HMM)**, standard in time-series and NLP, chains hidden states $y_1 \to y_2 \to \dots \to y_T$, each emitting an observation $x_t$. To compute the conditional probability $P(y_i \mid x_1, \dots, x_T)$ of one hidden state given the observations, we again factorize the joint according to the HMM structure and sum out all hidden states except $y_i$, written $y_{-i}$:

$$P(y_i \mid x_1, \dots, x_T) = \frac{1}{P(x_1, \dots, x_T)} \sum_{y_{-i}} P(y_1) P(x_1 \mid y_1) P(y_2 \mid y_1) \cdots P(y_T \mid y_{T-1}) P(x_T \mid y_T)$$

Two elimination orders are natural. **Eliminate from the head of the chain — the Forward Algorithm**: the first grouping produces $\phi(x_1, y_2) = \sum_{y_1} P(y_1) P(x_1 \mid y_1) P(y_2 \mid y_1)$, the joint probability of the partial observations and the current state; the intermediates passed along all carry "joint probability" semantics. **Eliminate from the tail — the Backward Algorithm**: the first step produces $\phi(x_T, y_{T-1}) = \sum_{y_T} P(y_T \mid y_{T-1}) P(x_T \mid y_T)$, an intermediate with "conditional probability" semantics. Both directions run the same elimination machinery; only the **semantics** of the intermediates differ — the algorithm cares about scopes and operations, while what a factor happens to mean depends on the elimination order.

## The variable elimination algorithm

Generalizing the trick yields **Variable Elimination (VE)**. For a query of the form $P(X_1 \mid \mathbf{e})$, first target the joint probability $P(X_1, \mathbf{e})$:

$$P(X_1, \mathbf{e}) = \sum_{x_n} \cdots \sum_{x_2} \prod_i P(x_i \mid \mathrm{pa}_i)$$

which prescribes an implicit elimination order. Following that order: move all terms relevant to the variable being eliminated inside the innermost sum and irrelevant ones out; run sum-product on the innermost sum, producing a new factor $\phi$; repeat until the entire joint is computed; finally divide by the marginal probability of the evidence to normalize:

$$P(X_1 \mid \mathbf{e}) = \frac{\phi(X_1, \mathbf{e})}{\sum_{x_1} \phi(x_1, \mathbf{e})}$$

As pseudocode:

```
# Variable Elimination (sum-product) for the query P(X | e)
# Input: the GM factor list and an elimination order (all vars except query X)
1. append evidence potentials delta(E_i, e_i) to the factor list
2. for X_i in the elimination order:
3.     F_i <- all factors whose scope contains X_i
4.     psi <- product of all factors in F_i            # factor product
5.     tau <- sum X_i out of psi                       # new intermediate factor
6.     replace F_i by tau in the factor list
7. phi <- product of all remaining factors             # scope: query X (+ evidence)
8. return phi / sum_x phi(x, e)                       # normalize -> P(X | e)
```

### Complexity: the largest intermediate factor is the bottleneck

Let the joint involve $n$ variables and $m$ initial factors (including evidence potentials), each variable taking at most $v$ values. VE iterates $n$ elimination steps: step $i$ multiplies the $k_i$ factors involving $X_i$ and sums out $x_i$, producing a new factor of scope $(y_1, \dots, y_{N_i})$ with $v^{N_i}$ entries:

$$m_i(y_1, \dots, y_{N_i}) = \sum_{x_i} \prod_{j=1}^{k_i} \phi_j(x_i, \mathbf{y}_j)$$

Each entry costs $O(k_i)$ multiplications and $O(1)$ additions (per value of $X_i$), so one step costs $O(k_i\, v^{N_i + 1})$; $n$ steps total $O(n\, v^{N_{\max}})$ (up to polynomial factors), where $N_{\max} = \max_i N_i$. **The cost of VE is dominated by the largest intermediate factor generated, growing exponentially with its scope** — and that scope depends on the elimination order, the subject of the next section.

## A complete worked example: variable elimination on a four-variable network

The "diamond" network: $A \to B$, $A \to C$, $B \to D$, $C \to D$, all binary, with the parameters below (every number in this section was computed in Python and cross-checked against brute-force enumeration of all 16 rows of the joint).

| $a$ | $P(a)$ |
| --- | --- |
| 1 | 0.4 |
| 0 | 0.6 |

| | $b = 1$ | $b = 0$ |
| --- | --- | --- |
| $a = 1$ | 0.7 | 0.3 |
| $a = 0$ | 0.2 | 0.8 |

| | $c = 1$ | $c = 0$ |
| --- | --- | --- |
| $a = 1$ | 0.5 | 0.5 |
| $a = 0$ | 0.9 | 0.1 |

| | $d = 1$ | $d = 0$ |
| --- | --- | --- |
| $(b, c) = (1, 1)$ | 0.9 | 0.1 |
| $(b, c) = (1, 0)$ | 0.6 | 0.4 |
| $(b, c) = (0, 1)$ | 0.3 | 0.7 |
| $(b, c) = (0, 0)$ | 0.1 | 0.9 |

Query $P(A \mid d = 1)$ with elimination order $D, B, C$.

**Step 1: eliminate $D$ with evidence.** Fold the evidence potential $\delta(d = 1)$ into $P(d \mid b, c)$ and sum out $d$: the new factor $m_D(b, c) = \sum_d P(d \mid b, c)\, \delta(d{=}1) = P(d{=}1 \mid b, c)$, whose entries are exactly the $d = 1$ column of the table above: 0.9, 0.6, 0.3, 0.1.

**Step 2: eliminate $B$.** The factors involving $B$ are $P(b \mid a)$ and $m_D(b, c)$: $m_B(a, c) = \sum_b P(b \mid a)\, m_D(b, c)$.

| | $c = 1$ | $c = 0$ |
| --- | --- | --- |
| $a = 1$ | 0.72 | 0.45 |
| $a = 0$ | 0.42 | 0.2 |

For example $m_B(a{=}1, c{=}1) = 0.7 \times 0.9 + 0.3 \times 0.3 = 0.72$.

**Step 3: eliminate $C$.** $m_C(a) = \sum_c P(c \mid a)\, m_B(a, c)$:

| | $m_C(a)$ |
| --- | --- |
| $a = 1$ | 0.585 |
| $a = 0$ | 0.398 |

For example $m_C(a{=}1) = 0.5 \times 0.72 + 0.5 \times 0.45 = 0.585$.

**Step 4: normalize.** $P(a, d{=}1) = P(a)\, m_C(a)$: $P(a{=}1, d{=}1) = 0.4 \times 0.585 = 0.234$ and $P(a{=}0, d{=}1) = 0.6 \times 0.398 = 0.2388$, summing to $P(d{=}1) = 0.4728$, hence

$$P(a = 1 \mid d = 1) = \frac{0.234}{0.4728} = \frac{195}{394} \approx 0.4949$$

For comparison, eliminating in the order $A, B, C$ without evidence to obtain $P(d)$: the first step produces $m_A(b, c) = \sum_a P(a) P(b \mid a) P(c \mid a)$ with entries 0.248, 0.152, 0.492, 0.108 in the row order of the table above; the second step forms $m_B(c, d) = \sum_b m_A(b, c) P(d \mid b, c)$; summing out $c$ again yields $P(d{=}1) = 0.4728$. **The elimination order changes the cost, never the answer**: here every intermediate factor has at most two variables and the cost stays polynomial; on denser graphs with a poor order, the intermediates can blow up beyond feasibility.

## Graph elimination: why the ordering matters

The bottleneck of VE is the largest intermediate factor, and that factor depends on the elimination order. Viewing each elimination step as a **graph transformation** turns the complexity question into a purely graph-theoretic one. Given a (directed or undirected) graph $G$ and an elimination order $I$, the **Graph Elimination algorithm**: if $G$ is directed, first **moralize** — marry the parents of each node pairwise, then drop edge directions; then process each node $X_i$ in order: connect all **remaining** neighbors of $X_i$ pairwise, then remove $X_i$ from the graph. The new edges created along the way, together with the original ones, form the **reconstituted graph** (also called the induced graph) $G'_I(V, E')$; the clique formed by the neighbors of $X_i$ just before its removal is the **elimination clique** of that step.

The official worked example: a network with factors $P(a)\,P(b)\,P(c \mid b)\,P(d \mid a)\,P(e \mid c, d)\,P(f \mid a)\,P(g \mid e)\,P(h \mid e, f)$, conditioned on the observation $h = \bar{h}$, eliminated in the order $H, G, F, E, D, C, B$; each step pairs a VE computation with a graph transformation:

| Eliminate | New factor produced | Graph transformation |
| --- | --- | --- |
| $H$ | $m_h(e, f) = P(h{=}\bar{h} \mid e, f)$ | remove $H$, connect $E$–$F$ |
| $G$ | $m_g(e) = \sum_g P(g \mid e) = 1$ | remove $G$, no new edge |
| $F$ | $m_f(a, e) = \sum_f P(f \mid a)\, m_h(e, f)$ | remove $F$, connect $A$–$E$ |
| $E$ | $m_e(a, c, d) = \sum_e P(e \mid c, d)\, m_g(e)\, m_f(a, e)$ | remove $E$, connect $A$–$C$, $A$–$D$ |
| $D$ | $m_d(a, c) = \sum_d P(d \mid a)\, m_e(a, c, d)$ | remove $D$, no new edge |
| $C$ | $m_c(a, b) = \sum_c P(c \mid b)\, m_d(a, c)$ | remove $C$, connect $A$–$B$ |
| $B$ | $m_b(a) = \sum_b P(b)\, m_c(a, b)$ | only $A$ remains |

Comparing step by step: **the elimination clique formed during each VE sum-product step (the eliminated variable together with its current neighbors) is a clique in the reconstituted graph, while the resulting new factor's scope consists of the remaining neighbors after summing out that variable**; in this example eliminating $E$ forms the elimination clique $\{E, A, C, D\}$ (size 4, the largest clique of the reconstituted graph, giving width 3) and outputs the new factor $m_e(a, c, d)$ with scope $\{A, C, D\}$. The formal correspondence theorem: every elimination clique (product-factor scope) formed during VE is a clique in the reconstituted graph $G'_I$; conversely, every maximal clique of $G'_I$ appears as the elimination clique of some step (proof in Chapter 9 of Koller's PGM textbook). "How large can the largest elimination factor be" is therefore equivalent to "how large can the largest clique of the reconstituted graph be" — a mature, purely graph-theoretic question.

Define the **width** $w_{G, I}$ of an elimination run as the size of the largest clique of the reconstituted graph minus one (it varies with $I$); minimizing over all orderings yields the **treewidth** of the graph:

$$w^*_G = \min_I\, w_{G, I}$$

It bounds the best performance one can hope for when running VE on a distribution that factorizes over $G$. Two cautions: finding the best elimination ordering is itself NP-hard; and that is a *different* NP-hard problem from inference — even handed the optimal ordering, VE remains exponential on graphs of large treewidth. A few representative cases:

- **Star graph**: eliminating the center first interconnects all $N - 1$ leaves, giving width $N - 1$; saving the center for last leaves the induced graph equal to the original star, of width 1 — a good ordering makes VE efficient.
- **Tree**: eliminating from leaves toward the root introduces no new dependencies; the induced graph is the original tree, whose largest clique has two nodes — width 1.
- **Ising model**: the optimal elimination ordering of a grid is extremely hard to find, and the treewidth exceeds $\sqrt{n}$ — even with the optimal ordering, VE remains exponential in $n$.

## Belief propagation on trees

VE has two drawbacks: exponential worst-case complexity, and one query per run — multiple queries require re-running it. For tree-structured graphs, the same "exploit local structure with sum-product" idea can be recast as an algorithm that **passes messages along edges in both directions** — **belief propagation (BP)**: an undirected tree (or a directed graph whose moralization is a tree) can serve directly as the message-passing skeleton, with no extra clique-tree construction.

Let each node $i$ of the tree carry a node factor $\phi_i(x_i)$ and each edge $(i, j)$ an edge factor $\psi_{i,j}(x_i, x_j)$ (the CPDs of a directed tree split into node / edge factors). The **message** formula:

$$\delta_{i \to j}(x_j) = \sum_{x_i} \psi_{i,j}(x_i, x_j)\, \phi_i(x_i) \prod_{k \in N(i) \setminus \{j\}} \delta_{k \to i}(x_i)$$

In words: multiply the messages received from all other neighbors together with one's own factors, sum out $x_i$, and send the result to neighbor $j$. The algorithm runs **two passes**:

1. **Collect (upward, leaves to root)**: pick as root any node containing the query variable, and compute messages edge by edge in topological order from leaves to root;
2. **Distribute (downward, root to leaves)**: send messages back toward the leaves in the reverse order.

After the two passes, the **belief** at every node, $\beta_i(x_i) = \phi_i(x_i) \prod_{k \in N(i)} \delta_{k \to i}(x_i)$ (after normalization), equals exactly the marginal probability $P(x_i)$: one double sweep yields the marginals of **all** nodes at once, passing $2|E|$ messages in total, whereas VE needs $n$ full runs for $n$ marginals. On a chain this algorithm is exactly the **forward-backward algorithm** of HMMs: the upward message is the forward quantity ($\alpha$) and the downward message the backward quantity ($\beta$). Drawing factors as explicit nodes extends message passing to certain tree-like structures (**factor graphs**). There is also an "out-of-bounds" use: iterate message passing on graphs with loops until convergence, yielding the approximate inference algorithm **loopy BP** — empirically successful on several model families (the variational view of Lecture 7 revisits it).

### A numeric example: two passes on a chain

Take again the chain $A \to B \to C$: $P(a{=}1) = 0.4$; $P(b{=}1 \mid a{=}1) = 0.7$, $P(b{=}1 \mid a{=}0) = 0.2$; $P(c{=}1 \mid b{=}1) = 0.8$, $P(c{=}1 \mid b{=}0) = 0.1$. Query $P(B \mid a{=}1, c{=}1)$: evidence at both ends, marginal of the middle node.

Upward pass (collecting evidence from $A$): $\delta_{A \to B}(b) = \sum_a P(a)\, \delta_A(a)\, P(b \mid a) = P(a{=}1, b)$, giving $\delta_{A \to B}(b{=}1) = 0.4 \times 0.7 = 0.28$ and $\delta_{A \to B}(b{=}0) = 0.4 \times 0.3 = 0.12$ — precisely the HMM forward message.

Downward pass (collecting evidence from $C$): $\delta_{C \to B}(b) = \sum_c \delta_C(c)\, P(c \mid b) = P(c{=}1 \mid b)$, giving $\delta_{C \to B}(b{=}1) = 0.8$ and $\delta_{C \to B}(b{=}0) = 0.1$ — the backward message.

They meet at $B$: $\beta(b) \propto \delta_{A \to B}(b) \cdot \delta_{C \to B}(b)$ ($B$ carries no node factor of its own), i.e. $0.28 \times 0.8 = 0.224$ at $b{=}1$ and $0.12 \times 0.1 = 0.012$ at $b{=}0$; normalizing:

$$P(b = 1 \mid a = 1, c = 1) = \frac{0.224}{0.224 + 0.012} = \frac{56}{59} \approx 0.9492$$

(This matches brute-force enumeration of all 8 rows of the joint, verified in Python.)

## Max-product and Viterbi

Replacing $\sum$ by $\max$ in sum-product yields **max-product elimination**: messages become

$$m_{i \to j}(x_j) = \max_{x_i} \psi_{i,j}(x_i, x_j)\, \phi_i(x_i) \prod_{k \in N(i) \setminus \{j\}} m_{k \to i}(x_i)$$

A node's "max-marginal" gives the largest achievable joint probability when that variable is fixed at a given value; recording the argmax at every step (**traceback**) recovers, from the last step backward, the **joint most probable configuration (MPE / MAP assignment)**. On an HMM chain, max-product plus traceback is exactly the **Viterbi algorithm**: one forward sweep computes optimal path scores, and the backward sweep traces out the optimal hidden-state sequence. In the vocabulary of the MPA section: it maximizes the joint assignment over **all** variables.

A numeric example (the same chain, no evidence): eliminate $C$: $\tau(b) = \max_c P(c \mid b)$, giving $0.9$ at $b{=}0$ and $0.8$ at $b{=}1$; eliminate $B$: $m(a) = \max_b P(b \mid a)\, \tau(b)$, with $m(a{=}1) = \max(0.7 \times 0.8, 0.3 \times 0.9) = 0.56$ and $m(a{=}0) = \max(0.2 \times 0.8, 0.8 \times 0.9) = 0.72$; eliminate $A$: $\max(0.4 \times 0.56, 0.6 \times 0.72) = 0.432$, attained at $a^* = 0$. Traceback: $b^* = \arg\max_b P(b \mid 0)\, \tau(b) = 0$, then $c^* = \arg\max_c P(c \mid 0) = 0$. The MPE configuration is $(0, 0, 0)$ with joint probability $0.6 \times 0.8 \times 0.9 = 0.432$ (matching brute-force enumeration of the 8 joint rows).

A note on scope: max-product delivers the joint maximum over **all** variables; the MPA over a **subset** cannot be assembled by maximizing each variable separately — its answer depends on which variables are queried jointly (see the counterexample in the first section). The message-passing framework has other uses as well: max-product in the collect phase with traceback in the distribute phase yields a MAP estimate on a clique tree; and keeping collect as usual while sampling during distribute, conditioned on values fixed higher up the tree, yields posterior sampling.

## Junction trees: making message passing correct on general graphs

VE answers single queries only; the **clique tree** (also called junction tree or join tree) caches an entire VE execution as a tree, making message passing correct on **general graphs** and supporting one construction with many queries.

**One run of VE defines a clique tree**: each elimination step first multiplies several factors into $\psi_i$ (whose scope $C_i$ is a clique), then sums out a variable to produce $\tau_i$, passed as a "message" to the factor that will use it. Take the $C_i$ as nodes and add an edge $C_i$–$C_j$ whenever $\tau_i$ is used in the computation of $\psi_j$; since every message is used exactly once, the result is a tree. One can also construct from an elimination order: **triangulate** first (add exactly the edges the elimination would add, obtaining a chordal graph), extract all maximal cliques, then take the maximum-weight spanning tree with weights $|C_i \cap C_j|$. Which "cliques as nodes" trees arise from some VE execution is characterized by the **running intersection property**: for every variable, the cliques containing it form a connected subtree — this guarantees that each variable's influence flows along a single path, so messages neither double-count nor omit it.

**Sum-product on a clique tree** (isomorphic to tree BP, with factors attached to cliques): the initial potential $\psi_i(C_i)$ is the product of the factors assigned to clique $C_i$; choose as root a clique containing the query variable; in the collect phase, compute and store messages in topological order from leaves to root, where $S_{i,j} = C_i \cap C_j$ is the **separator**:

$$\delta_{i \to j} = \sum_{C_i \setminus S_{i,j}} \psi_i \cdot \prod_{k \in \mathrm{Pred}(i)} \delta_{k \to i}$$

When collect finishes, the root clique's marginal is already available:

$$P(C_r) = \psi_r \cdot \prod_{k \in \mathrm{Pred}(r)} \delta_{k \to r}$$

(sum out the irrelevant variables from it as needed); the distribute phase passes messages back down from root to leaves, after which the belief $\beta_i = \psi_i \cdot \prod_k \delta_{k \to i}$ at **every** clique equals that clique's marginal probability $P(C_i)$. The cost of $N$ marginal queries thus drops from $N$ full VE runs to **two message-passing sweeps** (at the price of storing the tree and its messages).

Why is this message passing correct on general graphs? Because passing messages on a clique tree simply replays the intermediate factors of one VE execution in order, then adds the "return" messages: every sum-product still happens on an elimination clique, and the family of elimination cliques has already "rolled" the graph's loops into cliques (the chords of the reconstituted graph); the running intersection property guarantees a unique path from each variable to any message. As long as the distribution factorizes over $G$ and the clique tree covers the elimination cliques, message passing is exact on **any** graphical model — not just trees. The cost matches VE: exponential in the largest clique (treewidth plus one); computing the optimal ordering and the treewidth are both NP-hard, which draws the applicability boundary of the elimination and clique-tree families. Exact inference as a whole is NP-hard — the reason later lectures turn to approximate inference (variational, sampling), with loopy BP the first approximation to step off this exact framework.

## Summary

The takeaways of this lecture:
- Three kinds of inference queries: the likelihood of evidence $P(\mathbf{e})$; conditional / marginal probabilities $P(Y \mid \mathbf{e})$ (marginalizing out the "don't care" variables); and the most probable assignment MPA (whose answer depends on the set of variables queried jointly — "individually optimal" is not "jointly optimal").
- A factor = scope + table; two operations: product (union of scopes, pointwise multiplication) and marginalization (summing a variable out); evidence is a 0/1 indicator potential, so conditional and marginal queries share one pipeline.
- Variable elimination: multiply the relevant factors in order and sum out the eliminated variable; complexity $O(n v^{N_{\max}})$ with the largest intermediate factor as the bottleneck; the HMM forward / backward algorithms are the two special cases of eliminating from the head / tail of the chain.
- Graph elimination: the scope of each VE intermediate = the elimination clique = a clique of the reconstituted graph; the treewidth $w^*_G = \min_I w_{G, I}$ bounds the best VE can do; finding the optimal ordering and inference itself are both NP-hard; star, tree, and Ising examples show the roles of ordering and structure.
- BP on trees: message $\delta_{i \to j} = \sum_{x_i} \psi_{i,j}\, \phi_i \prod_{k \ne j} \delta_{k \to i}$; after two passes (collect + distribute) beliefs equal marginals; on chains it is forward-backward; max-product with traceback is Viterbi / MPE.
- Clique trees: the tree-shaped cache of one VE execution (characterized by the running intersection property); two sweeps give every clique's marginal, reducing $N$ queries to two passes; the cost is exponential in the largest clique (treewidth); exact inference is NP-hard in general, motivating approximate inference.

## Further reading

- Koller & Friedman, Probabilistic Graphical Models, Chapters 9–10: proofs of the graph-elimination theorem and the clique tree algorithm (the source of this lecture's theorem).
- Jordan, An Introduction to Probabilistic Graphical Models: a unified treatment of elimination and message passing (assigned course reference).
- Dagum & Luby (1993): the original NP-hardness proof for exact inference on general graphical models.
- In-site Assignment 2, "Factor operations, variable elimination, and tree belief propagation": turn the algorithms on this page into runnable code.
