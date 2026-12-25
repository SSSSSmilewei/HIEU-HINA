> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Koopa IR C Interface (`libkoopa`)

`libkoopa` is a Koopa IR processing library for C/C++, providing a range of functionality from parsing Koopa IR text and building in-memory data structures (raw program) to exporting LLVM IR. For the C language interfaces related to Koopa IR, refer to the [`koopa.h`](https://github.com/pku-minic/koopa/blob/master/libkoopa/include/koopa.h) header file in the `koopa` repository.

With these interfaces, you can:

1. **Parse**: Parse Koopa IR code in text form into an opaque program object in memory ([`koopa_program_t`](#koopa_program_t)).
2. **Build**: Convert the opaque program object into a raw program structure that is easy to traverse and analyze ([`koopa_raw_program_t`](#koopa_raw_program_t)).
3. **Export**: Export the program object to Koopa IR text, LLVM IR text, etc.

When using this library, you need to include the header file in your source file:

```c
#include "koopa.h"
```

and link the `libkoopa` library at compile time (if you use the template Makefile/CMake files, no additional handling is required; we have already linked it for you).

`libkoopa` uses C language interfaces, so it does not have automatic memory management (such as RAII). All objects involved in the library (such as [`koopa_program_t`](#koopa_program_t) and [`koopa_raw_program_builder_t`](#koopa_raw_program_builder_t)) require manual lifecycle management. Be sure to call the corresponding `_delete` function to release memory after use to avoid memory leaks.

For detailed memory management rules, please refer to the documentation of each function.

## Structs

Koopa IR has a corresponding C struct representation in memory. Here, [`koopa_raw_program_t`](#koopa_raw_program_t) is the root node of the entire program, containing the global variables and the function list. And [`koopa_raw_value_t`](#koopa_raw_value_t) is the most central data structure; almost all Koopa IR entities (instructions, parameters, constants, etc.) are represented by it.

### koopa_raw_slice_t

**Description**

The slice struct in Koopa IR; it is essentially a read-only pointer array with length information. If you are familiar with C++/Rust, [`koopa_raw_slice_t`](#koopa_raw_slice_t) is similar to C++'s `std::span` or Rust's slice.

**Definition**

```c
typedef struct {
  /// Buffer of slice items.
  const void **buffer;
  /// Length of slice.
  uint32_t len;
  /// Kind of slice items.
  koopa_raw_slice_item_kind_t kind;
} koopa_raw_slice_t;
```

**Members**

- `buffer`: A pointer to an array of data pointers. `buffer[i]` is the pointer to the `i`-th element.
- `len`: The length of the slice (number of elements).
- `kind`: The type of the elements in the slice.

**Explanation**

Most lists in `libkoopa` (such as parameter lists, basic block lists, and instruction lists) are stored using this structure.

### koopa_raw_program_t

**Description**

The raw program structure of Koopa IR. It contains global variable definitions and function definitions.

**Definition**

```c
typedef struct {
  /// Global values (global allocations only).
  koopa_raw_slice_t values;
  /// Function definitions.
  koopa_raw_slice_t funcs;
} koopa_raw_program_t;
```

**Members**

- `values`: slice of global variable definitions. The element type in the slice is [`koopa_raw_value_t`](#koopa_raw_value_t).
- `funcs`: slice of function definitions. The element type in the slice is [`koopa_raw_function_t`](#koopa_raw_function_t).

**Description**

Corresponds to the entire Koopa IR file:

```koopa
// values 对应这里
global @num = alloc i32, 0

// funcs 对应这里
fun @main(): i32 {
  %entry:
    ret 0
}
```

### koopa_raw_function_t

**Description**

The function struct in Koopa IR.

**Definition**

```c
typedef struct {
  /// Type of function.
  koopa_raw_type_t ty;
  /// Name of function.
  const char *name;
  /// Parameters.
  koopa_raw_slice_t params;
  /// Basic blocks, empty if is a function declaration.
  koopa_raw_slice_t bbs;
} koopa_raw_function_data_t;

typedef const koopa_raw_function_data_t *koopa_raw_function_t;
```

**Members**

- `ty`: function type.
- `name`: function name (including the `%` or `@` prefix).
- `params`: function parameter list. Elements are [`koopa_raw_value_t`](#koopa_raw_value_t).
- `bbs`: basic block list. Elements are [`koopa_raw_basic_block_t`](#koopa_raw_basic_block_t). The first basic block in the list is the function's entry basic block. If the list is empty (`bbs.len == 0`), then the function is a function declaration.

**Description**

```koopa
// name: "@add"
// params: 包含 "%a", "%b"
// bbs: 包含 "%entry"
fun @add(%a: i32, %b: i32): i32 {
%entry:
  %0 = add %a, %b
  ret %0
}

// name: "@get_int"
// params: [] (无参数)
// bbs: [] (空列表, 表示没有函数体)
decl @get_int(): i32
```

### koopa_raw_basic_block_t

**Description**

The basic block structure in Koopa IR.

**Definition**

```c
typedef struct {
  /// Name of basic block, null if no name.
  const char *name;
  /// Parameters.
  koopa_raw_slice_t params;
  /// Values that this basic block is used by.
  koopa_raw_slice_t used_by;
  /// Instructions in this basic block.
  koopa_raw_slice_t insts;
} koopa_raw_basic_block_data_t;

typedef const koopa_raw_basic_block_data_t *koopa_raw_basic_block_t;
```

**Members**

- `name`: Basic block name (contains the `%` or `@` prefix). This field can be null, in which case the basic block has no name.
- `params`: Basic block parameter list.
- `used_by`: List of Users that use this basic block. If a value references the current basic block (for basic blocks, the values that reference it are usually jump instructions), this value will appear in the `used_by` list.
- `insts`: Instruction list. Elements are [`koopa_raw_value_t`](#koopa_raw_value_t).

**Notes**

```koopa
// name: "%entry"
// insts: 包含 "%0 = add ...", "ret %0"
// used_by: 如果有其他块跳转到 %entry, 这里会记录那些跳转指令
%entry:
  %0 = add %a, %b
  ret %0
```

### koopa_raw_value_t

**Description**

The value (instruction/constant/argument) structure in Koopa IR.

**Definition**

```c
struct koopa_raw_value_data {
  /// Type of value.
  koopa_raw_type_t ty;
  /// Name of value, null if no name.
  const char *name;
  /// Values that this value is used by.
  koopa_raw_slice_t used_by;
  /// Kind of value.
  koopa_raw_value_kind_t kind;
};

typedef struct koopa_raw_value_data koopa_raw_value_data_t;

typedef const koopa_raw_value_data_t *koopa_raw_value_t;
```

**Members**

- `ty`: the type of the value.
- `name`: the name of the value (including the `%` or `@` prefix). This field can be null; in this case, the value has no name.
- `used_by`: the list of Users that use this value.
- `kind`: the specific kind of value; refer to the definition of [`koopa_raw_value_kind_t`](#koopa_raw_value_kind_t).

**Notes**

```koopa
// name: "%0"
// ty: i32
// kind.tag: KOOPA_RVT_BINARY
// kind.data.binary: { op: ADD, lhs: %a, rhs: %b }
%0 = add %a, %b
```

### koopa_raw_type_t

**Description**

The type struct in Koopa IR.

**Definition**

```c
typedef struct koopa_raw_type_kind {
  koopa_raw_type_tag_t tag;
  union {
    struct {
      const struct koopa_raw_type_kind *base;
      size_t len;
    } array;
    struct {
      const struct koopa_raw_type_kind *base;
    } pointer;
    struct {
      koopa_raw_slice_t params;
      const struct koopa_raw_type_kind *ret;
    } function;
  } data;
} koopa_raw_type_kind_t;

typedef const koopa_raw_type_kind_t *koopa_raw_type_t;
```

**Members**

- `tag`: the specific kind of the type, such as integer, pointer, etc. See the definition of [`koopa_raw_type_tag_t`](#koopa_raw_type_tag_t).
- `data`: extra data attached to the type. Some kinds of types carry extra data; for example, an array type carries the element type of the array and the array length. Developers should decide, based on the specific content of the `tag` field, whether further access to the `data` field is needed.

**Explanation**

- `i32`: `tag` = `KOOPA_RTT_INT32`
- `[i32, 4]`: `tag` = `KOOPA_RTT_ARRAY`, `data.array` = `{ base: i32, len: 4 }`
- `*i32`: `tag` = `KOOPA_RTT_POINTER`, `data.pointer` = `{ base: i32 }`

### koopa_raw_value_kind_t

**Description**

The specific kind of value, including the tag and union data.

**Definition**

```c
typedef struct {
  koopa_raw_value_tag_t tag;
  union {
    koopa_raw_integer_t integer;
    koopa_raw_aggregate_t aggregate;
    koopa_raw_func_arg_ref_t func_arg_ref;
    koopa_raw_block_arg_ref_t block_arg_ref;
    koopa_raw_global_alloc_t global_alloc;
    koopa_raw_load_t load;
    koopa_raw_store_t store;
    koopa_raw_get_ptr_t get_ptr;
    koopa_raw_get_elem_ptr_t get_elem_ptr;
    koopa_raw_binary_t binary;
    koopa_raw_branch_t branch;
    koopa_raw_jump_t jump;
    koopa_raw_call_t call;
    koopa_raw_return_t ret;
  } data;
} koopa_raw_value_kind_t;
```

**Members**

- `tag`: The specific kind of the value. See the definition of [`koopa_raw_value_tag_t`](#koopa_raw_value_tag_t).
- `data`: Extra data attached to the value. Developers should decide whether further access to the `data` field is needed based on the specific contents of the `tag` field.

### koopa_raw_integer_t

**Description**

Integer constant.

**Definition**

```c
typedef struct {
  /// Value of integer.
  int32_t value;
} koopa_raw_integer_t;
```

**Members**

- `value`: Integer value.

**Explanation**

```koopa
123
// tag: KOOPA_RVT_INTEGER
// value: 123
```

### koopa_raw_aggregate_t

**Description**

Aggregate constant (e.g., array initialization list).

**Definition**

```c
typedef struct {
  /// Elements.
  koopa_raw_slice_t elems;
} koopa_raw_aggregate_t;
```

**Members**

- `elems`: element list, element type is [`koopa_raw_value_t`](#koopa_raw_value_t).

**Explanation**

```koopa
{1, 2, 3}
// tag: KOOPA_RVT_AGGREGATE
// elems: [1, 2, 3] (皆为 koopa_raw_value_t)
```

### koopa_raw_func_arg_ref_t

**Description**

Function parameter reference.

**Definition**

```c
typedef struct {
  /// Index.
  size_t index;
} koopa_raw_func_arg_ref_t;
```

**Members**

- `index`: The index of the parameter in the function parameter list (starting from 0).

**Explanation**

```koopa
fun @foo(@x: i32) {
  %0 = add @x, 1
  // tag: KOOPA_RVT_FUNC_ARG_REF
  // index: 0 (@x 是第 0 个参数)
}
```

### koopa_raw_block_arg_ref_t

**Description**

Basic block parameter reference.

**Definition**

```c
typedef struct {
  /// Index.
  size_t index;
} koopa_raw_block_arg_ref_t;
```

**Members**

- `index`: The index of the parameter in the basic block parameter list (starting from 0).

**Explanation**

```koopa
%end(%a_3: i32):
  ret %a_3
  // tag: KOOPA_RVT_BLOCK_ARG_REF
  // index: 0 (%a_3 是第 0 个参数)
```

### koopa_raw_global_alloc_t

**Description**

Global variable memory allocation.

**Definition**

```c
typedef struct {
  /// Initializer.
  koopa_raw_value_t init;
} koopa_raw_global_alloc_t;
```

**Members**

- `init`: Initial value.

**Description**

```koopa
global @x = alloc i32, 0
// tag: KOOPA_RVT_GLOBAL_ALLOC
// init: 0 (INTEGER value)
```

### koopa_raw_load_t

**Description**

Memory load instruction.

**Definition**

```c
typedef struct {
  /// Source.
  koopa_raw_value_t src;
} koopa_raw_load_t;
```

**Members**

- `src`: the value of the source address, which must be of pointer type.

**Description**

```koopa
%0 = load @x
// tag: KOOPA_RVT_LOAD
// src: @x
```

### koopa_raw_store_t

**Description**

Memory store instruction.

**Definition**

```c
typedef struct {
  /// Value.
  koopa_raw_value_t value;
  /// Destination.
  koopa_raw_value_t dest;
} koopa_raw_store_t;
```

**Members**

- `value`: The value to store.
- `dest`: The target address value, which must be of pointer type.

**Explanation**

```koopa
store 1, @x
// tag: KOOPA_RVT_STORE
// value: 1
// dest: @x
```

### koopa_raw_get_ptr_t

**Description**

Pointer arithmetic instruction (`getptr`).

**Definition**

```c
typedef struct {
  /// Source.
  koopa_raw_value_t src;
  /// Index.
  koopa_raw_value_t index;
} koopa_raw_get_ptr_t;
```

**Members**

- `src`: the value of the source address, which must be of pointer type.
- `index`: the offset (index).

**Explanation**

```koopa
%0 = getptr @arr, 1
// tag: KOOPA_RVT_GET_PTR
// src: @arr
// index: 1
```

### koopa_raw_get_elem_ptr_t

**Description**

Element pointer arithmetic instruction (`getelemptr`).

**Definition**

```c
typedef struct {
  /// Source.
  koopa_raw_value_t src;
  /// Index.
  koopa_raw_value_t index;
} koopa_raw_get_elem_ptr_t;
```

**Members**

- `src`: source pointer, must be of pointer type (usually points to an aggregate).
- `index`: offset (index).

**Explanation**

```koopa
%0 = getelemptr @arr, 1
// tag: KOOPA_RVT_GET_ELEM_PTR
// src: @arr
// index: 1
```

### koopa_raw_binary_t

**Description**

Binary operation instruction.

**Definition**

```c
typedef struct {
  /// Operator.
  koopa_raw_binary_op_t op;
  /// Left-hand side value.
  koopa_raw_value_t lhs;
  /// Right-hand side value.
  koopa_raw_value_t rhs;
} koopa_raw_binary_t;
```

**Members**

- `op`: operator.
- `lhs`: left operand.
- `rhs`: right operand.

**Explanation**

```koopa
%0 = add %a, %b
// tag: KOOPA_RVT_BINARY
// op: KOOPA_RBO_ADD
// lhs: %a
// rhs: %b
```

### koopa_raw_branch_t

**Description**

Conditional branch instruction.

**Definition**

```c
typedef struct {
  /// Condition.
  koopa_raw_value_t cond;
  /// Target if condition is `true`.
  koopa_raw_basic_block_t true_bb;
  /// Target if condition is `false`.
  koopa_raw_basic_block_t false_bb;
  /// Arguments of `true` target.
  koopa_raw_slice_t true_args;
  /// Arguments of `false` target.
  koopa_raw_slice_t false_args;
} koopa_raw_branch_t;
```

**Members**

- `cond`: condition value.
- `true_bb`: basic block to jump to when the condition is true.
- `false_bb`: basic block to jump to when the condition is false.
- `true_args`: list of basic block arguments passed when jumping to `true_bb` (empty if the basic block has no arguments; the same below).
- `false_args`: list of basic block arguments passed when jumping to `false_bb`.

**Description**

```koopa
br %cond, %then, %else
// tag: KOOPA_RVT_BRANCH
// cond: %cond
// true_bb: %then
// false_bb: %else
// true_args: 空 slice
// false_args: 空 slice
```

### koopa_raw_jump_t

**Description**

Unconditional jump instruction.

**Definition**

```c
typedef struct {
  /// Target.
  koopa_raw_basic_block_t target;
  /// Arguments of target.
  koopa_raw_slice_t args;
} koopa_raw_jump_t;
```

**Members**

- `target`: Target basic block.
- `args`: List of passed basic block arguments (empty if the basic block has no arguments).

**Explanation**

```koopa
jump %target
// tag: KOOPA_RVT_JUMP
// target: %target
// args: 空 slice
```

### koopa_raw_call_t

**Description**

Function call instruction.

**Definition**

```c
typedef struct {
  /// Callee.
  koopa_raw_function_t callee;
  /// Arguments.
  koopa_raw_slice_t args;
} koopa_raw_call_t;
```

**Members**

- `callee`: The function being called.
- `args`: The argument list.

**Explanation**

```koopa
call @func(1, 2)
// tag: KOOPA_RVT_CALL
// callee: @func
// args: [1, 2]
```

### koopa_raw_return_t

**Description**

Function return instruction.

**Definition**

```c
typedef struct {
  /// Return value, null if no return value.
  koopa_raw_value_t value;
} koopa_raw_return_t;
```

**Members**

- `value`: Return value. If the function has no return value (i.e., the return type is unit), then it is null.

**Description**

```koopa
ret 0
// tag: KOOPA_RVT_RETURN
// value: 0
```

## Enumeration

`libkoopa` defines a series of enum types, used to represent error codes ([`koopa_error_code_t`](#koopa_error_code_t)), type tags ([`koopa_raw_type_tag_t`](#koopa_raw_type_tag_t)), value tags ([`koopa_raw_value_tag_t`](#koopa_raw_value_tag_t)), etc. Among them, [`koopa_raw_value_tag_t`](#koopa_raw_value_tag_t) is particularly important; it determines which kind of instruction data is actually stored in the [`koopa_raw_value_kind_t`](#koopa_raw_value_kind_t) union.

### koopa_error_code_t

**Description**

Error code enum for Koopa IR library functions.

**Definition**

```c
enum koopa_error_code {
  /// No errors occurred.
  KOOPA_EC_SUCCESS = 0,
  /// UTF-8 string conversion error.
  KOOPA_EC_INVALID_UTF8_STRING,
  /// File operation error.
  KOOPA_EC_INVALID_FILE,
  /// Koopa IR program parsing error.
  KOOPA_EC_INVALID_KOOPA_PROGRAM,
  /// IO operation error.
  KOOPA_EC_IO_ERROR,
  /// Byte array to C string conversion error.
  KOOPA_EC_NULL_BYTE_ERROR,
  /// Insufficient buffer length.
  KOOPA_EC_INSUFFICIENT_BUFFER_LENGTH,
  /// Mismatch of item kind in raw slice.
  KOOPA_EC_RAW_SLICE_ITEM_KIND_MISMATCH,
  /// Passing null pointers to `libkoopa`.
  KOOPA_EC_NULL_POINTER_ERROR,
  /// Mismatch of type.
  KOOPA_EC_TYPE_MISMATCH,
  /// Mismatch of function parameter number.
  KOOPA_EC_FUNC_PARAM_NUM_MISMATCH,
};

typedef enum koopa_error_code koopa_error_code_t;
```

**Members**

- `KOOPA_EC_SUCCESS`: Operation succeeded, no error.
- `KOOPA_EC_INVALID_UTF8_STRING`: Invalid UTF-8 string.
- `KOOPA_EC_INVALID_FILE`: File operation failed (e.g., file does not exist or cannot be opened).
- `KOOPA_EC_INVALID_KOOPA_PROGRAM`: Koopa IR program parsing failed (e.g., syntax error).
- `KOOPA_EC_IO_ERROR`: I/O operation error (e.g., read/write failure).
- `KOOPA_EC_NULL_BYTE_ERROR`: Error converting byte array to C string (usually involves null terminator issues).
- `KOOPA_EC_INSUFFICIENT_BUFFER_LENGTH`: Provided buffer length is insufficient.
- `KOOPA_EC_RAW_SLICE_ITEM_KIND_MISMATCH`: Element type mismatch in raw slice.
- `KOOPA_EC_NULL_POINTER_ERROR`: Null pointer passed to library function.
- `KOOPA_EC_TYPE_MISMATCH`: Type mismatch.
- `KOOPA_EC_FUNC_PARAM_NUM_MISMATCH`: Function argument count mismatch.

### koopa_raw_slice_item_kind_t

**Description**

Type enum for elements in a Raw slice. Used at runtime to determine the specific data type stored in [`koopa_raw_slice_t`](#koopa_raw_slice_t).

**Definition**

```c
enum koopa_raw_slice_item_kind {
  /// Unknown.
  KOOPA_RSIK_UNKNOWN = 0,
  /// Type.
  KOOPA_RSIK_TYPE,
  /// Function.
  KOOPA_RSIK_FUNCTION,
  /// Basic block.
  KOOPA_RSIK_BASIC_BLOCK,
  /// Value.
  KOOPA_RSIK_VALUE,
};

typedef enum koopa_raw_slice_item_kind koopa_raw_slice_item_kind_t;
```

**Members**

- `KOOPA_RSIK_UNKNOWN`: Unknown type.
- `KOOPA_RSIK_TYPE`: The element is a type (`koopa_raw_type_t`).
- `KOOPA_RSIK_FUNCTION`: The element is a function (`koopa_raw_function_t`).
- `KOOPA_RSIK_BASIC_BLOCK`: The element is a basic block (`koopa_raw_basic_block_t`).
- `KOOPA_RSIK_VALUE`: The element is a value/instruction (`koopa_raw_value_t`).

### koopa_raw_type_tag_t

**Description**

Tag enum for types in Koopa IR. Used to distinguish which specific type [`koopa_raw_type_t`](#koopa_raw_type_t) is (such as integer, array, pointer, etc.).

**Definition**

```c
typedef enum {
  /// 32-bit integer.
  KOOPA_RTT_INT32,
  /// Unit (void).
  KOOPA_RTT_UNIT,
  /// Array (with base type and length).
  KOOPA_RTT_ARRAY,
  /// Pointer (with base type).
  KOOPA_RTT_POINTER,
  /// Function (with parameter types and return type).
  KOOPA_RTT_FUNCTION,
} koopa_raw_type_tag_t;
```

**Members**

- `KOOPA_RTT_INT32`: 32-bit integer type (`i32`).
- `KOOPA_RTT_UNIT`: unit type (unit), corresponding to `void` in the C/SysY language.
- `KOOPA_RTT_ARRAY`: array type. In this case, the `data.array` field of the type struct has a value.
- `KOOPA_RTT_POINTER`: pointer type. In this case, the `data.pointer` field of the type struct has a value.
- `KOOPA_RTT_FUNCTION`: function prototype type. In this case, the `data.function` field of the type struct has a value.

### koopa_raw_value_tag_t

**Description**

Label enum for values (instructions) in Koopa IR. Used to distinguish which specific instruction or value [`koopa_raw_value_t`](#koopa_raw_value_t) is (such as load, store, binary operation, etc.).

**Definition**

```c
typedef enum {
  /// Integer constant.
  KOOPA_RVT_INTEGER,
  /// Zero initializer.
  KOOPA_RVT_ZERO_INIT,
  /// Undefined value.
  KOOPA_RVT_UNDEF,
  /// Aggregate constant.
  KOOPA_RVT_AGGREGATE,
  /// Function argument reference.
  KOOPA_RVT_FUNC_ARG_REF,
  /// Basic block argument reference.
  KOOPA_RVT_BLOCK_ARG_REF,
  /// Local memory allocation.
  KOOPA_RVT_ALLOC,
  /// Global memory allocation.
  KOOPA_RVT_GLOBAL_ALLOC,
  /// Memory load.
  KOOPA_RVT_LOAD,
  /// Memory store.
  KOOPA_RVT_STORE,
  /// Pointer calculation.
  KOOPA_RVT_GET_PTR,
  /// Element pointer calculation.
  KOOPA_RVT_GET_ELEM_PTR,
  /// Binary operation.
  KOOPA_RVT_BINARY,
  /// Conditional branch.
  KOOPA_RVT_BRANCH,
  /// Unconditional jump.
  KOOPA_RVT_JUMP,
  /// Function call.
  KOOPA_RVT_CALL,
  /// Function return.
  KOOPA_RVT_RETURN,
} koopa_raw_value_tag_t;
```

**Members**

- `KOOPA_RVT_INTEGER`: Integer constant.
- `KOOPA_RVT_ZERO_INIT`: Zero-initialized constant (`zeroinit`).
- `KOOPA_RVT_UNDEF`: Undefined value (`undef`).
- `KOOPA_RVT_AGGREGATE`: Aggregate constant (such as an array initialization list).
- `KOOPA_RVT_FUNC_ARG_REF`: Function parameter reference.
- `KOOPA_RVT_BLOCK_ARG_REF`: Basic block parameter reference.
- `KOOPA_RVT_ALLOC`: Local memory allocation (`alloc`).
- `KOOPA_RVT_GLOBAL_ALLOC`: Global memory allocation (`global alloc`).
- `KOOPA_RVT_LOAD`: Memory load (`load`).
- `KOOPA_RVT_STORE`: Memory store (`store`).
- `KOOPA_RVT_GET_PTR`: Pointer calculation (`getptr`).
- `KOOPA_RVT_GET_ELEM_PTR`: Element pointer calculation (`getelemptr`).
- `KOOPA_RVT_BINARY`: Binary operation.
- `KOOPA_RVT_BRANCH`: Conditional branch (`br`).
- `KOOPA_RVT_JUMP`: Unconditional jump (`jump`).
- `KOOPA_RVT_CALL`: Function call (`call`).
- `KOOPA_RVT_RETURN`: Function return (`ret`).

### koopa_raw_binary_op_t

**Description**

Operator enum for binary operations.

**Definition**

```c
enum koopa_raw_binary_op {
  /// Not equal to.
  KOOPA_RBO_NOT_EQ,
  /// Equal to.
  KOOPA_RBO_EQ,
  /// Greater than.
  KOOPA_RBO_GT,
  /// Less than.
  KOOPA_RBO_LT,
  /// Greater than or equal to.
  KOOPA_RBO_GE,
  /// Less than or equal to.
  KOOPA_RBO_LE,
  /// Addition.
  KOOPA_RBO_ADD,
  /// Subtraction.
  KOOPA_RBO_SUB,
  /// Multiplication.
  KOOPA_RBO_MUL,
  /// Division.
  KOOPA_RBO_DIV,
  /// Modulo.
  KOOPA_RBO_MOD,
  /// Bitwise AND.
  KOOPA_RBO_AND,
  /// Bitwise OR.
  KOOPA_RBO_OR,
  /// Bitwise XOR.
  KOOPA_RBO_XOR,
  /// Shift left logical.
  KOOPA_RBO_SHL,
  /// Shift right logical.
  KOOPA_RBO_SHR,
  /// Shift right arithmetic.
  KOOPA_RBO_SAR,
};

typedef enum koopa_raw_binary_op koopa_raw_binary_op_t;
```

**Members**

- `KOOPA_RBO_NOT_EQ`: not equal to (`ne`).
- `KOOPA_RBO_EQ`: equal to (`eq`).
- `KOOPA_RBO_GT`: greater than (`gt`).
- `KOOPA_RBO_LT`: less than (`lt`).
- `KOOPA_RBO_GE`: greater than or equal to (`ge`).
- `KOOPA_RBO_LE`: less than or equal to (`le`).
- `KOOPA_RBO_ADD`: addition (`add`).
- `KOOPA_RBO_SUB`: subtraction (`sub`).
- `KOOPA_RBO_MUL`: multiplication (`mul`).
- `KOOPA_RBO_DIV`: division (`div`).
- `KOOPA_RBO_MOD`: modulo (`mod`).
- `KOOPA_RBO_AND`: bitwise AND (`and`).
- `KOOPA_RBO_OR`: bitwise OR (`or`).
- `KOOPA_RBO_XOR`: bitwise XOR (`xor`).
- `KOOPA_RBO_SHL`: left shift (`shl`).
- `KOOPA_RBO_SHR`: logical right shift (`shr`).
- `KOOPA_RBO_SAR`: arithmetic right shift (`sar`).

## Types

`libkoopa` defines some opaque pointer types, used to hide implementation details.

### koopa_program_t

**Description**

Koopa IR program object.

**Definition**

```c
typedef const void *koopa_program_t;
```

### koopa_raw_program_builder_t

**Description**

Raw program builder.

**Definition**

```c
typedef void *koopa_raw_program_builder_t;
```

### koopa_raw_file_t

**Description**

File descriptor (`int`, UNIX/Linux and other operating systems) or file handle ([`HANDLE`](https://learn.microsoft.com/en-us/windows/win32/fileio/file-handles), Windows operating system).

**Definition**

```c
#ifdef KOOPA_OS_WINDOWS
typedef HANDLE koopa_raw_file_t;
#else
typedef int koopa_raw_file_t;
#endif
```

## Functions

`libkoopa` provides a series of C language interfaces, divided into several categories:

- **Parse**: Parse Koopa IR from inputs such as files, strings, stdin, etc.
- **Build**: Build a raw program structure that is easy to analyze.
- **Export**: Export program objects as Koopa IR text or LLVM IR text.

> **Warning:** All objects returned by `libkoopa` (such as `program`, `builder`) must be manually freed using the corresponding `_delete` function.

### koopa_parse_from_file

**Description**

Read and parse a textual Koopa IR program from the given file path. If no error occurs, the `program` pointer will be updated.

**Definition**

```c
koopa_error_code_t koopa_parse_from_file(const char *path,
                                         koopa_program_t *program);
```

**Parameters**

- `path`: The path string of the input file.
- `program`: A pointer to [`koopa_program_t`](#koopa_program_t). After successful parsing, the memory pointed to by this pointer will be updated to the newly created Koopa IR program object.

**Return value**

- Return `KOOPA_EC_SUCCESS` to indicate success; otherwise, return the corresponding error code.

**Example**

```c
koopa_program_t program;
koopa_error_code_t ret = koopa_parse_from_file("test.koopa", &program);
assert(ret == KOOPA_EC_SUCCESS);
// 使用 program ...
koopa_delete_program(program);
```

### koopa_parse_from_string

**Description**

Parse a Koopa IR program in text form from the given string. If no error occurs, update the content pointed to by `program`.

**Definition**

```c
koopa_error_code_t koopa_parse_from_string(const char *str,
                                           koopa_program_t *program);
```

**Parameters**

- `str`: A string containing Koopa IR program code.
- `program`: A pointer to [`koopa_program_t`](#koopa_program_t). After successful parsing, the memory pointed to by this pointer will be updated to the newly created Koopa IR program object.

**Return value**

- Returns `KOOPA_EC_SUCCESS` to indicate success; otherwise, returns the corresponding error code.

**Example**

```c
const char *str = "fun @main(): i32 { %entry: ret 0 }";
koopa_program_t program;
koopa_error_code_t ret = koopa_parse_from_string(str, &program);
assert(ret == KOOPA_EC_SUCCESS);
koopa_delete_program(program);
```

### koopa_parse_from_stdin

**Description**

Read and parse a textual Koopa IR program from standard input (stdin). If no error occurs, update the content pointed to by `program`.

**Definition**

```c
koopa_error_code_t koopa_parse_from_stdin(koopa_program_t *program);
```

**Parameters**

- `program`: A pointer to [`koopa_program_t`](#koopa_program_t). After successful parsing, the memory pointed to by this pointer will be updated to the newly created Koopa IR program object.

**Return value**

- Returns `KOOPA_EC_SUCCESS` to indicate success; otherwise, returns the corresponding error code.

**Example**

```c
koopa_program_t program;
koopa_error_code_t ret = koopa_parse_from_stdin(&program);
// 此时程序会等待用户从标准输入输入 Koopa IR 代码
// 输入完毕后 (需要发送 EOF, 如 Linux 下 Ctrl+D), 解析开始
assert(ret == KOOPA_EC_SUCCESS);
koopa_delete_program(program);
```

### koopa_parse_from_raw

**Description**

Read and parse a textual Koopa IR program from the given file descriptor (UNIX/Linux) or file handle (Windows). If no error occurs, update the content pointed to by `program`.

**Definition**

```c
koopa_error_code_t koopa_parse_from_raw(koopa_raw_file_t file,
                                        koopa_program_t *program);
```

**Parameters**

- `file`: An already opened file descriptor with write permission.
- `program`: A pointer to [`koopa_program_t`](#koopa_program_t). After successful parsing, the memory pointed to by this pointer will be updated to the newly created Koopa IR program object.

**Return value**

- Returning `KOOPA_EC_SUCCESS` indicates success; otherwise, the corresponding error code is returned.

**Example**

```c
koopa_raw_file_t fd = open("hello.koopa", O_RDONLY);
if (fd != -1) {
  koopa_program_t program;
  koopa_error_code_t ret = koopa_parse_from_raw(fd, &program);
  assert(ret == KOOPA_EC_SUCCESS && "parsing koopa ir failure");

  close(fd);
  koopa_delete_program(program);
} else {
  assert(false && "Failed to open test file!");
}
```

### koopa_delete_program

**Description**

Delete the given Koopa IR program object and free all memory it occupies.

All program objects returned by the `koopa_parse_*` series of functions must be manually deleted by calling this function after use, to avoid memory leaks.

**Definition**

```c
void koopa_delete_program(koopa_program_t program);
```

**Parameters**

- `program`: the Koopa IR program object to delete.

**Example**

```c
koopa_program_t program;
koopa_parse_from_string("...", &program);
// ... 处理 program ...
koopa_delete_program(program);
```

> **Note:** If you are using C++ to call `libkoopa` and are worried about forgetting to free memory, or find manually freeing memory troublesome: you can encapsulate the process of Koopa constructing program objects in a C++ class, or manage it with `unique_ptr` (which supports custom deleter functions), thereby leveraging RAII to automatically free memory.

### koopa_dump_to_file

**Description**

Output the Koopa IR program in text form to the specified file.

**Definition**

```c
koopa_error_code_t koopa_dump_to_file(koopa_program_t program,
                                      const char *path);
```

**Parameters**

- `program`: The Koopa IR program object to output.
- `path`: The path of the output file. If the file already exists, it will be overwritten.

**Return value**

- Return `KOOPA_EC_SUCCESS` to indicate success, otherwise return the corresponding error code.

**Example**

```c
koopa_program_t program;
koopa_parse_from_string("...", &program);
koopa_dump_to_file(program, "output.koopa");
koopa_delete_program(program);
```

### koopa_dump_to_string

**Description**

Output the Koopa IR program in text form to the given character buffer, and append a null terminator (i.e., `'\0'`) at the end.

If the `buffer` parameter is null, the function will calculate the length required to generate the string (**not including** the null terminator), and store the result in the variable pointed to by `len`. This is typically used to determine the minimum size required for the buffer.

`len` simultaneously represents the maximum number of bytes that can be written to the buffer (passed in by the caller) and the number of bytes actually written (output by the function).

**Definition**

```c
koopa_error_code_t koopa_dump_to_string(koopa_program_t program, char *buffer,
                                        size_t *len);
```

**Parameters**

- `program`: The Koopa IR program object to output.
- `buffer`: A pointer to a character buffer, used to store the generated string. Can be null.
- `len`: A pointer to a `size_t` variable.
  - If `buffer` is null, the function will write the required string length.
  - If `buffer` is not null, the function will write the number of characters actually written to the buffer.

**Return value**

- Returns `KOOPA_EC_SUCCESS` to indicate success; otherwise, returns the corresponding error code.

**Example**

```cpp
koopa_program_t program;
// ... 初始化 program ...

size_t len;
auto ret = koopa_dump_to_string(program, nullptr, &len);
assert(ret == KOOPA_EC_SUCCESS && "dumping koopa ir failure");

fmt::print("Koopa IR length: {}\n", len);

len = len + 1;
std::string buffer(len, '\0');
ret = koopa_dump_to_string(program, buffer.data(), &len);
// len 同时代表了最多可以往 buffer 里写多少个字节 (调用者传入) 和实际上写了多少个字节 (函数输出).
// 所以如果这里去除掉 len = len + 1, 再这么写:
// std::string buffer(len + 1, '\0');
// ret = koopa_dump_to_string(program, buffer.data(), &len);
// 则 ret 会是 KOOPA_EC_INSUFFICIENT_BUFFER_LENGTH
assert(ret == KOOPA_EC_SUCCESS && "dumping koopa ir failure");
fmt::print("{}", buffer);

koopa_delete_program(program);
```

### koopa_dump_to_stdout

**Description**

Output the Koopa IR program as text to standard output (stdout).

**Definition**

```c
koopa_error_code_t koopa_dump_to_stdout(koopa_program_t program);
```

**Parameters**

- `program`: The Koopa IR program object to output.

**Return value**

- Return `KOOPA_EC_SUCCESS` to indicate success, otherwise return the corresponding error code.

**Example**

```c
koopa_program_t program;
// ... 初始化 program ...
koopa_dump_to_stdout(program);
koopa_delete_program(program);
```

### koopa_dump_to_raw

**Description**

Output the Koopa IR program in text form to the given file descriptor (UNIX/Linux) or file handle (Windows).

**Definition**

```c
koopa_error_code_t koopa_dump_to_raw(koopa_program_t program,
                                     koopa_raw_file_t file);
```

**Parameters**

- `program`: the Koopa IR program object to output.
- `file`: an already opened file descriptor with write permission.

**Return value**

- Returning `KOOPA_EC_SUCCESS` indicates success; otherwise, the corresponding error code is returned.

**Example**

```c
koopa_program_t program;
koopa_parse_from_file("hello.koopa", &program);

// 假设当前操作系统为 Linux
koopa_raw_file_t fd = open("output.koopa", O_WRONLY | O_CREAT | O_TRUNC, 0644);
assert(fd >= 0 && "Failed to open output file");

auto ret = koopa_dump_to_raw(program, fd);
assert(ret == KOOPA_EC_SUCCESS && "Failed to dump program to file");

close(fd);
koopa_delete_program(program);
```

### koopa_dump_llvm_to_file

**Description**

Convert the Koopa IR program to LLVM IR, and output the result as text to the specified file.

**Definition**

```c
koopa_error_code_t koopa_dump_llvm_to_file(koopa_program_t program,
                                           const char *path);
```

**Parameters**

- `program`: The Koopa IR program object to convert.
- `path`: The path of the output file. If the file already exists, it will be overwritten.

**Return value**

- Returns `KOOPA_EC_SUCCESS` to indicate success; otherwise, returns the corresponding error code.

**Example**

```c
koopa_program_t program;
// ... 初始化 program ...
koopa_dump_llvm_to_file(program, "output.ll");
koopa_delete_program(program);
```

### koopa_dump_llvm_to_string

**Description**

Convert a Koopa IR program to LLVM IR, output the result as text to the given character buffer, and append a null terminator at the end.

If the `buffer` argument is null, compute the required buffer length (**excluding** the null terminator) and store it in `len`.

`len` represents both the maximum number of bytes that can be written to the buffer (input) and the number of bytes actually written (output).

**Definition**

```c
koopa_error_code_t koopa_dump_llvm_to_string(koopa_program_t program,
                                             char *buffer, size_t *len);
```

**Parameters**

- `program`: the Koopa IR program object to convert.
- `buffer`: a pointer to a character buffer, used to store the generated LLVM IR string. Can be null.
- `len`: a pointer to a `size_t` variable, used to store length information.

**Return value**

- Returns `KOOPA_EC_SUCCESS` to indicate success; otherwise returns the corresponding error code.

**Example**

```cpp
koopa_program_t program;
// ... 初始化 program ...

size_t len;
auto ret = koopa_dump_llvm_to_string(program, nullptr, &len);
assert(ret == KOOPA_EC_SUCCESS && "dumping koopa ir failure");

fmt::print("Koopa IR length: {}\n", len);

len = len + 1;
std::string buffer(len, '\0');
ret = koopa_dump_llvm_to_string(program, buffer.data(), &len);
assert(ret == KOOPA_EC_SUCCESS && "dumping koopa ir failure");
fmt::print("{}", buffer);

koopa_delete_program(program);
```

### koopa_dump_llvm_to_stdout

**Description**

Convert a Koopa IR program to LLVM IR, and output the result as text to standard output (stdout).

**Definition**

```c
koopa_error_code_t koopa_dump_llvm_to_stdout(koopa_program_t program);
```

**Parameters**

- `program`: The Koopa IR program object to convert.

**Return value**

- Returning `KOOPA_EC_SUCCESS` indicates success; otherwise, return the corresponding error code.

**Example**

```c
koopa_program_t program;
// ... 初始化 program ...
koopa_dump_llvm_to_stdout(program);
koopa_delete_program(program);
```

### koopa_dump_llvm_to_raw

**Description**

Convert a Koopa IR program to LLVM IR, and output the result in text form to the given file descriptor (UNIX/Linux) or file handle (Windows).

**Definition**

```c
koopa_error_code_t koopa_dump_llvm_to_raw(koopa_program_t program,
                                          koopa_raw_file_t file);
```

**Parameters**

- `program`: The Koopa IR program object to convert.
- `file`: A file descriptor that has been opened and has write permission.

**Return value**

- Return `KOOPA_EC_SUCCESS` to indicate success; otherwise, return the corresponding error code.

**Example**

```c
koopa_program_t program;
koopa_parse_from_file("hello.koopa", &program);

// 假设当前操作系统为 Linux
koopa_raw_file_t fd =
    open("output.ll", O_WRONLY | O_CREAT | O_TRUNC, 0644);
assert(fd >= 0 && "Failed to open output file");

auto ret = koopa_dump_llvm_to_raw(program, fd);
assert(ret == KOOPA_EC_SUCCESS && "Failed to dump program to file");

close(fd);
koopa_delete_program(program);
```

### koopa_new_raw_program_builder

**Description**

Create a new raw program builder ([`koopa_raw_program_builder_t`](#koopa_raw_program_builder_t)).

This builder is used to convert high-level [`koopa_program_t`](#koopa_program_t) objects into [`koopa_raw_program_t`](#koopa_raw_program_t) structures that are easier to traverse and analyze.

**Definition**

```c
koopa_raw_program_builder_t koopa_new_raw_program_builder();
```

**Return value**

- Returns a pointer to the newly created builder object.

**Example**

```c
koopa_raw_program_builder_t builder = koopa_new_raw_program_builder();
// ... 使用 builder ...
koopa_delete_raw_program_builder(builder);
```

### koopa_delete_raw_program_builder

**Description**

Delete the given raw program builder and free the memory it occupies. It must be called manually after the builder is no longer used, to avoid memory leaks.

**Definition**

```c
void koopa_delete_raw_program_builder(koopa_raw_program_builder_t builder);
```

**Parameters**

- `builder`: The builder object to delete.

**Example**

```c
// 见 koopa_new_raw_program_builder 示例
```

### koopa_build_raw_program

**Description**

Using the given builder, convert the [`koopa_program_t`](#koopa_program_t) object into a [`koopa_raw_program_t`](#koopa_raw_program_t) structure.

[`koopa_raw_program_t`](#koopa_raw_program_t) is the in-memory representation of Koopa IR, containing the complete structural information of the program (functions, basic blocks, instructions, etc.), which facilitates traversal and analysis.

The lifetime of the generated raw program ([`koopa_raw_program_t`](#koopa_raw_program_t)) depends on the builder (`builder`). As long as the builder has not been deleted, the raw program remains valid.

**Definition**

```c
koopa_raw_program_t koopa_build_raw_program(koopa_raw_program_builder_t builder,
                                            koopa_program_t program);
```

**Parameters**

- `builder`: The raw program builder that has already been created.
- `program`: The Koopa IR program object to be converted.

**Return value**

- Return the constructed [`koopa_raw_program_t`](#koopa_raw_program_t) structure.

**Example**

```c
koopa_program_t program;
// ... 初始化 program ...

koopa_raw_program_builder_t builder = koopa_new_raw_program_builder();
koopa_raw_program_t raw = koopa_build_raw_program(builder, program);

// ... 遍历 raw program, 进行分析或优化 ...

koopa_delete_raw_program_builder(builder);
koopa_delete_program(program);
```

### koopa_generate_raw_to_koopa

**Description**

Reverse-convert the given original program ([`koopa_raw_program_t`](#koopa_raw_program_t)) back into a Koopa IR program object ([`koopa_program_t`](#koopa_program_t)).

The text output function of `libkoopa` (such as [`koopa_dump_to_string`](#koopa_dump_to_string)) only accepts [`koopa_program_t`](#koopa_program_t). If you have manually constructed or modified a `raw` structure and want to export it in Koopa IR text form, you can use this function to convert it into a `program` object.

**Definition**

```c
koopa_error_code_t koopa_generate_raw_to_koopa(const koopa_raw_program_t *raw,
                                               koopa_program_t *program);
```

**Parameters**

- `raw`: A pointer to the original program structure.
- `program`: A pointer to [`koopa_program_t`](#koopa_program_t), used to store the generated new program object.

**Return Value**

- Returns `KOOPA_EC_SUCCESS` to indicate success; otherwise, returns the corresponding error code.

**Example**

```c
koopa_program_t program1, program2;
// ... 初始化 program1 ...

koopa_raw_program_builder_t builder = koopa_new_raw_program_builder();
koopa_raw_program_t raw = koopa_build_raw_program(builder, program1);
// ... 修改 raw ...

// 将 raw program 转换回 program2
koopa_generate_raw_to_koopa(&raw, &program2);

// ... 使用 program2 ...

koopa_delete_program(program2);
koopa_delete_raw_program_builder(builder);
koopa_delete_program(program1);
```
