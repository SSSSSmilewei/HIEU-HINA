#ifndef MYMALLOC_H
#define MYMALLOC_H

#include <stddef.h>

/* 官方提供的底层页分配接口（实现在 harness.c，只读；评测环境同款）。
 * 与官方实验 https://jyywiki.cn/OS/2026/labs/M5.md 一致：
 *   - length 必须是 4096 的倍数；
 *   - vmalloc 成功返回一段全新、可读可写的内存，失败返回 NULL；
 *   - vmfree 释放它；两者都是线程安全的。
 * 你的 mymalloc/myfree 除这一对接口外不得依赖任何其他库函数（freestanding 精神）。
 */
void *vmalloc(void *addr, size_t length);
void vmfree(void *addr, size_t length);

/* 你要实现的多处理器安全内存分配器 */
void *mymalloc(size_t size);
void myfree(void *ptr);

/* 判题驱动读取的统计：harness 迄今累计 vmalloc 成功授予的字节数 */
size_t vmalloc_bytes_granted(void);

#endif
