# 分支：App（学员端，四平台）

> 架构位置：底座的一部分（总图见根目录 `README.md`）。
> 最后整理：2026-12-24。改这份文档时在文末「变更记录」加一行，不另起新文件。

## 1. 定位与边界

学员端客户端，覆盖**安卓、iOS、Windows、Linux**（macOS 顺带，非承诺），Flutter + flutter_miuix（HyperOS 风格）。2026-12-06 曾暂停；**2026-12-16 负责人要求做跨平台客户端，恢复开发**（计划见 `docs/annotations.md` 第 5 节）。

## 2. 负责人的决定

| 日期 | 决定 |
| --- | --- |
| 11-10 | 不动 App，除非负责人明确要求 |
| 11-30 | 手机 App 暂时不管外观（仍是 HyperOS 风格） |
| 12-06 | **关掉 App 随 `main` 自动发版**（至今有效：只有 `app/`、`claude/` 开头的分支、`app-v` 标签或手动运行才打包） |
| 12-16 | 要做 Flutter 客户端，安卓、苹果、Windows、Linux 跨平台；App 恢复开发 |

## 3. 已有功能（0.99.1）

- 课程分类、课程页（介绍与资源 / 课程内容）、条目页（选择和填空原生作答，代码题跳网页）、知识块卡片和大纲、长按段落钉问题、校内 / 校外账号、协会介绍、签到。
- 版本号 0.x.x（内测），构建号只能往上加；服务器 `/api/app/version` 对旧版 1.x 回 `latest: 1.99.0`。
- 本地升级：App 内下载并打开系统安装器；安装包走本站 `/api/app/apk` 转发 GitHub Releases。
- 工作流打通用包和按芯片分的三个小包，另有 Linux（tar.gz）、Windows（zip）、iOS（未签名 ipa）、macOS（zip）打包任务；`app/`、`claude/` 开头的分支、`app-v` 开头的标签或手动运行才打包（`.github/workflows/app.yml`）。
- **数学公式原生排版**（`core/md_math.dart`、`core/tex.dart`、`widgets/math_view.dart`，用 flutter_math_fork）：行内和独立公式的识别规则与网页 `src/client/markdown.ts` 一致；过长的独立公式横向滚动；解析失败时显示 LaTeX 原文。脚注、原始 HTML、站内相对地址的配图也按网页规则处理（`core/footnotes.dart`、`core/md_prepare.dart`）。
- **讲义中文 / 英文 / 对照三档**（`features/courses/lesson_lang.dart`、`core/bilingual.dart`）：上英下中，相同的代码、公式、配图只显示一次；选择记在本机；没有英文版时显示中文并说明。
- **请假**（`features/leave/`）：签到页的「请假」一节，提交申请、查看结果、撤回。仅限校内账号。
- **限时测验**（`features/exam/`）：讲义页有入口；单选、多选、填空、代码题作答，服务器时间倒计时，停手两秒自动保存，到时自动交卷；交卷前不显示答案，交卷后显示得分、标准答案和讲解。
- **作业（OJ）查看**（`features/homework/`）：讲义页有入口；看题面（中文 / 英文）、提交记录、逐个用例的判题结果和提交的代码；写代码跳网页作业台。与网页一致，有 OJ 作业的条目不再显示旧练手题。
- **新生任务**：CS50x 由本人点「我已完成」，可以撤销。场地签到、CS50x 证书表单和后台证书确认已删除；以前的场地签到记录仍会显示。
- **全局错误兜底**（`app/error_guard.dart`）：没有接住的错误不让程序退出；某一块构建失败时在原位置显示中文提示卡片。
- 宽窗口（≥ 900 逻辑像素）用左侧 `MiuixNavigationRail`，窄屏仍是底部浮动标签栏（`lib/app/home_shell.dart`）。

## 4. 待处理

