> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Koopa IR Specification

## Symbol Names

### Description

Symbol names can be used to represent variables, functions, or labels. Symbols are divided into the following two types:

* **Named symbol**: `@name`, `name` can be any string that can be matched by `[_A-Za-z][_A-Za-z0-9]*`, that is, a C-like identifier.
* **Temporary symbol**: `%name`, `name` can be any string that can be matched by `[0-9]|[1-9][0-9]+|[_A-Za-z][_A-Za-z0-9]*`, that is, a C-like identifier or any number.

There is no difference between these two kinds of symbols; we usually use the former to represent variables or functions in the source language, and the latter type to represent temporary values or labels.

> **Note:** The purpose of allowing temporary symbols to also include letters and underscores is to make debugging easier for everyone. This way, you do not need to stare at a bunch of numbers to determine which label is the end of the `while` loop.

## Types

### Syntax

```ebnf
Type ::= "i32" | ArrayType | PointerType | FunType;
ArrayType ::= "[" Type "," INT "]";
PointerType ::= "*" Type;
FunType ::= "(" [Type {"," Type}] ")" [":" Type];
```

### Description

Koopa functions/expressions/values can have the following types:

* **32-bit signed integer**: the default type, can be represented as `i32`.
* **Array**: can be represented in the form of `[BaseType, Length]`, such as `[i32, 2]`. `BaseType` is used to describe the type of the array elements, and `Length` is used to represent the array length, such as:
  * `[i32, 2]`: an array of length 2, whose element type is 32-bit signed integer.
  * `[[i32, 3], 2]`: an array of length 2, whose element type is a 32-bit signed integer array of length 3, equivalent to `int[2][3]` in C/C++.
* **Pointer**: can be represented in the form of `*` + `BaseType`, such as `*i32`, `**i32`.
* **Function**: can be represented in the form of `(BaseType, ...): BaseType` or `(BaseType, ...)`, such as `(i32, i32): i32`, `()`; the function represented by the latter has no return value.

Koopa is a strongly typed IR. When writing it, you only need to annotate types for memory allocations/function parameters/function return values/basic block parameters; the types of other values will be automatically inferred by the parser. In addition, when parsing Koopa, the parser should check the types of the IR, and if a type problem is found, it should report an error and exit.

## Values

### Syntax

```ebnf
Value ::= SYMBOL | INT | "undef";
Initializer ::= INT | "undef" | Aggregate | "zeroinit";
Aggregate ::= "{" Initializer {"," Initializer} "}";
```

### Description

* **32-bit signed integer**: of the form `1`, `233`, etc.
* **Symbol reference**: of the form `@var`, `%0`, etc.
* **Array initialization list**: of the form `{1, 2, 3}`, `{{1, 2}, {3, 4}}`, etc., and may only be used to initialize array types. Symbol references cannot appear in an initialization list.
* **Zero initializer**: `zeroinit`, can initialize any type.
* **Undefined value**: `undef`, marks the value at some place as undefined. When a variable is uninitialized, `undef` may appear after attempting to promote the IR to SSA form.

## Symbol Definition

### Syntax

```ebnf
SymbolDef ::= SYMBOL "=" (MemoryDeclaration | Load | GetPointer | GetElementPointer | BinaryExpr | FunCall);
GlobalSymbolDef ::= "global" SYMBOL "=" GlobalMemoryDeclaration;
```

### Description

`SymbolDef` can only appear inside a function, and `GlobalSymbolDef` can only appear outside a function.

Global symbols cannot have the same name as other global symbols, and local symbols (symbols located inside a function) cannot have the same name as other global symbols or local symbols. The above rules apply to both named symbols and temporary symbols.

> **Note:** For simplicity, the IR generator may allow users to define symbols with duplicate names; in this case, the generator needs to automatically rename duplicate symbols, for example, changing symbol `%name` to `%name_1`. In this way, users can mark all `while` exits as `%while_exit` without worrying about name conflicts between different exits.
<br><br>
Of course, the above automatic renaming convention is only valid when users use the IR generator to generate IR. If users decide to directly generate textual IR, they need to ensure themselves that the names of all symbols do not conflict.

## Memory Declaration

### Syntax

```ebnf
MemoryDeclaration ::= "alloc" Type;
GlobalMemoryDeclaration ::= "alloc" Type "," Initializer;
```

### Type Inference Rules

When using a memory declaration, the type must be specified; this type refers to the type of the elements that can be stored in the allocated memory.

