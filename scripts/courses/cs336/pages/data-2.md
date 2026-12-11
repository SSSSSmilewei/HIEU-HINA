> 本页讲义由海纳协会依据 Stanford CS336 2026 春第 14 讲（Data (filtering, deduplication, mixing, synthetic data)，Percy Liang 主讲）的公开材料编写：讲座 © 斯坦福 CS336 课程组（cs336.stanford.edu，MIT 许可），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P、官方可执行讲座见本条目链接。技术名词、公式与代码和官方材料一致，如有出入以官方原文为准。

## 第 14 讲：数据二——过滤、去重、混合与合成数据

第 13 讲解决了「从哪里抓数据」；这一讲接着问「抓回来的怎么才能用」。原始 Common Crawl 里既有长文，也有导航栏、关键词堆砌、乱码和互相抄袭的镜像页。本讲把「洗数据」拆成四件事：质量过滤、去重（精确与近似各有一套武器）、数据混合与合成数据。

### 质量过滤：像不像一篇正经文章

Gopher 与 C4 的经典做法是一组启发式规则，逐条统计文档「像不像正经文章」：词数要落在合理区间（Gopher 要求 50 到 10 万词，太短是碎片、太长是机器生成的垃圾页）；平均词长要在 3–10 字符之间（过短是停用词堆砌，过长是关键词堆砌）；符号占比要低、重复行占比要小；C4 还要求含常见停用词、句子不以省略号结尾。规则便宜、可解释、可离线重放，是数据管线的标准起点。

```python
# Gopher-style heuristic quality filter (illustrative thresholds)
def passes_quality(doc: str) -> bool:
    words = doc.split()
    if not 50 <= len(words) <= 100_000:      # word count in a sane band
        return False
    mean_len = sum(len(w) for w in words) / len(words)
    if not 3 <= mean_len <= 10:              # average word length
        return False
    lines = [l for l in doc.split("\n") if l.strip()]
    if len(set(lines)) / max(len(lines), 1) < 0.7:   # at most 30% duplicate lines
        return False
    return True

doc_ok = " ".join("the quick brown fox jumps over the lazy dog" for _ in range(8))
print(passes_quality(doc_ok), passes_quality("lo rem lo rem lo rem " * 50))
```

这段脚手架代码对正常句子输出 True、对音节串输出 False，两个判断只花几条统计。另一路是困惑度过滤：在维基百科上训一个便宜的 5-gram 语言模型（KenLM），给每篇文档打分，只保留困惑度落在合理区间的文档——太高的像乱码，太低的像模板页。RefinedWeb 与 CCNet 都用了这类打分，它更能识别「词都对但不成句」的页面，代价是多训一个小模型。

### 去重：先精确，后近似

精确去重抓「逐字节相同」的副本：先归一化（小写化、去空白与标点），再对全文算哈希（如 MD5）放进集合，第二次见到就删。一篇文档一次哈希、一次查集合，代价近似常数，能扫净镜像站与转载页；但只要改动一个字符——加个页脚、换个排版——哈希就全变了，精确去重对「近重复」无能为力。

近似去重的主角是 MinHash。把文档切成带重叠的 k-词片段（shingle），文档就成了集合，两篇文档的相似度用 Jaccard 系数衡量：交集除以并集。两两比对是平方级的，MinHash 改为给每篇文档算「签名」：取若干个随机哈希函数，每个函数对文档所有片段的哈希值取最小。两篇文档签名中相同分量的比例，正是其 Jaccard 相似度的无偏估计——「最小值落进交集」的概率正比于交集占比。

```python
# MinHash in miniature: estimate Jaccard similarity from 3 hash functions
d1 = set(zip(s := "the quick brown fox jumps over the lazy dog".split(), s[1:]))
d2 = set(zip(t := "the quick brown fox leaps over the lazy dog".split(), t[1:]))

def h(shingle, a):
    x = sum((a ** i) * ord(c) for i, c in enumerate(" ".join(shingle)))
    return x % 10007                                   # deterministic "hash"

sig = lambda d: [min(h(s, a) for s in d) for a in (1, 2, 3)]   # 3-component signature
s1, s2 = sig(d1), sig(d2)
match = sum(x == y for x, y in zip(s1, s2))
print("signatures:", s1, s2)
print("estimate =", match / 3, " true Jaccard =", len(d1 & d2) / len(d1 | d2))
```

