# 分支：划线与讨论 · 查词与词库 · 跨平台客户端

> 架构位置：学习线的阅读功能（总图见根目录 `README.md`）；客户端部分属于 App 分支（`docs/app.md`）。
> 最后整理：2026-12-16。改这份文档时在文末「变更记录」加一行，不另起新文件。

## 0. 负责人的原话（2026-12-16 夜间任务）

> 重新制作蓝色钉子的功能，叫「划线」和「讨论」，形式类似微信公众号、微信读书里的划线和评论，网页端用鼠标拉一下就能操作。
> 再加英文划线查单词的功能，以及词库的功能。
> 然后把新版本做一个 Flutter 客户端，安卓、苹果、Windows、Linux 跨平台。
> 决策自己定，不需要问；一定要自动化，第二天早上要看到成品。

执行方式：Opus 主代理负责设计、网页阅读器和验收；Sonnet 子代理做后端接口、词库页和 Flutter 客户端。额度用完时由定时任务接着干。**接手的会话先读本文件第 7 节「进度」。**

## 1. 定位与边界

- 讲义页上**选中一段文字**（鼠标拖、手机长按）就弹出浮动工具条：划线、写想法、讨论、查词、复制。
- 「划线」「想法」「讨论」都还是原来的钉子（`pins` 表），只是从「点在段落上的点」升级为「一段文字区间」。旧的点状钉子照常显示（段落右侧小圆点），旧版 App 调的接口不变。
- 查词只查英文；词典是打包进网站的静态分片（ECDICT 精简版，MIT 许可），网页和客户端都直接取，不走数据库。
- 词库 = 我的生词本（云端，跟账号走）+ 预置词表（课程词汇、四六级、考研、托福、雅思、GRE）+ 复习（间隔重复）。

## 2. 决定（AI 自定，待负责人复核）

| 事项 | 决定 |
| --- | --- |
| 数据模型 | 复用 `pins`：`kind=note` 无正文 = **划线**；`kind=note` 有正文 = **想法**（默认只给自己，可改公开）；`kind=question` = **讨论**（公开，可回复、我也想问、请 AI 回答、标已解决）。迁移 v26 只加列 |
| 区间定位 | 起点块 `anchor_key` + 块内字符偏移 `start_off` + 长度（`end_off - start_off`）+ 原文 `quote` + 前后各 32 字 `prefix/suffix`。重新定位顺序：偏移处文字等于原文 → 块内搜原文 → 全文搜原文（用前后文挑最像的）→ 都找不到收进「原文已变」 |
| 画法 | 不改讲义 DOM，按 `Range.getClientRects()` 在覆盖层画下划线 / 马克笔底色（和原钉子层一样跟随缩放重算）。样式：马克笔、波浪线、直线；颜色：黄、绿、蓝、粉、紫 |
| 他人内容 | 只显示公开的：讨论一律公开；别人的公开想法在原文下画虚线，行尾显示气泡和人数。只给自己的划线对别人完全不存在（沿用 11-11 的规则），所以「N 人划线」只数公开的 |
| 查词触发 | 选中内容是 1–3 个英文单词时工具条出「查词」，单个单词选中后直接在工具条上方显示简明释义；双击英文单词直接查 |
| 词形还原 | 分片里给变形词（running、went、studies）放一条指向原形的记录，客户端跟一次跳转 |
| 词典分片 | `public/dict/<前两个字母>.json`（不足两个字母补 `_`，非字母记 `_`），每片是 `{ 小写词: 条目 }`；条目 `{w,p,t,d,g,x,r}` 或变形 `{l: 原形}`。约 6 万词 |
| 词表 | `public/dict/lists/index.json` 列出词表；`lists/<id>.json` 是词数组。课程词汇按英文讲义词频生成（去掉最常见的 2000 词） |
| 复习算法 | 简化 SM-2：四档「忘了 / 模糊 / 认识 / 太简单」，记 `ease`、`interval_days`、`due_at`、`reps`、`lapses`；「模糊」不算答对（reps 不加）；连续答对 3 次且间隔 ≥ 21 天算「已掌握」 |
| 游客 | 能查词、能看公开讨论；划线、想法、讨论、加生词要登录 |
| 客户端 | 在 `app/` 原 Flutter 工程上升级（不另起炉灶）：加 iOS、Windows、Linux 平台；内嵌网页在桌面端改为用浏览器打开；拍照签到在桌面端改为选图片；安装包自更新只在安卓 |

