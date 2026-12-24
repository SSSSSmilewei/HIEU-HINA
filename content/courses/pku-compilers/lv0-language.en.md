> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv0.4 Choose your programming language

Since the fall semester of 2021, in Compiler Practice, you can use C, C++, or Rust to develop your compiler.

## Getting the project template

In Compiler Practice, whether it is the online judge system or the local automated test scripts, your compiler repository is required to have a configuration file for one of Make/CMake/Cargo. This way, the evaluation tools can use Make/CMake/Cargo to compile your compiler and perform subsequent evaluation.

Considering that most students are not familiar with these tools, we have created three corresponding project templates. The templates already contain directly usable `Makefile`, `CMakeLists.txt`, or `Cargo.toml`. You can create new source code files in the `src` directory of the template, and then start developing your compiler.

* **Make template:** Refer to [`sysy-make-template`](https://github.com/pku-minic/sysy-make-template); students developing a compiler in C/C++ can refer to it.
* **CMake template:** Refer to [`sysy-cmake-template`](https://github.com/pku-minic/sysy-cmake-template); students developing a compiler in C/C++ can refer to it.
* **Cargo template:** You do not need any template; you only need to execute `cargo new <project-name>` with the Rust toolchain installed, and then a directory named `<project-name>` will appear in the current directory. You can just develop in this directory. Of course, to correspond with the Make/CMake templates, we still created a project called [`sysy-cargo-template`](https://github.com/pku-minic/sysy-cargo-template).

Be sure to read `README` in the template carefully. If you use the Make/CMake template, you should update the value of the `CPP_MODE` parameter in `Makefile`/`CMakeLists.txt` according to the language you choose (C/C++).

## Recommended development approach

We recommend that you:

1. Complete Docker configuration on your host machine (Windows/macOS/Linux).
2. Install and configure a suitable editor/IDE on your host machine, such as VS Code or IDEA.
3. Choose the corresponding project template and develop your compiler on the host machine.
4. Configure GitLab on the online judge platform, upload your project, and always use Git to manage your code.
5. When local testing is needed, use the automated test scripts in the Docker environment for testing (introduced in later chapters).
6. When online judging is needed, submit your GitLab repository to the online judge platform (introduced in later chapters).

After the course ends, if you don't want to take anything away, you only need to:

1. Delete your project.
2. Delete the lab environment image in Docker; if necessary, you can also delete Docker.

## Recommended Programming Language

**Normally, we recommend that you use C/C++ to develop your compiler.** This is the safest choice, because you must have learned/used these two programming languages in many other courses. In the compiler practice, in addition to programming in C/C++, you will also encounter many other problems, such as:

* How to divide your project into multiple parts and split them into multiple files for implementation?
* How to construct complex data structures using C/C++?
* How to manage memory elegantly?
* How to debug, locate, and solve some problems that seem to have no clue?

and so on. If you were previously limited to “knowing how to program in C/C++”, I believe that after completing the compiler practice, you will have a more comprehensive understanding of “how to use C/C++ to solve an engineering problem”.

**We recommend that students who have previously been exposed to Rust and are interested in Rust use Rust to develop your compiler:**

* On the one hand, the Koopa IR framework used in the course is itself developed in Rust; it provides richer interfaces and more reasonable abstractions at the Rust level.
* On the other hand, if you have not previously completed a relatively complex project using Rust, then developing a compiler in Rust will be a very good start, and we believe that after this, your understanding of Rust will also advance further.

**We do not recommend that students who have never been exposed to Rust, are not sensitive to concepts such as memory management/ownership, and lack confidence in their coding ability use Rust to develop a compiler.** For these students, getting started with Rust in compiler practice may be relatively painful.