- 删掉 GitHub 上坏的 `app-v` 发布，CI 加检查（`pubspec.yaml` 的 `version:` 已恢复，现为 `0.99.1+11`）。
- [x] 删场地签到和 CS50x 证书界面，补「我已完成」（12-24）。
- [x] 请假入口、显示公式、讲义三档语言、限时测验、作业查看（12-24）。
- 后台的请假审批还没有原生界面，管理员在网页处理。
- 作业在 App 里写代码并提交（现在跳网页）。
- 用户名注册和补填、选文件导入课程包（平板 / 桌面侧边导航已做）。
- 和网站同步的约 42 处旧文案。
- 网页和 App 怎么统一（AI 建议签到、首页、通知留原生，课程等用网页视图）。
- 评审遗留：巨石文件、测试覆盖。

## 5. 代码备忘与坑

- 禁止 Material 控件（`app/tool/check_no_material.sh`）；不要对整个 `app/lib` 跑 `dart format`。
- 发布前：`flutter analyze`、`flutter test`、`bash tool/check_no_material.sh`。
- 钉子位置标记和网页同一套规则（`app/lib/widgets/markdown_view.dart`）。
- **划线与讨论阅读器**（2026-12-16，`markdown_view.dart` + `features/pins/`）：每个内容块自己是一个 `SelectableRegion`（纯 widgets，手柄用自写的 `HxSelectionControls`，菜单用 `contextMenuBuilder` / 桌面鼠标松手后弹的浮层，不用 Material 的 `SelectionArea`）；块内偏移取自 `SelectionListener` 的 `SelectedContentRange`，和块文字对不上时退回「在块文字里搜选中的字」；块文字 = 这块所有 `Text.rich` 的纯文字连起来（项目符号不算），和屏幕上看到的一致，所以偏移和网页对富文本块（公式、行内代码）可能差几个字，找回靠 `quote + prefix + suffix`（`anchor.dart` 移植自 `anchor.ts`，测试 `test/anchor_test.dart`、`test/reader_marks_test.dart`）。
- **阅读器的限制**：① 跨段选择已支持：整页列表外套一个 `SelectableRegion`（`features/pins/reader_selection.dart`），每块挂 `SelectionListener`，定位取起点块 + 偏移，结束偏移可超出起点块（和 `docs/annotations.md` 3.1 一致），跨块划线按块拆开各画一段；一次最多 1000 字；② 划线只画在「只含一段文字」的块上（段落、标题、列表条、代码、只有一个段落的引用），表格和夹插图的块里能选能存、但不画；③ 找不到原文的划线只在页面底部列表里（列表里标「当前语言的讲义里找不到这段原文」）；④ 讨论的蓝色点线、别人想法的灰色虚线只在文字上，右侧没有编号边栏；⑤ 点划线：窄屏弹底部抽屉，宽屏（≥900）弹居中对话框（`MiuixOverlayDialog`）；⑥ 划线颜色样式存在本机（`TokenStore` 键 `hiana_hl_pref`），下次启动还记得；⑦ 旧的段落长按钉问题取消了（和选择冲突），练手题长按仍可发起讨论；⑧ 手机上的触屏选择流程（长按拖手柄 → 工具条）只在桌面做了实测，安卓、iOS 待 CI 包验证。
- **公式的坑**：① 解析出来的公式树带 `GlobalKey`，同一条公式画几次就要解析几次（`texTree`），不能共用；② 公式在划线里是整条选中的一个单位，算进偏移的文字与 KaTeX 的可见文字一致（`texText`），网页和 App 的划线才能互相找回；③ flutter_math_fork 不支持的写法先在 `prepareTex` 里改写，仍失败的显示原文。
- **对照的坑**：对照时英文栏的钉子位置带 `en:` 前缀，中文栏和纯中文时一样；`bilingual.dart` 与 `src/client/bilingual.ts` 逐条对应，改一边就要改另一边，并用 `test/fixtures/bilingual.json`（网页版输出）核对。
- **AI 自定、待复核**（12-24）：请假日期用滚轮选，默认最近的晚自习日；测验保存失败时每 10 秒重试一次，到时交卷失败时每 5 秒重试一次；完成凭证按测验名称显示，打印版在网页；桌面端请假附件不压缩，上限 740 KB。
- 只有 `lib/app/miuix_root.dart` 可以 import `material.dart`（`MaterialApp` 和透明 `Material` 只作底座，flutter_miuix 的输入框依赖它们）；其他文件只 import `flutter/widgets.dart` 和 `flutter_miuix`。
- 写组件参数前先查 `app/.claude/skills/flutter-miuix/references/`（flutter_miuix 官方附带的组件说明，Apache-2.0，给 Claude Code / Codex 读的工具资料，不是项目文档），不要凭记忆猜。

