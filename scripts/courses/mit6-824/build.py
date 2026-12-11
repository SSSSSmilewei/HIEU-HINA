"""生成 content/courses/mit6-824/（MIT 6.5840 分布式系统，课表 2026 春季）。

用法（在仓库根目录）：python3 scripts/courses/mit6-824/build.py

数据来源（全部官方公开材料，缓存已下载到 .staging/course-cache/mit6-824/，不进仓库）：
- 课表：https://pdos.csail.mit.edu/6.824/schedule.html（2026 春，schedule.html）
- 官方讲义：notes/*.txt（本脚本不抓网络；讲义的中文编写稿 + 英文整理稿在本目录 notes/）
- 论文思考题：questions.html 里的官方 paper questions（练习题改编来源，questions/split/）
- 往年试卷：quizzes/q2x-*.txt|md|pdf（考核改编来源）
- 视频源：哔哩哔哩 2020 春录像（BV1R7411t71W，中文字幕 20 集）、2021 春（BV16f4y1z7kn，
  中英字幕 22 集，用于 Russ Cox Go 讲座与 SUNDR）、MIT 官方 YouTube 频道 2022 录像。
- 实验：官方 labs/*.html（站内 OJ 实验题 + 本地实验指南的依据）。

产出校验：npx -y bun@1.4.4 scripts/courses/mit6-824/validate.mts（双语块对齐 + 公式完整性 + CoursePackage / Exam / Assignment parse；--src 校验编写稿）
判题实测：npx -y bun@1.4.4 scripts/courses/mit6-824/judge-check.mts（参考解 AC、骨架 WA，需本机沙箱 127.0.0.1:5050）
"""
import json
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/mit6-824")

BILI_2020 = "BV1R7411t71W"   # 2020 春录像，中文字幕，20 集
BILI_2021 = "BV16f4y1z7kn"   # 2021 春录像，中英字幕，22 集
MIT6 = "https://pdos.csail.mit.edu/6.824"
PAPERS = MIT6 + "/papers"
NOTES = MIT6 + "/notes"

Y2022 = {  # MIT 官方 YouTube 频道 2022 录像（题名已逐一核对）
    1: "WtZ7pcRSkOA", 2: "oZR76REwSyA", 3: "6ETFk1-53qU", 4: "gXiDmq1zDq4", 5: "R2-9bsKmEbo",
    7: "h3JiQ_lnkE8", 9: "HYTDDLo2vSE", 10: "1uUcW-Mqg5o", 11: "B6btpukqHpM", 12: "jPrUxfIcWWs",
    13: "ZulDvY429B8", 14: "07xsfL5E8Ck", 15: "qXb5rDGqFdc", 16: "eYZg0YJtFEE",
    18: "FxwjSs_xSBM", 19: "yB6m8EjAqPU", 20: "DnyBPxo3B6I",
}
GITBOOK = "https://mit-public-courses-cn-translatio.gitbook.io/mit6-824/"


def L(kind, label, url):
    return {"kind": kind, "label": label[:80], "url": url}


def bili(p, year=2020):
    bv = BILI_2020 if year == 2020 else BILI_2021
    return L("video", f"哔哩哔哩：讲座录像（{'中文字幕' if year == 2020 else '中英字幕'}，{year} 春季）",
             f"https://www.bilibili.com/video/{bv}/?p={p}")


def yt(num):
    return L("video", "讲座录像（MIT 官方 YouTube 频道，2022 春季）", f"https://www.youtube.com/watch?v={Y2022[num]}")


def paper(label, url):
    return L("other", label, url)


