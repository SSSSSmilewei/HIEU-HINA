#include <iostream>
#include <string>
int main() {
    std::string line;
    // TODO: 逐字符扫描，识别关键字 / 标识符 / 十进制·八进制·十六进制整数 / 运算符界符，
    // 跳过 // 与 /* */ 两种注释，每行输出 "TYPE LEXEME"。
    while (std::getline(std::cin, line)) (void)line;
    return 0;
}
