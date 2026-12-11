# 29. Basic Sorts

> This page is the original English text from the official CS61B textbook (Berkeley-CS61B/sp26-gitbook), shown alongside the Chinese translation for bilingual reading.

## 29.1 The Sorting Problem

### Sorting

For the remaining part of this textbook, we'll discuss the sorting problem, which can be informally defined as putting a given set of items in a particular order.

This is a useful task in its own right, but can also be a subproblem in larger algorithmic problems. Sorting can be applied to problems like duplicate finding (after sorting, equivalent items are adjacent), binary search, and balancing data structures.

The other reason we introduce sorting is that the different sorts provide general ideas about how to approach computational problems. The solution(s) to sorting problems will often involve data structures covered in the earlier parts of this course.

### Sorting: Definitions

An **ordering relation** $<$ for keys a, b, and c has the following properties:

* _Law of Trichotomy_: Exactly one of a $<$ b, a = b, b $<$ a is true.
* _Law of Transitivity_: If a $<$ b, and b $<$ c, then a $<$ c.

An ordering relation with the properties above is also known as a **total order**.&#x20;

A **sort** is a permutation of a sequence of elements that puts the keys into non-decreasing order relative to a given ordering relation, such that x1 ≤ x2 ≤ x3≤ ...≤ xN.

#### Example: String Length

One example of a ordering relation is the length of strings. To see how the two laws apply:

* _trichotomy_: only one of the following can be true for two strings `a` and `b`--`len(a)` < `len(b)`, `len(a)` = `len(b)`, or `len(a)` > `len(b)`.
* _transitivity:_ if `len(a)` < `len(b)` and `len(b)` < `len(c)`, then clearly `len(a)` < `len(c)`.

Suppose we use the ordering relation above to sort `["cows", "get", "going", "the"]`. Then two valid sorts would be `["the", "get", "cows", "going"]` and `["get", "the", "cows", "going"]`. Note that in this sort, `the` and `get` are equivalent since their lengths are equal.

### Ordering Relations in Java

In Java, ordering relations are typically given by the `compareTo` or `compare` methods. For example:

```java
import java.util.Comparator;
 
public class LengthComparator implements Comparator<String> {
    public int compare(String x, String b) {
        return x.length() - b.length();
    }
}
```

Note by the relation above, `the` and `get` are equal in ordering, but _not_ equal by the `.equals()` method.

### Inversions

An alternate way to view sorting is as fixing inversions within a sequence of elements. An **inversion** is a pair of elements that are out of order with respect to the defined ordering relation.

For example, in the following sequence of 11 elements, there are 55 possible inversions at most (11 choose 2), and the sequence itself has 6 inversions.

<img src="https://raw.githubusercontent.com/Berkeley-CS61B/sp26-gitbook/main/.gitbook/assets/image%20%2833%29.png" alt="">

*The sequence above has 6 inversions*

Sorting, then, can be viewed as follows: given a sequence of elements with Z inversions, perform some sequence of operations to reduce the total number of inversions to zero.

### Sorting: Performance

Previously, we have seen characterizations of of the runtime efficiency of an algorithm, also called the **time complexity** of an algorithm. For example, we can say that Dijkstra’s has time complexity O(E log V).

Characterizations of the “extra” memory usage of an algorithm is sometimes called the **space complexity** of an algorithm. For example, Dijkstra’s has space complexity Θ(V) to store the queue, `distTo`, and `edgeTo` arrays. Note that the graph takes up space Θ(V+E), but we don’t count this as part of the space complexity of Dijkstra since the graph is an input to Dijkstra’s. In other words, we are only concerned with the _extra_ space used by the algorithm.

## 29.2 Selection Sort & Heapsort

### Selection Sort

Selection sort uses the following algorithm:

1. Find the smallest item.
2. Swap that item to the front.
3. Repeat until all items are fixed (there are no inversions).

You can see a demo of the sorting algorithm [here](https://joshh.ug/61b/sorts/selection_sort/index.html).

Selection sort runs in $\Theta(N^2)$ time using an array or similar data structure.&#x20;

You may have noticed that selection sort seems inefficient, and you'd be right--we look through the entire remaining array each time to find the minimum, examining the same items over and over.

### Heapsort

#### Naive Heapsort

To avoid the inefficiency mentioned above regarding selection sort, we can leverage a max-oriented heap instead of scanning over the array linearly.&#x20;

_Note: Because of the array-based representation of a heap, using a max heap results in a simpler implementation where we can maintain a "sorted" and "unsorted" portion of the array. This will be explained further in the next section._

Then, to heapsort N items, we can insert all the items into a max heap and create and output array. Then, we repeatedly delete the largest item from the max heap and put the largest item at the end part of the output array.

##### Naive Heapsort Analysis

The overall runtime of this algorithm is $\Theta(N \log N)$. There are three main components to this runtime:

* Inserting N items into the heap: $O(N \log N)$.
* Selecting the largest item: $\Theta(1)$.
* Removing the largest item: $O(\log N)$.

This is a large improvement over selection sort's $\Theta(N^2)$ runtime.

In terms of memory usage, the output array takes an extra $\Theta(N)$space. This is worse than selection sort, which uses no extra space, but the improvement in runtime far outweighs this downside.

Even more, we can use a trick with heapsort to get rid of the extra output array.

#### In-place Heapsort

As an alternate approach, we can use the input array itself to form the heap and output array.

Rather than inserting into a new array that represents our heap, we can use a process known as _bottom-up heapification_ to convert the input array into a heap. Bottom-up heapification involves moving in reverse level order up the heap, sinking nodes to their appropriate location as you move up.

By using this approach, we avoid the need for an extra copy of the data. Once heapified, we use the naive heapsort approach of popping off the maximum and placing it at the end of our array. In doing so, we maintain an "unsorted" front portion of the array (representing the heap) and a "sorted" back portion of the the array (representing the sorted items so far).

<img src="https://raw.githubusercontent.com/Berkeley-CS61B/sp26-gitbook/main/.gitbook/assets/image%20%28120%29.png" alt="">

*Bottom-up heapfication*

You can see a demo of this algorithm [here](https://joshh.ug/61b/sorts/heap_sort/index.html).

##### In-place Heapsort Runtime

This process overall is still $O(N \log N)$, since bottom-up heapification requires at most $N$ sink-down operations that take at most $\log N$ time each.

_Note: it is possible to prove that bottom-up heapficiation is bounded by_ $\Theta(N)$. _However, this proof is out of scope for this class._

##### In-place Heapsort Memory

Using in-place heapsort, we reduce the memory usage of heapsort to $\Theta(1)$. Since we are reusing the input array, no additional space is used (and remember that we do not count the input when assessing memory complexity).

## 29.3 Mergesort

We've covered mergesort in the past, but as a reminder, the algorithm is as follows:

1. Split the items into half.
2. Mergesort each half.
3. Merge the two sorted halves to form the final result.

You can see a demo of the algorithm [here](https://joshh.ug/61b/sorts/merge_sort/index.html).&#x20;

Mergesort has a runtime of $\Theta(N \log N)$-- we will not reanalyze the algorithm here but you may refer to this [link](https://docs.google.com/presentation/u/1/d/1_LhI5V5JlcRHYU55_SF7ZHxPemBr9OVlNzj7ScYdg64/edit#slide=id.g84271d11b_2_77) if you'd like to remind yourself.

The auxiliary array used during the merge step requires $\Theta(N)$ extra space. Note that in-place mergesort is possible; however it is very complex and the runtime suffers by a significant constant factor, so we will not cover it here.
