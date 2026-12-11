> This lab guide was adapted into prose by the HIANA Association from the official MiniLab M4 page of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0); the in-site judged version is adapted from the official lab, and the judge's problem statement prevails. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## [M4] C REPL crepl (In-Site Judged)

### Background: REPL

REPLs (Read-Eval-Print Loops) are everywhere in an IDE: evaluate expressions and inspect objects in the debug console while paused at a breakpoint, verify the real behavior of an API with a minimal snippet, reproduce a bug or iterate on a prototype — the "edit → run → observe" loop shrinks to seconds. Interpreted languages ship interactive modes naturally, but compiled languages can do it too: Scala REPL, go-eval, and of course the UNIX shell you use every day; Jupyter fuses code with Markdown and, strictly speaking, is not a REPL, yet the idea is the same lineage; command-line tools in the AI age make "ask once, run a bit" faster still. This lab builds an "interactive shell" for C: read line by line; definitions get compiled and loaded, expressions get evaluated at once — real-time evaluation of C code, powered by the compiler.

REPLs shine in everyday exploration too: checking a formula from a calculus assignment or doing arbitrary-precision arithmetic no longer needs the ceremony of "create a project, write main, compile, run". The real value is that evaluation happens in an environment where project dependencies and runtime context are already loaded: you experiment on the real thing, not on a sandbox mock-up. IDE debug consoles, Jupyter, and AI command-line assistants all shorten the same feedback loop: they automate the edit–compile–load–run cycle.

### Official Requirements: Compile into a Shared Library, Load It into Yourself

crepl reads from standard input line by line and handles two cases: if the line defines a function (starting with int, taking int parameters, returning int — say a one-line Fibonacci), compile it and load it into the current process's address space; if the line is an expression, evaluate and print it immediately, then fflush(stdout) so the result is visible at once. Both functions and expressions may call previously defined functions; no global variables and no C standard library functions; a line that is neither a valid function nor a valid expression has unspecified behavior — but try not to crash; redefining a name may be treated as undefined behavior and does not appear in the tests.

```text
$ ./crepl
>> int gcd(int a, int b) { return b ? gcd(b, a % b) : a; }
OK.
>> gcd(256, 144) * gcd(56, 84)
= 448.
```

The rule for telling a function from an expression is exactly one: whether the line starts with int. The official reference implementation invokes a side program for syntax highlighting in the terminal — you have no reason to do that: the runtime libraries it needs are absent from the environment, and it only buys you a ruthless Compile Error or Wrong Answer. If you insist on external helpers, the better habit (a common practice in real software) is to probe for them at runtime: call them if present, fall back to the plain version otherwise.

Reading the input has its own subtleties. The naive approach:

```c
printf("crepl> ");
fflush(stdout);
fgets(line, sizeof(line), stdin);
```

The attentive will notice fgets falls well short of the shell's line editing: Ctrl-U wipes the line and Ctrl-A jumps to the beginning, but there is no command history — no recalling previous commands with the arrow keys (Ctrl-P/Ctrl-N) as a shell does. If you want crepl to feel more like a shell, explore toward readline — a perfect chance to ask an AI a good question.

The official environment bans system() and popen() (any call is a compile error); the exec family is allowed this time — because you will fork + execve yourself to "conduct" gcc. Put temporary files under /tmp and name them with the mkstemp family: the working directory may not be writable.

### Implementation Route: Wrapper Functions and dlopen

How does a definition become executable code? Save the line into a source file, call gcc -shared -fPIC with the right options to produce a shared library, then use the dynamic linker's dlopen/dlsym to load it into the address space and obtain the function pointer — call it and you have the value. The dlopen/dlsym manual is worth a full read, and elf(5) is another good one; the framework already provides -ldl for linking (newer glibc versions merged the dl family into libc, so -ldl is no longer needed there).

But an expression has no function name — what now? The trick is to generate code with code — the wrapper function (it will recur throughout the course): upon receiving gcd(256, 144), "hand-generate" another piece of C:

```c
int __expr_wrapper_4() {
    return gcd(256, 144);
}
```

A number in the name gives every expression a unique identity; wrapped into a function, the expression rides exactly the same pipeline as a definition: compile into a shared library, dlopen it, dlsym __expr_wrapper_4, call it for the value. The name "wrapper" is candid: it wraps the expression in a function skin — generate, name, compile, load, call: every step is a mechanism from the lectures. What if the body references previously defined functions? The "proper" fix is to generate their signatures; the lazy fix is to accept the compiler's grumbling — silence the implicit-function-declaration complaints with -Wno-implicit-function-declaration.

