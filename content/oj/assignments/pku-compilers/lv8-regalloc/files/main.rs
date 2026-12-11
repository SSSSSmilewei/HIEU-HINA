use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();
    let header: Vec<i64> = lines.next().unwrap().unwrap().split_whitespace().map(|s| s.parse().unwrap()).collect();
    let (k, n) = (header[0] as usize, header[1] as usize);
    let mut a: Vec<(i64, i64, i64)> = Vec::new();
    for _ in 0..n {
        let p: Vec<i64> = lines.next().unwrap().unwrap().split_whitespace().map(|s| s.parse().unwrap()).collect();
        a.push((p[0], p[1], p[2]));
    }
    let _ = k;
    // TODO: 线性扫描寄存器分配。
    for iv in &a {
        println!("{} -> TODO", iv.0);
    }
}
