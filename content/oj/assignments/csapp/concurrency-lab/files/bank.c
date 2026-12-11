/*
 * HIANA 并发实验：多线程银行 + 有界队列（站内判题版骨架）。
 *
 * 判题驱动（test_bank_hiana.c，只读）会：
 *   1. bank_init(4) 后开 8 个线程，每个线程做 10000 笔固定（确定性）的转账
 *      bank_transfer(from, to, amount)，全部 join 后打印四个账户的最终余额——
 *      少了任何一笔（丢更新）余额就不对；
 *   2. queue_init(8) 后开 1 个生产者 queue_put(1..1000)、3 个消费者 queue_get()，
 *      打印「queue sum=500500 count=1000」——丢一个数、重复一个数都不对。
 *
 * 你要实现（用 pthread 的互斥锁和条件变量；只改这个文件）：
 *   void bank_init(int naccounts);      // 每个账户初始余额 1000
 *   void bank_transfer(int from, int to, long amount);  // 余额互转；必须线程安全
 *   long bank_balance(int account);      // 读余额（也要线程安全）
 *   void queue_init(int capacity);        // 容量有限的有界队列
 *   void queue_put(int value);           // 满了要等（不能丢数据）
 *   int  queue_get(void);                // 空了要等；queue_close 后返回 -1
 *   void queue_close(void);              // 生产者结束的信号（唤醒所有等待者）
 *
 * 提示：银行用一把全局锁最简单，按账户加锁并发更高；队列是教科书的生产者-
 * 消费者：一把锁 + not_full/not_empty 两个条件变量，等待要用 while 检查条件。
 */
#include <stddef.h>

void bank_init(int naccounts) {
  /* TODO */
}

void bank_transfer(int from, int to, long amount) {
  /* TODO：from 扣款、to 入账，两步合起来必须线程安全 */
}

long bank_balance(int account) {
  return 0;
}

void queue_init(int capacity) {
  /* TODO */
}

void queue_put(int value) {
  /* TODO：满了要阻塞等待 */
}

int queue_get(void) {
  return 0; /* TODO：空了要阻塞等待；关闭后返回 -1 */
}

void queue_close(void) {
  /* TODO */
}
