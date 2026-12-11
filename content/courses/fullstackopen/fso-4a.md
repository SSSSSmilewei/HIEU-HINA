> 本页是 Full Stack Open 官方教材（© University of Helsinki，CC BY-NC-SA 3.0）对应章节的官方中文翻译，按原样收录，仅供本校内部非商业学习交流；右侧/下方英文为同一章节的官方英文原文。

让我们继续我们在[第三章节](https://fullstackopen.com/zh/part3)中开始的笔记应用的后端工作。

### Project structure

请注意，本课程材料是使用 Node.js v20.11.0 版本编写的。请确保您的 Node 版本至少与材料中使用的版本一样新（您可以通过在命令行中运行 node -v 来检查版本）。

在我们进入测试主题之前，我们将修改我们项目的结构以遵守Node.js的最佳实践。

在对我们项目的目录结构进行修改后，我们最终得到以下结构。

```bash
├── index.js
├── app.js
├── build
│   └── ...
├── controllers
│   └── notes.js
├── models
│   └── note.js
├── package-lock.json
├── package.json
├── utils
│   ├── config.js
│   ├── logger.js
│   └── middleware.js
```

到目前为止，我们一直使用<i>console.log</i>和<i>console.error</i>来打印代码中的不同信息。

然而，这并不是一个很好的方法。

让我们把所有打印到控制台的工作分离到自己的模块<i>utils/logger.js</i>。

```js
const info = (...params) => {
  console.log(...params)
}

const error = (...params) => {
  console.error(...params)
}

module.exports = {
  info, error
}
```

记录器有两个函数，__info__用于打印正常的日志信息，__error__用于所有的错误信息。

将日志提取到自己的模块中是一个好主意，而且不止一个方面。如果我们想开始将日志写入文件或将它们发送到外部日志服务，如 [graylog](https://www.graylog.org/) 或 [papertrail](https://papertrailapp.com) 我们只需要在一个地方进行修改。

用于启动应用的<i>index.js</i>文件的内容被简化如下。

```js
const app = require('./app') // the actual Express application
const http = require('http')
const config = require('./utils/config')
const logger = require('./utils/logger')

const server = http.createServer(app)

server.listen(config.PORT, () => {
  logger.info(`Server running on port ${config.PORT}`)
})
```

<i>index.js</i>文件只从<i>app.js</i>文件中导入实际应用，然后启动应用。logger-module的函数_info_用于控制台打印输出，告诉人们应用正在运行。

对环境变量的处理被提取到一个单独的<i>utils/config.js</i>文件中。

```js
require('dotenv').config()

const PORT = process.env.PORT
const MONGODB_URI = process.env.MONGODB_URI

module.exports = {
  MONGODB_URI,
  PORT
}
```

应用的其他部分可以通过导入配置模块访问环境变量。

```js
const config = require('./utils/config')

logger.info(`Server running on port ${config.PORT}`)
```

路由处理程序也被移到一个专门的模块中。路由的事件处理程序通常被称为<i>controllers</i>，为此我们创建了一个新的<i>controllers</i>目录。所有与notes相关的路由现在都在<i>controllers</i>目录下的<i>notes.js</i>模块中。

<i>notes.js</i>模块的内容如下。

```js
const notesRouter = require('express').Router()
const Note = require('../models/note')

notesRouter.get('/', (request, response) => {
  Note.find({}).then(notes => {
    response.json(notes)
  })
})

notesRouter.get('/:id', (request, response, next) => {
  Note.findById(request.params.id)
    .then(note => {
      if (note) {
        response.json(note)
      } else {
        response.status(404).end()
      }
    })
    .catch(error => next(error))
})

notesRouter.post('/', (request, response, next) => {
  const body = request.body

  const note = new Note({
    content: body.content,
    important: body.important || false,
  })

  note.save()
    .then(savedNote => {
      response.json(savedNote)
    })
    .catch(error => next(error))
})

notesRouter.delete('/:id', (request, response, next) => {
  Note.findByIdAndDelete(request.params.id)
    .then(() => {
      response.status(204).end()
    })
    .catch(error => next(error))
})

notesRouter.put('/:id', (request, response, next) => {
  const body = request.body

  const note = {
    content: body.content,
    important: body.important,
  }

  Note.findByIdAndUpdate(request.params.id, note, { new: true })
    .then(updatedNote => {
      response.json(updatedNote)
    })
    .catch(error => next(error))
})

module.exports = notesRouter
```

这几乎是我们之前的<i>index.js</i>文件的完全复制粘贴。

然而，有几个重要的变化。在文件的最开始，我们创建了一个新的[router](http://expressjs.com/en/api.html#router)对象。

```js
const notesRouter = require('express').Router()

//...

module.exports = notesRouter
```

该模块导出了路由器，以便对该模块的所有消费者可用。

现在所有的路由都是为路由器对象定义的，与我们之前对代表整个应用的对象所做的类似。

值得注意的是，路由处理程序中的路径已经缩短。在以前的版本中，我们有。

```js
app.delete('/api/notes/:id', (request, response) => {
```

而在当前版本中，我们有。

```js
notesRouter.delete('/:id', (request, response) => {
```

那么这些路由器对象到底是什么？Express手册提供了以下解释。

> <i>一个路由器对象是一个孤立的中间件和路由实例。你可以把它看作是一个 "小型应用"，只能够执行中间件和路由功能。每个Express应用都有一个内置的应用路由器。</i>

路由器实际上是一个<i>中间件</i>，它可以用来在一个地方定义 "相关的路由"，它通常被放在自己的模块中。

创建实际应用的<i>app.js</i>文件使用了路由器，如下所示。

```js
const notesRouter = require('./controllers/notes')
app.use('/api/notes', notesRouter)
```

我们之前定义的路由器被使用，<i>如果</i>请求的URL以<i>/api/notes</i>开头。由于这个原因，notesRouter对象必须只定义路由的相对部分，即空的路径<i>/</i>或只定义参数<i>/:id</i>。

做了这些改动后，我们的<i>app.js</i>文件看起来是这样的。

```js
const config = require('./utils/config')
const express = require('express')
const app = express()
const cors = require('cors')
const notesRouter = require('./controllers/notes')
const middleware = require('./utils/middleware')
const logger = require('./utils/logger')
const mongoose = require('mongoose')

mongoose.set('strictQuery', false)

logger.info('connecting to', config.MONGODB_URI)

mongoose.connect(config.MONGODB_URI)
  .then(() => {
    logger.info('connected to MongoDB')
  })
  .catch((error) => {
    logger.error('error connecting to MongoDB:', error.message)
  })

app.use(cors())
app.use(express.static('dist'))
app.use(express.json())
app.use(middleware.requestLogger)

app.use('/api/notes', notesRouter)

app.use(middleware.unknownEndpoint)
app.use(middleware.errorHandler)

module.exports = app
```

该文件使用了不同的中间件，其中一个是连接到<i>/api/notes</i>路线的<i>notesRouter</i>。

我们的自定义中间件已经被转移到一个新的<i>utils/middleware.js</i>模块。

```js
const logger = require('./logger')

const requestLogger = (request, response, next) => {
  logger.info('Method:', request.method)
  logger.info('Path:  ', request.path)
  logger.info('Body:  ', request.body)
  logger.info('---')
  next()
}

const unknownEndpoint = (request, response) => {
  response.status(404).send({ error: 'unknown endpoint' })
}

const errorHandler = (error, request, response, next) => {
  logger.error(error.message)

  if (error.name === 'CastError') {
    return response.status(400).send({ error: 'malformatted id' })
  } else if (error.name === 'ValidationError') {
    return response.status(400).json({ error: error.message })
  }

  next(error)
}

module.exports = {
  requestLogger,
  unknownEndpoint,
  errorHandler
}
```

与数据库建立连接的责任已经交给了<i>app.js</i>模块。在<i>models</i>目录下的<i>note.js</i>文件只定义了Mongoose模式的笔记。

```js
const mongoose = require('mongoose')

const noteSchema = new mongoose.Schema({
  content: {
    type: String,
    required: true,
    minlength: 5
  },
  important: Boolean,
})

noteSchema.set('toJSON', {
  transform: (document, returnedObject) => {
    returnedObject.id = returnedObject._id.toString()
    delete returnedObject._id
    delete returnedObject.__v
  }
})

module.exports = mongoose.model('Note', noteSchema)
```

概括地说，目录结构在做了修改后看起来是这样的。

```bash
├── index.js
├── app.js
├── build
│   └── ...
├── controllers
│   └── notes.js
├── models
│   └── note.js
├── package-lock.json
├── package.json
├── utils
│   ├── config.js
│   ├── logger.js
│   └── middleware.js
```

对于较小的应用，这个结构并不重要。一旦应用的规模开始扩大，你就必须建立某种结构，并将应用的不同职责分成独立的模块。这将使应用的开发更加容易。

Express应用没有严格的目录结构或文件命名惯例要求。与此相反，Ruby on Rails确实需要一个特定的结构。我们目前的结构只是简单地遵循了一些你可以在网上看到的最佳实践。

你可以在[这个Github仓库](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part4-1)的<i>part4-1</i>分支中找到我们当前应用的全部代码。

如果你为自己克隆了这个项目，在用_npm run dev_启动应用之前，先运行_npm install_命令。

### Note on exports

我们在这部分使用了两种不同的导出方式。首先，例如，文件<i>utils/logger.js</i>做了如下的导出。

```js
const info = (...params) => {
  console.log(...params)
}

const error = (...params) => {
  console.error(...params)
}

// highlight-start
module.exports = {
  info, error
}
// highlight-end
```

该文件导出了<i>一个对象</i>，该对象有两个字段，都是函数。这些函数可以用两种不同的方式来使用。第一个选项是要求整个对象，并通过对象使用点符号来引用函数。

```js
const logger = require('./utils/logger')

logger.info('message')

logger.error('error message')
```

另一种方法是在<i>require</i>语句中把函数分解成它自己的变量。

```js
const { info, error } = require('./utils/logger')

info('message')
error('error message')
```

如果一个文件中只使用了一小部分导出的函数，后者可能是更好的方式。

例如，在文件<i>controller/notes.js</i>中，导出的情况如下。

```js
const notesRouter = require('express').Router()
const Note = require('../models/note')

// ...

module.exports = notesRouter // highlight-line
```

在这种情况下，只有一个 "东西 "被导出，所以使用它的唯一方法是如下。

```js
const notesRouter = require('./controllers/notes')

// ...

app.use('/api/notes', notesRouter)
```

现在，导出的 "东西"(在本例中是一个路由器对象)被分配到一个变量中，并按此使用。

<div class="tasks">

### Exercises 4.1.-4.2.

在这部分的练习中，我们将建立一个<i>博客列表应用</i>，它允许用户保存他们在互联网上偶然发现的有趣博客的信息。对于每一个列出的博客，我们将保存作者、标题、网址和应用的用户加注的数量。

#### 4.1 Blog list, step1

让我们想象一下，你收到一封电子邮件，其中包含以下应用的主体。

```js
const http = require('http')
const express = require('express')
const app = express()
const cors = require('cors')
const mongoose = require('mongoose')

const blogSchema = new mongoose.Schema({
  title: String,
  author: String,
  url: String,
  likes: Number
})

const Blog = mongoose.model('Blog', blogSchema)

const mongoUrl = 'mongodb://localhost/bloglist'
mongoose.connect(mongoUrl)

app.use(cors())
app.use(express.json())

app.get('/api/blogs', (request, response) => {
  Blog
    .find({})
    .then(blogs => {
      response.json(blogs)
    })
})

app.post('/api/blogs', (request, response) => {
  const blog = new Blog(request.body)

  blog
    .save()
    .then(result => {
      response.status(201).json(result)
    })
})

const PORT = 3003
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`)
})
```

把应用变成一个有效的<i>npm</i>项目。为了保持你的开发成果，将应用配置为用<i>nodemon</i>执行。你可以用MongoDB Atlas为你的应用创建一个新的数据库，或者使用前一部分练习中的同一个数据库。

验证是否可以用Postman或VS Code REST客户端将博客添加到列表中，并且应用在正确的端点返回添加的博客。

#### 4.2 Blog list, step2

如本章节教材前面所示，将应用重构为独立的模块。

**注意** 逐步重构您的应用程序，并在每次进行更改后验证它是否有效。如果您尝试通过一次重构许多内容来走“捷径”，那么 [墨菲定律](https://zh.wikipedia.org/wiki/%E5%A7%86%E5%B8%83%E5%AE%B6%E6%B3%95) 将发挥作用，并且几乎可以肯定您的应用程序中会发生一些故障。“捷径”最终将花费比缓慢而系统地前进更多的时间。

最佳实践之一是在每次代码处于稳定状态时提交代码。这使得回滚到应用程序仍然可以工作的状态变得容易。

如果您无缘无故地遇到 <i>content.body</i> 为 <i>undefined</i> 的问题，请确保您没有忘记在文件顶部附近添加 <i>app.use(express.json())</i>。
</div>

### Testing Node applications

我们完全忽视了软件开发的一个重要领域，那就是自动化测试。

让我们从单元测试开始我们的测试之旅。我们应用程序的逻辑非常简单，因此没有太多内容可以进行单元测试。让我们创建一个新文件 *utils/for_testing.js* 并编写一些简单的函数，以便我们可以在测试编写练习中使用：

```js
const reverse = (string) => {
  return string
    .split('')
    .reverse()
    .join('')
}

