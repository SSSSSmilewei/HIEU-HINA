use std::io::Read;

fn main() {
    let mut src = String::new();
    std::io::stdin().read_to_string(&mut src).unwrap();
    // TODO: 逐字符扫描，每行输出 "TYPE LEXEME"。
    let _ = src;
}
