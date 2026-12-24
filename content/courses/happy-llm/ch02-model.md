# 一个完整的 Transformer

> 来源：《Happy-LLM：从零开始的大语言模型原理与实践教程》（中文原著），作者 宋志学、邹雨衡等及 [Datawhale 开源社区](https://github.com/datawhalechina/happy-llm)，许可协议 CC BY-NC-SA 4.0（署名—非商业性使用—相同方式共享）。海纳协会做了拆页和排版转换，图片转存站内，省略了参考文献等内容。

## 2.3.3 一个完整的 Transformer

上述所有组件，按照图2.7所示的 Transformer 结构拼接起来就是一个完整的 Transformer 模型了：

![图2.7 Post-Norm Transformer 模型结构](/learn/happy-llm/img/2-3-1.webp)

**图2.7 Post-Norm Transformer 模型结构**

但需要注意的是，图2.7是原论文《Attention is all you need》的配图，LayerNorm 层放在了 Attention 层后面，也就是“Post-Norm”结构；而在其发布的源代码中，LayerNorm 层是放在 Attention 层前面的，也就是“Pre-Norm”结构。考虑到目前 LLM 一般采用“Pre-Norm”结构（可以使 loss 更稳定），本文在实现时也采用“Pre-Norm”结构。为了更直观地对比两种结构，图2.8给出了对应的 Pre-Norm Transformer 示意图：

![图2.8 Pre-Norm Transformer 模型结构（⊕ 表示残差相加）](/learn/happy-llm/img/2-3-2.webp)

**图2.8 Pre-Norm Transformer 模型结构（⊕ 表示残差相加）**

用一个英译中任务来理解图2.8，假设要把 “Thank you very much” 翻译成“非常感谢你”。Encoder 读入完整的英文源序列。Decoder 通过交叉注意力读取 Encoder 的输出，同时根据已经读到的中文前缀预测下一个词。

训练时，我们把目标序列右移一位作为 Decoder 的输入，这就是图中的 Outputs (shifted right)。用 `<bos>` 表示起始符，`<eos>` 表示结束符，四个预测位置的对应关系如下。

| 位置 | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| Decoder 输入 | `<bos>` | 非常 | 感谢 | 你 |
| 预测标签 | 非常 | 感谢 | 你 | `<eos>` |

例如，第 2 个位置应该预测“感谢”。由于因果掩码的限制，这个位置只能看到 `<bos>` 和“非常”。右移和掩码配合使用，就能在一次前向计算中同时训练这四个位置。

基于之前所实现过的组件，我们实现完整的 Transformer 模型：

```python
class Transformer(nn.Module):
    '''整体模型'''
    def __init__(self, args):
        super().__init__()
        # 必须输入词表大小和 block size
        assert args.vocab_size is not None
        assert args.block_size is not None
        self.args = args
        self.transformer = nn.ModuleDict(dict(
            wte = nn.Embedding(args.vocab_size, args.n_embd),
            wpe = PositionalEncoding(args),
            drop = nn.Dropout(args.dropout),
            encoder = Encoder(args),
            decoder = Decoder(args),
        ))
        # 最后的线性层，输入是 n_embd，输出是词表大小
        self.lm_head = nn.Linear(args.n_embd, args.vocab_size, bias=False)

        # 初始化所有的权重
        self.apply(self._init_weights)

        # 查看所有参数的数量
        print("number of parameters: %.2fM" % (self.get_num_params()/1e6,))

    '''统计所有参数的数量'''
    def get_num_params(self, non_embedding=False):
        # non_embedding: 是否统计 embedding 的参数
        n_params = sum(p.numel() for p in self.parameters())
        # 如果不统计 embedding 的参数，就减去
        if non_embedding:
            n_params -= self.transformer.wte.weight.numel()
        return n_params

    '''初始化权重'''
    def _init_weights(self, module):
        # 线性层和 Embedding 层初始化为正则分布
        if isinstance(module, nn.Linear):
            torch.nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if module.bias is not None:
                torch.nn.init.zeros_(module.bias)
        elif isinstance(module, nn.Embedding):
            torch.nn.init.normal_(module.weight, mean=0.0, std=0.02)
    
    def _embed(self, ids):
        # 对词嵌入与位置编码相加后的结果应用 Dropout
        return self.transformer.drop(self.transformer.wpe(self.transformer.wte(ids)))

    def forward(self, idx, targets=None, *, decoder_input_ids=None):
        """idx 是源序列，targets 是预测标签，decoder_input_ids 是目标前缀。"""
        if idx.ndim != 2 or not 0 < idx.size(1) <= self.args.block_size:
            raise ValueError("源序列形状应为 (B, S)，且 1 <= S <= block_size")
        if targets is not None and (targets.ndim != 2 or targets.size(0) != idx.size(0)):
            raise ValueError("targets 应为与源序列批次大小相同的二维张量")

        if decoder_input_ids is None:
            # 推理从起始符开始。训练时将标签右移一位，避免模型看到要预测的词。
            bos = idx.new_full((idx.size(0), 1), self.args.bos_token_id)
            decoder_input_ids = bos
            if targets is not None:
                # -1 只用于忽略损失，不能作为词表索引。
                prefix = targets[:, :-1]
                prefix = prefix.masked_fill(prefix == -1, self.args.bos_token_id)
                decoder_input_ids = torch.cat([bos, prefix], dim=1)

        if decoder_input_ids.ndim != 2 or decoder_input_ids.size(0) != idx.size(0):
            raise ValueError("Decoder 输入应为与源序列批次大小相同的二维张量")
        if not 0 < decoder_input_ids.size(1) <= min(self.args.block_size, self.args.max_seq_len):
            raise ValueError("Decoder 输入不能为空，且不能超过位置编码或因果掩码的长度")
        if targets is not None and targets.shape != decoder_input_ids.shape:
            raise ValueError("targets 与 Decoder 输入必须逐位置对齐")

        # 两个序列共享嵌入层，各自从位置 0 开始编码。
        enc_out = self.transformer.encoder(self._embed(idx))
        x = self.transformer.decoder(self._embed(decoder_input_ids), enc_out)

        if targets is not None:
            # 训练阶段，如果我们给了 targets，就计算 loss
            # 每个 Decoder 位置预测一个词，输出形状为 (B, T, vocab_size)
            logits = self.lm_head(x)
            # 再跟 targets 计算交叉熵
            loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)), targets.reshape(-1), ignore_index=-1)
        else:
            # 推理阶段，我们只需要 logits，loss 为 None
            # 取 -1 是只取序列中的最后一个作为输出
            logits = self.lm_head(x[:, [-1], :])  # note: using list [-1] to preserve the time dim
            loss = None

        return logits, loss
```

这里的 `get_num_params` 用于统计参数量，`_init_weights` 用于初始化权重。Encoder 和 Decoder 共用词表，分别调用 `_embed` 加入各自的位置编码。下面用一个小词表运行前面的翻译示例。配套的 [transformer.py](https://github.com/datawhalechina/happy-llm/blob/main/docs/chapter2/code/transformer.py) 只需安装 PyTorch 即可离线运行。

```python
# 用一个小词表演示英译中的输入和输出，无需下载分词器或补齐长度。
vocab = ["<bos>", "<eos>", "Thank", "you", "very", "much", "非常", "感谢", "你"]
args = ModelArgs(n_embd=16, n_heads=2, dim=16, dropout=0.1, max_seq_len=8,
                 vocab_size=len(vocab), block_size=8, n_layer=2, bos_token_id=0)
model = Transformer(args)
src = torch.tensor([[2, 3, 4, 5, 1]])   # Thank you very much <eos>
tgt = torch.tensor([[0, 6, 7, 8, 1]])   # <bos> 非常 感谢 你 <eos>
decoder_input_ids = tgt[:, :-1]
targets = tgt[:, 1:]
logits, loss = model(src, targets, decoder_input_ids=decoder_input_ids)
print("训练时各位置的 logits 形状", logits.shape, "交叉熵", loss.item())

# 模型尚未训练，这里只演示给定前缀后如何预测下一个词。
model.eval()
with torch.no_grad():
    next_logits, _ = model(src, decoder_input_ids=tgt[:, :2])  # <bos> 非常
    print("下一词的 logits 形状", next_logits.shape)
```

源序列有 5 个 token，Decoder 输入有 4 个 token，词表大小为 9。因此训练时的 logits 形状为 `(1, 4, 9)`。每个位置的 logits 都与对应的标签计算交叉熵。也可以直接调用 `model(src, targets)`，模型会在标签前加上 `bos_token_id` 并去掉最后一个标签，得到同样的 Decoder 输入。若标签中的 `-1` 表示忽略损失，自动右移时会用起始符替代它。若要保留这些位置的原词作为上下文，请显式传入 `decoder_input_ids`。

推理时，`model(src)` 从起始符开始预测第一个词。把已经生成的前缀通过 `decoder_input_ids` 传入，就可以继续预测下一个词。此时只返回最后一个位置的 logits，形状为 `(1, 1, 9)`，损失为 `None`。示例使用随机初始化的权重，只演示计算过程。

经过上述步骤，我们就可以从零“手搓”一个完整的、可计算的 Transformer 模型。限于本书主要聚焦在 LLM，在本章，我们就不再详细讲述如何训练 Transformer 模型了；在后文中，我们将类似地从零“手搓”一个 LLaMA 模型，并手把手带大家训练一个属于自己的 Tiny LLaMA。
