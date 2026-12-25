# Basic graph operations

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

Basic graph operations act on either edges or vertices. Their implementations depend on whether we use an adjacency matrix or an adjacency list.

## Adjacency matrix implementation

For an undirected graph with $n$ vertices, the figure below illustrates the following operations.

- **Add or remove an edge**: Update the corresponding adjacency matrix entries directly in $O(1)$ time. Since the graph is undirected, update the entries for both directions.
- **Add a vertex**: Append a row and a column to the adjacency matrix, filling both with $0$. This takes $O(n)$ time.
- **Remove a vertex**: Remove its row and column from the adjacency matrix. The worst case is removing the first row and column, which shifts $(n-1)^2$ elements up and to the left and takes $O(n^2)$ time.
- **Initialize**: Given $n$ vertices, initialize the vertex list `vertices` of length $n$ in $O(n)$ time and the $n \times n$ adjacency matrix `adjMat` in $O(n^2)$ time.

![Initializing an adjacency matrix and adding or removing edges and vertices](/learn/hello-algo/img/en/graph-adjacency-matrix-step1-initialization.webp)

![adjacency_matrix_add_edge](/learn/hello-algo/img/en/graph-adjacency-matrix-step2-add-edge.webp)

![adjacency_matrix_remove_edge](/learn/hello-algo/img/en/graph-adjacency-matrix-step3-remove-edge.webp)

![adjacency_matrix_add_vertex](/learn/hello-algo/img/en/graph-adjacency-matrix-step4-add-vertex.webp)

![adjacency_matrix_remove_vertex](/learn/hello-algo/img/en/graph-adjacency-matrix-step5-remove-vertex.webp)

The following code implements a graph using an adjacency matrix.

```c
// Assume a maximum of 100 vertices
#define MAX_SIZE 100

/* Structure for an undirected graph represented by an adjacency matrix */
typedef struct {
    int vertices[MAX_SIZE];
    int adjMat[MAX_SIZE][MAX_SIZE];
    int size;
} GraphAdjMat;

/* Constructor */
GraphAdjMat *newGraphAdjMat() {
    GraphAdjMat *graph = (GraphAdjMat *)malloc(sizeof(GraphAdjMat));
    graph->size = 0;
    for (int i = 0; i < MAX_SIZE; i++) {
        for (int j = 0; j < MAX_SIZE; j++) {
            graph->adjMat[i][j] = 0;
        }
    }
    return graph;
}

/* Destructor */
void delGraphAdjMat(GraphAdjMat *graph) {
    free(graph);
}

/* Add a vertex */
void addVertex(GraphAdjMat *graph, int val) {
    if (graph->size == MAX_SIZE) {
        fprintf(stderr, "The graph has reached its maximum number of vertices\n");
        return;
    }
    // Add the nth vertex and set row n and column n to zero
    int n = graph->size;
    graph->vertices[n] = val;
    for (int i = 0; i <= n; i++) {
        graph->adjMat[n][i] = graph->adjMat[i][n] = 0;
    }
    graph->size++;
}

/* Remove a vertex */
void removeVertex(GraphAdjMat *graph, int index) {
    if (index < 0 || index >= graph->size) {
        fprintf(stderr, "Vertex index out of bounds\n");
        return;
    }
    // Remove the vertex at the specified index from the vertex list
    for (int i = index; i < graph->size - 1; i++) {
        graph->vertices[i] = graph->vertices[i + 1];
    }
    // Remove the row at the specified index from the adjacency matrix
    for (int i = index; i < graph->size - 1; i++) {
        for (int j = 0; j < graph->size; j++) {
            graph->adjMat[i][j] = graph->adjMat[i + 1][j];
        }
    }
    // Remove the column at the specified index from the adjacency matrix
    for (int i = 0; i < graph->size; i++) {
        for (int j = index; j < graph->size - 1; j++) {
            graph->adjMat[i][j] = graph->adjMat[i][j + 1];
        }
    }
    graph->size--;
}

/* Add an edge */
// Parameters i and j are indices into vertices
void addEdge(GraphAdjMat *graph, int i, int j) {
    if (i < 0 || j < 0 || i >= graph->size || j >= graph->size || i == j) {
        fprintf(stderr, "Edge endpoint indices are out of bounds or equal\n");
        return;
    }
    graph->adjMat[i][j] = 1;
    graph->adjMat[j][i] = 1;
}

/* Remove an edge */
// Parameters i and j are indices into vertices
void removeEdge(GraphAdjMat *graph, int i, int j) {
    if (i < 0 || j < 0 || i >= graph->size || j >= graph->size || i == j) {
        fprintf(stderr, "Edge endpoint indices are out of bounds or equal\n");
        return;
    }
    graph->adjMat[i][j] = 0;
    graph->adjMat[j][i] = 0;
}

/* Print the adjacency matrix */
void printGraphAdjMat(GraphAdjMat *graph) {
    printf("Vertex list = ");
    printArray(graph->vertices, graph->size);
    printf("Adjacency matrix =\n");
    for (int i = 0; i < graph->size; i++) {
        printArray(graph->adjMat[i], graph->size);
    }
}
```

