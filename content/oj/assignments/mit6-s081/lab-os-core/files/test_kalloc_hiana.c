/*
 * HIANA lab-os-core 第 2 题判题驱动（只读）。按固定剧本验证 kalloc 语义。
 * 输出与期望逐字节比对（期望由参考解实跑得出）。
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define PGSIZE 4096L
#define NPAGES 64

void kinit_hiana(char *base, long npages);
char *kalloc_hiana(void);
int kfree_hiana(char *p);

static char region[NPAGES * PGSIZE] __attribute__((aligned(4096)));

static int all_bytes(const char *p, char v) {
  for (long i = 0; i < PGSIZE; i++)
    if (p[i] != v) return 0;
  return 1;
}

int main(void) {
  kinit_hiana(region, NPAGES);

  /* ---- 1. 全部取出：正好 64 页、都在范围内、互不相同、页对齐 ---- */
  static char *pages[NPAGES];
  int seen[NPAGES];
  memset(seen, 0, sizeof(seen));
  for (int i = 0; i < NPAGES; i++) {
    pages[i] = kalloc_hiana();
    if (!pages[i]) {
      printf("kalloc-all FAIL: 第 %d 个返回 NULL\n", i);
      return 1;
    }
    if ((pages[i] - region) % PGSIZE != 0 || pages[i] < region || pages[i] >= region + NPAGES * PGSIZE) {
      printf("kalloc-all FAIL: 非法指针 %p\n", (void *)pages[i]);
      return 1;
    }
    int k = (int)((pages[i] - region) / PGSIZE);
    if (seen[k]) {
      printf("kalloc-all FAIL: 同一页两次 %d\n", k);
      return 1;
    }
    seen[k] = 1;
  }
  printf("kalloc-all ok\n");

  /* ---- 2. 再取：应返回 NULL ---- */
  if (kalloc_hiana() != NULL) {
    printf("kalloc-empty FAIL\n");
    return 1;
  }
  printf("kalloc-empty ok\n");

  /* ---- 3. junk 填充：分配出来应全 0x05；free 后除开头 8 字节（空闲链表指针
   *        嵌在页首，xv6 也这样）外应全 0x01 ---- */
  if (!all_bytes(pages[0], 0x05)) {
    printf("junk FAIL: kalloc 出来的页不是 0x05\n");
    return 1;
  }
  if (kfree_hiana(pages[3]) != 0) {
    printf("junk FAIL: kfree 返回非 0\n");
    return 1;
  }
  for (long i = 8; i < PGSIZE; i++)
    if (pages[3][i] != 0x01) {
      printf("junk FAIL: kfree 后的页（除链表指针）不是 0x01\n");
      return 1;
    }
  printf("junk ok\n");

  /* ---- 4. LIFO：按 3、7、1 的顺序 free，再取三次应按 1、7、3 的顺序回来 ---- */
  kfree_hiana(pages[3]);
  kfree_hiana(pages[7]);
  kfree_hiana(pages[1]);
  char *r1 = kalloc_hiana();
  char *r2 = kalloc_hiana();
  char *r3 = kalloc_hiana();
  if (r1 != pages[1] || r2 != pages[7] || r3 != pages[3]) {
    printf("lifo FAIL: %p %p %p\n", (void *)r1, (void *)r2, (void *)r3);
    return 1;
  }
  printf("lifo ok\n");

  /* ---- 5. 越界 / 不对齐：返回 -1，不崩溃 ---- */
  if (kfree_hiana(NULL) != -1 || kfree_hiana(region - PGSIZE) != -1 ||
      kfree_hiana(region + NPAGES * PGSIZE) != -1 || kfree_hiana(region + 123) != -1) {
    printf("range FAIL: 非法指针应返回 -1\n");
    return 1;
  }
  printf("range ok\n");

  /* ---- 6. 全释放后再全取：每页恰好一次 ---- */
  for (int i = 0; i < NPAGES; i++)
    if (i != 1 && i != 7 && i != 3)
      kfree_hiana(pages[i]);
  kfree_hiana(pages[1]);
  kfree_hiana(pages[7]);
  kfree_hiana(pages[3]);
  memset(seen, 0, sizeof(seen));
  for (int i = 0; i < NPAGES; i++) {
    char *p = kalloc_hiana();
    if (!p) {
      printf("refill FAIL: 第 %d 个 NULL\n", i);
      return 1;
    }
    int k = (int)((p - region) / PGSIZE);
    if (seen[k]) {
      printf("refill FAIL: 重复 %d\n", k);
      return 1;
    }
    seen[k] = 1;
  }
  printf("refill ok\n");
  printf("ALL KALLOC OK\n");
  return 0;
}
