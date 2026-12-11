/**
 * CMU 15-445 课程包构建：npx tsx scripts/courses/15445/build.mts（在仓库根目录跑）。
 *
 * 结构（模块与条目）在这里定义；元信息来自 meta.json（保留 csdiy 的课程介绍等），
 * 视频源来自 videos.json，练手题来自 practice-<id>.json。
 * 学期口径：Fall 2024 官方 Lecture Notes + BusTub 项目文档。
 */
import { buildCourse, loadMeta, type ModuleDef } from "../cs144/build_lib.mts";

const meta = loadMeta("15445");
meta.title = "CMU 15-445：数据库系统导论（Intro to Database Systems）";
meta.titleEn = "CMU 15-445: Intro to Database Systems";
meta.instructors = ["Andy Pavlo", "Dimitris Papadias", "Jignesh Patel"];
meta.license = [
  "介绍文字 © csdiy.wiki，MIT 许可；",
  "官方 Lecture Notes、实验文档与接口设计 © CMU 数据库组（15445.courses.cs.cmu.edu，公开课程材料）；",
  "讲义由海纳协会依据官方 Lecture Notes 整理编写、中英对照，练手题改编自官方材料，站内作业包骨架与测试由海纳协会编写。",
  "所有译文为非官方翻译，仅限本校师生非商业学习交流使用，版权归原作者所有，不得对外转载。",
].join("");

const F24 = "https://15445.courses.cs.cmu.edu/fall2024/";
const note = (n: string) => `${F24}notes/${n}.pdf`;
const slides = (n: string) => `${F24}slides/${n}.pdf`;

interface LecDef {
  id: string;
  num: string;
  title: string;
  notes: string;
  practice?: boolean;
}

const LECTURES: LecDef[] = [
  { id: "lec01", num: "01", title: "第 1 讲：关系模型与现代 SQL", notes: "01-relationalmodel", practice: true },
  { id: "lec02", num: "02", title: "第 2 讲：数据库存储", notes: "03-storage1", practice: true },
  { id: "lec03", num: "03", title: "第 3 讲：缓冲池管理", notes: "06-bufferpool", practice: true },
  { id: "lec04", num: "04", title: "第 4 讲：哈希表", notes: "07-hashtables", practice: true },
  { id: "lec05", num: "05", title: "第 5 讲：B+ 树索引与并发索引", notes: "08-indexes1", practice: true },
  { id: "lec06", num: "06", title: "第 6 讲：排序与聚合", notes: "11-sorting", practice: true },
  { id: "lec07", num: "07", title: "第 7 讲：Join 算法", notes: "12-joins", practice: true },
  { id: "lec08", num: "08", title: "第 8 讲：查询执行模型", notes: "13-queryexecution1", practice: true },
  { id: "lec09", num: "09", title: "第 9 讲：查询优化", notes: "15-optimization", practice: true },
  { id: "lec10", num: "10", title: "第 10 讲：事务与并发控制", notes: "16-concurrencycontrol", practice: true },
  { id: "lec11", num: "11", title: "第 11 讲：日志与崩溃恢复", notes: "20-logging", practice: true },
  { id: "lec12", num: "12", title: "第 12 讲：分布式数据库概述", notes: "22-distributed", practice: true },
];

const lecItem = (l: LecDef) => ({
  id: l.id,
  kind: "lecture",
  title: l.title,
  periods: 3,
  pages: [{ id: l.id, title: l.title.replace(/^第 \d+ 讲：/, "") }],
  videos: true,
  practice: l.practice !== false,
  links: [
    { kind: "notes", label: `官方 Lecture Note（英文，${l.num}）`, url: note(l.notes) },
    { kind: "slides", label: "官方幻灯片（英文）", url: slides(l.notes) },
  ],
});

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
    title: "第 1 单元：SQL 与存储引擎",
    items: [
      lecItem(LECTURES[0]),
      lecItem(LECTURES[1]),
      lecItem(LECTURES[2]),
      { id: "hw1", kind: "assignment", title: "作业 1：SQL 查询", periods: 4, links: [{ kind: "assignments", label: "官方 Homework 1（英文）", url: `${F24}homework1/` }], practice: false },
      { id: "proj0", kind: "project", title: "项目 0：写时复制字典树（Trie）", periods: 6, links: [{ kind: "assignments", label: "官方 Project 0 文档（英文）", url: `${F24}project0/` }], practice: false },
      { id: "proj1", kind: "project", title: "项目 1：LRU-K 帧替换器", periods: 8, links: [{ kind: "assignments", label: "官方 Project 1 文档（英文）", url: `${F24}project1/` }], practice: false },
    ],
  },
  {
    id: "unit2",
    title: "第 2 单元：索引与查询处理",
    items: [
      lecItem(LECTURES[3]),
      lecItem(LECTURES[4]),
      { id: "proj2", kind: "project", title: "项目 2：B+ 树查找与插入分裂", periods: 10, links: [{ kind: "assignments", label: "官方 Project 2 文档（英文，Fall 2023 版 B+ 树）", url: "https://15445.courses.cs.cmu.edu/fall2023/project2/" }], practice: false },
      lecItem(LECTURES[5]),
      lecItem(LECTURES[6]),
    ],
  },
  {
    id: "unit3",
    title: "第 3 单元：查询执行与优化",
    items: [
      lecItem(LECTURES[7]),
      lecItem(LECTURES[8]),
      {
        id: "proj3",
        kind: "project",
        title: "项目 3：查询执行器与优化器（本地构建）",
        periods: 10,
        pages: [{ id: "proj3", title: "项目 3 架构指南与本地构建评测" }],
        links: [{ kind: "assignments", label: "官方 Project 3 文档（英文）", url: `${F24}project3/` }],
        practice: false,
      },
    ],
  },
  {
    id: "unit4",
    title: "第 4 单元：事务、恢复与分布式",
    items: [
      lecItem(LECTURES[9]),
      {
        id: "proj4",
        kind: "project",
        title: "项目 4：并发控制（本地构建）",
        periods: 10,
        pages: [{ id: "proj4", title: "项目 4 架构指南与本地构建评测" }],
        links: [{ kind: "assignments", label: "官方 Project 4 文档（英文）", url: `${F24}project4/` }],
        practice: false,
      },
      lecItem(LECTURES[10]),
      lecItem(LECTURES[11]),
    ],
  },
  {
    id: "exam",
    title: "结课",
    items: [
      {
        id: "exam-final",
        kind: "exam",
        title: "结课测验（改编自官方学习材料）",
        periods: 3,
        practice: false,
        links: [
          { kind: "exams", label: "官方往年试卷存档（英文）", url: "https://15445.courses.cs.cmu.edu/fall2019/exams.html" },
          { kind: "other", label: "官方往年试卷（2019 秋期末，含答案）", url: "https://15445.courses.cs.cmu.edu/fall2019/files/final-solution.pdf" },
        ],
      },
    ],
  },
];

buildCourse({ slug: "15445", meta, modules });
