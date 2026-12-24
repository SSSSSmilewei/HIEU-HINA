> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv9.1. One-dimensional arrays

The grammar specifications added/changed in this section are as follows:

```ebnf
ConstDef      ::= IDENT ["[" ConstExp "]"] "=" ConstInitVal;
ConstInitVal  ::= ConstExp | "{" [ConstExp {"," ConstExp}] "}";
VarDef        ::= IDENT ["[" ConstExp "]"]
                | IDENT ["[" ConstExp "]"] "=" InitVal;
InitVal       ::= Exp | "{" [Exp {"," Exp}] "}";

LVal          ::= IDENT ["[" Exp "]"];
```

## An example

```c
int x[2] = {10, 20};

int main() {
  int arr[5] = {1, 2, 3};
  return arr[2];
}
```

## Lexical analysis / Parsing

For the grammar rules that change in this section, just design a new AST and update your parser implementation.

## Semantic analysis

When defining an array, the array length is represented using `ConstExp`, so you must evaluate the constant expression representing the array length during compilation. At the same time, for global array variables, the semantics specify that their initial values must also be constant expressions, and you also need to evaluate them.

Note that when evaluating constants, you should only consider constant definitions of integer type, **and you should not evaluate constant arrays**. For example:

```c
const int a = 10;
const int arr[2] = {1, 2};
```

For the constant `a`, your compiler should evaluate it during semantic analysis and store it in the symbol table. For the constant `arr`, your compiler only needs to compute the constants in its initialization expression, but does not need to design another data structure representing array constants and store it in the symbol table. In the generated IR, `a` does not exist (all have been replaced with constants); while `arr` exists, appearing in the IR as an array.

In summary, if you encounter a dereference of a constant array while scanning a constant expression, you can treat it as a semantic error. For example, the following SysY program has a semantic error:

```c
// 允许定义常量数组, 此时数组 arr 不能被修改
const int arr[2] = {1, 2};
// arr 本身不会参与编译期求值, 所以编译器无法在编译时算出 arr[1] 的值
// 所以此处出现了语义错误
const int a = 1 + arr[1];
```

In addition, because array definitions are introduced, the type of a variable will no longer be a single integer. Therefore, you need to consider adding a type checking mechanism during semantic analysis to avoid certain semantic errors, for example:

```c
int arr[10];
// 类型不匹配
int a = arr;
```

Of course, to reiterate, to reduce the difficulty, the inputs we provide during testing/evaluation are all valid SysY programs, and no semantic errors will occur. It is also acceptable for your compiler not to perform type checking.

## IR Generation

Array definitions are similar to variable definitions, and are also completed using the `alloc` instruction, except that the subsequent type needs to be changed to an array type. In Koopa IR, `[T, len]` can represent an array type with element type `T` and length `len`. For example, `[i32, 3]` corresponds to `int[3]` in SysY, and `[[i32, 3], 2]` corresponds to `int[2][3]` in SysY (note that 2 and 3 here are reversed).

Array-related operations in SysY usually consist of two steps: locate an array element via `[i]`, and then read or write this element. Based on the experience you have accumulated when writing C/C++, it is not hard to find that this kind of operation is essentially pointer arithmetic. In Koopa IR, pointer arithmetic for arrays can be completed using the `getelemptr` instruction.

The usage of the `getelemptr` instruction is similar to that of `getelemptr <ptr>, <index>`. Here, `<ptr>` must be a pointer to an array type, such as `*[i32, 3]` or `*[[i32, 3], 2]`. As we mentioned in Lv4, the type returned by the `alloc T` instruction is a pointer to `T`, so when `alloc` an array, you can just obtain a pointer to the array.

The `getelemptr ptr, index` instruction performs the following operation: assuming the type of pointer `ptr` is `*[T, N]`, the instruction computes a new pointer whose value is `ptr + index * sizeof(T)` and whose type is `*T`. Logically, this operation is completely consistent with the array access operation in C. For example:

```c
int arr[2];
arr[1];
```

Translated into Koopa IR, this is:

```koopa
@arr = alloc [i32, 2]       // @arr 的类型是 *[i32, 2]
%ptr = getelemptr @arr, 1   // %ptr 的类型是 *i32
%value = load %ptr          // %value 的类型是 i32
// 这是一段类型和功能都正确的 Koopa IR 代码
```

Essentially equivalent to:

```c
int arr[2];
// 在 C 语言的指针运算中, int 指针加 1
// 就相当于对指针指向的地址的数值加了 1 * sizeof(int)
int *ptr = arr + 1;
*ptr;
```

The same applies to multi-dimensional arrays, although you do not need to implement multi-dimensional arrays in this section for now:

```c
int arr[2][3];
arr[1][2];
```

Translated to Koopa IR, this is:

```koopa
@arr = alloc [[i32, 3], 2]    // @arr 的类型是 *[[i32, 3], 2]
%ptr1 = getelemptr @arr, 1    // %ptr1 的类型是 *[i32, 3]
%ptr2 = getelemptr %ptr1, 2   // %ptr2 的类型是 *i32
%value = load %ptr2           // %value 的类型是 i32
// 这是一段类型和功能都正确的 Koopa IR 代码
```

`getelemptr` yields a pointer, and the pointer can be both `load` and `store`. Therefore, your compiler can handle the operation of writing array elements in SysY by generating `getelemptr` and `store`. By analogy, for the initialization list of a local array variable, you can also compile it into the form of several pointer computations and `store`. However, you may ask: how should the initialization of global array variables be handled?

Indeed, `store` instructions cannot appear in the global scope of Koopa IR. This is because, at the assembly level, there is no piece of code that can be executed when the program is loaded by the operating system and made to perform a series of `store` operations for you. When the operating system loads a program, it gradually copies the data corresponding to each segment in the executable file into memory. Therefore, if we can represent the elements in an array initialization list in the form of data, we can implement global array initialization.