const average = (array) => {
  const reducer = (sum, item) => {
    return sum + item
  }

  return array.reduce(reducer, 0) / array.length
}

module.exports = {
  reverse,
  average,
}
```

> _average_函数使用数组[reduce](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/Reduce)方法。如果你对这个方法还不熟悉，那么现在是观看Youtube上[Functional Javascript](https://www.youtube.com/watch?v=BMUiFMZr7vk&list=PL0zVEGEvSaeEd9hlmCXrk5yUyqUag-n84)系列的前三个视频的好时机

JavaScript 有大量的测试库或“测试运行器”可用。

测试库的旧王者是 [Mocha](https://mochajs.org/)，它在几年前被 [Jest](https://jestjs.io/) 取代。这些库的新人是 [Vitest](https://vitest.dev/)，它自称为新一代测试库。

如今，Node 还有一个内置的测试库 [node:test](https://nodejs.org/docs/latest/api/test.html)，它非常适合本课程的需求。

让我们为测试执行定义 <i>npm script _test_</i>：

```bash
{
  //...
  "scripts": {
    "start": "node index.js",
    "dev": "nodemon index.js",
    "build:ui": "rm -rf build && cd ../frontend/ && npm run build && cp -r build ../backend",
    "deploy": "fly deploy",
    "deploy:full": "npm run build:ui && npm run deploy",
    "logs:prod": "fly logs",
    "lint": "eslint .",
    "test": "node --test" // highlight-line
  },
  //...
}
```

让我们为我们的测试创建一个名为 *tests* 的单独目录，并创建一个名为 *reverse.test.js* 的新文件，内容如下：

```js
const { test } = require('node:test')
const assert = require('node:assert')

