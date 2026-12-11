# 讨论课 2：类、列表、映射、数组与引用

> 本页是 UC Berkeley CS61B 2026 春季官方讨论课 2「Lists, Maps, Arrays, References」工作纸和官方解答的中文翻译，原文是本条目链接里的两份官方 PDF，仅供协会内部非商业学习使用；翻译非官方，仅供参考。代码保持原样，代码中的注释和输出不翻译。

## 题目 1：类的创建

把下面的 Python Planet 类翻译成 Java。注意使用正确的 Java 语法和命名规范（例如方法用 camelCase）。假设 x、y、mass 都是 double。Java 类的示例见 https://tinyurl.com/dog-java。

```python
import math

class Planet:
    def __init__(self, x, y, mass):
        self.x = x
        self.y = y
        self.mass = mass

    def distance_to(self, other):
        return math.sqrt(
            (other.x - self.x)**2 +
            (other.y - self.y)**2)

    @staticmethod
    def total_mass(planets):
        total = 0
        for p in planets:
            total += p.mass
        return total

p1 = Planet(5, 10, 100)
p2 = Planet(1, 2, 200)
p1.distance_to(p2)
Planet.total_mass([p1, p2])
```

## 题目 2：LLM 的合理使用

在编程作业 2 里，你有机会用大语言模型解决 starTriangle 问题。你在之前的编程课上大概也用过 LLM。哪些用法帮你学得更好？哪些用法实际上妨碍了你的学习？看到 LLM 给出的 starTriangle 答案，你觉得有帮助吗？

## 题目 3：列表练习

### （a）common

下面的代码对照给出常见 List 操作的等价 Java 代码。

```java
List<String> lst = new ArrayList<>();
lst.add("zero");
lst.add("one");
lst.set(0, "zed");
System.out.println(lst.get(0));
System.out.println(lst.size());
if (lst.contains("one")) {
    System.out.println("one in lst");
}
for (String elem : lst) {
    System.out.println(elem);
}
```

```python
lst = []
lst.append("zero")
lst.append("one")
lst[0] = "zed"
print(lst[0])
print(len(lst))
if "one" in lst:
    print("one in lst")
for elem in lst:
    print(elem)
```

补全下面的方法：读入两个整数列表，返回一个新列表，包含两个列表的公共元素。不要使用 retainAll 方法。工作纸旁边给出了等价的 Python 实现。

```java
/** Returns a list containing the common items of the two given lists */
public static List<Integer> common(List<Integer> L1, List<Integer> L2) {
```

```python
rlist = []
for x in L1:
    if x in L2 and x not in rlist:
        rlist.append(x)

return rlist
```

### （b）capitalize

补全下面的方法：把给定列表里的所有字符串原地改成大写。注意 "cat".toUpperCase() 返回 "CAT"。工作纸旁边给出了等价的 Python 实现。

```java
/** Capitalizes all strings in the given list in place */
public static void capitalize(List<String> L) {
```

```python
# L is a list of strings
for i in range(len(L)):
    s = L[i]
    L[i] = s.upper()
```

## 题目 4：映射练习

### （a）buildLessThanMap

下面的代码对照给出常见 Map 操作的等价 Java 代码。

```java
Map<String, String> map = new HashMap<>();
map.put("hello", "hi");
map.put("hello", "goodbye");
System.out.println(map.get("hello"));
System.out.println(map.size());
if (map.containsKey("hello")) {
    System.out.println("\"hello\" in map");
}
for (String key : map.keySet()) {
    System.out.println(key);
}
```

```python
d = {}
d["hello"] = "hi"
d["hello"] = "goodbye"
print(d["hello"])
print(len(d))
if "hello" in d:
    print("\"hello\" in d")
for key in d.keys():
    print(key)
```

把下面的 Python 函数翻译成 Java。这个函数读入一个整数列表，返回一个映射：键是列表里的整数，值是原列表中严格小于该键的所有整数构成的列表（不含重复）。不用考虑顺序。

```java
/** Returns a map from each integer x in the list to a list (without duplicates)
 * of all integers in the list that are less than x. */
public static Map<Integer, List<Integer>> buildLessThanMap(List<Integer> L) {
```

```python
def build_less_than_map(L):
    result = {}
    for x in L:
        if x not in result:
            result[x] = []
        for y in L:
            if y < x:
                if y not in result[x]:
                    result[x].append(y)
    return result
```

