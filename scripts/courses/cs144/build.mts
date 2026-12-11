/**
 * CS144 课程包构建：npx tsx scripts/courses/cs144/build.mts（在仓库根目录跑）。
 *
 * 结构（模块与条目）在这里定义；元信息来自 meta.json（保留 csdiy 的课程介绍等），
 * 视频源来自 videos.json，练手题来自 practice-<id>.json。
 * 学期口径：站内按官方 2023 秋录像 + Minnow（Fall 2026 文档）实验体系整理。
 */
import { buildCourse, loadMeta, type ModuleDef } from "./build_lib.mts";

const meta = loadMeta("cs144");
meta.title = "Stanford CS144：计算机网络导论（Introduction to Computer Networking）";
meta.titleEn = "CS144: Introduction to Computer Networking";
meta.instructors = ["Nick McKeown", "Philip Levis", "Keith Winstein", "Sally Floyd", "Boaz Bar-Noy"];
meta.license = [
  "介绍文字 © csdiy.wiki，MIT 许可；",
  "官方实验文档与接口设计 © Stanford CS144 课程组（cs144.github.io，公开课程材料）；",
  "讲义由海纳协会依据官方材料整理编写、中英对照，练手题改编自官方材料，站内作业包骨架与测试由海纳协会编写。",
  "所有译文为非官方翻译，仅限本校师生非商业学习交流使用，版权归原作者所有，不得对外转载。",
].join("");

const OFFICIAL = "https://cs144.github.io/";
const BOOK = "https://book.systemsapproach.org/";

