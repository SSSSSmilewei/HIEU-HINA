> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv2.1. Handling Koopa IR

This section will guide you, building on the previous chapter, to construct an in-memory form of Koopa IR and to access these data structures in your program.

## Building an in-memory form of Koopa IR

In the previous chapter, your compiler was already able to output Koopa IR programs. You may have taken one of two approaches to accomplish this:

1. Traverse the AST and output the Koopa IR program in text form.
2. Traverse the AST, directly build (some kind of) in-memory form of Koopa IR, and then convert it to text form for output.

For the second approach, whether you have directly built an in-memory IR by reading the [documentation](https://docs.rs/koopa) of Koopa IR, or you have designed your own set of data structures to represent Koopa IR programs according to the [Koopa IR specification](https://pku-minic.github.io/online-doc/#/misc-app-ref/koopa), you have actually already obtained a Koopa IR in memory that your program can process. In the target code generation phase, you can directly have your compiler traverse these data structures and generate code. **At this point, you can skip this section.**

The first approach is probably the one most students will adopt, because it is quite simple and intuitive, and very easy to implement. Its drawback, however, is that before generating target code, you have to convert the textual Koopa IR into some kind of data structure again—which amounts to writing another compiler. Otherwise, your program can hardly generate assembly directly based on the textual IR.

Fortunately, however, we have provided a library that can process Koopa IR, and you can use the implementation in it to convert the textual form of the IR into an in-memory form.

## C/C++ Implementation

You can use the interfaces in `libkoopa` to convert textual Koopa IR into a raw program, which can be directly manipulated by C/C++ and is a data structure representing Koopa IR composed of various `struct`, `union`, and pointers.

First, you need to include the header file of `libkoopa` in your code:

```c
#include "koopa.h"
```

?> **Warning:** You **only need** to include this header file in your code, and you do not need to go to GitHub to find this header file, download it, and place it in the compiler's code directory.
<br><br>
The Make/CMake templates we provide will automatically handle the inclusion of `koopa.h`, and you do not need to worry about any other details. The principle behind this is exactly the same as how your compiler can directly reference `stdio.h` without placing this file in the code directory. If you are interested in this, you can RTFSC the template code.

Then, assuming the Koopa IR program you generated is stored in the string (of type `const char *`) `str`, you can execute:

```c
// 解析字符串 str, 得到 Koopa IR 程序
koopa_program_t program;
koopa_error_code_t ret = koopa_parse_from_string(str, &program);
assert(ret == KOOPA_EC_SUCCESS);  // 确保解析时没有出错
// 创建一个 raw program builder, 用来构建 raw program
koopa_raw_program_builder_t builder = koopa_new_raw_program_builder();
// 将 Koopa IR 程序转换为 raw program
koopa_raw_program_t raw = koopa_build_raw_program(builder, program);
// 释放 Koopa IR 程序占用的内存
koopa_delete_program(program);

// 处理 raw program
// ...

// 处理完成, 释放 raw program builder 占用的内存
// 注意, raw program 中所有的指针指向的内存均为 raw program builder 的内存
// 所以不要在 raw program 处理完毕之前释放 builder
koopa_delete_raw_program_builder(builder);
```

Here, the structure of the raw program is exactly the same as the structure of the Koopa IR program we mentioned in Lv1:

* The top level is `koopa_raw_program_t`, that is, `Program`.
* Below it are the global variable definition list and the function definition list.
  * In the raw program, the type of the list is `koopa_raw_slice_t`.
  * Essentially this is an array of pointers, where the `buffer` field records the address of the pointer array (type is `const void **`), the `len` field records the length of the pointer array, and the `kind` field records what type of pointer the array elements are
  * When accessing, you can get the pointer to a list element through `slice.buffer[i]`, and then determine what type to convert this pointer to by checking `kind`.
* `koopa_raw_function_t` represents a function, inside which is a basic block list.
* `koopa_raw_basic_block_t` represents a basic block, inside which is an instruction list.
* `koopa_raw_value_t` represents a global variable, or an instruction in a basic block.

If your project is based on the Make/CMake template we provide, then when the test script/evaluation platform compiles your project, it will automatically link `libkoopa`; you do not need to worry about this.

If you need your editor/IDE to recognize the declarations in the `koopa.h` file while coding, you can obtain [this header file](https://github.com/pku-minic/koopa/blob/master/libkoopa/include/koopa.h) from the `libkoopa` repository. In addition, the header file contains definitions of all data structures related to the raw program (with detailed comments), and you can learn more about the structure of the raw program through RTFSC.

## Rust Implementation

You can use the `koopa` crate to process Koopa IR. Please follow the instructions on [crates.io](https://crates.io/crates/koopa) to add a dependency on the latest version of `koopa` to your project.

Assuming the Koopa IR program you generated is stored in the string `s`, you can execute:

```rust
let driver = koopa::front::Driver::from(s);
let program = driver.generate_program().unwrap();
```

to obtain an in-memory Koopa IR program. The structure of this program is exactly the same as described in Lv1; for details, please refer to the [documentation](https://docs.rs/koopa/0.0.3/koopa/ir/entities/struct.Program.html).
