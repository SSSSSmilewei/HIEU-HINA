# Markov Random Fields and the Hammersley-Clifford Theorem

> This page follows the official CMU 10-708 lecture notes (Spring 2019, Lecture 3, Undirected Graphical Models, © the CMU 10-708 course staff and SAILING Lab, for study only). The Chinese translation was machine-assisted and human-revised; technical terms, formulas, and code correspond to the original paragraph by paragraph, and the English original is authoritative. This unofficial translation is for internal, non-commercial study only.

## From Directed to Undirected: Motivation and the Limits of Representation

The last lecture ended with I-maps and minimal I-maps; this lecture first completes a missing piece — from a representational perspective, we aim to find a graph $\mathcal{G}$ that precisely captures the independencies in a given distribution $P$. This goal of learning graphical models motivates the definition of the perfect map (P-map): $\mathcal{G}$ is a P-map for a set of independencies $\mathcal{I}$ if $\mathcal{I}(\mathcal{G}) = \mathcal{I}$; $\mathcal{G}$ is a P-map for $P$ if $\mathcal{I}(\mathcal{G}) = \mathcal{I}(P)$, i.e.

$$sep_{\mathcal{G}}(X; Z \mid Y) \iff P \models (X \perp Z \mid Y)$$

When it exists, the P-map of a distribution is unique up to I-equivalence — a distribution $P$ can have many P-maps, but all of them are I-equivalent. Arbitrary distributions, however, do not necessarily attain perfect maps as either directed or undirected graphical models. The official notes give one counterexample in each direction. First, a distribution on the four-node cycle $A - B - C - D - A$ that entails exactly two independencies, $A \perp C \mid \{B, D\}$ and $B \perp D \mid \{A, C\}$ — no DAG encodes this pair without adding or losing assertions. Second, the v-structure distribution ($A \rightarrow C \leftarrow B$): $A$ and $B$ are marginally independent but dependent given $C$ — the empty graph would wrongly assert $A \perp B \mid C$, while the complete graph cannot read off the marginal independence, so no undirected P-map exists. In the language of distribution space: the directed family $\mathcal{D}$ and the undirected family $\mathcal{U}$ overlap, and neither contains the other (this is what the textbook's Venn diagram illustrates).
Let us make the second counterexample concrete (every number verified in Python): take $P(A=1) = 0.5$, $P(B=1) = 0.4$, and let $C = A \oplus B$ (exclusive or). As independent parents, $A$ and $B$ are marginally independent: $P(A=1, B=1) = 0.2 = 0.5 \times 0.4$. But given $C=1$ (which has probability 0.5), $(A, B)$ can only take $(1, 0)$ or $(0, 1)$, so $P(A=1, B=0 \mid C=1) = 0.6$, whereas independence would require $P(A=1 \mid C=1) \times P(B=0 \mid C=1) = 0.6 \times 0.6 = 0.36$ — given the effect, the two causes are strongly dependent. This directional pattern of "marginally independent, conditionally dependent" is exactly what undirected graphs cannot express.
Hence the need for a second family of models. Undirected graphical models (UGMs) differ from BNs in three ways (the official overview): there can only be symmetric relationships between a pair of nodes — no causal effect from one random variable to another; the model can represent properties and configurations of a distribution, but cannot generate samples explicitly; and each node has strong correlations with its neighbors. The canonical application is images: each node is an image patch; in isolation a patch says nothing, but its neighboring patches reveal water — patch relations are naturally symmetric, so the whole image is best represented by an undirected grid model.

## Cliques and Potential Functions

A clique is a subgraph that is fully connected; a maximal clique is a clique not contained in any larger fully connected subgraph; a not-necessarily-maximal clique is called a sub-clique. Each clique can be associated with a potential function $\psi$: a provisional function of its arguments that assigns a "pre-probabilistic" score to each joint configuration. Potentials can be fairly arbitrary, but must be non-negative. Why cliques: every member of a clique contributes to the overall potential — any pairwise relationship is covered by some clique.
A minimal two-variable example (this page's own numbers): the table below defines a potential $\psi(X_1, X_2)$ on the single clique $\{X_1, X_2\}$, both variables binary.

| $\psi(X_1, X_2)$ | $X_2 = 0$ | $X_2 = 1$ |
| --- | --- | --- |
| $X_1 = 0$ | 4 | 1 |
| $X_1 = 1$ | 1 | 4 |

The partition constant is $Z = 4 + 1 + 1 + 4 = 10$; after normalization $P(X_1=0, X_2=0) = 4/10 = 0.4$ and $P(X_1 = X_2) = 0.8$ — larger potential, more likely configuration. Note the potential need not be a probability — the product is normalized by $Z$ and nothing else.
Potentials carry no probabilistic semantics. On the chain $X - Y - Z$, if $X \perp Z \mid Y$ holds, the joint must by definition factorize as

$$
\begin{aligned}
p(x, y, z) &= p(y) \, p(x \mid y) \, p(z \mid y) \\
&= p(x, y) \, p(z \mid y) \\
&= p(x \mid y) \, p(y, z)
\end{aligned}
$$

Probabilities — marginals and conditionals — can of course serve as potentials: the second line above is one such assignment, taking $\psi(X, Y)$ as the marginal joint $p(x, y)$ and $\psi(Y, Z)$ as the conditional $p(z \mid y)$. But the assignment is not unique (the third line is equally legal), and there is no way to make all the potentials members of one coherent class of probability objects — the official notes conclude that the potentials for this graph cannot all be marginal or conditional distributions. Potentials are building blocks to be multiplied and normalized; the same distribution admits many potential decompositions — the cue for the overparameterization discussion below.

## The Gibbs Distribution and the Definition of UGMs

Given an undirected graph $H$ and a family of non-negative potential functions $\psi_c$ attached to its cliques, if the joint distribution can be written as a product of potentials:

$$P(X_1, \dots, X_n) = \frac{1}{Z} \prod_{c \in C} \psi_c(\boldsymbol{x}_c)$$

then $P(X_1, \dots, X_n)$ is a Gibbs distribution over $H$; $Z$ is the partition function — the constant that normalizes the potential product into a probability; capital $C$ denotes the set of all cliques, and lowercase $c$ a clique associated with a set of random variables $\boldsymbol{x}_c$. An undirected graphical model (UGM, also called a Markov random field, MRF) is a distribution defined by an undirected graph $H$, a set of positive potential functions $\psi_c$, and the associated cliques of $H$:

$$
\begin{aligned}
P(X_1, \dots, X_n) &= \frac{1}{Z} \prod_{c \in C} \psi_c(\boldsymbol{x}_c) \\
Z &= \sum_{x_1, \dots, x_n} \prod_{c \in C} \psi_c(\boldsymbol{x}_c)
\end{aligned}
$$

Note that this distribution is the Gibbs distribution. The official example: a four-node graph with edges $A - B$, $A - D$, $B - D$, $B - C$, $C - D$ and maximal cliques $\{A, B, D\}$ and $\{B, C, D\}$. Parametrizing with the maximal cliques:

$$
\begin{aligned}
P'(A, B, C, D) &= \frac{1}{Z} \psi(A, B, D) \, \psi(B, C, D) \\
Z &= \sum_{A, B, C, D} \psi(A, B, D) \, \psi(B, C, D)
\end{aligned}
$$

For discrete nodes we need only two $2 \times 2 \times 2$ tables (8 entries each) instead of one four-dimensional joint table. One can equally parametrize with pairwise cliques — one $2 \times 2$ table per edge, five in all:

$$
\begin{aligned}
P''(A, B, C, D) &= \frac{1}{Z} \psi(A, B) \, \psi(A, D) \, \psi(B, C) \, \psi(B, D) \, \psi(C, D) \\
Z &= \sum_{A, B, C, D} \psi(A, B) \, \psi(A, D) \, \psi(B, C) \, \psi(B, D) \, \psi(C, D)
\end{aligned}
$$

Both parametrizations are legal — the same graph admits several granularities. Even with a fine-grained representation, the Markov network is often overparameterized: for any given distribution there are multiple choices of parameters, and ambiguities arise in the clique structure itself — given cliques $\{A, B\}$ and $\{B, C\}$, the information about $B$ can be placed in either clique, resulting in many ways to specify the same distribution. The canonical representation (Koller & Friedman, Ch. 4) removes the ambiguity naturally: it is defined over all non-empty cliques, with an inclusion–exclusion computation that ensures each random variable contributes exactly once to the overall function:

$$
\begin{aligned}
P'''(A, B, C, D) = \frac{1}{Z} &\; \psi(A, B, D) \, \psi(B, C, D) \\
\times &\; \psi(A, B) \, \psi(A, D) \, \psi(B, C) \, \psi(B, D) \, \psi(C, D) \\
\times &\; \psi(A) \, \psi(B) \, \psi(C) \, \psi(D)
\end{aligned}
$$

Its partition function is the analogous sum of the product over all states. Choose the representation to fit the question: maximal cliques save tables, pairwise cliques suit edge-by-edge design, the canonical representation disambiguates — depending on the question of interest, different representations may be more appropriate.

## Markov Properties: Global, Local, and Pairwise

The global Markov property: in an undirected graph $H$, if every path from a node in $X$ to a node in $Z$ passes through a node in $Y$, then $Y$ separates $X$ and $Z$, written $sep_H(X; Z \mid Y)$. A distribution satisfies the global Markov property if, for any disjoint $X, Y, Z$, "$Y$ separates $X$ and $Z$" implies "$X$ is independent of $Z$ given $Y$":

$$\mathcal{I}(H) = \{X \perp Z \mid Y : sep_H(X; Z \mid Y)\}$$

The local Markov property: the Markov blanket $MB_{X_i}$ of each node $X_i$ is exactly its set of neighbors in the graph (unique in the undirected case). The local independencies are

$$\mathcal{I}_l(H) = \{X_i \perp (\boldsymbol{V} - \{X_i\} - MB_{X_i}) \mid MB_{X_i} : \forall i\}$$

that is, given its immediate neighbors, a node is conditionally independent of all the remaining nodes. The pairwise Markov property is weaker still. Intuitively, when two variables are not directly linked, there must be some way of rendering them conditionally independent — concretely, we require non-adjacent pairs to be conditionally independent given all other nodes in the graph:

$$\mathcal{I}_P(\mathcal{G}) = \{(X \perp Y \mid \mathcal{X} - \{X, Y\}) : X - Y \notin \mathcal{G}\}$$

For instance, on the five-node chain $A - B - C - D - E$: the non-adjacent pair $A, E$ are conditionally independent given all the other nodes $\{B, C, D\}$. The three properties relate as follows (the textbook propositions, as in the official notes):

- For any Markov network $\mathcal{G}$ and any distribution $P$: $P \models \mathcal{I}_l(\mathcal{G})$ implies $P \models \mathcal{I}_P(\mathcal{G})$ (local ⇒ pairwise);
- For any Markov network $\mathcal{G}$ and any distribution $P$: $P \models \mathcal{I}(\mathcal{G})$ implies $P \models \mathcal{I}_l(\mathcal{G})$ (global ⇒ local);
- If $P$ is a positive distribution (strictly positive everywhere) and $P \models \mathcal{I}_P(\mathcal{G})$, then $P \models \mathcal{I}(\mathcal{G})$ (pairwise ⇒ global; positivity required).

Hence for positive distributions the three properties are equivalent (the official theorem): $P \models \mathcal{I}_l(\mathcal{G}) \iff P \models \mathcal{I}_P(\mathcal{G}) \iff P \models \mathcal{I}(\mathcal{G})$. Positivity cannot be dropped, and counterexamples for both failure modes can share one distribution (every number below verified in exact rational arithmetic in Python). The "all-equal" distribution: on the three-node chain $A - B - C$ let $P(0,0,0) = P(1,1,1) = 1/2$ with all other configurations zero. Counterexample one (positivity is necessary for Hammersley-Clifford): given $B$, both $A$ and $C$ degenerate to constants, and a cell-by-cell check confirms $A \perp C \mid B$ — the distribution satisfies the chain's global Markov independencies. Yet it cannot be written as $\psi(A, B)\, \psi(B, C) / Z$: since $P(0,0,0)\, P(1,1,1) = 1/4 > 0$, the four potentials involved in the factorization would all have to be positive, forcing $P(0,0,1)\, P(1,1,0) > 0$ — contradicting the actual value 0. Independence holds, factorization fails. Counterexample two (pairwise does not imply local): switch to the graph "$A - B$ plus isolated node $C$". The pairwise property demands only $A \perp C \mid B$ and $B \perp C \mid A$, both of which hold under the degenerate conditionals (given $B$ or $A$, the other variable and $C$ are constants); but the local property demands that $C$ be jointly marginally independent of $\{A, B\}$, and $P(0,0,0) = 1/2 \ne 1/4 = P(A=0, B=0) \times P(C=0)$. Without positivity the three properties form a strict hierarchy — a degenerate distribution suffices as the counterexample.

## The Hammersley-Clifford Theorem

Now the Equivalence Theorem of the last lecture, translated to undirected graphs, in two halves. Soundness (factorization ⇒ independence): let $P$ be a distribution over $\mathcal{X}$ and $\mathcal{G}$ a Markov network structure over $\mathcal{X}$. If $P$ is a Gibbs distribution that factorizes over $\mathcal{G}$, then $\mathcal{G}$ is an I-map for $P$. Proof (following the official notes): let $Z$ separate $X$ and $Y$ in $\mathcal{G}$; we show $P \models (X \perp Y \mid Z)$. First suppose $(X, Y, Z)$ partitions $\mathcal{X}$. Separation means there is no direct edge from $X$ to $Y$, and every clique of $\mathcal{G}$ is fully attained in either $X \cup Z$ or $Y \cup Z$ — otherwise that clique would yield a path bypassing $Z$. Let $\mathcal{I}_X$ and $\mathcal{I}_Y$ be the index sets of the cliques contained in $X \cup Z$ and $Y \cup Z$ respectively; then

$$
\begin{aligned}
P(X_1, \dots, X_n) &= \frac{1}{Z} \prod_{i \in \mathcal{I}_X} \phi_i(D_i) \prod_{i \in \mathcal{I}_Y} \phi_i(D_i) \\
&= \frac{1}{Z} f(X, Z) \, g(Y, Z)
\end{aligned}
$$

No term of the first product contains a variable of $Y$, and none of the second contains a variable of $X$, so the whole joint takes the form $\frac{1}{Z} f(X, Z)\, g(Y, Z)$. Given $Z = z$, the right-hand side decomposes separately in $X$ and $Y$: summing over $Y$ touches only $g$, summing over $X$ touches only $f$, so the conditional $P(X, Y \mid z) = P(X \mid z)\, P(Y \mid z)$ — independence holds. If $X \cup Y \cup Z$ is a strict subset of $\mathcal{X}$, let $U$ be the remaining variables; one can partition $U$ into disjoint sets $U_1$ and $U_2$ such that $Z$ still separates $X \cup U_1$ from $Y \cup U_2$ in $\mathcal{G}$. Applying the partition-case argument to $(X \cup U_1,\, Y \cup U_2,\, Z)$ gives $(X \cup U_1) \perp (Y \cup U_2) \mid Z$, and the decomposition property of probability then contracts away $U_1$ and $U_2$, yielding $P \models (X \perp Y \mid Z)$.
Completeness (independence ⇒ factorization, i.e. the Hammersley-Clifford theorem): let $P$ be a positive distribution over $\mathcal{X}$ and $\mathcal{G}$ a Markov network graph over $\mathcal{X}$. If $\mathcal{G}$ is an I-map for $P$, then $P$ is a Gibbs distribution that factorizes over $\mathcal{G}$. This result shows that for positive distributions, the global independencies imply that the distribution factorizes according to the network structure. Combined with soundness: a positive distribution $P$ factorizes over a Markov network $\mathcal{G}$ if and only if $\mathcal{G}$ is an I-map for $P$ — graph separation and distributional independence coincide exactly.
The partition function $Z$ is the normalizing constant that turns potential products into probabilities; in general it requires a sum over all configurations and cannot be bypassed. Computing $Z$ (and conditional queries of all kinds) exactly is precisely the subject of Lecture 4 (variable elimination and junction trees); at larger scales one turns to approximations — the variational inference and sampling of Lectures 7–8. The cost structure of MRFs — cheap to represent, expensive to compute — runs through the second half of the course.

## From Bayesian Networks to Markov Random Fields: Moralization

The standard BN-to-MRF conversion is called moralization — the "marriage" operation from Definition 1 of d-separation, applied to the whole graph: (1) connect parents that share a common child; (2) drop all edge directions. For positive distributions the moral graph is the natural MRF skeleton: in the BN joint $\prod_i P(X_i \mid Pa_{X_i})$, every "family" $\{X_i\} \cup Pa_{X_i}$ is a clique of the moral graph — simply assign each family's CPT product as that clique's potential.
Worked on the student network (same numbers as the last lecture): the edges $D \rightarrow G$, $I \rightarrow G$, $I \rightarrow S$, $G \rightarrow L$ moralize into five undirected edges — $D - I$ (the marriage of $G$'s parents), $D - G$, $I - G$, $I - S$, $G - L$; the maximal cliques are $\{D, I, G\}$, $\{I, S\}$, $\{G, L\}$. Take the potentials:

- $\psi(D, I, G) = P(D) \, P(I) \, P(G \mid D, I)$;
- $\psi(I, S) = P(S \mid I)$;
- $\psi(G, L) = P(L \mid G)$.

Summing the product over all 48 states gives $Z = 1$ (the CPTs are already normalized), and the product table equals the BN joint state by state (verified by full enumeration in Python).
What is gained, what is lost. Soundness guarantees the moral graph is an I-map: every separation on it (for example $L$ separated from $\{D, I, S\}$ by $G$) holds in the distribution. But marginal independencies carried by v-structures are erased by the marriage edges: in the BN, $D \perp S$ holds; in the moral graph the path $D - I - S$ is wide open, and the independence is no longer readable; $A \rightarrow C \leftarrow B$ moralizes into a triangle and $A \perp B$ is lost the same way. The moral graph is therefore typically an I-map but not a P-map — in this direction, "no information loss" and "undirected representability" cannot both be had. The reverse conversion (MRF → BN) is even more often impossible: dual to "the v-structure distribution has no undirected P-map" is "the four-node cycle distribution has no directed P-map". The two model families overlap without containment; which side to use depends on the problem — the next section gives a lineage of models chosen by need.

## Exponential Form and Classic Undirected Models

Potentials must be non-negative, and imposing the constraint by hand everywhere is inconvenient; the exponential form builds it in automatically: writing the potential via a real-valued "energy" function $\phi_c(x_c)$ as $\Phi_c(x_c) = \exp\{-\phi_c(x_c)\}$, any real energy yields a strictly positive potential. The joint gains an additive structure:

$$
p(x) = \frac{1}{Z} \exp\Big\{-\sum_{c \in C} \phi_c(x_c)\Big\} = \frac{1}{Z} \exp\{-H(x)\}, \qquad H(x) = \sum_{c \in C} \phi_c(x_c)
$$

The sum in the exponent is called the free energy; the form itself is called the Boltzmann distribution in physics and a log-linear model in statistics. The classic lineage unfolds from here.
The Boltzmann machine (BM): a fully connected graph with pairwise (edge) potentials on binary-valued nodes:

$$
\begin{aligned}
p(x_1, x_2, x_3, x_4) &= \frac{1}{Z} \exp\Big\{\sum_{ij} \phi_{ij}(x_i, x_j)\Big\} \\
&= \frac{1}{Z} \exp\Big\{\sum_{ij} \theta_{ij} x_i x_j + \sum_i \alpha_i x_i + C\Big\}
\end{aligned}
$$

On the complete graph the pairwise energy can be arranged into the quadratic form $H(x) = (x - \mu)^T \Theta (x - \mu)$, and the model can be solved with quadratic programming.
The Ising model: a sparse Boltzmann machine — nodes are arranged in a regular topology (often a regular grid) and connected only to their geometric neighbors; the multi-state generalization is the Potts model:

$$p(X) = \frac{1}{Z} \exp\Big\{\sum_{i, j \in N_i} \theta_{ij} X_i X_j + \sum_i \theta_{i0} X_i\Big\}$$

The restricted Boltzmann machine (RBM): the bipartite restriction of the BM — one layer of hidden units and one layer of visible units, with edges only between the layers:

$$p(x, h \mid \theta) = \exp\Big\{\sum_i \theta_i \phi_i(x_i) + \sum_j \theta_j \phi_j(h_j) + \sum_{i,j} \theta_{i,j} \phi_{i,j}(x_i, h_j) - A(\theta)\Big\}$$

The RBM has appealing properties: hidden units are marginally dependent but conditionally independent given observations on the visible nodes — so iterative Gibbs sampling can update unit by unit, keeping both inference and learning tractable. If the edges in an RBM were directed, the graph would be full of v-structures (lots of dependences) that increase the inference difficulty.
The conditional random field (CRF): the undirected analogue of the HMM — instead of modeling the joint $p(x, y)$, it models the conditional distribution of the labels $y$ given the input $x$ directly; it allows arbitrary dependencies on the input, so when labeling $X_i$ even future observations can be taken into account:

$$p_\theta(y \mid x) = \frac{1}{Z(\theta, x)} \exp\Big\{\sum_c \theta_c f_c(x, y_c)\Big\}$$

Note that the CRF's partition function $Z(\theta, x)$ depends on the input $x$ — recomputed for every input; that is the discriminative price. The lineage in one sentence each:

- BM: complete graph + binary pairwise potentials, energy a quadratic form;
- Ising: the sparse/regular-topology BM (Potts as the multi-state extension), statistical physics' signature model;
- RBM: the bipartite BM — no intra-layer connections, Gibbs-sampling friendly, an early building block of deep learning;
- CRF: the conditional undirected model — discriminative $p(y \mid x)$, partition function varying with the input.

## Summary

The takeaways of this lecture:

- Undirected graphs express symmetric correlations: image-patch grids are the canonical application; MRFs represent distributions compactly but generate no samples — the directed and undirected families overlap without containment (the four-cycle has no directed P-map, the v-structure distribution has no undirected P-map);
- Cliques / maximal cliques / potentials: potentials are non-negative, carry no probabilistic semantics, and are non-unique; the Gibbs distribution = potential product over the partition function $Z$;
- Three Markov properties: global ⇒ local ⇒ pairwise always; equivalent for positive distributions; positivity cannot be dropped — the "all-equal" distribution satisfies the chain's global independencies yet does not factorize, and satisfies the pairwise property of "$A - B$ plus isolated $C$" yet violates the local one;
- Hammersley-Clifford: a positive distribution factorizes over $\mathcal{G}$ if and only if $\mathcal{G}$ is an I-map for it; the cost of computing $Z$ drives Lectures 4–8;
- Moralization: marry parents, drop directions; BN-to-MRF yields an I-map (CPT products as clique potentials, $Z=1$), but v-structure marginal independencies are lost; the reverse often has no solution;
- The lineage: BM → Ising (sparsified) → RBM (bipartite) → CRF (conditionalized).

## Further Reading

- The official scribe notes for this lecture (sailinglab.github.io/pgm-spring-2019/notes/lecture-03/, the source of this page): [Lecture 3: Undirected Graphical Models](https://sailinglab.github.io/pgm-spring-2019/notes/lecture-03/);
- Koller & Friedman, Probabilistic Graphical Models, [Chapter 4](http://www.cs.cmu.edu/~epxing/Class/10708-17/readings/Ch%204.pdf) (the assigned reading; the full statement of Hammersley-Clifford, the canonical representation, and the pairwise Markov property).
