# 讨论课 6：渐近分析与并查集

> 本页是 UC Berkeley CS61B 2026 春季官方讨论课 6「Asymptotics I, Disjoint Sets」工作纸和官方解答的中文翻译，原文是本条目链接里的两份官方 PDF，仅供协会内部非商业学习使用；翻译非官方，仅供参考。代码保持原样，代码中的注释和输出不翻译。

## 题目 1：时空连续体

考察下面这些运行时间……

- $\log(N) + N$
- $\log(2^N)$
- $N^2 + 3N\log(N)$
- $(2^N * 2)$
- $\log(9)$
- $2^{N+4}$
- $2 + \frac{1}{N}$
- $\log(N^2)$
- $5N^2$
- $6\log(N)$

给上面每个运行时间求 Θ 界、化简，并归入下面的类别。回忆渐近界化简规则和对数规则！

增长最慢 < $\Theta(1)$ $\Theta(\log N)$ $\Theta(N)$ $\Theta(N^2)$ $\Theta(2^N)$ > 增长最快

## 题目 2：循环分析

渐近分析的重要内容之一是分析循环。设 $N$ 是任意大的整数，设 doWork 是一个运行时间为 $\Theta(1)$（即常数时间）的函数。

考察下面的循环。

```java
for (int i = 1; i < N; i++) {
    doWork();
}
```

### （a）上面循环的运行时间

用 $N$ 表示的渐近运行时间是多少？

运行时间：$\Theta(\ \ \ \ \ \ \ \ \ \ \ )$

### （b）把 i < N 改成 i < N * 5

如果把 i < N 改成 i < N * 5，渐近运行时间会变吗？如果会，新的 Θ 界是多少？如果不会，为什么？

### （c）调用 doWork N 次

如果每次不是调用 doWork 一次而是 $N$ 次，渐近运行时间会变吗？如果会，新的 Θ 界是多少？如果不会，为什么？

考察一个嵌套 for 循环。

```java
for (int i = 0; i < N; i++) {
    for (int j = 0; j < N; j++) {
        doWork();
    }
}
```

### （d）嵌套循环的运行时间

用 $N$ 表示的渐近运行时间是多少？

运行时间：$\Theta(\ \ \ \ \ \ \ \ \ \ \ )$

### （e）把 j = 0 改成 j = i

如果把 j = 0 改成 j = i，渐近运行时间会变吗？如果会，新的 Θ 界是多少？如果不会，为什么？

## 题目 3：xStep

分析下面的循环，用关于 N 的大 Θ 记号给出每段代码的渐近运行时间。假设 System.out.println(...) 是常数时间。

```java
int x = 7;
while (x < N + 14) {
    System.out.println("tidal wave");
    x++;
}
```

运行时间：$\Theta(\ \ \ \ \ \ \ \ \ \ \ )$

```java
for (int x = 1; x < N; x++) {
    for (int y = 1; y < N; y++) {
        System.out.println("amethyst");
    }
}
```

运行时间：$\Theta(\ \ \ \ \ \ \ \ \ \ \ )$

```java
for (int x = 2; x < N; x += 2) {
    for (int y = 1; y < 1000000; y) {
        System.out.println("anathema");
    }
}
```

> **译注**：官方工作纸此处为 `for (int y = 1; y < 1000000; y)`（缺少自增），按意图应为 `y++`；官方解答按循环上限为常数给出 $\Theta(N)$。

运行时间：$\Theta(\ \ \ \ \ \ \ \ \ \ \ )$

```java
for (int x = 6; x < N; x += 6) {
    int y = x;
    while (y < N) {
        y += 6;
        System.out.println("grief");
    }
}
```

运行时间：$\Theta(\ \ \ \ \ \ \ \ \ \ \ )$

## 题目 4：并查集

课上讲过并查集（Disjoint Sets）抽象数据类型。有些资料把它叫作 Union Find 抽象数据类型。今天我们用 union find 的叫法，这样两种你都见过了。

### （a）WeightedQuickUnion 推演

假设有九个元素，用整数 0 到 8 表示，初始时互不连通。使用不带路径压缩的 WeightedQuickUnion，画出这串 connect() 和 find() 操作之后的并查集树和它的数组表示，并写出各次 find() 的结果。平局时取较小的整数当根。

注意：find(x) 返回元素 x 所在树的根。

```java
connect(2, 3);
connect(1, 2);
connect(5, 7);
connect(8, 4);
connect(7, 2);
find(3);
connect(0, 6);
connect(6, 4);
connect(6, 3);
find(8);
find(6);
```

