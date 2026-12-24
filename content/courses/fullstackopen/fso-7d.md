> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

除了本部分教材 [React Hook](https://fullstackopen.com/en/part7/more_about_react_hooks) 各节中的六个练习之外，还有 14 个练习继续完善我们在第 4、5 部分做过的 BlogList 应用。下面有些练习是彼此独立的「功能」，也就是说不必按特定顺序完成。如果愿意，也可以跳过其中一部分。其中相当多的练习是应用[第 6 部分](https://fullstackopen.com/en/part6)讲的进阶状态管理技术（Zustand、React Query 和 context）。

如果不想用自己的 BlogList 应用，可以用参考答案的代码作为这些练习的起点。

本部分教材的很多练习需要对现有代码做[重构](https://en.wikipedia.org/wiki/Code_refactoring)。这是扩展现有应用时的常态，也就是说重构是一项重要且必要的技能，哪怕有时让人觉得又难又烦。

无论是重构还是写新代码，有一条好建议：<i>小步前进（baby steps）</i>。如果重构时让应用长时间处于完全坏掉的状态，你几乎肯定会抓狂。

**这些练习假定你已经完成了练习 [5.24-5.28](https://fullstackopen.com/en/part5/react_router_ui_frameworks#exercises-5-24-5-28)。如果还没有，请先完成它们。**

<div class="tasks">

### 练习 7.7.-7.20.

这些练习假定你已经完成了练习 [5.24-5.28](https://fullstackopen.com/en/part5/react_router_ui_frameworks#exercises-5-24-5-28)。如果还没有，请先完成它们。

#### 7.7：前端和后端放在同一个仓库

课程中 BlogList 应用的前端和后端一直放在不同的仓库里。实际工作中常见的做法是把两者放进一个仓库，这能简化部署，也更容易在两者之间共享代码。

阅读教材中的[前端和后端放在同一个仓库](https://fullstackopen.com/en/part7/miscellaneous#frontend-and-backend-in-the-same-repository)一节，并据此调整你的应用结构。把前端和后端源代码放在提交仓库的 bloglist 目录下。

确认开发流程仍然可用：

在 *bloglist* 目录中运行 <i>npm run dev</i>，应当像以前一样启动带热重载的 Vite 开发服务器。
还要验证生产构建可用：在 *bloglist* 目录中运行 <i>npm run build && npm start</i> 时，后端应当能把构建好的前端作为静态站点提供出来。

<i>注意</i>：如果整理仓库后遇到奇怪的依赖错误，最稳妥的修法往往是删掉所有 <i>node_modules</i> 目录，在每个相关目录里从头重新运行 <i>npm install</i>。

#### 7.8：错误边界

React 应用中任何地方都没有捕获的错误会导致页面空白。这不是好的用户体验。React 对这个问题的标准解决方案是错误边界（error boundary）：一个包住组件树一部分的组件，它捕获其中发生的任何渲染错误，显示备用界面，而不是让整个页面崩溃。

阅读教材中的[错误边界](https://fullstackopen.com/en/part7/miscellaneous#error-boundary)一节。然后给应用添加一个错误边界组件，捕获任何渲染错误，显示对用户友好的错误消息，而不是空白页。

把错误边界加入应用时，要让导航栏留在它外面。如果应用其余部分的任何地方发生渲染错误，错误边界就会捕获它，并像这样显示一条对用户友好的错误消息：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/b1.png)

可以在某个组件内部临时抛出异常来模拟渲染错误，例如：

```js
const BlogList = ({ blogs }) => {
  throw new Error('simulated error') // highlight line
  return (
    // ...
  )
}
```

#### 7.9：不存在的路由

应用还有另一种错误。如果用户试图访问一个不存在的路由，例如

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/b2.png)

或者

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/b3.png)

结果是一个空白页。请修正路由，让访问不存在的路径时显示一条像样的「Page not found」消息。React Router 的 [splat route](https://reactrouter.com/start/framework/routing#splats)（<i>path="*"</i>）正是做这件事的工具：它匹配其他路由都没有覆盖的任何路径。结果应当像这样：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/b4.png)

#### 7.10：自动代码格式化

前面的部分中，我们用 ESLint 保证代码遵循规定的约定。[Prettier](https://prettier.io/) 是达到同一目的的另一种方式。按照文档的说法，Prettier 是一个<i>有主见的代码格式化工具（opinionated code formatter）</i>，也就是说它不仅控制代码风格，还按定义好的风格格式化代码。

Prettier 很容易集成到代码编辑器里，让代码在保存时自动格式化。

在你的应用中使用 Prettier，并把它配置得能与你的编辑器配合。

### 状态管理：Zustand

<i>练习 7.11-7.14 有两个版本可选：应用的状态管理可以用 Zustand，也可以用 React Query 和 Context</i>。如果想学得最扎实，两个版本都应该做！

注意：如果你学第 6 部分时用的是 Redux，这组练习当然可以用 Redux 代替 Zustand！

#### 7.11：Zustand，第 1 步

重构应用，用 Zustand 管理通知数据。

#### 7.12：Zustand，第 2 步

<i>注意</i>，这个练习和接下来两个相当费工夫，但极有学习价值。

把博客文章的信息存入 Zustand store。本练习中只要能看到后端的博客并能创建新博客就够了。

登录和创建新博客文章的状态可以随意用 React 组件的内部状态管理。

#### 7.13：Zustand，第 3 步

扩展你的实现，让点赞和删除博客重新可用。

#### 7.14：Zustand，第 4 步

把已登录用户的信息存入 Zustand store。

### 状态管理：React Query 和 Context

<i>练习 7.11-7.14 有两个版本可选：应用的状态管理可以用 Zustand，也可以用 React Query 和 Context</i>。如果想学得最扎实，两个版本都应该做！

#### 7.11：React Query 和 Context 第 1 步

重构应用，用 useReducer hook 和 context 管理通知数据。

#### 7.12：React Query 和 Context 第 2 步

用 React Query 管理博客文章的状态。本练习中只要应用能显示现有博客、并能成功创建新博客就够了。

登录和创建新博客文章的状态可以随意用 React 组件的内部状态管理。

#### 7.13：React Query 和 Context 第 3 步

扩展你的实现，让点赞和删除博客重新可用。

#### 7.14：React Query 和 Context 第 4 步

用 Context API 管理已登录用户的数据。

*其余任务 Zustand 版本和 React Query 版本通用。*

#### 7.15：清理代码

你的应用很可能在好几个地方都有通过 <i>localStorage</i> 处理已登录用户的代码：

```js
const userJSON = window.localStorage.getItem('loggedBlogappUser')

// ...

window.localStorage.setItem('loggedBlogappUser', JSON.stringify(user))

// ...

window.localStorage.removeItem('loggedBlogappUser')
```

把这段逻辑提取到专门的服务模块 <i>src/services/persistentUser.js</i> 中，让它导出以下函数：

```js
const getUser = () => { ... }
const saveUser = (user) => { ... }
const removeUser = () => { ... }
```

把应用中所有直接访问 <i>localStorage</i> 的地方换成调用这些函数。

另外，在表单中用上本部分前面介绍的 [useField](https://fullstackopen.com/en/part7/more_about_react_hooks) hook。

#### 7.16：用户视图

在应用中实现一个视图，显示所有与用户有关的基本信息：

![浏览器中的博客应用，用户表格显示各人创建的博客](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/b5.png)

#### 7.17：单个用户视图

为单个用户实现一个视图，显示该用户添加的全部博客文章：

![浏览器中的博客应用，显示用户添加的博客](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/b6.png)

在列出全部用户的视图中点击用户名即可进入这个视图：

![浏览器中的博客应用，显示可点击的用户](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/b7.png)

#### 7.18：评论，第 1 步

实现对博客文章发表评论的功能：

![浏览器中的博客应用，显示某篇博客的评论列表](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/u8.png)

评论应当是匿名的，也就是说不与发表评论的用户关联。

本练习中前端只要显示应用从后端收到的评论就够了。

给博客文章添加评论的合适机制是向接口地址 <i>api/blogs/:id/comments</i> 发送 HTTP POST 请求。

#### 7.19：评论，第 2 步

扩展应用，让用户能从前端给博客文章添加评论：

![浏览器中显示通过前端添加的评论](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/u9.png)

#### 7.20：样式

用[第 5 部分](https://fullstackopen.com/en/part5/react_router_ui_frameworks)讲过的技术改善应用新功能的外观。

这是本部分课程的最后一个练习。现在把代码推送到 GitHub，并在[练习提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)中标记你完成的所有练习。

#### 附加：测试

**从 9 月 21 日起，提交的作业必须通过测试**

练习仓库 https://github.com/fullstack-hy2020/fs-extension 中也包含 Bloglist 应用的测试。现在在本地运行测试：

```bash
cd bloglist-tests
npm install
npx playwright install chromium
npm test
```

所有测试都应该通过，如果没有，请修改你的代码。

文件 .github/workflows/bloglist-tests.yaml 定义了一个 GitHub Actions 工作流，当你把代码推送到 GitHub 时，它会在那里运行测试。

像下面这样修改该文件，启用测试：

```bash
name: Bloglist tests

on:
  push:
  // highlight-start
    branches: [main] 
      // highlight-end
```

把代码推送到 GitHub，并确认测试通过。

</div>
