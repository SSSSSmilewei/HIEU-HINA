# PretrainDataset 与 SFTDataset

> 来源：《Happy-LLM：从零开始的大语言模型原理与实践教程》（中文原著），作者 宋志学、邹雨衡等及 [Datawhale 开源社区](https://github.com/datawhalechina/happy-llm)，许可协议 CC BY-NC-SA 4.0（署名—非商业性使用—相同方式共享）。海纳协会做了拆页和排版转换，图片转存站内，省略了参考文献等内容。

## 5.3.3 Dataset

### PretrainDataset

在将数据送入到模型之前，我们还需要进行一些处理用于将文本数据转化为模型能够理解的Token。在这里我们使用的是Pytorch的Dataset类，用于加载数据集。我们定义了一个`PretrainDataset`类，用于加载已预处理好的数据集。我们继承了`torch.utils.data.IterableDataset`来定义该数据集，这使得我们可以更灵活、高效地处理数据。

```python
from torch.utils.data import Dataset

class PretrainDataset(Dataset):
    def __init__(self, data_path, tokenizer, max_length=512):
        super().__init__()
        self.data_path = data_path
        self.tokenizer = tokenizer
        self.max_length = max_length
        self.padding = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else 0
        # 预计算每行的起始字节偏移量
        self._offsets = []
        with open(data_path, 'rb') as f:
            self._offsets.append(0)
            while f.readline():
                self._offsets.append(f.tell())
        self._total_lines = len(self._offsets) - 1  # 最后一个 tell() 是 EOF

    def __len__(self):
        return self._total_lines

    def __getitem__(self, index: int):
        with open(self.data_path, 'rb') as f:
            f.seek(self._offsets[index])
            line = f.readline().decode('utf-8')
        sample = json.loads(line)
        text = f"{self.tokenizer.bos_token}{sample['text']}"
        input_id = self.tokenizer(text).data['input_ids'][:self.max_length]
        text_len = len(input_id)
        # 没满最大长度的剩余部分
        padding_len = self.max_length - text_len
        input_id = input_id + [self.padding] * padding_len
        # 0表示不计算损失
        loss_mask = [1] * text_len + [0] * padding_len

        input_id = np.array(input_id)
        X = np.array(input_id[:-1]).astype(np.int64)
        Y = np.array(input_id[1:]).astype(np.int64)
        loss_mask = np.array(loss_mask[1:]).astype(np.int64)
        return torch.from_numpy(X), torch.from_numpy(Y), torch.from_numpy(loss_mask)
```

如图 5.3 所示，`PretrainDataset` 将分词后的序列错开一位，取 `input_id[:-1]` 作为输入 `X`，取 `input_id[1:]` 作为预测目标 `Y`。预训练保留 `Y` 中的原始 token ID，`loss_mask` 与 `Y` 对齐，填充位置为 0。

![图5.3 预训练损失函数计算](/learn/happy-llm/img/5-pretrain-dataset.webp)

**图5.3 预训练损失函数计算**

例如，图中 9 个位置依次存放 `BOS` 和 8 个正文 token。模型根据 `[BOS, T1, …, T7]` 预测 `[T1, …, T8]`，对应的 8 个掩码值都是 1。如果正文只有 7 个 token，最后一个预测目标就变成了填充符，对应的掩码值为 0。

### SFTDataset

`SFTDataset` 会将一段多轮对话拼成一个序列。模型可以看到前面的对话内容，训练时只需要预测每轮助手的回复和结束符。

```python
class SFTDataset(Dataset):
    def __init__(self, data_path, tokenizer, max_length=512):
        super().__init__()
        self.data_path = data_path
        self.tokenizer = tokenizer
        self.max_length = max_length
        self.padding = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else 0
        self._offsets = []
        with open(data_path, 'rb') as f:
            self._offsets.append(0)
            while f.readline():
                self._offsets.append(f.tell())
        self._total_lines = len(self._offsets) - 1 

    def __len__(self):
        return self._total_lines

    def generate_loss_mask(self, input_ids):
        # 生成 loss mask, 0 表示不计算损失, 1 表示计算损失
        mask = [0] * len(input_ids)
        a_sequence = self.tokenizer("<|im_start|>assistant\n")['input_ids']  # <|im_start|>assistant\n
        a_length = len(a_sequence)
        n = len(input_ids)
        i = 0
        
        while i <= n - a_length:
            # 检查当前位置是否匹配目标子序列
            match = True
            for k in range(a_length):
                if input_ids[i + k] != a_sequence[k]:
                    match = False
                    break
            if match:
                # 从子序列结束的位置开始查找第一个 4 (eos_token_id)
                j = None
                for idx in range(i + a_length, n):
                    if input_ids[idx] == self.tokenizer.eos_token_id:
                        j = idx
                        break
                if j is not None:
                    start = i + a_length
                    end = j  # 结束位置设为j（包含4）
                    # 标记区间为1（包括start到end）
                    if start <= end:
                        for pos in range(start, end + 1):
                            if pos < len(mask):
                                mask[pos] = 1
                # 跳过当前子序列，避免重叠匹配
                i += a_length
            else:
                i += 1
        return mask

    def __getitem__(self, index: int):
        with open(self.data_path, 'rb') as f:
            f.seek(self._offsets[index])
            line = f.readline().decode('utf-8')
        sample = json.loads(line)
        text = self.tokenizer.apply_chat_template(sample, tokenize=False, add_generation_prompt=False)
        input_id = self.tokenizer(text).data['input_ids'][:self.max_length]
        text_len = len(input_id)
        # 在真实 token 上生成 mask，避免把 padding 的 eos/pad id 当成回复结束符。
        loss_mask = self.generate_loss_mask(input_id)
        # 没满最大长度的剩余部分
        padding_len = self.max_length - text_len
        input_id = input_id + [self.padding] * padding_len
        # padding 位置不参与损失。
        loss_mask = loss_mask + [0] * padding_len

        input_id = np.array(input_id)
        X = np.array(input_id[:-1]).astype(np.int64)
        Y = np.array(input_id[1:]).astype(np.int64)
        loss_mask = np.array(loss_mask[1:]).astype(np.int64)
        # 填充和 <|im_end|> 共用 ID。按位置忽略非监督标签，保留助手回复的结束符。
        Y[loss_mask == 0] = -100
        return torch.from_numpy(X), torch.from_numpy(Y), torch.from_numpy(loss_mask)
```

多轮对话中，`generate_loss_mask` 会查找每个 `<|im_start|>assistant\n`，将它后面的回复正文和紧随其后的 `<|im_end|>` 标为 1。遇到被截断、缺少结束符的回复时，这一轮的掩码保持为 0。先生成掩码再填充，可以避免把填充符当成回复的结束符。

![图5.4 SFT 损失函数计算](/learn/happy-llm/img/5-sftdataset.webp)

**图5.4 SFT 损失函数计算**

图 5.4 中，蓝色方格表示助手回复，黄色方格表示对应的监督位置。和预训练一样，SFT 也将输入和预测目标错开一位。随后只把灰色位置对应的标签 `Y` 改为 `-100`，输入 `X` 仍然保留完整的上下文。

为什么要改标签？`tokenizer_k` 的填充符和 `<|im_end|>` 都用 ID 4。如果交叉熵忽略所有 ID 4，回复结束符的损失就会被清零，之后再乘 `loss_mask` 也无法恢复。用 `-100` 标记不参与监督的位置后，5.1.6 节的 `forward` 就能保留助手回复末尾的 ID 4，让模型学习何时结束回答。
