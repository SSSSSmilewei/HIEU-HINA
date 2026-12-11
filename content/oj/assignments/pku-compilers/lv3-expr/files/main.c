#include <stdio.h>
#include <string.h>
int main(void) {
    char line[65536];
    while (fgets(line, sizeof line, stdin)) {
        /* TODO: 递归下降解析并求值，输出值与线性三地址 IR。 */
        puts("TODO");
    }
    return 0;
}
