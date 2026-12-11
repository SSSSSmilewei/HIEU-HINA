> 本页是海纳协会依据南京大学《软件分析》课程（李樾、谭添，tai-e.pascal-lab.net）的官方幻灯片与公开讲义整理编写的中文学习笔记，不是官方课程材料；英文对照为机器辅助翻译，如有出入以中文为准。课程资料版权归原作者所有，站内版本仅供本校师生内部非商业学习交流使用，不得对外转载。

## 本讲概览

第 10 讲结尾的 Box 例子已经把病根拍在桌面上：上下文不敏感的分析把同一个方法在不同调用语境下的 `this`、形参、局部变量压成一份，不同调用的数据流在一个「大锅」里互相污染。本讲正式引入上下文敏感指针分析（context-sensitive pointer analysis）：给「方法的一次执行」贴上身份标签——上下文（context），把方法连同它的变量、堆对象按上下文分别处理。数据在哪个调用语境里流动，就只在那个语境的副本里流动。

本讲依次做四件事：第一，用官方的两个经典程序把上下文不敏感的代价算成具体数字（几个误报、常量传播掉成了什么）；第二，定义上下文的概念——最古老、最著名的方案是调用点敏感（call-site sensitivity，即 k-CFA 家族），上下文就是调用点串、就是动态调用栈的抽象，并讲清克隆式（cloning-based）实现与上下文记号 $c\colon m$、$c\colon x$、$c\colon o_i$；第三，把第 9–10 讲的五条规则全部「上下文化」，与不敏感版本逐条对照——改动小得惊人，核心只有一个 `Select` 函数；第四，把动机程序按 1 调用点敏感（1-call-site）完整跑一遍算法，验证指向集确实分开了、调用目标确实从 2 个降到 1 个。

## 动机：不敏感到底亏多少

### 官方算例一：返回值串味

这是官方幻灯片开场的程序，值得逐行看清：

```java
void main() {
    Number n1 = new One();   // 分配点：对象 o1
    Number n2 = new Two();   // 分配点：对象 o2
    Number x = id(n1);       // 调用点 1
    Number y = id(n2);       // 调用点 2
    int i = x.get();         // 调用点 3
}
Number id(Number n) { return n; }

interface Number { int get(); }
class One implements Number { public int get() { return 1; } }
class Two implements Number { public int get() { return 2; } }
```

（说明：`One` 与 `Two` 是实现 `Number` 接口的两个类，`One.get()` 返回常量 1，`Two.get()` 返回常量 2。）方法 `id` 只有一句 `return n`，运行时的行为毫无歧义：`x` 一定是 `One` 的对象，`y` 一定是 `Two` 的对象，`x.get()` 一定是 `One.get()`，`i` 一定是 1。上下文不敏感的指针分析算出来却不是这样：`id` 只有一份，形参 `n` 只有一个节点，两个调用点的实参都灌进它——$pt(n) = \{o_1, o_2\}$；返回值原样倒给 `x`、`y`，于是 $pt(x) = pt(y) = \{o_1, o_2\}$。PFG 上三个节点连成一片：

```text
n1 ─┐
    ├─> n ─┬─> x
n2 ─┘      └─> y
```

后果逐级放大：`x.get()` 的接收者集 $\{o_1, o_2\}$ 分派出**两个**目标（`One.get` 与 `Two.get`）；若在这份调用图上做常量传播（第 5 讲的三值抽象），`One.get` 返回 1、`Two.get` 返回 2，在 `x.get()` 处汇合，`i` 只能是 NAC（非常量）；若做「可能失败的强转」检查，`x` 上的伪指向构成 1 个误报。官方幻灯片给出的判词：**2 个调用目标、1 个误报、`i` = NAC**。

