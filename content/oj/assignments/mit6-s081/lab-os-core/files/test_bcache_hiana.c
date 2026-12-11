/*
 * HIANA lab-os-core 第 3 题判题驱动（只读）。固定访问序列 + 全局时钟，验证 LRU 语义。
 * 输出与期望逐字节比对（期望由参考解实跑得出）。
 */
#include <stdio.h>
#include <stdint.h>

void bcache_init_hiana(int nbuf);
int bcache_get_hiana(int dev, uint32_t blockno);
void bcache_relse_hiana(int idx);

static uint64_t tick = 0;
uint64_t hiana_tick(void) { return tick; }

/* 访问剧本：(dev, blockno, 之后是否立刻 release) */
static const struct {
  int dev;
  uint32_t blockno;
  int relse;
} SCRIPT[] = {
    {1, 10, 1}, {1, 20, 1}, {1, 30, 1}, {1, 40, 1}, /* 冷填充 4 个缓冲 */
    {1, 10, 1},                                      /* 命中 */
    {1, 50, 1},                                      /* 缺失：踢最旧的 20 */
    {1, 30, 1},                                      /* 命中 */
    {1, 20, 1},                                      /* 缺失：踢 40（20 比 10 新？看时间戳） */
    {2, 10, 1},                                      /* 不同 dev：10(2) 与 10(1) 是两个块 */
    {1, 10, 1},                                      /* 命中 */
    {1, 20, 0},                                      /* 占住不释放 */
    {1, 30, 1},                                      /* */
    {1, 10, 1},                                      /* */
    {1, 20, 1},                                      /* release 20 */
    {1, 60, 1},                                      /* 缺失：在空闲里挑 LRU */
    {1, 50, 1}, {1, 30, 1}, {1, 60, 1},              /* 全命中 */
};

int main(void) {
  bcache_init_hiana(4);
  for (int i = 0; i < (int)(sizeof(SCRIPT) / sizeof(SCRIPT[0])); i++) {
    tick += 10;
    int b = bcache_get_hiana(SCRIPT[i].dev, SCRIPT[i].blockno);
    if (b < 0 || b >= 4) {
      printf("step %d FAIL: 非法下标 %d\n", i, b);
      return 1;
    }
    printf("step %d get(%d,%u) -> %d\n", i, SCRIPT[i].dev, SCRIPT[i].blockno, b);
    tick += 1;
    if (SCRIPT[i].relse) {
      bcache_relse_hiana(b);
      printf("step %d relse(%d)\n", i, b);
    }
  }
  printf("ALL BCACHE OK\n");
  return 0;
}