Note that the type of the allocated memory is not the specified type, but a pointer to the specified type, for example:

```koopa
@a = alloc i32
```

The memory corresponding to `@a` can store data of type `i32`, but `@a` itself refers to that memory, so the type of `@a` is `*i32`.

This is similar to the logic in C/C++, and the corresponding pseudocode expressed in C is:

```c
int *a = (int *)malloc(sizeof(int));
```

### Example

```koopa
@i = alloc i32                                // int i
@arr = alloc [[i32, 3], 2]                    // int arr[2][3]
global @arr2 = alloc [[i32, 5], 2], zeroinit  // int arr2[2][5] = {}
global @arr3 = alloc [i32, 3], {1, 2, 3}      // int arr3[3] = {1, 2, 3}
```

## Memory Access

### Syntax

```ebnf
Load ::= "load" SYMBOL;
Store ::= "store" (Value | Initializer) "," SYMBOL;
```

### Type inference rules

For a `load`, the type of its `SYMBOL` must be a pointer, denoted as `*t`, then the type returned by `load` is `t`.

For a `store`, the type of its `SYMBOL` must be a pointer, denoted as `*t`, then the type of `(Value | Initializer)` must be `t`.

### Example

```koopa
// x = i
%0 = load @i
store %0, @x
```

## Pointer arithmetic

### Syntax

```ebnf
GetPointer ::= "getptr" SYMBOL "," Value;
GetElementPointer ::= "getelemptr" SYMBOL "," Value;
```

### Description

`getptr` is used for pointer arithmetic, where `SYMBOL` is a pointer and `Value` is an offset. The operation it actually performs is consistent with the semantics of pointer-plus-offset operations in C/C++, that is, if the pointer type is `*t`, then `getptr` returns the pointer after adding `sizeof(t) * offset` to the memory address of that pointer.

`getelemptr` is also used for pointer arithmetic, but it performs an indexing operation on an array. `SYMBOL` is a **pointer to an array** (not an array); let it be `*[t, len]`, then `getelemptr` returns the pointer after adding `sizeof(t) * offset` to the memory address of that pointer.

### Type Inference Rules

For a `getptr`, the type of its `SYMBOL` must be a pointer; let it be `*t`, then the type returned by `getptr` is `*t`.

For a `getelemptr`, the type of its `SYMBOL` must be a pointer to an array; let it be `*[t, len]`, then the type returned by `getelemptr` is `*t`.

### Example

Ordinary array:

```koopa
@a = alloc [[i32, 9], 10]   // int a[10][9];
%0 = getelemptr @a, 2       // a[2][3] = 5
%1 = getelemptr %0, 3
store 5, %1
```

As a parameter, an array with the first dimension length omitted:

```koopa
fun @f(@a: *[i32, 9]) ... {   // ... (int a[][9])
  ...

  %0 = getptr @a, 2           // a[2][3] = 5;
  %1 = getelemptr %0, 3
  store 5, %1

  ...
}
```

## Binary operations

### Syntax

```ebnf
BinaryExpr ::= BINARY_OP Value "," Value;
```

### Description

Supported binary operations: `ne`, `eq`, `gt`, `lt`, `ge`, `le`, `add`, `sub`, `mul`, `div`, `mod`, `and`, `or`, `xor`, `shl`, `shr`, `sar`.

The reason unary operations are not supported is that all currently known meaningful unary operations can be represented using binary operations:

* **Negation (taking the negative)**: subtract the operand from 0.
* **Bitwise NOT**: XOR the operand with all 1s (i.e., `-1`).
* **Logical NOT**: compare the operand with 0 for equality.

### Type inference rules

Binary operations only accept operands of type `i32` and return a result of type `i32`.

### Example

```koopa
%2 = add %0, %1
%3 = mul %0, %2
%4 = sub 0, %3
```

## Branches and jumps

### Syntax

```ebnf
Branch ::= "br" Value "," SYMBOL "," SYMBOL;
Jump ::= "jump" SYMBOL;
```

### Description

The first argument of `Branch` is the branch condition. When the condition is non-zero, control will jump to the label represented by the second argument; otherwise, it will jump to the label represented by the third argument.

The `Jump` operation directly transfers control flow to the label represented by `SYMBOL`.

### Type Inference Rules

`Value` (i.e., the condition) in the `br` operation must be of type `i32`.

### Example

