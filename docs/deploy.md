# 分支：部署、运维与工程（网站、判题服务、Forgejo、运行环境、域名、迁移、代码健康）

> 架构位置：底座的一部分（总图见根目录 `README.md`）。
> 最后整理：2026-12-06。改这份文档时在文末「变更记录」加一行，不另起新文件。

## 1. 定位与边界

所有服务跑在哪、怎么上线、怎么迁移、怎么装和维护，以及不属于某一个功能的工程问题（前端打包、命名、巨石文件等）。判题服务和 Forgejo 的「功能」在 `workspace.md`，判题服务的接口和本机运行在 `workspace.md` 第 7 节。

## 2. 负责人的决定

| 日期 | 决定 |
| --- | --- |
| 11-16 | 代码仓库用 Forgejo（理由见第 8 节） |
| 11-18 | 视频嵌外站，不自托管 |
| 11-30 | 先在本地做成形，再统一上线 |
| 12-02 | 判题必须有真正的服务器 |
| 12-06 | **最终完全不依赖 Cloudflare**：网站、数据库、判题、Forgejo、浏览器运行环境全部放学校服务器 |
| 12-06 | 学校服务器批下来之前，先让全部功能跑起来，环境由 AI 选（第 4 节） |
| 12-06 | 学校表示全力支持；AI 手把手教负责人申请和配置 |
| 12-06 | 域名用负责人在阿里云买的 `hina.club`；AI 教解析和备案 |
| 12-06 | `SESSION_SECRET` 不单独修，随整站迁移重做（会话密钥改成配置项） |
| 12-06 | Pyodide 等浏览器运行环境不依赖 jsdelivr，放自己的服务器 |
| 12-06 | Forgejo 密钥曾泄露（PR #21）：正式部署时一律重新生成 |
| 12-06 | Cloudflare 预览构建失败：AI 去查原因 |
| 12-06 | 工作做完后一次提交；本机合并四条分支后推送、开一个大 PR |
| 12-06 | 评审的 P2 由 AI 按推荐做法分批修，不逐条问；改动行为的仍先问 |

已作废：11-22「平台留在 Cloudflare 免费额度上」。

## 3. 现状

| 部分 | 现在 |
| --- | --- |
| 网站 | Cloudflare Workers + D1 + R2；`main` 连着 Cloudflare 自动构建（构建 `npm install && npm run build`，部署 `npx wrangler deploy`），**推到 `main` 就是上线**；线上还是 11-26 的版本 |
| 判题服务 | 只在本机跑过 |
| Forgejo | 只在本机试装过（`docker start hiana-forgejo-dev`，开机不会自己起）；`deploy/forgejo/` 有一键安装脚本 |
| 运行环境 | Pyodide、sql.js 从 jsdelivr 加载；地址和版本只写在 `src/client/runtimes.ts` 一处 |
| 域名 | `study.shanmoew-denied.win`（将来 `hina.club`） |
| App 安装包 | 本站 `/api/app/apk` 转发 GitHub Releases；12-06 起合并到 `main` 不再自动发版 |
| 数据库 | 结构在 `src/worker/db.ts`，启动时自动迁移，到 v25；**只做加法**；对外接口路径不改（旧版 App 还在调） |
| HTTPS | 公网 HTTP 一律 308 跳同地址 HTTPS（保留路径、参数、方法），HTTPS 带一年 HSTS；localhost 和回环地址保留 HTTP；反代（Caddy、cloudflared，12-11 起）后面按 `X-Forwarded-Proto: https` 认客户端真实协议，不跳转、照加 HSTS（进程只绑 127.0.0.1，可信任该头）；`assets.run_worker_first` 必须保持 `true`（所有资源请求都走 Worker，留意请求用量） |
| 预备栈（蛟龙） | 12-10 建成，全套一键点火：`deploy/standby/` 五个用户级 systemd 单元（沙箱、判题 8790、Forgejo dev 容器 3310、平台 8787+专用库 `.local/standby.sqlite`）。`bash deploy/standby/install.sh` 安装，`systemctl --user start hiana-standby.target` 点火，`bash deploy/standby/status.sh` 体检；当天实测平台/判题（1196 题）/Forgejo 三处全绿。学校服务器不管用时顶上，切 `study.hina.club` 用 `deploy/standby/takeover.py`（阿里云 DNS API，钥匙 `~/.config/hiana-standby/aliyun.env` 未配、脚本未联调）。接管前还缺生产密钥（`.dev.vars` 只有本机值，`WXPUSHER_SPT` 等真实密钥在 Cloudflare 那边） |

