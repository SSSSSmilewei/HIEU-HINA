> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

对于存进应用数据库的数据，我们通常希望施加一些约束。应用不应该接受 <i>content</i> 属性缺失或为空的笔记。目前笔记的有效性是在路由处理函数中检查的：

```js
app.post('/api/notes', (request, response) => {
  const body = request.body
  // highlight-start
  if (!body.content) {
    return response.status(400).json({ error: 'content missing' })
  }
  // highlight-end

  // ...
})
```

如果笔记没有 <i>content</i> 属性，我们就以状态码 <i>400 bad request</i> 响应请求。

在数据存进数据库之前校验其格式，更聪明的办法是使用 Mongoose 提供的[校验（validation）](https://mongoosejs.com/docs/validation.html)功能。

可以在模式中为每个字段定义具体的校验规则：

```js
const noteSchema = new mongoose.Schema({
  // highlight-start
  content: {
    type: String,
    minLength: 5,
    required: true
  },
  // highlight-end
  important: Boolean
})
```

现在要求 <i>content</i> 字段至少有五个字符，并且设为必填（required），即不能缺失。<i>important</i> 字段没有添加任何约束，所以它在模式中的定义没有变。

<i>minLength</i> 和 <i>required</i> 是 Mongoose 提供的[内置](https://mongoosejs.com/docs/validation.html#built-in-validators)校验器。如果内置校验器都不能满足需求，可以用 Mongoose 的[自定义校验器（custom validator）](https://mongoosejs.com/docs/validation.html#custom-validators)功能创建新的校验器。

如果试图把违反约束的对象存进数据库，该操作会抛出异常。我们修改创建新笔记的处理函数，让它把可能出现的异常传给错误处理中间件：

```js
app.post('/api/notes', (request, response, next) => { // highlight-line
  const body = request.body

  const note = new Note({
    content: body.content,
    important: body.important || false,
  })

  note.save()
    .then(savedNote => {
      response.json(savedNote)
    })
    .catch(error => next(error)) // highlight-line
})
```

扩展错误处理函数，让它处理这些校验错误：

```js
const errorHandler = (error, request, response, next) => {
  console.error(error.message)

  if (error.name === 'CastError') {
    return response.status(400).send({ error: 'malformatted id' })
  } else if (error.name === 'ValidationError') { // highlight-line
    return response.status(400).json({ error: error.message }) // highlight-line
  }

  next(error)
}
```

对象校验失败时，我们返回 Mongoose 的默认错误消息，如下：

![postman 显示错误消息](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/50.png)

### 把使用数据库的后端部署到生产环境（Deploying the database backend to production）

应用几乎不用改就能在 Fly.io/Render 上运行。到目前为止的改动都在后端，所以不必重新生成前端的生产构建。

dotenv 中定义的环境变量只在后端不处于<i>生产模式（production mode）</i>时使用，也就是不在 Fly.io 或 Render 上运行时。

对于生产环境，我们必须在托管应用的服务中设置数据库 URL。

在 Fly.io 上用 _fly secrets set_ 来设置：

```bash
fly secrets set MONGODB_URI='mongodb+srv://fullstack:thepasswordishere@cluster0.a5qfl.mongodb.net/noteApp?retryWrites=true&w=majority'
```

开发应用时，出点问题是再常见不过的事。比如，我第一次部署带数据库的应用时，一条笔记也看不到：

![浏览器中没有出现任何笔记](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/fly-problem1.png)

浏览器控制台的 network 标签页显示，获取笔记没有成功，请求长时间停留在 _pending_ 状态，直到以状态码 502 失败。

浏览器控制台必须<i>一直开着！</i>

持续跟踪服务器日志也至关重要。用 _fly logs_ 打开日志后，问题就很明显了：

![fly.io 服务器日志显示正在连接 undefined](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/fly-problem3.png)

数据库 url 是 _undefined_，原来是忘了执行 *fly secrets set MONGODB\_URI* 命令。

你还需要在 MongoDB Atlas 中把 fly.io 应用的 IP 地址加入白名单。否则 MongoDB 会拒绝连接。

可惜 fly.io 不为你的应用提供专用的 IPv4 地址，所以需要在 MongoDB Atlas 中允许所有 IP 地址。

使用 Render 时，在控制面板中定义相应的环境变量来提供数据库 url：

![render 控制面板显示 MONGODB_URI 环境变量](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/render-env.png)

Render 控制面板会显示服务器日志：

![render 控制面板，箭头指向运行在 10000 端口的服务器](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/r7.png)

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part3-6)的 <i>part3-6</i> 分支中找到。

<div class="tasks">

### 练习 3.19.-3.21.（Exercises 3.19.-3.21.）

#### 3.19*：电话簿数据库，第 7 步（Phonebook database, step 7）

扩展校验，要求数据库中存储的姓名至少有三个字符长。

扩展前端，让它在发生校验错误时显示某种形式的错误消息。可以像下面这样添加 <em>catch</em> 块来实现错误处理：

```js
personService
    .create({ ... })
    .then(createdPerson => {
      // ...
    })
    .catch(error => {
      // this is the way to access the error message
      console.log(error.response.data.error)
    })
```

可以直接显示 Mongoose 返回的默认错误消息，虽然它们的可读性本可以更好：

![电话簿截图显示 person 校验失败](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/56e.png)

**注意**：更新操作中，mongoose 校验器默认是关闭的。请[阅读文档](https://mongoosejs.com/docs/validation.html)，弄清如何启用。

#### 3.20*：电话簿数据库，第 8 步（Phonebook database, step 8）

给电话簿应用添加校验，确保电话号码的格式正确。电话号码必须：

- 长度为 8 或更长
- 由用 - 分隔的两部分组成，第一部分有两个或三个数字，第二部分也由数字组成
    - 例如，09-1234556 和 040-22334455 是有效的电话号码
    - 例如，1234556、1-22334455 和 10-22-334455 是无效的

用[自定义校验器](https://mongoosejs.com/docs/validation.html#custom-validators)实现第二部分校验。

如果 HTTP POST 请求试图添加一个电话号码无效的人，服务器应当返回恰当的状态码和错误消息。

#### 3.21 把使用数据库的后端部署到生产环境（Deploying the database backend to production）

创建前端的新生产构建并复制到后端目录，生成应用的新「全栈」版本。从地址 <http://localhost:3001/> 使用整个应用，确认一切在本地正常工作。

把最新版本推送到 Fly.io/Render，确认在那里也一切正常。

**注意：** 在本部分的任何阶段都**不要**直接部署前端。整个部分只部署后端仓库。前端的生产构建会添加到后端仓库中，由后端提供，做法见[从后端提供静态文件](https://fullstackopen.com/en/part3/deploying_app_to_internet#serving-static-files-from-the-backend)一节。

</div>

### 代码检查（Lint）

进入下一部分之前，我们先了解一个重要的工具：[lint](<https://en.wikipedia.org/wiki/Lint_(software)>)。维基百科这样描述 lint：

> <i>泛泛地说，lint 或 linter 是任何能检测并标记编程语言中错误（包括风格错误）的工具。lint-like behavior 一词有时用来指标记可疑语言用法的过程。类似 lint 的工具通常对源代码进行静态分析。</i>

在 Java 这类编译型静态类型语言中，NetBeans 之类的 IDE 能指出代码中的错误，甚至不只是编译错误。[checkstyle](https://checkstyle.sourceforge.io) 等进行[静态分析](https://en.wikipedia.org/wiki/Static_program_analysis)的附加工具可以扩展 IDE 的能力，让它还能指出缩进等风格问题。

在 JavaScript 世界里，目前领先的静态分析（又称「linting」）工具是 [ESLint](https://eslint.org/)。

我们把 ESLint 作为后端的<i>开发依赖（development dependency）</i>添加进来。开发依赖是只在开发应用时才需要的工具，例如与测试有关的工具。应用以生产模式运行时不需要开发依赖。

用下面的命令把 ESLint 安装为后端的开发依赖：

```bash
npm install eslint @eslint/js --save-dev
```

package.json 文件的内容会变成下面这样：

```js
{
  //...
  "dependencies": {
    "dotenv": "^16.4.7",
    "express": "^5.1.0",
    "mongoose": "^8.11.0"
  },
  "devDependencies": { // highlight-line
    "@eslint/js": "^9.22.0", // highlight-line
    "eslint": "^9.22.0" // highlight-line
  }
}
```

该命令在文件中添加了 <i>devDependencies</i> 部分，列入了 <i>eslint</i> 和 <i>@eslint/js</i> 两个包，并把所需的库安装到 <i>node_modules</i> 目录中。

之后可以用下面的命令初始化一份默认的 ESLint 配置：

```bash
npx eslint --init
```

回答所有问题：

![ESLint 初始化的终端输出](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/lint1.png)

配置会保存到生成的 _eslint.config.mjs_ 文件中。

### 格式化配置文件（Formatting the Configuration File）

我们把配置文件 _eslint.config.mjs_ 从当前的形式改成下面这样：

```js
import globals from 'globals'

export default [
  {
    files: ['**/*.js'],
    languageOptions: {
      sourceType: 'commonjs',
      globals: { ...globals.node },
      ecmaVersion: 'latest',
    },
  },
]
```

目前，我们的 ESLint 配置文件用 _["\*\*/\*.js"]_ 定义了 _files_ 选项，让 ESLint 检查项目文件夹中的所有 JavaScript 文件。_languageOptions_ 属性指定与 ESLint 应当预期的语言特性有关的选项，我们在其中把 _sourceType_ 选项定义为 "commonjs"。这表示项目中的 JavaScript 代码使用 CommonJS 模块系统，ESLint 可以据此解析代码。

_globals_ 属性指定预定义的全局变量。这里使用展开运算符，让 ESLint 包含 _globals.node_ 设置中定义的所有全局变量，例如 _process_。如果是浏览器代码，这里应定义 _globals.browser_，以允许 _window_、_document_ 等浏览器特有的全局变量。

最后，_ecmaVersion_ 属性设为 "latest"。这把 ECMAScript 版本设为最新可用版本，也就是说 ESLint 能理解并正确检查最新的 JavaScript 语法和特性。

除了自己的设置，我们还想使用 [ESLint 推荐的](https://eslint.org/docs/latest/use/configure/configuration-files#using-predefined-configurations)设置。前面安装的 _@eslint/js_ 包提供了 ESLint 的预定义配置。我们在配置文件中导入并启用它：

```js
import globals from 'globals'
import js from '@eslint/js' // highlight-line
// ...

export default [
  js.configs.recommended, // highlight-line
  {
    // ...
  },
]
```

我们把 _js.configs.recommended_ 加在配置数组的开头，这样 ESLint 的推荐设置会先生效，然后才是我们自定义的选项。

继续完善配置文件。安装一个定义了一套代码风格相关规则的[插件](https://eslint.style/packages/js)：

```bash
npm install --save-dev @stylistic/eslint-plugin
```

导入并启用该插件，添加下面四条代码风格规则：

```js
import globals from 'globals'
import js from '@eslint/js'
import stylisticJs from '@stylistic/eslint-plugin' // highlight-line

export default [
  {
    // ...
    // highlight-start
    plugins: { 
      '@stylistic/js': stylisticJs,
    },
    rules: { 
      '@stylistic/js/indent': ['error', 2],
      '@stylistic/js/linebreak-style': ['error', 'unix'],
      '@stylistic/js/quotes': ['error', 'single'],
      '@stylistic/js/semi': ['error', 'never'],
    }, 
    // highlight-end
  },
]
```

[plugins](https://eslint.org/docs/latest/use/configure/plugins) 属性提供了一种扩展 ESLint 功能的方式，可以添加核心 ESLint 库中没有的自定义规则、配置和其他能力。我们安装并启用了 _@stylistic/eslint-plugin_，它为 ESLint 增加了 JavaScript 风格规则。此外还添加了缩进、换行符、引号和分号规则。这四条规则都定义在 [ESLint styles 插件](https://eslint.style/packages/js)中。

**Windows 用户注意：** 风格规则中把换行符风格设为 _unix_。无论使用什么操作系统，都建议使用 Unix 风格的换行符（_\n_），因为它兼容大多数现代操作系统，也便于多人协作处理同一批文件。如果你使用 Windows 风格的换行符，ESLint 会报出如下错误：<i>Expected linebreaks to be 'LF' but found 'CRLF'</i>。这种情况下，请按照[这份指南](https://stackoverflow.com/questions/48692741/how-can-i-make-all-line-endings-eols-in-all-files-in-visual-studio-code-unix)把 Visual Studio Code 配置为使用 Unix 风格换行符。

### 运行代码检查工具（Running the Linter）

检查和校验 _index.js_ 这样的文件，可以用下面的命令：

```bash
npx eslint index.js
```

建议单独建一个用于代码检查的 _npm 脚本_：

```json
{
  // ...
  "scripts": {
    "start": "node index.js",
    "dev": "node --watch index.js",
    "test": "echo \"Error: no test specified\" && exit 1",
    "lint": "eslint ." // highlight-line
    // ...
  },
  // ...
}
```

现在 _npm run lint_ 命令会检查项目中的每个文件。

运行该命令时，<em>dist</em> 目录中的文件也会被检查。我们不希望这样，可以添加一个带 [ignores](https://eslint.org/docs/latest/use/configure/ignore) 属性的对象来解决，该属性用数组指定要忽略的目录和文件。

```js
// ...
export default [
  js.configs.recommended,
  {
    files: ['**/*.js'],
    // ...
  },
  // highlight-start
  { 
    ignores: ['dist/**'], 
  },
  // highlight-end
]
```

这样整个 <em>dist</em> 目录就不会被 ESLint 检查了。

Lint 对我们的代码意见还挺多：

![ESLint 错误的终端输出](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/53ea.png)

比起在命令行运行代码检查工具，更好的办法是给编辑器配置一个 _eslint-plugin_，让它持续运行检查。使用插件后，代码中的错误立刻就能看到。关于 Visual Studio ESLint 插件的更多信息见[这里](https://marketplace.visualstudio.com/items?itemName=dbaeumer.vscode-eslint)。

VS Code 的 ESLint 插件会给违反风格的地方画上红色下划线：

![vscode ESLint 插件显示错误的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/54a.png)

这样错误很容易发现，马上就能修掉。

### 添加更多风格规则（Adding More Style Rules）

ESLint 有大量[规则](https://eslint.org/docs/rules/)，只要编辑 _eslint.config.mjs_ 文件就能轻松启用。

我们添加 [eqeqeq](https://eslint.org/docs/rules/eqeqeq) 规则：如果用三个等号以外的运算符判断相等，它会发出警告。这条规则添加在配置文件的 rules 字段下。

```js
export default [
  // ...
  rules: {
    // ...
   eqeqeq: 'error', // highlight-line
  },
  // ...
]
```

顺便再对规则做几处改动。

我们禁止行尾多余的[空格](https://eslint.style/rules/no-trailing-spaces)，要求[花括号前后总是有空格](https://eslint.style/rules/object-curly-spacing)，并要求箭头函数参数处的空格用法保持一致。

```js
export default [
  // ...
  rules: {
    // ...
    eqeqeq: 'error',
    // highlight-start
    'no-trailing-spaces': 'error',
    'object-curly-spacing': ['error', 'always'],
    'arrow-spacing': ['error', { before: true, after: true }],
    // highlight-end
  },
]
```

我们的默认配置从下面这项中启用了一批预定义规则：

```js
// ...

export default [
  js.configs.recommended,
  // ...
]
```

其中包含一条对 <em>console.log</em> 命令发出警告的规则，而我们不想用它。在配置文件中把规则的「值」定义为 0 或 _off_ 即可禁用它。我们暂时先把 _no-console_ 规则关掉。

```js
[
  {
    // ...
    rules: {
      // ...
      eqeqeq: 'error',
      'no-trailing-spaces': 'error',
      'object-curly-spacing': ['error', 'always'],
      'arrow-spacing': ['error', { before: true, after: true }],
      'no-console': 'off', // highlight-line
    },
  },
]
```

禁用 no-console 规则后，就可以使用 console.log 语句而不会被 ESLint 标记为问题。这在开发阶段需要调试代码时特别有用。下面是包含目前全部改动的完整配置文件：

```js
import globals from 'globals'
import js from '@eslint/js'
import stylisticJs from '@stylistic/eslint-plugin'

export default [
  js.configs.recommended,
  {
    files: ['**/*.js'],
    languageOptions: {
      sourceType: 'commonjs',
      globals: { ...globals.node },
      ecmaVersion: 'latest',
    },
    plugins: {
      '@stylistic/js': stylisticJs,
    },
    rules: {
      '@stylistic/js/indent': ['error', 2],
      '@stylistic/js/linebreak-style': ['error', 'unix'],
      '@stylistic/js/quotes': ['error', 'single'],
      '@stylistic/js/semi': ['error', 'never'],
      eqeqeq: 'error',
      'no-trailing-spaces': 'error',
      'object-curly-spacing': ['error', 'always'],
      'arrow-spacing': ['error', { before: true, after: true }],
      'no-console': 'off',
    },
  },
  {
    ignores: ['dist/**'],
  },
]
```

**注意**：修改 _eslint.config.mjs_ 文件后，建议从命令行运行一次代码检查工具。这样可以确认配置文件格式正确：

![npm run lint 的终端输出](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/lint2.png)

如果配置文件有问题，lint 插件的行为可能会相当古怪。

很多公司会定义编码规范，通过 ESLint 配置文件在整个组织内强制执行。不建议一遍又一遍地重新发明轮子，把别人项目里现成的配置搬到自己项目中可能是个好主意。近来很多项目采用了 Airbnb 的 [Javascript 风格指南](https://github.com/airbnb/javascript)，方法是启用 Airbnb 的 [ESLint](https://github.com/airbnb/javascript/tree/master/packages/eslint-config-airbnb) 配置。

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part3-7)的 <i>part3-7</i> 分支中找到。

<div class="tasks">

### 练习 3.22.（Exercise 3.22.）

#### 3.22：Lint 配置（Lint configuration）

给应用添加 ESLint，并修复所有警告。

这是本部分课程的最后一道练习。是时候把代码推送到 GitHub，并在[练习提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)中把所有完成的练习标记好了。

</div>
