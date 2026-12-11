# 讨论课 11：哈希与字典树

> 本页是 UC Berkeley CS61B 2026 春季官方讨论课 11「Hashing, Tries」工作纸和官方解答的中文翻译，原文是本条目链接里的两份官方 PDF，仅供协会内部非商业学习使用；翻译非官方，仅供参考。代码保持原样，代码中的注释和输出不翻译。

## 题目 1：小结

哈希表是集合与映射的底层数据结构，最好情况下支持常数时间的添加和查找操作。在内存中，我们把它构造成一个数组，每个下标处挂一条「分离链」（separate chain），比如一条链表。我们常把这些数组下标叫作桶（bucket）。N 表示哈希表中的元素个数，M 表示桶数。

- 添加（Add）：取对象的哈希码，对 M 取模。在对应的桶里查找。若桶中不含该对象，把它加到分离链末尾。在分散度良好的前提下（见下）运行时间为 Θ(1)。
- 查找（Contains）：取对象的哈希码，对 M 取模。在对应的桶里查找。若桶中含有该对象，返回 True；否则返回 False。在分散度良好的前提下（见下）运行时间为 Θ(1)。
- 扩容（Resizing）：我们把哈希表的负载因子定义为比值 N/M。我们还设定一个触发扩容的目标负载因子和一个数组扩大的倍数。每次添加操作后检查 N/M，一旦达到目标负载因子就发起扩容。扩容时要对哈希表里的每个元素重新求哈希，它所在的桶可能随之改变。
- 好分散度 vs 坏分散度：为了降低添加和查找的运行时间，我们希望元素在哈希表里分布均匀。能得到比较均匀分布的 hashCode 实现称为有「好分散度」（good spread）；分布不均匀的称为「坏分散度」（bad spread）。

字典树（Trie）是为字符串任务特化的树。每个节点代表一个字符，「带标记」的节点表示单词的结尾。

- longestPrefixOf(String s)：沿着树走，直到字符不再匹配为止，同时记录最近一个「带标记」的节点。运行时间 O(L)，其中 L 是最长键的长度。
- keysWithPrefix(String s)：沿树走到前缀的末尾，返回该节点下方所有带标记节点表示的单词。运行时间 O(L)，其中 L 是最长键的长度。

## 题目 2：一份薯饼

我们想把食物映射到它的美味程度，而且希望常数时间就能查到，于是决定用 Java 内置的 HashMap 类！这里键是一个表示食物名称的 String，值是一个表示美味程度的 int。

为简单起见，设这里 String 的哈希码是其首字母在字母表中的位置（A = 0，B = 1……Z = 25）。例如，字符串 "Hashbrowns" 以「H」开头，而「H」是字母表中的第 7 个字母（从 0 数起），所以哈希码是 7。注意现实中 String 的 hashCode 实现要复杂得多。

我们的 HashMap 用键的哈希码对桶数取模来计算下标。假设初始为 4 个桶，负载因子一到 3/4 就立刻把桶数翻倍。如果放入重复的键，只需把该键关联的值替换为新值。

### （a）

画出执行下列操作后 HashMap 的样子。

```java
HashMap<String, Integer> hm = new HashMap<>();
hm.put("Hashbrowns", 7);
hm.put("Dim sum", 10);
hm.put("Escargot", 5);
hm.put("Brown bananas", 1);
hm.put("Burritos", 2);
hm.put("Buffalo wings", 8);
hm.put("Banh mi", 9);
hm.put("Burritos", 10);
```

### （b）

你发现这个 HashMap 的行为有什么潜在问题吗？我们该怎么解决？

## 题目 3：哈希

### （a）

下面是 Integer 类的 hashCode() 方法的五种可能实现。把每一种归类为：(1) 好分散度，(2) 坏分散度，(3) 无分散度。

关于第 2 种实现：intValue() 会返回该 Integer 的数值（int 类型）。

```java
public int hashCode() {
    return -1;
}
```

```java
public int hashCode() {
    return super.hashCode(); // Object's hashCode() is based on memory location
}
```

```java
public int hashCode() {
    return intValue() * intValue() * 2;
}
```