# 每讲条目：id、标题、page（讲义页 id）、periods、视频、链接
LECTURES = [
    dict(id="lec01", title="第 1 讲：课程导论与 MapReduce", page="lec01", periods=2,
         videos=[bili(1), yt(1)],
         links=[L("notes", "官方讲义原文（l01.txt）", f"{NOTES}/l01.txt"),
                paper("论文原文：MapReduce（Google，2004，PDF）", f"{PAPERS}/mapreduce.pdf"),
                L("website", "讲座逐字稿中文翻译（社区 gitbook）", GITBOOK + "lecture-01-introduction")]),
    dict(id="lec02", title="第 2 讲：RPC 与线程", page="lec02", periods=2,
         videos=[bili(2), yt(2)],
         links=[L("notes", "官方讲义原文（l-rpc.txt）", f"{NOTES}/l-rpc.txt"),
                L("website", "官方示例代码 crawler.go", f"{NOTES}/crawler.go"),
                L("website", "官方示例代码 kv.go", f"{NOTES}/kv.go"),
                L("website", "A Tour of Go 官方交互教程（先修）", "https://tour.golang.org/"),
                L("website", "讲座逐字稿中文翻译（社区 gitbook）", GITBOOK + "lecture-02-rpc-and-threads")]),
    dict(id="lec03", title="第 3 讲：分布式文件系统 GFS", page="lec03", periods=2,
         videos=[bili(3), yt(3)],
         links=[L("notes", "官方讲义原文（l-gfs.txt）", f"{NOTES}/l-gfs.txt"),
                paper("论文原文：The Google File System（2003，PDF）", f"{PAPERS}/gfs.pdf"),
                L("notes", "官方论文阅读 FAQ（gfs-faq.txt）", f"{PAPERS}/gfs-faq.txt"),
                L("website", "讲座逐字稿中文翻译（社区 gitbook）", GITBOOK + "lecture-03-gfs")]),
    dict(id="lec04", title="第 4 讲：共识协议 Paxos", page="lec04", periods=2,
         videos=[],
         links=[L("notes", "官方讲义原文（l-paxos.txt）", f"{NOTES}/l-paxos.txt"),
                L("website", "官方讲义附：Paxos 伪代码", f"{NOTES}/paxos-code.html"),
                paper("论文原文：Paxos Made Simple（Lamport，2001，PDF）", f"{PAPERS}/paxos-simple.pdf")]),
    dict(id="lec05", title="第 5 讲：Go 语言模式（Russ Cox 客座讲座）", page="lec05", periods=2,
         videos=[bili(10, year=2021)],
         links=[L("notes", "官方讲义原文（Go-MIT6824-2026.pdf）", f"{NOTES}/Go-MIT6824-2026.pdf"),
                paper("文章原文：The Go Programming Language and Environment（CACM 2022）",
                      "https://cacm.acm.org/magazines/2022/5/260357-the-go-programming-language-and-environment/fulltext")]),
    dict(id="lec06", title="第 6 讲：容错与 Raft（一）：选举与日志复制", page="lec06", periods=2,
         videos=[bili(6), yt(5)],
         links=[L("notes", "官方讲义原文（l-raft.txt）", f"{NOTES}/l-raft.txt"),
                paper("论文原文：In Search of an Understandable Consensus Algorithm（Raft，2014，PDF，读到第 5 节末）", f"{PAPERS}/raft-extended.pdf"),
                L("notes", "官方论文阅读 FAQ（raft-faq.txt）", f"{PAPERS}/raft-faq.txt"),
                L("website", "讲座逐字稿中文翻译（社区 gitbook）", GITBOOK + "lecture-06-fault-tolerance-raft-1")]),
    dict(id="lec07", title="第 7 讲：容错与 Raft（二）：持久化、快照与只读操作", page="lec07", periods=2,
         videos=[bili(7), yt(7)],
         links=[L("notes", "官方讲义原文（l-raft2.txt）", f"{NOTES}/l-raft2.txt"),
                paper("论文原文：Raft（2014，PDF，第 7 节至文末）", f"{PAPERS}/raft-extended.pdf"),
                L("notes", "官方论文阅读 FAQ（raft2-faq.txt）", f"{PAPERS}/raft2-faq.txt"),
                L("website", "讲座逐字稿中文翻译（社区 gitbook）", GITBOOK + "lecture-07-fault-tolerance-raft-2")]),
    dict(id="lec08", title="第 8 讲：一致性与线性一致性", page="lec08", periods=2,
         videos=[],
         links=[L("notes", "官方讲义原文（l-linearizability.txt）", f"{NOTES}/l-linearizability.txt"),
                paper("论文原文：Linearizability（Herlihy & Wing，1990，PDF，读到 3.1 节末）", f"{PAPERS}/p463-herlihy.pdf"),
                L("notes", "官方论文阅读 FAQ（linearizability-faq.txt）", f"{PAPERS}/linearizability-faq.txt")]),
    dict(id="lec09", title="第 9 讲：协调服务 ZooKeeper", page="lec09", periods=2,
         videos=[bili(8), yt(9)],
         links=[L("notes", "官方讲义原文（l-zookeeper.txt）", f"{NOTES}/l-zookeeper.txt"),
                paper("论文原文：ZooKeeper（2010，PDF）", f"{PAPERS}/zookeeper.pdf"),
                L("notes", "官方论文阅读 FAQ（zookeeper-faq.txt）", f"{PAPERS}/zookeeper-faq.txt"),
                L("website", "讲座逐字稿中文翻译（社区 gitbook）", GITBOOK + "lecture-08-zookeeper")]),
    dict(id="lec10", title="第 10 讲：实验答疑（Raft 实验 Q&A）", page="lec10", periods=1, optional=True,
         videos=[bili(8, year=2021)],
         links=[L("notes", "官方讲义原文（l-raft-QA.txt）", f"{NOTES}/l-raft-QA.txt")]),
    dict(id="lec11", title="第 11 讲：分布式事务与两阶段提交", page="lec11", periods=2,
         videos=[bili(12), yt(11)],
         links=[L("notes", "官方讲义原文（l-2pc.txt）", f"{NOTES}/l-2pc.txt"),
                paper("阅读原文：6.033 Chapter 9（9.1.5、9.1.6、9.5.2、9.5.3、9.6.3 节）",
                      "https://ocw.mit.edu/resources/res-6-004-principles-of-computer-system-design-an-introduction-spring-2009/online-textbook/"),
                L("notes", "官方阅读 FAQ（chapter9-faq.txt）", f"{PAPERS}/chapter9-faq.txt"),
                L("website", "讲座逐字稿中文翻译（社区 gitbook）", GITBOOK + "lecture-12-distributed-transactions")]),
    dict(id="lec12", title="第 12 讲：全球分布式数据库 Spanner", page="lec12", periods=2,
         videos=[bili(13), yt(13)],
         links=[L("notes", "官方讲义原文（l-spanner.txt）", f"{NOTES}/l-spanner.txt"),
                paper("论文原文：Spanner（2012，PDF）", f"{PAPERS}/spanner.pdf"),
                L("notes", "官方论文阅读 FAQ（spanner-faq.txt）", f"{PAPERS}/spanner-faq.txt"),
                L("website", "讲座逐字稿中文翻译（社区 gitbook）", GITBOOK + "lecture-13-spanner")]),
    dict(id="lec13", title="第 13 讲：链复制 CRAQ", page="lec13", periods=2,
         videos=[bili(9), yt(10)],
         links=[L("notes", "官方讲义原文（l-cr.txt）", f"{NOTES}/l-cr.txt"),
                paper("论文原文：Chain Replication for Supporting High Throughput and Availability（2004，PDF）", f"{PAPERS}/cr-osdi04.pdf"),
                L("notes", "官方论文阅读 FAQ（cr-faq.txt）", f"{PAPERS}/cr-faq.txt"),
                L("website", "讲座逐字稿中文翻译（社区 gitbook）", GITBOOK + "lecture-09-more-replication-craq")]),
    dict(id="lec14", title="第 14 讲：乐观并发控制 FaRM", page="lec14", periods=2,
         videos=[bili(14), yt(14)],
         links=[L("notes", "官方讲义原文（l-farm.txt）", f"{NOTES}/l-farm.txt"),
                paper("论文原文：No compromises: distributed transactions with consistency, availability, and performance（FaRM 2015，PDF）", f"{PAPERS}/farm-2015.pdf"),
                L("notes", "官方论文阅读 FAQ（farm-faq.txt）", f"{PAPERS}/farm-faq.txt"),
                L("website", "讲座逐字稿中文翻译（社区 gitbook）", GITBOOK + "lecture-14-optimistic-concurrency-control")]),
    dict(id="lec15", title="第 15 讲：分布式系统的形式化验证（IronFleet）", page="lec15", periods=2,
         videos=[],
         links=[L("notes", "官方讲义原文（l-ironfleet.txt）", f"{NOTES}/l-ironfleet.txt"),
                paper("论文原文：IronFleet（2015，PDF）", f"{PAPERS}/ironfleet.pdf")]),
    dict(id="lec16", title="第 16 讲：缓存一致性：Facebook 的 Memcached", page="lec16", periods=2,
         videos=[bili(16), yt(16)],
         links=[L("notes", "官方讲义原文（l-memcached.txt）", f"{NOTES}/l-memcached.txt"),
                paper("论文原文：Scaling Memcache at Facebook（2013，PDF）", f"{PAPERS}/memcache-fb.pdf"),
                L("notes", "官方论文阅读 FAQ（memcache-faq.txt）", f"{PAPERS}/memcache-faq.txt"),
                L("website", "讲座逐字稿中文翻译（社区 gitbook）", GITBOOK + "lecture-16-cache-consistency-memcached-at-facebook")]),
    dict(id="lec17", title="第 17 讲：AWS Lambda 与按需容器加载（Marc Brooker）", page="lec17", periods=2,
         videos=[],
         links=[L("notes", "官方讲义原文（mbrooker_cs_slides_2026.pdf）", f"{NOTES}/mbrooker_cs_slides_2026.pdf"),
                paper("论文原文：On-demand Container Loading in AWS Lambda（2023，PDF）", f"{PAPERS}/atc23-brooker.pdf")]),
    dict(id="lec18", title="第 18 讲：分布式计算框架 Ray", page="lec18", periods=2,
         videos=[],
         links=[L("notes", "官方讲义原文（l-ray.txt）", f"{NOTES}/l-ray.txt"),
                paper("论文原文：Ray（2021，PDF）", f"{PAPERS}/ray.pdf")]),
    dict(id="lec19", title="第 19 讲：分叉一致性与 SUNDR", page="lec19", periods=2,
         videos=[bili(19, year=2021), yt(18)],
         links=[L("notes", "官方讲义原文（l-sundr.txt）", f"{NOTES}/l-sundr.txt"),
                paper("论文原文：Secure Untrusted Data Repository（SUNDR，2004，PDF，读到 3.3.2 节末）", f"{PAPERS}/li-sundr.pdf"),
                L("notes", "官方论文阅读 FAQ（sundr-faq.txt）", f"{PAPERS}/sundr-faq.txt")]),
    dict(id="lec20", title="第 20 讲：对等系统：比特币", page="lec20", periods=2,
         videos=[bili(19), yt(19)],
         links=[L("notes", "官方讲义原文（l-bitcoin.txt）", f"{NOTES}/l-bitcoin.txt"),
                paper("论文原文：Bitcoin: A Peer-to-Peer Electronic Cash System（2008，PDF）", f"{PAPERS}/bitcoin.pdf"),
                L("notes", "官方论文阅读 FAQ（bitcoin-faq.txt）", f"{PAPERS}/bitcoin-faq.txt"),
                L("website", "讲座逐字稿中文翻译（社区 gitbook）", GITBOOK + "lecture-19-bitcoin")]),
    dict(id="lec21", title="第 21 讲：拜占庭容错 PBFT", page="lec21", periods=2,
         videos=[],
         links=[L("notes", "官方讲义原文（l-bft.txt）", f"{NOTES}/l-bft.txt"),
                L("notes", "官方讲义附：PBFT 讲座幻灯片（65840-pbft.pdf）", f"{NOTES}/65840-pbft.pdf"),
                paper("论文原文：Practical Byzantine Fault Tolerance（1999，PDF）", f"{PAPERS}/castro-practicalbft.pdf")]),
]

