> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

我们继续开发[第 3 部分](https://fullstackopen.com/en/part3)开始做的笔记应用后端。

### 项目结构（Project structure）

**注意**：本教材是基于 Node.js v22.3.0 编写的。请确保你的 Node 版本不低于教材使用的版本（可以在命令行运行 _node -v_ 查看版本）。

进入测试主题之前，我们先调整项目结构，使之符合 Node.js 的最佳实践。

对项目的目录结构做完改动后，会得到下面的结构：

```bash
├── controllers
│   └── notes.js
├── dist
│   └── ...
├── models
│   └── note.js
├── utils
│   ├── config.js
│   ├── logger.js
│   └── middleware.js  
├── app.js
├── index.js
├── package-lock.json
├── package.json
```

到目前为止，我们一直用 <i>console.log</i> 和 <i>console.error</i> 打印代码中的各种信息。
不过这并不是很好的做法。
我们把所有打印到控制台的操作分离到单独的模块 <i>utils/logger.js</i> 中：

```js
const info = (...params) => {
  console.log(...params)
}

const error = (...params) => {
  console.error(...params)
}

module.exports = { info, error }
```

这个记录器有两个函数：__info__ 用于打印普通日志消息，__error__ 用于所有错误消息。

把日志记录提取到单独的模块有多方面的好处。如果想开始把日志写入文件，或发送到 [graylog](https://www.graylog.org/)、[papertrail](https://papertrailapp.com) 之类的外部日志服务，只需改一个地方。

环境变量的处理提取到单独的 <i>utils/config.js</i> 文件中：

```js
require('dotenv').config()

const PORT = process.env.PORT
const MONGODB_URI = process.env.MONGODB_URI

module.exports = { MONGODB_URI, PORT }
```

应用的其他部分通过导入配置模块来访问环境变量：

```js
const config = require('./utils/config')

logger.info(`Server running on port ${config.PORT}`)
```

路由处理函数也移到了专门的模块中。路由的事件处理函数通常称为<i>控制器（controller）</i>，因此我们新建了一个 <i>controllers</i> 目录。所有与笔记相关的路由现在都在 <i>controllers</i> 目录下的 <i>notes.js</i> 模块中。

<i>notes.js</i> 模块的内容如下：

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

module.exports = notesRouter
```

这几乎是之前 <i>index.js</i> 文件的原样复制粘贴。

不过有几处重要变化。文件开头我们创建了一个新的 [router](http://expressjs.com/en/api.html#router) 对象：

```js
const notesRouter = require('express').Router()

//...

module.exports = notesRouter
```

模块导出这个路由器，供所有使用该模块的代码使用。

现在所有路由都定义在路由器对象上，做法和之前用代表整个应用的对象类似。

值得注意的是，路由处理函数中的路径变短了。之前的版本是：

```js
app.delete('/api/notes/:id', (request, response, next) => {
```

而当前版本是：

```js
notesRouter.delete('/:id', (request, response, next) => {
```

那么这些路由器对象到底是什么？Express 手册给出了如下解释：

> <i>路由器对象是一个隔离的中间件和路由实例。你可以把它看作一个「迷你应用」，只能执行中间件和路由功能。每个 Express 应用都有一个内置的应用路由器。</i>

路由器其实是一种<i>中间件</i>，可以用来在一个地方定义「相关的路由」，这个地方通常是单独的模块。

创建实际应用的 <i>app.js</i> 文件按如下方式启用路由器：

```js
const notesRouter = require('./controllers/notes')
app.use('/api/notes', notesRouter)
```

<i>如果</i>请求的 URL 以 <i>/api/notes</i> 开头，就会使用前面定义的路由器。因此，notesRouter 对象只需定义路由的相对部分，即空路径 <i>/</i> 或只有参数的 <i>/:id</i>。

仓库根目录下创建了一个定义应用的文件 <i>app.js</i>：

```js
const express = require('express')
const mongoose = require('mongoose')
const config = require('./utils/config')
const logger = require('./utils/logger')
const middleware = require('./utils/middleware')
const notesRouter = require('./controllers/notes')

const app = express()

logger.info('connecting to', config.MONGODB_URI)

mongoose
  .connect(config.MONGODB_URI, { family: 4 })
  .then(() => {
    logger.info('connected to MongoDB')
  })
  .catch((error) => {
    logger.error('error connection to MongoDB:', error.message)
  })

app.use(express.static('dist'))
app.use(express.json())
app.use(middleware.requestLogger)

app.use('/api/notes', notesRouter)

app.use(middleware.unknownEndpoint)
app.use(middleware.errorHandler)

module.exports = app
```

该文件启用了多个中间件，其中之一是挂载到 <i>/api/notes</i> 路由上的 <i>notesRouter</i>。

我们的自定义中间件移到了新的 <i>utils/middleware.js</i> 模块：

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

建立数据库连接的职责交给了 <i>app.js</i> 模块。<i>models</i> 目录下的 <i>note.js</i> 文件只定义笔记的 Mongoose 模式。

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

用于启动应用的 <i>index.js</i> 文件内容简化如下：

```js
const app = require('./app') // the actual Express application
const config = require('./utils/config')
const logger = require('./utils/logger')

app.listen(config.PORT, () => {
  logger.info(`Server running on port ${config.PORT}`)
})
```

<i>index.js</i> 文件只是从 <i>app.js</i> 文件导入实际的应用，然后启动它。logger 模块的 _info_ 函数用于在控制台打印应用正在运行的提示。

现在，Express 应用和负责 Web 服务器的代码按照[最佳实践](https://dev.to/nermineslimane/always-separate-app-and-server-files--1nc7)彼此分离了。这样做的一个好处是，可以在 HTTP API 调用层面测试应用，而不用真的通过网络发 HTTP 请求，测试执行得更快。

总结一下，改完之后的目录结构如下：

```bash
├── controllers
│   └── notes.js
├── dist
│   └── ...
├── models
│   └── note.js
├── utils
│   ├── config.js
│   ├── logger.js
│   └── middleware.js  
├── app.js
├── index.js
├── package-lock.json
├── package.json
```

对小型应用来说，结构没那么重要。一旦应用规模开始增长，就必须建立某种结构，把应用的不同职责分到不同模块中。这会让应用开发容易得多。

Express 应用没有严格要求的目录结构或文件命名约定。相比之下，Ruby on Rails 确实要求特定的结构。我们当前的结构只是遵循了网上能见到的一些最佳实践。

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part4-1)的 <i>part4-1</i> 分支中找到。

如果你自己克隆了这个项目，请先运行 _npm install_ 命令，再用 _npm run dev_ 启动应用。

### 关于导出的说明（Note on exports）

本部分中我们用了两种不同的导出方式。第一种，例如 <i>utils/logger.js</i> 文件是这样导出的：

```js
const info = (...params) => {
  console.log(...params)
}

const error = (...params) => {
  console.error(...params)
}

module.exports = { info, error } // highlight-line
```

该文件导出<i>一个对象</i>，它有两个字段，都是函数。这两个函数可以用两种方式使用。第一种是引入整个对象，再用点号通过对象引用函数：

```js
const logger = require('./utils/logger')

logger.info('message')

logger.error('error message')
```

另一种是在 <i>require</i> 语句中把函数解构到各自的变量里：

```js
const { info, error } = require('./utils/logger')

info('message')
error('error message')
```

如果文件中只用到导出函数的一小部分，第二种方式可能更合适。

不过有些情况下只导出一个「东西」。例如，<i>controller/notes.js</i> 这样导出一个「东西」：

```js
const notesRouter = require('express').Router()
const Note = require('../models/note')

// ...

module.exports = notesRouter // highlight-line
```

因为只导出了一个「东西」，它只能作为一个对象导入和使用：

```js
const notesRouter = require('./controllers/notes')

// ...

app.use('/api/notes', notesRouter)
```

这样，导出的「东西」（这里是路由器对象）被赋给变量 _notesRouter_，作为单个对象使用。

#### 用 VS Code 查找导出内容的使用位置（Finding the usages of your exports with VS Code）

VS Code 有一个方便的功能，可以查看模块导出的内容在哪里被用到。这对重构很有帮助。例如，如果你决定把一个函数拆成两个，而没有修改所有使用处，代码就可能出错。如果不知道使用处在哪里，这就很难办。不过，要让这个功能生效，你需要按特定方式定义导出。

在变量被导出的位置右键点击它，选择「Find All References」，就会显示该变量在所有地方的导入。但如果你把一个对象直接赋给 module.exports，这个功能就不起作用。变通办法是把要导出的对象赋给一个具名变量，再导出这个变量。如果在导入处使用解构，它同样不起作用；必须先导入具名变量再解构，或者直接用点号来使用具名变量中包含的函数。

让 VS Code 的特性影响代码的写法大概并不理想，所以你需要自己判断这个取舍是否值得。

<div class="tasks">

### 练习 4.1.-4.2.（Exercises 4.1.-4.2.）

**注意**：本教材是基于 Node.js v22.3.0 编写的。请确保你的 Node 版本不低于教材使用的版本（可以在命令行运行 _node -v_ 查看版本）。

在本部分的练习中，我们将构建一个<i>博客列表应用</i>，让用户可以保存自己在网上偶然发现的有趣博客的信息。对列表中的每篇博客，我们保存作者、标题、URL 以及应用用户的点赞数。

#### 4.1 博客列表，第 1 步（Blog List, step 1）

设想这样一个场景：你收到一封邮件，里面包含下面的应用主体代码和说明：

```js
const express = require('express')
const mongoose = require('mongoose')

const app = express()

const blogSchema = mongoose.Schema({
  title: String,
  author: String,
  url: String,
  likes: Number,
})

const Blog = mongoose.model('Blog', blogSchema)

const mongoUrl = 'mongodb://localhost/bloglist'
mongoose.connect(mongoUrl, { family: 4 })

app.use(express.json())

app.get('/api/blogs', (request, response) => {
  Blog.find({}).then((blogs) => {
    response.json(blogs)
  })
})

app.post('/api/blogs', (request, response) => {
  const blog = new Blog(request.body)

  blog.save().then((result) => {
    response.status(201).json(result)
  })
})

const PORT = 3003
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`)
})
```

把这个应用变成一个可以运行的 <i>npm</i> 项目。为了保持开发效率，把应用配置为用 <i>node --watch</i> 执行。你可以用 MongoDB Atlas 为应用新建一个数据库，也可以使用上一部分练习中的数据库。

确认可以用 Postman 或 VS Code REST client 向列表中添加博客，并且应用在正确的接口地址返回已添加的博客。

#### 4.2 博客列表，第 2 步（Blog List, step 2）

像本部分教材前面展示的那样，把应用重构为多个独立模块。

**注意**：重构要小步进行，每做一处改动都确认应用仍能工作。如果你想走「捷径」，一次重构很多东西，那么[墨菲定律](https://en.wikipedia.org/wiki/Murphy%27s_law)就会生效，应用里几乎肯定会有什么东西坏掉。最终，「捷径」花的时间会比缓慢而有条理地推进更多。

一个最佳实践是：每当代码处于稳定状态就提交一次。这样很容易回滚到应用还能工作的状态。

如果你遇到 <i>content.body</i> 莫名其妙是 <i>undefined</i> 的问题，检查一下是不是忘了在文件靠前的位置添加 <i>app.use(express.json())</i>。

</div>

### 测试 Node 应用（Testing Node applications）

我们完全忽略了软件开发中一个至关重要的领域，那就是自动化测试。

我们从单元测试开始测试之旅。我们应用的逻辑非常简单，没有多少值得用单元测试去测的东西。我们新建一个文件 <i>utils/for_testing.js</i>，写几个简单的函数用来练习写测试：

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

> _average_ 函数用到了数组的 [reduce](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/Reduce) 方法。如果你还不熟悉这个方法，现在正好去看看 YouTube 上 [Functional JavaScript](https://www.youtube.com/watch?v=BMUiFMZr7vk&list=PL0zVEGEvSaeEd9hlmCXrk5yUyqUag-n84) 系列的前三个视频。

JavaScript 有大量可用的测试库，或者叫<i>测试运行器（test runner）</i>。
测试库的老牌王者是 [Mocha](https://mochajs.org/)，几年前被 [Jest](https://jestjs.io/) 取代。新秀是 [Vitest](https://vitest.dev/)，它自称是新一代测试库。

如今 Node 还有一个内置的测试库 [node:test](https://nodejs.org/docs/latest/api/test.html)，很适合本课程的需要。

我们定义用于执行测试的 <i>npm 脚本 _test_</i>：

```js
{
  // ...
  "scripts": {
    "start": "node index.js",
    "dev": "node --watch index.js",
    "test": "node --test", // highlight-line
    "lint": "eslint ."
  },
  // ...
}
```

为测试单独建一个名为 <i>tests</i> 的目录，并新建文件 <i>reverse.test.js</i>，内容如下：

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

这个测试使用了关键字 _test_ 和 [assert](https://nodejs.org/docs/latest/api/assert.html) 库，后者供测试检查被测函数的结果。

下一行中，测试文件导入要测试的函数，并赋给名为 _reverse_ 的变量：

```js
const reverse = require('../utils/for_testing').reverse
```

单个测试用例用 _test_ 函数定义。函数的第一个参数是字符串形式的测试描述。第二个参数是一个<i>函数</i>，定义测试用例的行为。第二个测试用例的行为如下：

```js
() => {
  const result = reverse('react')

  assert.strictEqual(result, 'tcaer')
}
```

首先执行被测代码，也就是对字符串 <i>react</i> 生成其反转结果。然后用 [assert](https://nodejs.org/docs/latest/api/assert.html) 库的 [strictEqual](https://nodejs.org/docs/latest/api/assert.html#assertstrictequalactual-expected-message) 方法验证结果。

不出所料，所有测试都通过了：

![npm test 的终端输出，所有测试通过](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/1new.png)

本课程遵循测试文件名以 <i>.test.js</i> 结尾的约定，因为 <i>node:test</i> 测试库会自动执行这样命名的测试文件。

我们故意把测试弄坏：

```js
test('reverse of react', () => {
  const result = reverse('react')

  assert.strictEqual(result, 'tkaer')
})
```

运行这个测试会得到如下错误消息：

![终端输出显示 npm test 失败](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/2new.png)

我们给 average 函数也添加几个测试。新建文件 <i>tests/average.test.js</i>，添加如下内容：

```js
const { test, describe } = require('node:test')
const assert = require('node:assert')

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

测试揭示出该函数在空数组上不能正确工作（这是因为在 JavaScript 中除以零的结果是 <i>NaN</i>）：

![终端输出显示空数组测试失败](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/3new.png)

修复这个函数很容易：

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

如果数组长度为 0，就返回 0；其他情况用 _reduce_ 方法计算平均值。

刚才写的测试有几点值得注意。我们在测试外面定义了一个名为 _average_ 的 <i>describe</i> 块：

```js
describe('average', () => {
  // tests
})
```

describe 块可以用来把测试按逻辑分组。测试输出中也会使用 describe 块的名称：

![npm test 截图显示 describe 块](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/4new.png)

我们后面会看到，当要为一组测试执行一些共同的准备（setup）或清理（teardown）操作时，<i>describe</i> 块是必需的。

另一点值得注意的是，我们的测试写得相当紧凑，没有把被测函数的输出赋给变量：

```js
test('of empty array is zero', () => {
  assert.strictEqual(average([]), 0)
})
```

<div class="tasks">

### 练习 4.3.-4.7.（Exercises 4.3.-4.7.）

我们来编写一组辅助函数，它们最适合用来练习博客列表的 describe 部分。把这些函数写在名为 <i>utils/list_helper.js</i> 的文件中。把测试写在 <i>tests</i> 目录下一个命名恰当的测试文件里。

#### 4.3：辅助函数与单元测试，第 1 步（Helper Functions and Unit Tests, step 1）

首先定义一个 _dummy_ 函数，它接收一个博客文章数组作为参数，总是返回 1。此时 <i>list_helper.js</i> 文件的内容应当如下：

```js
const dummy = (blogs) => {
  // ...
}

module.exports = {
  dummy
}
```

用下面的测试确认你的测试配置能正常工作：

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

#### 4.4：辅助函数与单元测试，第 2 步（Helper Functions and Unit Tests, step 2）

定义一个新的 _totalLikes_ 函数，它接收博客文章列表作为参数，返回所有博客文章的 <i>likes</i> 总和。

为该函数编写恰当的测试。建议把测试放进 <i>describe</i> 块，让测试报告的输出分组清晰：

![list_helper_test 的 npm test 通过](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/5.png)

可以像下面这样定义函数的测试输入：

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

如果自己定义测试用的博客列表太费事，可以用[这里](https://github.com/fullstack-hy2020/misc/blob/master/blogs_for_test.md)现成的列表。

写测试时难免会遇到问题。记住我们在第 3 部分学到的[调试](https://fullstackopen.com/en/part3/saving_data_to_mongo_db#debugging-node-applications)知识。即使在测试执行期间，也可以用 _console.log_ 向控制台打印内容。

#### 4.5*：辅助函数与单元测试，第 3 步（Helper Functions and Unit Tests, step 3）

定义一个新的 _favoriteBlog_ 函数，它接收博客列表作为参数，返回点赞数最多的博客。如果有多篇并列，返回其中任意一篇即可。

**注意**：比较对象时，你要用的很可能是 [deepStrictEqual](https://nodejs.org/api/assert.html#assertdeepstrictequalactual-expected-message) 方法，因为它确保对象具有相同的属性。关于 assert 模块各函数之间的区别，可以参考[这个 Stack Overflow 回答](https://stackoverflow.com/a/73937068/15291501)。

把本练习的测试写在一个新的 <i>describe</i> 块中。其余练习也同样处理。

#### 4.6*：辅助函数与单元测试，第 4 步（Helper Functions and Unit Tests, step 4）

这道题和下一道题稍有挑战性。完成这两道题并不是继续学习教材的必要条件，所以等把本部分教材全部学完后再回来做也不错。

不借助额外的库也能完成这道练习。不过，这道练习是学习使用 [Lodash](https://lodash.com/) 库的好机会。

定义一个名为 _mostBlogs_ 的函数，它接收博客数组作为参数，返回博客数量最多的<i>作者</i>。返回值还要包含这位作者的博客数量：

```js
{
  author: "Robert C. Martin",
  blogs: 3
}
```

如果有多位博主并列第一，返回其中任意一位即可。

#### 4.7*：辅助函数与单元测试，第 5 步（Helper Functions and Unit Tests, step 5）

定义一个名为 _mostLikes_ 的函数，它接收博客数组作为参数，返回其博客文章获赞总数最多的作者。返回值还要包含该作者获得的点赞总数：

```js
{
  author: "Edsger W. Dijkstra",
  likes: 17
}
```

如果有多位博主并列第一，展示其中任意一位即可。

</div>
