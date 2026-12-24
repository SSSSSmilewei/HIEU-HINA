> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv2.2. Target Code Generation

Previously, your compiler could already compile:

```c
int main() {
  // 阿卡林
  return 0;
}
```

into the following Koopa IR program:

```koopa
fun @main(): i32 {
%entry:
  ret 0
}
```

Our goal is to further compile it into:

```
  .text
  .globl main
main:
  li a0, 0
  ret
```

## Traversing the IR in Memory Form

### C/C++ Implementation

In C/C++, after obtaining the raw program, you can iterate over its function list:

```c
koopa_raw_program_t raw = ...;
// 使用 for 循环遍历函数列表
for (size_t i = 0; i < raw.funcs.len; ++i) {
  // 正常情况下, 列表中的元素就是函数, 我们只不过是在确认这个事实
  // 当然, 你也可以基于 raw slice 的 kind, 实现一个通用的处理函数
  assert(raw.funcs.kind == KOOPA_RSIK_FUNCTION);
  // 获取当前函数
  koopa_raw_function_t func = (koopa_raw_function_t) raw.funcs.buffer[i];
  // 进一步处理当前函数
  // ...
}
```

For the example program, `raw.funcs.len` must be `1`, because there is obviously only one function in the program. Looking further at the definition of `koopa_raw_function_t` in `koopa.h`, we can use this to iterate over all basic blocks in the function:

```c
for (size_t j = 0; j < func->bbs.len; ++j) {
  assert(func->bbs.kind == KOOPA_RSIK_BASIC_BLOCK);
  koopa_raw_basic_block_t bb = (koopa_raw_basic_block_t) func->bbs.buffer[j];
  // 进一步处理当前基本块
  // ...
}
```

Similarly, for the example program, `func->bbs.len` must also be `1`, because there is only one basic block named `%entry` in the `@main` function. The method for iterating over instructions is similar, so we will not repeat it here.

Finally, you should be able to obtain a `koopa_raw_value_t`, and we need to process it further:

```c
koopa_raw_value_t value = ...;
// 示例程序中, 你得到的 value 一定是一条 return 指令
assert(value->kind.tag == KOOPA_RVT_RETURN);
// 于是我们可以按照处理 return 指令的方式处理这个 value
// return 指令中, value 代表返回值
koopa_raw_value_t ret_value = value->kind.data.ret.value;
// 示例程序中, ret_value 一定是一个 integer
assert(ret_value->kind.tag == KOOPA_RVT_INTEGER);
// 于是我们可以按照处理 integer 的方式处理 ret_value
// integer 中, value 代表整数的数值
int32_t int_val = ret_value->kind.data.integer.value;
// 示例程序中, 这个数值一定是 0
assert(int_val == 0);
```

The above code demonstrates how to read the data of functions, basic blocks, and return/integer instructions in a raw program in C/C++. I believe it is not difficult to draw inferences from it and derive how to access other instructions. Of course, to achieve the goal of "accessing Koopa IR", we had better define a series of corresponding access functions and traverse the raw program using a DFS approach. Taking C++ as an example:

```cpp
// 函数声明略
// ...

// 访问 raw program
void Visit(const koopa_raw_program_t &program) {
  // 执行一些其他的必要操作
  // ...
  // 访问所有全局变量
  Visit(program.values);
  // 访问所有函数
  Visit(program.funcs);
}

// 访问 raw slice
void Visit(const koopa_raw_slice_t &slice) {
  for (size_t i = 0; i < slice.len; ++i) {
    auto ptr = slice.buffer[i];
    // 根据 slice 的 kind 决定将 ptr 视作何种元素
    switch (slice.kind) {
      case KOOPA_RSIK_FUNCTION:
        // 访问函数
        Visit(reinterpret_cast<koopa_raw_function_t>(ptr));
        break;
      case KOOPA_RSIK_BASIC_BLOCK:
        // 访问基本块
        Visit(reinterpret_cast<koopa_raw_basic_block_t>(ptr));
        break;
      case KOOPA_RSIK_VALUE:
        // 访问指令
        Visit(reinterpret_cast<koopa_raw_value_t>(ptr));
        break;
      default:
        // 我们暂时不会遇到其他内容, 于是不对其做任何处理
        assert(false);
    }
  }
}

// 访问函数
void Visit(const koopa_raw_function_t &func) {
  // 执行一些其他的必要操作
  // ...
  // 访问所有基本块
  Visit(func->bbs);
}

// 访问基本块
void Visit(const koopa_raw_basic_block_t &bb) {
  // 执行一些其他的必要操作
  // ...
  // 访问所有指令
  Visit(bb->insts);
}

// 访问指令
void Visit(const koopa_raw_value_t &value) {
  // 根据指令类型判断后续需要如何访问
  const auto &kind = value->kind;
  switch (kind.tag) {
    case KOOPA_RVT_RETURN:
      // 访问 return 指令
      Visit(kind.data.ret);
      break;
    case KOOPA_RVT_INTEGER:
      // 访问 integer 指令
      Visit(kind.data.integer);
      break;
    default:
      // 其他类型暂时遇不到
      assert(false);
  }
}

// 访问对应类型指令的函数定义略
// 视需求自行实现
// ...
```

I believe that from the above code, you have basically grasped the method of traversing a raw program in C/C++.

### Rust Implementation

Handling in-memory Koopa IR in Rust is much the same as in C/C++: both traverse lists and then process the elements according to their types. For example, after obtaining `Program`, you can likewise traverse the function list within it:

