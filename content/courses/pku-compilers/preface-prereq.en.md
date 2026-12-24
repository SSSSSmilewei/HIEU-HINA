> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Prerequisites

This section introduces some prerequisite knowledge required for the compiler principles course practice. If you are not familiar with it, it is recommended that you spend some time learning it.

## How to Use Linux

Some basic things you need to know:

* **Run a program in the current directory:** `./<program>`. For example, if you have compiled your compiler in the current directory and the file name is `compiler`, you can execute `./compiler`.
* **View the return value of the previous command:** `echo $?`. For example, you can execute `<command>; echo $?` in the Shell to run a command and output its return value at the same time.
* **Redirect output:** If you want to redirect the content that a command outputs to standard output (`stdout`) to a file, you can execute `<command> > <output-file>`. For example: `ls > output.txt`.
* **Redirect input:** If you want to use the content of a file as the input content (`stdin`) of a command, you can execute `<command> < <input-file>`. For example: `wc -l < input.txt`.
* **Pipe:** If you want to run multiple commands and use the standard output of the previous command as the standard input of the next command, you can execute `<cmd1> | <cmd2> | ... | <cmdN>`. For example: `cat hello.txt | grep "hello" | wc -l`.

Some commonly used commands:

* `cd <dir>`: Switch to a directory.
* `pwd`: Output the current directory.
* `ls`: Output all files in the current directory.
* `mkdir <dir>`: Create a new directory.
* `cp <src> <dst>`: Copy the source file to the destination.
* `mv <src> <dst>`: Move the source file to the destination.
* `rm <file>`: Delete a file.
* `man <command>`: Display the usage of a command.