# 选学：2020 春季有录像、2026 课表不再安排的经典讲座（官方讲义 + 2020 录像）
CLASSICS = [
    dict(id="opt-ft", title="选学：主备复制与 VMware FT", page="opt-ft", periods=2, optional=True,
         videos=[bili(4), yt(4)],
         links=[L("notes", "官方讲义原文（l-vm-ft.txt，2020 春）", f"{MIT6}/notes/l-vm-ft.txt"),
                paper("论文原文：The Design of a Practical System for Fault-Tolerant Virtual Machines（VMware FT，2010，PDF）", f"{PAPERS}/vm-ft.pdf")]),
    dict(id="opt-aurora", title="选学：云复制数据库 Aurora", page="opt-aurora", periods=2, optional=True,
         videos=[bili(10)],
         links=[L("notes", "官方讲义原文（l-aurora.txt，2020 春）", "http://nil.csail.mit.edu/6.824/2020/notes/l-aurora.txt"),
                paper("论文原文：Amazon Aurora: Design Considerations（2017，PDF）", "http://nil.csail.mit.edu/6.824/2020/papers/aurora.pdf")]),
    dict(id="opt-frangipani", title="选学：缓存一致性 Frangipani", page="opt-frangipani", periods=2, optional=True,
         videos=[bili(11), yt(12)],
         links=[L("notes", "官方讲义原文（l-frangipani.txt，2020 春）", f"{MIT6}/notes/l-frangipani.txt"),
                paper("论文原文：Frangipani（1997，PDF）", f"{PAPERS}/thekkath-frangipani.pdf")]),
    dict(id="opt-spark", title="选学：大数据处理 Spark", page="opt-spark", periods=2, optional=True,
         videos=[bili(15), yt(15)],
         links=[L("notes", "官方讲义原文（l-spark.txt，2020 春）", f"{MIT6}/notes/l-spark.txt"),
                paper("论文原文：Resilient Distributed Datasets（Spark，2012，PDF）", f"{PAPERS}/zaharia-spark.pdf")]),
    dict(id="opt-cops", title="选学：因果一致性 COPS", page="opt-cops", periods=2, optional=True,
         videos=[bili(17)],
         links=[L("notes", "官方讲义原文（l-cops.txt，2020 春）", f"{MIT6}/notes/l-cops.txt"),
                paper("论文原文：COPS（2011，PDF）", "http://nil.csail.mit.edu/6.824/2020/papers/cops.pdf")]),
]

