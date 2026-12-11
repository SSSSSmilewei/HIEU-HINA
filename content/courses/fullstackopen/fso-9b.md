> 本页是 Full Stack Open 官方教材（© University of Helsinki，CC BY-NC-SA 3.0）对应章节的官方中文翻译，按原样收录，仅供本校内部非商业学习交流；右侧/下方英文为同一章节的官方英文原文。

在简单介绍了TypeScript的主要原理后，我们现在准备开始成为FullStack TypeScript开发者的旅程。

我们不会给你一个关于TypeScript所有方面的彻底介绍，而是在这一部分重点介绍用TypeScript开发Express后端或React前端时最常见的问题。

除了语言特性，我们还将着重强调工具的使用。

### Setting things up

在你选择的编辑器中安装TypeScript支持。[Visual Studio Code](https://code.visualstudio.com/)可以与TypeScript原生工作。

如前所述，TypeScript代码本身是不可执行的。它必须首先被编译成可执行的JavaScript。

当TypeScript被编译成JavaScript时，代码就会成为类型清除的对象。这意味着类型注释、接口、类型别名和其他类型系统结构被移除，结果是纯粹的可运行的JavaScript。

在生产环境中，编译的需要往往意味着你必须设置一个 "构建步骤"。在构建步骤中，所有的TypeScript代码都被编译成一个单独的文件夹中的JavaScript，然后生产环境从该文件夹中运行代码。在开发环境中，为了能更快地看到所产生的变化，利用实时编译和自动重载往往更方便。

让我们开始编写我们的第一个TypeScript应用。为了保持简单，让我们从使用npm包[ts-node](https://github.com/TypeStrong/ts-node)开始。它可以立即编译并执行指定的TypeScript文件，因此不需要单独的编译步骤。

你可以通过运行<i>ts-node</i>和官方的<i>typescript</i>包全局安装。
```
npm install -g ts-node typescript
```

如果你不能或不想安装全局包，你可以创建一个具有所需依赖性的npm项目并在其中运行你的脚本。

我们也将采取这种方法。

正如我们在[第三章节](https://fullstackopen.com/en/part3)中所记得的，一个npm项目是通过在一个空目录中运行命令<i>npm init</i>来设置的。然后，我们可以通过运行

```
npm install --save-dev ts-node typescript
```

并在package.json中设置<i>scripts</i>。

```json
{
  // ..
  "scripts": {
    "ts-node": "ts-node" // highlight-line
  },
  // ..
}
```

你现在可以通过运行<i>npm run ts-node</i>在这个目录中使用<i>ts-node</i>。注意，如果你通过package.json使用ts-node，脚本的所有命令行参数需要以<i>--</i>为前缀。因此，如果你想用<i>ts-node</i>运行file.ts，整个命令是。

```shell
npm run ts-node -- file.ts
```

值得一提的是，TypeScript还提供了一个在线游乐场，在那里你可以快速尝试TypeScript代码，并立即看到产生的JavaScript和可能的编译错误。你可以访问TypeScript's official playground [here](https://www.typescriptlang.org/play/index.html)。

**NB:** 游戏场可能包含与你的本地环境不同的tsconfig规则（将在后面介绍），这就是为什么你可能在那里看到与你的本地环境不同的警告。Playground's tsconfig可以通过config下拉菜单进行修改。

#### A note about the coding style

JavaScript本身是一种相当宽松的语言，事情往往可以用多种不同的方式完成。例如，我们有命名与匿名函数，使用const和let或var，以及使用<i>分笔记</i>。这部分课程与其他课程的不同之处在于使用分号。这不是TypeScript特有的模式，而是在创建任何类型的JavaScript项目时采取的一般编码风格决定。是否使用它们通常由程序员自己决定，但由于它被期望使一个人的编码习惯适应现有的代码库，你被期望使用分号并适应这部分练习的编码风格。与课程的其他部分相比，这一部分还有一些其他的编码风格差异，例如，在目录命名惯例方面。

让我们为项目添加一个配置文件_tsconfig.json_，内容如下。

```js
{
  "compilerOptions":{
    "noImplicitAny": false
  }
}
```

<i>tsconfig.json</i>文件用于定义TypeScript编译器应该如何解释代码，编译器应该如何严格工作，哪些文件需要观察或忽略，以及[很多很多](https://www.typescriptlang.org/docs/handbook/tsconfig-json.html)。

现在我们将只使用编译器选项[noImplicitAny](https://www.typescriptlang.org/tsconfig#noImplicitAny)，它不要求对所有使用的变量都有类型。

让我们从创建一个简单的乘法器开始。它看起来和JavaScript中的一模一样。

```js
const multiplicator = (a, b, printText) => {
  console.log(printText,  a * b);
}

multiplicator(2, 4, 'Multiplied numbers 2 and 4, the result is:');
```

正如你所看到的，这仍然是普通的基本JavaScript，没有额外的TS功能。它用<i>npm run ts-node -- multiplier.ts</i>很好地编译和运行，就像用Node一样。

但是如果我们最终向乘法器函数传递了错误的<i>类型</i>参数，会发生什么？

我们来试试吧!

```js
const multiplicator = (a, b, printText) => {
  console.log(printText,  a * b);
}

multiplicator('how about a string?', 4, 'Multiplied a string and 4, the result is:');

```

现在当我们运行这段代码时，输出是。<i>将一个字符串和4相乘，结果是。NaN</i>。

如果语言本身能够防止我们陷入这样的情况，那不是很好吗？

这就是我们看到TypeScript的第一个好处的地方。  让我们为参数添加类型，看看它能给我们带来什么。

TypeScript原生支持多种类型，包括<i>number</i>、<i>string</i>和<i>Array</i>。请看全面的列表[这里](https://www.typescriptlang.org/docs/handbook/basic-types.html)。更复杂的自定义类型也可以被创建。

我们函数的前两个参数是[数字](http://www.typescriptlang.org/docs/handbook/basic-types.html#number)类型，最后一个是[字符串](http://www.typescriptlang.org/docs/handbook/basic-types.html#string)。

```js
const multiplicator = (a: number, b: number, printText: string) => {
  console.log(printText,  a * b);
}

multiplicator('how about a string?', 4, 'Multiplied a string and 4, the result is:');
```

现在的代码不再是有效的JavaScript，而是事实上的TypeScript。当我们试图运行这段代码时，我们注意到它并没有被编译。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/2a.png)

TypeScript编辑器支持的最好的一点是，你甚至不一定需要运行代码就能看到问题。

VSCode插件是如此高效，以至于当你试图使用一个不正确的类型时，它会立即通知你。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/2.png)

### Creating your first own types

让我们把我们的乘法器扩展成一个稍微通用的计算器，同时支持加法和除法。这个计算器应该接受三个参数：两个数字和操作，要么是<i>multiply</i>, <i>add</i>或者<i>divide</i>，告诉它如何处理这些数字。

在JavaScript中，代码将需要额外的验证，以确保最后一个参数确实是一个字符串。TypeScript提供了一种为输入定义特定类型的方法，它确切地描述了什么类型的输入是可接受的。在此基础上，TypeScript还可以在编辑器级别显示已接受的值的信息。

我们可以使用TypeScript本地关键字<i>type</i>创建一个<i>type</i>。让我们来描述我们的类型<i>Operation</i>。

```js
type Operation = 'multiply' | 'add' | 'divide';
```

现在，<i>Operation</i>类型只接受三种输入；正是我们想要的三个字符串。

使用OR运算符_|_，我们可以通过创建一个[联合类型](https://www.typescriptlang.org/docs/handbook/advanced-types.html#union-types)来定义一个变量，接受多个值。

在这个例子中，我们使用了精确的字符串（在技术术语中，被称为[字符串字面类型](http://www.typescriptlang.org/docs/handbook/advanced-types.html#string-literal-types)），但是通过联合，你也可以让编译器同时接受字符串和数字。_string | number_。

<i>type</i>关键字为一个类型定义了一个新的名字。[一个类型的别名](https://www.typescriptlang.org/docs/handbook/advanced-types.html#type-aliases)。由于定义的类型是三个可能的值的联合体，给它一个具有代表性的名字的别名是很方便的。

我们现在来看看我们的计算器。

```js
type Operation = 'multiply' | 'add' | 'divide';

const calculator = (a: number, b: number, op : Operation) => {
  if (op === 'multiply') {
    return a * b;
  } else if (op === 'add') {
    return a + b;
  } else if (op === 'divide') {
    if (b === 0) return 'can't divide by 0!';
    return a / b;
  }
}
```

现在，当我们把鼠标悬停在计算器函数中的<i>操作</i>类型上面时，我们可以立即看到关于如何处理它的建议。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/3.png)

如果我们试图使用一个不在<i>操作</i>类型内的值，我们会得到熟悉的红色警告信号和来自编辑器的额外信息。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/4x.png)

这已经很不错了，但我们还没有触及的一件事是输入函数的返回值。通常情况下，你想知道一个函数的返回值，如果能保证它确实返回了它所说的东西，那就更好了。让我们在计算器函数中添加一个返回值<i>number</i>。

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

编译器会直接产生警告，因为在一种情况下，该函数会返回一个字符串。有几种方法可以解决这个问题。我们可以扩展返回类型以允许字符串值，像这样。

```js
const calculator = (a: number, b: number, op: Operation): number | string =>  {
  // ...
}
```

或者我们可以创建一个返回类型，其中包括两种可能的类型，就像我们的操作类型。

```js
type Result = string | number;

const calculator = (a: number, b: number, op: Operation): Result =>  {
  // ...
}
```

但现在的问题是，这个函数是否真的可以返回一个字符串？

当你的代码最终会出现某样东西被0整除的情况时，可能是出了很大的问题，应该在调用函数的地方抛出一个错误并加以处理。

当你决定返回你原本不期望的值时，你从TypeScript中看到的警告会阻止你做出仓促的决定，并帮助你保持你的代码按预期运行。

还有一件事要考虑，即使我们已经为我们的参数定义了类型，在运行时使用的生成的JavaScript并不包含类型检查。

因此，比如说，如果<i>operation</i>参数的值来自于一个外部接口，就不能明确保证它是允许的值之一。因此，最好还是包括错误处理，并准备好应对意外情况的发生。

在这种情况下，当有多个可能接受的值，并且所有意外的值都应该导致一个错误，[switch...case](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/switch)语句比我们代码中的if...else更适合。

我们计算器的代码实际上应该是这样的。

```js
type Operation = 'multiply' | 'add' | 'divide';

type Result = number;  // highlight-line

const calculator = (a: number, b: number, op: Operation) : Result => {  // highlight-line
  switch(op) {
    case 'multiply':
      return a * b;
    case 'divide':
      if (b === 0) throw new Error('Can't divide by 0!');  // highlight-line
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
  let errorMessage = 'Something went wrong.'
  if (error instanceof Error) {
    errorMessage += ' Error: ' + error.message;
  }
  console.log(errorMessage);
}
```

从TypeScript 4.0开始，<i>catch</i>块允许你指定捕获子句变量的类型。在4.4之前，所有的<i>catch</i>子句变量都是<i>any</i>类型。然而，随着4.4版本的发布，默认类型为<i>unknown</i>。[未知](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-3-0.html#new-unknown-top-type)是一种顶层类型，在TypeScript第3版中被引入，成为<i>any</i>的类型安全对应物。任何东西都可以赋值给<i>unknown</i>，但是<i>unknown</i>除了它自己和<i>any</i>之外，如果没有类型断言或基于控制流的缩小，则不能赋值给任何东西。同样地，如果不首先断言或缩小到一个更具体的类型，就不允许对<i>unknown</i>进行操作。

我们写的程序还不错，但如果我们能使用命令行参数，而不是总是要改变代码来计算不同的东西，那肯定会更好。

让我们试试吧，就像在普通的Node应用中那样，通过访问<i>process.argv</i>。如果你使用的是最新的npm版本（7.0或更高版本），就不会有问题，但如果是旧的设置，就不太对劲了。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/5.png)

那么，在旧的设置中，问题出在哪里？

### @types/{npm_package}

让我们回到TypeScript的基本理念。TypeScript希望所有全局使用的代码都是类型化的，当你的项目有一个合理的配置时，它对你自己的代码也是如此。TypeScript库本身只包含TypeScript包的代码类型。你可以为一个库编写自己的类型，但这几乎是不需要的--因为TypeScript社区已经为我们做了这个工作

与npm一样，TypeScript世界也在庆祝开源代码。社区很活跃，不断对常用的npm包的更新和变化做出反应。你几乎总能找到npm包的类型，所以你不必单独为你的成千上万的依赖创建类型。

通常，现有软件包的类型可以从npm内部的<i>@types</i>组织中找到，你可以通过安装一个带有@types/前缀的软件包名称的npm包将相关类型添加到你的项目中。比如说<i>npm install --save-dev @types/react @types/express @types/lodash @types/jest @types/mongoose</i>等等，等等。<i>@types/*</i>由[Definitely typed](http://definitelytyped.org/)维护，这是一个社区项目，目的是在一个地方维护所有的类型。

有时，一个npm包也可以在代码中包含它的类型，在这种情况下，安装相应的<i>@types/*</i>就没有必要。

> **NB:** 由于类型只在编译前使用，所以在生产构建中不需要类型，它们应该<i>总是</i>在package.json的devDependencies中。

由于全局变量<i>process</i>是由Node本身定义的，我们从包<i>@types/node</i>中获得其类型。

从10.0版本开始，<i>ts-node</i>已经将<i>@types/node</i>定义为一个[对等依赖](https://docs.npmjs.com/cli/v8/configuring-npm/package-json#peerdependencies)。如果npm的版本至少是7.0，那么一个项目的对等依赖就会自动被npm安装。如果你有一个更老的npm，同行依赖必须明确安装。

```shell
npm install --save-dev @types/node
```

当包@types/node被安装时，编译器不会产生警告变量<i>process</i>。请注意，不需要在代码中要求类型，安装包就足够了!

### Improving the project

接下来，让我们添加npm脚本来运行我们的两个程序<i>multiplier</i>和<i>calculator</i>。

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

我们可以通过以下改动让乘法器使用命令行参数工作。

```js
const multiplicator = (a: number, b: number, printText: string) => {
  console.log(printText,  a * b);
}

const a: number = Number(process.argv[2])
const b: number = Number(process.argv[3])
multiplicator(a, b, `Multiplied ${a} and ${b}, the result is:`);
```

而且我们可以用以下方式运行它。

```shell
npm run multiply 5 2
```

如果程序运行时的参数类型不对，比如说

```shell
npm run multiply 5 lol
```

它 "工作 "了，但给我们的答案是。

```shell
Multiplied 5 and NaN, the result is: NaN
```

其原因是，<i>Number("lol")</i>返回<i>NaN</i>。

这实际上是<i>number</i>类型，所以TypeScript没有能力将我们从这种情况下拯救出来。

为了防止这种行为，我们必须验证从命令行给我们的数据。

乘法器的改进版如下所示：

```js
interface MultiplyValues {
  value1: number;
  value2: number;
}

const parseArguments = (args: Array<string>): MultiplyValues => {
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

当我们现在运行这个程序时。

```shell
npm run multiply 1 lol
```

我们会得到一个合适的错误信息。

```shell
Something bad happened. Error: Provided values were not numbers!
```

函数<i>parseArguments</i>的定义有几个有趣的地方。

```js
const parseArguments = (args: Array<string>): MultiplyValues => {
  // ...
}
```

首先，参数<i>args</i>是一个字符串的[数组](http://www.typescriptlang.org/docs/handbook/basic-types.html#array)。返回值的类型是<i>MultiplyValues</i>，其定义如下。

```js
interface MultiplyValues {
  value1: number;
  value2: number;
}
```

这个定义利用了TypeScript的[Interface](http://www.typescriptlang.org/docs/handbook/interfaces.html)关键字，这是定义一个对象应该具有的 "形状 "的一种方式。

在我们的例子中，很明显，返回值应该是一个具有两个属性<i>value1</i>和<i>value2</i>的对象，它们都应该是数字类型。

<div class="tasks">

### Exercises 9.1.-9.3.

#### setup

练习9.1.-9.7.都将在同一个节点项目中进行。用<i>npm init</i>在一个空目录下创建项目，并安装ts-node和typescript包。同时在该目录下创建文件<i>tsconfig.json</i>，内容如下。

```json
{
  "compilerOptions": {
    "noImplicitAny": true,
  }
}
```

编译器选项[noImplicitAny](https://www.typescriptlang.org/tsconfig#noImplicitAny)，使所有使用的变量都必须有类型，实际上目前是默认的，但我们还是要明确定义它。

#### 9.1 Body mass index

在文件<i>bmiCalculator.ts</i>中创建本练习的代码。

编写一个函数<i>calculateBmi</i>，根据给定的身高（厘米）和体重（公斤）计算[BMI](https://en.wikipedia.org/wiki/Body_mass_index)，然后返回一个适合该结果的信息。

在同一文件中用硬编码的参数调用该函数，并打印出结果。该代码

```js
console.log(calculateBmi(180, 74))
```

应该打印出以下信息。

```shell
Normal (healthy weight)
```

创建一个npm脚本，用命令<i>npm run calculateBmi</i>来运行程序。

#### 9.2 Exercise calculator

在文件<i>exerciseCalculator.ts</i>中创建这个练习的代码。

编写一个函数<i>calculateExercises</i>，计算<i>每日运动时间的平均时间</i>，并将其与每日运动时间的<i>目标量</i>进行比较，并返回一个包括以下数值的对象。

- 天数

- 训练日的数量

- 原始目标值

- 计算出的平均时间

- 描述是否达到目标的布尔值

- 数字1-3之间的评分，说明时间达到的程度。你可以自己决定这个指标。

- 一个解释评级的文本值

每天的运动时间是以一个[数组](https://www.typescriptlang.org/docs/handbook/basic-types.html#array)的形式提供给函数的，其中包含训练期间每天的运动时间。例如，一个星期中，星期一有3小时的训练，星期二没有，星期三有2小时，星期四有4.5小时，以此类推，将用以下数组表示。

```js
[3, 0, 2, 4.5, 0, 3, 1]
```

对于结果对象，你应该创建一个[接口](https://www.typescriptlang.org/docs/handbook/interfaces.html)。

如果你用参数<i>[3, 0, 2, 4.5, 0, 3, 1]</i>和<i>2</i>调用该函数，它应该返回。

```js
{ periodLength: 7,
  trainingDays: 5,
  success: false,
  rating: 2,
  ratingDescription: 'not too bad but could be better',
  target: 2,
  average: 1.9285714285714286 }
```

创建一个npm脚本，<i>npm run calculateExercises</i>，用硬编码的值来调用这个函数。

#### 9.3 Command line

修改前面的练习，以便你可以把<i>bmiCalculator</i>和<i>exerciseCalculator</i>的参数作为命令行参数。

你的程序可以工作，例如，如下所示。

```shell
$ npm run calculateBmi 180 91

Overweight
```

和。

```shell
$ npm run calculateExercises 2 1 0 2 4.5 0 3 1 0 4

{ periodLength: 9,
  trainingDays: 6,
  success: false,
  rating: 2,
  ratingDescription: 'not too bad but could be better',
  target: 2,
  average: 1.7222222222222223 }
```

在这个例子中，<i>第一个参数</i>是目标值。

适当地处理异常和错误。exerciseCalculator应该接受不同长度的输入。自己决定你如何设法收集所有需要的输入。

</div>

### More about tsconfig

到目前为止，我们只使用了一条tsconfig规则[noImplicitAny](https://www.typescriptlang.org/tsconfig#noImplicitAny)。这是一个很好的开始，但现在是时候深入研究一下配置文件了。

如前所述，[tsconfig.json](https://www.typescriptlang.org/docs/handbook/tsconfig-json.html)文件包含了你希望TypeScript在你的项目中如何工作的所有核心配置。

让我们在我们的<i>tsconfig.json</i>文件中指定以下配置。

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,
    "esModuleInterop": true,
    "moduleResolution": "node"
  }
}
```

不要太担心<i>compilerOptions</i>；它们将在以后被仔细检查。

你可以从TypeScript文档中找到每个配置的解释，或者从非常方便的[tsconfig页面](https://www.staging-typescript.org/tsconfig)，或者从tsconfig[模式定义](http://json.schemastore.org/tsconfig)，不幸的是它的格式比前两个选项要差一点。

### Adding Express to the mix

现在，我们处于一个相当好的位置。我们的项目已经设置好了，而且我们有两个可执行的计算器在里面。

然而，由于我们的目标是学习FullStack开发，现在是时候开始处理一些HTTP请求了。

让我们从安装Express开始。

```
npm install express
```

然后在package.json中添加<i>start</i>脚本。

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

现在我们可以创建文件<i>index.ts</i>，并将HTTP GET <i>ping</i>端点写入其中。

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

其他一切似乎都工作得很好，但是，正如你所期望的，<i>app.get</i>的<i>req</i>和<i>res</i>参数需要输入。如果你仔细观察，VSCode也在产生警告关于导入Express的一些问题。你可以看到在<i>require</i>下面有一条黄色的短线点。让我们把目光停留在这个问题上。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/6.png)

投诉的内容是：<i>"require"的调用可能被转换为导入</i>。让我们听从建议，把导入写成下面的样子。

```js
import express from 'express';
```

**nb**:VSCode为你提供了一种可能性，通过点击<i>Quick Fix...</i>按钮自动修复这些问题。请留意这些助手/快速修复；听从你的编辑器通常会使你的代码更好，更容易阅读。对问题的自动修复也可以是一个主要的时间节省者。

现在我们遇到了另一个问题，编译器产生警告导入语句的问题。

再一次，当试图找出问题所在时，编辑器是我们最好的朋友。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/7.png)

我们还没有为<i>express</i>安装类型。

让我们按建议做并运行。

```
npm install --save-dev @types/express
```

再也没有错误了!让我们来看看有什么变化。

当我们把目光停留在<i>require</i>语句上时，我们可以看到编译器把所有与表达有关的东西都解释为<i>any</i>类型。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/8a.png)

而当我们使用<i>import</i>时，编辑器知道实际类型。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/9x.png)

使用哪种导入语句取决于导入包中使用的导出方法。

一个好的经验法则是先尝试用<i>import</i>语句导入一个模块。我们总是在<i>前端</i>中使用这种方法。

如果 <i>import</i> 不起作用，请尝试使用组合方法。<i>import ... = require(''...')</i>。

我们强烈建议你阅读更多关于TypeScript模块的信息[这里](https://www.typescriptlang.org/docs/handbook/modules.html)。

这段代码还有一个问题。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/9b.png)

这是因为我们在<i>tsconfig.json</i>中禁止了未使用的参数。

```js
{
  "compilerOptions": {
    "target": "ES2020",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true, // highlight-line
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,
    "esModuleInterop": true
  }
}
```

如果你有库中的预定义函数，需要声明一个变量，即使它根本没有被使用，这种配置可能会产生问题，这里就是这样。

幸运的是，这个问题已经在配置层面得到了解决。

再一次将鼠标悬停在这个问题上，我们得到了一个解决方案。这一次我们可以直接点击快速修复按钮。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/14a.png)

如果绝对不可能摆脱一个未使用的变量，你可以在它前面加上一个下划线，通知编译器你已经考虑过了，你也无能为力。

我们把<i>req</i>变量重命名为<i>_req</i>。最后我们准备启动应用。它似乎工作得很好。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/11a.png)

为了简化开发，我们应该启用<i>自动重载</i>来改善我们的工作流程。在本课程中，你已经使用了<i>nodemon</i>，但是ts-node有一个替代品，叫做<i>ts-node-dev</i>。它只适用于开发环境，在每次修改时都会进行重新编译，所以重新启动应用是不必要的。

让我们把<i>ts-note-dev</i>安装到我们的开发依赖项中。

```
npm install --save-dev ts-node-dev
```

在<i>package.json</i>中添加一个脚本。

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

现在，通过运行<i>npm run dev</i>，我们的项目有了一个可以工作的、自动重载的开发环境!

<div class="tasks">

### Exercises 9.4.-9.5.

#### 9.4 Express

将Express添加到你的依赖项中，并创建一个HTTP GET端点 <i>hello</i>，回答''Hello Full Stack!

网络应用应该在生产模式下用<i>npm start</i>命令启动，在开发模式下用<i>npm run dev</i>命令启动。后者也应该使用<i>ts-node-dev</i>来运行该应用。

把你现有的<i>tsconfig.json</i>文件也替换成以下内容。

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

确保没有任何错误!

#### 9.5 WebBMI

添加一个BMI计算器的端点，可以通过对端点<i>bmi</i>进行HTTP GET请求，并用[查询字符串参数](https://en.wikipedia.org/wiki/Query_string)指定输入。例如，要得到一个身高180，体重72的人的BMI，网址是http://localhost:3002/bmi?height=180&weight=72。

响应是一个json格式的文件。

```js
{
  weight: 72,
  height: 180,
  bmi: "Normal (healthy weight)"
}
```

关于如何访问查询参数的信息，请参见[Express文档](http://expressjs.com/en/5x/api.html#req.query)。

如果请求的查询参数类型错误或丢失，将给出一个带有适当状态代码和错误信息的响应。

```js
{
  error: "malformatted parameters"
}
```

不要把计算器代码复制到文件<i>index.ts</i>；相反，把它变成一个[TypeScript模块](https://www.typescriptlang.org/docs/handbook/modules.html)，可以在<i>index.ts</i>中导入。

</div>

### The horrors of <i>any</i>

现在我们已经完成了第一个端点，你可能注意到我们在这些小例子中几乎没有使用任何TypeScript。当仔细检查代码时，我们可以看到有一些危险潜伏在那里。

让我们把HTTP POST端点<i>calculate</i>添加到我们的应用。

```js
import { calculator } from './calculator';

// ...

app.post('/calculate', (req, res) => {
  const { value1, value2, op } = req.body;

  const result = calculator(value1, value2, op);
  res.send(result);
});

```

当你把鼠标悬停在<i>calculate</i>函数上时，你可以看到<i>calculator</i>的打字，尽管代码本身并不包含任何打字。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/12a21.png)

但是如果你把鼠标悬停在从请求中解析出来的值上，就会出现一个问题。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/13a21.png)

所有的变量都有<i>any</i>类型。这并不令人惊讶，因为还没有人给他们一个类型。有几种方法可以解决这个问题，但首先，我们必须考虑为什么会接受这个问题，以及类型<i>any</i>是怎么来的。

在TypeScript中，每一个没有类型的变量，其类型不能被隐式推断出来，就变成了类型[any](http://www.typescriptlang.org/docs/handbook/basic-types.html#any)。Any是一种 "通配符 "类型，字面意思是代表<i>whatever</i>类型。

当人们忘记对函数进行类型化时，事情就会经常变成隐含的任何类型。

我们也可以显式地给事物输入<i>any</i>。隐式和显式任意类型之间的唯一区别是代码的外观；编译器并不关心这种区别。

然而，当<i>any</i>被显式执行时，程序员看到的代码与隐式推断时不同。

隐式的<i>any</i>类型通常被认为是有问题的，因为它经常是由于程序员忘记了分配类型（或者懒得分配），而且它也意味着TypeScript的全部功能没有被正确利用。

这就是为什么配置规则[noImplicitAny](https://www.typescriptlang.org/v2/en/tsconfig#noImplicitAny)存在于编译器级别，并且强烈建议在任何时候都保持它。

在少数情况下，当你真的不知道一个变量的类型是什么时，你应该在代码中明确说明。

```js
const a : any = /* no clue what the type will be! */.
```

我们已经在我们的例子中配置了<i>noImplicitAny</i>，那么为什么编译器没有产生警告隐含的<i>any</i>类型？

原因是express [Request](https://expressjs.com/en/5x/api.html#req)对象的<i>query</i>字段是明确的类型<i>any</i>。我们用来向应用发布数据的<i>request.body</i>字段也是如此。

如果我们想阻止开发者使用<i>any</i>类型呢？幸运的是，除了<i>tsconfig.json</i>，我们还有其他方法来强制执行编码风格。我们可以做的是使用<i>eslint</i>来管理

我们的代码。

让我们安装eslint和它的TypeScript扩展。

```shell
npm install --save-dev eslint @typescript-eslint/eslint-plugin @typescript-eslint/parser
```

我们将把eslint配置为[disallow explicit any]( https://github.com/typescript-eslint/typescript-eslint/blob/master/packages/eslint-plugin/docs/rules/no-explicit-any.md)。在<i>.eslintrc</i>中写入以下规则。

```json
{
  "parser": "@typescript-eslint/parser",
  "parserOptions": {
    "ecmaVersion": 11,
    "sourceType": "module"
  },
  "plugins": ["@typescript-eslint"],
  "rules": {
    "@typescript-eslint/no-explicit-any": 2 // highlight-line
  }
}
```

(新版本的eslint默认有这个规则，所以你不一定需要单独添加它。)

让我们也设置一个<i>lint</i> npm脚本，通过修改<i>package.json</i>文件来检查扩展名为<i>.ts</i>的文件。

```json
{
  // ...
  "scripts": {
      "start": "ts-node index.ts",
      "dev": "ts-node-dev index.ts",
      "lint": "eslint --ext .ts ." // highlight-line
      //  ...
  },
  // ...
}
```

现在如果我们试图定义一个<i>any</i>类型的变量，lint会产生警告。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/13b.png)

[@typescript-eslint](https://github.com/typescript-eslint/typescript-eslint)有很多TypeScript专用的eslint规则，但你也可以在TypeScript项目中使用所有基本的eslint规则。

现在，我们也许应该使用推荐的设置，当我们发现我们想改变行为的时候，我们会在进行中修改规则。

在推荐设置的基础上，我们应该尽量熟悉这部分所要求的编码风格，<i>将每行代码末尾的分号设置为必填项</i>。

所以我们将使用下面的<i>.eslintrc</i>。

```json
{
  "extends": [
    "eslint:recommended",
    "plugin:@typescript-eslint/recommended",
    "plugin:@typescript-eslint/recommended-requiring-type-checking"
  ],
  "plugins": ["@typescript-eslint"],
  "env": {
    "node": true,
    "es6": true
  },
  "rules": {
    "@typescript-eslint/semi": ["error"],
    "@typescript-eslint/explicit-function-return-type": "off",
    "@typescript-eslint/explicit-module-boundary-types": "off",
    "@typescript-eslint/restrict-template-expressions": "off",
    "@typescript-eslint/restrict-plus-operands": "off",
    "@typescript-eslint/no-unused-vars": [
      "error",
      { "argsIgnorePattern": "^_" }
    ],
    "no-case-declarations": "off"
  },
  "parser": "@typescript-eslint/parser",
  "parserOptions": {
    "project": "./tsconfig.json"
  }
}
```

少了不少分号，但这些很容易添加。我们还必须解决ESlint中关于_any_类型的问题。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/50x.png)

我们可以而且应该禁用一些ESlint规则来从请求体中获取数据。

禁用<i>@typescript-eslint/no-unsafe-assignment</i>的destructuring赋值就差不多了。

```js
app.post('/calculate', (req, res) => {
  // highlight-start
  // eslint-disable-next-line @typescript-eslint/no-unsafe-assignment
  // highlight-end
  const { value1, value2, op } = req.body;

  const result = calculator(Number(value1), Number(value2), op);
  res.send(result);
});
```

然而这仍然有一个问题需要处理，函数调用中的最后一个参数是不安全的。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/51x.png)

我们可以禁用另一条ESlint规则来解决这个问题。

```js
app.post('/calculate', (req, res) => {
  // eslint-disable-next-line @typescript-eslint/no-unsafe-assignment
  const { value1, value2, op } = req.body;

  // highlight-start
  // eslint-disable-next-line @typescript-eslint/no-unsafe-argument
  // highlight-end
  const result = calculator(Number(value1), Number(value2), op);
  res.send(result);
});
```

我们现在得到了ESlint的沉默，但我们完全受用户的摆布。我们肯定应该对帖子的数据进行一些验证，如果数据无效，就给出一个适当的错误信息。

```js
app.post('/calculate', (req, res) => {
  // eslint-disable-next-line @typescript-eslint/no-unsafe-assignment
  const { value1, value2, op } = req.body;

// highlight-start
  if ( !value1 || isNaN(Number(value1))) {
    return res.send({ error: '...'}).status(400);
  }
  // highlight-end

  // more validations here...

  // eslint-disable-next-line @typescript-eslint/no-unsafe-argument
  const result = calculator(Number(value1), Number(value2), op);
  return res.send(result);
});
```

<div class="tasks">

### Exercises 9.6.-9.7.

#### 9.6 Eslint

配置你的项目以使用上述eslint设置并修复所有的警告。

#### 9.7 WebExercises

在你的应用中为练习计算器添加一个端点。它应该通过对端点<i>exercises</i>做HTTP POST请求，并在请求体中输入。

```js
{
  "daily_exercises": [1, 0, 2, 0, 3, 0, 2.5],
  "target": 2.5
}
```

响应是一个如下形式的json。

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

如果请求体的形式不对，会给出一个带有适当状态码和错误信息的响应。该错误信息是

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

取决于错误。如果输入值没有正确的类型，即它们不是数字或可转换为数字，则会发生后者。

在这个练习中，你可能会发现在处理请求体中的数据时使用<i>explicit any</i>类型是有好处的。我们的eslint配置阻止了这一点，但是你可以通过在前一行插入以下注释来为某一行取消这一规则。

```js
// eslint-disable-next-line @typescript-eslint/no-explicit-any
```

你也可能遇到规则<i>no-unsafe-member-access</i>和<i>no-unsafe-assignment</i>的麻烦。在这个练习中，这些规则可以被忽略。

注意，你需要有一个正确的设置，以便掌握请求体；见[第三章节](https://fullstackopen.com/en/part3/node_js_and_express#receiving-data)。

</div>
