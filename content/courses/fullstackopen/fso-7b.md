> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

早期的 React 有点出名的一点是：开发应用所需的工具非常难配置。为了让事情简单一些，[Create React App](https://github.com/facebookincubator/create-react-app) 应运而生，它消除了配置方面的麻烦。本课程通篇使用的 [Vite](https://vitejs.dev/) 此后取代了 Create React App，成为新建 React 应用的标准工具。

Vite 和 Create React App 都用<i>打包工具（bundler）</i>完成实际工作。本节我们仔细看看打包工具到底做什么、Vite 内部怎样运作，以及怎样为不同场景配置它。我们还会简单了解一下 [esbuild](https://esbuild.github.io/)，它是 Vite 自己在内部使用的底层打包工具，理解 esbuild 有助于弄清打包的本质是什么。

> #### 那 Webpack 呢？
>
>Webpack 在 2010 年代的大部分时间里是占主导地位的打包工具，在较老的代码库和企业代码库里仍然能遇到。本课程直到 2026 年春季也还讲过 Webpack。
>
> 如果你要维护旧项目，知道有 Webpack 这个东西、它用的是同样的核心概念（入口点、loader / 插件、输出）会很有用。不过 2026 年不建议用 Webpack 搭新项目。它的配置复杂，而 Vite 这样的现代工具开发体验好得多。本课程不讲 Webpack 配置。

### 打包

我们实现应用时把代码分成了多个模块，在需要的地方<i>导入</i>。虽然 ES6 模块已经由 ECMAScript 标准定义，但并不是所有执行环境都能自动处理基于模块的代码。即使是现代浏览器，在交付之前把依赖预先处理和优化好也是有益的。

因此，分成模块的代码在生产环境中要<i>打包（bundle）</i>，也就是把源代码文件转换并合并成一组经过优化、浏览器能高效加载的文件。在课程前面的部分运行 <i>npm run build</i> 时，Vite 做的就是打包。输出出现在 <i>dist</i> 目录中：

```
├── assets
│   ├── index-d526a0c5.css
│   ├── index-e92ae01e.js
│   └── react-35ef61ed.svg
├── index.html
└── vite.svg
```

根目录下的 <i>index.html</i> 用一个 <i>script</i> 标签加载打包后的 JavaScript：

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/svg+xml" href="/vite.svg" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Vite + React</title>
    <script type="module" crossorigin src="/assets/index-e92ae01e.js"></script> // highlight-line
    <link rel="stylesheet" href="/assets/index-d526a0c5.css">  // highlight-line
  </head>
  <body>
    <div id="root"></div>
  </body>
</html>
```

CSS 也打包进了单独一个文件。

实际上，打包从入口点开始，入口点通常是 <i>main.jsx</i>。Vite 不仅纳入入口点的代码，还递归地纳入它导入的一切，直到整个依赖图解析完毕。

由于被导入的文件中有一部分是 React、Redux、Axios 这样的包，打包出的 JavaScript 文件里也会包含这些库的内容。

> 在有打包工具之前，老办法是让 index.html 文件借助 script 标签加载应用的所有单独 JavaScript 文件。这导致性能下降，因为每个单独文件的加载都有一些开销。所以如今更推荐把代码打包成单个文件。打包还使代码压缩（minification）和 tree-shaking（移除未使用的代码）等优化成为可能。

### Vite 如何工作

Vite 有两种截然不同的运行模式。

**开发模式**（<i>npm run dev</i>）完全不打包你的代码。Vite 启动一个开发服务器，把源文件作为原生 ES 模块提供出去，让浏览器直接解析 import。因此无论项目多大，启动几乎都是瞬间完成的。
有一个例外：来自 node_modules 的第三方依赖会在服务器启动前由 esbuild 预打包。这解决两个问题：很多 npm 包仍是 CommonJS 格式（浏览器无法原生使用），而有些库由数百个很小的内部文件组成，否则会触发数百个单独的请求。esbuild 把它们转换并合并，结果缓存到磁盘，之后的启动几乎瞬间完成。

**生产模式**（<i>npm run build</i>）用 [Rollup](https://rollupjs.org/) 打包，esbuild 仍然负责其他任务，例如转译（JSX、TypeScript）和代码压缩。Rollup 从一开始就是为 ES 模块设计的，因此特别擅长 <i>tree-shaking</i>：这项技术静态分析每个模块的哪些导出真正被用到，把其余部分从最终产物中去掉。例如你只从一个大型库中导入一个工具函数，tree-shaking 能保证该库其余代码不会进入打包结果。这可以显著减小体积。

esbuild 管速度、Rollup 管打包质量，这样的分工是 Vite 设计的核心。

> 你可能会问，既然 esbuild 这么快，Vite 为什么不在生产打包时也只用它。原因是 esbuild 的打包输出虽然正确，但在进阶场景下优化程度较差：它对代码分割的支持有限，分块优化达不到同样的水平，做打包层面转换的插件生态也还在成熟中。Rollup 的输出更可预测，也更适合真实应用产生的复杂依赖图。Vite 的作者[表示过](https://vitejs.dev/guide/why.html#why-not-bundle-with-esbuild)，一旦 esbuild 的能力补上这个差距，他们打算在生产打包中改用 esbuild。

### 理解 esbuild

要理解打包到底涉及什么，直接使用 [esbuild](https://esbuild.github.io/)、不经过 Vite 在上面加的抽象层会很有帮助。我们从零搭一个最小的 React 环境。

现在创建一个简单的 React 应用，目录结构如下：

```
├── dist
│   └── index.html
├── src
│   ├── main.jsx
│   └── App.jsx
└── package.json
```

先安装 React 和 react-dom：

```bash
npm install react react-dom
```

还需要安装 esbuild：

```bash
npm install --save-dev esbuild
```

一开始在 <i>package.json</i> 中添加两个脚本：

```json
{
  "scripts": {
    "build": "esbuild src/main.jsx --bundle --outfile=dist/main.js --jsx=automatic",
    "serve": "npx serve dist"
  },
  // ...
}
```

应用需要一个加载 JavaScript 打包文件的 <i>dist/index.html</i>：

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>esbuild app</title>
  </head>
  <body>
    <div id="root"></div>
    <script src="./main.js"></script>
  </body>
</html>
```

入口点 <i>src/main.jsx</i> 是常见的写法：

```jsx
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'

ReactDOM.createRoot(document.getElementById('root')).render(<App />)
```

简单的应用组件 <i>src/App.jsx</i> 如下：

```jsx
import React, { useState } from 'react'

const App = () => {
  const [counter, setCounter] = useState(0)

  return (
    <div>
      <p>count: {counter}</p>
      <button onClick={() => setCounter(counter + 1)}>increment</ button>
    </div>
  )
}

export default App
```

现在可以打包应用了：

```bash
npm run build
```

输出是单个 <i>dist/main.js</i>，其中你的应用代码和 React 库打包在一起。

现在可以用 <i>npm run serve</i> 运行打包好的应用。它用 [serve](https://www.npmjs.com/package/serve) 包为 <i>dist</i> 目录启动一个本地静态文件服务器，应用可在 <i>http://localhost:3000</i> 访问：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/es1.png)

esbuild 还支持通过命令行参数做[代码压缩（minification）](https://en.wikipedia.org/wiki/Minification_(programming))。压缩会删除空白和注释、缩短变量名，并做其他缩减体积的优化。打包产物会相当大，因为它包含整个 React 库。压缩能大幅减小它的体积。

现在启用压缩：

```json
{
  "scripts": {
    "build": "esbuild src/main.jsx --bundle --minify --outfile=dist/main.js --jsx=automatic",  // highlight-line
    "serve": "npx serve dist"
  }
}
```

压缩把打包产物从约 1.1 MB 降到约 190 KB，缩减相当可观。

压缩有个麻烦：如果应用抛出运行时错误，浏览器开发者工具会指向压缩后的 <i>main.js</i> 中的某一行，而那几乎无法阅读：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/es2.png)

解决办法是 [source map](https://developer.mozilla.org/en-US/docs/Glossary/Source_map)：一个配套文件（<i>dist/main.js.map</i>），记录压缩产物的每一行与原始源码的对应关系。启用之后，调用栈会指向 <i>App.jsx</i> 或 <i>main.jsx</i> 中的确切行，而不是一大堆读不懂的压缩代码里的某个位置。

加上 <i>--sourcemap</i> 参数即可启用 source map：

```json
{
  "scripts": {
    "build": "esbuild src/main.jsx --bundle --minify --sourcemap --outfile=dist/main.js --jsx=automatic",  // highlight-line
    "serve": "npx serve dist"
  }
}
```

现在错误看得懂了：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/es3.png)

注意，source map 在开发和调试时非常宝贵，但公开的生产构建里你可能想去掉它。因为 source map 包含原始源代码，任何打开浏览器开发者工具的人都能读到你未压缩的应用逻辑。如果在意这一点，只要在生产构建命令中去掉 <i>--sourcemap</i> 参数即可。

### 转译

除了打包，esbuild 还承担另一项重要任务：<i>转译（transpilation）</i>。转译是指把一种形式的 JavaScript 源代码转换成另一种形式，通常是把现代语法或扩展语法转换成浏览器能执行的普通 JavaScript。

浏览器懂标准 JavaScript，但 JSX 不是合法的 JavaScript，没有浏览器能直接解析它。当我们写：

```jsx
const element = <App />
```

它必须转译成浏览器能运行的东西：

```js
const element = React.createElement(App, null)
```

所以转译是任何 React 项目都必需的步骤，而不是可有可无的优化。esbuild 在打包时自动完成。加上 <i>--jsx=automatic</i> 参数，esbuild 无需任何外部工具就能处理 JSX。在过去基于 Webpack 的工作流里，需要安装并配置 [Babel](https://babeljs.io/) 及相关包，为浏览器转译 JSX。用 esbuild 的话，以 <i>.jsx</i> 结尾的文件开箱即可转译。

### 开发环境

目前每次改动都得运行 <i>npm run build</i> 再手动刷新浏览器，这个缓慢的循环很快就让人厌烦。esbuild 内置的[开发服务器](https://esbuild.github.io/api/#serve)能解决这个问题。在 <i>package.json</i> 中添加一个 <i>dev</i> 脚本：

```json
{
  "scripts": {
    "build": "esbuild src/main.jsx --bundle --minify --sourcemap --outfile=dist/main.js --jsx=automatic",
    "serve": "npx serve dist",
    "dev": "esbuild src/main.jsx --bundle --outfile=dist/main.js --jsx=automatic --servedir=./dist --watch" // highlight-line
  }
}
```

运行 <i>npm run dev</i> 同时做两件事。第一，[--watch](https://esbuild.github.io/api/#watch) 让 esbuild 监视所有被导入的源文件，任何一个保存后就自动重新打包。第二，[--servedir](https://esbuild.github.io/api/#serve) 启动一个轻量的 HTTP 服务器，在 <i>http://localhost:8000</i> 提供 <i>dist</i> 目录的内容，也就是你的 <i>index.html</i> 和刚构建好的 <i>main.js</i>。

<i>--servedir</i> 参数让两部分协同工作：没有它，esbuild 只会在监视模式下重新构建而不提供任何服务。有了它，服务器总是交付最新的打包结果，保存文件后只需刷新浏览器。

注意，与 Vite 的开发服务器不同，esbuild 不支持热模块替换（hot module replacement）。源代码的改动需要手动刷新浏览器才能生效。

esbuild 接口的清晰展示了打包工具的本质工作：接收一个入口点，跟踪所有 import，生成优化过的输出。Vite 建立在这个基础之上，加上开发体验层：开发服务器、热模块替换，以及适合 React 项目的合理默认值。

现在我们对打包和转译的本质有了更清楚的认识，回到 Vite，看看怎样配置它。

### Vite 配置

对大多数 React 项目来说，Vite 无需任何配置就能工作。不过需要定制行为时，可以编辑 <i>vite.config.js</i>（或 <i>vite.config.ts</i>）。

React 项目的最小 Vite 配置如下：

```js
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
})
```

<i>@vitejs/plugin-react</i> 插件启用 JSX 转换、快速刷新（fast refresh，即保留组件状态的热模块替换）以及其他 React 专属功能。

#### 开发服务器配置

可以在 <i>server</i> 键下配置开发服务器的端口和其他设置：

```js
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    open: true,        // open browser automatically
  },
})
```

#### 代理 API 请求

本地开发时，React 应用通常运行在一个端口（例如 3000），后端运行在另一个端口（例如 3001）。浏览器的同源策略一般会阻止它们之间的请求。Vite 的代理设置解决了这个问题，后端无需配置 CORS：

```js
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:3001',
        changeOrigin: true,
      },
    },
  },
})
```

有了这个配置，React 应用向 <i>/api/notes</i> 发出的任何请求都会由 Vite 开发服务器自动转发到 <i>http://localhost:3001/api/notes</i>。开发时前端代码的 URL 里永远不需要写 <i>localhost:3001</i>。

#### 环境变量

Vite 内置支持用 <i>.env</i> 文件设置环境变量。这是手动把常量注入打包产物这种做法的现代替代方案。

在项目根目录创建一个 <i>.env</i> 文件：

```
VITE_BACKEND_URL=http://localhost:3001/api/notes
```

再为生产环境的取值创建一个 <i>.env.production</i> 文件：

```
VITE_BACKEND_URL=https://myapp.fly.dev/api/notes
```

**重要**：所有暴露给浏览器的环境变量都必须以 <i>VITE_</i> 为前缀。没有这个前缀的变量只留在服务端，不会进入打包产物。这是有意设计的安全措施，防止意外泄露密钥。

在应用代码中通过 <i>import.meta.env</i> 访问变量：

```js
const App = () => {
  const notes = useNotes(import.meta.env.VITE_BACKEND_URL)

  return (
    <div>
      {notes.length} notes on server {import.meta.env.VITE_BACKEND_URL}
    </div>
  )
}
```

Vite 根据运行模式自动选择正确的 <i>.env</i> 文件：

- <i>npm run dev</i> 使用 <i>.env</i> 和 <i>.env.development</i>
- <i>npm run build</i> 使用 <i>.env</i> 和 <i>.env.production</i>

如果 <i>.env.production</i> 含有敏感值，请把它加入 <i>.gitignore</i>，并用 <i>.env.example</i> 说明需要哪些变量。

#### 转译

Vite 自动处理代码转译。开发时 esbuild 按需转译 TypeScript 和 JSX，它足够快，逐个文件转译也察觉不到延迟。生产构建时由 Rollup 负责打包，esbuild 负责转译。

Vite 默认的转译目标是支持原生 ES 模块的现代浏览器（Chrome 87+、Firefox 78+、Safari 14+、Edge 88+）。如果需要支持更老的浏览器，可以明确配置目标，并添加 <i>@vitejs/plugin-legacy</i> 插件：

```bash
npm install --save-dev @vitejs/plugin-legacy
```

```js
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import legacy from '@vitejs/plugin-legacy'

export default defineConfig({
  plugins: [
    react(),
    legacy({
      targets: ['defaults', 'not IE 11'],
    }),
  ],
})
```

legacy 插件会用 Babel 自动为老浏览器生成单独的打包文件。

#### CSS

Vite 无需任何配置即可处理 CSS。只要在 JavaScript 中导入 CSS 文件：

```js
import './index.css'
```

Vite 就会处理它并纳入构建。生产环境中 CSS 被提取到单独的文件；开发时则通过 <i>&lt;style&gt;</i> 标签注入，支持热重载。

Vite 还原生支持用于局部作用域样式的 [CSS Modules](https://github.com/css-modules/css-modules)。任何以 <i>.module.css</i> 结尾的文件都按 CSS Module 处理：

```js
import styles from './App.module.css'

const App = () => (
  <div className={styles.container}>
    hello vite
  </div>
)
```

添加 [Sass](https://sass-lang.com/) 这类 CSS 预处理器只需安装预处理器本身，无需插件或配置：

```bash
npm install --save-dev sass
```

之后 <i>.scss</i> 文件自动可用。

#### 代码压缩

运行 <i>npm run build</i> 时，Vite 会压缩输出。压缩删除空白和注释、缩短变量名，并做其他缩减体积的优化。结果是文件小得多，浏览器加载更快。

Vite 用 esbuild 压缩 JavaScript，用内置的 CSS 压缩器处理样式表。

#### Source map

source map 让浏览器开发者工具把错误和断点映射回原始源代码，而不是压缩后的打包产物。没有它，指向 <i>main.js</i> 第 1 行的调用栈对调试几乎毫无用处。

开发时 Vite 自动生成 source map。生产构建可以明确启用：

```js
export default defineConfig({
  plugins: [react()],
  build: {
    sourcemap: true,
  },
})
```

注意，生产环境的 source map 会增加构建时间，并把源代码暴露给任何查看网络标签页的人。很多情况下更好的做法是把 source map 上传到错误监控服务（例如 Sentry），不放在公开的服务器上。

#### 插件

Vite 的功能通过[插件](https://vite.dev/plugins/)扩展。插件生态发展很快，覆盖了大多数常见需求。常用插件有：

- <i>@vitejs/plugin-react</i> — React 支持（JSX、快速刷新）
- <i>@vitejs/plugin-legacy</i> — 旧浏览器支持
- <i>vite-plugin-svgr</i> — 把 SVG 文件作为 React 组件导入
- <i>rollup-plugin-visualizer</i> — 打包体积分析

插件在 <i>vite.config.js</i> 的 <i>plugins</i> 数组中指定。它们遵循与 Rollup 插件相同的接口，所以很多 Rollup 插件在 Vite 中也能用。

#### Polyfill

<i>polyfill</i> 是为不原生支持某个功能的浏览器实现该功能的代码。对那些语法上合法但尚未实现的功能，仅靠转译是不够的。例如浏览器可能能正确解析 <i>Promise</i>，却没有它的实现。

在 Vite 中，polyfill 由插件 <i>@vitejs/plugin-legacy</i> 处理，它根据你的浏览器目标自动引入必要的 polyfill。如果需要某个特定的 polyfill 又不想用 legacy 插件，可以直接安装它，并在入口文件顶部导入。

可以在 [https://caniuse.com](https://caniuse.com) 或 [Mozilla 的 MDN 文档](https://developer.mozilla.org/)查询浏览器对特定 API 的支持情况。
