# Bayesian Networks and d-Separation

> This page follows the official CMU 10-708 lecture notes (Spring 2019, Lecture 2, Bayesian Networks, © the CMU 10-708 course staff and SAILING Lab, for study only). The Chinese translation was machine-assisted and human-revised; technical terms, formulas, and code correspond to the original paragraph by paragraph, and the English original is authoritative. This unofficial translation is for internal, non-commercial study only.

## Why Bayesian Networks

Lecture 1 split graphical models into the three questions of representation, inference, and learning; this lecture makes "representation" concrete: representing a joint distribution over some random variables is computationally expensive, so we need methodologies to represent joint distributions compactly. A Bayesian network, built on a directed acyclic graph (DAG), answers two questions at once: which joint distributions factorize along the graph, and which conditional independence assumptions can be read off from the graph structure. We first build the factorization (the chain rule truncated at each node's parents), then the systematic graph-reading criterion — d-separation — and finally weld the two together with the Equivalence Theorem.
The notation used throughout the course (as in the official notes):

- Variables: capital English letters, with subscripts for dimensions $(i, j, k)$ and superscripts for indices, e.g. $V_{i, j}^{j}$;
- Values of variables: a lowercase letter denotes an observed value of some random variable, e.g. $v_{i, j}^{j}$;
- Random variable: a variable with stochasticity, taking different values across observations;
- Random vector: a bold capital letter with random variables as entries (dimension $1 \times n$);
- Random matrix: a bold capital letter with random variables as entries (dimension $n \times m$);
- Parameters: Greek letters; they can themselves be treated as random variables.

A Bayesian network is a directed graph whose nodes represent random variables and whose edges represent directed influence of one variable on another. It is a data structure that provides the skeleton for representing a joint distribution compactly in a factorized way; a compact representation for a set of conditional independence assumptions about a distribution; and a way to view the graph as encoding a generative sampling process executed by nature, where the value of each variable is selected using a distribution that depends only on its parents — in other words, each variable is a stochastic function of its parents.
A first taste of trading independence for parameters. Let $X_1, \dots, X_n$ each record an independent coin toss. The standard parametrization stores the joint directly: $P(X_1 = x_1, \dots, X_n = x_n) = P(X_1 = x_1) \cdots P(X_n = x_n)$ — with two outcomes per $x_i$ that is $2^n$ entries, of which $2^n - 1$ are independent parameters (the last is fixed by normalization). The compact parametrization stores one heads-probability $\theta_i$ per toss: $n$ parameters. For $n = 10$ that is 1023 versus 10 — the first lesson of paying for structure with independence, and the general form of Lecture 1's cell-pathway example (18 parameters against a full table of 255 for eight variables).
Naive Bayes puts conditional probabilities to work: an instance consists of a class variable $C \in \{c^1, \dots, c^k\}$ (giving a prior on the values of the features) and observed features $X_1, \dots, X_n$; the model makes the strong "naive" conditional independence assumption $P(x_i \mid C, x_1, \dots, x_n) = P(x_i \mid C)$ — features are conditionally independent given the class. The joint therefore factorizes as:

$$P(C, X_1, \dots, X_n) = P(C) \prod_i P(X_i \mid C)$$

Bayesian networks generalize naive Bayes: the nodes are still random variables and the edges still carry conditional probability statements, but the model no longer forces features to be conditionally independent given the class — any topology consistent with a causal order is allowed, and the extra expressiveness buys precise control over modeling assumptions.

## The Dishonest Casino: A Generative View

The official notes demonstrate "graph = generative process" with a dishonest casino. Let $\mathbf{x} = (x_1, \dots, x_T)$ be the observed die rolls, $x_t \in \{1, \dots, 6\}$; let $\mathbf{y} = (y_1, \dots, y_T)$ record whether each roll used the fair or the loaded die, $y_t \in \{0, 1\}$. The loaded die's face distribution:

| $p(x=1)$ | $p(x=2)$ | $p(x=3)$ | $p(x=4)$ | $p(x=5)$ | $p(x=6)$ |
| --- | --- | --- | --- | --- | --- |
| 0.1 | 0.1 | 0.1 | 0.1 | 0.1 | 0.5 |

Three questions we might ask about such a model:

- Evaluation: how likely is the observed sequence, given our model of the casino?
- Decoding: what portion of the sequence was generated with the fair die, and what portion with the loaded die?
- Learning: how "loaded" is the loaded die? How often does the casino player change from the fair die to the loaded die, and back?

The natural model is a Hidden Markov Model: the $x_t$ are the observed variables and the $y_t$ the hidden ones; on the graph the $y$'s form a chain with each $x_t$ hanging below its $y_t$. The hidden chain shares the Markov property that the past is conditionally independent of the future given the present —

$$y_{t-1} \perp \{y_{t+1}, \dots, y_T\} \mid y_t$$

— a property written explicitly into the topology of the graph. Factorizing along the graph, the joint likelihood becomes

$$
\begin{aligned}
p(\mathbf{x}, \mathbf{y}) &= p(y_1) \prod_{t=1}^{T} p(x_t \mid y_t) \prod_{t=2}^{T} p(y_t \mid y_{t-1}) \\
&= p(y_1)\, p(x_1 \mid y_1)\, p(y_2 \mid y_1)\, p(x_2 \mid y_2) \cdots p(y_T \mid y_{T-1})\, p(x_T \mid y_T) \\
&= p(y_1, \dots, y_T)\; p(x_1, \dots, x_T \mid y_1, \dots, y_T)
\end{aligned}
$$

Two quantities follow:

- Marginal likelihood: $p(\mathbf{x}) = \sum_{y_1} \cdots \sum_{y_T} p(\mathbf{x}, \mathbf{y})$;
- Posterior over hidden states: $p(\mathbf{y} \mid \mathbf{x}) = p(\mathbf{x}, \mathbf{y}) / p(\mathbf{x})$.

This is the template of a generative story: in topological order, each node is sampled from its conditional distribution given its parents, and the joint likelihood of the whole sequence automatically becomes a product of local factors. Evaluation becomes inference (the forward–backward algorithm, Lecture 4), decoding becomes Viterbi (Lecture 6), and parameter estimation becomes EM (Lecture 5) — the casino story will keep us company to the middle of the semester.

## The Factorization Theorem

Formally: let $Pa_{X_i}$ denote the parents of node $i$ and $NonDescendants_{X_i}$ the variables in the graph that are not descendants of $X_i$. A Bayesian network structure $\mathcal{G}$ is a DAG over $X_1, \dots, X_n$ that encodes the following set of local conditional independence assumptions $I_{\ell}(\mathcal{G})$: each node is conditionally independent of its non-descendants given its parents —

$$I_{\ell}(\mathcal{G}) : \{X_i \perp NonDescendants_{X_i} \mid Pa_{X_i} : \forall i\}$$

Truncating the chain rule with the local independencies term by term, the conditional attached to each $X_i$ in the joint keeps only its parents. For the eight-node signaling-pathway graph of Lecture 1 (roots $X_1$, $X_2$; then $X_3 \mid X_1$, $X_4 \mid X_2$, $X_5 \mid X_2$, $X_7 \mid X_6$, $X_6 \mid X_3, X_4$, $X_8 \mid X_5, X_6$):

$$
\begin{aligned}
P(X_1, \dots, X_8) &= \prod_{i=1}^{8} P(X_i \mid Pa_{X_i}) \\
&= P(X_1) P(X_2) P(X_3 \mid X_1) P(X_4 \mid X_2) P(X_5 \mid X_2) P(X_6 \mid X_3, X_4) P(X_7 \mid X_6) P(X_8 \mid X_5, X_6)
\end{aligned}
$$

Any graphical model's specification has two components: the qualitative topology (how the variables connect) and the quantitative numbers (the parameters of each conditional distribution). Sources of qualitative assumptions include:

- prior knowledge of causal relationships;
- prior knowledge of modular relationships;
- assessment from experts;
- learning from data;
- simply liking a certain architecture (e.g. a layered graph).

The quantitative side: discrete variables use conditional probability tables (CPTs); continuous variables use conditional probability densities (CPDs), e.g. a Gaussian $P(X \mid \mathbf{u}) = \mathcal{N}(X;\, \mu(\mathbf{u}), \sigma^2)$. Structure decides parameter count: a node with at most $k$ parents where every variable takes at most $r$ values needs at most $r^k$ CPT rows of $r - 1$ free parameters each — exponential in $k$, independent of the total number of variables. The eight-node pathway needs 18 parameters against the full joint table's $2^8 - 1 = 255$; the gap grows exponentially as variables are added.

## Three Local Structures: The Atoms of Conditional Independence

Common parent (also called common cause): $A \leftarrow B \rightarrow C$, with $B$ the parent of both $A$ and $C$. Fixing $B$ decouples $A$ and $C$ — "given the level of gene $B$, the levels of genes $A$ and $C$ are independent", i.e. $A \perp C \mid B \Rightarrow P(A, C \mid B) = P(A \mid B) P(C \mid B)$. The proof takes two lines:

$$
\begin{aligned}
P(A, B, C) &= P(B) \, P(A \mid B) \, P(C \mid B) \\
P(A, C \mid B) &= P(A, B, C) / P(B) = P(A \mid B) \, P(C \mid B)
\end{aligned}
$$

Cascade (also called causal trail or evidential trail): $A \rightarrow B \rightarrow C$, or the reverse evidential chain $A \leftarrow B \leftarrow C$. Knowing $B$ decouples $A$ and $C$: "given the level of gene $B$, the level of gene $A$ provides no extra prediction value for the level of gene $C$." It behaves like the common parent: observing the middle variable blocks the flow of influence along the trail.
V-structure (also called common effect): $A \rightarrow C \leftarrow B$ — the arrows converge, and the behavior flips. Knowing $C$ couples $A$ and $B$: $P(A, B) = P(A) P(B)$, but $P(A, B \mid C)$ cannot be decomposed into a product of two conditionals.
In-class example: my clock running late (event $A$) and a traffic jam (event $B$) are independent events, and either could make me late for class (event $C$). But once you know I am late, the two causes become coupled — if the clock is confirmed to have been late, it "explains away" the lateness otherwise attributable to the jam. In the official notes' words, $A$ can explain away $B$ with respect to $C$: when $A$ correlates with $C$, the chance for $B$ to also correlate with $C$ decreases.

## I-maps, D-maps, and P-maps

Now the formal interface between a distribution and a graph. Let $P$ be a distribution over $\mathcal{X}$; define $I(P)$ as the set of independence assertions of the form $(X \perp Y \mid Z)$ that hold in $P$.

- I-map (independence map): let $\mathcal{K}$ be any graph object associated with a set of independencies $I(\mathcal{K})$. If $I(\mathcal{K}) \subseteq I$, we say $\mathcal{K}$ is an I-map for $I$; taking $I = I(P)$, we simply say $\mathcal{K}$ is an I-map for $P$.
- The meaning: for $\mathcal{G}$ to be an I-map of $P$ it must not mislead us about independencies in $P$ — every independence asserted by $\mathcal{G}$ must also hold in $P$. Conversely, $P$ may have additional independencies not reflected in $\mathcal{G}$.

In-class exercise: find the I-maps of two distributions among three candidate graphs. Graph 1 is two disconnected nodes $X$ and $Y$; Graph 2 is $X \rightarrow Y$; Graph 3 is $X \leftarrow Y$. Distribution $P_1$:

| $X \setminus Y$ | $Y = y_1$ | $Y = y_2$ |
| --- | --- | --- |
| $X = x_1$ | 0.48 | 0.12 |
| $X = x_2$ | 0.32 | 0.08 |

Check: $P(X = x_1) = 0.6$ and $P(Y = y_1) = 0.8$, while $P(X = x_1, Y = y_1) = 0.48 = 0.6 \times 0.8$; every cell passes the same test, so $I(P_1) = \{X \perp Y\}$. Graph 1 asserts exactly $X \perp Y$, so it is an I-map of $P_1$; Graphs 2 and 3 encode no independencies (the empty set is a subset of every independence set), so they are I-maps as well. All three qualify, with Graph 1 the smallest — and since $I(\text{Graph 1}) = I(P_1)$, Graph 1 is also the perfect map (P-map) of $P_1$ (end of this section).
Distribution $P_2$:

| $X \setminus Y$ | $Y = y_1$ | $Y = y_2$ |
| --- | --- | --- |
| $X = x_1$ | 0.26 | 0.34 |
| $X = x_2$ | 0.14 | 0.26 |

No cell equals the product of its marginals (e.g. $0.6 \times 0.4 = 0.24 \ne 0.26$), so $I(P_2) = \emptyset$. Now only Graphs 2 and 3 — which assert nothing — are I-maps; Graph 1 asserts $X \perp Y$, which fails in $P_2$, so it is not an I-map — but it is a D-map of $P_2$ (below). With two variables the I-map test is a table lookup; with many variables we need a graph-native criterion — exactly what d-separation provides next.
Minimal I-map: $\mathcal{G}$ is a minimal I-map for $P$ if it is an I-map for $P$ and if the removal of even a single edge renders it not an I-map. A distribution may have several minimal I-maps, each corresponding to a specific node-ordering; and the fact that $\mathcal{G}$ is a minimal I-map for $P$ is far from a guarantee that $\mathcal{G}$ captures the independence structure in $P$ — minimality promises "no over-asserting", not "no omissions".
The dual notion: $\mathcal{G}$ is a D-map (dependency map) for $P$ if $I(P) \subseteq I(\mathcal{G})$ — every independence of $P$ is mirrored by a separation in the graph; the graph misses nothing. If both inclusions hold and $I(\mathcal{G}) = I(P)$, then $\mathcal{G}$ is a perfect map (P-map) for $P$: graph separation and distributional independence match exactly. When a P-map exists it is unique up to I-equivalence — a distribution can have many P-maps, all I-equivalent to each other. Not every distribution has a directed or an undirected P-map (Lecture 3 gives counterexamples in both directions), so I-map, D-map, and P-map are a vocabulary whose strength differences matter.

## d-Separation: From Local Structures to a Global Criterion

Objective: determine which independencies hold for every distribution $P$ that factorizes over $\mathcal{G}$. Textbook criterion (Definition 1): variables $X$ and $Y$ are d-separated (the D stands for directed edges) given $Z$ if they are separated in the moralized ancestral graph. The construction has two steps: the ancestral graph keeps only the nodes of interest ($X \cup Y \cup Z$) plus all their ancestors; moralization connects parents that share a child ("marrying" them) and then drops every edge's direction. The test is then ordinary undirected separation.
The criterion works because moralization translates the three local structures into one undirected language: cascades and common parents become ordinary paths through the middle node, blocked by observing it; a V-structure's two parents get directly connected by the marriage edge, so observing the child still leaves the two connected (dependent). Restricting to the ancestral graph handles the case of observing a collider's descendant, which activates the V-structure — the descendant chain is pulled back into the picture.
The practical, equivalent definition is based on active paths. First, a trail: if $X_i$ and $X_{i+1}$ are connected by an edge in either direction for every $i$, then $X_1 \rightleftharpoons \cdots \rightleftharpoons X_k$ is a trail. Two-edge trails $X \rightleftharpoons Z \rightleftharpoons Y$ come in four types, each deciding whether influence can flow:

- Causal trail $X \rightarrow Z \rightarrow Y$: active if and only if $Z$ is not observed;
- Evidential trail $X \leftarrow Z \leftarrow Y$: active if and only if $Z$ is not observed;
- Common cause $X \leftarrow Z \rightarrow Y$: active if and only if $Z$ is not observed;
- Common effect $X \rightarrow Z \leftarrow Y$: active if and only if $Z$ or one of its descendants is observed.

Active trail (Definition 3.6): the trail $X_1 \rightleftharpoons \cdots \rightleftharpoons X_n$ is active given the observed set $Z$ if, at every v-structure $X_{i-1} \rightarrow X_i \leftarrow X_{i+1}$ along it, $X_i$ or one of its descendants is in $Z$, and no other node on the trail is in $Z$ — for influence to flow along a longer trail, every two-edge segment inside it must allow flow. d-Separation (Definition 3.7): for node sets $X, Y, Z$, if there is no active trail given $Z$ connecting any node in $X$ to any node in $Y$, then $X$ and $Y$ are d-separated given $Z$, written $dsep_{\mathcal{G}}(X; Y \mid Z)$. The graph's global independencies are exactly its d-separation assertions:

$$I(\mathcal{G}) : \{X \perp Z \mid Y : dsep_{\mathcal{G}}(X; Z \mid Y)\}$$

The "Bayes-ball" algorithm turns influence flow into a bouncing ball: shade the observed nodes, then send a ball from $X$ bouncing along edges. The rules compress into one sentence: an unobserved non-collider lets the ball pass or bounce freely; an observed non-collider stops it; a collider behaves oppositely — only when it (or one of its descendants) is observed can the ball "turn" there. $X$ is d-separated from $Z$ given $Y$ if and only if no ball can be sent from any node in $X$ to any node in $Z$. The three local structures are precisely Bayes-ball's three local rules.
Worked example (the in-class one): a four-variable graph with edges $\{x_1 \rightarrow x_3,\ x_1 \rightarrow x_4,\ x_2 \rightarrow x_3\}$ — $x_1$ is the parent of both $x_3$ and $x_4$, and $x_2$ joins $x_1$ in a v-structure at $x_3$. Only two active structures appear: the common cause $x_3 \leftarrow x_1 \rightarrow x_4$ (active while $x_1$ is unobserved) and the common effect $x_2 \rightarrow x_3 \leftarrow x_1$ (active only once $x_3$ is observed). To find the independencies, consider all trails of length greater than 1 (a node cannot be independent of its parent):

- Trail $x_2 \rightleftharpoons x_3 \rightleftharpoons x_1$: a v-structure, blocked as long as $x_3$ is not observed, giving $(x_2 \perp x_1)$ and $(x_2 \perp x_1 \mid x_4)$;
- Trail $x_3 \rightleftharpoons x_1 \rightleftharpoons x_4$: a common cause, blocked once $x_1$ is observed, giving $(x_3 \perp x_4 \mid x_1)$ and $(x_3 \perp x_4 \mid \{x_1, x_2\})$.

- The only trail of length 3 is $x_2 \rightleftharpoons x_3 \rightleftharpoons x_1 \rightleftharpoons x_4$, and it passes through both structures: blocked at the v-structure while $x_3$ is unobserved (giving $(x_2 \perp x_4)$ and $(x_2 \perp x_4 \mid x_1)$), blocked at the common cause once $x_1$ is observed (giving $(x_2 \perp x_4 \mid \{x_1, x_3\})$) — the two blocking mechanisms agree on the same assertion set.

For the reverse check, note what is not independent: given $\{x_3\}$, $x_2$ and $x_4$ become dependent (the v-structure is activated); marginally $x_3$ and $x_4$ are dependent (the common cause is active). Collecting every assertion (all graph claims on this page were re-verified line by line with a d-separation implementation):

$$
\begin{aligned}
I(\mathcal{G}) = \{& (x_2 \perp x_1), (x_2 \perp x_1 \mid x_4), \\
& (x_3 \perp x_4 \mid x_1), (x_3 \perp x_4 \mid \{x_1, x_2\}), \\
& (x_2 \perp x_4), (x_2 \perp x_4 \mid x_1), (x_2 \perp x_4 \mid \{x_1, x_3\}), \\
& (x_2 \perp \{x_1, x_4\}) \}
\end{aligned}
$$

## The Equivalence Theorem and the Reliability of d-Separation

The directed version of the Equivalence Theorem that runs through the course: for a graph $\mathcal{G}$, let $D_1$ be the family of distributions satisfying $I(\mathcal{G})$ and $D_2$ the family of distributions that factor according to $\mathcal{G}$; then $D_1 \equiv D_2$. Factorization means the joint is written as

$$P(X) = \prod_{i=1:d} P(X_i \mid X_{\pi_i})$$

where $X_{\pi_i}$ is the set of parents of $X_i$ among the variables preceding it in a topological order. Read both directions: separation properties in the graph translate into independence properties of the variables; and every conditional independence read off the graph must actually be satisfied by the distributions it represents. Soundness: if $P$ factorizes according to $\mathcal{G}$, then $I(\mathcal{G}) \subseteq I(P)$ — every independence certified by d-separation is satisfied by $P$; the graph never over-asserts.
"Completeness" must be stated with care. The claim "independencies that hold in $P$ must be discoverable by d-separation" is not always true: a distribution that factorizes over $\mathcal{G}$ can still contain additional independencies that are not reflected in the structure. The official counterexample: let $A$ and $B$ be two independent variables; the DAG $A \rightarrow B$ encodes no independencies ($I(G) = \emptyset$), hence is an I-map for any distribution over the pair — the empty set is a subset of every set. But we can fill in the CPT so that independencies hold in $P$ which do not follow from d-separation: take $P(A=1) = 0.4$ and $P(B=1 \mid A=0) = P(B=1 \mid A=1) = 0.7$; then $P(B=1) = 0.7$ regardless of $A$, so $A \perp B$ holds in $P$ — an independence invisible to the graph.
Two theorems from the textbook repair the "almost": (1) if $X$ and $Y$ are not d-separated given $Z$ in $\mathcal{G}$, then $X$ and $Y$ are dependent in some distribution $P$ that factorizes over $\mathcal{G}$; (2) for almost all distributions $P$ that factorize over $\mathcal{G}$ — all except a set of measure zero in the space of CPD parameterizations — $I(P) = I(\mathcal{G})$. So d-separation characterizes the independencies of the factorizing family exactly, up to measure zero.

## The Student Network: A Fully Worked Example

The textbook's classic (Koller & Friedman, Ch. 3, the "student network"; the numbers below are this page's own, chosen for hand computation): course difficulty $D$ (hard or not), student intelligence $I$ (high or not), grade $G$ ($g_1$ high / $g_2$ medium / $g_3$ low), SAT score $S$ (high or not), and recommendation letter $L$ (good or not); edges: $D \rightarrow G$, $I \rightarrow G$, $I \rightarrow S$, $G \rightarrow L$. The conditional probability tables:

