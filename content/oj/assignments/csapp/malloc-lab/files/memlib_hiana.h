/*
 * memlib_hiana.h —— 站内 Malloc Lab 的「物理内存」接口（只读，不许改）。
 * 你的分配器只能通过 mem_sbrk 向系统要内存；判题驱动会检查
 * 你返回的指针都落在这块区域里（用库 malloc 会被立刻发现）。
 */
#ifndef MEMLIB_HIANA_H
#define MEMLIB_HIANA_H

#include <stddef.h>

/* 初始化一块固定大小的模拟物理内存（判题驱动负责调用） */
void mem_init(size_t max_bytes);

/* 按参数扩展堆顶：成功返回旧的堆顶指针，失败（越界/负数）返回 0 */
void *mem_sbrk(int incr);

/* 堆的边界与当前大小 */
void *mem_heap_lo(void);
void *mem_heap_hi(void); /* 指向最后一个有效字节 */
size_t mem_heapsize(void);
size_t mem_maxsize(void);

#endif
