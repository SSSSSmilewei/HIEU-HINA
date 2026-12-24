> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# SysY Language Specification

> **Note:** The official language definition of SysY can be found [here](https://gitlab.eduxiji.net/csc1/nscscc/compiler2021/-/blob/main/SysY%E8%AF%AD%E8%A8%80%E5%AE%9A%E4%B9%89.pdf).
<br><br>
The SysY language used in the compiler practice course differs slightly from the official definition: the SysY of the practice course is backward compatible with the official definition.

## Grammar Definition

The grammar of the SysY language is expressed in Extended Backus-Naur Form (EBNF), where:

* The symbol `[...]` indicates that the item enclosed in square brackets can be repeated 0 or 1 times.
* The symbol `{...}` indicates that the item enclosed in curly braces can be repeated 0 or more times.
* A terminal is a string enclosed in double quotes, or an uppercase token such as `IDENT`, `INT_CONST`. All others are nonterminals.

The grammar of the SysY language is given as follows, where `CompUnit` is the start symbol:

```ebnf
CompUnit      ::= [CompUnit] (Decl | FuncDef);

Decl          ::= ConstDecl | VarDecl;
ConstDecl     ::= "const" BType ConstDef {"," ConstDef} ";";
BType         ::= "int";
ConstDef      ::= IDENT {"[" ConstExp "]"} "=" ConstInitVal;
ConstInitVal  ::= ConstExp | "{" [ConstInitVal {"," ConstInitVal}] "}";
VarDecl       ::= BType VarDef {"," VarDef} ";";
VarDef        ::= IDENT {"[" ConstExp "]"}
                | IDENT {"[" ConstExp "]"} "=" InitVal;
InitVal       ::= Exp | "{" [InitVal {"," InitVal}] "}";

FuncDef       ::= FuncType IDENT "(" [FuncFParams] ")" Block;
FuncType      ::= "void" | "int";
FuncFParams   ::= FuncFParam {"," FuncFParam};
FuncFParam    ::= BType IDENT ["[" "]" {"[" ConstExp "]"}];

Block         ::= "{" {BlockItem} "}";
BlockItem     ::= Decl | Stmt;
Stmt          ::= LVal "=" Exp ";"
                | [Exp] ";"
                | Block
                | "if" "(" Exp ")" Stmt ["else" Stmt]
                | "while" "(" Exp ")" Stmt
                | "break" ";"
                | "continue" ";"
                | "return" [Exp] ";";

Exp           ::= LOrExp;
LVal          ::= IDENT {"[" Exp "]"};
PrimaryExp    ::= "(" Exp ")" | LVal | Number;
Number        ::= INT_CONST;
UnaryExp      ::= PrimaryExp | IDENT "(" [FuncRParams] ")" | UnaryOp UnaryExp;
UnaryOp       ::= "+" | "-" | "!";
FuncRParams   ::= Exp {"," Exp};
MulExp        ::= UnaryExp | MulExp ("*" | "/" | "%") UnaryExp;
AddExp        ::= MulExp | AddExp ("+" | "-") MulExp;
RelExp        ::= AddExp | RelExp ("<" | ">" | "<=" | ">=") AddExp;
EqExp         ::= RelExp | EqExp ("==" | "!=") RelExp;
LAndExp       ::= EqExp | LAndExp "&&" EqExp;
LOrExp        ::= LAndExp | LOrExp "||" LAndExp;
ConstExp      ::= Exp;
```

where the meanings of the symbols are as follows:

| Symbol      | Meaning       | Symbol        | Meaning       |
| ---         | ---           | ---           | ---           |
| CompUnit    | Compilation unit | Decl       | Declaration   |
| ConstDecl   | Constant declaration | BType  | Basic type    |
| ConstDef    | Constant definition | ConstInitVal | Constant initial value |
| VarDecl     | Variable declaration | VarDef | Variable definition |
| InitVal     | Variable initial value | FuncDef | Function definition |
| FuncType    | Function type | FuncFParams   | Function formal parameter list |
| FuncFParam  | Function formal parameter | Block | Statement block |
| BlockItem   | Statement block item | Stmt    | Statement     |
| Exp         | Expression    | LVal          | Lvalue expression |
| PrimaryExp  | Primary expression | Number   | Numeric value |
| UnaryExp    | Unary expression | UnaryOp     | Unary operator |
| FuncRParams | Function actual parameter list | MulExp | Multiplication/division/modulo expression |
| AddExp      | Addition/subtraction expression | RelExp | Relational expression |
| EqExp       | Equality expression | LAndExp | Logical AND expression |
| LOrExp      | Logical OR expression | ConstExp | Constant expression |

Note that:

* `Exp`: The types of expressions in SysY are all `int`. When `Exp` appears in a position representing a conditional judgment (e.g., `if` and `while`), the expression is false when its value is 0 and true when it is non-zero.
* `ConstExp`: The `IDENT` used therein must be a constant.

## Terminal Characteristics of the SysY Language

### Identifiers

The specification of identifiers `IDENT` (identifier) in the SysY language is as follows:

```ebnf
identifier ::= identifier-nondigit
             | identifier identifier-nondigit
             | identifier digit;
```

where `identifier-nondigit` is an underscore, a lowercase English letter, or an uppercase English letter; `digit` is a digit from 0 to 9.

For other information, please refer to [ISO/IEC 9899](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1124.pdf), page 51, for the definition of identifiers.

For **identifiers** with the same name, SysY has the following conventions:

* The scopes of global variables and local variables may overlap; in the overlapping part, the local variable takes precedence.
* The scopes of local variables with the same name must not overlap.
* A variable name may be the same as a function name.

### Numeric constants

In the SysY language, numeric constants can be integer constants `INT_CONST` (integer-const), specified as follows:

```ebnf
integer-const       ::= decimal-const
                      | octal-const
                      | hexadecimal-const;
decimal-const       ::= nonzero-digit
                      | decimal-const digit;
octal-const         ::= "0"
                      | octal-const octal-digit;
hexadecimal-const   ::= hexadecimal-prefix hexadecimal-digit
                      | hexadecimal-const hexadecimal-digit;
hexadecimal-prefix  ::= "0x" | "0X";
```

where `nonzero-digit` is a digit from 1 to 9; `octal-digit` is a digit from 0 to 7; `hexadecimal-digit` is a digit from 0 to 9, or an uppercase/lowercase letter from a to f.

The range of numeric constants is $[0, 2^{31} - 1]$, excluding the negative sign.

For other information, please refer to [ISO/IEC 9899](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1124.pdf), page 54, for the definition of integer constants; on this basis, ignore all suffixes.

### Comments

The specification of comments in the SysY language is consistent with that of the C language, as follows:

* Single-line comment: starts with the sequence `//` and ends at the newline character, not including the newline character.
* Multi-line comment: starts with the sequence `/*` and ends when `*/` first appears, including the `*/` at the end.

For other information, please refer to [ISO/IEC 9899](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1124.pdf), page 66, for the definition of comments.

## Semantic Constraints

The set of programs that conform to the [grammar definition](https://pku-minic.github.io/online-doc/#/misc-app-ref/sysy-spec?id=%e6%96%87%e6%b3%95%e5%ae%9a%e4%b9%89) is a superset of the set of valid SysY language programs. Below, we further present the semantic constraints of the SysY language.

### Compilation Unit

```ebnf
CompUnit ::= [CompUnit] (Decl | FuncDef);
Decl ::= ConstDecl | VarDecl;
```

1. A SysY program consists of a single file, and the file content corresponds to `CompUnit` in the EBNF representation. In that `CompUnit`, there must exist exactly one `FuncDef` (function definition) with the identifier `main`, no parameters, and return type `int`. The `main` function is the entry point of the program.
2. The top-level variable/constant declaration statements of `CompUnit` (corresponding to `Decl`) and function definitions (corresponding to `FuncDef`) must not repeatedly define identifiers with the same name (`IDENT`), even if the identifiers have different types.
3. The scope of a variable/constant/function declaration in `CompUnit` starts at the declaration and extends to the end of the file.

### Constant Definitions

```ebnf
ConstDef ::= IDENT {"[" ConstExp "]"} "=" ConstInitVal;
```

1. `ConstDef` is used to define symbolic constants. `IDENT` in `ConstDef` is the identifier of the constant; after `IDENT` and before `=` is the optional definition part of the array dimensions and the length of each dimension, and after `=` is the initial value.
2. When the definition part of the array dimensions and the length of each dimension in `ConstDef` does not exist, it indicates defining a single constant. In this case, the right side of `=` must be a single initial numeric value.
3. When the definition part of the array dimensions and the length of each dimension in `ConstDef` exists, it indicates defining an array. Its semantics are consistent with the C language; for example, `[2][8/2][1*3]` represents a three-dimensional array, the lengths of the first to third dimensions are 2, 4, and 3, respectively, and the lower bound of each dimension is numbered starting from 0. The `ConstExp` representing the length of each dimension in `ConstDef` must all be evaluable at compile time to non-negative integers. When declaring an array in SysY, the length of each dimension must be explicitly given and is not allowed to be unknown.
4. When `ConstDef` defines an array, `ConstInitVal` on the right side of `=` denotes a constant initializer. `ConstExp` in `ConstInitVal` is an expression of type `int` that can be evaluated at compile time, and it may reference already defined symbolic constants.
5. The `ConstInitVal` initializer must be one of the following three cases (Note: an initial value of type ⟦

For example, the declarations and initializations of the following constants `a` through `e` are all legal:

```c
const int a[4][2] = {};
const int b[4][2] = {1, 2, 3, 4, 5, 6, 7, 8};
const int c[4][2] = {{1, 2}, {3, 4}, 5, 6, 7, 8};
const int d[4][2] = {1, 2, {3}, {5}, 7 , 8};
const int e[4][2] = {{1, 2}, {3, 4}, {5, 6}, {7, 8}};
```

> **Warning:** The definition of "constant" in SysY differs somewhat from that in C: in SysY, all constants must be computable at compile time; whereas a constant in C only means that this value cannot be modified.
<br><br>
Constants in SysY are conceptually closer to `constexpr` in C++ or compile-time constants defined in Rust using `const`.

### Variable definition

```ebnf
VarDef ::= IDENT {"[" ConstExp "]"}
         | IDENT {"[" ConstExp "]"} "=" InitVal;
```

1. `VarDef` is used to define variables. When it does not contain `=` and an initial value, its actual initial value at runtime is undefined.
2. When the definition part of the array dimensions and the length of each dimension of `VarDef` is absent, it indicates the definition of a single variable; when present, similar to `ConstDef`, it indicates the definition of a multi-dimensional array. (See point 2 of `ConstDef`)
3. When `VarDef` contains `=` and an initial value, the structures of `InitVal` and `CostInitVal` on the right side of `=` are required to be the same; the only difference is that the expression in `ConstInitVal` is an `ConstExp` constant expression, while the expression in `InitVal` can be any `Exp` valid in the current context.
4. The `ConstExp` representing the length of each dimension in `VarDef` must be evaluable to a non-negative integer, but in `InitVal`
the initial value, namely `Exp`, can reference variables. For example, the initialization expression `d[2][1]` of the following variable `e`.

```c
int a[4][2] = {};
int b[4][2] = {1, 2, 3, 4, 5, 6, 7, 8};
int c[4][2] = {{1, 2}, {3, 4}, 5, 6, 7, 8};
int d[4][2] = {1, 2, {3}, {5}, 7 , 8};
int e[4][2] = {{d[2][1], c[2][1]}, {3, 4}, {5, 6}, {7, 8}};
```

### Initial value

```ebnf
ConstInitVal ::= ConstExp | "{" [ConstInitVal {"," ConstInitVal}] "}";
InitVal ::= Exp | "{" [InitVal {"," InitVal}] "}";
```

1. The initial value expression specified in a global variable declaration must be a constant expression.
2. For a local variable that is not explicitly initialized, its value is indeterminate; while for a global variable that is not explicitly initialized, its (element) values are all initialized to 0.
3. The initial value specified in a constant or variable declaration must be consistent with the type of that constant or variable. The following forms of `VarDef`/`ConstDef` do not satisfy the SysY semantic constraints:

```c
a[4] = 4;
a[2] = {{1,2}, 3};
a = {1,2,3};
```

### Function Formal Parameters and Actual Arguments

```ebnf
FuncFParam ::= BType IDENT ["[" "]" {"[" ConstExp "]"}];
FuncRParams ::= Exp {"," Exp};
```

1. `FuncFParam` defines a formal parameter of a function. When the optional part following `IDENT` is present, it indicates defining a formal parameter of array type.
2. When `FuncFParam` is an array, the length of its first dimension is omitted (represented by square brackets `[]`), while the lengths of the subsequent dimensions need to be specified with expressions, and their lengths must be constants.
3. The syntax of function actual arguments is `Exp`. For parameters of type `int`, the pass-by-value rule is followed; for parameters of array type, the formal parameter receives the address of the actual argument array, and thereafter the elements in the actual argument array can be accessed indirectly through the address.
4. For multi-dimensional arrays, we can pass a part of them to a formal parameter array. For example, if there is an array definition `int a[4][3]`, then `a[1]` is a one-dimensional array containing three elements, and `a[1]` can be used as an actual argument and passed to a formal parameter of type `int[]`.

### Function Definition

```ebnf
FuncDef ::= FuncType IDENT "(" [FuncFParams] ")" Block;
```

1. `FuncDef` represents a function definition. The `FuncType` in it specifies the return type of the function.
    * When the return type is `int`, all branches within the function should contain a `return` statement with `Exp`. The return value of a branch that does not contain a `return` statement is undefined.
    * When the return value type is `void`, only `return` statements without a return value can appear in the function.
2. Each formal parameter declaration (`FuncFParam`) in the formal parameter list (`FuncFParams`) in `FuncDef` is used to declare a parameter of type `int`, or a multi-dimensional array whose element type is `int`. For the semantics of `FuncFParam`, see the preceding text.

### Statement Block

```ebnf
Block ::= "{" {BlockItem} "}";
BlockItem ::= Decl | Stmt;
```

1. `Block` represents a statement block. A statement block creates a scope, and the lifetime of variables declared within the statement block is within that statement block.
2. Within a statement block, a variable or constant with the same name as one outside the statement block can be defined again (via the `Decl` statement); its scope starts from the definition and ends at the end of the statement block, and it shadows the variable or constant with the same name outside the statement block.

### Statements

```ebnf
Stmt ::= LVal "=" Exp ";"
       | [Exp] ";"
       | Block
       | "if" "(" Exp ")" Stmt ["else" Stmt]
       | "while" "(" Exp ")" Stmt
       | "break" ";"
       | "continue" ";"
       | "return" [Exp] ";";
```

1. `if`-type statements in `Stmt` follow the nearest-match principle.
2. A single `Exp` can serve as `Stmt`. `Exp` will be evaluated, and the resulting value will be discarded.

### Lvalue Expressions

```ebnf
LVal ::= IDENT {"[" Exp "]"};
```

1. `LVal` represents an expression with an lvalue, which can be a variable or an array element.
2. When `LVal` represents an array, the number of square brackets must be the same as the number of dimensions of the array variable (i.e., locate to an element). If the array represented by `LVal` participates in a function call as an array argument, the number of square brackets for the array may not be the same as the number of dimensions (see [Function Parameters and Arguments](https://pku-minic.github.io/online-doc/#/misc-app-ref/sysy-spec?id=%E5%87%BD%E6%95%B0%E5%BD%A2%E5%8F%82%E4%B8%8E%E5%AE%9E%E5%8F%82)).
3. When `LVal` represents a single variable, the following square brackets must not appear.

### Expressions

```ebnf
Exp ::= LOrExp;
...
```

1. `Exp` represents an expression of type `int` in SysY. When `Exp` appears in a position representing a conditional judgment (e.g., `if` and `while`), the expression is false when its value is 0 and true when it is non-zero.
2. For `LOrExp`, when either of its left and right operands is non-zero, the value of the expression is 1; otherwise, it is 0. For `LAndExp`, when either of its left and right operands is 0, the value of the expression is 0; otherwise, it is 1. Both of the above expressions satisfy the short-circuit evaluation rules in C.
3. `LVal` must be a variable or constant that has been defined before this `Exp` statement in the current scope. The `LVal` on the left side of the assignment sign must be a variable.
4. A function call has the form `IDENT "(" FuncRParams ")"`, where `FuncRParams` represents actual arguments. The types and number of actual arguments must exactly match the formal parameters of the function definition corresponding to `IDENT`.
5. The precedence and associativity of operators in SysY are consistent with those in C. The SysY grammar defined in the previous section has already reflected the definitions of precedence and associativity.

### Evaluation Order

In SysY, the following three examples may occur in which evaluation order affects the running result (if you think of other possible cases, please inform the teaching assistant):

Type 1, the evaluation order of expression operands/function arguments affects the result:

```c
int f(int x) {
  putint(x);
  return x;
}

void g(int x, int y) {}

int main() {
  g(f(1), f(2));      // 可能输出 12 或 21
  return f(3) + f(4); // 可能输出 34 或 43
}
```

Type 2, the evaluation order of array subscripts affects the result:

```c
int i = 0, a[10][10];

int g() {
  i = i + 1;
  return i;
}

int main() {
  a[i][g()] = 2;
  putint(a[0][1]);
  putint(a[1][1]);
  return 0;         // 可能输出 02 或 20
}
```

Type 3, the evaluation order of the left and right operands of the assignment operator affects the result:

```c
int i = 0, a[10];

int g() {
  i = i + 1;
  return i;
}

int main() {
  a[i] = g();
  putint(a[0]);
  putint(a[1]);
  return 0;     // 可能输出 01 或 10
}
```

Referring to [Order of evaluation](https://en.cppreference.com/w/c/language/eval_order) in C and [Order of evaluation](https://en.cppreference.com/w/cpp/language/eval_order) in C++, we know: in C, all three types above are UB; while in C++, since C++17, type 1 is UB, and types 2 and 3 are well-defined (see rules 17, 20).

The SysY language adopts the same evaluation order convention as C, **defining all three types above as UB**.
