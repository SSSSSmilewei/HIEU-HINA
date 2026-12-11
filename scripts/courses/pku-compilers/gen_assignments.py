"""pku-compilers 站内 OJ 作业包生成：lv1-lexer / lv3-expr / lv4-symtab / lv8-regalloc。

四道多语言输入输出题（C/C++/Python/Rust 任选，C++ 默认），覆盖编译器前端/中端/后端的
核心里程碑：词法分析、递归下降求值与线性三地址 IR、嵌套作用域符号表与常量传播、
活跃区间线性扫描寄存器分配。题目与判题规则改编自课程官方文档
（pku-minic/online-doc，Lv1/Lv3/Lv4–5/Lv9+ 各节）。

参考解与测试的信任链（不进公开仓库）：
- 参考解 C++ 源码在 .staging/pku-compilers-refs/（gitignore），本脚本现场 g++ 编译、
  逐用例实跑得出期望输出（绝不手写期望输出）；改了参考解或用例后重跑本脚本即可。
- 骨架（files/main.*）全部可编译可运行、输出与期望不同（judge 实跑 WA）。

用法（仓库根目录）：
    python3 scripts/courses/pku-compilers/gen_assignments.py
"""

import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/oj/assignments/pku-compilers")
REFS = os.path.join(ROOT, ".staging/pku-compilers-refs")

LANGS = ["cpp", "c", "python", "rust"]


# ---------------------------------------------------------------- 骨架（可编译、输出错误结果）

SK_LEXER = r"""#include <iostream>
#include <string>
int main() {
    std::string line;
    // TODO: 逐字符扫描，识别关键字 / 标识符 / 十进制·八进制·十六进制整数 / 运算符界符，
    // 跳过 // 与 /* */ 两种注释，每行输出 "TYPE LEXEME"。
    while (std::getline(std::cin, line)) (void)line;
    return 0;
}
"""

SK_LEXER_C = r"""#include <stdio.h>
int main(void) {
    char line[4096];
    /* TODO: 逐字符扫描，每行输出 "TYPE LEXEME"。 */
    while (fgets(line, sizeof line, stdin)) (void)line;
    return 0;
}
"""

SK_LEXER_PY = r"""import sys

def main() -> None:
    src = sys.stdin.read()
    # TODO: 逐字符扫描，每行输出 "TYPE LEXEME"。
    _ = src

if __name__ == "__main__":
    main()
"""

SK_LEXER_RS = r"""use std::io::Read;

fn main() {
    let mut src = String::new();
    std::io::stdin().read_to_string(&mut src).unwrap();
    // TODO: 逐字符扫描，每行输出 "TYPE LEXEME"。
    let _ = src;
}
"""

SK_EXPR = r"""#include <iostream>
#include <string>
int main() {
    std::string line;
    while (std::getline(std::cin, line)) {
        // TODO: 递归下降解析并求值（int32 回绕），输出值与线性三地址 IR。
        std::cout << "TODO\n";
    }
    return 0;
}
"""

SK_EXPR_C = r"""#include <stdio.h>
#include <string.h>
int main(void) {
    char line[65536];
    while (fgets(line, sizeof line, stdin)) {
        /* TODO: 递归下降解析并求值，输出值与线性三地址 IR。 */
        puts("TODO");
    }
    return 0;
}
"""

SK_EXPR_PY = r"""import sys

def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        # TODO: 递归下降解析并求值，输出值与线性三地址 IR。
        print("TODO")

if __name__ == "__main__":
    main()
"""

SK_EXPR_RS = r"""use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        if line.trim().is_empty() { continue; }
        // TODO: 递归下降解析并求值，输出值与线性三地址 IR。
        println!("TODO");
    }
}
"""

SK_SYMTAB = r"""#include <iostream>
#include <string>
int main() {
    std::string line;
    // TODO: 解析声明/赋值/{}/write，维护嵌套作用域符号表并做常量传播。
    while (std::getline(std::cin, line)) (void)line;
    return 0;
}
"""

SK_SYMTAB_C = r"""#include <stdio.h>
int main(void) {
    char line[4096];
    /* TODO: 解析声明/赋值/{}/write，维护嵌套作用域符号表。 */
    while (fgets(line, sizeof line, stdin)) (void)line;
    return 0;
}
"""

SK_SYMTAB_PY = r"""import sys

def main() -> None:
    src = sys.stdin.read()
    # TODO: 解析声明/赋值/{}/write，维护嵌套作用域符号表。
    _ = src

if __name__ == "__main__":
    main()
"""

SK_SYMTAB_RS = r"""use std::io::Read;

fn main() {
    let mut src = String::new();
    std::io::stdin().read_to_string(&mut src).unwrap();
    // TODO: 解析声明/赋值/{}/write，维护嵌套作用域符号表。
    let _ = src;
}
"""

