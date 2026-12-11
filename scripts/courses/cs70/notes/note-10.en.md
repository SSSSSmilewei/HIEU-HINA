# Note 10: Graph Theory: An Introduction

> This page follows the official UC Berkeley CS70 notes (© UC Berkeley Regents, eecs70.org), lightly edited for clarity. For internal study use only.

## Introduction: The Seven Bridges of Königsberg

One of the fundamental ideas in computer science is the notion of abstraction: capturing the essence or the core of some complex situation by a simple model. Some of the largest and most complex entities we might deal with include the internet, the brain, maps, and social networks. In each case, there is an underlying "network" or graph that captures the important features that help us understand these entities more deeply. In the case of the internet, this graph specifies how web pages link to one another; in the case of the brain, it is the interconnection network between neurons. We can describe these ideas in the beautiful framework of graph theory, which is the subject of this note.

Remarkably, graph theory has its origins in a simple evening pastime of the residents of Königsberg, Prussia (nowadays Kaliningrad, Russia) a few centuries ago. Through their city ran the Pregel river, separating Königsberg into two banks $A$ and $D$ and islands $B$ and $C$, and seven bridges connected them. As the residents of the city took their evening walks, many would try to solve the challenge of picking a route that would cross each of the seven bridges precisely once and return to the starting point.

In 1736, the brilliant mathematician Leonhard Euler proved this task to be impossible. How did he do it? The key is to realize that for the purpose of choosing such a route, the city map can be replaced by a graph in which each land mass $A$, $B$, $C$, and $D$ is replaced by a point (shown as a small circle), and each bridge by a line segment. With this abstraction in place, the task of choosing a route can be restated as follows: trace through all the line segments and return to the starting point without lifting the pen, and without traversing any line segment more than once. The proof of impossibility is simple. Under these tracing rules, the pen must enter each point as many times as it exits it, and therefore the number of line segments incident to that point must be even. But in our graph, each point has an odd number of line segments incident to it, so it is impossible to carry out such a tracing. Actually Euler did more: he gave a precise condition under which the tracing can be carried out. For this reason, Euler is generally hailed as the inventor of graph theory.

## Formal Definitions

Formally, an (undirected) graph is defined by a set of vertices $V$ and a set of edges $E$. The vertices correspond to the points above, and the edges correspond to the line segments between the vertices. In the Königsberg example, $V = \{A, B, C, D\}$ and $E = \{\{A, B\}, \{A, B\}, \{A, C\}, \{B, C\}, \{B, D\}, \{B, D\}, \{C, D\}\}$. Note that here $E$ is a multiset (a set where an element can appear multiple times), because in the Königsberg example there are multiple bridges between a pair of banks. Unless otherwise stated, we will generally not allow multiple edges between a single pair of vertices, i.e., we will require $E$ to be a set, not a multi-set. Thus between any pair of vertices there is either 0 or 1 edge.

More generally, we can also define a directed graph. If an edge in an undirected graph represents a street, then an edge in a directed graph represents a one-way street. To make this formal, let $V$ be the vertex set of a graph $G$. Then the set of directed edges $E$ is a subset of $V \times V$, i.e., $E \subseteq V \times V$. (Recall that $U \times V$ denotes the Cartesian product of the sets $U$ and $V$, defined as $U \times V = \{(u, v) : u \in U,\ v \in V\}$.) For example, if $V = \{1, 2, 3, 4\}$ and $E = \{(1, 2), (1, 3), (1, 4)\}$, then the corresponding graph is the directed graph $G_1$ shown in Figure 2 of the official notes.

Note that each edge in $G_1$ has a direction specified by an arrow; thus, for example, $(1, 2) \in E$ but $(2, 1) \notin E$. Directed graphs are useful in modeling one-way relationships, such as one-way streets between two locations. On the other hand, if each edge goes in both directions, i.e., $(u, v) \in E$ iff $(v, u) \in E$, then we call the graph undirected. For undirected graphs we drop the ordered pair notation for edges, and simply denote the edge between $u$ and $v$ by the set $\{u, v\}$. Undirected graphs naturally model relationships such as two-way streets between locations; the graph $G_2$ in Figure 2 of the official notes is an example. In either case, a graph is formally specified as an ordered pair $G = (V, E)$, where $V$ is the vertex set and $E$ is the edge set (directed or undirected).

**Concept check:** What are the vertex and edge sets $V$ and $E$ for the graph $G_2$, referring to Figure 2 of the official notes?

Let us continue our discussion with an example from social networks, an area in which graph theory plays a fundamental role. Suppose you wish to model a social network in which vertices correspond to people, and edges correspond to the following relationship between people: we say Alex recognizes Bridget if Alex knows who Bridget is (but Bridget does not necessarily know who Alex is). We would use a directed graph to model this situation, since the relationship is not symmetrical. On the other hand, if we instead wanted to model the relationship that Alex and Bridget know each other, then we would use an undirected graph. Introducing some further useful terminology, we say that edge $e = \{u, v\}$ (or $e = (u, v)$) is incident on vertices $u$ and $v$, and that $u$ and $v$ are neighbors or adjacent. If $G$ is undirected, then the degree of vertex $u \in V$ is the number of edges incident on $u$, i.e., $\mathrm{degree}(u) = |\{v \in V : \{u, v\} \in E\}|$. A vertex $u$ whose degree is 0 is called an isolated vertex, since there is no edge which connects $u$ to the rest of the graph.