LABS = [
    dict(id="lab1-mr", kind="assignment", title="实验 1：MapReduce（站内判题）", page="lab1-mr", periods=5,
         links=[L("other", "官方实验说明（lab-mr.html）", f"{MIT6}/labs/lab-mr.html"),
                paper("实验相关论文：MapReduce（2004，PDF）", f"{PAPERS}/mapreduce.pdf")]),
    dict(id="lab-kvsrv", kind="reading", title="实验 2（官方本地实验）：键值服务器", page="lab-kvsrv", periods=6,
         links=[L("other", "官方实验说明（lab-kvsrv1.html）", f"{MIT6}/labs/lab-kvsrv1.html")]),
    dict(id="lab2-raft", kind="assignment", title="实验 2：Raft 核心状态机（站内判题）", page="lab2-raft", periods=6,
         links=[L("other", "官方实验说明（lab-raft1.html）", f"{MIT6}/labs/lab-raft1.html"),
                paper("实验相关论文：Raft（2014，PDF）", f"{PAPERS}/raft-extended.pdf")]),
    dict(id="lab-kvraft", kind="reading", title="实验 3（官方本地实验）：基于 Raft 的键值服务", page="lab-kvraft", periods=8,
         links=[L("other", "官方实验说明（lab-kvraft1.html）", f"{MIT6}/labs/lab-kvraft1.html")]),
    dict(id="lab3-kv", kind="assignment", title="实验 3：线性一致键值服务（站内判题）", page="lab3-kv", periods=6,
         links=[L("other", "官方实验说明（lab-kvraft1.html）", f"{MIT6}/labs/lab-kvraft1.html"),
                L("notes", "官方讲义原文（l-linearizability.txt）", f"{NOTES}/l-linearizability.txt")]),
    dict(id="lab-shardkv", kind="reading", title="实验 4（官方本地实验）：分片键值存储", page="lab-shardkv", periods=8,
         links=[L("other", "官方实验说明（lab-shard1.html）", f"{MIT6}/labs/lab-shard1.html")]),
]