SK_REGALLOC = r"""#include <iostream>
#include <vector>
struct Iv { int id, start, end; };
int main() {
    int k, n;
    if (!(std::cin >> k >> n)) return 0;
    std::vector<Iv> a(n);
    for (auto& x : a) std::cin >> x.id >> x.start >> x.end;
    // TODO: 线性扫描：到期释放、最小空闲寄存器、踢结束最晚者或自己 spill。
    for (auto& x : a) std::cout << x.id << " -> TODO\n";
    return 0;
}
"""

SK_REGALLOC_C = r"""#include <stdio.h>
struct Iv { int id, start, end; };
int main(void) {
    int k, n;
    if (scanf("%d %d", &k, &n) != 2) return 0;
    struct Iv a[256];
    for (int i = 0; i < n; i++) scanf("%d %d %d", &a[i].id, &a[i].start, &a[i].end);
    /* TODO: 线性扫描寄存器分配。 */
    for (int i = 0; i < n; i++) printf("%d -> TODO\n", a[i].id);
    return 0;
}
"""

SK_REGALLOC_PY = r"""import sys

def main() -> None:
    data = sys.stdin.read().split()
    if not data:
        return
    k, n = int(data[0]), int(data[1])
    a = [(int(data[2 + i * 3]), int(data[3 + i * 3]), int(data[4 + i * 3])) for i in range(n)]
    # TODO: 线性扫描寄存器分配。
    for iv in a:
        print(f"{iv[0]} -> TODO")

if __name__ == "__main__":
    main()
"""

SK_REGALLOC_RS = r"""use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();
    let header: Vec<i64> = lines.next().unwrap().unwrap().split_whitespace().map(|s| s.parse().unwrap()).collect();
    let (k, n) = (header[0] as usize, header[1] as usize);
    let mut a: Vec<(i64, i64, i64)> = Vec::new();
    for _ in 0..n {
        let p: Vec<i64> = lines.next().unwrap().unwrap().split_whitespace().map(|s| s.parse().unwrap()).collect();
        a.push((p[0], p[1], p[2]));
    }
    let _ = k;
    // TODO: 线性扫描寄存器分配。
    for iv in &a {
        println!("{} -> TODO", iv.0);
    }
}
"""

SKELETONS = {
    "lv1-lexer": {".cpp": SK_LEXER, ".c": SK_LEXER_C, ".py": SK_LEXER_PY, ".rs": SK_LEXER_RS},
    "lv3-expr": {".cpp": SK_EXPR, ".c": SK_EXPR_C, ".py": SK_EXPR_PY, ".rs": SK_EXPR_RS},
    "lv4-symtab": {".cpp": SK_SYMTAB, ".c": SK_SYMTAB_C, ".py": SK_SYMTAB_PY, ".rs": SK_SYMTAB_RS},
    "lv8-regalloc": {".cpp": SK_REGALLOC, ".c": SK_REGALLOC_C, ".py": SK_REGALLOC_PY, ".rs": SK_REGALLOC_RS},
}


# ---------------------------------------------------------------- 用例

CASES = {
    "lv1-lexer": [
        "int main() {\n  return 0;\n}\n",
        "int x = 0x1F;\nint y = 010;\nint z = 0;\n",
        "int a; // 行注释\n/* 跨行\n块注释 */ int b;\n",
        "a == b != c <= d >= e < f > g && h || i;\np = q + r - s * t / u % v;\n{ } [ ] ( ) ; , !x;\n",
        "int _a1 = 1;\nint iffy = 2;\nwhile (x) { break; }\nconst void* p, q;\n",
    ],
    "lv3-expr": [
        "1\n1 + 2 * 3 - -4\n",
        "1\n(1 + 2) * (3 - 4)\n",
        "2\n10 % 3 + 7 / 2\n2147483647 + 1\n",
        "1\n1 < 2 && 3 >= 3 || 0\n",
        "3\n-(-5) + 10 == 5\n!0 + (4 >= 4)\n6 / 2 % 4 * 3\n",
    ],
    "lv4-symtab": [
        "const int c = 2 + 3;\nint a = c * 2;\n{\n  int a = 7;\n  write a;\n}\nwrite a;\nwrite c;\n",
        "const int a = 3;\nconst int b = a * a + 1;\nint x = b - a;\nwrite b;\nwrite x;\n",
        "int v = 10;\n{\n  {\n    int v = 20;\n    write v;\n  }\n  write v;\n}\nwrite v;\n",
        "int a = -7 / 2;\nint b = -7 % 2;\nwrite a;\nwrite b;\n",
        "int m = 2147483647;\nm = m + 1;\nwrite m;\n",
        "int a = 5;\n{\n  a = a * 3;\n  int b = a + 1;\n  write b;\n}\nwrite a;\n",
    ],
    "lv8-regalloc": [
        "2 3\n1 1 10\n2 2 5\n3 3 8\n",
        "1 2\n1 1 10\n2 2 15\n",
        "4 3\n1 1 2\n2 3 4\n3 5 6\n",
        "2 3\n1 1 5\n2 2 8\n3 6 7\n",
        "2 3\n1 1 10\n2 2 10\n3 3 4\n",
    ],
}


# ---------------------------------------------------------------- 题面（中英逐段对齐）

