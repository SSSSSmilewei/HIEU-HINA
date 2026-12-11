/*
 * HIANA lab-os-core 第 1 题判题驱动（只读）。模拟物理内存 pm[]，按固定剧本验证 walk。
 * 输出与期望逐字节比对（期望由参考解实跑得出）。
 */
#include <stdio.h>
#include <stdint.h>
#include <string.h>

#define PMWORDS 8192 /* 64 KB 假物理内存，每字 8 字节 */
#define PGWORDS 512  /* 每页 512 字 = 4096 字节 */

uint64_t pm[PMWORDS];
uint64_t *walk_hiana(uint32_t root, uint64_t va, int alloc);

static int next_page = 0; /* 从 0 号字起，页按 512 字对齐（PA2PTE 才能正确往返） */
static int alloc_calls = 0;

int hiana_alloc_page(void); /* 供学生代码 extern 调用 */

/* 模拟 kalloc：返回一个全零页的字下标；耗尽返回 -1 */
int hiana_alloc_page(void) {
  alloc_calls++;
  if (next_page + PGWORDS > PMWORDS) return -1;
  int idx = next_page;
  next_page += PGWORDS;
  memset(&pm[idx], 0, sizeof(uint64_t) * PGWORDS);
  return idx;
}

#define PTE_V 1UL
#define PA2PTE(w) (((uint64_t)(w)*8UL >> 12) << 10)
#define PTE2PAW(pte) ((((pte) >> 10) << 12) / 8UL)

static uint32_t build_table(void) {
  int t = hiana_alloc_page();
  return (uint32_t)t;
}

int main(void) {
  memset(pm, 0, sizeof(pm));
  alloc_calls = 0;

  /* ---- 1. 手工搭好三级页表，walk 应返回正确的叶 PTE 槽 ---- */
  uint32_t root = build_table();
  uint32_t l1 = build_table();
  uint32_t leaf = build_table();
  pm[root + 3] = PA2PTE(l1) | PTE_V; /* VPN2 = 3 */
  pm[l1 + 7] = PA2PTE(leaf) | PTE_V; /* VPN1 = 7 */
  uint64_t va = ((uint64_t)3 << 30) | ((uint64_t)7 << 21) | ((uint64_t)10 << 12) | 0x678;
  uint64_t *ret = walk_hiana(root, va, 0);
  if (!ret) {
    printf("walk1 FAIL: 返回 NULL\n");
    return 1;
  }
  long off = ret - pm;
  if (off == leaf + 10)
    printf("walk1 ret=%ld ok\n", off);
  else {
    printf("walk1 FAIL: ret=%ld want=%ld\n", off, (long)(leaf + 10));
    return 1;
  }

  /* ---- 2. 未映射 + alloc=0：应返回 NULL，且不分配任何页 ---- */
  uint64_t va2 = ((uint64_t)3 << 30) | ((uint64_t)9 << 21) | ((uint64_t)1 << 12);
  alloc_calls = 0;
  if (walk_hiana(root, va2, 0) != NULL || alloc_calls != 0) {
    printf("walk2 FAIL\n");
    return 1;
  }
  printf("walk2 NULL ok\n");

  /* ---- 3. 未映射 + alloc=1：L2 下层已存在（root[3]→l1），只缺叶表，
   *        应分配 1 页（叶表），链上并返回正确槽；新页必须全零 ---- */
  alloc_calls = 0;
  int before = next_page;
  ret = walk_hiana(root, va2, 1);
  if (!ret || alloc_calls != 1) {
    printf("walk3 FAIL: ret=%p alloc=%d\n", (void *)ret, alloc_calls);
    return 1;
  }
  long off3 = ret - pm;
  int leafnew = before;
  int zero = 1;
  for (int i = 0; i < PGWORDS; i++)
    if (pm[leafnew + i] != 0) zero = 0;
  if (off3 != leafnew + 1 || !zero) {
    printf("walk3 FAIL: off=%ld zero=%d\n", off3, zero);
    return 1;
  }
  printf("walk3 ret=%ld alloc=1 zero ok\n", off3);

  /* ---- 4. 同一 VPN2 的另一个 VPN1：只应再分配 1 页 ---- */
  alloc_calls = 0;
  int before4 = next_page;
  uint64_t va4 = ((uint64_t)3 << 30) | ((uint64_t)20 << 21) | ((uint64_t)5 << 12);
  ret = walk_hiana(root, va4, 1);
  if (!ret || alloc_calls != 1) {
    printf("walk4 FAIL: ret=%p alloc=%d\n", (void *)ret, alloc_calls);
    return 1;
  }
  long off4 = ret - pm;
  int leaf4 = before4;
  if (off4 != leaf4 + 5) {
    printf("walk4 FAIL: off=%ld\n", off4);
    return 1;
  }
  printf("walk4 ret=%ld alloc=1 ok\n", off4);

  /* ---- 5. 全新根表 + 最小 va：两级中间表都要新分配（共 2 页） ---- */
  uint32_t root2 = build_table();
  alloc_calls = 0;
  int before5 = next_page;
  uint64_t va5 = 0x0;
  ret = walk_hiana(root2, va5, 1);
  if (!ret || alloc_calls != 2) {
    printf("walk5 FAIL: ret=%p alloc=%d\n", (void *)ret, alloc_calls);
    return 1;
  }
  long off5 = ret - pm;
  int leaf5 = before5 + PGWORDS;
  if (off5 != leaf5) {
    printf("walk5 FAIL: off=%ld want=%ld\n", off5, (long)leaf5);
    return 1;
  }
  printf("walk5 ret=%ld alloc=2 ok\n", off5);

  /* ---- 6. 39 位最高地址 ---- */
  uint64_t va6 = 0x7FFFFFFFFFULL; /* VPN2=0x1FF, VPN1=0x1FF, VPN0=0x1FF */
  ret = walk_hiana(root2, va6, 1);
  if (!ret) {
    printf("walk6 FAIL\n");
    return 1;
  }
  printf("walk6 ret=%ld ok\n", (long)(ret - pm));

  printf("ALL WALK OK\n");
  return 0;
}
