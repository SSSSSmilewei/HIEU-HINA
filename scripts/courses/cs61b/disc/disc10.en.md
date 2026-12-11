# Discussion 10: Shortest Paths and MSTs

> This page is the original English text of the official CS 61B Spring 2026 Discussion 10 worksheet "Shortest Paths and MSTs" and its official solutions (the two PDFs linked from this course item), provided by the HIANA platform for bilingual reading. Code is kept verbatim.

## Problem 1: Warmup

### (a)

Draw lines to match each algorithm (top row) to the problem it solves (bottom row).

| Dijkstra's | Prim's | Kruskal's | Reverse DFS post-order traversal |
|---|---|---|---|
| Processes vertices in order of distance from source | Grows a tree by adding the shortest edge to a new vertex | Adds edges in order of weight, skipping those that create cycles |  |

| Topological Sort | Minimum Spanning Tree | Shortest Paths |
|---|---|---|
| Order vertices such that for every directed edge u→v, u comes before v in the ordering. | Find a tree with minimum total edge weight that connects all vertices | Find the minimum-weight path from a source vertex to all other vertices |

## Problem 2: The Shortest Path to your Heart

```text
      B ─────── 15 ──────▶ C ◀────── 2 ────── E
      ▲                     │                    ▲
      │                     1                    │
      1                     ▼                    1
      │                                          │
      A ─────── 5 ──────▶ D ─────── 4 ──────▶ F
```

Dijkstra's finds the shortest paths from a starting node v to all other nodes. The overall strategy is to process nodes in order of distance from v, starting from the closest.

```text
 1  PQ = new PriorityQueue()                   // All vertices we haven't yet finalized the shortest
 2                                              // path to, ordered by distance to v.
 3
 4  distTo = {}                                // Map of vertex to best known distance from v.
 5  edgeTo = {}                                // Map of vertex to the vertex we came from.
 6
 7  PQ.add(v, 0)                               // Distance from the starting node v to itself is 0.
 8  distTo[v] = 0
 9  for all other vertices u:
10    PQ.add(u, infinity)                      // Distance infinity because we don't yet
11    distTo[u] = infinity                     // know any paths to u.
12
13  while (not PQ.isEmpty()):
14    u, dist = PQ.pop()                       // u is the closest unprocessed vertex.
15
16    for all vertices w adjacent to u:
17      potentialDist = dist + edgeWeight(u, w)
18
19      if potentialDist < distTo[w]:          // See if there's a shorter path to
20        distTo.put(w, potentialDist)         // each neighbor via u. If so, update
21        PQ.changePriority(w, potentialDist)  // distTo, edgeTo, and the weight in
22        edgeTo[w] = u                        // PQ accordingly.
```

### (a)

Run Dijkstra's algorithm to find the shortest paths from A to every other vertex. You may find it helpful to keep track of the priority queue. We have provided a table to keep track of best distances, and the adjacent vertex that has an edge going to the target vertex in the current shortest paths tree so far.

|  | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| distTo |  |  |  |  |  |  |
| edgeTo |  |  |  |  |  |  |

### (b)

Answer the following questions about the runtime of Dijkstra's algorithm. Write your answers in terms of the number of vertices V and the number of edges E.

> **Translator's note**: the printed line numbers in the pseudocode box run from 1 to 22, but this part of the original worksheet refers to lines 5, 8, 12, and 19 — each 2 less than the printed numbers of the corresponding `PQ.add(v, 0)` (line 7), `PQ.add(u, infinity)` (line 10), `PQ.pop()` (line 14), and `PQ.changePriority(...)` (line 21). Both the question and the official solutions keep the original references; they are kept as-is here.

i. How many total calls are made to PQ.add() on lines 5 and 8?

ii. How many total calls are made to PQ.pop() on line 12?

iii. How many total calls are made to PQ.changePriority() on line 19?

