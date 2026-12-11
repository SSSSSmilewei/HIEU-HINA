package main

// 实验 2 · 多数派匹配与 commitIndex 推进（raft-commit）
//
// 你是 Leader（当前任期 T），日志共 L 条。你已经知道每个 Follower 的 matchIndex
// （和 Leader 日志匹配到的最高下标）。按 Figure 2 的 Leader 规则推进 commitIndex：
//
//   对 N 从 L 往 C+1 找：如果「多数派的服务器」（Leader 自己算一个）的日志长度都覆盖到 N，
//   并且我第 N 条的任期 == 当前任期 T，就把 commitIndex 推到 N 并停止。
//   找不到这样的 N 时 commitIndex 不动。
//
// 注意第二条：来自旧任期的条目即使已经复制到多数派，也不能直接提交——
// 这是 Raft 论文 Figure 8 的场景，也是这道题最重要的考点。
//
// 输入：第一行 T（案例数）。每案例 3 行：
//      第一行 3 个整数 S T C（服务器总数 S 含 Leader，3 ≤ S ≤ 7；T 当前任期；C 当前 commitIndex，0 ≤ C ≤ L）；
//      第二行 1 个整数 L 和 L 个整数（Leader 日志第 1..L 条的任期）；
//      第三行 S-1 个整数（每个 Follower 的 matchIndex，0 ≤ matchIndex ≤ L）。
// 输出：每案例一行：新的 commitIndex。
//
// TODO：补全多数派计算。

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
		var s, term, c int
		fmt.Fscan(in, &s, &term, &c)
		var l int
		fmt.Fscan(in, &l)
		log := make([]int, l)
		for i := 0; i < l; i++ {
			fmt.Fscan(in, &log[i])
		}
		match := make([]int, s-1)
		for i := range match {
			fmt.Fscan(in, &match[i])
		}
		_ = term
		// TODO: 从 L 往 C+1 找第一个「多数派覆盖 且 任期为当前任期」的 N。
		fmt.Fprintln(out, c)
	}
}