```python
example:
    L = [4, 1, 3, 3]
    m = build_less_than_map(L)
    m is: {1: [],
            3: [1],
            4: [1, 3]}
```

## 题目 5：正数过滤

补全下面的函数：读入一个整数列表，返回一个新数组，只包含原列表中的正整数。

```java
/** Returns an array containing only the positive integers from the given list */
public static int[] filterPositive(List<Integer> L) {


}
```

## 题目 6：粒子引用

下面的代码会打印什么？

```java
public class Particle {
    public String flavor; public int lifespan;
    public Particle(String f, int l) {
        flavor = f;   lifespan = l;
    }
    public static void boil(Particle p) {
        p.flavor = "steam";
    }
    public static void decrement(int x) {
        x = x - 1;
    }
    public static void action(Map<Integer, Particle> m) {
        m.get(2).flavor = "lava";
        m.get(2).lifespan = 5;
    }
    public static void main() {
        Particle p1 = new Particle("water", -1);
        Particle p2 = new Particle("sand", -1);
        Map<Integer, Particle> m = Map.of(1, p1, 2, p2);
        boil(p1);
        IO.println(p1.flavor);
        decrement(p1.lifespan);
        IO.println(p1.lifespan);
        action(m);
        IO.println(p2.lifespan);
        IO.println(p2.flavor);
    }
}
```

## 解答

### 题目 1：类的创建

```java
import java.util.List;

public class Planet {
    public double x;
    public double y;
    public double mass;

    public Planet(double x, double y, double mass) {
        this.x = x;
        this.y = y;
        this.mass = mass;
    }

    public double distanceTo(Planet other) {
        double dx = this.x - other.x;
        double dy = this.y - other.y;
        return Math.sqrt(dx * dx + dy * dy);
    }

    public static double totalMass(List<Planet> planets) {
        double total = 0;
        for (Planet p : planets) {
            total += p.mass;
        }
        return total;
    }
}

public void main() {
    Planet p1 = new Planet(5, 10, 100);
    Planet p2 = new Planet(1, 2, 200);
    p1.distanceTo(p2);
    Planet.totalMass(List.of(p1, p2));
}
```

> **译注**：官方解答最后一个方法写作 `public void main()`，按意图应为通常的程序入口 `public static void main(String[] args)`。

题目 2 是小组讨论题，官方解答没有给出对应答案。

### 题目 3（a）common

```java
/** Returns a list containing the common items of the two given lists */
public static List<Integer> common(List<Integer> L1, List<Integer> L2) {
    List<Integer> result = new ArrayList<>();
    for (int x : L1) {
        if (L2.contains(x) && !result.contains(x)) {
            result.add(x);
        }
    }
    return result;
}
```

### 题目 3（b）capitalize

```java
/** Capitalizes all strings in the given list in place */
public static void capitalize(List<String> L) {
    for (int i = 0; i < L.size(); i++) {
        String s = L.get(i);
        L.set(i, s.toUpperCase());
    }
}
```

### 题目 4（a）buildLessThanMap

```java
/** Returns a map from each integer x in the list to a list (without duplicates)
 * of all integers in the list that are less than x. */
public static Map<Integer, List<Integer>> buildLessThanMap(List<Integer> L) {
    Map<Integer, List<Integer>> result = new HashMap<>();
    for (int x : L) {
        if (!result.containsKey(x)) {
            result.put(x, new ArrayList<>());
        }
        for (int y : L) {
            if (y < x) {
                List<Integer> list = result.get(x);
                if (!list.contains(y)) {
                    list.add(y);
                }
            }
        }
    }
    return result;
}
```

### 题目 5：filterPositive

```java
/** Returns an array containing only the positive integers from the given list */
public static int[] filterPositive(List<Integer> L) {
    List<Integer> temp = new ArrayList<>();
    for (int x : L) {
        if (x > 0) {
            temp.add(x);
        }
    }
    int[] result = new int[temp.size()];
    for (int i = 0; i < temp.size(); i++) {
        result[i] = temp.get(i);
    }
    return result;
}
```

### 题目 6：粒子引用

打印输出是：1) steam——boil(p1) 通过引用修改了同一个 Particle 对象。2) -1——基本类型按值传递，所以 decrement(p1.lifespan) 不会改变 p1.lifespan。3) 5——action(m) 修改了键 2 处的 Particle，也就是 p2。4) lava——action(m) 修改了键 2 处的 Particle，也就是 p2。