```java
public int hashCode() {
    return (int) (new Date()).getTime(); // returns the current time as an int
}
```

```java
public int hashCode() {
    return intValue() + 3;
}
```

### （b）

对下面每个问题，回答「总是」「有时」或「从不」。

1. 如果你修改了一个已经插入 HashMap 的键，之后还能取回这个条目吗？举例来说，假设你在把学号映射到学生姓名，执行了 put(303, "Dawn")。现在假设我们设法找到 HashMap 里的这个条目，把键手动改成 304。之后再执行 get(304)，我们能找到并返回 "Dawn" 吗？请解释。

2. 如果你修改了一个已经插入 HashMap 的值，之后还能取回这个条目吗？例如在上面的场景里，假设先插入 put(303, "Dawn")，然后把该条目的值从 "Dawn" 改成 "Michelle"。之后再执行 get(303)，我们能找到并返回 "Michelle" 吗？请解释。

## 题目 4：有 Bug 的哈希

下面的类的方法里可能有 bug。找出这些错误，简要解释它们错在哪里、什么情况下会出问题。

### （a）

下面的 Timezone 类：

```java
class Timezone {
    String timeZone; // "PST", "EST" etc.
    boolean dayLight;
    String location;
    ...
    public int currentTime() {
        // return the current time in that time zone
    }

    public int hashCode() {
        return currentTime();
    }

    public boolean equals(Object o) {
        Timezone tz = (Timezone) o;
        return tz.timeZone.equals(timeZone);
    }
}
```

### （b）

下面的 Course 类：

```java
class Course {
    int courseCode;
    int yearOffered;
    String[] staff;
    ...
    public int hashCode() {
        return yearOffered + courseCode;
    }

    public boolean equals(Object o) {
        Course c = (Course) o;
        return c.courseCode == courseCode;
    }
}
```

## 题目 5：词搜

给定一个 N 行 N 列的词搜（wordsearch）和 N 个单词，设计一个算法（用伪代码或用大白话描述），在 O(N^3) 时间内解出这个词搜。为简单起见，假设没有单词包含在另一个单词之内，即如果给了单词「bear」，就不会同时给「be」。

如果你不了解词搜，或想找点解题直觉，下面是一个词搜示例。

词搜示例：

（此处官方工作纸有一张示例词搜的示意图，见条目里的原文 PDF。）

提示：把单词加进一棵字典树，你会发现 longestPrefixOf 操作很有用。回忆：longestPrefixOf 接受一个字符串 key，返回存在于树中的 key 的最长前缀；若不存在任何前缀则返回 null。

## 解答

### 题目 2（a）

注意：加入 escargot 时我们从 4 个桶扩容到 8 个（因为 3 个元素、4 个桶），加入 buffalo wings 时又从 8 个桶扩容到 16 个（因为 6 个元素、8 个桶）。

| 桶 | 分离链（按顺序） |
|---|---|
| 1 | Brown bananas (1) → Burritos (10) → Buffalo wings (8) → Banh mi (9) |
| 3 | Dim sum (10) |
| 4 | Escargot (5) |
| 7 | Hashbrowns (7) |

> **译注**：官方解答以位图形式给出最终的 HashMap（共 16 个桶，经核对非空的恰为 1、3、4、7 号桶），位图文字无法提取，上表系照该插图内容的文字转录。

### 题目 2（b）

这里，加入一堆以字母「B」开头的食物导致一个桶里堆了很多元素。无论扩容多少次，我们现在的 hashCode 都会导致这个问题！想象一下再加入 100 个以 b 开头的元素。虽然我们会不断扩容、保持负载因子很低，但操作变慢的事实不会改变（提示：线性时间），因为这时像 get("Burrito") 这样的操作，实际上几乎要遍历一条装着哈希表里几乎所有元素的链表。

解决办法是写一个更好的 hashCode 实现。更好的实现会让字符串分布得更随机、更均匀。虽然写好这样的 hashCode 超出本课范围，但如果你好奇，可以去看 Java String 真实的 hashCode 实现！

### 题目 3（a）

```java
public int hashCode() {
    return -1;
}
```

解答：无分散度。

