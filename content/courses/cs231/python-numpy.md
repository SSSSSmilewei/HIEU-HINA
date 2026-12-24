> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自斯坦福 CS231n 官方课程讲义（cs231n.github.io，课程组维护；作者 Andrej Karpathy、Justin Johnson、李飞飞等），由抓取脚本自官方仓库原样获取、未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。网站与讲义 © 斯坦福 CS231n 课程组，MIT 许可；原文见 cs231n.github.io，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。

本教程最初由 [Justin Johnson](http://cs.stanford.edu/people/jcjohns/) 贡献。

本课程的所有作业都将使用 Python 编程语言。
Python 本身是一门出色的通用编程语言，但在几个流行库（numpy、scipy、matplotlib）的帮助下，它会成为一个强大的科学计算环境。

我们预计你们中的许多人已经有一些 Python 和 numpy 的经验；
对于其余的人，本节将作为 Python 编程语言及其用于科学计算的快速速成课程。我们还会介绍 notebook，这是一种非常方便地摆弄 Python 代码的方式。你们中的一些人可能具备其他语言的基础知识，如果是这样，我们还建议参考：
[NumPy for Matlab users](https://numpy.org/doc/stable/user/numpy-for-matlab-users.html)、
[Python for R users](http://www.data-analysis-in-python.org/python_for_r.html) 和/或
[Python for SAS users](https://nbviewer.jupyter.org/github/RandyBetancourt/PythonForSASUsers/tree/master/)。

**目录**

- [Jupyter 和 Colab Notebooks](#jupyter-and-colab-notebooks)
- [Python](#python)
  - [Python 版本](#python-versions)
  - [基本数据类型](#basic-data-types)
  - [容器](#containers)
    - [列表](#lists)
    - [字典](#dictionaries)
    - [集合](#sets)
    - [元组](#tuples)
  - [函数](#functions)
  - [类](#classes)
- [NumPy](#numpy)
  - [数组](#arrays)
  - [数组索引](#array-indexing)
  - [数据类型](#datatypes)
  - [数组运算](#array-math)
  - [广播](#broadcasting)
  - [NumPy 文档](#numpy-documentation)
- [SciPy](#scipy)
  - [图像操作](#image-operations)
  - [MATLAB 文件](#matlab-files)
  - [点之间的距离](#distance-between-points)
- [Matplotlib](#matplotlib)
  - [绘图](#plotting)
  - [子图](#subplots)
  - [图像](#images)

## Jupyter 和 Colab Notebooks

在深入 Python 之前，我们想简要谈谈 *notebooks*。
Jupyter notebook 允许你在 Web 浏览器中*本地*编写并执行
Python 代码。Jupyter notebook
让摆弄代码并逐段执行变得非常容易；因此，它们在科学
计算中被广泛使用。
另一方面，Colab 是 Google 风格的
Jupyter notebook，特别适合机器
学习和数据分析，并且完全在*云端*运行。
Colab 基本上就是增强版的 Jupyter notebook：它免费、无需设置，
预装了许多软件包，易于与全世界分享，
并且可以免费使用 GPU 和 TPU 等硬件加速器（但有一些注意事项）。

**在 Colab 中运行教程（推荐）**。如果你希望完全在 Colab 中运行本教程，请点击本页最顶部的 `Open in Colab` 徽章。

**在 Jupyter Notebook 中运行教程**。如果你希望使用 Jupyter 在本地运行 notebook，请确保你的虚拟环境已正确安装（按照[设置说明](https://cs231n.github.io/setup-instructions/)），激活它，然后运行 `pip install notebook` 来安装 Jupyter notebook。接下来，[打开 notebook](https://raw.githubusercontent.com/cs231n/cs231n.github.io/master/jupyter-notebook-tutorial.ipynb)，并通过右键单击页面并选择 `Save Page As` 将其下载到你选择的目录。然后 `cd` 到该目录并运行 `jupyter notebook`。

<div class='fig figcenter'>
  <img src='https://cs231n.github.io/assets/ipython-tutorial/file-browser.png'>
</div>

这应该会自动在 `http://localhost:8888` 启动 notebook 服务器。
如果一切正常，你应该会看到类似这样的屏幕，显示当前目录中所有
可用的 notebook。点击 `jupyter-notebook-tutorial.ipynb`
并按照 notebook 中的说明操作。否则，你可以继续阅读
下面带有代码片段的教程。

<a name='python'></a>

## Python

Python 是一种高级、动态类型的多范式编程语言。
人们常说 Python 代码几乎就像伪代码，因为它允许你
用很少的代码行表达非常强大的想法，同时非常
易读。例如，下面是经典快速排序
算法在 Python 中的实现：

```python
def quicksort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quicksort(left) + middle + quicksort(right)

print(quicksort([3,6,8,10,1,2,1]))
# Prints "[1, 1, 2, 3, 6, 8, 10]"
```

### Python 版本

截至 2020 年 1 月 1 日，Python 已[正式停止支持](https://www.python.org/doc/sunset-python-2/) `python2`。
**本课程的所有代码都将使用 Python 3.7**。在继续本教程之前，请确保已完成[安装说明](https://cs231n.github.io/setup-instructions/)
并正确安装了 `python3` 虚拟环境。
激活环境后，可以在命令行中运行 `python --version` 来再次确认 Python 版本。

<a name='python-basic'></a>

### 基本数据类型

与大多数语言一样，Python 有许多基本类型，包括整数、
浮点数、布尔值和字符串。这些数据类型的行为方式与其他编程语言中
熟悉的方式一致。

**数字：** 整数和浮点数的行为与你在其他语言中预期的一样：

```python
x = 3
print(type(x)) # Prints "<class 'int'>"
print(x)       # Prints "3"
print(x + 1)   # Addition; prints "4"
print(x - 1)   # Subtraction; prints "2"
print(x * 2)   # Multiplication; prints "6"
print(x ** 2)  # Exponentiation; prints "9"
x += 1
print(x)  # Prints "4"
x *= 2
print(x)  # Prints "8"
y = 2.5
print(type(y)) # Prints "<class 'float'>"
print(y, y + 1, y * 2, y ** 2) # Prints "2.5 3.5 5.0 6.25"
```

请注意，与许多语言不同，Python 没有一元自增（`x++`）
或自减（`x--`）运算符。

Python 还内置了复数类型；
你可以在[文档中](https://docs.python.org/3.5/library/stdtypes.html#numeric-types-int-float-complex)找到所有详细信息。

**布尔值：** Python 实现了布尔逻辑的所有常用运算符，
但使用英文单词而不是符号（`&&`、`||` 等）：

```python
t = True
f = False
print(type(t)) # Prints "<class 'bool'>"
print(t and f) # Logical AND; prints "False"
print(t or f)  # Logical OR; prints "True"
print(not t)   # Logical NOT; prints "False"
print(t != f)  # Logical XOR; prints "True"
```

**字符串：** Python 对字符串有很好的支持：

```python
hello = 'hello'    # String literals can use single quotes
world = "world"    # or double quotes; it does not matter.
print(hello)       # Prints "hello"
print(len(hello))  # String length; prints "5"
hw = hello + ' ' + world  # String concatenation
print(hw)  # prints "hello world"
hw12 = '%s %s %d' % (hello, world, 12)  # sprintf style string formatting
print(hw12)  # prints "hello world 12"
```

字符串对象有许多有用的方法；例如：

```python
s = "hello"
print(s.capitalize())  # Capitalize a string; prints "Hello"
print(s.upper())       # Convert a string to uppercase; prints "HELLO"
print(s.rjust(7))      # Right-justify a string, padding with spaces; prints "  hello"
print(s.center(7))     # Center a string, padding with spaces; prints " hello "
print(s.replace('l', '(ell)'))  # Replace all instances of one substring with another;
                                # prints "he(ell)(ell)o"
print('  world '.strip())  # Strip leading and trailing whitespace; prints "world"
```

你可以在[文档](https://docs.python.org/3.5/library/stdtypes.html#string-methods)中找到所有字符串方法的列表。

<a name='python-containers'></a>

### 容器

Python 包含几种内置容器类型：列表、字典、集合和元组。

<a name='python-lists'></a>

#### 列表

列表相当于 Python 中的数组，但可以调整大小，
并且可以包含不同类型的元素：

```python
xs = [3, 1, 2]    # Create a list
print(xs, xs[2])  # Prints "[3, 1, 2] 2"
print(xs[-1])     # Negative indices count from the end of the list; prints "2"
xs[2] = 'foo'     # Lists can contain elements of different types
print(xs)         # Prints "[3, 1, 'foo']"
xs.append('bar')  # Add a new element to the end of the list
print(xs)         # Prints "[3, 1, 'foo', 'bar']"
x = xs.pop()      # Remove and return the last element of the list
print(x, xs)      # Prints "bar [3, 1, 'foo']"
```

一如既往，你可以在
[文档](https://docs.python.org/3.5/tutorial/datastructures.html#more-on-lists) 中找到关于列表的所有繁琐细节。

**切片：**
除了逐个访问列表元素之外，Python 还提供了
访问子列表的简洁语法；这被称为*切片*：

```python
nums = list(range(5))     # range is a built-in function that creates a list of integers
print(nums)               # Prints "[0, 1, 2, 3, 4]"
print(nums[2:4])          # Get a slice from index 2 to 4 (exclusive); prints "[2, 3]"
print(nums[2:])           # Get a slice from index 2 to the end; prints "[2, 3, 4]"
print(nums[:2])           # Get a slice from the start to index 2 (exclusive); prints "[0, 1]"
print(nums[:])            # Get a slice of the whole list; prints "[0, 1, 2, 3, 4]"
print(nums[:-1])          # Slice indices can be negative; prints "[0, 1, 2, 3]"
nums[2:4] = [8, 9]        # Assign a new sublist to a slice
print(nums)               # Prints "[0, 1, 8, 9, 4]"
```

我们将在 numpy 数组的上下文中再次看到切片。

**循环：** 你可以像这样遍历列表中的元素：

```python
animals = ['cat', 'dog', 'monkey']
for animal in animals:
    print(animal)
# Prints "cat", "dog", "monkey", each on its own line.
```

如果你想在循环体内部访问每个元素的索引，
请使用内置的 `enumerate` 函数：

```python
animals = ['cat', 'dog', 'monkey']
for idx, animal in enumerate(animals):
    print('#%d: %s' % (idx + 1, animal))
# Prints "#1: cat", "#2: dog", "#3: monkey", each on its own line
```

**列表推导式：**
编程时，我们经常希望将一种类型的数据转换为另一种类型。
作为一个简单的例子，考虑以下计算平方数的代码：

```python
nums = [0, 1, 2, 3, 4]
squares = []
for x in nums:
    squares.append(x ** 2)
print(squares)   # Prints [0, 1, 4, 9, 16]
```

你可以使用**列表推导式**让这段代码更简洁：

```python
nums = [0, 1, 2, 3, 4]
squares = [x ** 2 for x in nums]
print(squares)   # Prints [0, 1, 4, 9, 16]
```

列表推导式也可以包含条件：

```python
nums = [0, 1, 2, 3, 4]
even_squares = [x ** 2 for x in nums if x % 2 == 0]
print(even_squares)  # Prints "[0, 4, 16]"
```

<a name='python-dicts'></a>

#### 字典

字典存储（键，值）对，类似于 Java 中的 `Map` 或
Javascript 中的对象。你可以像这样使用它：

```python
d = {'cat': 'cute', 'dog': 'furry'}  # Create a new dictionary with some data
print(d['cat'])       # Get an entry from a dictionary; prints "cute"
print('cat' in d)     # Check if a dictionary has a given key; prints "True"
d['fish'] = 'wet'     # Set an entry in a dictionary
print(d['fish'])      # Prints "wet"
# print(d['monkey'])  # KeyError: 'monkey' not a key of d
print(d.get('monkey', 'N/A'))  # Get an element with a default; prints "N/A"
print(d.get('fish', 'N/A'))    # Get an element with a default; prints "wet"
del d['fish']         # Remove an element from a dictionary
print(d.get('fish', 'N/A')) # "fish" is no longer a key; prints "N/A"
```

关于字典你需要了解的一切都可以
[在文档中](https://docs.python.org/3.5/library/stdtypes.html#dict)找到。

**循环：** 遍历字典中的键很容易：

```python
d = {'person': 2, 'cat': 4, 'spider': 8}
for animal in d:
    legs = d[animal]
    print('A %s has %d legs' % (animal, legs))
# Prints "A person has 2 legs", "A cat has 4 legs", "A spider has 8 legs"
```

如果你想访问键及其对应的值，请使用 `items` 方法：

```python
d = {'person': 2, 'cat': 4, 'spider': 8}
for animal, legs in d.items():
    print('A %s has %d legs' % (animal, legs))
# Prints "A person has 2 legs", "A cat has 4 legs", "A spider has 8 legs"
```

**字典推导式：**
它们与列表推导式类似，但允许你轻松地构造
字典。例如：

```python
nums = [0, 1, 2, 3, 4]
even_num_to_square = {x: x ** 2 for x in nums if x % 2 == 0}
print(even_num_to_square)  # Prints "{0: 0, 2: 4, 4: 16}"
```

<a name='python-sets'></a>

#### 集合

集合是互不相同元素的无序集合。作为一个简单示例，考虑
以下内容：

```python
animals = {'cat', 'dog'}
print('cat' in animals)   # Check if an element is in a set; prints "True"
print('fish' in animals)  # prints "False"
animals.add('fish')       # Add an element to a set
print('fish' in animals)  # Prints "True"
print(len(animals))       # Number of elements in a set; prints "3"
animals.add('cat')        # Adding an element that is already in the set does nothing
print(len(animals))       # Prints "3"
animals.remove('cat')     # Remove an element from a set
print(len(animals))       # Prints "2"
```

和往常一样，关于集合你想知道的一切都可以在
[文档](https://docs.python.org/3.5/library/stdtypes.html#set)中找到。

**循环：**
遍历集合的语法与遍历列表相同；
然而，由于集合是无序的，你无法对
访问集合元素的顺序做出假设：

```python
animals = {'cat', 'dog', 'fish'}
for idx, animal in enumerate(animals):
    print('#%d: %s' % (idx + 1, animal))
# Prints "#1: fish", "#2: dog", "#3: cat"
```

**集合推导式：**
与列表和字典一样，我们可以使用集合推导式轻松构造集合：

```python
from math import sqrt
nums = {int(sqrt(x)) for x in range(30)}
print(nums)  # Prints "{0, 1, 2, 3, 4, 5}"
```

<a name='python-tuples'></a>

#### 元组

元组是一个（不可变的）有序值列表。
元组在许多方面与列表相似；最重要的区别之一是，元组可以用作字典的键和集合的元素，而列表不能。
下面是一个简单的例子：

```python
d = {(x, x + 1): x for x in range(10)}  # Create a dictionary with tuple keys
t = (5, 6)        # Create a tuple
print(type(t))    # Prints "<class 'tuple'>"
print(d[t])       # Prints "5"
print(d[(1, 2)])  # Prints "1"
```

[文档](https://docs.python.org/3.5/tutorial/datastructures.html#tuples-and-sequences) 中有更多关于元组的信息。

<a name='python-functions'></a>

### 函数

Python 函数使用 `def` 关键字定义。例如：

```python
def sign(x):
    if x > 0:
        return 'positive'
    elif x < 0:
        return 'negative'
    else:
        return 'zero'

for x in [-1, 0, 1]:
    print(sign(x))
# Prints "negative", "zero", "positive"
```

我们经常会定义接受可选关键字参数的函数，像这样：

```python
def hello(name, loud=False):
    if loud:
        print('HELLO, %s!' % name.upper())
    else:
        print('Hello, %s' % name)

hello('Bob') # Prints "Hello, Bob"
hello('Fred', loud=True)  # Prints "HELLO, FRED!"
```

关于 Python 函数还有更多信息
[在文档中](https://docs.python.org/3.5/tutorial/controlflow.html#defining-functions)。

<a name='python-classes'></a>

### 类

在 Python 中定义类的语法很直接：

```python
class Greeter(object):

    # Constructor
    def __init__(self, name):
        self.name = name  # Create an instance variable

    # Instance method
    def greet(self, loud=False):
        if loud:
            print('HELLO, %s!' % self.name.upper())
        else:
            print('Hello, %s' % self.name)

g = Greeter('Fred')  # Construct an instance of the Greeter class
g.greet()            # Call an instance method; prints "Hello, Fred"
g.greet(loud=True)   # Call an instance method; prints "HELLO, FRED!"
```

你可以阅读更多关于 Python 类的信息
[在文档中](https://docs.python.org/3.5/tutorial/classes.html)。

<a name='numpy'></a>

## Numpy

[Numpy](http://www.numpy.org/) 是 Python 中科学计算的核心库。
它提供了一个高性能的多维数组对象，以及用于处理这些
数组的工具。如果你已经熟悉 MATLAB，你可能会发现
[这个教程很有用](https://docs.scipy.org/doc/numpy/user/numpy-for-matlab-users.html)，有助于开始使用 Numpy。

<a name='numpy-arrays'></a>

### 数组

numpy 数组是一个值的网格，所有值类型相同，并通过一个由
非负整数组成的元组进行索引。维度的数量是数组的*秩*；数组的*形状*
是一个整数元组，给出数组沿每个维度的大小。

我们可以从嵌套的 Python 列表初始化 numpy 数组，
并使用方括号访问元素：

```python
import numpy as np

a = np.array([1, 2, 3])   # Create a rank 1 array
print(type(a))            # Prints "<class 'numpy.ndarray'>"
print(a.shape)            # Prints "(3,)"
print(a[0], a[1], a[2])   # Prints "1 2 3"
a[0] = 5                  # Change an element of the array
print(a)                  # Prints "[5, 2, 3]"

b = np.array([[1,2,3],[4,5,6]])    # Create a rank 2 array
print(b.shape)                     # Prints "(2, 3)"
print(b[0, 0], b[0, 1], b[1, 0])   # Prints "1 2 4"
```

NumPy 还提供了许多创建数组的函数：

```python
import numpy as np

a = np.zeros((2,2))   # Create an array of all zeros
print(a)              # Prints "[[ 0.  0.]
                      #          [ 0.  0.]]"

b = np.ones((1,2))    # Create an array of all ones
print(b)              # Prints "[[ 1.  1.]]"

c = np.full((2,2), 7)  # Create a constant array
print(c)               # Prints "[[ 7.  7.]
                       #          [ 7.  7.]]"

d = np.eye(2)         # Create a 2x2 identity matrix
print(d)              # Prints "[[ 1.  0.]
                      #          [ 0.  1.]]"

e = np.random.random((2,2))  # Create an array filled with random values
print(e)                     # Might print "[[ 0.91940167  0.08143941]
                             #               [ 0.68744134  0.87236687]]"
```

你可以
[在文档中](http://docs.scipy.org/doc/numpy/user/basics.creation.html#arrays-creation)了解其他创建数组的方法。

<a name='numpy-array-indexing'></a>

### 数组索引

NumPy 提供了几种对数组进行索引的方法。

**切片：**
与 Python 列表类似，NumPy 数组也可以切片。
由于数组可能是多维的，你必须为数组的每个维度
指定切片：

```python
import numpy as np

# Create the following rank 2 array with shape (3, 4)
# [[ 1  2  3  4]
#  [ 5  6  7  8]
#  [ 9 10 11 12]]
a = np.array([[1,2,3,4], [5,6,7,8], [9,10,11,12]])

# Use slicing to pull out the subarray consisting of the first 2 rows
# and columns 1 and 2; b is the following array of shape (2, 2):
# [[2 3]
#  [6 7]]
b = a[:2, 1:3]

# A slice of an array is a view into the same data, so modifying it
# will modify the original array.
print(a[0, 1])   # Prints "2"
b[0, 0] = 77     # b[0, 0] is the same piece of data as a[0, 1]
print(a[0, 1])   # Prints "77"
```

你也可以将整数索引与切片索引混合使用。
然而，这样做会得到一个比原数组秩更低的数组。
请注意，这与 MATLAB 处理数组切片的方式有很大不同：

```python
import numpy as np

# Create the following rank 2 array with shape (3, 4)
# [[ 1  2  3  4]
#  [ 5  6  7  8]
#  [ 9 10 11 12]]
a = np.array([[1,2,3,4], [5,6,7,8], [9,10,11,12]])

# Two ways of accessing the data in the middle row of the array.
# Mixing integer indexing with slices yields an array of lower rank,
# while using only slices yields an array of the same rank as the
# original array:
row_r1 = a[1, :]    # Rank 1 view of the second row of a
row_r2 = a[1:2, :]  # Rank 2 view of the second row of a
print(row_r1, row_r1.shape)  # Prints "[5 6 7 8] (4,)"
print(row_r2, row_r2.shape)  # Prints "[[5 6 7 8]] (1, 4)"

# We can make the same distinction when accessing columns of an array:
col_r1 = a[:, 1]
col_r2 = a[:, 1:2]
print(col_r1, col_r1.shape)  # Prints "[ 2  6 10] (3,)"
print(col_r2, col_r2.shape)  # Prints "[[ 2]
                             #          [ 6]
                             #          [10]] (3, 1)"
```

**整数数组索引：**
当你使用切片对 NumPy 数组进行索引时，得到的数组视图
始终是原数组的一个子数组。相比之下，整数数组
索引允许你使用另一个数组中的数据构造任意数组。
下面是一个例子：

```python
import numpy as np

a = np.array([[1,2], [3, 4], [5, 6]])

# An example of integer array indexing.
# The returned array will have shape (3,) and
print(a[[0, 1, 2], [0, 1, 0]])  # Prints "[1 4 5]"

# The above example of integer array indexing is equivalent to this:
print(np.array([a[0, 0], a[1, 1], a[2, 0]]))  # Prints "[1 4 5]"

# When using integer array indexing, you can reuse the same
# element from the source array:
print(a[[0, 0], [1, 1]])  # Prints "[2 2]"

# Equivalent to the previous integer array indexing example
print(np.array([a[0, 1], a[0, 1]]))  # Prints "[2 2]"
```

整数数组索引的一个有用技巧是选择或修改矩阵每一行中的一个元素：

```python
import numpy as np

# Create a new array from which we will select elements
a = np.array([[1,2,3], [4,5,6], [7,8,9], [10, 11, 12]])

print(a)  # prints "array([[ 1,  2,  3],
          #                [ 4,  5,  6],
          #                [ 7,  8,  9],
          #                [10, 11, 12]])"

# Create an array of indices
b = np.array([0, 2, 0, 1])

# Select one element from each row of a using the indices in b
print(a[np.arange(4), b])  # Prints "[ 1  6  7 11]"

# Mutate one element from each row of a using the indices in b
a[np.arange(4), b] += 10

print(a)  # prints "array([[11,  2,  3],
          #                [ 4,  5, 16],
          #                [17,  8,  9],
          #                [10, 21, 12]])
```

**布尔数组索引：**
布尔数组索引让你可以挑选出数组中的任意元素。
这种索引方式经常用于选择数组中满足某个条件的元素。
下面是一个例子：

```python
import numpy as np

a = np.array([[1,2], [3, 4], [5, 6]])

bool_idx = (a > 2)   # Find the elements of a that are bigger than 2;
                     # this returns a numpy array of Booleans of the same
                     # shape as a, where each slot of bool_idx tells
                     # whether that element of a is > 2.

print(bool_idx)      # Prints "[[False False]
                     #          [ True  True]
                     #          [ True  True]]"

# We use boolean array indexing to construct a rank 1 array
# consisting of the elements of a corresponding to the True values
# of bool_idx
print(a[bool_idx])  # Prints "[3 4 5 6]"

# We can do all of the above in a single concise statement:
print(a[a > 2])     # Prints "[3 4 5 6]"
```

为简洁起见，我们省略了关于 numpy 数组索引的许多细节；
如果你想了解更多，应该
[阅读文档](http://docs.scipy.org/doc/numpy/reference/arrays.indexing.html)。

<a name='numpy-datatypes'></a>

### 数据类型

每个 numpy 数组都是一个由相同类型元素组成的网格。
Numpy 提供了大量数值数据类型，可用于构造数组。
创建数组时，Numpy 会尝试猜测数据类型，但构造
数组的函数通常还包含一个可选参数，用于显式指定数据类型。
下面是一个示例：

```python
import numpy as np

x = np.array([1, 2])   # Let numpy choose the datatype
print(x.dtype)         # Prints "int64"

x = np.array([1.0, 2.0])   # Let numpy choose the datatype
print(x.dtype)             # Prints "float64"

x = np.array([1, 2], dtype=np.int64)   # Force a particular datatype
print(x.dtype)                         # Prints "int64"
```

你可以
[在文档中](http://docs.scipy.org/doc/numpy/reference/arrays.dtypes.html)阅读关于 numpy 数据类型的全部内容。

<a name='numpy-math'></a>

### 数组数学

基本数学函数在数组上逐元素运算，并且既可作为运算符重载使用，也可作为 numpy 模块中的函数使用：

```python
import numpy as np

x = np.array([[1,2],[3,4]], dtype=np.float64)
y = np.array([[5,6],[7,8]], dtype=np.float64)

# Elementwise sum; both produce the array
# [[ 6.0  8.0]
#  [10.0 12.0]]
print(x + y)
print(np.add(x, y))

# Elementwise difference; both produce the array
# [[-4.0 -4.0]
#  [-4.0 -4.0]]
print(x - y)
print(np.subtract(x, y))

# Elementwise product; both produce the array
# [[ 5.0 12.0]
#  [21.0 32.0]]
print(x * y)
print(np.multiply(x, y))

# Elementwise division; both produce the array
# [[ 0.2         0.33333333]
#  [ 0.42857143  0.5       ]]
print(x / y)
print(np.divide(x, y))

# Elementwise square root; produces the array
# [[ 1.          1.41421356]
#  [ 1.73205081  2.        ]]
print(np.sqrt(x))
```

注意，与 MATLAB 不同，`*` 是逐元素乘法，而不是矩阵
乘法。我们改用 `dot` 函数来计算向量的内积、
将向量与矩阵相乘，以及
矩阵相乘。`dot` 既可作为 numpy
模块中的函数使用，也可作为数组对象的实例方法使用：

```python
import numpy as np

x = np.array([[1,2],[3,4]])
y = np.array([[5,6],[7,8]])

v = np.array([9,10])
w = np.array([11, 12])

# Inner product of vectors; both produce 219
print(v.dot(w))
print(np.dot(v, w))

# Matrix / vector product; both produce the rank 1 array [29 67]
print(x.dot(v))
print(np.dot(x, v))

# Matrix / matrix product; both produce the rank 2 array
# [[19 22]
#  [43 50]]
print(x.dot(y))
print(np.dot(x, y))
```

NumPy 提供了许多用于在数组上执行计算的有用函数；其中最有用的函数之一是 `sum`：

```python
import numpy as np

x = np.array([[1,2],[3,4]])

print(np.sum(x))  # Compute sum of all elements; prints "10"
print(np.sum(x, axis=0))  # Compute sum of each column; prints "[4 6]"
print(np.sum(x, axis=1))  # Compute sum of each row; prints "[3 7]"
```

你可以在[文档中](http://docs.scipy.org/doc/numpy/reference/routines.math.html)找到 numpy 提供的数学函数的完整列表。

除了使用数组计算数学函数之外，我们还经常
需要对数组中的数据进行重塑或以其他方式操作。这类操作最简单的例子
是转置矩阵；要转置矩阵，
只需使用数组对象的 `T` 属性：

```python
import numpy as np

x = np.array([[1,2], [3,4]])
print(x)    # Prints "[[1 2]
            #          [3 4]]"
print(x.T)  # Prints "[[1 3]
            #          [2 4]]"

# Note that taking the transpose of a rank 1 array does nothing:
v = np.array([1,2,3])
print(v)    # Prints "[1 2 3]"
print(v.T)  # Prints "[1 2 3]"
```

Numpy 提供了更多用于操作数组的函数；你可以在
[文档中](http://docs.scipy.org/doc/numpy/reference/routines.array-manipulation.html) 查看完整列表。

<a name='numpy-broadcasting'></a>

### 广播

广播是一种强大的机制，它允许 numpy 在执行算术运算时处理不同
形状的数组。我们经常有一个较小的数组和一个
较大的数组，并且希望多次使用较小的数组来对较大的数组
执行某些操作。

例如，假设我们想将一个常量向量加到矩阵的每一
行。我们可以这样做：

```python
import numpy as np

# We will add the vector v to each row of the matrix x,
# storing the result in the matrix y
x = np.array([[1,2,3], [4,5,6], [7,8,9], [10, 11, 12]])
v = np.array([1, 0, 1])
y = np.empty_like(x)   # Create an empty matrix with the same shape as x

# Add the vector v to each row of the matrix x with an explicit loop
for i in range(4):
    y[i, :] = x[i, :] + v

# Now y is the following
# [[ 2  2  4]
#  [ 5  5  7]
#  [ 8  8 10]
#  [11 11 13]]
print(y)
```

这样做可行；然而当矩阵 `x` 非常大时，在 Python 中计算显式循环可能会很慢。注意，将向量 `v` 加到矩阵 `x` 的每一行，等价于通过将 `v` 的多个副本垂直堆叠形成矩阵 `vv`，然后对 `x` 和 `vv` 进行逐元素求和。我们可以像这样实现这种方法：

```python
import numpy as np

# We will add the vector v to each row of the matrix x,
# storing the result in the matrix y
x = np.array([[1,2,3], [4,5,6], [7,8,9], [10, 11, 12]])
v = np.array([1, 0, 1])
vv = np.tile(v, (4, 1))   # Stack 4 copies of v on top of each other
print(vv)                 # Prints "[[1 0 1]
                          #          [1 0 1]
                          #          [1 0 1]
                          #          [1 0 1]]"
y = x + vv  # Add x and vv elementwise
print(y)  # Prints "[[ 2  2  4
          #          [ 5  5  7]
          #          [ 8  8 10]
          #          [11 11 13]]"
```

NumPy 广播允许我们在不实际创建 `v` 的多个副本的情况下执行此计算。考虑这个使用广播的版本：

```python
import numpy as np

# We will add the vector v to each row of the matrix x,
# storing the result in the matrix y
x = np.array([[1,2,3], [4,5,6], [7,8,9], [10, 11, 12]])
v = np.array([1, 0, 1])
y = x + v  # Add v to each row of x using broadcasting
print(y)  # Prints "[[ 2  2  4]
          #          [ 5  5  7]
          #          [ 8  8 10]
          #          [11 11 13]]"
```

由于广播，即使 `x` 的形状为 `(4, 3)` 且 `v` 的形状为 `(3,)`，代码行 `y = x + v` 仍然有效；这一行的工作方式就好像 `v` 实际上具有形状 `(4, 3)`，其中每一行都是 `v` 的副本，并且求和是逐元素执行的。

将两个数组进行广播遵循以下规则：

1. 如果数组的秩不同，则在较低秩数组的形状前面补 1，直到两个形状具有相同的长度。
2. 如果两个数组在某个维度上具有相同的大小，或者其中一个数组在该维度上的大小为 1，则称这两个数组在该维度上是*兼容的*。
3. 如果两个数组在所有维度上都兼容，则它们可以一起广播。
4. 广播之后，每个数组的行为就好像它的形状等于两个输入数组形状的逐元素最大值。
5. 在任何维度上，如果一个数组的大小为 1 而另一个数组的大小大于 1，则第一个数组的行为就好像它沿该维度被复制了一样

如果这个解释难以理解，可以尝试阅读[文档中的解释](http://docs.scipy.org/doc/numpy/user/basics.broadcasting.html)或[这个解释](https://scipy.github.io/old-wiki/pages/EricsBroadcastingDoc)。

支持广播的函数被称为*通用函数*。你可以在[文档中](http://docs.scipy.org/doc/numpy/reference/ufuncs.html#available-ufuncs)找到所有通用函数的列表。

以下是广播的一些应用：

```python
import numpy as np

# Compute outer product of vectors
v = np.array([1,2,3])  # v has shape (3,)
w = np.array([4,5])    # w has shape (2,)
# To compute an outer product, we first reshape v to be a column
# vector of shape (3, 1); we can then broadcast it against w to yield
# an output of shape (3, 2), which is the outer product of v and w:
# [[ 4  5]
#  [ 8 10]
#  [12 15]]
print(np.reshape(v, (3, 1)) * w)

# Add a vector to each row of a matrix
x = np.array([[1,2,3], [4,5,6]])
# x has shape (2, 3) and v has shape (3,) so they broadcast to (2, 3),
# giving the following matrix:
# [[2 4 6]
#  [5 7 9]]
print(x + v)

# Add a vector to each column of a matrix
# x has shape (2, 3) and w has shape (2,).
# If we transpose x then it has shape (3, 2) and can be broadcast
# against w to yield a result of shape (3, 2); transposing this result
# yields the final result of shape (2, 3) which is the matrix x with
# the vector w added to each column. Gives the following matrix:
# [[ 5  6  7]
#  [ 9 10 11]]
print((x.T + w).T)
# Another solution is to reshape w to be a column vector of shape (2, 1);
# we can then broadcast it directly against x to produce the same
# output.
print(x + np.reshape(w, (2, 1)))

# Multiply a matrix by a constant:
# x has shape (2, 3). Numpy treats scalars as arrays of shape ();
# these can be broadcast together to shape (2, 3), producing the
# following array:
# [[ 2  4  6]
#  [ 8 10 12]]
print(x * 2)
```

广播通常能让你的代码更简洁、运行更快，因此你应尽可能使用它。

### NumPy 文档

这份简要概述涉及了关于 numpy 你需要了解的许多重要内容，但远不完整。请查阅 [numpy 参考文档](http://docs.scipy.org/doc/numpy/reference/)以了解更多关于 numpy 的内容。

<a name='scipy'></a>

## SciPy

NumPy 提供了高性能的多维数组以及用于计算和操作这些数组的基本工具。[SciPy](http://docs.scipy.org/doc/scipy/reference/) 在此基础上构建，并提供了大量可作用于 NumPy 数组的函数，这些函数对不同类型的科学和工程应用很有用。

熟悉 SciPy 的最佳方式是[浏览文档](http://docs.scipy.org/doc/scipy/reference/index.html)。我们将重点介绍 SciPy 中一些你可能会觉得对本课程有用的部分。

<a name='scipy-image'></a>

### 图像操作

SciPy 提供了一些处理图像的基本函数。例如，它具有将图像从磁盘读入 NumPy 数组、将 NumPy 数组作为图像写入磁盘以及调整图像大小的函数。下面是一个展示这些函数的简单示例：

```python
from scipy.misc import imread, imsave, imresize

# Read an JPEG image into a numpy array
img = imread('assets/cat.jpg')
print(img.dtype, img.shape)  # Prints "uint8 (400, 248, 3)"

# We can tint the image by scaling each of the color channels
# by a different scalar constant. The image has shape (400, 248, 3);
# we multiply it by the array [1, 0.95, 0.9] of shape (3,);
# numpy broadcasting means that this leaves the red channel unchanged,
# and multiplies the green and blue channels by 0.95 and 0.9
# respectively.
img_tinted = img * [1, 0.95, 0.9]

# Resize the tinted image to be 300 by 300 pixels.
img_tinted = imresize(img_tinted, (300, 300))

# Write the tinted image back to disk
imsave('assets/cat_tinted.jpg', img_tinted)
```

<div class='fig figcenter fighighlight'>
  <img src='https://cs231n.github.io/assets/cat.jpg'>
  <img src='https://cs231n.github.io/assets/cat_tinted.jpg'>
  <div class='figcaption'>
    左：原始图像。
    右：着色并调整大小后的图像。
  </div>
</div>

<a name='scipy-matlab'></a>

### MATLAB 文件

函数 `scipy.io.loadmat` 和 `scipy.io.savemat` 允许你读取和
写入 MATLAB 文件。你可以
[在文档中](http://docs.scipy.org/doc/scipy/reference/io.html) 了解它们。

<a name='scipy-dist'></a>

### 点之间的距离

SciPy 定义了一些用于计算点集之间距离的有用函数。

函数 `scipy.spatial.distance.pdist` 计算给定集合中所有
点对之间的距离：

```python
import numpy as np
from scipy.spatial.distance import pdist, squareform

# Create the following array where each row is a point in 2D space:
# [[0 1]
#  [1 0]
#  [2 0]]
x = np.array([[0, 1], [1, 0], [2, 0]])
print(x)

# Compute the Euclidean distance between all rows of x.
# d[i, j] is the Euclidean distance between x[i, :] and x[j, :],
# and d is the following array:
# [[ 0.          1.41421356  2.23606798]
#  [ 1.41421356  0.          1.        ]
#  [ 2.23606798  1.          0.        ]]
d = squareform(pdist(x, 'euclidean'))
print(d)
```

你可以
[在文档中](http://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.pdist.html) 阅读关于此函数的全部细节。

一个类似的函数（`scipy.spatial.distance.cdist`）计算两组点之间所有点对的距离；
你可以[在文档中](http://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.cdist.html)了解它。

<a name='matplotlib'></a>

## Matplotlib

[Matplotlib](http://matplotlib.org/) 是一个绘图库。
本节简要介绍 `matplotlib.pyplot` 模块，
它提供了与 MATLAB 类似的绘图系统。

<a name='matplotlib-plotting'></a>

### 绘图

matplotlib 中最重要的函数是 `plot`，
它允许你绘制二维数据。下面是一个简单的例子：

```python
import numpy as np
import matplotlib.pyplot as plt

# Compute the x and y coordinates for points on a sine curve
x = np.arange(0, 3 * np.pi, 0.1)
y = np.sin(x)

# Plot the points using matplotlib
plt.plot(x, y)
plt.show()  # You must call plt.show() to make graphics appear.
```

运行这段代码会生成以下图表：

<div class='fig figcenter fighighlight'>
  <img src='https://cs231n.github.io/assets/sine.png'>
</div>

只需稍微多做一些工作，我们就能轻松地一次绘制多条线，
并添加标题、图例和坐标轴标签：

```python
import numpy as np
import matplotlib.pyplot as plt

# Compute the x and y coordinates for points on sine and cosine curves
x = np.arange(0, 3 * np.pi, 0.1)
y_sin = np.sin(x)
y_cos = np.cos(x)

# Plot the points using matplotlib
plt.plot(x, y_sin)
plt.plot(x, y_cos)
plt.xlabel('x axis label')
plt.ylabel('y axis label')
plt.title('Sine and Cosine')
plt.legend(['Sine', 'Cosine'])
plt.show()
```

<div class='fig figcenter fighighlight'>
  <img src='https://cs231n.github.io/assets/sine_cosine.png'>
</div>

你可以阅读更多关于 `plot` 函数的内容
[在文档中](http://matplotlib.org/api/pyplot_api.html#matplotlib.pyplot.plot)。

<a name='matplotlib-subplots'></a>

### 子图

你可以使用 `subplot` 函数在同一张图中绘制不同的内容。
下面是一个示例：

```python
import numpy as np
import matplotlib.pyplot as plt

# Compute the x and y coordinates for points on sine and cosine curves
x = np.arange(0, 3 * np.pi, 0.1)
y_sin = np.sin(x)
y_cos = np.cos(x)

# Set up a subplot grid that has height 2 and width 1,
# and set the first such subplot as active.
plt.subplot(2, 1, 1)

# Make the first plot
plt.plot(x, y_sin)
plt.title('Sine')

# Set the second subplot as active, and make the second plot.
plt.subplot(2, 1, 2)
plt.plot(x, y_cos)
plt.title('Cosine')

# Show the figure.
plt.show()
```

<div class='fig figcenter fighighlight'>
  <img src='https://cs231n.github.io/assets/sine_cosine_subplot.png'>
</div>

你可以阅读更多关于 `subplot` 函数的内容
[在文档中](http://matplotlib.org/api/pyplot_api.html#matplotlib.pyplot.subplot)。

<a name='matplotlib-images'></a>

### 图像

你可以使用 `imshow` 函数来显示图像。下面是一个示例：

```python
import numpy as np
from scipy.misc import imread, imresize
import matplotlib.pyplot as plt

img = imread('assets/cat.jpg')
img_tinted = img * [1, 0.95, 0.9]

# Show the original image
plt.subplot(1, 2, 1)
plt.imshow(img)

# Show the tinted image
plt.subplot(1, 2, 2)

# A slight gotcha with imshow is that it might give strange results
# if presented with data that is not uint8. To work around this, we
# explicitly cast the image to uint8 before displaying it.
plt.imshow(np.uint8(img_tinted))
plt.show()
```

<div class='fig figcenter fighighlight'>
  <img src='https://cs231n.github.io/assets/cat_tinted_imshow.png'>
</div>