**Concept check:** What does the degree of a vertex represent in our undirected social network in which an edge $\{u, v\}$ means $u$ and $v$ know each other? How should we interpret an isolated vertex?

A directed graph, on the other hand, has two different notions of degree due to the directions on the edges: the in-degree of a vertex $u$ is the number of edges from other vertices to $u$, and the out-degree of $u$ is the number of edges from $u$ to other vertices.

**Concept check:** What do the in-degree and out-degree of a vertex represent in our directed social network in which an edge $(u, v)$ means $u$ recognizes $v$?

Finally, our definition of a graph thus far allows edges of the form $\{u, u\}$ (or $(u, u)$), i.e., a self-loop. In our social network, however, this gives us no interesting information (it means that a person recognizes him/herself!). Thus, here and in general in these notes, we shall assume that our graphs have no self-loops, unless stated otherwise.

### Paths, Walks, and Cycles

Let $G = (V, E)$ be an undirected graph. A path in $G$ is a sequence of edges $\{v_1, v_2\}, \{v_2, v_3\}, \ldots, \{v_{n-2}, v_{n-1}\}, \{v_{n-1}, v_n\}$. In this case we say that there is a path between $v_1$ and $v_n$. For example, suppose the graph $G_3$ below models a residential neighborhood in which each vertex corresponds to a house, and two houses $u$ and $v$ are neighbors if there exists a direct road from $u$ to $v$: the four houses $1, 2, 3, 4$ form a square with roads $\{1, 2\}, \{2, 3\}, \{3, 4\}, \{4, 1\}$, plus one diagonal road $\{1, 3\}$.

**Concept check:** What is a shortest path from house 2 to house 4 in $G_3$? How about a longest path, assuming no house is visited twice?

In this class, we assume a path is simple, meaning $v_1, \ldots, v_n$ are distinct. This makes complete sense in our housing example $G_3$: if you wanted to drive from house 2 to 4 via house 1, why would you visit house 1 more than once? A cycle (or circuit) is a sequence of edges $\{v_1, v_2\}, \{v_2, v_3\}, \ldots, \{v_{n-2}, v_{n-1}\}, \{v_{n-1}, v_n\}, \{v_n, v_1\}$, where $v_1, \ldots, v_n$ are distinct. Thus a cycle is a path from $v_1$ to $v_n$, plus the edge $\{v_n, v_1\}$ taking us back to $v_1$ again.

**Concept check:** Give a cycle starting at house 1 in $G_3$. (For example, $\{1, 2\}, \{2, 3\}, \{3, 1\}$.)

Suppose now that your aim is not to go from 2 to 4 as quickly as possible, but to take a leisurely stroll from 2 to 4 via the sequence $\{2, 1\}, \{1, 2\}, \{2, 3\}, \{3, 4\}$. A sequence of edges with possibly repeated vertices, such as this one, is called a walk from 2 to 4. Analogous to the relationship between paths and cycles, a tour is a walk which starts and ends at the same vertex. For example, $\{2, 1\}, \{1, 3\}, \{3, 4\}, \{4, 1\}, \{1, 2\}$ is a tour. Here is a quick summary of all of these terms:

| Term | no repeated vertices | no repeated edges | start = end |
| --- | --- | --- | --- |
| Walk | | | |
| Path | ✓ | ✓ | |
| Tour | | | ✓ |
| Cycle | ✓ (except start and end) | ✓ | ✓ |

**Remark:** In this class, we will do our best to remind you of the subtleties in the definitions of the terms; don't worry too much about the formal definitions, as long as you understand the ideas.

### Connectivity

Much of what we discuss in this note revolves around the notion of connectivity. A graph is said to be connected if there is a path between any two distinct vertices. For example, our residential network $G_3$ above is connected, since one can drive from any house to any other house via some sequence of direct roads. On the other hand, consider the following disconnected graph: vertices $1, 2, 3$ form a triangle, vertex $4$ is connected to nothing, and vertices $5, 6, 7$ form another triangle.

**Concept check:** What would a disconnected vertex represent in our residential network? Why would you not want to design a neighborhood this way?

Note that any graph (even a disconnected one) always consists of a collection of connected components, i.e., sets $V_1, \ldots, V_k$ of vertices, such that all vertices in a set $V_i$ are connected. For example, the graph above is not connected, but nevertheless consists of three connected components: $V_1 = \{1, 2, 3\}$, $V_2 = \{4\}$, and $V_3 = \{5, 6, 7\}$.

## Eulerian Tours: Back to the Seven Bridges of Königsberg

With a formal underpinning in graph theory under our belts, we are ready to revisit the Seven Bridges of Königsberg. What exactly is this problem asking? It says: given a graph $G$ (in this case, an abstraction of Königsberg), is there a walk in $G$ that uses each edge exactly once? We call any such walk in a graph an Eulerian walk. (In contrast, by definition a walk can normally visit each edge or vertex as many times as desired.) Moreover, if an Eulerian walk is closed, i.e., it ends at its starting point, then it is called an Eulerian tour. Thus, the Seven Bridges of Königsberg asks: given a graph $G$, does it have an Eulerian tour? We now give a precise characterization of this in terms of simpler properties of the graph $G$. For this, define an even degree graph as a graph in which all vertices have even degree.