STATEMENTS = {
"lv1-lexer": {
"title": "Lv1 里程碑：SysY 子集词法分析器",
"statement": """## 题目背景

官方文档 Lv1.2 介绍了一个完整编译器的第一步：把源代码的**字符流**切分成**记号（token）流**，交给语法分析器。这一步叫词法分析，通常用正则规则描述。

## 题目描述

给定一段 SysY 语言子集的源代码，按从左到右、最长匹配的原则输出全部 token，**注释不算 token**。

token 分三类，每行输出一个：`TYPE LEXEME`（类型、空格、原文或值）：

- **`KW`**：关键字，词素为原文。共 9 个：`const`、`int`、`void`、`if`、`else`、`while`、`break`、`continue`、`return`。
- **`IDENT`**：标识符 `[A-Za-z_][A-Za-z0-9_]*`，词素为原文。注意 `iffy`、`whilex` 是标识符，不是关键字。
- **`INT`**：十进制整数（`0` 或非 0 开头的数字串）、八进制（`0` 后跟 `0-7`）、十六进制（`0x`/`0X` 后跟十六进制数字）。**词素输出其十进制数值**：`0x1F` 输出 `31`，`010` 输出 `8`，`0` 输出 `0`。
- **`OP`**：运算符与界符，词素为原文。单字符：`+ - * / % = ! < > ( ) { } [ ] ; ,`；双字符按最长匹配优先：`== != <= >= && ||`。

空白字符（空格、换行、制表符）跳过。`//` 到行尾为行注释；`/*` 到 `*/` 为块注释（可跨行），两者都整体跳过。测试数据保证不含未定义的字符、不含 `0x` 后无十六进制数字、八进制中不含 `8`/`9`。

## 输入格式

一段 SysY 子集源代码（多行，总长不超过 64 KB）。

## 输出格式

每个 token 一行 `TYPE LEXEME`，顺序与源代码出现顺序一致。

## 样例 1

输入：

```text
int x = 0x1F;
```

输出：

```text
KW int
IDENT x
OP =
INT 31
OP ;
```

## 提示

逐字符扫描时，遇到字母/下划线就一口气读完整个单词，再判断是不是关键字；遇到数字先看是不是 `0x`/`0X` 前缀（十六进制），再看 `0` 开头（八进制），否则按十进制读最长数字串。`==`、`<=`、`&&` 这类双字符运算符一定要在单字符之前判断。""",
"statementEn": """## Background

Official documentation section Lv1.2 introduces the first step of a complete compiler: splitting the source **character stream** into a **token stream** for the parser. This step is called lexical analysis, usually described with regular rules.

## Problem

Given the source code of a SysY subset, output all tokens left to right with maximal munch; **comments are not tokens**.

Tokens fall into three categories, one per output line: `TYPE LEXEME` (type, one space, text or value):

- **`KW`**: keywords, lexeme verbatim. There are 9: `const`, `int`, `void`, `if`, `else`, `while`, `break`, `continue`, `return`.
- **`IDENT`**: identifiers `[A-Za-z_][A-Za-z0-9_]*`, lexeme verbatim. Note that `iffy` and `whilex` are identifiers, not keywords.
- **`INT`**: decimal integers (`0` or a digit string not starting with 0), octal (`0` followed by `0-7`), hexadecimal (`0x`/`0X` followed by hex digits). **The lexeme printed is the decimal value**: `0x1F` prints `31`, `010` prints `8`, `0` prints `0`.
- **`OP`**: operators and delimiters, lexeme verbatim. Single characters: `+ - * / % = ! < > ( ) { } [ ] ; ,`; two-character ones match longest first: `== != <= >= && ||`.

Whitespace (spaces, newlines, tabs) is skipped. `//` starts a line comment; `/*` starts a block comment ending at `*/` (may span lines); both are skipped entirely. The test data contains no undefined characters, no `0x` without a following hex digit, and no `8`/`9` inside octal literals.

## Input

Source code of the SysY subset (multiple lines, at most 64 KB total).

## Output

One line `TYPE LEXEME` per token, in source order.

## Sample 1

Input:

```text
int x = 0x1F;
```

Output:

```text
KW int
IDENT x
OP =
INT 31
OP ;
```

## Hints

When scanning character by character, consume the whole word once you see a letter or underscore, then decide whether it is a keyword; for a digit, first check the `0x`/`0X` prefix (hexadecimal), then a leading `0` (octal), otherwise read the longest digit string as decimal. Two-character operators like `==`, `<=`, `&&` must be tested before single characters.""",
},
"lv3-expr": {
"title": "Lv3 里程碑：表达式求值与线性三地址 IR 生成",
"statement": """## 题目背景

官方文档 Lv3 引入了表达式：一元、算术、比较和逻辑运算。你的编译器要能把表达式解析成 AST，再**遍历 AST 生成 Koopa IR**（或任何线性中间表示）。本题直接考这条流水线的两端：递归下降解析求值 + 线性三地址码生成。

## 题目描述

给定一行只含**整数常量**的 SysY 表达式，先输出求值结果，再输出等价的线性三地址 IR。

**文法**（与官方 SysY 一致的优先级，从低到高）：

```ebnf
Exp    ::= LOrExp
LOrExp ::= LAndExp { "||" LAndExp }
LAndExp ::= EqExp { "&&" EqExp }
EqExp  ::= RelExp { ("==" | "!=") RelExp }
RelExp ::= AddExp { ("<" | ">" | "<=" | ">=") AddExp }
AddExp ::= MulExp { ("+" | "-") MulExp }
MulExp ::= UnaryExp { ("*" | "/" | "%") UnaryExp }
UnaryExp ::= ("+" | "-" | "!") UnaryExp | PrimaryExp
PrimaryExp ::= "(" Exp ")" | IntConst
```

**求值语义**：int32 补码回绕（加减乘溢出按 2^32 取模）；除法与取模向零截断（C 语义）；比较、相等、逻辑运算的结果为 `0` 或 `1`；逻辑运算按 C 语义短路求值（本题测试数据保证各子表达式可安全求值，不含除零）。

**IR 规则**（务必逐条照做，判题按字节比对）：

- 每个整数常量生成一行装载指令：`tK = 常量`。
- 每个一元 `-x` / `!x` 生成一行：`tK = - x` 或 `tK = ! x`（`-`/`!` 与操作数之间**一个空格**）；一元 `+x` **不生成任何指令**，直接用 `x` 的结果。
- 每个二元运算生成一行：`tK = a OP b`（`OP` 两侧各一个空格）。
- `tK` 从 `t1` 起按**指令生成顺序**编号；操作数按求值顺序（左操作数先于右操作数）。
- 最后一行固定为 `ret = tK`，`tK` 是整个表达式的结果所在的临时变量。

## 输入格式

第一行一个整数 T（1 ≤ T ≤ 20），表示表达式个数；接下来 T 行，每行一个表达式（长度不超过 1000）。

## 输出格式

每个表达式依次输出：第一行是 int32 十进制求值结果，接下来若干行 IR 指令，最后一行 `ret = tK`。表达式之间不留空行。

## 样例 1

输入：

```text
1
1 + 2 * 3 - -4
```

输出：

```text
11
t1 = 1
t2 = 2
t3 = 3
t4 = t2 * t3
t5 = t1 + t4
t6 = 4
t7 = - t6
t8 = t5 - t7
ret = t8
```

## 提示

递归下降照文法一层层写函数即可（`parse_lor` 调 `parse_land` 调……）；求值和生成 IR 可以在同一次遍历里同时做：每个解析函数返回「值 + 临时变量名」。注意 `-` 既可能是二元减又可能是一元负号，取决于解析位置。""",
"statementEn": """## Background

Official documentation Lv3 introduces expressions: unary, arithmetic, comparison, and logical operations. Your compiler must parse an expression into an AST and then **walk the AST to generate Koopa IR** (or any linear intermediate representation). This problem drills both ends of that pipeline: recursive-descent parsing/evaluation plus linear three-address-code generation.

## Problem

Given one line of SysY expression containing only **integer constants**, first print its value, then print the equivalent linear three-address IR.

**Grammar** (official SysY precedence, lowest to highest):

```ebnf
Exp    ::= LOrExp
LOrExp ::= LAndExp { "||" LAndExp }
LAndExp ::= EqExp { "&&" EqExp }
EqExp  ::= RelExp { ("==" | "!=") RelExp }
RelExp ::= AddExp { ("<" | ">" | "<=" | ">=") AddExp }
AddExp ::= MulExp { ("+" | "-") MulExp }
MulExp ::= UnaryExp { ("*" | "/" | "%") UnaryExp }
UnaryExp ::= ("+" | "-" | "!") UnaryExp | PrimaryExp
PrimaryExp ::= "(" Exp ")" | IntConst
```

**Evaluation semantics**: int32 two's-complement wraparound (+, -, * overflow mod 2^32); division and modulo truncate toward zero (C semantics); comparisons, equality, and logical operations yield `0` or `1`; logical operators short-circuit per C semantics (the test data guarantees every subexpression is safe to evaluate—no division by zero).

**IR rules** (follow them literally; judging is byte-exact):

- Each integer constant emits one load instruction: `tK = constant`.
- Each unary `-x` / `!x` emits one line: `tK = - x` or `tK = ! x` (**one space** between the operator and its operand); unary `+x` emits **no instruction**—use the result of `x` directly.
- Each binary operation emits one line: `tK = a OP b` (one space on each side of `OP`).
- `tK` are numbered from `t1` in **instruction generation order**; operands in evaluation order (left before right).
- The last line is always `ret = tK`, where `tK` holds the value of the whole expression.

## Input

Line 1: an integer T (1 ≤ T ≤ 20), the number of expressions; then T lines, each one expression (length at most 1000).

## Output

For each expression in order: the int32 decimal value on the first line, then the IR instructions, then the final `ret = tK`. No blank lines between expressions.

## Sample 1

Input:

```text
1
1 + 2 * 3 - -4
```

Output:

```text
11
t1 = 1
t2 = 2
t3 = 3
t4 = t2 * t3
t5 = t1 + t4
t6 = 4
t7 = - t6
t8 = t5 - t7
ret = t8
```

## Hints

Write recursive descent with one function per grammar level (`parse_lor` calls `parse_land` which calls …); evaluation and IR generation can happen in the same pass—each parse function returns "value + temp name". Beware that `-` is a binary minus or a unary negation depending on parse position.""",
},
"lv4-symtab": {
"title": "Lv4–5 里程碑：嵌套作用域符号表与常量传播",
"statement": """## 题目背景

官方文档 Lv4 要求编译器维护一个符号表（常量与变量），Lv5.1 进一步要求**作用域嵌套**：进入代码块新建一层符号表、退出时删除、只在当前层插入、查询时从当前层向上找。本题把这两步合成一个可自动判题的求值器。

## 题目描述

实现一个迷你 SysY 程序的静态求值器：解析声明与赋值，维护嵌套作用域的符号表，对常量做传播，按 `write` 语句输出变量值。

**语句集合**（每条语句独占一行，子语句不嵌套在行内）：

- `const int <名字> = <表达式>;` —— 常量声明，初值必须是编译期可求值的常量表达式（可引用此前声明的常量）。常量不可再赋值。
- `int <名字>;` —— 变量声明（初值 0）。
- `int <名字> = <表达式>;` —— 变量声明并初始化。
- `<名字> = <表达式>;` —— 赋值，名字按作用域解析。
- `{` / `}` —— 进入 / 退出一个块作用域（可任意嵌套；最外层是全局作用域）。
- `write <名字>;` —— 输出该名字在**当前作用域链**上的值，十进制、一行一个。

**表达式**：非负整数常量、名字（常量或变量）、`+ - * / %`、括号、一元 `+`/`-`。语义为 int32 补码回绕；除法、取模向零截断。

**作用域规则**：内层块可以声明与外层同名的新变量（遮蔽）；退出块后恢复外层绑定；同一层内不重名（测试数据保证）。未初始化的变量初值为 0；测试数据不会读未定义的名字。

## 输入格式

一个迷你 SysY 程序（行数 ≤ 2000，每行 ≤ 200 字符）。

## 输出格式

每个 `write` 一行：该名字当时的 int32 十进制值。

## 样例 1

输入：

```text
const int c = 2 + 3;
int a = c * 2;
{
  int a = 7;
  write a;
}
write a;
write c;
```

输出：

```text
7
10
5
```

样例解释：块内声明了新的 `a`（遮蔽外层，值为 7）；退出块后 `write a` 取外层的 `a`（`c * 2` = 10）；`c` 是常量 5。

## 提示

符号表用一个栈：每层一张名字 → 值的表；`{` 压栈、`}` 弹栈；插入永远在栈顶那层；查找从栈顶向下。常量传播不是「替换文本」，而是在求值时直接取常量表里的值。块内 `a = a * 3;`（块外声明过 `a`）改的是外层的 `a`——遮蔽只发生在「声明」时。""",
"statementEn": """## Background

Official documentation Lv4 asks your compiler to maintain a symbol table (constants and variables), and Lv5.1 further requires **nested scopes**: push a new table on block entry, pop on exit, insert only into the current level, and search from the current level upward. This problem combines the two steps into an auto-graded evaluator.

## Problem

Implement a static evaluator for a mini-SysY program: parse declarations and assignments, maintain a nested-scope symbol table, propagate constants, and print values on `write` statements.

**Statement set** (one statement per line; no sub-statements inline):

- `const int <name> = <expr>;` — constant declaration; the initializer must be a compile-time constant expression (may reference previously declared constants). Constants cannot be reassigned.
- `int <name>;` — variable declaration (initial value 0).
- `int <name> = <expr>;` — variable declaration with initializer.
- `<name> = <expr>;` — assignment; the name is resolved through the scope chain.
- `{` / `}` — enter / leave a block scope (arbitrarily nested; the outermost is the global scope).
- `write <name>;` — print the value of the name on the **current scope chain**, decimal, one per line.

**Expressions**: non-negative integer constants, names (constants or variables), `+ - * / %`, parentheses, unary `+`/`-`. Semantics: int32 two's-complement wraparound; division and modulo truncate toward zero.

**Scoping rules**: an inner block may declare a new variable with the same name as an outer one (shadowing); leaving the block restores the outer binding; no duplicate names within one level (guaranteed by the test data). Uninitialized variables start at 0; the test data never reads an undefined name.

## Input

A mini-SysY program (≤ 2000 lines, each ≤ 200 characters).

## Output

One line per `write`: the int32 decimal value of the name at that moment.

## Sample 1

Input:

```text
const int c = 2 + 3;
int a = c * 2;
{
  int a = 7;
  write a;
}
write a;
write c;
```

Output:

```text
7
10
5
```

Explanation: the block declares a new `a` (shadowing the outer one, value 7); after the block, `write a` reads the outer `a` (`c * 2` = 10); `c` is the constant 5.

## Hints

Use a stack for the symbol table: one name → value map per level; push on `{`, pop on `}`; insert always into the top level; search from the top downward. Constant propagation is not "text substitution"—when evaluating, just fetch the value from the constant's entry. Inside a block, `a = a * 3;` (with `a` declared outside) modifies the *outer* `a`—shadowing happens only at declaration.""",
},
"lv8-regalloc": {
"title": "Lv8–9 里程碑：线性扫描寄存器分配",
"statement": """## 题目背景

官方文档 Lv9+「寄存器分配」一节介绍了把虚拟寄存器映射到有限物理寄存器的经典算法：**线性扫描**（Linear Scan，Poletto & Sarkar 1999）。图着色更优但太慢，线性扫描一趟扫完活跃区间即可，是 JIT（如 LLVM 的贪心寄存器分配前身）与课程后半程优化的基础。

## 题目描述

给定 k 个物理寄存器（编号 `r0` 到 `r{k-1}`）和 n 条**活跃区间**（闭区间 `[start, end]`，按 start 递增给出），按线性扫描算法为每条区间分配寄存器或溢出（spill）。**算法每一步都必须照下面的规则执行，判题逐字节比对输出。**

维护一个**活跃列表 active**（当前占用寄存器的区间，按结束时间升序；结束时并列的按输入 id 升序）。按顺序处理每条区间 i：

1. **到期释放**：把 active 里所有 `end < i.start` 的区间移出 active，并释放它们占用的寄存器。
2. **分配**：若存在空闲寄存器，把**编号最小**的空闲寄存器分给 i，i 进 active。
3. **溢出**：若没有空闲寄存器，取 active 里**结束时间最晚**的区间 victim（active 末尾）：
   - 若 `victim.end > i.end`：victim 被溢出（spill），i 继承 victim 的寄存器并进 active；
   - 否则：i 自己被溢出（spill），不进 active，active 不变。

## 输入格式

第一行 `k n`（1 ≤ k ≤ 32，1 ≤ n ≤ 1000）；接下来 n 行每行 `id start end`（1 ≤ id ≤ n 互不相同，0 ≤ start ≤ end ≤ 10^9，区间按 start 递增给出，start 相同时按输入顺序）。

## 输出格式

按**输入顺序**输出 n 行：分配到寄存器的行输出 `id -> rX`（X 为寄存器编号）；被溢出的输出 `id -> spill`。

## 样例 1

输入：

```text
2 3
1 1 10
2 2 5
3 3 8
```

输出：

```text
1 -> spill
2 -> r1
3 -> r0
```

样例解释：1 得 r0；2 得 r1；处理 3 时无空闲，victim 是结束最晚的 1（end 10 > 8），1 被溢出、3 继承 r0。

## 提示

区间按 start 有序是线性扫描的前提（输入已保证）；「到期释放」用 active 按 end 有序这一不变量一趟完成；被溢出的 victim 拿不到新寄存器（真实编译器会把它 spill 到栈上，本题只要求标 `spill`）。注意：先释放再分配——同一条新区间可能复用刚释放的低位寄存器。""",
"statementEn": """## Background

The "Register Allocation" section of Lv9+ in the official documentation introduces the classic algorithm that maps virtual registers onto a finite set of physical registers: **linear scan** (Poletto & Sarkar, 1999). Graph coloring is better but slow; linear scan sweeps the live intervals once, and it underlies JITs (the ancestor of LLVM's greedy allocator) and the course's later optimizations.

## Problem

Given k physical registers (numbered `r0` through `r{k-1}`) and n **live intervals** (closed intervals `[start, end]`, given in increasing start order), allocate a register to each interval or spill it, following the linear-scan algorithm. **Execute every step exactly as specified; judging is byte-exact.**

Maintain an **active list** (intervals currently holding registers, ordered by increasing end time; ties by increasing input id). Process each interval i in order:

1. **Expire**: remove every interval in active with `end < i.start` from active and free their registers.
2. **Allocate**: if a register is free, give interval i the **lowest-numbered** free register and add i to active.
3. **Spill**: if no register is free, let victim be the interval in active with the **latest end time** (the tail of active):
   - if `victim.end > i.end`: victim is spilled, i inherits victim's register and joins active;
   - otherwise i itself is spilled (no register) and active is unchanged.

## Input

Line 1: `k n` (1 ≤ k ≤ 32, 1 ≤ n ≤ 1000); then n lines `id start end` (1 ≤ id ≤ n, all distinct; 0 ≤ start ≤ end ≤ 10^9; intervals given in increasing start order, ties in input order).

## Output

n lines in **input order**: `id -> rX` for an allocated register, `id -> spill` for a spilled interval.

## Sample 1

Input:

```text
2 3
1 1 10
2 2 5
3 3 8
```

Output:

```text
1 -> spill
2 -> r1
3 -> r0
```

Explanation: 1 gets r0; 2 gets r1; when 3 arrives no register is free, victim is 1 (latest end, 10 > 8), so 1 is spilled and 3 inherits r0.

## Hints

Intervals sorted by start are the precondition of linear scan (the input guarantees it); the "expire" step is one sweep thanks to the invariant that active is sorted by end; a spilled victim never gets another register (a real compiler would spill it to the stack—here marking `spill` is enough). Remember: expire before allocate—a new interval may reuse a low-numbered register just freed.""",
},
}

