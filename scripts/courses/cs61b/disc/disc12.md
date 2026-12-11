# 讨论课 12：再谈哈希与字典树

> 本页是 UC Berkeley CS61B 2026 春季官方讨论课 12「Re: Hashing, Re: Tries」工作纸和官方解答的中文翻译，原文是本条目链接里的两份官方 PDF，仅供协会内部非商业学习使用；翻译非官方，仅供参考。代码保持原样，代码中的注释和输出不翻译。

## 题目 1：小结

哈希表是集合与映射的底层数据结构，最好情况下支持常数时间的添加和查找操作。在内存中，我们把它构造成一个数组，每个下标处挂一条「分离链」（separate chain），比如一条链表。我们常把这些数组下标叫作桶（bucket）。N 表示哈希表中的元素个数，M 表示桶数。

- 添加（Add）：取对象的哈希码，对 M 取模。在对应的桶里查找。若桶中不含该对象，把它加到分离链末尾。在分散度良好的前提下（见下）运行时间为 Θ(1)。
- 查找（Contains）：取对象的哈希码，对 M 取模。在对应的桶里查找。若桶中含有该对象，返回 True；否则返回 False。在分散度良好的前提下（见下）运行时间为 Θ(1)。
- 扩容（Resizing）：我们把哈希表的负载因子定义为比值 N/M。我们还设定一个触发扩容的目标负载因子和一个数组扩大的倍数。每次添加操作后检查 N/M，一旦达到目标负载因子就发起扩容。扩容时要对哈希表里的每个元素重新求哈希，它所在的桶可能随之改变。
- 好分散度 vs 坏分散度：为了降低添加和查找的运行时间，我们希望元素在哈希表里分布均匀。能得到比较均匀分布的 hashCode 实现称为有「好分散度」（good spread）；分布不均匀的称为「坏分散度」（bad spread）。

字典树（Trie）是为字符串任务特化的树。每个节点代表一个字符，「带标记」的节点表示单词的结尾。

- longestPrefixOf(String s)：沿着树走，直到字符不再匹配为止，同时记录最近一个「带标记」的节点。运行时间 O(L)，其中 L 是最长键的长度。也可以界定为 O(|s|)，其中 是 s 的长度。

> **译注**：原文作「O(|s|) where is the length of s」，where 后面缺少符号 |s|，此处照录。

- keysWithPrefix(String s)：沿树走到前缀的末尾，返回该节点下方所有带标记节点表示的单词。运行时间 O(L + Z)，其中 L 是最长键的长度，Z 是返回的键数。

## 题目 2：定日期

Dawn 非常担心 Ben 下馆子花掉的钱。她想建一个集合，以便高效地查询 Ben 某天有没有出去吃饭。为此她写出了下面的 Date 类。

```java
public class Date {
  /* An integer from 1 to 12 (inclusive), representing the month of the year */
  public int month;
  /* An integer from 1 to 31 (inclusive), representing the day of the month */
  public int day;
  /* The numerical year */
  public int year;

  public Date(int month, int day, int year) {
    this.month = month;
    this.day = day;
    this.year = year;
  }

  public boolean equals(Object o) {
    if (o instanceof Date d) {
      return month == d.month && day == d.day && year == d.year;
    }
    return false;
  }

  public int hashCode() {
    /* TODO: implement hashCode */
    return -1;
  }
}
```

### （a）

评估下面两个 hashCode 实现的表现。写出「好分散度」或「坏分散度」，并简要解释原因。另外说明哈希表操作能否正确工作（即 hashCode 与 equals 一致吗？）

```java
public int hashCode() {
    return this.month;
}
```

```java
public int hashCode() {
    return 2 * this.day;
}
```

### （b）

好吧，看来这比 Dawn 想的难一点。她转而提出下面这个 hashCode 实现。它分散度好吗？哈希表操作能正确工作吗？

```java
public int hashCode() {
    return (int)(Math.random() * 1000);
}
```

### （c）

Dawn 记得课上讲过：为了解决小写英文字符串的这个问题，我们把字符串转成了 26 进制的整数。补全下面的 hashCode 方法，把日期表示成 31 进制的整数返回。

```java
public int hashCode() {
    /* Dawn started collecting dates in 2026, so she
    wants to start the 'year' digit at 2025 */

    return (year - 2025) * ______ + month * ______
        + day * ______;
}
```

### （d）

你觉得为什么选 31 进制？简要解释。

### （e）

假设我们根本没有实现 hashCode()。补全下面的空格，构造一个 hashCode 与 equals 不一致导致错误结果的场景。

```java
HashSet<Date> set = new HashSet<>();
Date d1 = new Date(1, 1, 2026);

Date d2 = new Date(______, ______, ______);
set.add(d1);

System.out.println(d1.equals(d2)); // prints ______

System.out.println(set.contains(d2)); // prints ______, should be ______
```

## 题目 3：分离链接

假设我们的哈希表用分离链接法实现，但每个桶里不是链表，而是一棵 LLRB。假设哈希表的键实现了 Comparable 接口。

### （a）

使用这个哈希表：

- contains 的运行时间，最坏情况：Runtime: Θ ( ______ )
- contains 的运行时间，最好情况：Runtime: Θ ( ______ )

### （b）

判断下列说法是真是假，并简要解释原因。

- 「用 LLRB 做桶的一个好处是，可以高效地按升序遍历所有键」
- 「假设哈希表中的元素分散度良好，那么用 LLRB 做桶的 contains 和 add 性能会显著好于用 ArrayList 做桶」