iv. All priority queue operations take O(log N) time, where N is the number of items in the priority queue. Given that, what's the total runtime? Simplify as much as possible, using the assumption that V < E. Your answer should contain only E and V (no N).

## Problem 3: Introduction to MSTs

- Prim's algorithm: Start from any vertex. Repeatedly add the shortest edge that connects a vertex in the tree to a vertex not yet in the tree.
- Kruskal's algorithm: Sort all edges by weight. Add edges in order from smallest to largest, skipping any edge that would create a cycle.

### (a)

Fill in the blank with an expression using V (the number of vertices) and/or E (the number of edges): Both algorithms stop when all V vertices are connected to the tree, which occurs when the tree contains ______ edges.

```text
       A
      / \
     6   12
    /     \
   B -- 3 -- C -- 9 -- D
   /|\       |
  / | \      |
 4  |7  \    |5
/   |   4\   |
G   |     \  |
    |      \ |
    F --- 2 --- E
```

### (b)

For the graph above, list the edges in the order they're added to the MST by Kruskal's and Prim's algorithm. Assume Prim's algorithm starts at vertex A. Assume ties are broken in alphabetical order. Denote each edge as a pair of vertices (e.g. AB is the edge from A to B). The first edge is shown for you.

Prim's algorithm order: AB,

Kruskal's algorithm order: EF,

### (c)

True/False: Adding 1 to the smallest edge of a graph G with unique edge weights must change the total weight of its MST.

### (d)

True/False: If all edge weights in a graph are unique, there is only one possible MST.

### (e)

True/False: The shortest path from vertex u to vertex v in a graph G is the same as the shortest path from u to v using only edges in T, where T is the MST of G.

## Problem 4: Class Enrollments

> **Review: DFS for Topological Sort**
>
> - (a) Run DFS from a vertex with no incoming edges (indegree 0). Record the post-order: add each vertex to a list after visiting all its neighbors.
> - (b) If any vertices aren't yet in the list, repeat step (a), beginning from a different vertex with no incoming edges.
> - (c) Reverse the post-order to get a valid topological ordering

You're planning your CS classes for the upcoming semesters, but it's hard to keep track of all the prerequisites! Let's figure out a valid ordering of the classes you're interested in. A valid ordering is an ordering of classes such that every prerequisite of a class is taken before the class itself. Assume we're taking one CS class per semester.

### (a)

The list of prerequisites for each course is given below (not necessarily accurate to actual courses!). Draw a graph to represent our scenario.

| Course | Prerequisites |
|---|---|
| CS 61A | None |
| CS 61B | CS 61A |
| CS 61C | CS 61B |
| CS 70 | None |
| CS 170 | CS 61B, CS 70 |
| CS 161 | CS 61C, CS 70 |

### (b)

Suppose we added a new prerequisite where the student must take CS 161 before CS 170 and CS 170 before CS 61C. Is there still a valid ordering of classes such that no prerequisites are broken? If no, explain.

### (c)

With the original graph, perform a topological sort to find a valid ordering of the 6 classes. Break ties by going to the lower course number first.

## Solutions

### Problem 1 (a)

- Dijkstra's solves Shortest Paths
- Prim's solves Minimum Spanning Tree
- Kruskal's solves Minimum Spanning Tree
- Reverse DFS post-order traversal solves Topological Sort

### Problem 2 (a)

Step 0: Initialize. PQ: {A:0, B:∞, C:∞, D:∞, E:∞, F:∞}

|  | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| distTo | 0 | ∞ | ∞ | ∞ | ∞ | ∞ |
| edgeTo | – | – | – | – | – | – |

Step 1: Pop A, update B and D. PQ: {B:1, D:5, C:∞, E:∞, F:∞}

|  | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| distTo | 0 | 1 | ∞ | 5 | ∞ | ∞ |
| edgeTo | – | A | – | A | – | – |

Step 2: Pop B, update C. PQ: {D:5, C:16, E:∞, F:∞}

