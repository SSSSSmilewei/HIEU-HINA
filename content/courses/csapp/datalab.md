> 本页由海纳协会依据 CMU 15-213 官方实验讲义（csapp.cs.cmu.edu/3e/labs.html）编写，用于站内双语教学；实验版权归原课程组所有，仅限本校非商业学习交流使用。

## 实验说明：站内怎么做 Data Lab

Data Lab 是 CMU 15-213 的第一个实验：给你一个 `bits.c`，里面是 13 个「只能用极少的运算符实现某个位运算功能」的谜题函数，函数体都只有一句占位的 `return 2;`，你的任务是把每个函数体换成符合规则的实现。它不是工程练习，而是一组精心设计的智力题——每一道都卡在你对补码（two's complement）、无符号数、移位和位级运算的理解上。讲义第 2 章学到这里，正好用它检验自己是不是真的懂了。

站内版收录了官方 13 道谜题中的 12 道（不含需要循环实现的 `floatPower2`）：10 道整数谜题加 2 道浮点谜题，全部可以直接在网页 OJ 里写代码、提交、看判题结果，不需要本地环境。本页先讲清规则与判题方式，再逐题给出语义、约束和一级思路提示。

### 一、这个实验在练什么

「只能用给定运算符」是这个实验的灵魂。比如 `bitXor` 只许用 `~`（按位取反）和 `&`（按位与）实现异或——这不是刁难，而是逼你回到布尔代数最基本的恒等式上。做完这组题，你应当能熟练地：在位级上推理补码数的取值范围、溢出和符号扩展；把「逻辑判断」（等于、小于、真假）翻译成位运算；以及在限制下拆解一个看似不可能的表达。

有三个词会在下文反复出现，先约定好：掩码（mask）指只有部分位为 1 的数，用来挑出或屏蔽某些位；「组合」指用 `|`、移位把小片拼成大常量；「测试」指用 `&` 和掩码取出一小段位再判断。12 道谜题几乎都能拆成这三种动作的串接。

官方对每道谜题还限制「操作数上限」（Max ops）：你的实现里允许出现的运算符总个数。上限是按参考实现的宽裕度给的，超了说明路子绕远了。评分里的「难度分」（Rating）越高，题越难。

### 二、站内怎么做：流程总览

站内把官方流程搬到了浏览器里：你不需要解包 handout、不需要装 `dlc` 和 `btest`，打开本实验的作业台就能开工。整体流程是：

- 打开实验条目，进入在线编辑器，模板就是官方 `bits.c` 的站内版，12 个谜题函数都保留着原始注释与占位实现。
- 逐题编辑函数体；编辑器里可以随时保存草稿。
- 提交后判题器立即运行两项检查：正确性与合法性（见下节），通过会逐题亮绿。
- 没过的题看判题详情：是哪个用例错了、还是哪条规则被触发，按提示修改后重交。
- 全部通过后，进度记入本课程条目；想继续挑战，官方 handout 仍在本条目资源区，可下载到本地跑完整版。

本地官方流程与站内流程的对应关系如下表，方便对照官方 README：

| 官方本地环节 | 它做什么 | 站内对应 |
| --- | --- | --- |
| `btest` | 用大量随机与固定用例检查每个函数的输出对不对 | 判题的正确性检查（公开用例 + 隐藏边界用例） |
| `dlc`（声明检查器） | 检查代码是否违反编码规则（运算符、常量、声明） | 判题的合法性检查 |
| `driver.pl` | 汇总打分 | 作业台的逐题通过状态与总分 |

站内判题不限提交次数、不计时，鼓励「改一点、交一次、看反馈」的节奏；编辑器保留最近一次通过的版本，随时可以回退。和本地 `btest` 一样，判题器编译你的 `bits.c` 时忽略了 `printf` 调试语句带来的警告——站内也允许保留少量调试输出，它们不影响判分。

### 三、判题怎么判

#### 正确性检查

正确性检查和官方 `btest` 一样：判题器会调用你的每个函数，把结果和期望值逐位比较。用例分两类：一部分是公开的（你在判题详情里能看到输入和期望输出），另一部分是隐藏的边界用例，专挑容易漏的地方打——

- 全 0、全 1（0 与 −1）、补码端点（TMin、TMax）；
- 和自身相反数、和自身按位取反相关的特殊值；
- 浮点题里的 NaN、无穷大、非规格化数、零与负零。

#### 合法性检查

