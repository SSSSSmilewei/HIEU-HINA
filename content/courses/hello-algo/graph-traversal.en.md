# Graph traversal

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

A tree describes one-to-many relationships. A graph allows more flexible connections and can represent arbitrary many-to-many relationships. We can therefore view a tree as a special case of a graph. For the same reason, **tree traversal is a special case of graph traversal**.

Both trees and graphs use search algorithms for traversal. Graph traversal also has two main approaches: <u>breadth-first traversal</u> and <u>depth-first traversal</u>.

## Breadth-first traversal

**Breadth-first traversal starts at a vertex and visits the nearest vertices first, expanding outward one layer at a time**. In the figure below, we start at the upper-left vertex and visit all its neighbors. We then visit the neighbors of the next vertex and continue until every vertex has been visited.

![Breadth-first traversal of a graph](/learn/hello-algo/img/en/graph-graph-bfs.webp)

### Implementation

BFS usually uses a queue, as in the code below. Its first-in, first-out order fits the way BFS visits nearby vertices before more distant ones.

1. Enqueue the starting vertex `startVet` and begin the loop.
2. On each iteration, dequeue the front vertex and record the visit, then add its unvisited neighbors to the back of the queue.
3. Repeat step `2.` until all vertices have been visited.

To avoid repeated visits, use a hash set `visited` to record which vertices have already been visited.

> **Tip**
>
> Think of a hash set as a hash table that stores only a `key`, without an associated `value`. Adding, removing, looking up, or updating a `key` takes $O(1)$ time. Since each `key` is unique, hash sets are often used to remove duplicates.

```c
/* Constructor */
Queue *newQueue() {
    Queue *q = (Queue *)malloc(sizeof(Queue));
    q->front = q->rear = q->size = 0;
    return q;
}

/* Check whether the queue is empty */
int isEmpty(Queue *q) {
    return q->size == 0;
}

/* Enqueue */
void enqueue(Queue *q, Vertex *vet) {
    q->vertices[q->rear] = vet;
    q->rear = (q->rear + 1) % MAX_SIZE;
    q->size++;
}

/* Dequeue */
Vertex *dequeue(Queue *q) {
    Vertex *vet = q->vertices[q->front];
    q->front = (q->front + 1) % MAX_SIZE;
    q->size--;
    return vet;
}

/* Check whether a vertex has been visited */
int isVisited(Vertex **visited, int size, Vertex *vet) {
    // Scan for the node in O(n) time
    for (int i = 0; i < size; i++) {
        if (visited[i] == vet)
            return 1;
    }
    return 0;
}

/* Breadth-first traversal */
// Represent the graph with an adjacency list to look up all neighbors of a given vertex
void graphBFS(GraphAdjList *graph, Vertex *startVet, Vertex **res, int *resSize, Vertex **visited, int *visitedSize) {
    // Use a queue for BFS
    Queue *queue = newQueue();
    enqueue(queue, startVet);
    visited[(*visitedSize)++] = startVet;
    // Starting at vertex vet, loop until all reachable vertices have been visited
    while (!isEmpty(queue)) {
        Vertex *vet = dequeue(queue); // Dequeue the front vertex
        res[(*resSize)++] = vet;      // Record the visited vertex
        // Iterate over all neighbors of this vertex
        AdjListNode *node = findNode(graph, vet);
        while (node != NULL) {
            // Skip visited vertices
            if (!isVisited(visited, *visitedSize, node->vertex)) {
                enqueue(queue, node->vertex);             // Enqueue only unvisited vertices
                visited[(*visitedSize)++] = node->vertex; // Mark the vertex as visited
            }
            node = node->next;
        }
    }
    // Free the memory
    free(queue);
}
```

<details><summary>Python</summary>

