/*
 * HIANA lab-util 第 1 题：pingpong（6.S081 Lab util 官方题改编，站内判题版）。
 *
 * 官方用两个进程 + 两个管道：父进程经管道 1 发 "ping" 给子进程，子进程收到后
 * 打印、再经管道 2 回 "pong"，父进程收到后打印。本站版不带进程号，两行输出：
 *
 *   received ping
 *   received pong
 *
 * 题目要求（判题只看输出，但请按官方的方式实现）：
 *   - 必须用 fork 建子进程、用两个 pipe 通信；
 *   - 子进程先打印 received ping（它得先收到才打印——顺序由管道同步保证）；
 *   - 父进程后打印 received pong；
 *   - 打印后各退出；别忘了关闭不用的管道端，否则 read 会永远阻塞。
 *
 * 本题没有输入。输出必须严格是上面两行。
 */
#include <stdio.h>

int main(void) {
  /* TODO: pipe × 2 → fork → 父发 ping / 子收 ping 打印、回 pong / 父收 pong 打印 */
  return 0;
}