## 6. 开发手册（原 `app/README.md`）

**第一次运行**：仓库里只有 `lib/` 和配置，各平台工程目录本地生成一次（不覆盖已有代码），再跑一次 `tool/platform_setup.sh` 补联网权限、相机说明、窗口标题和应用名：
```bash
cd app
flutter create . --org win.shanmoew --project-name hiana_app --platforms=android,ios,linux,windows,macos
bash tool/platform_setup.sh
flutter pub get
flutter run
# 国内网络：export PUB_HOSTED_URL=https://pub.flutter-io.cn FLUTTER_STORAGE_BASE_URL=https://storage.flutter-io.cn
# 连本机后端：仓库根目录 npm run dev:bun，然后 flutter run --dart-define=HIANA_API=http://10.0.2.2:8787
```
`android/`、`ios/`、`linux/`、`windows/`、`macos/`、`.metadata` 等生成文件已写进 `.gitignore`，CI 每次重新生成并运行 `platform_setup.sh`，不要提交。Linux 本机构建需要 clang、cmake、ninja、libgtk-3-dev、libsecret-1-dev。

**目录**
```
lib/main.dart
lib/app/          miuix_root.dart 根组件（唯一 import Material 的地方）、hiana_page.dart 页面骨架（可折叠大标题、下拉刷新、安全区）、
                  home_shell.dart 底部导航 + 左右滑动切换（启动时检查强制更新）、page_transition.dart HyperOS 式页面推入
lib/core/         heatmap.dart 热力图、md_*.dart 与 tex.dart 讲义和公式、bilingual.dart 中英对齐、footnotes.dart 脚注（移植自网页的对应文件）
lib/data/         接口模型、网络客户端、令牌存储、状态；admin.dart 后台接口；leave.dart、exam.dart、homework.dart 请假、测验、作业；local_library.dart 本机导入的课
lib/features/     auth、home、checkin、profile、courses、notices、pins、start、leave、exam、homework、admin、web（内嵌网页）、about
lib/widgets/      分组卡片、提示卡片、热力图；kit.dart 列表行、确认框、要登录才能看的图片
```

**和网站的接口**：App 和网站共用接口。请求头带 `X-Hiana-Client: app` 时，登录接口在返回体里给 `token`，之后用 `Authorization: Bearer <token>`；`GET /learn/<课>/course.json`、`/learn/<课>/<页>.md` 取课程包和讲义原文（发布的课程包走 `GET /api/packages/<课>`）；`GET /api/association` 协会介绍；`GET /api/app/version` 检查更新。只能在浏览器里跑的（代码题、开场动画、签到表、课程包格式说明）在内嵌网页打开，`lib/features/web/web_page.dart` 把令牌写进 `hiana_s` Cookie。

**发布**：工作流打 APK 发 Releases 后，在数据库 `settings` 表改三项：`app_latest_version`（最新版本号）、`app_min_version`（低于它强制更新）、`app_apk_url`（留空，默认走本站 `/api/app/apk`）。版本号内测期间 `0.x.x`，`pubspec.yaml` 的构建号只能往上加（1.3.1+5 之后是 0.4.0+6），否则不能覆盖安装；旧 1.x 版不带 `?scheme=0` 请求 `/api/app/version`，服务器告诉它最新是 `1.99.0`。

