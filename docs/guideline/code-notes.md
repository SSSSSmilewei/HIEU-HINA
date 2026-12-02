# 代码备忘：各功能在哪、有什么坑

> 给接手写代码的人和 AI 看：每个已做的功能对应哪些文件、接口、表，以及踩过的坑。需求和决定不在这里，在 `docs/prd/`；规矩和入口在 `docs/guideline/overview.md`。
> 2026-11-30 从 `AGENTS.md` 搬过来（原样，只改了外观一节和失效的链接）。OJ、仓库、插件、CS61A 作业台的实现细节在故事 1.x–6.x 的「功能要点」里。

## 各功能的实现

### 课程（导学）
- **写课程内容之前先读 [`docs/guideline/course-standard.md`](course-standard.md)**：「做完」的标准是学生在站内就能学完每个条目（标尺是 CS50x），交付前按其中的验收清单检查。
- 统一的课程包格式 `hiana-course@1`：基本信息、中文介绍（爱好者写的）、官方介绍中文翻译、分组资源链接、模块 → 条目（讲义 / 阅读 / 视频 / 作业 / 实验 / 项目 / 测验 / 考试）→ 正文、视频、正式提交地址、练手题。
- 118 门课按分类浏览；“CSDIY 的一切”一门课收齐 csdiy 的前言、使用指南、学习规划、必学工具、书单、后记。
- 89 门课补了官方介绍的中文翻译（由 AI 子任务抓取翻译，**未逐门人工核对**）。
- CS50x、Missing Semester 2026、Missing Semester 2020 全文在站内，每个条目都有练手题，共 342 道。
- CS61A、CS61B、CS61C、MIT 18.01、MIT 线性代数按 [`docs/guideline/course-standard.md`](course-standard.md) 重做（2026-11-19 起）。2026-11-17 的第一版（每讲只有几条自编要点、一半条目只有外链）不合格，见该文档附录。
  - CS61A（2026 春季）已重做，生成脚本 `scripts/courses/cs61a/build.py`：讲义用 csfive/composing-programs-zh 的教材中文翻译按小节拆到各讲（教材没覆盖的 9 讲是依据官方幻灯片自编的），视频配哔哩哔哩双语分集；247 道练手题改编自官方实验、作业、讨论课（Scheme 题改成填空和选择）；实验 / 作业 / 讨论课的「要做什么」页由脚本生成，四个项目页是据官方说明改写的。代码题的检查方法见 `scripts/courses/qhelp.py`。
  - MIT 18.06SC 线性代数（slug `mitla`，2011 秋季 OCW 版）已重做，生成脚本 `scripts/courses/mitla/build.py`（读本地缓存的 OCW 压缩包）：全部 37 个讲座条目（含三次考试复习和期末复习）每条都有：官方讲座摘要的中文翻译（`notes/`）和官方习题与解答的中文翻译（`problems/`，解答折叠），三次单元考试和期末考试也整份翻译（PDF 是特殊字体，按图片读的）；视频配哔哩哔哩双语分集 + 官方 YouTube；221 道练手题（`practice.py`）改编自官方习题和讲座摘要。翻译时发现的原文笔误都加了「译注」并在译文里更正（例如期末第 9 题官方算出的 207 应为 63）。**未经人工逐页核对**。
  - MIT 18.01SC 单变量微积分（slug `mit-1801`，2010 秋季 OCW 版）已重做，生成脚本 `scripts/courses/mit1801/build.py`（读本地缓存的 OCW 压缩包）：5 个单元 19 个模块、114 个条目——101 节讲座（每节「讲义」= 各讲座片段配套讲义的中文翻译，`notes/`；77 节有「例题与解答」，`examples/`）、11 次习题课（只翻译官方指定的题，`psets/`）、4 次单元考试和期末考试（整份翻译，`exams/`）；视频是官方 YouTube 讲座片段（带起始时间）和习题讲解视频，另附 Mathlet 交互演示；430 道练手题（`practice.py`）改编自讲义、例题、习题课和考试。翻译时发现的原文错误有 64 处加了「译注」并在译文里更正（例如第 69 节例题 ∫sin⁴x cos²x dx、第 81 节落体例题丢了负号、习题 4G-5 积分上限），每一处都对照过原文 PDF 的图片（pdftotext 会丢上标和分数，不能只看文字）；官方解答缺的部分标「本站补写」。**未经人工逐页核对**。
