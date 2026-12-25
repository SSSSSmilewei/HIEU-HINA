> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Introduction

### Learning Outcomes

* Get acquainted a brief history of computers
* Understand why writing programs in C allow us to exploit underlying features of the architecture (intentionally or unintentionally)

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 03.1 - C Intro: Basics: Intro and Background"<https://www.youtube.com/embed/p5QYzRGWGKo?si=CUN0igmuK0dZVVR1>

>

### The Stored-Program Computer

Let's understand a little bit about the basics of computer organization. One of the earliest computers was the ENIAC at UPenn in 1945-46.

![A black and white photograph captures a large room filled with the tall electronic panels and tangled patch cables of the ENIAC computer system. Two people are positioned among the equipment, including a woman in the foreground standing beside a large control cabinet while holding a document.](/learn/cs61c/assets/c-basics-eniac.webp)

*The ENIAC (Electronic Numerical Integrator and Computer) was the first programmable, electronic, general-purpose digital computer, completed in 1945. ([Wikipedia](https://en.wikipedia.org/wiki/ENIAC))*

The ENIAC was the first electronic general-purpose computer. Following World War II, it was often used to compute trajectories of ballistics. It multiplied in 2.8 milliseconds! The problem is, it took two or three days to program.

Note the patch cords in fig-eniac; after reading the schematic, a human would write the patch cords. Not to mention—vacuum tubes were breaking all the time.

Let's take a moment to also recognize the folks you see in the picture. Many of the first programmers were **computers**:

> **Quote**
> The women who worked for NASA ... were calculating equations to help improve the flight characteristics of airplanes. Engineers would work on the design and map out the equations. The equations would then be delivered to a computer, a woman, for calculating.
>
> -- [_Computer History_](https://computerhistory.org/blog/hidden-figures-no-longer/)

Early programmers were often women who were part of the UPenn group, and they don’t get enough press for being among the early programmers of the day. Watch the movie [_Hidden Figures_](https://www.imdb.com/title/tt4846340/) (2016) to learn about these early female programmers and mathematicians.

Next, the **EDSAC** at Cambridge (1949) was the first general **stored-program** computer.

![A black and white photograph shows multiple tall vertical racks of the EDSAC computer system densely populated with vacuum tubes and electronic components. The image captures the large-scale physical architecture of early stored-program computers within a laboratory setting.](/learn/cs61c/assets/c-basics-edsac.webp)

*The EDSAC (Electronic Delay Storage Automatic Calculator) was one of the first general stored-program computers, completed in 1949. [Wikipedia](https://en.wikipedia.org/wiki/EDSAC)*

Notice that fig-edsac no longer has patch cords. The EDSAC was designed around an astounding concept: the **stored program**, meaning that data doesn't just have to represent numbers; it can represent the program itself. It meant that bits can be bits, and bits can be a program, too. Nowadays, we take this concept for granted; we download an app on our phone and we don't even think about it.

Side note: At the time, the notion of the 8-bit byte was less standard. The EDSAC used 35-bit binary two’s complement **words** to represent a range of information, from integers to program instructions.

### Great Idea #1

> Abstraction. Anything can be a number: data, numbers, instructions, etc.

Throughout this course, we will see how all of the layers in fig-great-idea-abstraction are tied together by this idea.

![Hierarchical diagram of computer abstraction with five stacked levels from top to bottom: a high-level language program (C code snippet), RISC-V assembly, binary machine language, a hardware architecture block diagram of the processor datapath and memory interfaces, and a logic-circuit level with gate-level schematics. Arrows or grouping show that each upper layer compiles or refines into the next, ending at physical gates that implement the ISA.](/learn/cs61c/assets/c-basics-great-idea-abstraction.webp)

*Great Idea #1: Abstraction. Anything can be a number (i.e., string of bits): data, instructions, etc.*

### High-level programming languages

In fig-great-idea-abstraction, we refer to C as a high-level language. This will seem ridiculous to you: After all, Python is high-level, and C is low-level. A **high-level programming language** is a language that often deals with variables, loops, etc., instead of the specifics of processor architecture.

High-level language code compiles down to **assembly code**, which then is then assembled into **machine code** (i.e., bits). We will revisit these two low-level program representations very soon.

Back in the day, C was revolutionary. It facilitated the first operating system (Unix) not written in assembly. [Unix](https://en.wikipedia.org/wiki/Unix) is a portable OS, meaning you can write the code for the OS and then move it to a different architecture. That was a big deal! If you write in assembly, you have to customize it for that specific machine. But if you can compile it down from a level above—that’s abstraction, the most important idea in this class.

### Why C?

> **Quote**
> C is not a “very high-level” language, nor a “big” one, and is not specialized to any particular area of application. But its absence of restrictions and its generality make it more convenient and effective for many tasks than supposedly more powerful languages.
>
> -- [Kernighan and Ritchie (K&R), 2nd edition, 1988](http://9p.io/cm/cs/cbook/)

**1. Learn computer science, not programming languages**. At Berkeley, we take pride in having three different languages in our lower division EECS courses: Python, Java, and C. The goal is never just to teach you a language; it’s to teach you computer science. We want you to be fluent so you can decide which language to choose for a particular problem.

**2. Exploit underlying features of the architecture.** We learn C in this class because we can then write programs that involve *memory management, parallelism, and more*. However, note that C is low enough to the silicon that you can be poking at bits and have more control. It also makes it hard to program!

We’re going to show you how much trouble you can get into with pointers and memory leakages. C is not strongly typed, so the compiler can't check everything. It’s almost like a car where you’ve stripped away all the plastic and all you have is wires... and you’re jump-starting it by rewiring those wires. Fun times. More later.

**3. After over 40 years, one of the most popular programming languages is C** (and its derivatives, C++, Objective C, C#). We will soon see that Java adapted a lot from C—because most programmers were already familiar with C syntax.

### C: Disclaimers

C is much more "low level" than other languages you’ve seen. It is inherently unsafe (more later), [has terrible keyword conventions](https://inst.eecs.berkeley.edu/~cs61c/resources/HarveyNotesC1-3.pdf), bizarre variable scoping, ..., the list goes on.

All things considered, C is a _reasonable_ choice for teaching introductory computer architecture. When you write programs in the real-world, however, you have better options, depending on what sort of program you're going for.

If performance matters:

* **Rust** is like a "C but safe" language—if you want the power of C but with more safety. By the time your C program is (theoretically) correct w/all necessary checks, it should be no faster than Rust.
* **Go**: “Concurrency”: Practical concurrent programming takes advantage of modern multi-core microprocessors.

If scientific computation matters:

* **Python** has good libraries for accessing GPU-specific resources. The Python interpreter is written in C. Python can use Cython to call low-level C code to do work. PyTorch, a popular Python library for machine learning, uses C++.
* **Spark** can manage many other machines in parallel.

#### The C Language Is Constantly Evolving

The C programming language standard has had several significant revisions since its inception in 1972.
Just like Python 2 vs Python 3 – same language, but slightly different syntax/features.

A history, from [StackOverflow](https://stackoverflow.com/questions/17206568/what-is-the-difference-between-c-c99-ansi-c-and-gnu-c):

* Pre-1989: K&R C (note K&R 1st ed 1978, [2nd ed 1988](http://9p.io/cm/cs/cbook/))
* 1989/1990: ANSI C
* 1999: C99
* 2011: C11
* 2017: C17
* 2024: C23

We will teach the C17 standard in this course, which is the version of C assumed by `gcc` on our course servers. What's `gcc`? You're about to find out!

#### Try it yourself!

Final disclaimer: you’re not going to learn to code C just by watching videos or reading a book. You have to try it yourself. Go grab an editor and start firing it up!

We will try our best to cover the key aspects of the C language in these course notes. But you should still have a C reference handy. The K&R book ([Kernighan & Ritchie, 2nd edition, 1988](http://9p.io/cm/cs/cbook/) the version with the ANSI red logo) is a must-have for every C programmer.

## Compile vs. Interpret

### Learning Outcomes

* Be familiar with the high-level process of executing a compilable program.
* Understand the tradeoffs of compilation vs. interpretation.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 03.2 - C Intro: Basics: Compile v. Interpret" <https://www.youtube.com/embed/cFN0bX8mlmg?si=BRTt2o6rNEY9crMl>

>

### Compilation vs. Interpretation

There are two main ways a program gets run by a computer: compilation and interpretation.

C is a compiled language. C **compilers** map C programs directly into architecture-specific **machine code**, or bitstrings of `1`s and `0`s. 
An **executable** is a file composed of this binary machine code that can be executed on your computer. Executables are created by compiling source code.

Languages that can be compiled let us transfer programs more easily between different architectures. For example, in 2020, Apple decided to change the architecture for their Mac computer series. They moved Intel-based x86 processors to an ARM processor. Even with this huge move, C programs did not change _that_ much. Instead, the change happened in the compilers themselves, which were also programs. They were rewritten to handle the translation from the high-level C language to the new instruction architectures.

How do Python and Java programs compare? They differ mainly in _when_ a program is converted into low-level machine instructions.

* Java: Converts to architecture-independent bytecode, which is then compiled by a just-in-time compiler (JIT)
* Python: **Interpreted**. Converts to byte code at runtime.

#### Compilation: Advantages

**1. Reasonable compilation time.** Imagine you have two programs, `foo.c` and `bar.c`. Making changes to `foo.c` will not imply that `bar.c` needs to be recompiled. This process is coordinated via `Makefile`s, which you will see in a future course.

**2. Generally much faster runtime performance.** Compiled C will generally run faster compared to functionally equivalent Java code. After all, the compilation process optimizes code for a given architecture.

Note that depending on your application, you may still prefer Python because there are libraries written for Python that are optimized for GPUs; equivalent usable libraries might not exist for C. Python also has [Cython](https://en.wikipedia.org/wiki/Cython), which you may see in a future class.

### Compilation: Disadvantages

**1. Compiled files, including the executable, are architecture-specific.** The executable depends on the processor type (e.g., MIPS vs. x86 vs. RISC-V) and the operating system (e.g., Windows vs. Linux vs. MacOS). 
"**Porting** your code" to a new architecture means rebuilding your executable: copying the `.c` file, then recompiling using `gcc`.

**2. Slower development cycle**: Unlike Python, C doesn't really have a "read-evaluate-print" loop (REPL). Instead, the cycle is "edit file, compile, link, run, find error", meaning that development may be much slower.

**3. Linking is a bottleneck.** A program executable will need to be recompiled when any part of the program changes. Compilation is a lengthy process! While some parts of the compilation process can be sped up—for example, independent program subparts can be compiled in parallel—other parts remain serial, like the linking stage (which we will talk about much later). This "serial bottleneck" is an example of **Amdahl's Law**; more later.

### "Compiling" as a Colloquial Term

**Compiling** a C program colloquially refers to the full process of using a compiler to translate C programs into executables. We will use this term for now.

In reality, this full process has multiple steps:

1. Compiling `.c` files to `.o` files
1. Automatic assembling
1. Linking the .o files into an executable.

We will discuss this as a four-stage process ("CALL": Compile, Assemble, Link, Load) much later in the course.

### Compile-time Errors vs. Runtime Errors

With this two-step process, when coding in C you can experience two categories of errors.

**Compile-time errors** are often syntax-based, e.g., you forget a semicolon. Because C is a type-based language, compile-time errors will also arise if you use an invalid operation on a particular variable. For example, the division operator (`/`) is not defined for [pointer variable types](/courses/cs61c/learn/lec04#learning-outcomes-1), which store addresses, and a program that tries to do so will trigger an error at compile time.

**Runtime errors** occur during the execution of the program. The most common runtime error is a **segfault**, or a segmentation fault. A segfault occurs when you try to access a piece of memory that "does not belong to you."

When programming in C, there are many ways that segfaults can occur. It is important to note that depending on your exact program, not every case below may cause segfaults!

1. Dereferencing a null pointer. This will  _always_ trigger a segfault. Read more about [pointers](/courses/cs61c/learn/lec04#learning-outcomes-1).
1. Attempting to write to read-only memory. This will _always_ trigger a segfault. Read more about [memory layout](#learning-outcomes), and see an example when we discuss [strings](/courses/cs61c/learn/lec04#learning-outcomes-3).
1. Accessing an out-of-bounds index on an array. The index at which a segfault will occur is somewhat unpredictable, hence the security risks of [buffer overflow](/courses/cs61c/learn/lec04#learning-outcomes-2).
1. Accessing a pointer to the heap that has previously been `free`'d. This is implementation-dependent; read more about [the heap](/courses/cs61c/learn/lec05#learning-outcomes-2).
1. Many other potential cases!

The list above will seem like a disjoint list of facts, particularly for students unfamiliar with C. We recommend you return to this list once you have read more about pointers, arrays, and memory layout.

## C vs. Java

### Learning Outcomes

* Use a "Hello World" program to intuit C program structure.
* Do a cursory comparison of C and Java.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 03.3 - C Intro: C v. Java and C Syntax" <https://www.youtube.com/embed/A6ELzsvVEnE?si=PjlUZ4Aisa0PJjle>

>

### Hello World

C program: `hello_world.c`

```c
#include <stdio.h>
int main(int argc, char *argv[]) {
  printf("Hello World!\n");
  return 0;
}
```

Java program: `hello.java`

```java
public class HelloWorld {
  public static void main(String[] args) {
    System.out.println("Hello world!");
  }
}
```

#### Highlights

* In C, we import libraries using `#include`. Here, we include `stdio` for `printf()`, which prints to stdout (here, the command-line).
* There is a `main` function.
  * C is **function-oriented**; unlike Java, this is not an object's method.
  * The return type of `main` is not `void`; it's an integer.
  * By convention, C programs return `0` on success. (The main rationale is it is easier to check equality to zero; we return to this soon)

#### Run Demo

The below instructions are mostly for reference.  Refer to [this section](#learning-outcomes-1) to understand details.

> **Note:** Compile and run C
>
> To run this program, use the command-line program, `gcc`, to compile the program. This creates a binary program with the default name `a.out` ([why the naming?](https://en.wikipedia.org/wiki/A.out#:~:text=out%20is%20a%20file%20format,'s%20PDP%2D7%20assembler.)). Then, run the binary program.
>

```bash
$ gcc hello_world.c
$ ./a.out
Hello World!
```

>
> In practice, rename the binary to something more meaningful, like `hello_world`:
>

```bash
$ gcc -o hello_world hello_world.c
$ ./hello_world
Hello World!
```

>
> You will also find it useful to generate debugging symbols for `gdb`, our debugger.
>

```bash
$ gcc -d -o hello_world hello_world.c
$ gdb hello_world
```

>

### C vs. Java

tab-c-vs-java below is adapted from the [C Programming vs. Java Programming](https://introcs.cs.princeton.edu/java/faq/c2java.html) table, created for Princeton University's introductory CS sequence. Hover over the footnote for more information about each row.

| Feature | C | Java |
| :--- | :--- | :--- |
| Language Paradigm[^language-paradigm] | Function Oriented (programming unit: function) | Object Oriented (programming unit: Class = Abstract Data Type) |
| Compilation[^compile-vs-interpret] | `gcc hello.c` creates machine language code | `javac Hello.java` creates Java virtual machine language bytecode |
| Execution[^compile-vs-interpret] | `./a.out` loads, executes program | `java Hello` interprets bytecodes |
| Dynamic Memory Management[^dmm] | Manual (`malloc`, `free`) (more later) | Automatic garbage collection; `new` both allocates and initializes |
| Variable declaration | Typed declaration; declare before you use it | (same) |
| Function declaration | Use curly braces. `void` means no return value | (same) |
| Accessing a library | `#include <stdio.h>` | `import java.util.*` |
| Comments | Multiline: `/* ... */`, end-of-line: `// ...` | (same) |

| Operator | C and Java |
| :--- | :--- |
| arithmetic | `+`, `-`, `*`, `/`, `%` |
| assignment | `=` |
| augmented assignment | `+=`, `-=`, `*=`, `/=`, `%=`, `&=`, `\|=`, `^=`, `<<=`, `>>=` |
| bitwise logic | `~`, `&`, `\|`, `^` |
| bitwise shifts | `<<`, `>>` |
| boolean logic | `!`, `&&`, `\|\|` |
| equality testing | `==`, `!=` |
| subexpression grouping | `()` |
| order relations | `<`, `<=`, `>`, `>=` |
| increment and decrement | `++`, `--` |
| member selection[^member-selection] | `.`, `->` |
| conditional evaluation[^conditional-evaluation] | `? :` |

[^language-paradigm]:
    Java is an object-oriented language; C is mostly a functional language. In C, the core idea is the function, whereas in Java, it’s the class or abstract data type. While it is possible to write object-like code in C, if programs required objects then you should really be using C++.

[^compile-vs-interpret]:
    We've discussed this in detail in a [previous section](#learning-outcomes-1).

[^dmm]:
    Java manages memory for you with garbage collection. In C, all the safety belts and padded rooms are gone; you do all the memory management yourself, and you can get in trouble very quickly. More next time.

[^member-selection]: Slightly different than Java because there are both structures and pointers to structures, more next time

[^conditional-evaluation]: `cond ? body_true : body_false`

### More Highlights

**1. Variable naming convention**: In C, use `snake_case`[^snake-case], NOT `camelCase` [^camelcase].

[^snake-case]: [Wikipedia](https://en.wikipedia.org/wiki/Snake_case)

[^camelcase]: [Wikipedia](https://en.wikipedia.org/wiki/Camel_case)

**2. Command-line arguments**: In our [`hello_world.c`](#hello-world) program, the `main` function can take in command-line arguments with two parameters:

* `argc` is an integer count of how many arguments you have. The executable itself counts as one argument. If you run something like `./hello_world my_file`, `argc` is `2`.
* `argv`: is a pointer to an array of the arguments themselves, as C strings. We discuss pointers, arrays, and strings in more detail next time. For now, if you run `./hello_world my_file`, the first[^zero-index] argument is the path of the program itself (`./hello_world`) and the second argument is the string `my_file`.

[^zero-index]: Like Python, C arrays and strings are zero-indexed.

**Command-line arguments**: What looks familiar about array syntax?

```c
#include <stdio.h>
int main(int argc, char *argv[]) {
  printf("Received %d args\n", argc);
  for (int i = 0; i < argc; i++) {
    printf("arg %d: %s\n", i, argv[i]);
  }
  return 0;
}
```

**3. Curly braces**: The C language allows for some omission of curly braces for single-line statements—even for control structures like if-else and for. This is the same as in Java, but we didn't tell you. :-)

But just because you can, doesn't mean you should. Because subsequent lines of the control structure are considered outside of the body, omitting curly braces leads to many debugging errors[^curly-braces]:

[^curly-braces]: Stack Overflow: [Is it a bad practice to use an if-statement without curly braces?](https://stackoverflow.com/questions/2125066/is-it-a-bad-practice-to-use-an-if-statement-without-curly-braces)

**Omitting curly braces**: Which lines are printed?

```c
#include <stdio.h>
int main(int argc, char *argv[]) {
    int x = 0;
    if (x == 0)
        printf("x is 0\n");
    if (x != 0) // careful!
        printf("x not 0 line 1\n");
        printf("x not 0 line 2\n");
    return 0;
}
```

## C Variables

### Learning Outcomes

You are not expected to learn the many, many details of C off the bat. But you should know how to declare and initialize variables.

* Declare and initialize basic variable types in C.
* Use `stdint.h` typedefs where possible, because widths of basic integer types are processor-dependent.
* Always remember that uninitialized variables contain garbage.
* Remember that all values in C can be cast to booleans, and the only `false` values are `0`, `NULL`, and `false`.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 03.1 - C Intro: Basics: Intro and Background" <https://www.youtube.com/embed/euf_2BqbdIw?si=a2uoMhvfi4gXmZ2_>

>

### C Basic Types

Just like in Java, all C variables are typed.

| Type | Description | Example |
| :--- | :--- | :--- |
| `int` | Integer Numbers (including negatives) | `0`, `78`, `-217`, `0x7337` |
| `unsigned int` | Unsigned Integers (i.e., non-negatives) | `0`, `6`, `35102` |
| `float` | Floating point decimal | `0.0`, `3.14159`, `6.02e23` |
| `double` | Equal or higher precision floating point | `0.0`, `3.14159`, `6.02e23` |
| `char` | Single character | `'a'`, `'D'`, `'\n'` |
| `short` | Shorter int | `-7` |
| `long` | Longer int | `0`, `78`, `-217`, `301720971` |
| `long long` | Even longer int | `3170519272109251` |

#### Why are variables typed?

A variable's type is fixed at compile-time and cannot change for the duration of the program. This actually helps the compiler determine how to translate the program to machine code designed for the computer’s architecture:

* How many bytes does this variable take up in memory?
* What operators can this variable support?

`uint16_t y = 38;`

* `y` stores a 16-bit unsigned integer. (See [below](#sizes-of-integer-types) regarding `uint16_t`)
* `y` is initialized to a 16-bit unsigned representation of 38, i.e., the 16 bits `0000 0000 0010 0110`.

#### `sizeof`

> **Note:** `sizeof` is a compile-time operator
>
> **The size of a variable is known at compile time**. We will see why when we discuss C memory management in a few lectures.
>
> `sizeof(arg)` is **not a function call**! Instead, the C compiler resolves every `sizeof(arg)` value to the size of a data type or variable `arg`, in **bytes** and continues compiling the resulting program.
>

While types of variables can't change, you can typecast values and define new variable types. This is discussed in the [laundry list](#learning-outcomes-4).

#### Sizes of Integer Types

> **Tip:** Quick Check
>
> Which of the following is true about the `int` C data type?
> Select all that apply.
>
> * A. Two's complement integer
> * B. Contains all integers in the range $[−32767, +32767]$
> * C. `sizeof(int) = 2`
> * D. `sizeof(int) = 16`
> * E. `sizeof(int) = 4`
> * F. `sizeof(int) = 64`
> * G. None of the above
>
> Note: $2^{15} = 32768$.
>

> **Note:** Show Answer
>
> Only (A) is always true across processors. The C standard does not define the size of `int`; it only guarantees that it is at least 8 bits wide.

The C standard does not define the absolute size of all integer types! The standard only defines that **`char` is 1 byte wide**. All other types have _relative_ size guarantees:

$$
\texttt{sizeof(long long)} \geq \texttt{sizeof(long)}  \geq \texttt{sizeof(int)} \geq \texttt{sizeof(short)}
$$

Remember, C was built for efficiency. Early on, they determined that the size of `int` was the size most efficient to read, write, and operate on two's complement numbers. So a 32-bit machine would often have 4-byte integers (4 bytes = 32 bits) if the datapath was built for 32-bit values, and a 64-bit machine would have 8-byte integers (8 bytes = 64 bits), but not always.

| Language | size of integer (in bits) |
|:--- | :--- |
| Python | $\geq$ 32 bits (plain ints), infinite (long ints) |
| Java | 32 bits |
| C | Depends on computer; 16 or 32 or 64 |

To write a C program, then, one would _really_ need to know the intricacies of hardware. But this loses the benefit of portability; code that assumes an $N$-bit-wide datatype (say, because we want to represent $2^N$ non-integer things) might use `int`, then need to change types to work on another machine.

> **Tip:** Use `inttypes.h` or `stdint.h`
>
> We encourage you to use `inttypes.h` or `stdint.h`, part of the C standard library[^inttypes-vs-stdint]. It specifies unsigned and signed types[^typedef-int] like `uint8_t` and `int32_t`, where width is specified in bits. So `int32_t x;` would declare `x` as a 32-bit wide signed integer that uses two's complement representation.
>

[^typedef-int]: More precisely, `inttypes.h` declares many `typedef` names of the form `intN_t` and `uintN_t` that designate two's complement and unsigned integer types, respectively, of specific bitwidth `N`.

[^inttypes-vs-stdint]: See [StackOverflow](https://stackoverflow.com/questions/7597025/difference-between-stdint-h-and-inttypes-h) for differences between `inttypes.h` and `stdint.h`. For the purposes of this class, either is fine.

### Variable declaration and initialization

**Cautionary note**: A lot of C has "undefined behavior." It is totally possible for a C program to run one way on one computer and some other way on another. It is even possible to run differently each time the program is executed on the same machine![^heisenbug]

[^heisenbug]: “Heisenbugs” are bugs that seem random/hard to reproduce, and seem to disappear or change when debugging. By comparison, "Bohrbugs" are repeatable and reproducible.

Consider the following code. What is printed?

```c
#include <stdio.h>
int main(int argc, char *argv[]) {
    int32_t x = 0;
    int32_t y;
    
    printf("before: x=%d, y=%d\n", x, y);
    x++;
    y += x;

    printf(" after: x=%d, y=%d\n", x, y);
    return 0;
}
```

I tried running this on the CS 61C machines and got the following output the first time, and different output after I inserted some comments:

```
before: x=0, y=22621
 after: x=1, y=22622
```

> **Note:** Unlike Java, C variable declarations do **not** initialize variables to default values.
>
> Take a look at line 4. Line 4 just **declares** `y` as type `int`; it does not **initialize** `y` to any default value. 
>
> Why doesn't Line 8 cause an error? Recall that any 32-bit value can be interpreted as a two's complement integer. At compilation time, the compiler recognizes that `y += x;` is a valid operation based on the types of `x` and `y`. At runtime, the program simply takes whatever 32 bits are at `y` and adding the value of `x`, then updating those 32 bits.

After editing comments and rerunning, I got different output a second time. What's happening?

### The C `bool` type

The `bool` type is a built-in type as of C23. For earlier versions (e.g., C17), we need to `#include <stdbool.h>` for definitions of `true` and `false`.

Values in C are truthy—meaning, every value can be interpreted as true or false.

* False values:
  * `0`, i.e., all bits of this value are 0
  * `NULL`, which is also defined as `0`, but is commonly used for pointers. More later.
  * `false`, if `stdbool.h` is used
* True values: Everything else.[^truthy-python]

[^truthy-python]: Python also has truthy and falsy values. See [Stack Overflow](https://stackoverflow.com/questions/39983695/what-is-truthy-and-falsy-how-is-it-different-from-true-and-false).

> **Tip**: Quick Check
>
> What does the following code do?
>

```c
if (42) {
  printf("meaning of life\n");
}
```

>

> **Note:** Show Answer
>
> It prints `meaning of life` (plus a newline) because regardless of the integer width used, the constant `42` will have a non-zero bit representation. All non-zero bit representations are `true`.

## C Syntax

### Learning Outcomes

Treat this note as reference material until you need it. 

* Navigate the large laundry list of C topics here, and use the K&R reference to fill in details.
* Pay special attention to `typedef` and `struct`, which are used to declare and organize more complex data types.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 03.1 - C Intro: Basics: Intro and Background" <https://www.youtube.com/embed/euf_2BqbdIw?si=a2uoMhvfi4gXmZ2_>

>

> **Note**
> Treat the rest of this note as reference material until you need it. The `typedef` and `struct` keywords will be particularly useful to know early.

#### `typedef`

`typedef` allows you to create an additional name (alias) for another data type.

```c
typedef uint8_t BYTE;
BYTE b1, b2;
```

The above code defines `BYTE` as another name for `uint8_t`, allowing us to declare `b1` and `b2` both as `BYTE` type. Side note: We don't recommend declaring multiple variables within the same value as above; it leads to confusing types when we introduce pointers next time.

#### Structs

`struct`s are structured groups of variables. A `struct` is an abstract data type definition. It feels very much like Python where you have a class and dot fields, but you have a lot more control.

Structs and `typedef`s are often used in tandem[^typedef-struct]. Longer example:

[^typedef-struct]: Read more on [StackOverflow](https://stackoverflow.com/questions/1675351/typedef-struct-vs-struct-definitions).

```c
typedef struct {
    uint16_t length_in_seconds;
    uint16_t year_recorded;
} SONG;

SONG song1;
song1.length_in_seconds  =  213;
song1.year_recorded      = 1994;

SONG song2;
song2.length_in_seconds  =  248;
song2.year_recorded      = 1988;
```

> **Note:** Code, explained
>
> * Lines 1 - 4: `SONG` is an alias for `typedef struct {uint16_t length_in_seconds; uint16_t year_recorded; }`.
> * Line 6: Declare `song1` as a struct that has two `uint16_t` variables, `length_in_seconds` and `year_recorded`.
> * Line 7-8: Instantiate the data within the `song1` variable.
> * Lines 10-12: Do something similar for `song2`.

Important:

* Structs are **not** objects.
* The dot (`.`) operator is therefore not a method call; it merely accesses data at a specific location. More later.

#### C Preprocessor Macros, `#define`

`#define PI (3.14159)` is a CPP (C Preprocessor) macro. Prior to compilation, preprocess by performing string replacement in the program based on all `#define macros`. The line above replaces all `PI` with `(3.14159)` and in effect makes `PI` a "constant."

You often see CPP macros defined to create small "functions". But remember that because `#define` is effectively string replacement, these aren't actual functions—instead, you are simply changing the text of the program.

Because `#define` is effectively string replacement, this can produce interesting errors. For example:

```c
#define min(X,Y) ((X)<(Y)?(X):(Y))
next = min(w, foo(z));
```

is translated to this code, before compiling:

```c
next = ((w)<(foo(z))?(w):(foo(z)));
```

If `foo(z)` has a side effect, that side effect will occur twice!

> **Note:** More about CPP
>
> C source files first pass through the macro preprocessor (C Preprocessor or CPP) before the compiler sees code. For example, the CPP replaces comments with a single space.
>
> All CPP commands begin with `#`:
> * `#include "file.h"`: Inserts `file.h` into output
> * `#include <stdio.h>`: Looks for `stdio.h` in a standard location, but otherwise equivalent to previous item
> * `#define PI (3.14159)`: Define constant
> * `#if/#endif`: Conditionally include text. Useful if this C program will be compiled onto different machines and therefore require architecture-dependent libraries
>
> To see the result of preprocessing, you can use the `-save-temps` option in `gcc`. Read the GCC docs for more on [CPP](http://gcc.gnu.org/onlinedocs/cpp/) and [macros](https://gcc.gnu.org/onlinedocs/cpp/Macros.html).
>

#### Constants and Enums

The keyword `const` declares a **constant**; the variable is assigned a typed value once in the declaration. You can have a constant version of any of the standard C variable types, but values can't change during entire execution of program.

```c
const float  golden_ratio = 1.618;
const int    days_in_week = 7;
const double the_law      = 2.99792458e8;
```

An **enum** is a nice feature for enumerated constants. It declares a group of related integer constraints, like red=0, green=1, blue=2:

```c
enum cardsuit {CLUBS, DIAMONDS, HEARTS, SPADES};
enum color {RED, GREEN, BLUE};
```

My strong recommendation: don't peek under the hood to find out what those bits are. Instead, use the abstraction; your code should work even if you rearrange the ordered set.

#### Control Flow

Very similar to Java. Not much to say here beyond two items:

**Curly braces**: Bodies of if-else conditionals and loops can be surrounded by curly braces or stand-alone. See the [previous section](#c-vs-java-1).

**While loops**: In addition to the standard `while` loop, C also has the `do-while` loop:

```c
do statement while (expression);
```

**Switch**: Until you reach a `break` statement, you will continue to execute statements, even those in subsequent `case`s.

```c
// this block runs through all statements
switch (expression){
  case const1:    statements
  case const2:    statements
  default:        statements
}

```

When writing C code, we don't recommend the `do-while` loop, nor the dreaded `goto`. But we'll find both ideas useful when we discuss control flow in assembly language. More (much) later.

#### Functions

Two example functions:

```c
int number_of_people(int class1, int class2) {
  return class1 + class2;
}

float dollars_and_cents(float cost) { return cost; }
```

* You have to declare the type of data you plan to return from a function.
* The `return` type can be any C variable type (or `void`), and is placed to the left of the function name. The `void` return type implies that no value will be returned; we return to this later in the course.
* Parameters also must be typed.

Variables and functions must be declared before use. In older C versions, this meant that all function declarations needed to be at top of files, or included in headers. Function implementations could be described later in the file. In more recent C, functions can be used so long as they are declared in the file.

### Header files

Header files allow you to share functions and macros across different source files. For more info, see the [GCC header docs](https://gcc.gnu.org/onlinedocs/cpp/Header-Files.html#Header-Files).

## Summary

### And in Conclusion$\dots$

* C was chosen to exploit underlying features of HW. 
  * We will begin discussiong memory management in a lot more detail next time with pointers and arrays.
* C is compiled and linked to make executable.
  * Pro: Speed
  * Con: Slow edit-compile cycle
* C looks mostly like Java, except no object oriented programming
  * Abstract Data Types are defined through structs; more next time
  * `bool`: `0` and `NULL` are false. Everything else is true.
  * Use `intN_t` and `uintN_t` for portable code!
* Uninitialized variables contain **garbage**.
  * “Bohrbugs” (repeatable) vs “Heisenbugs” (random)

### Textbook Reading

K&R Ch. 1-5

### Additional References

* [C reference Slides](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/garcia_c_reference_slides.pdf)
* [Brian Harvey's Intro to C](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/HarveyNotesC1-3.pdf)

### Exercises

Check your knowledge!

#### Conceptual Review

**Official practice (think it through yourself first, then expand the solution to compare)**

1. **True/False**: In compiled languages, the compile time is generally pretty fast, however the run-time is significantly slower than interpreted languages.

<details>
<summary>Solution (official)</summary>


**False.** Reasonable compilation time, excellent run-time performance. It optimizes for a given processor type and operating system.



<!--See: [Lecture 3 Slide 18](https://docs.google.com/presentation/d/1Wx65MzIzJa-dJvrE2IwTm7EGNP0DmiXi1haFtBj69No/edit?slide=id.g32e1ad37bb7_0_314#slide=id.g32e1ad37bb7_0_314)-->

</details>