> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

[TypeScript](https://www.typescriptlang.org/) 是微软创造的一门编程语言，为大规模 JavaScript 开发而设计。例如，微软的 <i>Azure Management Portal</i>（120 万行代码）和 <i>Visual Studio Code</i>（30 万行代码）都是用 TypeScript 编写的。为了支持构建大规模 JavaScript 应用，TypeScript 提供了更好的开发期工具支持、静态代码分析、编译期类型检查和代码级文档等特性。

### 主要原理

TypeScript 是 JavaScript 的带类型超集，最终会编译成纯 JavaScript 代码。程序员甚至可以决定生成代码的版本，只要是 ECMAScript 3 或更新版本即可。TypeScript 作为 JavaScript 的超集，意味着它包含 JavaScript 的全部特性，另外还有自己的扩展特性。换句话说，现有的所有 JavaScript 代码都是合法的 TypeScript。

TypeScript 由三个各自独立、又相互配合的部分组成：

- 语言
- 编译器
- 语言服务

![TypeScript 组成部分示意图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/1.png)

<i>语言</i>包括语法、关键字和类型注解。它的语法与 JavaScript 语法相似，但不完全相同。在 TypeScript 的三个部分中，程序员接触最直接的就是语言。

<i>编译器</i>负责类型信息擦除（即去掉类型信息）和代码转换。代码转换让 TypeScript 代码能转译（transpile）成可执行的 JavaScript。一切与类型有关的内容都在编译时删除，所以 TypeScript 并不是真正的静态类型代码。

传统上，<i>编译（compile）</i>指把代码从人类可读的格式转换为机器可读的格式。而在 TypeScript 中，是把人类可读的源代码转换为另一种人类可读的源代码，所以准确的说法应当是<i>转译（transpile）</i>。不过在这个语境下，「编译」一直是最常用的说法，我们也继续沿用。

编译器还会进行静态代码分析。如果发现问题，它可以发出警告或错误；还可以设置它执行额外任务，例如把生成的代码合并到单个文件中。

<i>语言服务</i>从源代码中收集类型信息。开发工具可以利用这些类型信息提供智能提示（intellisense）、类型提示以及可能的重构方案。

### TypeScript 语言的关键特性

本节介绍 TypeScript 语言的几个关键特性，目的是让你对它们有个基本了解，以便理解本课程后面的更多内容。

#### 类型注解

TypeScript 中的类型注解是一种轻量的方式，用来记录函数或变量预期的<i>契约</i>。下面的例子中，我们定义了函数 *birthdayGreeter*，它接收两个参数：一个是字符串类型，一个是数字类型。该函数返回一个字符串。

```js
const birthdayGreeter = (name: string, age: number): string => {
  return `Happy birthday ${name}, you are now ${age} years old!`;
};

const birthdayHero = "Jane User";
const age = 22;

console.log(birthdayGreeter(birthdayHero, age));
```

#### 关键字

TypeScript 中的关键字是专门保留的词，在语言结构中承载着特定的含义。它们是语言语法的一部分，因此不能用作标识符（变量名、函数名、类名等）。试图这样使用关键字会导致语法或语义错误。TypeScript 中大约有 40-50 个关键字，其中包括：type、enum、interface、void、null、instanceof 等。需要注意的是，TypeScript 继承了 JavaScript 的全部保留关键字，另外还增加了一些与类型有关的关键字，如 interface、type、enum 等。

#### 结构化类型

TypeScript 是一门结构化类型（structurally typed）语言。在结构化类型系统中，如果对于第一个元素类型里的每一个特征，第二个元素类型里都存在一个对应且相同的特征，就认为这两个元素彼此兼容。如果两个类型相互兼容，就认为它们是相同的类型。

#### 类型推断

如果没有指定类型，TypeScript 编译器可以尝试推断类型信息。变量的类型可以根据它被赋的值以及它的用法推断出来。类型推断发生在初始化变量和成员、设置参数默认值以及确定函数返回类型的时候。

例如，看函数 *add*：

```js
const add = (a: number, b: number) => {
  /* The return value is used to determine
     the return type of the function */
  return a + b;
}
```

函数返回值的类型是通过回溯到 return 表达式推断出来的。return 表达式对参数 a 和 b 做加法。根据类型可以看出 a 和 b 都是数字，因此可以推断返回值的类型是 *number*。

#### 类型擦除

TypeScript 在编译时删除所有类型系统结构。

输入：

```js
let x: SomeType;
```

输出：

```js
let x;
```

这意味着运行时不保留任何类型信息；没有任何东西表明某个变量 x 曾声明为 *SomeType* 类型。

对于习惯大量使用反射或其他元数据系统的程序员来说，运行时缺少类型信息可能令人意外。

### 为什么要使用 TypeScript？

在各种论坛上，你可能会看到许多支持或反对 TypeScript 的论点。真相大概就是那么含糊：取决于你的需求，以及你如何使用 TypeScript 提供的功能。无论如何，下面是我们认为使用 TypeScript 可能有一些优势的理由。

首先，TypeScript 提供<i>类型检查和静态代码分析</i>。我们可以要求值属于某种类型，并让编译器在用法不对时发出警告。这能减少运行时错误，甚至可能减少项目中所需的单元测试数量，至少在纯类型测试方面如此。静态代码分析不只警告错误的类型用法，还能发现其他错误，例如拼错变量名或函数名，或者试图在作用域之外使用变量。

TypeScript 的第二个优势是，代码中的类型注解可以充当一种<i>代码级文档</i>。从函数签名很容易看出这个函数能接收什么样的参数、返回什么类型的数据。这种与类型注解绑定的文档永远是最新的，也让新程序员更容易上手现有项目。回头维护旧项目时它同样有帮助。

类型可以在整个代码库中复用，修改类型定义会自动反映到所有使用它的地方。有人可能会说，用 [JSDoc](https://jsdoc.app/about-getting-started.html) 之类的工具也能实现类似的代码级文档，但它与代码的联系不像 TypeScript 类型那样紧密，因此更容易不同步，而且更啰嗦。

TypeScript 的第三个优势是，当 IDE 确切知道你处理的是什么类型的数据时，它能提供更<i>具体、更聪明的 IntelliSense</i>。

当你需要重构代码时，所有这些特性都极其有用。静态代码分析会警告代码中的任何错误，IntelliSense 能提示可用的属性，甚至提示可能的重构方案。代码级文档帮助你理解现有代码。借助 TypeScript，只需修改它的配置，就能很容易地在早期阶段用上最新的 JavaScript 语言特性。

### TypeScript 解决不了什么？

如上所述，TypeScript 的类型注解和类型检查只存在于编译时，运行时就不存在了。即使编译器没有报任何错误，运行时错误仍然可能发生。处理外部输入（例如从网络请求收到的数据）时，这类运行时错误尤其常见。

最后，下面列出许多人使用 TypeScript 时遇到的一些问题，了解一下是有好处的：

#### 外部库中类型不完整、无效或缺失

使用外部库时，你可能会发现有些库缺少类型声明，或类型声明在某些方面无效。最常见的原因是这个库不是用 TypeScript 写的，而手动添加类型声明的人做得不太好。这种情况下，你可能需要自己定义类型声明。不过，很可能已经有人为你使用的包添加过类型了。一定要先查看 DefinitelyTyped 的 [GitHub 页面](https://github.com/DefinitelyTyped/DefinitelyTyped)，它大概是类型声明文件最常用的来源。否则，你可能需要先熟悉 TypeScript 关于类型声明的[文档](https://www.typescriptlang.org/docs/handbook/declaration-files/introduction.html)。

#### 有时类型推断需要帮忙

TypeScript 的类型推断相当不错，但并不完美。有时你觉得自己已经把类型声明得很完美，编译器却仍然告诉你某个属性不存在，或者不允许这样使用。这种情况下，你可能需要做一些「额外的」类型检查来帮助编译器。使用类型转换（通常称为类型断言）或类型守卫时要小心：使用它们时，你是在向编译器担保这个值<i>确实</i>是你声明的类型。建议看看 TypeScript 关于[类型断言](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#type-assertions)和[类型守卫与收窄](https://www.typescriptlang.org/docs/handbook/2/narrowing.html)的文档。

#### 神秘的类型错误

类型系统给出的错误有时相当难懂，尤其是在使用复杂类型时。一个经验法则是：TypeScript 错误消息里最有用的信息在消息末尾。遇到又长又让人困惑的消息时，从末尾开始读。
