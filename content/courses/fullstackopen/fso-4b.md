> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

现在开始为后端编写测试。后端没有什么复杂逻辑，所以为它写[单元测试](https://en.wikipedia.org/wiki/Unit_testing)意义不大。唯一可能做单元测试的，是用来格式化笔记的 _toJSON_ 方法。

有些情况下，用模拟（mock）数据库代替真实数据库来实现一部分后端测试，是有好处的。可以用来做这件事的一个库是 [mongodb-memory-server](https://github.com/nodkz/mongodb-memory-server)。

我们应用的后端还比较简单，所以我们决定通过它的 REST API 测试整个应用，数据库也包含在内。这种把系统的多个组件放在一起测试的方式，叫做[集成测试（integration testing）](https://en.wikipedia.org/wiki/Integration_testing)。

### 测试环境

在教材前面的某一章中我们提到过，后端服务器运行在 Fly.io 或 Render 上时，处于 <i>production</i>（生产）模式。

Node 的惯例是用环境变量 <i>NODE\_ENV</i> 来定义应用的执行模式。在当前应用中，只有应用<i>不</i>处于生产模式时，我们才加载 <i>.env</i> 文件中定义的环境变量。

常见的做法是为开发和测试分别定义不同的模式。

接下来，修改笔记应用 <i>package.json</i> 文件中的脚本，让测试运行时 <i>NODE\_ENV</i> 取值为 <i>test</i>：

```json
{
  // ...
  "scripts": {
    "start": "NODE_ENV=production node index.js", // highlight-line
    "dev": "NODE_ENV=development node --watch index.js", // highlight-line
    "test": "NODE_ENV=test node --test", // highlight-line
    "lint": "eslint ."
  }
  // ...
}
```

我们在 _npm run dev_ 脚本中把应用模式指定为 <i>development</i>，同时指定默认的 _npm start_ 命令把模式定义为 <i>production</i>。

我们在脚本中指定应用模式的方式有个小问题：它在 Windows 上无法工作。可以用下面的命令安装 [cross-env](https://www.npmjs.com/package/cross-env) 包作为项目依赖来解决：

```bash
npm install cross-env
```

然后，在 <i>package.json</i> 定义的 npm 脚本里使用 cross-env 库，就能实现跨平台兼容：

```json
{
  // ...
  "scripts": {
    "start": "cross-env NODE_ENV=production node index.js", // highlight-line
    "dev": "cross-env NODE_ENV=development node --watch index.js", // highlight-line
    "test": "cross-env  NODE_ENV=test node --test", // highlight-line
    "lint": "eslint ."
  },
  // ...
}
```

现在我们可以改变应用在不同模式下的运行方式。例如，可以让应用在运行测试时使用一个单独的测试数据库。

我们可以在 MongoDB Atlas 中创建单独的测试数据库。如果有很多人同时开发同一个应用，这并不是最优方案。尤其是执行测试时，通常要求数据库实例只供自己使用，不能同时被其他并发运行的测试占用。

更好的做法是用安装并运行在开发者本机上的数据库来跑测试。最理想的方案是每次执行测试都使用独立的数据库。通过[在内存中运行 Mongo](https://docs.mongodb.com/manual/core/inmemory/) 或使用 [Docker](https://www.docker.com) 容器，这「相对简单」就能做到。我们不想把事情弄复杂，仍然继续使用 MongoDB Atlas 数据库。

下面对 _utils/config.js_ 中定义应用配置的模块做一些修改：

```js
require('dotenv').config()

const PORT = process.env.PORT

// highlight-start
const MONGODB_URI = process.env.NODE_ENV === 'test' 
  ? process.env.TEST_MONGODB_URI
  : process.env.MONGODB_URI
// highlight-end

module.exports = {
  MONGODB_URI,
  PORT
}
```

<i>.env</i> 文件里为开发数据库和测试数据库的地址准备了<i>各自独立的变量</i>：

```bash
MONGODB_URI=mongodb+srv://fullstack:thepasswordishere@cluster0.a5qfl.mongodb.net/noteApp?retryWrites=true&w=majority&appName=Cluster0
PORT=3001

// highlight-start
TEST_MONGODB_URI=mongodb+srv://fullstack:thepasswordishere@cluster0.a5qfl.mongodb.net/testNoteApp?retryWrites=true&w=majority&appName=Cluster0
// highlight-end
```

我们实现的 _config_ 模块和 [node-config](https://github.com/lorenwest/node-config) 包有些相似。自己动手实现是合理的，因为应用很简单，而且这个过程能让我们学到宝贵的东西。

应用代码需要做的改动就只有这些。

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part4-2)的 <i>part4-2</i> 分支中找到。

### supertest

我们用 [supertest](https://github.com/visionmedia/supertest) 包来帮助编写 API 测试。

把它安装为开发依赖：

```bash
npm install --save-dev supertest
```

在 <i>tests/note_api.test.js</i> 文件中编写第一个测试：

```js
const { test, after } = require('node:test')
const mongoose = require('mongoose')
const supertest = require('supertest')
const app = require('../app')

const api = supertest(app)

test('notes are returned as json', async () => {
  await api
    .get('/api/notes')
    .expect(200)
    .expect('Content-Type', /application\/json/)
})

after(async () => {
  await mongoose.connection.close()
})
```

测试从 <i>app.js</i> 模块导入 Express 应用，再用 <i>supertest</i> 函数把它包装成一个所谓的 [superagent](https://github.com/visionmedia/superagent) 对象。这个对象赋给变量 <i>api</i>，测试用它向后端发起 HTTP 请求。

我们的测试向 <i>api/notes</i> 这个 url 发起 HTTP GET 请求，并验证响应的状态码是 200。测试还验证 <i>Content-Type</i> 响应头是否为 <i>application/json</i>，表明数据是我们想要的格式。

检查响应头的值时，用到了一种看起来有点奇怪的语法：

```js
.expect('Content-Type', /application\/json/)
```

这里期望值被定义为[正则表达式（regular expression）](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Regular_Expressions)，简称 regex。正则以斜杠 / 开头和结尾，而期望的字符串 <i>application/json</i> 本身也包含斜杠，所以要在它前面加一个 \，以免被解释成正则的结束符。

原则上，这个测试也可以写成字符串：

```js
.expect('Content-Type', 'application/json')
```

但问题在于，用字符串时，响应头的值必须完全一致。而对于我们定义的正则，只要响应头<i>包含</i>目标字符串就可以了。这个响应头的实际值是 <i>application/json; charset=utf-8</i>，也就是说还带有字符编码信息。我们的测试并不关心这一点，所以把测试写成正则比写成精确字符串更好。

这个测试中还有一些细节，我们[稍后](https://fullstackopen.com/en/part4/testing_the_backend#async-await)再探讨。定义测试的箭头函数前面有 <i>async</i> 关键字，<i>api</i> 对象的方法调用前面有 <i>await</i> 关键字。我们先写几个测试，再仔细看看 async/await 的魔法。现在不用操心它们，只需相信示例测试能正确运行。async/await 语法与「向 API 发请求是<i>异步</i>操作」有关。借助它，可以写出看起来像同步代码的异步代码。

所有测试（目前只有一个）运行完毕后，必须关闭 Mongoose 使用的数据库连接，否则测试程序不会结束。用 [after](https://nodejs.org/api/test.html#afterfn-options) 方法就能轻松做到：

```js
after(async () => {
  await mongoose.connection.close()
})
```

一个很小但重要的细节：在本部分[开头](https://fullstackopen.com/en/part4/structure_of_backend_application_introduction_to_testing#project-structure)，我们把 Express 应用提取到了 <i>app.js</i> 文件中，而 <i>index.js</i> 文件的职责变成了通过 _app.listen_ 在指定端口启动应用：

```js
const app = require('./app') // the actual Express app
const config = require('./utils/config')
const logger = require('./utils/logger')

app.listen(config.PORT, () => {
  logger.info(`Server running on port ${config.PORT}`)
})
```

测试只使用 <i>app.js</i> 文件中定义的 Express 应用，它不监听任何端口：

```js
const mongoose = require('mongoose')
const supertest = require('supertest')
const app = require('../app') // highlight-line

const api = supertest(app) // highlight-line

// ...
```

supertest 的文档是这样说的：

> <i>如果服务器尚未监听连接，它会为你绑定到一个临时端口，所以不需要自己记录端口。</i>

换句话说，supertest 会负责在它内部使用的端口上启动被测应用。这正是我们选 supertest 而不是 axios 之类工具的原因之一：开始测试前，不需要另外单独运行一个服务器实例。另一个原因是 supertest 提供了 <code>expect()</code> 这样的函数，让测试写起来更容易。

用 _mongo.js_ 程序向测试数据库添加两条笔记（记得要切换到正确的数据库 url）。

再写几个测试：

```js
const assert = require('node:assert')
// ...

test('all notes are returned', async () => {
  const response = await api.get('/api/notes')

  assert.strictEqual(response.body.length, 2)
})

test('a specific note is within the returned notes', async () => {
  const response = await api.get('/api/notes')

  const contents = response.body.map(e => e.content)
  assert.strictEqual(contents.includes('HTML is easy'), true)
})

// ...
```

这两个测试都把请求的响应保存在变量 _response_ 中。上一个测试用 _supertest_ 提供的方法验证状态码和响应头，这次则不同，我们检查的是保存在 <i>response.body</i> 属性中的响应数据。测试用 assert 库的 [strictEqual](https://nodejs.org/docs/latest/api/assert.html#assertstrictequalactual-expected-message) 方法验证响应数据的格式和内容。

第二个测试可以稍微简化一下，直接用 [assert](https://nodejs.org/docs/latest/api/assert.html#assertokvalue-message) 验证这条笔记在返回的结果里：

```js
test('a specific note is within the returned notes', async () => {
  const response = await api.get('/api/notes')

  const contents = response.body.map(e => e.content)
  assert(contents.includes('HTML is easy'))
})
```

async/await 语法的好处开始显现了。通常我们必须用回调函数来访问 Promise 返回的数据，有了新语法就舒服多了：

```js
const response = await api.get('/api/notes')

// execution gets here only after the HTTP request is complete
// the result of HTTP request is saved in variable response
assert.strictEqual(response.body.length, 2)
```

输出 HTTP 请求信息的中间件干扰了测试的输出。我们修改 logger，让它在测试模式下不向控制台打印：

```js
const info = (...params) => {
  // highlight-start
  if (process.env.NODE_ENV !== 'test') { 
    console.log(...params)
  }
  // highlight-end
}

const error = (...params) => {
  // highlight-start
  if (process.env.NODE_ENV !== 'test') { 
    console.error(...params)
  }
  // highlight-end  
}

module.exports = {
  info, error
}
```

### 在测试前初始化数据库

目前我们的测试有个问题：能否通过取决于数据库的状态。只有当测试数据库里恰好有两条笔记，且其中一条内容是 <i>'HTML is easy'</i> 时，测试才会通过。为了让测试更可靠，必须在运行测试之前，以可控的方式重置数据库并生成所需的测试数据。

我们的测试已经用 [after](https://nodejs.org/api/test.html#afterfn-options) 函数在测试执行完后关闭数据库连接。node:test 库还提供了许多其他函数，可以在任何测试运行前执行一次某个操作，或在每个测试运行前都执行。

我们用 [beforeEach](https://nodejs.org/api/test.html#beforeeachfn-options) 函数<i>在每个测试之前</i>初始化数据库：

```js

const assert = require('node:assert')
const { test, after, beforeEach } = require('node:test') // highlight-line
const mongoose = require('mongoose')
const supertest = require('supertest')
const app = require('../app')
const Note = require('../models/note') // highlight-line

const api = supertest(app)

// highlight-start
const initialNotes = [
  {
    content: 'HTML is easy',
    important: false,
  },
  {
    content: 'Browser can execute only JavaScript',
    important: true,
  },
]
// highlight-end

// highlight-start
beforeEach(async () => {
  await Note.deleteMany({})

  let noteObject = new Note(initialNotes[0])
  await noteObject.save()

  noteObject = new Note(initialNotes[1])
  await noteObject.save()
})
// highlight-end

// ...
```

先清空数据库，再把 _initialNotes_ 数组中的两条笔记保存进去。这样就保证了每个测试运行前数据库都处于相同状态。

把检查笔记数量的测试改成这样：

```js
// ...

test('all notes are returned', async () => {
  const response = await api.get('/api/notes')

  assert.strictEqual(response.body.length, initialNotes.length) // highlight-line
})

// ...

```

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part4-3)的 <i>part4-3</i> 分支中找到。

### 逐个运行测试

_npm test_ 命令会执行应用的全部测试。写测试时，通常明智的做法是只执行一两个。

有几种方法可以做到，其中一种是 [only](https://nodejs.org/api/test.html#testonlyname-options-fn) 方法。用它可以在代码中指定要执行哪些测试：

```js
test.only('notes are returned as json', async () => {
  await api
    .get('/api/notes')
    .expect(200)
    .expect('Content-Type', /application\/json/)
})

test.only('all notes are returned', async () => {
  const response = await api.get('/api/notes')

  assert.strictEqual(response.body.length, 2)
})
```

当带上 _--test-only_ 选项运行测试，也就是执行下面的命令时：

```
npm test -- --test-only
```

只有标记了 _only_ 的测试会被执行。

_only_ 的风险是容易忘记把它从代码里删掉。

另一种做法是把要运行的测试作为 <i>npm test</i> 命令的参数指定。

下面的命令只运行 <i>tests/note_api.test.js</i> 文件中的测试：

```js
npm test -- tests/note_api.test.js
```

[--test-name-pattern](https://nodejs.org/api/test.html#filtering-tests-by-name) 选项可以用来运行指定名称的测试：

```js
npm test -- --test-name-pattern="a specific note is within the returned notes"
```

传入的参数可以是测试名，也可以是 describe 块名，还可以只是名称的一部分。下面的命令会运行名称中包含 <i>notes</i> 的所有测试：

```js
npm run test -- --test-name-pattern="notes"
```

### async/await

在编写更多测试之前，先来看看 _async_ 和 _await_ 关键字。

ES7 引入的 async/await 语法，让我们能以看起来同步的写法使用<i>返回 Promise 的异步函数</i>。

例如，用 Promise 从数据库获取笔记是这样的：

```js
Note.find({}).then(notes => {
  console.log('operation returned the following notes', notes)
})
```

_Note.find()_ 方法返回一个 Promise，通过用 _then_ 方法注册回调函数，可以拿到操作结果。

操作完成后要执行的所有代码都写在回调函数里。如果想依次进行多个异步函数调用，情况很快就会变得很痛苦：后续的异步调用只能写在回调里面。这很可能让代码变得复杂，甚至催生所谓的[回调地狱](https://stackoverflow.com/a/25098230)。

通过 [Promise 链式调用](https://javascript.info/promise-chaining)，可以一定程度上控制住局面，用一串比较干净的 _then_ 调用避免回调地狱。课程中我们已经见过几次。下面是一个为说明问题而造的例子：一个函数先获取所有笔记，再删除第一条：

```js
Note.find({})
  .then(notes => {
    return notes[0].deleteOne()
  })
  .then(response => {
    console.log('the first note is removed')
    // more code here
  })
```

then 链还不错，但我们可以做得更好。ES6 引入的[生成器函数](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Generator)提供了一种[巧妙的方法](https://github.com/getify/You-Dont-Know-JS/blob/1st-ed/async%20%26%20performance/ch4.md#iterating-generators-asynchronously)，能把异步代码写得「看起来像同步」。不过语法有点笨拙，用得不广。

ES7 引入的 _async_ 和 _await_ 关键字带来了和生成器一样的能力，但写法更易懂、语法更干净，让 JavaScript 世界的所有公民都能用上。

我们可以像这样借助 [await](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/await) 运算符获取数据库中的全部笔记：

```js
const notes = await Note.find({})

console.log('operation returned the following notes', notes)
```

这段代码看起来和同步代码一模一样。代码执行到 <em>const notes = await Note.find({})</em> 时暂停，等到相关的 Promise <i>兑现（fulfilled）</i>后，再继续执行下一行。继续执行时，返回 Promise 的那个操作的结果会赋给变量 _notes_。

前面那个稍复杂的例子，用 await 可以这样实现：

```js
const notes = await Note.find({})
const response = await notes[0].deleteOne()

console.log('the first note is removed')
```

有了新语法，代码比之前的 then 链简单多了。

使用 async/await 语法时有几个重要细节需要注意。要对异步操作使用 await 运算符，它们必须返回 Promise。这本身不是问题，因为用回调的普通异步函数很容易用 Promise 包装起来。

await 关键字不能随便用在 JavaScript 代码的任何地方，只能在 [async](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/async_function) 函数内部使用。

这意味着，前面的例子要能运行，必须放在 async 函数里。注意箭头函数定义的第一行：

```js
const main = async () => { // highlight-line
  const notes = await Note.find({})
  console.log('operation returned the following notes', notes)

  const response = await notes[0].deleteOne()
  console.log('the first note is removed')
}

main() // highlight-line
```

这段代码声明赋给 _main_ 的函数是异步的，之后用 <code>main()</code> 调用它。

### 后端中的 async/await

开始把后端改成 async 和 await 的写法。先从获取所有笔记的路由开始。

目前所有异步操作都在函数内部完成，所以只要把路由处理函数改成 async 函数就够了。获取所有笔记的路由

```js
notesRouter.get('/', (request, response) => {
  Note.find({}).then((notes) => {
    response.json(notes)
  })
})
```

改成下面这样：

```js
notesRouter.get('/', async (request, response) => { 
  const notes = await Note.find({})
  response.json(notes)
})
```

通过浏览器测试接口地址，并运行之前写的测试，就能确认重构成功。

### 重构添加笔记的路由

重构代码时总有[回归（regression）](https://en.wikipedia.org/wiki/Regression_testing)的风险，也就是原有功能可能被弄坏。我们先为 API 的每个路由写一个测试，再重构剩下的操作。

先从添加新笔记开始。写一个测试：添加一条新笔记，验证 API 返回的笔记数量增加了，并且新加的笔记在列表中。

```js
test('a valid note can be added ', async () => {
  const newNote = {
    content: 'async/await simplifies making async calls',
    important: true,
  }

  await api
    .post('/api/notes')
    .send(newNote)
    .expect(201)
    .expect('Content-Type', /application\/json/)

  const response = await api.get('/api/notes')

  const contents = response.body.map(r => r.content)

  assert.strictEqual(response.body.length, initialNotes.length + 1)

  assert(contents.includes('async/await simplifies making async calls'))
})
```

测试失败了，因为创建新笔记时我们不小心返回了状态码 <i>200 OK</i>。把它改成 <i>201 CREATED</i>：

```js
notesRouter.post('/', (request, response, next) => {
  const body = request.body

  const note = new Note({
    content: body.content,
    important: body.important || false,
  })

  note.save()
    .then(savedNote => {
      response.status(201).json(savedNote) // highlight-line
    })
    .catch(error => next(error))
})
```

再写一个测试，验证没有内容的笔记不会保存进数据库。

```js
test('note without content is not added', async () => {
  const newNote = {
    important: true
  }

  await api
    .post('/api/notes')
    .send(newNote)
    .expect(400)

  const response = await api.get('/api/notes')

  assert.strictEqual(response.body.length, initialNotes.length)
})
```

这两个测试都通过获取应用中的全部笔记，检查保存操作之后数据库中的状态。

```js
const response = await api.get('/api/notes')
```

同样的验证步骤在后面其他测试中还会重复出现，最好把它们提取成辅助函数。在测试文件所在的目录新建 <i>tests/test_helper.js</i> 文件，把函数放进去。

```js
const Note = require('../models/note')

const initialNotes = [
  {
    content: 'HTML is easy',
    important: false
  },
  {
    content: 'Browser can execute only JavaScript',
    important: true
  }
]

const nonExistingId = async () => {
  const note = new Note({ content: 'willremovethissoon' })
  await note.save()
  await note.deleteOne()

  return note._id.toString()
}

const notesInDb = async () => {
  const notes = await Note.find({})
  return notes.map(note => note.toJSON())
}

module.exports = {
  initialNotes, nonExistingId, notesInDb
}
```

该模块定义了 _notesInDb_ 函数，用来查看数据库中保存的笔记。包含数据库初始状态的 _initialNotes_ 数组也放在这个模块里。我们还提前定义了 _nonExistingId_ 函数，它可以生成一个不属于数据库中任何笔记对象的数据库对象 ID。

现在测试可以使用这个辅助模块，改成这样：

```js
const assert = require('node:assert')
const { test, after, beforeEach } = require('node:test')
const mongoose = require('mongoose')
const supertest = require('supertest')
const app = require('../app')
const helper = require('./test_helper') // highlight-line
const Note = require('../models/note')

const api = supertest(app)

beforeEach(async () => {
  await Note.deleteMany({})

  let noteObject = new Note(helper.initialNotes[0]) // highlight-line
  await noteObject.save()

  noteObject = new Note(helper.initialNotes[1]) // highlight-line
  await noteObject.save()
})

test('notes are returned as json', async () => {
  await api
    .get('/api/notes')
    .expect(200)
    .expect('Content-Type', /application\/json/)
})

test('all notes are returned', async () => {
  const response = await api.get('/api/notes')

  assert.strictEqual(response.body.length, helper.initialNotes.length) // highlight-line
})

test('a specific note is within the returned notes', async () => {
  const response = await api.get('/api/notes')

  const contents = response.body.map(e => e.content)
  assert(contents.includes('HTML is easy'))
})

test('a valid note can be added ', async () => {
  const newNote = {
    content: 'async/await simplifies making async calls',
    important: true,
  }

  await api
    .post('/api/notes')
    .send(newNote)
    .expect(201)
    .expect('Content-Type', /application\/json/)

  const notesAtEnd = await helper.notesInDb() // highlight-line
  assert.strictEqual(notesAtEnd.length, helper.initialNotes.length + 1) // highlight-line

  const contents = notesAtEnd.map(n => n.content) // highlight-line
  assert(contents.includes('async/await simplifies making async calls'))
})

test('note without content is not added', async () => {
  const newNote = {
    important: true
  }

  await api
    .post('/api/notes')
    .send(newNote)
    .expect(400)

  const notesAtEnd = await helper.notesInDb() // highlight-line

  assert.strictEqual(notesAtEnd.length, helper.initialNotes.length) // highlight-line
})

after(async () => {
  await mongoose.connection.close()
})
```

用 Promise 的代码能正常运行，测试也通过了。现在可以把代码重构为 async/await 语法。

负责添加新笔记的路由

```js
notesRouter.post('/', (request, response, next) => {
  const body = request.body

  const note = new Note({
    content: body.content,
    important: body.important || false,
  })

  note
    .save()
    .then((savedNote) => {
      response.status(201).json(savedNote)
    })
    .catch((error) => next(error))
})
```

改成这样：

```js
notesRouter.post('/', async (request, response) => { // highlight-line
  const body = request.body

  const note = new Note({
    content: body.content,
    important: body.important || false,
  })

  // highlight-start
  const savedNote = await note.save()
  response.status(201).json(savedNote)
  // highlight-end
})
```

要使用 _async/await_ 语法，需要在处理函数开头加上 _async_ 关键字。代码变得简单多了。

值得注意的是，可能出现的错误不再需要单独转交处理。在使用 Promise 的代码里，错误是这样传给错误处理中间件的：

```js
  note
    .save()
    .then((savedNote) => {
      response.json(savedNote)
    })
    .catch((error) => next(error)) // highlight-line
```

使用 _async/await_ 语法时，如果某个 await 语句抛出错误，或等待的 Promise 被拒绝（rejected），Express 会[自动调用](https://expressjs.com/en/guide/error-handling.html)错误处理中间件。这让最终的代码更加干净。

**注意：**这个特性从 Express 5 开始提供。如果你在 2025 年 3 月 31 日之前把 Express 安装为依赖，可能还在用第 4 版。可以在 _package.json_ 文件中查看项目的 Express 版本。如果版本较旧，用下面的命令升级到第 5 版：

 ```bash
 npm install express@5 
 ```

### 重构获取单条笔记的路由

接下来为查看单条笔记详情写一个测试。代码中高亮了实际执行的 API 操作：

```js
test('a specific note can be viewed', async () => {
  const notesAtStart = await helper.notesInDb()
  const noteToView = notesAtStart[0]

// highlight-start
  const resultNote = await api
    .get(`/api/notes/${noteToView.id}`)
    .expect(200)
    .expect('Content-Type', /application\/json/)
// highlight-end

  assert.deepStrictEqual(resultNote.body, noteToView)
})
```

测试首先从数据库取出一条笔记，然后检查能否通过 API 取到这条笔记，最后验证取到的笔记内容符合预期。

测试中有一点值得注意。这里没有用之前的 [strictEqual](https://nodejs.org/api/assert.html#assertstrictequalactual-expected-message) 方法，而是用了 [deepStrictEqual](https://nodejs.org/api/assert.html#assertdeepstrictequalactual-expected-message) 方法：

```js
assert.deepStrictEqual(resultNote.body, noteToView)
```

原因是 _strictEqual_ 用 [Object.is](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Object/is) 方法判断相同性，也就是比较两者是不是同一个对象。而我们想检查的是对象的内容（即各字段的值）是否相同，这正适合用 _deepStrictEqual_。

测试通过了，可以放心地把被测路由重构为 async/await：

```js
notesRouter.get('/:id', async (request, response) => {
  const note = await Note.findById(request.params.id)
  if (note) {
    response.json(note)
  } else {
    response.status(404).end()
  }
})
```

### 重构删除笔记的路由

再为删除笔记的路由添加一个测试：

```js
test('a note can be deleted', async () => {
  const notesAtStart = await helper.notesInDb()
  const noteToDelete = notesAtStart[0]

  await api
    .delete(`/api/notes/${noteToDelete.id}`)
    .expect(204)

  const notesAtEnd = await helper.notesInDb()

  const ids = notesAtEnd.map(n => n.id)
  assert(!ids.includes(noteToDelete.id))

  assert.strictEqual(notesAtEnd.length, helper.initialNotes.length - 1)
})
```

这个测试的结构和查看单条笔记的测试类似：先从数据库取出一条笔记，再测试通过 API 删除它，最后验证这条笔记已不在数据库中，且笔记总数减少了一条。

测试依然通过，可以放心地继续重构这个路由：

```js
notesRouter.delete('/:id', async (request, response) => {
  await Note.findByIdAndDelete(request.params.id)
  response.status(204).end()
})
```

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part4-4)的 <i>part4-4</i> 分支中找到。

### 优化 beforeEach 函数

回到编写测试上来，仔细看看用来做测试准备的 _beforeEach_ 函数：

```js
beforeEach(async () => {
  await Note.deleteMany({})

  let noteObject = new Note(helper.initialNotes[0])
  await noteObject.save()

  noteObject = new Note(helper.initialNotes[1])
  await noteObject.save()
})
```

这个函数用两个独立的操作，把 _helper.initialNotes_ 数组中的前两条笔记保存到数据库。这样写没什么问题，但要把多个对象保存到数据库，还有更好的办法：

```js
beforeEach(async () => {
  await Note.deleteMany({})
  console.log('cleared')

  helper.initialNotes.forEach(async (note) => {
    let noteObject = new Note(note)
    await noteObject.save()
    console.log('saved')
  })
  console.log('done')
})

test('notes are returned as json', async () => {
  console.log('entered test')
  // ...
}
```

我们在 _forEach_ 循环里把数组中的笔记存入数据库。可是测试好像不太对劲，于是加了一些控制台日志来帮助定位问题。

控制台显示如下输出：

```
cleared
done
entered test
saved
saved
```

尽管用了 async/await 语法，方案并没有按预期工作：数据库还没初始化好，测试就开始执行了！

问题在于，_forEach_ 循环的每次迭代都产生了自己的异步操作，而 _beforeEach_ 函数并不等它们完成。换句话说，_forEach_ 循环里的 await 命令不属于 _beforeEach_ 函数，而是在一个个独立的函数里，_beforeEach_ 不会等它们。另外，[_forEach_ 方法要求参数是同步函数](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/forEach#description)，所以 _async/await_ 结构在其中无法正确工作。

_beforeEach_ 一执行完，测试就立即开始，所以测试在数据库状态初始化完成之前就运行了。

一种解决办法是用 [Promise.all](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Promise/all) 方法等待所有异步操作执行完毕：

```js
beforeEach(async () => {
  await Note.deleteMany({})

  const noteObjects = helper.initialNotes
    .map(note => new Note(note))
  const promiseArray = noteObjects.map(note => note.save())
  await Promise.all(promiseArray)
})
```

这个方案看着简短，其实相当高级。变量 _noteObjects_ 被赋值为一个 Mongoose 对象数组，数组中的对象是用 _Note_ 构造函数为 _helper.initialNotes_ 数组里的每条笔记创建的。下一行代码创建了一个<i>由 Promise 组成</i>的新数组，这些 Promise 是通过调用 _noteObjects_ 数组中每一项的 _save_ 方法产生的。换句话说，这是一个「把每一项保存到数据库」的 Promise 数组。

[Promise.all](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Promise/all) 方法可以把一个 Promise 数组变成单个 Promise。当传入数组中的每个 Promise 都解决（resolved）后，它才会<i>兑现</i>。最后一行 <em>await Promise.all(promiseArray)</em> 会等到每个保存笔记的 Promise 都完成，也就意味着数据库初始化完毕。

> 使用 Promise.all 方法时，仍然可以访问数组中每个 Promise 的返回值。如果用 _await_ 语法等待它们解决：<em>const results = await Promise.all(promiseArray)</em>，该操作会返回一个数组，包含 _promiseArray_ 中每个 Promise 解决出的值，顺序与数组中 Promise 的顺序一致。

`Promise.all` 会并发地等待它收到的各个 Promise 敲定（settle）。如果这些操作需要按特定顺序发生，就会有问题。这种情况下，可以在 [for...of 循环](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/for...of)中用 `await` 运算符执行操作，保证前一个完成后才开始下一个。

```js
beforeEach(async () => {
  await Note.deleteMany({})

  for (const note of helper.initialNotes) {
    const noteObject = new Note(note)
    await noteObject.save()
  }
})
```

JavaScript 的异步特性可能带来出人意料的行为，因此使用 async/await 语法时要格外留心。虽然这种语法让处理 Promise 变得更容易，但仍然必须理解 Promise 的工作原理！

不过，_beforeEach_ 函数还有一种更简单的实现方式。处理这种情况最容易的办法是用 Mongoose 内置的 _insertMany_ 方法：

```js
beforeEach(async () => {
  await Note.deleteMany({})
  await Note.insertMany(helper.initialNotes) // highlight-line
})
```

应用代码可以在 [GitHub](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part4-5) 的 <i>part4-5</i> 分支中找到。

### 真正全栈开发者的誓言

编写测试给编程又增加了一层挑战。我们得更新全栈开发者誓言，提醒你：开发测试时，有条不紊同样是关键。

所以，让我们再次扩充誓言：

全栈开发<i>极其困难</i>，所以我会用尽一切手段让它变得容易一些

- 我会始终打开浏览器的开发者控制台
- 我会用浏览器开发者工具的网络（network）标签页，确认前端和后端按我预期的方式通信
- 我会持续关注服务器的状态，确认前端发过去的数据按我预期的方式保存
- 我会盯着数据库：后端是否以正确的格式保存了数据
- 我会小步前进
- <i>我会写大量 _console.log_ 语句，确保自己理解代码和测试的行为，并帮助定位问题</i>
- 如果代码不工作，我不会再写更多代码，而是开始删代码直到它能工作，或者直接回到一切正常时的状态
- <i>如果某个测试没通过，我会先确认被测功能在应用中确实能工作</i>
- 在课程 Discord 频道或别处求助时，我会把问题表述清楚，参见[如何求助](https://fullstackopen.com/en/part0/general_info#how-to-get-help-in-discord)

<div class="tasks">

### 练习 4.8.-4.12.

**警告：**如果你发现自己在同一段代码里同时用了 async/await 和 <i>then</i> 方法，几乎可以肯定哪里做错了。二选一，不要混用。

#### 4.8：博客列表测试，第 1 步

用 SuperTest 库写一个测试，向 <i>/api/blogs</i> URL 发起 HTTP GET 请求。验证博客列表应用以 JSON 格式返回了正确数量的博客文章。

测试写完后，把路由处理函数从 Promise 重构为 async/await 语法。

注意，你需要对代码做[教材中](https://fullstackopen.com/en/part4/testing_the_backend#test-environment)那样的类似修改，比如定义测试环境，以便编写使用独立数据库的测试。

**注意：**写测试时，**<i>最好不要把它们全部执行</i>**，只执行你正在处理的那些。详见[这里](https://fullstackopen.com/en/part4/testing_the_backend#running-tests-one-by-one)。

#### 4.9：博客列表测试，第 2 步

写一个测试，验证博客文章的唯一标识属性名为 <i>id</i>，而数据库默认把该属性命名为 <i>_id</i>。

对代码做必要修改，让测试通过。第 3 部分讨论过的 [toJSON](https://fullstackopen.com/en/part3/saving_data_to_mongo_db#connecting-the-backend-to-a-database) 方法很适合用来定义 <i>id</i> 参数。

#### 4.10：博客列表测试，第 3 步

写一个测试，验证向 <i>/api/blogs</i> URL 发起 HTTP POST 请求能成功创建一篇新博客。至少要验证系统中的博客总数增加了一篇。也可以验证博客内容是否正确保存到了数据库。

测试写完后，把这个操作从 Promise 重构为 async/await。

#### 4.11*：博客列表测试，第 4 步

写一个测试，验证如果请求中缺少 <i>likes</i> 属性，它默认取值 0。暂时不要测试所创建博客的其他属性。

对代码做必要修改，让测试通过。

#### 4.12*：博客列表测试，第 5 步

编写关于通过 <i>/api/blogs</i> 接口地址创建新博客的测试：验证如果请求数据中缺少 <i>title</i> 或 <i>url</i> 属性，后端以状态码 <i>400 Bad Request</i> 响应请求。

对代码做必要修改，让测试通过。

</div>

### 重构测试

目前我们的测试覆盖还不够。像 <i>GET /api/notes/:id</i> 和 <i>DELETE /api/notes/:id</i> 这样的请求，在传入无效 id 时的情况没有测试。测试的分组和组织也可以改进，因为现在所有测试都处在测试文件的同一个「顶层」。如果用 <i>describe</i> 块把相关测试分组，可读性会更好。

下面是做了一些小改进之后的测试文件示例：

```js
const assert = require('node:assert')
const { test, after, beforeEach, describe } = require('node:test')
const mongoose = require('mongoose')
const supertest = require('supertest')
const app = require('../app')
const helper = require('./test_helper')
const Note = require('../models/note')

const api = supertest(app)

describe('when there is initially some notes saved', () => {
  beforeEach(async () => {
    await Note.deleteMany({})
    await Note.insertMany(helper.initialNotes)
  })

  test('notes are returned as json', async () => {
    await api
      .get('/api/notes')
      .expect(200)
      .expect('Content-Type', /application\/json/)
  })

  test('all notes are returned', async () => {
    const response = await api.get('/api/notes')

    assert.strictEqual(response.body.length, helper.initialNotes.length)
  })

  test('a specific note is within the returned notes', async () => {
    const response = await api.get('/api/notes')

    const contents = response.body.map(e => e.content)
    assert(contents.includes('HTML is easy'))
  })

  describe('viewing a specific note', () => {
    test('succeeds with a valid id', async () => {
      const notesAtStart = await helper.notesInDb()
      const noteToView = notesAtStart[0]

      const resultNote = await api
        .get(`/api/notes/${noteToView.id}`)
        .expect(200)
        .expect('Content-Type', /application\/json/)

      assert.deepStrictEqual(resultNote.body, noteToView)
    })

    test('fails with statuscode 404 if note does not exist', async () => {
      const validNonexistingId = await helper.nonExistingId()

      await api.get(`/api/notes/${validNonexistingId}`).expect(404)
    })

    test('fails with statuscode 400 id is invalid', async () => {
      const invalidId = '5a3d5da59070081a82a3445'

      await api.get(`/api/notes/${invalidId}`).expect(400)
    })
  })

  describe('addition of a new note', () => {
    test('succeeds with valid data', async () => {
      const newNote = {
        content: 'async/await simplifies making async calls',
        important: true,
      }

      await api
        .post('/api/notes')
        .send(newNote)
        .expect(201)
        .expect('Content-Type', /application\/json/)

      const notesAtEnd = await helper.notesInDb()
      assert.strictEqual(notesAtEnd.length, helper.initialNotes.length + 1)

      const contents = notesAtEnd.map(n => n.content)
      assert(contents.includes('async/await simplifies making async calls'))
    })

    test('fails with status code 400 if data invalid', async () => {
      const newNote = { important: true }

      await api.post('/api/notes').send(newNote).expect(400)

      const notesAtEnd = await helper.notesInDb()

      assert.strictEqual(notesAtEnd.length, helper.initialNotes.length)
    })
  })

  describe('deletion of a note', () => {
    test('succeeds with status code 204 if id is valid', async () => {
      const notesAtStart = await helper.notesInDb()
      const noteToDelete = notesAtStart[0]

      await api.delete(`/api/notes/${noteToDelete.id}`).expect(204)

      const notesAtEnd = await helper.notesInDb()

      const ids = notesAtEnd.map(n => n.id)
      assert(!ids.includes(noteToDelete.id))

      assert.strictEqual(notesAtEnd.length, helper.initialNotes.length - 1)
    })
  })
})

after(async () => {
  await mongoose.connection.close()
})
```

控制台中的测试输出按 <i>describe</i> 块分组：

![node:test 输出中按 describe 块分组显示](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/7new.png)

还有改进空间，但该往前走了。

这种测试 API 的方式（发 HTTP 请求，再用 Mongoose 检查数据库），绝不是对服务器应用做 API 级集成测试的唯一方式，也不是最好的方式。编写测试没有放之四海皆准的最佳方法，一切取决于被测应用和可用的资源。

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part4-6)的 <i>part4-6</i> 分支中找到。

<div class="tasks">

### 练习 4.13.-4.14.

#### 4.13 博客列表扩展，第 1 步

实现删除单篇博客资源的功能。

使用 async/await 语法。定义 HTTP API 时遵循 [RESTful](https://fullstackopen.com/en/part3/node_js_and_express#rest) 惯例。

为该功能实现测试。

#### 4.14 博客列表扩展，第 2 步

实现更新单篇博客信息的功能。

使用 async/await。

应用主要需要更新博客文章的 <i>likes</i> 数量。你可以用[第 3 部分](https://fullstackopen.com/en/part3/saving_data_to_mongo_db#other-operations)中实现笔记更新的同样方式来实现这个功能。

为该功能实现测试。

</div>
