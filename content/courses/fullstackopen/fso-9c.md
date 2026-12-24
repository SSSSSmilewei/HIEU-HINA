> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

现在我们已经基本了解 TypeScript 的工作方式，也知道怎样用它创建小项目了，是时候做点有用的东西了。接下来我们会创建一个新项目，介绍一些更贴近现实的使用场景。

与上一部分相比，一个重大变化是：*我们不再使用 ts-node 了*。它是个方便的工具，能帮你快速上手；但从长远看，建议使用 *typescript* npm 包自带的官方 TypeScript 编译器。官方编译器会根据 .ts 文件生成并打包 JavaScript 文件，构建出来的*生产版本*里就不再含有任何 TypeScript 代码。这正是我们想要的结果，因为浏览器和 Node 本身都无法执行 TypeScript。

### 搭建项目

我们要为 Ilari 创建一个项目。他喜欢开小型飞机，却总是管不好自己的飞行记录。他本人也是程序员，所以不一定需要用户界面，但他想用一个通过 HTTP 请求操作的定制软件，并保留以后给应用加上 Web 用户界面的可能。

我们从第一个真正的项目开始：*Ilari's flight diaries*（Ilari 的飞行日记）。和往常一样，运行 *npm init*，并把 *typescript* 包安装为开发依赖。

```shell
 npm install typescript --save-dev
```

TypeScript 的原生编译器（*tsc*）可以帮我们初始化项目，生成 *tsconfig.json* 文件。
首先，需要把 *tsc* 命令添加到 *package.json* 的可执行脚本列表里（除非你全局安装了 *typescript*）。即使全局安装了 TypeScript，也应该始终把它作为开发依赖加到项目里。

运行 *tsc* 的 npm 脚本这样设置：

```json
{
  // ..
  "scripts": {
    "tsc": "tsc" // highlight-line
  },
  // ..
}
```

*scripts* 里经常会加上不带参数的 *tsc* 命令，方便其他脚本调用，所以在项目里看到这样的配置不必奇怪。

现在运行下面的命令，就可以初始化 tsconfig.json 的设置：

```shell
 npm run tsc -- --init
```

**注意**实际参数前面多出来的 *--*！*--* 之前的参数会被当作给 *npm* 命令的参数，之后的参数则传给脚本所运行的命令（这里是 *tsc*）。

刚创建的 *tsconfig.json* 文件里有一长串列表，列出了所有可用的配置项。不过其中大部分都被注释掉了。
研究一下这个文件，可以帮你找到可能用得上的配置项。
把注释掉的行保留下来也完全没问题，说不定哪天会用到。

目前，我们希望启用下面这些配置：

```json
{
  "compilerOptions": {
    "target": "ES6",
    "outDir": "./build/",
    "module": "commonjs",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,
    "esModuleInterop": true
  }
}
```

我们逐个看看这些配置：

*target* 配置告诉编译器生成 JavaScript 时使用哪个 *ECMAScript* 版本。大多数浏览器都支持 ES6，所以它是一个稳妥的选择。

*outDir* 指定编译后的代码放在哪里。

*module* 告诉编译器，我们希望编译后的代码使用 *CommonJS* 模块。也就是说，可以用旧的 *require* 语法代替 *import* 语法，旧版本的 *Node* 不支持后者。

*strict* 是下面几个独立选项的简写：

- noImplicitAny
- noImplicitThis
- alwaysStrict
- strictBindCallApply
- strictNullChecks
- strictFunctionTypes
- strictPropertyInitialization

