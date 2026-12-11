# 讨论课 14：排序（二）

> 本页是 UC Berkeley CS61B 2026 春季官方讨论课 14「Sorting II」工作纸和官方解答的中文翻译，原文是本条目链接里的两份官方 PDF，仅供协会内部非商业学习使用；翻译非官方，仅供参考。代码保持原样，代码中的注释和输出不翻译。

## 题目 1：小结（填排序的名称）

排序。排序算法把数组重排成非降序。这要求键上有全序：对任意 a 和 b，a < b、a = b、a > b 三者恰有一个成立（三分律），且 < 满足传递性。

若排序能保持相等元素的先后顺序，则认为该排序算法是稳定的。例如：两个元素 A 和 B 相等，未排序数组中 B 在 A 前面。稳定排序能保证排序后的数组里 B 仍在 A 前面；不稳定排序则不保证（gurantee）这一点。

______。选一个枢轴（pivot），把数组分区，使枢轴左边的元素都 ≤ 枢轴、右边的都 ≥ 枢轴（枢轴落进它最终的有序位置），再对左右两边递归。

- 3-Scan（三次扫描）：向新数组扫描三遍。Θ(N) 时间但 Θ(N) 额外空间。
- Hoare：一个指针从左往右走（停在 ≥ 枢轴的元素上），另一个从右往左走（停在 ≤ 枢轴的元素上），两者都停下就交换。原地，每次分区 Θ(N)。

运行时间：最好与平均 Θ(N log N)；最坏 Θ(N^2)。

稳定性：取决于分区方案。3-Scan 分区稳定，Hoare 分区不稳定。

> **译注**：原文此处作「gurantee」（应为 guarantee）与「paritioning」（应为 partitioning），均为明显笔误，此处照录。

避免 Θ(N^2) 最坏情况。四种思路：

- 随机化：排序前打乱输入，或随机选枢轴。
- 聪明的枢轴选择：取中位数，或诸如三数取中（median-of-three）之类的近似。
- 自省（Introspection）：跟踪递归深度，太深就切换成归并排序。
- 预处理：提前探测病态输入（效果有限）。

______。数出每个元素出现的次数，把相应的计数存进一个数组。遍历未排序数组，利用计数数组把每个元素放进有序数组。

运行时间：字母表大小为 R 时，Θ(N + R)。

稳定性：稳定。

______。用稳定排序（如计数排序）做子程序，从最右位到最左位逐位独立排序。最左位排完即终止。

运行时间：字母表大小为 R、最长键宽为 W 时，Θ(WN + WR)。

稳定性：稳定。

______。用稳定排序（如计数排序）做子程序，从最左位到最右位逐位独立排序。最右位排完，或每个递归「桶」只剩一个元素时终止。

运行时间：字母表大小为 R、最长键宽为 W 时，最好 Θ(N + R)，最坏 Θ(WN + WR)。

稳定性：稳定。

## 题目 2：基数排序

### （a）

用 LSD 基数排序（以计数排序为子程序）对下面的列表排序。写出每轮计数排序之后的结果。第一行是原始列表，最后两轮已经填好。

```text
      30395        30326        43092        30315

 1
 2
 3
 4    30315        30326        30395        43092
 5    30315        30326        30395        43092
```

### （b）

用 MSD 基数排序（以计数排序为子程序）对下面的列表排序。写出每轮计数排序之后的结果。第一行是原始列表，第一轮已经填好。

```text
      21295        22316        30753        21248        30751

 1    21295        22316        21248        30753        30751
 2
 3
 4
 5
```

### （c）

分别给出 LSD 与 MSD 基数排序的最好运行时间、最坏运行时间和稳定性。假设有 N 个元素，基数（radix）为 R，元素最多的数字位数为 W。

|  | 时间复杂度（最好） | 时间复杂度（最坏） | 稳定性 |
|---|---|---|---|
| LSD 基数排序 |  |  |  |
| MSD 基数排序 |  |  |  |

### （d）

我们在（c）中看到，基数排序关于列表元素数的运行时间很好。据此，我们能说基数排序永远是最该用的排序吗？

## 题目 3：HeightComparator

Ethan 是一位特别高的 61B 助教，他想按身高给助教们排序好拍张合照。能帮帮他吗？

```java
public class TA {
  private String name;
  private int height;
  public TA(String name, int height) {
    this.name = name;
    this.height = height;
  }
}
```

### （a）

在下面实现一个 HeightComparator，比较两位 TA 的身高。回忆：Comparator 的 compare 方法在 o1「小于」o2 时返回负数，在 o1「大于」o2 时返回正数，相同时返回 0。

```java
public class HeightComparator implements Comparator<______> {
    @Override
    public int compare(______ o1, ______ o2) {
        return ______;
    }
}
```

### （b）

Anniyat 建议配合我们的比较器使用快速排序。对下面这组 TA，谁是最差的枢轴？最好的枢轴又是谁？

```java
TA anniyat = new TA("Anniyat", 70000);
TA aditya = new TA("Aditya", 1);
TA elana = new TA("Elana", 5);
TA sree = new TA("Sree", 7);
TA kevin = new TA("Kevin", 25);
TA elaine = new TA("Elaine", 9);
TA daniel = new TA("Daniel", 4);
TA teresa = new TA("Teresa", 8);
TA diego = new TA("Diego", 8);
```

### （c）

Diego 指出：明明他排在 Teresa 后面，可快速排序产出的有序列表里他却排在了 Teresa 前面（他不喜欢这样，因为这显得他比 Teresa 矮）！怎样才能保证 Diego 排在 Teresa 后面？