def item(entry, kind, practice_map):
    default_title = "实验指南" if kind in ("assignment", "reading") else "讲义"
    it = {
        "id": entry["id"], "kind": kind, "title": entry["title"], "periods": entry.get("periods", 2),
        "pages": [{"id": entry["page"], "title": entry.get("page_title", default_title)}],
        "videos": entry.get("videos", []), "links": entry.get("links", []),
        "practice": practice_map.get(entry["page"], []),
    }
    if entry.get("optional"):
        it["optional"] = True
    return it


def load_practice():
    """practice/<page>.json：每页的练手题列表（Practice schema）。"""
    d = os.path.join(HERE, "practice")
    out = {}
    if not os.path.isdir(d):
        return out
    for f in sorted(os.listdir(d)):
        if f.endswith(".json"):
            out[f[:-5]] = json.load(open(os.path.join(d, f), encoding="utf8"))
    return out


def main():
    pm = load_practice()
    modules = [
        {"id": "start", "title": "开始之前", "items": [{
            "id": "guide", "kind": "reading", "title": "开始之前：这门课怎么学", "periods": 1,
            "pages": [{"id": "guide", "title": "学习指南"}], "videos": [], "links": [
                L("website", "MIT 6.5840 官方课程主页（2026 春季课表）", MIT6 + "/"),
                L("website", "官方课表（schedule.html）", MIT6 + "/schedule.html"),
                L("video", "哔哩哔哩：2020 春全部 20 讲（中文字幕）", f"https://www.bilibili.com/video/{BILI_2020}/"),
                L("video", "MIT 官方 YouTube 频道（2022 录像）", "https://www.youtube.com/@6.824/videos"),
            ], "practice": []}]},
        {"id": "part-1", "title": "第 1 部分：入门、MapReduce 与文件系统", "items": []},
        {"id": "part-2", "title": "第 2 部分：Go 与 Raft 共识", "items": []},
        {"id": "part-3", "title": "第 3 部分：协调、复制存储与键值服务", "items": []},
        {"id": "part-4", "title": "第 4 部分：高可用与前沿专题", "items": []},
        {"id": "classics", "title": "选学：2020 年经典讲座（有中文字幕录像）", "items": []},
        {"id": "wrap-up", "title": "考核", "items": []},
    ]
    labs = {l["id"]: l for l in LABS}
    plan = [  # (模块下标, 条目来源, kind)
        (1, LECTURES[0], "lecture"),
        (1, labs["lab1-mr"], "assignment"),
        (1, LECTURES[1], "lecture"),
        (1, LECTURES[2], "lecture"),
        (1, LECTURES[3], "lecture"),
        (2, LECTURES[4], "lecture"),
        (2, labs["lab-kvsrv"], "reading"),
        (2, LECTURES[5], "lecture"),
        (2, LECTURES[6], "lecture"),
        (2, labs["lab2-raft"], "assignment"),
        (2, LECTURES[7], "lecture"),
        (3, LECTURES[8], "lecture"),
        (3, LECTURES[9], "lecture"),
        (3, LECTURES[10], "lecture"),
        (3, LECTURES[11], "lecture"),
        (3, LECTURES[12], "lecture"),
        (3, labs["lab3-kv"], "assignment"),
        (3, labs["lab-kvraft"], "reading"),
        (4, LECTURES[13], "lecture"),
        (4, LECTURES[14], "lecture"),
        (4, LECTURES[15], "lecture"),
        (4, LECTURES[16], "lecture"),
        (4, LECTURES[17], "lecture"),
        (4, LECTURES[18], "lecture"),
        (4, LECTURES[19], "lecture"),
        (4, LECTURES[20], "lecture"),
        (4, labs["lab-shardkv"], "reading"),
        (5, CLASSICS[0], "lecture"),
        (5, CLASSICS[1], "lecture"),
        (5, CLASSICS[2], "lecture"),
        (5, CLASSICS[3], "lecture"),
        (5, CLASSICS[4], "lecture"),
    ]
    for mi, entry, kind in plan:
        modules[mi]["items"].append(item(entry, kind, pm))
    modules[6]["items"].append({
        "id": "final", "kind": "exam", "title": "结课测验（改编自官方往年真题）", "periods": 3,
        "pages": [], "videos": [], "links": [
            L("exams", "MIT 官方往年试卷（quizzes.html）", MIT6 + "/quizzes.html"),
        ], "practice": []})

    # 元信息
    c = json.load(open(os.path.join(OUT, "course.json"), encoding="utf8"))
    c["title"] = "MIT 6.5840（原 6.824）：分布式系统（Distributed Systems）"
    c["titleEn"] = "MIT 6.5840: Distributed Systems"
    c["provider"] = "MIT"
    c["instructors"] = ["Robert Morris", "Frans Kaashoek"]
    c["language"] = "Go"
    c["prerequisites"] = "计算机体系结构，并行编程，Go 语言（第 2 讲前先过 A Tour of Go）"
    c["difficulty"] = 5
    c["hours"] = "180 小时"
    c["license"] = ("讲义整理自 MIT 6.5840 官方课程材料（© MIT，课堂讲义与论文见官方主页，内部学习交流使用）；"
                    "讲座录像 © MIT（2020/2021/2022 春季课堂录像，官方 YouTube 频道与哔哩哔哩搬运，中文字幕由社区制作）；"
                    "论文 © 各原作者；中文翻译与改编 海纳协会，非官方、仅限本校非商业学习")
    c["links"] = [
        L("website", "MIT 6.5840 官方课程主页（站内课程按 2026 春季整理）", MIT6 + "/"),
        L("website", "官方课表与阅读安排", MIT6 + "/schedule.html"),
        L("video", "哔哩哔哩：2020 春录像（中文字幕，20 讲）", f"https://www.bilibili.com/video/{BILI_2020}/"),
        L("video", "MIT 官方 YouTube 频道（2022 录像）", "https://www.youtube.com/@6.824/videos"),
        L("website", "讲座逐字稿中文翻译（社区 gitbook，非官方）", GITBOOK),
        L("other", "官方往年试卷（2020—2025）", MIT6 + "/quizzes.html"),
    ] + [l for l in c.get("links", []) if "6.824" not in l.get("url", "") and "gitbook" not in l.get("url", "")]
    c["modules"] = modules

    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith(".md"):
            os.remove(os.path.join(OUT, f))
    used = [p["id"] for m in modules for it in m["items"] for p in it["pages"]]
    assert len(used) == len(set(used)), "页面 id 重复"

    # 讲义正文：本目录 notes/<pageid>.md → content/courses/mit6-824/<pageid>.md
    copied = []
    missing = []
    for pid in used:
        if pid == "guide":
            continue
        src = os.path.join(HERE, "notes", f"{pid}.md")
        if os.path.exists(src):
            shutil.copyfile(src, os.path.join(OUT, f"{pid}.md"))
            copied.append(pid)
            src_en = os.path.join(HERE, "notes", f"{pid}.en.md")
            if os.path.exists(src_en):
                shutil.copyfile(src_en, os.path.join(OUT, f"{pid}.en.md"))
        else:
            missing.append(pid)
    # 学习指南
    for lang, suffix in (("zh", ""), ("en", ".en")):
        g = os.path.join(HERE, f"guide{suffix}.md")
        if os.path.exists(g):
            shutil.copyfile(g, os.path.join(OUT, f"guide{suffix}.md"))
    open(os.path.join(OUT, "course.json"), "w", encoding="utf8").write(json.dumps(c, ensure_ascii=False, indent=1) + "\n")

    items = [it for m in modules for it in m["items"]]
    n_practice = sum(len(it["practice"]) for it in items)
    print(f"模块 {len(modules)} / 条目 {len(items)} / 页面 {len(used)}（讲义已生成 {len(copied)}）")
    print(f"练手题 {n_practice}；讲座中无视频的：{[it['id'] for it in items if it['kind'] == 'lecture' and not it['videos']]}")
    if missing:
        print(f"⚠ 缺讲义页：{missing}")


if __name__ == "__main__":
    main()