它们约束我们的编码风格，让我们更严格地使用 TypeScript 的特性。
对我们来说，最重要的可能是已经熟悉的 [noImplicitAny](https://www.staging-typescript.org/tsconfig#noImplicitAny)。它阻止类型被隐式设为 *any*，比如没有给函数参数标注类型时就会出现这种情况。
其余配置的细节见 [tsconfig 文档](https://www.staging-typescript.org/tsconfig#strict)。
官方文档建议启用 *strict*。

- *noUnusedLocals* 禁止出现未使用的局部变量；*noUnusedParameters* 在函数有未使用的参数时报错。

- *noImplicitReturns* 检查函数中的所有代码路径，确保它们都返回值。

- *noFallthroughCasesInSwitch* 确保 *switch case* 中每个 case 都以 *return* 或 *break* 语句结束。

- *esModuleInterop* 让 CommonJS 和 ES Modules 能够互操作。

详见[文档](https://www.staging-typescript.org/tsconfig#esModuleInterop)。

配置好之后，接着安装 *express*，当然还有 *@types/express*。另外，这是一个打算长期扩展的真实项目，所以我们从一开始就使用 ESlint：

```shell
npm install express
npm install --save-dev eslint @eslint/js typescript-eslint @stylistic/eslint-plugin @types/express @types/eslint__js
```

现在 *package.json* 应该是这样的：

```json
{
  "name": "flights",
  "version": "1.0.0",
  "description": "",
  "main": "index.js",
  "scripts": {
    "tsc": "tsc"
  },
  "author": "",
  "license": "ISC",
  "devDependencies": {
    "@eslint/js": "^9.8.0",
    "@stylistic/eslint-plugin": "^2.6.1",
    "@types/eslint__js": "^8.42.3",
    "@types/express": "^4.17.21",
    "eslint": "^9.8.0",
    "typescript": "^5.5.4",
    "typescript-eslint": "^8.0.0"
  },
  "dependencies": {
    "express": "^4.19.2"
  }
}
```

再创建一个 *eslint.config.mjs* 文件，内容如下：

```js
import eslint from '@eslint/js';
import tseslint from 'typescript-eslint';
import stylistic from "@stylistic/eslint-plugin";

export default tseslint.config({
  files: ['**/*.ts'],
  extends: [
    eslint.configs.recommended,
    ...tseslint.configs.recommendedTypeChecked,
  ],
  languageOptions: {
    parserOptions: {
      project: true,
      tsconfigRootDir: import.meta.dirname,
    },
  },
  plugins: {
    "@stylistic": stylistic,
  },
  rules: {
    '@stylistic/semi': 'error',
    '@typescript-eslint/no-unsafe-assignment': 'error',
    '@typescript-eslint/no-explicit-any': 'error',
    '@typescript-eslint/explicit-function-return-type': 'off',
    '@typescript-eslint/explicit-module-boundary-types': 'off',
    '@typescript-eslint/restrict-template-expressions': 'off',
    '@typescript-eslint/restrict-plus-operands': 'off',
    '@typescript-eslint/no-unused-vars': [
      'error',
      { 'argsIgnorePattern': '^_' }
    ],
  },
});
```

现在只要搭好开发环境，就可以开始认真写代码了。
做法有很多种。一种是用熟悉的 *nodemon* 配合 *ts-node*。不过前面看到过，*ts-node-dev* 能做同样的事，所以我们改用它。
那么，安装 *ts-node-dev*：

```shell
npm install --save-dev ts-node-dev
```

最后再定义几个 npm 脚本，好了，可以开工了：

```json
{
  // ...
  "scripts": {
    "tsc": "tsc",
    "dev": "ts-node-dev index.ts", // highlight-line
    "lint": "eslint ." // highlight-line
  },
  // ...
}
```

可以看到，真正开始写代码之前有很多事情要处理。做真实项目时，周密的准备会让开发过程更顺畅。花点时间为自己和团队搭好环境，长期来看一切都会运转得更顺利。

### 开始写代码

终于可以开始写代码了！和往常一样，先创建一个 ping 接口地址，确认一切正常。

*index.ts* 文件的内容：

```js
import express from 'express';
const app = express();
app.use(express.json());

const PORT = 3000;

app.get('/ping', (_req, res) => {
  console.log('someone pinged here');
  res.send('pong');
});

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
```

现在用 *npm run dev* 运行应用，可以验证向 <http://localhost:3000/ping> 发请求会得到响应 *pong*，说明配置好了！

用 *npm run dev* 启动应用时，它运行在开发模式下。
开发模式完全不适合日后在生产环境中运行应用。

我们试着运行 TypeScript 编译器来做一个*生产构建*。tsconfig.json 里已经定义了 *outdir*，所以只需运行脚本 *npm run tsc*。

就像变魔术一样，Express 后端的生产构建生成了：*build* 目录下的 *index.js* 文件，它是可以原生运行的 JavaScript。编译后的代码是这样的：

```js
"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
const express_1 = __importDefault(require("express"));
const app = (0, express_1.default)();
app.use(express_1.default.json());
const PORT = 3000;
app.get('/ping', (_req, res) => {
    console.log('someone pinged here');
    res.send('pong');
});
app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});
```

目前运行 ESlint 时，它还会去解析 *build* 目录里的文件。我们不希望这样，因为那里的代码是编译器生成的。可以在 *eslint.config.mjs* 文件里[排除](https://eslint.org/docs/latest/use/configure/configuration-files#excluding-files-with-ignores)它，写法如下：

```js
// ...
export default tseslint.config({
  files: ['**/*.ts'],
  extends: [
    eslint.configs.recommended,
    ...tseslint.configs.recommendedTypeChecked,
  ],
  languageOptions: {
    parserOptions: {
      project: true,
      tsconfigRootDir: import.meta.dirname,
    },
  },
  plugins: {
    "@stylistic": stylistic,
  },
  ignores: ["build/*"], // highlight-line
  rules: {
    // ...
  },
});
```

再添加一个以生产模式运行应用的 npm 脚本：

```json
{
  // ...
  "scripts": {
    "tsc": "tsc",
    "dev": "ts-node-dev index.ts",
    "lint": "eslint .",
    "start": "node build/index.js" // highlight-line
  },
  // ...
}
```

用 *npm start* 运行应用，可以验证生产构建同样正常工作：

![浏览器显示 localhost:3000/ping 返回的 pong](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/15a.png)

现在我们有了一条最基本可用的开发流水线。
借助编译器和 ESlint，代码质量可以得到保证。以此为基础，就可以开始开发一个日后能部署到生产环境的应用了。

<div class="tasks">

### 练习 9.8-9.9

#### 开始做练习之前

在这组练习中，你要为一个名为 **Patientor** 的现有项目开发后端。这是一个简单的病历应用，供医生处理诊断和患者的基本健康信息。

[前端](https://github.com/fullstack-hy2020/patientor)已经由外部专家做好了，你的任务是创建一个后端来支持现有代码。

#### 警告

VS code 经常跟不上代码的实际状态，代码明明改好了，它还在显示类型或代码风格方面的警告。如果遇到这种情况（我就经常遇到），把出问题的文件关掉再打开，或者直接重启编辑器。另外最好从命令行运行编译器和 ESlint，再次确认一切确实正常，命令如下：

```bash
npm run tsc
npm run lint
```

在命令行里运行得到的一定是「真实结果」。所以，永远别太相信编辑器！

#### 9.8: Patientor 后端，第 1 步

初始化一个能配合前端工作的新后端项目。按教材中建议的配置来设置 ESlint 和 tsconfig。定义一个接口地址，响应发往路由 */api/ping* 的 HTTP GET 请求。

项目应该能通过 npm 脚本运行，包括开发模式，以及运行编译后代码的生产模式。

#### 9.9: Patientor 后端，第 2 步

Fork 并克隆项目 [patientor](https://github.com/fullstack-hy2020/patientor)。按照 README 文件的说明启动项目。

即使没有可用的后端，前端也应该能正常使用。

确保后端响应了*前端*启动时发出的 ping 请求。打开开发者工具确认它能正常工作：

![开发者工具显示 ping 请求失败](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/16a.png)

你也可以看看 *console* 标签页。如果有什么失败了，课程的[第 3 部分](https://fullstackopen.com/en/part3)介绍了解决办法。

</div>

### 实现功能

终于可以开始写代码了。

我们从基础开始。Ilari 希望能记录自己飞行旅程中的经历。

他希望能保存<i>日记条目</i>，每条包含：

- 条目的日期
- 天气状况（sunny、windy、cloudy、rainy 或 stormy）
- 能见度（great、good、ok 或 poor）
- 描述这次经历的自由文本

我们拿到了一些示例数据，以它为基础来开发。
数据以 JSON 格式保存，可以在[这里](https://github.com/fullstack-hy2020/misc/blob/master/diaryentries.json)找到。

数据如下所示：

```json
[
  {
    "id": 1,
    "date": "2017-01-01",
    "weather": "rainy",
    "visibility": "poor",
    "comment": "Pretty scary flight, I'm glad I'm alive"
  },
  {
    "id": 2,
    "date": "2017-04-01",
    "weather": "sunny",
    "visibility": "good",
    "comment": "Everything went better than expected, I'm learning much"
  },
  // ...
]
```

先创建一个返回所有飞行日记条目的接口地址。

首先要决定源代码的组织方式。最好把所有源代码放在 *src* 目录下，这样源代码就不会和配置文件混在一起。
我们把 *index.ts* 移进去，并相应修改 npm 脚本。

所有[路由器](https://fullstackopen.com/en/part4/structure_of_backend_application_introduction_to_testing)，以及负责处理某一组特定资源（例如 *diaries*）的模块，都放在 *src/routes* 目录下。
这和[第 4 部分](https://fullstackopen.com/en/part4)的做法稍有不同，那时我们用的是 *src/controllers* 目录。

处理所有日记接口地址的路由器位于 *src/routes/diaries.ts*，内容如下：

```js
import express from 'express';

const router = express.Router();

router.get('/', (_req, res) => {
  res.send('Fetching all diaries!');
});

router.post('/', (_req, res) => {
  res.send('Saving a diary!');
});

export default router;
```

在 *index.ts* 中，把所有发往前缀 */api/diaries* 的请求交给这个路由器：

```js
import express from 'express';
import diaryRouter from './routes/diaries'; // highlight-line
const app = express();
app.use(express.json());

const PORT = 3000;

app.get('/ping', (_req, res) => {
  console.log('someone pinged here');
  res.send('pong');
});

app.use('/api/diaries', diaryRouter); // highlight-line

app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});
```

现在向 <http://localhost:3000/api/diaries> 发一个 HTTP GET 请求，应该能看到消息 <i>Fetching all diaries!</i>

接下来要让应用提供初始数据（见[这里](https://github.com/fullstack-hy2020/misc/blob/master/diaryentries.json)）。我们把数据下载下来，保存到 *data/entries.json*。

实际操作数据的代码不会写在路由器里，而是创建一个<i>service</i>（服务）来处理数据。把「业务逻辑」从路由器代码中分离到单独的模块里是很常见的做法，这类模块通常叫作<i>服务</i>。服务这个名称源自[领域驱动设计](https://en.wikipedia.org/wiki/Domain-driven_design)（Domain-driven design），并因 [Spring](https://spring.io/) 框架而流行起来。

创建 *src/services* 目录，把 *diaryService.ts* 文件放进去。
这个文件包含两个函数，分别用于获取和保存日记条目：

```js
import diaryData from '../../data/entries.json';

const getEntries = () => {
  return diaryData;
};

const addDiary = () => {
  return null;
};

export default {
  getEntries,
  addDiary
};
```

但是有点不对劲：

![vscode 提示找不到模块，建议考虑使用 resolveJsonModule](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/17x.png)

提示说我们可能需要 *resolveJsonModule*。把它加到 tsconfig 里：

```json
{
  "compilerOptions": {
    "target": "ES6",
    "outDir": "./build/",
    "module": "commonjs",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,
    "esModuleInterop": true,
    "resolveJsonModule": true // highlight-line
  }
}
```

问题就解决了。

> **注意**：出于某种原因，VSCode 有时会抱怨在服务里找不到文件 *../../data/entries.json*，尽管文件明明存在。这是编辑器的 bug，重启编辑器就会消失。

前面我们看到，编译器可以根据赋给变量的值推断变量的类型。
同样，编译器也能解读由对象和数组组成的大型数据集。
因此，如果我们对手头的 JSON 数据做了可疑的操作，编译器会发出警告。例如，我们在处理一个由某种类型的对象组成的数组，如果试图添加一个缺少其他对象所具有的某些字段的对象，或者类型冲突的对象（比如本该是字符串的地方放了数字），编译器就能给出警告。

虽然编译器很擅长防止我们做出不希望的事情，但自己为数据定义类型更安全。

现在我们有了一个基本可用的 TypeScript Express 应用，但代码里几乎没有真正的<i>类型标注</i>。既然知道 *weather* 和 *visibility* 字段应该接受什么样的数据，就没有理由不在代码里写出它们的类型。

我们创建一个存放类型的文件 *types.ts*，在里面定义本项目的所有类型。

首先，用允许取值的字符串组成的[联合类型](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#union-types)（union type）来定义 *Weather* 和 *Visibility*：

```js
export type Weather = 'sunny' | 'rainy' | 'cloudy' | 'windy' | 'stormy';

export type Visibility = 'great' | 'good' | 'ok' | 'poor';
```

接着可以创建 DiaryEntry 类型，它是一个[接口](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#interfaces)（interface）：

```js
export interface DiaryEntry {
  id: number;
  date: string;
  weather: Weather;
  visibility: Visibility;
  comment: string;
}
```

现在可以尝试给导入的 JSON 标注类型：

```js
import diaryData from '../../data/entries.json';

import { DiaryEntry } from '../types'; // highlight-line

const diaries: DiaryEntry[] = diaryData; // highlight-line

const getEntries = (): DiaryEntry[] => { // highlight-line
  return diaries; // highlight-line
};

const addDiary = () => {
  return null;
};

export default {
  getEntries,
  addDiary
};
```

但 JSON 里的值已经声明好了，给这个数据集指定类型会报错：

![vscode 显示 string 不能赋给 weather 的错误](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/19b.png)

错误信息的末尾揭示了问题所在：*weather* 字段不兼容。在 *DiaryEntry* 中我们指定它的类型是 *Weather*，而 TypeScript 编译器推断出的类型是 *string*。

可以用[类型断言](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#type-assertions)（type assertion）解决这个问题。前面已经[提到过](https://fullstackopen.com/en/part9/first_steps_with_type_script#type-assertion)，只有确定自己知道在做什么时，才应该使用类型断言！

用关键字 *as* 把变量 *diaryData* 的类型断言为 *DiaryEntry*，一切应该就能正常工作了：

```js
import diaryData from '../../data/entries.json'

import { Weather, Visibility, DiaryEntry } from '../types'

const diaries: DiaryEntry[] = diaryData as DiaryEntry[]; // highlight-line

const getEntries = (): DiaryEntry[] => {
  return diaries;
}

const addDiary = () => {
  return null;
}

export default {
  getEntries,
  addDiary
};
```

除非别无他法，否则绝不应该使用类型断言，因为总有可能给对象断言了不合适的类型，引发讨厌的运行时错误。
使用 *as* 时，编译器相信你知道自己在做什么；但这样做就没有发挥 TypeScript 的全部能力，而是依靠程序员来保证代码安全。

在我们的例子里，可以改变数据的导出方式，直接在数据文件中给它标注类型。
JSON 文件里没法写类型标注，所以应该把它转换成 ts 文件 *entries.ts*，导出带类型的数据，如下：

```js
import { DiaryEntry } from "../src/types"; // highlight-line

const diaryEntries: DiaryEntry[] = [ // highlight-line
  {
      "id": 1,
      "date": "2017-01-01",
      "weather": "rainy",
      "visibility": "poor",
      "comment": "Pretty scary flight, I'm glad I'm alive"
  },
  // ...
];

export default diaryEntries; // highlight-line
```

现在导入这个数组时，编译器能正确解读它：

```js
import diaries from '../../data/entries'; // highlight-line

import { DiaryEntry } from '../types';

const getEntries = (): DiaryEntry[] => {
  return diaries;
}

const addDiary = () => {
  return null;
}

export default {
  getEntries,
  addDiary
};
```

注意，如果希望允许保存缺少某个字段（例如 *comment*）的条目，可以在类型声明里加上 *?*，把该字段设为[可选](https://www.typescriptlang.org/docs/handbook/2/objects.html#optional-properties)：

```js
export interface DiaryEntry {
  id: number;
  date: string;
  weather: Weather;
  visibility: Visibility;
  comment?: string; // highlight-line
}
```

### Node 和 JSON 模块

使用 tsconfig 的 [resolveJsonModule](https://www.typescriptlang.org/tsconfig/#resolveJsonModule) 选项时，要留意一个可能出现的问题：

```json
{
  "compilerOptions": {
    // ...
    "resolveJsonModule": true // highlight-line
  }
}
```

根据 node 关于[文件模块](https://nodejs.org/api/modules.html#modules_file_modules)的文档，node 会按以下扩展名顺序尝试解析模块：

```shell
 ["js", "json", "node"]
```

除此之外，*ts-node* 和 *ts-node-dev* 默认还会把可用的 node 模块扩展名列表扩充为：

```shell
 ["js", "json", "node", "ts", "tsx"]
```

> **注意**：*.js*、*.json* 和 *.node* 文件在 TypeScript 中能否作为模块，取决于环境配置，包括 *allowJs*、*resolveJsonModule* 等 *tsconfig* 选项。

假设有一个扁平的目录结构，包含这些文件：

```shell
  ├── myModule.json
  └── myModule.ts
```

在 TypeScript 中，把 *resolveJsonModule* 选项设为 true 后，文件 *myModule.json* 就成了一个有效的 node 模块。现在设想我们想使用文件 *myModule.ts*：

```js
import myModule from "./myModule";
```

仔细看一下 node 模块扩展名的顺序：

```shell
 ["js", "json", "node", "ts", "tsx"]
```

可以发现 *.json* 扩展名的优先级高于 *.ts*，所以导入的会是 *myModule.json*，而不是 *myModule.ts*。

为了避免这种耗费时间的 bug，建议在同一个扁平目录中，让每个具有有效 node 模块扩展名的文件使用独一无二的文件名。

### 工具类型

有时我们需要某个类型的特定变体。
例如，有一个页面要列出一些数据，其中一部分敏感，一部分不敏感。
我们希望确保敏感数据不会被使用或显示。为此可以从类型中*挑选*出允许使用的字段。
这可以用工具类型（utility type）[Pick](https://www.typescriptlang.org/docs/handbook/utility-types.html#picktype-keys) 来实现。

在我们的项目里，要考虑到 Ilari 可能想列出所有日记条目，但*不包含* comment 字段：在一次非常吓人的飞行中，他可能写下一些不太想给别人看的内容。

工具类型 [Pick](https://www.typescriptlang.org/docs/handbook/utility-types.html#picktype-keys) 让我们可以选择现有类型中要使用的字段。
Pick 既可以用来构造一个全新的类型，也可以用来告诉函数它在运行时应该返回什么。
工具类型是一种特殊的类型，但用起来和普通类型一样。

在我们的例子里，要为公开显示创建一个「删减版」的 *DiaryEntry*，可以在函数声明中使用 *Pick*：

```js
const getNonSensitiveEntries =
  (): Pick<DiaryEntry, 'id' | 'date' | 'weather' | 'visibility'>[] => {
    // ...
  }
```

这样编译器就要求函数返回一个数组，元素是修改后的 *DiaryEntry* 类型，只包含选中的四个字段。

这里我们只想排除一个字段，所以用工具类型 [Omit](https://www.typescriptlang.org/docs/handbook/utility-types.html#omittype-keys) 更好，它用来声明要排除哪些字段：

```js
const getNonSensitiveEntries = (): Omit<DiaryEntry, 'comment'>[] => {
  // ...
}
```

为了提高可读性，绝对应该在 *types.ts* 文件中定义一个[类型别名](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#type-aliases)（type alias） *NonSensitiveDiaryEntry*：

```js
export type NonSensitiveDiaryEntry = Omit<DiaryEntry, 'comment'>;
```

现在代码清晰多了，也更能说明意图：

```js
import diaries from '../../data/entries';
import { NonSensitiveDiaryEntry, DiaryEntry } from '../types'; // highlight-line

const getEntries = (): DiaryEntry[] => {
  return diaries;
};

const getNonSensitiveEntries = (): NonSensitiveDiaryEntry[] => { // highlight-line
  return diaries;
};

const addDiary = () => {
  return null;
};

export default {
  getEntries,
  addDiary,
  getNonSensitiveEntries // highlight-line
};
```

应用里有一点值得担心。在 *getNonSensitiveEntries* 中，我们返回的是完整的日记条目，尽管标注了类型，<i>却没有任何报错</i>！

这是因为 [TypeScript 只检查](http://www.typescriptlang.org/docs/handbook/type-compatibility.html)是否包含了所有必需字段，并不禁止多余的字段。也就是说，返回 *DiaryEntry[]* 类型的对象*不会被禁止*；但如果试图访问 *comment* 字段却做不到，因为这个字段虽然存在，TypeScript 并不知道它。

不幸的是，如果你不清楚自己在做什么，这可能导致不希望出现的行为：在 TypeScript 看来情况完全合法，但你很可能放过了一种本不想要的用法。
如果现在把 *getNonSensitiveEntries* 函数返回的所有日记条目发给前端，我们就会<i>把不该给的字段泄露给发请求的浏览器</i>，尽管类型看上去说的是另一回事！

TypeScript 只改变类型，不会修改实际数据，所以我们要自己去掉这些字段：

```js
import diaries from '../../data/entries.ts'

import { NonSensitiveDiaryEntry, DiaryEntry } from '../types'

const getEntries = () : DiaryEntry[] => {
  return diaries
}

// highlight-start
const getNonSensitiveEntries = (): NonSensitiveDiaryEntry[] => {
  return diaries.map(({ id, date, weather, visibility }) => ({
    id,
    date,
    weather,
    visibility,
  }));
};
// highlight-end

const addDiary = () => {
  return null;
}

export default {
  getEntries,
  getNonSensitiveEntries,
  addDiary
}
```

如果现在试图用基本的 *DiaryEntry* 类型返回这些数据，也就是像下面这样给函数标注类型：

```js
const getNonSensitiveEntries = (): DiaryEntry[] => {
```

会得到如下错误：

![vs code 错误：comment 在此处声明](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/22b.png)

同样，错误信息的最后一行最有帮助。我们把这个不该做的修改撤销掉。

注意，如果把 comment 字段设为可选（用 *?* 运算符），一切就能正常工作。

工具类型里有很多好用的工具，花些时间研究[文档](https://www.typescriptlang.org/docs/handbook/utility-types.html)绝对值得。

最后，可以完成返回所有日记条目的路由：

```js
import express from 'express';
import diaryService from '../services/diaryService';  // highlight-line

const router = express.Router();

router.get('/', (_req, res) => {
  res.send(diaryService.getNonSensitiveEntries()); // highlight-line
});

router.post('/', (_req, res) => {
  res.send('Saving a diary!');
});

export default router;
```

响应和我们预期的一样：

![浏览器访问 api/diaries 显示三个 json 对象](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/26.png)

### 为请求和响应标注类型

到目前为止，我们还没有讨论过路由处理函数参数的类型。

比如把鼠标悬停在参数 _res_ 上，会看到它是如下类型：

```js
Response<any, Record<string, any>, number>
```

看起来有点奇怪。_Response_ 类型是一个[泛型类型](https://www.typescriptlang.org/docs/handbook/2/generics.html#generic-types)（generic type），有三个<i>类型参数</i>。打开类型定义（在 VS code 中右键选择 <i>Go to Type Definition</i>），可以看到：

```js
export interface Response<
    ResBody = any,
    LocalsObj extends Record<string, any> = Record<string, any>,
    StatusCode extends number = number,
> extends http.ServerResponse, Express.Response {
```

第一个类型参数对我们最有意思，它对应<i>响应体</i>，默认值是 _any_。正因如此，TypeScript 编译器接受任何类型的响应，没法帮我们把响应写对。

我们可以、而且大概也应该把合适的类型作为类型变量传进去。在这里它是日记条目的数组：

```js
import { Response } from 'express'
import { NonSensitiveDiaryEntry } from "../types";
// ...

router.get('/', (_req, res: Response<NonSensitiveDiaryEntry[]>) => {
  res.send(diaryService.getNonSensitiveEntries());
});

// ...
```

现在如果用错误类型的数据来响应，代码就编译不过：

![vscode 错误：不安全地赋了 any 类型的值](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/ts1.png)

类似地，request 参数的类型是 _Request_，它同样是泛型类型。我们稍后会仔细研究。

<div class="tasks">

### 练习 9.10-9.11

和 Ilari 的飞行服务类似，我们的应用不使用真正的数据库，而是使用 [diagnoses.ts](https://github.com/fullstack-hy2020/misc/blob/master/diagnoses.ts) 和 [patients.ts](https://github.com/fullstack-hy2020/misc/blob/master/patients.ts) 文件里的硬编码数据。下载这两个文件，放到项目里名为 *data* 的目录中。所有数据修改都可以在运行时内存中完成，所以在这一部分*不需要写入文件*。

#### 9.10: Patientor 后端，第 3 步

创建类型 *Diagnosis*，用它创建接口地址 */api/diagnoses*，通过 HTTP GET 获取所有诊断。

用含义清楚的目录名和文件名，合理组织代码结构。

**注意** *diagnoses* 中可能有、也可能没有 *latin* 字段。类型定义里可能需要用到[可选属性](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#optional-properties)。

#### 9.11: Patientor 后端，第 4 步

创建数据类型 *Patient*，并实现 GET 接口地址 */api/patients*，向前端返回所有患者，但不包含字段 *ssn*。使用[工具类型](https://www.typescriptlang.org/docs/handbook/utility-types.html)，确保只选取并返回需要的字段。

在本练习中，可以假设字段 *gender* 的类型是 *string*。

用浏览器试一下这个接口地址，确认响应里不包含 *ssn*：

![浏览器访问 api/patients，患者 json 中没有 ssn](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/22g.png)

创建好接口地址后，确认*前端*显示出患者列表：

![浏览器显示患者列表](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/22h.png)

</div>

### 防止意外返回 undefined

我们扩展后端，支持向路由 *api/diaries/:id* 发 HTTP GET 请求来获取某一个条目。

DiaryService 需要增加一个 *findById* 函数：

```js
// ...

// highlight-start
const findById = (id: number): DiaryEntry => {
  const entry = diaries.find(d => d.id === id);
  return entry;
};
// highlight-end

export default {
  getEntries,
  getNonSensitiveEntries,
  addDiary,
  findById // highlight-line
}
```

但是又冒出一个新问题：

![vscode 错误：不能把 undefined 赋给 DiaryEntry](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/23e.png)

问题在于，没法保证一定能找到指定 id 的条目。
好在编译阶段就让我们意识到了这个潜在问题。没有 TypeScript 的话，不会有人提醒我们，最坏的情况下，我们可能返回一个 *undefined* 对象，而没有告知用户找不到指定的条目。

遇到这种情况，首先要决定找不到对象时*返回值*应该是什么，以及这种情况该怎么处理。
数组的 *find* 方法在找不到对象时返回 *undefined*，这样没问题。
像下面这样标注返回值类型，就能解决问题：

```js
const findById = (id: number): DiaryEntry | undefined => { // highlight-line
  const entry = diaries.find(d => d.id === id);
  return entry;
}
```

路由处理函数如下：

```js
import express from 'express';
import diaryService from '../services/diaryService'

router.get('/:id', (req, res) => {
  const diary = diaryService.findById(Number(req.params.id));

  if (diary) {
    res.send(diary);
  } else {
    res.sendStatus(404);
  }
});

// ...

export default router;
```

### 添加新日记

我们来构建添加新飞行日记条目的 HTTP POST 接口地址。
新条目应该和现有数据具有相同的类型。

处理响应的代码如下：

```js
router.post('/', (req, res) => {
  const { date, weather, visibility, comment } = req.body;
  const addedEntry = diaryService.addDiary(
    date,
    weather,
    visibility,
    comment,
  );
  res.json(addedEntry);
});
```

*diaryService* 中对应的方法是这样的：

```js
import {
  NonSensitiveDiaryEntry,
  DiaryEntry,
  Visibility, // highlight-line
  Weather // highlight-line
} from '../types';

const addDiary = (
    date: string, weather: Weather, visibility: Visibility, comment: string
  ): DiaryEntry => {

  const newDiaryEntry = {
    id: Math.max(...diaries.map(d => d.id)) + 1,
    date,
    weather,
    visibility,
    comment,
  };

  diaries.push(newDiaryEntry);
  return newDiaryEntry;
};
```

可以看到，所有字段都作为单独的参数传入后，*addDiary* 函数变得很难读。把数据作为一个对象传给函数可能更好：

```js
router.post('/', (req, res) => {
  const { date, weather, visibility, comment } = req.body;
  const addedEntry = diaryService.addDiary({ // highlight-line
    date,
    weather,
    visibility,
    comment,
  }); // highlight-line
  res.json(addedEntry);
})
```

但是等等，这个对象是什么类型？它不完全是 *DiaryEntry*，因为还缺少 *id* 字段。为尚未保存的条目创建一个新类型 *NewDiaryEntry* 会很有用。我们在 *types.ts* 中基于现有的 *DiaryEntry* 类型和工具类型 [Omit](https://www.typescriptlang.org/docs/handbook/utility-types.html#omittype-keys) 来创建它：

```js
export type NewDiaryEntry = Omit<DiaryEntry, 'id'>;
```

现在可以在 DiaryService 中使用这个新类型，并在创建要保存的条目时解构新条目对象：

```js
import { NewDiaryEntry, NonSensitiveDiaryEntry, DiaryEntry } from '../types'; // highlight-line

// ...

const addDiary = ( entry: NewDiaryEntry ): DiaryEntry => {  // highlight-line
  const newDiaryEntry = {
    id: Math.max(...diaries.map(d => d.id)) + 1,
    ...entry // highlight-line
  };

  diaries.push(newDiaryEntry);
  return newDiaryEntry;
};
```

现在代码清爽多了！

代码里还有一处报警：

![vscode 错误：不安全地赋了 any 类型的值](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/43.png)

原因是 ESlint 规则 [@typescript-eslint/no-unsafe-assignment](https://github.com/typescript-eslint/typescript-eslint/blob/master/packages/eslint-plugin/docs/rules/no-unsafe-assignment.md) 阻止我们把请求体的字段赋给变量。

暂时先在整个文件中忽略这条 ESlint 规则，在文件第一行加上：

``` js
/* eslint-disable @typescript-eslint/no-unsafe-assignment */
```

要解析传入的数据，必须配置好 *json* 中间件：

``` js
import express from 'express';
import diaryRouter from './routes/diaries';
const app = express();
app.use(express.json()); // highlight-line

const PORT = 3000;

app.use('/api/diaries', diaryRouter);

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
```

现在应用可以接收类型正确的新日记条目的 HTTP POST 请求了！

### 校验请求

接收外部数据时，可能出错的地方非常多。
应用很少完全独立运行，我们不得不接受这样的现实：来自系统外部的数据不能完全信任。
从外部来源接收数据时，它不可能在到达时就已经带有类型。我们必须决定如何处理由此带来的不确定性。

刚才禁用的 ESlint 规则其实是在提示我们，下面这个赋值有风险：

```js
const newDiaryEntry = diaryService.addDiary({
  date,
  weather,
  visibility,
  comment,
});
```

我们希望能确保 POST 请求中的对象类型正确。现在定义一个函数 *toNewDiaryEntry*，它接收请求体作为参数，返回一个类型正确的 *NewDiaryEntry* 对象。这个函数定义在 *utils.ts* 文件中。

路由定义这样使用这个函数：

```js
import toNewDiaryEntry from '../utils'; // highlight-line

// ...

router.post('/', (req, res) => {
  try {
    const newDiaryEntry = toNewDiaryEntry(req.body); // highlight-line

    const addedEntry = diaryService.addDiary(newDiaryEntry); // highlight-line
    res.json(addedEntry);
  } catch (error: unknown) {
    let errorMessage = 'Something went wrong.';
    if (error instanceof Error) {
      errorMessage += ' Error: ' + error.message;
    }
    res.status(400).send(errorMessage);
  }
})
```

现在也可以删掉第一行忽略 ESlint 规则 *no-unsafe-assignment* 的代码了。

既然现在要编写安全的代码，确保从请求中拿到的正是我们想要的数据，就应该着手解析并校验每个期望收到的字段。

函数 *toNewDiaryEntry* 的骨架如下：

```js
import { NewDiaryEntry } from './types';

const toNewDiaryEntry = (object): NewDiaryEntry => {
  const newEntry: NewDiaryEntry = {
    // ...
  };

  return newEntry;
};

export default toNewDiaryEntry;
```

这个函数应该解析每个字段，确保返回值的类型正是 *NewDiaryEntry*。也就是说，要逐个检查每个字段。

又遇到了类型问题：参数 *object* 是什么类型？由于 *object* 是请求体，Express 把它标为 *any*。这个函数的思路是把类型未知的字段映射成类型正确的字段，并检查它们是否按预期定义，所以这可能是我们<i>愿意允许 **any** 类型</i>的少见情况。

但如果把 *object* 标为 *any*，ESlint 会抱怨：

![vscode 的 eslint 提示 object 应该标注为非 any 类型，并且它定义了但从未使用](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/61new.png)

可以忽略这条 ESlint 规则，但更好的办法是采纳编辑器在 *Quick Fix* 中给出的建议之一，把参数类型设为 *unknown*：

```js
import { NewDiaryEntry } from './types';

const toNewDiaryEntry = (object: unknown): NewDiaryEntry => { // highlight-line
  const newEntry: NewDiaryEntry = {
    // ...
  }

  return newEntry;
}

export default toNewDiaryEntry;
```

对于我们这种校验输入的场景，[unknown](https://www.typescriptlang.org/docs/handbook/2/functions.html#unknown) 是理想的类型，因为不需要预先让类型匹配*任意*类型，而是先验证类型，再确认它就是期望的类型。
使用 *unknown* 之后，也不用担心 *@typescript-eslint/no-explicit-any* 这条 ESlint 规则，因为我们没有使用 *any*。不过在某些情况下可能还是需要用 *any*：当我们还不确定类型，又需要访问 *any* 类型对象的属性，以便校验或检查属性值本身的类型时。

> #### 编辑的旁注
>
> <i>如果你和我一样，讨厌代码因为类型没写完而长时间处于无法运行的状态，可以先把函数「伪造」出来：</i>
>
>
>```js
>const toNewDiaryEntry = (object: unknown): NewDiaryEntry => {
>
>  console.log(object); // now object is no longer unused
>  const newEntry: NewDiaryEntry = {
>    weather: 'cloudy', // fake the return value
>    visibility: 'great',
>    date: '2022-1-1',
>    comment: 'fake news'
>  };
>
>  return newEntry;
>};
>```
>
> <i>这样在真正的数据和类型准备好之前，我先返回一个类型肯定正确的东西。代码始终处于可运行状态，我的血压也保持在正常水平。</i>

### 类型守卫

我们开始为参数 *object: unknown* 的每个字段编写解析函数。

要校验 *comment* 字段，需要检查它是否存在，并确保它是 *string* 类型。

函数大致是这样的：

```js
const parseComment = (comment: unknown): string => {
  if (!comment || !isString(comment)) {
    throw new Error('Incorrect or missing comment');
  }

  return comment;
};
```

这个函数接收一个 *unknown* 类型的参数，如果它存在且类型正确，就以 *string* 类型返回它。

校验字符串的函数如下：

```js
const isString = (text: unknown): text is string => {
  return typeof text === 'string' || text instanceof String;
};
```

这个函数就是所谓的[类型守卫](https://www.typescriptlang.org/docs/handbook/2/narrowing.html#using-type-predicates)（type guard）：它返回一个布尔值，*并且*返回类型是一个<i>类型谓词</i>（type predicate）。在这里，类型谓词是：

```js
text is string
```

类型谓词的一般形式是 *parameterName is Type*，其中 *parameterName* 是函数参数名，*Type* 是目标类型。

如果类型守卫函数返回 true，TypeScript 编译器就知道被检测的变量具有类型谓词中定义的类型。

调用类型守卫之前，变量 *comment* 的实际类型是未知的：

![vscode 悬停在 isString(comment) 上显示类型为 unknown](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/28e-21.png)

但调用之后，如果代码没有抛出异常、继续往下执行（也就是类型守卫返回了 true），编译器就知道 *comment* 是 *string* 类型：

![vscode 悬停在 return comment 上显示类型为 string](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/29e-21.png)

使用返回类型谓词的类型守卫，是做[类型收窄](https://www.typescriptlang.org/docs/handbook/2/narrowing.html)（type narrowing）的一种方式，也就是给变量一个更严格或更精确的类型。很快会看到，还有其他几种[类型守卫](https://www.typescriptlang.org/docs/handbook/2/narrowing.html)可用。

> #### 旁注：检测某个值是不是字符串
>
> <i>为什么字符串类型守卫里有两个条件？</i>
>
>```js
>const isString = (text: unknown): text is string => {
>  return typeof text === 'string' || text instanceof String; // highlight-line
>}
>```
>
> <i>像下面这样写不就够了吗？</i>
>
>```js
>const isString = (text: unknown): text is string => {
>  return typeof text === 'string';
>}
>```
>
> <i>对所有实际用途来说，简单的写法很可能已经足够。不过如果想万无一失，两个条件都需要。JavaScript 中有两种创建字符串的方式，一种是作为原始值，另一种是作为对象，它们在 **typeof** 和 **instanceof** 运算符下的表现略有不同：</i>
>
>```js
>const a = "I'm a string primitive";
>const b = new String("I'm a String Object");
>typeof a; --> returns 'string'
>typeof b; --> returns 'object'
>a instanceof String; --> returns false
>b instanceof String; --> returns true
>```
>
> <i>不过，不太可能有人用构造函数来创建字符串。简单版本的类型守卫多半完全够用。</i>

接下来考虑 *date* 字段。
解析和校验日期与处理 comment 的做法很相似。
TypeScript 并不认识日期类型，所以要把它当作 *string*。
但仍然应该用 JavaScript 层面的校验来检查日期格式是否可接受。

我们添加下面这些函数：

```js
const isDate = (date: string): boolean => {
  return Boolean(Date.parse(date));
};

const parseDate = (date: unknown): string => {
  if (!date || !isString(date) || !isDate(date)) {
      throw new Error('Incorrect or missing date: ' + date);
  }
  return date;
};
```

这段代码没什么特别的。唯一要说的是，这里不能用基于类型谓词的类型守卫，因为日期在这里只被看作 *string*。注意，尽管 *parseDate* 函数接收的 *date* 变量是 *unknown* 类型，经过 *isString* 检查之后，它的类型就变成了 *string*，所以能毫无问题地把它传给要求字符串参数的 *isDate* 函数。

终于可以处理最后两个类型了：*Weather* 和 *Visibility*。

我们希望校验和解析像下面这样工作：

```js
const parseWeather = (weather: unknown): Weather => {
  if (!weather || !isString(weather) || !isWeather(weather)) {
      throw new Error('Incorrect or missing weather: ' + weather);
  }
  return weather;
};
```

问题是：怎样校验字符串是某种特定形式？
一种可能的类型守卫写法是：

```js
const isWeather = (str: string): str is Weather => {
  return ['sunny', 'rainy', 'cloudy', 'stormy'].includes(str);
};
```

这样完全能用，但问题是，如果类型定义改了，Weather 的可能取值列表未必会跟着同步。
这当然不好，我们希望所有可能的天气类型只有一个来源。

### 枚举

在我们的例子里，更好的办法是改进 *Weather* 类型本身。不用类型别名，而用 TypeScript 的[枚举](https://www.typescriptlang.org/docs/handbook/enums.html)（enum），它让我们不仅能在编译阶段、还能在运行时的代码中使用实际的值。

把 *Weather* 类型重新定义如下：

```js
export enum Weather {
  Sunny = 'sunny',
  Rainy = 'rainy',
  Cloudy = 'cloudy',
  Stormy = 'stormy',
  Windy = 'windy',
}
```

现在可以检查一个字符串是否为可接受的值之一，类型守卫可以这样写：

```js
const isWeather = (param: string): param is Weather => {
  return Object.values(Weather).map(v => v.toString()).includes(param);
};
```

注意，比较时需要用枚举值的字符串表示，所以要做一次映射。

做了这些改动之后出现了一个问题：*data/entries.ts* 文件里的数据不再符合我们的类型了：

![vscode 错误：rainy 不能赋给 Weather 类型](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/30.png)

这是因为不能想当然地认为一个字符串就是枚举值。

可以用 *toNewDiaryEntry* 函数把初始数据元素映射成 *DiaryEntry* 类型来解决：

```js
import { DiaryEntry } from "../src/types";
import toNewDiaryEntry from "../src/utils";

const data = [
  {
      "id": 1,
      "date": "2017-01-01",
      "weather": "rainy",
      "visibility": "poor",
      "comment": "Pretty scary flight, I'm glad I'm alive"
  },
  // ...
]

const diaryEntries: DiaryEntry [] = data.map(obj => {
  const object = toNewDiaryEntry(obj) as DiaryEntry;
  object.id = obj.id;
  return object;
});

export default diaryEntries;
```

注意，*toNewDiaryEntry* 返回的是 *NewDiaryEntry* 类型的对象，所以需要用 [as](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#type-assertions) 运算符把它断言为 *DiaryEntry*。

枚举通常用于一组预先确定、将来不会变化的值。一般用在更加固定不变的值上（例如星期几、月份、东南西北），但它很适合用来校验传入的值，所以我们不妨在这里用它。

*Visibility* 也要做同样的处理。枚举如下：

```js
export enum Visibility {
  Great = 'great',
  Good = 'good',
  Ok = 'ok',
  Poor = 'poor',
}
```

类型守卫和解析函数如下：

```js
const isVisibility = (param: string): param is Visibility => {
  return Object.values(Visibility).map(v => v.toString()).includes(param);
};

const parseVisibility = (visibility: unknown): Visibility => {
  if (!visibility || !isString(visibility) || !isVisibility(visibility)) {
      throw new Error('Incorrect or missing visibility: ' + visibility);
  }
  return visibility;
};
```

最后可以完成负责校验和解析 POST 请求体字段的 *toNewDiaryEntry* 函数了。不过还有一件事要处理。如果像下面这样访问参数 *object* 的字段：

```js
const toNewDiaryEntry = (object: unknown): NewDiaryEntry => {
  const newEntry: NewDiaryEntry = {
    comment: parseComment(object.comment),
    date: parseDate(object.date),
    weather: parseWeather(object.weather),
    visibility: parseVisibility(object.visibility)
  };

  return newEntry;
};
```

会发现代码编译不过。这是因为 [unknown](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-3-0.html#new-unknown-top-type) 类型不允许任何操作，所以无法访问字段。

这个问题同样可以用类型收窄解决。现在有两个类型守卫：第一个检查参数对象存在，且类型是 *object*；之后第二个类型守卫用 [in](https://www.typescriptlang.org/docs/handbook/2/narrowing.html#the-in-operator-narrowing) 运算符确保对象拥有所有需要的字段：

```js
const toNewDiaryEntry = (object: unknown): NewDiaryEntry => {
  if ( !object || typeof object !== 'object' ) {
    throw new Error('Incorrect or missing data');
  }

  if ('comment' in object && 'date' in object && 'weather' in object && 'visibility' in object)  {
    const newEntry: NewDiaryEntry = {
      weather: parseWeather(object.weather),
      visibility: parseVisibility(object.visibility),
      date: parseDate(object.date),
      comment: parseComment(object.comment)
    };

    return newEntry;
  }

  throw new Error('Incorrect data: some fields are missing');
};
```

如果守卫的结果不是 true，就抛出异常。

使用 *in* 运算符实际上保证了对象中确实存在这些字段。因此解析函数里的存在性检查就不再需要了：

```js
const parseVisibility = (visibility: unknown): Visibility => {
  // check !visibility removed:
  if (!isString(visibility) || !isVisibility(visibility)) {
      throw new Error('Incorrect visibility: ' + visibility);
  }
  return visibility;
};
```

如果某个字段（例如 *comment*）是可选的，类型收窄就要考虑到这一点，也就不能像这里这样使用 [in](https://www.typescriptlang.org/docs/handbook/2/narrowing.html#the-in-operator-narrowing) 运算符，因为 *in* 检测要求字段必须存在。

现在如果试图用无效或缺失的字段创建新日记条目，会得到恰当的错误信息：

![postman 显示 400 bad request，提示 visibility 不正确或缺失，太棒了](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/62new.png)

应用的源代码可以在 [GitHub](https://github.com/fullstack-hy2020/flight-diary/tree/part1) 上找到。

<div class="tasks">

### 练习 9.12-9.13

#### 9.12: Patientor 后端，第 5 步

创建 POST 接口地址 */api/patients* 用于添加患者。确保从前端也能添加患者。可以用 [uuid](https://github.com/uuidjs/uuid) 库创建 *string* 类型的唯一 id：

```js
import { v1 as uuid } from 'uuid'
const id = uuid()
```

#### 9.13: Patientor 后端，第 6 步

为 POST */api/patients* 请求设置安全的解析、校验和类型谓词。

重构 *gender* 字段，使用[枚举类型](http://www.typescriptlang.org/docs/handbook/enums.html)。

</div>

### 使用模式校验库

为请求体编写校验器可能是个沉重的负担。好在有几个<i>模式（schema）校验库</i>可以帮忙。现在来看看和 TypeScript 配合得很好的 [Zod](https://zod.dev/)。

开始吧：

```bash
npm install zod
```

原始类型字段的解析函数，例如

```js
const isString = (text: unknown): text is string => {
  return typeof text === 'string' || text instanceof String;
};

const parseComment = (comment: unknown): string => {
  if (!isString(comment)) {
    throw new Error('Incorrect comment');
  }

  return comment;
};
```

很容易替换成下面这样：

```js
const parseComment = (comment: unknown): string => {
  return z.string().parse(comment);  // highlight-line
};
```

首先用 Zod 的 [string](https://zod.dev/?id=strings) 方法定义所需的类型（用 Zod 的术语叫<i>模式</i>（schema））。然后用 [parse](https://zod.dev/?id=parse) 方法解析值（其类型为 _unknown_），它会以所需类型返回值，或者抛出异常。

其实我们不再需要辅助函数 _parseComment_ 了，直接使用 Zod 解析器即可：

```js
export const toNewDiaryEntry = (object: unknown): NewDiaryEntry => {
  if ( !object || typeof object !== 'object' ) {
    throw new Error('Incorrect or missing data');
  }

  if ('comment' in object && 'date' in object && 'weather' in object && 'visibility' in object)  {
    const newEntry: NewDiaryEntry = {
      weather: parseWeather(object.weather),
      visibility: parseVisibility(object.visibility),
      date: parseDate(object.date),
      comment: z.string().parse(object.comment) // highlight-line
    };

    return newEntry;
  }

  throw new Error('Incorrect data: some fields are missing');
};
```

Zod 有一批字符串专用的校验，例如校验字符串是否为有效的[日期](https://zod.dev/?id=dates)，于是日期字段的解析函数也可以去掉了：

```js
export const toNewDiaryEntry = (object: unknown): NewDiaryEntry => {
  if ( !object || typeof object !== 'object' ) {
    throw new Error('Incorrect or missing data');
  }

  if ('comment' in object && 'date' in object && 'weather' in object && 'visibility' in object)  {
    const newEntry: NewDiaryEntry = {
      weather: parseWeather(object.weather),
      visibility: parseVisibility(object.visibility), 
      date: z.string().date().parse(object.date), // highlight-line
      comment: z.string().optional().parse(object.comment) // highlight-line
    };

    return newEntry;
  }

  throw new Error('Incorrect data: some fields are missing');
};
```

我们还把 comment 字段设成了[可选](https://zod.dev/?id=optional)，因为它在 TypeScript 定义里是可选的。

Zod 也支持[枚举](https://zod.dev/?id=native-enums)，代码因此进一步简化：

```js
export const toNewDiaryEntry = (object: unknown): NewDiaryEntry => {
  if ( !object || typeof object !== 'object' ) {
    throw new Error('Incorrect or missing data');
  }

  if ('comment' in object && 'date' in object && 'weather' in object && 'visibility' in object)  {
    const newEntry: NewDiaryEntry = {
      weather: z.nativeEnum(Weather).parse(object.weather), // highlight-line
      visibility: z.nativeEnum(Visibility).parse(object.visibility), // highlight-line
      date: z.string().date().parse(object.date),
      comment: z.string().optional().parse(object.comment)
    };

    return newEntry;
  }

  throw new Error('Incorrect data: some fields are missing');
};
```

到目前为止，我们只用 Zod 解析单个字段的类型或模式，不过还可以更进一步，把整个<i>新日记条目</i>定义为一个 Zod [object](https://zod.dev/?id=objects) 模式：

```js
const newEntrySchema = z.object({
  weather: z.nativeEnum(Weather),
  visibility: z.nativeEnum(Visibility),
  date: z.string().date(),
  comment: z.string().optional()
});
```

现在只需调用定义好的模式的 _parse_：

```js
export const toNewDiaryEntry = (object: unknown): NewDiaryEntry => {
  return newEntrySchema.parse(object);
};
```

参考[文档](https://zod.dev/basics?id=handling-errors)，还可以改进错误处理：

```js
router.post('/', (req, res) => {
  try {
    const newDiaryEntry = toNewDiaryEntry(req.body);
    const addedEntry = diaryService.addDiary(newDiaryEntry);
    res.json(addedEntry);

  } catch (error: unknown) {
    // highlight-start
    if (error instanceof z.ZodError) {
      res.status(400).send({ error: error.issues });
    } else {
      res.status(400).send({ error: 'unknown error' });
    }
    // highlight-end
  }
});
```

出错时的响应看起来相当不错：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/ts-zod1.png)

我们的方案还可以再改进几步。目前类型定义是这样的：

```js
export interface DiaryEntry {
  id: number;
  date: string;
  weather: Weather;
  visibility: Visibility;
  comment?: string;
}

export type NewDiaryEntry = Omit<DiaryEntry, 'id'>;
```

也就是说，除了类型 _NewDiaryEntry_，还有定义新条目结构的 Zod 模式 _NewEntrySchema_。可以用这个模式来[推断](https://zod.dev/?id=type-inference)类型：

```js
import { z } from 'zod';
import { newEntrySchema } from './utils'

export interface DiaryEntry {
  id: number;
  date: string;
  weather: Weather;
  visibility: Visibility;
  comment?: string;
}

// infer the type from schema
export type NewDiaryEntry = z.infer<typeof newEntrySchema>; 
```

还可以再进一步，基于 _NewDiaryEntry_ 定义 _DiaryEntry_：

```js
export type NewDiaryEntry = z.infer<typeof newEntrySchema>;

export interface DiaryEntry extends NewDiaryEntry {
  id: number;
}
```

这样能消除类型定义和模式定义中的所有重复，但感觉有点本末倒置，所以我们决定用 TypeScript 显式定义 _DiaryEntry_ 类型。

遗憾的是反过来行不通：我们无法根据 TypeScript 类型定义来定义 Zod 模式，因此类型定义和模式定义中的重复很难避免。

源代码的当前状态见[这个](https://github.com/fullstack-hy2020/flight-diary/tree/part2) GitHub 仓库的 part2 分支。

### 在中间件中解析请求体

现在可以彻底去掉这个方法

```js
export const toNewDiaryEntry = (object: unknown): NewDiaryEntry => {
  return newEntrySchema.parse(object);
};
```

直接在路由处理函数里调用 Zod 解析器：

```js
import express, { Request, Response } from 'express';
import diaryService from '../services/diaryService';
import { NewEntrySchema } from '../utils';

router.post('/', (req, res) => { // highlight-line
  try {
    const newDiaryEntry = NewEntrySchema.parse(req.body); // highlight-line
    const addedEntry = diaryService.addDiary(newDiaryEntry);
    res.json(addedEntry);

  } catch (error: unknown) {
    if (error instanceof z.ZodError) {
      res.status(400).send({ error: error.issues });
    } else {
      res.status(400).send({ error: 'unknown error' });
    }
  }
});
```

除了在路由处理函数里显式调用请求体解析方法，输入校验也可以放在中间件函数里完成。

我们还给路由处理函数的参数加上了类型定义，在中间件函数 _newDiaryParser_ 中也会使用类型：

```js
const newDiaryParser = (req: Request, _res: Response, next: NextFunction) => { 
  try {
    NewEntrySchema.parse(req.body);
    next();
  } catch (error: unknown) {
    next(error);
  }
};
```

这个中间件只是用模式解析器处理请求体。如果解析抛出异常，异常会传给错误处理中间件。

这样，请求通过这个中间件之后，<i>就可以确定请求体是一个合格的新日记条目</i>。给 _Request_ 类型传一个类型参数，就能把这一事实告诉 TypeScript 编译器：

```js
router.post('/', newDiaryParser, (req: Request<unknown, unknown, NewDiaryEntry>, res: Response<DiaryEntry>) => { // highlight-line
  const addedEntry = diaryService.addDiary(req.body); // highlight-line
  res.json(addedEntry);
});
```

有了中间件，现在已知请求体的类型正确，可以直接把它作为参数传给 _diaryService.addDiary_ 函数。

_Request<unknown, unknown, NewDiaryEntry>_ 的语法看起来有点怪。_Request_ 是带有多个类型参数的[泛型类型](https://www.typescriptlang.org/docs/handbook/2/generics.html#generic-types)。第三个类型参数表示请求体；要给它赋值 _NewDiaryEntry_，就得给前两个参数也传<i>某个</i>值。目前用不到它们，所以定义为 _unknown_。

校验中可能出现的错误现在由错误处理中间件处理，所以需要定义一个能妥善处理 Zod 错误的中间件：

```js
const errorMiddleware = (error: unknown, _req: Request, res: Response, next: NextFunction) => { 
  if (error instanceof z.ZodError) {
    res.status(400).send({ error: error.issues });
  } else {
    next(error);
  }
};

router.post('/', newDiaryParser, (req: Request<unknown, unknown, NewDiaryEntry>, res: Response<DiaryEntry>) => {
  // ...
});

router.use(errorMiddleware);
```

源代码的最终版本见[这个](https://github.com/fullstack-hy2020/flight-diary/tree/part3) GitHub 仓库的 part3 分支。

<div class="tasks">

### 练习 9.14

#### 9.14: Patientor 后端，第 7 步

用 Zod 校验发往 POST 接口地址 */api/patients* 的请求。

</div>