**Worker 的密钥和变量**（Cloudflare → Workers → 设置 → 变量和机密；本机写 `.dev.vars`，模板 `.dev.vars.example`）

| 名称 | 作用 |
| --- | --- |
| `FIRST_ADMIN_CODE` | 还没有管理员时，学号 254030411 用它代替邀请码注册成管理员 |
| `GITHUB_TOKEN` | 热力图读 GitHub 贡献日历 |
| `AI_API_KEY`、`AI_PROVIDER`、`AI_BASE_URL`、`AI_MODEL` | AI（默认智谱 GLM-4-Flash）；改为学生自填密钥后，`AI_API_KEY` 只作管理员可选兜底 |
| `WXPUSHER_SPT` | 微信通知 |
| `JUDGE_URL`、`JUDGE_TOKEN` | 判题服务 |
| `FORGEJO_URL`、`FORGEJO_TOKEN`、`FORGEJO_PUBLIC_URL` | 代码仓库 |
| `FILES`、`IMAGES` | R2 存储桶绑定（签到照片、头像等） |
| `SESSION_SECRET` | 不填时第一次访问自动生成、存进数据库（已知风险，见第 9 节 P1-1，随迁移重做） |

## 4. 规划

| 阶段 | 内容 |
| --- | --- |
| E-1～E-5 服务器与迁移 | 12-10 起服务器线专档化：学校服务器、蛟龙预备栈与接管、域名备案、D1 迁移的现状、规划和待办全部移到 `docs/server.md` |
| E-6 出题材料私有 | 隐藏测试、错解、评分要点放开发者私有仓库，判题服务从那里读 |
| F 合并与大 PR | 负责人说做完后：工作区一次提交到 `feat/motion`；本机按顺序合并 `feat/oj-cs61a` → `feat/material-you` → `feat/profile` → `feat/motion`，每步跑三道门禁；推送、开一个大 PR，负责人确认后合并；上线后逐页检查（首页、课程、讲义、做题、刷题、排行、签到、请假、主页、后台；手机宽度和深色）；清理旧分支（本机 26 条、远端 20 多条，先列清单）；两个旧 stash（`oj work`、`oj work 2`）内容已核对并入，等负责人说「删」 |
| 其他 | 查 Cloudflare 预览构建失败的原因，给出修法，负责人点头后改设置 |

## 5. 向学校申请的配置

12-10 起移到 `docs/server.md` 第 6 节（服务器线专档，含上线日清单）。

## 6. 代码备忘与坑

- `git add` 只加具体文件：11-25 曾因 `add -A` 把 Forgejo 密钥推上公开仓库。本机 `deploy/forgejo/data` 和 `.env` 不要动。
- 判题服务的 go-judge 镜像用 `latest`、没开令牌，靠只听本机兜底；接隧道前要改。
- 隧道要实测校园网能连出去（出站 7844 端口）；连不出去的退路：只给校内用。
- 本机网站：`DEV_DB=.local/oj-test.sqlite PORT=8788 npx -y bun@1.4.4 scripts/dev.ts`（8787 留给别的进程）；`npm run dev:bun` 是默认 8787 的版本；`scripts/local-d1.ts` 用 bun:sqlite 模拟 D1。
- HTTP 和 HTTPS 的浏览器存储是分开的：只存在 HTTP 下的本机课程、进度、偏好不会自动迁移（要先导出再在 HTTPS 下导入），登录也要重新来。上线后用 `curl -I http://…/courses` 查 308 和 `Location`，再查 HTTPS 响应的 `Strict-Transport-Security`。
- 取色库不进 `package.json`（`appearance.md`）。