### （d）

助教们刚按身高排好，突然 Vika 和 Wilson 跑着来迟到了！哪种排序花的额外工作量最少、能把他们俩放到正确的位置上？额外需要多少运行时间（即不含先前给其他助教排序的时间）？

## 题目 4：LSD 基数排序

本题要用 LSD 基数排序对一个只含小写字母的字符串列表排序。要做 LSD 基数排序，我们需要一个按指定位下标的字符给字符串排序的子程序。我们用计数排序作为 LSD 基数排序的子程序。

### （a）

实现下面的 stableSort 方法。它接收 items 和一个下标 index，按字符串在下标 index 处的字符把 items 原地按字典序排序。它是稳定的，且应运行在 O(N) 时间，其中 N 是 items 里的字符串数。

```java
private static void stableSort(List<String> items, int index) {
    Queue<String>[] buckets = new Queue[26];
    for (int i = 0; i < 26; i++) {
        buckets[i] = new ArrayDeque<>();
    }
    for (String item : items) {
        char c = ______;
        int idx = ______ - (int)('a');
        ______;
    }

    int counter = 0;
    for (______) {
        while (______) {
            items.set(counter, bucket.poll());
            counter++;
        }
    }
}
```

### （b）

现在用 stableSort 方法实现下面的 lsd 方法。它接收一个字符串列表，用 LSD 基数排序对其排序。它应运行在 O(Nc ⋅ M) 时间，其中 N 是列表中的字符串数，M 是每个字符串的长度。

```java
public static List<String> lsd(List<String> items) {
    int length = items.get(0).length();

    for (______) {
        ______;
    }

    return items;
}
```

## 解答

### 题目 1

按原文空格出现的顺序，依次填入：快速排序（Quicksort，第一个空）、计数排序（Counting Sort）、LSD 基数排序（LSD Radix Sort）、MSD 基数排序（MSD Radix Sort）。

### 题目 2（a）

已排好的数位在原文中以下划线标出。

```text
      30395        30326        43092        30315

 1    43092        30395        30315        30326
 2    30315        30326        43092        30395
 3    43092        30315        30326        30395
 4    30315        30326        30395        43092
 5    30315        30326        30395        43092
```

> **译注**：官方解答中已排序的数位带下划线，纯文本无法呈现下划线。

### 题目 2（b）

```text
      21295        22316        30753        21248        30751

 1    21295        22316        21248        30753        30751
 2    21295        21248        22316        30753        30751
 3    21295        21248        22316        30753        30751
 4    21248        21295        22316        30753        30751
 5    21248        21295        22316        30751        30753
```

### 题目 2（c）

|  | 时间复杂度（最好） | 时间复杂度（最坏） | 稳定性 |
|---|---|---|---|
| LSD 基数排序 | Θ(W(N+R)) | Θ(W(N+R)) | 是 |
| MSD 基数排序 | Θ(N+R) | Θ(W(N+R)) | 是 |

### 题目 2（d）

不能。虽然基数排序关于列表元素数是线性运行，但运行时间还取决于基数 R 的大小和最长「单词」的长度 W（或一个数的位数）。此外，基数排序并不总能用，因为不是所有对象都能拆成数位。而比较排序可以用在任何定义了 compareTo 方法的对象上，而且与快速的 compareTo 配合得很好。

### 题目 3（a）

```java
public class HeightComparator implements Comparator<TA> {
    @Override
    public int compare(TA o1, TA o2) {
        return o1.height - o2.height;
    }
}
```

> **译注**：官方解答直接访问了私有字段 height，此处照录。

### 题目 3（b）

解答：一般来说，对一组元素做快速排序，最差的枢轴是这组元素的最小值和最大值，因为这样分区会非常不均衡。因此列表中最差的枢轴是 Anniyat（最高）和 Aditya（最矮）。另一方面，最好的枢轴是这组元素的中位数。中位身高是 8，所以 Teresa 或 Diego 都是好的枢轴。

### 题目 3（c）

解答：如果我们想在排序后保持取值相同的元素在原集合中的顺序，就该用稳定排序，比如插入排序或归并排序！严格说稳定版的快速排序也存在，但我们一般不用那个版本。

### 题目 3（d）

解答：插入排序：它在已排序或近乎有序的列表上效率最高（比如在完全有序的列表上，它做一遍线性扫描、一次不换就结束；而快速排序、归并排序、堆排序这类算法会不问青红皂白地直接开排、不去检查列表是否已经有序）。把 Vika 和 Wilson 追加到已排好的助教列表末尾，然后从他们俩开始（而不是从列表头开始）跑插入排序，就能让所有人回到有序。最坏情况下要做两遍线性扫描（比如 Vika 和 Wilson 恰是最矮的两个），所以让所有人重新有序的总运行时间是 Θ(N)。

### 题目 4（a）

```java
private static void stableSort(List<String> items, int index) {
    Queue<String>[] buckets = new Queue[26];
    for (int i = 0; i < 26; i++) {
        buckets[i] = new ArrayDeque<>();
    }
    for (String item : items) {
        char c = item.charAt(index);
        int idx = c - (int)('a');
        buckets[idx].add(item);
    }

    int counter = 0;
    for (Queue<String> bucket : buckets) {
        while (!bucket.isEmpty()) {
            items.set(counter, bucket.poll());
            counter++;
        }
    }
}
```

### 题目 4（b）

```java
public static List<String> lsd(List<String> items) {
    int length = items.get(0).length();

    for (int i = length - 1; i >= 0; i--) {
        stableSort(items, i);
    }

    return items;
}
```