```koopa
%while_entry:
  %cond = lt %0, %1                   // while (%0 < %1)
  br %cond, %while_body, %while_end   // {

%while_body:
  ...                                 //   ...
  jump %while_entry

%while_end:                           // }
```

## Function Calls and Returns

### Syntax

```ebnf
FunCall ::= "call" SYMBOL "(" [Value {"," Value}] ")";
Return ::= "ret" [Value];
```

### Description

In `call`, `SYMBOL` is the function name, and the content inside the parentheses is the arguments passed when the function is called.

In `ret`, `Value` is the return value. Of course, if a function has no return value, `ret` may also omit `Value`.

### Type Inference Rules

The `SYMBOL` in `call` has a function type; the number and types of `Value` in the following parentheses should be consistent with the number and types of the function parameters.

The type of `Value` in `ret` should be consistent with the return type of the current function.

### Example

```koopa
%0 = call @getint ()
call @putint (%0)
ret %0
```

## Functions and Parameters

### Syntax

```ebnf
FunDef ::= "fun" SYMBOL "(" [FunParams] ")" [":" Type] "{" FunBody "}";
FunParams ::= SYMBOL ":" Type {"," SYMBOL ":" Type};
FunBody ::= {Block};
Block ::= SYMBOL ":" {Statement} EndStatement;
Statement ::= SymbolDef | Store | FunCall;
EndStatement ::= Branch | Jump | Return;
```

### Description

`FunDef` is used to define a function, in which `FunParams` is used to declare the names and types of the parameters.

`Block` represents a basic block. All basic blocks must have a label and end with `Branch`, `Jump`, or `Return`.

The function body (`FunBody`) of a function consists of one or more basic blocks, where the first basic block that appears is the entry basic block, and the entry basic block cannot have any predecessor.

### Example

```koopa
global @arr = alloc [i32, 10], zeroinit   // int arr[10] = {};

fun @func(@a: i32, @b: i32): i32 {        // int func(int a, int b) {
%entry:
  %ret = alloc i32
  jump %2

%2:
  %0 = getelemptr @arr, @a                //   return arr[a] + b;
  %1 = load %0
  %2 = add %1, @b
  store %2, %ret
  jump %end

%end:
  %3 = load %ret
  ret %3
}                                         // }
```

## Function Declaration

### Syntax

```ebnf
FunDecl ::= "decl" SYMBOL "(" [FunDeclParams] ")" [":" Type];
FunDeclParams ::= Type {"," Type};
```

### Description

`FunDecl` can declare a function. The “declaration” here is similar in meaning to a `extern` declaration in C/C++, meaning that the definition of this function is not in the current file, but in another file. If the program represented by the current file needs to call a function defined in another file, then the declaration of this function must be explicitly written in Koopa IR.

SysY library functions, such as `getint`/`putint`, are a typical kind of function that needs to be declared.

### Example

```koopa
decl @getint(): i32
decl @putint(i32)

fun @main(): i32 {
%entry:
  %0 = call @getint()
  call @putint(%0)
  ret 0
}
```

## SSA Extension of Koopa IR

### Syntax

This form requires extending the previously defined `Branch`, `Jump`, and `Block` syntax:

```ebnf
Branch ::= "br" Value "," SYMBOL [BlockArgList] "," SYMBOL [BlockArgList];
Jump ::= "jump" SYMBOL [BlockArgList];
BlockArgList ::= "(" Value {"," Value} ")";

Block ::= SYMBOL [BlockParamList] ":" {Statement} EndStatement;
BlockParamList ::= "(" SYMBOL ":" Type {"," SYMBOL ":" Type} ")";
```

### Description

The basic form of Koopa is already sufficient to serve as a compiler's IR, but to make Koopa compatible with the SSA form, we introduced the SSA extension.

Koopa supports the SSA form, but this is not mandatory. To implement more and more powerful optimizations, you can choose to convert Koopa to the SSA form. However, I think this part should not be included in the course practice of undergraduate compiler principles; perhaps a separate course related to compiler optimization could be offered for undergraduates.

We did not choose to make SSA Koopa adopt the Phi function form. Although we did do so before, after weighing the options, we decided to adopt another equivalent form: basic block arguments. Compared with traditional Phi functions, this form is much simpler to implement and, without weakening expressiveness, can better separate data flow and control flow. For a discussion on the design of the SSA form, please refer to MaxXing's [this blog post](https://blog.maxxsoft.net/index.php/archives/143/).

