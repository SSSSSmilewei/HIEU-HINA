> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv2.3. Testing

You have already written a compiler that is simple in functionality but has begun to take shape—congratulations! In the following chapters, we will further add new features to this compiler until it can handle all programs that conform to the SysY language specification. But before that, you should complete the testing work for the compiler.

## Local Testing

Assuming you have completed the [Docker configuration](https://pku-minic.github.io/online-doc/#/lv0-env-config/docker), you can run:

```
docker run -it --rm -v 项目目录:/root/compiler maxxing/compiler-dev \
  autotest -riscv -s lv1 /root/compiler
```

You need to replace `<project-dir>` with the path to your compiler project on the host machine. Also, before running the tests, you need to ensure that your compiler (assume its name is `compiler`) can handle the following command-line arguments:

```
compiler -riscv 输入文件 -o 输出文件
```

Here, `-riscv` indicates that your compiler should output a RISC-V assembly file, `<input-file>` represents the path of the input SysY source file, and `<output-file>` represents the output file path for the RISC-V assembly. Your compiler should parse `<input-file>` and output the generated RISC-V assembly to `<output-file>`.

> **Note:** To be compatible with both Koopa IR and RISC-V tests, your compiler should be able to determine, based on the value of the command-line argument, which kind of test is currently being executed, and then decide whether only IR generation is needed, or target code generation is also needed, and output Koopa IR or RISC-V assembly to the output file.

For detailed instructions on how to use the lab environment/test scripts, please refer to [Lab Environment Usage Instructions](https://pku-minic.github.io/online-doc/#/misc-app-ref/environment).

## Online Judge

PKU's internal OJ is restricted to enrolled students; for self-study on this site, run the `autotest` command above in the local Docker environment and complete the matching on-site OJ assignments and final quiz.

For detailed instructions on how to use the online judge system, please refer to [Online Judge Usage Instructions](https://pku-minic.github.io/online-doc/#/misc-app-ref/oj).