HINTS = {
    "lv1-lexer": [
        "先写一个「读一个 token」的函数：跳过空白和注释，看首字符决定类别（字母/下划线 → 单词；数字 → 数字；其他 → 运算符），主循环反复调用直到文件结束。",
        "数字的三种进制：`0x`/`0X` 前缀按 16 进制累加；`0` 后跟 0-7 按 8 进制；其余按 10 进制。输出前算好十进制值。注释要单独处理：`//` 跳到换行，`/*` 找到下一个 `*/`（可能跨行）。",
        "伪代码：`while 未到末尾: 跳空白; 若 '/' 且下一个是 '/' → 跳到行尾; 若 '/' 且下一个是 '*' → 找 '*/'; 若字母/下划线 → 读整个单词, 在 9 个关键字里查表定 KW/IDENT; 若数字 → 定进制读值输出 INT; 否则先试双字符运算符再试单字符。",
    ],
    "lv3-expr": [
        "把文法直接翻译成函数：每个非终结符一个函数，返回 (值, 临时变量名) 二元组；表达式函数里循环吃同优先级的运算符。",
        "生成指令和求值同步做：叶子常量 `tK = 常量`；二元运算先递归左、再递归右，然后 `tK = 左 OP 右`。一元 `-`/`!` 也占一个新临时变量，一元 `+` 直接透传。",
        "注意 `- -4`：第一个 `-` 是二元减号（在 AddExp 里），第二个才是一元负号（在 UnaryExp 里）；求值用 int32（`int32_t`），溢出自然回绕。",
    ],
    "lv4-symtab": [
        "先做词法：把每行切成 token（`;`、`{`、`}` 单独成 token），再写一个表达式递归下降求值器（只需要 + - * / % 和括号、一元 ±）。",
        "符号表 = 栈 of 字典；`{` 压入空字典，`}` 弹出；声明插栈顶，查找从栈顶向下；给每个符号记 is_const，赋值时校验。",
        "常量传播：求值遇到名字时直接取表里的值（常量和变量都一样取值）；int32 回绕用 `int32_t` 强转或 `(int32_t)((uint32_t)a + (uint32_t)b)`。",
    ],
    "lv8-regalloc": [
        "区间已按 start 排好，一趟循环即可；关键是维护 active 的有序性（每次插入后按 (end, id) 重排）。",
        "释放（expire）要在分配之前做：`end < i.start` 才释放——闭区间端点相等（end == start）说明还活跃，不能释放。空闲寄存器取最小编号。",
        "溢出分支：比较 active 末尾（结束最晚者）和当前区间的 end；严格大于才踢它（`>`，等于时当前者自己 spill）。",
    ],
}

