> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv1.3. Parsing the `main` function

In the previous section, with the help of a lexer/parser generator, we implemented a simple program that can parse the `main` function, but it still has some gaps from a real compiler: this program can only ~honey in, honey out~—convert the input source code into, uh, source code, rather than an AST.

This section will help you quickly understand how an AST should be designed and how to make your compiler generate an AST.

## Designing an AST

Designing an AST is actually very simple; you first need to know:

1. An AST preserves the syntactic structure of the program.
2. An AST exists to facilitate program processing; there is no such thing as a design specification.

So actually, design it however is most comfortable for you to use, and that's fine. Have you learned it? Now go write a compiler! (just kidding

Okay, seriously. You really only need the above two points, and more importantly the first point: an AST needs to preserve some necessary syntactic structure. Or in other words, whatever EBNF looks like, the AST can look like. For example, the EBNF that everyone needs to handle in this chapter is as follows:

```ebnf
CompUnit  ::= FuncDef;

FuncDef   ::= FuncType IDENT "(" ")" Block;
FuncType  ::= "int";

Block     ::= "{" Stmt "}";
Stmt      ::= "return" Number ";";
Number    ::= INT_CONST;
```

`CompUnit` consists of one `FuncDef`, and `FuncDef` consists of `FuncType`, `IDENT` and `Block` (the pair of parentheses in the middle has no practical meaning for now). Therefore, in C++, we can write it as follows:

```cpp
struct CompUnit {
  FuncDef func_def;
};

struct FuncDef {
  FuncType func_type;
  std::string ident;
  Block block;
};
```

> **Warning:** After this, we will no longer remind you which file the corresponding code should be written in; you need to design your project structure according to the actual situation. For example: create a separate file to store the AST definition, etc.

Of course, considering that returning pointers is relatively convenient in Flex/Bison, we can use a little OOP and smart pointers to solve the problem:

```cpp
// 所有 AST 的基类
class BaseAST {
 public:
  virtual ~BaseAST() = default;
};

// CompUnit 是 BaseAST
class CompUnitAST : public BaseAST {
 public:
  // 用智能指针管理对象
  std::unique_ptr<BaseAST> func_def;
};

// FuncDef 也是 BaseAST
class FuncDefAST : public BaseAST {
 public:
  std::unique_ptr<BaseAST> func_type;
  std::string ident;
  std::unique_ptr<BaseAST> block;
};

// ...
```

The definitions of ASTs corresponding to other EBNF are similar and will not be repeated.

