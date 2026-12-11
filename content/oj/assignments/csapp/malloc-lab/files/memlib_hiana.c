/* memlib_hiana.c —— 站内 Malloc Lab 的「物理内存」实现（只读，不许改）。 */
#include <stdlib.h>
#include <string.h>
#include "memlib_hiana.h"

static unsigned char *heap;
static size_t heap_size;
static size_t max_size;

void mem_init(size_t max_bytes) {
  max_size = max_bytes;
  heap = malloc(max_bytes);
  memset(heap, 0, max_bytes);
  heap_size = 0;
}

void *mem_sbrk(int incr) {
  if (incr < 0 || (size_t)incr > max_size - heap_size) return 0;
  unsigned char *old_top = heap + heap_size;
  heap_size += (size_t)incr;
  return old_top;
}

void *mem_heap_lo(void) { return heap; }
void *mem_heap_hi(void) { return heap + heap_size - 1; }
size_t mem_heapsize(void) { return heap_size; }
size_t mem_maxsize(void) { return max_size; }
