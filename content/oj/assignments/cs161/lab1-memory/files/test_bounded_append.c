/* 官方风格测试：bounded_append（strlcat 语义）。 */
#include <assert.h>
#include <stdio.h>
#include <stddef.h>
#include <string.h>

size_t bounded_append(char *dst, size_t dstsize, const char *src);

static int passed = 0;

static void case_basic(void) {
    char buf[16] = "foo";
    assert(bounded_append(buf, sizeof buf, "bar") == 6);
    assert(strcmp(buf, "foobar") == 0);
    passed++;
}

static void case_truncate(void) {
    char buf[8] = "ab";
    assert(bounded_append(buf, sizeof buf, "cdefghij") == 10);   // 返回「拼完后的完整长度」
    assert(strcmp(buf, "abcdefg") == 0);
    assert(buf[7] == '\0');
    passed++;
}

static void case_full_buffer(void) {
    char buf[8] = "abcdefg";                                       // 已占满（含 NUL 正好 8 字节）
    assert(bounded_append(buf, sizeof buf, "xyz") == 10);
    assert(strcmp(buf, "abcdefg") == 0);                           // 一点都不写
    passed++;
}

static void case_no_overrun(void) {
    char buf[8] = "ab";
    memset(buf + 3, 'X', 5);
    bounded_append(buf, 4, "cdefg");                               // 只许写 buf[0..3]
    assert(strcmp(buf, "abc") == 0);
    assert(buf[4] == 'X' && buf[7] == 'X');
    passed++;
}

static void case_empty(void) {
    char buf[8] = "";
    assert(bounded_append(buf, sizeof buf, "hi") == 2);
    assert(strcmp(buf, "hi") == 0);
    assert(bounded_append(buf, sizeof buf, "") == 2);
    assert(strcmp(buf, "hi") == 0);
    passed++;
}

int main(void) {
    case_basic();
    case_truncate();
    case_full_buffer();
    case_no_overrun();
    case_empty();
    printf("bounded_append: all %d tests passed!\n", passed);
    return 0;
}
