> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

写好了一个不错的应用，现在该考虑怎么把它部署给真正的用户用了。

在本课程的[第 3 部分](https://fullstackopen.com/en/part3/deploying_app_to_internet)里，我们只需在终端运行一条命令，就能让代码在云服务商 [Fly.io](https://fly.io/) 或 [Render](https://render.com/) 的服务器上跑起来。

至少和很多其他托管方式相比，在 Fly.io 和 Render 上发布软件相当简单，但仍有风险：没有任何东西能阻止我们不小心把坏掉的代码发布到生产环境。

接下来，我们看看安全部署的原则，以及小规模和大规模部署软件的一些原则。

### 凡是可能出错的事……

我们想为部署流程应当如何运作定一些规则，但在此之前，得看看现实中的一些约束。

墨菲定律有一种说法是：
  「凡是可能出错的事，就一定会出错。」

规划部署系统时要记住这一点。需要考虑的一些情况可能包括：

- 部署过程中我的电脑崩溃或卡死了怎么办？
- 我通过互联网连着服务器在部署，网络断了会怎样？
- 部署脚本/系统中的任意一条指令失败了会怎样？
- 不管什么原因，软件在目标服务器上不按预期工作怎么办？我能回滚到之前的版本吗？
- 如果用户在部署前一刻向我们的软件发了 HTTP 请求（我们还没来得及回复），会怎样？

这些只是部署中可能出错的事情的一小部分，或者说，是我们应当预先打算的事情。无论发生什么，部署系统都**绝不**应当让软件停留在损坏状态。我们还应当随时知道（或能轻易查到）部署处于什么状态。

关于部署（以及一般的 CI），另一条要记住的重要规则是：
  「静默的失败**非常**糟糕！」

这并不是说要把失败展示给软件的用户，而是说一旦有任何问题，我们必须知道。知道了问题，就能修复它。如果部署系统没有报任何错却失败了，我们可能以为已经修好了一个严重 bug，实际上部署失败了，bug 还留在生产环境里，而我们毫不知情。

### 好的部署系统该做什么？

为部署系统定下明确的规则或要求很难，我们还是试一试：

- 部署系统应当能在部署的**任何**一步优雅地失败。
- 部署系统**绝不**应让软件停留在损坏状态。
- 发生失败时，部署系统应当通知我们。通知失败比通知成功更重要。
- 部署系统应当允许我们回滚到之前的部署
   - 最好让回滚比完整部署更容易执行、更不容易失败
   - 当然，最好的做法是部署失败时自动回滚
- 部署系统应当能处理用户恰好在部署前或部署中发起 HTTP 请求的情况。
- 部署系统应当确保要部署的软件满足我们为它设定的要求（例如没跑过测试就不部署）。

再列几条我们**希望**这个假想部署系统具备的特性：

- 希望它快
- 希望部署期间没有停机（这和前面「处理部署前后用户请求」的要求是两回事）。

接下来有两组用 GitHub Actions 实现自动部署的练习，一组针对 [Fly.io](https://fly.io/)，另一组针对 [Render](https://render.com/)。部署过程总是与具体的云服务商相关，所以如果想看看这些服务在部署方面有什么不同，两组练习都可以做。

### 应用部署上去了吗？

由于我们并没有对应用做任何实质改动，可能不太容易看出部署是否真的起了作用。
我们在应用里加一个占位接口地址（endpoint），这样就可以做一些代码改动，并确认部署的版本确实变了：

```js
app.get('/version', (req, res) => {
  res.send('1') // change this string to ensure a new version deployed
})
```

<div class="tasks">

### 练习 11.10-11.12.（Fly.io）

如果你更想用其他托管方案，还有一组针对 [Render](https://fullstackopen.com/en/part11/deployment#exercises-11-10-11-12-render) 的练习可选。

#### 11.10 把应用部署到 Fly.io

像[第 3 部分](https://fullstackopen.com/en/part3/deploying_app_to_internet#application-to-the-internet)那样，在 [Fly.io](https://fly.io/) 托管服务上配置你的应用。

与第 3 部分不同，这一部分我们<i>不自己把代码部署</i>到 Fly.io（即执行 <i>flyctl deploy</i> 命令），而是让 GitHub Actions 工作流替我们做。

在转向自动部署之前，本练习先确保应用能手动部署。

那么，在 Fly.io 上创建一个新应用。然后用下面的命令生成一个 Fly.io API 令牌（token）

```bash
fly tokens create deploy
```

你马上就要在部署工作流中用到这个令牌，所以找个地方保存好（但不要把它提交到 GitHub）！

如前所述，在下一个练习搭建部署流水线之前，现在先确保用 <i>flyctl deploy</i> 命令手动部署是可行的。

需要做几处改动。

配置文件 <i>fly.toml</i> 应当修改为包含以下内容：

```yml
[env]
  PORT = "3000" # add this where PORT matches the internal_port below

[processes]
  app = "node app.js" # add this

[http_service]
  internal_port = 3000
  force_https = true
  auto_stop_machines = true
  auto_start_machines = true
  min_machines_running = 0
  processes = ["app"]
```

我们在 [processes](https://fly.io/docs/reference/configuration/#the-processes-section) 中定义启动应用的命令。没有这个改动，Fly.io 只会启动 React 开发服务器，而应用本身没有启动，结果它就会关掉。我们还设置了通过环境变量把 PORT 传给应用。

还需要稍微改一下 _.dockerignore_ 文件，删掉下面这一行：

```
dist
```

如果不删掉这一行，前端的生产构建就不会传到 Fly.io 服务器上。

现在部署应该能成功了，_前提是_本地机器上存在生产构建，也就是执行过 _npm build_ 命令。

进入下一个练习之前，确保用 <i>flyctl deploy</i> 命令手动部署能够成功！

#### 11.11 自动部署

按照[这里](https://fly.io/docs/app-guides/continuous-deployment-with-github-actions/)的建议，给工作流添加一个把应用部署到 Fly.io 的步骤。

注意，GitHub Actions 应当在部署步骤之前先创建生产构建（用 _npm run build_）！

部署需要你刚才创建的授权令牌。把它的值传给 GitHub Actions 的正确方式是使用 _Repository secrets_（仓库密钥）：

![仓库密钥](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/10f.png)

现在工作流可以像下面这样读取令牌的值：

```
${{secrets.FLY_API_TOKEN}}
```

如果一切顺利，工作流日志应该大致如下：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/fly-good.png)

**记住**，摆弄生产部署时，随时盯着服务器日志里发生了什么永远是必要的，所以要尽早用、经常用 <code>flyctl logs</code>。不，要一直用！

#### 11.12 健康检查

Fly.io 上的每次部署都会创建一个[发布（release）](https://fly.io/docs/flyctl/releases/)。可以在命令行查看发布记录：

```bash
$ flyctl releases
VERSION	STATUS  	DESCRIPTION	USER           	DATE
v18    	complete	Release    	mluukkai@iki.fi	16h56m ago
v17    	complete	Release    	mluukkai@iki.fi	17h3m ago
v16    	complete	Release    	mluukkai@iki.fi	21h22m ago
v15    	complete	Release    	mluukkai@iki.fi	21h25m ago
v14    	complete	Release    	mluukkai@iki.fi	21h34m ago
```

必须确保部署最终得到一个<i>成功的</i>发布，即应用处于健康可用的状态。幸好 Fly.io 有几个配置选项可以处理应用健康检查。

如果像下面这样修改应用，它会启动失败：

```js
app.listen(PORT, () => {
  this_causes_error
  // eslint-disable-next-line no-console
  console.log(`server started on port ${PORT}`)
})
```

这种情况下部署失败：

```bash
$ flyctl releases
VERSION	STATUS  	DESCRIPTION	USER           	DATE
v19    	failed  	Release    	mluukkai@iki.fi	3m52s ago
v18    	complete	Release    	mluukkai@iki.fi	16h56m ago
v17    	complete	Release    	mluukkai@iki.fi	17h3m ago
v16    	complete	Release    	mluukkai@iki.fi	21h22m ago
v15    	complete	Release    	mluukkai@iki.fi	21h25m ago
v14    	complete	Release    	mluukkai@iki.fi	21h34m ago
```

不过应用仍在运行，Fly.io 不会用坏掉的版本（v19）替换正常工作的版本（v18）。

再考虑下面这个改动

```js
// start app in a wrong port
app.listen(PORT + 1, () => {
  // eslint-disable-next-line no-console
  console.log(`server started on port ${PORT}`)
})
```

这时应用能启动，但连到了错误的端口，服务实际上不可用。Fly.io 认为部署成功，于是把应用以损坏状态部署上去。

防止这种坏部署的一个办法是使用 [http\_service.http_checks](https://fly.io/docs/reference/configuration/#http_service-checks) 一节中定义的 HTTP 层面检查。这类检查可以确保应用确实处于可用状态。

给后端添加一个用于应用健康检查的简单接口地址。例如可以直接复制这段代码：

```js
app.get('/health', (req, res) => {
  res.send('ok')
})
```

然后配置一个 [HTTP check](https://fly.io/docs/reference/configuration/#http_service-checks)，通过向你定义的健康检查接口地址发 HTTP 请求来确保部署是健康的。

你还需要（在 _fly.toml_ 文件中）把应用的[部署策略](https://fly.io/docs/reference/configuration/#picking-a-deployment-strategy)设为 <i>canary</i>。这类策略确保只有状态健康的应用才会被部署。

确保当某次部署弄坏了应用时，GitHub Actions 能发现：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/fly-fail.png)

例如可以这样模拟：

```js
app.get('/health', (req, res) => {
  // eslint-disable-next-line no-constant-condition
  if (true) throw('error...  ')
  res.send('ok')
})
```

</div>

<div class="tasks">

### 练习 11.10-11.12.（Render）

如果你更想用其他托管方案，还有一组针对 [Fly.io](https://fullstackopen.com/en/part11/deployment/#exercises-11-10-11-12-fly-io) 的练习可选。

#### 11.10 把应用部署到 Render

在 [Render](https://render.com/) 上配置你的应用。这次配置不像[第 3 部分](https://fullstackopen.com/en/part3/deploying_app_to_internet#application-to-the-internet)那样直接。你得仔细想想下面这些设置项该填什么：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/render1.png)

如果构建或启动命令里需要运行多条命令，可以为此写一个简单的 shell 脚本。

例如创建一个文件 <i>build_step.sh</i>，内容如下：

```bash
#!/bin/bash

echo "Build script"

# add the commands here
```

给它添加执行权限（怎么做可以问 Google，或参考[这里](https://www.guru99.com/file-permissions.html)），并确保能在命令行运行它：

```bash
$ ./build_step.sh
Build script
```

另一个办法是使用 [Pre deploy command](https://docs.render.com/deploys#deploy-steps)（部署前命令），用它可以在部署开始前额外运行一条命令。

你还需要打开 <i>Advanced settings</i>（高级设置）并关闭自动部署，因为我们想在 GitHub Actions 中控制部署：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/render2.png)

现在确保应用能跑起来。使用 <i>Manual deploy</i>（手动部署）。

一开始多半会出问题，记得一直开着 <i>Logs</i>。

#### 11.11 自动部署

下一步是让部署自动化。有两种选择：现成的自定义动作，或使用 Render 的部署钩子（deploy hook）。

<strong>使用自定义动作部署</strong>

到 GitHub Actions 的[市场](https://github.com/marketplace)里搜索适合我们用途的动作，可以搜 <i>render deploy</i>。可选的动作有好几个，任选一个即可。很多时候星标最多的那个是最佳选择。另外最好看看这个动作是否仍在积极维护（最近一次发布的时间），以及是否有很多未关闭的 issue 或拉取请求。

**警告**：不知什么原因，星标最多的 [render-action](https://github.com/Bounceapp/render-action) 在本部分更新时（2024 年 1 月 16 日）非常不稳定，最好避开。如果问题太多，部署钩子可能是更好的选择！

把这个动作配置到你的工作流中，确保每个通过所有检查的 commit 都会触发一次新部署。注意，部署需要 Render API key 和应用服务的 id。API key 的生成方法见[这里](https://render.com/docs/api)。服务 id 可以从应用在 Render 控制面板中的 URL 里获得。URL 末尾（以 _srv-_ 开头的部分）就是 id：

```bash
https://dashboard.render.com/web/srv-randomcharachtershere
```

<strong>使用部署钩子部署</strong>

另一个可能更可靠的选择是使用 [Render Deploy Hook](https://render.com/docs/deploy-hooks)，它是一个用来触发部署的私密 URL。可以在应用设置中找到它：

![fsorender1](https://user-images.githubusercontent.com/47830671/230722899-1ebb414e-ae1e-4a5e-a7b8-f376c4f1ca4d.png)

不要在流水线中直接使用这个明文 URL。应当为 key 和服务 id 创建 GitHub secrets：![fsorender2](https://user-images.githubusercontent.com/47830671/230723138-77d027be-3162-4697-987e-b654bc710187.png)
然后可以像这样使用：

``` bash
- name: Trigger deployment
  run: curl https://api.render.com/deploy/srv-${{ secrets.RENDER_SERVICE_ID }}?key=${{ secrets.RENDER_API_KEY }}
```

部署需要一些时间。在 Render 控制面板的 events 标签页可以看到新部署何时就绪：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/render3.png)

#### 11.12 健康检查

所有测试通过，应用的新版本也自动部署到了 Render，看来一切正常。但应用真的能用吗？除了部署流水线里做的检查，再加一些「应用层面」的健康检查来确保应用确实可用，是非常有益的。

Render 的[零停机部署](https://docs.render.com/deploys#zero-downtime-deploys)应当保证应用一直可用！但不知什么原因，在本部分更新时（2024 年 1 月 16 日），这个特性并非总能兑现。原因可能是用了免费账号。

给后端添加一个用于应用健康检查的简单接口地址。例如可以直接复制这段代码：

```js
app.get('/health', (req, res) => {
  res.send('ok')
})
```

提交代码并推送到 GitHub。确保能访问应用的健康检查接口地址。

现在给应用配置 <i>Health Check Path</i>（健康检查路径）。配置位置在 Render 控制面板的设置标签页。

在代码里做一个改动，推送到 GitHub，确认部署成功。

注意，在 events 标签页点击最近一次部署，可以查看部署日志。

健康检查配置好之后，像下面这样修改代码，模拟一次坏部署：

```js
app.get('/health', (req, res) => {
  // eslint-disable-next-line no-constant-condition
  if (true) throw('error...  ')
  res.send('ok')
})
```

把代码推送到 GitHub，确认坏版本不会被部署，应用的上一版本继续运行。

继续之前，先把部署修好，确认应用重新按预期工作。

</div>