> **Suggestion:** Considering that many students have no prior experience writing large projects in C/C++, for those using C/C++, we recommend that you put the AST in a separate header file.
<br><br>
A header file is usually a file used to store declarations of variables/functions/classes. In short, if you need to use a variable or function defined in another file within a C/C++ file, you can use the form `#include "<header-file>"` to introduce the relevant declarations from the header file.
<br><br>
However, header files still differ somewhat from ordinary C/C++ source files in how they are written. In actual engineering projects, header files need to consider the issue of being `#include` multiple times. For example, if you `#include` the header file `B` in the header file `A`, and in the source file `C` you also `#include` both `A` and `B`, then the header file `B` will be `#include` twice. If you do not do anything about `B`, then the declarations in `B` will also appear twice, and then compilation will fail.
<br><br>
This problem can be solved by adding an [include guard](https://en.wikipedia.org/wiki/Include_guard) to the header file. A simpler method is that you can add [`#pragma once`](https://en.wikipedia.org/wiki/Pragma_once) to the first line of all header files you write.

A compiler implemented in Rust can also define the AST in this way, but on the one hand, lalrpop can conveniently define different return types for different grammar rules; on the other hand, using pointers, references, or polymorphism (trait objects) in Rust always feels somewhat awkward, so we might as well directly define different ASTs as different types.

```rust
pub struct CompUnit {
  pub func_def: FuncDef,
}

pub struct FuncDef {
  pub func_type: FuncType,
  pub ident: String,
  pub block: Block,
}

// ...
```

## Generating the AST

In the C++ implementation, we can add a new type declaration in the `.y` file:

```bison
%union {
  std::string *str_val;
  int int_val;
  BaseAST *ast_val;
}
```

Of course, before that, all AST definitions should be placed into a header file, and you should correctly handle the inclusion of the header file in the `.y` file.

In addition, we also need to modify the declaration of the parameter type (other related declarations should also be modified accordingly):

```bison
%parse-param { std::unique_ptr<BaseAST> &ast }
```

Then appropriately adjust the definitions of the nonterminals and grammar rules:

```bison
%type <ast_val> FuncDef FuncType Block Stmt
%type <int_val> Number

%%

CompUnit
  : FuncDef {
    auto comp_unit = make_unique<CompUnitAST>();
    comp_unit->func_def = unique_ptr<BaseAST>($1);
    ast = move(comp_unit);
  }
  ;

FuncDef
  : FuncType IDENT '(' ')' Block {
    auto ast = new FuncDefAST();
    ast->func_type = unique_ptr<BaseAST>($1);
    ast->ident = *unique_ptr<string>($2);
    ast->block = unique_ptr<BaseAST>($5);
    $$ = ast;
  }
  ;

// ...
```

In this way, we have completed the construction of the AST in the parser generated by Bison, and returned the generated AST to the caller of the parser function.

In Rust, the operation of lalrpop is similar (note the usage of angle brackets):

```
pub CompUnit: CompUnit = <func_def: FuncDef> => CompUnit { <> };

FuncDef: FuncDef = {
  <func_type: FuncType> <ident: Ident> "(" ")" <block: Block> => {
    FuncDef { <> }
  }
}

FuncType: FuncType = "int" => FuncType::Int;

Block: Block = "{" <stmt: Stmt> "}" => Block { <> };

Stmt: Stmt = "return" <num: Number> ";" => Stmt { <> };

Number: i32 = <num: IntConst> => <>;
```

## Check the Generated Result

The current compiler can already correctly generate the AST, but the generated AST can only be kept in memory for now. If we can also output the contents of the AST to the command line, we can check whether the compiler generates the AST as we intend.

In the AST defined in C++, we can use the feature of virtual functions to add a virtual function `Dump` to `BaseAST` to output the contents of the AST:

```cpp
class BaseAST {
 public:
  virtual ~BaseAST() = default;

  virtual void Dump() const = 0;
};
```

> **Note:** Of course, here you can also overload the stream output operator for the AST (`operator<<`). There are simply too many tricks in C++; here we only introduce the relatively common and easy-to-understand methods.

Then implement `Dump` for all other ASTs respectively:

```cpp
class CompUnitAST : public BaseAST {
 public:
  std::unique_ptr<BaseAST> func_def;

  void Dump() const override {
    std::cout << "CompUnitAST { ";
    func_def->Dump();
    std::cout << " }";
  }
};

class FuncDefAST : public BaseAST {
 public:
  std::unique_ptr<BaseAST> func_type;
  std::string ident;
  std::unique_ptr<BaseAST> block;

  void Dump() const override {
    std::cout << "FuncDefAST { ";
    func_type->Dump();
    std::cout << ", " << ident << ", ";
    block->Dump();
    std::cout << " }";
  }
};

// ...
```

In the `main` function, we can then use the `Dump` method to output the contents of the AST:

```cpp
// parse input file
unique_ptr<BaseAST> ast;
auto ret = yyparse(ast);
assert(!ret);

// dump AST
ast->Dump();
cout << endl;
```

After running, the compiler will output:

```
CompUnitAST { FuncDefAST { FuncTypeAST { int }, main, BlockAST { StmtAST { 0 } } } }
```

For Rust, things become simpler: we only need to derive the `Debug` trait for each AST struct/enum:

```rust
#[derive(Debug)]
pub struct CompUnit {
  pub func_def: FuncDef,
}

#[derive(Debug)]
pub struct FuncDef {
  pub func_type: FuncType,
  pub ident: String,
  pub block: Block,
}

// ...
```

Then add three characters to the `println!` part of the `main` function:

```rust
// parse input file
let ast = sysy::CompUnitParser::new().parse(&input).unwrap();
println!("{:#?}", ast);
```

After running, the compiler will output:

```
CompUnit {
    func_def: FuncDef {
        func_type: Int,
        ident: "main",
        block: Block {
            stmt: Stmt {
                num: 0,
            },
        },
    },
}
```