<details><summary>Python</summary>

```python
class GraphAdjMat:
    """Undirected graph represented by an adjacency matrix"""

    def __init__(self, vertices: list[int], edges: list[list[int]]):
        """Constructor"""
        # Vertex list: each element holds a vertex value, and its position is the vertex index
        self.vertices: list[int] = []
        # Adjacency matrix: row and column indices are vertex indices
        self.adj_mat: list[list[int]] = []
        # Add a vertex
        for val in vertices:
            self.add_vertex(val)
        # Add an edge
        # The entries in edges are vertex indices, that is, indices into vertices
        for e in edges:
            self.add_edge(e[0], e[1])

    def size(self) -> int:
        """Get the vertex count"""
        return len(self.vertices)

    def add_vertex(self, val: int):
        """Add a vertex"""
        n = self.size()
        # Append the new vertex value to the vertex list
        self.vertices.append(val)
        # Add a row to the adjacency matrix
        new_row = [0] * n
        self.adj_mat.append(new_row)
        # Add a column to the adjacency matrix
        for row in self.adj_mat:
            row.append(0)

    def remove_vertex(self, index: int):
        """Remove a vertex"""
        if index >= self.size():
            raise IndexError()
        # Remove the vertex at the specified index from the vertex list
        self.vertices.pop(index)
        # Remove the row at the specified index from the adjacency matrix
        self.adj_mat.pop(index)
        # Remove the column at the specified index from the adjacency matrix
        for row in self.adj_mat:
            row.pop(index)

    def add_edge(self, i: int, j: int):
        """Add an edge"""
        # Parameters i and j are indices into vertices
        # Check for out-of-bounds or equal indices
        if i < 0 or j < 0 or i >= self.size() or j >= self.size() or i == j:
            raise IndexError()
        # An undirected graph has a symmetric adjacency matrix: (i, j) == (j, i)
        self.adj_mat[i][j] = 1
        self.adj_mat[j][i] = 1

    def remove_edge(self, i: int, j: int):
        """Remove an edge"""
        # Parameters i and j are indices into vertices
        # Check for out-of-bounds or equal indices
        if i < 0 or j < 0 or i >= self.size() or j >= self.size() or i == j:
            raise IndexError()
        self.adj_mat[i][j] = 0
        self.adj_mat[j][i] = 0

    def print(self):
        """Print the adjacency matrix"""
        print("Vertex list =", self.vertices)
        print("Adjacency matrix =")
        print_matrix(self.adj_mat)
```

</details>

## Adjacency list implementation

For an undirected graph with $n$ vertices and $m$ edges, we can implement each operation as shown below.

- **Add an edge**: Append the edge to the list for each endpoint in $O(1)$ time. Since the graph is undirected, add entries in both directions.
- **Remove an edge**: Find and remove the specified edge in the corresponding lists in $O(m)$ time. In an undirected graph, remove the entries for both directions.
- **Add a vertex**: Add a linked list to the adjacency list, using the new vertex as its head. This takes $O(1)$ time.
- **Remove a vertex**: Traverse the entire adjacency list and remove every edge incident to the vertex. This takes $O(n + m)$ time.
- **Initialize**: Create $n$ vertices and $2m$ edges in the adjacency list in $O(n + m)$ time.

![Initializing an adjacency list and adding or removing edges and vertices](/learn/hello-algo/img/en/graph-adjacency-list-step1-initialization.webp)

![adjacency_list_add_edge](/learn/hello-algo/img/en/graph-adjacency-list-step2-add-edge.webp)

![adjacency_list_remove_edge](/learn/hello-algo/img/en/graph-adjacency-list-step3-remove-edge.webp)

![adjacency_list_add_vertex](/learn/hello-algo/img/en/graph-adjacency-list-step4-add-vertex.webp)

![adjacency_list_remove_vertex](/learn/hello-algo/img/en/graph-adjacency-list-step5-remove-vertex.webp)

The following code implements an adjacency list. It differs from the figure above in two ways.

