#include <stdio.h>
int main(void) {
    char line[4096];
    /* TODO: 解析声明/赋值/{}/write，维护嵌套作用域符号表。 */
    while (fgets(line, sizeof line, stdin)) (void)line;
    return 0;
}
