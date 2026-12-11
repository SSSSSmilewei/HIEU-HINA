# 讨论课 3：IntList 与 SLList

> 本页是 UC Berkeley CS61B 2026 春季官方讨论课 3「Testing, IntLists, SLLists」工作纸和官方解答的中文翻译，原文是本条目链接里的两份官方 PDF，仅供协会内部非商业学习使用；翻译非官方，仅供参考。代码保持原样，代码中的注释和输出不翻译。

## 题目 1：箱与指针

画出箱与指针图，表示每条语句执行后的 IntList L1、L2、L3。

```java
IntList L1 = IntList.list(1, 2, 3);
IntList L2 = new IntList(4, L1.rest);
L2.rest.first = 13;
L1.rest.rest.rest = L2;
IntList L3 = IntList.list(50);
L2.rest.rest = L3;
```

## 题目 2：replace

### （a）破坏性、迭代

补全下面的 IntList 方法 static void replace(IntList L, int a, int b)。你的实现应是破坏性的（原地修改列表）且是迭代的（不使用递归）。

```java
public class IntList {
    public int first;
    public IntList rest;

    /** Replaces all instances of a with b in L.
     * Modfies the passed list. Non-recursive.
     */
    public static void replace(IntList L, int a, int b) {

        IntList p =      ;

        while (      ) {



        }
    }
}
```

### （b）非破坏性、递归

补全下面的方法 static IntList replace(IntList L, int a, int b)。你的实现应是非破坏性的（不修改被调用的列表）且是递归的。

```java
public class IntList {
    public int first;
    public IntList rest;

    /** Returns a copy of the provided list but with all occurrences
     * of a replaced by b. Does not modify the current list. Recursive.
     */
    public static IntList replace(IntList L, int a, int b) {

        if (                        ) {
            return null;
        }


        if (            ==      ) {

            return new IntList(            ;
        } else {

                 ;
        }
    }
}
```

### （c）破坏性、递归

最后，写出 replace 的破坏性递归版本：

```java
/** Replaces all occurrences of a with b. Modifies the current list. Recursive. */
public static void replace(IntList L, int a, int b) {

    if (                        ) {

             ;
    }


    if (                        ) {

             ;
    }


         ;
}
```

## 题目 3：去重

填空，正确实现 removeDuplicates 方法。给定一个有序链表，去掉重复元素。例如，给定 1 -> 2 -> 2 -> 2 -> 3，把它原地改成 1 -> 2 -> 3。你的实现应是破坏性的且是非递归的。

```java
public class IntList {
    public int first;
    public IntList rest;

    public static void removeDuplicates(IntList p) {

        if (                        ) {
            return;
        }

        IntList curr =      ;

        IntList prev =      ;

        while (            ) {

            if (curr.first ==      ) {

                      ;
            } else {

                      ;
            }

                ;
        }
    }
}
```

提醒：每行只写一条语句。

## 题目 4：SLList

实现 SLList.insert 方法：读入整数 x 和整数 position，把 x 插到给定位置。

例如：

- 若 SLList 为 5 → 6 → 2，则 insert(10, 1) 得到 5 → 10 → 6 → 2。
- 若 SLList 为 5 → 6 → 2，则 insert(10, 7) 得到 5 → 6 → 2 → 10。

假设 position 是非负整数。想简单些，可以假设 position 在 0 到 this.size() + 1 之间。想挑战一下：如果 position 小于 0 或大于 this.size()，就分别插到最左端或最右端。

```java
public class SLList {
    private class IntNode {
        public int item;
        public IntNode next;
        public IntNode(int item, IntNode next) {
            this.item = item;
            this.next = next;
        }
    }

    private IntNode sentinel;
    public int size;

    public void addFirst(int x) {
        sentinel.next = new IntNode(x, sentinel.next);
        size += 1;
    }

    public void insert(int x, int position) {

    }
}
```

## 解答

### 题目 1：箱与指针

官方解答没有给出本题的画图答案。

### 题目 2（a）破坏性、迭代

```java
public class IntList {
    public int first;
    public IntList rest;

    /** Replaces all instances of a with b in L.
     * Modfies the passed list. Non-recursive.
     */
    public static void replace(IntList L, int a, int b) {

        IntList p = L;

        while (p != null) {

            if (p.first == a) {

                p.first = b;{

            }

            p = p.rest;
        }
    }
}
```

> **译注**：官方解答此处写作 `p.first = b;{`（多出一个花括号，编译不过），按意图应为 `p.first = b;`。

### 题目 2（b）非破坏性、递归

```java
public class IntList {
    public int first;
    public IntList rest;

    /** Returns a copy of the provided list but with all occurrences
     * of a replaced by b. Does not modify the current list. Recursive.
     */
    public static IntList replace(IntList L, int a, int b) {

        if (L == null) {
            return null;
        }


        if (L.first == a) {

            return new IntList(b, replace(L.rest, a, b));
        } else {

            return new IntList(L.first, replace(L.rest, a, b));
        }
    }
}
```

### 题目 2（c）破坏性、递归

```java
/** Replaces all occurrences of a with b. Modifies the current list. Recursive. */
public static void replace(IntList L, int a, int b) {

    if (L == null) {

        return;
    }


    if (L.first == a) {

        L.first = b;
    }


    replace(L.rest, a, b);
}
```

### 题目 3：去重

```java
public class IntList {
    public int first;
    public IntList rest;

    public static void removeDuplicates(IntList p) {

        if (p == null) {
            return;
        }

        IntList curr = p.rest;

        IntList prev = p;

        while (curr != null) {

            if (curr.first == prev.first) {

                prev.rest = curr.rest;
            } else {

                prev = curr;
            }

            curr = curr.rest;
        }
    }
}
```

### 题目 4：SLList

```java
public void insert(int x, int position) {
    /* simple solution */
    size += 1;
    IntNode p = sentinel;

    while (position > 0) {
        position -= 1;
        p = p.next;
    }

    p.next = new IntNode(x, p.next);

    /* more complicated solution that handles bad inputs */
    size += 1;
    IntNode p = sentinel;

    // Advance p to the node immediately BEFORE the insertion point.
    // 1. position > 0 ensures we don't skip the head (or handles negative inputs).
    // 2. p.next != null ensures we stop at the end if position > size.
    while (position > 0 && p.next != null) {
        position -= 1;
        p = p.next;
    }

    // Create the new node and stitch it in.
    p.next = new IntNode(x, p.next);
}
```

> **译注**：官方解答把两种写法先后放在同一个方法体里展示，变量 `p` 声明了两次；实际使用时二选一。
