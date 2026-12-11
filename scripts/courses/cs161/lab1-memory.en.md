# 实验 1：内存安全编程（C 语言）

> This page is the in-site lab description by the HINA Association. Full problem details, judging, and hints live in the assignment workspace; this page only explains how it fits the course.

## Which Step It Drills

教材第 3 章的核心教训：C 标准库的字符串函数和整数运算不替你检查边界。三个练习——安全复制（strlcpy 语义）、安全拼接（strlcat 语义）、防溢出的加法与乘法——练的就是「带边界思考」。

## Judging

ctest 判题：你的 `.c` 文件和只读的官方风格测试文件一起用 gcc 编译运行；测试里的断言与缓冲区后面的 canary 字节会抓住任何越界写，全部通过才 AC。

## Suggested Order

1. Read the corresponding textbook chapters first (第 2 章 x86 汇编与调用栈、第 3 章内存安全漏洞);
2. Finish the problems in the workspace (three-level hints each; explanations unlock after passing);
3. Carry the discipline back into your own C / Python projects: **check bounds before touching pointers; check overflow before doing arithmetic**.