**发布流程与各平台下载**（2026-12-16）：打 `app-v<版本>` 标签（或在 Actions 页手动运行并勾选 release），安卓、iOS、Windows、Linux、macOS 五个平台都构建成功后，`release` 任务用固定文件名发到同一个 GitHub Release：`hiana-android.apk`、`hiana-ios-unsigned.ipa`、`hiana-windows-x64.zip`、`hiana-linux-x64.tar.gz`、`hiana-macos.zip`（改名会让网站 `/download` 页的链接失效；`worker` 里的 `RELEASE_ASSETS` 要同步）。网站下载页 `/download` 的链接是 `https://github.com/SSSSSmilewei/HIEU-HINA/releases/latest/download/<文件名>`，iOS 包未签名，页面如实说明要用 AltStore、Sideloadly 自行签名。
**检查更新的调用**：`GET /api/app/version?scheme=0&platform=<android|ios|windows|linux|macos>`（`platform` 可省，默认 `android`，未知值回 400）。原有字段 `latest`、`min`、`apkUrl` 不变；新增 `downloadUrl`（安卓同 `apkUrl`，其他平台是上面的 Release 文件直链）和 `downloadPage`（`<站点>/download`）。桌面端和 iOS 不能自更新，发现 `latest` 比本机新就提示并打开 `downloadPage`（或 `downloadUrl`）；低于 `min` 时强制提示。

**签名证书**（只需做一次）：安卓要求新旧安装包用同一份证书签名，才能覆盖安装。发布时工作流从 GitHub secrets 取证书，没有配置就停止发布。

1. 在自己的电脑上生成证书（需要装 JDK）。命令会要求设置一个密码，证书和密钥使用同一个；`-alias` 必须是 `hiana`：
   ```bash
   keytool -genkeypair -v -storetype PKCS12 -keystore hiana.jks -alias hiana -keyalg RSA -keysize 2048 -validity 10000
   ```
2. 把证书转成一行文字：Linux 用 `base64 -w0 hiana.jks`，macOS 用 `base64 -i hiana.jks`，Windows PowerShell 用 `[Convert]::ToBase64String([IO.File]::ReadAllBytes("hiana.jks"))`。
3. 打开 GitHub 仓库的 Settings → Secrets and variables → Actions → New repository secret，新建两项：`ANDROID_KEYSTORE_BASE64`（上一步的文字）、`ANDROID_KEYSTORE_PASSWORD`（第 1 步的密码）。
4. `hiana.jks` 和密码另外备份两份，不要放进仓库。证书丢失后，新版本无法再覆盖安装旧版本。

**已经安装旧版的手机需要先卸载再安装一次**：旧安装包用的是临时调试证书，与固定证书不同，系统会拒绝覆盖。账号数据在服务器上，不受影响；只存在本机的内容（导入到本机的课程、外观设置、登录状态）会清空。以后的版本可以直接覆盖安装。

## 7. 设计说明（原 `app/DESIGN.md`）

- 以 miuix / HyperOS 规范为准：颜色、字号、圆角、动效都用 flutter_miuix 的主题角色，不自己写色值。
- 只有一个「花力气」的视觉元素：**学习热力图**（首页 17 周迷你版，「我的」页总览加分平台小图，点格子看当天次数；颜色取主色五档深浅）。其余保持 HyperOS 原样：分组卡片、可折叠大标题、底部三个标签；不加渐变、阴影和装饰插图。
- 所有页面套 `HianaPage`：大标题和列表共用一个滚动行为（否则折叠不联动）；两侧让出刘海和挖孔；标签页底部让出导航栏高度。三个标签放在横向分页器里，左右滑动也能切换。
- 文案：按钮写清会发生什么（「打卡」「激活账号」「绑定并同步」），成功提示对应写；错误直接显示后端返回的中文说明；不写「请」「成功地」「简单」，不用感叹号。提示卡片（`NoticeCard`）出错用 error 角色、普通说明用 secondary 角色。
- 参考过（只学结构和交互，没复制代码，它们是 GPL / AGPL，本仓库 MIT）：NexioSchedule（页面骨架、标签分页）、KernelSU 管理器的 Miuix 主题（警告卡片）、Mishka（设置页分组）、awesome-miuix 清单。