值得强调的是，这个误报**不是**第 9 讲的锅：字段敏感已经把每个对象每个字段分开了，流不敏感也不是主犯——`n1`、`n2` 各自的指向集从头到尾都没错。错的是 `id`：它被两个调用点共享，而分析只给它一份变量。换句话说，这是「方法的一份数据结构要同时描述两次执行」造成的结构性不精确，前面几讲的任何旋钮（字段敏感、堆细化、迭代顺序）都救不了它，必须引入新的维度——把「哪次调用」的信息带进分析。

上下文敏感（哪怕最粗的 1 调用点）把它全部治好：调用点 1 与调用点 2 的两次 `id` 调用各开一份副本，`n` 分裂成 $[1]\colon n$ 与 $[2]\colon n$，各收各的实参、各还各的返回值：

| 指针 | 上下文不敏感 | 上下文敏感（1 调用点） |
|---|---|---|
| `id` 的形参 `n` | $pt(n) = \{o_1, o_2\}$ | $pt([1]\colon n) = \{o_1\}$，$pt([2]\colon n) = \{o_2\}$ |
| `x` | $\{o_1, o_2\}$ | $\{o_1\}$ |
| `y` | $\{o_1, o_2\}$ | $\{o_2\}$ |
| `x.get()` 调用目标 | 2 个（`One.get`、`Two.get`） | 1 个（`One.get`） |
| 常量传播给 `i` | NAC | 1 |
| 误报 | 1 个 | 0 个 |

### 官方算例二：同一分配点被两个调用「串台」

返回值串味靠「方法变量分开」就能修；下面这个变体多暴露一层——**堆对象**也得带上下文。程序骨架（`getNumber` 是个静态工厂，每次调用分配一个新的 `Number`）：

```java
class Factory {
    static Number getNumber() {
        return new Number();      // 分配点 7：抽象对象 o7
    }
    static void main() {
        Number n1 = getNumber();  // 调用点 3
        Number n2 = getNumber();  // 调用点 4
        n1.f = x;                 // Store：x 的指向集 {ox}
        y = n2.f;                 // Load
    }
}
```

运行时两次调用 `getNumber` 得到**两个不同的** `Number` 对象：往 `n1` 的字段里塞了 `ox`，从 `n2` 的字段里读出来的必然是空，`y` 与 `ox` 毫无关系。上下文不敏感的分析却只认识一个对象 $o_7$（分配点只有一个）：两个调用的返回值都指向它，$pt(n_1) = pt(n_2) = \{o_7\}$；Store `n1.f = x` 把 $ox$ 写进 $pt(o_7.f)$，Load `y = n2.f` 再读出来，$pt(y) = \{o_x\}$——`ox` 从 `n1` 一路「串」到了 `y`，1 个凭空而来的数据流。

上下文敏感版（1 调用点）为什么能分开？关键在本讲的 New 规则：**对象继承分配它的那个方法语境的上下文**。`getNumber` 在调用点 3 与调用点 4 的语境里各执行一次，分配点 7 就产出两个带上下文的对象：$[3]\colon o_7$ 与 $[4]\colon o_7$。于是 $pt(n_1) = \{[3]\colon o_7\}$、$pt(n_2) = \{[4]\colon o_7\}$；Store 写进 $pt([3]\colon o_7.f)$，Load 读的是 $pt([4]\colon o_7.f) = \emptyset$，$pt(y) = \emptyset$，污染消失。这条「对象也带上下文」的线索本讲先埋下（New 规则里它自然成立），第 12 讲会用一整节论证它为什么是 Java 程序精度的大头。

## 上下文的概念

### 上下文是什么：调用栈的抽象

动态执行里，一个方法被调用的语境是完整的调用栈。静态分析不可能精确模拟每条栈，但可以抽象它。最古老、最著名的方案是**调用点敏感**（call-site sensitivity，也叫 call-string sensitivity 或 k-CFA）：一个方法的上下文是一串调用点——进入该方法的那次调用、再上一层的调用点、再上一层……即动态调用栈的抽象。进被调方法时，把当前调用点接到调用者上下文后面：

