#include <iostream>
#include <string>
int main() {
    std::string line;
    // TODO: 解析声明/赋值/{}/write，维护嵌套作用域符号表并做常量传播。
    while (std::getline(std::cin, line)) (void)line;
    return 0;
}