实跑这段脚本：两句话只差一个动词（jumps 换成 leaps），8 个词对片段交 6 并 10，真实 Jaccard 是 0.6；3 个哈希的签名是 [794, 891, 293] 与 [794, 813, 293]，3 个分量中 2 个相同，估计值 0.67——签名相同的比例确实落在相似度附近，只是 3 个哈希太粗，生产管线动辄几百上千个。

$$
\Pr[\text{candidate} \mid \text{similarity } s] = 1 - \left(1 - s^{r}\right)^{b}
$$

签名再长也答不了「哪些文档互为近邻」——两两配对仍是平方级。局部敏感哈希（LSH）把长度 $k$ 的签名切成 $b$ 条带、每带 $r$ 行：两篇文档只要**任意一条带完全相同**就成为候选对，再送去精确比对。上式给出相似度为 $s$ 的文档对被召回的概率：3 个哈希按 $b=3$、$r=1$ 切带时，相似度 $0.6$ 的一对被召回的概率是 $1-0.4^{3}\approx 0.936$，而无关文档对（$s\approx 0$）几乎不进候选池——平方检索被压到接近线性。

### 数据混合：配比是一门实验科学

过滤与去重之后，语料按来源分成组元：网页、代码、维基百科、书籍、数学、对话……预训练语料就是这些组元按权重采样的混合物，配比直接决定模型会什么、忘什么。在大模型上扫配比烧不起，通行做法是先在小的代理模型上试：DoReMi 训一组小模型学出各领域权重再放大到正式训练；RegMix 把「组元权重 → 验证损失」当回归问题解。一句话：配比不是拍脑袋，但也没有闭式解——它是小模型跑出来的实验科学。

### 合成数据与课程学习

高质量人写文本的存量总有上限，于是有两条延长数据生命周期的路。其一是合成数据：让强模型生成指令回答、数学推导、代码，过滤后混入语料；对模型能自我供给的领域（如数学）尤其划算，但「模型吃自己产出」的循环不加节制会逐代劣化（模型坍缩）。其二是课程学习：按难度或学科给数据排序，先易后难、先通用后专业；直觉诱人，但在预训练规模上增益至今没有定论，官方讲座把它作为开放问题介绍。

### 常见坑

- **过滤规则带着偏差**：Gopher 式规则按「标准英语散文」校准，非裔美式英语等方言、口语转录、诗歌会被系统性判为低质量——过滤删掉的不只是垃圾，还有少数群体的语言；后续工作改用「回读率」等更公平的信号补救。
- **过度去重伤多样性**：新闻通稿、法条、菜谱这类「本该重复」的文本被近似去重成片删掉，模型见过的事实面反而变窄；阈值要按「删重复保多样」调，不是越狠越好。
- **英文中心的规则伤多语言**：停用词表、词长区间、词数下限都按英文调，中文（没有空格分词）、代码（短 token、无停用词）会被直接误杀；各语言要各配一套阈值。
- **哈希前忘了归一化**：同一段文字差一个空格、大小写不同就漏网；必须先归一化再哈希，否则「去重率」是虚的。
- **合成数据循环不加节制**：模型自产自销的文本代代相传，长尾事实逐代丢失、风格逐代趋同；要设比例上限，并保留人写语料作锚点。

### 动手与自查

到作业台完成[作业 4：Data——精确去重、MinHash 近似去重与质量过滤](/workspace/cs336/a4-data)的三道题：exact-dedup（归一化后哈希）、minhash-dedup（签名与 LSH 带状检索）、quality-filter（启发式规则表）。本条目练手题（[讲义 14 页面](/courses/cs336/learn/data-2)）检查你是否读懂了本页：两类去重各抓什么、Gopher 式过滤靠什么、配比怎么定。