| $D$ | $I$ | $P(g_1 \mid D, I)$ | $P(g_2 \mid D, I)$ | $P(g_3 \mid D, I)$ |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0.3 | 0.4 | 0.3 |
| 0 | 1 | 0.9 | 0.08 | 0.02 |
| 1 | 0 | 0.05 | 0.25 | 0.7 |
| 1 | 1 | 0.5 | 0.4 | 0.1 |

| Distribution | Parameter |
| --- | --- |
| $P(D=1)$ | 0.4 |
| $P(I=1)$ | 0.3 |
| $P(S=1 \mid I=0)$ | 0.05 |
| $P(S=1 \mid I=1)$ | 0.8 |
| $P(L=1 \mid g_1)$ | 0.9 |
| $P(L=1 \mid g_2)$ | 0.6 |
| $P(L=1 \mid g_3)$ | 0.1 |

Parameter count: $P(D)$ and $P(I)$ take 1 each; $P(G \mid D, I)$ has four rows of 2 free parameters, 8 in all; $P(S \mid I)$ takes 2; and $P(L \mid G)$ takes 3 (since $G$ takes 3 values) — 15 parameters in total, against the full joint table over $2 \times 2 \times 3 \times 2 \times 2 = 48$ states with 47 free parameters.
Marginals and conditionals (each number below was computed and cross-checked in exact rational arithmetic in Python): $P(G = g_1) = 0.362$, $P(G = g_2) = 0.3004$, $P(G = g_3) = 0.3376$; the letter is good with probability $P(L=1) = 0.5398$; after seeing a good letter, the posterior that the student is smart is $P(I=1 \mid L=1) = 0.4424$, a clear update from the prior of $0.3$.
Explaining away, numerically: on seeing only a low grade, $P(I=1 \mid G=g_3) = 0.0462$; upon further learning that the exam was hard ($D=1$), $P(I=1 \mid G=g_3, D=1) = 0.0577$ — "the exam was hard" absorbs part of the accusation that a low grade reflects weak intelligence. Symmetrically, $P(D=1 \mid G=g_3) = 0.6161$: a low grade also lifts the "hard exam" posterior well above its 0.4 prior. At the collider $D \rightarrow G \leftarrow I$, conditioning on $G$ couples the two causes.
The graph-reading criteria verify on the same network (every assertion checked twice: once by a d-separation program, once by exact numeric conditional-independence tests): $D \perp I$, $D \perp S$, $D \perp L \mid G$, $S \perp L \mid G$, $L \perp I \mid G$ all hold; given $G$, $D$ and $S$ become dependent (collider activation); observing only the letter $L$ — a descendant of $G$ — also activates the $D$–$S$ dependence; $S$ and $L$ are marginally dependent but independent given $G$. The reading intuition: the v-structure at $G$ is the network's master switch — touch it alone and the global correlation structure moves.
Deploying a network in the real world takes three engineering steps (the gist of the textbook's Box 3.C): picking variables precisely (observable, with specified domains; sometimes hidden variables help render the observed ones conditionally independent); picking a structure consistent with the causal order (enough variables to approximate the real causal chain); and picking probability estimates for the events (data collection may be difficult, but small errors have little effect — though the network is sensitive to events assigned probability zero, and to the relative sizes of probabilities). Done correctly, the model is useful and not too complex to use — the cost of inference is the subject of Lecture 4, and the student network is exactly the running example for variable elimination there.

## Summary

The takeaways of this lecture:

- A Bayesian network writes the joint as $\prod_i P(X_i \mid Pa_{X_i})$: the chain rule truncated at each node's parents; parameters grow exponentially with the number of parents but only linearly with the number of nodes (18 versus 255 for the eight-variable pathway);
- Three local structures: common parent and cascade — observing the middle variable blocks influence; V-structure — the opposite, observing the effect activates correlation between the causes (explaining away);
- I-map requires $I(\mathcal{G}) \subseteq I(P)$ (the graph asserts no false independencies); D-map is the dual (the graph omits no true independence); P-map is equality, unique up to I-equivalence; a minimal I-map depends on the node ordering and still does not capture the full structure;
- d-separation = separation in the moralized ancestral graph = no active trail = unreachable by Bayes-ball; $I(\mathcal{G})$ is exactly the set of d-separation assertions;
- Equivalence Theorem: the family of distributions satisfying $I(\mathcal{G})$ equals the family factorizing according to $\mathcal{G}$; soundness always holds, completeness holds for almost all distributions;
- The student network: 15 parameters against the full table's 47; $P(L=1) = 0.5398$; explaining away lifts $P(I=1 \mid G=g_3)$ from 0.0462 to 0.0577 once the exam is known to be hard.

## Further Reading

- The official scribe notes for this lecture (sailinglab.github.io/pgm-spring-2019/notes/lecture-02/, the source of this page): [Lecture 2: Bayesian Networks](https://sailinglab.github.io/pgm-spring-2019/notes/lecture-02/);
- Koller & Friedman, Probabilistic Graphical Models, [Chapter 3](https://www.cs.cmu.edu/~epxing/Class/10708-17/readings/Ch%203.pdf) (the assigned reading; full proofs of d-separation soundness and completeness, plus knowledge engineering);
- Jordan, [Graphical Models](https://www.cs.cmu.edu/~epxing/Class/10708-17/reading/graphical_model_Jordan.pdf) (the survey listed in Lecture 1; its Sections 2–3 cover this lecture and the next).
