#include <stddef.h>
#include "mymalloc.h"

/* 骨架：什么都不分配。请在保持编译通过的前提下实现多处理器安全的
 * mymalloc/myfree——对齐 8 字节、不重叠、释放后可复用、失败返回 NULL。
 *
 * 提示（第三级）：8 字节块头存整块字节数；小块按大小类挂 __thread 空闲链表，
 * 大块（头 >= 4096）独立 vmalloc、myfree 时整段 vmfree。
 */
void *mymalloc(size_t size) {
  (void)size;
  return 0;
}

void myfree(void *ptr) {
  (void)ptr;
}