## 8. 平台降级决定（2026-12-16，AI 自定，待负责人复核）

| 功能 | 安卓 / iOS | Windows / Linux（macOS 同桌面规则，除内嵌网页） |
| --- | --- | --- |
| 内嵌网页（`features/web/web_page.dart`） | webview_flutter，写入登录 Cookie | 没有内嵌网页组件：自动用系统浏览器打开，页面上留说明和“再次打开”按钮。浏览器里没有 App 的登录状态，要再登录一次（已接受）。macOS 有 WKWebView，仍内嵌（未验证） |
| 签到拍照（`data/photo.dart`） | 只开相机，不给相册 | 没有相机接口：改为选一张图片文件，原图上传（上限 8 MB）；这条放宽了“只能现场拍”的规则，桌面签到的防作弊靠服务器侧时间窗口和口令，是否保留桌面签到待负责人定 |
| 后台公告插图 | 相册选图并压缩 | 选文件 |
| 安装包自更新（`data/updater.dart`） | 安卓下载并交给系统安装器 | 其他平台一律打开浏览器下载页（`Updater.canInstall` 判断，原有逻辑） |
| 令牌和外观存储（`data/token_store.dart`） | Keystore / Keychain | Windows 用系统加密存储；Linux 用 libsecret。**Linux 没有钥匙串服务时插件会在 C++ 里直接崩进程**（本机无头环境实测），所以启动前先用 `gdbus` 探测 `org.freedesktop.secrets`，没有就退到应用支持目录的 `hiana_secure.json`（权限 600，不加密） |
| 导出 CSV（`open_filex`） | 交给系统应用 | 插件在 Linux / Windows 用 `xdg-open` / 系统关联打开，未逐平台验证 |
| 版本检查 | 同 | 同；服务端 `/api/app/version` 的 `apk` 地址对桌面端无意义，只用版本号提示 |

CI 里的平台配置由 `app/tool/platform_setup.sh` 完成：安卓 INTERNET 和安装权限、iOS 相机与相册用途说明、macOS 沙盒的 `network.client` 与选文件、窗口标题“海纳协会”（Windows 标题用 `\u` 转义，避免 MSVC 代码页乱码）。iOS 产物是未签名 ipa，装机要自行重签；macOS 的钥匙串在沙盒下可能还需要签名后的 entitlement，未验证。

## 9. 评审遗留

- [x] P1-17（12-24 已处理）：App 里的场地签到（`features/checkin/checkin_page.dart`）和 CS50x 证书表单（`features/start/start_page.dart` 的 `_CertForm`）服务器已回 409 / 410；删证书界面时**必须同时补「我已完成」**（App 里没有调用 `/api/start/done/cs50x`），否则新生任务卡死一项。
- P2：巨石文件（`models.dart` 990 行、`ui.dart` 922、`profile_page` 911、`home_page` 791、`markdown_view` 750）；测试 405 行对 1.9 万行（`api_client` 错误分支、`compareVersion`、签到阶段边界没测）；`kindLabel` 两处定义文案不一（「场地」和「大创场地」）；`check_no_material.sh` 的 Icons 检查按整行排除有漏报。`main()` 的全局兜底 12-24 已补。
- 原 README「还没做」：iOS 只保证模拟器能跑（现已加 CI 打包，未在真机验证）；签到表打印要在浏览器里开；导入课程包只能粘贴 JSON。

## 变更记录

