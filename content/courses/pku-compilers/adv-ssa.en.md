> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv9+.4. SSA Form

SSA form is a property that an IR can have. Its full English name is [Static Single Assignment form](https://en.wikipedia.org/wiki/Static_single_assignment_form), that is, static single assignment form. Koopa IR is exactly an IR in SSA form.

In the previous chapters, you have learned that Koopa IR requires that “all variables can only be assigned once when they are defined.” That is, for a variable corresponding to a symbol in Koopa IR, the value it represents will not be suddenly modified during program execution. If you want to achieve the effect of “modification,” you must use the `alloc`/`load`/`store` instructions.

But in fact, using `alloc`, `load`, and `store` is only a compromise; they are not “fundamentalist” SSA form. The reason for this compromise is that directly making the compiler front end generate IR in SSA form is relatively complex, and we do not want to introduce complex and difficult-to-understand content into the course practice. However, this representation based on `alloc`/`load`/`store` is much easier to handle. Although it is only a transitional form before entering SSA form, you:

* At best, you can build on this to lift Koopa IR into SSA form. Many industry compilers, such as LLVM, [do exactly this](https://github.com/llvm/llvm-project/blob/main/llvm/lib/Transforms/Utils/PromoteMemoryToRegister.cpp).
* At worst, you can just make do with it as is; this form of Koopa IR is completely sufficient for a compiler course.

## First Look at SSA Form

Having said all that, what should IR in SSA form look like? Let us set aside Koopa IR for now and look at it based only on the definition of SSA, for example, for the following SysY program:

```c
int a = 1;
int b = 2;
a = a + b;
return a;
```

How do we turn it into SSA form? We can write it like this:

```
a = 1       // 定义 a
b = 2       // 定义 b
a' = a + b  // a 已经被定义过了, 所以我们得换个名字
return a'   // 这里实际上使用的是 a' 的值
```

Here, `a'` embodies the idea of “single assignment”: the definition of `a'` replaces the definition of `a`, because we are trying to modify the value of `a`. Later, `return` will use `a` again, and what it uses should be the latest `a`, so in SSA form, it should use `a'`.

Compared with the variables as commonly imagined, the “variables” in SSA form seem that they should not be called variables at all, because they look completely immutable. To modify a variable, you can only define a new variable to replace the previous one. SSA form precisely relies on the idea of “single assignment” to simplify the characteristics of “variables”, ultimately making the program much easier to analyze than before. For example, you wrote the following piece of code in SysY:

```c
int a = 1;
a = 2;
return a;
```

The initial value 1 previously assigned to `a` is actually useless at all, because immediately afterward `a` is changed to 2. Therefore, the corresponding operation of writing 1 to `a` also becomes a redundant operation. If variables can be modified arbitrarily, this is not easy to analyze with a program: you can imagine performing [DCE](https://pku-minic.github.io/online-doc/#/lv9p-reincarnation/opt?id=%E6%AD%BB%E4%BB%A3%E7%A0%81%E6%B6%88%E9%99%A4) on this program, and the compiler actually cannot delete a single instruction—of course, this is also because the DCE we introduced does not consider things so complicated in its implementation and is basically a “lite version”. But in SSA form, this piece of code will become:

```
a = 1
a' = 2
return a'
```

`a` is directly rendered useless, `return` only uses the value of `a'` and has nothing to do with `a` at all. If we perform DCE (lite version) at this point, the `a = 1` at the beginning can be easily deleted. From this, you should also be able to roughly appreciate the advantages brought by SSA form.

But you might cleverly think of another case:

```c
int a = 1;
if (...) {
  a = 2;
} else {
  a = 3;
}
return a;
```

How should this program be translated into SSA form? You might try doing it:

```
  a = 1               // 定义最初的 a
  br ..., then, else  // 执行条件判断

then:
  a_1 = 2     // 修改了 a 的值, 定义新变量 a_1
  jump end

else:
  a_2 = 3     // 修改了 a 的值, 定义新变量 a_2
  jump end

end:
  return ???  // 等等, 这里应该用哪个 a?
```

You will find that, when encountering this situation of merging control flow, once you make different modifications to the same variable in the previous two control flows, or modify the variable in only one control flow while the other does not, and then want to use this variable at the convergence point of the control flows, you will not know which one to use. SSA form solves this problem in an almost cheating way:

```
  a = 1
  br ..., then, else

then:
  a_1 = 2     // 修改了 a 的值, 定义新变量 a_1
  jump end

else:
  a_2 = 3     // 修改了 a 的值, 定义新变量 a_2
  jump end

end:
  // 定义一个新变量 a_3
  // 如果控制流是从 then 基本块流入的, 那 a_3 的值就是 a_1
  // 如果控制流是从 else 基本块流入的, 那 a_3 的值就是 a_2
  a_3 = phi (a_1, then), (a_2, else)
  return a_3  // 这里用 a_3
```

The “single assignment” property of SSA is not affected at all; we still wrote a correct program—except that there is an extra strange thing called `phi` in the program. The technical name of `phi` is $\phi$ function ($\phi$ function) or $\phi$ node ($\phi$ node), and its purpose is to reconcile this contradiction we encountered. With the $\phi$ function, we can represent SSA form under any control flow.

## Koopa IR in SSA Form

For the following Koopa IR program:

```koopa
@a = alloc i32
store 1, @a

@b = alloc i32
store 2, @b

%0 = load @a
%1 = load @b
%2 = add %0, %1
store %2, @a

%ans = load @a
ret %ans
```

If you were asked to delete `alloc`/`load`/`store` and maintain the single-assignment property, intuitively, you might change it to look like this:

```koopa
@a = 1
@b = 2
%0 = @a
%1 = @b
%2 = add %0, %1
@a_1 = %2       // @a 已经被定义过一次了, 所以必须改个名字
%ans = @a_1
ret %ans
```

It's easy to understand, right? This program is already almost the same as the SSA form we introduced earlier. However, Koopa IR has a requirement: assignment instructions like `@<symbol> = <value>` will never appear in the instruction list, and the [specification](https://pku-minic.github.io/online-doc/#/misc-app-ref/koopa) of Koopa IR does not define such instructions that represent assignment. The actual Koopa IR looks like this:

```koopa
%2 = add 1, 2
ret %2
```

Are there only two instructions? Yes. After deleting all assignments, indeed only two instructions remain in the program. I believe this result is not hard to understand; this is Koopa IR in SSA form.

Another thing is that Koopa IR does not support the $\phi$ function; instead, it adopts another equivalent representation: basic block arguments. For example, for the SSA program used as an example earlier:

```
  a = 1
  br ..., then, else

then:
  a_1 = 2
  jump end

else:
  a_2 = 3
  jump end

end:
  a_3 = phi (a_1, then), (a_2, else)
  return a_3
```

In Koopa IR, it should be represented like this:

```koopa
  br ..., %then, %else

%then:
  jump %end(2)

%else:
  jump %end(3)

%end(%a_3: i32):
  ret %a_3
```

Basic block arguments are just like function arguments; I believe this is not difficult for you to understand. At the same time, converting between the two styles of $\phi$ functions and basic block arguments is also fairly trivial, so I will not elaborate here. As for why this design is adopted, you can refer to a blog written by MaxXing: [Design trade-offs of SSA form: A new form of Phi functions?](https://blog.maxxsoft.net/index.php/archives/143/).

## Entering and Exiting SSA Form

How should IR in non-SSA form be converted to SSA form? After reading the previous introduction, you should be able to roughly sense: turning every modification to a variable into a new definition does not seem complicated; what is complicated is where $\phi$ functions (or basic block arguments) should be inserted.

On the other hand, since instructions corresponding to $\phi$ functions cannot be found in real-world instruction sets, we usually need to make the IR exit SSA form before or after register allocation, that is, delete all $\phi$ functions and convert them into registers or memory defined in the ISA. Therefore, you also need to understand how to exit SSA form.

Regarding the algorithm implementation for entering and exiting SSA form, you can refer to the *Static Single Assignment Book*—that's right, a group of people specifically wrote a book about SSA form, which summarizes various things related to SSA, including basic introduction, SSA-based analysis, extensions to SSA form, SSA-oriented machine code generation, etc.; it can be said to be very detailed.

The repository for the SSA Book was originally hosted on [Inria Forge](https://gforge.inria.fr/projects/ssabook/), but this website was shut down in 2020; later, someone created a [mirror repository](https://github.com/pfalcon/ssabook) on GitHub. The latest news is that the SSA Book has been reborn as another book: *SSA-based Compiler Design*, and [has been published](https://link.springer.com/book/9783030805142).

For the implementation of entering SSA form, you can also refer to the paper: [*Cytron et al. 1991, "Efficiently computing static single assignment form and the control dependence graph"*](https://doi.org/10.1145%2F115372.115320), whose algorithm is the most classic algorithm for converting non-SSA-form IR to SSA form.

Of course, you may ask: why must we first generate non-SSA-form IR and then convert it to SSA form? Can't we directly generate SSA form in one step? The answer is yes; you can refer to the paper: [*Braun et al. 2013, "Simple and Efficient Construction of Static Single Assignment Form"*](https://doi.org/10.1007%2F978-3-642-37051-9_6), whose algorithm is much simpler than the algorithm in the Cytron article and is very suitable for on-the-fly.

## Optimizations on SSA Form

We have selected some SSA-form-based optimizations that can be implemented in your compiler for your reference. These optimizations are generally arranged in order from easy to difficult. You can consult relevant books, articles, or STFW to learn about the relevant content and specific implementations of these optimizations.

* Rather naive optimizations such as DCE and constant propagation that take the $\phi$ function into account.
* Induction variable strength reduction that considers the $\phi$ function.
* Various register allocation algorithms that exploit SSA properties.
* Sparse conditional constant propagation (SCCP).
* Global value numbering (GVN).
* Partial redundancy elimination (PRE) based on SSA form; this is relatively difficult to implement and is not highly recommended.
