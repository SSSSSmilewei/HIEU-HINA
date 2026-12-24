> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

本部分的重点是搭建一套简单、有效、健壮的 CI 系统，帮助开发者协作、保持代码质量、安全部署。还能奢求什么呢？在现实世界中，牵涉其中的不只是开发者和用户。即便不是这样，即使只对开发者来说，CI 系统能带来的价值也远不止上面这些。

### 可见性与理解

除了最小的公司，决定开发什么从来不只由开发者说了算。「利益相关者（stakeholder）」一词常用来指开发团队内外、可能有兴趣关注开发进展的人。为此，Git 和团队使用的项目管理/缺陷跟踪软件之间常常有集成。

常见的用法是在 Git 拉取请求或 commit 中引用跟踪系统里的条目。比如，当你在处理编号 123 的 issue 时，可以把拉取请求命名为 <code>BUG-123: Fix user copy issue</code>，缺陷跟踪系统会识别 PR 名称的第一部分，并在 PR 合并时自动把该 issue 移到 <code>Done</code>。

### 通知

当 CI 流程很快结束时，盯着它执行并等结果还算方便。随着项目变得复杂，构建和测试代码的过程也随之复杂。很快就会出现这样的情况：生成构建结果要很久，开发者可能想先去做别的任务。结果就是构建被忘在脑后。

如果说的是合并可能影响另一位开发者工作的 PR，这就尤其成问题，会给他们造成麻烦或延误。还可能导致你以为已经部署了某个东西，实际上部署并未完成，从而和队友、客户沟通出岔子（例如「再试一次吧，那个 bug 应该修好了」）。

解决这个问题有好几种办法，从简单的通知到更复杂的流程（满足某些条件就自动合并通过的代码）。我们打算讨论通知这种简单方案，因为它对团队工作流的干扰最小。

默认情况下，GitHub Actions 在构建失败时发邮件。可以改成无论构建状态如何都发通知，也可以配置为在 GitHub 网页界面上提醒你。很好。但如果我们想要更多呢？如果由于某种原因这满足不了我们的使用场景呢？