## 3. 接口约定（网页和客户端共用）

### 3.1 划线、想法、讨论（`/api/pins`，在原接口上加字段）

`POST /api/pins` 新增可选字段（旧客户端不传就是旧的点状钉子）：

```jsonc
{
  "course": "cs61a", "page": "1-1", "anchorKey": "intro/2", "anchorLabel": "开头 第 2 段",
  "xPct": 0, "yPct": 0,            // 区间钉子填 0
  "snippet": "这一段开头的文字",
  "kind": "note" | "question", "isPublic": false, "body": "",
  "startOff": 12, "endOff": 40,    // 相对 anchorKey 块文字开头的字符偏移（UTF-16 下标，JS 字符串规则），endOff 可超出本块（跨段划线）
  "quote": "被划的原文", "prefix": "前 32 字", "suffix": "后 32 字",
  "color": "yellow|green|blue|pink|purple", "style": "marker|wavy|line"
}
```

返回的钉子对象多出 `startOff endOff quote prefix suffix color style`（点状旧钉子这几项为 `null`）。

- `POST /api/pins/:id/style` `{ color?, style? }`：本人改划线样式。
- `GET /api/pins/mine?course=`：我的全部划线、想法、讨论（跨课程，按时间倒序，带 `courseTitle`、`itemTitle`），给「我的笔记」页。
- 其余（回复、投票、已解决、公开 / 私密、删除、请 AI）不变。

块的 `anchorKey` 规则和原来一样（`Pins.tsx` 的 `tagAnchors`；App 是 `markdown_view.dart`）：顶层段落、代码、表格按「所在小标题 id / 第几段」，列表按每一条算；块文字 = 该块 `textContent` 原样（不压空白）。

