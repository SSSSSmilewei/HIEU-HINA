> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

代码的主分支应当始终保持<i>绿色</i>。绿色是指构建流水线的所有步骤都能成功完成：项目能成功构建，测试无错运行，代码检查工具没有任何可抱怨的，等等。

为什么这很重要？你很可能专门从主分支把代码部署到生产环境。主分支上一旦出现任何故障，在问题解决之前，新功能就无法部署到生产环境。有时你会在生产环境发现某个没被 CI/CD 流水线抓到的恶性 bug。这时你希望能安全地把生产环境回滚到之前的某个 commit。

那怎么保持主分支绿色呢？避免直接向主分支提交任何改动。应当在基于尽可能新的主分支版本的分支上提交代码。当你认为分支可以合并到主分支时，就创建一个 GitHub 拉取请求（Pull Request，简称 <abbr title="Pull Request">PR</abbr>）。

### 使用拉取请求

在任何至少有两位贡献者的软件项目中，拉取请求都是协作流程的核心部分。修改项目时，你在本地切出一个新分支，做出修改并提交，把分支推送到远程仓库（在我们这里是 GitHub），然后创建一个拉取请求，让别人先审查你的改动，之后才能合并到主分支。

使用拉取请求、让至少一个其他人审查你的代码总是好主意，原因有好几个。

- 即使是经验丰富的开发者，也常常会忽略自己代码中的一些问题：我们都知道隧道视野效应。
- 审查者可能有不同的视角，能提出不同的观点。
- 读过你的改动之后，至少还有另一位开发者熟悉你做了什么修改。
- 使用 PR 可以在代码进入主分支之前自动运行 CI 流水线中的全部任务。GitHub Actions 提供了针对拉取请求的触发器。

可以把 GitHub 仓库配置成：拉取请求在获得批准之前无法合并。

![Compare & pull request](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/pr1a.png)

要发起新的拉取请求，在 GitHub 中打开你的分支，点击顶部绿色的「Compare & pull request」按钮。页面会显示一个表单，可以在其中填写拉取请求的描述。

![发起新的拉取请求](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/pr2.png)

GitHub 的拉取请求界面展示描述和讨论区。底部显示配置为对每个 PR 运行的所有 CI 检查（在我们这里就是每个 GitHub Action）以及这些检查的状态。目标是全绿！点击每项检查的 Details 可以查看详情和运行日志。

目前看过的所有工作流都由主分支上的提交触发。要让工作流对每个拉取请求运行，需要更新工作流的触发器部分。我们对分支「main」（我们的主分支）使用「pull_request」触发器，并把触发限定在「opened」和「synchronize」事件上。简单说，就是当指向主分支的 PR 被打开或更新时，工作流会运行。

