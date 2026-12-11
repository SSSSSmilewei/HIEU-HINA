/*
 * HIANA 迷你 Shell：mysh（站内判题版骨架）。
 *
 * 程序从标准输入逐行读命令并执行（判题就是把固定脚本喂给标准输入、比对标准输出）。
 * 要支持的语法（比官方 tsh 简单，进程/信号/管道的核心都在）：
 *
 *   外部命令     cmd arg1 arg2        fork + execvp，前台等待
 *   后台命令     cmd arg &            立即打印 "[N] started"（N 从 1 递增，不复用），
 *                                     不等待；子进程退出时打印 "[N] exited status S"
 *   管道         cmd1 | cmd2          两个子进程 + pipe + dup2，都算前台（等两个）
 *   重定向       cmd > file           子进程里打开文件并 dup2 到标准输出
 *   内置命令     cd DIR               chdir，无输出
 *                 exit                 立即退出（状态 0）
 *                 jobs                 每个还在跑的后台任务打印一行 "[N] running"
 *   空行与 # 开头的注释行忽略
 *
 * 关键要求（判题会验证的行为）：
 *   - 后台任务的收割必须用 SIGCHLD（异步收割）或主循环 waitpid(WNOHANG)，
 *     退出行在任何情况下都要打出来，不能丢任务；
 *   - 标准输入读完（EOF）后：等所有还在跑的后台任务结束、打印完它们的退出行再退出；
 *   - 输出顺序必须确定：started/jobs/exited 行都由 shell 自己打印——
 *     请用 write（异步信号安全）打印这些行，不要在信号处理函数里用 printf；
 *   - 子进程命令不存在时打印 "mysh: command not found: <cmd>"（这也是判题输出的一部分）。
 */
#include <stdio.h>

int main(void) {
  char line[1024];
  while (fgets(line, sizeof(line), stdin)) {
    /* TODO: 解析并执行每一行 */
  }
  return 0;
}
