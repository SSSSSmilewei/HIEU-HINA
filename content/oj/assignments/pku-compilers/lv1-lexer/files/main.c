#include <stdio.h>
int main(void) {
    char line[4096];
    /* TODO: 逐字符扫描，每行输出 "TYPE LEXEME"。 */
    while (fgets(line, sizeof line, stdin)) (void)line;
    return 0;
}