const reverse = require('../utils/for_testing').reverse

test('reverse of a', () => {
  const result = reverse('a')

  assert.strictEqual(result, 'a')
})

test('reverse of react', () => {
  const result = reverse('react')

  assert.strictEqual(result, 'tcaer')
})

test('reverse of saippuakauppias', () => {
  const result = reverse('saippuakauppias')

  assert.strictEqual(result, 'saippuakauppias')
})
```

该测试定义了关键字 _test_ 和库 [assert](https://nodejs.org/docs/latest/api/assert.html)，该库由测试用于检查被测函数的结果。

在下一行中，测试文件导入要测试的函数，并将其分配给名为 _reverse_ 的变量：

```js
const reverse = require('../utils/for_testing').reverse
```

使用 _test_ 函数定义各个测试用例。该函数的第一个参数是作为字符串的测试描述。第二个参数是 _function_，用于定义测试用例的功能。第二个测试用例的功能如下所示：

```js
() => {
  const result = reverse('react')

  assert.strictEqual(result, 'tcaer')
}
```

首先，我们执行要测试的代码，这意味着我们为字符串 *react* 生成一个反转。接下来，我们使用 [assert](https://nodejs.org/docs/latest/api/assert.html) 库的 [strictEqual](https://nodejs.org/docs/latest/api/assert.html#assertstrictequalactual-expected-message) 方法验证结果。

不出所料，所有测试都通过：

![npm test 的终端输出，所有测试都通过](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/1new.png)

库 node:test 默认情况下期望测试文件的文件名包含 *test*。在本课程中，我们将遵循使用扩展名 *test.js* 命名测试文件约定的约定。

让我们破坏测试：

```js
test('reverse of react', () => {
  const result = reverse('react')

  assert.strictEqual(result, 'tkaer')
})
```

运行此测试会导致以下错误消息：

![npm test 的终端输出显示失败](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/2new.png)

让我们将 npm test 的输出与 _average_ 函数放入一个新文件 *tests/average.test.js* 中。

```js
const { test, describe } = require('node:test')