$$
c^{t} = Select(c, l, c'\colon o_i) = [l', \ldots, l'', l] \qquad \text{其中 } c = [l', \ldots, l'']
$$

读法：调用者上下文是 $c$，在调用点 $l$ 处发生调用，被调方法的上下文 $c^t$ 就是 $c$ 追加上 $l$。举例：`main` 里第 3 行调用 `foo`，`foo` 里第 9 行调用 `bar`，那么 `foo` 的上下文是 $[3]$，`bar` 的上下文是 $[3, 9]$。$Select$ 是本讲唯一的新函数：三个参数分别是**调用者上下文、调用点、接收者对象（连同其堆上下文）**，输出被调方法的上下文——第 12 讲会看到，换掉 `Select` 的定义就得到一整个家族的上下文变体，而算法骨架一行不用改。

### 为什么必须截断：k-limiting

调用点串可以无限长。官方的递归小例：`main` 第 3 行调用 `foo`，`foo` 第 9 行调用 `bar`，`bar` 第 15 行**调用自己**。每递归一层，上下文就长一节：$[3, 9]$、$[3, 9, 15]$、$[3, 9, 15, 15]$、$[3, 9, 15, 15, 15]$，……不设上限，上下文有无穷多个，分析不终止。解决办法是给上下文长度设上限 $k$：只保留调用链**最近的 $k$ 个**调用点，超长截断（记 $c^t[:k]$）。实践里 $k$ 是很小的数（通常不超过 3）；常用取法：

- 1 调用点敏感（1-call-site / 1-CFA）：$Select(\_, l, \_) = [l]$，只记直接调用点；
- 2 调用点敏感（2-CFA）：$Select(c, l, \_) = [l', l]$，其中 $c = [l', \_]$，记两层；
- 上下文不敏感：$Select(\_, \_, \_) = []$——空上下文，正是第 9–10 讲的算法，它只是这个框架的特例。

截断换来两个保证：上下文总数有限（每个方法的上下文至多是调用点组合数的一个有界子集），分析必然终止；代价是 $k$ 层以上的调用历史被混在一起。$k$ 越大越精确也越贵，$k$ 的取舍是第 12 讲的主题。

### 上下文化：方法、变量、对象

实现上下文的标准做法是**克隆式**（cloning-based）：方法按上下文克隆，每个上下文一份；变量继承其所在方法的上下文。于是全部主角都带上了前缀：

- 上下文化的方法 $c\colon m$：方法 `m` 在上下文 `c` 下的那个克隆；
- 上下文化的指针 $c\colon x$：变量 `x` 在 `c:m` 的那份克隆里的节点，PFG 的节点集合随之变成

$$
CSPointer = (C \times V) \cup (C \times O \times F)
$$

其中 $C$ 是全体上下文的集合；

- 上下文化的对象 $c\colon o_i$：New 规则给对象挂上分配点的语境，正是算例二里 $[3]\colon o_7$、$[4]\colon o_7$ 的来源。

第 9 讲的全部机制——WL、差分、`AddEdge` 补发、`Propagate` 沿边推进——原封不动，只是节点和对象换了带前缀的写法。

体会一下「克隆」的规模直觉：一个被 3 个调用点调用的工具方法，在 1 调用点敏感下有 3 份克隆；在 2 调用点敏感下，克隆数取决于「谁在哪些调用链上调用它」，最坏可达调用点组合数的平方级。真实程序里被到处调用的公共小方法（工具函数、`equals`、`toString` 这类）正是克隆爆炸的高危区，这也是为什么截断 $k$ 与「哪些方法值得给上下文」（第 12 讲）会成为工程上的核心取舍。反过来，一次都没被调用、或只被一个调用点调用的方法，克隆数不会增长——上下文敏感的开销是「按调用多样性」付费的。

## 上下文敏感的五条规则

### 逐条写出

五条规则全部「上下文化」后的官方版本（规则在上下文 $c$ 中生效）：

| 类型 | 语句 | 规则（在上下文 $c$ 中） | PFG 边 |
|---|---|---|---|
| New | $i\colon x = new\ T()$ | $c\colon o_i \in pt(c\colon x)$ | 无 |
| Assign | $x = y$ | $c'\colon o_i \in pt(c\colon y) \Rightarrow c'\colon o_i \in pt(c\colon x)$ | $c\colon y \to c\colon x$ |
| Store | $x.f = y$ | $c'\colon o_i \in pt(c\colon x)$，$c''\colon o_j \in pt(c\colon y) \Rightarrow c''\colon o_j \in pt(c'\colon o_i.f)$ | $c\colon y \to c'\colon o_i.f$ |
| Load | $y = x.f$ | $c'\colon o_i \in pt(c\colon x)$，$c''\colon o_j \in pt(c'\colon o_i.f) \Rightarrow c''\colon o_j \in pt(c\colon y)$ | $c'\colon o_i.f \to c\colon y$ |
| Call | $l\colon r = x.k(a_1,\ldots,a_n)$ | 见下 | $c\colon a_j \to c^t\colon m_{p_j}$，$c^t\colon m_{ret} \to c\colon r$ |

