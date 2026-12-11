/*
 * HIANA lab-os-core 第 2 题：kalloc —— xv6 的空闲页链表分配器
 * （对应 xv6 kernel/kalloc.c，6.1810 2024 第 3 讲「操作系统的组织」）。
 *
 * 与 xv6 相同的语义（判题驱动逐条验证）：
 *   void kinit_hiana(char *base, long npages);
 *     把 [base, base + npages*4096) 的所有页 free 进空闲链表。
 *   char *kalloc_hiana(void);
 *     从链表头取一页；空了返回 NULL；返回前把整页填成 0x05（junk，官方行为）。
 *   int  kfree_hiana(char *p);
 *     校验 p 在范围内且页对齐，把整页填成 0x01，压回链表头；返回 0。
 *     不在范围内 / 不对齐返回 -1（xv6 这里会 panic，站内改成返回值，见题目说明）。
 *
 * 关键点（站内判题会检查）：
 *   - LIFO：kfree 压头、kalloc 弹头——刚释放的页最先被再次分配；
 *   - 分配顺序校验：kinit 后全部 kalloc 出来，应该不多不少正好每页一次；
 *   - 填充校验：kfree 后那页是 0x01，kalloc 出来是 0x05；
 *   - 实现：struct run { struct run *next; } 嵌在页的开头（空闲页不占别的内存）。
 */
char *kalloc_hiana(void);

void kinit_hiana(char *base, long npages) {
  /* TODO */
}

char *kalloc_hiana(void) {
  return 0; /* TODO */
}

int kfree_hiana(char *p) {
  return -1; /* TODO */
}