| 日期 | 改了什么 |
| --- | --- |
| 2026-12-25 | 修：没有钥匙串的 Linux 上，登录、外观、讲义语言各自排队写同一个令牌文件会撞车（CI 集成测试查出），改成全局一条队列；对照模式里只有文字被翻译的代码、两边相同的短行只显示一次，规则同网页 |
| 2026-12-24 | 0.99.1+11：公式原生排版、讲义三档语言、请假、限时测验、作业查看、「我已完成」、全局错误兜底；删除场地签到、证书表单和后台证书确认；加「签名证书」一节。`flutter test` 83 个通过；`tool/integration.sh` 19 个场景通过（新增 5 个，见 `integration_test/native_pages.dart`；作业的提交记录用样例数据）；`flutter build linux --release` 通过。安卓、iOS、Windows、macOS 未在本机构建 |
| 2026-12-17 | 版本号改为 0.99.0+10，与网站版本对齐（负责人定）；构建号从 9 往上加到 10 |
| 2026-12-16 | 跨段选择；客户端审查修复（异步后 `ref` 失效、词典缓存损坏与断网提示、手机宽度溢出、令牌文件并发写等，详见 `docs/annotations.md` 第 7 节 C 行）；`integration_test/app_test.dart` + `tool/integration.sh`（本地后端 + Xvfb，13 个场景），CI 任务 `integration`；`flutter test` 60 个通过 |
| 2026-12-16 | 阅读器收尾：「我的笔记」点卡片跳讲义时 `LessonPage(focusPin:)` 滚到那颗钉子所在块并短暂高亮（块级淡色底，约 2.4 秒；一屏一屏翻到该块再对齐，原文找不到则停在底部）；划线颜色样式持久化；宽屏左侧导航栏加「词库」「我的笔记」两项（推入二级页，非标签）；宽屏点划线改居中对话框；页面底部列表给找不到原文的钉子标「当前语言的讲义里找不到这段原文」（`unresolvedPinsProvider`）。`test/focus_and_prefs_test.dart`；analyze 无新增，`flutter test` 全过，`check_no_material.sh` 通过，`flutter build linux --release` 通过 |
| 2026-12-16 | 讲义阅读器重做为「划线与讨论」：块内选中文字弹工具条（五色三样式划线 / 写想法 / 讨论 / 查词 / 复制），划线画进文字，点划线弹抽屉；`Pin` 加区间字段，`/api/pins` 带 `notes=1`，新增 `setPinStyle`、`setPinVisibility`；列表改名「本页的讨论」「划线与想法」；限制见第 5 节。analyze 无错误，`anchor_test`、`reader_marks_test` 通过，Linux 桌面 Xvfb 实测拖选、划线、点划线、查词、发起讨论 |
| 2026-12-16 | 加词库与我的笔记：`lib/data/dict.dart`、`vocab.dart`、`notes.dart`，`lib/features/vocab/`（查词卡片 `showWordSheet`、词库页）、`lib/features/notes/`；入口在「我的 → 学习工具」；详见 `docs/annotations.md` 第 7 节 |
| 2026-12-16 | 恢复开发，定位改为四平台：版本 0.6.0+9；加 Linux / Windows / macOS 平台；桌面端内嵌网页、拍照、令牌存储降级（第 8 节）；宽屏侧边导航；`tool/platform_setup.sh`；工作流加四个平台打包。本机验证：analyze 无错误、测试通过、`flutter build linux --release` 通过并 Xvfb 截图；安卓、iOS、Windows、macOS 构建只能等 CI |
| 2026-12-06 | 并入 `app/README.md`（第 6 节）、`app/DESIGN.md`（第 7 节）、旧根 README 的 App 接口说明、评审的 App 遗留（第 8 节） |
| 2026-12-06 | 新建：合并原 `platform.md` 第 8 节、`code-notes.md` 的 App 部分、评审的 App 问题，以及 12-06 的决定 |
