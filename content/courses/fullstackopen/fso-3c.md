> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

在进入本节主题（把数据持久化到数据库）之前，我们先看看调试 Node 应用的几种方法。

### 调试 Node 应用（Debugging Node applications）

调试 Node 应用比调试浏览器里运行的 JavaScript 稍微麻烦一些。打印到控制台是屡试不爽的方法，任何时候都值得一用。有些人认为应该改用更高级的方法，但我不同意。就连世界顶尖的开源开发者也在[用](https://tenderlovemaking.com/2016/02/05/i-am-a-puts-debuggerer.html)这种[方法](https://swizec.com/blog/javascript-debugging-slightly-beyond-consolelog/)。

#### Visual Studio Code

Visual Studio Code 的调试器在某些情况下很有用。你可以像下面这样以调试模式启动应用（在这张图和接下来的几张图中，笔记有一个 _date_ 字段，当前版本的应用里已经去掉了）：

![展示如何在 vscode 中启动调试器的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/35x.png)

注意，应用不应该同时在另一个控制台里运行，否则端口会已被占用。

__注意__：较新版本的 Visual Studio Code 中，菜单项可能是 _Run_ 而不是 _Debug_。另外，可能需要配置 _launch.json_ 文件才能开始调试。方法是在下拉菜单中选择 _Add Configuration..._（下拉菜单位于绿色播放按钮旁边、_VARIABLES_ 菜单上方），然后选择 _Run "npm start" in a debug terminal_。更详细的设置说明请参阅 Visual Studio Code 的[调试文档](https://code.visualstudio.com/docs/editor/debugging)。

下面这张截图中，代码在保存新笔记的过程中暂停了执行：

![vscode 在断点处暂停执行的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/36x.png)

执行停在了第 69 行的<i>断点（breakpoint）</i>处。在控制台中可以看到 <i>note</i> 变量的值。在左上方的窗口中，可以看到与应用状态有关的其他信息。

顶部的箭头可以用来控制调试器的执行流程。

不知道为什么，我不怎么用 Visual Studio Code 的调试器。

#### Chrome 开发者工具（Chrome dev tools）

也可以用 Chrome 开发者控制台调试，方法是用下面的命令启动应用：

```bash
node --inspect index.js
```

点击 Chrome 开发者控制台中出现的绿色图标（Node 的标志），就能打开调试器：

![带绿色 Node 标志图标的开发者工具](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/37.png)

调试视图的用法和调试 React 应用时一样。可以在 <i>Sources</i> 标签页设置断点，代码执行到断点处会暂停。

![开发者工具 sources 标签页中的断点和监视变量](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/38eb.png)

应用的所有 <i>console.log</i> 消息都会出现在调试器的 <i>Console</i> 标签页中。你还可以在那里查看变量的值，执行自己的 JavaScript 代码。

![开发者工具 console 标签页中输入查看 note 对象](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/39ea.png)

#### 质疑一切（Question everything）

调试全栈应用起初可能显得棘手。很快，我们的应用除了前端和后端还会有数据库，应用中可能出 bug 的地方就更多了。

当应用「不工作」时，我们首先要弄清问题到底出在哪里。问题出在意想不到的地方是很常见的事，找到问题根源可能要花几分钟、几小时，甚至几天。

关键在于要有条理。既然问题可能出在任何地方，<i>你就必须质疑一切</i>，逐个排除所有可能性。控制台日志、Postman、调试器和经验都会帮上忙。

出现 bug 时，<i>最糟糕的策略</i>就是继续写代码。这样一定会让代码很快出现更多 bug，调试起来也更加困难。丰田生产系统中的 [Jidoka](https://leanscape.io/principles-of-lean-13-jidoka/)（停下来修复）原则在这种情况下也非常有效。

### MongoDB

要长期保存笔记，我们需要一个数据库。赫尔辛基大学的大多数课程使用关系型数据库。而在本课程的大部分内容中，我们使用 [MongoDB](https://www.mongodb.com/)，它是一种[文档数据库](https://en.wikipedia.org/wiki/Document-oriented_database)。

选用 Mongo 是因为它比关系型数据库简单。课程的[第 13 部分](https://fullstackopen.com/en/part13)会讲解如何构建使用关系型数据库的 Node.js 后端。

文档数据库与关系型数据库在组织数据的方式和支持的查询语言上都不同。文档数据库通常归在 [NoSQL](https://en.wikipedia.org/wiki/NoSQL) 这个总称之下。

关于文档数据库和 NoSQL，可以阅读数据库导论课程[第 7 周](https://tikape-s18.mooc.fi/part7/)的教材。可惜这份教材目前只有芬兰语版。

现在请阅读 MongoDB 手册中关于[集合（collection）](https://www.mongodb.com/docs/manual/core/databases-and-collections/)和[文档（document）](https://www.mongodb.com/docs/manual/core/document/)的章节，对文档数据库如何存储数据有个基本认识。

当然，你可以在自己的电脑上安装并运行 MongoDB。不过网上也有很多可用的 Mongo 数据库服务。本课程首选的 MongoDB 服务商是 [MongoDB Atlas](https://www.mongodb.com/atlas/database)。

注册并登录账户后，点击首页上的按钮创建一个新集群。在打开的页面中选择免费方案，确定云服务商和数据中心，然后创建集群：

![在 mongodb 中选择 shared、aws 和区域](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/mongo2.png)

这里选择的服务商是 <i>AWS</i>，区域是 <i>Stockholm (eu-north-1)</i>。注意，如果你选了别的，数据库连接字符串会和本例略有不同。等待集群就绪，这需要几分钟。

**注意**：集群就绪之前不要继续。

接着在 <i>security</i> 标签页为数据库创建用户凭据。请注意，这和你登录 MongoDB Atlas 用的凭据不是一回事。它是你的应用连接数据库时使用的。

![mongodb security quickstart](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/mongo3.png)

接下来要定义允许访问数据库的 IP 地址。为简单起见，我们允许所有 IP 地址访问：

![mongodb network access/add ip access list](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/mongo4.png)

注意：如果你看到的弹窗菜单不一样，根据 MongoDB 文档，把 0.0.0.0 添加为 IP 同样可以允许从任何地方访问。

最后，可以连接数据库了。为此需要数据库连接字符串：在页面中选择 <i>Connect</i>，然后在 <i>Connect to your application</i> 部分选择 <i>Drivers</i> 即可找到：

![mongodb 数据库部署的 connect](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/mongo5.png)

页面上显示的是 <i>MongoDB URI</i>，也就是数据库地址，我们要把它提供给将要添加到应用中的 MongoDB 客户端库：

![mongodb connect application](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/mongo6new.png)

地址大致如下：

```js
mongodb+srv://fullstack:thepasswordishere@cluster0.a5qfl.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0
```

现在可以使用数据库了。

我们可以在 JavaScript 代码中用[官方 MongoDB Node.js 驱动](https://mongodb.github.io/node-mongodb-native/)库直接操作数据库，但用起来相当繁琐。我们改用 [Mongoose](http://mongoosejs.com/index.html) 库，它提供了更高层次的 API。

Mongoose 可以称为<i>对象文档映射器（object document mapper，ODM）</i>，有了它，把 JavaScript 对象保存为 Mongo 文档就很简单了。

在笔记项目的后端安装 Mongoose：

```bash
npm install mongoose
```

先别急着在后端加任何与 Mongo 有关的代码。我们改为做一个练习用的应用：在笔记后端应用的根目录下新建文件 <i>mongo.js</i>：

```js
const mongoose = require('mongoose')

if (process.argv.length < 3) {
  console.log('give password as argument')
  process.exit(1)
}

const password = process.argv[2]

const url = `mongodb+srv://fullstack:${password}@cluster0.a5qfl.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0`

mongoose.set('strictQuery',false)

mongoose.connect(url, { family: 4 })

const noteSchema = new mongoose.Schema({
  content: String,
  important: Boolean,
})

const Note = mongoose.model('Note', noteSchema)

const note = new Note({
  content: 'HTML is easy',
  important: true,
})

note.save().then(result => {
  console.log('note saved!')
  mongoose.connection.close()
})
```

**注意**：根据创建集群时选择的区域，<i>MongoDB URI</i> 可能和上面示例中的不同。你应当核对并使用 MongoDB Atlas 生成的正确 URI。

用下面的命令建立与数据库的连接：

```js
mongoose.connect(url, { family: 4 })
```

该方法的第一个参数是数据库 URL，第二个参数是定义所需设置的对象。MongoDB Atlas 只支持 IPv4 地址，所以我们用对象 _{ family: 4 }_ 指定连接始终使用 IPv4。

这个练习应用假定我们在 MongoDB Atlas 创建的凭据中的密码会作为命令行参数传给它。可以这样访问命令行参数：

```js
const password = process.argv[2]
```

用命令 <i>node mongo.js yourPassword</i> 运行代码时，Mongo 会向数据库添加一个新文档。

**注意**：这里的密码是为数据库用户创建的密码，不是你的 MongoDB Atlas 密码。另外，如果密码中含有特殊字符，需要对[密码进行 URL 编码](https://docs.atlas.mongodb.com/troubleshoot-connection/#special-characters-in-connection-string-password)。

在 MongoDB Atlas 的 Database 标签页中点击 <i>Browse collections</i>，可以查看数据库的当前状态。

![mongodb databases 中的 browse collections 按钮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/mongo7.png)

如页面所示，与这条笔记对应的<i>文档</i>已经添加到 <i>myFirstDatabase</i> 数据库的 <i>notes</i> 集合中。

![mongodb collections 标签页中的 db myfirst app notes](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/mongo8new.png)

我们删掉默认数据库 <i>test</i>，修改 URI，把连接字符串中引用的数据库名改为 <i>noteApp</i>：

```js
const url = `mongodb+srv://fullstack:${password}@cluster0.a5qfl.mongodb.net/noteApp?retryWrites=true&w=majority&appName=Cluster0`
```

再次运行代码：

![mongodb collections 标签页中的 noteApp notes](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/mongo9.png)

数据现在存进了正确的数据库。该页面还提供 <i>create database</i> 功能，可以在网站上创建新数据库。不过没有必要这样建库，因为当应用尝试连接一个还不存在的数据库时，MongoDB Atlas 会自动创建它。

### 模式（Schema）

建立数据库连接之后，我们为笔记定义[模式（schema）](https://mongoosejs.com/docs/guide.html#schemas)以及对应的[模型（model）](https://mongoosejs.com/docs/models.html)：

```js
const noteSchema = new mongoose.Schema({
  content: String,
  important: Boolean,
})

const Note = mongoose.model('Note', noteSchema)
```

首先定义笔记的[模式](https://mongoosejs.com/docs/guide.html#schemas)，存放在 _noteSchema_ 变量中。模式告诉 Mongoose 笔记对象应该如何存进数据库。

在 _Note_ 模型定义中，第一个参数 <i>"Note"</i> 是模型的单数名称。集合名称会是小写复数形式的 <i>notes</i>，因为 [Mongoose 的约定](https://mongoosejs.com/docs/models.html#compiling)是：当模式用单数（例如 <i>Note</i>）指代时，自动用复数（例如 <i>notes</i>）给集合命名。

像 Mongo 这样的文档数据库是<i>无模式（schemaless）</i>的，也就是说数据库本身并不关心存进去的数据是什么结构。完全可以在同一个集合中存储字段完全不同的文档。

Mongoose 的思路是：为数据库中存储的数据给出一个<i>应用层面的模式</i>，规定某个集合中所存文档的形状。

### 创建并保存对象（Creating and saving objects）

接下来，应用借助 <i>Note</i> [模型](https://mongoosejs.com/docs/models.html)创建一个新的笔记对象：

```js
const note = new Note({
  content: 'HTML is Easy',
  important: false,
})
```

模型是一种<i>构造函数（constructor function）</i>，根据传入的参数创建新的 JavaScript 对象。由于对象是用模型的构造函数创建的，它们拥有模型的全部属性，其中包括把对象保存到数据库的方法。

把对象保存到数据库要用名副其实的 _save_ 方法，可以通过 _then_ 方法给它提供一个事件处理函数：

```js
note.save().then(result => {
  console.log('note saved!')
  mongoose.connection.close()
})
```

对象保存到数据库后，传给 _then_ 的事件处理函数就会被调用。该处理函数用 <code>mongoose.connection.close()</code> 命令关闭数据库连接。如果不关闭连接，连接会一直保持到程序终止。

保存操作的结果在事件处理函数的 _result_ 参数中。当我们往数据库里存一个对象时，这个结果没什么意思。如果想在实现应用或调试时仔细看看它，可以把对象打印到控制台。

我们修改代码中的数据，再执行几次程序，多保存几条笔记。

**注意**：遗憾的是，Mongoose 的文档不太一致，有些地方的示例用回调函数，有些地方用别的风格，所以不建议直接从里面复制粘贴代码。也不建议在同一段代码中把 promise 和老式回调混在一起用。

### 从数据库获取对象（Fetching objects from the database）

我们把生成新笔记的代码注释掉，换成下面的代码：

```js
Note.find({}).then(result => {
  result.forEach(note => {
    console.log(note)
  })
  mongoose.connection.close()
})
```

执行这段代码时，程序会打印出数据库中存储的所有笔记：

![node mongo.js 以 JSON 格式输出笔记](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/70new.png)

这些对象是用 _Note_ 模型的 [find](https://mongoosejs.com/docs/api/model.html#model_Model-find) 方法从数据库中取出的。该方法的参数是一个表达搜索条件的对象。由于参数是空对象<code>{}</code>，我们会得到 _notes_ 集合中存储的全部笔记。

搜索条件遵循 Mongo 的搜索查询[语法](https://www.mongodb.com/docs/manual/tutorial/query-documents/)。

可以像下面这样把搜索范围限定为只包含重要笔记：

```js
Note.find({ important: true }).then(result => {
  // ...
})
```

<div class="tasks">

### 练习 3.12.（Exercise 3.12.）

#### 3.12：命令行数据库（Command-line database）

用 MongoDB Atlas 为电话簿应用创建一个云端 MongoDB 数据库。

在项目目录中创建 <i>mongo.js</i> 文件，它可以用来向电话簿添加条目，也可以列出电话簿中现有的全部条目。

**注意**：提交并推送到 GitHub 的文件中不要包含密码！

应用的工作方式如下。使用程序时传入三个命令行参数（第一个是密码），例如：

```bash
node mongo.js yourpassword Anna 040-1234556
```

程序的打印结果是：

```bash
added Anna number 040-1234556 to phonebook
```

新条目会保存到数据库。注意，如果姓名中包含空白字符，必须用引号括起来：

```bash
node mongo.js yourpassword "Arto Vihavainen" 045-1232456
```

如果密码是传给程序的唯一参数，即像下面这样调用：

```bash
node mongo.js yourpassword
```

那么程序应显示电话簿中的全部条目：

```
phonebook:
Anna 040-1234556
Arto Vihavainen 045-1232456
Ada Lovelace 040-1231236
```

可以从 [process.argv](https://nodejs.org/docs/latest-v18.x/api/process.html#process_process_argv) 变量获取命令行参数。

**注意：不要在错误的位置关闭连接**。例如，下面的代码无法工作：

```js
Person
  .find({})
  .then(persons=> {
    // ...
  })

mongoose.connection.close()
```

在上面的代码中，<i>mongoose.connection.close()</i> 命令会在 <i>Person.find</i> 操作启动后立刻执行。这意味着数据库连接马上就被关闭，执行永远走不到 <i>Person.find</i> 操作完成、<i>回调</i>函数被调用的那一步。

关闭数据库连接的正确位置是在回调函数末尾：

```js
Person
  .find({})
  .then(persons=> {
    // ...
    mongoose.connection.close()
  })
```

**注意**：如果你定义了名为 <i>Person</i> 的模型，mongoose 会自动把关联的集合命名为 <i>people</i>。

</div>

### 把后端连接到数据库（Connecting the backend to a database）

现在我们掌握的知识已经足够在笔记应用的后端使用 Mongo 了。

为了快速上手，我们把 Mongoose 的定义复制粘贴到 <i>index.js</i> 文件中：

```js
const mongoose = require('mongoose')

// DO NOT SAVE YOUR PASSWORD TO GITHUB!!
const password = process.argv[2]
const url = `mongodb+srv://fullstack:${password}@cluster0.a5qfl.mongodb.net/noteApp?retryWrites=true&w=majority&appName=Cluster0`

mongoose.set('strictQuery',false)
mongoose.connect(url, { family: 4 })

const noteSchema = new mongoose.Schema({
  content: String,
  important: Boolean,
})

const Note = mongoose.model('Note', noteSchema)
```

把获取所有笔记的处理函数改成下面的形式：

```js
app.get('/api/notes', (request, response) => {
  Note.find({}).then(notes => {
    response.json(notes)
  })
})
```

用命令 <code>node --watch index.js yourpassword</code> 启动后端，这样可以在浏览器中确认后端正确显示了数据库中保存的全部笔记：

![浏览器中的 api/notes 以 JSON 显示笔记](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/44ea.png)

应用几乎完美地运行了。前端假定每个对象的 <i>id</i> 字段中都有唯一的 id。另外，我们也不想把 mongo 的版本控制字段 <i>\_\_v</i> 返回给前端。

格式化 Mongoose 返回对象的一种办法是[修改](https://stackoverflow.com/questions/7034848/mongodb-output-id-instead-of-id)模式的 _toJSON_ 方法，该模式生成的所有模型实例都会使用这个方法。修改方式如下：

```js
noteSchema.set('toJSON', {
  transform: (document, returnedObject) => {
    returnedObject.id = returnedObject._id.toString()
    delete returnedObject._id
    delete returnedObject.__v
  }
})
```

虽然 Mongoose 对象的 <i>\_id</i> 属性看起来像字符串，但它实际上是一个对象。保险起见，我们定义的 _toJSON_ 方法会把它转换成字符串。如果不做这个改动，等以后开始写测试时，它会给我们带来更多麻烦。

处理函数不需要任何改动：

```js
app.get('/api/notes', (request, response) => {
  Note.find({}).then(notes => {
    response.json(notes)
  })
})
```

代码在把笔记格式化到响应中时，会自动使用定义好的 _toJSON_。

### 把数据库配置移到单独的模块（Moving db configuration to its own module）

在重构后端其余部分使用数据库之前，我们先把 Mongoose 相关的代码提取到单独的模块中。

为模块新建一个名为 <i>models</i> 的目录，在里面添加文件 <i>note.js</i>：

```js
const mongoose = require('mongoose')

mongoose.set('strictQuery', false)

const url = process.env.MONGODB_URI // highlight-line

console.log('connecting to', url)
mongoose.connect(url, { family: 4 })
// highlight-start
  .then(result => {
    console.log('connected to MongoDB')
  })
  .catch(error => {
    console.log('error connecting to MongoDB:', error.message)
  })
// highlight-end

const noteSchema = new mongoose.Schema({
  content: String,
  important: Boolean,
})

noteSchema.set('toJSON', {
  transform: (document, returnedObject) => {
    returnedObject.id = returnedObject._id.toString()
    delete returnedObject._id
    delete returnedObject.__v
  }
})

module.exports = mongoose.model('Note', noteSchema) // highlight-line
```

代码和之前相比有一些变化。数据库连接 URL 现在通过 MONGODB_URI 环境变量传给应用，因为把它写死在应用里不是好主意：

```js
const url = process.env.MONGODB_URI
```

定义环境变量值的方法有很多。比如，可以在启动应用时这样定义：

```bash
MONGODB_URI="your_connection_string_here" npm run dev
```

很快我们就会学到一种更好的定义环境变量的方法。

建立连接的方式略有改变：

```js
mongoose.connect(url, { family: 4 })
  .then(result => {
    console.log('connected to MongoDB')
  })
  .catch(error => {
    console.log('error connecting to MongoDB:', error.message)
  })
```

现在给建立连接的方法传入了分别处理连接成功和失败的函数。两个函数都只是把连接结果记录到控制台：

![用户名或密码错误时的 node 输出](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/45e.png)

定义 Node [模块](https://nodejs.org/docs/latest-v18.x/api/modules.html)的方式和第 2 部分定义 [ES6 模块](https://fullstackopen.com/en/part2/rendering_a_collection_modules#refactoring-modules)的方式略有不同。

模块的公共接口通过给 _module.exports_ 变量赋值来定义。我们把它的值设为 <i>Note</i> 模型。模块内部定义的其他内容（比如变量 _mongoose_ 和 _url_）对模块使用者不可访问，也不可见。

在 <i>index.js</i> 中添加下面这一行即可导入模块：

```js
const Note = require('./models/note')
```

这样，_Note_ 变量就会被赋为模块中定义的同一个对象。

### 用 dotenv 库定义环境变量（Defining environment variables using the dotenv library）

定义环境变量的一个更好的办法是使用 [dotenv](https://github.com/motdotla/dotenv#readme) 库。可以用下面的命令安装：

```bash
npm install dotenv
```

要使用这个库，在项目根目录下创建一个 <i>.env</i> 文件。环境变量就定义在这个文件里，内容大致如下：

```bash
MONGODB_URI=mongodb+srv://fullstack:thepasswordishere@cluster0.a5qfl.mongodb.net/noteApp?retryWrites=true&w=majority&appName=Cluster0
PORT=3001
```

我们还把写死的服务器端口放进了 <em>PORT</em> 环境变量。

**<i>.env</i> 文件应当立即加入 gitignore，因为我们不想把任何机密信息公开发布到网上！**

![在 vscode 中向 .gitignore 添加 .env 行](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/45ae.png)

用表达式 <em>require('dotenv').config()</em> 即可启用 <i>.env</i> 文件中定义的环境变量，之后就能像引用普通环境变量一样在代码中引用它们，语法是 <em>process.env.MONGODB_URI</em>。

我们在 index.js 文件开头加载环境变量，让整个应用都能使用它们。按如下方式修改 <i>index.js</i> 文件：

```js
require('dotenv').config() // highlight-line
const express = require('express')
const Note = require('./models/note') // highlight-line

const app = express()
// ..

const PORT = process.env.PORT // highlight-line
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`)
})
```

重要的是，<i>dotenv</i> 要在 <i>note</i> 模型之前导入。这样才能保证在导入其他模块的代码之前，<i>.env</i> 文件中的环境变量已经全局可用。

#### 关于在 Fly.io 和 Render 中定义环境变量的重要说明（Important note about defining environment variables in Fly.io and Render）

**Fly.io 用户：** 由于 Fly.io 不使用 GitHub，部署应用时 .env 文件也会传到 Fly.io 服务器上。因此，文件中定义的环境变量在那边也可用。

不过，[更好的做法](https://community.fly.io/t/clarification-on-environment-variables/6309)是阻止 .env 被复制到 Fly.io：在项目根目录创建文件 _.dockerignore_，内容如下

```bash
.env
```

然后在命令行中用下面的命令设置环境变量值：

```bash
fly secrets set MONGODB_URI="mongodb+srv://fullstack:thepasswordishere@cluster0.a5qfl.mongodb.net/noteApp?retryWrites=true&w=majority&appName=Cluster0"
```

**Render 用户：** 使用 Render 时，在控制面板中定义相应的环境变量来提供数据库 url：

![浏览器中显示的 render 环境变量](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/render-env.png)

_value_ 字段中只填以 <i>mongodb+srv://...</i> 开头的 URL。

### 在路由处理函数中使用数据库（Using database in route handlers）

接下来，我们把后端的其余功能改为使用数据库。

创建新笔记的做法如下：

```js
app.post('/api/notes', (request, response) => {
  const body = request.body

  if (!body.content) {
    return response.status(400).json({ error: 'content missing' })
  }

  const note = new Note({
    content: body.content,
    important: body.important || false,
  })

  note.save().then(savedNote => {
    response.json(savedNote)
  })
})
```

笔记对象用 _Note_ 构造函数创建。响应在 _save_ 操作的回调函数内部发送，这保证了只有操作成功时才发送响应。错误处理稍后再讨论。

回调函数中的 _savedNote_ 参数就是保存好的新建笔记。响应中发回的数据是用 _toJSON_ 方法自动生成的格式化版本：

```js
response.json(savedNote)
```

使用 Mongoose 的 [findById](https://mongoosejs.com/docs/api/model.html#model_Model-findById) 方法后，获取单条笔记改为如下写法：

```js
app.get('/api/notes/:id', (request, response) => {
  Note.findById(request.params.id).then(note => {
    response.json(note)
  })
})
```

### 验证前后端集成（Verifying frontend and backend integration）

扩展后端时，最好先用**浏览器、Postman 或 VS Code REST client** 测试后端。接下来，我们在启用数据库之后试着创建一条新笔记：

![VS code rest client 发送 post 请求](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/46new.png)

只有当后端的一切都验证无误之后，才适合测试前端能否与后端配合工作。完全通过前端来测试效率极低。

前后端集成最好一次做一个功能。比如，先实现从数据库获取所有笔记，并在浏览器中通过后端接口地址测试。然后确认前端能与新后端配合工作。一切看起来正常后，再开始下一个功能。

一旦引入数据库，查看数据库中持久化的状态就很有用，例如通过 MongoDB Atlas 的控制面板。开发过程中，像我们前面写的 <i>mongo.js</i> 这样的 Node 辅助小程序往往也很有帮助。

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part3-4)的 <i>part3-4</i> 分支中找到。

### 真正的全栈开发者誓言（A true full stack developer's oath）

又到练习时间了。现在除了前端和后端，我们还有了数据库，应用的复杂度又上了一个台阶。
潜在的错误来源确实非常多。

因此我们应当再次扩充誓言：

全栈开发<i>极其困难</i>，因此我要用尽一切可能的手段让它变得容易一些

- 我会一直开着浏览器的开发者控制台
- 我会用浏览器开发者工具的 network 标签页确认前后端的通信符合我的预期
- 我会持续关注服务器的状态，确保前端发过去的数据按我预期的方式保存在那里
- <i>我会留意数据库：数据是否以预期的状态保存</i>
- 我会小步前进
- 我会写大量的 _console.log_ 语句，确保自己理解代码的行为，并帮助定位问题
- 如果代码不工作，我不会继续写新代码，而是删代码直到它能工作，或者干脆退回一切还正常的状态
- 在课程 Discord 频道或其他地方求助时，我会把问题表述清楚，如何求助请看[这里](https://fullstackopen.com/en/part0/general_info#how-to-get-help-in-discord)

<div class="tasks">

### 练习 3.13.-3.14.（Exercises 3.13.-3.14.）

下面的练习相当直白，不过如果你的前端和后端配合不起来了，查找并修复 bug 可能会相当有意思。

#### 3.13：电话簿数据库，第 1 步（Phonebook database, step 1）

修改获取全部电话簿条目的功能，让数据<i>从数据库获取</i>。

改完后确认前端能正常工作。

在下面的练习中，像[把数据库配置放到单独模块](https://fullstackopen.com/en/part3/saving_data_to_mongo_db#moving-db-configuration-to-its-own-module)一节那样，把所有 Mongoose 相关代码写进单独的模块。

#### 3.14：电话簿数据库，第 2 步（Phonebook database, step 2）

修改后端，让新号码<i>保存到数据库</i>。确认改完后前端仍能正常工作。

现阶段可以不考虑数据库中是否已经有与你要添加的人同名的人。

</div>

### 错误处理（Error handling）

如果访问一个 id 不存在的笔记 URL，例如 <http://localhost:3001/api/notes/5c41c90e84d891c15dfa3431>（其中 <i>5c41c90e84d891c15dfa3431</i> 并不是数据库中存储的 id），响应会是 _null_。

我们改变这种行为：如果给定 id 的笔记不存在，服务器以 HTTP 状态码 404 not found 响应请求。此外，再实现一个简单的 <em>catch</em> 块，处理 <em>findById</em> 方法返回的 promise 被<i>拒绝（rejected）</i>的情况：

```js
app.get('/api/notes/:id', (request, response) => {
  Note.findById(request.params.id)
    .then(note => {
      // highlight-start
      if (note) {
        response.json(note)
      } else {
        response.status(404).end()
      }
      // highlight-end
    })
    // highlight-start
    .catch(error => {
      console.log(error)
      response.status(500).end()
    })
    // highlight-end
})
```

如果数据库中找不到匹配的对象，_note_ 的值为 _null_，_else_ 块被执行，响应状态码为 <i>404 not found</i>。如果 <em>findById</em> 方法返回的 promise 被拒绝，响应状态码为 <i>500 internal server error</i>。控制台会显示关于错误的更详细信息。

除了笔记不存在之外，还有一种错误情况需要处理：用类型错误的 _id_ 去获取笔记，也就是说这个 _id_ 不符合 Mongo 的标识符格式。

如果发出下面的请求，会得到如下所示的错误消息：

```
Method: GET
Path:   /api/notes/someInvalidId
Body:   {}
---
{ CastError: Cast to ObjectId failed for value "someInvalidId" at path "_id"
    at CastError (/Users/mluukkai/opetus/_fullstack/osa3-muisiinpanot/node_modules/mongoose/lib/error/cast.js:27:11)
    at ObjectId.cast (/Users/mluukkai/opetus/_fullstack/osa3-muisiinpanot/node_modules/mongoose/lib/schema/objectid.js:158:13)
    ...
```

把格式错误的 id 作为参数传入时，<em>findById</em> 方法会抛出错误，使返回的 promise 被拒绝。于是 <em>catch</em> 块中定义的回调函数被调用。

我们对 <em>catch</em> 块中的响应做些小调整：

```js
app.get('/api/notes/:id', (request, response) => {
  Note.findById(request.params.id)
    .then(note => {
      if (note) {
        response.json(note)
      } else {
        response.status(404).end() 
      }
    })
    .catch(error => {
      console.log(error)
      response.status(400).send({ error: 'malformatted id' }) // highlight-line
    })
})
```

如果 id 格式不正确，就会进入 _catch_ 块中定义的错误处理逻辑。这种情况下合适的状态码是 [400 Bad Request](https://www.rfc-editor.org/rfc/rfc9110.html#name-400-bad-request)，因为它与下面的描述完全吻合：

> <i>400 (Bad Request) 状态码表示，服务器由于某种被认为是客户端错误的原因（例如请求语法格式错误、请求消息帧无效或具有欺骗性的请求路由）而无法或不会处理该请求。</i>

我们还在响应中加了一些数据，用来说明出错原因。

使用 Promise 时，几乎总是应该加上错误和异常处理。否则，你会发现自己在对付一些奇怪的 bug。

在错误处理函数中把引发异常的对象打印到控制台，永远不是坏主意：

```js
.catch(error => {
  console.log(error)  // highlight-line
  response.status(400).send({ error: 'malformatted id' })
})
```

错误处理函数被调用的原因可能和你预想的完全不同。把错误记录到控制台，也许能让你免去漫长而令人沮丧的调试过程。另外，多数现代部署服务都支持某种日志系统，可以用来查看这些日志。前面提到的 Fly.io 就是其中之一。

每当你做带后端的项目时，<i>务必时刻留意后端的控制台输出</i>。如果屏幕小，只要在背景里露出窄窄一条输出就够了。即使控制台远远地待在背景里，任何错误消息也会引起你的注意：

![只露出一小条输出的示例截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/15b.png)

### 把错误处理移到中间件中（Moving error handling into middleware）

我们把错误处理的代码和其他代码写在了一起。有时这样做是合理的，但有些情况下，把所有错误处理集中在一个地方实现会更好。如果日后想把错误相关数据上报给 [Sentry](https://sentry.io/welcome/) 之类的外部错误追踪系统，这样做尤其有用。

我们修改 <i>/api/notes/:id</i> 路由的处理函数，让它用 <em>next</em> 函数把错误向后传递。next 函数作为第三个参数传给处理函数：

```js
app.get('/api/notes/:id', (request, response, next) => { // highlight-line
  Note.findById(request.params.id)
    .then(note => {
      if (note) {
        response.json(note)
      } else {
        response.status(404).end()
      }
    })
    .catch(error => next(error)) // highlight-line
})
```

向后传递的错误作为参数交给 <em>next</em> 函数。如果调用 <em>next</em> 时不带参数，执行就只是转到下一个路由或中间件。如果带参数调用 <em>next</em>，执行就会转到<i>错误处理中间件</i>。

Express 的[错误处理函数](https://expressjs.com/en/guide/error-handling.html)是一种中间件，定义它的函数接收<i>四个参数</i>。我们的错误处理函数如下：

```js
const errorHandler = (error, request, response, next) => {
  console.error(error.message)

  if (error.name === 'CastError') {
    return response.status(400).send({ error: 'malformatted id' })
  } 

  next(error)
}

// this has to be the last loaded middleware, also all the routes should be registered before this!
app.use(errorHandler)
```

错误处理函数检查错误是否为 <i>CastError</i> 异常，如果是，就说明错误是由 Mongo 无效对象 id 引起的。这种情况下，它用作为参数传入的 response 对象向浏览器发送响应。对其他所有错误情况，该中间件把错误传给 Express 默认的错误处理函数。

注意，错误处理中间件必须是最后加载的中间件，而且所有路由都应该在错误处理函数之前注册！

### 中间件的加载顺序（The order of middleware loading）

中间件的执行顺序就是用 _app.use_ 函数把它们加载到 Express 中的顺序。因此，定义中间件时要格外小心。

正确的顺序如下：

```js
app.use(express.static('dist'))
app.use(express.json())
app.use(requestLogger)

app.post('/api/notes', (request, response) => {
  const body = request.body
  // ...
})

const unknownEndpoint = (request, response) => {
  response.status(404).send({ error: 'unknown endpoint' })
}

// handler of requests with unknown endpoint
app.use(unknownEndpoint)

const errorHandler = (error, request, response, next) => {
  // ...
}

// handler of requests that result in errors
app.use(errorHandler)
```

json-parser 中间件应当是最先加载到 Express 中的中间件之一。如果顺序是这样：

```js
app.use(requestLogger) // request.body is undefined!

app.post('/api/notes', (request, response) => {
  // request.body is undefined!
  const body = request.body
  // ...
})

app.use(express.json())
```

那么随 HTTP 请求发送的 JSON 数据对日志中间件和 POST 路由处理函数就不可用了，因为此时 _request.body_ 还是 _undefined_。

同样重要的是，处理不支持路由的中间件要在所有接口地址定义完之后才加载，紧挨在错误处理函数之前。例如，下面的加载顺序会出问题：

```js
const unknownEndpoint = (request, response) => {
  response.status(404).send({ error: 'unknown endpoint' })
}

// handler of requests with unknown endpoint
app.use(unknownEndpoint)

app.get('/api/notes', (request, response) => {
  // ...
})
```

现在，未知接口地址的处理排在了<i> HTTP 请求处理函数之前</i>。由于未知接口处理函数会对所有请求返回 <i>404 unknown endpoint</i>，一旦它发出响应，任何路由和中间件都不会再被调用。唯一的例外是错误处理函数，它需要放在最末尾，位于未知接口处理函数之后。

### 其他操作（Other operations）

我们给应用补上缺少的功能，包括删除和更新单条笔记。

从数据库删除笔记最简单的办法是用 [findByIdAndDelete](https://mongoosejs.com/docs/api/model.html#Model.findByIdAndDelete()) 方法：

```js
app.delete('/api/notes/:id', (request, response, next) => {
  Note.findByIdAndDelete(request.params.id)
    .then(result => {
      response.status(204).end()
    })
    .catch(error => next(error))
})
```

在删除资源的两种「成功」情况下，后端都返回状态码 <i>204 no content</i>。这两种情况分别是删除一条存在的笔记，和删除一条数据库中不存在的笔记。回调参数 _result_ 可以用来检查是否真的删除了资源，如果认为有必要，可以据此为两种情况返回不同的状态码。发生的任何异常都会传给错误处理函数。

我们来实现更新单条笔记的功能，让笔记的重要性可以修改。笔记更新的做法如下：

```js
app.put('/api/notes/:id', (request, response, next) => {
  const { content, important } = request.body

  Note.findById(request.params.id)
    .then(note => {
      if (!note) {
        return response.status(404).end()
      }

      note.content = content
      note.important = important

      return note.save().then((updatedNote) => {
        response.json(updatedNote)
      })
    })
    .catch(error => next(error))
})
```

先用 _findById_ 方法从数据库取出要更新的笔记。如果数据库中找不到给定 id 的对象，变量 _note_ 的值为 _null_，查询以状态码 <i>404 Not Found</i> 响应。

如果找到了给定 id 的对象，就用请求中提供的数据更新它的 _content_ 和 _important_ 字段，再用 _save()_ 方法把修改后的笔记保存到数据库。HTTP 请求的响应中返回更新后的笔记。

值得注意的一点是，现在代码中出现了嵌套的 promise，也就是在外层 _.then_ 方法内部又定义了另一条 [promise 链](https://javascript.info/promise-chaining)：

```js
    .then(note => {
      if (!note) {
        return response.status(404).end()
      }

      note.content = content
      note.important = important

      // highlight-start
      return note.save().then((updatedNote) => {
        response.json(updatedNote)
      })
      // highlight-end
```

通常不推荐这种写法，因为它会让代码难以阅读。不过在这里，这种写法是可行的，因为它保证了只有当数据库中找到给定 id 的笔记并调用了 _save()_ 方法时，_save()_ 方法后面的 _.then_ 块才会执行。课程第 4 部分会介绍 async/await 语法，它能以更简单清晰的方式处理这类情况。

Mongoose 还提供了 [findByIdAndUpdate](https://mongoosejs.com/docs/api/model.html#Model.findByIdAndUpdate()) 方法，只需一次方法调用就能按 <i>id</i> 找到文档并更新。然而这种做法不完全符合我们的需要，因为本部分后面会对数据库中存储的数据规定一些要求，而 <i>findByIdAndUpdate</i> 并不完全支持 Mongoose 的校验。Mongoose 的[文档](https://mongoosejs.com/docs/documents.html#updating-using-queries)也指出，更新文档时通常应该选用 <i>save()</i> 方法，因为它提供完整的校验。

直接用 Postman 或 VS Code REST client 测试后端之后，可以确认它看起来能正常工作。前端与使用数据库的后端配合看起来也没有问题。

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part3-5)的 <i>part3-5</i> 分支中找到。

<div class="tasks">

### 练习 3.15.-3.18.（Exercises 3.15.-3.18.）

#### 3.15：电话簿数据库，第 3 步（Phonebook database, step 3）

修改后端，让删除电话簿条目的操作同步到数据库。

确认改完后前端仍能正常工作。

#### 3.16：电话簿数据库，第 4 步（Phonebook database, step 4）

把应用的错误处理移到一个新的错误处理中间件中。

#### 3.17*：电话簿数据库，第 5 步（Phonebook database, step 5）

如果用户想为一个姓名已经在电话簿中的人新建条目，前端会向该条目的唯一 URL 发送 HTTP PUT 请求，尝试更新现有条目的电话号码。

修改后端以支持这个请求。

确认改完后前端能正常工作。

#### 3.18*：电话簿数据库，第 6 步（Phonebook database step 6）

同样把 HTTP GET <i>api/persons/:id</i> 和 <i>info</i> 路由的处理改为使用数据库，并直接用浏览器、Postman 或 VS Code REST client 确认它们能正常工作。

在浏览器中查看单个电话簿条目应该是这样的：

![浏览器访问 api/persons/their_id 显示一个人的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/49.png)

</div>