### 3.2 词库（新，`/api/vocab`，都要登录）

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/vocab` | 我的生词，`?status=new|learning|known`、`?due=1`（到期要复习的） |
| POST | `/api/vocab` | `{ word, context?, course?, page?, note? }` 加词（已有就更新语境），回这条 |
| POST | `/api/vocab/bulk` | `{ words: string[], source? }` 批量加（从词表加，最多 500） |
| POST | `/api/vocab/:word` | `{ note?, status? }` 改备注、手动标状态 |
| POST | `/api/vocab/:word/review` | `{ grade: 0|1|2|3 }` 复习打分，回更新后的这条 |
| DELETE | `/api/vocab/:word` | 删 |
| GET | `/api/vocab/stats` | `{ total, new, learning, known, due, today }` |

词条对象：`{ word, note, context, course, page, status, ease, intervalDays, dueAt, reps, lapses, createdAt, updatedAt }`。

### 3.3 词典（静态文件）

- `GET /dict/<分片>.json`：见第 2 节；`r` 是词频排名（越小越常见，0 表示没有），`g` 是空格分隔的标签（`zk gk cet4 cet6 ky toefl ielts gre`），`x` 是 ECDICT 的变形串（`p:过去式/d:过去分词/i:现在分词/3:三单/s:复数/r:比较级/t:最高级`）。
- `GET /dict/lists/index.json`：`[{ id, title, desc, count }]`；`GET /dict/lists/<id>.json`：`string[]`。
- 共用逻辑：`src/shared/dict.ts`（分片名、规范化、变形跳转、标签中文名）；Flutter 照抄同样规则。

## 4. 已有功能

第 5 节清单已全部完成（2026-12-16 夜）。各项的验证情况和已知限制见第 7 节；客户端的限制另见 `docs/app.md` 代码备忘。

## 5. 规划功能（夜间任务清单）

**网页 · 阅读器**
- [x] 选中文字弹浮动工具条（划线 5 色 3 样式 / 想法 / 讨论 / 查词 / 复制），手机长按同样可用
- [x] 划线覆盖层：马克笔、波浪线、直线；点已有划线弹出「删除 / 换样式 / 写想法 / 看讨论」
- [x] 讨论和想法：右栏（手机底部弹出）显示原文引用和讨论串，沿用原讨论面板（回复、AI、已解决）
- [x] 他人公开想法与讨论：别人的公开想法画灰色虚线，讨论画蓝色点线，右侧边栏有钉子（编号 = 讨论，「想」= 想法）
- [x] 本页笔记列表（本页的讨论 / 划线与想法），当前语言找不到原文的标出来
- [x] 旧点状钉子兼容显示
- [x] 「我的笔记」页（跨课程）

**网页 · 查词与词库**
- [x] 词典分片生成脚本 `scripts/dict.py` 与 `public/dict/`
- [x] `src/shared/dict.ts` 查词逻辑 + 单元测试
- [x] 查词卡片：音标、发音（浏览器朗读）、中文释义、英文释义、考试标签、变形、加入生词本（自动带上下文句子和出处）
- [x] 词库页 `/vocab`：生词本（筛选、搜索、备注、删除、导出 CSV）、复习（卡片 + 四档打分）、词表（浏览、一键加入）
- [x] 后端：迁移 v26（pins 加列、vocab 表）、接口、测试

**客户端（Flutter，`app/`）**
- [x] 四平台能编译：安卓、iOS、Windows、Linux（桌面端替换内嵌网页、拍照、安装包更新）
- [x] 讲义阅读器：选中文字菜单（划线 / 想法 / 讨论 / 查词 / 复制）、划线渲染、讨论面板（块内选择，跨段选择未做，见 `docs/app.md` 第 5 节）
- [x] 查词卡片 + 生词本 + 复习 + 词表
- [x] CI：四平台打包工作流（`.github/workflows/app.yml`）
- [x] `flutter analyze`、`flutter test`、Linux 桌面实际构建通过

## 6. 代码备忘

- 网页：`src/client/components/Pins.tsx`（钉子板，升级为划线板）、`src/client/reader/`（新：选区、定位、覆盖层、工具条、查词卡片）、`src/client/pages/Vocab.tsx`、`src/client/pages/Notes.tsx`。
- 后端：`src/worker/api/pins.ts`、`src/worker/api/vocab.ts`、`src/worker/db.ts`（v26）。
- 词典：`scripts/dict.py`（读 `.staging/ecdict/ecdict.csv`，原始数据不进仓库），产物 `public/dict/`。

## 7. 进度（夜间任务，接手先看这里）

| 时间 | 进度 |
| --- | --- |
| 12-16 夜 | 读完现状，写本文档；Flutter 3.50.3 SDK 装在 `/opt/flutter`（容器重建后要重装：`storage.googleapis.com/flutter_infra_release/releases/stable/linux/flutter_linux_3.50.3-stable.tar.xz`）；ECDICT 下载到 `/opt/dict/` |
| 12-16 夜 | 后端完成：迁移 v26（pins 加 7 列、vocab 表）；`/api/pins` 加区间字段、`POST /api/pins/:id/style`、`GET /api/pins/mine`；`src/worker/api/vocab.ts` 全部词库接口（每人上限 20000 词）；SM-2 纯函数 `src/shared/srs.ts`；测试 `tests/vocab.test.ts`、`tests/pins-range.test.ts` |
| 12-16 夜 | 网页词库完成：`src/client/dict.ts`（查词、词表、生词本客户端）、`components/WordCard.tsx`（查词卡片，可浮窗用）、`pages/Vocab.tsx`（`/vocab` 生词本 / 复习 / 词表）、`pages/Notes.tsx`（`/notes`）、`styles/vocab.css`；侧边栏加「学习工具」组；游客可进 `/vocab` 看词表 |
| 12-16 夜 | 网页阅读器完成：`src/client/reader/anchor.ts`（文字索引、选区↔定位、按原文和前后文找回）、`reader/SelectionBar.tsx`（浮动工具条）、`components/Pins.tsx` 重做为划线板（覆盖层画线、点划线弹菜单、查词浮窗、旧点状钉子照旧）、`styles/reader.css`、使用说明改写。去掉了原来的「提问或标记」按钮和 Q 快捷键（选中文字即可）。Playwright 实测：拖选→划线→刷新后仍在、换波浪线、发起讨论、双击/选中单词查词、点划线弹菜单，桌面 1400 与手机 390 宽都截图看过 |
| 12-16 夜 | Flutter 第一阶段完成：版本 0.6.0+9；平台工程仍本地生成，`app/tool/platform_setup.sh` 补权限和标题；桌面端内嵌网页改系统浏览器、签到改选图片、令牌存储 Linux 无钥匙串时退到文件；宽屏（≥900）用侧边导航栏；`flutter build linux --release` 通过并用 Xvfb 截图；工作流加 linux / windows / ios / macos 打包任务（安卓、iOS、Windows、macOS 只能等 CI 验证）。阅读器划线、查词、词库尚未做 |
| 12-16 夜 | Flutter 阅读器完成：`app/lib/features/pins/anchor.dart`（移植 `anchor.ts` 的定位与找回，`test/anchor_test.dart`）、`reader_ui.dart`（五色三样式工具条、触屏手柄）、`mark_sheet.dart`（点划线弹底部抽屉）；`markdown_view.dart` 每块一个 `SelectableRegion`，划线切进 `TextSpan`（马克笔底色 / 波浪线 / 直线；讨论蓝色点线；别人的公开想法灰色虚线）；想法与讨论走 `NewPinPage`，查词调 `showWordSheet`；`/api/pins` 改带 `notes=1`，列表改名「本页的讨论」「划线与想法」。Linux 桌面实测：拖选弹工具条、划线、点划线弹抽屉、选英文单词查词、发起讨论 |
| 12-16 夜 | Flutter 词库完成：`app/lib/data/dict.dart`（照抄 `dict.ts`，分片缓存在内存和 App 支持目录 `dict/`，断网可查已查过的分片；`test/dict_test.dart`）、`data/vocab.dart`（`/api/vocab` 全部接口、provider）、`data/notes.dart`（`/api/pins/mine`）、`features/vocab/word_sheet.dart`（`showWordSheet` 查词底部卡片，含变形跳转、标签、英文释义、加入生词本）、`vocab_page.dart`（生词本 / 复习 / 词表；复习支持键盘 1–4 与空格，`test/vocab_review_test.dart`）、`features/notes/notes_page.dart`（我的笔记）；入口在「我的 → 学习工具」。没有做发音（Linux 没有合适的 TTS 插件，暂时全平台不显示朗读按钮）；笔记点开只回到那一页，尚未定位到具体划线 |
| 12-16 夜 | Flutter 收尾：笔记→讲义定位并高亮（`LessonPage.focusPin`）、划线颜色样式持久化（`hlPref`，`TokenStore`）、宽屏侧栏加词库与我的笔记、宽屏点划线弹居中对话框、找不到原文的钉子在页面列表里标出（同网页措辞）；`test/focus_and_prefs_test.dart` |
| 12-16 夜 | 旧文案清理（后台「讨论收件箱」、学习页标签「讨论」、课程页空状态、首页文案、条目上的「N 个讨论」）；网站下载页 `/download`（`pages/Download.tsx`，侧边栏「协会」组，游客可看，链接 GitHub `releases/latest/download/<固定文件名>`）；工作流加 `release` 任务（`app-v*` 标签或手动勾选 release，五个平台打完后用稳定文件名发 Release）；`/api/app/version` 加可选 `?platform=`（`tests/app-version.test.ts`）。通知标题（`src/worker/api/pins.ts`）未改 |
| 12-16 夜 | 词库 / 查词 / 笔记审查（B）：**后端**——D1 一条语句最多 100 个绑定参数，`loadPins` 的 `IN (...)` 在一页钉子或「我的笔记」超过 100 条时会在线上报错，已分批 80 个一查；划线区间校验补「开始和结束要一起给」「偏移 ≤ 100 万」、改样式至少给一项；词库单词规范化认弯引号和各种连字符（`don’t`）；叫 `bulk` 的词原来无法改备注（和批量加路径冲突），已兼容；`?due=1` 改为到期最早的在前（原来按最近改动，复习队列截 100 个会漏掉最久没复习的）；标「已掌握」时 reps 至少 3，免得再复习把间隔缩回去。SRS：「模糊」不再算答对（reps 不加）、间隔取整、ease 上限 3.5、间隔上限 3650 天；契约第 2 节「复习算法」据此补充（「模糊」不计入连续答对）。私密想法在 `/api/pins`、`/mine`、`recent`、`counts`、后台列表对别人、游客、管理员都不出现（新测试逐接口检查），AI 接口拒绝标记，带回复的划线本人可删且回复和票一起清掉。**词典**——`scripts/dict-cs.json` 计算机术语表（221 条，合并进 `dict.py`：Python、hashable、closure、GitHub 等，释义排在 ECDICT 原释义前）；补收讲义里出现 ≥3 次的词组和「常用动词 + 小品词」短语动词（6425 条，`look up` 等）；`lookupWith` 对连字符复合词（non-pure、pre-compute）按各部分拼出释义并标注「仅供参考」，加 `-ves` 还原。**覆盖率**：CS61A/B/C 英文讲义随机 300 个词形（固定种子）能查到的比例从 97.0% 提到 98.7%；去重后 12158 个词形从 76.4% 提到 90.3%。分片格式不变（Flutter 不用改，但 Flutter 的 `lookup` 没有复合词拼接，需要的话照抄 `dict.ts`）。**网页**——CSV 导出防公式注入（`= + - @` 开头补单引号）并加备注列；复习里「忘了」的词排到队尾本轮再过一遍；复习快捷键忽略 Ctrl/Alt/Meta 组合和长按；「今天已复习 N 个词」实际是「今天新加的」，已删；查词在断网 / 5xx 时显示「词典没有加载出来」并可重试，而不是「词典里没有这个词」；我的笔记游客有登录提示、超过 100 条分页；手机上课程下拉框不再撑宽页面。验证：测试 485 个（446 通过、39 跳过、0 失败），`tsc`、`typecheck`、`build` 通过；本机 8795 端口登录后用 Playwright 看过桌面 1280 / 手机 390、浅色 / 深色 / 玻璃皮肤、游客、断网、CSV 内容、复习重排队，截图在 `.staging/shots/b-*.png`。未做：生词列表一次取全量（上限 2 万，已分页显示）；Flutter 端的复合词拼接与「模糊」规则无镜像实现（服务端算，不受影响） |
| 12-16 夜 | 网页阅读器审查（A）：发现并修了——①标题前的 `#` 锚点链接（`a.anchor`）被算进正文，标题划线多出 `#`、偏移错位（SKIP 选择器写成了不存在的类名）；②`boundary()` 对“元素容器 + 文字子节点”的端点（三击整段、拖到块边界）会跳到下一个文字节点，丢掉选区开头；③选区盖住整段 / 整个列表项时 `getClientRects` 多给一个整块大框，覆盖层画成整块色块（改成按文字节点取矩形 `rectsOf`，并滤掉公式 MathML 的 1px 框、隔着一整格的表格单元格不合并）；④选区端点落在公式中间只划半个公式（现在扩到整个公式）；⑤选区超过服务端 1000 字上限时接口报错（现在截到 1000 字并提示）；⑥选区拖出讲义（拖进目录、侧栏）时工具条直接消失（现在只取讲义里的那一头，两头都在外面如 Ctrl+A 才不弹）；⑦同一段文字重复划线会新建多条、从他人讨论上划线时连点会重复创建（现在已划过的改样式，保存期间有防重入；回复、投票、保存想法同样加了同步防重入）；⑧中英对照模式下块的位置标记全是“第几对段落”，和纯中文模式对不上、中英同文时容易落到英文栏（现在中文栏的标记和纯中文模式一致，英文栏加 `en:` 前缀，找回时本块优先）；⑨空白重排的找回只取第一处、不看前后文，现在多处命中时也按前后文打分，且压缩空白的映射算一次缓存；⑩练手题里的代码编辑器（Monaco / CodeMirror）文字被算进索引、敲字触发重算（现在跳过）；⑪点工具条以外的地方不收起划线菜单（现在会）；⑫键盘用户到不了工具条（现在选中文字后按 Tab 直接进，Esc 关）；⑬窗口失焦时“按着鼠标”状态可能卡住导致工具条不再弹（加了 blur 复位）；⑭`resolveAnchor` 用了 `CSS.escape`（jsdom 里没有，静默失败），改成不依赖它。性能（cs61c lec32，2.8 万字、97 处划线，Playwright 实测）：`buildIndex` 中位数约 4–7 ms，一次重新定位稳定后 8–15 ms，静止时观察器不再触发重算（MutationObserver 忽略覆盖层和编辑器，ResizeObserver 只看讲义根节点，不会互相触发）；打开 `localStorage["hiana.perf"]="1"` 后耗时记在 `performance` 的 `hl:buildIndex`、`hl:layout`。深色 / 玻璃 / Material 皮肤的工具条底色不透明已断言并截图。`tests/anchor.test.ts` 23 个、`npm run e2e` 19 个场景全过 |
| 12-16 夜 | 客户端审查与集成测试（C）：**跨段选择做了**——整页列表外套一个 `SelectableRegion`（`features/pins/reader_selection.dart`），每块挂 `SelectionListener`，起点块 + 偏移、结束偏移可超出起点块（`anchorFromPageRange`），偏移和选中文字对不上时整页按文字找回；跨块划线按块拆开各画一段；Flutter 的懒加载列表里被选中的块不会被回收，实测可行；选区超过 1000 字提示。**修的问题**：页面退出后请求返回时 `ref` 已失效（划线、讨论、想法、回复、删除、加生词、复习、词表加词、标记完成）改用 ProviderContainer；登录失败 setState 无 mounted 检查；讨论页发起后闪「讨论不见了」；词典磁盘缓存文件损坏后永远查不到（现在删掉重取，先写临时文件再改名，不是词典的 200 页面不入缓存）；断网查词显示「词典里没有这个词」（现在提示网络并可重试）；分片内存缓存无上限（上限 12 片，词表页 100 行并发取分片限 4 路）；ErrorCard 直接显示 `Exception:`/Dio 原文（统一 `friendlyError`）；`LookupBuilder` 未处理异常；复习四档按钮在 390 宽溢出 3.2px（`HxButton` 加 `hPad`、文字截断）；令牌文件兜底并发写互相覆盖（排队 + 原子改名）、钥匙串读失败拖垮所有请求；桌面选图超 8 MB 的 `FormatException` 未捕获；笔记页颜色不跟深色；外链 `launchUrl` 无浏览器时未处理；桌面鼠标松手弹工具条在只是点了别处时也会弹（现在要求这次按下到松开选区变过）。**测试**：`flutter test` 60 个（新增跨段选择 3、词典服务 5），`integration_test/app_test.dart` 13 个场景全过（Xvfb + 本地后端，约 1 分 20 秒）；`IT_SHOTS=目录` 顺带存手机宽度截图 `c-*.png`。未做：表格和夹插图的块里划线仍不画；安卓 / iOS 触屏选择流程没有真机验证
| 12-16 深夜 | 第二轮收尾：客户端查词补上复合词和 -ves（与网页一致）；集成测试跨段用例改为不依赖字体宽度。GitHub 上最后一次运行全绿：Web（单元 + 端到端 19 个场景）、App（检查、集成测试 14 个场景、安卓、iOS、Windows、Linux、macOS 打包）。第 8 节清单全部完成 |


