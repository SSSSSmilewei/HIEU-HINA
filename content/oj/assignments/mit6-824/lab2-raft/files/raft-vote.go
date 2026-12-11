package main

// 实验 2 · RequestVote 投票判定（raft-vote）
//
// 你是 Raft 集群里的一台服务器，收到一个 RequestVote RPC。按 Raft 论文 Figure 2
// 「RequestVote 的接收方实现」判定这一票给不给，并给出你的当前任期（RPC 之后）。
//
// 规则（按 Figure 2）：
//   1. 候选人的任期 ct < 我的当前任期 mt：拒绝；任期不变。
//   2. ct > mt：先把我的任期抬到 ct（旧任期里投过的票作废，votedFor 清空）。
//   3. 只有当「我这个任期还没投过票（vf=-1）或已经投给这个候选人（vf=0）」
//      且「候选人的日志至少和我一样新」时才投票：
//      日志新旧 = 比较各自最后一条日志：(clt, cli) 与 (mlt, mli)——
//      候选人最后一条任期更大 → 更新；任期相同且索引 ≥ 我的 → 更新。
//
// 输入：第一行 T（案例数）。每案例一行 7 个整数：
//      ct clt cli mt vf mlt mli
//      （ct 候选人任期；clt/cli 候选人最后一条日志的任期/下标；
//        mt 我的当前任期；vf 我的投票状态：-1 未投、0 已投给该候选人、1 已投给别人；
//        mlt/mli 我最后一条日志的任期/下标。下标从 1 起，空日志时 (任期, 下标) = (0, 0)。）
// 输出：每案例一行 "GRANT t" 或 "DENY t"，t 是 RPC 处理完后我的当前任期。
//
// TODO：补全判定逻辑。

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
		var ct, clt, cli, mt, vf, mlt, mli int
		fmt.Fscan(in, &ct, &clt, &cli, &mt, &vf, &mlt, &mli)
		_ = ct
		_ = clt
		_ = cli
		_ = mt
		_ = vf
		_ = mlt
		_ = mli
		// TODO: 按 Figure 2 判定 GRANT / DENY，并算出新的当前任期。
		fmt.Fprintln(out, "DENY 0")
	}
}
