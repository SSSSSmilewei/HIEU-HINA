/*
 * HIANA lab-os-core 第 1 题：walk —— 亲手实现 Sv39 三级页表遍历
 * （对应 xv6 kernel/vm.c 的 walk()，6.1810 2024 第 4 讲「页表」）。
 *
 * 「物理内存」是判题驱动里的一个数组 pm[]（每个元素是一个 8 字节的 PTE/数据字）。
 * 页大小 4096 字节 = 512 个字；页表占一页（512 个 PTE）。
 *
 *   uint64_t *walk_hiana(uint32_t root, uint64_t va, int alloc);
 *
 *   root：根页表在 pm 里的字下标（页对齐，即 512 的倍数）
 *   va：39 位虚拟地址
 *   alloc：中间层 PTE 无效时是否分配新页表
 *   返回：叶级 PTE 槽的地址（指向 pm 内部的指针）；
 *         中间层无效且 alloc == 0 时返回 NULL；
 *         分配页表失败（hiana_alloc_page 返回 -1）也返回 NULL。
 *
 * PTE 位（与 RISC-V Sv39 一致）：
 *   PTE_V = 1L<<0（有效位）
 *   下级页表的字下标 = (((pte >> 10) << 12) / 8) = (pte >> 10) << 9
 *   造 PTE：pte = (页字节地址 >> 12) << 10 | PTE_V；页字节地址 = 字下标 * 8
 * 三级索引：VPN2 = va>>30 & 0x1FF；VPN1 = va>>21 & 0x1FF；VPN0 = va>>12 & 0x1FF
 * 新分配的页表必须全零（hiana_alloc_page 保证；你只管正确地接上链）。
 */
#include <stdint.h>

extern int hiana_alloc_page(void); /* 判题驱动提供的页分配器（返回全零页的字下标，耗尽返回 -1）——勿改此行 */

uint64_t *walk_hiana(uint32_t root, uint64_t va, int alloc) {
  /* TODO: 三级遍历，语义见上 */
  return 0;
}