const modules: ModuleDef[] = [
  {
    id: "start",
    title: "开始之前",
    items: [
      { id: "guide", kind: "reading", title: "开始之前：这门课怎么学", periods: 1, pages: [{ id: "guide", title: "学习指南" }], videos: false, practice: false },
    ],
  },
  {
    id: "unit1",
    title: "第 1 单元：走进互联网",
    items: [
      {
        id: "lec01",
        kind: "lecture",
        title: "第 1 讲：互联网与分组交换",
        periods: 3,
        pages: [{ id: "lec01", title: "互联网与分组交换" }],
        videos: true,
        practice: true,
        links: [
          { kind: "notes", label: "官方讲义：可靠性（英文，第 1 周）", url: `${OFFICIAL}handouts/week-1-reliability.pdf` },
          { kind: "textbook", label: "官方教材《Computer Networking: A Systems Approach》（免费在线）", url: BOOK },
        ],
      },
      {
        id: "lec02",
        kind: "lecture",
        title: "第 2 讲：应用层与套接字编程",
        periods: 3,
        pages: [{ id: "lec02", title: "应用层与套接字编程" }],
        videos: true,
        practice: true,
        links: [
          { kind: "assignments", label: "官方实验 0 文档：网络热身与 webget（英文）", url: `${OFFICIAL}assignments/check0.pdf` },
          { kind: "textbook", label: "官方教材（应用层章节）", url: `${BOOK}fundamentals/applications.html` },
        ],
      },
      {
        id: "lab0",
        kind: "lab",
        title: "实验 0：可靠字节流（ByteStream）",
        periods: 4,
        links: [{ kind: "assignments", label: "官方实验 0 原文（含 webget 与环境搭建部分，英文）", url: `${OFFICIAL}assignments/check0.pdf` }],
        practice: false,
      },
      {
        id: "lec03",
        kind: "lecture",
        title: "第 3 讲：可靠传输与滑动窗口",
        periods: 3,
        pages: [{ id: "lec03", title: "可靠传输与滑动窗口" }],
        videos: true,
        practice: true,
        links: [
          { kind: "notes", label: "官方讲义：可靠性（英文）", url: `${OFFICIAL}handouts/week-1-reliability.pdf` },
          { kind: "textbook", label: "官方教材（可靠传输章节）", url: `${BOOK}fundamentals/reliability.html` },
        ],
      },
    ],
  },
  {
    id: "unit2",
    title: "第 2 单元：TCP——把不可靠变可靠",
    items: [
      {
        id: "lec04",
        kind: "lecture",
        title: "第 4 讲：TCP 与拥塞控制",
        periods: 3,
        pages: [{ id: "lec04", title: "TCP 与拥塞控制" }],
        videos: true,
        practice: true,
        links: [
          { kind: "notes", label: "官方讲义：TCP（英文）", url: `${OFFICIAL}handouts/week-2-tcp.pdf` },
          { kind: "notes", label: "官方讲义：拥塞控制三连讲（英文）", url: `${OFFICIAL}handouts/week-4-why_congestion_control.pdf` },
          { kind: "textbook", label: "官方教材（TCP 与拥塞控制章节）", url: `${BOOK}transport/congestion.html` },
        ],
      },
      { id: "lab1", kind: "lab", title: "实验 1：乱序重组器（Reassembler）", periods: 4, links: [{ kind: "assignments", label: "官方实验 1 原文（英文）", url: `${OFFICIAL}assignments/check1.pdf` }], practice: false },
      { id: "lab2", kind: "lab", title: "实验 2：序列号回绕与 TCP 接收端", periods: 5, links: [{ kind: "assignments", label: "官方实验 2 原文（英文）", url: `${OFFICIAL}assignments/check2.pdf` }], practice: false },
      { id: "lab3", kind: "lab", title: "实验 3：TCP 发送端与重传计时器", periods: 6, links: [{ kind: "assignments", label: "官方实验 3 原文（英文）", url: `${OFFICIAL}assignments/check3.pdf` }], practice: false },
    ],
  },
  {
    id: "unit3",
    title: "第 3 单元：网络层与链路层",
    items: [
      {
        id: "lec05",
        kind: "lecture",
        title: "第 5 讲：网络层：IP 与路由",
        periods: 3,
        pages: [{ id: "lec05", title: "网络层：IP 与路由" }],
        videos: true,
        practice: true,
        links: [
          { kind: "notes", label: "官方讲义：分组交换与 IP（英文）", url: `${OFFICIAL}handouts/week-3-packet-switching-a.pdf` },
          { kind: "notes", label: "官方讲义：路由导论（英文）", url: `${OFFICIAL}handouts/routing-intro.pdf` },
        ],
      },
      {
        id: "lec06",
        kind: "lecture",
        title: "第 6 讲：链路层：以太网、ARP 与交换机",
        periods: 3,
        pages: [{ id: "lec06", title: "链路层：以太网、ARP 与交换机" }],
        videos: true,
        practice: true,
        links: [
          { kind: "assignments", label: "官方实验 5 文档：网络接口与 ARP（英文）", url: `${OFFICIAL}assignments/check5.pdf` },
          { kind: "textbook", label: "官方教材（以太网章节）", url: `${BOOK}direct/ethernet.html` },
        ],
      },
      { id: "lab5", kind: "lab", title: "实验 5：IP 路由器与最长前缀匹配", periods: 5, links: [{ kind: "assignments", label: "官方实验 6 原文：路由器（英文）", url: `${OFFICIAL}assignments/check6.pdf` }], practice: false },
    ],
  },
  {
    id: "unit4",
    title: "第 4 单元：应用协议与结课",
    items: [
      {
        id: "lec07",
        kind: "lecture",
        title: "第 7 讲：DNS、TLS 与 HTTP",
        periods: 3,
        pages: [{ id: "lec07", title: "DNS、TLS 与 HTTP（含数据中心网络）" }],
        videos: true,
        practice: true,
        links: [
          { kind: "textbook", label: "官方教材（应用层章节）", url: `${BOOK}applications/applications.html` },
          { kind: "textbook", label: "官方教材（网络安全章节）", url: `${BOOK}security/security.html` },
        ],
      },
      {
        id: "exam-final",
        kind: "exam",
        title: "结课测验（改编自官方期末考试）",
        periods: 3,
        practice: false,
        links: [
          { kind: "exams", label: "官方往年试卷（21fa 期末，含答案）", url: `${OFFICIAL}exams/21fa-final.pdf` },
          { kind: "exams", label: "官方往年试卷（sp23 期末，含答案）", url: `${OFFICIAL}exams/sp23_final.pdf` },
        ],
      },
    ],
  },
];

buildCourse({ slug: "cs144", meta, modules });
