> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Introduction

### Learning Outcomes

* Distinguish between a memory address and a value in memory.
* Get familiar with the paradigm of byte-addressable memory, i.e., that each byte in memory has an address, and each address refers to a byte location in memory.
* Understand that pointers are variables that store addresses.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "Lecture 04.1 - C Intro: Pointers, Arrays, Strings: Pointers and Bugs"<https://www.youtube.com/embed/tS3MOTQraL4>

> 1:39 - 4:22

### Memory Is Like a Byte-Addressable Array

For now, imagine all your memory as one really big, infinitely large array starting at zero, as shown in fig-c-mem-byte-array.

![Memory is drawn as a long byte-addressed array with addresses increasing left to right. The diagram shows variable x occupying four bytes with value 0x12345678 starting at address 0x100, a character array c holding b, y, e, and the null terminator starting at address 0x104, and pointer p storing address 0x00000100 starting at memory address 0x108.](https://notes.cs61c.org/content/c-pointers-arrays-strings/images/c-mem-byte-array.png)

*One view of memory as a single huge array, where each byte has an address.*

Think of this array as a very, very, very long street with lots of houses. Each cell is a house; the cell has someone living inside (e.g., a byte of data), and the cell also has a house address (e.g., a memory address). We worry about the range of addresses later; assume the street is infinitely long, but it starts from `0x0000000` (the all-zero address).

In this analogy, each cell of the array is **one byte wide**. Each byte, then, has an **address** associated with it, and the byte itself is has a **value**. For example, the byte at address `0x00000104` (i.e., "@" `0x104`) is the 8-bit pattern for the ASCII character `'b'`, or `0b01100010`.

Variable names can often refer to memory locations–specifically, blocks of memory. In fig-c-mem-byte-array, the variable `x` is (say) an unsigned 32-bit integer. The variable `x` has value `0x12345678`. Its **address**, by convention, is the address of the _first_ byte of the memory block, also known as the **lowest** address of the block. In the diagram, the address of `x` is `0x00000100`.[^endianness]

[^endianness]: Which byte of `x` is stored at the lowest address? Depends on your architecture. Read about endianness in [another section](#sec-endianness).

In this chapter, we will cover three very closely-related concepts that get us closer to understanding how memory works under the hood: **pointers**, **arrays**, and **C strings**. Each of these concepts come with their own benefits and pitfalls. Let's dive in!

### Pointers store addresses

You may have heard through the grapevine about pointers. You may be scared of pointers (or of the grapevine)! The key to understand pointers is to really internalize its definition:

> Pointer: A variable that contains the address of another variable.

In other words, it “points” to a memory location. This "pointing" analogy is somewhat confusing at first glance, so let's demystify.

In fig-c-mem-byte-array-ptr, the pointer `p` "points to" `x`. But everything in C is bits under the hood, what this _actually_ means is that p is a variable that stores the address of `x`, or `0x00000100`. While `x` is (for example) an unsigned integer that occupies 32 bits, the value of `p` is the address of the **lowest** byte of `x`.

![The same byte-addressed memory layout is shown with a blue arrow from pointer p to variable x. This visual indicates that p stores x's starting address, 0x00000100.](https://notes.cs61c.org/content/c-pointers-arrays-strings/images/c-mem-byte-array-ptr.png)

*The pointer `p` "points" to the location of `x` in memory. See the blue arrow.*

Because pointers themselves are also variables, they can also have addresses. In fig-c-mem-byte-array-ptr, `p` is stored at address `0x00000108`.

Another phrasing you will hear is that you can "**follow**" pointers, meaning, we access the value that a pointer points to (a process we will formally call **dereferencing**). In this case, if we "follow" pointer `p`, we should get the value of `x`, which is `0x12345678`.

To do so, C requires that all pointers are **typed**. If we knew that `p` was a pointer to a 32-bit unsigned integer, then we know that following the pointer `p` should get the 4 bytes **starting at** `0x00000100`, not just the byte at `0x00000100` itself. We discuss this syntax in the next chapter.

> **Note:** Summarizing fig-c-mem-byte-array-ptr
>
> * `x` is a 4-byte-wide variable. We assume that `x` is an  32-bit unsigned integer. The variable `x` is located at address `0x100`, and its value is `0x12345678`.
> * `p` is a variable, also 4-bytes wide. Because the diagram shows that `p` points to `x`, we can conclude that `p` is a pointer to an unsigned 32-bit integer. The pointer `p` is located at address `0x00000108`, and its value is `0x00000100` because it points to `x`.
> * If we follow the pointer `p`, we get the 32-bit unsigned integer `0x12345678`.

## Pointers and Bugs

### Learning Outcomes

* Know C pointer syntax, including struct pointer syntax.
* Know what the `NULL` pointer is and why having a `NULL` pointer is useful
* Understand that because C is **pass-by-value**, pointers facilitate updates to values in memory when performing function calls.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "Lecture 04.1 - C Intro: Pointers, Arrays, Strings: Pointers and Bugs" <https://www.youtube.com/embed/tS3MOTQraL4>

> 1:39 - 4:22

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 04.2 - C Intro: Pointers, Arrays, Strings: Using Pointers Effectively" <https://www.youtube.com/embed/LvewxVYZ2vg>

As we shall see in this section, pointers are incredibly powerful abstractions that help make C efficient. But with power comes great responsibility and lots of bugs. In this section, we will first get familiar with pointer syntax in C in order to understand when and where bugs pop up.

### Pointer Syntax

```c
int *p;
int x = 3;
p = &x;
printf("p points to %d\n", *p);
*p = 5;
```

#### [Lines 1-2](#code-ptr-syntax): Pointer Declaration

To declare a pointer, use the syntax:

```c
int *p;
```

This line tells the compiler that the variable `p` is the address of an `int`. Like with all C variables, uninitialized variables contain garbage, as represented with question marks in fig-ptr-syntax-line1.

![Initial state after declaration: pointer variable p exists at address 0x100 but holds an uninitialized unknown value, while integer x at 0x104 is set to 3.](https://notes.cs61c.org/content/c-pointers-arrays-strings/images/ptr-syntax-line1.png)

*Declare a pointer variable.*

#### [Line 3](#code-ptr-syntax): The address operator, `&`

To get the address of any variable, use the syntax:

```c
p = &x;
```

The ampersand (`&`) is the **address operator**. Colloquially, we can describe Line 3 as "set `p` to point to `x`" or "set `p` equal to the address of `x`."

In fig-ptr-syntax-line4, two visual cues show this assignment. First, there is a blue arrow going from the box for the variable `p` and pointing at the box for the variable `x`. Second, because diagram arrows don't particularly translate well into bits, the value of `p` has been updated to the address of `x`, or `0x104`.

![After assignment p = &x, pointer p stores address 0x104 and points to x.](https://notes.cs61c.org/content/c-pointers-arrays-strings/images/ptr-syntax-line3.png)

*Set `p` to point to `x`.*

#### [Line 4](#code-ptr-syntax): The dereference operator, `*`

Consider the next line:

```c
printf("p points to %d\n", *p);
```

We haven't discussed format strings in much detail. Briefly, `%d` marks an integer placeholder in the format string. `printf` then interprets the first parameter as an integer to put into the placeholder, then prints the updated string to stdout.

The star (`*`) is ([also](#deref-two-ways)) the **dereference operator**. Colloquially, dereferencing means that we follow the pointer and get the value it points to. As shown in fig-ptr-syntax-line4, dereferencing `p` gets the integer value at `0x104`, which is the integer `3`.

![A black arrow between pointer p and x shows that dereferencing p follows address 0x104 to the integer x and reads value 3.](https://notes.cs61c.org/content/c-pointers-arrays-strings/images/ptr-syntax-line4.png)

*Follow the pointer `p`, i.e., access the value that `p` points to.*

The string printed to stdout is

```
p points to 3
```

#### [Line 5](#code-ptr-syntax): Dereference and assign

The final line:

```c
*p = 5;
```

This syntax also uses the star `*` to dereference. Here, because it is on the left-hand-side of an assignment statement (`=`), C interprets Line 5 as **setting** the value that `p` points to. As shown in fig-ptr-syntax-line5, this updates the value at `0x104` to the integer `5`.

![A new value for x demonstrates assignment through a pointer update: *p = 5 overwrites x from 3 to 5 while p still stores 0x104.](https://notes.cs61c.org/content/c-pointers-arrays-strings/images/ptr-syntax-line5.png)

*Update the value that `p` points to.*

Because this is a toy example, note that we could have also updated the value at `0x104` by assigning `x` to 3, e.g., `x = 3;`.
Up next, let's see cases in which values _must_ be updated with pointers.

> **Note:** The star (`*`) is used in two ways:
>
> * **Declaration**: Define the variable `p` as a pointer (Line 1)
> * **Dereference**: Read (Line 4) or write (Line 5) the value pointed to by p

### C is Pass-by-Value

The C programming language is **pass-by-value**, meaning that function parameters get a **copy** of the argument value.[^java-pass-by-value] While this property is useful to help evaluate arguments before they are passed in as parameters, it restricts the values we can update.

[^java-pass-by-value]: Java is also pass-by-value, though we should note that in Java, variables holding objects are inherently object-handles, i.e., references. This distinction explains the behavior of primitive Java types vs. Java "objects" when passed in as arguments. See more on [Stack Overflow](https://stackoverflow.com/questions/40480/is-java-pass-by-reference-or-pass-by-value).

Consider the code. Updating the value of `x` within the `add_one` function does not update the value of `y` within `main`.

```c
void add_one(int x) {
  x = x + 1;
}
int main() {
  int y = 3;
  add_one(y);
}
```

> **Note:** Explanation
>
> * Line 5: Declare a variable `y` and set its value to `3`.
> * Line 6: Pass a copy of `y`'s value in and set it to the parameter `x` for the function `add_one`.
> * Line 2: Update `x` to `x + 1`, i.e., set `x` to 4. Return from the function.
> * Line 6, returned: the value at `y` is still `3`.
>

![Pass-by-value example showing rectangles for variables x and y where local parameter x changes from 3 to 4, but caller variable y remains 3.](https://notes.cs61c.org/content/c-pointers-arrays-strings/images/pass-by-value.png)

*`y` is not updated.*

>

To change a value from within a subroutine, we must use pointers. Consider the updated code below. `main` passes in the _address_ of variable `y`, and `add_one` now has a pointer-typed parameter. The subroutine `add_one` now dereferences the pointer to modify the value at the original address of `y`.

```c
void add_one(int *p) {
  *p = *p + 1;
}
int main() {
  int y = 3;
  add_one(&y);
}
```

> **Note:** Explanation
>
> * Line 5: Declare a variable `y` and set its value to `3`.
> * Line 6: `add_one` now expects a pointer argument. Use the address operator (`&`) to get the address of `y` and pass that in. This is the value `0x100`, which gets set to the parameter `p`.
> * Line 7:
>   * Right-hand-side: Dereference `p` to get `3`, then add one to get `4`.
>   * Left-hand-side: Assign the value pointed to by `p` to `4`, i.e., set the 4 bytes starting at address `0x100` to the bit-representation for the integer `4`. Return from the function.
> * Line 6, returned: the value at `y` is now updated `4`. This is because `y` is located at memory address `0x100`, and the `add_one` subroutine updated the value at this address, in memory.
>

![Pass-by-pointer example where p stores address 0x100 of y, and writing through p updates y from 3 to 4.](https://notes.cs61c.org/content/c-pointers-arrays-strings/images/pass-by-value-ptr.png)

*`y` is updated from within the `add_one` function.*

>

### Pointers: The Good, the Bad, and the Ugly

At the time C was invented (early 1970s), compilers didn’t produce efficient code, so C was designed to give human programmers more flexibility. Given the pass-by-value paradigm, it was much easier to pass a pointer to a function instead of a large struct or array.

Nowadays, computers are hundreds of thousands of times faster than early computers, and compilers are much more efficient. That being said, pointers are still incredibly useful for understanding low-level system code, as well as implementation of “pass-by-reference” object paradigms in other languages.

While pointers can often allow cleaner, more compact code, they are often the single largest source of bugs in C. Be careful! They surface most often when [managing dynamic memory](#sec-heap) and cause dangling references and memory leaks. Why? Because pointers give you the ability to access values in memory, _even when you shouldn't have access_.

#### Garbage Addresses

Here's one example. Like all local variables in C, declaring a local pointer variable **does not initialize it**. It just allocates space to hold the pointer!

The example in fig-garbage-addresses shows code that will compile (albeit with a few warnings). In this case, `ptr` is allocated to space that should be interpreted as an `int *`, or as an address that has an `int`. Whatever bytes are there at the time of declaration are then interpreted as the address to store the value `5` in. Your program then exhibits undefined behavior. Wacko!

![Code sketch with uninitialized int pointer ptr and statement *ptr = 5, alongside a box of unknown bits for ptr and an arrow to an unknown location. The figure illustrates undefined behavior from writing through a garbage address.](https://notes.cs61c.org/content/c-pointers-arrays-strings/images/garbage-addresses.png)

*The bytes stored at `ptr` are interpreted as an address of an `int`. This code could potentially update `5` in a random part of memory.*

### Using Pointers Effectively

At this "point," we hope we haven't scared you. You should still look forward to playing with pointers, despite their rough edges! Let's discuss using pointers effectively.

#### Pointers to Different Data Types

Pointers are used to point to a variable of a particular data type:

```c
int *xptr;
char *str;
struct llist *foo_ptr;
```

> **Note:** Explanation
>
> * `int *xptr` declares a variable called `xptr` that points to an `int`.
> * `char *str` declares a variable called `str` that points to a `char`.
> * `struct llist *foo_ptr` declares a variable called `foo_ptr` that points to a `struct llist`.

Declaring the type of a pointer determines how the **dereferencing operator** (`*`) works, i.e., how many bytes to read/write when we "follow" pointers.

Normally a pointer can only point to one type. In a [future chapter](#sec-generics) we discuss the `void *` pointer, a **generic pointer** that can point to anything. In this course we will use the generic pointer sparingly to help avoid program bugs...and security issues...and other things... That being said, we will encounter generic pointers when working with memory management functions in the C standard library (`stdlib`).

We can also have pointers to functions, which we discuss in a [future chapter](#sec-generics). For now, if you are curious about the syntax:

```c
int (*fn) (void *, void *) = &foo;
(*fn)(x, y);
```

In the first line, `fn` is a function that accepts two `void *` pointers and returns an `int`. With this declaration, we set it to pointing to the function `foo`. The second line then calls the function with arguments `x` and `y`.

#### `NULL` pointers

Regardless of pointer type, the pointer to the all-zero address is special. This is the `NULL` pointer, like Python's `None` or Java's `null`.

![Pointer initialization with NULL: char pointer p stores the all-zero address 0x00000000.](https://notes.cs61c.org/content/c-pointers-arrays-strings/images/null.png)

*The compiler resolves `NULL` to an address of all zeros, i.e., where all bits are 0.*

The address `0x0...0` is **reserved**, meaning that it is not permitted to read or write to that address; doing so causes a runtime error. While you may think that read/writing to a "null pointer" is bad news–because it causes your program to crash–this is actually incredibly useful as a "sentinel value." What we mean is that setting a pointer to `NULL` tells us that it doesn't point to a valid value in memory. 

Recall that the boolean value `false` is all zeros. This means that it is _very_ easy to check if a pointer is `NULL` or not! In the code below, `!p` will only resolve to `true` iff `p` is `NULL`.

```c
if(!p) { /* p is a null pointer */ }
if(q) { /* q is not a null pointer */ }
```

#### Pointer Arithmetic

Pointers can handle some arithmetic operations: addition and subtraction. You can increment or decrement pointers by integer values with a paradigm called **pointer arithmetic**.

In pointer arithmetic, the compiler uses the data type to determine how far to "stride" across memory to reach the next value. For example, if `ptr` is a pointer variable and you write `ptr + 5`, C will not always add 5 to `ptr`. Instead, C will add 5 times the size of the datatype that `ptr` points to. If ptr was an `int *` and `int`s take up 4 bytes in memory, `ptr + 5` adds 20 to the address held in ptr.

Remember that pointers store addresses of our byte-addressable memory:

* `ptr + n` adds `n*sizeof(*ptr)` bytes to the memory address stored in `ptr`.

* `pointer - n` subtracts `n*sizeof(*ptr)` bytes from the memory address stored in `ptr`.

Pointer arithmetic is particularly useful for accessing elements of arrays with [square-bracket indexing](#sec-array-indexing).

Note you cannot add two pointers together (what does it mean to add two addresses??), but you can subtract two pointers[^pointer-subtraction].

[^pointer-subtraction]: Pointer subtraction also depends on pointer type; read more on [StackOverflow](https://stackoverflow.com/questions/3238482/pointer-subtraction-confusion).

#### Struct pointer syntax

We often like to use struct pointers because structs themselves can get quite large in size. There are a few useful pieces of "syntactic sugar" we use with structs and pointers.

The code below declares two pointers[^multiple-declarations] `ptr1` and `ptr2` to structs `coord1` and `coord2`, respectively:

[^multiple-declarations]: You may notice that Line 8 declares two pointers by mashing the `*` next to `ptr1` and `ptr2`, respectively. We didn't discuss it, but a single-declaration `coord_t* ptr1;` is also valid. Most modern C programmers try to avoid declaring multiple variables on a single line where possible. But you'll see it often in legacy C applications. Read more on [Reddit](https://www.reddit.com/r/cpp/comments/vm8bwm/how_do_you_declare_pointer_variables/).

```c
typedef struct {
    int x;
    int y;
} coord_t;

/* declarations */
coord_t coord1, coord2;
coord_t *ptr1, *ptr2;

... /* instantiations go here... */

/* dot notation */
int h = coord1.x;
coord2.y = coord1.y;

/* arrow notation = deref + struct access*/
int k;
k = (*ptr1).x;
k = ptr1->x;  // equivalent
```

* The **dot operator** `.` is used to access struct members.
* The **arrow** notation `->` is "syntactic sugar" (i.e., shorthand) for a dereference (`*`) and access (`.`). Here, we get value of the `x` member of the struct pointed to by `ptr1`. 

> **Tip:** Quick Check
>
> Suppose that we start with the variable state shown in fig-struct-pointers-q. What is the state after executing the below (compilable) code?
>

```c
/* This compiles, but what does it do? */
ptr1 = ptr2;
```

>

![Starting struct-pointer state before ptr1 = ptr2: ptr2 stores 0x100 and points to a struct with fields x = 3 and y = 4, while ptr1 has an unspecified value.](https://notes.cs61c.org/content/c-pointers-arrays-strings/images/struct-pointers-q.png)

*Starting state before executing the line `ptr1 = ptr2;`*

>

> **Note:** Show Answer
>
> The state is updated to fig-struct-pointers-choiceb. Colloquially, pointers `ptr1` and `ptr2` now point to the same struct in memory @ address `0x100`.
>

![State after ptr1 = ptr2: both ptr1 and ptr2 store 0x100 and point to the same struct with fields x = 3 and y = 4.](https://notes.cs61c.org/content/c-pointers-arrays-strings/images/struct-pointers-choiceb.png)

*State after executing the line `ptr1 = ptr2;`*

>
> Sometimes it is easier to return to our definition of pointers as variables that store **addresses**. In this case, we are reading the value at `ptr2` (`0x100`) and storing it into `ptr1`.
>

### Double Pointers ("Handles")

How might a function change the value of a **pointer**? Let's see a (natural but) faulty approach before a solution.

**A strawman[^strawman] approach**: Consider code-pointer-handles-fail. Suppose that when compiled, the memory layout _before Line 10_ is in fig-ptr-indexing.

[^strawman]: Wikipedia: [Straw Man](https://en.wikipedia.org/wiki/Straw_man)

```c
#include <stdio.h>

void increment_ptr(uint32_t *p) {
    p = p + 1;
}

int main() {
    uint32_t arr[] = {50, 60, 70};
    uint32_t *q = arr;
    increment_ptr(q);
    printf("*q is %d\n", *q);
  return 0;
}
```

![Memory layout before calling increment_ptr in the failing single-pointer version: arr holds 50, 60, and 70, and pointer q, located at memory address 0x120, stores 0x100 pointing to arr[0].](https://notes.cs61c.org/content/c-pointers-arrays-strings/images/array-indexing.png)

*Memory layout before executing Line 10 in code-pointer-handles-fail. We discuss arrays [later in this chapter](#sec-array).*

Print output: `*q is 50`

> **Note:** Faulty: code-pointer-handles-fail does not update `q`
> Remember–C is **pass-by-value**. When we call `increment_ptr(q)`, the value of `q` gets passed in. As shown in the below diagram, this means that the parameter `p` gets a copy of q's value (the **address** `0x100`), then `p` gets updated to `0x104`. When the function returns, however, `q` remains unchanged.

**A better approach**. The code in code-pointer-handles-success fixes this issue by passing in a _pointer to a pointer_, also known as a **double pointer** or a **handle**. Running the below code will print: `*q is 60`.

```c
#include <stdio.h>

void increment_ptr(uint32_t **h) {
    *h = *h + 1;
}

int main() {
    uint32_t arr[3] = {50, 60, 70};
    uint32_t *q = arr;
    increment_ptr(&q);
    printf("*q is %d\n", *q);
  return 0;
}
```

![Two-panel handle example: during the call, double pointer h stores address 0x120 of pointer q, which points to arr[0] (value 50). After an update to pointer q from 0x100 to 0x104, q now points to arr[1] (value 60).](https://notes.cs61c.org/content/c-pointers-arrays-strings/images/pointer-handles-success.png)

*code-pointer-handles-success: Memory layout (top) during `increment_ptr` call and (bottom) after returning to `main`.*

> **Note:** Show Explanation
>
> Success: code-pointer-handles-success updates `q` with a double pointer
>
> * Line 10, function call (fig-pointer-handles-success, top): `&q` passes in the **address** of `q`, `0x120`, as the argument to `increment_ptr`.
> * Line 3: The parameter `h` is assigned to `0x120`. `h` is a **double pointer**, meaning that following it twice should get us to a 32-bit unsigned integer:
>   * `h` is the value `0x120`.
>   * ("follow once") `*h` accesses the value at address `0x120`, which is itself an address, `0x100`.
>   * ("follow twice") `**h` is `*(*h)`, which access the value at address `0x100`, which is the 32-bit unsigned integer `50`.
> * Line 4, right-hand-side: `*h + 1` increments `0x100`, which is _typed_: it has an address of a 32-bit unsigned integer. Incrementing `0x100` therefore gives the next address of such a value, which is `0x104`.
> * Line 4, left-hand-side: Assign the value `0x104` to whatever `h` points to, which is the value at `0x120`. In other words, the value at memory address `0x120` gets updated to `0x104`.
> * Line 10, return (fig-pointer-handles-success, bottom): The update in memory persists!

## Arrays

### Learning Outcomes

* Declare and initialize C arrays.
* Understand that C arrays should be treated as contiguous blocks of memory, not as pointers. Array names are synonymous with the location of the first element in the array.
* Translate array indexing into pointer arithmetic followed by a dereference operation.
* Decay arrays to pointers when used as formal parameters for function definitions or arguments to functions.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "Lecture 04.3 - C Intro: Pointers, Arrays, Strings: Arrays" <https://www.youtube.com/embed/hJNoW4hlZDg>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "Lecture 05.1 - C Memory Management: Dynamic Memory Allocation" <https://www.youtube.com/embed/J6mhHw7UTPM>

> From 9:36 onwards: Arrays are not pointers example

We continue our exploration of memory by studying C arrays. On the surface, C arrays seem fairly similar to what you might recognize from Java. In this section, we learn that arrays in C are **neither variables nor pointers**. When used in C statements, array names often behave like pointer variable names, for reasons we will describe shortly.

> **Tip:** An adage from K&R
> An array name is not a variable.

> **Tip:** An adage from us
> A C array is really just a big block of consecutive things in memory with certain properties.

To **declare** an array of two elements without initializing its values, we can use the below statement. This statement declares a block of memory large enough to hold two contiguous `int`s. It does not initialize values, so we can assume elements contain garbage:

```c
int arr_uninitialized[2];
```

To **initialize and declare** an array of two elements 795 and 635, in that order:

```c
int arr2[] = {795, 635};
```

or equivalently

```c
int arr2[2] = {795, 635};
```

**Square-bracket indexing** is one way to access elements of the array. Like many languages, C specifies zero-indexed arrays:

```c
arr2[0]; // 795
```

### Array indexing uses pointer arithmetic

Is there another way to access array elements? Yes, otherwise we would not have been so cryptic earlier.

Square-bracket indexing for C arrays is what we call "syntactic sugar"–meaning, it exists for human readability, but the C compiler will translate it to two operations: [pointer arithmetic](#sec-pointer-arithmetic) followed by **dereference**:

The expression `arr[i]` is **equivalent** to the expression `*(arr+i)`. The latter treats the array name `arr` as a pointer, increments it, then dereferences.

#### Example

Suppose that when compiled, code-array-indexing below produces the memory layout in fig-array-indexing. `q` is a pointer to a 32-bit unsigned integer, while `arr` is an array, i.e., a 24-byte contiguous block of 32-bit unsigned integers.

```c
#include <stdio.h>
#include <stdint.h>

int main () {
  uint32_t arr[] = {50, 60, 70}; // 32-bit unsigned array
  uint32_t *q = arr;

  printf("    *q: %d is %d\n", *q, q[0]);
  printf("*(q+1): %d is %d\n", *(q+1), q[1]);
  printf("*(q-1): %d is %d\n", *(q-1), q[-1]);
}
```

![Memory layout for pointer q and array arr, where arr contains 50, 60, and 70 in consecutive words at 0x100, 0x104, and 0x108. Pointer q stores 0x100, so q[0] and *q read 50, q[1] and *(q+1) read 60, and q[-1] refers to the preceding unknown word.](https://notes.cs61c.org/content/c-pointers-arrays-strings/images/array-indexing.png)

*Memory layout for code-array-indexing.*

Because square-indexing is syntactic sugar for pointer arithmetic and dereference:

* Line 7: The pointer `q` points to an unsigned 32-bit integer at address `0x100`, which is `50`. Print `    *q: 50 is 50`.
* Line 8: Incrementing `q` points to the **next** 32-bit unsigned integer. If `q` points to the unsigned 32-bit integer at address `0x100`, then incrementing `q` points to the *next 32-bit unsigned integer* at address `0x104`, which is `60`. Print `*(q+1): 60 is 60`.
* Line 9: Because square-bracket indexing is syntactic sugar, *negative indexing does not produce any error*. Instead, decrementing `q` points to the **previous** 32-bit unsigned integer at address `0xFC`, which is an unknown value. This line would likely print garbage, e.g., `*(q-1): 32490 is 32490`.

### Arrays are not pointers

From K&R:

> There is one difference between an array name [(such as `a`)] and a pointer [(such as `pa`)] that must be kept in mind. A pointer is a variable, so `pa=a` and `pa++` are legal. But an array name is not a variable; constructions like `a=pa` and `a++` are illegal.

Also from K&R:

> The name of an array is a synonym for the location of the
initial element.

Pointers and arrays therefore differ in how they behave with the address operator, `&`. Consider code-array-addressing:[^fstring]

[^fstring]: `%d`: signed decimal, `%x`: hex. [Wikipedia](https://en.wikipedia.org/wiki/Printf)

```c

int *p, *q, x;
int a[4];
p = &x;
q = a + 1;

*p = 1;
printf("*p:%d, p:%x, &p:%x\n", *p, p, &p);

*q = 2;
printf("*q:%d, q:%x, &q:%x\n", *q, q, &q);

*a = 3;
printf("*a:%d, a:%x, &a:%x\n", *a, a, &a);

```

With the memory layout in fig-array-addressing, the output is:

```
*p:1, p:108, &p:100
*q:2, q:110, &q:104
*a:3, a:10c, &a:10c
```

![Memory layout for pointers p and q, scalar x, and array a, showing addresses used in the printf examples. It illustrates that p and q are pointer variables with their own addresses, while a names a contiguous block whose first element is set to 3 at 0x10c and whose second element is set to 2 at 0x110.](https://notes.cs61c.org/content/c-pointers-arrays-strings/images/array-addressing.png)

*Memory layout for code-array-addressing.*

The address of the array `a` is the address of the array itself, i.e., the address of the large contiguous memory block of `int`s!

> **Note:** Show Explanation
>
> * We discuss multiple declaration in a [previous section](#foot-multiple-declarations).
>
> [^multiple-declarations]: You may notice that Line 8 declares two pointers by mashing the `*` next to `ptr1` and `ptr2`, respectively. We didn't discuss it, but a single-declaration `coord_t* ptr1;` is also valid. Most modern C programmers try to avoid declaring multiple variables on a single line where possible. But you'll see it often in legacy C applications. Read more on [Reddit](https://www.reddit.com/r/cpp/comments/vm8bwm/how_do_you_declare_pointer_variables/).
>
> * Line 3: The `int` pointer, `p`, is initialized to the address of the `int` variable `x` .
>   * Line 6: Take the value `p` points to; set it to 1.
>   * `*p` dereferences `p` and gets the value at address `0x108`, which is `1`.
>   * `p` is a pointer variable; `p`'s value is an address, which is `0x108`.
>   * `&p` is the address of the variable `p`, which is `0x100`.
> * Line 4: The `int` pointer `q` is initialized to the result of `a + 1`, which is **pointer arithmetic**! In the expression, the array name `a` is the address of the first element in `a`; incrementing by one yields the address of the _second_ element of `a`, at `0x110`.
>   * Line 9: Take the value `q` points to; set it to 2.
>   * `*q` dereferences `q` and gets the value at address `0x110`, which is `2`.
>   * `q` is a pointer variable; `q`'s value is an address, which is `0x110`.
>   * `&q` is the address of the variable `q`, which is `0x104`.
> * Line 2: The array `a` is a memory block of 4 `int`s. The array starts at address `0x10c`, which is also the address of its first element.
>   * Line 12: The array name `a` is the address of the first element in `a`; the statement `*a = 3;` gets this value and sets it to 3.
>   * `*a` is **pointer arithmetic followed by a dereference**. The array name `a` is the address of the first element in `a`; dereferencing gets the element itself, which is `3`.
>   * `a` is the address of the first element in `a` by definition, which is `0x10c`.
>   * `&a` **gets the address of the array `a`**, which is `0x10c`.[^address-of-sizeof]
>
>   [^address-of-sizeof]: We thought long and hard about how to explain `&a` and `sizeof(a)` (it involved sitting in a dark room with loud music). Both operations likely boil down to reasonable C design. After all, there must be _some_ way to refer to the address and the size of an array. Instead of erroring, these two expressions are likely the only exception to treating array names as synonymous with the address of the first element. If you, the reader, have a better explanation, we'd love to use it. Submit a pull request!

### Array names "decay" with functions

When used with functions, arrays **decay** to pointers in two ways. We use code-decay below as an example.

```c
int bar(int arr[], size_t nelems){
   … arr[…] … 
}
int main(void) {
    int a[5], b[10];
    … 
    bar(a, 5);
    …
}
```

**1. When used as formal parameters for function definitions.** On Line 2 of code-decay, the definition `int arr[]` is syntactic sugar for the definition `int *arr`. We recommend using the latter where possible to avoid confusion.

**2. When passed in as arguments to function calls**. On Line 7 of code-decay, the argument `a` is an array but decays to a pointer when the function is called. This decay effectively passes in the address of `a` as the first argument of `bar`.

> **Note:** Always pass in array lengths
>
> Called functions will never know the bounds of arrays passed in as arguments. In fact, they won't even know that their pointer parameters are decayed arrays.
> A pointer itself is not enough to deduce the length of the array, so if you need to keep track of the length of an array, you must use another variable or parameter (see Line 1 of code-decay).

### `sizeof` with arrays

We've discussed `sizeof` many times. For arrays, the compile-time operator will evaluate to the size of the array, in bytes.[^address-of-sizeof] This observation informs the behavior of code-array-sizeof:

```c
void mystery(short arr[], int len) {
    printf("%d ", len);
    printf("%d\n", sizeof(arr));
}

int main() {
    short nums[] = {1, 2, 3, 99, 100};
    printf("%d ", sizeof(nums));
    mystery(nums, sizeof(nums)/sizeof(short));
    return 0;
}
```

> **Tip:** "Quick" check
> Assume a 64-bit architecture where `short`s are 16 bits. When code-array-sizeof is run, what gets printed? 

> **Note:** Show Answer
>
> Print output: `10 5 8`
>
> * In Line 10, `sizeof(nums)` is in array’s declared scope. Evaluate to the total array size of five `short`s, i.e., 10.
> * In Line 4, the value `len` is the result of evaluating `sizeof(nums)/sizeof(short)` in `main`, i.e., 10/2 = 5.
> * In Line 8, `arr` is a function parameter. The formal declaration `short arr[]` is syntactic sugar for `short *arr`, so `arr` is a *pointer*. The size of a pointer is 64 bits, so `sizeof(arr)` is 8.
>

In practice, C programmers will commonly use `sizeof(nums)/sizeof(short)` to count the **number of elements** in the array `nums`. Note that `nums` must be declared in the same scope, otherwise it decays to a pointer.

### Arrays are primitive! Reminders

Hopefully this section has convinced you that arrays are relatively primitive constructs:

* Array declarations set aside contiguous blocks in memory.
* Array names are synonymous with the location of the first element in the array.
* Arrays decay to pointers when used as function parameters or function arguments.

We close with a few final reminders of how this primitive nature begets responsible C practices.

> **Note:** Reminder 1
> Keep array sizes in constants where possible.
>
> Instead of code that manages multiple copies of integer constants,
>

```c
int i, arr[10];
for(i = 0; i < 10; i++) { ... }
```

>
> choose to declare a "single source of truth":
>

```c
const int ARRAY_SIZE = 10;
int i, a[ARRAY_SIZE];
for(i = 0; i < ARRAY_SIZE; i++) { ... }
```

> **Note:** Reminder 2
> Array bounds are not checked during element access.
>
> Element accessing is just pointer arithmetic with a dereference, so it is very easy to accidentally access off the end of an array. Can you find the subtle bug in this code?
>

```c
const int N = 100;
int foo[N];
int i;
...
for(i = 0; i <= N; ++i) {
   foo[i] = 0;
}
```

>
> Improper access off the end of an array is referred to as **buffer overflow**[^buffer-overflow]. This very common bug can corrupt other parts of the program, including internal C data. Buffer overflow exploits are security vulnerabilities that can crash programs.
>
> [^buffer-overflow]: Take Computer Security to learn more! [Wikipedia](https://en.wikipedia.org/wiki/Buffer_overflow)

> **Note:** Reminder 3
> Choose formal parameter definitions wisely.
>
> `char *str` and `char str[]` are equivalent _when used as formal parameters in a function definition._ You will see both in practice. K&R suggests using the former where possible because it says more explicitly that the variable is a pointer.

> **Warning:** Reminder 4
>
> Always pass in array lengths. See sec-array-decay.

## C Strings

### Learning Outcomes

* Differentiate between an array of characters and a C string.
* Know how to use standard C library functions in `string.h`.

No video.

### C Strings vs. `char` arrays

A **C string** (i.e., "string") is just an array of characters, followed by a **null terminator**. A **null terminator** is the byte of all 0's, i.e., the `'\0'` character. The ASCII value of the null terminator is `0`. 

The null terminator lets us determine the length of a C string from just a pointer to the beginning of the string.

When you make a character array, you should terminate the array with a null terminator. For example, the code

```c
char my_str[] = {'e', 'x', 'a', 'm', 'p', 'l', 'e', '\0'};
```

declares an 8-byte `char` array on the stack, then initializes the array with the 8 specified `char`s. Read about the stack in [another section](#sec-stack).

If you are using double quotes (`"`) to create a string, the null terminator is implicitly added, so you should not add it yourself. For example the code

```c
char *my_str = "example";
```

declares a pointer to the 8-byte string literal (which includes the null terminator). 

> **Tip**: Quick check
>
> In the code below, is `arr` a C string?
>

```c
char arr[] = {'h', 'e', 'l', 'l', 'o'};
```

> **Note:** Show Answer
>
> No. While `arr` is a `char` array, it does not end in a null terminator and by definition is not a C string.

> **Note:** Allocate enough memory for null-terminators
>
> When allocating memory for a string, there must be enough memory to store the characters within the string and the null terminator. Otherwise, you might run into undefined behavior. However, the array could be larger than the string it stores.
>

### `<string.h>`

C strings have functions in the C standard library, imported via the header `<string.h>`. See [Wikibooks](https://en.wikibooks.org/wiki/C_Programming/String_manipulation#The_%3Cstring.h%3E_standard_header) for descriptions of commonly used `<string.h>` functions. Here are the two that you may encounter in this course:

* `strlen`: computes the length of a string by counting the number of characters before a null terminator
* `strcpy`: copies a string from one memory location to another, one character at a time until it reaches a null terminator (the null terminator is copied as well).

To read about any standard string function, we recommend the manual pages ("man pages"). You can type the following into a terminal:

```
man strlen
```

Consider the following code, which is a reasonable implementation of `strlen`[^strlen-practical]. The `strlen` function is the standard C library function that computes the length of a string, minus the null terminator.

[^strlen-practical]: See [glibc](https://github.com/lattera/glibc/blob/master/string/strlen.c) for a more practical, efficient implementation of `strlen`.

```c

int strlen(char s[]) {
    size_t n = 0; 
    while (*(s++) != 0) { n++; } 
    return n;
}
```

> **Note:** Explanation
>
> * Line 1: Array syntax in parameters are syntactic sugar for pointers; here, it is equivalent to `char *s`, declaring `s` as a pointer to a `char`. Here, we further assume that `s` points to a C string, but there is no way of explicitly describing this constraint via type declaration.
> * Line 2: Declare a local unsigned integer `n` that is large enough to hold any count of bytes in memory (this is the `size_t` typedef)
> * Line 3: Lots going on in this while loop.
>   * Body: Increment `n` by one.
>   * Condition:
>     * Increment the value of `s` by one. Before doing that, dereference `s` to get the current character.[^post-increment] The value of the expression is the current character.
>     * Evaluate to `true` if the current character is not the null character (`'\0'` has binary value `0`).
>
> [^post-increment]: `*(s++)` uses **post-**increment: first dereference `s` to read the current character, then increment `s` by one. C also supports the **pre-**increment (and -decrement) operator `(++s)` (and `(--s)`), which evaluates to the value after the operation completes. The differences are out of scope for this course.

### String literals

Strings created with the following syntax are read only, or **immutable**. After this **string literal** is created, a C program can dereference `my_immutable_str` and read its data, but it cannot alter the value of the string during execution.

```c
char *my_immutable_str = "Hello";
```

By contrast, the below declaration creates a string that _is_ mutable:

```c
char my_str[] = "hello";
```

> **Note:** Explanation
>
> Why is the first string immutable while the second string is mutable? The answer is [memory layout](#sec-mem-layout). The first string is stored in the read-only data segment[^rodata] of memory, while the second string is stored on the stack.
>

[^rodata]: String literals are located in a read-only data segment, which we don't discuss in this class. Read more in the footnotes when we discuss [memory layout](#sec-mem-layout).

## Summary

### And in Conclusion$\dots$

* C pointers and arrays are **pretty much the same**[^huge-caveat], except with function calls.
* C knows how to **increment pointers**.
* C is an efficient language, but with **little protection**:
  * Array bounds **not checked**
  * Variables **not automatically initialized**
* Use handles to change pointers.
* Strings are arrays of characters with a null terminator. The length is the # of characters, but memory needs 1 more for \0
* **Beware**: The cost of efficiency is more overhead for the programmer. "C gives you a lot of extra rope, don’t hang yourself with it!"

[^huge-caveat]: The biggest difference between arrays and pointers comes down to where they are located in memory; this difference leads to the many details you saw in this chapter. See the [next chapter](#sec-mem-layout) for an overarching framework of memory layout that will help you understand the distinction.

### Textbook Reading

K&R: Chapters 5-6

### Additional References

* Professor Emeritus Brian Harvey's [notes on C](https://inst.eecs.berkeley.edu/~cs61c/resources/HarveyNotesC1-3.pdf)

### Exercises

Check your knowledge!

#### Conceptual Review

**Official exercise (think it through yourself first, then expand the solution to compare)**

1. **True/False**: The correct way of declaring a character array is `char[] array`.

<details>
<summary>Solution (official)</summary>


**False.** The correct way is `char array[]`.



<!--See: [Lecture 4 Slide 20](https://docs.google.com/presentation/d/1qSZZ1_rcPgtix08uJtxgkueccjWzwiCRrr4fhsGueJw/edit?slide=id.g32c0b5df322_0_692#slide=id.g32c0b5df322_0_692)-->

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

2. **True/False**: C is a pass-by-value language.

<details>
<summary>Solution (official)</summary>


**True.** If you want to pass a reference to anything, you should use a pointer.



<!--See: [Lecture 4 Slide 5](https://docs.google.com/presentation/d/1qSZZ1_rcPgtix08uJtxgkueccjWzwiCRrr4fhsGueJw/edit?slide=id.g32af6a99fd0_0_10#slide=id.g32af6a99fd0_0_10)-->

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

3. What is a pointer? What does it have in common with an array variable?

<details>
<summary>Official Solution</summary>


As we like to say, "everything is just bits." A pointer is just a sequence of bits, interpreted as a memory address. An array acts like a pointer to the first element in the allocated memory for that array. However, an array name is not a variable; that is, `&arr` is `arr`, whereas `&ptr` is not `ptr` unless some magic happens (what does that mean?).



<!--See: [Lecture 4 Slide 5](https://docs.google.com/presentation/d/1qSZZ1_rcPgtix08uJtxgkueccjWzwiCRrr4fhsGueJw/edit?slide=id.g32af6a99fd0_0_10#slide=id.g32af6a99fd0_0_10)-->

</details>

**Official Practice (think it through yourself first, then expand the solution to compare)**

4. If you try to dereference a variable that is not a pointer, what will happen? What about when you free one?

<details>
<summary>Official Solution</summary>


It will treat that variable's underlying bits as if they were a pointer and attempt to access the data there. C will allow you to do almost anything you want, though if you attempt to access an "illegal" memory address, it will segfault for reasons we will learn later in the course. It's why C is not considered "memory safe": you can shoot yourself in the foot if you're not careful. If you free a variable that either has been freed before or was not malloced/calloced/realloced, bad things happen. The behavior is undefined and terminates execution, resulting in an "invalid free" error.



<!--See: [Lecture 4 Slide 18](https://docs.google.com/presentation/d/1qSZZ1_rcPgtix08uJtxgkueccjWzwiCRrr4fhsGueJw/edit?slide=id.g32a3dfb97c2_1_32#slide=id.g32a3dfb97c2_1_32)-->

</details>