## 8. 第二轮审查清单（12-16 夜，负责人要求「好好 review、要自动化」）

**自动化测试与 CI**
- [x] 网页端到端测试（Playwright，`tests/e2e/web.e2e.mjs`，19 个场景）：划线 / 换样式 / 删除 / 写想法 / 讨论 / 查词 / 加生词 / 复习 / 词表批量加 / 我的笔记跳转 / 游客 / 手机 / 皮肤；`npm run e2e` 一条命令构建、起本地服务（临时数据库）、跑完、出截图到 `.staging/e2e/`
- [x] `reader/anchor.ts` 单元测试（jsdom，`tests/anchor.test.ts`，23 个）：选区↔定位、跨段、公式跳过、找回打分
- [x] Web 工作流：推到 `claude/**`、`feat/**` 分支也跑；加端到端任务，截图无论成败都上传（只在 CI 里装 Playwright，不进 `package.json`）
- [x] 客户端集成测试（`app/integration_test/app_test.dart`，`bash app/tool/integration.sh` 一条命令；CI 任务 `integration`）：Linux 桌面在 Xvfb 下对本地后端跑登录、游客、划线（换样式、删除）、跨段划线、想法、讨论、查词、生词本、复习、词表、我的笔记、宽屏；13 个场景
- [x] 客户端发布自动化：打 `app-v*` 标签时五个平台的安装包一起发到 GitHub Releases；桌面端检查更新走浏览器下载页

