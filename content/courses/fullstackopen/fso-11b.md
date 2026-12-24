> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

开始摆弄 GitHub Actions 之前，先看看它是什么、怎么工作。

GitHub Actions 以[工作流（workflow）](https://docs.github.com/en/free-pro-team@latest/actions/learn-github-actions/introduction-to-github-actions#workflows)为单位运作。工作流是一系列[作业（job）](https://docs.github.com/en/free-pro-team@latest/actions/learn-github-actions/introduction-to-github-actions#jobs)，当某个特定[事件（event）](https://docs.github.com/en/free-pro-team@latest/actions/learn-github-actions/introduction-to-github-actions#events)触发时运行。每个作业包含自己的一组指令，告诉 GitHub Actions 要做什么。

工作流的一次典型执行过程是这样的：

- 触发事件发生（例如有人向主分支 push）。
- 带有该触发器的工作流被执行。
- 清理

### 基本需求

一般来说，要让 CI 对一个仓库起作用，我们需要几样东西：

- 一个仓库（废话）
- 对 CI 要做什么的某种定义：
  可以是仓库里的一个特定文件，也可以定义在 CI 系统里
- CI 需要知道这个仓库（以及其中的配置文件）存在
- CI 需要能访问这个仓库
- CI 需要有权限执行它应当能执行的操作：
  例如，如果 CI 需要能部署到生产环境，它就需要该环境的<i>凭据（credentials）</i>。

至少传统模式是这样的。一会儿我们会看到 GitHub Actions 如何省掉其中一些步骤，或者说让你根本不用操心它们！

与自托管方案相比，GitHub Actions 有一个很大的优势：仓库就托管在 CI 提供方那里。换句话说，GitHub 既提供仓库，也提供 CI 平台。这意味着只要给仓库启用了 Actions，GitHub 就已经知道我们定义了哪些工作流，以及这些定义是什么样的。

<div class="tasks">

### 练习 11.2.

本部分的大多数练习都是为[这个示例项目仓库](https://github.com/fullstack-hy2020/full-stack-open-pokedex)中的小项目搭建 CI/CD 流水线。

#### 11.2 示例项目

首先要做的是把示例仓库 fork 到你的名下。这本质上是在你的 GitHub 用户主页下创建一份供你使用的仓库副本。

要 fork 仓库，点击仓库页面右上角 Star 按钮旁边的 Fork 按钮：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/1.png)

点击 Fork 按钮后，GitHub 就开始创建一个名为 <code>{github_username}/full-stack-open-pokedex</code> 的新仓库。

完成后，页面应该会跳转到你的全新仓库：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/2.png)

现在把项目克隆到你的机器上。和往常一样，拿到一份新代码时，最应该先看的就是 <code>package.json</code> 文件

<i>**注意**：这个项目已经有些年头了，需要用 Node 16 才能运行！</i>

现在试试下面这些事：

- 安装依赖（运行 <code>npm install</code>）
- 以开发模式启动代码
- 运行测试
- 对代码做 lint 检查

你可能会注意到项目里有一些失败的测试和 lint 错误。**暂时先原样留着。**后面的练习中我们会处理它们。