- **闯关（2026-11-26 起，试点 CS61A）**：一门课一张地图（`/courses/<课>/map`），一章是一个官方项目，一关是官方的一个问题（`/courses/<课>/levels/<章>/<关>`）。课程页有「开始闯关」入口（`src/shared/levels.ts` 的 `LEVEL_COURSES`）。
  - 内容在 `content/levels/<课>/`：`index.json`（格式 `hiana-levels@1`，类型见 `src/shared/levels.ts`）+ 官方起始代码和 ok 测试，由 `scripts/courses/cs61a/levels.py` 生成，构建时原样复制到 `/levels/`。Hog 13 关已做完；Cats、Ants、Scheme 是「筹备中」占位。
  - 判题器 `content/levels/ok_runner.py` 在浏览器的 Pyodide 里跑官方 ok 测试（`src/client/levels/runner.ts`）。官方测试的期望输出是 hmac-md5 加密的（密钥是作业名，如 `Hog Project`），把学生输出加密后比较，**站内没有官方答案**。改判题器后用本地 Python 对照一份参考解跑一遍全部测试（参考解不进仓库）。
  - 「我的仓库」：登录后存表 `repo_files`（v15），游客存 `localStorage` 的 `hiana.repo.<课>`；只存可编辑的文件，只读文件和测试读静态文件。过关记表 `level_passes`，第一次通过记一条学习记录（`level`）。接口在 `src/worker/api/levels.ts`，测试 `tests/levels.test.ts`。
  - 编辑器暂时是 textarea（Tab 缩进、Ctrl+Enter 运行、Ctrl+S 保存），前端重做时再换。
  - 许可：起始代码和测试 © UC Berkeley CS 61A，取自课程网站存档镜像，**还没确认能否转载**，见 `index.json` 的 `license`。
- 网页能显示数学公式（2026-11-19，`src/client/markdown.ts` 用 KaTeX）：行内 `$…$` 或 `\(…\)`，独立成段 `$$…$$` 或 `\[…\]`；`$15`、`$ ls` 这类写法不会被当成公式。App 还不显示公式。
- 练手题在浏览器里判：选择、填空、代码（Python 用 Pyodide，SQL 用 sql.js，JavaScript）；做对记进热力图。
- 导入 / 导出课程包；任何人都能导入到自己设备上学，管理员能发布给所有人；`/courses/format` 有格式说明和给 AI 用的整理提示词。
- 进度按条目记；没有条目的课手动标记学完。

