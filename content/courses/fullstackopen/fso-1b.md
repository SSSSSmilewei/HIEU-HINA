> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

在本课程中，除了 Web 开发以外，我们还有一个目标，也是一个需要：学会足够多的 JavaScript。

JavaScript 在过去几年里发展迅速，本课程使用较新版本里的特性。JavaScript 标准的正式名称是 [ECMAScript](https://en.wikipedia.org/wiki/ECMAScript)。目前最新的版本是 2025 年 6 月发布的 [ECMAScript®2025](https://www.ecma-international.org/ecma-262/)，也叫 ES16。

浏览器还没有支持 JavaScript 的全部最新特性。正因如此，很多在浏览器里运行的代码是从较新版本的 JavaScript <i>转译（transpile）</i>成较旧、兼容性更好的版本的。

如今最流行的转译方式是使用 [Babel](https://babeljs.io/)。用 Vite 创建的 React 应用已经自动配置好了转译。我们会在本课程的[第 7 部分](https://fullstackopen.com/en/part7)仔细看看转译的配置。

[Node.js](https://nodejs.org/en/) 是一个基于 Google [Chrome V8](https://developers.google.com/v8/) JavaScript 引擎的 JavaScript 运行时环境，从服务器到手机几乎哪里都能跑。我们用 Node 来练习写一些 JavaScript。新版本的 Node 已经能理解最新版本的 JavaScript，所以代码不需要转译。

代码写在以 <i>.js</i> 结尾的文件里，用命令 <em>node name\_of\_file.js</em> 运行

也可以在 Node.js 控制台（在命令行输入 _node_ 打开）和浏览器开发者工具的控制台里写 JavaScript 代码。[最新版本的 Chrome 对 JavaScript 的较新特性支持得相当好](https://compat-table.github.io/compat-table/es2016plus/)，不用转译代码。你也可以用 [JS Bin](https://jsbin.com/?js,console) 这样的工具。

JavaScript 在名字和语法上都有点让人联想到 Java。但在语言的核心机制上，两者简直天差地别。如果你有 Java 背景，JavaScript 的行为可能显得有点陌生，尤其是当你懒得去查它的特性时。

在某些圈子里，试图在 JavaScript 中「模拟」Java 的特性和设计模式也一度很流行。我们不建议这么做，因为这两门语言及各自的生态系统归根结底差别很大。

### 变量

JavaScript 里定义变量有几种方式：

```js
const x = 1
let y = 5

console.log(x, y)   // 1 5 are printed
y += 10
console.log(x, y)   // 1 15 are printed
y = 'sometext'
console.log(x, y)   // 1 sometext are printed
x = 4               // causes an error
```

[const](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/const) 定义的不是变量，而是值不能再改变的<i>常量</i>。而 [let](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/let) 定义的是普通变量。

在上面的例子里我们还看到，变量的数据类型可以在执行过程中改变。开始时 _y_ 存的是整数，最后存的是字符串。

在 JavaScript 里还可以用关键字 [var](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/var) 定义变量。很长时间里，var 是定义变量的唯一方式。关键字 const 和 let 是 2015 年随 ES6 发布引入的。在某些特定情况下，var 的行为和大多数语言里的变量定义不一样。更多信息见 [Medium 上的《JavaScript Variables - Should You Use let, var or const?》](https://medium.com/craft-academy/javascript-variables-should-you-use-let-var-or-const-394f7645c88f)或 [JS Tips 上的《Keyword: var vs. let》](http://www.jstips.co/en/javascript/keyword-var-vs-let/)。本课程中不建议使用 var，请坚持使用 const 和 let！
YouTube 上还有更多关于这个话题的内容，比如 [var, let and const - ES6 JavaScript Features](https://youtu.be/sjyJBL5fkp8)

### 数组

下面是一个[数组（array）](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array)和几个使用它的例子：

```js
const t = [1, -1, 3]

t.push(5)

console.log(t.length) // 4 is printed
console.log(t[1])     // -1 is printed

t.forEach(value => {
  console.log(value)  // numbers 1, -1, 3, 5 are printed, each on its own line
})                    
```

这个例子里值得注意的是：虽然用 const 声明的变量不能重新赋成别的值，但它引用的对象的内容仍然可以修改。这是因为 const 声明保证的是引用本身不可变，而不是它指向的数据不可变。可以想象成更换房子里的家具，房子的地址保持不变。

遍历数组元素的一种方式是像例子里那样使用 _forEach_。_forEach_ 接收一个用箭头语法定义的<i>函数</i>作为参数。

```js
value => {
  console.log(value)
}
```

forEach <i>对数组中的每一项</i>调用这个函数，每次都把当前这一项作为实参传入。作为 forEach 参数的函数还可以接收[其他参数](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/forEach)。

在前面的例子里，用 [push](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/push) 方法向数组添加了一个新元素。使用 React 时常常用到函数式编程的技巧。函数式编程范式的一个特点是使用[不可变（immutable）](https://en.wikipedia.org/wiki/Immutable_object)数据结构。在 React 代码里，最好使用 [concat](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/concat) 方法，它会创建一个添加了新元素的新数组，保证原数组保持不变。

```js
const t = [1, -1, 3]

const t2 = t.concat(5)  // creates new array

console.log(t)  // [1, -1, 3] is printed
console.log(t2) // [1, -1, 3, 5] is printed
```

方法调用 _t.concat(5)_ 并不会往旧数组里添加新元素，而是返回一个新数组，里面除了旧数组的元素，还包含新元素。

数组定义了很多有用的方法。我们来看一个使用 [map](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/map) 方法的简短例子。

```js
const t = [1, 2, 3]

const m1 = t.map(value => value * 2)
console.log(m1)   // [2, 4, 6] is printed
```

map 基于旧数组创建一个<i>新数组</i>，新数组的元素用作为参数传入的函数来生成。在这个例子里，是把原来的值乘以二。

map 还可以把数组变换成完全不同的东西：

```js
const m2 = t.map(value => '<li>' + value + '</li>')
console.log(m2)  
// [ '<li>1</li>', '<li>2</li>', '<li>3</li>' ] is printed
```

这里用 map 方法把一个装着整数的数组，变换成装着 HTML 字符串的数组。在本课程的[第 2 部分](https://fullstackopen.com/en/part2)我们会看到，map 在 React 里用得相当频繁。

借助[解构赋值（destructuring assignment）](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Destructuring_assignment)，可以很容易地把数组里的单个元素赋给变量。

```js
const t = [1, 2, 3, 4, 5]

const [first, second, ...rest] = t

console.log(first, second)  // 1 2 is printed
console.log(rest)          // [3, 4, 5] is printed
```

上面把数组的第一个整数赋给变量 _first_，第二个整数赋给变量 _second_。变量 _rest_ 把剩下的整数「收集」到它自己的数组里。

### 对象

在 JavaScript 里定义对象有几种不同的方式。一种很常见的方法是使用[对象字面量（object literal）](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Grammar_and_types#object_literals)，即在花括号里列出它的属性：

```js
const object1 = {
  name: 'Arto Hellas',
  age: 35,
  education: 'PhD',
}

const object2 = {
  name: 'Full Stack web application development',
  level: 'intermediate studies',
  size: 5,
}

const object3 = {
  name: {
    first: 'Dan',
    last: 'Abramov',
  },
  grades: [2, 3, 5, 3],
  department: 'Stanford University',
}
```

属性的值可以是任意类型，比如整数、字符串、数组、对象……

用「点」记法或方括号来访问对象的属性：

```js
console.log(object1.name)         // Arto Hellas is printed
const fieldName = 'age'
console.log(object1[fieldName])    // 35 is printed
```

也可以用点记法或方括号随时给对象添加属性：

```js
object1.address = 'Helsinki'
object1['secret number'] = 12341
```

后一种添加必须用方括号，因为用点记法时，<i>secret number</i> 里有空格，不是合法的属性名。

当然，JavaScript 的对象也可以有方法。不过在本课程中，我们不需要定义任何带自有方法的对象，所以课程里只简单讨论一下它们。

对象还可以用所谓的构造函数（constructor function）来定义，这形成了一种类似很多其他编程语言（比如 Java 的类）的机制。尽管相似，JavaScript 并没有面向对象编程语言那种意义上的类。不过从 ES6 版本开始加入了<i>类语法（class syntax）</i>，它在某些情况下有助于组织面向对象的类。

### 函数

我们已经熟悉了箭头函数的定义。不走任何捷径的、完整的箭头函数定义写法如下：

```js
const sum = (p1, p2) => {
  console.log(p1)
  console.log(p2)
  return p1 + p2
}
```

函数按你预想的方式调用：

```js
const result = sum(1, 5)
console.log(result)
```

如果只有一个参数，定义时可以省略圆括号：

```js
const square = p => {
  console.log(p)
  return p * p
}
```

如果函数体只有一个表达式，就不需要花括号。这种情况下函数直接返回这唯一表达式的结果。现在如果去掉控制台打印，函数定义可以进一步缩短：

```js
const square = p => p * p
```

这种形式在操作数组时特别方便，比如使用 map 方法时：

```js
const t = [1, 2, 3]
const tSquared = t.map(p => p * p)
// tSquared is now [1, 4, 9]
```

箭头函数特性是 2015 年随 [ES6](https://rse.github.io/es6-features/) 版本加入 JavaScript 的。在此之前，定义函数的唯一办法是使用关键字 _function_。

引用函数有两种方式；一种是在[函数声明（function declaration）](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/function)里给它起名。

```js
function product(a, b) {
  return a * b
}

const result = product(2, 6)
// result is now 12
```

定义函数的另一种方式是使用[函数表达式（function expression）](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/function)。这种情况下不需要给函数起名，定义可以直接写在其他代码中间：

```js
const average = function(a, b) {
  return (a + b) / 2
}

const result = average(2, 5)
// result is now 3.5
```

本课程中，我们会用箭头语法定义所有函数。

<div class="tasks">

<h3>练习 1.3.-1.5.</h3>

<i>我们继续构建前面练习里开始做的应用。你可以把代码写在同一个项目里，因为我们只关心提交时应用的最终状态。</i>

**专业提示：**组件接收的 <i>props</i> 结构可能会让你遇到问题。把 props 打印到控制台是弄清结构的好办法，比如：

```js
const Header = (props) => {
  console.log(props) // highlight-line
  return <h1>{props.course}</h1>
}
```

如果（其实是<i>当</i>）你遇到错误信息

> <i>Objects are not valid as a React child</i>

记住[这里](https://fullstackopen.com/en/part1/introduction_to_react#do-not-render-objects)讲过的内容。

<h4>1.3: 课程信息，第 3 步</h4>

接下来在应用里使用对象。把 <i>App</i> 组件的变量定义改成下面这样，并重构应用，使它仍能正常工作：

```js
const App = () => {
  const course = 'Half Stack application development'
  const part1 = {
    name: 'Fundamentals of React',
    exercises: 10
  }
  const part2 = {
    name: 'Using props to pass data',
    exercises: 7
  }
  const part3 = {
    name: 'State of a component',
    exercises: 14
  }

  return (
    <div>
      ...
    </div>
  )
}
```

<h4>1.4: 课程信息，第 4 步</h4>

把这些对象放进一个数组。把 <i>App</i> 的变量定义改成下面的形式，并相应修改应用的其他部分：

```js
const App = () => {
  const course = 'Half Stack application development'
  const parts = [
    {
      name: 'Fundamentals of React',
      exercises: 10
    },
    {
      name: 'Using props to pass data',
      exercises: 7
    },
    {
      name: 'State of a component',
      exercises: 14
    }
  ]

  return (
    <div>
      ...
    </div>
  )
}
```

**注意**：现在<i>你可以假定总是有三项</i>，因此不需要用循环遍历数组。根据数组元素渲染组件这个话题，我们会在[课程的下一部分](https://fullstackopen.com/en/part2)更深入地探讨。

不过，不要把不同的对象作为单独的 props 从 <i>App</i> 组件传给 <i>Content</i> 和 <i>Total</i> 组件，而要直接以数组形式传递：

```js
const App = () => {
  // const definitions

  return (
    <div>
      <Header course={course} />
      <Content parts={parts} />
      <Total parts={parts} />
    </div>
  )
}
```

<h4>1.5: 课程信息，第 5 步</h4>

我们再把改动推进一步。把课程和它的各个部分合成一个 JavaScript 对象。把因此出错的地方全部修好。

```js
const App = () => {
  const course = {
    name: 'Half Stack application development',
    parts: [
      {
        name: 'Fundamentals of React',
        exercises: 10
      },
      {
        name: 'Using props to pass data',
        exercises: 7
      },
      {
        name: 'State of a component',
        exercises: 14
      }
    ]
  }

  return (
    <div>
      ...
    </div>
  )
}
```

</div>

### 对象方法与「this」

由于本课程使用带 React Hooks 的 React 版本，我们不需要定义带方法的对象。**本节内容与课程无关**，但从很多方面来说肯定值得了解。特别是使用旧版本 React 时，必须理解本节的内容。

箭头函数和用 _function_ 关键字定义的函数，在对待 [this](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/this) 关键字（它指向对象本身）的行为上差别很大。

把值为函数的属性定义在对象上，就给对象添加了方法：

```js
const arto = {
  name: 'Arto Hellas',
  age: 35,
  education: 'PhD',
  // highlight-start
  greet: function() {
    console.log('hello, my name is ' + this.name)
  },
  // highlight-end
}

arto.greet()  // "hello, my name is Arto Hellas" gets printed
```

甚至在对象创建之后，也可以给它添加方法：

```js
const arto = {
  name: 'Arto Hellas',
  age: 35,
  education: 'PhD',
  greet: function() {
    console.log('hello, my name is ' + this.name)
  },
}

// highlight-start
arto.growOlder = function() {
  this.age += 1
}
// highlight-end

console.log(arto.age)   // 35 is printed
arto.growOlder()
console.log(arto.age)   // 36 is printed
```

我们稍微改一下这个对象：

```js
const arto = {
  name: 'Arto Hellas',
  age: 35,
  education: 'PhD',
  greet: function() {
    console.log('hello, my name is ' + this.name)
  },
  // highlight-start
  doAddition: function(a, b) {
    console.log(a + b)
  },
  // highlight-end
}

arto.doAddition(1, 4)        // 5 is printed

const referenceToAddition = arto.doAddition
referenceToAddition(10, 15)   // 25 is printed
```

现在对象有了方法 _doAddition_，它计算作为参数传入的数字之和。可以像通常那样通过对象调用它：<em>arto.doAddition(1, 4)</em>；也可以把<i>方法引用</i>存进变量，再通过变量调用：<em>referenceToAddition(10, 15)</em>。

如果对方法 _greet_ 也这么做，就会遇到问题：

```js
arto.greet()       // "hello, my name is Arto Hellas" gets printed

const referenceToGreet = arto.greet
referenceToGreet() // prints "hello, my name is undefined"
```

通过引用调用方法时，方法不再知道原来的 _this_ 是什么。和其他语言不同，JavaScript 里 [this](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/this) 的值取决于<i>方法是怎样被调用的</i>。通过引用调用方法时，_this_ 的值变成所谓的[全局对象（global object）](https://developer.mozilla.org/en-US/docs/Glossary/Global_object)，最终结果往往不是软件开发者原本想要的。

写 JavaScript 代码时丢失 _this_，会带来几个潜在的问题。经常会出现 React 或 Node（更确切地说是网页浏览器的 JavaScript 引擎）需要调用开发者定义的对象中某个方法的情况。不过本课程使用「不依赖 this」的 JavaScript 来避开这些问题。

导致 _this_「消失」的一种情形是：我们用 [setTimeout](https://developer.mozilla.org/en-US/docs/Web/API/WindowOrWorkerGlobalScope/setTimeout) 函数设置定时器，去调用 _arto_ 对象上的 _greet_ 函数。

```js
const arto = {
  name: 'Arto Hellas',
  greet: function() {
    console.log('hello, my name is ' + this.name)
  },
}

setTimeout(arto.greet, 1000)  // highlight-line
```

前面说过，JavaScript 里 _this_ 的值取决于方法是怎样被调用的。当 <em>setTimeout</em> 调用这个方法时，实际调用方法的是 JavaScript 引擎，此时 _this_ 指向全局对象。

有几种机制可以保住原来的 _this_。其中一种是使用 [bind](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Function/bind) 方法：

```js
setTimeout(arto.greet.bind(arto), 1000)
```

调用 <em>arto.greet.bind(arto)</em> 会创建一个新函数，其中 _this_ 绑定指向 Arto，与方法在哪里、以何种方式调用无关。

使用[箭头函数](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Functions/Arrow_functions)可以解决一些与 _this_ 有关的问题。但不应该把它们用作对象的方法，因为那样 _this_ 根本不起作用。箭头函数中 _this_ 的行为，我们以后再回头讲。

如果想更好地理解 JavaScript 中 _this_ 的工作方式，互联网上有大量相关资料，比如强烈推荐 [egghead.io](https://egghead.io) 的系列录屏课程 [Understand JavaScript's this Keyword in Depth](https://egghead.io/courses/understand-javascript-s-this-keyword-in-depth)！

### 类

前面提到过，JavaScript 里没有面向对象编程语言那样的类机制。不过它有一些特性，使得「模拟」面向对象的[类（class）](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Classes)成为可能。

我们快速看一下随 ES6 引入 JavaScript 的<i>类语法</i>，它大大简化了 JavaScript 中类（或类似类的东西）的定义。

在下面的例子中，我们定义了一个叫 Person 的「类」和两个 Person 对象：

```js
class Person {
  constructor(name, age) {
    this.name = name
    this.age = age
  }
  greet() {
    console.log('hello, my name is ' + this.name)
  }
}

const adam = new Person('Adam Ondra', 33)
adam.greet()

const janja = new Person('Janja Garnbret', 27)
janja.greet()
```

在语法上，JavaScript 的类和由它创建的实例很像 Java 中的类和对象，行为也和 Java 对象相当相似。但它们本质上仍然是建立在[原型继承（prototypal inheritance）](https://developer.mozilla.org/en-US/docs/Learn/JavaScript/Objects/Inheritance)之上的普通 JavaScript 对象。任何这类实例的类型仍然是 _Object_，因为 JavaScript 从根本上只定义了有限的几种类型：[Boolean、Null、Undefined、Number、String、Symbol、BigInt 和 Object](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Data_structures)。

引入类语法是一项有争议的新增内容。更多细节可以看看 [Not Awesome: ES6 Classes](https://github.com/petsel/not-awesome-es6-classes)，或 [Medium 上的《Is “Class” In ES6 The New “Bad” Part?》](https://medium.com/@rajaraodv/is-class-in-es6-the-new-bad-part-6c4e6fe1ee65)。

ES6 类语法在「旧」React 和 Node.js 中用得很多，因此即使在本课程里，了解它也是有益的。不过由于本课程通篇使用 React 较新的 [Hooks](https://react.dev/reference/react/hooks) 特性，我们并没有用到 JavaScript 类语法的具体场合。

### JavaScript 学习资料

互联网上的 JavaScript 指南有好有差。本页大部分关于 JavaScript 特性的链接指向 [Mozilla 的 JavaScript 指南](https://developer.mozilla.org/en-US/docs/Web/JavaScript)。

强烈推荐马上阅读 Mozilla 网站上的 [JavaScript 语言概览](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Language_overview)。

如果你想深入了解 JavaScript，网上有一套很棒的免费系列书，叫 [You-Dont-Know-JS](https://github.com/getify/You-Dont-Know-JS)。

另一个学习 JavaScript 的好资源是 [javascript.info](https://javascript.info)。

免费又引人入胜的书 [Eloquent JavaScript](https://eloquentjavascript.net) 能带你快速从基础走到有趣的内容。它融合了理论、项目和练习，既讲通用编程理论，也讲 JavaScript 语言。

[Namaste 🙏 JavaScript](https://www.youtube.com/playlist?list=PLlasXeu85E9cQ32gLCvAvr9vNaUccPVNP) 是另一套很棒、强烈推荐的免费 JavaScript 教程，帮你理解 JS 在底层是怎么工作的。Namaste JavaScript 是一门发布在 YouTube 上的免费纯 JavaScript 深度课程，会详细讲解 JavaScript 的核心概念，以及 JS 在 JavaScript 引擎内部幕后运作的一切。

[egghead.io](https://egghead.io) 上有大量关于 JavaScript、React 和其他有趣主题的优质录屏课程。可惜其中一部分内容要付费。