Recommended [Linux Tutorial for Beginners](https://nju-projectn.github.io/ics-pa-gitbook/ics2021/linux.html).

## How to Use Git

Git is a version control system (version control system, VCS). What is version control? Why do we need version control?

Imagine you are developing your compiler, and you decide to implement a new feature for it, but adding this feature requires modifying a large amount of previous code. You grit your teeth, steel yourself, pull an all-nighter, and finally finish adding this feature, and all the problems encountered during compilation are fixed as well. Full of confidence, you open the OJ and submit:

*“tmd, not a single test case passed.”*

You sit on the chair in your dorm, gusts of cold wind blowing in through the window, and looking at the submission page filled with WAs, your heart has long gone cold.

“If only I could go back to before adding this feature.” you think. But you do not have the pink big cat, nor SERN's LHC (and assistant), and even less the Shield of Time; those past times can never be returned to.

However, the greatest fortune in misfortune is that you managed your code with Git.

You skillfully type `git reset xxx` in the command line, and in an instant, everything returns to before that day.

Some basic things you need to know:

* **Initialize Git repository:** In the repository directory, `git init`.
* **Ignore changes to some files:** Place a `.gitignore` file in the corresponding directory, and add rules for the files to be ignored in that file.
* **View repository status:** `git status`.
* **Stage changes:** `git add <file>`, or `git add -A` to stage all changes.
* **Commit changes:** `git commit`; the default editor will pop up and ask you to enter a commit message. You can also directly run `git commit -m "<message>"`.
* **Add a remote repository:** `git remote add <name> <repo-url>`.
* **Push local commits to the remote:** `git push`.
* **View all commit records:** `git log`, from which you can see the hash value of a commit.
* **Reset the repository to the state of a certain commit:** `git reset <commit-hash>`.
* **Create a new branch from the current commit and switch to it:** `git checkout -b <branch>`.
* **Switch to a branch:** `git checkout <branch>`.
* **Delete a branch:** `git branch -D <branch>`.

The above mentioned that `.gitignore` can make Git ignore certain files in a directory and prevent them from appearing in the Git repository. What is this useful for?

During development, you will inevitably produce some things that are **“only useful to yourself”** and **“not worth keeping permanently”**. For example, during development you may want to write a few simple inputs to test your program, or to verify whether some part of your program is written correctly, so you create a file named `test.txt`, write some test content in it, and then have your program read this file when debugging locally.

`test.txt` is obviously just a file used to store some temporary content that is only useful to yourself; you do not want Git to record changes to this file every time (because it is meaningless), so you can write it into `.gitignore` to make Git ignore it.

Other similar cases include: you use VS Code or IDEA to develop your compiler, and these code editors/IDEs may generate some configuration files (`.vscode` or `.idea`) in the project. These files usually also do not need to be recorded by Git, because they contain some of your personal configurations.

In addition, you may also use a code generator. The generator reads an input file that describes the generation rules and generates the corresponding code based on it. For example, in Compilers Practice, you will likely use Flex/Bison, which generate the lexer and parser C/C++ files and header files according to the contents of the `.l`/`.y` files.

In this case, you should **keep only the input files fed to the generator in Git**, and should not keep the code generated by the generator. Because as long as you have the code generator installed, you can always regenerate the code from these input files; recording the generated code in Git is meaningless and sometimes even causes problems. For example, you modify the generator rules but do not update the generated code, so after you submit for evaluation, the judge pulls the wrong code, and your compiler fails the evaluation. Then you stare at the rule description, unable to figure it out, and a whole day passes just like that.

Recommended:

* [Learn Git Branching](https://learngitbranching.js.org).
* [Git Quickstart](https://nju-projectn.github.io/ics-pa-gitbook/ics2021/git.html).

## How to use GDB/LLDB

There are several ways to debug a program:

* **Staring hard at the code:** Basically useless.
* **The print method:** Useful for small problems, but once the problem becomes complex, you will get lost in a huge amount of logs, your brain will be overloaded, and it will be hard to extricate yourself.
* **Using the debugging features provided by an IDE:** Fairly useful, but also fairly complicated. Moreover, in some cases you cannot solve the problem with an IDE's debugger, for example, when the RISC-V program generated by your compiler runs in QEMU and a segmentation fault occurs, you need to debug that program inside QEMU.
* **Using debuggers such as GDB/LLDB:** Very useful, with an extremely wide range of applicability, but relatively hard to get started with.

Some basic things you need to know:

* **Compile a C/C++ program with debug information:** `gcc/g++ -g -O0 ...`.
* **Load a program with the debugger:** `gdb/lldb <program>`.
* **Load a program with the debugger and specify startup arguments:** `gdb --args <program> <args> ...`, `lldb <program> -- <args> ...`; at this point you will enter the debugger's command line. All subsequent commands need to be executed in the debugger's command line.
* **Add a breakpoint:** `b <function>`, `b <file>:<line>`.
* **Delete a breakpoint:** GDB: `d <breakpoint-id>`, LLDB: `br del <breakpoint-id>`.
* **View all breakpoints:** GDB: `info b`, LLDB: `br list`.
* **Run the program:** `r`.
* **Step execution, skipping over functions:** `n`.
* **Step execution, stepping into functions:** `s`.
* **Continue execution until a breakpoint/error:** `c`.
* **View the call stack:** `bt`.
* **Switch call stack:** GDB: `frame <index>`, LLDB: `frame select <index>`.
* **Pause execution:** `Ctrl + C`.
* **Quit:** `q` or `Ctrl + D`.

An example:

Your compiler has a segmentation fault—debugging this kind of problem with the `print` method is very inefficient, because it is hard to know exactly where your compiler segfaulted, and thus impossible to know where to insert `print`. In this situation, you might as well use a debugger to load and run the program; when the program segfaults, the debugger will stop and enter a command line for you to operate. At this point you can use `bt` to view the call stack, locate the error, then set a breakpoint at an appropriate place and rerun the program for further debugging.

Recommended:

* [GDB cheat sheet](https://darkdust.net/files/GDB%20Cheat%20Sheet.pdf).
* [GDB to LLDB command map](https://lldb.llvm.org/use/map.html).

## How to write a simple Makefile

You may be very familiar with using an IDE to develop simple C/C++ programs: create a new project, write code, press the run button, BOOM, and the program runs ~(of course, it may also fail to run)~. But when using a command-line environment, you may have no idea how to compile/run the C/C++ programs you write.

Of course, being clever, you may know how to use `gcc`/`g++`:

```
gcc hello.c -o hello
```

Great, we can compile our code directly by invoking the compiler, and then simply run the generated program directly. Typing commands by hand fully meets the need, it isn't too troublesome each time, and it even sounds cool.

However, in the compiler practice course, the program you write usually does not consist of just a single simple C/C++ source file. It may even include non-C/C++ files, such as `.l`/`.y` files. At this point, you cannot compile your compiler with a single command:

```
flex -o lexer.c lexer.l
bison -d -o parser.c parser.y
gcc lexer.c parser.c ast.c ... -o compiler
```

Imagine that if you had to manually type the large pile of commands above every time just to get your own compiler, you would be extremely annoyed. Of course, a smarter you would think of writing a Shell script:

```bash
#!/bin/bash

flex -o lexer.c lexer.l
bison -d -o parser.c parser.y
gcc lexer.c parser.c ast.c ... -o compiler
```

Doing so can certainly solve the problem, but it also brings another problem: you must recompile all C/C++ source files every time. You might think: is that even a problem? If the amount of code in the compiler you develop is not particularly small, you will clearly feel that, compared with compiling programs that have only a single source file, compiling your entire compiler takes longer. And if the scale of the program you write further increases (for example, you write an operating system or a browser kernel), the time required for a complete compilation will also increase greatly.

Is there a way to shorten the compilation time? Actually, there is. Everyone knows that C/C++ source files go through compilation and linking steps before they become executable files, so when `gcc` compiles your compiler, it actually performs the following operations:

```
gcc lexer.c -c -o lexer.o
gcc parser.c -c -o parser.o
gcc ast.c -c -o ast.o
...
gcc lexer.o parser.o ast.o ... -o compiler
```

The last step is linking; all the preceding steps are compilation. It is not hard to see that, given that we have already performed compilation/linking once before, if the contents of a `.c` file (and its `include` header files) have not changed, there is no need to compile it into a `.o` file again—after all, it has already been compiled before, and compiling it again will not change the result. If we no longer repeatedly compile source files that have not changed, the compilation time can be greatly reduced.

Going a step further, we can write a script to check whether the source files of our compiler have changed. If not, we do not recompile this file. In fact, this is what `Makefile` does. We can write the previous Shell script in the form of `Makefile`:

> **Warning:** Warning: When Docsify renders a code block, it will replace the tab indentation inside it [all replaced with spaces](https://github.com/markedjs/marked/issues/1668), but only tab indentation can be used in `Makefile`, so do not copy the code below directly from the web page.

```makefile
compiler: lexer.o parser.o ast.o
	gcc lexer.o parser.o ast.o -o compiler

lexer.o: lexer.c
	gcc lexer.c -c -o lexer.o

parser.o: parser.c
	gcc parser.c -c -o parser.o

ast.o: ast.c
	gcc ast.c -c -o ast.o

lexer.c: lexer.l
	flex -o lexer.c lexer.l

parser.c: parser.y
	bison -d -o parser.c parser.y
```

Execute the following in the command line:

```
make compiler
```

Then, `make` will automatically generate the file `compiler` for us based on the contents of `Makefile`.

The basic syntax of `Makefile` is actually quite simple. You may notice that many `file1: file2 file3 ...` patterns appear in the example above. Their meaning is: to generate `file1`, you must ensure that `file2`, `file3`, ... exist; if they do not exist, generate the corresponding files. The indented content following this line describes how to generate the file before the colon.

Therefore, `Makefile` in the example describes the following: to generate `compiler`, you must ensure that `lexer.o`, `parser.o`, and `ast.o` exist. If these files exist, use the command `gcc lexer.o parser.o ast.o -o compiler` to generate the file `compiler`; if these files do not exist, try to use the other rules written in the file to generate these files. The subsequent rules are similar and will not be described again.

Of course, we can actually execute the following directly on the command line:

```
make
```

This is equivalent to `make compiler`, because when no file is specified for `make`, `make` will look for the first rule that appears in `Makefile` and then generate the file corresponding to that rule.

`make` not only checks whether the files exist, but also checks whether the files are up to date. In the `compiler: lexer.o parser.o ast.o` rule, if `lexer.o`, `parser.o`, and `ast.o` all exist, but one of these files is “not up to date,” then `Makefile` will also regenerate these files, and then use the updated files to generate `compiler`.

How does `make` determine whether a file is up to date? Suppose we have already run `make` once, then modified `lexer.l`, and run `make` again. `make` will perform the following operations:

* Check whether `compiler` needs to be updated. If a file does not exist, or among the other files it depends on, some file does not exist or needs to be updated, then this file needs to be updated.
  * `compiler` exists and depends on `lexer.o`, `parser.o`, and `ast.o`; check whether these three files need to be updated.
    * `lexer.o` exists and depends on `lexer.c`; check whether this file needs to be updated.
      * `lexer.c` exists and depends on `lexer.l`; check whether this file needs to be updated.
        * `lexer.l` exists and has been modified. This file has no corresponding update rule, so `make` will not do anything about it. You can understand this as `make` considering that this file has already been updated by the user.
      * `lexer.c` needs to be updated; execute `flex -o lexer.c lexer.l` to update the file.
    * `lexer.o` needs to be updated; execute `gcc lexer.c -c -o lexer.o` to update the file.
    * Check whether `parser.o` and `ast.o` need to be updated. Neither of them needs to be updated.
  * `compiler` needs to be updated; execute `gcc lexer.o parser.o ast.o -o compiler` to update the file.
* All files that need to be updated have been updated, `make`'s task is complete, and it exits.

In the above way, `make` implements the feature of “recompiling only the files we have modified,” saving compilation time.

Of course, you may feel that the example `Makefile` we gave is too verbose. For example, all `.o` files actually depend on the `.c` file with the corresponding filename, and their build methods are also exactly the same, so why should we write similar rules three times? `make` provides some syntax to help us simplify how we write `Makefile`:

```makefile
compiler: lexer.o parser.o ast.o
	gcc $^ -o $@

%.o: %.c
	gcc $^ -c -o $@

lexer.c: lexer.l
	flex -o $@ $^

parser.c: parser.y
	bison -d -o $@ $^
```

As for what the above syntax means, we will not elaborate further here; you can consult the relevant sections in the `make` manual ([Pattern Rules](https://www.gnu.org/software/make/manual/make.html#Pattern-Rules) and [Automatic Variables](https://www.gnu.org/software/make/manual/make.html#Automatic-Variables)).

Recommended:

* [GNU make](https://www.gnu.org/software/make/manual/make.html).

## Why This Section Exists

According to MaxXing's observations, some students indeed have no understanding at all of the basic usage of certain tools. The following situations have even occurred in past years' course practice:

* Some students do not know that when executing a file in the current directory in a Linux shell, they need to add `./` before the file name.
* Some students do not understand why the code they wrote (`xxx.c`) cannot `#include <iostream>`.
* Some students do not understand the role of `.gitignore` files and submit a huge number of files to the platform every time (the OJ server suffers).
* Some students have no idea how to debug their own programs and can only randomly modify their code each time, relying on luck to pass the test cases.

Considering that universities may not specifically teach such common-sense content (but obviously **this is unreasonable**), the occurrence of these phenomena is understandable. However, before starting the labs, you must have a basic understanding of this; otherwise, what lies ahead of you will be a road to hell.

I strongly recommend that everyone take some time to learn MIT's [The Missing Semester of Your CS Education](https://missing.csail.mit.edu/); this will be of considerable help to your daily development.