只对还不够——站内还检查你的代码是否遵守官方编码规则（coding rules），规则与官方 `bits.c` 里的说明完全一致：

- 常量只能是 0 到 255（含）之间的整数字面量，像 `0xffffffff` 这样的大常量一律禁止——想用大掩码，就用移位和 `|` 拼出来。
- 每个谜题只能用注释里列出的运算符；整数题统一从 `! ~ & ^ | + << >>` 里扣减。
- 禁止一切控制结构（`if`、`do`、`while`、`for`、`switch`）——只有两道浮点题例外，明确允许 `if` 和 `while`。
- 禁止宏定义、禁止定义额外函数、禁止调用任何函数。
- 禁止 `&&`、`||`、`-`（减法）和 `?:`，除非该题明确允许（浮点题允许 `&&`、`||`）。
- 禁止强制类型转换；数据类型只能用 `int`（浮点两题按题面用 `unsigned`），不能用数组、struct、union。

此外每题有操作数上限（Max ops）。站内合法性检查会数你实现里运算符的个数，超过上限按官方 `btest` 的口径算违规。一句话：先用合法的积木，再谈把积木搭少。

### 四、十二道谜题逐题说明

下表汇总每题的语义、允许的运算符、操作数上限和官方难度分（Rating）。随后每题给出官方签名的原样注释和一级思路提示——提示只指出「从哪想」，不替代你的推导。

| 谜题 | 要求 | 允许的运算符 | 上限 | 难度 |
| --- | --- | --- | --- | --- |
| `bitXor` | 只用 `~` 和 `&` 实现 `x^y` | `~ &` | 14 | 1 |
| `tmin` | 返回补码最小整数 | `! ~ & ^ \| + << >>` | 4 | 1 |
| `isTmax` | x 是补码最大值则返回 1 | `! ~ & ^ \| +` | 10 | 1 |
| `allOddBits` | 所有奇数位全为 1 则返回 1 | `! ~ & ^ \| + << >>` | 12 | 2 |
| `negate` | 返回 −x | `! ~ & ^ \| + << >>` | 5 | 2 |
| `isAsciiDigit` | x 在 0x30 到 0x39 之间则返回 1 | `! ~ & ^ \| + << >>` | 15 | 3 |
| `conditional` | 实现 `x ? y : z` | `! ~ & ^ \| + << >>` | 16 | 3 |
| `isLessOrEqual` | `x <= y` 时返回 1 | `! ~ & ^ \| + << >>` | 24 | 3 |
| `logicalNeg` | 不用 `!` 计算 `!x` | `~ & ^ \| + << >>` | 12 | 4 |
| `howManyBits` | 补码表示 x 所需的最少位数 | `! ~ & ^ \| + << >>` | 90 | 4 |
| `floatScale2` | 位级实现表达式 2*f | 任意整数/无符号运算，可用 `if`、`while` | 30 | 4 |
| `floatFloat2Int` | 位级实现表达式 (int)f | 任意整数/无符号运算，可用 `if`、`while` | 30 | 4 |

#### 4.1 `bitXor`：只用与非做异或

```c
/*
 * bitXor - x^y using only ~ and &
 *   Example: bitXor(4, 5) = 1
 *   Legal ops: ~ &
 *   Max ops: 14
 *   Rating: 1
 */
int bitXor(int x, int y);
```

返回 `x ^ y`，但只能用 `~` 和 `&`。异或的本义是「两数在一个位上恰好不同」。官方例子：`bitXor(4, 5) = 1`。

提示：把「或」用德摩根律（De Morgan's laws）改写成「与、非」的组合，再想异或还差什么条件。

#### 4.2 `tmin`：补码最小值

```c
/*
 * tmin - return minimum two's complement integer
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 4
 *   Rating: 1
 */
int tmin(void);
```

返回 32 位补码能表示的最小整数，也就是 $-2^{31}$。无参数。

提示：这个数只有最高位是 1。允许的运算符里有移位。

#### 4.3 `isTmax`：认出补码最大值

```c
/*
 * isTmax - returns 1 if x is the maximum, two's complement number,
 *     and 0 otherwise
 *   Legal ops: ! ~ & ^ | +
 *   Max ops: 10
 *   Rating: 1
 */
int isTmax(int x);
```

`x` 恰为补码最大值（0x7fffffff，即 $2^{31}-1$）时返回 1，否则返回 0。这题连 `<<`、`>>` 都不让用。

