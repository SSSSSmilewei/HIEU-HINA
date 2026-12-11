package main

// 实验 3 · 线性化顺序判定（kv-linearize）
//
// 官方 Lab 4 用 linearizability 检查器判服务是否线性一致；这道题把判定器拆开：
// 给你一段并发历史（每个操作有起止时刻）和一个候选的线性化顺序，判定它是否合法。
//
// 合法的线性化顺序要同时满足两组条件：
//   1) 顺序语义：把顺序模拟一遍，每个 key 的初始值是 "0"；写（W）更新 key 的值；
//      每个读（R）声明的返回值，必须等于顺序里它前面最后一次写下的值（没有写过就是 "0"）。
//   2) 实时约束（real-time order）：顺序里第 i 个操作要能安排在它的 [start, end] 区间里的
//      某个时刻，且这些时刻沿顺序单调不减。判定的贪心做法：
//      at = max(上一个操作的时刻, start)；若 at > end 则这个顺序不合法；否则把「上一时刻」更新为 at。
//
// 输入：第一行 T（案例数）。每案例：
//      第一行 1 个整数 n（操作数，1 ≤ n ≤ 200）；
//      接下来 n 行，每行 5 个字段：id typ key val start end
//      （id 是 1..n 的编号、顺序不定；typ 是 R 或 W；key 是小写字母/数字串；
//        R 的 val 是它声明的返回值、W 的 val 是写入的值；start < end，整数时刻，0 ≤ start ≤ 10^9）；
//      最后一行 n 个整数：候选线性化顺序（用 id 表示）。
// 输出：每案例一行 "VALID" 或 "INVALID"。
//
// TODO：补全两组检查。

import (
	"bufio"
	"fmt"
	"os"
)

type op struct {
	typ       string
	key, val string
	start, en int
}

func main() {
	in := bufio.NewReader(os.Stdin)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	var t int
	fmt.Fscan(in, &t)
	for ; t > 0; t-- {
		var n int
		fmt.Fscan(in, &n)
		ops := make([]op, n+1)
		for i := 1; i <= n; i++ {
			var id int
			fmt.Fscan(in, &id)
			fmt.Fscan(in, &ops[id].typ, &ops[id].key, &ops[id].val, &ops[id].start, &ops[id].en)
		}
		order := make([]int, n)
		for i := range order {
			fmt.Fscan(in, &order[i])
		}
		// TODO: 1) 按顺序模拟读写检查返回值；2) 贪心安排时刻检查实时约束。
		fmt.Fprintln(out, "INVALID")
	}
}