```python
def graph_bfs(graph: GraphAdjList, start_vet: Vertex) -> list[Vertex]:
    """Breadth-first traversal"""
    # Represent the graph with an adjacency list to look up all neighbors of a given vertex
    # Vertex traversal order
    res = []
    # Use a hash set to track visited vertices
    visited = set[Vertex]([start_vet])
    # Use a queue for BFS
    que = deque[Vertex]([start_vet])
    # Starting at vertex vet, loop until all reachable vertices have been visited
    while len(que) > 0:
        vet = que.popleft()  # Dequeue the front vertex
        res.append(vet)  # Record the visited vertex
        # Iterate over all neighbors of this vertex
        for adj_vet in graph.adj_list[vet]:
            if adj_vet in visited:
                continue  # Skip visited vertices
            que.append(adj_vet)  # Enqueue only unvisited vertices
            visited.add(adj_vet)  # Mark the vertex as visited
    # Return the vertex traversal order
    return res
```

</details>

Follow the code alongside the figure below to see how each step changes the traversal state.

![Steps in breadth-first traversal of a graph](/learn/hello-algo/img/en/graph-graph-bfs-step1.webp)

![graph_bfs_step2](/learn/hello-algo/img/en/graph-graph-bfs-step2.webp)

![graph_bfs_step3](/learn/hello-algo/img/en/graph-graph-bfs-step3.webp)

![graph_bfs_step4](/learn/hello-algo/img/en/graph-graph-bfs-step4.webp)

![graph_bfs_step5](/learn/hello-algo/img/en/graph-graph-bfs-step5.webp)

![graph_bfs_step6](/learn/hello-algo/img/en/graph-graph-bfs-step6.webp)

![graph_bfs_step7](/learn/hello-algo/img/en/graph-graph-bfs-step7.webp)

![graph_bfs_step8](/learn/hello-algo/img/en/graph-graph-bfs-step8.webp)

![graph_bfs_step9](/learn/hello-algo/img/en/graph-graph-bfs-step9.webp)

![graph_bfs_step10](/learn/hello-algo/img/en/graph-graph-bfs-step10.webp)

![graph_bfs_step11](/learn/hello-algo/img/en/graph-graph-bfs-step11.webp)

> **Is the breadth-first traversal order unique?**
>
> No. Breadth-first traversal requires only that nearer vertices be visited before farther ones. **Vertices at the same distance can be visited in any order**. In the figure above, vertices $1$ and $3$ can switch places, and vertices $2$, $4$, and $6$ can also be reordered.

### Complexity analysis

**Time complexity**: Each vertex enters and leaves the queue once, taking $O(|V|)$ time in total. When checking neighbors in an undirected graph, we examine every edge $2$ times, taking $O(2|E|)$ time. The total is $O(|V| + |E|)$.

**Space complexity**: The list `res`, hash set `visited`, and queue `que` each hold at most $|V|$ vertices, so the space complexity is $O(|V|)$.

## Depth-first traversal

**Depth-first traversal follows a path as far as it can before backtracking**. In the figure below, we start at the upper-left vertex and follow a neighbor of the current vertex. When we reach a dead end, we return and follow another branch as far as possible. We repeat this process until every vertex has been visited.

![Depth-first traversal of a graph](/learn/hello-algo/img/en/graph-graph-dfs.webp)

### Implementation

Recursion is a natural way to explore a path to its end and then return. As in breadth-first traversal, we use a hash set `visited` to record visited vertices and avoid revisiting them.

```c
/* Check whether a vertex has been visited */
int isVisited(Vertex **res, int size, Vertex *vet) {
    // Scan for the node in O(n) time
    for (int i = 0; i < size; i++) {
        if (res[i] == vet) {
            return 1;
        }
    }
    return 0;
}

/* Helper for depth-first traversal */
void dfs(GraphAdjList *graph, Vertex **res, int *resSize, Vertex *vet) {
    // Record the visited vertex
    res[(*resSize)++] = vet;
    // Iterate over all neighbors of this vertex
    AdjListNode *node = findNode(graph, vet);
    while (node != NULL) {
        // Skip visited vertices
        if (!isVisited(res, *resSize, node->vertex)) {
            // Visit neighbors recursively
            dfs(graph, res, resSize, node->vertex);
        }
        node = node->next;
    }
}

/* Depth-first traversal */
// Represent the graph with an adjacency list to look up all neighbors of a given vertex
void graphDFS(GraphAdjList *graph, Vertex *startVet, Vertex **res, int *resSize) {
    dfs(graph, res, resSize, startVet);
}
```