With the entry in hand, the rest is routine dynamic-linker work:

```c
void *handle = dlopen("/tmp/crepl-4.so", RTLD_NOW);
int (*entry)(void) = dlsym(handle, "__expr_wrapper_4");
printf("= %d.\n", entry());
```

Name the shared libraries with increasing numbers so they never overwrite one another; dlopen opens, dlsym fetches the symbol, and a cast to a function pointer is all it takes to call. Note that dlopen returns NULL when compilation failed — report an error gracefully instead of crashing.

### The In-Site Judged Version

The sandbox has gcc — your crepl is itself compiled by it, so calling it again at runtime is entirely feasible; dlopen/dlsym work directly too. The in-site requirements: implement a standalone crepl (write your own main) that processes standard input line by line — a line starting with int that is a complete function definition gets compiled and loaded, then prints OK.; any other line is treated as an int expression: generate the wrapper, compile and load it together with all previously defined functions, call it, and print = <value>.; both kinds of lines may call previously defined functions; no globals, no standard library; fflush(stdout) after every processed line. Invalid input should get an error message rather than a crash — part of the official correctness standard.

The cheapest approach: on every line, recompile "all previous functions + this line's wrapper". The compile volume is quadratic, but the official lab assumes at most 100 commands and expressions, and in-site cases keep each line within 4000 characters and each case within 12 lines — whole-file recompilation fits both scales with room to spare. One genuine systems-programming detail: gcc's stdout and stderr must be redirected to /dev/null (or a file) — otherwise compiler noise leaks into your stdout and the verdict fails. Temporary files may go into the current directory (the judging working directory is writable).

In-site judged cases look roughly like this (input excerpt):

```text
int fib(int n) { if (n <= 1) return 1; return fib(n - 1) + fib(n - 2); }
fib(10)
int gcd(int a, int b) { return b ? gcd(b, a % b) : a; }
gcd(256, 144) * gcd(56, 84)
1 + 2 || (fib(3) * fib(4))
```

The corresponding output:

```text
OK.
= 89.
OK.
= 448.
= 1.
```

### The Boundary of Compiled and Interpreted: the JIT Idea

"C is compiled, Python is interpreted" does not survive scrutiny: there is no crisp boundary between compiling and interpreting — OpenJDK's "interpreter" actually compiles too (just unoptimized). Compiling while the program runs (rather than before it runs) and loading the machine code dynamically is just-in-time compilation: HotSpot in the Java virtual machine let Java shed its "slow" reputation, the V8 engine powers modern browsers, and the lineage eventually led to WebAssembly. crepl's "invoke gcc at runtime + load dynamically" is exactly this idea in its plainest form. Nor is "using the compiler as a library" anything new: language runtimes embedding a compiler and generating machine code on demand is standard practice in modern implementations — crepl merely pushes the door open a crack.

The official page also leaves a "stunt" route: instead of gcc -shared + dlopen, compile the input line into a position-independent relocatable object (.o) and do the loading and relocation yourself inside the crepl process — parse the .o as an ELF ET_REL, find .text, .rodata, .data, .bss and the symbol table from the section headers, read the relocation tables, mmap a region as the load image, copy the sections with alignment, zero the .bss; resolve undefined symbols against the global symbol table your crepl maintains and relocate. Finish it and you have hand-built a mini dynamic linker/loader — the full JIT pipeline experience. The in-site judge only requires functional correctness; this road is optional.

### Takeaways

- The essence of crepl: syscalls plus dynamic linking turn a "compiled language" into a REPL;
- The wrapper function — generating code with code — is a trick the course reuses again and again;
- dlopen/dlsym is the general entry for loading code at runtime; behind it stand the dynamic linker and ELF;
- Compiling and interpreting have no crisp boundary; JIT = compile at runtime + load dynamically, and crepl is its plainest form;
- The small things — temp files, naming, probing for helpers, error messages — are where real systems-engineering instincts show.

### Related Lectures and Reading

- Lecture 11 (linking and loading) is the direct prerequisite;
- Man pages: dlopen(3), gcc(1), elf(5);
- The official lab page (jyywiki.cn): M4 - crepl; further reading: public technical documents on HotSpot and V8.