// ...

const average = require('../utils/for_testing').average

describe('average', () => {
  test('of one value is the value itself', () => {
    assert.strictEqual(average([1]), 1)
  })

  test('of many is calculated right', () => {
    assert.strictEqual(average([1, 2, 3, 4, 5, 6]), 3.5)
  })

  test('of empty array is zero', () => {
    assert.strictEqual(average([]), 0)
  })
})
```

测试显示该函数不能正确处理空数组（这是因为在 JavaScript 中除以零会导致 *NaN*）：

![终端输出显示空数组失败](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/3new.png)

修复该函数非常容易：

```js
const average = array => {
  const reducer = (sum, item) => {
    return sum + item
  }

  return array.length === 0
    ? 0
    : array.reduce(reducer, 0) / array.length
}
```

如果数组的长度为 0，我们返回 0，在所有其他情况下，我们使用 _reduce_ 方法计算平均值。

关于我们刚刚编写的测试需要注意几件事。我们在给定名称为 _average_ 的测试周围定义了一个 *describe* 块：

```js
describe('average', () => {
  // tests
})
```

描述块可用于将测试分组到逻辑集合中。测试输出也使用描述块的名称：

![npm test 的屏幕截图，显示 describe 块](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/4new.png)

正如我们稍后将看到的，当我们想要为一组测试运行一些共享的设置或拆卸操作时，*describe* 块是必需的。

需要注意的另一件事是，我们以非常简洁的方式编写了测试，没有将被测函数的输出分配给变量：

```js
test('of empty array is zero', () => {
  assert.strictEqual(average([]), 0)
})
```

<div class="tasks">

### Exercises 4.3.-4.7.

让我们创建一个辅助函数的集合，旨在帮助处理博客列表。将这些函数创建为一个名为<i>utils/list_helper.js</i>的文件。把你的测试写进<i>tests</i>目录下一个适当命名的测试文件。

#### 4.3: helper functions and unit tests, step1

首先，定义一个 _dummy_ 函数，它接收一个博客文章数组作为参数，并始终返回 1。此时 *list_helper.js* 文件的内容应如下：

```js
const dummy = (blogs) => {
  // ...
}

