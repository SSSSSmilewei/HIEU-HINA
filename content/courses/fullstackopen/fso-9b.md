> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

简单介绍了 TypeScript 的主要原理之后，我们现在可以踏上成为全栈 TypeScript 开发者的旅程了。本部分不会全面细致地介绍 TypeScript 的方方面面，而是聚焦于用 TypeScript 开发 Express 后端或 React 前端时最常见的问题。除了语言特性，我们还会特别强调工具链。

### 准备工作

在你选用的编辑器中安装 TypeScript 支持。[Visual Studio Code](https://code.visualstudio.com/) 原生支持 TypeScript。

如前所述，TypeScript 代码本身无法直接执行，必须先编译成可执行的 JavaScript。TypeScript 编译为 JavaScript 时，代码会经过类型擦除。也就是说，类型注解、接口、类型别名和其他类型系统结构都被删除，得到可以直接运行的纯 JavaScript。

在生产环境中，需要编译往往意味着必须设置一个「构建步骤」。构建步骤把所有 TypeScript 代码编译为单独文件夹中的 JavaScript，生产环境再运行那个文件夹里的代码。在开发环境中，使用实时编译和自动重载通常更方便，这样能更快看到改动结果。

我们开始写第一个 TypeScript 应用。为简单起见，先使用 npm 包 [ts-node](https://github.com/TypeStrong/ts-node)。它会立即编译并执行指定的 TypeScript 文件，不需要单独的编译步骤。

运行下面的命令，可以全局安装 *ts-node* 和官方的 *typescript* 包：

```bash
npm install --location=global ts-node typescript
```

如果不能或不想全局安装包，可以创建一个带有所需依赖的 npm 项目，在项目里运行脚本。我们也采用这种方式。

回想一下[第 3 部分](https://fullstackopen.com/en/part3)，在空目录中运行命令 *npm init* 就能建立一个 npm 项目。然后运行下面的命令安装依赖

```bash
npm install --save-dev ts-node typescript
```

并在 package.json 中设置 *scripts*：

```json
{
  // ..
  "scripts": {
    "ts-node": "ts-node" // highlight-line
  },
  // ..
}
```

现在可以在这个目录里用 *npm run ts-node* 运行 *ts-node* 了。注意，如果通过 package.json 使用 ts-node，给 *npm run script* 传带短选项或长选项的命令行参数时，前面要加上 *--*。所以，如果想用 *ts-node* 运行 file.ts，并带上选项 *-s* 和 *--someoption*，完整命令是：

```shell
npm run ts-node file.ts -- -s --someoption
```

值得一提的是，TypeScript 还提供在线演练场（playground），可以快速试验 TypeScript 代码，马上看到生成的 JavaScript 和可能的编译错误。TypeScript 官方演练场在[这里](https://www.typescriptlang.org/play/index.html)。

**注意**：演练场的 tsconfig 规则（后面会介绍）可能与你的本地环境不同，所以在那里看到的警告可能和本地环境不一样。演练场的 tsconfig 可以通过 config 下拉菜单修改。

#### 关于代码风格

JavaScript 本身是一门相当宽松的语言，很多事情都有多种写法。例如，命名函数与匿名函数、用 const 和 let 还是 var，以及*分号*可写可不写。本课程这一部分与其他部分的不同之处在于使用分号。这并不是 TypeScript 特有的模式，而是创建任何 JavaScript 项目时都要做的一种通用代码风格决定。用不用分号通常由程序员决定，但既然要让自己的编码习惯适应现有代码库，在本部分的练习中就应当使用分号，并遵循相应的代码风格。本部分与课程其他部分还有一些别的风格差异，例如目录命名约定。

我们给项目添加一个配置文件 *tsconfig.json*，内容如下：

```js
{
  "compilerOptions":{
    "noImplicitAny": false
  }
}
```

*tsconfig.json* 文件用来定义 TypeScript 编译器应当如何解释代码、编译器应当多严格、要监视或忽略哪些文件，以及[更多内容](https://www.typescriptlang.org/docs/handbook/tsconfig-json.html)。目前我们只用编译器选项 [noImplicitAny](https://www.typescriptlang.org/tsconfig#noImplicitAny)，它不要求所有用到的变量都有类型。

我们先写一个简单的 Multiplier（乘法器）。它和用 JavaScript 写的一模一样。

```js
const multiplicator = (a, b, printText) => {
  console.log(printText,  a * b);
}

multiplicator(2, 4, 'Multiplied numbers 2 and 4, the result is:');
```

可以看到，这仍然是普通的基础 JavaScript，没有任何额外的 TS 特性。用 *npm run ts-node -- multiplier.ts* 可以顺利编译运行，和用 Node 一样。

但是，如果给乘法函数传入了*类型*错误的参数，会发生什么？

我们试试看！

```js
const multiplicator = (a, b, printText) => {
  console.log(printText,  a * b);
}

multiplicator('how about a string?', 4, 'Multiplied a string and 4, the result is:');

```

现在运行代码，输出是：*Multiplied a string and 4, the result is: NaN*。

如果语言本身能防止我们陷入这种情况，那不是很好吗？这里我们就看到了 TypeScript 的第一个好处。给参数加上类型，看看会怎样。

TypeScript 原生支持多种类型，包括 *number*、*string* 和 *Array*。完整列表见[这里](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html)。还可以创建更复杂的自定义类型。

函数的前两个参数是 number 类型，最后一个是 string 类型，这两种类型都是[原始类型（primitives）](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#the-primitives-string-number-and-boolean)：

```js
const multiplicator = (a: number, b: number, printText: string) => {
  console.log(printText,  a * b);
}

multiplicator('how about a string?', 4, 'Multiplied a string and 4, the result is:');
```

现在这段代码不再是合法的 JavaScript，而是 TypeScript 了。尝试运行时，会发现它编译不通过：

![终端输出显示把 string 赋给 number 的错误](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/2a.png)

TypeScript 编辑器支持最棒的一点是，你甚至不一定需要运行代码就能看到问题。VSCode 非常高效，只要你试图使用错误的类型，它会立即告诉你：

![VS Code 显示同样的 string 当作 number 的错误](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/2.png)

### 创建第一个自定义类型

我们把乘法器扩展成功能稍多一点的计算器，再支持加法和除法。计算器应当接收三个参数：两个数字和一个运算，运算是 *multiply*、*add* 或 *divide* 之一，用来说明对这两个数做什么。

在 JavaScript 中，代码需要额外的校验来确保最后一个参数确实是字符串。TypeScript 提供了一种为输入定义特定类型的方式，精确描述什么样的输入是可接受的。不仅如此，TypeScript 还能在编辑器层面就显示可接受的取值。

可以用 TypeScript 原生关键字 *type* 创建一个*类型*。我们来描述类型 *Operation*：

```js
type Operation = 'multiply' | 'add' | 'divide';
```

现在 *Operation* 类型只接受三种值，正是我们想要的那三个字符串。用或运算符 *|* 可以创建[联合类型](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#union-types)，定义一个能接受多种值的变量。这里我们用了具体的字符串（术语叫[字符串字面量类型](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#literal-types)），但利用联合类型，也可以让编译器同时接受比如字符串和数字：*string | number*。

*type* 关键字为一个类型定义新名字，也就是[类型别名](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#type-aliases)。由于定义的类型是三个可能值的联合，给它起一个有代表性的别名会很方便。

现在看看我们的计算器：

```js
type Operation = 'multiply' | 'add' | 'divide';

const calculator = (a: number, b: number, op: Operation) => {
  if (op === 'multiply') {
    return a * b;
  } else if (op === 'add') {
    return a + b;
  } else if (op === 'divide') {
    if (b === 0) return 'can\'t divide by 0!';
    return a / b;
  }
}
```

现在把鼠标悬停在计算器函数中的 *Operation* 类型上，马上就能看到可以怎么用它的提示：

![VS Code 提示 Operation 的 3 种取值](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/3.png)

如果尝试使用不属于 *Operation* 类型的值，编辑器就会给出熟悉的红色警告和额外信息：

![尝试把 'yolo' 当作 Operation 时 VS Code 发出警告](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/4x.png)

这已经相当不错了，不过还有一件事没有涉及：给函数的返回值标注类型。通常你希望知道一个函数返回什么，如果能保证它返回的确实是它声称的东西就更好了。我们给计算器函数添加返回值类型 *number*：

```js
type Operation = 'multiply' | 'add' | 'divide';

const calculator = (a: number, b: number, op: Operation): number => { // highlight-line

  if (op === 'multiply') {
    return a * b;
  } else if (op === 'add') {
    return a + b;
  } else if (op === 'divide') {
    if (b === 0) return 'this cannot be done';
    return a / b;
  }
}
```

编译器立刻报错，因为函数在某种情况下返回字符串。解决办法有几种：

可以扩展返回类型，允许字符串值，像这样：

```js
const calculator = (a: number, b: number, op: Operation): number | string =>  {
  // ...
}
```

或者创建一个返回类型，包含两种可能的类型，和 Operation 类型很像：

```js
type Result = string | number;

const calculator = (a: number, b: number, op: Operation): Result =>  {
  // ...
}
```

但现在的问题是：让这个函数返回字符串*真的*合适吗？

当代码可能走到某个数除以 0 的情况时，说明很可能出了严重问题，应当抛出错误，并在调用函数的地方处理它。当你打算返回原本没有预料到的值时，TypeScript 给出的警告能防止你草率决定，帮助你让代码保持预期的行为。

还要考虑一点：尽管我们为参数定义了类型，运行时使用的生成 JavaScript 并不包含类型检查。比如，如果 *Operation* 参数的值来自外部接口，并不能确切保证它是允许的值之一。所以，最好还是加上错误处理，为意外情况做好准备。在这种有多个可接受值、其余意外值都应当报错的情况下，[switch...case](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/switch) 语句比 if...else 更适合我们的代码。

计算器的代码应当大致如下：

```js
type Operation = 'multiply' | 'add' | 'divide';

const calculator = (a: number, b: number, op: Operation) : number => {  // highlight-line
  switch(op) {
    case 'multiply':
      return a * b;
    case 'divide':
      if (b === 0) throw new Error('Can\'t divide by 0!');  // highlight-line
      return a / b;
    case 'add':
      return a + b;
    default:
      throw new Error('Operation is not multiply, add or divide!');  // highlight-line
  }
}

try {
  console.log(calculator(1, 5 , 'divide'));
} catch (error: unknown) {
  let errorMessage = 'Something went wrong: '
  if (error instanceof Error) {
    errorMessage += error.message;
  }
  console.log(errorMessage);
}
```

### 类型收窄

catch 块参数 *error* 的默认类型是 *unknown*。[unknown](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-3-0.html#new-unknown-top-type) 是 TypeScript 第 3 版引入的一种顶层类型，是 *any* 的类型安全版本。任何值都可以赋给 *unknown*，但如果没有类型断言或基于控制流的类型收窄，*unknown* 只能赋给它自身和 *any*。同样，对 *unknown* 值不允许做任何操作，除非先断言或收窄为更具体的类型。

两种可能引发异常的原因（运算符错误或除以零）都会抛出带有错误消息的 [Error](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Error) 对象，我们的程序把消息打印给用户。

如果代码是 JavaScript，只需像下面这样访问 *error* 对象的 [message](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Error/message) 字段就能打印错误消息：

```js
try {
  console.log(calculator(1, 5 , 'divide'));
} catch (error) {
  console.log('Something went wrong: ' + error.message);  // highlight-line
}
```

由于 TypeScript 中 *error* 对象的默认类型是 *unknown*，必须先[收窄](https://www.typescriptlang.org/docs/handbook/2/narrowing.html)类型才能访问该字段：

```ts
try {
  console.log(calculator(1, 5 , 'divide'));
} catch (error: unknown) {
  let errorMessage = 'Something went wrong: '
  // here we can not use error.message
  if (error instanceof Error) { // highlight-line 
    // the type is narrowed and we can refer to error.message
    errorMessage += error.message;  // highlight-line 
  }
  // here we can not use error.message

  console.log(errorMessage);
}
```

这里用 [instanceof](https://www.typescriptlang.org/docs/handbook/2/narrowing.html#instanceof-narrowing) 类型守卫来收窄，它只是收窄类型的众多方法之一。本部分后面还会看到很多其他方法。

### 访问命令行参数

我们写的程序还不错，但如果能用命令行参数，而不是每次算别的东西都得改代码，那肯定更好。

像普通 Node 应用那样访问 *process.argv* 试试看。如果使用较新的 npm 版本（7.0 或更高），不会有问题，但在较旧的环境下就会出错：

![VS Code 报错 cannot find name process，需要安装类型定义](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/5.png)

那么旧环境的问题出在哪里？

### @types/{npm_package}

回到 TypeScript 的基本思想。TypeScript 要求所有全局使用的代码都有类型，项目配置合理时，对你自己的代码也是这样要求的。TypeScript 库本身只包含 TypeScript 包代码的类型定义。为某个库自己编写类型定义是可行的，但很少需要，因为 TypeScript 社区已经替我们写好了！

和 npm 一样，TypeScript 世界也推崇开源代码。社区很活跃，对常用 npm 包的更新和变化持续做出反应。npm 包的类型定义几乎总能找到，所以不必独自为成千上万个依赖逐一创建类型。

通常，现有包的类型可以在 npm 的 *@types* 组织下找到，安装一个以 *@types/* 为前缀、后接包名的 npm 包，就能为项目添加相应类型。例如：

```bash
npm install --save-dev @types/react @types/express @types/lodash @types/jest @types/mongoose
```

诸如此类。*@types/* 由 [Definitely typed](https://github.com/DefinitelyTyped/DefinitelyTyped) 维护，这是一个把所有类型集中维护的社区项目。

有时 npm 包在代码里自带类型，这种情况下就不需要安装对应的 *@types/*。

> **注意**：类型定义只在编译前使用，生产构建中不需要，因此它们应当*始终*放在 package.json 的 devDependencies 中。

全局变量 *process* 由 Node 本身定义，所以它的类型定义来自包 *@types/node*。

从 10.0 版本起，*ts-node* 把 *@types/node* 定义为[对等依赖（peer dependency）](https://docs.npmjs.com/cli/v8/configuring-npm/package-json#peerdependencies)。如果 npm 版本至少为 7.0，项目的对等依赖会由 npm 自动安装。如果你的 npm 较旧，必须显式安装对等依赖：

```shell
npm install --save-dev @types/node
```

安装了包 *@types/node* 后，编译器就不再抱怨变量 *process*。注意，不需要在代码中引入这些类型，装上包就够了！

### 改进项目

接下来，添加 npm 脚本来运行两个程序 *multiplier* 和 *calculator*：

```json
{
  "name": "fs-open",
  "version": "1.0.0",
  "description": "",
  "main": "index.ts",
  "scripts": {
    "ts-node": "ts-node",
    "multiply": "ts-node multiplier.ts", // highlight-line
    "calculate": "ts-node calculator.ts" // highlight-line
  },
  "author": "",
  "license": "ISC",
  "devDependencies": {
    "ts-node": "^10.5.0",
    "typescript": "^4.5.5"
  }
}
```

做如下修改，让乘法器支持命令行参数：

```js
const multiplicator = (a: number, b: number, printText: string) => {
  console.log(printText,  a * b);
}

const a: number = Number(process.argv[2])
const b: number = Number(process.argv[3])
multiplicator(a, b, `Multiplied ${a} and ${b}, the result is:`);
```

可以这样运行它：

```shell
npm run multiply 5 2
```

如果用类型不对的参数运行程序，例如

```shell
npm run multiply 5 lol
```

它会「正常运行」，却给出这样的结果：

```shell
Multiplied 5 and NaN, the result is: NaN
```

原因是 *Number('lol')* 返回 *NaN*，而 *NaN* 的类型实际上是 *number*，所以 TypeScript 无法帮我们避开这种情况。

要防止这种行为，必须校验从命令行传给我们的数据。

（注意，命令行参数从 process.argv[2] 开始，因为下标 0 是 Node 可执行文件路径，下标 1 是脚本路径。）

改进版的乘法器如下：

```js
interface MultiplyValues {
  value1: number;
  value2: number;
}

const parseArguments = (args: string[]): MultiplyValues => {
  if (args.length < 4) throw new Error('Not enough arguments');
  if (args.length > 4) throw new Error('Too many arguments');

  if (!isNaN(Number(args[2])) && !isNaN(Number(args[3]))) {
    return {
      value1: Number(args[2]),
      value2: Number(args[3])
    }
  } else {
    throw new Error('Provided values were not numbers!');
  }
}

const multiplicator = (a: number, b: number, printText: string) => {
  console.log(printText,  a * b);
}

try {
  const { value1, value2 } = parseArguments(process.argv);
  multiplicator(value1, value2, `Multiplied ${value1} and ${value2}, the result is:`);
} catch (error: unknown) {
  let errorMessage = 'Something bad happened.'
  if (error instanceof Error) {
    errorMessage += ' Error: ' + error.message;
  }
  console.log(errorMessage);
}
```

现在运行程序：

```shell
npm run multiply 1 lol
```

会得到一条恰当的错误消息：

```shell
Something bad happened. Error: Provided values were not numbers!
```

代码里做了不少事。最重要的新增部分是函数 _parseArguments_，它保证传给 *multiplicator* 的参数类型正确。如果不正确，就抛出带有说明性错误消息的异常。

这个函数定义里有几处值得注意：

```js
const parseArguments = (args: string[]): MultiplyValues => {
  // ...
}
```

首先，参数 *args* 是一个字符串[数组](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#arrays)。

函数返回值的类型是 *MultiplyValues*，定义如下：

```js
interface MultiplyValues {
  value1: number;
  value2: number;
}
```

这个定义用到了 TypeScript 的 [Interface](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#interfaces) 关键字，它是定义对象应有「形状」的一种方式。在我们这里，返回值显然应当是一个对象，带有 *value1* 和 *value2* 两个属性，二者都应是 number 类型。

### 数组的另一种写法

注意，TypeScript 中[数组](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#arrays)还有另一种语法。除了写

```js
let values: number[];
```

也可以用「泛型语法」写成

```js
let values: Array<number>;
```

本课程主要遵循 Eslint 规则 [array-simple](https://typescript-eslint.io/rules/array-type/#array-simple) 所强制的约定：简单数组用 [] 语法，较复杂的数组用 <> 语法。示例见[这里](https://typescript-eslint.io/rules/array-type/#array-simple)。

<div class="tasks">

### 练习 9.1-9.3

#### 项目设置

练习 9.1-9.7 都在同一个 node 项目里完成。在空目录中用 *npm init* 创建项目，并安装 ts-node 和 typescript 包。另外在目录里创建文件 *tsconfig.json*，内容如下：

```json
{
  "compilerOptions": {
    "noImplicitAny": true,
  }
}
```

编译器选项 [noImplicitAny](https://www.typescriptlang.org/tsconfig#noImplicitAny) 使得所有用到的变量都必须有类型。该选项目前是默认值，但我们可以显式定义它。

#### 9.1 身体质量指数

本练习的代码写在文件 *bmiCalculator.ts* 中。

编写函数 *calculateBmi*，根据给定的身高（厘米）和体重（千克）计算 [BMI](https://en.wikipedia.org/wiki/Body_mass_index)，然后返回与结果相称的消息。

在同一文件中用硬编码参数调用该函数并打印结果。代码

```js
console.log(calculateBmi(180, 74))
```

应当打印下面的消息：

```shell
Normal range
```

创建一个 npm 脚本，用命令 *npm run calculateBmi* 运行该程序。

#### 9.2 运动计算器

本练习的代码写在文件 *exerciseCalculator.ts* 中。

编写函数 *calculateExercises*，计算*每日运动时长*的平均值，与每日*目标时长*比较，并返回包含下列值的对象：

- 天数
- 训练天数
- 原始目标值
- 计算出的平均时长
- 表示是否达标的布尔值
- 一个 1-3 之间的评级，说明时长达成得有多好。评判标准由你自己决定。
- 解释评级的文字，解释内容由你自己编写

每日运动时长以[数组](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#arrays)形式传给函数，数组包含训练周期内每天的运动小时数。例如，某周星期一训练 3 小时、星期二没有训练、星期三 2 小时、星期四 4.5 小时，以此类推，用下面的数组表示：

```js
[3, 0, 2, 4.5, 0, 3, 1]
```

对 Result 对象，你应当创建一个[接口（interface）](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#interfaces)。

如果用参数 *[3, 0, 2, 4.5, 0, 3, 1]* 和 *2* 调用函数，它应返回：

```js
{ 
  periodLength: 7,
  trainingDays: 5,
  success: false,
  rating: 2,
  ratingDescription: 'not too bad but could be better',
  target: 2,
  average: 1.9285714285714286
}
```

创建 npm 脚本 *npm run calculateExercises*，用硬编码值调用该函数。

#### 9.3 命令行

修改前面的练习，使 *bmiCalculator* 和 *exerciseCalculator* 的参数可以作为命令行参数传入。

程序可以这样工作，例如：

```shell
$ npm run calculateBmi 180 91

Overweight
```

以及：

```shell
$ npm run calculateExercises 2 1 0 2 4.5 0 3 1 0 4

{
  periodLength: 9,
  trainingDays: 6,
  success: false,
  rating: 2,
  ratingDescription: 'not too bad but could be better',
  target: 2,
  average: 1.7222222222222223
}
```

在这个例子中，*第一个参数*是目标值。

恰当地处理异常和错误。*exerciseCalculator* 应当接受长度不定的输入。如何收集所有需要的输入，由你自己决定。

有几点需要注意：

如果在其他模块中定义辅助函数，应使用 [JavaScript 模块系统](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Modules)，也就是我们在 React 中用过的那套：用下面的方式导入

```js
import { isNotNumber } from "./utils";
```

以及导出

```js
export const isNotNumber = (argument: any): boolean =>
  isNaN(Number(argument));

export default "this is the default..."
```

另一点提醒：有些出人意料的是，TypeScript 不允许在「块级作用域」（即函数或类之外）中于多个文件里定义同名变量：

![VS Code 显示错误 cannot redeclare block-scoped variable x](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/60new.png)

其实这不完全正确。这条规则只适用于被当作「脚本」处理的文件。不含任何 export 或 import 语句的文件就是脚本。如果文件里有这类语句，它就被当作[模块](https://www.typescriptlang.org/docs/handbook/modules.html)处理，*并且*变量不会定义在块级作用域中。

</div>

### 再谈 tsconfig

到目前为止，我们只用了一条 tsconfig 规则 [noImplicitAny](https://www.typescriptlang.org/tsconfig#noImplicitAny)。用它起步很不错，但现在该更深入地看看这个配置文件了。

如前所述，[tsconfig.json](https://www.typescriptlang.org/docs/handbook/tsconfig-json.html) 文件包含了你希望 TypeScript 在项目中如何工作的全部核心配置。

在 *tsconfig.json* 文件中指定下面的配置：

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,
    "noImplicitAny": true, // highlight-line
    "esModuleInterop": true,
    "moduleResolution": "node"
  }
}
```

不必太在意 *compilerOptions*，后面会更仔细地研究它们。

每项配置的说明可以在 TypeScript 文档、非常好用的 [tsconfig 页面](https://www.typescriptlang.org/tsconfig)，或 tsconfig 的 [schema 定义](http://json.schemastore.org/tsconfig)中找到。可惜后者的排版比前两者稍差。

### 加入 Express

现在情况相当不错。项目已经设置好，里面有两个可执行的计算器。不过我们的目标是学习全栈开发，所以该开始处理一些 HTTP 请求了。

首先安装 Express：

```bash
npm install express
```

然后在 package.json 中添加 *start* 脚本：

```json
{
  // ..
  "scripts": {
    "ts-node": "ts-node",
    "multiply": "ts-node multiplier.ts",
    "calculate": "ts-node calculator.ts",
    "start": "ts-node index.ts" // highlight-line
  },
  // ..
}
```

现在可以创建文件 *index.ts*，在其中编写 HTTP GET 接口地址 *ping*：

```js
const express = require('express');
const app = express();

app.get('/ping', (req, res) => {
  res.send('pong');
});

const PORT = 3003;

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
```

其他部分看起来都没问题，但正如你所料，*app.get* 的参数 *req* 和 *res* 需要类型。仔细看的话，VSCode 还对导入 Express 的方式有意见。在 *require* 下面可以看到一小段黄色虚线。把鼠标悬停在问题上：

![VS Code 提示把 require 改为 import 的警告](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/6.png)

提示内容是 *'require' call may be converted to an import*。我们听从建议，把导入写成下面这样：

```js
import express from 'express';
```

**注意**：VSCode 允许点击 *Quick Fix...* 按钮自动修复问题。留意这些辅助和快速修复；听编辑器的话，通常能让代码更好、更易读。自动修复问题也能节省大量时间。

现在遇到了另一个问题：编译器对这条 import 语句报错。要找出问题所在，编辑器又一次是我们最好的帮手：

![VS Code 报错找不到 express](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/7.png)

我们还没有安装 *express* 的类型。照提示去做，运行：

```bash
npm install --save-dev @types/express
```

现在应该没有错误了。注意，可能需要在编辑器中重新打开文件，VS Code 才能同步。

我们看看发生了什么变化。

把鼠标悬停在 *require* 语句上，可以看到编译器把所有与 express 有关的东西都解释为 *any* 类型。

![VS Code 显示隐式 any 类型的问题](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/8a.png)

而使用 *import* 时，编辑器知道实际的类型：

![VS Code 显示 req 的类型是 Request](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/9x.png)

该用哪种导入语句，取决于被导入包使用的导出方式。

一个好用的经验法则是：先尝试用 *import* 语句导入模块。前端里我们已经用过这种方式。如果 *import* 不行，再试组合方式：*import ... = require('...')*。

强烈建议在[这里](https://www.typescriptlang.org/docs/handbook/modules.html)进一步阅读有关 TypeScript 模块的内容。

代码里还有一个问题：

![VS Code 显示 req 已声明但从未读取](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/9b.png)

这是因为我们在 *tsconfig.json* 中禁止了未使用的参数：

```js
{
  "compilerOptions": {
    "target": "ES2022",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,  // highlight-line
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,
    "noImplicitAny": true,
    "esModuleInterop": true,
    "moduleResolution": "node"
  }
}
```

如果某些库预定义的函数要求声明一个变量，即使根本用不到它，这项配置就可能带来麻烦，这里正是这种情况。幸好，配置层面已经解决了这个问题。再次把鼠标悬停在问题上就能得到解决办法。这次直接点击快速修复按钮即可：

![VS Code 快速修复：给变量加下划线](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/14a.png)

如果实在没法去掉某个未使用的变量，可以在它前面加下划线，告诉编译器：你已经考虑过了，没有别的办法。

我们把变量 *req* 改名为 *_req*。终于可以启动应用了。看起来运行正常：

![浏览器中 /ping 显示 pong](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/11a.png)

为了简化开发，应当启用*自动重载*来改善工作流程。本课程中你已经用过 *nodemon*，而 ts-node 有一个替代品叫 *ts-node-dev*。它只用于开发环境，每次改动都会自动重新编译，所以不需要手动重启应用。

把 *ts-node-dev* 安装为开发依赖：

```bash
npm install --save-dev ts-node-dev
```

在 *package.json* 中添加脚本：

```json
{
  // ...
  "scripts": {
      // ...
      "dev": "ts-node-dev index.ts", // highlight-line
  },
  // ...
}
```

现在运行 *npm run dev*，项目就有了一个可用的、自动重载的开发环境！

<div class="tasks">

### 练习 9.4-9.5

#### 9.4 Express

把 Express 加入依赖，并创建 HTTP GET 接口地址 *hello*，返回 'Hello Full Stack!'

Web 应用在生产模式下用命令 *npm start* 启动，在开发模式下用 *npm run dev* 启动。后者还应当使用 *ts-node-dev* 运行应用。

另外，用下面的内容替换现有的 *tsconfig.json* 文件：

```json
{
  "compilerOptions": {
    "noImplicitAny": true,
    "noImplicitReturns": true,
    "strictNullChecks": true,
    "strictPropertyInitialization": true,
    "strictBindCallApply": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noImplicitThis": true,
    "alwaysStrict": true,
    "esModuleInterop": true,
    "declaration": true,
  }
}
```

确保没有任何错误！

#### 9.5 WebBMI

为 BMI 计算器添加接口地址：向接口地址 *bmi* 发送 HTTP GET 请求，并用[查询字符串参数](https://en.wikipedia.org/wiki/Query_string)指定输入即可使用。例如，要得到身高 180、体重 72 的人的 BMI，URL 是 <http://localhost:3003/bmi?height=180&weight=72>。

响应是如下形式的 JSON：

```js
{
  weight: 72,
  height: 180,
  bmi: "Normal range"
}
```

如何访问查询参数，见 [Express 文档](https://expressjs.com/en/5x/api.html#req.query)。

如果请求的查询参数类型错误或缺失，就返回带有恰当状态码和错误消息的响应：

```js
{
  error: "malformatted parameters"
}
```

不要把计算器代码复制到 *index.ts* 文件中，而应把它做成可以导入到 *index.ts* 的 [TypeScript 模块](https://www.typescriptlang.org/docs/handbook/modules.html)。

为了让 *calculateBmi* 从命令行和接口地址两处都能正确工作，可以考虑在文件 <i>bmiCalculator.ts</i> 中加入判断 *require.main === module*。它检查该模块是否为主模块，也就是判断它是直接从命令行运行（在我们这里是 *npm run calculateBmi*），还是被其他模块（例如 <i>index.ts</i>）导入函数使用。只有当模块是主模块时，解析命令行参数才有意义。如果没有这个条件，通过 *npm start* 或 *npm run dev* 启动应用时，可能会看到参数校验错误。

更多内容见 Node [文档](https://nodejs.org/api/modules.html#accessing-the-main-module)。

</div>

### *any* 的可怕之处

第一批接口地址已经完成，你可能注意到，这些小例子里几乎没有用到任何 TypeScript。仔细检查代码，可以看到其中潜伏着几处危险。

我们给应用添加 HTTP POST 接口地址 *calculate*：

```js
import { calculator } from './calculator';

app.use(express.json());

// ...

app.post('/calculate', (req, res) => {
  const { value1, value2, op } = req.body;

  const result = calculator(value1, value2, op);
  res.send({ result });
});
```

要让它工作，必须给函数 *calculator* 加上 *export*：

```js
export const calculator = (a: number, b: number, op: Operation) : number => {
```

把鼠标悬停在 *calculate* 函数上，可以看到 *calculator* 的类型，尽管代码本身没有写任何类型：

![VS Code 中悬停在函数上显示 calculator 的类型](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/12a21.png)

但是如果悬停在从请求中解析出的值上，问题就来了：

![VS Code 中悬停在传给 calculate 的解析值上，问题在于显示 any](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/13a21.png)

所有变量的类型都是 *any*。这并不意外，毕竟还没有人给它们指定类型。解决办法有好几种，但首先得想想：为什么这样能通过，*any* 类型又是从哪里来的。

在 TypeScript 中，任何没有标注类型、又无法推断出类型的变量，都会隐式地成为 [any](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#any) 类型。any 是一种「通配」类型，代表*任意*类型。忘记给函数标注类型时，经常会让东西隐式地变成 any 类型。

我们也可以显式地把东西标注为 *any*。隐式和显式 any 类型的唯一区别在于代码的样子，编译器并不在意这个区别。

但在程序员眼里，显式写出 *any* 和隐式推断出 *any* 是不一样的。隐式 *any* 类型通常被认为有问题，因为它往往是因为写代码的人忘了指定类型（或懒得指定），这也意味着没有充分发挥 TypeScript 的威力。

正因如此，编译器层面提供了配置规则 [noImplicitAny](https://www.typescriptlang.org/tsconfig#noImplicitAny)，强烈建议始终开启。在极少数确实无法知道变量类型的情况下，应当在代码中显式声明：

```js
const a : any = /* no clue what the type will be! */.
```

我们的例子里已经配置了 *noImplicitAny: true*，那为什么编译器没有抱怨隐式 *any* 类型呢？原因是 Express 的 [Request](https://expressjs.com/en/5x/api.html#req) 对象的 *body* 字段显式地标注为 *any*。Express 用来存放查询参数的 *request.query* 字段也是如此。

如果想限制开发者使用 *any* 类型，该怎么办？幸好除了 *tsconfig.json*，还有别的办法可以强制代码风格：用 *ESlint* 管理代码。我们安装 ESlint 及其 TypeScript 扩展：

```shell
npm install --save-dev eslint @eslint/js @types/eslint__js typescript typescript-eslint
```

我们将配置 ESlint [禁止显式 any](https://github.com/typescript-eslint/typescript-eslint/blob/main/packages/eslint-plugin/docs/rules/no-explicit-any.mdx)。在 *eslint.config.mjs* 中写入下列规则：

```js
import eslint from '@eslint/js';
import tseslint from 'typescript-eslint';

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
  rules: {
    '@typescript-eslint/no-explicit-any': 'error',
  },
});
```

我们再修改 *package.json* 文件，添加一个用于检查文件的 *lint* npm 脚本：

```json
{
  // ...
  "scripts": {
      "start": "ts-node index.ts",
      "dev": "ts-node-dev index.ts",
      "lint": "eslint ." // highlight-line
      //  ...
  },
  // ...
}
```

现在如果尝试定义 *any* 类型的变量，lint 就会报错：

![VS Code 显示 ESlint 抱怨使用了 any 类型](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/13b.png)

[@typescript-eslint](https://github.com/typescript-eslint/typescript-eslint) 有很多专门针对 TypeScript 的 ESlint 规则，但在 TypeScript 项目中也可以使用所有基础的 ESlint 规则。目前我们大概应当采用推荐设置，以后发现想改变某种行为时再逐步调整规则。

除了推荐设置之外，我们还应当熟悉本部分要求的代码风格，并<i>要求每行代码末尾都必须有分号</i>。为此，需要安装并配置 [@stylistic/eslint-plugin](https://eslint.style/packages/default)：

```bash
npm install --save-dev @stylistic/eslint-plugin
```

最终的 *eslint.config.mjs* 如下：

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

缺了不少分号，不过补上很容易。我们还得解决与 *any* 类型有关的 ESlint 问题：

![VS Code 报错：不安全地赋值 any 值](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/50x.png)

为了从请求体中取数据，我们可以（大概也应该）禁用一些 ESlint 规则。

对解构赋值禁用 *@typescript-eslint/no-unsafe-assignment*，并对值调用 [Number](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Number/Number) 构造函数，就差不多够了：

```js
app.post('/calculate', (req, res) => {
  // highlight-start
  // eslint-disable-next-line @typescript-eslint/no-unsafe-assignment
  // highlight-end
  const { value1, value2, op } = req.body;

  const result = calculator(Number(value1), Number(value2), op); // highlight-line
  res.send({ result });
});
```

不过这样还留下一个问题要处理：函数调用中的最后一个参数不安全：

![VS Code 显示把 any 类型的不安全实参传给 Operation 类型的参数](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/51x.png)

可以再禁用一条 ESlint 规则来消除它：

```js
app.post('/calculate', (req, res) => {
  // eslint-disable-next-line @typescript-eslint/no-unsafe-assignment
  const { value1, value2, op } = req.body;

  // highlight-start
  // eslint-disable-next-line @typescript-eslint/no-unsafe-argument
  // highlight-end
  const result = calculator(Number(value1), Number(value2), op);
  res.send({ result });
});
```

现在 ESlint 安静了，但我们完全任由用户摆布。绝对应当对 post 数据做一些校验，数据无效时给出恰当的错误消息：

```js
app.post('/calculate', (req, res) => {
  // eslint-disable-next-line @typescript-eslint/no-unsafe-assignment
  const { value1, value2, op } = req.body;

// highlight-start
  if ( !value1 || isNaN(Number(value1)) ) {
    return res.status(400).send({ error: '...'});
  }
  // highlight-end

  // more validations here...

  // eslint-disable-next-line @typescript-eslint/no-unsafe-argument
  const result = calculator(Number(value1), Number(value2), op);
  return res.send({ result });
});
```

本部分后面会看到一些技巧，说明如何把 *any* 类型的数据（例如应用从用户那里收到的输入）<i>收窄</i>为更具体的类型（如 number）。类型收窄做得恰当，就不再需要让 ESlint 规则闭嘴了。

### 类型断言

使用[类型断言](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#type-assertions)是让 TypeScript 编译器和 Eslint 保持安静的另一个「歪招」。我们在 *calculator.ts* 中导出类型 Operation：

```js
export type Operation = 'multiply' | 'add' | 'divide';
```

现在可以导入这个类型，用类型断言 *as* 告诉 TypeScript 编译器变量是什么类型：

```js
import { calculator, Operation } from './calculator'; // highlight-line

app.post('/calculate', (req, res) => {
  // eslint-disable-next-line @typescript-eslint/no-unsafe-assignment
  const { value1, value2, op } = req.body;

  // validate the data here

  // assert the type
  const operation = op as Operation;  // highlight-line 

  const result = calculator(Number(value1), Number(value2), operation); // highlight-line

  return res.send({ result });
});
```

定义的常量 *operation* 现在是 *Operation* 类型，编译器完全满意，后面的函数调用也不需要让 Eslint 规则闭嘴了。其实这个新变量并不需要，把实参传给函数时就可以做类型断言：

```js
app.post('/calculate', (req, res) => {
  // eslint-disable-next-line @typescript-eslint/no-unsafe-assignment
  const { value1, value2, op } = req.body;

  // validate the data here

  const result = calculator(
    Number(value1), Number(value2), op as Operation // highlight-line
  );

  return res.send({ result });
});
```

使用类型断言（或让 Eslint 规则闭嘴）总是有点风险。它让 TypeScript 编译器撒手不管，编译器只是相信我们开发者知道自己在做什么。如果被断言类型的值实际上<i>不是</i>正确的那种，结果就是运行时错误，所以使用类型断言时，校验数据必须相当小心。

下一章我们会看看[类型收窄](https://www.typescriptlang.org/docs/handbook/2/narrowing.html)，它为给来自外部来源的数据赋予更严格的类型提供了安全得多的办法。

<div class="tasks">

### 练习 9.6-9.7

#### 9.6 Eslint

配置项目使用上述 ESlint 设置，并修复所有警告。

#### 9.7 WebExercises

在应用中为运动计算器添加接口地址。向接口地址 <http://localhost:3003/exercises> 发送 HTTP POST 请求即可使用，请求体中的输入如下：

```js
{
  "daily_exercises": [1, 0, 2, 0, 3, 0, 2.5],
  "target": 2.5
}
```

响应是如下形式的 JSON：

```js
{
    "periodLength": 7,
    "trainingDays": 4,
    "success": false,
    "rating": 1,
    "ratingDescription": "bad",
    "target": 2.5,
    "average": 1.2142857142857142
}
```

如果请求体的格式不对，就返回带有恰当状态码和错误消息的响应。错误消息是

```js
{
  error: "parameters missing"
}
```

或

```js
{
  error: "malformatted parameters"
}
```

具体取决于错误。当输入值类型不对，即不是数字、也无法转换为数字时，返回后者。

在本练习中处理请求体数据时，使用*显式 any* 类型可能会有帮助。我们的 ESlint 配置禁止这样做，但可以在某一行的上一行插入下面的注释，为该行取消这条规则：

```js
// eslint-disable-next-line @typescript-eslint/no-explicit-any
```

你还可能遇到 *no-unsafe-member-access* 和 *no-unsafe-assignment* 这两条规则的麻烦。本练习中可以忽略它们。

注意，要拿到请求体，需要正确的设置；见[第 3 部分](https://fullstackopen.com/en/part3/node_js_and_express#receiving-data)。

</div>
