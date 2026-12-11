use std::io::Read;

fn main() {
    let mut src = String::new();
    std::io::stdin().read_to_string(&mut src).unwrap();
    // TODO: 解析声明/赋值/{}/write，维护嵌套作用域符号表。
    let _ = src;
}