|  | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| distTo | 0 | 1 | 16 | 5 | ∞ | ∞ |
| edgeTo | – | A | B | A | – | – |

Step 3: Pop D, update F. PQ: {F:9, C:16, E:∞}

|  | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| distTo | 0 | 1 | 16 | 5 | ∞ | 9 |
| edgeTo | – | A | B | A | – | D |

Step 4: Pop F, update E. PQ: {E:10, C:16}

|  | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| distTo | 0 | 1 | 16 | 5 | 10 | 9 |
| edgeTo | – | A | B | A | F | D |

Step 5: Pop E, update C. PQ: {C:12}

|  | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| distTo | 0 | 1 | 12 | 5 | 10 | 9 |
| edgeTo | – | A | E | A | F | D |

Step 6: Pop C (done). PQ: {}

|  | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| distTo | 0 | 1 | 12 | 5 | 10 | 9 |
| edgeTo | – | A | E | A | F | D |

### Problem 2 (b)

i. V calls total. Line 5 is called once (for the starting vertex), and line 8 is called V − 1 times (for all other vertices).

ii. V calls. Each vertex is popped exactly once from the priority queue.

iii. O(E) calls. In the worst case, we call changePriority once per edge, since we check each edge exactly once (when we pop its source vertex).

iv. The PQ contains at most V items, so N = V. We have V adds, V pops, and O(E) changePriority calls, each taking O(log V) time. Total: O(V log V + V log V + E log V) = O(E log V) (since V < E).

### Problem 3 (a)

V − 1 edges. A tree with V vertices always has exactly V − 1 edges.

### Problem 3 (b)

Prim's algorithm order: AB, BC, BE, EF, BG, CD

Kruskal's algorithm order: EF, BC, BE, BG, AB, CD

### Problem 3 (c)

True, either this smallest edge (now with weight +1) is included, or this smallest edge is not included and some larger edge takes its place since there was no other edge of equal weight. Either way, the total weight increases.

### Problem 3 (d)

True, the cut property states that the minimum weight edge in a cut must be in the MST. Since all weights are unique, the minimum weight edge is always unique, so there is only one possible MST.

### Problem 3 (e)

False, consider vertices C and E in the graph above. The shortest path between C and E uses the edge CE, but it is not part of the MST of the graph.

### Problem 4 (a)

```text
61A ──▶ 61B ──▶ 61C
          │        │
          ▼        ▼
   70 ──▶ 170      161
    │               ▲
    └───────────────┘
```

### Problem 4 (b)

The new graph looks like this:

```text
61A ──▶ 61B ──▶ 61C
          │      ╱ │
          ▼     ╱  ▼
   70 ──▶ 170 ◀╱   161
    │             ▲
    └─────────────┘
```

There exists a cycle between 161 → 170 → 61C → 161, so a valid ordering does not exist. Our graph must be directed and acyclic for a topological sort to work.

### Problem 4 (c)

With topological sorting, if an edge from vertex u to vertex v exists in the graph, then u must come before v in the sorted order. Every edge in our graph represents a prerequisite where class u must be taken before v. So, our topologically sorted order will ensure that we meet all prerequisites!

To topological sort on a graph, perform DFS from each vertex with indegree 0 (no incoming edges), but don't clear the node's we've marked between each new DFS traversal. Afterwards, we reverse the postorder to get our topologically sorted order.

In our graph, there are two vertices with indegree 0: CS 61A and CS 70. If we DFS from CS 61A then CS 70, we get a postorder of: [CS 161, CS 61C, CS 170, CS 61B, CS 61A, CS 70]. Reversing this order gives a valid ordering of: [CS 70, CS 61A, CS 61B, CS 170, CS 61C, CS 161].

If we DFS from CS 70 then CS 61A, we get a postorder of: [CS 161, CS 170, CS 70, CS 61C, CS 61B, CS 61A]. Reversing this order gives a different but still valid ordering of: [CS 61A, CS 61B, CS 61C, CS 70, CS 170, CS 161].