```java
public int hashCode() {
    return super.hashCode(); // Object's hashCode() is based on memory location
}
```

解答：好分散度。确切原因略微超出本课范围，但 Java 的 System.identityHashCode 会做位运算来保证好分散度。只要能说明「内存地址大致随机，因此应当有好分散度」就足够了。

```java
public int hashCode() {
    return intValue() * intValue() * 2;
}
```

解答：坏分散度。绝对值相同的 Integer 会碰撞（例如 x = 5 和 x = -5 的哈希码相同）。此外，若哈希表的桶数是偶数，则永远只有一半的桶会被用到。更好的哈希函数是直接返回 intValue 本身。

```java
public int hashCode() {
    return (int) (new Date()).getTime(); // returns the current time as an int
}
```

解答：好分散度。

```java
public int hashCode() {
    return intValue() + 3;
}
```

解答：好分散度。

### 题目 3（b）

1. 解答：有时。如果修改导致键的哈希码发生了变化，我们就无法在哈希表里取回这个条目（除非重新计算新键所在的桶）。修改键有可能（而且很可能）改变它所属的桶。在我们的例子里，假设键的哈希码就是它的整数值，桶号由该数对桶数取模得到。设有 10 个桶，那么 303 映射到 3 号桶，304 映射到 4 号桶。于是 put(303, "Dawn") 时这个条目进入 3 号桶。之后我们把键改成 304，其他都不动，条目仍留在 3 号桶。假设之后再执行 get(304)，我们会算出键 304 对应 4 号桶，在 4 号桶里看不到 the time，于是无法成功返回该条目。

> **译注**：原文作「看不到 the time」，显系「看不到 the item（该条目）」之笔误，此处照录。

2. 解答：总是。HashMap 中条目所在的桶由键决定，与值无关。修改值不影响查找过程。在我们的例子里这是可行的：执行 get(303) 时仍会走到正确的桶。

### 题目 4（a）

解答：虽然相等的对象会有相同的哈希码，但问题在于这个 hashCode() 不是确定性的（不满足同一对象多次调用结果一致）。在存取元素时，这可能导致怪异的行为（比如元素丢失）。

### 题目 4（b）

解答：这个 hashCode() 的问题在于：并非所有相等的对象都有相同的哈希码。这会产生意外行为，例如多个「相等」的对象可能存在于 HashMap 不同的桶里，containsKey 操作可能返回 false 等。要记住的关键一点：重写 equals() 方法时，必须同时重写 hashCode() 方法，保证相等的对象有相同的哈希码。

### 题目 5

算法：先把我们要查的所有单词加入一棵字典树。然后遍历词搜里的每个字母，看有没有单词以该字母开头。一个单词若以某个字母开头，方向可以是八种之一——北、东北、东、东南、南、西南、西、西北。

对每个方向，我们检查沿该方向读出的字符串是否有存在于字典树中的前缀，这可以用 longestPrefixOf 完成。注意单词之间互不嵌套，所以从给定字母沿给定方向最多只有一个单词开头。因此，只要 longestPrefixOf 返回了一个单词，我们就知道它是从该字母沿该方向唯一的单词。

例如，如果我们站在上图中第一行正中的字母「K」上，考虑向东的方向，我们要看字符串 "KEVEN" 是否有存在于该词搜中的前缀。为高效地做这个查询，我们调用 longestPrefixOf("KEVIN")，它在本例中返回 "KEVIN"，接着我们把 "KEVIN" 从字典树中移除，表示找到了单词 "KEVIN"。

> **译注**：原文此处先写作 "KEVEN"，显系 "KEVIN" 的笔误（紧接着的下一句即可看出），此处照录。

重复这个过程，直到找齐所有单词，即字典树为空。最后注意：这是一道非常开放的问题，以上只是众多解法之一。

运行时间：我们要看 N^2 个字母。每个字母上要执行 8 次 longestPrefixOf，其耗时与输入字符串的长度成线性关系，而这个长度最多为 N（词搜的高和宽就是 N）。于是，每个字母上的工作量是 N 的量级，一共 N^2 个字母，总运行时间为 O(N^3)。
