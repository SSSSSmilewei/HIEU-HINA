> 本页讲义由海纳协会依据 Stanford CS336 2026 春第 1 讲（Overview, tokenization，Percy Liang 主讲）的公开材料编写：讲座 © 斯坦福 CS336 课程组（cs336.stanford.edu，MIT 许可），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P、官方可执行讲座见本条目链接。技术名词、公式与代码和官方材料一致，如有出入以官方原文为准。

## 第 1 讲：概述与分词

这一讲是全课的地图：先给「从零构建一个大语言模型」画出完整流水线（数据 → 分词 → 预训练 → 评估 → 对齐），然后立刻钻进第一个要亲手造的组件——分词器（tokenizer）。为什么从分词讲起？因为它是语言模型的「物理接口」：语料是字节流，模型消费的是 token 序列，中间的转换规则完全由你决定，而且它对下游效果的影响远超直觉。

### 语言建模在算什么

语言模型的训练目标只有一个：给定前文，预测下一个 token。形式上，对长度为 $T$ 的序列，我们最小化平均交叉熵损失

$$
\mathcal{L} = -\frac{1}{T}\sum_{t=1}^{T} \log p(x_t \mid x_{<t})
$$

损失降到 $L$ 后，模型的困惑度是 $\mathrm{PPL} = e^{L}$——直观上等于「每一步在多少个等效候选词里犹豫」。官方讲座反复用这个量串起全课：训练讲怎么把它降下来（架构、优化、数据），系统课讲怎么算得动它（FLOPs、显存、并行），评估讲怎么测得准它（基准、污染、面板）。

### 分词：把字节流变成 token 序列

文本在磁盘上就是字节串。直接按单字节（256 种）建模，序列会非常长，注意力是 $O(T^2)$ 的，长序列在算力上不划算；按整词建模，词表会爆炸且永远处理不了没见过的新词（OOV）。子词分词（subword tokenization）是两者的折中：常见词保留为整词，罕见词拆成子词片段，词表大小固定（几万到几十万），任何新字符串都能拼出来。

字节对编码（Byte-Pair Encoding，BPE）是最常用的学法，训练流程出乎意料地简单：

```python
# BPE training (byte-level): learn merges one round at a time
words = [(list(word_bytes), count) for word, count in corpus]  # initial symbols
merges = []
for _ in range(num_merges):
    pairs = Counter()
    for symbols, count in words:           # count adjacent pairs, weighted by frequency
        for i in range(len(symbols) - 1):
            pairs[(symbols[i], symbols[i + 1])] += count
    if not pairs:
        break
    best = min(pairs, key=lambda p: (-pairs[p], p))  # most frequent; ties -> lexicographic
    merges.append(best)
    for idx, (symbols, count) in enumerate(words):  # apply merge left-to-right
        out, i = [], 0
        while i < len(symbols):
            if i + 1 < len(symbols) and (symbols[i], symbols[i + 1]) == best:
                out.append(symbols[i] + symbols[i + 1]); i += 2
            else:
                out.append(symbols[i]); i += 1
        words[idx] = (out, count)
```

每一轮选出**语料中出现次数最多的相邻符号对**合并成一个新符号，重复直到学满 `num_merges` 个合并。官方作业 1 规定平票时取**字典序最小**的符号对——这不是数学要求，而是让所有人学出的词表逐位可复现（站内作业 1 第 1 题沿用同一约定）。

### 一个完整的例子

拿经典的 Sennrich 例子走一遍。语料里 `low` 出现 5 次、`lower` 2 次、`newest` 3 次、`widest` 1 次，初始全部拆成单字符：

```text
corpus:  low×5  lower×2  newest×3  widest×1
round 1: (l,o)×6 -> "lo"   now  lo w ×5 | lo w e r ×2 | n e w e s t ×3 | w i d e s t
round 2: (lo,w)×7 -> "low"  (e,s)×4 and (es,t)×4 tie; lexicographic (e,s) wins next
round 3: (e,s) -> "es"; round 4: (es,t) -> "est"
merges:  l o -> lo,  lo w -> low,  e s -> es,  es t -> est
encode "lowest" -> [low][est]  (apply merges in learned order, greedily left-to-right)
```

注意两个细节：第一，`low` 的两个字节对 `(l,o)` 计数时把 `lower` 里的也数进去了——频次按所有出现位置算；第二，编码 `lowest` 时按学到的合并顺序逐条应用，早学到的合并优先，这正是「贪心匹配」的正确姿势。

### 常见坑

- **空格去哪了**：真实实现用空格的变体（GPT-2 用 `Ġ` 表示词首空格），把空格显式编进 token；不做这一步，`hello world` 和 `helloworld` 会分不开。
- **特殊符号**：`<|endoftext|>` 这类特殊 token 优先级高于一切 BPE 合并，官方作业 1 要求先从语料里剔除特殊符号再训练。
- **平票不可复现**：不写死平票规则，同一份语料两次训练会得到不同词表——判题、复现、安全审计全都崩。
- **token 数 ≠ 字数 ≠ 词数**：中文一个汉字常拆成 1–3 个 token（UTF-8 三个字节），评估时按 token 算的损失和按「字」换算的困惑度不可直接比。
- **BPE 是压缩器**：它本质是对语料的贪心压缩，`num_merges` 越大压缩率越高、token 序列越短——算力预算和词表大小是一对要一起调的旋钮。

### 动手与自查

到作业台完成[作业 1 第 1 题「BPE 分词器——训练、合并与编码」](/workspace/cs336/a1-basics)：实现带平票规则的 BPE 训练与编码，四组用例（含隐藏）全过即算完成。本条目的练手题检查你是否读懂了本页：初始词表大小、频次统计口径、每轮的选对规则。
