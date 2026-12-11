# 讨论课 1：Python 复习，欢迎来到 Java

> 本页是 UC Berkeley CS61B 2026 春季官方讨论课 1「Programming Review」工作纸和官方解答的中文翻译，原文是本条目链接里的两份官方 PDF，仅供协会内部非商业学习使用；翻译非官方，仅供参考。代码保持原样，代码中的注释和输出不翻译。

在 61B 里我们要学 Java 编程语言，重点是用数据结构和创建数据结构。先用复习列表和映射（在 Python 里叫字典）来开始这门课。在下面写出要求的 Python 函数。用循环，不要用列表推导式和字典推导式（61B 不会讲它们）。

## 题目 1：evens 与 count_words

### （a）evens

写出函数 `evens`：返回列表的副本，只保留其中的偶数。

```python
def evens(list_of_ints):
    """Returns a copy of the list but keeping only the even numbers."""
    return_list = []
```

### （b）count_words

写出函数 `count_words`：返回从每个单词到它出现次数的映射。

```python
def count_words(list_of_words):
    """Returns a map from each word to its count."""
    counts = {}
```

### （c）观察 Java 代码

下面是这两题的 Java 解答。和小组讨论：这段 Java 代码里有哪些有意思的特性？如果组里有 Java 老手，向他们追问这些「怪地方」，当然也可以问助教。

```java
public static List<Integer> evens(List<Integer> L) {
    List<Integer> list = new ArrayList<>();
    for (int num : L) {
        if (num % 2 == 0) {
            list.add(num);
        }
    }
    return list;
}

 public static Map<String, Integer> countWords(List<String> words) {
     Map<String, Integer> map = new TreeMap<>();
     for (String word : words) {
         if (map.containsKey(word)) {
             map.put(word, map.get(word) + 1);
         } else {
             map.put(word, 1);
         }
     }
     return map;
 }
```

## 题目 2：Dog 类

### （a）用 Python 写 Dog 类

在 Python 里创建一个 `Dog` 类。狗有两个属性：名字和体型。类要有一个 `grow` 方法，把狗的体型加 1。打印一只狗时，应该先打印名字，再跟「the size」，再跟体型，最后跟「 dog」。例如，下面的代码应该打印 `maya the size 1000 dog`。

```python
dogs = [Dog("maya", 1000), Dog("yipster", 5), Dog("scott", 25)]
print(dogs[0])

class Dog():
```

### （b）观察 Java 解答

下面是 Java 解答。和之前一样，和小组讨论你对这段代码的观察。

```java
import java.util.List;

public class Dog {
    public String name;
    public int size;

     public Dog(String n, int s) {
       name = n;
       size = s;
     }

     public void grow() {
         size += 1;
     }

     @Override
     public String toString() {
         return name + " the size " + size + " dog";
     }

     public static void main(String[] args) {
         List<Dog> dogs = List.of(new Dog("maya", 1000),
                               new Dog("yipster", 5),
                               new Dog("scott", 25));
         System.out.println(dogs.get(0));
     }
}
```

## 题目 3：maxMinDiff 与 listOfFollowers

### （a）maxMinDiff

用工作纸前面的示例代码，在下面写一个 Java 函数：返回 `List<Integer>` 中最大项与最小项的差。可以假设列表长度至少为 1。用 `L.get(0)` 取列表 `L` 的第 i 项，用 `L.size()` 取列表长度。也存在两种方法都不用的解法。

```java
public static int maxMinDiff(List<Integer> L) {
```

### （b）listOfFollowers（附加题）

写一个 Java 函数：接收 `List<String>`，返回从每个字符串到「紧跟在它后面的字符串」列表的映射。例如输入列表是 `["I", "love", "java", "but", "I", "love", "python", "more"]` 时，输出应该是：

```json
{
     "I": ["love", "love"],
     "love": ["java", "python"],
     "java": ["but"],
     "but": ["I"],
     "python": ["more"]
}
```

```java
public static Map<String, List<String>> listOfFollowers(List<String> x) {
```

## 解答

### 题目 1（a）evens

```python
def evens(list_of_ints):
    """Returns a copy of the list but keeping only the even numbers."""
    return_list = []

    for x in list_of_ints:
        if x % 2 == 0:
            return_list.append(x)

    return return_list
```

### 题目 1（b）count_words

```python
def count_words(list_of_words):
    """Returns a map from each word to its count."""
    counts = {}

    for word in list_of_words:
        if word not in counts:
            counts[word] = 1
        else:
            counts[word] += 1

    return counts
```

### 题目 2（a）Dog 类

```python
class Dog():
    def __init__(self, name, size):
        self.name = name
        self.size = size

    def grow(self):
        self.size += 1

    def __str__(self):
        return(f"{self.name} the size {self.size} dog")
```

### 题目 3（a）maxMinDiff

官方解答给了两种写法：

```java
public static int maxMinDiff(List<Integer> L) {
    // solution 1:
    return Collections.max(L) - Collections.min(L);
}
```

```java
public static int maxMinDiff(List<Integer> L) {
    // solution 2:
    int minVal = L.get(0);
    int maxVal = L.get(0);
    for (int x : L) {
        if (x < minVal) {
            minVal = x;
        }
        if (x > maxVal) {
            maxVal = x;
        }
    }
    return maxVal - minVal;
}
```

> **译注**：官方解答第 2 种写法里，两个 if 分支原本写的是 `minVal = L;` 和 `maxVal = L;`（把列表赋给了 int 变量，编译不过），这里按解答的意图更正为 `minVal = x;` 和 `maxVal = x;`。

### 题目 3（b）listOfFollowers

```java
public static Map<String, List<String>> listOfFollowers(List<String> x) {
    Map<String, List<String>> result = new TreeMap<>();

    // We loop up to size() - 1 because the very last word
    // has nothing following it.
    for (int i = 0; i < x.size() - 1; i++) {
        String currentWord = x.get(i);
        String nextWord = x.get(i + 1);

        if (!result.containsKey(currentWord)) {
            result.put(currentWord, new ArrayList<>());
        }

        result.get(currentWord).add(nextWord);
    }

    return result;
}
```

> **译注**：官方解答的 PDF 文本里有 Git 合并冲突标记（`<<<<<<< HEAD` 到 `>>>>>>> refs/remotes/origin/main`），是课程组制作解答时的排版残留，这里删去；解答内容以冲突两侧一致的部分为准。
