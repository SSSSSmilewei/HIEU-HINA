> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

在深入研究如何在 React 中使用 TypeScript 之前，先看看我们想达到什么目标。一切正常运作时，TypeScript 会帮我们抓住下面这些错误：

- 试图给组件传多余的、不需要的 prop
- 忘记给组件传必需的 prop
- 给组件传了类型错误的 prop

如果犯了这些错误，TypeScript 能帮我们在编辑器里当场发现。不用 TypeScript 的话，就只能等到以后测试时才能发现，可能还得做一番繁琐的调试才能找到出错原因。

道理讲得够多了，动手吧！

### 使用 TypeScript 的 Vite

可以用 [Vite](https://vitejs.dev/) 创建 TypeScript 应用，在初始化脚本中指定模板 *react-ts*。要创建 TypeScript 应用，运行下面的命令：

```shell
npm create vite@latest my-app-name -- --template react-ts
```

运行命令后，你会得到一个完整的、使用 TypeScript 的基础 React 应用。在应用根目录运行 *npm run dev* 就能启动它。

看一下文件和文件夹就会发现，这个应用和纯 JavaScript 的应用没有太大区别。不同之处只有：*.jsx* 文件变成了 *.tsx* 文件，里面包含一些类型标注，根目录下还多了一个 *tsconfig.app.json* 文件。

现在来看看为我们生成的 *tsconfig.app.json* 文件：

```js
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,

    /* Bundler mode */
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",

    /* Linting */
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
```

注意 *compilerOptions* 里现在有 [lib](https://www.typescriptlang.org/tsconfig#lib) 这个键，它包含「浏览器环境中各种东西（比如 *document*）的类型定义」。其他内容大体上没什么问题。

在之前的项目里，我们用 ESlint 来帮助统一代码风格，这个应用也一样。不需要安装任何依赖，Vite 已经处理好了。

看看 Vite 生成的 *main.tsx* 文件，内容很眼熟，但有一个虽小却值得注意的区别：语句 _document.getElementById('root')_ 后面有一个感叹号：

```js
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.tsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
```

原因是这条语句可能返回 null，而 _ReactDOM.createRoot_ 不接受 null 作为参数。使用 [! 运算符](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#non-null-assertion-operator-postfix-)，可以向 TypeScript 编译器断言这个值不是 null。

本部分前面我们[警告过](https://fullstackopen.com/en/part9/first_steps_with_type_script#type-assertion)类型断言的危险，但这里的断言没问题，因为我们确定 *index.html* 文件里确实有这个 id，函数返回的一定是 HTMLElement。

### 用 TypeScript 写 React 组件

来看下面这个 JavaScript 的 React 例子：

```jsx
import ReactDOM from 'react-dom/client'
import PropTypes from "prop-types";

const Welcome = props => {
  return <h1>Hello, {props.name}</h1>;
};

Welcome.propTypes = {
  name: PropTypes.string
};

ReactDOM.createRoot(document.getElementById('root')).render(
  <Welcome name="Sarah" />
)
```

在这个例子里，有一个名为 *Welcome* 的组件，我们把 *name* 作为 prop 传给它，它再把名字渲染到屏幕上。我们知道 *name* 应该是字符串，于是用[第 5 部分](https://fullstackopen.com/en/part5/props_children_and_proptypes#prop-types)介绍过的 [prop-types](https://www.npmjs.com/package/prop-types) 包，来获得组件 props 应有类型的提示，以及类型无效时的警告。

有了 TypeScript，就不再需要 *prop-types* 包了。React 组件不过就是函数，所以可以像给普通函数定义类型一样，用 TypeScript 定义这些类型。参数类型（即 props）用接口来定义，任何 React 组件的返回类型都用 *JSX.Element*：

```jsx
import ReactDOM from 'react-dom/client'

interface WelcomeProps {
  name: string;
}

const Welcome = (props: WelcomeProps): JSX.Element => {
  return <h1>Hello, {props.name}</h1>;
};

ReactDOM.createRoot(document.getElementById('root')!).render(
  <Welcome name="Sarah" />
)
```

我们定义了一个新类型 *WelcomeProps*，并把它用作函数参数的类型。

```jsx
const Welcome = (props: WelcomeProps): JSX.Element => {
```

也可以用更啰嗦的语法写同样的东西：

```jsx
const Welcome = ({ name }: { name: string }): JSX.Element => (
  <h1>Hello, {name}</h1>
);
```

现在编辑器知道 *name* 这个 prop 是字符串了。

实际上没必要定义 React 组件的返回类型，因为 TypeScript 编译器会自动推断，所以直接这样写就行：

```jsx
interface WelcomeProps {
  name: string;
}

const Welcome = (props: WelcomeProps) => { // highlight-line
  return <h1>Hello, {props.name}</h1>;
};

ReactDOM.createRoot(document.getElementById('root')!).render(
  <Welcome name="Sarah" />
)
```

<div class="tasks">

### 练习 9.15

#### 9.15

用 TypeScript 创建一个新的 Vite 应用。

这个练习和你在课程[第 1 部分](https://fullstackopen.com/en/part1/java_script#exercises-1-3-1-5)做过的练习类似，只是改用 TypeScript，并做了一些调整。先把 *main.tsx* 的内容改成下面这样：

```jsx
import ReactDOM from 'react-dom/client'
import App from './App';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <App />
)
```

再把 *App.tsx* 改成：

```jsx
const App = () => {
  const courseName = "Half Stack application development";
  const courseParts = [
    {
      name: "Fundamentals",
      exerciseCount: 10
    },
    {
      name: "Using props to pass data",
      exerciseCount: 7
    },
    {
      name: "Deeper type usage",
      exerciseCount: 14
    }
  ];

  const totalExercises = courseParts.reduce((sum, part) => sum + part.exerciseCount, 0);

  return (
    <div>
      <h1>{courseName}</h1>
      <p>
        {courseParts[0].name} {courseParts[0].exerciseCount}
      </p>
      <p>
        {courseParts[1].name} {courseParts[1].exerciseCount}
      </p>
      <p>
        {courseParts[2].name} {courseParts[2].exerciseCount}
      </p>
      <p>
        Number of exercises {totalExercises}
      </p>
    </div>
  );
};

export default App;
```

然后删掉不需要的文件。

现在整个应用都在一个组件里。这不是我们想要的，所以请重构代码，把它拆成三个组件：*Header*、*Content* 和 *Total*。所有数据仍然保存在 *App* 组件中，由它把必要的数据作为 props 传给每个组件。<i>务必给每个组件的 props 添加类型声明！</i>

*Header* 组件负责渲染课程名称。*Content* 渲染各个章节的名称和每章的练习数量，*Total* 渲染所有章节的练习总数。

*App* 组件大致应该是这样的：

```jsx
const App = () => {
  // const-declarations

  return (
    <div>
      <Header name={courseName} />
      <Content ... />
      <Total ... />
    </div>
  )
};
```

</div>

### 更深入地使用类型

在上一个练习里，课程有三个章节，所有章节都有相同的属性 *name* 和 *exerciseCount*。但如果某个章节需要额外的属性呢？代码该怎么写？来看下面的例子：

```js
const courseParts = [
  {
    name: "Fundamentals",
    exerciseCount: 10,
    description: "This is an awesome course part"
  },
  {
    name: "Using props to pass data",
    exerciseCount: 7,
    groupProjectCount: 3
  },
  {
    name: "Basics of type Narrowing",
    exerciseCount: 7,
    description: "How to go from unknown to string"
  },
  {
    name: "Deeper type usage",
    exerciseCount: 14,
    description: "Confusing description",
    backgroundMaterial: "https://type-level-typescript.com/template-literal-types"
  },
];
```

在上面的例子里，我们给每个课程章节添加了一些额外属性。
每个章节都有 *name* 和 *exerciseCount* 属性，而第一、第三和第四个还有一个叫 *description* 的属性。第二和第四个章节还有一些各自独有的属性。

设想一下，应用不断变大，我们需要在代码里到处传递不同的课程章节；此外还会不断加入新的属性和章节类型。怎么知道代码能正确处理所有不同类型的数据，而不会比如忘了在某个页面上渲染某种新章节？这时 TypeScript 就派上用场了！

先为不同的课程章节定义类型。我们注意到第一个和第三个的属性集合相同，第二个和第四个稍有不同，所以一共有三种课程章节元素。

那就为每一种课程章节定义一个类型：

```js
interface CoursePartBasic {
  name: string;
  exerciseCount: number;
  description: string;
  kind: "basic"
}

interface CoursePartGroup {
  name: string;
  exerciseCount: number;
  groupProjectCount: number;
  kind: "group"
}

interface CoursePartBackground {
  name: string;
  exerciseCount: number;
  description: string;
  backgroundMaterial: string;
  kind: "background"
}
```

除了各种课程章节里原有的属性，现在还引入了一个叫 *kind* 的属性，它是[字面量](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#literal-types)类型（literal type），即一个「写死」的字符串，每种课程章节各不相同。很快就会看到 kind 属性用在哪里！

接下来，把所有这些类型组成一个[联合类型](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#union-types)。然后可以用它定义数组的类型，使数组能接受任何一种课程章节类型：

```js
type CoursePart = CoursePartBasic | CoursePartGroup | CoursePartBackground;
```

现在可以给 *courseParts* 变量设置类型了：

```js
const App = () => {
  const courseName = "Half Stack application development";
  const courseParts: CoursePart[] = [
    {
      name: "Fundamentals",
      exerciseCount: 10,
      description: "This is an awesome course part",
      kind: "basic" // highlight-line
    },
    {
      name: "Using props to pass data",
      exerciseCount: 7,
      groupProjectCount: 3,
      kind: "group" // highlight-line
    },
    {
      name: "Basics of type Narrowing",
      exerciseCount: 7,
      description: "How to go from unknown to string",
      kind: "basic" // highlight-line
    },
    {
      name: "Deeper type usage",
      exerciseCount: 14,
      description: "Confusing description",
      backgroundMaterial: "https://type-level-typescript.com/template-literal-types",
      kind: "background" // highlight-line
    },
  ]

  // ...
}
```

注意，我们现在给数组中的每个元素都加上了带有相应值的 *kind* 属性。

如果属性类型用错、用了多余的属性，或者忘了设置应有的属性，编辑器会自动提醒。比如试着往数组里添加下面的内容：

```js
{
  name: "TypeScript in frontend",
  exerciseCount: 10,
  kind: "basic",
},
```

编辑器里会立刻出现错误：

![vscode 提示不能赋给 CoursePart 类型：缺少 description](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/63new.png)

新条目的 *kind* 属性值为 *"basic"*，所以 TypeScript 知道它不只是 *CoursePart* 类型，而且实际上应该是 *CoursePartBasic*。也就是说，*kind* 属性把条目的类型从较一般的类型「收窄」到了拥有特定属性集合的更具体的类型。很快就会在代码中看到这种类型收窄方式的实际应用！

但我们还不满意！类型里仍有很多重复，我们想避免它。先找出所有课程章节共有的属性，定义一个包含它们的基础类型，然后[扩展](https://www.typescriptlang.org/docs/handbook/2/objects.html#extending-types)这个基础类型，得到各个 kind 专属的类型：

```js
interface CoursePartBase {
  name: string;
  exerciseCount: number;
}

interface CoursePartBasic extends CoursePartBase {
  description: string;
  kind: "basic"
}

interface CoursePartGroup extends CoursePartBase {
  groupProjectCount: number;
  kind: "group"
}

interface CoursePartBackground extends CoursePartBase {
  description: string;
  backgroundMaterial: string;
  kind: "background"
}

type CoursePart = CoursePartBasic | CoursePartGroup | CoursePartBackground;
```

### 更多类型收窄

现在该怎样在组件中使用这些类型呢？

如果试着访问数组 *courseParts: CoursePart[]* 中的对象，会发现只能访问联合类型中所有类型共有的属性：

![vscode 显示 part.exerciseCou](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/65new.png)

的确，TypeScript [文档](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#working-with-union-types)是这么说的：

> <i>只有当某个操作（或属性访问）对联合类型的每个成员都有效时，TypeScript 才允许它。</i>

文档还提到了下面这一点：

> <i>解决办法是用代码收窄联合类型……当 TypeScript 能根据代码结构推断出某个值的更具体类型时，就发生了类型收窄。</i>

又是[类型收窄](https://www.typescriptlang.org/docs/handbook/2/narrowing.html)来救场！

在 TypeScript 中收窄这类类型的一个方便办法是使用 *switch case* 表达式。一旦 TypeScript 推断出某个变量是联合类型，且联合中的每个类型都包含某个字面量属性（在这里是 *kind*），就可以把它当作类型标识符。围绕这个属性写 switch case，TypeScript 就知道每个 case 块里有哪些属性可用：

![vscode 在 part. 之后列出属性](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/64new.png)

在上面的例子中，TypeScript 知道 *part* 是 *CoursePart* 类型，于是可以根据 *kind* 属性的值推断出 *part* 是 *CoursePartBasic*、*CoursePartGroup* 还是 *CoursePartBackground* 类型。

这种根据字面量属性值来收窄联合类型的技巧叫作[可辨识联合](https://www.typescriptlang.org/docs/handbook/2/narrowing.html#discriminated-unions)（discriminated union）。

注意，类型收窄当然也可以用 *if* 语句来做。比如可以这样写：

```js
  courseParts.forEach(part => {
    if (part.kind === 'background') {
      console.log('see the following:', part.backgroundMaterial)
    }

    // can not refer to part.backgroundMaterial here!
  });
```

那添加新类型呢？如果要新增一种课程章节，能知道代码里是否已经实现了对它的处理岂不很好？在上面的例子里，新类型会走进 *default* 块，什么都不会打印。有时这完全可以接受，比如只想处理联合类型中某几种（而非全部）情况时，有个 default 就没问题。不过大多数情况下，建议分别处理所有变体。

用 TypeScript 可以使用一种叫[穷尽类型检查](https://www.typescriptlang.org/docs/handbook/2/narrowing.html#exhaustiveness-checking)（exhaustive type checking）的方法。它的基本原理是：如果遇到意料之外的值，就调用一个函数，这个函数接收 [never](https://www.typescriptlang.org/docs/handbook/2/narrowing.html#the-never-type) 类型的值，返回类型也是 *never*。

这个函数最简单的版本是这样的：

```js
/**
 * Helper function for exhaustive type checking
 */
const assertNever = (value: never): never => {
  throw new Error(
    `Unhandled discriminated union member: ${JSON.stringify(value)}`
  );
};
```

如果现在把 *default* 块的内容替换为：

```js
default:
  return assertNever(part);
```

并删掉处理 *CoursePartBackground* 类型的 case，就会看到如下错误：

![vscode 错误：CoursePart 类型的参数不能赋给 never 类型](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/66new.png)

错误信息说：

```text
'CoursePartBackground' is not assignable to parameter of type 'never'.
```

它告诉我们，某个本来永远不该被使用的地方用到了变量。这说明有地方需要修复。

<div class="tasks">

### 练习 9.16

#### 9.16

继续扩展练习 9.15 中创建的应用。首先添加类型信息，并用下面例子中的内容替换 *courseParts* 变量。

```js
interface CoursePartBase {
  name: string;
  exerciseCount: number;
}

interface CoursePartBasic extends CoursePartBase {
  description: string;
  kind: "basic"
}

interface CoursePartGroup extends CoursePartBase {
  groupProjectCount: number;
  kind: "group"
}

interface CoursePartBackground extends CoursePartBase {
  description: string;
  backgroundMaterial: string;
  kind: "background"
}

type CoursePart = CoursePartBasic | CoursePartGroup | CoursePartBackground;

const courseParts: CoursePart[] = [
  {
    name: "Fundamentals",
    exerciseCount: 10,
    description: "This is an awesome course part",
    kind: "basic"
  },
  {
    name: "Using props to pass data",
    exerciseCount: 7,
    groupProjectCount: 3,
    kind: "group"
  },
  {
    name: "Basics of type Narrowing",
    exerciseCount: 7,
    description: "How to go from unknown to string",
    kind: "basic"
  },
  {
    name: "Deeper type usage",
    exerciseCount: 14,
    description: "Confusing description",
    backgroundMaterial: "https://type-level-typescript.com/template-literal-types",
    kind: "background"
  },
  {
    name: "TypeScript in frontend",
    exerciseCount: 10,
    description: "a hard part",
    kind: "basic",
  },
];
```

现在我们知道，*CoursePartBasic* 和 *CoursePartBackground* 两个接口不仅共享基础属性，还都有一个叫 *description* 的属性，在两个接口里都是字符串。

第一个任务是声明一个新接口，它包含 *description* 属性，并扩展 *CoursePartBase* 接口。然后修改代码，使得可以从 *CoursePartBasic* 和 *CoursePartBackground* 中去掉 *description* 属性而不产生任何错误。

然后创建一个组件 *Part*，渲染每种课程章节的全部属性。请使用基于 switch case 的穷尽类型检查！在 *Content* 组件中使用这个新组件。

最后，再添加一个课程章节接口，包含以下属性：*name*、*exerciseCount*、*description* 和 *requirements*，最后一个是字符串数组。这种类型的对象如下所示：

```js
{
  name: "Backend development",
  exerciseCount: 21,
  description: "Typing the backend",
  requirements: ["nodejs", "jest"],
  kind: "special"
}
```

然后把这个接口加到联合类型 *CoursePart* 中，并把对应数据添加到 *courseParts* 变量里。这时，如果你的 *Content* 组件改得不对，应该会报错，因为还没有支持第四种课程章节类型。对 *Content* 做必要的修改，让新课程章节的所有属性也能渲染出来，并且编译器不产生任何错误。

结果大致如下：

![浏览器显示 half stack application development](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/45.png)

</div>

### 带 state 的 React 应用

到目前为止，我们只看过一个把所有数据放在带类型变量里、没有任何 state 的应用。我们再回到笔记应用，做一个带类型的版本。

从下面的代码开始：

```js
import { useState } from 'react';

const App = () => {
  const [newNote, setNewNote] = useState('');
  const [notes, setNotes] = useState([]);

  return null
}
```

在编辑器里把鼠标悬停在 *useState* 调用上，会注意到几件有意思的事。

第一个调用 *useState('')* 的类型是这样的：

```ts
useState<string>(initialState: string | (() => string)):
  [string, React.Dispatch<React.SetStateAction<string>>]
```

这个类型有点难读懂。它的「形式」是这样的：

```ts
functionName(parameters): return_value
```

可以看出，TypeScript 编译器推断出初始状态要么是字符串，要么是返回字符串的函数：

```ts
initialState: string | (() => string))
```

返回的数组类型如下：

```ts
[string, React.Dispatch<React.SetStateAction<string>>]
```

也就是说，赋给 *newNote* 的第一个元素是字符串，赋给 *setNewNote* 的第二个元素类型稍复杂一些。我们注意到其中提到了字符串，所以知道它一定是一个设置某个值的函数的类型。想进一步了解 useState 函数的类型，请看[这里](https://codewithstyle.info/Using-React-useState-hook-with-TypeScript/)。

由此可见，TypeScript 的确正确地[推断](https://www.typescriptlang.org/docs/handbook/type-inference.html#handbook-content)出了第一个 useState 的类型，创建的是一个 string 类型的 state。

再看初始值为 *[]* 的第二个 useState，类型就很不一样了：

```ts
useState<never[]>(initialState: never[] | (() => never[])): 
  [never[], React.Dispatch<React.SetStateAction<never[]>>] 
```

TypeScript 只能推断出 state 的类型是 *never[]*：它是个数组，但编译器完全不知道数组里存的元素是什么，所以显然需要帮编译器一把，显式地提供类型。

关于在 React 中写类型，最好的资料之一是 [React TypeScript Cheatsheet](https://react-typescript-cheatsheet.netlify.app/)。其中关于 [useState](https://react-typescript-cheatsheet.netlify.app/docs/basic/getting-started/hooks#usestate) hook 的章节告诉我们，在编译器无法推断类型的情况下要使用*类型参数*。

现在为笔记定义一个类型：

```js
interface Note {
  id: string,
  content: string
}
```

解决办法现在很简单：

```js
const [notes, setNotes] = useState<Note[]>([]);
```

的确，类型设置正确了：

```ts
useState<Note[]>(initialState: Note[] | (() => Note[])):
  [Note[], React.Dispatch<React.SetStateAction<Note[]>>]
```

用术语来说，useState 是一个[泛型函数](https://www.typescriptlang.org/docs/handbook/2/generics.html#working-with-generic-type-variables)（generic function），在编译器无法推断类型的情况下，必须通过*类型参数*指定类型。

现在渲染笔记就很容易了。我们往 state 里加点数据，看看代码能不能工作：

```js
interface Note {
  id: string,
  content: string
}

import { useState } from "react";

const App = () => {
  const [notes, setNotes] = useState<Note[]>([
    { id: '1', content: 'testing' } // highlight-line
  ]);
  const [newNote, setNewNote] = useState('');

  return (
    // highlight-start
    <div>
      <ul>
        {notes.map(note =>
          <li key={note.id}>{note.content}</li>
        )}
      </ul>
    </div>
    // highlight-end
  )
}
```

下一个任务是添加一个可以创建新笔记的表单：

```js
const App = () => {
  const [notes, setNotes] = useState<Note[]>([
    { id: 1, content: 'testing' }
  ]);
  const [newNote, setNewNote] = useState('');

  return (
    <div>
      // highlight-start
      <form>
        <input
          value={newNote}
          onChange={(event) => setNewNote(event.target.value)} 
        />
        <button type='submit'>add</button>
      </form>
      // highlight-end
      <ul>
        {notes.map(note =>
          <li key={note.id}>{note.content}</li>
        )}
      </ul>
    </div>
  )
}
```

直接就能工作，类型方面没有任何抱怨！把鼠标悬停在 *event.target.value* 上，可以看到它确实是字符串，正是 *setNewNote* 的参数所期望的类型：

![vscode 显示变量是字符串](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/67new.png)

还需要一个添加新笔记的事件处理函数。试试下面这样：

```js
const App = () => {
  // ...

   // highlight-start
  const noteCreation = (event) => {
    event.preventDefault()
    // ...
  };
   // highlight-end

  return (
    <div>
      <form onSubmit={noteCreation}> // highlight-line
        <input
          value={newNote}
          onChange={(event) => setNewNote(event.target.value)} 
        />
        <button type='submit'>add</button>
      </form>
      // ...
    </div>
  )
}
```

这样不太行，Eslint 报错，抱怨隐式 any：

![vscode 错误：event 隐式具有 any 类型](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/68new.png)

TypeScript 编译器现在完全不知道这个参数是什么类型，所以它成了臭名昭著的隐式 any，而这是我们要不惜一切代价[避免](https://fullstackopen.com/en/part9/first_steps_with_type_script#the-horrors-of-any)的。React TypeScript cheatsheet 再次出手相救，其中关于
[表单和事件](https://react-typescript-cheatsheet.netlify.app/docs/basic/getting-started/forms_and_events)的章节指出，正确的事件处理函数类型是 *React.SyntheticEvent*。

代码变成：

```js
interface Note {
  id: string,
  content: string
}

const App = () => {
  const [notes, setNotes] = useState<Note[]>([]);
  const [newNote, setNewNote] = useState('');

// highlight-start
  const noteCreation = (event: React.SyntheticEvent) => {
    event.preventDefault()
    const noteToAdd = {
      content: newNote,
      id: String(notes.length + 1)
    }
    setNotes(notes.concat(noteToAdd));

    setNewNote('')
  };
// highlight-end

  return (
    <div>
      <form onSubmit={noteCreation}>
        <input value={newNote} onChange={(event) => setNewNote(event.target.value)} />
        <button type='submit'>add</button>
      </form>
      <ul>
        {notes.map(note =>
          <li key={note.id}>{note.content}</li>
        )}
      </ul>
    </div>
  )
}
```

就这样，应用做好了，类型也很完美！

### 与服务器通信

我们修改应用，把笔记保存到一个 JSON server 后端，地址是 <http://localhost:3001/notes>。

和往常一样，用 Axios 和 useEffect hook 从服务器获取初始状态。

试试下面这样：

```js
const App = () => {
  // ...
  useEffect(() => {
    axios.get('http://localhost:3001/notes').then(response => {
      console.log(response.data);
    })
  }, [])
  // ...
}
```

把鼠标悬停在 *response.data* 上，可以看到它的类型是 *any*：

![vscode 显示 response.data 为 any 类型](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/69new.png)

要用 *setNotes* 函数把数据放进 state，必须给它正确的类型。

在[互联网的一点帮助](https://upmostly.com/typescript/how-to-use-axios-in-your-typescript-apps)下，我们找到了一个巧妙的办法：

```js
  useEffect(() => {
    axios.get<Note[]>('http://localhost:3001/notes').then(response => { // highlight-line
      console.log(response.data);
    })
  }, [])
```

再把鼠标悬停在 response.data 上，可以看到类型正确了：

![vscode 显示 response.data 为 Note 数组类型](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/70new.png)

现在把数据设置到 state *notes* 里，代码就能工作了：

```js
  useEffect(() => {
    axios.get<Note[]>('http://localhost:3001/notes').then(response => {
      setNotes(response.data) // highlight-line
    })
  }, [])
```

和 *useState* 一样，我们给 *axios.get* 传了一个类型参数，告诉它该怎样确定类型。和 *useState* 一样，*axios.get* 也是一个[泛型函数](https://www.typescriptlang.org/docs/handbook/2/generics.html#working-with-generic-type-variables)。但和某些泛型函数不同，*axios.get* 的类型参数默认值是 *any*，所以如果调用时不指定类型参数，响应数据的类型就是 any。

代码能工作了，编译器和 Eslint 都很满意，一声不吭。然而，给 *axios.get* 传类型参数有潜在的危险。<i>响应体里可能是任意形式的数据</i>，传类型参数实际上只是告诉 TypeScript 编译器：相信我们，这些数据是 *Note[]* 类型。

所以这段代码的安全程度，本质上和使用[类型断言](https://fullstackopen.com/en/part9/first_steps_with_type_script#type-assertion)一样（并不好）：

```js
  useEffect(() => {
    axios.get('http://localhost:3001/notes').then(response => {
      // response.body is of type any
      setNotes(response.data as Note[]) // highlight-line
    })
  }, [])
```

TypeScript 的类型在运行时根本不存在，所以对于响应体数据格式错误的情况，我们的代码没有提供任何保护。

如果<i>绝对确定</i>后端行为正确、总是返回格式正确的数据，给 *axios.get* 传类型参数可能没问题。但如果想构建一个健壮的系统，就应该为意外做好准备，解析响应数据（类似于[上一节](https://fullstackopen.com/en/part9/typing_an_express_app#proofing-requests)对发给后端的请求所做的处理）。

现在实现添加新笔记的功能，给应用收个尾：

```js
  const noteCreation = (event: React.SyntheticEvent) => {
    event.preventDefault()
    // highlight-start
    axios.post<Note>('http://localhost:3001/notes', { content: newNote })
      .then(response => {
        setNotes(notes.concat(response.data))
      })
    // highlight-end

    setNewNote('')
  };
```

我们再次给 *axios.post* 传了类型参数。我们知道服务器响应的是新添加的笔记，所以正确的类型参数是 *Note*。

稍微整理一下代码。类型定义放在新建的 *types.ts* 文件中，内容如下：

```js
export interface Note {
  id: string,
  content: string
}

export type NewNote = Omit<Note, 'id'>
```

我们为*新笔记*添加了一个新类型，也就是还没有分配 *id* 字段的笔记。

与后端通信的代码也抽取到 *noteService.ts* 文件的模块中：

```js
import axios from 'axios';
import { Note, NewNote } from "./types";

const baseUrl = 'http://localhost:3001/notes'

export const getAllNotes = () => {
  return axios
    .get<Note[]>(baseUrl)
    .then(response => response.data)
}

export const createNote = (object: NewNote) => {
  return axios
    .post<Note>(baseUrl, object)
    .then(response => response.data)
}
```

*App* 组件现在清爽多了：

```js
import { useState, useEffect } from "react";
import { Note } from "./types"; // highlight-line
import { getAllNotes, createNote } from './noteService'; // highlight-line

const App = () => {
  const [notes, setNotes] = useState<Note[]>([]);
  const [newNote, setNewNote] = useState('');

  useEffect(() => {
    // highlight-start
    getAllNotes().then(data => {
      setNotes(data)
    })
    // highlight-end
  }, [])

  const noteCreation = (event: React.SyntheticEvent) => {
    event.preventDefault()
    // highlight-start
    createNote({ content: newNote }).then(data => {
      setNotes(notes.concat(data))
    })
    // highlight-end

    setNewNote('')
  };

  return (
    // ...
  )
}
```

应用的类型现在很完善，可以继续开发了！

带类型的笔记应用代码可以在[这里](https://github.com/fullstack-hy2020/typed-notes)找到。

### 关于定义对象类型的说明

我们用过[接口](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#interfaces)来定义对象类型，例如上一节的日记条目：

```js
interface DiaryEntry {
  id: number;
  date: string;
  weather: Weather;
  visibility: Visibility;
  comment?: string;
} 
```

以及本节的课程章节：

```js
interface CoursePartBase {
  name: string;
  exerciseCount: number;
}
```

其实用[类型别名](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#type-aliases)也能达到同样的效果：

```js
type DiaryEntry = {
  id: number;
  date: string;
  weather: Weather;
  visibility: Visibility;
  comment?: string;
} 
```

大多数情况下，*type* 和 *interface* 用哪个都可以，看你喜欢哪种语法。不过有几点要记住。
比如，如果用同一个名字定义多个接口，它们会合并成一个接口；而如果用同一个名字定义多个类型别名，会报错，提示同名类型已经声明过。

TypeScript 文档[建议在大多数情况下使用接口](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#differences-between-type-aliases-and-interfaces)。

<div class="tasks">

### 练习 9.17-9.20

现在为[上一节](https://fullstackopen.com/en/part9/typing_an_express_app)开发的 Ilari 飞行日记构建一个前端。后端源代码见[这个 GitHub 仓库](https://github.com/fullstack-hy2020/flight-diary)。

#### 练习 9.17

创建一个 TypeScript React 应用，配置与本节的应用类似。从后端获取日记并渲染到屏幕上。完成所有必需的类型标注，确保没有 Eslint 错误。

记得一直开着网络（network）标签页。它可能会给你一个有价值的提示……

日记条目怎么渲染由你决定。可以参考下图。注意后端 API 不返回日记的 comment，你可以修改它，让 GET 请求也返回 comment。

#### 练习 9.18

让前端可以添加新的日记条目。在这个练习里可以跳过所有校验，假定用户输入的数据格式都正确。

#### 练习 9.19

如果后端创建日记条目失败，要通知用户，并显示失败原因。

可以参考[这篇文章](https://dev.to/mdmostafizurrahaman/handle-axios-error-in-typescript-4mf9)，看看怎样收窄 Axios 错误的类型，从而拿到错误信息。

你的方案可以是这样的：

![浏览器显示 visibility 不正确的错误](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/71new.png)

#### 练习 9.20

现在添加日记条目非常容易出错，因为用户可以在输入框里随便填。必须改善这种情况。

修改输入表单：日期用 HTML 的 [date](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/input/date) 输入元素设置，weather 和 visibility 用 HTML [单选按钮](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/input/radio)设置。我们在[第 6 部分](https://fullstackopen.com/en/part6/many_reducers#store-with-complex-state)用过单选按钮，那部分教材也许有用，也许没用……

应用应该始终保持类型正确，不应有任何 Eslint 错误，也不应忽略任何 Eslint 规则。

你的方案可以是这样的：

![浏览器显示添加日记的表单](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/72new.png)

</div>