提示：想想 TMax 加 1 之后发生什么；「x + 1」和「~x」在这附近有没有可以 exploitable 的关系。注意还有另一个输入值也能满足这条关系，得把它区分开。

#### 4.4 `allOddBits`：奇数位全一

```c
/*
 * allOddBits - return 1 if all odd-numbered bits in word set to 1
 *   where bits are numbered from 0 (least significant) to 31 (most significant)
 *   Examples: allOddBits(0xFFFFFFFD) = 0, allOddBits(0xAAAAAAAA) = 1
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 12
 *   Rating: 2
 */
int allOddBits(int x);
```

位从 0（最低）到 31（最高）编号；`x` 的所有奇数号位都为 1 时返回 1。官方例子：`allOddBits(0xAAAAAAAA) = 1`。

提示：目标掩码 0xAAAAAAAA 不能直接写（超过 255）。用 8 位的 0xAA 当种子，移位加或运算拼出 32 位掩码；再想办法把「每一位都匹配」压缩成「一个位上的判断」。

#### 4.5 `negate`：取相反数

```c
/*
 * negate - return -x
 *   Example: negate(1) = -1.
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 5
 *   Rating: 2
 */
int negate(int x);
```

返回 −x。这题是送分题——只要你记得补码的定义。注意 `negate(0)` 应为 0，`negate(TMin)` 按规则回绕仍是 TMin。

提示：补码里「按位取反再加一」是什么运算？

#### 4.6 `isAsciiDigit`：认出 ASCII 数字

```c
/*
 * isAsciiDigit - return 1 if 0x30 <= x <= 0x39 (ASCII codes for characters '0' to '9')
 *   Example: isAsciiDigit(0x35) = 1.
 *            isAsciiDigit(0x3a) = 0.
 *            isAsciiDigit(0x05) = 0.
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 15
 *   Rating: 3
 */
int isAsciiDigit(int x);
```

`x` 落在 0x30 到 0x39（字符 '0' 到 '9' 的 ASCII 码）之内返回 1，否则返回 0。官方例子：`isAsciiDigit(0x35) = 1`，`isAsciiDigit(0x3a) = 0`。

提示：「区间判断」翻译成位运算的惯用套路是看差的符号位。减法被禁，但加法可用——区间端点可以变号后再加。

#### 4.7 `conditional`：三元表达式

```c
/*
 * conditional - same as x ? y : z
 *   Example: conditional(2,4,5) = 4
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 16
 *   Rating: 3
 */
int conditional(int x, int y, int z);
```

等价于 `x ? y : z`：x 非 0 取 y，x 为 0 取 z。官方例子：`conditional(2, 4, 5) = 4`。

提示：先把 x 压成「全 0 或全 1」的掩码，再用这个掩码同时算出「y 的一半」和「z 的另一半」，合并时不会用到控制流。

#### 4.8 `isLessOrEqual`：小于等于

```c
/*
 * isLessOrEqual - if x <= y  then return 1, else return 0
 *   Example: isLessOrEqual(4,5) = 1.
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 24
 *   Rating: 3
 */
int isLessOrEqual(int x, int y);
```

`x <= y` 时返回 1，否则返回 0。官方例子：`isLessOrEqual(4, 5) = 1`。陷阱在补码溢出：`y - x` 在异号时会回绕，直接比差的符号位是错的。

提示：先看两数符号。同号做差不会溢出，可以放心比较；异号时直接由符号位得出结论。

#### 4.9 `logicalNeg`：不用逻辑非

```c
/*
 * logicalNeg - implement the ! operator, using all of
 *              the legal operators except !
 *   Examples: logicalNeg(3) = 0, logicalNeg(0) = 1
 *   Legal ops: ~ & ^ | + << >>
 *   Max ops: 12
 *   Rating: 4
 */
int logicalNeg(int x);
```

实现 `!x`：x 为 0 返回 1，否则返回 0——但不许用 `!`。官方例子：`logicalNeg(3) = 0`，`logicalNeg(0) = 1`。

提示：找一个「只有 0 才有」的性质。想想 x 与它的相反数按位取或之后，符号位是什么。

#### 4.10 `howManyBits`：要几个位

```c
/*
 * howManyBits - return the minimum number of bits required to represent x in
 *             two's complement
 *  Examples: howManyBits(12) = 5
 *            howManyBits(298) = 10
 *            howManyBits(-5) = 4
 *            howManyBits(0)  = 1
 *            howManyBits(-1) = 1
 *            howManyBits(0x80000000) = 32
 *  Legal ops: ! ~ & ^ | + << >>
 *  Max ops: 90
 *  Rating: 4
 */
int howManyBits(int x);
```