### 知识块（2026-10-29）
- 格式 `hiana-block@1`（`src/shared/blocks.ts` 计算，`blockSchema.ts` 校验），源文件 `content/blocks/`，构建时补上课程名和课时（`scripts/blocks.mjs`），引用不存在的课或条目会构建失败。
- 五个：新手、人工智能、嵌入式、考研、计算机系统（2026-11-26 新增）。网页 `/blocks/<slug>`，课程页和首页有卡片；App 课程页有卡片和大纲页。
- **图谱（2026-11-26）**：知识块页面上方是 Obsidian 式网状图（`components/KnowledgeGraph.tsx`，SVG 手写，布局算法改编自负责人朋友的 [ai-learning-atlas](https://github.com/AITopia-Shao/ai-learning-atlas)，已获作者同意），下方是原来的导图，改叫「大纲」。可以切换网络和层次两种布局，支持拖动、缩放，点节点后旁边显示说明、出处和先修关系。`/blocks` 是全站大图，同一门课合并成一个点。点和线的计算在 `src/shared/blockGraph.ts`（测试 `tests/blockGraph.test.ts`）。
  - 格式加了四个可选字段（只做加法，旧数据照常能用）：`id`、`pre`（先修，引用同一知识块里的 id；不能引用不存在的 id，也不能绕成圈）、`body`（有 `body` 没有 `children` 的节点是**概念节点**，讲清楚这个方向要研究明白什么）、`sources`（出处）。
  - 概念节点的内容可以引用站外资料，但出处必须权威（官方课程主页、标准教材、ACM/IEEE 课程指南），用语清晰、严谨（负责人 2026-11-26 要求）。
  - App 还不认识概念节点，会把它显示成一个没有子项的分组标题，不会出错。
- 课程格式补了三处：模块 `group`（单元）、条目类型 `section`（讨论课）、条目 `optional`（选学）；练手题 `origin`（official / review）。

### 账号
- 邀请码注册、管理员可关闭注册；重置码找回密码；改密码后其他设备退出。
- 校内 / 校外两种账号：
  - 校内：学号登录，能签到。
  - 校外：用户名或邮箱登录，不签到，看不到成员真名，能报名比赛，能被设为管理员。
  - 邀请码分类型，用错了类型会提示。
  - 校内注册**班级必填**（2026-11-01 起；以前选填）。没填过的老账号在「我的」里会提示补填（`PUT /api/me/class`，网页和 App 都有）。
  - 邮箱暂时不验证。
- 游客能看首页、课程、公告。

### 管理
- 管理员能修改成员信息（后台「成员」→「编辑」，`PUT /api/admin/members/:id`）：校内改姓名、学号、班级；校外改昵称、用户名、邮箱、学校 / 单位。改学号 / 用户名 / 邮箱就是改登录账号，已登录的设备不掉线。
- 晚自习签到（默认周一、二、四 19:00–20:40，可在后台改），签到签退都要拍照；现场口令防代签；按日期导出 CSV；“最近没动静”名单。
- 场地签到 2026-11 取消（和晚自习是同一个场地）：不能再新建，接口收到 `kind: "venue"` 回“场地签到已取消”（旧版 App 还会发）；以前的场地记录照常显示、照常算学习时长，签到表里只有这段时间有场地记录时才显示场地一列。
- 签到时手写签名（网页和 App 都有；旧版 App 签的没有签名，接口不强制）。
- 给学校的签到表 `/admin/report`：汇总、每次的照片和签名、晚自习未签到名单，可打印 / 存 PDF。
- 热力图第一行改成“协会学习时长”（分钟），规则在 `attendanceMinutes`。

### 新生任务（2026-11-04）
- 「新生任务」当作一个知识块：首页和「学习 → 知识块」的第一张卡片（`StartBlockCard`，2026-11-11 起；以前是首页最上方的大卡片，负责人说不要放在首页），`/start` 列出三项任务：阅读前言（CSDIY 前言、《我的一些小想法》），完成 CS50x，学习 Across the Deep Sea。
- 进度只请求 `GET /api/start` 一个接口（三项任务的状态 + CS50x 站内进度），首页不再为它下载三门课的详情。
- CS50x：学完后本人在 `/start` 点「我已完成」（`PUT /api/start/done/cs50x`，点错了可以撤销）。2026-11 取消了证书提交和管理员确认；「我已完成」仍记在表 `certificates` 里（`status = 'approved'`、`reviewed_by` = 本人），旧版 App 读得懂；以前管理员确认过的证书照样算完成。证书的旧接口保留路径，提交回 410 和一句提示，管理员列表回空。
- Across the Deep Sea 是站内课 `content/courses/across-the-deep-sea/`，《我的一些小想法》在 `preface.md`（写给同学的一段话，署负责人的名字，不强调身份；现在是占位）；「竞赛」「专题」两个模块是空的，标「筹备中」。
- 界面文案用正式的书面语完整描述，不写口语，不压缩成极简短语；介绍课程时写全称并附中文翻译（负责人 2026-11-04 明确要求）。

### 规划
- 负责人的 CourseTable 负责课表 / 里课表 / 早晚一分钟。平台这边：课程页“加到里课表”，把没学完的条目复制成卡片（`planCards`），在 CourseTable 里粘贴。

### 交流
- 公告与比赛卡：比赛描述、官方文档、群聊、报名组队、阅读确认。
- 蓝色钉子（照 Math-Teach-Job）：分「提问」和「标记」两种（2026-11-11，见“结构重做”第 4 步）。表 `pins` / `pin_messages` / `pin_votes`（v10），接口 `src/worker/api/pins.ts`，网页 `components/Pins.tsx`、后台 `/admin/pins`。钉在讲义段落（列表按每一条）或练手题上，开头文字用来在改版后重新定位。游客能看，登录能钉、回复、“我也想问”；新问题走微信通知。App 里长按讲义段落或练手题就能钉（位置标记和网页同一套规则，见 `app/lib/widgets/markdown_view.dart`）。
- Agent：钉子上“请 AI 回答”（`/api/pins/:id/ai`），默认智谱 GLM-4-Flash，要在 Cloudflare 填 `AI_API_KEY` 才启用；每人每天 20 次、每颗钉子 3 次。

### 协会介绍与招新报名（2026-11-01）
- 开场动画是独立静态页：源文件 `intro/src/`，用 `intro/build.py` 打包成 `public/intro/index.html`（**打包结果要提交**，Cloudflare 构建环境没有 Python），流程见 `intro/README.md`。
- 三个入口：游客第一次打开 `/` 自动跳 `/intro/`（`localStorage` 的 `hiana.intro.seen`，只跳一次，读写出错当作看过了，登录的成员不跳）；协会页「打开协会介绍」→ `/intro/?view=map&from=/about`；首页「协会介绍与学生成就」→ `/intro/?view=map`。
- 演示版的假首页（`#site`）删掉了；「直接进入平台」「回到平台」「进入海纳协会」跳到真网站（`from` 只认站内路径）。
- 报名表接真实接口：`POST /api/applications`（服务器重新校验、蜜罐、每个 IP 每小时 10 次、同一学号覆盖、新报名发微信通知但不带手机号和 QQ），`GET /api/applications/status`（招新开关）。收起时草稿存 `localStorage`，提交成功后清掉。已登录成员和招新关闭时不显示「新生报名」。
- 表 `applications`、`application_hits`（v11）；管理员接口 `src/worker/api/applications.ts`；后台 `/admin/applications`（导航栏显示新报名数量）；招新开关存在 `settings` 的 `applications_open` / `applications_closed_message`。
- 测试 `tests/applications.test.ts`。本地开发服务器 `scripts/dev.ts` 改成和 Cloudflare 一样，目录先找里面的 `index.html`（否则 `/intro/` 会被网站吞掉）。

### 协会页（2026-11-04）
- `/about` 照「海纳协会新生介绍书」重写成长海报（`pages/About.tsx`、`styles/about.css`，只在 `.hn` 里生效，固定深海蓝，不跟皮肤走，不从外网加载字体）。
- `/about` 是**独立整页**：`App.tsx` 里不套 `Shell`（没有侧边栏和底栏），页面自己有吸顶的顶栏（HI·NA 回首页、「回到平台」、「协会介绍」）。在这一页时根元素底色设成深海蓝，离开时还原。
- 页面上的报名入口都是「播放协会介绍」→ `/intro/?from=/about`（从头播，结尾是报名表）；「直接看地图」→ `/intro/?view=map&from=/about`。`/honors` 仍跳到 `/about#honors`。
- 开场动画各站的详细介绍按负责人的培养方案文档补充过；获奖汇总用学校统计（2020.10—2026.6，国家级 12、省级 82、合计 94）。
- 从开场动画点「进入平台」：跳转时有接力过渡（白屏接住 → 揭开平台），只在从动画过来的那一次播，平时不播。做法见 `intro/README.md`。
- 开场动画掉帧已修：两张画布按 1 倍分辨率画（原来三倍屏上每帧画 9 倍像素）。
- 本地装依赖：锁文件里的地址 2026-11-26 起改回官方源 `registry.npmjs.org`（Cloudflare 和 CI 都在国外）；国内开发自己配镜像，例如 `npm ci --registry=https://registry.npmmirror.com/`。

### 外观
- 规则和现状全部在 `docs/prd/appearance.md`：两套皮肤（`styles/material.css` 只在 `data-skin="material"` 下生效）、配色（`src/shared/palettes.ts` → `scripts/palettes.ts` 生成 `styles/md-palettes.css`）、字体（`theme.ts`、`components/Appearance.tsx`）、动效令牌（`styles/motion.css`）、换页（`router.tsx`）、导航栏（`components/Shell.tsx` 的 `Sidebar` + `styles/rail.css`）、页内标签过渡（`components/TabSlide.tsx`）。
- 毛玻璃（`backdrop-filter`）的祖先元素不能有 `view-transition-name`、`filter`、`opacity < 1`，否则 Chrome 里模糊失效（所以换页动画只在过渡期间给内容区命名）。
- 圆角容器里的滚动条不能顶进圆角：侧栏的滚动放在里层 `.sidebar-scroll`；对话框和讨论框给轨道上下留出圆角的高度。
- 七级字号阶梯（13 / 14 / 15 / 16 / 18 / 22 / 28）。

### App
- 与网站同步：课程分类、课程页（介绍与资源 / 课程内容）、条目页（选择和填空题原生作答，代码题跳网页）、校内 / 校外账号、协会介绍。
- **版本号改成 0.x.x（内测）**：App 1.3.1+5 → 0.4.0+6，构建号只能往上加。服务器 `/api/app/version` 对不带 `?scheme=0` 的旧版 1.x 回 `latest: 1.99.0`，让旧版照常提示更新。GitHub 上已有的 `app-v1.3.x` 发行版没改。
- 安装包下载走本站：`GET /api/app/apk?v=0.4.1&abi=universal`，Worker 从 GitHub Releases 取包、经 Cloudflare 转发并缓存（国内打不开 GitHub 也能下）。后台「APK 下载地址」留空就用它；只转发白名单里的四个文件名；没有通用包的旧版本退回 arm64-v8a。
- 工作流同时打**通用包** `app-release.apk`（所有手机能装）和按芯片分的三个小包，都发到 Releases。
- 0.4.1：注册必填班级、「我的」里补填 / 修改班级。
- 0.4.0：本地升级（`lib/data/updater.dart`、`lib/widgets/update_dialog.dart`，用 `open_filex` 打开系统安装器，工作流给清单加了 `REQUEST_INSTALL_PACKAGES`）；管理员在「我的」看到「管理员」标记和「管理」一组，用浏览器打开网页后台。