**Theorem 10.1 (Euler's Theorem, 1736).** An undirected graph $G = (V, E)$ has an Eulerian tour iff $G$ is even degree, and connected (except possibly for isolated vertices).

The official notes defer the proof to the homework (HW 5, Problem 5); here we give the full proof following the official solution.

**Necessity (Eulerian tour $\Rightarrow$ even degree and connected).** Assume $G$ has an Eulerian tour. Every non-isolated vertex lies on the tour, so all non-isolated vertices are connected to each other, i.e., $G$ is connected (except possibly for isolated vertices). Next, we prove that each vertex has even degree by showing that all edges incident to a vertex can be paired up. Notice that every time the tour enters a vertex along an edge, it exits along a different edge, and these two edges can be paired up (they are never again traversed in the tour). The only exception is the start vertex, where the first edge leaving it cannot be paired in this way. But notice that by definition, the tour necessarily ends at the start vertex. Therefore, the first edge can be paired with the last edge entering the start vertex. So all edges incident to any vertex of the tour can be paired up, and therefore each vertex has even degree.

**Sufficiency (even degree and connected $\Rightarrow$ Eulerian tour).** The official solution gives a recursive algorithm for finding an Eulerian tour, and proves by induction that it correctly outputs an Eulerian tour. We start with a useful subroutine, $\mathrm{FindTour}(G, s)$, which finds a tour (not necessarily Eulerian) in $G$: it starts walking from a vertex $s \in V$, at each step choosing any untraversed edge incident to the current vertex, until it gets stuck because there is no more adjacent untraversed edge. We now argue that FindTour must in fact get stuck at the original vertex $s$: by an easy induction on the length of the walk, whenever FindTour enters any vertex $v \ne s$, it has traversed an odd number of edges incident to $v$; since every vertex in $G$ has even degree, this means every time it enters $v \ne s$, there is at least one untraversed edge incident to $v$, and therefore the walk cannot get stuck there. Whenever it enters $s$, the number of traversed incident edges is even, so the only vertex it can get stuck at is $s$.

The recursive algorithm $\mathrm{Euler}(G, s)$ is given as follows:

```text
Euler(G, s):
    T = FindTour(G, s)
    let G1, ..., Gk be the connected components
        when the edges in T are removed from G
    let si be the first vertex in T that intersects Gi
    output Splice(T, Euler(G1, s1), ..., Euler(Gk, sk))
```

We prove by induction on the number of edges $m$ of $G$ that $\mathrm{Euler}(G, s)$ outputs an Eulerian tour in $G$. Base case $m = 0$: the graph has no edges, so there is no tour to find, and the claim is trivial. Induction hypothesis: $\mathrm{Euler}(G, s)$ outputs an Eulerian tour in any even degree, connected graph (up to isolated vertices) with at most $m$ edges. Induction step: suppose $G$ has $m + 1$ edges. Recall that $T = \mathrm{FindTour}(G, s)$ is a tour, and therefore uses an even number of edges at every vertex it visits. When we remove the edges of $T$ from $G$, we are therefore left with an even degree graph with fewer edges, but it might be disconnected. Let $G_1, \ldots, G_k$ be the connected components. Each such component has even degree and is connected (up to isolated vertices). Moreover, $T$ intersects each of the $G_i$, and as we traverse $T$ there is a first vertex $s_i$ where it intersects $G_i$. By the induction hypothesis, $\mathrm{Euler}(G_i, s_i)$ outputs an Eulerian tour of $G_i$. Now by the definition of Splice, it splices the individual tours together into one large tour whose union is all the edges of $G$, hence an Eulerian tour. This completes the induction and the proof.

**Concept check:** Why does Theorem 10.1 imply the answer to the Seven Bridges of Königsberg is no? (In the Königsberg graph, the four land masses $A, B, C, D$ have degrees $3, 5, 3, 3$ respectively — all odd — so the even degree condition fails.)

## Trees and Complete Graphs

In this section we introduce two very important special classes of graphs, namely complete graphs and trees. These graphs are maximal and minimal, respectively, among all connected graphs, in a sense that we will discuss in more detail in Section 5.

### Complete Graphs

We start with the simplest class of graphs, the complete graphs. Why are such graphs called complete? Because they contain the maximum number of edges possible. In other words, in an (undirected) complete graph, every pair of (distinct) vertices $u$ and $v$ are connected by an edge $\{u, v\}$. The official notes show the complete graphs on $n = 2, 3, 4$ vertices: $K_2$ is a single edge on two vertices; $K_3$ is a triangle; $K_4$ has four vertices with all six edges present. The notation $K_n$ denotes the unique complete graph on $n$ vertices. Formally, we can write $K_n = (V, E)$ with $|V| = n$ and $E = \{\{v_i, v_j\} \mid v_i \ne v_j,\ v_i, v_j \in V\}$.

**Concept check:** Can you draw $K_5$, the complete graph on $n = 5$ vertices? What is the degree of every vertex in $K_n$? (Every vertex is adjacent to the other $n - 1$ vertices, so the degree is $n - 1$.)

**Exercise.** How many edges are there in $K_n$? (The official notes give the answer: $n(n-1)/2$.) Verify that the $K_5$ you drew has this many edges, i.e., $10$.

Finally, we can also introduce complete directed graphs, which are defined as you might expect: for any pair of vertices $u$ and $v$, both $(u, v)$ and $(v, u)$ belong to $E$.

### Trees

A tree is a connected graph that contains no cycles. In fact, there are several equivalent definitions for when a graph $G = (V, E)$ is a tree, including the following:

1. $G$ is connected and contains no cycles.
2. $G$ is connected and has $n - 1$ edges (where $n = |V|$).
3. $G$ is connected, and the removal of any single edge disconnects $G$.
4. $G$ has no cycles, and the addition of any single edge creates a cycle.

The official notes display three example trees. In words: a "chain" (a path such as $\{1, 2\}, \{2, 3\}, \{3, 4\}$), a "star" (a center vertex with several leaves hanging off it), and a mix of the two shapes are all trees.

**Concept check:** Convince yourself that the examples above satisfy all four equivalent definitions of a tree. Also give an example of a graph which is not a tree (for instance $K_3$: it is connected but contains a cycle, and its edge count $3$ violates $n - 1 = 2$).

Note that, for any given number of vertices $n$, there are a very large number of possible trees ($n^{n-2}$ to be precise, by Cayley's formula). This is in sharp contrast to complete graphs, which are unique for any given $n$.

Why are trees important? One reason is that many graph-theoretical problems which are computationally intractable on arbitrary graphs, such as the Maximum Cut problem, are easy to solve on trees. Another reason is that they model many types of natural relationships between objects. To demonstrate, we introduce the concept of a rooted tree. In a rooted tree, there is a designated node called the root, which we think of as sitting at the top of the tree. The bottom-most nodes are called leaves, and the intermediate nodes are called internal nodes. Note that in a rooted tree, a root is never a leaf. In particular, this differs from an unrooted tree; in an unrooted tree, leaves are any vertex of degree 1. The depth $d$ of the tree is the length of the longest path from the root to a leaf. Moreover, the tree can be thought of as grouped into layers or levels, where the $k$-th level for $k \in \{0, 1, \ldots, d\}$ is the set of vertices which are connected to the root via a path consisting of precisely $k$ edges. The example tree in the official notes has depth $3$: the root $1$ is on level 0, and level 3 consists of the leaves $8, 9, 10, 11, 12, 13, 14, 15$.

**Concept check:** What is the depth of the tree above? (Official answer: $3$.) Which vertices are on level 0 of the tree above? How about on level 3?

Where do rooted trees come in handy? Consider, for example, the setting of bacterial cell division. In this case, the root might represent a single bacterium, and each subsequent layer corresponds to cell division in which the bacterium divides into two new bacteria. Rooted trees can also be used to allow fast searching of ordered sets of elements, such as in binary search trees, which you may have already encountered in your studies.

One of the nice things about trees is that induction works particularly well in proving properties of them. Let us demonstrate with a case in point: we shall prove that the first two definitions of a tree given above are indeed equivalent.

**Theorem 10.2.** The statements "$G$ is connected and contains no cycles" and "$G$ is connected and has $n - 1$ edges" are equivalent.

**Proof (forward direction).** We prove using strong induction on $n$ that if $G$ is connected and contains no cycles, then $G$ is connected and has $n - 1$ edges. Assume $G = (V, E)$ is connected and contains no cycles. Base case ($n = 1$): $G$ is a single vertex and has no edges. Thus, the claim holds. Inductive hypothesis: assume the claim is true for $1 \le n \le k$. Inductive step: we show the claim for $n = k + 1$. Remove an arbitrary vertex $v \in V$ from $G$ along with its incident edges, and call the resulting graph $G'$. Clearly, removing a vertex cannot create a cycle; thus, $G'$ contains no cycles. However, removing $v$ may result in a disconnected graph $G'$, in which case the induction hypothesis cannot be applied to $G'$ as a whole. Thus, we have two cases to examine — either $G'$ is connected, or it is disconnected. Here, we show the former case, as it is simpler and captures the essential proof ideas; the latter case is completed in Problem 2 at the end of this note. So, assume $G'$ is connected. But now $G'$ is a connected graph with no cycles on $k$ vertices, so we can apply the induction hypothesis to $G'$ to conclude that $G'$ has $k - 1$ edges. Let us now add $v$ back to $G'$ to obtain $G$. How many edges can be incident on $v$? Well, since $G'$ is connected, then if $v$ is incident on more than one edge, $G$ will contain a cycle. But by assumption $G$ has no cycles! Thus, $v$ must be incident on exactly one edge, implying $G$ has $(k - 1) + 1 = k$ edges, as desired.

**Proof (converse direction).** We prove using contradiction that if $G$ is connected and has $n - 1$ edges, then $G$ is connected and contains no cycles. Assume $G$ is connected, has $n - 1$ edges, and contains a cycle. Then, by the definition of a cycle, removing any edge in the cycle does not disconnect the graph $G$. In other words, we can remove an edge in the cycle to obtain a new connected graph $G'$ with $n - 2$ edges. However, we claim that $G'$ must be disconnected, which yields our desired contradiction. This is because in order for a graph to be connected, it must have at least $n - 1$ edges — a fact that you are asked to prove in Problem 3 at the end of this note. This completes the proof of the converse direction.

## Planar Graphs and Euler's Formula

A graph is planar if it can be drawn on the plane without crossings. The official notes show four planar graphs: notice that the first and second graphs are the same, but drawn differently. Even though the second drawing has crossings, the graph is still considered planar since it is possible to draw it without crossings. The other three graphs shown are not planar. The first one of them is the infamous "three houses–three wells graph," also called $K_{3,3}$ (this notation says there are two sets of vertices, each of size three, and all edges between the two sets of vertices are present). The second is the "complete" graph (every edge is present) with five nodes, or $K_5$. The third is the four-dimensional cube. We shall soon see how to prove that all three graphs are non-planar.

A useful concept is the notion of a bipartite graph, $G = (V, E)$, which is a graph where the vertices are split into two groups and edges only go between groups. More formally, we have $V = L \cup R$ and $E \subseteq L \times R$. Clearly, $K_{3,3}$ is bipartite. Moreover, the four-dimensional cube is bipartite: this follows from the fact that every cycle in the cube has even length. The official notes say the equivalence (even cycles $\Leftrightarrow$ bipartite) will be shown a bit later.

When a planar graph is drawn on the plane, one can distinguish, besides its vertices (their number will be denoted $v$ here) and edges (their number is $e$), the faces of the graph (more precisely, of the drawing). The faces are the regions into which the graph subdivides the plane. One of them is infinite (the "outer" face), and the others are finite. The number of faces is denoted $f$. For example, for the first graph shown $f = 4$, and for the fourth (the cube) $f = 6$.

One basic and important fact about planar graphs is Euler's formula, $v + f = e + 2$ (check it for the graphs above). It has an interesting story. The ancient Greeks knew that this formula held for all polyhedra (check it for the cube, the tetrahedron, and the octahedron, for example), but could not prove it. How do you do induction on polyhedra? How do you apply the induction hypothesis? What is a polyhedron minus a vertex, or an edge? In the 18th century Euler realized that this is an instance of the inability to prove a theorem by induction because it is too weak, something that we saw time and again when we were studying induction. To prove the theorem, one has to generalize polyhedra. And the right generalization is planar graphs.

**Exercise.** Can you see why planar graphs generalize polyhedra? Why are all (convex) polyhedra planar graphs?

**Theorem 10.3 (Euler's formula).** For every connected planar graph, $v + f = e + 2$.

**Proof.** By induction on $e$. It certainly holds when $e = 0$, and $v = f = 1$. Now take any connected planar graph $G$. There are two cases to consider. If $G$ is a tree, then $f = 1$ (drawing a tree on the plane does not subdivide the plane), and $e = v - 1$, so the formula holds. If $G$ is not a tree, find a cycle and delete any edge of the cycle: this amounts to reducing both $e$ and $f$ by one. By induction the formula is true in the smaller graph, and so it must be true in the original one.

**Exercise.** What happens when the graph is not connected? How does the number of connected components $k$ enter the formula? (Answer: $v - e + f = k + 1$. Apply Euler's formula to each connected component and sum; when combining the components, the outer face is overcounted $k - 1$ times. This is also a computation problem in HW 5.)

Take a planar graph with $f$ faces, and consider one face. It has a number of sides, that is, edges that bound it clockwise. Note that an edge may be counted twice, if it has the same face on both sides, as happens for example in a tree (such edges are called "bridges"). Denote by $s_i$ the number of sides of face $i$. Now, if we add up all the $s_i$'s we must get $2e$, because each edge is counted twice, once for the face on its right and once for the face on its left (these may coincide if the edge is a bridge). We conclude that, in any planar graph,

$$\sum_{i=1}^{f} s_i = 2e$$

Now notice that, since we don't allow parallel edges between the same two nodes, and if we assume that there are at least two edges (so there are at least three vertices), every face has at least three sides, or $s_i \ge 3$ for all $i$. It follows that $3f \le 2e$. Solving for $f$ and plugging into Euler's formula we get

$$e \le 3v - 6$$

This is an important fact. First it tells us that planar graphs are sparse: i.e., they cannot have too many edges. A 1,000-vertex connected graph can have anywhere between a thousand and half a million edges. This inequality tells us that for planar graphs the range is much smaller, between 999 and 2,994. It also tells us that $K_5$ is not planar: just notice that it has five vertices and ten edges, and $10 > 3 \times 5 - 6 = 9$.

$K_{3,3}$ has $v = 6$, $e = 9$, so it passes the planarity test with flying colors ($9 \le 3 \times 6 - 6 = 12$). We must think a little harder to show that $K_{3,3}$ is non-planar. Notice that, if we were able to draw it on the plane, there would be no triangles: this is because a triangle would mean that either two wells or two houses are connected to each other, which is not the case. So, we can now strengthen what we get from (1) from $3f \le 2e$ to $4f \le 2e$. Solving for $f$ and plugging into Euler's formula as before now yields the stronger conclusion $e \le 2v - 4$. For $K_{3,3}$: $9 > 2 \times 6 - 4 = 8$, so the inequality is violated, and $K_{3,3}$ is indeed non-planar!

So, we have established that $K_5$ and $K_{3,3}$ are both non-planar. There is something deeper going on: in some sense, these are the only non-planar graphs. This is made precise in the following famous result, due to the Polish mathematician Kuratowski (this is what the "K" stands for).

**Theorem 10.4 (Kuratowski's theorem).** A graph $G$ is non-planar if and only if it contains $K_5$ or $K_{3,3}$.

"Contains" here means the following. For each vertex $w$ of $K_5$ (resp., of $K_{3,3}$), we need to identify a connected subgraph $B_w$ of $G$ so that none of the $B_w$ share any vertices and so that, for every edge $\{u, v\}$ in $K_5$ (resp., in $K_{3,3}$), there is an edge connecting $B_u$ to $B_v$ (it is OK if there are multiple edges connecting $B_u$ and $B_v$). We can think of each of the $B_w$ as representing a vertex of $K_5$ or $K_{3,3}$, and if we "contract" each of the subgraphs $B_w$ into a single vertex, they form a copy of $K_5$ or $K_{3,3}$ (possibly with some extra edges). To see this in action, consider the 4-cube shown in Figure 3 of the official notes: if we denote the vertices on one side of $K_{3,3}$ as $u_1, u_2, u_3$, and those on the other side as $v_1, v_2, v_3$, then the three red "blobs" of vertices are the subgraphs $B_{u_1}, B_{u_2}, B_{u_3}$, while the three green blobs are the subgraphs $B_{v_1}, B_{v_2}, B_{v_3}$ (note that each of these $B$'s is connected, and they are all disjoint). We can now easily check that there is an edge connecting each $B_{u_i}$ with each $B_{v_j}$ — these edges are shown in bold in the figure. (Note that there are many other ways of finding $K_{3,3}$ in the 4-cube.)

**Exercise.** Can you find $K_5$ in the same graph? Just as for $K_{3,3}$ above, this is a bit tricky! (Note that, to show that a graph is not planar, we only have to show that it contains either $K_{3,3}$ or $K_5$; the 4-cube happens to contain both!)

One direction of Kuratowski's theorem is obvious: if a graph contains one of these two non-planar graphs, then of course it is itself non-planar. The other direction, namely that in the absence of these graphs we can draw any graph on the plane, is difficult. If you are interested in a proof, you may want to search for "proof of Kuratowski's theorem".

## Connectivity and Hypercubes

As we have seen, graphs are an abstract and general construct allowing us to represent relationships between objects, such as houses and roads. One particularly important application of graphs is as a representation of the interconnections between routers on the internet (or some other network). To send a packet from one node to another, we need to find a path in this graph from our source to our destination. Therefore, to be able to send a packet from any node to any other node, we need the graph to be connected. A minimally connected graph is called a tree, and it is the most efficient graph (i.e., with the minimum number of edges) we can use to connect any set of vertices. But a tree network is fragile: if any one edge (connection) in a tree network fails, then the network becomes disconnected and there are some nodes we cannot reach. To avoid this situation, we want some kind of redundancy, or robustness, in the connectivity of the network.

At the opposite extreme is the complete graph, which contains a connection between every pair of nodes. This network is extremely well connected.

**Exercise.** What is the minimum number of edges which must be removed from $K_n$ to make it disconnected? (Official hint: how many edges have to be removed to contain an isolated vertex? Answer: $n - 1$ — delete all $n - 1$ edges incident on a single vertex.)

However, the complete graph is completely unrealistic as a network architecture because it contains far too many edges: $n(n-1)/2 \sim n^2$, to be precise. And in practice there is no need for a direct connection between every pair of nodes, as long as the maximum node-to-node distance (also called the "diameter" of the network) is not too large. In this section, we examine a nice family of graphs called the hypercube graphs, which combines the best of both worlds: they are robustly connected and have small diameter, but do not use too many edges.

We have discussed how complete graphs are a class of graphs whose vertices are particularly "well-connected." However, to achieve this strong connectivity, a large number of edges is required, which in many applications of graph theory is infeasible. Consider the example of the Connection Machine, which was a massively parallel computer designed by the company Thinking Machines in the 1980s. The idea of the Connection Machine was to have a million processors working in parallel, all connected via a communications network. If you were to connect each pair of such processors with a direct wire to allow them to communicate (i.e., if you used a complete graph to model your communications network), this would require $10^{12}$ wires! What the builders of the Connection Machine thus decided was to instead use a 20-dimensional hypercube to model their network, which still allowed a strong level of connectivity, while limiting the number of neighbors of each processor in the network to 20. This section is devoted to studying this particularly useful class of graphs, known as hypercubes.

The vertex set of the $n$-dimensional hypercube $G = (V, E)$ is given by $V = \{0, 1\}^n$, where $\{0, 1\}^n$ denotes the set of all $n$-bit strings. In other words, each vertex is labeled by a unique $n$-bit string, such as $00110\cdots0100$. The edge set $E$ is defined as follows: two vertices $x$ and $y$ are connected by an edge $\{x, y\}$ if and only if $x$ and $y$ differ in exactly one bit position. For example, $x = 0000$ and $y = 1000$ are neighbors, but $x = 0000$ and $y = 0011$ are not. More formally, $x = x_1 x_2 \cdots x_n$ and $y = y_1 y_2 \cdots y_n$ are neighbors if and only if there is an $i \in \{1, \ldots, n\}$ such that $x_j = y_j$ for all $j \ne i$, and $x_i \ne y_i$. To help you visualize the hypercube: the 1-dimensional hypercube is the segment $0$—$1$; the 2-dimensional one is a square (vertices $00, 01, 11, 10$); the 3-dimensional one is a cube (vertices $000$ through $111$). We also saw a picture of the 4-dimensional cube earlier, in our discussion of planar graphs.

There is an alternative and useful way to define the $n$-dimensional hypercube via recursion, which we now discuss. Define the 0-subcube (respectively, 1-subcube) as the $(n-1)$-dimensional hypercube with vertices labeled by $0x$ for $x \in \{0, 1\}^{n-1}$ (respectively, $1x$ for $x \in \{0, 1\}^{n-1}$). Then, the $n$-dimensional hypercube is obtained by placing an edge between each pair of vertices $0x$ in the 0-subcube and $1x$ in the 1-subcube.

**Concept check:** Where are the 0- and 1-subcubes in the 3-dimensional hypercube depicted above? Can you use these along with the recursive definition above to draw the 4-dimensional hypercube?

**Exercise.** Prove that the $n$-dimensional hypercube has $2^n$ vertices, and that its diameter (maximum length of a path between any two vertices) is $n$. (Official hint: use the fact that each bit has two possible settings, 0 or 1.) Note that the diameter is exponentially smaller than the number of vertices!

We began this section by singing the praises of the hypercube in terms of its connectivity properties; we now investigate these claims formally. Let us warm up by giving two proofs of a simple property of the hypercube. Each proof relies on one of our two (namely, direct and recursive) definitions of the hypercube.

**Lemma 10.1.** The total number of edges in an $n$-dimensional hypercube is $n 2^{n-1}$.

**Proof 1.** The degree of each vertex is $n$, since $n$ bit positions can be flipped in any $x \in \{0, 1\}^n$. Since each edge is counted twice, once from each endpoint, this yields a total of $n 2^n / 2 = n 2^{n-1}$ edges.

**Proof 2.** By the second (recursive) definition of the hypercube, it follows that $E(n) = 2E(n-1) + 2^{n-1}$, and $E(1) = 1$, where $E(n)$ denotes the number of edges in the $n$-dimensional hypercube. A straightforward induction shows that $E(n) = n 2^{n-1}$.

**Exercise.** Use induction to show that in Proof 2 above, $E(n) = n 2^{n-1}$.

Let us now focus on the question of connectivity, and prove that the $n$-dimensional hypercube is well-connected in the following sense: to disconnect any subset $S \subseteq V$ of vertices from the rest of the graph, a large number of edges must be removed. In particular, we shall see that the number of removed edges must scale with $|S|$. Recall that $V - S$ denotes the set of vertices that are not in $S$.

**Theorem 10.5.** Let $S \subseteq V$ be such that $|S| \le |V - S|$ (i.e., $|S| \le 2^{n-1}$), and let $E_S$ denote the set of edges connecting $S$ to $V - S$, i.e.,

$$E_S := \{\{u, v\} \in E : u \in S,\ v \in V \setminus S\}$$

Then it holds that $|E_S| \ge |S|$.

**Proof.** We proceed by induction on $n$. Base case ($n = 1$): the 1-dimensional hypercube graph has two vertices $0$ and $1$, and one edge $\{0, 1\}$. We also have the assumption $|S| \le 2^{1-1} = 1$, so there are two possibilities. First, if $|S| = 0$, then the claim trivially holds. Otherwise, if $|S| = 1$, then $S = \{0\}$ and $V - S = \{1\}$, or vice versa. In either case we have $E_S = \{\{0, 1\}\}$, so $|E_S| = 1 = |S|$. Inductive hypothesis: assume the claim holds for $1 \le n \le k$. Inductive step: we prove the claim for $n = k + 1$. Recall that we have the assumption $|S| \le 2^k$. Let $S_0$ (respectively, $S_1$) be the vertices from the 0-subcube (respectively, 1-subcube) in $S$. We may assume without loss of generality that $|S_0| \ge |S_1|$: if not, then we can just interchange the roles of $S_0$ and $S_1$ in the argument below. We have two cases to examine.

**Case 1: $|S_0| \le 2^{k-1}$ and $|S_1| \le 2^{k-1}$.** In this case, we can apply the induction hypothesis separately to the 0- and 1-subcubes. This says that, restricted to just the 0-subcube, there are at least $|S_0|$ edges between $S_0$ and its complement (in the 0-subcube), and similarly there are at least $|S_1|$ edges between $S_1$ and its complement (in the 1-subcube). Thus, the total number of edges between $S$ and $V - S$ is at least $|S_0| + |S_1| = |S|$, as desired.

**Case 2: $|S_0| > 2^{k-1}$.** In this case, $S_0$ is unfortunately too large for the induction hypothesis to apply. However, note that since $|S| \le 2^k$, we have $|S_1| = |S| - |S_0| \le 2^{k-1}$, so we can apply the hypothesis to $S_1$. As in Case 1, this allows us to conclude that there are at least $|S_1|$ edges in the 1-subcube crossing between $S$ and $V - S$.

What about the 0-subcube? Here, we cannot apply the induction hypothesis directly, but there is a way to apply it after a little massaging. Consider the set $V_0 - S_0$, where $V_0$ is the set of vertices in the 0-subcube. Note that $|V_0| = 2^k$ and $|V_0 - S_0| = |V_0| - |S_0| = 2^k - |S_0| < 2^k - 2^{k-1} = 2^{k-1}$. Thus, we can apply the inductive hypothesis to the set $V_0 - S_0$: this yields that the number of edges between $S_0$ and $V_0 - S_0$ is at least $2^k - |S_0|$. Adding our totals for the 0-subcube and the 1-subcube so far, we conclude there are at least $2^k - |S_0| + |S_1|$ crossing edges between $S$ and $V - S$. However, our goal was to show that the number of crossing edges is at least $|S|$; we are still short of where we wish to be.

But there are still some edges we have not accounted for — namely, those in $E_S$ which cross between the 0- and 1-subcubes. Since there is an edge between every vertex of the form $0x$ and the corresponding vertex $1x$, we conclude there are at least $|S_0| - |S_1|$ edges in $E_S$ that cross between the two subcubes. Thus, the total number of edges crossing is at least $2^k - |S_0| + |S_1| + |S_0| - |S_1| = 2^k \ge |S|$, as desired.

## Practice Problems

The official notes close with three practice problems; we restate each of them and give solution sketches.

### Problem 1: de Bruijn Sequences

A de Bruijn sequence is a $2^n$-bit circular sequence such that every string of length $n$ occurs as a contiguous substring of the sequence exactly once. For example, for $n = 3$, the circular sequence $00010111$ is a de Bruijn sequence: reading all length-$3$ windows cyclically gives $000, 001, 010, 101, 011, 111, 110, 100$ — each of the eight 3-bit strings exactly once.

It turns out that such sequences can be generated from the de Bruijn graph, which is a directed graph $G = (V, E)$ on the vertex set $V = \{0, 1\}^{n-1}$, i.e., the set of all $n - 1$ bit strings. Each vertex $a_1 a_2 \cdots a_{n-1} \in V$ has two outgoing edges: $(a_1 a_2 \cdots a_{n-1},\ a_2 a_3 \cdots a_{n-1} 0) \in E$ and $(a_1 a_2 \cdots a_{n-1},\ a_2 a_3 \cdots a_{n-1} 1) \in E$.

Therefore, each vertex also has two incoming edges: $(0 a_1 a_2 \cdots a_{n-2},\ a_1 a_2 \cdots a_{n-1}) \in E$ and $(1 a_1 a_2 \cdots a_{n-2},\ a_1 a_2 \cdots a_{n-1}) \in E$. For example, for $n = 4$, the vertex $110$ has two outgoing edges directed toward $100$ and $101$, and two incoming edges from $011$ and $111$. Note that these are directed edges, and self-loops are permitted (e.g., the edge from $00$ to $00$).

The de Bruijn sequence is generated by an Eulerian tour in the de Bruijn graph. Euler's theorem (Theorem 10.1) can be modified to work for directed graphs — all we need to modify is the second condition, which should now say: "for every vertex $v$ in $V$, the in-degree of $v$ equals the out-degree of $v$." Clearly, the de Bruijn graph satisfies this condition, and therefore it has an Eulerian tour. To actually generate the sequence, starting from any vertex, we walk along the tour and add the corresponding bit which was shifted in from the right as we traverse each edge. The official notes depict the de Bruijn graph for $n = 3$, whose vertices are $00, 01, 10, 11$.

**Solution sketch.** For $n = 3$, an Eulerian tour starting at $00$ is $00 \to 00 \to 01 \to 10 \to 01 \to 11 \to 11 \to 10 \to 00$, which traverses each of the $8$ directed edges exactly once; the shifted-in bits are $0, 1, 0, 1, 1, 1, 0, 0$, giving the circular sequence $01011100$ — a cyclic shift of $00010111$.

### Problem 2: Completing the Induction in Theorem 10.2

This problem completes the case in the proof of Theorem 10.2 where $G'$ is disconnected. (a) Suppose in the proof that $G'$ has two distinct connected components $G'_1$ and $G'_2$. Note that strong induction is required: apply the induction hypothesis to $G'_1$ and $G'_2$ separately (each $G'_i$ is connected, acyclic, and has fewer than $k + 1$ vertices), which gives each $G'_i$ exactly $|V(G'_i)| - 1$ edges. Since $G$ is connected, $v$ must have an edge to each component, at least $2$ edges; hence $G$ has at least $(|V(G'_1)| - 1) + (|V(G'_2)| - 1) + 2 = |V(G'_1)| + |V(G'_2)| = k$ edges, as desired.

(b) More generally, $G'$ may have $t \ge 2$ distinct connected components $G'_1, \ldots, G'_t$: by the induction hypothesis each component has $|V(G'_i)| - 1$ edges, and $v$ has at least one edge to each component, so the total is at least $\sum_{i=1}^{t}(|V(G'_i)| - 1) + t = (k+1) - 1 = k$.

**Life lesson.** This question teaches you a general paradigm for solving problems, be it in computer science research or everyday life: when faced with a difficult problem (such as the proof of Theorem 10.2), first try to solve it in the simplest case possible (such as when $G'$ is connected). Then, gradually extend your solution to handle more difficult cases until you establish the general claim (i.e., $G'$ has $t$ connected components).

### Problem 3: Every Connected Graph Has at Least $n-1$ Edges

Prove using induction on the number of vertices $n$ that any connected graph must have at least $n - 1$ edges. Base case $n = 1$: there are no edges, and $0 \ge 0$ holds. Inductive step: let $G$ be a connected graph on $n + 1$ vertices; remove any vertex $v$, and suppose the remaining graph has $t$ connected components with $n_1, \ldots, n_t$ vertices ($\sum_i n_i = n$). Each component is connected, so by the induction hypothesis it has at least $n_i - 1$ edges; and since $G$ is connected, $v$ must have at least one edge to each component. Hence $G$ has at least $\sum_{i=1}^{t}(n_i - 1) + t = n - t + t = n = (n+1) - 1$ edges, completing the induction.