```rust
let program = ...;
for &func in program.func_layout() {
  // 进一步访问函数
  // ...
}
```

However, note that in the in-memory form of Koopa IR, "the data of the IR" and "the layout of the IR" are represented separately from each other.

> **Note:** If translated literally, “Layout” means “layout”. This word is not easy to explain in Chinese, although I did write the relevant Koopa IR code, and I am indeed a netizen from northern mainland China who usually speaks Chinese.
<br><br>
For example, consider the instruction list of a basic block: the instruction data is not stored directly in the list in the order in which the instructions appear. The instruction data is stored uniformly in a structure called `DataFlowGraph` within the function, and each instruction has an instruction ID (or handle), through which you can retrieve the corresponding instruction from this structure. What is actually stored in the instruction list is the instruction ID.
<br><br>
This seems to add an extra layer of indirection, but in fact, the correspondence between “instruction ID” and “instruction data” is like the correspondence between “pointer” and “the memory pointed to by the pointer” in C/C++, and it is not complicated to understand. As for why not put the data directly in the list? Why not use pointers or references instead of “instruction ID”? If you have some understanding of Rust, you should know the consequences of doing so...

So, here you can traverse `func_layout` to obtain function IDs in the order in which functions appear in the program, and then use them to get the function data from the program for subsequent access:

```rust
for &func in program.func_layout() {
  let func_data = program.func(func);
  // 访问函数
  // ...
}
```

Accessing basic blocks and instructions is similar, but note: the basic block data does not contain an instruction list, only information such as the basic block name. The instruction list of a basic block is in the function's layout.

```rust
// 遍历基本块列表
for (&bb, node) in func_data.layout().bbs() {
  // 一些必要的处理
  // ...
  // 遍历指令列表
  for &inst in node.insts().keys() {
    let value_data = func_data.dfg().value(inst);
    // 访问指令
    // ...
  }
}
```

The instruction data records the specific kind of the instruction; you can use pattern matching to handle the instructions you are interested in:

```rust
use koopa::ir::ValueKind;
match value_data.kind() {
  ValueKind::Integer(int) => {
    // 处理 integer 指令
    // ...
  }
  ValueKind::Return(ret) => {
    // 处理 ret 指令
    // ...
  }
  // 其他种类暂时遇不到
  _ => unreachable!(),
}
```

If you need to traverse and access Koopa IR, you likewise need to implement the program in a DFS pattern. Here it is recommended to implement this functionality by extending a trait for the in-memory form of IR:

```rust
// 根据内存形式 Koopa IR 生成汇编
trait GenerateAsm {
  fn generate(&self, /* 其他必要的参数 */);
}

impl GenerateAsm for koopa::ir::Program {
  fn generate(&self) {
    for &func in self.func_layout() {
      self.func(func).generate();
    }
  }
}

impl GenerateAsm for koopa::ir::FunctionData {
  fn generate(&self) {
    // ...
  }
}
```

## Generating assembly

The idea behind generating assembly is similar to that behind generating Koopa IR: both traverse data structures and output strings. We will not elaborate too much here. However, we still need to explain what exactly the RISC-V assembly you generate does.

In a SysY program, we defined a `main` function. This function does nothing but return an integer, and then exits. The RISC-V program does the same thing:

1. Defined the `main` function.
2. Loaded the integer serving as the return value into the register that holds the return value.
3. Executed the return instruction.

So you need to know a few things:

* **How to define a function?**
  * From the processor's perspective, a so-called function is nothing more than a sequence of instructions. When calling a function, the processor jumps to the entry of the sequence and executes; when it executes an instruction in the sequence that means “function return”, the processor exits the function and returns to the instruction sequence before the function call to continue execution.
  * At the assembly level, “defining” a function actually only requires marking where the entry of this sequence is; other operations such as function return are things that instructions within the function need to accomplish.
* **How to set the return value in RISC-V?**
  * The ABI of the RISC-V instruction set specifies that return values should be stored in the `a0` and `a1` registers. Under RV32I, the register width is 32 bits, so registers can be used to pass two 32-bit return values.
  * In all cases involved in the compiler practice, the function return value is only 32 bits. Therefore, when passing the return value, we only need to put the data into the `a0` register.
* **How to load an integer into a register?**
  * The RISC-V assembler supports the `li` pseudo-instruction. The purpose of this pseudo-instruction is to load an immediate (**l**oad **i**mmediate) into the specified register.

So the meaning of the assembly you output is actually:

```
  .text         # 声明之后的数据需要被放入代码段中
  .globl main   # 声明全局符号 main, 以便链接器处理
main:           # 标记 main 的入口点
  li a0, 0      # 将整数 0 加载到存放返回值的 a0 寄存器中
  ret           # 返回
```

For the official definitions of RISC-V instructions, please refer to [the RISC-V specification](https://github.com/riscv/riscv-isa-manual/releases/download/Ratified-IMAFDQC/riscv-spec-20191213.pdf). Of course, we have compiled the relevant definitions of RISC-V instructions needed in compiler practice; you can refer to [RISC-V Instruction Quick Reference](https://pku-minic.github.io/online-doc/#/misc-app-ref/riscv-insts).

Last but not least, sometimes you may really not know what kind of RISC-V assembly the compiler should output for a particular C/SysY program. In this case, you can go to the [Compiler Explorer](https://godbolt.org/) website, which makes it very convenient to see what assembly a certain compiler outputs after compiling a certain C program.

You can select the “RISC-V rv32gc clang (trunk)” compiler in the assembly output window on the right side of the website, then set the compilation options to `-O3 -g0`, and view the assembly output in the window.
