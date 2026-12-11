/*
 * HIANA Malloc Lab：隐式空闲链表分配器（站内判题版骨架）。
 *
 * 实现三个函数（与官方 handout 同名）：
 *   int  mm_init(void);                          // 初始化：可以先把堆垫到对齐
 *   void *mm_malloc(size_t size);                 // 首次适应 + 分割；不许调用库的 malloc
 *   void mm_free(void *ptr);                     // 边界标记 + 四情形合并；free(NULL) 必须安全
 *
 * 规则（与官方一致的约束，判题驱动会逐条验证）：
 *   - 只能用 mem_sbrk 向系统要内存（memlib_hiana.h，只读），
 *     返回的指针必须落在 [mem_heap_lo, mem_heap_hi] 里；
 *   - 8 字节对齐：任何 mm_malloc 返回的指针 % 8 == 0；
 *   - 不能移动已分配块；free 只拿到指针，所以每块要能就地找到自己的大小
 *     ——隐式空闲链表 + 边界标记（头部 + 脚部各存一次块大小）；
 *   - 相邻空闲块必须合并：判题会先 malloc a、b、c 三块，按 b、a、c 的顺序释放，
 *     再要求一次不扩堆的大块分配成功——不合并就过不了；
 *   - 最小块 24 字节：头 8 + 脚 8 + 至少 8 字节载荷（共 3 个字，按 8 字节对齐）。
 *
 * 判题驱动（mdriver_hiana.c，只读）跑四组检查：对齐 / 越界 / 不重叠 / 数据保持、
 * 合并行为、500 步确定性随机的分配释放压力、以及全部释放后的大块复用。
 * 通过时输出固定的一串 PASS 行；任何一步失败打印 FAIL 并退出非 0。
 */
#include <stddef.h>

int mm_init(void) {
  /* TODO: 初始化堆（例如用 mem_sbrk 垫出序言块/对齐） */
  return 0;
}

void *mm_malloc(size_t size) {
  /* TODO: 首次适应；找到够大的空闲块就分割，找不到就 mem_sbrk 扩堆 */
  return NULL;
}

void mm_free(void *ptr) {
  /* TODO: 边界标记合并四情形；ptr == NULL 直接返回 */
}
