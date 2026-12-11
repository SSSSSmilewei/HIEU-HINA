/* Lab1 练习 2：安全拼接（strlcat 语义）。
 * 把 src 拼到 dst 尾部（最多写到 dstsize-1 处的 NUL）；返回 strlen(dst)+strlen(src)。
 */
#include <stddef.h>

size_t bounded_append(char *dst, size_t dstsize, const char *src) {
    /* TODO: 实现。先算 dst 现有长度（不能越过缓冲区），再拼接。 */
    return 0;
}
