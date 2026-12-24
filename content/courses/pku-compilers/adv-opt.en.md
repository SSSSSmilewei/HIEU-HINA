> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv9+.3. Optimization

In the previous chapters, the compiler you implemented was only responsible for compiling SysY to RISC-V assembly, without performing any form of optimization. In fact, in various compiler implementations in industry, the proportion occupied by optimization-related parts is far greater than that of other parts. After all, generating high-performance programs is the goal of a compiler.

Compiler optimization is not such a mysterious thing. There are many simple optimizations that you can add to your compiler with just a little understanding.

## Classification of Optimizations

The optimizations involved in a compiler can be broadly divided into two categories:

* **Machine-independent optimization:** Optimizations that are independent of the target machine (target instruction set) and can be performed at the IR level. For example, transformations of program structure, or elimination of redundant operations in the IR.
* **Machine-dependent optimization:** Optimizations that are related to the target machine (target instruction set) and are performed on the target code. For example, software pipelining ([software pipelining](https://en.wikipedia.org/wiki/Software_pipelining)), or some peephole optimizations at the target code level.

Next, we will give a simple example for each of these two categories of optimization.

### Dead Code Elimination

Dead code elimination ([dead code elimination](https://en.wikipedia.org/wiki/Dead_code_elimination), DCE), as the name suggests, is to delete code in the program that is never used, that is, so-called “dead code”. For example, consider the following SysY program:

```c
int main() {
  int a = 1;
  int b = 2;
  a = a + 3;
  b = b + a;
  return 0;
}
```

Your compiler may generate the corresponding Koopa IR:

```koopa
fun @main(): i32 {
%entry:
  @a = alloc i32
  store 1, @a
  @b = alloc i32
  store 2, @b
  %0 = load @a
  %1 = add %0, 3
  store %0, @a
  %2 = load @b
  %3 = load @a
  %4 = add %2, %3
  store %4, @b
  ret 0
}
```

You can see that the SysY program declares two variables, does a bunch of computation with great effort, and in the end only returns 0; none of the previous computation results are used. So why don't we simply delete all this useless code:

```koopa
fun @main(): i32 {
%entry:
  ret 0
}
```

This program is completely equivalent to the previous one, but it is obviously much cleaner and more efficient. So how can we implement DCE? DCE is essentially deleting useless code, so we must first know which code is useless, or in other words: know which code is useful.

Starting from the example, we know that in this example only the statement `return` is useful, because it controls the return value of the `main` function, allowing us to observe this result externally. The `return` statements do not use the results of any previous statements, so these statements become dead code, because whether they exist or not, we cannot observe any change in the program execution result externally.

So the reasoning is simple: any code that produces side effects is useful code, and any code that does not produce side effects and whose execution result is not used by useful code is dead code. For example:

*  `ret`, `br`, and `jump` all produce side effects, namely control flow transfers. The DCE we implement does not care about control flow for now, so all code related to control flow can be regarded as having side effects.
* If the function called by the `call` instruction has side effects, then the `call` instruction also produces side effects. A function with side effects may have performed I/O operations, may have written data to the memory pointed to by a pointer (for example, written to an array parameter passed in), may have written a global variable, or may have called other functions with side effects.
* If the `store` instruction writes a pointer parameter, a global variable, or some `alloc` used by a statement with side effects, then it also has side effects.

> **Note:** The judgment about pointer-writing operations is actually much more complex than the above description. Of course, to avoid overly complex discussion, you can make the assumptions more conservative, for example, assume that all `call`/`store` have side effects. But this will obviously greatly reduce the effectiveness of DCE.
<br><br>
In some programming languages, a pointer/reference to a variable can be passed around everywhere and can be modified arbitrarily, causing these pointers/references to point to other variables. To analyze whether a pointer points to those variables that may cause side effects, you must perform some relatively complex analysis. We call this kind of analysis pointer analysis ([pointer analysis](https://en.wikipedia.org/wiki/Pointer_analysis)). This is another huge pitfall in the field of compilation/program analysis.

Then, starting from these instructions that are already determined not to be deleted, you can traverse the other instructions they use and mark these instructions as “useful” as well. Then mark the other instructions related to these instructions in turn... until no new instructions can be marked. At this point, all the remaining instructions in the function can be deleted.

> **Note:** If DCE is implemented alone, the optimization effect is still relatively limited; after all, we generally do not deliberately write code that the compiler can identify as dead code at a glance.
<br><br>
The value of DCE lies in cleaning up after other optimizations: in many cases, after certain optimizations run, some new dead code is generated. For example, if you implement constant propagation optimization, after propagation the original variables are replaced with constants, and all computation processes are evaluated—this part of the code becomes dead code. If DCE is run again after this, the entire IR will become much cleaner.

### Eliminating redundant load

For the following Koopa IR:

```koopa
%0 = load @a
%1 = add %0, 1
%2 = mul %1, 2
```

If you have not implemented register allocation, then your compiler will likely generate target code like this:

```
  lw  t0, 0(sp)   # %0 = load @a
  sw  t0, 4(sp)
  lw  t0, 4(sp)   # %1 = add %0, 1
  li  t1, 1
  add t0, t0, t1
  sw  t0, 8(sp)
  lw  t0, 8(sp)   # %2 = mul %1, 2
  li  t1, 2
  mul t0, t0, t1
  sw  t0, 12(sp)
```

Note that this assembly contains many operations like the following:

```
  sw  t0, 4(sp)
  lw  t0, 4(sp)
```

First, save the data in register `t0` to the stack, and then load the data just saved back into `t0`. The former store instruction is still useful, because subsequent instructions may read the saved value from the stack frame; but the latter load instruction is completely useless—because the value of `t0` is already the value we need. So when encountering this situation, your compiler can simply delete the subsequent load instruction:

```
  lw  t0, 0(sp)   # %0 = load @a
  sw  t0, 4(sp)
  li  t1, 1       # %1 = add %0, 1
  add t0, t0, t1
  sw  t0, 8(sp)
  li  t1, 2       # %2 = mul %1, 2
  mul t0, t0, t1
  sw  t0, 12(sp)
```

This way, the program will perform many fewer redundant operations.

This optimization is very easy to implement: you only need to scan the generated assembly code once; whenever you find that the latter `lw` uses the result of the former `sw`, and the destination register is the same as the source register of `sw`, you can directly delete `lw`. This kind of behavior—which only requires scanning the code once, restricting your view to a small range just scanned, and optimizing the code within it—is called peephole optimization ([peephole optimization](https://en.wikipedia.org/wiki/Peephole_optimization)).

You can go even further on this basis:

* It does not matter if the destination register of `lw` differs from the source register of `sw`; you can replace `lw` with a single `mv` pseudo-instruction. On average, the time taken by `mv` is less than the time of a memory access, so doing this is also worthwhile.
* It also does not matter if there is other content between `lw` and `sw`, as long as this content does not affect the data read by `lw`. For example, there must not be other instructions that write to the `sw` register, `call` instructions, branch instructions, or labels, etc.

Of course, when performing the above peephole optimizations, you had better scan over RISC-V instructions in data structure form rather than process the assembly code strings you generate, because the former is obviously more efficient. That is, you should design a data structure representing RISC-V assembly, then have your compiler generate this data structure from Koopa IR, optimize it, and then convert it to text form for output.

## Organizing Optimizations

You may add a great many optimizations to your compiler, but as a programmer with good taste, you certainly do not want the implementations of these optimizations scattered throughout the source code, ultimately piecing together a compiler that barely runs but looks ready to collapse. Therefore, you should think about a way to organize code so as to elegantly organize the optimizations in your compiler.

What optimizations do is not complicated: we abstract an optimization as a black box whose input is a data structure representing the program, such as IR or target code, and whose output is also a data structure of the same type, only more optimized than the input.

```
        +--------------+
IR -->  | Optimization | --> IR'
        +--------------+
```

Based on this, it is not hard to imagine how optimizations should be represented in a program: we can abstract all optimizations as functions whose inputs and outputs are both of IR/target code type. In object-oriented languages, we can also abstract an optimization as a visitor, using the visitor pattern to visit the various kinds of objects represented by the IR/target code. Such functions/visitor objects used to traverse the program structure and modify it are generally called passes in compilers.

Finally, you can set up an array/list to store all the passes. When the compiler performs optimization, it only needs to traverse the pass list, run the input IR/target code through each pass in sequence, use the output of the previous pass as the input of the next, and the final result obtained is the optimized result.

## More optimizations

We have selected some optimizations that can be implemented in your compiler, for your reference. These optimizations are generally arranged in order from easy to difficult. You can consult relevant books (Dragon/Tiger/Whale/EAC, etc.) or STFW to learn about the relevant content and specific implementation of these optimizations.

### Machine-independent

* Constant propagation.
* Function inlining.
* Control-flow simplification, such as merging basic blocks, deleting unreachable basic blocks, simplifying `br` instructions whose branch targets are known, etc.
* Loop unrolling, such as flattening all loops with constant trip counts, and unrolling loops with unknown trip counts $n$ times.
* Loop-invariant code motion (LICM).
* Induction variable simplification.

### Machine-dependent

* Strength reduction, such as replacing multiplication and division with lower-cost operations.
* Various peephole optimizations, such as propagating `mv`, load/store results, simplifying control transfer instructions and labels, etc.
* Instruction scheduling.
