#!/usr/bin/env python3
"""生成 content/courses/cs224n/course.json（Stanford CS224n 站内课）。

数据来源（重跑即重建）：
- 元信息沿用 csdiy 的介绍（intro.community，© csdiy.wiki，MIT）；
- 学期锚点：Stanford CS224n Winter 2023（归档 cs224n.1234；Christopher Manning 主讲，
  A1–A5 五份编程作业与讲义体系最完整的一届，与官方公开 2023 YouTube 全集一一对应）；
- 讲义正文：官方 Course Notes（readings/*.pdf）+ 2023 官方幻灯片，站内 <id>.md 中文 +
  <id>.en.md 英文对照（正文文件由各讲作者维护，本脚本只生成 course.json）；
- 视频：B 站中英字幕合集 BV1d6421f7oW（2023+2021 录像按讲次混编，本文件按分 P 精确映射）
  为主源；官方 Winter 2023 YouTube 播放列表为英文源；B 站 2019 版（BV1Eb411H7Pq）作补充源；
- 作业条目对应 content/oj/assignments/cs224n/（站内 OJ）与官方 wi23 作业 zip/handout。

用法：python3 scripts/courses/cs224n/build.py
      python3 scripts/courses/cs224n/build.py --allow-missing-practice   # 中间态
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/cs224n/course.json")
PRACTICE_DIR = os.path.join(HERE, "practice")

W23 = "https://web.stanford.edu/class/archive/cs/cs224n/cs224n.1234"
SLIDES = W23 + "/slides/cs224n-2023-%s.pdf"
B23 = "https://www.bilibili.com/video/BV1d6421f7oW"
B19 = "https://www.bilibili.com/video/BV1Eb411H7Pq"
YT23 = "https://www.youtube.com/playlist?list=PLoROMvodv4rMFqRtEuo6SGjY4XbRIVRd4"
YT21 = "https://www.youtube.com/playlist?list=PLoROMvodv4rOSH4v6133s9LFPRHjEmbmJ"


def vid(label, base, p):
    return {"kind": "video", "label": label, "url": f"{base}?p={p}"}


def yt(label="官方 2023 冬季录像（英文，YouTube 播放列表）"):
    return {"kind": "video", "label": label, "url": YT23}


def slides(key, label="官方幻灯片（Winter 2023，英文）"):
    return {"kind": "slides", "label": label, "url": SLIDES % key}


def reading(fname, label):
    return {"kind": "notes", "label": label, "url": f"{W23}/readings/{fname}"}


def paper(url, label):
    return {"kind": "other", "label": label, "url": url}


def load_practice(page_id, missing):
    path = os.path.join(PRACTICE_DIR, page_id + ".json")
    if not os.path.exists(path):
        missing.append(page_id)
        return []
    with open(path, encoding="utf8") as f:
        return json.load(f)


def item(item_id, kind, title, periods, pages, videos, links, practice):
    return {
        "id": item_id, "kind": kind, "title": title, "periods": periods,
        "pages": pages, "videos": videos, "links": links, "practice": practice,
    }


def main():
    allow_missing = "--allow-missing-practice" in sys.argv
    missing = []

    def prac(pid):
        return load_practice(pid, missing)

    modules = []

    # ---------- 模块 0：开始之前 ----------
    m0 = [
        item("guide", "reading", "学习指南：课程怎么学、作业怎么交", 1,
             [{"id": "guide", "title": "学习指南"}],
             [vid("课程导论与词向量 · 中英字幕（2021/2023 混编版第 1 分 P）", B23, 1), yt()],
             [
                 {"kind": "website", "label": "官方课程网站（当前学期，英文）", "url": "https://web.stanford.edu/class/cs224n/"},
                 {"kind": "website", "label": "官方 Winter 2023 归档站（本站锚点学期）", "url": W23 + "/"},
                 {"kind": "notes", "label": "官方参考教材：Speech and Language Processing（Jurafsky & Martin，英文）", "url": "https://web.stanford.edu/~jurafsky/slp3/"},
             ],
             []),
        item("python-review", "reading", "阅读：Python 与 PyTorch 复习（选学）", 1,
             [],
             [vid("Python 复习讲座 · 2023（中英字幕）", B23, 19), vid("PyTorch 复习讲座 · 2023（中英字幕）", B23, 20)],
             [
                 {"kind": "slides", "label": "官方 Python 复习幻灯片（2023，英文）", "url": W23 + "/readings/cs224n-python-review-2023.pdf"},
                 {"kind": "other", "label": "官方 Python 复习 Colab（英文）", "url": "https://colab.research.google.com/drive/1hxWtr98jXqRDs_rZLZcEmX_hUcpDLq6e?usp=sharing"},
                 {"kind": "other", "label": "官方 PyTorch 复习 Colab（英文）", "url": "https://colab.research.google.com/drive/13HGy3-uIIy1KD_WFhG4nVrxJC-3nUUkP?usp=sharing"},
             ],
             []),
    ]
    m0[1]["optional"] = True
    modules.append({"id": "prep", "title": "开始之前", "items": m0})

    # ---------- 模块 1：词向量与神经网络基础 ----------
    m1 = [
        item("word-vectors", "lecture", "讲义 1：词向量与 word2vec", 3,
             [{"id": "word-vectors", "title": "词向量：从共现计数到 word2vec（官方讲义）"}],
             [vid("讲座录像 · 词向量与语言模型入门（中英字幕）", B23, 1), vid("讲座录像 · 2019 词向量进阶（双语字幕）", B19, 2), yt()],
             [
                 slides("lecture01-wordvecs1"),
                 reading("cs224n_winter2023_lecture1_notes_draft.pdf", "官方讲义笔记：词向量（2023，英文）"),
                 reading("cs224n-2019-notes02-wordvecs2.pdf", "官方讲义笔记：word2vec（2019，英文）"),
                 paper("https://arxiv.org/pdf/1301.3781.pdf", "论文：word2vec 原始论文（Efficient Estimation of Word Representations in Vector Space）"),
                 paper("https://nlp.stanford.edu/pubs/glove.pdf", "论文：GloVe: Global Vectors for Word Representation"),
             ],
             prac("word-vectors")),
        item("nn-classification", "lecture", "讲义 2：神经网络分类与反向传播", 3,
             [{"id": "nn-classification", "title": "窗口分类、神经网络与反向传播（官方讲义）"}],
             [vid("讲座录像 · 神经网络分类器（中英字幕）", B23, 2), vid("讲座录像 · 反向传播与神经网络（中英字幕）", B23, 3), yt()],
             [
                 slides("lecture02-wordvecs2"),
                 slides("lecture03-neuralnets"),
                 reading("cs224n-2019-notes03-neuralnets.pdf", "官方讲义笔记：神经网络（2019，英文）"),
                 reading("gradient-notes.pdf", "官方矩阵微积分补充笔记（英文）"),
                 paper("https://arxiv.org/pdf/1409.0473.pdf", "论文：注意力机制的先声（后文机器翻译部分再深入）"),
             ],
             prac("nn-classification")),
        item("dependency-parsing", "lecture", "讲义 3：依存句法分析", 2,
             [{"id": "dependency-parsing", "title": "依存句法分析与神经依存分析器（官方讲义）"}],
             [vid("讲座录像 · 句法结构与依存分析（中英字幕）", B23, 4), yt()],
             [
                 slides("lecture04-dep-parsing"),
                 reading("cs224n-2019-notes04-dependencyparsing.pdf", "官方讲义笔记：依存句法分析（2019，英文）"),
                 paper("https://www.aclweb.org/anthology/W/W04/W04-0308.pdf", "论文：增量确定性依存分析（Arc-standard 分析器的经典出处）"),
                 paper("https://www.emnlp2014.org/papers/pdf/EMNLP2014082.pdf", "论文：A Fast and Accurate Dependency Parser using Neural Networks（神经网络转移式分析器）"),
             ],
             prac("dependency-parsing")),
        item("a1", "assignment", "作业 1：词向量（共现矩阵 SVD、类比与 Skip-Gram 负采样梯度）", 5,
             [],
             [],
             [
                 {"kind": "assignments", "label": "官方 Assignment 1：词向量入门（wi23 zip，英文）", "url": W23 + "/assignments/a1.zip"},
                 {"kind": "assignments", "label": "官方 Assignment 2：word2vec 求导与实现（wi23 zip，英文）", "url": W23 + "/assignments/a2.zip"},
                 {"kind": "assignments", "label": "官方 Assignment 2 handout（PDF，英文）", "url": W23 + "/assignments/a2.pdf"},
             ],
             []),
        item("a2", "assignment", "作业 2：依存句法分析（转移式分析器）", 5,
             [],
             [],
             [
                 {"kind": "assignments", "label": "官方 Assignment 3（wi23 zip，英文）", "url": W23 + "/assignments/a3.zip"},
                 {"kind": "assignments", "label": "官方 Assignment 3 handout（PDF，英文）", "url": W23 + "/assignments/a3_handout.pdf"},
             ],
             []),
    ]
    modules.append({"id": "word-nn", "title": "模块一：词向量与神经网络基础", "items": m1})

    # ---------- 模块 2：语言模型、RNN 与机器翻译 ----------
    m2 = [
        item("language-models-rnn", "lecture", "讲义 4：语言模型与循环神经网络", 3,
             [{"id": "language-models-rnn", "title": "n-gram 语言模型与 RNN（官方讲义）"}],
             [vid("讲座录像 · 循环神经网络与语言模型（中英字幕）", B23, 5), yt()],
             [
                 slides("lecture05-rnnlm"),
                 reading("cs224n-2019-notes05-LM_RNN.pdf", "官方讲义笔记：语言模型与 RNN（2019，英文）"),
                 paper("https://karpathy.github.io/2015/05/21/rnn-effectiveness/", "博客：The Unreasonable Effectiveness of Recurrent Neural Networks"),
                 paper("https://arxiv.org/pdf/1211.5063.pdf", "论文：On the difficulty of training Recurrent Neural Networks"),
             ],
             prac("language-models-rnn")),
        item("lstm-seq2seq", "lecture", "讲义 5：LSTM、GRU 与 Seq2Seq 机器翻译", 3,
             [{"id": "lstm-seq2seq", "title": "LSTM/GRU 与序列到序列模型（官方讲义）"}],
             [vid("讲座录像 · LSTM 与 GRU（中英字幕）", B23, 6), vid("讲座录像 · 2019 梯度消失与 RNN 变体（双语字幕）", B19, 7), yt()],
             [
                 slides("lecture06-fancy-rnn"),
                 reading("cs224n-2019-notes05-LM_RNN.pdf", "官方讲义笔记：语言模型与 RNN（同上一讲，LSTM 部分英文原文）"),
                 paper("https://arxiv.org/pdf/1409.3215.pdf", "论文：Sequence to Sequence Learning with Neural Networks"),
                 paper("http://colah.github.io/posts/2015-08-Understanding-LSTMs/", "博客：Understanding LSTM Networks"),
             ],
             prac("lstm-seq2seq")),
        item("attention-nmt", "lecture", "讲义 6：注意力机制与神经机器翻译", 3,
             [{"id": "attention-nmt", "title": "Seq2Seq+Attention、Beam Search 与 BLEU（官方讲义）"}],
             [vid("讲座录像 · 翻译、Seq2Seq 与注意力（中英字幕）", B23, 7), vid("讲座录像 · 2019 机器翻译与注意力（双语字幕）", B19, 8), yt()],
             [
                 slides("lecture06-fancy-rnn"),
                 reading("cs224n-2019-notes06-NMT_seq2seq_attention.pdf", "官方讲义笔记：NMT、Seq2Seq 与注意力（2019，英文）"),
                 paper("https://arxiv.org/pdf/1409.0473.pdf", "论文：注意力机制原始论文（Bahdanau et al., 2014）"),
                 paper("https://www.aclweb.org/anthology/P02-1040.pdf", "论文：BLEU 原始论文"),
                 paper("https://arxiv.org/pdf/1703.03906.pdf", "论文：Massive Exploration of Neural Machine Translation Architectures"),
             ],
             prac("attention-nmt")),
        item("a3", "assignment", "作业 3：机器翻译（Beam Search 解码与 BLEU-4 评测）", 5,
             [],
             [],
             [
                 {"kind": "assignments", "label": "官方 Assignment 4：NMT（wi23 zip，英文）", "url": W23 + "/assignments/a4.zip"},
                 {"kind": "assignments", "label": "官方 Assignment 4 handout（PDF，英文）", "url": W23 + "/assignments/a4.pdf"},
             ],
             []),
    ]
    modules.append({"id": "rnn-mt", "title": "模块二：语言模型、RNN 与机器翻译", "items": m2})

    # ---------- 模块 3：Transformer、预训练与大模型 ----------
    m3 = [
        item("transformers", "lecture", "讲义 7：自注意力与 Transformer", 3,
             [{"id": "transformers", "title": "自注意力、多头注意力与 Transformer（官方讲义）"}],
             [vid("讲座录像 · 2023 自注意力与 Transformer（中英字幕）", B23, 8), yt()],
             [
                 slides("lecture08-transformers"),
                 reading("cs224n-self-attention-transformers-2023_draft.pdf", "官方讲义笔记：自注意力与 Transformer（2023，英文）"),
                 paper("https://arxiv.org/pdf/1706.03762.pdf", "论文：Attention Is All You Need"),
                 paper("https://jalammar.github.io/illustrated-transformer/", "博客：The Illustrated Transformer"),
             ],
             prac("transformers")),
        item("pretraining", "lecture", "讲义 8：预训练语言模型（BERT / GPT / T5）", 3,
             [{"id": "pretraining", "title": "预训练范式：从 ELMo 到 BERT、GPT 与 T5（官方幻灯片）"}],
             [vid("讲座录像 · 2023 预训练（中英字幕）", B23, 9), yt()],
             [
                 slides("lecture9-pretraining"),
                 paper("https://arxiv.org/pdf/1810.04805.pdf", "论文：BERT 原始论文（Devlin et al., 2018）"),
                 paper("https://arxiv.org/pdf/2005.14165.pdf", "论文：Language Models are Few-Shot Learners（GPT-3）"),
                 paper("https://arxiv.org/pdf/1910.10683.pdf", "论文：T5 原始论文（Raffel et al., 2019）"),
             ],
             prac("pretraining")),
        item("a4", "assignment", "作业 4：Transformer（多头自注意力与因果掩码）", 5,
             [],
             [],
             [
                 {"kind": "assignments", "label": "官方 Assignment 5：Transformer 微调（wi23 zip，英文）", "url": W23 + "/assignments/a5.zip"},
                 {"kind": "assignments", "label": "官方 Assignment 5 handout（PDF，英文）", "url": W23 + "/assignments/a5.pdf"},
             ],
             []),
        item("prompting-rlhf", "lecture", "讲义 9：提示学习、指令微调与 RLHF", 3,
             [{"id": "prompting-rlhf", "title": "提示工程、思维链、指令微调与人类反馈强化学习（官方幻灯片）"}],
             [vid("讲座录像 · 2023 提示学习与 RLHF（中英字幕）", B23, 10), yt()],
             [
                 slides("lecture11-prompting-rlhf"),
                 paper("https://arxiv.org/abs/2201.11903", "论文：Chain-of-Thought Prompting Elicits Reasoning in Large Language Models"),
                 paper("https://arxiv.org/abs/2109.01652", "论文：Finetuned Language Models Are Zero-Shot Learners（指令微调）"),
                 paper("https://arxiv.org/abs/2009.01325", "论文：Learning to summarize from human feedback（RLHF 代表作）"),
             ],
             prac("prompting-rlhf")),
        item("qa-rag", "lecture", "讲义 10：问答与检索增强生成（RAG）", 2,
             [{"id": "qa-rag", "title": "SQuAD、开放域问答、稠密检索与 RAG（官方幻灯片）"}],
             [vid("讲座录像 · 问答系统（中英字幕，2021 版同名讲次）", B23, 12), yt()],
             [
                 slides("lecture12-QA"),
                 paper("https://arxiv.org/pdf/1606.05250.pdf", "论文：SQuAD: 100,000+ Questions for Machine Comprehension of Text"),
                 paper("https://arxiv.org/pdf/2004.04906.pdf", "论文：Dense Passage Retrieval for Open-Domain Question Answering"),
                 paper("https://arxiv.org/pdf/2005.11401.pdf", "论文：Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks（RAG）"),
             ],
             prac("qa-rag")),
        item("nlg-evaluation", "lecture", "讲义 11：文本生成、评测指标与幻觉安全", 2,
             [{"id": "nlg-evaluation", "title": "解码策略、困惑度 / BLEU / ROUGE 与幻觉（官方幻灯片）"}],
             [vid("讲座录像 · 2023 自然语言生成（中英字幕）", B23, 11), yt()],
             [
                 slides("lecture10-nlg"),
                 paper("https://arxiv.org/pdf/1904.09751.pdf", "论文：The Curious Case of Neural Text Degeneration（解码与困惑度评测）"),
                 paper("https://arxiv.org/abs/1603.08023.pdf", "论文：How NOT To Evaluate Your Dialogue System"),
                 paper("https://arxiv.org/abs/2202.03629", "论文：Holistic Evaluation of Language Models（幻觉与安全评测视角）"),
             ],
             prac("nlg-evaluation")),
    ]
    modules.append({"id": "transformer-llm", "title": "模块三：Transformer、预训练与大模型", "items": m3})

    # ---------- 模块 4：结课考核 ----------
    m4 = [
        item("exam-final", "exam", "结课考核（限时测验）", 3, [], [], [], []),
    ]
    modules.append({"id": "final", "title": "模块四：结课考核", "items": m4})

    old = json.load(open(OUT, encoding="utf8"))
    course = {
        "format": "hiana-course@1",
        "slug": "cs224n",
        "title": "Stanford CS224n：深度学习自然语言处理（Natural Language Processing with Deep Learning）",
        "titleEn": "CS224n: Natural Language Processing with Deep Learning",
        "category": old.get("category", "深度学习"),
        "provider": "Stanford",
        "instructors": ["Christopher Manning", "Percy Liang 等（wi23 客座）"],
        "language": "Python",
        "prerequisites": "Python 编程、线性代数与多元微积分、基础概率统计、机器学习基础（如 CS229 / CS231n）",
        "difficulty": 4,
        "hours": "80 小时",
        "summary": old.get("summary", ""),
        "tags": ["自然语言处理", "深度学习", "Transformer", "大语言模型"],
        "license": "官方讲义、幻灯片与作业 © 斯坦福 CS224n 课程组（web.stanford.edu/class/cs224n，官方声明欢迎使用并致谢）；站内中文翻译 海纳协会（机器辅助翻译、非官方、仅供内部学习交流）；介绍文字 © csdiy.wiki（MIT 许可）",
        "mapBiome": "night",
        "intro": old.get("intro", {}),
        "links": [
            {"kind": "website", "label": "课程网站", "url": "https://web.stanford.edu/class/cs224n/"},
            {"kind": "website", "label": "Winter 2023 归档站（本站锚点学期）", "url": W23 + "/"},
            {"kind": "video", "label": "视频 · B 站中英字幕合集（2023+2021 混编，23 分 P）", "url": B23},
            {"kind": "video", "label": "视频 · 官方 Winter 2023 YouTube 播放列表（英文）", "url": YT23},
            {"kind": "video", "label": "视频 · 2019 春 B 站双语字幕版（22 分 P，换源用）", "url": B19},
            {"kind": "assignments", "label": "作业（官方 wi23 A1–A5）", "url": W23 + "/assignments/a1.zip"},
        ],
        "modules": modules,
    }
    with open(OUT, "w", encoding="utf8") as f:
        json.dump(course, f, ensure_ascii=False, indent=1)
    n_items = sum(len(m["items"]) for m in modules)
    n_practice = sum(len(it.get("practice", [])) for m in modules for it in m["items"])
    periods_total = sum(it["periods"] for m in modules for it in m["items"])
    print("course.json 已生成：", len(modules), "个模块，", n_items, "个条目，", n_practice, "道练手题，总课时", periods_total)
    if missing:
        print("缺练手题文件的页面：", ", ".join(missing))
        if not allow_missing:
            raise SystemExit("练手题未齐，先补齐或用 --allow-missing-practice")


if __name__ == "__main__":
    main()