This is entirely feasible in SysY, because the semantics stipulate that only constant expressions may appear in the initialization list of a global array variable, so your compiler can definitely determine every element in the initialization list at compile time. Since you already know all the elements in advance, your compiler can hard-code them as data, and then, when generating assembly, use directives such as `.word` to tell the assembler to put these data into the data segment.

In Koopa IR, you can use an “aggregate” constant to represent a constant array initialization list, for example:

```c
// 这是个全局数组
int arr[3] = {1, 2, 3};
```

Translated into Koopa IR, this is:

```koopa
global @arr = alloc [i32, 3], {1, 2, 3}
```

The elements appearing in an aggregate must be constants of the same type as one another, such as integers, `zeroinit`, or another aggregate, so multi-dimensional arrays can also be initialized in this way. In addition, no element may be omitted from an aggregate. For the following SysY program:

```c
// 这是个全局数组
int arr[3] = {5};
```

Your compiler must translate it into:

```koopa
global @arr = alloc [i32, 3], {5, 0, 0}
```

As mentioned earlier, Koopa IR is a strongly typed IR and can automatically infer some types. Suppose the type of each element in aggregate is `T`, and there are `len` elements in total, then the type of aggregate itself will be inferred as `[T, len]`. Therefore:

```koopa
// 如下 Koopa IR 指令不合法的原因是, alloc 的类型和初始化类型不符
// 右边的 aggregate 的类型为 [i32, 1]
global @arr = alloc [i32, 3], {5}
```

Finally, in case you forgot, one more thing: `zeroinit` can also be used to zero-initialize an array:

```koopa
// 相当于 SysY 中的全局数组 int zeroed_array[2048];
global @zeroed_array = alloc [i32, 2048], zeroinit
```

Last but not least, you may ask: since I can use aggregate/`zeroinit` when initializing a global array, can I also use it this way when initializing a local variable? The answer is yes:

```koopa
@arr = alloc [i32, 5]
store {1, 2, 3, 0, 0}, @arr
```

But if you do it this way, your compiler needs to perform some extra processing during target code generation.

In summary, the Koopa IR generated by the example program is:

```koopa
global @x = alloc [i32, 2], {10, 20}

fun @main(): i32 {
%entry:
  @arr = alloc [i32, 5]
  // arr 的初始化列表, 别忘了补 0 这个事
  %0 = getelemptr @arr, 0
  store 1, %0
  %1 = getelemptr @arr, 1
  store 2, %1
  %2 = getelemptr @arr, 2
  store 3, %2
  %3 = getelemptr @arr, 3
  store 0, %3
  %4 = getelemptr @arr, 4
  store 0, %4

  %5 = getelemptr @arr, 2
  %6 = load %5
  ret %6
}
```

## Target code generation

Several new concepts appear in the Koopa IR generated in this section; let's go through them one by one below.

### Computing Type Sizes

To perform memory allocation, your compiler must first calculate the size of the memory to be allocated. In the `alloc` instruction, array types different from `i32` appear, and the return value of `getelemptr` is a pointer; their sizes naturally also need to be calculated. Among these, the size of a pointer on RV32I is 4 bytes; after all, RV32I is a 32-bit instruction set. As for the size of an array type, I probably don't need to say more—it is not difficult to calculate this value through a few multiplications.

In C/C++, Koopa IR types are represented in memory as `koopa_raw_type_t`; you can traverse their contents with DFS and compute the size of the type according to the rules we mentioned. In Rust, `Type` provides the `size()` method, which uses DFS traversal to help you determine the size of the type.

However, note that, considering the generality of Koopa IR (for example, you might one day suddenly want to write an x86-64 backend for Koopa IR), by default, `Type::size()` in Rust's `koopa` crate calculates the size of pointer types according to the pointer size of the current platform. Since everyone is currently using 64-bit platforms, when encountering a pointer type, `size()` returns 8. To adapt to the pointer width of riscv32, you need to call `Type::set_ptr_size(4)` before code generation (for example, in `main`) to set the size of pointer types to 4 bytes.

### Handling `getelemptr`

The meaning of `getelemptr` has already been described earlier; it is simply a multiplication followed by an addition. Therefore, for the following Koopa IR program:

```koopa
@arr = alloc [i32, 2]
%ptr = getelemptr @arr, 1
```

Assuming `@arr` is located in `sp + 4`, the corresponding RISC-V assembly can be:

```
  # 计算 @arr 的地址
  addi t0, sp, 4
  # 计算 getelemptr 的偏移量
  li t1, 1
  li t2, 4
  mul t1, t1, t2
  # 计算 getelemptr 的结果
  add t0, t0, t1
  # 保存结果到栈帧
  # ...
```

Warning:

1. Check the range of the immediate in `addi`.
2. The above RISC-V assembly is not optimal. When the offset is an integer power of 2, you can replace the multiplication instruction with a shift instruction.
3. For pointer arithmetic on global array variables, the code generation method is similar to the above, except that you need to use `la` to load the address of the global variable.

### Handling global initialization

Previous chapters explained how to generate `zeroinit` and integer constants at global scope: for the former, generate a `.zero sizeof(T)`, where `sizeof(T)` represents the size of the type of `zeroinit`. For the latter, generate a `.word <integer>`.

The way to generate an Aggregate is to combine the above, for example:

```koopa
global @arr = alloc [i32, 3], {1, 2, 3}
```

The generated RISC-V assembly is:

```
  .data
  .globl arr
arr:
  .word 1
  .word 2
  .word 3
```

### Generating code

After understanding the above concepts, you should have no difficulty completing the generation of the target code yourself, so we will not elaborate further here.
