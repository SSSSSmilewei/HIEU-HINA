package main

// 实验 2 · AppendEntries 一致性检查（raft-logmatch）
//
// 你是 Follower，收到 Leader 的 AppendEntries。按 Raft 论文 Figure 2 的接收方规则
// （外加实验指导里的「前缀匹配」实现方式）处理这条 RPC，给出接受/拒绝和你的最终日志。
//
// 处理规则：
//   1. 我的日志长度 FL < prevLogIndex P：拒绝（日志太短），日志不变。
//   2. 我的日志第 P 条的任期 != prevLogTerm PT：拒绝，日志不变。（P = 0 时无此检查：下标 0 是哨兵，任期恒为 0。）
//   3. 否则接受：设 k 为「双方一致的最大下标」——从 P 开始，只要我的第 k+1 条与
//      Leader 发来的对应条目任期相同就继续推进 k（k 最多到 min(FL, P+E)）。
//      我截断第 k+1 条及之后，再接上 Leader 发来的第 k+1..P+E 条；
//      如果我把 Leader 发来的 E 条全部比对完（k = P+E）且我还有更靠后的旧条目，保留它们。
//
// 输入：第一行 T。每案例：
//      第一行 3 个整数 P PT E（prevLogIndex、prevLogTerm、Leader 本次携带的条目数 E，0 ≤ E ≤ 50）；
//      第二行 E 个整数：Leader 第 P+1..P+E 条的任期；
//      第三行 1 个整数 FL 和 FL 个整数：我的日志第 1..FL 条的任期（0 ≤ FL ≤ 100）。
// 输出：每案例两行：第一行 "ACCEPT" 或 "REJECT"；第二行处理完后我的整条日志的任期序列（空日志输出空行）。
//
// TODO：补全一致性检查与日志修复。

import (
	"bufio"
	"fmt"
	"os"
)

func main() {
	in := bufio.NewReader(os.Stdin)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	var t int
	fmt.Fscan(in, &t)
	for ; t > 0; t-- {
		var p, pt, e int
		fmt.Fscan(in, &p, &pt, &e)
		entries := make([]int, e)
		for j := 0; j < e; j++ {
			fmt.Fscan(in, &entries[j])
		}
		var fl int
		fmt.Fscan(in, &fl)
		f := make([]int, fl+1)
		for i := 1; i <= fl; i++ {
			fmt.Fscan(in, &f[i])
		}
		_ = pt
		// TODO: 实现 Figure 2 的一致性检查与日志修复，输出 ACCEPT/REJECT 和最终日志。
		fmt.Fprintln(out, "REJECT")
		for i := 1; i <= fl; i++ {
			fmt.Fprintf(out, "%d", f[i])
			if i < fl {
				fmt.Fprint(out, " ")
			}
		}
		fmt.Fprintln(out)
	}
}
