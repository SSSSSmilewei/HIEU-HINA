/* Lab1 练习 3：防整数溢出的运算（教材第 3 章）。
 * 成功返回 0 并写 *out；会溢出返回 -1，*out 不被改动。
 */
#include <stddef.h>
#include <stdint.h>

int checked_add(size_t a, size_t b, size_t *out) {
    /* TODO: 无符号溢出判定：a + b > SIZE_MAX <=> b > SIZE_MAX - a */
    return -1;
}

int checked_mul(size_t a, size_t b, size_t *out) {
    /* TODO: 乘法溢出判定：a != 0 且 b > SIZE_MAX / a 时溢出 */
    return -1;
}