<details><summary>Python</summary>

```python
def dfs(graph: GraphAdjList, visited: set[Vertex], res: list[Vertex], vet: Vertex):
    """Helper for depth-first traversal"""
    res.append(vet)  # Record the visited vertex
    visited.add(vet)  # Mark the vertex as visited
    # Iterate over all neighbors of this vertex
    for adjVet in graph.adj_list[vet]:
        if adjVet in visited:
            continue  # Skip visited vertices
        # Visit neighbors recursively
        dfs(graph, visited, res, adjVet)

def graph_dfs(graph: GraphAdjList, start_vet: Vertex) -> list[Vertex]:
    """Depth-first traversal"""
    # Represent the graph with an adjacency list to look up all neighbors of a given vertex
    # Vertex traversal order
    res = []
    # Use a hash set to track visited vertices
    visited = set[Vertex]()
    dfs(graph, visited, res, start_vet)
    return res
```

</details>

The figure below shows the steps of depth-first traversal.

- **A straight dashed line represents a recursive descent**. A new recursive call begins to visit a new vertex.
- **A curved dashed line represents backtracking**. The recursive call has returned to the point where it was made.

Trace the figure below alongside the code, either mentally or on paper. Follow the entire DFS and note when each call begins and when it returns.

![Steps in depth-first traversal of a graph](/learn/hello-algo/img/en/graph-graph-dfs-step1.webp)

![graph_dfs_step2](/learn/hello-algo/img/en/graph-graph-dfs-step2.webp)

![graph_dfs_step3](/learn/hello-algo/img/en/graph-graph-dfs-step3.webp)

![graph_dfs_step4](/learn/hello-algo/img/en/graph-graph-dfs-step4.webp)

![graph_dfs_step5](/learn/hello-algo/img/en/graph-graph-dfs-step5.webp)

![graph_dfs_step6](/learn/hello-algo/img/en/graph-graph-dfs-step6.webp)

![graph_dfs_step7](/learn/hello-algo/img/en/graph-graph-dfs-step7.webp)

![graph_dfs_step8](/learn/hello-algo/img/en/graph-graph-dfs-step8.webp)

![graph_dfs_step9](/learn/hello-algo/img/en/graph-graph-dfs-step9.webp)

![graph_dfs_step10](/learn/hello-algo/img/en/graph-graph-dfs-step10.webp)

![graph_dfs_step11](/learn/hello-algo/img/en/graph-graph-dfs-step11.webp)

> **Is the depth-first traversal order unique?**
>
> As with breadth-first traversal, there is more than one valid depth-first order. At any vertex, we can choose which direction to explore first. Reordering the neighbors still gives a depth-first traversal.
>
> For example, the tree traversals “root $\rightarrow$ left $\rightarrow$ right,” “left $\rightarrow$ root $\rightarrow$ right,” and “left $\rightarrow$ right $\rightarrow$ root” are preorder, inorder, and postorder, respectively. They give different priorities to the visits, yet all three are depth-first traversals.

### Complexity analysis

**Time complexity**: Each vertex is visited exactly $1$ time, taking $O(|V|)$ time overall. Each edge is examined $2$ times, taking $O(2|E|)$ time overall. The total is $O(|V| + |E|)$.

**Space complexity**: The list `res` and hash set `visited` each hold at most $|V|$ vertices, and the recursion depth is at most $|V|$, giving $O(|V|)$ space.
