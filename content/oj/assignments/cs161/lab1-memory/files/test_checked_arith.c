/* 官方风格测试：checked_add / checked_mul（防整数溢出）。 */
#include <assert.h>
#include <stdio.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>

int checked_add(size_t a, size_t b, size_t *out);
int checked_mul(size_t a, size_t b, size_t *out);

static int passed = 0;

static void case_add_ok(void) {
    size_t out = 0xdeadbeef;
    assert(checked_add(2, 3, &out) == 0);
    assert(out == 5);
    assert(checked_add(0, SIZE_MAX, &out) == 0);
    assert(out == SIZE_MAX);
    assert(checked_add(SIZE_MAX, 0, &out) == 0);
    assert(out == SIZE_MAX);
    passed++;
}

static void case_add_overflow(void) {
    size_t out = 0xdeadbeef;
    assert(checked_add(SIZE_MAX, 1, &out) == -1);
    assert(checked_add(SIZE_MAX, SIZE_MAX, &out) == -1);
    assert(checked_add((size_t)1 << 63, (size_t)3 << 62, &out) == -1);   // 2^63 + 3*2^62 溢出
    assert(out == 0xdeadbeef);            // 溢出时 *out 不被改动
    passed++;
}

static void case_mul_ok(void) {
    size_t out = 0;
    assert(checked_mul(6, 7, &out) == 0);
    assert(out == 42);
    assert(checked_mul(0, SIZE_MAX, &out) == 0);
    assert(out == 0);                      // 0 * 任何数都不溢出
    assert(checked_mul(1, SIZE_MAX, &out) == 0);
    assert(out == SIZE_MAX);
    assert(checked_mul((size_t)1 << 32, (size_t)1 << 31, &out) == 0);   // 2^32 * 2^31 = 2^63
    assert(out == (size_t)1 << 63);
    passed++;
}

static void case_mul_overflow(void) {
    size_t out = 0xdeadbeef;
    assert(checked_mul(2, (size_t)1 << 63, &out) == -1);      // 2 * 2^63 溢出
    assert(checked_mul(SIZE_MAX, SIZE_MAX, &out) == -1);
    assert(checked_mul((size_t)1 << 32, (size_t)1 << 32, &out) == -1);  // 2^64 溢出
    assert(out == 0xdeadbeef);
    passed++;
}

static void case_signed_signed(void) {
    /* 教材 3.8：有符号溢出同样要防 —— 这里用同一套「先检查后运算」的思路 */
    int32_t a = INT32_MAX;
    int32_t b = 1;
    /* 有符号加法溢出在 C 里是未定义行为，必须先判断：a > INT32_MAX - b 即溢出 */
    assert(a > INT32_MAX - b);
    passed++;
}

int main(void) {
    case_add_ok();
    case_add_overflow();
    case_mul_ok();
    case_mul_overflow();
    case_signed_signed();
    printf("checked_arith: all %d tests passed!\n", passed);
    return 0;
}