那么，我们把工作流的[触发](https://docs.github.com/en/free-pro-team@latest/actions/reference/events-that-trigger-workflows)事件改成下面这样：

```yml
on:
  push:
    branches:
      - main
  pull_request: # highlight-line
    branches: [main] # highlight-line
    types: [opened, synchronize] # highlight-line
```

我们很快会禁止直接向主分支推送代码，但在此之前，还是让工作流对所有可能的主分支直接推送也运行。

<div class="tasks">

### 练习 11.13-11.14.

我们的工作流在保证代码质量方面做得不错，但它是在主分支有提交时运行的，发现问题太晚了！

#### 11.13 拉取请求

按上面的建议更新现有工作流的触发器，让它在指向主分支的新拉取请求上运行。

创建一个新分支，提交改动，然后向主分支发起拉取请求。

如果以前没用过分支，可以先看看[例如这篇教程](https://www.atlassian.com/git/tutorials/using-branches)入门。

注意，发起拉取请求时，要确保目标<i>基准仓库（base repository）</i>选的是你<i>自己的</i>仓库。默认选中的是 <https://github.com/fullstack-hy2020> 的原始仓库，你**可不想**那样做：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/pr3.png)

在拉取请求的「Conversation」标签页，应该能看到你最新的提交，以及表示检查进行中的黄色状态：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/pr4.png)

检查运行完毕后，状态应变为绿色。确保所有检查都通过。先不要合并分支，流水线里还有一处需要改进。

#### 11.14 只在主分支上运行部署步骤

看上去一切正常，但当前工作流其实有个相当严重的问题。所有步骤，包括部署，对拉取请求也会运行。这肯定不是我们想要的！

幸好这个问题有简单的解决办法！给部署步骤加一个 [if](https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions#jobsjob_idstepsif) 条件，保证该步骤只在代码被合并或推送到主分支时执行。

工作流的[上下文（context）](https://docs.github.com/en/free-pro-team@latest/actions/reference/context-and-expression-syntax-for-github-actions#contexts)提供了工作流所运行代码的各种信息。

相关信息在 [GitHub 上下文](https://docs.github.com/en/actions/learn-github-actions/contexts#github-context)里，字段 <i>event_name</i> 告诉我们触发工作流的事件「名称」。拉取请求被合并时，事件名称有点反直觉，是 <i>push</i>，和向仓库推送代码时发生的事件相同。因此，给部署代码的步骤加上下面的条件，就能得到想要的行为：

```js
if: ${{ github.event_name == 'push' }}
```

再向你的分支推送一些代码，确认部署步骤<i>不再执行</i>。然后把分支合并到主分支，确认部署发生了。

</div>

### 版本管理

版本管理最重要的目的是唯一标识我们正在运行的软件以及与之对应的代码。

版本的先后顺序也是一项重要信息。例如当前发布破坏了关键功能时，我们需要找出软件的<i>上一个版本</i>，以便把发布回滚到稳定状态。

#### 语义化版本与哈希版本

应用如何编版本号，有时称为版本策略。我们来看看并比较两种这样的策略。

第一种是[语义化版本（semantic versioning）](https://semver.org/)，版本号形如 <code>{major}.{minor}.{patch}</code>。例如版本是 <code>1.2.3</code>，则 <code>1</code> 是主版本号，<code>2</code> 是次版本号，<code>3</code> 是修订号。

一般来说，修复功能但不改变应用对外行为方式的改动是 <code>patch</code> 改动，对功能做小幅改变（从外部看）的是 <code>minor</code> 改动，彻底改变应用（或重大功能变化）的是 <code>major</code> 改动。这些术语的具体定义可能因项目而异。

例如 npm 库就遵循语义化版本。撰写本文时（2023 年 3 月 16 日），React 的最新版本是 [18.2.0](https://reactjs.org/versions/)，所以主版本号是 18，次版本号是 2。

<i>哈希版本（hash versioning）</i>（有时也叫 SHA 版本）很不一样。哈希版本中的版本「号」是一个哈希值（看起来像随机字符串），由仓库内容和创建该版本的 commit 引入的改动推导而来。在 Git 中这已经替你做好了：commit 哈希对任何一组改动都是唯一的。

哈希版本几乎总是配合自动化使用。为了确保一切都部署正确而到处复制 32 个字符长的版本号，既痛苦又容易出错。

#### 可版本号指向的是什么？

确定某个版本对应哪些代码很重要，而语义化版本和哈希版本实现这一点的方式又很不同。在哈希版本中（至少在 Git 里），只要按哈希查到 commit 即可。这样就能确切知道某个版本部署的是什么代码。

使用语义化版本时要稍复杂些，解决这个问题有几种途径。归结起来是三种可能的做法：记在代码本身里，记在仓库或仓库元数据里，记在仓库之外。

列表中最后一种做法我们不展开（那本身就是个无底洞），但值得一提的是，它可以简单到只是一张电子表格，列出语义化版本号和它指向的 commit。

对于两种基于仓库的做法，记在代码里通常就是某个文件里的版本号；记在仓库/元数据里通常依赖[标签（tag）](https://www.atlassian.com/git/tutorials/inspecting-a-repository/git-tag)或（在 GitHub 上）release。用标签或 release 时相对简单：标签或 release 指向一个 commit，该 commit 里的代码就是这次发布的代码。

#### 版本顺序

在语义化版本中，即使版本升级的类型不同（major、minor 或 patch），排出发布顺序仍然很容易：1.3.7 在 2.0.0 之前，2.0.0 又在 2.1.5 之前，2.1.5 在 2.2.0 之前。要知道最新版本是哪个，仍需要一份发布列表（包管理器或 GitHub 会方便地提供），但看着这份列表讨论要容易得多：说「我们要回滚到 3.2.4」比当面口述一个哈希容易多了。

这并不是说哈希不方便：如果知道是哪个 commit 导致了某个问题，翻翻 Git 历史拿到前一个 commit 的哈希也很容易。但如果有两个哈希，比如 <code>d052aa41edfb4a7671c974c5901f4abe1c2db071</code> 和 <code>12c6f6738a18154cb1cef7cf0607a681f72eaff3</code>，你实在说不出哪个在历史上更早，还需要别的东西，比如能显示先后顺序的 Git 日志。

#### 两者比较

上面两种版本方法的一些优缺点已经提到过了，不过说说它们各自可能用在哪里也许还是有用的。

当部署的服务其版本号可能有意义、或确实会有人去看时，语义化版本很合适。比如想想你在用的 JavaScript 库。如果你用某个库的 3.4.6 版，现在有 3.4.8 版可升级，而这个库使用语义化版本，你可以（但愿如此）放心地认为升级不会弄坏东西。如果版本跳到 4.0.1，升级也许就没那么安全了。

当大多数 commit 都会构建成制品（artifact，例如可运行的二进制文件或 Docker 镜像）并上传或保存时，哈希版本非常有用。例如，如果测试需要把包构建成制品、上传到服务器再对它跑测试，使用哈希版本会很方便，因为能防止意外。

举个例子：假设你在开发 3.2.2 版本，有个测试失败了，你修好后推送了 commit，但因为是在自己的分支上工作，不会更新版本号。如果不用哈希版本，制品名称可能不变。如果上传制品出错，测试可能又用旧制品跑了一遍（因为它还在那里，名字也相同），于是得到错误的测试结果。如果制品用哈希来编版本，版本号在每次 commit 时就*必定*改变，这样上传一旦失败就会报错，因为你让测试针对的那个制品根本不存在。

在 CI 中，出问题时报错几乎总是比问题被静默忽略要好。

#### 两全其美

从上面的比较看，发布软件时用语义化版本合理，而开发过程中用基于哈希的版本（或制品命名）更合理。这两者不一定冲突。

可以这样理解：版本管理归根结底是一种指向某个特定 commit 并宣布「我们给这个点起个名字，就叫 3.5.5」的手段。没有什么阻止我们同时用哈希来指代同一个 commit。

这里有个陷阱。本部分开头讨论过，我们必须时刻确切知道代码发生了什么，例如要确保想部署的代码已经测试过。并行使用两套版本（或命名）约定会让这件事稍难一些。

例如，项目用基于哈希的制品构建来测试时，每次构建、lint 和测试的结果总能追溯到具体的 commit，开发者清楚代码处于什么状态。这一切对开发者是自动且透明的。他们从来不需要知道 CI 系统在底层用 commit 哈希给构建和测试制品命名。当开发者把代码合并到主分支时，CI 再次接手。这次它一口气构建并测试全部代码，并给它一个语义化版本号，用 Git 标签把版本号附到相应的 commit 上。

在上面的情形中，我们发布的软件是经过测试的，因为 CI 系统保证测试跑在它即将打标签的代码上。说这个项目使用语义化版本，而干脆忽略 CI 系统用基于哈希的命名方式测试各个开发者分支/PR 这件事，并没有错。这是因为我们关心的版本（发布出去的那个）得到的是语义化版本号。

<div class="tasks">

### 练习 11.15-11.16.

我们来扩展工作流，让它在拉取请求合并到主分支时自动提升（bump）版本号，并用版本号给这次发布打[标签](https://www.atlassian.com/git/tutorials/inspecting-a-repository/git-tag)。我们使用第三方开发的开源动作 [anothrNick/github-tag-action](https://github.com/anothrNick/github-tag-action)。

#### 11.15 添加版本管理

给工作流再加一个步骤：

```js
- name: Bump version and push tag
  uses: anothrNick/github-tag-action@1.64.0
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

注意：应当使用该动作的最新版本，看看[这里](https://github.com/anothrNick/github-tag-action)是否有更新的版本。

我们把环境变量 <code>secrets.GITHUB\_TOKEN</code> 传给了这个动作。由于它是第三方动作，需要这个令牌在你的仓库中做身份认证。关于 GitHub Actions 中的身份认证，可以在[这里](https://docs.github.com/en/actions/configuring-and-managing-workflows/authenticating-with-the-github_token)了解更多。

你最后可能会遇到这条错误信息

![提交](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/tag-error.png)

最可能的原因是你的令牌没有仓库的写权限。进入仓库设置，选择 actions/general，确保令牌拥有<i>读写权限（read and write permissions）</i>：

![提交](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/tag-permissions.png)

[anothrNick/github-tag-action](https://github.com/anothrNick/github-tag-action) 动作接受一些环境变量，用来改变它给发布打标签的方式。可以在它的 [README](https://github.com/anothrNick/github-tag-action) 中查看，看哪些符合你的需要。

从文档可以看到，默认情况下你的发布会做一次 *minor* 提升，也就是中间那个数字加一。

修改上面的配置，让每个新版本默认做版本号的 _patch_ 提升，也就是默认增加最后一个数字。

记住，我们只想在主分支发生改动时提升版本号！所以要像[练习 11.14](https://fullstackopen.com/en/part11/keeping_green#exercises-11-13-11-14) 中阻止拉取请求事件触发部署那样，添加类似的 <code>if</code> 条件，阻止在拉取请求上提升版本号。

现在完成工作流。不要只把它作为又一个步骤添加进去，而要把它配置成单独的作业，让它[依赖](https://docs.github.com/en/actions/using-workflows/advanced-workflow-features#creating-dependent-jobs)负责 lint、测试和部署的作业。把工作流定义改成下面这样：

```yml
name: Deployment pipeline

on:
  push:
    branches:
      - main
  pull_request:
    branches: [main]
    types: [opened, synchronize]

jobs:
  simple_deployment_pipeline:
    runs-on: ubuntu-latest
    steps:
      // steps here
  tag_release:
    needs: [simple_deployment_pipeline]
    runs-on: ubuntu-latest
    steps:
      // steps here
```

[前面](https://fullstackopen.com/en/part11/getting_started_with_git_hub_actions#getting-started-with-workflows)提到过，工作流中的作业是并行执行的。但因为我们希望先完成 lint、测试和部署，所以设置一个依赖，让 <i>tag\_release</i> 等待它们，毕竟只有通过测试并部署成功的发布我们才想打标签。

如果对配置没把握，可以把 <code>DRY_RUN</code> 设为 <code>true</code>，这样动作只输出下一个版本号，而不会创建发布或打标签！

工作流运行成功后，仓库页面会提示有一些<i>标签（tag）</i>：

![发布](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/17-new.png)

点击 <i>view all tags</i> 可以看到列出的所有标签：

![发布](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/18-new.png)

如果需要，可以进入单个标签的页面，查看比如该标签对应哪个 GitHub commit。

#### 11.16 让某个 commit 跳过打标签和部署

一般来说，主分支部署到生产环境越频繁越好。不过有时可能有正当理由，需要跳过或阻止某个 commit 或某个已合并的拉取请求被打标签和发布到生产环境。

修改你的配置，使得当拉取请求中某条提交信息包含 _#skip_ 时，这次合并不会部署到生产环境，也不会打版本标签。

**提示：**

最简单的实现方法是修改相关步骤的 [if](https://docs.github.com/en/free-pro-team@latest/actions/reference/workflow-syntax-for-github-actions#jobsjob_idstepsif) 条件。和[练习 11-14](https://fullstackopen.com/en/part11/keeping_green#exercises-11-13-11-14) 类似，可以从工作流的 [GitHub 上下文](https://docs.github.com/en/free-pro-team@latest/actions/reference/context-and-expression-syntax-for-github-actions#github-context)中获取相关信息。

可以拿下面这个当起点：

```js
name: Testing stuff

on:
  push:
    branches:
      - main

jobs:
  a_test_job:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: github context
        env:
          GITHUB_CONTEXT: ${{ toJson(github) }}
        run: echo "$GITHUB_CONTEXT"
      - name: commits
        env:
          COMMITS: ${{ toJson(github.event.commits) }}
        run: echo "$COMMITS"
      - name: commit messages
        env:
          COMMIT_MESSAGES: ${{ toJson(github.event.commits.*.message) }}
        run: echo "$COMMIT_MESSAGES"
```

看看工作流日志里打印出了什么！

注意，<i>只有向主分支推送或合并时</i>才能访问到 commit 和提交信息，所以对拉取请求来说 <code>github.event.commits</code> 是空的。反正也用不着，因为对拉取请求我们本来就要整个跳过这个步骤。

你的 if 条件多半需要用到 [contains](https://docs.github.com/en/actions/learn-github-actions/expressions#contains) 和 [join](https://docs.github.com/en/actions/learn-github-actions/expressions#join) 函数。

开发工作流并不容易，很多时候唯一的办法就是反复试错。其实可以考虑单独开一个仓库来把配置调对，调好之后再把正确的配置复制到实际仓库。

把较长的条件挪到可共同访问的变量里、在步骤层面引用这些变量，以便复用，也是合理的：

```yaml
name: some workflow name

env:
  # the below will be 'true'
  CONDITION: ${{ contains('kissa', 'ss') && contains('koira', 'ra') && contains('pretty long array of criteria to repeat in multiple places', 'crit') }}

jobs:
  job1:
    # rest of the job
    outputs:
      # here we produce a record of the outcome of a key step in the job.
      # the below will be 'true'
      job2_can_run: ${{ steps.final.outcome == 'success' }}
    steps:
      - if: ${{ env.CONDITION == 'true' }}
        run: echo 'this step is executed'

      - if: ${{ env.CONDITION == 'false' }}
        run: echo 'this step will not be executed'

      - if: ${{ env.CONDITION == 'true' }}
        # this is important, the id `final` is referenced in job1's `outputs`.
        id: final
        run: echo

  job2:
    needs:
      - job1
    # this job will be dependent on the above job1's final step, which in turn depends on the CONDITION defined at the beginning of the file.
    # note that the `env`-variable cannot be directly accessed on the job level, so we need to use something else,
    # such as the outputs from another job.
    if: ${{ needs.job1.outputs.job2_can_run == 'true' }}
    steps:
      # rest of the job
```

还可以安装 [act](https://github.com/nektos/act) 这样的工具，在本地运行工作流。除非你要做更复杂的事情，比如编写[自己的自定义动作](https://docs.github.com/en/free-pro-team@latest/actions/creating-actions)，否则费劲去搭建 act 这样的工具多半不值得。

</div>

### 关于使用第三方动作的提醒

使用像 <i>github-tag-action</i> 这样的第三方动作时，用哈希而不是版本号来指定所用版本可能是个好主意。原因是用 Git 标签实现的版本号原则上是可以<i>移动</i>的。所以今天的 1.61.0 版本和下周的 1.61.0 版本可能是不同的代码！

而带某个特定哈希的 commit 中的代码在任何情况下都不会改变，所以如果想对所用代码百分之百放心，最安全的做法是用哈希。

该动作的 [1.61.0](https://github.com/anothrNick/github-tag-action/releases/tag/1.61.0) 版本对应哈希为 <code>8c8163ef62cf9c4677c8e800f36270af27930f42</code> 的 commit，所以我们可以把配置改成下面这样：

```js
    - name: Bump version and push tag
      uses: anothrNick/github-tag-action@8c8163ef62cf9c4677c8e800f36270af27930f42  // highlight-line
      env:
        GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

使用 GitHub 提供的动作时，我们信任他们不会乱动版本标签，并且会对代码做充分测试。

至于第三方动作，代码可能有 bug，甚至可能是恶意的。即使开源代码的作者无意作恶，他也可能把自己的凭据写在便利贴上落在咖啡馆里，之后会发生什么就难说了。

指向某个特定 commit 的哈希，就能确保运行工作流时使用的代码不会改变，因为改动底层 commit 及其内容，哈希也会跟着变。

### 保护主分支

GitHub 允许设置受保护分支。保护你最重要、绝不应损坏的分支 <i>main</i> 很重要。在仓库设置中可以在几个保护级别间选择。我们不逐一讲解所有保护选项，可以在 GitHub 文档中进一步了解。前面提到的「合并到主分支需要拉取请求获得批准」就是其中一个选项。

从 CI 的角度看，最重要的保护是要求状态检查通过后 PR 才能合并到主分支。也就是说，如果你配置了 GitHub Actions 运行 lint 和测试之类的任务，那么在所有 lint 错误修复、所有测试通过之前，PR 无法合并。因为你是仓库管理员，你会看到一个绕过限制的选项。非管理员则没有这个选项。

![无法合并的 PR](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/part11d_03.png)

要给主分支设置保护，从仓库内顶部菜单进入仓库的「Settings」。在左侧菜单选择「Branches」。点击「Branch protection rules」旁边的「Add rule」按钮。输入分支名模式（填「main」就很好），然后选择想设置的保护。要充分发挥 GitHub Actions 的威力，至少需要勾选「Require status checks to pass before merging」。在它下面，还应勾选「Require branches to be up to date before merging」，并选中 PR 合并前应当通过的所有状态检查。

![分支保护规则](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/part11d_04.png)

<div class="tasks">

### 练习 11.17

#### 11.17 给主分支添加保护

给你的 <i>main</i> 分支添加保护。

保护规则应当：

- 要求所有拉取请求在合并前获得批准
- 要求合并前所有状态检查通过

</div>