KNOWLEDGE = {
    "lv1-lexer": [{"label": "Lv1.2 词法/语法分析初见", "href": "/courses/pku-compilers/learn/lv1-lexer-parser"}],
    "lv3-expr": [{"label": "Lv3.1 一元表达式", "href": "/courses/pku-compilers/learn/lv3-unary"},
                  {"label": "Lv3.2 算术表达式", "href": "/courses/pku-compilers/learn/lv3-arithmetic"}],
    "lv4-symtab": [{"label": "Lv4.1 常量", "href": "/courses/pku-compilers/learn/lv4-const"},
                    {"label": "Lv5.1 实现（作用域嵌套）", "href": "/courses/pku-compilers/learn/lv5-implementing"}],
    "lv8-regalloc": [{"label": "Lv9+ 寄存器分配", "href": "/courses/pku-compilers/learn/adv-reg-alloc"}],
}

EXPLAIN = {
    "lv1-lexer": "本题就是 Lv1.2 里 lexer 的可运行版。真实编译器里词法分析通常用工具生成（如 flex、 logos、logos（Swift）），但手写一遍扫描循环能让你彻底掌握「最长匹配 + 前缀分类」这两个核心概念；八进制/十六进制的处理也和 C 标准一致（`0x1F` 是 31、`010` 是 8）。",
    "lv3-expr": "IR 的临时变量编号顺序就是后序遍历（左 → 右 → 根）的顺序；官方文档 Lv3 各节给你的 Koopa IR 比这里的 TAC 更结构化（基本块、符号），但「左值先算、运算产生新值」的纪律是一样的。短路求值需要控制流（Lv6.2），本题用「不含除零」的测试数据绕开了这一点。",
    "lv4-symtab": "栈式符号表就是官方文档 Lv5.1 说的「作用域嵌套」的实现；常量传播（Lv4.1）在求值器里表现为「常量名字直接查值」。真实编译器还要求检测重定义、检查常量初始化表达式是否编译期可求值——本题的测试数据把这些都保证为合法。",
    "lv8-regalloc": "线性扫描的三个不变量：区间按 start 有序、active 按 end 有序、寄存器分配取最小编号空闲者。它与图着色的差别在溢出决策的局部性——只看当前区间和 active 的末端。真实实现（如官方文档推荐你阅读的 LLVM regalloc）还有溢出权重（spill weight）、活跃区间拆分等改进。",
}

