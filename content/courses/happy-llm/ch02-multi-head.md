# 多头注意力

> 来源：《Happy-LLM：从零开始的大语言模型原理与实践教程》（中文原著），作者 宋志学、邹雨衡等及 [Datawhale 开源社区](https://github.com/datawhalechina/happy-llm)，许可协议 CC BY-NC-SA 4.0（署名—非商业性使用—相同方式共享）。海纳协会做了拆页和排版转换，图片转存站内，省略了参考文献等内容。

## 2.1.6 多头注意力

注意力机制可以实现并行化与长期依赖关系拟合，但一次注意力计算只能拟合一种相关关系，单一的注意力机制很难全面拟合语句序列里的相关关系。因此 Transformer 使用了多头注意力机制（Multi-Head Attention），即同时对一个语料进行多次注意力计算，每次注意力计算都能拟合不同的关系，将最后的多次结果拼接起来作为最后的输出，即可更全面深入地拟合语言信息。

在原论文中，作者也通过实验证实，多头注意力计算中，每个不同的注意力头能够拟合语句中的不同信息，如图2.4所示：

![图2.4 多头注意力机制](/learn/happy-llm/img/2-1-3.webp)

**图2.4 多头注意力机制**

​上层与下层分别是两个注意力头对同一段语句序列进行自注意力计算的结果，可以看到，对于不同的注意力头，能够拟合不同层次的相关信息。通过多个注意力头同时计算，能够更全面地拟合语句关系。

事实上，所谓的多头注意力机制其实就是将原始的输入序列进行多组的自注意力处理；然后再将每一组得到的自注意力结果拼接起来，再通过一个线性层进行处理，得到最终的输出。我们用公式可以表示为：

$$
\mathrm{MultiHead}(Q, K, V) = \mathrm{Concat}(\mathrm{head_1}, ...,
\mathrm{head_h})W^O    \\
    \text{where}~\mathrm{head_i} = \mathrm{Attention}(QW^Q_i, KW^K_i, VW^V_i)
$$

其最直观的代码实现并不复杂，即 n 个头就有 n 组3个参数矩阵，每一组进行同样的注意力计算，但由于是不同的参数矩阵从而通过反向传播实现了不同的注意力结果，然后将 n 个结果拼接起来输出即可。

但上述实现时空复杂度均较高，我们可以通过矩阵运算巧妙地实现并行的多头计算。其核心思路是：多头注意力本可以为每个头分别定义一组 $n_{embd}\times d_{head}$ 的投影矩阵，再将各头结果拼接。设输入向量为 $x$，第 $i$ 个头的权重为 $W_i$，其中 $h$ 为头数，$d_{head}=d_{model}/h$，则根据矩阵乘法的分配律：

$$
[xW_1, xW_2, \dots, xW_h] = x[W_1 \mid W_2 \mid \dots \mid W_h]
$$

因此可以把每个头的权重横向拼成一个 $n_{embd}\times d_{model}$ 的大矩阵，只做一次线性变换，再按头数 reshape。具体实现可以参考下列代码：

```python
import torch
import math
from torch import nn
from dataclasses import dataclass
import torch.nn.functional as F

@dataclass
class ModelArgs:
    n_embd: int # 嵌入维度
    n_heads: int # 头数
    dim: int # 模型维度
    dropout: float
    max_seq_len: int
    vocab_size: int
    block_size: int
    n_layer: int
    bos_token_id: int = 0  # 与词表中的起始符对应

class MultiHeadAttention(nn.Module):

    def __init__(self, args: ModelArgs, is_causal=False):
        # 构造函数
        # args: 配置对象
        super().__init__()
        # 隐藏层维度必须是头数的整数倍，因为后面我们会将输入拆成头数个矩阵
        assert args.dim % args.n_heads == 0
        # 每个头的维度，等于模型维度除以头的总数。
        self.head_dim = args.dim // args.n_heads
        self.n_heads = args.n_heads

        # Wq、Wk、Wv 的权重矩阵形状均为 n_embd x dim。
        # 多头注意力本可以为每个头分别定义 n_embd x head_dim 的权重矩阵，
        # 再把各头输出拼接；但由矩阵乘法的分配律：
        #   [xW_1, xW_2, ..., xW_h] = x[W_1 | W_2 | ... | W_h]
        # 因此可以把 h 个头的权重横向拼成一个 n_embd x dim 的大矩阵，
        # 只做一次线性变换，再 reshape 成 h 个头。
        # 所以这里的每个 Linear 等价于 h 个小权重矩阵的横向拼接。
        self.wq = nn.Linear(args.n_embd, self.n_heads * self.head_dim, bias=False)
        self.wk = nn.Linear(args.n_embd, self.n_heads * self.head_dim, bias=False)
        self.wv = nn.Linear(args.n_embd, self.n_heads * self.head_dim, bias=False)
        # 输出权重矩阵，输出与残差流相连，维度需与 n_embd 一致（head_dim = dim / n_heads）
        self.wo = nn.Linear(self.n_heads * self.head_dim, args.n_embd, bias=False)
        # 注意力的 dropout
        self.attn_dropout = nn.Dropout(args.dropout)
        # 残差连接的 dropout
        self.resid_dropout = nn.Dropout(args.dropout)
        self.is_causal = is_causal

        # 创建一个上三角矩阵，用于遮蔽未来信息
        # 注意，因为是多头注意力，Mask 矩阵比之前我们定义的多一个维度
        if is_causal:
            mask = torch.full((1, 1, args.max_seq_len, args.max_seq_len), float("-inf"))
            mask = torch.triu(mask, diagonal=1)
            # 注册为模型的缓冲区
            self.register_buffer("mask", mask)

    def forward(self, q: torch.Tensor, k: torch.Tensor, v: torch.Tensor):

        # 交叉注意力中，Q 来自 Decoder，K 和 V 来自 Encoder，长度可以不同。
        bsz, q_len, _ = q.shape
        kv_len = k.size(1)
        if k.size(0) != bsz or v.shape[:2] != k.shape[:2]:
            raise ValueError("Q、K、V 的批次大小须一致，K 和 V 的序列长度须相同")

        # 投影保留各自的序列长度 T，Q 的 T 为 q_len，K、V 的 T 为 kv_len。
        xq, xk, xv = self.wq(q), self.wk(k), self.wv(v)

        # 将 Q、K、V 拆分成多头，维度为 (B, T, n_head, dim // n_head)，然后交换维度，变成 (B, n_head, T, dim // n_head)
        # 因为在注意力计算中我们是取了后两个维度参与计算
        # 为什么要先按B*T*n_head*C//n_head展开再互换1、2维度而不是直接按注意力输入展开，是因为view的展开方式是直接把输入全部排开，
        # 然后按要求构造，可以发现只有上述操作能够实现我们将每个头对应部分取出来的目标
        xq = xq.view(bsz, q_len, self.n_heads, self.head_dim)
        xk = xk.view(bsz, kv_len, self.n_heads, self.head_dim)
        xv = xv.view(bsz, kv_len, self.n_heads, self.head_dim)
        xq = xq.transpose(1, 2)
        xk = xk.transpose(1, 2)
        xv = xv.transpose(1, 2)

        # 注意力计算
        # 每个查询位置都对所有键计算分数，得到 (B, nh, q_len, kv_len)。
        scores = torch.matmul(xq, xk.transpose(2, 3)) / math.sqrt(self.head_dim)
        # 掩码自注意力必须有注意力掩码
        if self.is_causal:
            assert hasattr(self, 'mask')
            # 这里截取到序列长度，因为有些序列可能比 max_seq_len 短
            scores = scores + self.mask[:, :, :q_len, :kv_len]
        # 沿键所在的最后一维计算 softmax
        scores = F.softmax(scores.float(), dim=-1).type_as(xq)
        # 做 Dropout
        scores = self.attn_dropout(scores)
        # 用注意力权重对 V 加权求和，得到 (B, nh, q_len, hs)。
        output = torch.matmul(scores, xv)

        # 恢复时间维度并合并头。
        # 将多头的结果拼接成 (B, q_len, dim)，保留查询序列的长度。
        # contiguous 函数用于重新开辟一块新内存存储，因为Pytorch设置先transpose再view会报错，
        # 因为view直接基于底层存储得到，然而transpose并不会改变底层存储，因此需要额外存储
        output = output.transpose(1, 2).contiguous().view(bsz, q_len, -1)

        # 最终投影回残差流。
        output = self.wo(output)
        output = self.resid_dropout(output)
        return output
```
