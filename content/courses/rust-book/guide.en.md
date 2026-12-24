# Study guide: how to get through this course

> This page was written by HINA and is not part of the original book. The text comes from *The Rust Programming Language* (MIT or Apache-2.0) and the Chinese translation by the Rust Chinese community (MIT).

## What this course covers

Rust is a compiled language often used for command-line tools, servers and low-level software. What sets it apart is that there is no garbage collector and you do not call `free` yourself. Instead, the **compiler** checks how memory is used against a set of rules called ownership. Problems such as dangling pointers and double frees are mostly caught at compile time.

The book falls roughly into four parts:

1. **Basic syntax** (Chapters 1–3, 5, 6): installation, variables, types, functions, control flow, structs, enums and `match`.
2. **The core of Rust** (Chapters 4, 7–10): ownership and borrowing, modules, common collections, error handling, generics, traits and lifetimes.
3. **Engineering skills** (Chapters 11–16): testing, a command-line project, closures and iterators, Cargo, smart pointers and concurrency.
4. **Advanced topics and wrap-up** (Chapters 17–21, optional): async, object-oriented style, pattern syntax, `unsafe` and macros, and a multithreaded web server project.

## What you need before you start

Variables, loops, functions, arrays and structs in C are enough. If you have used pointers with `malloc` and `free`, you will see more easily what problem Chapter 4 solves. You should be able to change directories and run commands in a terminal.

A few differences from C are worth keeping in mind:

| Habit from C | In Rust |
|---|---|
| Variables can be changed by default | Immutable by default; write `let mut` to change one |
| After `b = a` both can be used | A value such as a `String` is **moved** and `a` can no longer be used |
| Pointers can alias and write freely | Either many read-only references or one mutable reference |
| Errors go through return values or globals | The `Result` type; the compiler warns if you ignore it |

## Installation

Follow Chapter 1 and install with `rustup`, which also installs the compiler `rustc` and the build tool `cargo`. On Windows you also need the Visual Studio build tools; the installer tells you.

If downloads from China are slow or fail, you can use a mirror. Some university mirror sites serve the Rust toolchain and crates.io. Their settings change, so follow the mirror's help page and the official page at <https://www.rust-lang.org/tools/install>.

Afterwards, `rustc --version` and `cargo --version` should both print a version number. The examples use the 2024 Edition, so install a recent stable release.

## This site cannot run Rust

On the web pages you can only read code and answer choice and fill-in questions. Create a project with `cargo new` on your own computer to run code.

For hands-on practice we recommend the official **rustlings**: small exercises where you fix code that does not compile or is unfinished. Run `cargo install rustlings`, then `rustlings init`, enter the new directory and run `rustlings`. The exercise numbers roughly follow the book. See <https://rustlings.rust-lang.org> for the current instructions.

## How to study each chapter

1. While reading, guess whether the code compiles and what it prints before you read on.
2. Code blocks whose first line says they do not compile are wrong on purpose. Type them in, read the compiler error, then fix them as the text does.
3. Chapters 2, 12 and 21 are projects. Type along rather than just reading.
4. Do the practice questions on each page.
5. Do the matching rustlings exercises.

Wrestling with the compiler is normal. Read the first error first: which line it points to and what it suggests. For a longer explanation of an error code, run `rustc --explain E0502` with your code number.

## Pace

At about 6 hours a week the required part (Chapters 1–16) takes roughly two months. This is an estimate and varies from person to person. Chapters 4, 10 and 15 are harder; reading them twice is normal.

## What you can skip

- Chapters 17–21 and the appendices are optional. Read Chapter 17 on async after Chapter 16, when you actually need to write network programs.
- The web server in Chapter 21 is a good final project if you have time.
- Chapter 14 is about publishing crates; skim it if you only write code for yourself.
- Only the appendices on keywords, operators and derivable traits are included. The foreword and the other appendices are not.

## Bilingual mode and external links

You can switch between Chinese, English and side-by-side at the top right. The code is the same in both languages, although some comments in the Chinese version are in Chinese. Text and figures are hosted here. Links to the standard library and similar documents are external; if they do not open, run `rustup doc` for the offline copy.

## Final exam

There is a timed 60-minute exam on the required chapters. Passing it earns you the association's completion certificate.
