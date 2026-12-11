use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        if line.trim().is_empty() { continue; }
        // TODO: 递归下降解析并求值，输出值与线性三地址 IR。
        println!("TODO");
    }
}