- To simplify the code and make vertices easy to add and remove, we use lists (dynamic arrays) in place of linked lists.
- We store the adjacency list in a hash table. Each `key` is a vertex instance, and its `value` is the list of adjacent vertices (the linked list in the figure).

We also use the `Vertex` class to represent vertices in the adjacency list. Suppose we identified vertices by list index, as we did in the adjacency matrix. Removing the vertex at index $i$ would require scanning the entire adjacency list and decreasing every index greater than $i$ by $1$, which is inefficient. When each vertex is a distinct `Vertex` instance, removing one vertex leaves the identities of all others unchanged.

```c
// Assume a maximum of 100 nodes
#define MAX_SIZE 100

/* Node structure */
typedef struct AdjListNode {
    Vertex *vertex;           // Vertex
    struct AdjListNode *next; // Next node
} AdjListNode;

/* Undirected graph represented by an adjacency list */
typedef struct {
    AdjListNode *heads[MAX_SIZE]; // Array of nodes
    int size;                     // Number of nodes
} GraphAdjList;

/* Constructor */
GraphAdjList *newGraphAdjList() {
    GraphAdjList *graph = (GraphAdjList *)malloc(sizeof(GraphAdjList));
    if (!graph) {
        return NULL;
    }
    graph->size = 0;
    for (int i = 0; i < MAX_SIZE; i++) {
        graph->heads[i] = NULL;
    }
    return graph;
}

/* Destructor */
void delGraphAdjList(GraphAdjList *graph) {
    for (int i = 0; i < graph->size; i++) {
        AdjListNode *cur = graph->heads[i];
        while (cur != NULL) {
            AdjListNode *next = cur->next;
            if (cur != graph->heads[i]) {
                free(cur);
            }
            cur = next;
        }
        free(graph->heads[i]->vertex);
        free(graph->heads[i]);
    }
    free(graph);
}

/* Find the node for a vertex */
AdjListNode *findNode(GraphAdjList *graph, Vertex *vet) {
    for (int i = 0; i < graph->size; i++) {
        if (graph->heads[i]->vertex == vet) {
            return graph->heads[i];
        }
    }
    return NULL;
}

/* Helper for adding an edge */
void addEdgeHelper(AdjListNode *head, Vertex *vet) {
    AdjListNode *node = (AdjListNode *)malloc(sizeof(AdjListNode));
    node->vertex = vet;
    // Insert at the head
    node->next = head->next;
    head->next = node;
}

/* Add an edge */
void addEdge(GraphAdjList *graph, Vertex *vet1, Vertex *vet2) {
    AdjListNode *head1 = findNode(graph, vet1);
    AdjListNode *head2 = findNode(graph, vet2);
    assert(head1 != NULL && head2 != NULL && head1 != head2);
    // Add the edge vet1 - vet2
    addEdgeHelper(head1, vet2);
    addEdgeHelper(head2, vet1);
}

/* Helper for removing an edge */
void removeEdgeHelper(AdjListNode *head, Vertex *vet) {
    AdjListNode *pre = head;
    AdjListNode *cur = head->next;
    // Search the linked list for the node corresponding to vet
    while (cur != NULL && cur->vertex != vet) {
        pre = cur;
        cur = cur->next;
    }
    if (cur == NULL)
        return;
    // Remove the node corresponding to vet from the linked list
    pre->next = cur->next;
    // Free the memory
    free(cur);
}

/* Remove an edge */
void removeEdge(GraphAdjList *graph, Vertex *vet1, Vertex *vet2) {
    AdjListNode *head1 = findNode(graph, vet1);
    AdjListNode *head2 = findNode(graph, vet2);
    assert(head1 != NULL && head2 != NULL);
    // Remove the edge vet1 - vet2
    removeEdgeHelper(head1, head2->vertex);
    removeEdgeHelper(head2, head1->vertex);
}

/* Add a vertex */
void addVertex(GraphAdjList *graph, Vertex *vet) {
    assert(graph != NULL);
    if (findNode(graph, vet) != NULL)
        return;
    assert(graph->size < MAX_SIZE);
    AdjListNode *head = (AdjListNode *)malloc(sizeof(AdjListNode));
    head->vertex = vet;
    head->next = NULL;
    // Add a new linked list to the adjacency list
    graph->heads[graph->size++] = head;
}

/* Remove a vertex */
void removeVertex(GraphAdjList *graph, Vertex *vet) {
    AdjListNode *node = findNode(graph, vet);
    assert(node != NULL);
    // Shift the following vertices forward to fill the gap
    int i;
    for (i = 0; i < graph->size; i++) {
        if (graph->heads[i] == node)
            break;
    }
    for (int j = i; j < graph->size - 1; j++) {
        graph->heads[j] = graph->heads[j + 1];
    }
    graph->size--;
    // Traverse the other vertices' lists and remove every edge incident to vet
    for (int i = 0; i < graph->size; i++) {
        AdjListNode *cur = graph->heads[i];
        while (cur->next != NULL) {
            AdjListNode *next = cur->next;
            if (next->vertex == vet) {
                cur->next = next->next;
                free(next);
            } else {
                cur = next;
            }
        }
    }
    // Remove the linked list for vertex vet from the adjacency list
    while (node != NULL) {
        AdjListNode *next = node->next;
        free(node);
        node = next;
    }
    free(vet);
}

/* Print the adjacency list */
void printGraph(const GraphAdjList *graph) {
    printf("Adjacency list =\n");
    for (int i = 0; i < graph->size; ++i) {
        AdjListNode *node = graph->heads[i];
        printf("%d: [", node->vertex->val);
        node = node->next;
        while (node) {
            printf("%d, ", node->vertex->val);
            node = node->next;
        }
        printf("]\n");
    }
}
```

