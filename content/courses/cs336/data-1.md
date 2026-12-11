> 本页讲义由海纳协会依据 Stanford CS336 2026 春第 13 讲（Data (sources, datasets)，Percy Liang 主讲）的公开材料编写：讲座 © 斯坦福 CS336 课程组（cs336.stanford.edu，MIT 许可），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P、官方可执行讲座见本条目链接。技术名词、公式与代码和官方材料一致，如有出入以官方原文为准。

## 第 13 讲：数据一——来源、语料库与许可

缩放定律给的是「该喂多少 token」，本讲回答「token 从哪来、能不能用」。预训练数据的三个基本问题——体量够不够、质量高不高、法律上站不站得住——分别对应本讲的三站：网页抓取的 Common Crawl、Wikipedia 与代码这类精选源，以及把它们组织起来的公开数据集。许可证不是脚注：两个最好用的精选源都带「相同方式共享」条款，这直接决定了你能拿模型做什么。

### Common Crawl：体量巨大但浑身噪音

Common Crawl 是一家非营利组织，从 2008 年起持续抓取网页并免费开放，语料已达 PB 级，按月发布快照（命名形如 CC-MAIN-2026-47）。每份快照对同一批页面存三种格式：WARC 存原始 HTTP 响应（含完整 HTML 源码），WAT 存抽取出的元数据，WET 存官方管线粗抽的纯文本。

要把 Common Crawl 用作预训练数据，问题在质量：网页快照混着模板、导航、广告、机器生成的垃圾页与海量重复。所以没有任何现代数据集「直接用」Common Crawl——清一色是「Common Crawl + 清洗管线」：RefinedWeb 的作者发现官方 WET 文件残留导航菜单等噪音，宁可从 WARC 里用 trafilatura 重新抽取正文，这条「重抽取」路线此后成了行业默认。

### 精选源：Wikipedia、StackExchange、书籍与代码

「精选」（curated）指体量小、密度高、质量可控的来源。Wikipedia 是其中最干净的：定期转储、多语言、正文规整，授权为 CC BY-SA。StackExchange 是高质量问答，按投票分筛后尤其有价值，授权同样是 CC BY-SA——注意这两个最好用的源都带「相同方式共享」条款，详见文末常见坑。书籍有两面：公版书（Gutenberg）尽管用，而 Books3 这类从盗版书库搬来的语料版权敏感，The Pile 与 LLaMA 都曾收录 Books3，如今是数据诉讼的常客。代码来自 GitHub，惯例是按许可过滤：LLaMA 只保留 Apache、BSD、MIT 宽松许可的仓库。

「精选 + 网页」怎么配？LLaMA 论文的混合配方常被当模板抄：CommonCrawl 67%、C4 15%、GitHub 4.5%、Wikipedia 4.5%、书籍 4.5%、ArXiv 2.5%、StackExchange 2%，总量约 1.4 万亿 token。精选源占比不到两成，却贡献了不成比例的能力——这也解释了各家复刻配比的热情。

### 数据集案例：从 The Pile 到 FineWeb

公开数据集的演进有两个方向。The Pile（2021，825 GiB、22 个子集）证明了「多源混合」的价值，学术与专业来源在其中占比可观；RedPajama-V1 照 LLaMA 论文的配方原样复刻，RedPajama-V2 则转向纯网页：约 100 万亿 token 的原始未过滤文本，附 40 多个质量信号，把「怎么过滤」的决定权连同原料一起交给用户。

另一条路线主张「网页就够」：RefinedWeb 从 Common Crawl 过滤、去重出约 5 万亿 token（公开其中 6000 亿），证明认真清洗的纯网页能训出打赢 The Pile 混合配方的模型；Dolma（3 万亿 token，配套 OLMo）胜在管线全文档化，每一桶从哪来、怎么洗都可复现；Hugging Face 的 FineWeb 用 15 万亿 token（gpt2 分词器）配合大规模消融，把「网页清洗的每个旋钮」系统扫了一遍。数据集从一次性制品进化成了可持续实验的平台。

### HTML 到正文：抽取比想象难

网页源码里，正文往往只占一小块——其余是标记、导航、广告、页脚与模板文本。抽取器（trafilatura、resiliparse 这类）的核心是判别「哪一块是主内容」：链接密度高的块多半是导航，重复率高的是模板，孤立的短文本块是广告。判别失误的代价是双重的：丢正文，或者把模板句带进语料——模型学会的不是语言，是垃圾。用玩具例子演示这一步：

```python
# From raw HTML to main text: drop nav/ad/footer blocks, keep the article
import re
html_doc = (
    '<html><head><title>example.com</title></head><body>'
    '<nav><a href="/">Home</a> <a href="/about">About</a> <a href="/login">Login</a></nav>'
    '<div class="ad">Buy Now! 50% OFF! Buy Now! 50% OFF!</div>'
    '<article><p>A transformer layer maps token sequences to token sequences.</p>'
    '<p>Each attention head scores queries against keys, then mixes values.</p></article>'
    '<footer>Copyright 2026 example.com | Copyright 2026 example.com</footer>'
    '</body></html>'
)
def extract_text(html_doc):
    # keep only paragraph-level content, strip tags inside, collapse whitespace
    paras = re.findall(r"<p>(.*?)</p>", html_doc, re.S)
    text = " ".join(re.sub(r"<[^>]+>", "", p) for p in paras)
    return re.sub(r"\s+", " ", text).strip()
main_text = extract_text(html_doc)
raw_len, main_len = len(html_doc), len(main_text)
print(f"raw {raw_len} bytes -> main text {main_len} bytes ({100*main_len/raw_len:.1f}%)")
# raw 439 bytes -> main text 128 bytes (29.2%)
print(main_text)
# A transformer layer maps token sequences to token sequences. Each attention head scores queries against keys, then mixes values.
```

玩具页面里，439 字节原始 HTML 只抽出 128 字节正文（29.2%），导航、广告与页脚全部被丢弃；真实网页的正文占比往往更低。注意这只是抽取：抽出来的文本还要过语言识别、质量过滤与去重三关——那是数据二的内容。

### 常见坑

- **许可合规当小事**：Wikipedia 与 StackExchange 都是 CC BY-SA，署名与「相同方式共享」义务沿衍生作品传播，而「模型权重算不算衍生作品」至今有争议；商用前必须过法务审查，而不是等下架再补救。
- **只看规模不看质量与配比**：拿纯 Common Crawl 直接训，模型学到的大半是网络噪声；精选源占比不到两成，贡献的能力却不成比例。
- **抽取残留模板文本**：导航句、cookie 提示、评论区混进语料，跨文档去重对它们无能为力（每页的模板句各不相同）；上线前抽样人读一遍。
- **把「公开可得」当「随便可用」**：网页可以浏览不等于可以复制进训练集商用；盗版书库的语料尤其碰不得。
- **数据集快照不可复现**：Common Crawl 按月变、清洗管线一改全盘变；不记录版本、配比与去重参数的数据集，实验无法复现。

### 动手与自查

到作业台完成[作业 4 的三道题](/workspace/cs336/a4-data)：精确去重、MinHash 近似去重与 Gopher 式质量过滤——把本讲的清洗管线亲手写一遍。数据分上下两讲：本讲讲「从哪来、什么许可」，下一讲[数据二](/courses/cs336/learn/data-2)讲「怎么过滤、怎么去重、怎么配比」。先回到[本讲条目](/courses/cs336/learn/data-1)做练手题自查：d1-q1 说清 Common Crawl 的毛病，d1-q2 考 CC BY-SA 的合规含义，两题答对再进下一讲。
