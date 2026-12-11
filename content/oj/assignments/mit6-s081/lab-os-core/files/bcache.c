/*
 * HIANA lab-os-core 第 3 题：bcache —— LRU 块缓存
 * （对应 xv6 kernel/bio.c 的 bget/brelse，6.1810 2024 第 13 讲「文件系统」）。
 *
 * 站内去掉锁（单线程运行），保留 x v6 的替换语义：
 *
 *   void bcache_init_hiana(int nbuf);
 *     缓冲区数量 nbuf，全部空闲。
 *   int bcache_get_hiana(int dev, uint32_t blockno);
 *     - 命中：已有 (dev, blockno) 的缓冲区——更新时间戳，返回它的下标；
 *     - 缺失：在「空闲」的缓冲区里挑时间戳最小的（LRU），填上 dev/blockno、
 *       时间戳置为当前值，返回它的下标。
 *     （简化：驱动保证任何时刻都有空闲缓冲区，不会发生 xv6 的 panic 分支。）
 *   void bcache_relse_hiana(int idx);
 *     释放：时间戳更新为当前值（官方 brelse 里 release 前会记 timestamp）。
 *
 * 时间戳：驱动在每步之间推进全局时钟 hiana_tick()；你的实现要调用
 *   extern uint64_t hiana_tick(void);
 * 取当前时钟（每次 get 未命中新占用、命中刷新、release 时都要取一次），
 * 这样「同时刻多个空闲」时能严格区分谁最旧。
 *
 * 返回值都是 0..nbuf-1 的缓冲区下标；判题把你的每一步选择打印出来与参考比对。
 */
#include <stdint.h>

extern uint64_t hiana_tick(void);

void bcache_init_hiana(int nbuf) {
  /* TODO */
}

int bcache_get_hiana(int dev, uint32_t blockno) {
  return -1; /* TODO */
}

void bcache_relse_hiana(int idx) {
  /* TODO */
}
