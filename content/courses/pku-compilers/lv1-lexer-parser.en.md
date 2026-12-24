> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv1.2. First Look at Lexical/Parsing Analysis

The previous section introduced the basic structure of a compiler, the first part of which is the lexer/parser. Since we are going to build a compiler, we must first complete this part.

The good news is that there are already many mature lexer/parser generators, and you can directly use these tools to help you generate a lexer/parser based on regular expressions and EBNF.

Of course, you can also implement the lexical/parsing part by writing a recursive descent parser by hand, but this document will not explain this approach. If you are interested, you might take a look at [Kaleidoscope](https://llvm.org/docs/tutorial/MyFirstLanguageFrontend/LangImpl01.html).

## An Example

We will use a lexer/parser generator to generate a lexer/parser that can parse the following program:

```c
int main() {
  // 忽略我的存在
  return 0;
}
```

The grammar of this program is expressed in EBNF as (the start symbol is `CompUnit`):

```ebnf
CompUnit  ::= FuncDef;

FuncDef   ::= FuncType IDENT "(" ")" Block;
FuncType  ::= "int";

Block     ::= "{" Stmt "}";
Stmt      ::= "return" Number ";";
Number    ::= INT_CONST;
```

See [the beginning of this chapter](https://pku-minic.github.io/online-doc/#/lv1-main/) for other specifications.

## Understanding EBNF

EBNF, i.e., [Extended Backus–Naur Form](https://en.wikipedia.org/wiki/Extended_Backus%E2%80%93Naur_form), the Extended Backus–Naur Form, can be used to describe the syntax of programming languages. Based on the EBNF of SysY, we can start from the start symbol and derive any SysY program that conforms to the SysY syntax definition. So, how do we derive the example SysY program from the above EBNF?

It is not hard to notice that EBNF consists of several rules of the form `A ::= B;`. Such a rule tells us that when we encounter a `A`, we can replace `A` with `B`, and this completes one derivation. Here, `A` is called a nonterminal, because it can derive other symbols.

We can first start deriving from the start symbol, namely `CompUnit`:

```ebnf
CompUnit
```

Using rule `CompUnit ::= FuncDef;`, we can replace `CompUnit` with:

```ebnf
FuncDef
```

Applying rule `FuncDef ::= FuncType IDENT "(" ")" Block;` further, we obtain:

```ebnf
FuncType IDENT "(" ")" Block
```

Here we encounter some symbols that look somewhat stylistically different from other symbols, such as `IDENT`, `"("`, and `")"`. In the EBNF notation we use, symbols that use the uppercase snake case naming convention, or strings enclosed in double quotes, are called terminals; they cannot be further replaced by other symbols, and you will not see them appear on the left-hand side of a rule in EBNF. Our goal is to use the rules in EBNF to derive the start symbol into a sequence of terminals.

Note that when discussing lexers/parsers, a token returned by the lexer usually represents a terminal. For example, `IDENT` here, when mapped to the lexer, is actually the token returned by the lexer that represents an identifier (identifier). `main` in the example program is a `IDENT`.

By continuing to apply the `FuncType`, `Block`, `Stmt`, and `Number` rules, we can eventually obtain the following sequence of terminals:

```ebnf
"int" IDENT "(" ")" "{" "return" INT_CONST ";" "}"
```

Mapping `IDENT` to `main` and `INT_CONST` to `0`, this sequence of terminals represents exactly the example program. You do not see spaces, newline characters, and comments in this sequence of terminals because, as we mentioned earlier, the lexer automatically ignores whitespace and comments.

Besides nonterminals, some other notations also appear in the EBNF we use:

* `A | B` means that `A` or `B` can be derived.
* `[...]` means that the item enclosed in square brackets can be repeated 0 or 1 times.
* `{...}` means that the item enclosed in curly braces can be repeated 0 or more times.

For example:

```ebnf
Params ::= Param {"," Param};
Param ::= Type IDENT;
Type ::= "int" | "long";
```

can represent a parameter list like `int param`, `int x, long y, int z`.

## C/C++ Implementation

In C/C++, you can use Flex and Bison to generate the lexer and parser, respectively. Here:

* Flex is used to describe the terminal part of the EBNF, that is, to describe the form and kind of tokens. You can use regular expressions to describe tokens.
* Bison is used to describe the EBNF itself, and it depends on the terminal description in Flex. It generates an [LALR parser](https://en.wikipedia.org/wiki/LALR_parser).

For how to get started with Flex/Bison, you can refer to [Calc++](https://www.gnu.org/software/bison/manual/html_node/A-Complete-C_002b_002b-Example.html), or STFW/RTFM on your own. Here we only introduce the basic usage related to the example program at the beginning.

First, choose a project template. Here we take the [`Makefile` template](https://github.com/pku-minic/sysy-make-template) as an example. Create two files in the template's `src` directory: `sysy.l` and `sysy.y`. The former will describe lexical rules and be read by Flex, and the latter will describe grammar rules and be read by Bison. Because the lexer and parser generated by Flex and Bison call each other, the contents of these two files also depend on each other.

The `.l`/`.y` files have some things in common; for example, their structure is as follows:

```bison
// 这里写一些选项, 可以控制 Flex/Bison 的某些行为

%{

// 这里写一些全局的代码
// 因为最后要生成 C/C++ 文件, 实现主要逻辑的部分都是用 C/C++ 写的
// 难免会用到头文件, 所以通常头文件和一些全局声明/定义写在这里

%}

// 这里写一些 Flex/Bison 相关的定义
// 对于 Flex, 这里可以定义某个符号对应的正则表达式
// 对于 Bison, 这里可以定义终结符/非终结符的类型

%%

// 这里写 Flex/Bison 的规则描述
// 对于 Flex, 这里写的是 lexer 扫描到某个 token 后做的操作
// 对于 Bison, 这里写的是 parser 遇到某种语法规则后做的操作

%%

// 这里写一些用户自定义的代码
// 比如你希望在生成的 C/C++ 文件里定义一个函数, 做一些辅助工作
// 你同时希望在之前的规则描述里调用你定义的函数
// 那么, 你可以把 C/C++ 的函数定义写在这里, 声明写在文件开头

```

In this structure, if some parts are not used, you can leave them empty.

The Make/CMake templates we provide will process your Flex/Bison files in the following way:

```bash
# C++ 模式
flex -o 文件名.lex.cpp 文件名.l
bison -d -o 文件名.tab.cpp 文件名.y   # 此时 bison 还会生成 `文件名.tab.hpp`
# C 模式
flex -o 文件名.lex.c 文件名.l
bison -d -o 文件名.tab.c 文件名.y     # 此时 bison 还会生成 `文件名.tab.h`
```

Therefore, assuming we develop in C++, we can describe all the tokens required in SysY in `sysy.l`:

```flex
%option noyywrap
%option nounput
%option noinput

%{

#include <cstdlib>
#include <string>

// 因为 Flex 会用到 Bison 中关于 token 的定义
// 所以需要 include Bison 生成的头文件
#include "sysy.tab.hpp"

using namespace std;

%}

/* 空白符和注释 */
WhiteSpace    [ \t\n\r]*
LineComment   "//".*

/* 标识符 */
Identifier    [a-zA-Z_][a-zA-Z0-9_]*

/* 整数字面量 */
Decimal       [1-9][0-9]*
Octal         0[0-7]*
Hexadecimal   0[xX][0-9a-fA-F]+

%%

{WhiteSpace}    { /* 忽略, 不做任何操作 */ }
{LineComment}   { /* 忽略, 不做任何操作 */ }

"int"           { return INT; }
"return"        { return RETURN; }

{Identifier}    { yylval.str_val = new string(yytext); return IDENT; }

{Decimal}       { yylval.int_val = strtol(yytext, nullptr, 0); return INT_CONST; }
{Octal}         { yylval.int_val = strtol(yytext, nullptr, 0); return INT_CONST; }
{Hexadecimal}   { yylval.int_val = strtol(yytext, nullptr, 0); return INT_CONST; }

.               { return yytext[0]; }

%%
```

The above content should not be difficult to understand:

* At the very beginning of the file, we set some options; you can RTFM for the meaning of these options. If these options are not set, Flex will require us to define some extra things in the code, but we actually do not use these things.
* The second part declares the necessary header files, followed by the classic `using namespace std`.
* The third part defines some regular expression rules, such as whitespace, line comments, and so on. These rules could actually also be written directly in the fourth part, but that would be too messy; it is better to give them names so they are easier to understand.
* The fourth part defines the behavior of the lexer:
  * Skip whitespace and comments when encountered.
  * When encountering keywords such as `int` and `return`, return the corresponding token.
  * When encountering an identifier, store the identifier, and then return the corresponding token. `yytext` represents the content of the string currently matched by the lexer; its type is `char *`, and here it corresponds to an identifier that has been read. `yylval` is used to pass the content read by the lexer to the parser; `str_val` and the following `int_val` are fields we define in the Bison file, which will be explained later.
  * When encountering an integer literal, first convert the read string into an integer, then store it, and return the corresponding token.
  * When encountering a single character, directly return the single character as a token. The regular expression `.` matches any single character, and `yytext[0]` actually reads the character currently matched. In Flex/Bison, tokens are actually integers; the previously appearing `INT`, `RETURN`, `IDENT`, etc. are actually enumerations (`enum`) generated by Bison according to our definitions. So here it is equivalent to taking the currently matched character, converting it into an integer, and handing it to the parser generated by Bison for processing. In Bison, we can directly write a character (for example, `'('`) to represent the token we want to match, which is converted from a character returned by the lexer.

> **Warning:** Here we only handle line comments of the form `// ...`, and you need to handle block comments of the form `/* ... */` yourself. Block comments can also be expressed with regular expressions, but it will be a bit more complicated.

After that, we can describe the grammar definition in `sysy.y`.

You should still remember that we said earlier that the parser will generate an AST after parsing is complete. But we have not yet taught you how to design and define an AST, so we can have the parser save what it scans in text form again—that is, use a string as the AST. If our compiler reads a `int main()` program, it will output an identical program as-is. (Doesn't that sound a bit too boring?)

```bison
%code requires {
  #include <memory>
  #include <string>
}

%{

#include <iostream>
#include <memory>
#include <string>

// 声明 lexer 函数和错误处理函数
int yylex();
void yyerror(std::unique_ptr<std::string> &ast, const char *s);

using namespace std;

%}

// 定义 parser 函数和错误处理函数的附加参数
// 我们需要返回一个字符串作为 AST, 所以我们把附加参数定义成字符串的智能指针
// 解析完成后, 我们要手动修改这个参数, 把它设置成解析得到的字符串
%parse-param { std::unique_ptr<std::string> &ast }

// yylval 的定义, 我们把它定义成了一个联合体 (union)
// 因为 token 的值有的是字符串指针, 有的是整数
// 之前我们在 lexer 中用到的 str_val 和 int_val 就是在这里被定义的
// 至于为什么要用字符串指针而不直接用 string 或者 unique_ptr<string>?
// 请自行 STFW 在 union 里写一个带析构函数的类会出现什么情况
%union {
  std::string *str_val;
  int int_val;
}

// lexer 返回的所有 token 种类的声明
// 注意 IDENT 和 INT_CONST 会返回 token 的值, 分别对应 str_val 和 int_val
%token INT RETURN
%token <str_val> IDENT
%token <int_val> INT_CONST

// 非终结符的类型定义
%type <str_val> FuncDef FuncType Block Stmt Number

%%

// 开始符, CompUnit ::= FuncDef, 大括号后声明了解析完成后 parser 要做的事情
// 之前我们定义了 FuncDef 会返回一个 str_val, 也就是字符串指针
// 而 parser 一旦解析完 CompUnit, 就说明所有的 token 都被解析了, 即解析结束了
// 此时我们应该把 FuncDef 返回的结果收集起来, 作为 AST 传给调用 parser 的函数
// $1 指代规则里第一个符号的返回值, 也就是 FuncDef 的返回值
CompUnit
  : FuncDef {
    ast = unique_ptr<string>($1);
  }
  ;

// FuncDef ::= FuncType IDENT '(' ')' Block;
// 我们这里可以直接写 '(' 和 ')', 因为之前在 lexer 里已经处理了单个字符的情况
// 解析完成后, 把这些符号的结果收集起来, 然后拼成一个新的字符串, 作为结果返回
// $$ 表示非终结符的返回值, 我们可以通过给这个符号赋值的方法来返回结果
// 你可能会问, FuncType, IDENT 之类的结果已经是字符串指针了
// 为什么还要用 unique_ptr 接住它们, 然后再解引用, 把它们拼成另一个字符串指针呢
// 因为所有的字符串指针都是我们 new 出来的, new 出来的内存一定要 delete
// 否则会发生内存泄漏, 而 unique_ptr 这种智能指针可以自动帮我们 delete
// 虽然此处你看不出用 unique_ptr 和手动 delete 的区别, 但当我们定义了 AST 之后
// 这种写法会省下很多内存管理的负担
FuncDef
  : FuncType IDENT '(' ')' Block {
    auto type = unique_ptr<string>($1);
    auto ident = unique_ptr<string>($2);
    auto block = unique_ptr<string>($5);
    $$ = new string(*type + " " + *ident + "() " + *block);
  }
  ;

// 同上, 不再解释
FuncType
  : INT {
    $$ = new string("int");
  }
  ;

Block
  : '{' Stmt '}' {
    auto stmt = unique_ptr<string>($2);
    $$ = new string("{ " + *stmt + " }");
  }
  ;

Stmt
  : RETURN Number ';' {
    auto number = unique_ptr<string>($2);
    $$ = new string("return " + *number + ";");
  }
  ;

Number
  : INT_CONST {
    $$ = new string(to_string($1));
  }
  ;

%%

// 定义错误处理函数, 其中第二个参数是错误信息
// parser 如果发生错误 (例如输入的程序出现了语法错误), 就会调用这个函数
void yyerror(unique_ptr<string> &ast, const char *s) {
  cerr << "error: " << s << endl;
}
```

In the file, we did several things:

* Set some necessary options, such as `%code requires`.
* Include header files, declare the lexer function and the error handling function. If these functions are not declared, the parser will not be able to find the lexer defined in Flex, nor will it be able to report errors properly.
* Define the parameters of the parser function. The return type of the parser function generated by Bison is always `int`, so we cannot return the AST through the return value, and can only return the AST through parameters. Of course, you can also return the AST through global variables, but doing so is very dirty (if you have been exposed to functional programming or know software engineering techniques).
* Define `yylval`, the types of tokens and nonterminals.
* Define grammar rules, and at the same time define the actions executed after the parser finishes parsing the grammar rules.
* Define the error handling function.

Next, we explain why we need to write `%code requires` at the beginning: this thing does something similar to `%{ ... %}`; the former puts the content in the braces into the header file generated by Bison, and the latter puts the content corresponding to `...` into the source file generated by Bison.

What content will the generated header file include? Mainly the definition of the parser function and the definition of `yylval`. The former is for users; for example, if we want to call the parser generated by Bison in the compiler to help us parse SysY files, we need to include this header file. The latter has been introduced earlier and is used to pass information between the lexer and the parser; we have already included this header file in the Flex file.

Then, you must have noticed that in the Bison file, we specified that the parameter type of the parser function is `unique_ptr<string> &` and the type of `yylval.str_val` is `string *`; they both depend on the definitions of the corresponding classes in the standard library. If the corresponding header files are not included in the header file, then our compiler may report errors when it references the parser function, and the lexer generated by Flex will definitely report errors when it is compiled.

The above is the basic usage of Flex and Bison. We only need to write not-too-complicated content ~(really?)~, and we can get a lexer and a parser. Last but not least, we need to create a new `.cpp` file, for example called `main.cpp`, to write the main function of the program:

```cpp
#include <cassert>
#include <cstdio>
#include <iostream>
#include <memory>
#include <string>

using namespace std;

// 声明 lexer 的输入, 以及 parser 函数
// 为什么不引用 sysy.tab.hpp 呢? 因为首先里面没有 yyin 的定义
// 其次, 因为这个文件不是我们自己写的, 而是被 Bison 生成出来的
// 你的代码编辑器/IDE 很可能找不到这个文件, 然后会给你报错 (虽然编译不会出错)
// 看起来会很烦人, 于是干脆采用这种看起来 dirty 但实际很有效的手段
extern FILE *yyin;
extern int yyparse(unique_ptr<string> &ast);

int main(int argc, const char *argv[]) {
  // 解析命令行参数. 测试脚本/评测平台要求你的编译器能接收如下参数:
  // compiler 模式 输入文件 -o 输出文件
  assert(argc == 5);
  auto mode = argv[1];
  auto input = argv[2];
  auto output = argv[4];

  // 打开输入文件, 并且指定 lexer 在解析的时候读取这个文件
  yyin = fopen(input, "r");
  assert(yyin);

  // 调用 parser 函数, parser 函数会进一步调用 lexer 解析输入文件的
  unique_ptr<string> ast;
  auto ret = yyparse(ast);
  assert(!ret);

  // 输出解析得到的 AST, 其实就是个字符串
  cout << *ast << endl;
  return 0;
}
```

After completing the above, the directory/file structure of the project is as follows:

* Project directory.
  * `src` directory.
    * `sysy.l` file, used to describe the lexer.
    * `sysy.y` file, used to describe the parser.
    * `main.cpp` file, defines the `main` function, calls the lexer and parser, and outputs the result.
  * `Makefile` file.
  * Other files.

In the Docker lab environment, we can execute the following in the project directory:

```
make
build/compiler -koopa hello.c -o hello.koopa
```

Of course, you need to first put the example program from the beginning of this section into `hello.c`. Then you will see the output:

```
int main() { return 0; }
```

It worked! You can try modifying the return value of the `main` function, or changing `main` to something else, and observe the change in the output.

> **Please do not place other files in the `src` directory!** The Make/CMake template will process all C/C++/Flex/Bison source files in the `src` directory and attempt to compile and link them into a final executable.
<br><br>
If you place other related files in the `src` directory, for example, you save the SysY source program used for testing that you want to feed to your compiler in `src/hello.c`, then linking will fail—because the `main` function will appear in both `hello.c` and `main.cpp`, and the linker will report that multiple symbols with the same name have appeared.
<br><br>
We recommend that you create a new directory in the project directory for storing temporary files, for example, a directory named `debug`. You can put all files unrelated to your compiler implementation in this directory. Remember to add this directory to the `.gitignore` file, in case you accidentally commit these temporary files to Git; see [How to use Git](https://pku-minic.github.io/online-doc/#/preface/prerequisites?id=%E5%A6%82%E4%BD%95%E4%BD%BF%E7%94%A8-git) for details.

> **Warning:** If you encounter other even stranger problems, please carefully check whether you used the Docker image of the lab environment in the way described in the documentation. See [Disclaimer](https://pku-minic.github.io/online-doc/#/lv0-env-config/docker?id=%E5%85%8D%E8%B4%A3%E5%A3%B0%E6%98%8E) for details.

## Rust Implementation

In Rust, you can use [lalrpop](https://github.com/lalrpop/lalrpop) to help you generate a lexer/parser. Similar to Flex/Bison mentioned earlier, lalrpop is also an LR/LALR parser generator (as can be seen from its name), but it handles both the lexical part and the syntax part, making it simpler to use.

For how to get started with lalrpop, you can refer to lalrpop's [documentation](https://lalrpop.github.io/lalrpop/), which contains detailed tutorials for learning.

If you want to use lalrpop in your Rust project, you first need to add the corresponding dependency in `Cargo.toml`:

```
[build-dependencies]
lalrpop = "0.19.7"

[dependencies]
lalrpop-util = { version = "0.19.7", features = ["lexer"] }
```

> **Note:** At the time of writing this document, the latest version of lalrpop is `0.19.7`; you may need to check the current latest version.

Then, in the project root directory (i.e., the directory where `Cargo.toml` is located), create a new `build.rs`:

```rust
fn main() {
  lalrpop::process_root().unwrap();
}
```

After that, you are done. When Cargo compiles your project, it will automatically scan the `.lalrpop` files in the project according to the configuration in `build.rs`, and then use lalrpop to generate the lexer and parser.

The specific usage of lalrpop is much the same as Flex/Bison. Students who choose Rust to develop the compiler are advised to first briefly look at the previous description of Flex/Bison. After that, we can create `sysy.lalrpop` in the `src` directory and write the following content:

```
// lalrpop 里的约定
grammar;

// 约束 lexer 的行为
match {
  // 跳过空白符和注释
  r"\s*" => {},
  r"//[^\n\r]*[\n\r]*" => {},
  // 剩下的情况采用默认方式处理
  _
}

// 定义 CompUnit, 其返回值类型为 String
// parser 在解析完成后的行为是返回 FuncDef 的值
pub CompUnit: String = <func_def: FuncDef> => func_def;

// 同上, 不解释
FuncDef: String = {
  <func_type: FuncType> <id: Ident> "(" ")" <block: Block> => {
    format!("{} {}() {}", func_type, id, block)
  }
}

FuncType: String = "int" => "int".to_string();

Block: String = "{" <stmt: Stmt> "}" => format!("{{ {} }}", stmt);

Stmt: String = "return" <num: Number> ";" => format!("return {};", num);

Number: String = <num: IntConst> => num.to_string();

// 如果匹配到标识符, 就返回这个字符串
// 一对尖括号在此处指代的是正则表达式匹配到的字符串 (&str)
// 关于尖括号到底代表什么, 请 RTFM
Ident: String = r"[_a-zA-Z][_a-zA-Z0-9]*" => <>.to_string();

// 对整数字面量的处理方式: 把匹配到的字符串按对应进制转换成数字
IntConst: i32 = {
  r"[1-9][0-9]*" => i32::from_str_radix(<>, 10).unwrap(),
  r"0[0-7]*" => i32::from_str_radix(<>, 8).unwrap(),
  r"0[xX][0-9a-fA-F]+" => i32::from_str_radix(&<>[2..], 16).unwrap(),
}
```

> **Warning:** Here we have only handled line comments of the form `// ...`; you need to handle block comments of the form `/* ... */` yourself. Block comments can also be expressed with regular expressions, but it will be slightly more complicated.

In `main.rs` we can write this as follows:

```rust
use lalrpop_util::lalrpop_mod;
use std::env::args;
use std::fs::read_to_string;
use std::io::Result;

// 引用 lalrpop 生成的解析器
// 因为我们刚刚创建了 sysy.lalrpop, 所以模块名是 sysy
lalrpop_mod!(sysy);

fn main() -> Result<()> {
  // 解析命令行参数
  let mut args = args();
  args.next();
  let mode = args.next().unwrap();
  let input = args.next().unwrap();
  args.next();
  let output = args.next().unwrap();

  // 读取输入文件
  let input = read_to_string(input)?;

  // 调用 lalrpop 生成的 parser 解析输入文件
  let ast = sysy::CompUnitParser::new().parse(&input).unwrap();

  // 输出解析得到的 AST
  println!("{}", ast);
  Ok(())
}
```

After completing the above, the project's directory/file structure is as follows:

* Project directory.
  * `src` directory.
    * `sysy.lalrpop` file, which describes the lexer and parser.
    * `main.rs` file, which defines the `main` function, calls the lexer and parser, and outputs the result.
  * `build.rs` file, which describes the operation of lalrpop generating the lexer and parser.
  * `Cargo.toml` file.
  * Other files.

If you need to run this simple compiler, you only need to execute the following in the project directory:

```
cargo run -- -koopa hello.c -o hello.koopa
```

Then you can see the output on the command line:

```
int main() { return 0; }
```

Pretty simple, right!
