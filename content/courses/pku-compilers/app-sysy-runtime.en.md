> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# SysY Runtime Library

> **Note:** The official SysY runtime library specification is available [here](https://gitlab.eduxiji.net/csc1/nscscc/compiler2021/-/blob/main/SysY%E8%BF%90%E8%A1%8C%E6%97%B6%E5%BA%93.pdf).
<br><br>
The SysY runtime library used in the compiler practice course differs slightly from the official definition: the `getch` in the practice course defines the behavior when encountering `EOF`, and the timing function definitions are simpler than the official definitions.

The SysY runtime library provides a series of I/O functions, timing functions, etc., for expressing input/output, timing, and other functional requirements in SysY programs. Since SysY does not have the syntax for `include` and function declarations, these library functions can be used in SysY functions without being declared in the SysY program.

## Related Implementations

You can obtain the relevant implementation of the SysY runtime library [on GitHub](https://github.com/pku-minic/sysy-runtime-lib/); for details, see the repository's [README](https://github.com/pku-minic/sysy-runtime-lib/blob/master/README.md).

## I/O Functions

The SysY runtime library provides a series of I/O functions, supporting input and output of integers, characters, and a sequence of integers.

Functions not listed below will not appear in any SysY test cases.

### getint

**Function declaration**: `int getint()`

**Description**: Read an integer from standard input and return the corresponding integer value. If no integer can be read (for example, `EOF` is encountered), the return value is undefined.

**Example**:

```c
int n;
n = getint();
```

### getch

**Function declaration**: `int getch()`

**Description**: Read a character from standard input and return the ASCII code value corresponding to the character. If `EOF` is read, return `-1`.

**Example**:

```c
int n;
n = getch();
```

### getarray

**Function declaration**: `int getarray(int[])`

**Description**: Read a sequence of integers from standard input, where the first integer represents the number of integers that follow, and this value is returned via the return value; the subsequent integers are returned via the passed-in array parameter.

> **Note:** The `getarray` function only obtains the starting address of the passed-in array, and does not check whether the array provided by the caller has enough space to hold the input sequence of integers.

**Example**:

```c
int a[10][10];
int n;
n = getarray(a[0]);
```

### putint

**Function declaration**: `void putint(int)`

**Description**: Output the value of an integer.

**Example**:

```c
int n = 10;
putint(n);
putint(10);
putint(n);
```

will output: `101010`.

### putch

**Function declaration**: `void putch(int)`

**Description**: Use the value of the integer argument as an ASCII code, and output the character corresponding to that ASCII code.

> **Note:** The passed-in integer argument should be in the range 0 to 255; `putch` does not check the validity of the argument.

**Example**:

```c
int n = 10;
putch(n);
```

Outputs a newline character.

### putarray

**Function declaration**: `void putarray(int, int[])`

**Description**: The first argument specifies the number of integers to output (assume it is `N`), and the array pointed to by the second argument contains N integers. When outputting, `putarray` inserts spaces between the integers.

> **Note:** The `putarray` function does not check the validity of parameters.

**Example**:

```c
int n = 2;
int a[2] = {2, 3};
putarray(n, a);
```

will output: `2: 2 3`.

## Timing Functions

The SysY runtime library provides `starttime` and `stoptime` “functions”, used to measure the running time of a piece of code in SysY. In a SysY program, multiple pairs of `starttime`, `stoptime` calls can be inserted to obtain the execution duration of the code between each pair of calls, and after the SysY program finishes executing, obtain the cumulative execution duration of these timings.

You need to note:

1. `starttime` and `stoptime` only appear in the **performance test cases** provided by the course.

2. `starttime`, `stoptime` do not support the form of nested calls, that is, the following is not supported:

    ```c
    starttime();
    ...
    starttime();
    ...
    stoptime();
    ...
    stoptime();
    ```

    such a call execution sequence.

The access interfaces of the provided timing functions are described below.

### starttime

**Function declaration**: `void starttime()`.

**Description**: Starts the timer. This function should be used together with `stoptime()`.

### stoptime

**Function declaration**: `void stoptime()`.

**Description**: Stops the timer. This function should be used together with `starttime()`.

At the end of the program, the time spent by each timer will be output in aggregate, and the cumulative value of all timers will be calculated. The format is `Timer#<id>: H-M-S-us`.

**Example**:

```c
void foo(int n) {
  starttime();
  int i = 0;
  while (i < n) {
    // do something...
    i = i + 1;
  }
  stoptime();
}

int main() {
  starttime();
  int i = 0;
  while (i < 3) {
    // do something...
    i = i + 1;
  }
  stoptime();
  foo(2);
  return 0;
}
```

Output (for example only):

```
Timer#001: 0H-0M-3S-3860us
Timer#002: 0H-0M-2S-2660us
TOTAL: 0H-0M-5S-6520us
```