例如还有与 [Slack](https://slack.com/intl/en-fi/)、[Discord](https://discord.com/) 等各种聊天应用的集成，可以用来发通知。这些集成仍然根据来自 GitHub 的逻辑决定发什么、什么时候发。

<div class="tasks">

### 练习 11.18

为了测试消息集成，我们在课程的 Discord 群组 [https://study.cs.helsinki.fi/discord/join/fullstack](https://study.cs.helsinki.fi/discord/join/fullstack) 中开设了频道 <i>fullstack\_webhook</i>。

如果还没注册 Discord，现在就注册。本练习还需要一个 <i>Discord webhook</i>。你可以在频道 <i>fullstack\_webhook</i> 的置顶消息里找到这个 webhook。请不要把 webhook 提交到 GitHub！

#### 11.18 构建成功/失败通知动作

在 [GitHub Action Marketplace](https://github.com/marketplace?type=actions) 用关键词 [discord](https://github.com/marketplace?type=actions&query=discord) 搜索，可以找到不少第三方动作。本练习任选一个。我选的是 [discord-webhook-notify](https://github.com/marketplace/actions/discord-webhook-notify)，因为它星标不少，文档也还不错。

配置这个动作，让它发出两类通知：

- 新版本部署成功时的成功提示
- 构建失败时的错误提示

出错时，通知内容应当详细一些，帮助开发者快速找出是哪个 commit 引起的。

如何检查作业状态，见[这里](https://docs.github.com/en/actions/learn-github-actions/expressions#status-check-functions)！

你的通知可能类似下面这样：

![发布](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/gha-notify.png)

</div>

### 指标

上一节提到，随着项目变复杂，构建也随之复杂，耗时越来越长。这显然不理想：反馈回路越长，开发越慢。

虽然有办法应对构建时间的增长，但先对整体情况有更清楚的认识会很有帮助。知道几个月前一次构建花多久、现在花多久，是很有用的。增长是线性的，还是突然跳了一下？知道构建时间增加的原因，对解决问题很有帮助。如果过去一年构建时间从 5 分钟线性增长到 10 分钟，也许可以预计再过几个月会到 15 分钟，我们也就能判断花时间加速 CI 流程值不值得。

指标可以由系统自行上报（也叫「推送」指标，即每次构建报告自己花了多长时间），也可以事后通过 API 拉取数据（有时叫「拉取」指标）。自行上报的风险在于上报本身要花时间，可能对「所有构建的总耗时」产生明显影响。

这些数据可以发到时序数据库或其他类型的归档中。有很多云服务可以让你方便地汇总指标，[Datadog](https://www.datadoghq.com/) 是一个不错的选择。

### 定期任务

软件开发团队里常常有需要定期完成的任务。其中一些可以用现成的常见工具自动化，一些则需要你自己实现自动化。

前一类包括检查软件包的安全漏洞之类的事情。已经有好几种工具能替你做。其中一些工具对某些类型（例如开源）的项目甚至免费。GitHub 就提供了这样一个工具：[Dependabot](https://dependabot.com/)。

一条值得考虑的建议：如果预算允许，使用现成能完成任务的工具几乎总是好过自己造一套。比如，如果你的目标行业不是安全领域，就用 Dependabot 检查安全漏洞，而不要自己做工具。

那些没有现成工具的任务怎么办？也可以用 GitHub Actions 自己实现自动化。GitHub Actions 提供定时触发器，可以在指定时间执行任务。

<div class="tasks">

### 练习 11.19-11.21

#### 11.19 定期健康检查

现在我们很有把握，流水线能阻止坏代码被部署。但错误来源很多。例如，如果应用依赖某个数据库，而它由于某种原因变得不可用，应用很可能就会崩溃。所以最好设置一个<i>定期健康检查</i>，定期向服务器发 HTTP GET 请求。这类请求我们常常叫做 <i>ping</i>。

可以用[定时调度（schedule）](https://docs.github.com/en/actions/using-workflows/events-that-trigger-workflows#schedule)让 GitHub Actions 定期运行。

现在使用动作 [url-health-check](https://github.com/marketplace/actions/url-health-check) 或其他任何替代品，为你部署的软件安排定期健康检查 ping。试着模拟应用出故障的情况，确认检查能发现问题。把这个定期工作流写到单独的文件里。

**注意**：遗憾的是，GitHub Actions 第一次启动定时工作流要等很久。对我来说花了将近一小时。所以最好先用 Git push 触发工作流，让检查跑通。确认检查工作正常后，再切换到定时触发。

**另外注意**：一旦跑通，最好降低 ping 频率（最多 24 小时一次）或干脆停用这条规则，否则健康检查可能会耗尽你每月的全部免费时长。

#### 11.20 你自己的流水线

为你自己的某些应用搭建类似的 CI/CD 流水线。不错的候选有课程第 2、3 部分构建的电话簿应用，第 4、5 部分构建的博客应用，或第 6 部分构建的 Redux 名言警句应用。本练习也可以用你自己的某个应用。

你很可能需要做一些结构调整，才能把各个部分拼到一起。合理的第一步是把前端和后端代码放进同一个仓库。这不是硬性要求，但推荐这样做，因为会简单得多。

一种可行的仓库结构是后端放在仓库根目录，前端作为子目录。你也可以「复制粘贴」本部分示例应用的结构，或试试[第 7 部分](https://fullstackopen.com/en/part7/class_components_miscellaneous#frontend-and-backend-in-the-same-repository)中提到的[示例应用](https://github.com/fullstack-hy2020/create-app)。

做这个练习最好新建一个仓库，直接把旧代码复制粘贴过去。现实中你多半会全部在旧仓库里做，但现在「重新开始」会让事情容易些。

这是一个很长、可能也相当难的练习，但这种手里有「遗留代码」、需要为它搭建像样的部署流水线的情况，在现实中相当常见！

显然，这个练习和前面的练习不在同一个仓库里做。由于提交系统只能提交一个仓库，请把<i>另一个</i>仓库的链接写在你填入提交表单的那个仓库里。

#### 11.21 保护主分支并请人审查拉取请求

保护你做上一个练习的仓库的主分支。这次还要阻止管理员在未经审查时合并代码。

发起一个拉取请求，请 GitHub 用户 [mattiluukkainen](https://github.com/mattiluukkainen) 审查你的代码。审查完成后，把代码合并到主分支。注意，审查者必须是仓库的协作者。到 Discord 上 ping 我们来请求审查，并在消息里附上协作邀请链接。

**请注意**上面写的内容：ping 时附上的是 _协作邀请链接_，不是拉取请求的链接。

这样就完成了！

</div>

### 提交练习并获得学分

本部分的练习和之前的部分一样，通过[提交系统](https://studies.cs.helsinki.fi/stats/courses/fs-cicd)提交，但与第 0 到第 7 部分不同，要提交到另一个「课程实例」。记住，要通过本部分，必须完成<i>所有练习</i>！

你的解答在两个仓库里（pokedex 和你自己的项目），而提交系统只能提交一个仓库，所以请把<i>另一个</i>仓库的链接写在你填入提交表单的那个仓库里！

完成练习并想获得学分后，请通过练习提交系统告诉我们你已完成课程：

![提交](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/21.png)

**注意**：要登记学分，你需要注册相应的课程部分，详见[这里](https://fullstackopen.com/en/part0/general_info#parts-and-completion)。

点击其中一个旗帜图标即可下载本部分的完成证书。旗帜图标对应证书的语言。