ITEMS = {
    "lv1-lexer": "hw-lv1-lexer",
    "lv3-expr": "hw-lv3-expr",
    "lv4-symtab": "hw-lv4-symtab",
    "lv8-regalloc": "hw-lv8-regalloc",
}


# ---------------------------------------------------------------- 生成

def compile_ref(name):
    src = os.path.join(REFS, name + ".cpp")
    bin_path = os.path.join(REFS, name)
    if not os.path.exists(src):
        raise SystemExit("参考解缺失：%s" % src)
    subprocess.run(["g++", "-O2", "-std=c++17", "-o", bin_path, src], check=True)
    return bin_path


def run_ref(bin_path, stdin):
    r = subprocess.run([bin_path], input=stdin, capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        raise SystemExit("参考解运行失败（%s）：%s" % (bin_path, r.stderr[:500]))
    return r.stdout


def main():
    if not os.path.isdir(REFS):
        raise SystemExit("参考解目录缺失：%s（参考解不进公开仓库）" % REFS)

    problems = {}
    for pid in ("lv1-lexer", "lv3-expr", "lv4-symtab", "lv8-regalloc"):
        bin_path = compile_ref(pid)
        cases = []
        for i, stdin in enumerate(CASES[pid]):
            out = run_ref(bin_path, stdin)
            cases.append({"input": stdin, "output": out})
        st = STATEMENTS[pid]
        problems[pid] = {
            "format": "hiana-problem@1",
            "id": pid,
            "title": st["title"],
            "titleEn": {"lv1-lexer": "Lv1 Milestone: SysY-Subset Lexer",
                        "lv3-expr": "Lv3 Milestone: Expression Evaluation and Linear Three-Address IR",
                        "lv4-symtab": "Lv4-5 Milestone: Nested-Scope Symbol Table and Constant Propagation",
                        "lv8-regalloc": "Lv8-9 Milestone: Linear-Scan Register Allocation"}[pid],
            "kind": "io",
            "languages": LANGS,
            "difficulty": "medium" if pid != "lv8-regalloc" else "hard",
            "source": "https://pku-minic.github.io/online-doc/#/",
            "license": "题目改编自北京大学编译原理实践课程官方文档（pku-minic/online-doc，© MaxXing，CC BY-NC-SA 4.0）的对应章节，由海纳协会改编为输入输出题；测试数据由参考解实跑得出。",
            "statement": st["statement"],
            "statementEn": st["statementEn"],
            "editable": ["main.cpp", "main.c", "main.py", "main.rs"],
            "focus": {"file": "main.cpp"},
            "tests": {"kind": "io", "cases": cases, "compare": "exact"},
            "timeMs": 2000,
            "memoryMb": 256,
            "knowledge": KNOWLEDGE[pid],
            "hints": HINTS[pid],
            "explain": EXPLAIN[pid],
            "tags": ["词法分析" if pid == "lv1-lexer" else "语法分析" if pid == "lv3-expr" else "语义分析" if pid == "lv4-symtab" else "寄存器分配"],
        }

    for pid, problem in problems.items():
        d = os.path.join(OUT, pid)
        os.makedirs(os.path.join(d, "files"), exist_ok=True)
        for ext in (".cpp", ".c", ".py", ".rs"):
            with open(os.path.join(d, "files", "main" + ext), "w", encoding="utf8") as f:
                f.write(SKELETONS[pid][ext])
        assignment = {
            "format": "hiana-assignment@1",
            "course": "pku-compilers",
            "id": pid,
            "title": problem["title"].split("：", 1)[1],
            "semester": "fa23",
            "source": "https://pku-minic.github.io/online-doc/#/",
            "license": ("题目与判题规则改编自官方在线文档（pku-minic/online-doc，文档 v2.0.0，© MaxXing，"
                        "CC BY-NC-SA 4.0，semester 字段按文档 v2.0.0 对应的 2023 学年填写）；"
                        "仅供协会内部学习交流，中文题面 海纳协会"),
            "item": ITEMS[pid],
            "repoDir": "hw/" + pid,
            "intro": ("这是把课程里程碑浓缩成的一站内编程题（官方文档的对应章节见题目背景）。"
                      "四种语言任选其一：编辑器里直接写对应语言的 `main.*`，提交后在沙箱里真实编译运行、逐字节比对输出。"
                      "测试数据不含超出题面的非法输入。"),
            "problems": [problem],
        }
        with open(os.path.join(d, "assignment.json"), "w", encoding="utf8") as f:
            json.dump(assignment, f, ensure_ascii=False, indent=1)
        print("生成 %s：%d 用例" % (pid, len(cases)))

    print("pku-compilers 4 份作业包生成完成 → content/oj/assignments/pku-compilers/")


if __name__ == "__main__":
    main()
