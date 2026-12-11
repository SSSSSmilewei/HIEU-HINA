> 本页讲义由海纳协会依据 Stanford CS336 2026 春第 17 讲（Alignment - multimodality，Percy Liang 主讲）的公开材料编写：讲座 © 斯坦福 CS336 课程组（cs336.stanford.edu，MIT 许可），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P、官方可执行讲座见本条目链接。技术名词、公式与代码和官方材料一致，如有出入以官方原文为准。

## 第 17 讲：对齐三——多模态

语言只是世界的一个切面：用户会截一张报错图问「这怎么办」，医生会拿着片子问「这像不像骨折」。多模态对齐要解决两件事：让模型「看见」图像，并把视觉信息对齐进语言模型的语义空间。本讲从 CLIP 的对比学习讲起，经 ViT 与 LLaVA 的最小架构，到高分辨率切块与两阶段训练——这也是全课的收官讲。

### CLIP：对比式图文对齐

CLIP 的训练信号是数亿对「图片—文字描述」，双塔各编一边：图像编码器出一个向量，文本编码器出一个向量，配对的向量应当相近、不配对的应当远离。一个 batch 里 $N$ 对图文构成 $N \times N$ 的相似度矩阵：对角线是正样本对，其余全是负样本对。损失是**对称的 InfoNCE**——「图找文」与「文找图」两个方向的交叉熵取平均：

$$
\mathcal{L}_{\mathrm{CLIP}} = -\frac{1}{2N}\sum_{i=1}^{N}\left(\log \frac{\exp\!\left(\mathrm{sim}(I_i, T_i)/\tau\right)}{\sum_{j=1}^{N} \exp\!\left(\mathrm{sim}(I_i, T_j)/\tau\right)} + \log \frac{\exp\!\left(\mathrm{sim}(T_i, I_i)/\tau\right)}{\sum_{j=1}^{N} \exp\!\left(\mathrm{sim}(T_j, I_i)/\tau\right)}\right)
$$

$\tau$ 是温度。第一个对数项是「以第 $i$ 张图为查询、在 $N$ 段文本里做分类」的交叉熵，标签恰好是对角线；第二个对数项方向相反。训好的 CLIP 能零样本分类：把每个类别写成「a photo of a {类名}」编码成向量，和图像向量比谁最近。下面用两对向量实跑一遍对称 InfoNCE：

```python
# Toy CLIP: symmetric InfoNCE loss over N=2 image-text pairs (pure Python)
import math

I = [[1.0, 0.0], [0.0, 1.0]]    # image embeddings (one row per image)
T = [[0.9, 0.1], [0.1, 0.9]]    # text embeddings, correctly paired by row
tau = 0.5                       # temperature

def norm(v):
    d = math.sqrt(sum(x * x for x in v))
    return [x / d for x in v]

def clip_loss(I, T):            # symmetric InfoNCE
    I, T = [norm(v) for v in I], [norm(v) for v in T]
    s = [[sum(a * b for a, b in zip(i, t)) / tau for t in T] for i in I]  # cosine/tau
    def ce(rows, labels):       # cross-entropy of labels under softmax rows
        out = []
        for r, y in zip(rows, labels):
            m = max(r)
            out.append(m + math.log(sum(math.exp(v - m) for v in r)) - r[y])
        return out
    i2t = ce(s, range(len(I)))                              # image -> text direction
    t2i = ce([list(c) for c in zip(*s)], range(len(T)))     # text -> image direction
    return sum(i2t + t2i) / (2 * len(I))

print("aligned  :", round(clip_loss(I, T), 4))
print("mismatched:", round(clip_loss(I, T[::-1]), 4))        # texts swapped
```

配对正确时损失是 0.1577，把两段文本对调后升到 1.9246——对配错的惩罚按指数放大，这正是对比学习「拉近正样本、推开负样本」的机制。两个方向必须都算：只算「图找文」，「每段文本也找得到自己的图」就没人保证，另一个模态的几何约束不完整。

### ViT 与 LLaVA：把图喂给语言模型

ViT 把图当序列：一张 224×224 的图切成 16×16 共 256 个 14×14 像素的小块，每块展平后线性投影成一个向量——一个「视觉 token」；加上分类 token 后整串丢进标准 Transformer。除了一眼看全图（全局注意力），它和语言模型共用同一套架构与算子。

LLaVA 的配方极简：视觉塔用现成的 CLIP ViT，语言模型用现成的预训练模型，中间只训一个线性投影 $W$，把每个视觉特征 $h_v$ 映到词嵌入维度：$z_v = W h_v$。投影后的向量当作一串「视觉 token」插进对话文本的 token 序列，语言模型把它们当一门外语处理——预训练的知识两头都在，要学的只剩「视觉到语言」这一小截翻译。

分辨率是绕不开的账：336×336 的图在 ViT-L/14 下已经是 576 个视觉 token，高分辨率文档、多页截图再翻几倍，上下文和注意力开销都会爆。AnyRes（LLaVA-NeXT）的做法：把大图按行列切成若干块，每块单独过视觉塔，视觉 token 按网格顺序拼接，再补一张整体缩略图的总览 token——细节保留、空间顺序保留、数量可控（如 2×2 四块加总览共 5×576 = 2880 个视觉 token）。

### 两阶段训练：先对齐，再指令

LLaVA 的训练分两段。第一段对齐预训练：用几十万「图片—描述」对，冻结两座塔，只训线性投影，目标是让视觉 token「学会说词向量的语言」；第二段多模态指令微调：用强模型生成的「看图答题」式对话做 SFT，损失照第 15 讲的规矩只对回答部分算。第一段教「看」，第二段教「答」；跳过第一段直接上指令数据，投影层学不稳、幻觉更重。

### 常见坑

- **视觉 token 数量爆炸**：一张高分辨率图动辄数千 token，注意力开销按平方涨；要靠切块编码、池化或给每图设 token 预算，而不是硬塞整图。
- **单图假设**：训练数据多为一轮一图，模型没学过多图的相对位置与指代；用户连发几张图后「左图」「右图」全靠猜——训练里要显式放多图样本。
- **幻觉评估**：视觉语言模型爱描述图里没有的东西（物体幻觉），只测描述流畅度查不出来；要用 POPE 这类「图中到底有没有该物体」的探测式评估。
- **分辨率错配**：训练时 336×336、推理时塞 1024×1024，位置编码外推、视觉 token 分布全变；切块与缩放策略必须和训练一致。
- **贸然解冻视觉塔**：视觉塔背着 CLIP 学来的对齐知识，指令微调时全解冻容易灾难性遗忘；要么冻结，要么用小学习率单独调。

### 动手与自查

全课到这一讲收官：从第 1 讲的分词与语言建模，经架构、算力、扩展律、数据与评估，到这三讲的对齐——「从零构建大语言模型」的每一环都过了一遍。本条目练手题（[讲义 17 页面](/courses/cs336/learn/multimodality)）检查你是否读懂了本页：LLaVA 怎么把图喂给语言模型、AnyRes 怎么控制视觉 token。自查通过后，进入[结课考核](/courses/cs336/exam/exam-final)：限时测验，及格线 70%。