## 题目 4：字典树的取舍

课上我们讨论过用 DataIndexedCharMap 跟踪子节点的字典树。DataIndexedCharMap 就像以字符为下标的数组，在内存中占用 R 份空间，其中 R 是字母表的大小。例如，若只跟踪英文小写字母，则 R = 26。下面是一棵字母表为 {'a', 'b', 'c', 'd', 'e'}、含有字符串 "ad" 和 "c" 的字典树，以及它在内存中的表示。

```text
                ┌─────────────────────────────┐
                │        isKey: false         │
                │   links:  a  b  c  d  e     │
                └─────────────────────────────┘
                       │ a         │ c
                       ▼          ▼
     ┌────────────────────────┐  ┌────────────────────────┐
     │      isKey: false      │  │      isKey: true       │
     │  links:  a  b  c  d  e │  │  links:  a  b  c  d  e │
     └────────────────────────┘  └────────────────────────┘
                 │ d
                 ▼
     ┌────────────────────────┐
     │      isKey: true       │
     │  links:  a  b  c  d  e │
     └────────────────────────┘
```

### （a）

给出用 DataIndexedCharMap 做子节点跟踪的字典树的渐近内存用量的 Theta 界，用 N 和 R 表示，其中 N 是字典树的节点数，R 是字母表的大小。

Memory usage: Θ ( ______ )

哇！这可不理想。有办法改进吗？

### （b）

提出一种可以替代 DataIndexedCharMap 做子节点跟踪的数据结构，使得（用 R 和 L 表示，L 为最长键的长度）contains 的最坏运行时间为 Θ(L log R)。

提示：可以通过比较字符的整数表示来比较字符

### （c）

给出用你选定的数据结构做子节点跟踪的字典树的渐近内存用量的 Theta 界，用 N 和 R 表示，其中 N 是字典树的节点数，R 是字母表的大小。

Memory usage: Θ ( ______ )

### （d）

举一个适合使用 DataIndexedCharMap 字典树的场景，再举一个更适合用你选定的数据结构的场景。

提示：看看你前面算出的运行时间和内存界！

## 解答

### 题目 2（a）

```java
public int hashCode() {
    return this.month;
}
```

坏分散度。month 是 1 到 12 的整数，因此存很多日期时会有大量桶用不上。不过操作能正确工作：相等的 Date 有相同的 month，所以总能得到相同的哈希码。

```java
public int hashCode() {
    return 2 * this.day;
}
```

还是坏分散度。day 覆盖的整数范围略大（2 到 62），但若桶数是偶数，所有奇数桶都会闲置。操作仍能正确工作：相等的 Date 有相同的 day，所以会产生相同的哈希码。

### 题目 2（b）

```java
public int hashCode() {
    return (int)(Math.random() * 1000);
}
```

由于这个 hashCode 不是确定性的，contains 可能查不到真正存有我们那个 Date 的桶。

### 题目 2（c）

```java
public int hashCode() {
    /* Dawn started collecting dates in 2026, so she
    wants to start the 'year' digit at 2025 */

    return (year - 2025) * 31 * 31 + month * 31
        + day * 1;
}
```

### 题目 2（d）

一个月最多有 31 天，所以想让 Date 与整数一一对应，进制至少要 31。31 还是素数，这很好，原因略微超出本课范围。

### 题目 2（e）

```java
HashSet<Date> set = new HashSet<>();
Date d1 = new Date(1, 1, 2026);

Date d2 = new Date(1, 1, 2026);
set.add(d1);

System.out.println(d1.equals(d2)); // prints true

System.out.println(set.contains(d2)); // prints false, should be true
```

把 d2 填成和 d1 相同的值，这样 d1.equals(d2) 为 true。但 set.contains(d2) 可能打印 false：没有重写 hashCode 时，Date 继承 Object.hashCode()，它基于内存地址。d1 和 d2 是不同对象，哈希码多半不同、落在不同的桶里——所以即便二者相等，contains 找 d2 时也找不到 d1。

### 题目 3（a）

- contains 的运行时间，最坏情况：Runtime: Θ ( log N )
- contains 的运行时间，最好情况：Runtime: Θ ( 1 )

### 题目 3（b）

- 「用 LLRB 做桶的一个好处是，可以高效地按升序遍历所有键」——假。虽然在单个桶内确实可以通过树遍历高效地按键升序遍历，但要遍历整个哈希表的所有键仍然困难，因为每个桶里是一棵各自独立的 LLRB。
- 「假设哈希表中的元素分散度良好，那么用 LLRB 做桶的 contains 和 add 性能会显著好于用 ArrayList 做桶」——假。若元素分散度良好，每个桶里的元素个数相对 N 应是常数，因此渐近意义上的加速不会带来显著的性能提升。

### 题目 4（a）

Memory usage: Θ ( R N )

### 题目 4（b）

解答：2-3 树或 LLRB 都可以。这两种结构都能保证「矮胖」，这正是答案里 log R 的来源。

### 题目 4（c）

Memory usage: Θ ( N )

### 题目 4（d）

解答：可能的答案很多，但要注意：用 DataIndexedCharMap 的字典树，内存用量取决于 R。当字母表很大时（比如使用 Unicode 映射），内存占用会彻底爆炸。反过来，若字母表很小，DataIndexedCharMap 更好的性能可能更有吸引力。
