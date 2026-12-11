/* Lab1 练习 1：安全复制（strlcpy 语义）。
 * 最多复制 dstsize-1 字节、总是 NUL 结尾；返回 strlen(src)（源串完整长度）。
 * 教材第 3 章：strcpy 不检查目标大小，是缓冲区溢出的头号来源。
 */
#include <stddef.h>

size_t bounded_copy(char *dst, size_t dstsize, const char *src) {
    /* TODO: 实现。注意 dstsize 为 0 时一个字节都不能写。 */
    return 0;
}
