# Discussion 2: Lists, Maps, Arrays, References

> This page is the original English text of the official CS 61B Spring 2026 Discussion 2 worksheet "Lists, Maps, Arrays, References" and its official solutions (the two PDFs linked from this course item), provided by the HIANA platform for bilingual reading. Code is kept verbatim.

## Problem 1: Class Creation

Translate the following Python Planet class into Java. Make sure to use correct Java syntax and naming conventions (e.g. camelCase for methods). Assume x, y, and mass are doubles. For an example Java class, see https://tinyurl.com/dog-java.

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

## Problem 2: Helpful LLM Use

On HW2, you had a chance to play around with large language models for solving the starTriangle problem. You've probably also used LLMs in prior programming classes. What are some ways that you've used LLMs to help your learning? What are some ays that you've used LLMs that actually hindered your learning? Did you find it helpful to see what an LLM came up with for starTriangle?

## Problem 3: List Exercises

### (a) common

The code reference below shows the equivalent Java code for common List operations.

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

Fill in the method below which takes in two lists of integers and returns a new list containing the common items of the two given lists. Do not use the retainAll method. The equivalent Python implementation is given alongside.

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

### (b) capitalize

Fill in the method below which capitalizes all strings in the given list in place. Note that "cat".toUpperCase() returns "CAT". The equivalent Python implementation is given alongside.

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

## Problem 4: Map Exercises

### (a) buildLessThanMap

The code reference below shows the equivalent Java code for common Map operations.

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

Translate the following Python function into Java. The function takes a list of integers and returns a map where the keys are the integers from the list, and the values are lists containing all integers from the original list that are strictly less than the key (without duplicates). Don't worry about order.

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

## Problem 5: Positive Filter

Fill in the function below, which takes in a list of integers and returns a new array containing only the positive integers from the original list.

```java
/** Returns an array containing only the positive integers from the given list */
public static int[] filterPositive(List<Integer> L) {


}
```

## Problem 6: Particle References

What will the code below print?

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

## Solutions

### Problem 1: Class Creation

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

> **Translator's note**: the official solution writes `public void main()` for the last method; by intent this should be the usual program entry point `public static void main(String[] args)`.

Problem 2 is a group discussion question; the official solutions do not provide an answer for it.

### Problem 3 (a) common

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

### Problem 3 (b) capitalize

```java
/** Capitalizes all strings in the given list in place */
public static void capitalize(List<String> L) {
    for (int i = 0; i < L.size(); i++) {
        String s = L.get(i);
        L.set(i, s.toUpperCase());
    }
}
```

### Problem 4 (a) buildLessThanMap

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

### Problem 5: filterPositive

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

### Problem 6: Particle References

Te printed output is: 1) steam — boil(p1) modifies the same Particle object via its reference. 2) -1 — primitives are passed by value, so decrement(p1.lifespan) does not change p1.lifespan. 3) 5 — action(m) modifies the Particle at key 2, which is p2. 4) lava — action(m) modifies the Particle at key 2, which is p2.
