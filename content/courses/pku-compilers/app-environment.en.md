> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lab Environment Instructions

## Configuring the Lab Environment

See [Lv0.1 Configure Docker](https://pku-minic.github.io/online-doc/#/lv0-env-config/docker).

## Entering the Lab Environment Command Line

You can run the following command to enter the command line of the lab environment:

```
docker run -it --rm maxxing/compiler-dev bash
```

If you want to mount your compiler project directory into the container (in most cases you need to do this), you can run:

```
docker run -it --rm -v 项目目录:/root/compiler maxxing/compiler-dev bash
```

At this point, your local project directory will appear in the `/root/compiler` directory of the container.

If you want to use a debugger in the container (for example, `lldb` inside the container) to debug your program, you should:

```
docker run -it --rm -v 项目目录:/root/compiler \
  --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
  maxxing/compiler-dev bash
```

## Prepare your compiler

To ensure that the tests run properly, your compiler must meet the following requirements:

### Project Requirements

You can use C/C++/Rust to implement your compiler. Also, to make it convenient for the test program to compile your compiler project during testing, one of the following three types of files must exist in the project root directory:

* **`Makefile` or `makefile` file:**
  * Compilation command line: `make BUILD_DIR="<build-dir>" LIB_DIR="<libkoopa-dir>" INC_DIR="<libkoopa-include-dir>" -C "<project-dir>"`.
  * Requirements: Your `Makefile` must, based on the value of the `BUILD_DIR` parameter, output the generated executable file into that directory and name it `compiler`. If your compiler depends on `libkoopa`, you can use the `LIB_DIR` and `INC_DIR` parameters when linking to obtain the directory containing `libkoopa` and its header files.
* **`CMakeLists.txt` file:**
  * Generate compilation script: `cmake -S "<project-dir>" -B "<build-dir>" -DLIB_DIR="<libkoopa-dir>" -DINC_DIR="<libkoopa-include-dir>"`.
  * Compilation command line: `cmake --build "<build-dir>"`.
  * Requirements: Your `CMakeLists.txt` must output the executable file directly to the root directory of the specified `build` directory, and name it `compiler`. If your compiler depends on `libkoopa`, you can use the `LIB_DIR` and `INC_DIR` parameters when linking to obtain the directory containing `libkoopa` and its header files.
* **`Cargo.toml` file:**
  * Compilation command line: `cargo build --manifest-path "<path-to-Cargo.toml>" --release`.
  * Requirements: You do not need to worry about anything else.

### Input Format

The compiler must be able to read command-line arguments in the following format (**assuming** your compiler is named `compiler`):

```
compiler 阶段 输入文件 -o 输出文件
```

where `<input-file>` is the path of the SysY file, `<output-file>` is the compiler's output file path, and the `<stage>` option can be:

* `-koopa`: Functional test for the SysY to Koopa IR stage; in this case, your compiler must output the compiled Koopa IR of the input SysY program to the output file.
* `-riscv`: Functional test for the SysY to RISC-V stage; in this case, your compiler must output the compiled RISC-V assembly of the input SysY program to the output file.
* `-perf`: Performance test; in this case, your compiler must output the compiled RISC-V assembly of the input SysY program to the output file.

For example, if you want to use your compiler `compiler` to compile the SysY program in file `hello.c` into Koopa IR and save it to file `hello.koopa`, you should execute:

```
./compiler -koopa hello.c -o hello.koopa
```

The other options are similar, so no further examples are given here.

## Tools in the Lab Environment

The following tools have already been configured in the lab environment:

* **Required tools:** `git`, `flex`, `bison`, `python3`.
* **Build tools:** `make`, `cmake`.
* **Runtime tools:** `qemu-user-static`.
* **Compiler toolchain:** Rust toolchain, LLVM toolchain.
* **Koopa IR-related tools:** `libkoopa` (Koopa's C/C++ library), `koopac` (Koopa IR to LLVM IR converter).
* **Test scripts:** `autotest`.

Examples:

Use your compiler to generate Koopa IR, and run the generated Koopa IR:

```
./compiler -koopa hello.c -o hello.koopa
koopac hello.koopa | llc --filetype=obj -o hello.o
clang hello.o -L$CDE_LIBRARY_PATH/native -lsysy -o hello
./hello
```

Use your compiler to generate RISC-V assembly code, assemble it into a binary, and run the generated binary:

```
./compiler -riscv hello.c -o hello.S
clang hello.S -c -o hello.o -target riscv32-unknown-linux-elf -march=rv32im -mabi=ilp32
ld.lld hello.o -L$CDE_LIBRARY_PATH/riscv32 -lsysy -o hello
qemu-riscv32-static hello
```

If you need to view the return value of a program in the lab environment, you can execute the following in the command line immediately after running the program:

```
echo $?
```

For example:

```
qemu-riscv32-static hello; echo $?
```

It should be noted that the return value type of the program's `main` function is `int`, i.e., it supports returning a 32-bit return value. But you may find that the return value you see using `echo $?` is always within the range $[0, 255]$. This is because the Docker lab environment actually runs the Linux operating system. When a Linux program exits, it uses the `exit` system call to pass the return value, but the party receiving the return value may use system calls such as `wait`, `waitpid` to process the return value; at this time, only the lower 8 bits of the return value are retained.

## Test your compiler

The lab environment includes an automatic test script named `autotest`. After entering the command line, you can execute the following command to automatically compile and test the compiler in the project directory:

```
autotest 阶段 编译器项目目录
```

Here, the `<stage>` option has the same meaning as the `<stage>` option in the compiler command line.

For example, your compiler project (you only need to keep the project itself; there is no need to compile it in advance) is located at `/root/compiler`, and you want to test the correctness of the Koopa IR output by your compiler; you can run:

```
autotest -koopa /root/compiler
```

The automated test script also supports some other options, such as specifying which test cases to use to test the compiler. See the [README](https://github.com/pku-minic/compiler-dev/blob/master/autotest/README.md) of the automated test script, or the output of the `autotest --help` command for details.

In addition, if you are only testing your own compiler, you do not need to enter the container's command line; you can execute directly on the host machine:

```
docker run -it --rm -v 项目目录:/root/compiler maxxing/compiler-dev \
  autotest 阶段 /root/compiler
```

When MaxXing was developing this environment, the commonly used testing method was:

```bash
# 先进入 Docker 容器
docker run -it --rm -v 项目目录:/root/compiler maxxing/compiler-dev bash
# 在容器中运行 autotest, 但指定工作目录 (-w 选项)
# 同时, 使用 tee 命令将输出保存到文件
autotest -w wd compiler 2>&1 | tee compiler/out.txt
# 测试完毕后, 不要退出容器, 回到宿主机修复 bug
# 因为编译器目录已经被挂到了容器里, 所以你能在宿主机看到刚刚生成的 out.txt
# 同时你在宿主机对代码做出的更改也能反映到容器内
# ...
# 修改完成后, 回到容器运行同样的 autotest 命令
# 因为我们指定了工作目录, autotest 会在上次编译的基础上增量编译你的编译器
# 这样能节省很多时间
autotest -w wd compiler 2>&1 | tee compiler/out.txt
```

## Debugging Your Compiler

When testing the compiler, `autotest` may report some errors, such as "WRONG ANSWER", "CASE ASSEMBLE ERROR", and so on. The reason these errors occur is usually that your compiler has a problem in its implementation.

First, you need to know that, in the process of testing your compiler, `autotest` actually performs the following operations:

1. Use the C/C++/Rust toolchain to compile your compiler.
2. Use your compiler to compile test cases.
3. Assemble and link the test case output produced by your compiler into an executable file.
4. Execute this executable, collect the execution results (the program's `stdout` and return value), and compare them with the expected results.
5. Output the test results.

Based on the above process, `autotest` may report the following error:

* **Output C/C++/Rust compilation error messages:** The test script failed to successfully compile your compiler.
* **CASE COMPILE ERROR:** When the test script invokes your compiler to compile a test case, it detects that an error occurred in your compiler (the compiler's return value is not 0), for example, your compiler crashed.
* **CASE COMPILE TIME EXCEEDED:** When the test script invokes your compiler to compile a test case, it finds that your compiler runs for too long (more than 5 minutes).
* **OUTPUT NOT FOUND:** The test script invoked your compiler to compile a test case, but found that your compiler did not output the compilation result to the file specified on the command line.
* **CASE ASSEMBLE ERROR:** During the process of assembling the test case produced by your compiler into an executable file, the test script encountered an error, usually because your compiler output incorrect Koopa IR/RISC-V assembly.
* **CASE ASSEMBLE TIME EXCEEDED:** During the process of assembling the test case produced by your compiler into an executable file, the test script finds that this process takes too long (more than 1 minute), usually because your compiler output a huge file.
* **TIME LIMIT EXCEEDED:** When the test script runs the test case produced by your compiler, it detects that the running time is too long (more than 2 minutes), usually because an infinite loop appears in the program generated by your compiler.
* **WRONG ANSWER:** The test script ran the test case produced by your compiler, but detected that the running result does not match the expected result.

You can debug your compiler in a targeted manner based on the type of error.

As an additional note, the test cases used by `autotest` when testing your compiler are located in the `/opt/bin/testcases` directory in the `compiler-dev` image. During debugging, you can use your compiler to compile the test cases therein to further locate the cause of the problem. The test cases usually contain the following three types of files:

* **`.c` file:** The test case itself.
* **`.out` file with the same name:** The reference output of the test case. If the file has only one line, it corresponds to the program's expected return value; if the file has multiple lines, the last line is the program's expected return value, and the preceding content is the program's expected standard output.
* **`.in` file with the same name:** The standard input of the test case. If the test case program calls library functions that read standard input, such as `getint`, `getch`, etc., the program's standard input will be specified by this file. If the test case program does not read standard input, the `.in` file may be omitted.

In addition, the local test cases built into the `compiler-dev` image can be found [on GitHub](https://github.com/pku-minic/compiler-dev-test-cases).

## Debugging RISC-V Programs

A compiler is indeed a magical and complex thing: it is itself a program, and at the same time, it takes the input of one program and outputs another program. This makes debugging a compiler project a very complex matter: you not only need to debug the compiler itself, **but may also need to debug the program generated by the compiler**—because if something goes wrong with your compiler, it will very likely generate an incorrect program.

Then, predictably, you will be in a frantic rush. Of course, this is not pleasant.

In `compiler-dev`, you can use a debugger to debug the RISC-V program generated by the compiler. To be precise, you debug the executable file generated after the RISC-V assembly produced by the compiler is processed by the assembler and linker, and then the process that results from running it with `qemu-riscv32-static`.

Before that, you need to start a ` compiler-dev` container as follows:

```
docker run -it --rm -v 项目目录:/root/compiler \
  --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
  maxxing/compiler-dev bash
```

Then install `gdb-multiarch` inside the container—for debugging a RISC-V program running in QEMU, `lldb` is not very convenient:

```
apt install gdb-multiarch
```

> **Note:** Considering that you have installed additional software in this container, you can remove the `--rm` option when starting the container, in case you accidentally exit the container and all changes in the container are lost.

After that, you need to use your compiler to generate RISC-V assembly, and then, using the method mentioned earlier, use `clang` and `ld.lld` to generate a RISC-V ELF executable. After that, run this program as follows (assuming the generated RISC-V program is called `hello`):

```
qemu-riscv32-static -g 1234 hello &
```

The `-g 1234` option tells QEMU to enable debug mode and open a remote debugging service (gdbstub) on the local port `1234`, making it convenient for a debugger to connect. The `&` at the end of the command tells the Shell to run this command in the background; otherwise, this command will occupy the Shell's input in the foreground, preventing you from performing subsequent operations.

Next, you can start GDB, load the RISC-V program, and then connect to QEMU for debugging:

```
gdb-multiarch hello
```

Execute in the GDB shell (the preceding `(gdb)` is the prompt; do not execute it as a command):

```
(gdb) target remote :1234
```

This command tells GDB to connect to the `1234` port opened by QEMU for debugging. After that, all operations are exactly the same as local debugging. For example, you can:

```
(gdb) layout asm    # 打开反汇编窗口
(gdb) focus cmd     # 将焦点切换到 GDB 命令行
(gdb) b main        # 在 hello 的 main 函数处添加断点
(gdb) c             # 继续执行, 或者
(gdb) si            # 单步执行指令
```

GDB will stop at the entry of the `main` function, and you can see that the disassembly window is displaying the assembly code of the `main` function in the `hello` program.

During debugging, if the program exits, or you operate GDB to actively kill the program, `qemu-riscv32-static` will also exit accordingly. At this point, you can no longer execute `r` or any other command in the debugger to restart the program and perform a second round of debugging. Unless you exit the debugger, return to the shell, and execute the previous QEMU command again.

This seems quite troublesome. You might lament: why does Docker open only one terminal window for you? If it could start multiple terminals, you could run QEMU in one terminal and debug in another. It is great that you have realized this problem! Installing programs such as `screen` and `tmux` in the container might solve this problem, or you can use the `docker exec -it <container-id> bash` command to start another shell in the container. You can STFW for the specific solution yourself; we will not elaborate here.

## Using Other Test Cases

`autotest` supports specifying the directory where the test cases are located:

```
autotest -t 测试用例目录 编译器项目目录
```

If you are not satisfied with the test cases included in the lab environment, you can write some test cases yourself to test your compiler. Of course, you can use some ready-made third-party test cases:

* [**compiler2021**](https://gitlab.eduxiji.net/csc1/nscscc/compiler2021/-/tree/main/%E5%85%AC%E5%BC%80%E7%94%A8%E4%BE%8B%E4%B8%8E%E8%BF%90%E8%A1%8C%E6%97%B6%E5%BA%93): Official test cases for the Compiler System Design Competition.
* [**minic-test-cases-2021s**](https://github.com/pku-minic/minic-test-cases-2021s): Test cases used in the Spring 2021 semester of the PKU Compilers Practice course.
* [**minic-test-cases-2021f**](https://github.com/pku-minic/minic-test-cases-2021f): Test cases used in the Fall 2021 semester of the PKU Compilers Practice course.
* [**segviol/indigo**](https://github.com/segviol/indigo/tree/develop/test_codes/upload): Internal test cases of the indigo compiler developed by the Beihang University team participating in the first Compiler System Design Competition in 2020.
* [**TrivialCompiler/TrivialCompiler**](https://github.com/TrivialCompiler/TrivialCompiler/tree/master/custom_test): Internal test cases of the TrivialCompiler compiler developed by the Tsinghua University team participating in the first Compiler System Design Competition in 2020.
* [**ustb-owl/lava-test**](https://github.com/ustb-owl/lava-test): Internal test cases of the Lava compiler developed by the USTB team participating in the second Compiler System Design Competition in 2021.
* [**jokerwyt/sysy-testsuit-collection**](https://github.com/jokerwyt/sysy-testsuit-collection): 467 test cases collected by students enrolled in the Spring 2024 Peking University Compiler Principles course.

**Warning:**

* The newline character in the output files (`.out`) of the test cases must be LF, but Git on Windows may automatically convert all newline characters to CRLF. If you are using Windows, before cloning the above repositories, make sure you have disabled Git's automatic newline conversion (`git config --global core.autocrlf false`).
* The above test cases may contain situations that do not conform to the semantic definition of the SysY language used in the compiler practice, for example, integer literals outside the range of $[0, 2^{31} - 1]$ may appear; you can ignore these test cases.
