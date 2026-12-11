# 讨论课 4：DLList、默认方法与 AList

> 本页是 UC Berkeley CS61B 2026 春季官方讨论课 4「Linked Lists, ArrayLists, Deques, Default」工作纸和官方解答的中文翻译，原文是本条目链接里的两份官方 PDF，仅供协会内部非商业学习使用；翻译非官方，仅供参考。代码保持原样，代码中的注释和输出不翻译。

## 题目 1：LinkedListDeque 的旋转

```java
public class LinkedListDeque61B<T> implements Deque61B<T> {
    private Node sentinel;
    private int size;
    public LinkedListDeque61B() { ... }
    private class Node {
        private T value;
        private Node next, prev;
        ...
    }
    ...
```

### （a）画箱与指针图

画一个 LinkedListDeque61B 的箱与指针图，它按顺序含有元素 3、6、9。LinkedListDeque61B 对象应有两个框，分别放 sentinel 和 size。每个 Node 应有三个内存框，分别放 prev、value、next。

### （b）要改哪些框

你画的 Deque 里是 [3, 6, 9]。假设把列表向左旋转一位。向左旋转指每个数向左移一位，最左边的数绕到末尾。因此旋转一次后会得到 [6, 9, 3]。

在图上标出完成一次旋转需要修改的内存框。一共应有六个。

### （c）rotateLeft

写方法 rotateLeft(int x)：把列表里的元素向左旋转 x 位。可以假设 x 是非负的。不要调用其他方法。每次旋转操作应设置六个指针。这道题不要花太多时间；如果写得心烦，在（d）小问里你会看到简单得多的做法。

```java
/** Rotates the Deque left by x places. Assume x is non-negative.
  * Example: [3, 6, 9, 12, 15, 18].rotateLeft(4) yields [15, 18, 3, 6, 9, 12].
  */
public void rotateLeft(int x) {
    if (size <= 1) { return; }

    for (                    ) {
        Node oldLast = sentinel.prev;

        Node oldFirst =

        Node oldSecond =


        sentinel.next =

                           = sentinel;




    }
```

### （d）用别的方法实现

很多时候，用已经写好的方法来实现新方法更容易（比如项目 2 里的 resize）。更一般地说，创建抽象时应当依靠已有的抽象，而不是一路退回到「底层现实」。请用其他 LinkedListDeque 方法改写 rotateLeft。

```java
public void rotateLeft(int x) {


}
```

## 题目 2：默认队列

写默认方法时，我们只能使用已有的抽象，因为对底层现实一无所知、也无从访问。假设我们要实现一个 MyQueue 接口，想在其中加入三个默认方法：clear、remove 和 appendAll。补全下面代码里的这些方法。

```java
public interface MyQueue<E> {
    void enqueue(E element); // adds an element to the end of the queue
    E dequeue();              // removes and returns the front element of the queue
    boolean isEmpty();        // returns true if the queue is empty
    int size();               // returns the number of elements in the queue
    // removes all items from the queue
    default void clear() {




    }
    // removes all items equal to item from the queue
    // the remaining items should be in the same order as they were before
    // use .equals to compare items rather than ==
    default void remove(E item) {




    }
    // appends all items from the other queue into this queue
    // this method should be non-destructive on the otherQueue!
    default void appendAll(MyQueue<E> otherQueue) {




    }
}
```

## 题目 3：兜圈子

考察下面这个状态的 ArrayDeque。

```
items      n   y                   s   u   n
nextFirst  4
nextLast   2   0   1   2   3   4   5   6   7
size       5
```

### （a）它表示哪个列表？

这个数据结构表示的抽象列表是什么？按从第一个到最后一个的顺序写出来。你是怎么知道的？

再看一个全新的 ArrayDeque。它在后备数组里排得满满当当！

```
items      t   b   r   e   a   k   o   u
nextFirst  5
nextLast   6   0   1   2   3   4   5   6   7
size       8
```

### （b）新对象表示哪个列表？

这个新对象表示的列表是什么？按从第一个到最后一个的顺序写出来。

### （c）addLast("s") 之后

画出在这个数据结构上调用 addLast("s") 之后后备数组的样子。此时 nextFirst、nextLast、size 分别等于多少？正确答案不止一个。

假设这个数据结构使用的扩容倍数为 2。

## 解答

### 题目 1（a）（b）：箱与指针图

官方解答没有给出（a）（b）两小问的画图答案。

### 题目 1（c）rotateLeft

```java
/** Rotates the Deque left by x places. Assume x is non-negative.
  * Example: [3, 6, 9, 12, 15, 18].rotateLeft(4) yields [15, 18, 3, 6, 9, 12].
  */
public void rotateLeft(int x) {
    if (size <= 1) { return; }

    for (int i = 0; i < x; i += 1) {
        Node oldLast = sentinel.prev;

        Node oldFirst = sentinel.next;

        Node oldSecond = oldFirst.next;

        sentinel.next = oldSecond;

        oldSecond.prev = sentinel;

        oldFirst.prev = oldLast;

        oldFirst.next = sentinel;

        oldLast.next = oldFirst;

        sentinel.prev = oldFirst;
    }
}
```

### 题目 1（d）用别的方法实现

```java
public void rotateLeft(int x) {
    if (size <= 1) { return; }
    for (int i = 0; i < x % size; i++) {
        addLast(removeFirst());
    }
}
```

### 题目 2：默认队列

```java
public interface MyQueue<E> {
    void enqueue(E element); // adds an element to the end of the queue
    E dequeue();              // removes and returns the front element of the queue
    boolean isEmpty();        // returns true if the queue is empty
    int size();               // returns the number of elements in the queue
    // removes all items from the queue
    default void clear() {

        while (!isEmpty()) {
            dequeue();
        }

    }
    // removes all items equal to item from the queue
    // the remaining items should be in the same order as they were before
    // use .equals to compare items rather than ==
    default void remove(E item) {

        int i = 0;
        int currSize = size();
        while (i < currSize) {
            E currItem = dequeue();
            if (!currItem.equals(item)) {
                enqueue(currItem);
            }
            i += 1;
        }

    }
    // appends all items from the other queue into this queue
    // this method should be non-destructive on the otherQueue!
    default void appendAll(MyQueue<E> otherQueue) {

        int n = otherQueue.size();
        for (int i = 0; i < n; i += 1) {
            E item = otherQueue.dequeue();
            enqueue(item);
            otherQueue.enqueue(item);
        }

    }
}
```

### 题目 3（a）它表示哪个列表？

“s”、“u”、“n”、“n”、“y”

nextFirst 指针总是在第一个元素之前，所以我们知道 Deque 从下标 5 开始。

### 题目 3（b）新对象表示哪个列表？

“o”、“u”、“t”、“b”、“r”、“e”、“a”、“k”

### 题目 3（c）addLast("s") 之后

这道题的答案空间很大。只要数组大小是 16、元素顺序保持不变、没有奇怪的空档，答案就是对的。下面是两种可能：

```
o   u   t   b   r   e   a   k   s
0   1   2   3   4   5   6   7   8   9   10  11  12  13  14  15
nextFirst: 15, nextLast: 9, size: 9
```

```
a   k   s                           o   u   t   b   r   e
0   1   2   3   4   5   6   7   8   9   10  11  12  13  14  15
nextFirst: 9, nextLast: 3, size: 9
```