In this form, the original Phi semantics are represented using basic block arguments. When entering a basic block with parameters, the actual arguments of the basic block must be passed in the last branch instruction of the predecessor basic block. Instructions in the basic block can use these passed-in values by using the formal parameters.

### Type Inference Rules

The number and types of actual arguments passed to a basic block should be consistent with the number and types of formal parameters specified when the basic block is defined.

### Example

```koopa
// return a > 10 ? a + 5 : a - 7
%if_begin:
  %cond = gt %a_0, 10
  br %cond, %if_then, %if_else

%if_then:
  %a_1 = add %a_0, 5
  jump %if_end(%a_1)

%if_else:
  %a_2 = sub %a_0, 7
  jump %if_end(%a_2)

%if_end(%a_3: i32):
  ret %a_3
```

## Comments and annotations

### Description

Koopa supports single-line and multi-line comments similar to C++.

Users can use `//!` or `/*! */` to annotate IR, so as to insert more information into the IR. The latter is an inline annotation; an inline annotation for a symbol should be written after the symbol.

The form of annotations is as follows:

```ebnf
Annotation ::= AnnoPair {";" AnnoPair} [";"];
AnnoPair ::= AnnoName [":" AnnoValue];
```

An annotation consists of several `AnnoPair`, separated by semicolons, and may also end with a semicolon. `AnnoPair` contains the annotation name and annotation value; some annotations have only a name and no value.

`AnnoName` is actually a string, in which no whitespace or other control characters are allowed. There is no special restriction on the naming format of `AnnoName`; if you want, you can even use Chinese or other Unicode characters, but [kebab-case](https://en.wikipedia.org/wiki/Letter_case#Use_within_programming_languages) is recommended.

`AnnoValue` is actually also a string. By default, the string starts at the colon after `AnnoName` and ends at the semicolon or at the end of the annotation; leading and trailing whitespace is ignored.

Considering that users may write all sorts of strange things in `AnnoValue`, `AnnoValue` also supports double-quoted strings, in the same form as C/C++ strings. In this form, `AnnoValue` may contain the following escape characters:

* **Newline**: `\n`
* **Carriage return**: `\r`
* **tab**: `\t`
* **Backslash**: `\\`
* **Double quote**: `\"`
* **Arbitrary byte**: `\x00` - `\xff`

Supported standard annotations:

| Name    | Value                        | Meaning                              |
| --      | --                        | --                                |
| pred    | Basic block label list, comma-separated  | Marks the predecessors of a basic block                  |
| succ    | Basic block labels, comma-separated      | Marks the successors of a basic block                  |
| type    | Type declaration                  | Marks the type of an IR expression              |
| src     | File name                    | Marks the source code file corresponding to the IR file      |
| line    | Line number                      | Marks the line number in the source code file corresponding to the IR    |
| version | Version number                    | Marks the version of the IR standard corresponding to the IR file  |

In addition, users can define custom non-standard annotations; Koopa's standard parser will not be responsible for parsing these annotations.

### Design Intent

To maintain the simplicity of the IR, we inevitably weaken the IR's expressive power.

But is there a way to make a parser that only needs to parse the contents of the IR have fewer things to consider, while allowing a static analyzer that needs to analyze the IR to express more information on top of the IR? Adding annotation information in the form of comments is a good idea.

As early as the era of Eeyore and Tigger, many students used comments to insert a lot of metadata into IR code to facilitate debugging. For example, they annotated the correspondence between the translated code and the source code, or marked the results of register allocation. However, these practices were not standardized, resulting in completely different formats for this metadata; the information could not be shared and was instead wasted.

The purpose of annotations is to provide a standardized definition for metadata, improving expressiveness while maintaining the simplicity of the IR.

### Example

```koopa
//! version: 0.0.1
//! src: example.c

//! type: *[i32, 10]; line: 1
global @arr = alloc [i32, 10], zeroinit

//! type: (i32, i32): i32; line: 2
fun @func (@a: i32, @b: i32): i32 {
%entry:
  %ret /*! type: *i32 */ = alloc i32
  jump %2

//! pred: %entry
%2:
  //! line: 3
  %0 /*! type: *i32 */ = getelemptr @arr, @a
  %1 /*! type: i32 */ = load %0
  %2 /*! type: i32 */ = add %1, @b
  store %2, %ret
  jump %end

//! pred: %2
%end:
  //! line: 4
  %3 /*! type: i32 */ = load %ret
  ret %3
}

/*!
  user-defined-annotation: "  complicated strings\n\nhello?";
*/
```
