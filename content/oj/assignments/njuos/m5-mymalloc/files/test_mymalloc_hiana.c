/* 判题驱动（只读，不得修改）：mymalloc 的正确性与并行压力测试。
 *
 * 从标准输入读一个整数选阶段：
 *   1 —— 正确性：4 轮「分配一批 → 半数释放 → 校验」搅动，检查对齐、不重叠、
 *        字节模式、释放后内存复用（vmalloc 授予页数上限）、失败返回 NULL；
 *   2 —— 并行压力：4 线程反复分配/写入/释放，结束校验全部字节与授予页数上限。
 *
 * 每项检查通过打印一行 "xxx ok"；失败打印 "xxx FAIL"，最终返回非 0（判 WA）。
 * 输出与具体实现的内部数字无关：不同正确的分配器输出完全一致。
 */
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "mymalloc.h"

#define ROUNDS 40
#define PER_ROUND 20
#define MAX_BLOCKS (ROUNDS * PER_ROUND + 8)

static void *ptrs[MAX_BLOCKS];
static size_t sizes[MAX_BLOCKS];
static int nblocks;
static int any_fail;

static void fail(const char *what, int idx) {
  printf("%s %d FAIL\n", what, idx);
  any_fail = 1;
}

static void fill_block(int idx) {
  unsigned char *p = ptrs[idx];
  for (size_t i = 0; i < sizes[idx]; i++)
    p[i] = (unsigned char)((idx * 131 + (int)i) & 0xff);
}

static int check_block(int idx) {
  unsigned char *p = ptrs[idx];
  for (size_t i = 0; i < sizes[idx]; i++)
    if (p[i] != (unsigned char)((idx * 131 + (int)i) & 0xff)) return 0;
  return 1;
}

static int overlaps(int idx) {
  uintptr_t a = (uintptr_t)ptrs[idx], b = a + sizes[idx];
  for (int j = 0; j < nblocks; j++) {
    if (j == idx || !ptrs[j]) continue;
    uintptr_t c = (uintptr_t)ptrs[j], d = c + sizes[j];
    if (a < d && c < b) return 1;
  }
  return 0;
}

static void free_block(int idx) {
  myfree(ptrs[idx]);
  ptrs[idx] = NULL;
}

static int phase1(void) {
  /* 每轮搅动用的小块（全部 <= 512B，合计约 5.3KB） */
  static const size_t sz[PER_ROUND] = {512, 300, 512, 96, 512, 24, 300, 64, 512, 128,
                                       300, 7, 512, 100, 300, 16, 512, 200, 300, 48};
  int any = 0;
  /* 先分配 4 个常驻块，全程不释放 */
  static const size_t keep[4] = {8, 100, 4096 - 8, 8192 - 8};
  for (int i = 0; i < 4; i++) {
    int idx = nblocks++;
    ptrs[idx] = mymalloc(keep[i]);
    sizes[idx] = keep[i];
    if (!ptrs[idx]) { fail("alloc", idx); any = 1; continue; }
    if (((uintptr_t)ptrs[idx] & 7) != 0) { fail("align", idx); any = 1; }
    fill_block(idx);
  }
  /* 40 轮：整批分配 -> 全量字节校验 -> 整批释放。
   * 复用已释放内存的分配器授予页数稳定；只向 vmalloc 索取新页的实现
   * 授予字节数随轮数线性增长（40 轮 x 每轮约 5.3KB，累计 200KB+）。 */
  for (int r = 0; r < ROUNDS; r++) {
    int base = nblocks;
    for (int i = 0; i < PER_ROUND; i++) {
      int idx = nblocks++;
      ptrs[idx] = mymalloc(sz[i]);
      sizes[idx] = sz[i];
      if (!ptrs[idx]) { fail("alloc", idx); any = 1; continue; }
      if (((uintptr_t)ptrs[idx] & 7) != 0) { fail("align", idx); any = 1; }
      if (overlaps(idx)) { fail("overlap", idx); any = 1; }
      fill_block(idx);
    }
    for (int i = 0; i < nblocks; i++)
      if (ptrs[i] && !check_block(i)) { fail("bytes", i); any = 1; }
    for (int i = 0; i < PER_ROUND; i++) {
      int idx = base + i;
      if (ptrs[idx]) { myfree(ptrs[idx]); ptrs[idx] = NULL; }
    }
    nblocks = base;
  }
  /* 半量复用场景：分配 10，释放前 5，再分配 10，不重叠且数据完好 */
  {
    int base = nblocks;
    for (int i = 0; i < 10; i++) {
      int idx = nblocks++;
      ptrs[idx] = mymalloc(sz[i]);
      sizes[idx] = sz[i];
      if (!ptrs[idx]) { fail("alloc", idx); any = 1; continue; }
      if (((uintptr_t)ptrs[idx] & 7) != 0) { fail("align", idx); any = 1; }
      fill_block(idx);
    }
    for (int i = 0; i < 5; i++) {
      int idx = base + i;
      if (ptrs[idx]) { myfree(ptrs[idx]); ptrs[idx] = NULL; }
    }
    for (int i = 0; i < 10; i++) {
      int idx = nblocks++;
      ptrs[idx] = mymalloc(sz[i + 5]);
      sizes[idx] = sz[i + 5];
      if (!ptrs[idx]) { fail("realloc", idx); any = 1; continue; }
      if (((uintptr_t)ptrs[idx] & 7) != 0) { fail("align", idx); any = 1; }
      if (overlaps(idx)) { fail("overlap", idx); any = 1; }
      fill_block(idx);
    }
    for (int i = 0; i < nblocks; i++)
      if (ptrs[i] && !check_block(i)) { fail("reuse-bytes", i); any = 1; }
  }
  /* 大块一次性测试：跨页分配、字节校验、释放 */
  {
    static const size_t big[3] = {4096 - 8, 8192 - 8, 12288 - 8};
    for (int i = 0; i < 3; i++) {
      int idx = nblocks++;
      ptrs[idx] = mymalloc(big[i]);
      sizes[idx] = big[i];
      if (!ptrs[idx]) { fail("alloc", idx); any = 1; continue; }
      if (((uintptr_t)ptrs[idx] & 7) != 0) { fail("align", idx); any = 1; }
      fill_block(idx);
      if (!check_block(idx)) { fail("big-bytes", idx); any = 1; }
      myfree(ptrs[idx]);
      ptrs[idx] = NULL;
      nblocks--;
    }
  }
  printf("churn %s\n", any ? "FAIL" : "ok");

  /* 页数上限：授予字节数是 vmalloc 的累计值（反复释放再申请同一页也累计）。
   * 常驻块 + 各大小类工作页 + 大块一次测试远用不了 128KB；
   * 从不复用已释放内存的实现 40 轮累计下来会超出 200KB。 */
  size_t bound = 128 * 1024;
  size_t got = vmalloc_bytes_granted();
  printf("pages %s\n", got <= bound ? "ok" : "FAIL");
  if (got > bound) any = 1;

  /* 分配不出来的大请求应返回 NULL 而不是崩溃；myfree(NULL) 不得崩溃 */
  void *huge = mymalloc((size_t)1 << 40);
  printf("oom %s\n", huge == NULL ? "ok" : "FAIL");
  if (huge != NULL) any = 1;
  myfree(NULL);
  printf("phase1 %s\n", any ? "FAIL" : "ok");
  return !any;
}