返回在补码下表示 x 所需的最少位数。官方例子：`howManyBits(12) = 5`（01100），`howManyBits(-5) = 4`（1011），`howManyBits(0) = 1`，`howManyBits(-1) = 1`，`howManyBits(0x80000000) = 32`。这题上限给到 90 个操作数，是全实验最难的一道。

提示：负数先按位取反，问题统一成「找最高有效 1 在第几位，再加一个符号位」。逐段二分：先看高 16 位有没有 1，再看剩下的一半……把每段的答案累加起来。注意 0 和 −1 都只算 1 位。

两道浮点题动笔前，先把单精度的三个字段默画一遍：最高位是符号 s，接着 8 位阶码 exp，最后 23 位尾数 frac。可以先把字段抽取和拼装的移位、掩码写顺，再进入分类讨论。

```text
 31  30      23 22                    0
+---+-----------+---------------------+
| s |  exp (8)  |     frac (23)       |
+---+-----------+---------------------+
exp == 0        : zero / denormal   (E = 1 - 127)
exp == 255      : infinity / NaN    (frac == 0 ? inf : NaN)
otherwise       : normalized        (E = exp - 127, M = 1.frac)
```

记住判别式：exp 全 0 是零或非规格化数（真实阶码按 $E = 1 - \text{bias}$ 算），exp 全 1 是无穷大（frac 为 0）或 NaN（frac 非零），其余是规格化数（隐含首位 1）。两道题的所有分支都由这三行决定。

#### 4.11 `floatScale2`：浮点乘二

```c
/*
 * floatScale2 - Return bit-level equivalent of expression 2*f for
 *   floating point argument f.
 *   Both the argument and result are passed as unsigned int's, but
 *   they are to be interpreted as the bit-level representation of
 *   single-precision floating point values.
 *   When argument is NaN, return argument
 *   Legal ops: Any integer/unsigned operations incl. ||, &&. also if, while
 *   Max ops: 30
 *   Rating: 4
 */
unsigned floatScale2(unsigned uf);
```

参数 `uf` 是单精度浮点数的位模式（unsigned 视角），返回表达式 $2 \times f$ 的位模式。NaN 原样返回。这题允许 `if`、`while` 和 `&&`、`||`。

提示：按字段拆开（符号 1 位、阶码 8 位、尾数 23 位），分三类讨论：非规格化数（阶码全 0）直接把尾数左移、留意进位进到阶码的情形；规格化数阶码加一；阶码全 1 的特殊值按题意处理。

#### 4.12 `floatFloat2Int`：浮点转整数

```c
/*
 * floatFloat2Int - Return bit-level equivalent of expression (int) f
 *   for floating point argument f.
 *   Argument is passed as unsigned int, but
 *   it is to be interpreted as the bit-level representation of a
 *   single-precision floating point value.
 *   Anything out of range (including NaN and infinity) should return
 *   0x80000000u.
 *   Legal ops: Any integer/unsigned operations incl. ||, &&. also if, while
 *   Max ops: 30
 *   Rating: 4
 */
int floatFloat2Int(unsigned uf);
```

返回表达式 `(int) f` 的位级结果：把单精度浮点数向零舍入成整数。超出 int 范围（含 NaN、无穷大）统一返回 0x80000000u。允许 `if`、`while`。

提示：真实指数 $E = e - 127$。$E < 0$ 时舍入为 0；$0 \le E \le 23$ 时尾数（含隐含的 1）移位后取整；$E \ge 31$ 越界。别忘了最后给负数补符号位。

### 五、思考路径示例

下面用三道题演示「拿到谜题后怎么想」。示例只展示推理的路径，不是让你抄的结果——每一题都请自己重走一遍。

#### 示例一：`bitXor` 用德摩根律展开

先从真值表读出异或的含义：某一位上 x 与 y 恰好不同，结果就是 1。把它拆成两句话：「至少有一个是 1」并且「不是两个都是 1」。

$$
x \oplus y = (x \lor y) \land \neg(x \land y)
$$

后半句已经是「与、非」的表达。前半句里的「或」不合法，用德摩根律把它翻过来：

$$
x \lor y = \neg(\neg x \land \neg y)
$$

两式一拼，异或就完全用 `~` 和 `&` 表出了。这个推导值得记住的不只是结论，而是方法：先用熟悉的逻辑词把语义写清楚，再逐个把不合法的词替换掉。你会发现操作数上限 14 对这个做法绰绰有余。