<details><summary>Python</summary>

```python
class GraphAdjList:
    """Undirected graph represented by an adjacency list"""

    def __init__(self, edges: list[list[Vertex]]):
        """Constructor"""
        # Adjacency list: each vertex maps to its neighbors
        self.adj_list = dict[Vertex, list[Vertex]]()
        # Add all vertices and edges
        for edge in edges:
            self.add_vertex(edge[0])
            self.add_vertex(edge[1])
            self.add_edge(edge[0], edge[1])

    def size(self) -> int:
        """Get the vertex count"""
        return len(self.adj_list)

    def add_edge(self, vet1: Vertex, vet2: Vertex):
        """Add an edge"""
        if vet1 not in self.adj_list or vet2 not in self.adj_list or vet1 == vet2:
            raise ValueError()
        # Add the edge vet1 - vet2
        self.adj_list[vet1].append(vet2)
        self.adj_list[vet2].append(vet1)

    def remove_edge(self, vet1: Vertex, vet2: Vertex):
        """Remove an edge"""
        if vet1 not in self.adj_list or vet2 not in self.adj_list or vet1 == vet2:
            raise ValueError()
        # Remove the edge vet1 - vet2
        self.adj_list[vet1].remove(vet2)
        self.adj_list[vet2].remove(vet1)

    def add_vertex(self, vet: Vertex):
        """Add a vertex"""
        if vet in self.adj_list:
            return
        # Add a new linked list to the adjacency list
        self.adj_list[vet] = []

    def remove_vertex(self, vet: Vertex):
        """Remove a vertex"""
        if vet not in self.adj_list:
            raise ValueError()
        # Remove the linked list for vertex vet from the adjacency list
        self.adj_list.pop(vet)
        # Traverse the other vertices' lists and remove every edge incident to vet
        for vertex in self.adj_list:
            if vet in self.adj_list[vertex]:
                self.adj_list[vertex].remove(vet)

    def print(self):
        """Print the adjacency list"""
        print("Adjacency list =")
        for vertex in self.adj_list:
            tmp = [v.val for v in self.adj_list[vertex]]
            print(f"{vertex.val}: {tmp},")
```

</details>

## Efficiency comparison

Consider a graph with $n$ vertices and $m$ edges. The table below compares the time and space costs of an adjacency matrix and an adjacency list. “Adjacency list (linked lists)” corresponds to the implementation described here. “Adjacency list (hash tables)” means that every linked list has been replaced with a hash table.

**Table: Comparing adjacency matrices and adjacency lists**

|              | Adjacency matrix | Adjacency list (linked lists) | Adjacency list (hash tables) |
| ------------ | -------- | -------------- | ---------------- |
| Check adjacency | $O(1)$   | $O(n)$         | $O(1)$           |
| Add an edge       | $O(1)$   | $O(1)$         | $O(1)$           |
| Remove an edge       | $O(1)$   | $O(n)$         | $O(1)$           |
| Add a vertex     | $O(n)$   | $O(1)$         | $O(1)$           |
| Remove a vertex     | $O(n^2)$ | $O(n + m)$     | $O(n)$           |
| Memory usage | $O(n^2)$ | $O(n + m)$     | $O(n + m)$       |

The adjacency list with hash tables appears to offer the best time and space efficiency in the table. In practice, however, edge operations are faster in an adjacency matrix because each takes just one array access or assignment. Overall, an adjacency matrix trades space for time, while an adjacency list trades time for space.