**注意**：这个项目的测试是用 [Jest](https://jestjs.io/) 写的，而[第 5 部分](https://fullstackopen.com/en/part5/testing_react_apps)的课程教材用的是 [Vitest](https://vitest.dev/guide/)。从使用角度看，这两个库几乎没有区别。

你可能还记得[第 3 部分](https://fullstackopen.com/en/part3/deploying_app_to_internet#frontend-production-build)讲过：React 代码部署到生产环境后，<i>不应该</i>以开发模式运行。现在试试下面这些事

- 创建项目的生产<i>构建</i>
- 在本地运行生产版本

这两项任务在项目里同样有现成的 npm 脚本！

花点时间研究一下项目结构。你会注意到，前端和后端代码现在[放在同一个仓库里](https://fullstackopen.com/en/part7/class_components_miscellaneous#frontend-and-backend-in-the-same-repository)。在课程前面的部分，两者各有单独的仓库，但放在同一个仓库里，搭建 CI 环境时会简单得多。

和本课程大多数项目不同，这里的前端代码<i>没有</i>使用 Vite，而是用一份相对简单的 [Webpack](https://fullstackopen.com/en/part7/webpack) 配置来搭建开发环境和生成生产包（bundle）。

</div>

### 工作流入门

用 GitHub Actions 创建 CI/CD 流水线的核心组件叫[工作流（Workflow）](https://docs.github.com/en/free-pro-team@latest/actions/learn-github-actions/introduction-to-github-actions#workflows)。工作流是可以在仓库中设置的处理流程，用来运行自动化任务，比如构建、测试、lint、发布和部署等等！工作流的层级结构如下：

工作流

- 作业（Job）
  - 步骤（Step）
  - 步骤（Step）
- 作业（Job）
  - 步骤（Step）

每个工作流必须指定至少一个[作业](https://docs.github.com/en/free-pro-team@latest/actions/learn-github-actions/introduction-to-github-actions#jobs)，作业包含一组执行单项任务的[步骤](https://docs.github.com/en/free-pro-team@latest/actions/learn-github-actions/introduction-to-github-actions#steps)。各个作业并行运行，每个作业中的步骤则按顺序执行。

步骤可以是运行一条自定义命令，也可以是使用预定义的动作（action），GitHub Actions 因此得名。你可以创建[自定义动作](https://docs.github.com/en/free-pro-team@latest/actions/creating-actions)，也可以使用社区发布的任何动作，社区动作很多，这个我们稍后再说！

要让 GitHub 识别你的工作流，必须把它们定义在仓库的 <code>.github/workflows</code> 文件夹中。每个工作流是一个独立的文件，需要用 <code>YAML</code> 数据序列化语言来配置。

YAML 是「YAML Ain't Markup Language」（YAML 不是标记语言）的递归缩写。名字或许已经暗示了，它的目标是让人容易阅读，常用于配置文件。下面你会看到它确实很好懂！

注意，YAML 中缩进很重要。可以在[这里](https://docs.ansible.com/ansible/latest/reference_appendices/YAMLSyntax.html)了解更多语法。

一个基本的工作流在 YAML 文档中包含三个元素：

- name：没错，你猜对了，就是工作流的名称
- (on) 触发器（triggers）：触发工作流执行的事件
- jobs：工作流要执行的各个作业（基本的工作流可能只有一个作业）。

一个简单的工作流定义是这样的：

```yml
name: Hello World!

on:
  push:
    branches:
      - main

jobs:
  hello_world_job:
    runs-on: ubuntu-latest
    steps:
      - name: Say hello
        run: |
          echo "Hello World!"
```

这里有一个名为 <i>hello\_world\_job</i> 的作业，它将在装有 Ubuntu 20.04 的虚拟环境中运行。该作业只有一个名为「Say hello」的步骤，会在 shell 中运行命令 <code>echo "Hello World!"</code>。

你可能会问，GitHub 什么时候触发工作流启动？可选的[方式](https://docs.github.com/en/free-pro-team@latest/actions/reference/events-that-trigger-workflows)很多，一般来说，可以把工作流配置为在以下情况启动：

- 发生了某个 <i>GitHub 上的事件</i>，例如有人向仓库 push 了一个 commit，或者创建了 issue 或拉取请求
- 发生了用 [cron]( https://en.wikipedia.org/wiki/Cron) 语法指定的<i>定时事件</i>
- 发生了<i>外部事件</i>，例如在 [Slack](https://slack.com/) 或 [Discord](https://discord.com/) 这类外部聊天应用中执行了某个命令

想进一步了解哪些事件可以触发工作流，请参阅 GitHub Actions 的[文档](https://docs.github.com/en/free-pro-team@latest/actions/reference/events-that-trigger-workflows)。

<div class="tasks">

### 练习 11.3-11.4.

把这些串起来，现在让 GitHub Actions 在示例项目中跑起来吧！

#### 11.3 Hello world!

创建一个新的工作流，向用户输出「Hello World!」。为此，你需要在仓库中创建目录 <code>.github/workflows</code> 和文件 <code>hello.yml</code>。

想看 GitHub Actions 工作流做了什么，可以进入 GitHub 的 **Actions** 标签页，那里能看到仓库中的工作流以及它们执行的步骤。配置正确时，Hello World 工作流的输出大致如下。

![配置正确的 Hello World 工作流](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/3.png)

你应该能在输出中看到「Hello World!」消息。如果看到了，说明你已顺利走完所有必要步骤。你的第一个 GitHub Actions 工作流生效了！

注意，GitHub Actions 还会告诉你工作流运行的确切环境（操作系统及其[配置](https://github.com/actions/virtual-environments/blob/ubuntu18/20201129.1/images/linux/Ubuntu1804-README.md)）。这很重要，因为一旦出现意外情况，如果能在自己的机器上复现全部步骤，调试会容易得多！

#### 11.4 日期和目录内容

扩展这个工作流，增加打印日期和以长格式列出当前目录内容的步骤。

这两个步骤都很简单，运行命令 [date](https://man7.org/linux/man-pages/man1/date.1.html) 和 [ls](https://man7.org/linux/man-pages/man1/ls.1.html) 即可。

现在你的工作流应该是这样的

![工作流中的日期和目录内容](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/4.png)

从命令 <code>ls -l</code> 的输出可以看出，默认情况下，运行工作流的虚拟环境里<i>没有</i>任何代码！

</div>

### 设置 lint、测试和构建步骤

完成前面几个练习后，你应该有了一个简单但没什么用的工作流。现在让工作流做点有用的事。

我们来实现一个对代码做 lint 检查的 GitHub Action。如果检查不通过，GitHub Actions 会显示红色状态。

一开始，我们要保存到 <code>pipeline.yml</code> 文件中的工作流是这样的：

```yml
name: Deployment pipeline

on:
  push:
    branches:
      - main

jobs:
```

在能运行 lint 命令之前，必须先执行几个动作来搭建作业的环境。

#### 搭建环境

搭建环境是配置流水线时的一项重要任务。我们打算使用 <code>ubuntu-latest</code> 虚拟环境，因为这就是生产环境中要运行的 Ubuntu 版本。

让 CI 中的环境尽可能与生产环境一致很重要，这样能避免同样的代码在 CI 和生产中表现不同，否则使用 CI 就失去意义了。

接下来列出「build」作业中 CI 需要执行的步骤。上一个练习中我们注意到，虚拟环境默认不含任何代码，所以需要从仓库<i>检出（checkout）代码</i>。

这一步很简单：

```yml
name: Deployment pipeline

on:
  push:
    branches:
      - main

jobs:
  simple_deployment_pipeline: # highlight-line
    runs-on: ubuntu-latest # highlight-line
    steps: # highlight-line
      - uses: actions/checkout@v4 # highlight-line
```

关键字 [uses](https://docs.github.com/en/free-pro-team@latest/actions/reference/workflow-syntax-for-github-actions#jobsjob_idstepsuses) 让工作流运行某个特定的<i>动作（action）</i>。动作是一段可复用的代码，就像函数一样。动作可以定义在你仓库中的单独文件里，也可以使用公共仓库中现成的。

这里我们使用公开动作 [actions/checkout](https://github.com/actions/checkout)，并指定版本（<code>@v4</code>），避免动作更新后引入破坏性变化。<code>checkout</code> 动作正如其名：从 Git 检出项目源代码。

其次，应用是用 JavaScript 写的，必须安装配置好 Node.js 才能使用 <code>package.json</code> 中定义的命令。配置 Node.js 可以用 [actions/setup-node](https://github.com/actions/setup-node) 动作。这里选版本 <code>20</code>，因为应用在生产环境中用的就是这个版本。

```yml
# name and trigger not shown anymore...

jobs:
  simple_deployment_pipeline:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4 # highlight-line
        with: # highlight-line
          node-version: '20' # highlight-line
```

可以看到，关键字 [with](https://docs.github.com/en/free-pro-team@latest/actions/reference/workflow-syntax-for-github-actions#jobsjob_idstepswith) 用来给动作传「参数」。这里的参数指定我们要用的 Node.js 版本。

最后要安装应用的依赖。和在自己机器上一样，执行 <code>npm install</code>。现在作业中的步骤应该大致是这样

```yml
jobs:
  simple_deployment_pipeline:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
      - name: Install dependencies # highlight-line
        run: npm install # highlight-line
```

现在环境应该完全就绪，作业可以在里面执行真正重要的任务了！

#### Lint

环境搭好之后，就能像在自己机器上一样运行 <code>package.json</code> 中的所有脚本。要对代码做 lint 检查，只需添加一个运行 <code>npm run eslint</code> 命令的步骤。

```yml
jobs:
  simple_deployment_pipeline:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
      - name: Install dependencies 
        run: npm install  
      - name: Check style  # highlight-line
        run: npm run eslint # highlight-line
```

注意，步骤的 _name_ 是可选的，如果像下面这样定义步骤

```yml
- run: npm run eslint
```

就会用所运行的命令作为默认名称。

<div class="tasks">

### 练习 11.5.-11.9.

#### 11.5 Lint 工作流

实现或<i>复制粘贴</i>「Lint」工作流并提交到仓库。为它新建一个 <i>yml</i> 文件，比如可以叫 <i>pipeline.yml</i>。

推送代码，进入「Actions」标签页，点击左侧你新建的工作流。你应该看到工作流运行失败了：

![工作流中的 lint](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/5.png)

#### 11.6 修复代码

代码里有一些问题需要你修复。打开工作流日志，查查哪里出了错。

给两个提示。其中一个错误最好通过为 lint 指定合适的 <i>env</i> 来修复，做法见[这里](https://fullstackopen.com/en/part3/validation_and_es_lint#lint)。另一条关于 <code>console.log</code> 语句的告警，只要对那一行屏蔽该规则就行。怎么做，问问 Google。

修改源代码，让 lint 工作流通过。提交新代码后工作流会再次运行，你会看到更新后的输出，一切又变绿了：

![Lint 错误已修复](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/6.png)

#### 11.7 构建与测试

在目前做 lint 检查的工作流基础上继续扩展。编辑工作流，像添加 lint 命令那样添加构建和测试命令。完成这一步后，结果应该是这样

![测试失败……](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/7.png)

你大概猜到了，代码里有些问题……

#### 11.8 重回绿色

查出哪个测试失败，并修复代码中的问题（不要改测试）。

等你修好所有问题、Pokedex 没有 bug 了，工作流运行就会成功并显示绿色！

![测试已修复](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/8.png)

#### 11.9 简单的端到端测试

目前这套测试用 [Jest](https://jestjs.io/) 来确保 React 组件按预期工作。这和第 5 部分[测试 React 应用](https://fullstackopen.com/en/part5/testing_react_apps)一节中用 [Vitest](https://vitest.dev/) 做的事本质上一样。

孤立地测试组件很有用，但仍不能保证系统整体按我们的期望工作。为了更有把握，我们像[第 5 部分](https://fullstackopen.com/en/part5/)那样写几个非常简单的端到端测试。可以用 [Playwright](https://playwright.dev/) 或 [Cypress](https://www.cypress.io/) 来写。

无论选哪个，都应当扩展 package.json 中的 Jest 定义，阻止 Jest 尝试运行端到端测试。假设端到端测试放在 _e2e-tests_ 目录中，定义如下：

```json
{
  // ...
  "jest": {
    "testEnvironment": "jsdom",
    "testPathIgnorePatterns": ["e2e-tests"] // highlight-line
  }
}
```

**Playwright**

在仓库中配置好 Playwright（所需信息都在[这里](https://fullstackopen.com/en/part5/end_to_end_testing_playwright)）。注意，与第 5 部分不同，这次要把 Playwright 安装到和其余代码相同的项目里！

先用这个测试：

```js
const { test, describe, expect, beforeEach } = require('@playwright/test')

describe('Pokedex', () => {
  test('front page can be opened', async ({ page }) => {
     await page.goto('')
    await expect(page.getByText('ivysaur')).toBeVisible()
    await expect(page.getByText('Pokémon and Pokémon character names are trademarks of Nintendo.')).toBeVisible()
  })
})
```

**注意**：虽然页面上的 Pokemon 名称显示为首字母大写，但源码里其实是小写的，所以应该测试 <code>ivysaur</code> 而不是 <code>Ivysaur</code>！

定义一个 npm 脚本 <code>test:e2e</code>，用来在命令行运行端到端测试。

记住，运行 Playwright 测试时，它<i>假定应用已经启动并在运行</i>！不要手动启动应用，而应配置一个 <i>Playwright 开发服务器</i>，在执行测试时启动应用，做法见[这里](https://playwright.dev/docs/next/api/class-testconfig#test-config-web-server)。

确保测试在本地通过。

端到端测试在你的机器上跑通后，把它加进 GitHub Actions 工作流。照着[这里](https://playwright.dev/docs/ci-intro#on-pushpull_request)做应该很容易。

**Cypress**

配置好 Cypress（所需信息都在[这里](https://fullstackopen.com/en/part5/end_to_end_testing_cypress)），先用这个测试：

```js
describe('Pokedex', function() {
  it('front page can be opened', function() {
    cy.visit('http://localhost:5000')
    cy.contains('ivysaur')
    cy.contains('Pokémon and Pokémon character names are trademarks of Nintendo.')
  })
})
```

定义一个 npm 脚本 <code>test:e2e</code>，用来在命令行运行端到端测试。

**注意**：虽然页面上的 Pokemon 名称显示为首字母大写，但源码里其实是小写的，所以应该测试 <code>ivysaur</code> 而不是 <code>Ivysaur</code>！

确保测试在本地通过。记住，运行 Cypress 测试时，它 _假定应用已经启动并在运行_ ！如果忘了细节，请回看[第 5 部分](https://fullstackopen.com/en/part5/end_to_end_testing)，了解如何让 Cypress 跑起来。

端到端测试在你的机器上跑通后，把它加进 GitHub Actions 工作流。最简单的办法是使用现成的动作 [cypress-io/github-action](https://github.com/cypress-io/github-action)。适合我们的步骤如下：

```js
- name: e2e tests
  uses: cypress-io/github-action@v5
  with:
    command: npm run test:e2e
    start: npm run start-prod
    wait-on: http://localhost:5000
```

这里用了三个选项：[command](https://github.com/cypress-io/github-action#custom-test-command) 指定如何运行 Cypress 测试，[start](https://github.com/cypress-io/github-action#start-server) 给出启动服务器的 npm 脚本，[wait-on](https://github.com/cypress-io/github-action#wait-on) 表示运行测试前，服务器应当已在 URL <http://localhost:5000> 上启动。

注意，在 GitHub Actions 中要先构建应用，才能以生产模式启动它！

**流水线跑通之后……**

确认流水线工作正常后，<i>再写一个测试</i>，确保可以从主页导航到某个 Pokemon 的页面，例如 <i>ivysaur</i>。测试不必复杂，只要检查点击链接后页面有应有的内容即可，例如 <i>ivysaur</i> 页面上的字符串 <i>chlorophyll</i>。

**注意**：Pokemon 的特性在源码中是小写的（大写效果由 CSS 实现），所以<i>不要</i>测试 <i>Chlorophyll</i>，而要测试 <i>chlorophyll</i>。

最终结果应该大致如下

![端到端测试](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/9.png)

端到端测试很好，因为它让我们确信软件从最终用户的角度看是能用的。代价是反馈变慢：现在执行整个工作流要花长得多的时间。

</div>
