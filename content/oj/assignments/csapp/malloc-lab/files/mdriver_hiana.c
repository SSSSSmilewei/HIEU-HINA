/*
 * HIANA Malloc Lab 判题驱动（只读）。
 * 四组检查，全部通过输出一串 PASS 行（期望输出由参考解实跑得出）。
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "memlib_hiana.h"

int mm_init(void);
void *mm_malloc(size_t size);
void mm_free(void *ptr);

#define MAXBLOCKS 1024
static struct {
  unsigned char *p;
  size_t sz;
  unsigned char pat;
} live[MAXBLOCKS];
static int nlive;

static unsigned char byte_at(size_t i) { return (unsigned char)(i * 37 + 11); }

static void fill_block(int i) {
  live[i].pat = byte_at((size_t)i);
  memset(live[i].p, live[i].pat, live[i].sz);
}

static int verify_block(int i) {
  for (size_t k = 0; k < live[i].sz; k++)
    if (live[i].p[k] != live[i].pat)
      return 0;
  return 1;
}

static int add_live(unsigned char *p, size_t sz) {
  live[nlive].p = p;
  live[nlive].sz = sz;
  fill_block(nlive);
  nlive++;
  return 1;
}

static int verify_all_live(const char *phase);

static int fail(const char *what, const char *detail) {
  printf("FAIL %s: %s\n", what, detail);
  return 1;
}

/* 通用合法性：对齐、在堆内、不与任何存活块重叠、数据保持 */
static int check_new(const char *phase, unsigned char *p, size_t sz) {
  char buf[128];
  if ((size_t)p % 8 != 0) {
    snprintf(buf, sizeof(buf), "指针 %p 不是 8 字节对齐", (void *)p);
    return fail(phase, buf);
  }
  if (p < (unsigned char *)mem_heap_lo() || p + sz - 1 > (unsigned char *)mem_heap_hi()) {
    snprintf(buf, sizeof(buf), "指针 %p 越出堆范围", (void *)p);
    return fail(phase, buf);
  }
  for (int i = 0; i < nlive; i++) {
    if (p < live[i].p + live[i].sz && live[i].p < p + sz) {
      snprintf(buf, sizeof(buf), "新块与已分配块重叠");
      return fail(phase, buf);
    }
  }
  if (verify_all_live(phase))
    return 1;
  return 0;
}

static int verify_all_live(const char *phase) {
  for (int i = 0; i < nlive; i++)
    if (!verify_block(i)) {
      char buf[128];
      snprintf(buf, sizeof(buf), "第 %d 块的数据被改写", i);
      return fail(phase, buf);
    }
  return 0;
}

int main(void) {
  mem_init(1u << 20); /* 1 MB 上限：远超本套检查所需，防止越界写塌 */
  if (mm_init() != 0)
    return fail("init", "mm_init 返回非 0");

  /* ---- 1. 基本：malloc/写入/验证 ---- */
  {
    unsigned char *p = mm_malloc(64);
    if (!p)
      return fail("basic", "mm_malloc(64) 返回 NULL");
    live[0].p = p;
    live[0].sz = 64;
    live[0].pat = 0xAB;
    memset(p, 0xAB, 64);
    if (check_new("basic", p, 64))
      return 1;
    mm_free(p);
    live[0].p = NULL;
    nlive = 0;
    mm_free(NULL); /* free(NULL) 必须是安全的 no-op */
    printf("PASS basic\n");
  }

  /* ---- 2. 合并：a b c 三块，按 b、a、c 释放，然后不扩堆地分配大块 ---- */
  {
    size_t before = mem_heapsize();
    void *a = mm_malloc(200);
    void *b = mm_malloc(200);
    void *c = mm_malloc(200);
    if (!a || !b || !c)
      return fail("coalesce", "三次 malloc(200) 有返回 NULL");
    memset(a, 1, 200);
    memset(b, 2, 200);
    memset(c, 3, 200);
    mm_free(b);
    mm_free(a);
    mm_free(c);
    size_t mid = mem_heapsize();
    void *big = mm_malloc(560);
    if (!big)
      return fail("coalesce", "三块释放后 malloc(560) 失败：没有全合并");
    if (mem_heapsize() != mid)
      return fail("coalesce", "malloc(560) 扩了堆：说明前面没有合并成整块");
    memset(big, 7, 560);
    mm_free(big);
    if (mem_heapsize() > before + 4096 + 1024)
      return fail("coalesce", "堆长得太多");
    printf("PASS coalesce\n");
    nlive = 0;
  }

  /* ---- 3. 随机压力：500 步确定性随机分配/释放 ---- */
  {
    unsigned s = 0x5EED;
    size_t peak_payload = 0, cur_payload = 0;
    for (int step = 0; step < 500; step++) {
      s = s * 1664525u + 1013904223u;
      int r = (s >> 16) % 100;
      if (r < 60 || nlive == 0) {
        size_t sz = 1 + (s >> 8) % 400;
        unsigned char *p = mm_malloc(sz);
        if (!p) {
          char buf[128];
          snprintf(buf, sizeof(buf), "第 %d 步 malloc(%zu) 返回 NULL", step, sz);
          return fail("random", buf);
        }
        live[nlive].p = p;
        live[nlive].sz = sz;
        live[nlive].pat = byte_at((size_t)step);
        memset(p, live[nlive].pat, sz);
        if (check_new("random", p, sz))
          return 1;
        nlive++;
        cur_payload += sz;
        if (cur_payload > peak_payload)
          peak_payload = cur_payload;
      } else {
        int k = (s >> 4) % nlive;
        if (!verify_block(k))
          return fail("random", "释放前数据校验失败");
        cur_payload -= live[k].sz;
        mm_free(live[k].p);
        live[k] = live[nlive - 1];
        nlive--;
      }
    }
    if (verify_all_live("random"))
      return 1;
    printf("PASS random-500\n");

    /* ---- 4. 全部释放后：峰值载荷的大块要能装回去（不扩堆） ---- */
    for (int i = 0; i < nlive; i++)
      mm_free(live[i].p);
    nlive = 0;
    size_t mid = mem_heapsize();
    void *all = mm_malloc(peak_payload > 4096 ? 4096 : peak_payload);
    if (!all)
      return fail("reuse", "全部释放后 4KB 分配失败");
    if (mem_heapsize() != mid)
      return fail("reuse", "全部释放后仍然扩堆：说明空闲块没有合并");
    memset(all, 9, peak_payload > 4096 ? 4096 : peak_payload);
    mm_free(all);
    printf("PASS reuse\n");
  }

  printf("ALL PASSED\n");
  return 0;
}
