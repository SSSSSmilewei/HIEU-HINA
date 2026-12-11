/* 底层页分配（只读）：vmalloc/vmfree 是 mmap/munmap 的封装。
 * 与官方一致：分配到的页永不复用、零初始化由内核保证。统计授予字节数供驱动检查。 */
#define _GNU_SOURCE
#include <sys/mman.h>
#include <stddef.h>
#include "mymalloc.h"

static size_t granted = 0;

void *vmalloc(void *addr, size_t length) {
  if (length == 0 || length % 4096 != 0) return 0;
  void *p = mmap(addr, length, PROT_READ | PROT_WRITE,
                 MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
  if (p == MAP_FAILED) return 0;
  __sync_fetch_and_add(&granted, length);
  return p;
}

void vmfree(void *addr, size_t length) {
  if (addr) munmap(addr, length);
}

size_t vmalloc_bytes_granted(void) { return granted; }
