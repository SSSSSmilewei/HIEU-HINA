> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

传统上，开发原生 iOS 和 Android 应用要求开发者使用各平台专属的编程语言和开发环境。开发 iOS 应用要用 Objective C 或 Swift，开发 Android 应用要用 Java、Scala 或 Kotlin 等基于 JVM 的语言。要在这两个平台上发布应用，从技术上说需要用不同的编程语言开发两个独立的应用，这要耗费大量开发资源。

统一各平台开发的一种流行思路是用浏览器作为渲染引擎。[Cordova](https://cordova.apache.org/) 是构建跨平台应用最流行的平台之一。它允许使用标准 Web 技术（HTML5、CSS3 和 JavaScript）开发多平台应用。但 Cordova 应用运行在用户设备上一个内嵌的浏览器窗口里。因此，这类应用在性能和外观体验上都达不到使用真正原生界面组件的原生应用的水平。

[React Native](https://reactnative.dev/) 是一个用 JavaScript 和 React 开发原生 Android 和 iOS 应用的框架。它提供一组跨平台组件，这些组件在幕后使用平台的原生组件。有了 React Native，我们可以把 React 中所有熟悉的特性（JSX、组件、props、state 和 hook 等）带到原生应用开发中。除此之外，还能使用 React 生态系统中许多熟悉的库，例如 [React Redux](https://react-redux.js.org/)、[Apollo](https://www.apollographql.com/docs/react)、[React Router](https://reactrouter.com/en/main) 等等。

对熟悉 React 的开发者来说，开发速度快、学习曲线平缓是 React Native 最重要的优点之一。下面是 Coinbase 的文章 [Onboarding thousands of users with React Native](https://benbronsteiny.wordpress.com/2020/02/27/onboarding-thousands-of-users-with-react-native/) 中一段关于 React Native 优点的鼓舞人心的话：

> <i>如果要把 React Native 的好处归结为一个词，那就是「速度」。平均而言，我们的团队能用更短的时间让工程师上手，共享更多代码（我们预计这会带来未来的生产力提升），最终比采用纯原生方案更快地交付功能。</i>

### 关于本部分

在这一部分，我们将从零开始学习如何构建一个真正的 React Native 应用。我们会学到一些概念，比如 React Native 有哪些核心组件、如何创建漂亮的用户界面、如何与服务器通信，以及如何测试 React Native 应用。

我们将开发一个给 [GitHub](https://github.com/) 仓库评分的应用。应用会具备这样一些功能：对已评价的仓库排序和筛选、注册用户、登录，以及为仓库撰写评价。应用的后端会提供给我们，这样我们就能专心做 React Native 开发。应用的最终版本大致是这样的：

![应用预览](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/4.png)

本部分的所有练习必须提交到<i>同一个 GitHub 仓库</i>，它最终会包含应用的全部源代码。本部分每一节都有参考答案，可以用它们补齐未完成的提交。本部分的编排思路是：你随着教材的推进开发应用。所以<i>不要</i>等到做练习时才开始开发，而要让应用开发的节奏跟上教材的进度。

本部分会大量依赖前面各部分讲过的概念。开始之前，你需要具备 JavaScript、React 和 GraphQL 的基础知识。不需要深入了解服务器端开发，所有服务器端代码都会提供给你。不过我们会从 React Native 应用中发起网络请求，例如使用 GraphQL 查询。建议在学本部分之前先完成[第 1 部分](https://fullstackopen.com/en/part1)、[第 2 部分](https://fullstackopen.com/en/part2)、[第 5 部分](https://fullstackopen.com/en/part5)、[第 7 部分](https://fullstackopen.com/en/part7)和[第 8 部分](https://fullstackopen.com/en/part8)。

### 提交练习与获得学分

和前面各部分一样，练习通过[提交系统](https://studies.cs.helsinki.fi/stats/courses/fs-react-native-2020)提交。注意，本部分的练习提交到和第 0-9 部分<i>不同的课程实例</i>。提交系统中的第 1-4 部分对应本部分的 a-d 四节。也就是说，你要一次提交一节的练习，从本节「React Native 入门」开始，它在提交系统中是第 1 部分。

在这一部分，学分按完成的练习数量计算。本部分完成<i>至少 25 个练习</i>可获得 <i>2 个学分</i>。完成练习并想获得学分时，通过练习提交系统告诉我们你已完成课程：

![提交练习以获得学分](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/23.png)

**注意**，要登记学分，你需要注册相应的课程部分，更多信息见[这里](https://fullstackopen.com/en/part0/general_info#parts-and-completion)。

点击其中一个旗帜图标，可以下载完成本部分的证书。旗帜图标对应证书的语言。注意，必须完成至少相当于一个学分的练习，才能下载证书。

### 初始化应用

要开始开发应用，需要先搭建开发环境。前面的部分告诉过我们，有一些好用的工具可以快速搭建 React 应用，比如 Create React App。幸运的是，React Native 也有这类工具。

开发应用时我们将使用 [Expo](https://docs.expo.io/versions/latest/)。Expo 是一个简化 React Native 应用的搭建、开发、构建和部署的平台。我们用 <i>create-expo-app</i> 初始化项目，开始使用 Expo：

```shell
npx create-expo-app rate-repository-app --template expo-template-blank@sdk-50
```

注意，<em>@sdk-50</em> 把项目的 <i>Expo SDK 版本设为 50</i>，它支持 <i>React Native 0.73 版本</i>。使用其他 Expo SDK 版本，可能让你在跟着本教材操作时遇到麻烦。另外，和纯 React Native CLI 相比，Expo 有[一些限制](https://docs.expo.dev/faq/#limitations)。不过这些限制不影响本教材中实现的应用。

接下来，在终端中进入创建好的 <i>rate-repository-app</i> 目录，安装几个很快会用到的依赖：

```shell
npx expo install react-native-web@~0.19.6 react-dom@18.2.0 @expo/metro-runtime@~3.1.1
```

应用初始化好了，用 [Visual Studio Code](https://code.visualstudio.com/) 之类的编辑器打开创建好的 <i>rate-repository-app</i> 目录。结构应该大致如下：

![项目结构](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/1.png)

可以看到一些熟悉的文件和目录，例如 <i>package.json</i> 和 <i>node_modules</i>。除此之外，最相关的文件是包含 Expo 相关配置的 <i>app.json</i>，以及应用的根组件 <i>App.js</i>。<i>不要</i>重命名或移动 <i>App.js</i> 文件，因为 Expo 默认导入它来[注册根组件](https://docs.expo.io/versions/latest/sdk/register-root-component/)。

看一下 <i>package.json</i> 文件的 <i>scripts</i> 部分，里面有这些脚本：

```javascript
{
  // ...
  "scripts": {
    "start": "expo start",
    "android": "expo start --android",
    "ios": "expo start --ios",
    "web": "expo start --web"
  },
  // ...
}
```

现在运行脚本 *npm start*。

![metro bundler 控制台输出](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/25new.png)

> <i>如果脚本报错失败</i>
> <i>问题很可能出在你的 Node 版本上。遇到问题时，切换到 *20* 版本。</i>

这个脚本会启动 [Metro bundler](https://facebook.github.io/metro/)，它是 React Native 的 JavaScript 打包工具。除了 Metro bundler，终端窗口中还应该打开了 Expo 命令行界面。命令行界面提供了一组实用的命令，用来查看应用日志，以及在模拟器或 Expo 移动应用中启动应用。我们很快会讲到模拟器和 Expo 移动应用，但先把我们的应用打开。

Expo 命令行界面提示了几种打开应用的方式。在终端窗口按「w」键，在浏览器中打开应用。很快应该能在浏览器窗口里看到 <i>App.js</i> 文件中定义的文字。用编辑器打开 <i>App.js</i> 文件，对 <em>Text</em> 组件中的文字做点小改动。保存文件后刷新网页，应该能在浏览器窗口中看到代码里的改动。

### 搭建开发环境

我们已经通过 Expo 的浏览器视图初步看过了应用。浏览器视图虽然挺好用，但对原生环境的模拟仍然很差。我们来看看开发环境还有哪些选择。

平板、手机等 Android 和 iOS 设备，可以在电脑上用专门的<i>模拟器</i>来模拟。这对开发原生应用非常有用。macOS 用户可以在电脑上同时使用 Android 和 iOS 模拟器，Linux 或 Windows 等其他操作系统的用户只能使用 Android 模拟器。接下来，根据你的操作系统，按照下面的某份说明设置模拟器：

- [用 Android Studio 设置 Android 模拟器](https://docs.expo.dev/workflow/android-studio-emulator/)（任意操作系统）
- [用 Xcode 设置 iOS 模拟器](https://docs.expo.dev/workflow/ios-simulator/)（macOS 操作系统）

模拟器设置好并运行起来之后，像前面一样运行 <em>npm start</em> 启动 Expo 开发工具。根据你运行的模拟器，按「open Android」或「open iOS simulator」对应的键。按下之后，Expo 应该会连接到模拟器，最终你会在模拟器中看到应用。耐心一点，这可能要花一些时间。

除了模拟器，用 Expo 开发 React Native 应用还有一种极其有用的方式：Expo 移动应用。借助它，可以在你自己的实体移动设备上预览应用，开发体验比模拟器更真切一些。首先按照 [Expo 文档](https://docs.expo.io/get-started/installation/#2-expo-go-app-for-ios-and)中的说明安装 Expo 移动应用。注意，只有当移动设备和开发用的电脑连接在<i>同一个局域网</i>（例如连同一个 Wi-Fi 网络）时，Expo 移动应用才能打开你的应用。

Expo 移动应用安装完成后打开它。如果 Expo 开发工具还没运行，运行 <em>npm start</em> 启动它。命令输出开头应该能看到一个二维码。扫描二维码打开应用：Android 上用 Expo 应用扫，iOS 上用相机应用扫。
Expo 移动应用会开始构建 JavaScript bundle，完成后就能看到你的应用了。以后每次想在 Expo 移动应用中重新打开应用，不用扫二维码，在 <i>Projects</i> 视图的 <i>Recently opened</i> 列表中点它就行。

<div class="tasks">

### 练习 10.1

#### 练习 10.1：初始化应用

用 Expo 命令行界面初始化应用，并用模拟器或 Expo 移动应用搭建开发环境。建议两种都试一下，看看哪种开发环境最适合你。应用叫什么名字不太重要，比如可以用 <i>rate-repository-app</i>。

要提交这个以及以后的所有练习，需要[创建一个新的 GitHub 仓库](https://github.com/new)。仓库名称可以用你通过 <em>expo init</em> 初始化的应用名称。如果决定创建私有仓库，请把 GitHub 用户 [mattiluukkainen](https://github.com/mattiluukkainen) 添加为[仓库协作者](https://docs.github.com/en/github/setting-up-and-managing-your-github-user-account/inviting-collaborators-to-a-personal-repository)。协作者身份只用于核查你的提交。

仓库创建好后，在应用根目录运行 <em>git init</em>，确保该目录已初始化为 Git 仓库。接着，运行 <em>git remote add origin git@github.com:<YOUR_GITHUB_USERNAME>/<NAME_OF_YOUR_REPOSITORY>.git</em> 把创建的仓库添加为远程仓库（记得替换命令中的占位值）。最后把改动 commit 并 push 到仓库，就全部完成了。

</div>

### ESLint

现在我们对开发环境已经比较熟悉了，再配置一个代码检查工具，进一步改善开发体验。我们使用前面各部分已经熟悉的 [ESLint](https://eslint.org/)。先安装依赖：

```shell
npm install --save-dev eslint @babel/eslint-parser eslint-plugin-react eslint-plugin-react-native
```

接下来，在 <i>rate-repository-app</i> 目录下添加 <i>.eslintrc.json</i> 文件，写入如下 ESLint 配置：

```javascript
{
  "plugins": ["react", "react-native"],
  "settings": {
    "react": {
      "version": "detect"
    }
  },
  "extends": ["eslint:recommended", "plugin:react/recommended"],
  "parser": "@babel/eslint-parser",
  "env": {
    "react-native/react-native": true
  },
  "rules": {
    "react/prop-types": "off",
    "react/react-in-jsx-scope": "off"
  }
}
```

最后，在 <i>package.json</i> 文件中添加一个 <em>lint</em> 脚本，用来检查指定文件是否符合代码检查规则：

```javascript
{
  // ...
  "scripts": {
    "start": "expo start",
    "android": "expo start --android",
    "ios": "expo start --ios",
    "web": "expo start --web",
    "lint": "eslint ./src/**/*.{js,jsx} App.js --no-error-on-unmatched-pattern" // highlight-line
  },
  // ...
}
```

现在可以运行 <em>npm run lint</em>，检查 <i>src</i> 目录中的 JavaScript 文件和 <i>App.js</i> 文件是否遵守代码检查规则。以后的代码会放到 <i>src</i> 目录里，但那里还没有任何文件，所以需要加上 <eM>no-error-on-unmatched-pattern</em> 标志。另外，如果可以的话，把 ESLint 集成到编辑器里。如果用的是 Visual Studio Code，可以到扩展部分检查 ESLint 扩展是否已安装并启用：

![Visual Studio Code 的 ESLint 扩展](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/3.png)

提供的 ESLint 配置只包含最基础的内容。愿意的话，尽管改进配置、添加新插件。

<div class="tasks">

### 练习 10.2

#### 练习 10.2：设置 ESLint

在项目中设置 ESLint，使得运行 <em>npm run lint</em> 就能做代码检查。为了充分发挥代码检查的作用，还建议把 ESLint 集成到编辑器中。

这是本节的最后一个练习。是时候把代码推送到 GitHub，并在[练习提交系统](https://studies.cs.helsinki.fi/stats/courses/fs-react-native-2020)中标记所有已完成的练习了。注意，本节的练习应该提交到练习提交系统的第 1 部分。
</div>

### 调试

当应用不按预期工作时，应该立刻开始<i>调试</i>。实际做法是：复现错误行为，监视代码执行，找出哪部分代码行为不对。在课程中我们已经做过不少调试：打印日志、检查网络流量，以及使用特定的开发工具，比如 <i>React Development Tools</i>。总的来说，React Native 中的调试没什么太大不同，只是需要合适的工具。

老朋友 console.log 的消息会出现在 Expo 开发工具的命令行里：

![GraphQL 结构](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/27new.png)

大多数情况下这可能就够了，但有时我们需要更多。React Native 提供了一个应用内开发者菜单，里面有若干调试选项。可以进一步阅读[调试 react native 应用](https://reactnative.dev/docs/debugging)。

要查看 React 元素树、props 和 state，可以安装 React DevTools。

```shell
npx react-devtools
```

关于 React DevTools，请看[这里](https://reactnative.dev/docs/react-devtools)。更多实用的 React Native 应用调试工具，也可以去看 Expo 的[调试文档](https://docs.expo.io/workflow/debugging)。