/* ---- 阶段 2：并行压力 ---- */
#define NTHREAD 4
#define ITER 256
#define SLOTS 64

static void *worker(void *arg) {
  long t = (long)arg;
  void *mine[SLOTS] = {0};
  size_t msz[SLOTS] = {0};
  int bad = 0;
  for (int i = 0; i < ITER; i++) {
    int slot = i % SLOTS;
    if (mine[slot]) {
      myfree(mine[slot]);
      mine[slot] = NULL;
    }
    size_t s = 16 + (size_t)((i * 7 + t * 13) % 240);
    mine[slot] = mymalloc(s);
    if (!mine[slot]) { bad = 1; continue; }
    msz[slot] = s;
    unsigned char *p = mine[slot];
    for (size_t k = 0; k < s; k++)
      p[k] = (unsigned char)((t * 31 + i * 17 + (int)k) & 0xff);
  }
  /* 全量回读校验（线程只碰自己的块） */
  for (int slot = 0; slot < SLOTS; slot++) {
    if (!mine[slot]) continue;
    unsigned char *p = mine[slot];
    for (size_t k = 0; k < msz[slot]; k++)
      if (p[k] != (unsigned char)((t * 31 + ((slot) + SLOTS * (ITER / SLOTS - 1)) * 17 + (int)k) & 0xff)) { bad = 1; break; }
  }
  for (int slot = 0; slot < SLOTS; slot++)
    if (mine[slot]) myfree(mine[slot]);
  return bad ? (void *)1 : NULL;
}

static int phase2(void) {
  pthread_t th[NTHREAD];
  int bad = 0;
  for (long t = 0; t < NTHREAD; t++)
    if (pthread_create(&th[t], NULL, worker, (void *)t) != 0) bad = 1;
  for (int t = 0; t < NTHREAD; t++) {
    void *r;
    pthread_join(th[t], &r);
    if (r != NULL) bad = 1;
  }
  /* 授予页数上限：每线程峰值 64 块、每块 ≤ 255 字节 → 峰值 ≤ 64KB；
   * 加上充足余量。每次分配都新要一页的实现会超出数十倍。 */
  size_t bound = (size_t)NTHREAD * (SLOTS * 256 + 4096) * 2;
  size_t got = vmalloc_bytes_granted();
  if (got > bound) bad = 1;
  printf("parallel %s\n", bad ? "FAIL" : "ok");
  printf("phase2 %s\n", bad ? "FAIL" : "ok");
  return !bad;
}

int main(void) {
  int phase = 0;
  if (scanf("%d", &phase) != 1) return 1;
  int ok = phase == 1 ? phase1() : phase2();
  printf("driver-exit %s\n", ok ? "ok" : "FAIL");
  return ok ? 0 : 1;
}