Call 规则单独写成公式（$c$ 是调用者上下文，$c^t$ 是被调方法上下文）：

$$
\frac{c'\colon o_i \in pt(c\colon x),\quad m = Dispatch(o_i, k),\quad c^{t} = Select(c, l, c'\colon o_i)}
{c\colon l \to c^{t}\colon m,\quad c'\colon o_i \in pt(c^{t}\colon m_{this}),\quad pt(c\colon a_j) \subseteq pt(c^{t}\colon m_{p_j}),\quad pt(c^{t}\colon m_{ret}) \subseteq pt(c\colon r)}
$$

### 与不敏感版本的逐条对照

| | 上下文不敏感 | 上下文敏感 |
|---|---|---|
| New | $o_i \in pt(x)$ | 对象带分配语境：$c\colon o_i \in pt(c\colon x)$ |
| Assign | $pt(y) \subseteq pt(x)$ | 同一方法语境 $c$ 内流动，**对象自带的上下文 $c'$ 跟着走** |
| Store | $pt(y) \subseteq pt(o_i.f)$，$o_i \in pt(x)$ | 字段节点带上对象的上下文 $c'\colon o_i.f$ |
| Load | $pt(o_i.f) \subseteq pt(y)$ | 同上，读的也是 $c'\colon o_i.f$ |
| Call | $m = Dispatch(o_i, k)$，建边传参 | 多一步 $c^t = Select(c, l, c'\colon o_i)$；调用边、`this`、实参、返回值全部落在 $c^t\colon m$ 上 |

三点观察：

1. **对象一旦出生，上下文终身不变**。Assign/Store/Load 里对象带着自己的 $c'$、$c''$ 到处流动——上下文是对象的属性，不是流动的属性。
2. **只有 Call 会切换方法上下文**：从 $c$（调用者）切到 $c^t$（被调者），切换规则由 `Select` 决定。
3. **接收者照旧不走 PFG 边**：$c'\colon o_i$ 直接入队给 $c^t\colon m_{this}$，第 10 讲「为什么」的论证在带上下文的世界里原样成立；`Dispatch` 也照旧只看对象的分配类型。

用一个流动的小例子把「对象上下文终身不变」看实：设方法 `m` 在上下文 $[3]$ 中执行 `x = y;`，而 $pt([3]\colon y)$ 里有 $[2]\colon o_5$（这个对象出生在上层某方法上下文 $[2]$ 里，经实参传了进来）。Assign 规则的结论是 $[2]\colon o_5 \in pt([3]\colon x)$——对象带着出生地 $[2]$ 旅行，$[3]$ 只是它此刻停靠的车站。接下来若执行 `x.g()`，分派只看 $o_5$ 的分配类型；若把 `x` 再传给在上下文 $[4]$ 中运行的另一个方法，$[2]\colon o_5$ 依旧原样抵达。整条链上「语境」可以层层变，对象的标签纹丝不动。

特别值得体会的是 New 规则：它是「堆上下文」（heap context）的入口。$c$ 是分配语句所在方法的语境，于是同一个分配点在不同语境里产出 $[3]\colon o_7$、$[4]\colon o_7$ 这样的**多个**抽象对象——分配点抽象之上再按语境细分。这就是算例二能去掉污染的全部机制。

## 走算例：1 调用点敏感完整跑一遍

把官方幻灯片的完整算例按算法跑一遍。沿用官方的两点简化：本例不启用堆上下文（对象 $o_3$、$o_{12}$、$o_{13}$ 一律不带语境前缀）；`C.id` 的 `this` 变量官方直接省略，本表为完整起见仍保留其入队步骤，但它不影响任何指向结果。程序：

```java
class C {
    static void main() {
        C c = new C();        // 行 3 → o3
        c.m();                // 调用点 4
    }
    Number id(Number n) { return n; }        // 行 7-8
    void m() {
        Number n1 = new One(); // 行 12 → o12
        Number n2 = new Two(); // 行 13 → o13
        Number x = this.id(n1); // 调用点 14
        Number y = this.id(n2); // 调用点 15
        int i = x.get();        // 调用点 16
    }
}
```

`main` 的上下文是空串 $[]$（入口方法），算法用 1 调用点敏感：$Select(c, l, \_) = [l]$。全部指向集从空开始。

**初始化**：`AddReachable([]:C.main)`——`main` 进可达世界，行 3 的 New 入队。此后逐步执行：

| 步 | 处理 | 关键动作 |
|---|---|---|
| 1 | $\langle []\colon c, \{o_3\} \rangle$ | $pt([]\colon c) = \{o_3\}$。`ProcessCall`：调用点 4，$m = Dispatch(o_3, m()) = C.m$，$c^t = [4]$；$\langle [4]\colon C.m/this, \{o_3\} \rangle$ 入队；建边 $[]\colon 4 \to [4]\colon C.m$；`AddReachable([4]:C.m)`：行 12、13 的 New 入队 |
| 2 | $\langle [4]\colon C.m/this, \{o_3\} \rangle$ | $pt([4]\colon this) = \{o_3\}$。`ProcessCall`：调用点 14 与 15（接收者都是 `this`）——调用点 14：$m = C.id$，$c^t = [14]$，$\langle [14]\colon C.id/this, \{o_3\} \rangle$ 入队，建边 $[4]\colon 14 \to [14]\colon C.id$，`AddReachable([14]:C.id)`，实参边 $[4]\colon n_1 \to [14]\colon n$（补发 $\langle [14]\colon n, \{o_{12}\} \rangle$ 入队），返回边 $[14]\colon ret \to [4]\colon x$；调用点 15 同理得 $[15]$ 语境、边 $[4]\colon n_2 \to [15]\colon n$、$[15]\colon ret \to [4]\colon y$ |
| 3 | $\langle [4]\colon n_1, \{o_{12}\} \rangle$ | $pt([4]\colon n_1) = \{o_{12}\}$ |
| 4 | $\langle [4]\colon n_2, \{o_{13}\} \rangle$ | $pt([4]\colon n_2) = \{o_{13}\}$ |
| 5 | $\langle [14]\colon C.id/this, \{o_3\} \rangle$ | $pt([14]\colon this) = \{o_3\}$（省略展示，不影响结果） |
| 6 | $\langle [15]\colon C.id/this, \{o_3\} \rangle$ | $pt([15]\colon this) = \{o_3\}$ |
| 7 | $\langle [14]\colon n, \{o_{12}\} \rangle$ | $pt([14]\colon n) = \{o_{12}\}$，沿 `return n` 的边 $[14]\colon n \to [14]\colon ret$ 入队 $\langle [14]\colon ret, \{o_{12}\} \rangle$ |
| 8 | $\langle [15]\colon n, \{o_{13}\} \rangle$ | $pt([15]\colon n) = \{o_{13}\}$，入队 $\langle [15]\colon ret, \{o_{13}\} \rangle$ |
| 9 | $\langle [14]\colon ret, \{o_{12}\} \rangle$ | 沿 $[14]\colon ret \to [4]\colon x$ 入队 $\langle [4]\colon x, \{o_{12}\} \rangle$ |
| 10 | $\langle [15]\colon ret, \{o_{13}\} \rangle$ | 沿 $[15]\colon ret \to [4]\colon y$ 入队 $\langle [4]\colon y, \{o_{13}\} \rangle$ |
| 11 | $\langle [4]\colon x, \{o_{12}\} \rangle$ | $pt([4]\colon x) = \{o_{12}\}$。`ProcessCall`：调用点 16，$m = Dispatch(o_{12}, get()) = One.get$，$c^t = [16]$；$\langle [16]\colon One.get/this, \{o_{12}\} \rangle$ 入队；建边 $[4]\colon 16 \to [16]\colon One.get$；`AddReachable([16]:One.get)`（函数体是 `return 1`，无数组操作） |
| 12 | $\langle [4]\colon y, \{o_{13}\} \rangle$ | $pt([4]\colon y) = \{o_{13}\}$ |
| 13 | $\langle [16]\colon One.get/this, \{o_{12}\} \rangle$ | $pt([16]\colon this) = \{o_{12}\}$。WL 空，结束 |

**最终结果**：

| 指针 | 指向集 |
|---|---|
| $[]\colon c$ | $\{o_3\}$ |
| $[4]\colon C.m/this$ | $\{o_3\}$ |
| $[4]\colon n_1$ | $\{o_{12}\}$ |
| $[4]\colon n_2$ | $\{o_{13}\}$ |
| $[14]\colon n$ 与 $[14]\colon ret$ | $\{o_{12}\}$ |
| $[15]\colon n$ 与 $[15]\colon ret$ | $\{o_{13}\}$ |
| $[4]\colon x$ | $\{o_{12}\}$ |
| $[4]\colon y$ | $\{o_{13}\}$ |
| $[16]\colon One.get/this$ | $\{o_{12}\}$ |

作为对照，把**同一个程序**交给上下文不敏感分析（第 10 讲的算法）：`C.id` 只有一份，`n` 只有一个节点。

| 指针 | 上下文不敏感 | 1 调用点敏感 |
|---|---|---|
| `id` 的形参 `n` | $\{o_{12}, o_{13}\}$（两调用点合并） | $[14]\colon n = \{o_{12}\}$、$[15]\colon n = \{o_{13}\}$ |
| `x` | $\{o_{12}, o_{13}\}$ | $\{o_{12}\}$ |
| `y` | $\{o_{12}, o_{13}\}$ | $\{o_{13}\}$ |
| `y = id(n2)` 的返回 | 可能返回 `One` 的对象（误报） | 只可能返回 `Two` 的对象 |
| 调用点 16 的目标 | `One.get`、`Two.get`（2 个） | `One.get`（1 个） |
| 调用图边数 | 5 条（`4 → C.m`、`14 → C.id`、`15 → C.id`、`16 → One.get`、`16 → Two.get`） | 4 条 |
| 常量传播 `i` | NAC | 1 |

注意最后一行：不敏感版调用点 16 分派出两个目标，边的总数反而更多（5 条对 4 条）——上下文敏感不但剪掉伪指向，也剪掉伪调用边。这正是「指针分析建调用图」与「上下文敏感」叠乘的收益。

调用图共 4 条边：

```text
[]:4   -> [4]:C.m()
[4]:14 -> [14]:C.id(Number)
[4]:15 -> [15]:C.id(Number)
[4]:16 -> [16]:One.get()
```

逐项核对动机一节的预期：`id` 有了两个克隆 $[14]\colon C.id$ 与 $[15]\colon C.id$，形参 `n` 的两份指向集各是 $\{o_{12}\}$、$\{o_{13}\}$，互不沾染；`x` 只指向 `One` 的对象，调用点 16 只分派出 `One.get()` 一个目标（对比不敏感的 2 个）；常量传播得到 $i = 1$（对比 NAC）；误报 0 个（对比 1 个）。同一套骨架，只多了一个 `Select`，精确度把最痛的两处全收了回来。

对照成本：`C.id` 从 1 份克隆变成 2 份、`C.m` 1 份、`One.get` 1 份，PFG 节点多了一倍不止——上下文敏感的本质开销就是把「方法一份」变成「方法 × 上下文一份」，第 12 讲谈怎么把它控制在可承受的范围内。顺带一提，若本例用 2 调用点敏感，各上下文会变成 $[] \to [4] \to [4, 14]$ 与 $[4, 15]$ 这样的两元素串，结果不会更精确（本例一层就够分了），克隆数却可能翻倍——「$k$ 从 1 加到 2 买到多少精度」是因程序而异的，这正是实证研究要回答的问题。

## 小结与自查

本讲要点：

1. 上下文不敏感把同一方法在不同调用语境下的变量、`this`、参数合为一份，导致返回值串味、分配点串台、调用目标虚多；官方算例里它是「2 个调用目标、`i` = NAC、1 个误报」对「1 个目标、`i` = 1、0 误报」的差距。
2. 调用点敏感（k-CFA 家族）用调用点串抽象动态调用栈：$c^t = Select(c, l, c'\colon o_i)$ 把调用点 $l$ 接到调用者上下文后面；不截断则递归下上下文无穷多，必须 $k$ 截断（实践中 $k \le 3$）；上下文不敏感即 $Select$ 恒返 $[]$，是本框架特例。
3. 实现是克隆式的：方法、变量、对象全部上下文化，PFG 节点集变为 $CSPointer = (C \times V) \cup (C \times O \times F)$；New 规则让对象继承分配语境，同一分配点可产出 $[3]\colon o_7$、$[4]\colon o_7$ 多个堆抽象。
4. 五条上下文化规则与不敏感版本逐条同构：对象带着与生俱来的上下文流动，只有 Call 切换方法上下文；接收者依旧直接入队不走 PFG 边，`Dispatch` 依旧只看分配类型。
5. 走算例验证：1 调用点敏感下 `id` 的两份克隆指向集完全分开、调用目标从 2 降到 1、常量传播恢复为精确值；代价是克隆份数的膨胀。

自查问题：

1. 算例一里，若把两次调用改为 `x = id(n1); y = id(n1);`（实参相同），1 调用点敏感还会造出两份 `id` 克隆吗？指向集结果与不敏感版有差别吗？什么时候「分开克隆」才真正买到精度？
2. 算例二中，如果不开堆上下文（对象 $o_7$ 不带 $[3]$、$[4]$ 前缀），只把 `getNumber` 的**局部变量**按上下文分开，`y` 的指向集会是什么？这说明方法上下文与堆上下文各管住哪一段数据流？
3. 走算例第 2 步中，调用点 14 与 15 的 `AddReachable` 各被调用一次，`C.id` 被克隆两次。如果同一个调用点 $l$ 对同一目标 $m$ 被 `ProcessCall` 触发两次（两个不同接收者对象分派到同一 $m$），`AddReachable` 会执行几次？为什么？
4. 为什么 $k$ 截断后分析必然终止？用「上下文总数有限」与「每对（上下文化指针、对象）只处理一次」把论证补完整。
