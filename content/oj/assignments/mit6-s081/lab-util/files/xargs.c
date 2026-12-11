/*
 * HIANA lab-util 第 4 题：xargs（6.S081 Lab util 的 xargs 官方题改编）。
 *
 * 输入：第一行是要执行的命令（可带参数，空格分隔）；
 *       接下来每一行都会作为命令的额外参数，把命令执行一次。
 * 输出：各次执行的命令自己打印的东西，按执行顺序。
 *
 * 例如输入：
 *
 *   echo hello
 *   one
 *   two three
 *
 * 输出：
 *
 *   hello one
 *   hello two three
 *
 * 官方要求的实现方式：
 *   - 逐行读标准输入（读到 \n 或 EOF），把该行拆成参数追加到命令行后面；
 *   - fork + exec 执行；等子进程结束再处理下一行；
 *   - 空行跳过；命令不存在时子进程 exec 失败，打印一行错误再继续（不崩溃）。
 */
#include <stdio.h>

int main(void) {
  /* TODO: 读命令与每行参数；fork+execvp+wait */
  return 0;
}