**功能审查与补漏**
- [x] 网页阅读器代码审查（选区边界、公式和代码块、练手题、深色和玻璃皮肤、键盘可达、性能）并修复（发现的问题见第 7 节）
- [x] 词库 / 查词 / 我的笔记 / 后端接口代码审查并修复（含游客、空状态、错误提示、权限）
- [x] 旧文案清理：后台「蓝色钉子」、课程页「提问或标记」等改为「划线与讨论」口径
- [x] 网站「客户端下载」页（五个平台，链接 GitHub Releases）
- [x] 客户端代码审查（多段选择、表格、游客、手机布局）并修复能修的：多段选择已做，修的问题见第 7 节 C 行

## 变更记录

| 日期 | 改了什么 |
| --- | --- |
| 2026-12-25 | 划线操作条、查词浮窗：页面真的滚动超过 4 像素才收起，迟到的滚动事件和手指轻微抖动不再把刚打开的操作条关掉（端到端测试在机器繁忙时偶发失败的原因） |
| 2026-12-16 | 客户端跨段选择、代码审查修复、集成测试与 CI 任务 `integration`（见第 7 节 C 行，第 8 节两项已勾） |
| 2026-12-16 | Flutter 端查词卡片、生词本、复习、词表、我的笔记完成（见第 7 节） |
| 2026-12-16 | 网页端划线与讨论、查词、词库、我的笔记上线到分支 `claude/busy-galileo-v2k37t`（未合并 `main`） |
| 2026-12-16 | 新建：负责人夜间任务（划线与讨论、查词与词库、跨平台客户端）的方案、接口约定与清单 |
| 2026-12-16 | 网页阅读器审查：修了 14 处问题（标题 `#` 计入正文、元素端点跳节点、整块色块、公式半选、1000 字上限、拖出讲义、重复划线、对照模式标记、编辑器文字入索引、键盘进工具条等，见第 7 节）；新增 `tests/anchor.test.ts`、`tests/e2e/`（`npm run e2e`）；`web.yml` 加分支触发和端到端任务 |
| 2026-12-16 | 词库 / 查词 / 我的笔记审查：D1 绑定参数分批、校验补全、词典加计算机术语表和词组、复习与导出修复（见第 7 节） |