module.exports = {
  dummy
}
```

使用以下测试验证你的测试配置是否有效：

```js
const { test, describe } = require('node:test')
const assert = require('node:assert')
const listHelper = require('../utils/list_helper')

test('dummy returns one', () => {
  const blogs = []

  const result = listHelper.dummy(blogs)
  assert.strictEqual(result, 1)
})
```

#### 4.4: Helper Functions and Unit Tests, step 2

定义一个新的 _totalLikes_ 函数，它接收一个博客文章列表作为参数。该函数返回所有博客文章中 *likes* 的总和。

为该函数编写适当的测试。建议将测试放在 *describe* 块中，以便测试报告输出得到很好地分组：

![list_helper_test 的 npm 测试通过](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/5.png)

可以像这样为函数定义测试输入：

```js
describe('total likes', () => {
  const listWithOneBlog = [
    {
      _id: '5a422aa71b54a676234d17f8',
      title: 'Go To Statement Considered Harmful',
      author: 'Edsger W. Dijkstra',
      url: 'https://homepages.cwi.nl/~storm/teaching/reader/Dijkstra68.pdf',
      likes: 5,
      __v: 0
    }
  ]

  test('when list has only one blog, equals the likes of that', () => {
    const result = listHelper.totalLikes(listWithOneBlog)
    assert.strictEqual(result, 5)
  })
})
```

如果定义你自己的博客测试输入列表工作量太大，你可以使用现成的列表 [此处](https://github.com/fullstack-hy2020/misc/blob/master/blogs_for_test.md)。

在编写测试时，你一定会遇到问题。记住我们在第 3 部分中了解的有关 [调试](https://fullstackopen.com/zh/part3/saving_data_to_mongo_db#debugging-node-applications) 的内容。你可以在测试执行期间使用 _console.log_ 将内容打印到控制台。

#### 4.5*: Helper Functions and Unit Tests, step 3

定义一个新的 _favoriteBlog_ 函数，它接收一个博客列表作为参数。该函数找出哪个博客的点赞数最多。如果有很多热门博客，返回其中一个就足够了。

函数返回的值可以采用以下格式：

```js
{
  title: "Canonical string reduction",
  author: "Edsger W. Dijkstra",
  likes: 12
}
```

**注意** 当你比较对象时，[deepStrictEqual](https://nodejs.org/api/assert.html#assertdeepstrictequalactual-expected-message) 方法可能是你想要使用的，因为 [strictEqual](https://nodejs.org/api/assert.html#assertstrictequalactual-expected-message) 尝试验证这两个值是相同的值，而不仅仅是包含相同的属性。对于各种断言模块函数之间的差异，你可以参考 [此 Stack Overflow 答案](https://stackoverflow.com/a/73937068/15291501)。

将此练习的测试写在新的 *describe* 块中。对剩余的练习也做同样的事情。

#### 4.6*: Helper Functions and Unit Tests, step 4

本练习和下一练习有点挑战性。完成这两项练习不是学习本课程材料的先决条件，因此最好在完成本部分的全部材料后再来学习这两项练习。

完成此练习时无需使用其他库。但是，此练习是学习如何使用 [Lodash](https://lodash.com/) 库的好机会。

定义一个名为 _mostBlogs_ 的函数，它接收一个博客数组作为参数。该函数返回拥有最多博客的 *作者*。返回值还包含顶级作者拥有的博客数量：

```js
{
  author: "Robert C. Martin",
  blogs: 3
}
```

如果有很多顶级博主，那么返回其中任何一个就足够了。

#### 4.7*: Helper Functions and Unit Tests, step 5

定义一个名为 _mostLikes_ 的函数，它接收一个博客数组作为其参数。该函数返回作者，其博客文章获得的点赞数最多。返回值还包含作者收到的点赞总数：

```js
{
  author: "Edsger W. Dijkstra",
  likes: 17
}
```

如果有很多顶级博主，那么展示其中任何一个就足够了。

</div>