下面是并查集 find 函数的一个实现。给定整数 val，find(val) 返回 val 所在集合的根的值。辅助方法 parent(int val) 返回并查集表示中 val 的直接父节点。假设这个实现只用 QuickUnion。

```java
public int find(int val) {
    int p = parent(val);
    if (p == -1) {
        return val;
    } else {
        int root = find(p);
        return root;
    }
}
```

### （b）find 的最坏情况

若 $N$ 是集合中的节点数，find 在最坏情况下的运行时间是多少？画出这种最坏情况下并查集表示的结构。

运行时间：$\Theta(\ \ \ \ \ \ \ \ \ \ \ )$

### （c）路径压缩

利用函数 setParent(int val, int newParent)（把 val 的父节点更新为 newParent），修改 find，用路径压缩得到更快的运行时间。最多只能加一行代码。

## 解答

### 题目 1：时空连续体

官方解答把十个运行时间排在五个类别上（每类两个，从增长最慢到最快）：

- $\Theta(1)$：$2 + \frac{1}{N}$、$\log(9)$
- $\Theta(\log N)$：$\log(N^2)$、$6\log(N)$
- $\Theta(N)$：$\log(2^N)$、$\log(N) + N$
- $\Theta(N^2)$：$N^2 + 3N\log(N)$、$5N^2$
- $\Theta(2^N)$：$2^{N+4}$、$(2^N * 2)$

### 题目 2（a）上面循环的运行时间

运行时间：$\Theta(N)$

### 题目 2（b）把 i < N 改成 i < N * 5

不会变！循环会跑 $5N$ 次，但总运行时间仍取决于 $N$ 的线性函数。

### 题目 2（c）调用 doWork N 次

运行时间会变！现在 doWork 的调用次数取决于 $N$，运行时间化简后是 $N * N = N^2$

### 题目 2（d）嵌套循环的运行时间

运行时间：$\Theta(N^2)$

### 题目 2（e）把 j = 0 改成 j = i

运行时间不会变！把内层循环的次数看成一个关于 i 的函数就很清楚——总运行时间是一个等差数列求和。

### 题目 3：xStep

四段代码的运行时间依次是：$\Theta(N)$、$\Theta(N^2)$、$\Theta(N)$、$\Theta(N^2)$。

### 题目 4（a）WeightedQuickUnion 推演

解答：find() 分别返回 2、2、2。数组是 [2, 2, -9, 2, 0, 2, 0, 5, 4]。

```
            2
 5      3      1       0
     7              6      4
                              8
```

得到这一结果的具体推演过程见官网幻灯片：https://docs.google.com/presentation/d/1sahjWafzaU4SdIFeCUEHMTIIzc9epZ4nD6VpfzxW6ZU/edit#slide=id.g15cdd662168_0_120

### 题目 4（b）find 的最坏情况

运行时间：$\Theta(N)$

最坏情况是我们必须向上走过 $N - 1$ 个节点才能找到集合的代表根，如下面 find(0) 的例子所示。假设起初有元素 0、1、2、3，考察下面这个并查集：

```
3
2
1
0
```

```
index    0   1   2   3
parent   1   2   3   -1
```

find 的最坏情况运行时间是 $\Theta(N)$（对 find(0) 而言）。由于这个实现不用 WeightedQuickUnion，下面这种情形就可能出现：先把 0 并到 1（设 1 为根），再把 1 并到 2（设 2 为根），最后把 2 并到 3（设 3 为根）——可以自己动手画一画！WQU 靠「把较小的集合并入较大的集合」解决了这种「细长集合」问题：当我们想把 1 并到 2 时，根必须是 1 而不是 2。另外注意这个函数也没有实现路径压缩，所以更容易出现这类最坏情况。

### 题目 4（c）路径压缩

```java
public int find(int val) {
    int p = parent(val);
    if (p == -1) {
        return val;
    } else {
        int root = find(p);
        setParent(val, root); // sets the val's parent to be the root of the set.
        return root;
    }
}
```

尽管如上面 find(0) 的例子，最坏情况运行时间仍是 $\Theta(N)$；但调用一次 find(0) 之后，并查集的结构会改变，后续的 find 调用会在摊销 $O(\log^{*}(N))$ 时间内完成。下面是调用一次 find(0) 之后集合的结构：

```
       3
0      1      2
```

```
index    0   1   2   3
parent   3   3   3   -1
```
