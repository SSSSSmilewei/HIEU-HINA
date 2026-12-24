> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv9+.1. Your compiler is super powerful

> “Besides handing in homework, what else can my compiler actually do?”

Many students probably have this question after completing the compiler practice.

Indeed, the compilers implemented by students appear to be able to handle only programs that are as simple as can be. You can open the [test case repository](https://github.com/pku-minic/compiler-dev-test-cases) you used earlier to test your compiler and take a look; inside are some fragmented programs (after all, they are only meant to enumerate and test related features), and some completely baffling programs that lead the CPU around like a dog (combinations of branches, loops, and functions can expose many compiler bugs). Among them, the most complex programs are merely implementations of a few sorting algorithms.

Is the compiler you wrote only good for compiling some sorting algorithms?

**Of course not, your compiler is incredibly powerful!**

## SysY is Turing-complete

In the context of programming languages, Turing-complete ([Turing-complete](https://en.wikipedia.org/wiki/Turing_completeness)) means that a programming language can be used to simulate any Turing machine ([Turing machine](https://en.wikipedia.org/wiki/Turing_machine)); whatever a Turing machine can do, this programming language can do the same. If a programming language is Turing-complete, then it can also be used to simulate other Turing-complete systems.

Why is SysY Turing-complete? It has various control flow statements, which can be used to express any form of branching and loops; at the same time, it can define variables or array variables, so programs written with it can store and access various kinds of data. Although we have not formally proved that SysY is Turing-complete, it is not hard to see that, with the above capabilities, SysY is sufficient to simulate a Turing machine with a tape and a read/write head.

Setting aside those rigorous definitions, we usually say that a programming language is Turing-complete, meaning that we can use this programming language to simulate any other computer system in the usual sense. SysY is Turing-complete, so SysY can fully simulate any real-world computer system, or implement any computer program. For example, you can use SysY to implement an x86-64 software virtual machine, then run Windows 11 on it, and then run a Kerbal Space Program or Minecraft written in SysY, etc.—of course, whether the performance is high is another matter.

Your compiler can compile any SysY program to RISC-V assembly, so your compiler is sufficient to compile and generate any complex program.

## Some interesting examples

Do not be deceived by SysY's simple appearance, and do not let SysY limit your imagination. Sometimes, you only need to spend a little time to write many interesting things in SysY.

To let you realize that the compiler you write is really powerful, we have specially written some rather interesting SysY programs; for details, please see the [awesome-sysy](https://github.com/pku-minic/awesome-sysy) repository on GitHub.

Among them, some programs fully conform to SysY's syntax definition, that is, **as long as you correctly implement your compiler, you can try to compile these programs to Koopa IR or RISC-V, then run them and try them out.** Other programs use some extended syntax that does not belong to SysY; your compiler also needs to support some additional C language syntax to handle these programs. (Of course, this is not to say that these programs cannot be written without extending the syntax; it is just that writing these programs purely in SysY is really too laborious, ~the teaching assistants are too lazy to do it~)

### maze

The [maze](https://github.com/pku-minic/awesome-sysy/tree/master/maze) program is implemented in pure SysY. It can randomly generate a $100 \times 100$ maze and then output the generated result to an image:

![Generated maze](https://pku-minic.github.io/online-doc/lv9p-reincarnation/maze.png)

### mandelbrot

The [mandelbrot](https://github.com/pku-minic/awesome-sysy/blob/master/mandelbrot) program can draw the [Mandelbrot set](https://en.wikipedia.org/wiki/Mandelbrot_set) and output the drawing result to an image. This program requires your SysY compiler to support the syntax of function declarations:

```ebnf
FuncDecl ::= FuncType IDENT "(" [FuncFParams] ")" ";";
```

Its semantics are similar to function declarations in C. The image output by the program is as follows:

![Mandelbrot](https://pku-minic.github.io/online-doc/lv9p-reincarnation/mandelbrot.png)

~So trendy!~ Isn't it beautiful?

### lisp

The [lisp](https://github.com/pku-minic/awesome-sysy/tree/master/lisp) program **implements a Lisp interpreter with [reference counting GC](https://en.wikipedia.org/wiki/Reference_counting) in pure SysY.** Your compiler does not need to support any additional features to compile this program.

The [Lisp language](https://en.wikipedia.org/wiki/Lisp_(programming_language)) supported by this interpreter is also a Turing-complete programming language. If you have read/studied [SICP](https://en.wikipedia.org/wiki/Structure_and_Interpretation_of_Computer_Programs), you should be familiar with Lisp. For example, you can use the interpreter to execute some Lisp programs:

```bash
# 使用你的编译器编译 lisp.c, 然后把结果生成成可执行文件
# ...

# 向 input.lisp 文件里写入一些 Lisp 代码
cat > input.lisp <<EOF
(define fib
  (lambda (n)
    (cond ((<= n 2) 1)
          ('t (+ (fib (- n 1)) (fib (- n 2)))))))
(fib 20)
EOF
# 使用 lisp 程序解释执行 input.lisp 里的程序
./lisp < input.lisp
```

You can see that the program outputs `6765`, which is the value of the 20th term of the [Fibonacci sequence](https://en.wikipedia.org/wiki/Fibonacci_number#Definition).

Of course, Lisp also comes in quite a few varieties. As for which operations the `lisp` program specifically supports, you can RTFSC.

In addition, we have also included a [`lisp.lisp` file](https://github.com/pku-minic/awesome-sysy/blob/master/lisp/lisp.lisp) with `lisp.c`. You may have already guessed it: this is a Lisp interpreter implemented in Lisp. Even more amazingly, the `lisp` program generated by your compiler can also run this simple interpreter:

```bash
./lisp < lisp.lisp
# 输出:
# by-MaxXing
# Reference:-Roots-of-Lisp
# (1 1 2 3 5 8 13 21 34 55)
```

In other words, in the Compiler Practice course you implemented a compiler; this compiler can compile an interpreter, and then the interpreter obtained from compilation can interpret and execute another interpreter, which will interpret and execute a program that outputs the Fibonacci sequence—so, if you haven't been dizzy from the nesting yet, believe me, **your compiler is super powerful!** After finishing the compiler course, you can pat your chest and say to other students:

> “In the compiler course, I used the compiler I wrote myself to compile a program that can be used to do assignments for a functional programming course.”

If you're interested, you can read the code of `lisp.lisp` and get a feel for (Lisp (is (such a) (concise (programming language)))).

## Implement More Interesting Programs

You may feel that the example programs above are not interesting enough, and you want to implement some more interesting SysY programs yourself, such as small tools, small games, [demoscene](https://en.wikipedia.org/wiki/Demoscene), or even an operating system. Or, you may think that the syntax supported by your compiler is not cool enough, and you want to add some more powerful features to it, whether they are C-style features (function declarations, pointers, structs, etc.) or wildly imaginative features (anonymous functions, macros, generics, etc.).

We welcome any kind of work that can make your compiler look more interesting. If you have done such work, you can write it into your final lab report, and we will award bonus points as appropriate.

Optional extensions are open-ended explorations without fixed automated judging on this site; archive your design notes, benchmark comparisons, and custom test cases in your own repository.

In addition, if you have written some rather cool SysY programs, you are welcome to submit a pull request to the [awesome-sysy](https://github.com/pku-minic/awesome-sysy) repository. Perhaps when the next cohort of junior students compile your programs with the compilers they wrote, they will also experience a great sense of accomplishment from it.