## 7. Forgejo 手册（原 `deploy/forgejo/README.md`）

**装好以后是什么样**（本机试装版，和网站的连接由 `src/worker/forgejo.ts` 负责）
- `http://localhost:3300/`：不登录只能看到登录页，不能自助注册，账号由管理员开。
- 组织 `hiana` 下两个团队：`core`（能推送、交作业）、`members`（只能浏览、拉代码）。
- 示例作业 `hiana/hello-assignment`：在 `solution.py` 里写代码，推送后 Actions 自动跑测试。判分用的公共步骤（`actions/checkout`）和镜像都存在本机，判分时不连 GitHub。

**需要**：Linux + Docker + Docker Compose；第一次安装要联网下约 600 MB 镜像；端口网页 3300、SSH 2222（被占就改 `.env` 的 `HTTP_PORT`、`SSH_PORT`、`ROOT_URL`）。

**安装**：`cd deploy/forgejo && bash scripts/setup.sh`（可重复运行，建好的会跳过）：生成 `.env`（随机管理员密码和运行器密钥）→ 启动 Forgejo、建管理员 → 登记并启动判分运行器 → 建组织和两个团队 → `mirror-actions.sh` 镜像公共步骤、拉判分镜像 → `demo-assignment.sh` 推送示例作业（第一次是红色，正常）。管理员密码在 `.env` 的 `ADMIN_PASSWORD`；**`.env` 不要提交，也不要发到群里**。

**日常操作**

| 要做什么 | 命令 |
| --- | --- |
| 开账号 | `bash scripts/add-user.sh 用户名 邮箱 core`（或 `members`）；打印初始密码，第一次登录必须改 |
| 换团队 | 对同一用户名再运行一次 `add-user.sh` |
| 加公共步骤 | 在 `scripts/mirror-actions.sh` 的 `ACTIONS` 里加一行再运行 |
| 停止 / 启动 / 日志 | `docker compose stop` / `docker compose up -d` / `docker compose logs -f forgejo`（或 `runner`） |
| 全部删掉重来 | `docker compose down && sudo rm -rf data .env`（**数据全部清空**） |

数据都在 `data/`，备份时先 `docker compose stop` 再拷整个目录。

**写判分**：作业仓库放 `.forgejo/workflows/grade.yml`，写法和 GitHub Actions 一样（参考 `examples/hello-assignment/`，`runs-on: docker` 用 `node:20-bookworm`，自带 Python 3、gcc、make）。断网时不能 `pip install`；需要依赖就先做装好依赖的判分镜像，在 `runner-config.yaml` 的 `labels` 加一行（如 `"cs61a:docker://hiana/cs61a-grader:1"`），工作流写 `runs-on: cs61a`。

**文件**：`compose.yaml`（Forgejo 和运行器）、`runner-config.yaml`（镜像、并发、超时）、`.env.example`、`scripts/`（`setup.sh`、`mirror-actions.sh`、`add-user.sh`、`demo-assignment.sh`、`lib.sh`）、`examples/hello-assignment/`（示例作业；里面的 `README.md` 是推给学员的作业题面，属于内容数据）。

**本机验证过的（11-19）**：安装脚本从空目录一次跑通（Fedora、Docker 29）；没写答案判分失败、交对后通过；游客被跳登录页、接口 403、注册已关；`core` 能推送、`members` 推送被拒。**断网判分还没实测**（日志看只访问了本机）。

**正式上线前必办**
1. 判分和服务器隔开：现在判分容器和宿主机共用网络、运行器能操作宿主机 Docker；正式上线时运行器放单独的虚拟机（最稳），至少改 Docker-in-Docker，判分容器断网、限内存和 CPU。
2. 每个同学一个作业仓库：现在 `core` 对组织里所有仓库有写权限；正式时按「模板 → 每人一份」做（平台现在已经按 `<用户>/<课程>` 建个人仓库）。
3. HTTPS 和正式地址：`ROOT_URL` 改成正式域名，前面用 Caddy 自动申请证书。
4. 管理员开两步验证（设置 → 安全）。
5. 按时升级（Forgejo 15 长期支持版）：`docker compose pull && docker compose up -d`，升级前备份 `data/`。
6. 国内服务器拉 Docker Hub 镜像慢：配镜像源，或在别的机器 `docker save` 后拷过去。
7. 所有密钥重新生成（第 2 节）；断网判分实测。