#### 示例二：`isTmax` 从「差一」性质入手

TMax 的算术行为很特别：它是唯一「加一后会翻转符号」的正数——TMax + 1 恰好等于 TMin。于是想到检验候选关系「x + 1 是不是等于 ~x」。先在草稿上验证：对 TMax 成立。但别急着写代码——用边界值把这条关系扫描一遍：x = 0、x = −1、x = TMin、x = TMax，逐个代入。

扫描会发现 −1 也满足这条关系（它加一得 0，取反也是 0）。所以完整的解法必须把 TMax 和 −1 区分开——想一想两者还有什么位级性质不同，再把区分条件并入。这道题的上限只有 10 个操作数，逼着你把这两步合并成一个简洁的表达式。

#### 示例三：`howManyBits` 的二分思路

先把负数消灭掉：补码里 −x 的位长问题和正数的「最高 1 在哪」是镜像的，对负数取 `~` 就能统一成正数情形（0 与 −1 单独兜底）。剩下的任务是「找到最高位的 1 之后再数位数」。

不要一位一位地试。二分：检查高 16 位是否非零——非零说明答案至少包含 16，把范围折半继续；为零则丢弃高半段。每一步用一次移位和一次判断，五次二分就能覆盖 32 位。把每段贡献的位数累加起来，最后补上符号位。按这个骨架把表达式串起来，90 个操作数足够宽裕，但只有想清楚「每一步怎么把折半结果累加」才写得出。

### 六、卡住时的通用套路

谜题卡住往往不是「不够聪明」，而是缺一个系统的进攻路线。按下面的顺序自问，多数僵局能在三步内松动：

- 把语义翻译成真值表——先在草稿上写出输入的几个关键值和期望输出，看模式。
- 找一条恒等式——德摩根律、分配律、`x & 0xff` 这类「局部化」手段，把不合法的词换成合法的。
- 检查端点——TMin、TMax、0、−1 代入草稿表达式，看会不会溢出或漏判；它们往往就是隐藏用例。
- 数操作数——超上限说明逻辑对了但绕路了；回头化简，别硬凑。
- 卡住超过半小时就先做下一题，回头再看会豁然开朗——题与题之间共用很多套路。

还有一个小习惯：给每个中间结果起个本地变量名（规则允许声明本地变量），把表达式拆成「有名字的步骤」，既便于数操作数，也便于在纸上逐段验证。官方风格示例 `pow2plus1` 就是这样写的。

### 七、常见错误

- 在禁用 `&&`、`||`、`!`、`-`、`?:` 的谜题里用了它们——合法性检查会直接判违规，写得再对也没分。
- 写了 `0xffffffff`、`0x80000000` 这类大常量。合法常量只有 0 到 255。
- 整数谜题里用了 `if`、`while` 或三元运算符（只有浮点两题允许 `if`、`while`）。
- 忘了有符号数的右移是算术右移——高位补的是符号位，不是 0。
- 把 `!`（逻辑非：零变一、非零变零）和 `~`（按位取反）记混。
- 想用数组或 struct 暂存中间结果——规则禁止 int/unsigned 之外的一切类型。
- 只测了几个「顺眼」的数就提交，结果死在隐藏边界用例上：0、−1、TMin、TMax、单比特值。
- 浮点题忘了处理 NaN、无穷大、非规格化数或负零，四类错一个都过不了隐藏用例。
- 操作数超限：思路对了但绕了远路，判题详情会指出超限的题号，试着化简。

### 八、提交前自查清单

- 12 个函数都改掉了占位的 `return 2;`，没有半途留下的占位实现。
- 全篇没有使用任何被禁止的运算符、大常量、控制结构和类型。
- 对照过每题的操作数上限；拿不准就数一遍自己的运算符。
- 亲手验过边界：0、1、−1、TMin、TMax、0x80000000、0x7fffffff，以及每题官方注释里的例子。
- 两道浮点题对 NaN、无穷大、非规格化数、零都返回了题面要求的位模式。
- 看过判题详情里每一项失败原因，确认不是「碰巧没测到」。

官方讲义 PDF 与自学发放包（`datalab-handout.tar`）都在本实验条目的资源区。站内做完 12 题后，如果你想体验官方完整版（含第 13 题 `floatPower2` 与 `dlc` 风格检查），可以下载 handout 在本地 `make` 后用 `./driver.pl` 打分。
