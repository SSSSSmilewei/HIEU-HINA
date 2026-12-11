/* 官方风格测试：bounded_copy（strlcpy 语义）。测试文件与学员代码一起 gcc 编译运行。 */
#include <assert.h>
#include <stdio.h>
#include <stddef.h>
#include <string.h>

size_t bounded_copy(char *dst, size_t dstsize, const char *src);

static int passed = 0;

static void case_full_copy(void) {
    char buf[16];
    memset(buf, 'X', sizeof buf);
    assert(bounded_copy(buf, sizeof buf, "hello") == 5);
    assert(strcmp(buf, "hello") == 0);
    passed++;
}

static void case_truncate(void) {
    char buf[8];
    memset(buf, 'X', sizeof buf);
    assert(bounded_copy(buf, sizeof buf, "abcdefghij") == 10);   // 返回源串完整长度
    assert(strcmp(buf, "abcdefg") == 0);                          // 只装得下 7 个字符
    assert(buf[7] == '\0');                                       // 总是 NUL 结尾
    passed++;
}

static void case_no_overrun(void) {
    char buf[8];
    memset(buf, 'X', sizeof buf);
    bounded_copy(buf, 4, "abcdefg");
    assert(buf[3] == '\0');
    assert(buf[4] == 'X');          // dstsize=4：只允许写 buf[0..3]
    assert(buf[7] == 'X');         // 缓冲区后面不能被碰
    passed++;
}

static void case_empty_and_edge(void) {
    char buf[4];
    memset(buf, 'X', sizeof buf);
    assert(bounded_copy(buf, sizeof buf, "") == 0);
    assert(buf[0] == '\0');
    assert(bounded_copy(buf, 1, "abc") == 3);
    assert(buf[0] == '\0');        // dstsize=1：只放得下 NUL
    assert(bounded_copy(NULL, 0, "abc") == 3);   // dstsize=0：一个字节都不写
    passed++;
}

int main(void) {
    case_full_copy();
    case_truncate();
    case_no_overrun();
    case_empty_and_edge();
    printf("bounded_copy: all %d tests passed!\n", passed);
    return 0;
}