## 8. 为什么选 Forgejo（11-16 讨论）

- 维护轻：一个程序，升级换文件重启即可；协会每年换届，接手的人未必懂运维。GitLab 每月发版、必须按中间版本逐步升、部件多。
- 由非营利组织 Codeberg e.V. 主导，GPL，不会把好功能放进收费版；Gitea 现在由公司主导。
- Actions 写法和 GitHub 一样，学员学会能直接用到 GitHub。
- 已知问题：常用步骤默认从 GitHub 下（已用 `mirror-actions.sh` 镜像到本地）；兼容 GitHub Actions 不是百分之百；分组只有一层（组织 → 团队 → 仓库），课程、班级靠命名或平台管；开发团队小，要按时升级。

## 9. 评审遗留（12-02 评审里不属于某一个功能的）

- [ ] P1-1 `SESSION_SECRET` 没配时自动生成并明文存进 D1；学员 Git 密码的加密密钥（`src/worker/api/repos.ts`、`secret-box.ts`）也由它派生，同库存放。数据库泄露即可伪造任意会话、解密 Git 密码、算出签到口令。→ 随 E-2 改成配置项，缺密钥直接报错。
- [~] P1-7 Pyodide、sql.js 全走 jsdelivr：12-06 已把地址收敛到 `src/client/runtimes.ts`；自托管随 E-3。
- 前端工程（P2）：localStorage 键点号和连字符两套命名、除偏好外没有版本字段；`+8h` 偏移手写 4 处（`api.ts` 已有 `cnToday`）；Splitter、Avatar 各两份实现；没有 lint 配置，代码里残留 eslint-disable / biome-ignore；首屏 CSS 312 KB 单文件（katex 样式可挪进讲义懒块、88 组配色变量可按需）；少数页面裸 fetch 绕过 `useApi`；`components/Pins.tsx` 856 行，用字符串选择器硬编码讲义结构（`markdown.ts` 改结构会静默失效）；Dialog 关闭的 320 ms 和 CSS 隐性耦合。

## 变更记录

| 日期 | 改了什么 |
| --- | --- |
| 2026-12-06 | 并入 `deploy/forgejo/README.md`（第 7、8 节）、原总览的 Worker 密钥表和合并计划、旧 README 的部署和 HTTPS 说明、故事 11.1 的工程类遗留（第 9 节）；分支改名「部署、运维与工程」 |
| 2026-12-06 | 新建：合并原故事 9.0–9.3、`platform-v2.md` 第 12 节、overview 的部署部分，以及 12-06 的决定 |
| 2026-12-10 | 建成蛟龙预备栈：`deploy/standby/`（沙箱/判题/Forgejo/平台四个用户级 systemd 单元 + `hiana-standby.target` 一键点火、`install.sh`、`status.sh`、`takeover.py` 切 `study.hina.club`）；`scripts/dev.ts` 推送拦截改为 `LOCAL_INTERCEPT_PUSH=0` 可关（预备放行真实推送）；实测三处健康检查全绿（见第 3 节） |
| 2026-12-10 | 服务器线分家：新建 `docs/server.md`，向学校申请的配置（原第 5 节）和 E-1～E-5 迁移规划移过去，本文件只留部署与工程（见第 4、5 节指针） |
| 2026-12-11 | Worker 的 HTTPS 跳转认 `X-Forwarded-Proto: https`（`src/worker/index.ts`）：反代（Caddy、cloudflared）后面不再无限 308，照加 HSTS；`tests/https.test.ts` 补 4 条测试（第 3 节 HTTPS 行已更新）。遗留：`session.ts` 发 Cookie 的 `Secure` 标记仍只看 URL 协议，`scripts/dev.ts` 会把该头还原进 URL 所以预备栈不受影响，换别的入口直接跑 Worker 时要留意 |
